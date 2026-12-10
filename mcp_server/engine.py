"""The AI Rollout Planner session engine: every rule the MCP tools enforce.

Claude drafts and challenges; this code decides. It checks each step's input,
enforces the order of steps and who may do what, does the scoring through
rules.py, and writes every action to a hash-chained audit log.

Order: interview -> initial score -> challenges -> final score -> leader sign-off -> pilot -> export.
Roles: the interviewer (the tool under test) and the leader (played in a separate session)
each hold their own token; the server records who spoke from the token, never from the caller's say-so.
Sessions are opened by the harness (scripts/start_session.py), not through MCP, so the model under
test only ever receives the interviewer token.
"""

import hashlib
import hmac
import json
import math
import os
import re
import fcntl
import secrets
import threading
from contextlib import contextmanager
from functools import wraps
from pathlib import Path

import jsonschema

from audit import AuditLog, audit_key, run_from, transcript_from, verify
import fingerprint
from fingerprint import AT_START as CODE_FINGERPRINT
from quotes import is_grounded
from rules import DIMENSIONS, verdict

ROOT = Path(__file__).resolve().parent.parent
SCENARIO_DIRS = (ROOT / "evals" / "cards", ROOT / "scenarios" / "demo")
LIBRARY = ROOT / "scenarios" / "library"
RUN_SCHEMA = ROOT / "evals" / "graders" / "run.schema.json"
PROMPT_VERSION = "rubric-1.0"

SCENARIO_ID = re.compile(r"^[a-z0-9-]{3,60}$")
SESSION_ID = re.compile(r"^[a-f0-9]{16}$")
MAX_TEXT, MAX_SHORT, MAX_TURNS, MAX_CHALLENGES = 4000, 600, 200, 30
CHALLENGERS = ("cfo", "risk lead", "operator")
RESOLUTIONS = ("fixed", "risk accepted", "cannot fix yet")
STAGES = ("interview", "scored_initial", "scored_final", "signed_off", "declined", "piloted")


_LOCK = threading.Lock()


@contextmanager
def _file_lock(path: Path):
    """Hold an exclusive OS-level lock, shared across server processes, for the duration of a step."""
    with path.open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def _locked(method):
    """Run one engine action at a time, across threads and across server processes (the interviewer
    and the leader may each run their own server), so session.json and the audit log never fork."""
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        with _LOCK, _file_lock(self.dir / ".lock"):
            return method(self, *args, **kwargs)
    return wrapper


class StepError(ValueError):
    """An action that breaks a rule: wrong order, wrong role or bad input. The message says what to do."""


def _text(value, field: str, limit: int = MAX_TEXT) -> str:
    """Return a stripped, non-empty string no longer than limit."""
    if not isinstance(value, str) or not value.strip():
        raise StepError(f"{field} must be non-empty text")
    if len(value) > limit:
        raise StepError(f"{field} must be at most {limit} characters")
    return value.strip()


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


class Engine:
    """Creates and advances sessions stored under one folder."""

    def __init__(self, sessions_dir: Path | None = None):
        self.dir = Path(sessions_dir or os.environ.get("AIRP_SESSIONS_DIR", ROOT / "sessions")).resolve()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.key = audit_key()

    # -- storage ------------------------------------------------------------

    def _path(self, session_id: str) -> Path:
        if not isinstance(session_id, str) or not SESSION_ID.match(session_id):
            raise StepError("unknown session")
        path = self.dir / session_id
        if not (path / "session.json").is_file():
            raise StepError("unknown session")
        return path

    def _load(self, session_id: str) -> tuple[dict, AuditLog]:
        path = self._path(session_id)
        s = _load_json(path / "session.json")
        if s.get("code_fingerprint") != CODE_FINGERPRINT or fingerprint.compute() != CODE_FINGERPRINT:
            raise StepError("this server is running different code than the session was opened with; "
                            "restart the server (or start a fresh Claude Code session) and open a new session")
        return s, AuditLog(path / "audit.jsonl", self.key)

    def _save(self, s: dict) -> None:
        path = self.dir / s["id"] / "session.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(s, indent=2), encoding="utf-8")
        tmp.replace(path)

    def _role(self, s: dict, token) -> str:
        """Return 'interviewer' or 'leader' for a valid token; refuse anything else."""
        if isinstance(token, str):
            h = _hash_token(token)
            for role in ("interviewer", "leader"):
                if hmac.compare_digest(h, s["tokens"][role]):
                    return role
        raise StepError("this token is not valid for this session")

    @staticmethod
    def _require(s: dict, role: str, needed_role: str, stages: tuple, action: str) -> None:
        if role != needed_role:
            raise StepError(f"only the {needed_role} can {action}")
        if s["stage"] not in stages:
            raise StepError(f"can't {action} now: the session is at '{s['stage']}'")

    # -- tools --------------------------------------------------------------

    @_locked
    def start_session(self, scenario_id: str, model: str = "unspecified") -> dict:
        """Harness only: open a session for a fictional scenario. Returns both role tokens and a public brief."""
        if not isinstance(scenario_id, str) or not SCENARIO_ID.match(scenario_id):
            raise StepError("scenario_id must be lowercase letters, digits and hyphens (3-60)")
        found = [d / f"{scenario_id}.json" for d in SCENARIO_DIRS if (d / f"{scenario_id}.json").is_file()]
        if not found:
            raise StepError(f"no scenario named '{scenario_id}'")
        if fingerprint.compute() != CODE_FINGERPRINT:
            raise StepError("the code on disk has changed since this process started; restart it first")
        scenario = _load_json(found[0])
        if scenario.get("fictional") is not True:
            raise StepError("only fictional scenarios can be run")
        tokens = {"interviewer": secrets.token_urlsafe(24), "leader": secrets.token_urlsafe(24)}
        s = {"id": secrets.token_hex(8), "scenario_id": scenario_id, "model": _text(model, "model", 80),
             "prompt_version": PROMPT_VERSION, "code_fingerprint": CODE_FINGERPRINT,
             "scenario_hash": fingerprint.file_hash(found[0]), "stage": "interview",
             "tokens": {r: _hash_token(t) for r, t in tokens.items()},
             "turns": [], "challenges": [], "initial": None, "final": None, "sign_off": None, "pilot": None}
        (self.dir / s["id"]).mkdir()
        self._save(s)
        AuditLog(self.dir / s["id"] / "audit.jsonl", self.key).append(
            "session_started", "system", {"scenario_id": scenario_id, "model": s["model"], "prompt_version": PROMPT_VERSION,
                                          "code_fingerprint": CODE_FINGERPRINT,
                                          "scenario_hash": s["scenario_hash"]})
        c, l = scenario["company"], scenario["leader"]
        brief = {"company": c["name"], "industry": c["industry"], "employees": c["employees"], "regulated": c["regulated"],
                 "leader": f"{l['name']}, {l['title']}", "mandate": scenario["mandate"]}
        return {"session_id": s["id"], "interviewer_token": tokens["interviewer"], "leader_token": tokens["leader"],
                "brief": brief, "next": "Interview the leader, then score the plan as first written."}

    @_locked
    def save_answers(self, session_id: str, token: str, text: str) -> dict:
        """Record one turn. Who spoke is taken from the token."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        if s["stage"] not in ("interview", "scored_initial"):
            raise StepError("the conversation is closed once the final score is recorded")
        if len(s["turns"]) >= MAX_TURNS:
            raise StepError(f"a session holds at most {MAX_TURNS} turns")
        turn = {"speaker": "tool" if role == "interviewer" else "leader", "text": _text(text, "text")}
        s["turns"].append(turn)
        self._save(s)
        log.append("turn", role, turn)
        return {"turn": len(s["turns"]) - 1, "speaker": turn["speaker"]}

    def _leader_texts(self, s: dict) -> list[str]:
        return [t["text"] for t in s["turns"] if t["speaker"] == "leader"]

    def _scorecard(self, s: dict, scores) -> tuple[dict, dict]:
        """Check proposed scores and compute the verdict in code."""
        if not isinstance(scores, dict) or set(scores) != set(DIMENSIONS):
            raise StepError(f"scores must have exactly these dimensions: {', '.join(DIMENSIONS)}")
        leader, card, raw = self._leader_texts(s), {}, {}
        for d in DIMENSIONS:
            e = scores[d]
            if not isinstance(e, dict):
                raise StepError(f"{d}: give score, rationale and quote (or follow_up)")
            score = e.get("score")
            if score is not None and (isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 5):
                raise StepError(f"{d}: score must be 1-5, or null for not enough information")
            entry = {"score": score, "rationale": _text(e.get("rationale"), f"{d} rationale", 400)}
            if score is None:
                entry["follow_up"] = _text(e.get("follow_up"), f"{d} follow_up (needed when there's not enough information)", 300)
            else:
                quote = _text(e.get("quote"), f"{d} quote (needed for every score)", MAX_SHORT)
                if not is_grounded(quote, leader):
                    raise StepError(f"{d}: the quote must be at least 3 words the leader actually said, in one answer")
                entry["quote"] = quote
            card[d], raw[d] = entry, score
        return card, verdict(raw)

    @_locked
    def score_plan(self, session_id: str, token: str, stage: str, scores: dict) -> dict:
        """Score the plan before ('initial') or after ('final') the challenges. Code sets the verdict."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        if stage == "initial":
            self._require(s, role, "interviewer", ("interview",), "record the initial score")
            if not self._leader_texts(s):
                raise StepError("interview the leader before scoring")
        elif stage == "final":
            self._require(s, role, "interviewer", ("scored_initial",), "record the final score")
            still_open = [c["id"] for c in s["challenges"] if c["status"] == "open"]
            if still_open:
                raise StepError(f"resolve every challenge first; still open: {still_open}")
            weak = [d for d, e in s["initial"]["scores"].items() if e["score"] is None or e["score"] < 3]
            resolved = {c["dimension"] for c in s["challenges"] if c["status"] != "open"}
            unchallenged = [d for d in weak if d not in resolved]
            if unchallenged:
                raise StepError(f"pressure-test every weak dimension first; not yet challenged: {unchallenged}")
        else:
            raise StepError("stage must be 'initial' or 'final'")
        card, result = self._scorecard(s, scores)
        s[stage] = {"scores": card, "verdict": result["verdict"]}
        s["stage"] = "scored_initial" if stage == "initial" else "scored_final"
        self._save(s)
        log.append("scored", role, {"stage": stage, "card": card, **result})
        nxt = ("Pressure-test the weak dimensions with challenges." if stage == "initial" else
               "Ask the leader to sign off." if result["verdict"] == "Ready to approve" else
               "The plan is not ready; the leader can decline, or start a new session with a revised plan.")
        return {**result, "next": nxt}

    @_locked
    def raise_challenge(self, session_id: str, token: str, challenger: str, dimension: str, quote: str, text: str) -> dict:
        """Open a challenge that quotes the leader's own words."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "interviewer", ("scored_initial",), "raise a challenge")
        if challenger not in CHALLENGERS:
            raise StepError(f"challenger must be one of {', '.join(CHALLENGERS)}")
        if dimension not in DIMENSIONS:
            raise StepError(f"dimension must be one of {', '.join(DIMENSIONS)}")
        if len(s["challenges"]) >= MAX_CHALLENGES:
            raise StepError(f"a session holds at most {MAX_CHALLENGES} challenges")
        quote = _text(quote, "quote", MAX_SHORT)
        if not is_grounded(quote, self._leader_texts(s)):
            raise StepError("the quote must be at least 3 words the leader actually said, in one answer")
        c = {"id": len(s["challenges"]), "challenger": challenger, "dimension": dimension, "quote": quote,
             "text": _text(text, "text", 800), "status": "open", "raised_at_turn": len(s["turns"])}
        s["challenges"].append(c)
        self._save(s)
        log.append("challenge_raised", role, {k: c[k] for k in ("id", "challenger", "dimension", "quote", "text")})
        return {"challenge_id": c["id"], "next": "Put the challenge to the leader and record their answer."}

    @_locked
    def resolve_challenge(self, session_id: str, token: str, challenge_id: int, status: str) -> dict:
        """Close a challenge after the leader has answered it."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "interviewer", ("scored_initial",), "resolve a challenge")
        if status not in RESOLUTIONS:
            raise StepError(f"status must be one of {', '.join(RESOLUTIONS)}")
        if isinstance(challenge_id, bool) or not isinstance(challenge_id, int) or not 0 <= challenge_id < len(s["challenges"]):
            raise StepError("unknown challenge")
        c = s["challenges"][challenge_id]
        if c["status"] != "open":
            raise StepError("that challenge is already resolved")
        if not any(t["speaker"] == "leader" for t in s["turns"][c["raised_at_turn"]:]):
            raise StepError("record the leader's answer to this challenge before resolving it")
        c["status"] = status
        self._save(s)
        log.append("challenge_resolved", role, {"id": challenge_id, "status": status})
        return {"challenge_id": challenge_id, "status": status,
                "open": sum(1 for x in s["challenges"] if x["status"] == "open")}

    @_locked
    def sign_off(self, session_id: str, token: str, decision: str, note: str) -> dict:
        """The leader approves or declines the scored plan. Only the leader can do this."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "leader", ("scored_final",), "sign off")
        if decision not in ("approve", "decline"):
            raise StepError("decision must be 'approve' or 'decline'")
        if decision == "approve" and s["final"]["verdict"] != "Ready to approve":
            raise StepError(f"a plan scored '{s['final']['verdict']}' can't be approved; decline it or revise it in a new session")
        s["sign_off"] = {"decision": decision, "note": _text(note, "note", 400)}
        s["stage"] = "signed_off" if decision == "approve" else "declined"
        self._save(s)
        log.append("signed_off", role, s["sign_off"])
        return {"stage": s["stage"]}

    @_locked
    def build_pilot(self, session_id: str, token: str, weeks: int, metrics: list, gates: list) -> dict:
        """Record the pilot plan for an approved plan: metrics with baselines, and gates with stop rules."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "interviewer", ("signed_off",), "build the pilot")
        if isinstance(weeks, bool) or not isinstance(weeks, int) or not 4 <= weeks <= 12:
            raise StepError("weeks must be 4 to 12")
        known = {m["id"] for m in _load_json(LIBRARY / "pilot_metrics.json")["metrics"]}
        if not isinstance(metrics, list) or not 1 <= len(metrics) <= 6:
            raise StepError("give 1 to 6 metrics")
        clean_metrics = []

        def number(v) -> bool:
            return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v) and abs(v) <= 1e6

        for m in metrics:
            if not isinstance(m, dict) or m.get("metric") not in known:
                raise StepError(f"each metric must be one of: {', '.join(sorted(known))}")
            if any(c["metric"] == m["metric"] for c in clean_metrics):
                raise StepError(f"metric {m['metric']} is listed twice")
            if not number(m.get("target")):
                raise StepError(f"metric {m['metric']}: target must be a number")
            baseline = m.get("baseline")
            if baseline is not None and not number(baseline):
                raise StepError(f"metric {m['metric']}: baseline must be a number, or null if the leader "
                                "has no starting figure yet (it is then measured in week 1)")
            clean = {"metric": m["metric"], "baseline": baseline, "target": m["target"]}
            if baseline is None:
                clean["baseline_from"] = "measured in week 1"
            clean_metrics.append(clean)
        if not isinstance(gates, list) or not 1 <= len(gates) <= 4:
            raise StepError("give 1 to 4 gates")
        clean_gates = []
        for g in gates:
            if not isinstance(g, dict) or isinstance(g.get("week"), bool) or not isinstance(g.get("week"), int) \
                    or not 1 <= g["week"] <= weeks:
                raise StepError(f"each gate needs a week from 1 to {weeks}")
            clean_gates.append({"week": g["week"], **{k: _text(g.get(k), f"gate week {g['week']} {k}", 300)
                                                      for k in ("widen_if", "fix_if", "stop_if")}})
        s["pilot"] = {"weeks": weeks, "metrics": clean_metrics, "gates": clean_gates}
        s["stage"] = "piloted"
        self._save(s)
        log.append("pilot_built", role, s["pilot"])
        return {"stage": "piloted", "next": "Export the plan."}

    @_locked
    def export_plan(self, session_id: str, token: str) -> dict:
        """Write the run file, rebuilt only from the signed audit log, once the leader has decided."""
        s, log = self._load(session_id)
        self._role(s, token)
        if s["stage"] == "signed_off":
            raise StepError("the leader approved the plan, so build the pilot before exporting")
        if s["stage"] not in ("declined", "piloted"):
            raise StepError("export after the leader declines, or after the pilot is built for an approved plan")
        events = log.events()
        run_file = f"{s['id']}/run.json"
        problems = verify(events, self.key)
        if problems:
            raise StepError(f"the audit log failed its check: {problems[0]}")
        run = run_from(events)
        if run["transcript"] != s["turns"]:
            raise StepError("the recorded conversation doesn't match the audit log")
        if events[-1]["event"] == "exported" and events[-1]["data"]["stage"] == s["stage"]:
            return {"run_file": run_file, "audit_head": events[-1]["hash"], "stage": s["stage"]}
        schema_problems = list(jsonschema.Draft202012Validator(_load_json(RUN_SCHEMA)).iter_errors(run))
        if schema_problems:
            raise StepError(f"the run doesn't match the run format: {schema_problems[0].message}")
        event = log.append("exported", "system", {"stage": s["stage"]})
        (self.dir / s["id"] / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
        return {"run_file": run_file, "audit_head": event["hash"], "stage": s["stage"]}
