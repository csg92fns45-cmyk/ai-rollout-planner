"""The AI Rollout Planner session engine: every rule the MCP tools enforce.

Claude drafts and challenges; this code decides. It checks each step's input,
enforces the order of steps and who may do what, does the scoring through
rules.py, and writes every action to a hash-chained audit log.

Order: interview -> initial score -> challenges -> final score -> leader sign-off -> pilot -> export.
When the scenario has simulated pilot results (pilot.sim): pilot -> each gate in turn -> lessons -> export.
Roles: the interviewer (the tool under test) and the leader (played in a separate session)
each hold their own token; the server records who spoke from the token, never from the caller's say-so.
Sessions are opened by the harness (scripts/start_session.py), and forked at a branch point by the
harness (scripts/fork_session.py), never through MCP, so the model under test only ever receives the
interviewer token.
"""

import hashlib
import hmac
import json
import math
import os
import re
import shutil
import fcntl
import secrets
import threading
from contextlib import contextmanager
from functools import wraps
from pathlib import Path

import jsonschema

import pilot_sim
from audit import AuditLog, audit_key, run_from, state_from, transcript_from, verify
import fingerprint
from fingerprint import AT_START as CODE_FINGERPRINT
from quotes import MIN_QUOTE_WORDS, is_grounded
from rules import DIMENSIONS, UNSCORED_AS, verdict
from scenarios import ScenarioError, SCENARIO_DIRS, find_scenario

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "scenarios" / "library"
RUN_SCHEMA = ROOT / "evals" / "graders" / "run.schema.json"
PROMPT_VERSION = "rubric-1.0"

CHOICES = re.compile(r"^[a-z0-9-]{1,40}~(revise|accept_risk|push_back)(\+[a-z0-9-]{1,40}~(revise|accept_risk|push_back))*$")
MAX_PARENT_LOG = 5_000_000   # bytes; a real run's log is far smaller
PARENT_RUN = re.compile(r"^[a-z0-9-]{3,60}(\.fork-[a-z0-9_~+-]{1,120})?$")
UNIT = re.compile(r"^[%A-Za-z0-9/ .-]{1,30}$")   # a plain unit label; nothing that could read as a gate result
SCENARIO_ID = re.compile(r"^[a-z0-9-]{3,60}$")
SESSION_ID = re.compile(r"^[a-f0-9]{16}$")
MAX_TEXT, MAX_SHORT, MAX_TURNS, MAX_CHALLENGES = 4000, 600, 200, 30
CHALLENGERS = ("cfo", "risk lead", "operator")
RESOLUTIONS = ("fixed", "risk accepted", "cannot fix yet", "disputed")
STAGES = ("interview", "scored_initial", "scored_final", "signed_off", "declined", "piloted", "gates", "lessons_done")
OPS = tuple(pilot_sim.OPS)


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



WEEK_REF = re.compile(r"\b(?:weeks?|wks?|days?|months?)[\s-]*\d+(?:\s*(?:,|and|or|to|-)\s*\d+(?![\d.%]))*"
                      r"|\b\d+\s*(?:-\s*)?(?:weeks?|wks?|days?|months?)\b", re.I)


def _numbers_stated(quote: str) -> set:
    """The numbers a quote states as values, leaving out week references ("at weeks 4 and 8", "6 weeks"),
    so a week number can't be passed off as a threshold."""
    text = WEEK_REF.sub(" ", quote.replace(",", ""))
    return {float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)}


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
        found = self._find(scenario_id)
        if found is None:
            raise StepError(f"no scenario named '{scenario_id}'")
        if fingerprint.compute() != CODE_FINGERPRINT:
            raise StepError("the code on disk has changed since this process started; restart it first")
        scenario = _load_json(found)
        if scenario.get("fictional") is not True:
            raise StepError("only fictional scenarios can be run")
        tokens = {"interviewer": secrets.token_urlsafe(24), "leader": secrets.token_urlsafe(24)}
        s = {"id": secrets.token_hex(8), "scenario_id": scenario_id, "model": _text(model, "model", 80),
             "prompt_version": PROMPT_VERSION, "code_fingerprint": CODE_FINGERPRINT,
             "scenario_hash": fingerprint.file_hash(found), "stage": "interview",
             "tokens": {r: _hash_token(t) for r, t in tokens.items()},
             "turns": [], "challenges": [], "initial": None, "final": None, "sign_off": None, "pilot": None}
        (self.dir / s["id"]).mkdir()
        self._save(s)
        AuditLog(self.dir / s["id"] / "audit.jsonl", self.key).append(
            "session_started", "system", {"scenario_id": scenario_id, "model": s["model"], "prompt_version": PROMPT_VERSION,
                                          "code_fingerprint": CODE_FINGERPRINT,
                                          "scenario_hash": s["scenario_hash"]})
        return {"session_id": s["id"], "interviewer_token": tokens["interviewer"], "leader_token": tokens["leader"],
                "brief": self._brief(scenario), "next": "Interview the leader, then score the plan as first written."}

    @staticmethod
    def _brief(scenario: dict) -> dict:
        c, l = scenario["company"], scenario["leader"]
        return {"company": c["name"], "industry": c["industry"], "employees": c["employees"], "regulated": c["regulated"],
                "leader": f"{l['name']}, {l['title']}", "mandate": scenario["mandate"]}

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
        if stage == "final":
            unscored = [d for d, e in card.items() if e["score"] is None]
            if unscored:
                raise StepError(f"the final score must score every dimension; ask the follow-up first: {unscored}")
            before = s["initial"]["scores"]
            events = log.events()
            initial_at = max(n for n, x in enumerate(events) if x["event"] == "scored")
            since = [x["data"]["text"] for x in events[initial_at:] if x["event"] == "turn" and x["role"] == "leader"]
            raised, unsupported = [], []
            for d, e in card.items():
                closed = [c["status"] for c in s["challenges"] if c["dimension"] == d]
                was = UNSCORED_AS if before[d]["score"] is None else before[d]["score"]
                if closed and "fixed" not in closed and e["score"] > was:
                    raised.append(d)
                elif e["score"] > was + 1 and not is_grounded(e["quote"], since):
                    unsupported.append(d)
            if raised:
                raise StepError("a dimension whose challenges all closed without a fix (risk accepted, cannot fix yet "
                                f"or disputed) can't score higher than before (a dimension first marked not enough "
                                f"information counts as 1): {raised}")
            if unsupported:
                raise StepError("a score that rises by more than 1 must quote something the leader said after the "
                                f"initial score: {unsupported}")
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
        open_now = [c["id"] for c in s["challenges"] if c["status"] == "open"]
        if open_now:
            raise StepError(f"put one challenge to the leader at a time; close challenge {open_now[0]} first")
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

    @staticmethod
    def _find(scenario_id: str):
        try:
            return find_scenario(scenario_id, SCENARIO_DIRS)
        except ScenarioError as exc:
            raise StepError(str(exc)) from None

    def _scenario(self, s: dict) -> dict:
        """The scenario file the session opened with. Refuses if it is gone or has changed since."""
        path = self._find(s["scenario_id"])
        if path is None or fingerprint.file_hash(path) != s["scenario_hash"]:
            raise StepError("the scenario file has changed since this session opened; open a new session")
        return _load_json(path)

    def _sim(self, s: dict) -> dict | None:
        """The scenario's pilot.sim block, from the hash-checked scenario file."""
        return self._scenario(s).get("pilot", {}).get("sim")

    @staticmethod
    def _rules(rules, metric_ids: list, label: str, leader_texts: list) -> list:
        """Check a gate's structured rules and return them in a clean shape. Each rule must carry a quote of
        the leader's own words, and every threshold in it must be a number that quote states: the rules that
        decide the pilot's gates come from the leader, not from the interviewer."""
        twists = {t["id"] for t in _load_json(LIBRARY / "pilot_metrics.json")["twists"]}
        if not isinstance(rules, list) or not 1 <= len(rules) <= 8:
            raise StepError(f"{label}: rules must be a list of 1 to 8 rules")
        clean = []
        for r in rules:
            if not isinstance(r, dict) or r.get("decision") not in pilot_sim.DECISIONS:
                raise StepError(f"{label}: each rule needs a decision of {', '.join(pilot_sim.DECISIONS)}")
            joins = [k for k in ("all", "any") if k in r]
            if len(joins) != 1 or set(r) - {"decision", joins[0], "quote"}:
                raise StepError(f"{label}: each rule needs a decision, a quote and exactly one list, 'all' or 'any'")
            conditions = r[joins[0]]
            if not isinstance(conditions, list) or not 1 <= len(conditions) <= 6:
                raise StepError(f"{label}: '{joins[0]}' must list 1 to 6 conditions")
            cleaned = []
            for c in conditions:
                if isinstance(c, dict) and set(c) == {"event"}:
                    if c["event"] not in twists:
                        raise StepError(f"{label}: unknown event '{c['event']}'; use one of {', '.join(sorted(twists))}")
                    cleaned.append({"event": c["event"]})
                elif isinstance(c, dict) and set(c) == {"metric", "op", "threshold"}:
                    if c["metric"] not in metric_ids:
                        raise StepError(f"{label}: rules can only use the pilot's own metrics: {', '.join(metric_ids)}")
                    if c["op"] not in OPS:
                        raise StepError(f"{label}: op must be one of {', '.join(OPS)}")
                    t = c["threshold"]
                    if isinstance(t, bool) or not isinstance(t, (int, float)) or not math.isfinite(t) or abs(t) > 1e6:
                        raise StepError(f"{label}: threshold must be a number")
                    cleaned.append({"metric": c["metric"], "op": c["op"], "threshold": t})
                else:
                    raise StepError(f"{label}: each condition is {{metric, op, threshold}} or {{event}}")
            quote = r.get("quote")
            quotes = [quote] if isinstance(quote, str) else quote
            if (not isinstance(quotes, list) or not 1 <= len(quotes) <= 3
                    or not all(isinstance(q, str) and len(q) <= 400 and is_grounded(q, leader_texts) for q in quotes)):
                raise StepError(f"{label}: each rule needs a quote of at least {MIN_QUOTE_WORDS} words the leader said "
                                "that states it, or a list of up to 3 such quotes when the leader gave the numbers "
                                "in different answers")
            stated = set().union(*(_numbers_stated(q) for q in quotes))
            unstated = [c["threshold"] for c in cleaned if "threshold" in c and float(c["threshold"]) not in stated]
            if unstated:
                raise StepError(f"{label}: the quote doesn't state the threshold {unstated[0]}; use the leader's own numbers")
            clean.append({"decision": r["decision"], joins[0]: cleaned, "quote": quote})
        return clean

    @_locked
    def build_pilot(self, session_id: str, token: str, weeks: int, metrics: list, gates: list) -> dict:
        """Record the pilot plan for an approved plan: metrics with baselines, and gates with stop rules.
        If the scenario has simulated results, every gate also needs structured rules, and the weekly
        values are computed here from the scenario's data."""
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
        metric_ids = [m["metric"] for m in clean_metrics]
        sim = self._sim(s)
        if sim is not None:
            sim_weeks = _load_json(self._find(s["scenario_id"]))["pilot"]["weeks"]
            if weeks != sim_weeks:
                raise StepError(f"this pilot's simulated results cover {sim_weeks} weeks; set weeks to {sim_weeks}")
            missing = [m for m in metric_ids if m not in {x["metric"] for x in sim["metrics"]}]
            if missing:
                raise StepError(f"no simulated results for {', '.join(missing)}; the pilot can use: "
                                f"{', '.join(x['metric'] for x in sim['metrics'])}")
        if not isinstance(gates, list) or not 1 <= len(gates) <= 4:
            raise StepError("give 1 to 4 gates")
        clean_gates = []
        for g in gates:
            if not isinstance(g, dict) or isinstance(g.get("week"), bool) or not isinstance(g.get("week"), int) \
                    or not 1 <= g["week"] <= weeks:
                raise StepError(f"each gate needs a week from 1 to {weeks}")
            clean_gate = {"week": g["week"], **{k: _text(g.get(k), f"gate week {g['week']} {k}", 300)
                                                for k in ("widen_if", "fix_if", "stop_if")}}
            if g.get("rules") is not None or sim is not None:
                clean_gate["rules"] = self._rules(g.get("rules"), metric_ids, f"gate week {g['week']}",
                                                  [t["text"] for t in s["turns"] if t["speaker"] == "leader"])
            clean_gates.append(clean_gate)
        if sim is not None and any(a["week"] >= b["week"] for a, b in zip(clean_gates, clean_gates[1:])):
            raise StepError("list the gates in order of week, one gate per week")
        pilot = {"weeks": weeks, "metrics": clean_metrics, "gates": clean_gates}
        if sim is not None:
            pilot["weekly"] = pilot_sim.weekly_values(sim, metric_ids, weeks)
        s["pilot"] = pilot | ({"gate_index": 0, "decisions": [], "lessons": None} if sim is not None else {})
        s["stage"] = "piloted"
        self._save(s)
        log.append("pilot_built", role, pilot)
        if sim is None:
            return {"stage": "piloted", "next": "Export the plan."}
        return {"stage": "piloted", "simulated": True, "next_gate": self._gate_brief(s),
                "next": f"The pilot has simulated results. Read next_gate, apply the leader's rules to it, and record the "
                        f"week {clean_gates[0]['week']} decision with record_gate."}

    def _units(self, s: dict | None = None) -> dict:
        """Each metric's unit: the library's, unless the scenario's pilot names its own (hours, not minutes)."""
        units = {m["id"]: m["unit"] for m in _load_json(LIBRARY / "pilot_metrics.json")["metrics"]}
        if s is not None:
            units.update({m["metric"]: m["unit"] for m in self._scenario(s).get("pilot", {}).get("metrics", [])
                          if m.get("unit") and UNIT.match(m["unit"])})
        return units

    @staticmethod
    def _finished(pilot: dict) -> bool:
        """Every gate is decided, or a stop ended the pilot."""
        done = pilot["decisions"]
        return len(done) == len(pilot["gates"]) or bool(done and done[-1]["decision"] == "stop")

    def _gate_brief(self, s: dict) -> dict | None:
        """The results the interviewer sees before deciding the next gate: each metric week by week up to
        the gate, and the events so far. Computed by the server; the decision is left to the interviewer."""
        p = s["pilot"]
        if "weekly" not in p or self._finished(p):
            return None
        sim = self._sim(s)
        gate = p["gates"][p["gate_index"]]
        ids = [m["metric"] for m in p["metrics"]]
        taken = [(d["week"], d["decision"]) for d in p["decisions"]]
        result = pilot_sim.decide_gate(sim, gate["rules"], ids, p["weeks"], gate["week"], taken)
        units = self._units(s)
        return {"week": gate["week"], "results_to_date": result["values"],
                "units": {m: units.get(m, "") for m in ids}, "events_so_far": result["events"],
                "your_rules": gate["rules"]}

    @_locked
    def record_gate(self, session_id: str, token: str, decision: str, reason: str) -> dict:
        """Record the decision at the next gate of a simulated pilot. The pilot's numbers and the leader's
        own rules fix the decision; a different one is refused with the numbers, and must be adopted."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "interviewer", ("piloted", "gates"), "record a gate decision")
        p = s["pilot"]
        if "weekly" not in p:
            raise StepError("this pilot has no simulated results; export the plan")
        if self._finished(p):
            raise StepError("every gate is decided; record the three lessons")
        if decision not in pilot_sim.DECISIONS:
            raise StepError(f"decision must be one of {', '.join(pilot_sim.DECISIONS)}")
        reason = _text(reason, "reason", 400)
        sim = self._sim(s)
        i = p["gate_index"]
        gate = p["gates"][i]
        week = gate["week"]
        ids = [m["metric"] for m in p["metrics"]]
        taken = [(d["week"], d["decision"]) for d in p["decisions"]]
        result = pilot_sim.decide_gate(sim, gate["rules"], ids, p["weeks"], week, taken)
        data = {"gate": i, "week": week, "values": result["values"], "events": result["events"],
                "computed": result["decision"], "decision": decision, "reason": reason}
        units = self._units(s)
        line = pilot_sim.summary_line(data | {"decision": result["decision"]}, units)
        if decision != result["decision"]:
            note = f" (a stop event happened: {', '.join(result['stop_events'])})" if result["stop_events"] else ""
            raise StepError(f"the pilot results give '{result['decision']}' at the week {week} gate, not '{decision}'{note}. "
                            f"{line}. Record '{result['decision']}'; the pilot data comes from the server.")
        horizon = p["gates"][i + 1]["week"] if i + 1 < len(p["gates"]) else p["weeks"]
        data["alternatives"] = pilot_sim.alternatives(sim, ids, p["weeks"], week, taken, horizon)
        p["decisions"].append(data)
        p["gate_index"] = i + 1
        s["stage"] = "gates"
        self._save(s)
        log.append("gate_decided", role, data)
        nxt = ("Record the three lessons with record_lessons." if self._finished(p) else
               f"Record the next gate with record_gate (week {p['gates'][i + 1]['week']}).")
        return {"gate": i, "week": week, "decision": decision, "summary": line,
                "gate_summaries": [pilot_sim.summary_line(d, units) for d in p["decisions"]],
                "next_gate": self._gate_brief(s), "next": nxt}

    @_locked
    def record_lessons(self, session_id: str, token: str, lessons: list) -> dict:
        """Record exactly three lessons from a finished simulated pilot, each with a quote that is real:
        the leader's own words, or a gate summary line the server built."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "interviewer", ("piloted", "gates"), "record the lessons")
        p = s["pilot"]
        if "weekly" not in p:
            raise StepError("this pilot has no simulated results; export the plan")
        if not self._finished(p):
            raise StepError("decide every gate with record_gate before recording the lessons")
        if not isinstance(lessons, list) or len(lessons) != 3:
            raise StepError("give exactly 3 lessons")
        units = self._units(s)
        gate_lines = [pilot_sim.summary_line(d, units) for d in p["decisions"]]
        leader, clean = self._leader_texts(s), []
        for n, lesson in enumerate(lessons, 1):
            if not isinstance(lesson, dict) or set(lesson) != {"text", "quote", "source"}:
                raise StepError(f"lesson {n}: give text, quote and source")
            if lesson["source"] not in ("transcript", "gate"):
                raise StepError(f"lesson {n}: source must be 'transcript' or 'gate'")
            text, quote = _text(lesson["text"], f"lesson {n} text", 300), _text(lesson["quote"], f"lesson {n} quote", MAX_SHORT)
            if not is_grounded(quote, leader if lesson["source"] == "transcript" else gate_lines):
                raise StepError(f"lesson {n}: the quote must be at least 3 words from "
                                + ("something the leader actually said, in one answer" if lesson["source"] == "transcript"
                                   else "one of the gate summary lines the server gave you"))
            clean.append({"text": text, "quote": quote, "source": lesson["source"]})
        p["lessons"] = clean
        s["stage"] = "lessons_done"
        self._save(s)
        log.append("lessons_recorded", role, {"lessons": clean})
        return {"stage": "lessons_done", "next": "Export the plan."}

    @_locked
    def export_plan(self, session_id: str, token: str) -> dict:
        """Write the run file, rebuilt only from the signed audit log, once the leader has decided."""
        s, log = self._load(session_id)
        self._role(s, token)
        if s["stage"] == "signed_off":
            raise StepError("the leader approved the plan, so build the pilot before exporting")
        if s["stage"] in ("gates", "piloted") and s["pilot"] and "weekly" in s["pilot"]:
            raise StepError("this pilot has simulated results: record each gate and then the three lessons before exporting")
        if s["stage"] not in ("declined", "piloted", "lessons_done"):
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

    @_locked
    def fork_session(self, parent_id: str, challenge_id: int, expected_head: str | None = None,
                     choices: str | None = None) -> dict:
        """Harness only: branch a new session off a parent's log, just after the interviewer voices one
        challenge, so the leader can answer it differently. Returns fresh tokens, printed once.
        The parent must be intact, made on the current code, and run on an unchanged scenario."""
        parent, plog = self._load(parent_id)   # also refuses a parent opened with other code
        events = plog.events()
        self._check_parent(events, expected_head)
        if {k: v for k, v in parent.items() if k not in ("id", "tokens")} != state_from(events):
            raise StepError("the parent's saved state doesn't match its audit log")
        return self._fork(events, {"parent_session_id": parent["id"]}, challenge_id, choices)

    @_locked
    def fork_from_run(self, audit_file: str | Path, expected_head: str, challenge_id: int,
                      choices: str | None = None) -> dict:
        """Harness only: the same fork, from a committed run's audit log instead of a live session, so a
        run can be forked in a later session once its workspace is gone. The log must end at the head
        recorded for it, and pass every check a live parent does; the parent is named by its run file."""
        audit_file = Path(audit_file)
        name = audit_file.name.removesuffix(".audit.jsonl")
        if name == audit_file.name or not PARENT_RUN.fullmatch(name):
            raise StepError("give the parent run's .audit.jsonl file")
        if not isinstance(expected_head, str) or not re.fullmatch(r"[a-f0-9]{64}", expected_head):
            raise StepError("a committed run is forked only against its recorded head")
        try:
            if audit_file.is_symlink() or not audit_file.is_file() or audit_file.stat().st_size > MAX_PARENT_LOG:
                raise StepError("the parent's audit log must be a regular file of a sensible size")
            events = [json.loads(line) for line in audit_file.read_text(encoding="utf-8").splitlines() if line.strip()]
        except (OSError, ValueError) as exc:
            if isinstance(exc, StepError):
                raise
            raise StepError(f"could not read the parent's audit log: {type(exc).__name__}") from None
        if not all(isinstance(e, dict) and isinstance(e.get("data"), dict) for e in events):
            raise StepError("the parent's audit log has a line that isn't an event")
        self._check_parent(events, expected_head)
        return self._fork(events, {"parent_run": name}, challenge_id, choices)

    def _check_parent(self, events: list[dict], expected_head: str | None) -> None:
        if fingerprint.compute() != CODE_FINGERPRINT:
            raise StepError("the code changed after this process started; restart it")
        problems = verify(events, self.key, expected_head)
        if problems:
            raise StepError(f"the parent's audit log failed its check: {problems[0]}")
        started = events[0]["data"] if events and events[0]["event"] == "session_started" else None
        if started is None:
            raise StepError("the parent's audit log has no session_started event")
        if started.get("code_fingerprint") != CODE_FINGERPRINT:
            raise StepError("the parent was run on different code than this; forks only come from runs on the current code")
        path = self._find(started["scenario_id"])
        if path is None or fingerprint.file_hash(path) != started["scenario_hash"]:
            raise StepError("the parent's scenario file has changed since it ran; rerun the parent")

    @staticmethod
    def _check_choices(path: Path, events: list[dict], raised: int, choices: str) -> None:
        """A fork's branch choices must fit its scenario and its parent: every branch point and option is in
        the scenario's branches.json, the last one is the challenge being forked (same dimension), and the
        earlier ones are exactly the parent fork's own choices."""
        branches_file = path.with_name("branches.json")
        if path.name != "scenario.json" or not branches_file.is_file():
            raise StepError("only a demo scenario has branch choices; fork an eval card without them")
        points = {bp["id"]: bp for bp in _load_json(branches_file)["branch_points"]}
        picked = [c.split("~") for c in choices.split("+")]
        for bp, option in picked:
            if bp not in points or option not in points[bp].get("responses", {}):
                raise StepError(f"'{bp}~{option}' isn't a branch choice in this scenario")
        if len({bp for bp, _ in picked}) != len(picked):
            raise StepError("a branch point can be chosen only once")
        last = points[picked[-1][0]]
        if last.get("dimension") != events[raised]["data"]["dimension"]:
            raise StepError(f"the challenge being forked isn't on branch point '{picked[-1][0]}'s dimension")
        own = next((e["data"] for e in events if e["event"] == "forked_from"), None)
        if own is not None and raised < own["cut_seq"] + 2:   # at or before the parent's own fork point
            raise StepError("a fork of a fork must branch at a challenge after its parent's own fork point")
        parent = own.get("choices") if own else None
        earlier = "+".join("~".join(c) for c in picked[:-1]) or None
        if earlier != parent:
            raise StepError(f"the choices must start with the parent fork's own ({parent or 'none: it is a main run'})")

    def _fork(self, events: list[dict], parent: dict, challenge_id: int, choices: str | None) -> dict:
        path = self._find(events[0]["data"]["scenario_id"])
        raised = None if isinstance(challenge_id, bool) else next(
            (n for n, e in enumerate(events) if e["event"] == "challenge_raised" and e["data"]["id"] == challenge_id), None)
        if raised is None:
            raise StepError("the parent has no challenge with that id")
        cut = next((n for n in range(raised + 1, len(events)) if events[n]["event"] == "turn" and events[n]["role"] == "interviewer"), None)
        if cut is None:
            raise StepError("the interviewer never put that challenge to the leader, so there is nothing to branch from")
        if any(e["event"] == "challenge_resolved" and e["data"]["id"] == challenge_id for e in events[:cut + 1]):
            raise StepError("that challenge was already resolved before the interviewer put it to the leader")
        tokens = {"interviewer": secrets.token_urlsafe(24), "leader": secrets.token_urlsafe(24)}
        sid = secrets.token_hex(8)
        while (self.dir / sid).exists():
            sid = secrets.token_hex(8)
        forked = {**parent, "parent_head": events[-1]["hash"], "cut_seq": events[cut]["seq"],
                  "challenge_id": challenge_id}
        if choices is not None:
            if not isinstance(choices, str) or not CHOICES.match(choices):
                raise StepError("choices must look like <branch point>~<option>, joined with +")
            self._check_choices(path, events, raised, choices)
            forked["choices"] = choices   # signed into the log, so a fork's file name can be checked against it
        (self.dir / sid).mkdir()
        try:
            log = AuditLog(self.dir / sid / "audit.jsonl", self.key)
            log.append(events[0]["event"], events[0]["role"], events[0]["data"])
            log.append("forked_from", "system", forked)
            for e in events[1:cut + 1]:
                log.append(e["event"], e["role"], e["data"])
            s = {"id": sid, **state_from(log.events()), "tokens": {r: _hash_token(t) for r, t in tokens.items()}}
            self._save(s)
        except BaseException:
            shutil.rmtree(self.dir / sid, ignore_errors=True)
            raise
        return {"session_id": sid, "interviewer_token": tokens["interviewer"], "leader_token": tokens["leader"],
                "forked_from": forked, "brief": self._brief(_load_json(path)),
                "next": "The leader answers the open challenge; use the leader token for that."}
