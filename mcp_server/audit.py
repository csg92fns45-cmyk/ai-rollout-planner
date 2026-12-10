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


def run_from(events: list[dict]) -> dict:
    """The full run (conversation, challenges, scorecards), rebuilt only from audit events."""
    start = next((e for e in events if e["event"] == "session_started"), None)
    if start is None:
        raise ValueError("the audit log has no session_started event")
    start = start["data"]
    challenges, cards = {}, {}
    for e in events:
        d = e["data"]
        if e["event"] == "challenge_raised":
            challenges[d["id"]] = {k: d[k] for k in ("challenger", "dimension", "quote", "text")} | {"status": "open"}
        elif e["event"] == "challenge_resolved":
            challenges[d["id"]]["status"] = d["status"]
        elif e["event"] == "scored":
            cards[d["stage"]] = {"scores": d["card"], "verdict": d["verdict"]}
    return {"scenario_id": start["scenario_id"], "model": start["model"], "prompt_version": start["prompt_version"],
            "code_fingerprint": start.get("code_fingerprint", ""),
            "transcript": transcript_from(events), "challenges": [challenges[i] for i in sorted(challenges)],
            "initial": cards.get("initial"), "final": cards.get("final")}
