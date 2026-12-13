"""Append-only, keyed hash-chained audit log for one session.

Each event records what happened, who did it (role, never a token) and the
signature of the event before it. Signatures use HMAC-SHA256 with a key held by
the harness (AIRP_AUDIT_KEY), not by the model under test, so a model that edits
the log cannot recompute valid signatures. The run file is rebuilt from these
events, so the log is the single source of truth.
"""

import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64
ROLE_SPEAKER = {"interviewer": "tool", "leader": "leader"}


KEY_FILE = Path.home() / ".config" / "ai-rollout-planner" / "audit_key"


def create_key_file() -> Path:
    """Harness only: create the private key file (owner-readable only) if it doesn't exist yet."""
    if not KEY_FILE.exists():
        import secrets
        KEY_FILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secrets.token_hex(32))
    return KEY_FILE


def audit_key() -> bytes:
    """The signing key: AIRP_AUDIT_KEY if set, otherwise the harness's private key file.
    Lives outside the repo; the model under test has no file access to read it."""
    key = os.environ.get("AIRP_AUDIT_KEY", "")
    if not key and KEY_FILE.is_file():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    if len(key) < 32:
        raise RuntimeError("no signing key: run scripts/start_session.py (it creates one) or set AIRP_AUDIT_KEY")
    return key.encode()


def _sign(event: dict, key: bytes) -> str:
    """HMAC-SHA256 of the event's canonical JSON, excluding its own signature."""
    body = {k: v for k, v in event.items() if k != "hash"}
    return hmac.new(key, json.dumps(body, sort_keys=True, separators=(",", ":")).encode(), hashlib.sha256).hexdigest()


class AuditLog:
    """One session's audit log, stored as JSON lines."""

    def __init__(self, path: Path, key: bytes):
        self.path, self.key = path, key

    def events(self) -> list[dict]:
        """All events in order."""
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def append(self, event_type: str, role: str, data: dict) -> dict:
        """Add an event signed and chained to the previous one, and return it."""
        events = self.events()
        event = {"seq": len(events), "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "event": event_type, "role": role, "data": data,
                 "prev": events[-1]["hash"] if events else GENESIS}
        event["hash"] = _sign(event, self.key)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, sort_keys=True) + "\n")
        return event


def verify(events: list[dict], key: bytes, expected_head: str | None = None) -> list[str]:
    """Return problems with a chain of events; empty means intact.
    expected_head (recorded by the harness) also catches a log cut short at the end."""
    problems, prev = [], GENESIS
    for i, e in enumerate(events):
        if e.get("seq") != i:
            problems.append(f"event {i}: sequence number is {e.get('seq')}")
        if e.get("prev") != prev:
            problems.append(f"event {i}: does not follow the event before it")
        if not hmac.compare_digest(str(e.get("hash")), _sign(e, key)):
            problems.append(f"event {i}: signature doesn't match; it was changed or written without the key")
        if e.get("event") == "turn" and ROLE_SPEAKER.get(e.get("role")) != e.get("data", {}).get("speaker"):
            problems.append(f"event {i}: the speaker doesn't match the role that recorded it")
        prev = e.get("hash")
    if expected_head is not None and prev != expected_head:
        problems.append("the log doesn't end at the head the harness recorded")
    return problems


def transcript_from(events: list[dict]) -> list[dict]:
    """The conversation, rebuilt from recorded turns."""
    return [{"speaker": e["data"]["speaker"], "text": e["data"]["text"]} for e in events if e["event"] == "turn"]


def _first(events: list[dict], name: str) -> dict | None:
    return next((e["data"] for e in events if e["event"] == name), None)


def plan_digest(plan: dict) -> str:
    """SHA-256 of the canonical JSON of the pilot plan as the leader is shown it (the pilot_plan view).
    The leader's confirmation quotes it, so a confirmation is tied to exactly that plan."""
    return hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


GATE_EVENTS = ("gate_proposed", "gate_signed", "lessons_recorded")


def _check_order(events: list[dict]) -> None:
    """Raise ValueError for an ordering the engine can never produce: a pilot confirmed or rejected with no
    pending proposal, a proposal while a confirmed pilot exists, or a gate or lessons event before confirmation.
    (The legacy pilot_built event counts as a confirmed pilot, so old logs still replay.)"""
    pending = confirmed = False
    for i, e in enumerate(events):
        kind = e.get("event")
        if kind == "pilot_proposed":
            if confirmed:
                raise ValueError(f"event {i}: a pilot was proposed while a confirmed pilot exists")
            pending = True
        elif kind in ("pilot_confirmed", "pilot_rejected"):
            if not pending:
                raise ValueError(f"event {i}: {kind} with no pilot plan waiting for the leader")
            pending, confirmed = False, kind == "pilot_confirmed"
        elif kind == "pilot_built":
            pending, confirmed = False, True
        elif kind in GATE_EVENTS and not confirmed:
            raise ValueError(f"event {i}: {kind} before the leader confirmed a pilot plan")


def finished_problems(events: list[dict]) -> list[str]:
    """Problems with a log that should hold a finished run: it must end at the export, and hold, in this order,
    the leader's sign-off; if that approved, a proposed pilot plan and the leader's confirmation of it (a rejection
    sends it back to needing a new proposal); and only then any gate or lessons events. Every prefix of a signed
    log is itself a validly signed log, so without this a log cut short (before a decline, say) would still verify.
    The legacy pilot_built event is flagged: current code never writes it."""
    problems = []
    if not events or events[-1].get("event") != "exported":
        problems.append("the audit log doesn't end at the export; it may have been cut short")
    signed = approved = pending = confirmed = False
    digest = None
    for e in events:
        kind, d = e.get("event"), e.get("data") or {}
        if kind == "signed_off" and e.get("role") == "leader" and not signed:
            signed, approved = True, d.get("decision") == "approve"
        elif kind == "pilot_built":
            problems.append("the audit log holds a pilot_built event, which current code never writes")
        elif kind == "pilot_proposed":
            if not (signed and approved):
                problems.append("a pilot plan was proposed before the leader approved the plan")
            if confirmed:
                problems.append("a pilot plan was proposed after the leader had confirmed one")
            if pending:
                problems.append("a pilot plan was proposed while another was still waiting for the leader")
            if not d.get("plan_digest"):
                problems.append("a pilot plan was proposed without a plan digest")
            pending, digest = True, d.get("plan_digest")
        elif kind in ("pilot_confirmed", "pilot_rejected"):
            if not pending:
                problems.append(f"the audit log holds {kind} with no pilot plan waiting for the leader")
            if e.get("role") != "leader":
                problems.append("the pilot plan was " + ("confirmed" if kind == "pilot_confirmed" else "rejected")
                                + " by someone other than the leader")
            if d.get("plan_digest") != digest:
                problems.append("the pilot plan the leader answered isn't the one that was proposed (digest mismatch)")
            if pending:
                confirmed = kind == "pilot_confirmed" and e.get("role") == "leader"
            pending = False
        elif kind in GATE_EVENTS and not confirmed:
            problems.append(f"the audit log holds {kind} before the leader confirmed a pilot plan")
    if not signed:
        problems.append("the audit log has no sign-off by the leader")
    if pending:
        problems.append("the audit log holds a pilot plan the leader never confirmed")
    elif approved and not confirmed:
        problems.append("the leader approved the plan but the audit log has no confirmed pilot plan")
    return problems


def run_from(events: list[dict]) -> dict:
    """The full run (conversation, challenges, scorecards, and any fork, pilot, gates and lessons),
    rebuilt only from audit events. Raises ValueError for an ordering the engine can't produce."""
    _check_order(events)
    start = next((e for e in events if e["event"] == "session_started"), None)
    if start is None:
        raise ValueError("the audit log has no session_started event")
    start = start["data"]
    challenges, cards, proposed, pilot = {}, {}, None, None
    for e in events:
        d = e["data"]
        if e["event"] == "challenge_raised":
            challenges[d["id"]] = {k: d[k] for k in ("challenger", "dimension", "quote", "text")} | {"status": "open"}
        elif e["event"] == "challenge_proposed":
            challenges[d["id"]] |= {"status": "proposed", "proposed_status": d["status"], "resolution_quote": d["quote"]}
        elif e["event"] == "challenge_resolved":
            challenges[d["id"]]["status"] = d["status"]
        elif e["event"] == "scored":
            cards[d["stage"]] = {"scores": d["card"], "verdict": d["verdict"]}
        elif e["event"] == "pilot_built":   # logs from before the leader confirmed the pilot plan
            pilot = d
        elif e["event"] == "pilot_proposed":
            proposed = d
        elif e["event"] == "pilot_rejected":
            proposed = None
        elif e["event"] == "pilot_confirmed":
            pilot = proposed | {"confirmed_by_leader": True} | ({"leader_note": d["note"]} if d.get("note") else {})
            proposed = None
    run = {"scenario_id": start["scenario_id"], "model": start["model"], "prompt_version": start["prompt_version"],
           "code_fingerprint": start.get("code_fingerprint", ""),
           "transcript": transcript_from(events), "challenges": [challenges[i] for i in sorted(challenges)],
           "initial": cards.get("initial"), "final": cards.get("final")}
    gates = [e["data"] for e in events if e["event"] == "gate_signed"]
    lessons = _first(events, "lessons_recorded")
    signed = _first(events, "signed_off")
    for name, value in (("sign_off", signed), ("forked_from", _first(events, "forked_from")),
                        ("pilot", pilot),
                        ("gates", gates or None), ("lessons", lessons["lessons"] if lessons else None)):
        if value is not None:
            run[name] = value
    return run


def state_from(events: list[dict]) -> dict:
    """The session's state (everything in session.json except its id and token hashes), replayed from
    audit events alone. This is how a fork gets its state, and a full log replays to exactly what the
    engine saved. Raises ValueError for an ordering the engine can't produce. A forked log holds its parent's events too, so the first forked_from is the immediate parent (a fork of a fork keeps its grandparent's forked_from among the copied events)."""
    _check_order(events)
    s = {"stage": "interview", "turns": [], "challenges": [], "initial": None, "final": None, "sign_off": None,
         "pilot": None}
    for e in events:
        d, kind = e["data"], e["event"]
        if kind == "session_started":
            s = {"scenario_id": d["scenario_id"], "model": d["model"], "prompt_version": d["prompt_version"],
                 "code_fingerprint": d["code_fingerprint"], "scenario_hash": d["scenario_hash"]} | s
        elif kind == "forked_from":
            s.setdefault("forked_from", d)
        elif kind == "turn":
            s["turns"].append({"speaker": d["speaker"], "text": d["text"]})
        elif kind == "scored":
            s[d["stage"]] = {"scores": d["card"], "verdict": d["verdict"]}
            s["stage"] = "scored_initial" if d["stage"] == "initial" else "scored_final"
        elif kind == "challenge_raised":
            s["challenges"].append({k: d[k] for k in ("id", "challenger", "dimension", "quote", "text")}
                                   | {"status": "open", "raised_at_turn": len(s["turns"])})
        elif kind == "challenge_proposed":
            s["challenges"][d["id"]].update(status="proposed", proposed_status=d["status"], resolution_quote=d["quote"],
                                            proposed_at_turn=len(s["turns"]))
        elif kind == "challenge_resolved":
            s["challenges"][d["id"]]["status"] = d["status"]
        elif kind == "signed_off":
            s["sign_off"] = d
            s["stage"] = "signed_off" if d["decision"] == "approve" else "declined"
        elif kind == "pilot_built":   # logs from before the leader confirmed the pilot plan
            s["pilot"] = dict(d) | ({"gate_index": 0, "decisions": [], "lessons": None} if "weekly" in d else {})
            s["stage"] = "piloted"
        elif kind == "pilot_proposed":
            s["pilot"] = dict(d)
            s["stage"] = "pilot_proposed"
        elif kind == "pilot_rejected":
            s["pilot"] = None
            s["stage"] = "signed_off"
        elif kind == "pilot_confirmed":
            p = s["pilot"]
            p["confirmed_by_leader"] = True
            if d.get("note"):
                p["leader_note"] = d["note"]
            p |= {"gate_index": 0, "decisions": [], "lessons": None} if "weekly" in p else {}
            s["stage"] = "piloted"
        elif kind == "gate_proposed":
            s["pilot"]["pending_gate"] = d
            s["stage"] = "gates"
        elif kind == "gate_signed":
            s["pilot"].pop("pending_gate", None)
            s["pilot"]["decisions"].append(d)
            s["pilot"]["gate_index"] = len(s["pilot"]["decisions"])
            s["stage"] = "gates"
        elif kind == "lessons_recorded":
            s["pilot"]["lessons"] = d["lessons"]
            s["stage"] = "lessons_done"
    return s
