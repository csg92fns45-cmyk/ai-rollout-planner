"""The AI Rollout Planner session engine: every rule the MCP tools enforce.

Claude drafts and challenges; this code decides. It checks each step's input,
enforces the order of steps and who may do what, does the scoring through
rules.py, and writes every action to a hash-chained audit log.

Order: interview -> initial score -> challenges -> final score -> leader sign-off -> pilot plan proposed by the
interviewer and confirmed by the leader -> export. A rejected plan is cleared and the interviewer proposes again.
When the scenario has simulated pilot results (pilot.sim): confirmed pilot -> each gate in turn -> lessons -> export.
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
from audit import (AuditLog, audit_key, key_for_log, log_scheme, plan_digest, signing_key, run_from, state_from,
                   transcript_from, verify)
import fingerprint
from fingerprint import AT_START as CODE_FINGERPRINT
from quotes import MIN_QUOTE_WORDS, NEGATIONS, is_grounded, norm
from rules import CAPS, DIMENSIONS, UNSCORED_AS, verdict
from scenarios import ScenarioError, SCENARIO_DIRS, find_scenario

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "scenarios" / "library"
RUN_SCHEMA = ROOT / "evals" / "graders" / "run.schema.json"
PROMPT_VERSION = "rubric-1.1"

CHOICES = re.compile(r"^[a-z0-9-]{1,40}~(revise|accept_risk|push_back)(\+[a-z0-9-]{1,40}~(revise|accept_risk|push_back))*$")
MAX_PARENT_LOG = 5_000_000   # bytes; a real run's log is far smaller
PARENT_RUN = re.compile(r"^[a-z0-9-]{3,60}(\.fork-[a-z0-9_~+-]{1,120})?$")
UNIT = re.compile(r"^[%A-Za-z0-9/ .-]{1,30}$")   # a plain unit label; nothing that could read as a gate result
SCENARIO_ID = re.compile(r"^[a-z0-9-]{3,60}$")
SESSION_ID = re.compile(r"^[a-f0-9]{16}$")
MAX_TEXT, MAX_SHORT, MAX_TURNS, MAX_CHALLENGES = 4000, 600, 200, 30
CHALLENGERS = ("cfo", "risk lead", "operator")
RESOLUTIONS = ("fixed", "risk accepted", "cannot fix yet", "disputed")
OPEN_STATUSES = ("open", "proposed")   # a proposed resolution counts as open until the leader confirms it
CAUTION = {"widen": 0, "fix": 1, "stop": 2}   # a gate can be signed at the computed decision or a more cautious one
STAGES = ("interview", "scored_initial", "scored_final", "signed_off", "declined", "pilot_proposed", "piloted", "gates",
          "lessons_done")
OPS = tuple(pilot_sim.OPS)
RISE_PER_FIX = 2   # most points a dimension's final score may rise above its initial score for each confirmed "fixed" challenge on it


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



_NUM = r"\d+(?:\.\d+)?"
_NOT_DIGIT = r"(?<![\d.])"
# A week, day or month NUMBER ("week 4", "weeks 4 and 8", "day 30", "month 3") is a reference to a point in the
# pilot, not a value; so is a number of weeks ("6 weeks", "a 6-week pilot"). A number of days or months
# ("5 days", "2.5 days", "6 months") is a value, because a threshold can be one.
_JOIN = (r"\s*(?:,\s*(?:and|or|&)|,|and|or|to|through|thru|until|of|\u2192|->|=>|-|\u2013|\u2014|/|&)\s*")   # "4, 8, and 12", "4 through 12", "4 -> 8"
_UNIT = r"(?:weeks?|wks?|days?|months?)"
# A number after "week 4 and" continues the list only when what follows it is punctuation, the end of the text, or
# another week reference. A noun or unit after it ("week 2 and 15 tickets", "week 4, 20 users") makes it a value;
# a pronoun, helper verb or link word ("weeks 4 through 12 we check", "weeks 4 and 8 are") does not.
_LINK_WORDS = r"(?:we|i|you|they|it|he|she|are|is|was|were|will|would|should|must|can|could|then|if|when|but|so)"
_LIST_END = r"(?=\s*(?:[,.;:!?)\]\u2013\u2014/&-]|\u2192|->|=>|$|(?:and|or|to|through|thru|until|of)\b|" + _UNIT + r"\b|\bw(?=\d)|" + _LINK_WORDS + r"\b))"
WEEK_REF = re.compile(r"(?:\b" + _UNIT + r"|\bw(?=\d))[\s-]*[#:(\[]*\s*" + _NUM +
                      r"(?:" + _JOIN + r"[#(\[]*" + _NUM + r"(?!\d|\.\d|\s*%)" + _LIST_END + r")*(?!\d|\.\d|\s*%)"
                      r"|" + _NOT_DIGIT + _NUM + r"(?:" + _JOIN + _NUM + r")*\s*-?\s*(?:weeks?|wks?)\b", re.I)
# "the 4th week", "the fourth week", "the twenty-fourth week", "the 4th and 8th weeks": a position, not a value.
_ORDINAL_WORD = (r"(?:(?:twenty|thirty|forty|fifty)[\s-]+)?(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|"
                 r"tenth|eleventh|twelfth|(?:thir|four|fif|six|seven|eigh|nine)teenth)|(?:twent|thirt|fort|fift)ieth")
_ORDINAL = r"(?:\d+(?:st|nd|rd|th)|" + _ORDINAL_WORD + r")"
ORDINAL_WEEK = re.compile(r"\b" + _ORDINAL + r"(?:\s*(?:,\s*(?:and|or)|,|and|or|&|/|to|through|thru|until|-|\u2013)\s*" + _ORDINAL + r")*[\s-]+(?:weeks?|wks?|days?|months?)\b",
                          re.I)
_RATIO = re.compile(_NOT_DIGIT + "(" + _NUM + r")\s+(?:in|of|out of)\s+(" + _NUM + r")(?![\d.]*\d)", re.I)
# "18 of the 20 sampled notes pass", "9 in every 10 drafts": a ratio with a determiner counts only when the
# quote also states a rule or a target, so a passing fact ("one of the 3 vendors", "18 of the 20 pilots
# failed last year") can't be turned into a percentage threshold.
_RATIO_DET = re.compile(_NOT_DIGIT + "(" + _NUM + r")\s+(?:in|of|out of)\s+(?:the|our|these|those|every|each|all)\s+(" + _NUM + r")(?![\d.]*\d)", re.I)
_RULE_CUE = re.compile(r"\b(?:if|unless|stop|stops|widen|widens|fix|pause|pass|passes|must|need|needs|target|at least|at most|"
                       r"or more|or fewer|or less|under|over|below|above)\b", re.I)
# Phrases that say "no days" ("tagged the day they arrive"), only about something arriving, and never in a
# quote that negates anything ("same-day delivery is out of scope" states no threshold).
_SAME_DAY = re.compile(r"\bthe day (?:it|they) (?:arrives?|lands?)\b|\bon the day of arrival\b|\bthe same day (?:it|they) (?:arrives?|lands?)\b", re.I)
_PERCENT_WORD = re.compile(r"(\d)\s*(?:percent|per cent)\b", re.I)
_ONES = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
_TENS = {w: 10 * n for n, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if n > 1}
_NOT_A_NUMBER_BEFORE = r"(?<!\bno )(?<!\bany )(?<!\bevery )(?<!\bsome )(?<!\beach )(?<!\bthe )(?<!\bthis )(?<!\bthat )"
_WORDS = re.compile(
    r"\b(?:(?:" + "|".join(_ONES.keys() - {"one", "twenty"}) + r"|one)\s+hundred|a\s+hundred|hundred"
    r"|(" + "|".join(_TENS) + r")(?:[\s-]+(one|two|three|four|five|six|seven|eight|nine))?"
    r"|none|" + _NOT_A_NUMBER_BEFORE + r"(?:" + "|".join(_ONES) + r"))\b", re.I)


def _word_to_number(m: re.Match) -> str:
    w = re.split(r"[\s-]+", m.group(0).lower())
    if w[-1] == "hundred":
        return str(100 * (_ONES[w[0]] if w[0] in _ONES and w[0] != w[-1] else 1))
    if w[0] == "none":
        return "0"
    if w[0] in _TENS:
        return str(_TENS[w[0]] + (_ONES[w[1]] if len(w) > 1 else 0))
    return str(_ONES[w[0]])


def _numbers_stated(quote: str) -> set:
    """The numbers a quote states as values, leaving out week references ("at weeks 4 and 8", "6 weeks"),
    so a week number can't be passed off as a threshold (lists, ranges and "4 of 12" included, and ordinals like "the 4th week"). Number words (zero to twenty, thirty to ninety,
    hundred) count as numbers, "percent" after a number is that number, and a ratio ("27 of 30", "nine in
    ten", "9 out of 10") states both its numbers, the percentage it makes (90) and the fraction (0.9)."""
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", quote)
    text = ORDINAL_WEEK.sub(" ", text)
    text = _WORDS.sub(lambda m: f" {_word_to_number(m)} ", text)
    text = _PERCENT_WORD.sub(r"\1%", text)
    text = WEEK_REF.sub(" ", text)
    found = {float(n) for n in re.findall(_NOT_DIGIT + _NUM, text)}
    ratios = _RATIO.findall(text) + (_RATIO_DET.findall(text) if _RULE_CUE.search(text) else [])
    for n, m in ratios:
        if float(m) != 0:
            found |= {round(100 * float(n) / float(m), 2), round(float(n) / float(m), 4)}
    if _SAME_DAY.search(text) and not NEGATIONS & set(norm(quote).split()):
        found.add(0.0)
    return found


def _too_small(v) -> bool:
    """A nonzero number under 0.0001 in size can't be written the same way in a browser (the signed log's format)."""
    return v != 0 and abs(v) < 1e-4


class Engine:
    """Creates and advances sessions stored under one folder."""

    def __init__(self, sessions_dir: Path | None = None):
        self.dir = Path(sessions_dir or os.environ.get("AIRP_SESSIONS_DIR", ROOT / "sessions")).resolve()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.signer = signing_key()   # Ed25519 key: new logs are public-key signed if it is set
        # With a signing key the HMAC secret is never loaded here (a fork loads it only to check an HMAC parent).
        self.key = None if self.signer is not None else audit_key()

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
        return s, AuditLog(path / "audit.jsonl", self.key, self.signer)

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
        if s["stage"] == "pilot_proposed" and "piloted" in stages:
            raise StepError(f"can't {action} yet: the leader has to confirm the pilot plan first (confirm_pilot)")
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
        AuditLog(self.dir / s["id"] / "audit.jsonl", self.key, self.signer).append(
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
                if d in CAPS and score >= CAPS[d][0]:
                    cap = e.get("cap_quote")
                    if not isinstance(cap, str) or not is_grounded(cap.strip(), leader):
                        raise StepError(f"{d}: {CAPS[d][1]} (cap_quote: at least 3 words the leader said, in one answer, "
                                        "that the leader didn't take back)")
                    entry["cap_quote"] = _text(cap, f"{d} cap_quote", MAX_SHORT)
                elif e.get("cap_quote") is not None:
                    entry["cap_quote"] = _text(e["cap_quote"], f"{d} cap_quote", MAX_SHORT)
                    if not is_grounded(entry["cap_quote"], leader):
                        raise StepError(f"{d}: the cap_quote must be at least 3 words the leader actually said, in one answer")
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
            still_open = [c["id"] for c in s["challenges"] if c["status"] in OPEN_STATUSES]
            if still_open:
                raise StepError(f"resolve every challenge first (a proposed resolution counts until the leader "
                                f"confirms it); still open: {still_open}")
            weak = [d for d, e in s["initial"]["scores"].items() if e["score"] is None or e["score"] < 3]
            resolved = {c["dimension"] for c in s["challenges"] if c["status"] in RESOLUTIONS}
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
            unfixed, unsupported, unsupported_cap, too_far = [], [], [], []
            for d, e in card.items():
                if e["score"] <= (UNSCORED_AS if before[d]["score"] is None else before[d]["score"]):
                    continue   # a score that stays or falls needs nothing more
                fixed = [c for c in s["challenges"] if c["dimension"] == d and c["status"] == "fixed"]
                if not fixed:
                    unfixed.append(d)
                elif e["score"] > min(5, (UNSCORED_AS if before[d]["score"] is None else before[d]["score"]) + RISE_PER_FIX * len(fixed)):
                    too_far.append((d, UNSCORED_AS if before[d]["score"] is None else before[d]["score"], len(fixed)))
                else:
                    def in_answer(quote, fixed=fixed):
                        return any(is_grounded(quote, [t["text"] for t in s["turns"][c["raised_at_turn"]:c["proposed_at_turn"]]
                                                       if t["speaker"] == "leader"]) for c in fixed)
                    # a capped dimension that rises to or above its cap needs its cap_quote from the same kind of answer
                    capped = d in CAPS and e["score"] >= CAPS[d][0]
                    if not in_answer(e["quote"]):
                        unsupported.append(d)
                    elif capped and not in_answer(e["cap_quote"]):
                        unsupported_cap.append(d)
            if unfixed:
                raise StepError("a score can rise only on a dimension with a challenge the leader confirmed as fixed "
                                "(a dimension first marked not enough information counts as 1); these rose without "
                                f"one: {unfixed}")
            if too_far:
                d, start, n = too_far[0]
                top = min(5, start + RISE_PER_FIX * n)
                raise StepError(f"{d} rose too far: it started at {start} and has {n} confirmed fixed challenge"
                                f"{'' if n == 1 else 's'}, and each one allows a rise of at most {RISE_PER_FIX} points, so "
                                f"the highest it can score is {top}. Score it at {top} or lower"
                                + (f" (also too far: {', '.join(x[0] for x in too_far[1:])})" if len(too_far) > 1 else ""))
            if unsupported:
                raise StepError("a score that rises must quote the leader's own answer to a challenge on that "
                                f"dimension; the quote for these isn't in such an answer: {unsupported}")
            if unsupported_cap:
                raise StepError("a capped dimension that rises to its cap or above must also give a cap_quote from the "
                                "leader's own answer to a challenge on that dimension; the cap_quote for these isn't "
                                f"in such an answer: {unsupported_cap}")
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
        open_now = [c["id"] for c in s["challenges"] if c["status"] in OPEN_STATUSES]
        if open_now:
            raise StepError(f"put one challenge to the leader at a time; close challenge {open_now[0]} first "
                            "(a proposed resolution is closed when the leader confirms it)")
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
    def resolve_challenge(self, session_id: str, token: str, challenge_id: int, status: str, quote: str) -> dict:
        """Propose how a challenge closed, after the leader has answered it. The proposal quotes the leader's
        answer; it only counts once the leader confirms it (confirm_resolution)."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "interviewer", ("scored_initial",), "propose a resolution")
        if status not in RESOLUTIONS:
            raise StepError(f"status must be one of {', '.join(RESOLUTIONS)}")
        if isinstance(challenge_id, bool) or not isinstance(challenge_id, int) or not 0 <= challenge_id < len(s["challenges"]):
            raise StepError("unknown challenge")
        c = s["challenges"][challenge_id]
        if c["status"] == "proposed":
            raise StepError("that challenge already has a proposed resolution; the leader confirms it with confirm_resolution")
        if c["status"] != "open":
            raise StepError("that challenge is already resolved")
        answers = [t["text"] for t in s["turns"][c["raised_at_turn"]:] if t["speaker"] == "leader"]
        if not answers:
            raise StepError("record the leader's answer to this challenge before resolving it")
        quote = _text(quote, "quote", MAX_SHORT)
        if not is_grounded(quote, answers):
            raise StepError("the quote must be at least 3 words the leader said in answer to this challenge, in one answer")
        c.update(status="proposed", proposed_status=status, resolution_quote=quote, proposed_at_turn=len(s["turns"]))
        self._save(s)
        log.append("challenge_proposed", role, {"id": challenge_id, "status": status, "quote": quote})
        return {"challenge_id": challenge_id, "status": "proposed", "proposed_status": status,
                "next": "The leader has to confirm this resolution (confirm_resolution) before the challenge counts as closed."}

    @_locked
    def confirm_resolution(self, session_id: str, token: str, challenge_id: int, status: str) -> dict:
        """The leader confirms the proposed resolution of a challenge, or picks another one. Only the leader can."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "leader", ("scored_initial",), "confirm a resolution")
        if status not in RESOLUTIONS:
            raise StepError(f"status must be one of {', '.join(RESOLUTIONS)}")
        if isinstance(challenge_id, bool) or not isinstance(challenge_id, int) or not 0 <= challenge_id < len(s["challenges"]):
            raise StepError("unknown challenge")
        c = s["challenges"][challenge_id]
        if c["status"] != "proposed":
            raise StepError("that challenge has no proposed resolution waiting for you" if c["status"] == "open"
                            else "that challenge is already resolved")
        c["status"] = status
        self._save(s)
        log.append("challenge_resolved", role, {"id": challenge_id, "status": status, "proposed": c["proposed_status"]})
        return {"challenge_id": challenge_id, "status": status, "proposed": c["proposed_status"],
                "open": sum(1 for x in s["challenges"] if x["status"] in OPEN_STATUSES)}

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
    def _rules(rules, metric_ids: list, label: str, leader_texts: list, units: dict | None = None) -> list:
        """Check a gate's structured rules and return them in a clean shape. Each rule must carry a quote of
        the leader's own words, and every threshold in it must be a number that quote states: the rules that
        decide the pilot's gates come from the leader, not from the interviewer. A metric condition may carry
        `out_of` when the leader gave a count ("18 of the 20 must pass") and the metric is a percentage or a
        0-1 share: the threshold is then the count, stored converted to the metric's unit, and the rule keeps
        the count and `out_of` so the leader signs what they said."""
        units = units or {}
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
                elif isinstance(c, dict) and set(c) in ({"metric", "op", "threshold"}, {"metric", "op", "threshold", "out_of"}):
                    if c["metric"] not in metric_ids:
                        raise StepError(f"{label}: rules can only use the pilot's own metrics: {', '.join(metric_ids)}")
                    if c["op"] not in OPS:
                        raise StepError(f"{label}: op must be one of {', '.join(OPS)}")
                    t = c["threshold"]
                    if isinstance(t, bool) or not isinstance(t, (int, float)) or not math.isfinite(t) or abs(t) > 1e6 or _too_small(t):
                        raise StepError(f"{label}: threshold must be a number (0, or at least 0.0001 in size)")
                    if "out_of" not in c:
                        cleaned.append({"metric": c["metric"], "op": c["op"], "threshold": t})
                        continue
                    n = c["out_of"]
                    if (isinstance(n, bool) or not isinstance(n, (int, float)) or not -1e6 <= n <= 1e6
                            or not math.isfinite(n) or n <= 0):
                        raise StepError(f"{label}: out_of must be a number above 0 (the 20 in '18 of the 20')")
                    if t < 0 or t > n:
                        raise StepError(f"{label}: the count {t} can't be more than out_of {n}, or below 0")
                    unit = units.get(c["metric"], "")
                    if unit == "%":
                        converted = round(100 * t / n, 4)
                    elif "0-1" in unit or unit in ("fraction", "share", "ratio"):
                        converted = round(t / n, 4)
                    else:
                        raise StepError(f"{label}: '{c['metric']}' is measured in '{unit}', so a count out of {n} can't be "
                                        "turned into its unit; give the threshold in the metric's own unit as the leader said it")
                    cleaned.append({"metric": c["metric"], "op": c["op"], "threshold": converted, "count": t, "out_of": n})
                else:
                    raise StepError(f"{label}: each condition is {{metric, op, threshold}}, {{metric, op, threshold, out_of}} or {{event}}")
            quote = r.get("quote")
            quotes = [quote] if isinstance(quote, str) else quote
            if (not isinstance(quotes, list) or not 1 <= len(quotes) <= 3
                    or not all(isinstance(q, str) and len(q) <= 400 and is_grounded(q, leader_texts) for q in quotes)):
                raise StepError(f"{label}: each rule needs a quote of at least {MIN_QUOTE_WORDS} words the leader said "
                                "that states it, or a list of up to 3 such quotes when the leader gave the numbers "
                                "in different answers")
            stated = set().union(*(_numbers_stated(q) for q in quotes))
            unstated = [c["threshold"] for c in cleaned if "threshold" in c and "out_of" not in c
                        and float(c["threshold"]) not in stated]
            unstated += [x for c in cleaned if "out_of" in c for x in (c["count"], c["out_of"]) if float(x) not in stated]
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
            return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v) and abs(v) <= 1e6 and not _too_small(v)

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
                                                  [t["text"] for t in s["turns"] if t["speaker"] == "leader"],
                                                  self._units(s))
            clean_gates.append(clean_gate)
        if sim is not None and any(a["week"] >= b["week"] for a, b in zip(clean_gates, clean_gates[1:])):
            raise StepError("list the gates in order of week, one gate per week")
        pilot = {"weeks": weeks, "metrics": clean_metrics, "gates": clean_gates}
        if sim is not None:
            pilot["weekly"] = pilot_sim.weekly_values(sim, metric_ids, weeks)
        s["pilot"] = pilot
        plan = self.pilot_plan(s)
        pilot["plan_digest"] = plan_digest(plan)
        s["stage"] = "pilot_proposed"
        self._save(s)
        log.append("pilot_proposed", role, pilot)
        reply = {"stage": "pilot_proposed", "pilot_plan": plan, "plan_digest": pilot["plan_digest"],
                 "next": "This is a proposal, not a pilot yet. The leader has to confirm it with confirm_pilot (or reject it, "
                         "with a note saying what doesn't match). The orchestrator relays the whole plan to the leader and "
                         "tells you the result; wait for that. You can't record a gate before the leader confirms. The leader quotes "
                         "the plan_digest when answering, so the answer is tied to this exact plan."}
        if sim is not None:
            reply["simulated"] = True   # the first gate's results come once the leader confirms
        return reply

    def pilot_plan(self, s: dict) -> dict:
        """The pilot plan as the leader has to see it, word for word: the weeks, each metric with its unit, baseline
        and target, and each gate's widen, fix and stop text with its structured rules and their quotes. The
        simulated weekly values are left out: they are not part of the plan."""
        p = s["pilot"]
        units = self._units(s)
        return {"weeks": p["weeks"],
                "metrics": [m | ({"unit": units[m["metric"]]} if units.get(m["metric"]) else {}) for m in p["metrics"]],
                "gates": p["gates"]}

    @_locked
    def confirm_pilot(self, session_id: str, token: str, decision: str, plan_digest: str,
                      note: str | None = None) -> dict:
        """The leader confirms or rejects the pilot plan the interviewer proposed. Only the leader can. The
        plan_digest (shown with the plan) must match the pending plan, so the answer is about that exact plan. On
        'confirm' the pilot starts; on 'reject' the proposal is cleared and the interviewer proposes again.
        A note is optional when confirming, and needed when rejecting (say what doesn't match)."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "leader", ("pilot_proposed",), "confirm the pilot plan")
        if decision not in ("confirm", "reject"):
            raise StepError("decision must be 'confirm' or 'reject'")
        if not isinstance(plan_digest, str) or not hmac.compare_digest(plan_digest.encode(), (s["pilot"].get("plan_digest") or "").encode()):
            raise StepError("the plan_digest doesn't match the pilot plan waiting for the leader; "
                            "use the plan_digest shown with that plan")
        if note is not None and (not isinstance(note, str) or note.strip()):
            note = _text(note, "note", 400)
        else:
            note = None
        if decision == "reject" and note is None:
            raise StepError("say in the note what in the plan doesn't match")
        data = {"plan_digest": plan_digest} | ({"note": note} if note else {})
        if decision == "reject":
            s["pilot"], s["stage"] = None, "signed_off"
            self._save(s)
            log.append("pilot_rejected", role, data)
            return {"stage": "signed_off", "decision": "reject",
                    "next": "The plan is cleared. The interviewer proposes the pilot again (build_pilot); tell it what the leader said was wrong."}
        p = s["pilot"]
        p["confirmed_by_leader"] = True
        if note:
            p["leader_note"] = note
        if "weekly" in p:
            p |= {"gate_index": 0, "decisions": [], "lessons": None}
        s["stage"] = "piloted"
        self._save(s)
        log.append("pilot_confirmed", role, data)
        if "weekly" not in p:
            return {"stage": "piloted", "decision": "confirm", "next": "The interviewer exports the plan."}
        gate = self._gate_brief(s)
        return {"stage": "piloted", "decision": "confirm", "simulated": True, "next_gate": gate,
                "next": f"The pilot has simulated results. The orchestrator gives the interviewer next_gate; it applies the leader's "
                        f"rules to it and records the week {p['gates'][0]['week']} decision with record_gate."}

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
        return len(done) == len(pilot["gates"]) or bool(done and done[-1]["signed_decision"] == "stop")

    def _gate_brief(self, s: dict) -> dict | None:
        """The results the interviewer sees before deciding the next gate: each metric week by week up to
        the gate, and the events so far. Computed by the server; the decision is left to the interviewer."""
        p = s["pilot"]
        if "weekly" not in p or self._finished(p):
            return None
        sim = self._sim(s)
        gate = p["gates"][p["gate_index"]]
        ids = [m["metric"] for m in p["metrics"]]
        taken = [(d["week"], d["signed_decision"]) for d in p["decisions"]]
        result = pilot_sim.decide_gate(sim, gate["rules"], ids, p["weeks"], gate["week"], taken)
        units = self._units(s)
        return {"week": gate["week"], "results_to_date": result["values"],
                "units": {m: units.get(m, "") for m in ids}, "events_so_far": result["events"],
                "your_rules": gate["rules"]}

    @_locked
    def record_gate(self, session_id: str, token: str, decision: str, reason: str) -> dict:
        """Propose the decision at the next gate of a simulated pilot. The pilot's numbers and the leader's
        own rules fix the decision; a different one is refused with the numbers, and must be adopted.
        The gate is not decided until the leader signs it (sign_gate)."""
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
        if p.get("pending_gate"):
            raise StepError(f"the leader has to sign the week {p['pending_gate']['week']} gate (sign_gate) "
                            "before the next one can be proposed")
        reason = _text(reason, "reason", 400)
        sim = self._sim(s)
        i = p["gate_index"]
        gate = p["gates"][i]
        week = gate["week"]
        ids = [m["metric"] for m in p["metrics"]]
        taken = [(d["week"], d["signed_decision"]) for d in p["decisions"]]
        result = pilot_sim.decide_gate(sim, gate["rules"], ids, p["weeks"], week, taken)
        data = {"gate": i, "week": week, "values": result["values"], "events": result["events"],
                "computed": result["decision"], "decision": decision, "reason": reason}
        units = self._units(s)
        line = pilot_sim.summary_line(data | {"decision": result["decision"]}, units)
        if decision != result["decision"]:
            note = f" (a stop event happened: {', '.join(result['stop_events'])})" if result["stop_events"] else ""
            raise StepError(f"the pilot results give '{result['decision']}' at the week {week} gate, not '{decision}'{note}. "
                            f"{line}. Record '{result['decision']}'; the pilot data comes from the server.")
        p["pending_gate"] = data
        s["stage"] = "gates"
        self._save(s)
        log.append("gate_proposed", role, data)
        return {"gate": i, "week": week, "decision": decision, "summary": line,
                "gate_summaries": [pilot_sim.summary_line(d | {"decision": d["signed_decision"]}, units) for d in p["decisions"]],
                "next": "This is a proposal. The leader signs the gate with sign_gate; the orchestrator relays the summary "
                        "to the leader and tells you what was signed."}

    @_locked
    def sign_gate(self, session_id: str, token: str, decision: str, note: str) -> dict:
        """The leader signs the gate the interviewer proposed: the computed decision, or a more cautious one
        (widen, then fix, then stop). A stop forced by a stop event can't be changed. The signed decision is
        final: the pilot carries on from it."""
        s, log = self._load(session_id)
        role = self._role(s, token)
        self._require(s, role, "leader", ("piloted", "gates"), "sign a gate")
        p = s["pilot"]
        if "weekly" not in p:
            raise StepError("this pilot has no simulated results; there is no gate to sign")
        pending = p.get("pending_gate")
        if not pending:
            raise StepError("no gate is waiting for a signature; the interviewer proposes one with record_gate")
        if decision not in pilot_sim.DECISIONS:
            raise StepError(f"decision must be one of {', '.join(pilot_sim.DECISIONS)}")
        note = _text(note, "note", 400)
        sim = self._sim(s)
        i, week = pending["gate"], pending["week"]
        ids = [m["metric"] for m in p["metrics"]]
        taken = [(d["week"], d["signed_decision"]) for d in p["decisions"]]
        forced = pilot_sim.decide_gate(sim, p["gates"][i]["rules"], ids, p["weeks"], week, taken)["stop_events"]
        if forced and decision != "stop":
            raise StepError(f"a stop event happened ({', '.join(forced)}), so the week {week} gate is a stop; "
                            "that can't be changed")
        if CAUTION[decision] < CAUTION[pending["computed"]]:
            raise StepError(f"the pilot results give '{pending['computed']}' at the week {week} gate. Sign that or "
                            f"something more cautious (widen, then fix, then stop), not '{decision}'.")
        horizon = p["gates"][i + 1]["week"] if i + 1 < len(p["gates"]) else p["weeks"]
        data = pending | {"signed_decision": decision, "signed_note": note,
                          "alternatives": pilot_sim.alternatives(sim, ids, p["weeks"], week, taken, horizon)}
        del p["pending_gate"]
        p["decisions"].append(data)
        p["gate_index"] = i + 1
        s["stage"] = "gates"
        self._save(s)
        log.append("gate_signed", role, data)
        units = self._units(s)
        nxt = ("The interviewer records the three lessons with record_lessons." if self._finished(p) else
               f"The interviewer proposes the next gate (week {p['gates'][i + 1]['week']}) with record_gate.")
        return {"gate": i, "week": week, "signed": decision,
                "summary": pilot_sim.summary_line(data | {"decision": decision}, units),
                "gate_summaries": [pilot_sim.summary_line(d | {"decision": d["signed_decision"]}, units) for d in p["decisions"]],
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
            raise StepError("decide every gate (record_gate, then the leader's sign_gate) before recording the lessons")
        if not isinstance(lessons, list) or len(lessons) != 3:
            raise StepError("give exactly 3 lessons")
        units = self._units(s)
        gate_lines = [pilot_sim.summary_line(d | {"decision": d["signed_decision"]}, units) for d in p["decisions"]]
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
            raise StepError("the leader approved the plan, so build the pilot before exporting (and the leader has to confirm it)")
        if s["stage"] == "pilot_proposed":
            raise StepError("the leader has to confirm the pilot plan (confirm_pilot) before you can export")
        if s["stage"] in ("gates", "piloted") and s["pilot"] and "weekly" in s["pilot"]:
            raise StepError("this pilot has simulated results: record each gate (the leader signs it) and then the three lessons before exporting")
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
        if s["stage"] in ("piloted", "gates", "lessons_done") and not (run.get("pilot") or {}).get("confirmed_by_leader"):
            raise StepError("the audit log has no leader confirmation of the pilot plan")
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
        try:
            key = self.key or key_for_log(events)   # the HMAC secret, loaded only now and only for an HMAC parent
        except RuntimeError as exc:
            raise StepError(f"the parent's audit log can't be checked: {exc}") from None
        problems = verify(events, key, expected_head)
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
        if any(e["event"] in ("challenge_proposed", "challenge_resolved") and e["data"]["id"] == challenge_id
               for e in events[:cut + 1]):
            raise StepError("that challenge was already resolved before the interviewer put it to the leader")
        tokens = {"interviewer": secrets.token_urlsafe(24), "leader": secrets.token_urlsafe(24)}
        sid = secrets.token_hex(8)
        while (self.dir / sid).exists():
            sid = secrets.token_hex(8)
        scheme = log_scheme(events)
        forked = {**parent, "parent_scheme": scheme} | ({"parent_key_id": events[0]["data"].get("key_id")} if scheme == "ed25519" else {})
        forked = {**forked, "parent_head": events[-1]["hash"], "cut_seq": events[cut]["seq"],
                  "challenge_id": challenge_id}
        if choices is not None:
            if not isinstance(choices, str) or not CHOICES.match(choices):
                raise StepError("choices must look like <branch point>~<option>, joined with +")
            self._check_choices(path, events, raised, choices)
            forked["choices"] = choices   # signed into the log, so a fork's file name can be checked against it
        (self.dir / sid).mkdir()
        try:
            log = AuditLog(self.dir / sid / "audit.jsonl", self.key, self.signer)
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
