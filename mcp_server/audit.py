"""Append-only, signed, hash-chained audit log for one session.

Each event records what happened, who did it (role, never a token) and the
signature of the event before it. A log is signed in one of two ways, and says
which in its first event (session_started, "signing"):

- HMAC (the original way, and still the default): HMAC-SHA256 with a secret key held by the harness
  (AIRP_AUDIT_KEY), not by the model under test. Only someone with the secret can check it.
- Ed25519 (when the harness has AIRP_SIGNING_KEY): each event's "hash" is the SHA-256 of its canonical
  JSON and its "sig" is an Ed25519 signature of "airp-audit-v1:" followed by that hash. Anyone can check it with the public key
  listed in keys/audit-public-keys.json, with no secret.

Either way a model that edits the log cannot recompute valid signatures. The run file is rebuilt from
these events, so the log is the single source of truth.
"""

import base64
import binascii
import hashlib
import hmac
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

GENESIS = "0" * 64
ED25519 = "ed25519"
SIG_DOMAIN = b"airp-audit-v1:"   # signed in front of the hash, so these signatures can't mean anything else
MAX_SAFE_INT = 2 ** 53           # JavaScript numbers hold integers exactly only below this
PUBLIC_KEYS_FILE = Path(__file__).resolve().parent.parent / "keys" / "audit-public-keys.json"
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


def _plain(value, where: str = "the event"):
    """A copy of value that Python and a browser (JSON.stringify) write identically, or ValueError. An integral
    float becomes an int; any other float must be finite and between 1e-4 and 1e16 in size, where both write the
    shortest round-trip decimal the same way; an int must be below 2**53; object keys must be ASCII."""
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        if abs(value) >= MAX_SAFE_INT:
            raise ValueError(f"{where} holds a whole number too large to write the same way in a browser")
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{where} holds a number that isn't finite")
        if value == int(value):
            if abs(value) >= MAX_SAFE_INT:
                raise ValueError(f"{where} holds a whole number too large to write the same way in a browser")
            return int(value)
        if not 1e-4 <= abs(value) < 1e16:
            raise ValueError(f"{where} holds the number {value!r}, too small or large to write the same way in a browser")
        return value
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if not isinstance(k, str) or not k.isascii():
                raise ValueError(f"{where} has a key that isn't plain ASCII text")
            out[k] = _plain(v, where)
        return out
    if isinstance(value, (list, tuple)):
        return [_plain(v, where) for v in value]
    raise ValueError(f"{where} holds a value that isn't JSON")


def canonical(body: dict) -> bytes:
    """The exact bytes an Ed25519 event hash is taken over; a browser reproduces them with JSON.stringify
    (see tests/fixtures/canonical_vectors.json): keys sorted, no spaces, every non-ASCII character a lowercase
    \\uXXXX escape, an integral float written as an int. Raises ValueError for a body a browser couldn't match."""
    return json.dumps(_plain(body), sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def event_hash(event: dict) -> str:
    """Ed25519 logs: SHA-256 hex of the canonical event without its own hash and sig."""
    return hashlib.sha256(canonical({k: v for k, v in event.items() if k not in ("hash", "sig")})).hexdigest()


def signed_message(event_hash_hex: str) -> bytes:
    """What the Ed25519 signature covers: the domain tag, then the hash as text."""
    return SIG_DOMAIN + event_hash_hex.encode("ascii", "replace")


def key_id_of(public_key: Ed25519PublicKey) -> str:
    """The SHA-256 hex (all 64 characters) of the raw 32-byte public key."""
    raw = public_key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return hashlib.sha256(raw).hexdigest()


def signing_key() -> Ed25519PrivateKey | None:
    """The Ed25519 private key from AIRP_SIGNING_KEY (base64 of the 32-byte seed), or None if it isn't set."""
    value = os.environ.get("AIRP_SIGNING_KEY", "").strip()
    if not value:
        return None
    try:
        return Ed25519PrivateKey.from_private_bytes(base64.b64decode(value, validate=True))
    except (ValueError, binascii.Error):
        raise RuntimeError("AIRP_SIGNING_KEY is not the base64 of a 32-byte Ed25519 seed") from None


def log_scheme(events: list[dict]) -> str:
    """'ed25519' or 'hmac', as the log's first event (session_started) records it."""
    first = events[0] if events else {}
    if not isinstance(first, dict):
        return "hmac"
    data = first.get("data") if first.get("event") == "session_started" else None
    return ED25519 if isinstance(data, dict) and data.get("signing") == ED25519 else "hmac"


def _check_require(require_scheme: str | None) -> None:
    if require_scheme not in (None, ED25519):
        raise ValueError("require_scheme must be None or 'ed25519'")


REFUSE_HMAC = ("this log is signed with the shared audit key, not a public key, and a public-key signature "
               "is required here")


def key_for_log(events: list[dict], require_scheme: str | None = None) -> bytes:
    """The key verify() needs for this log: the HMAC secret for an HMAC log (raises RuntimeError if there is
    none), nothing at all for an Ed25519 log, which is checked with the public key. With
    require_scheme='ed25519' an HMAC log is refused (RuntimeError) and the secret is never loaded."""
    _check_require(require_scheme)
    if log_scheme(events) == ED25519:
        return b""
    if require_scheme == ED25519:
        raise RuntimeError(REFUSE_HMAC)
    return audit_key()


def load_public_keys(path: Path | None = None) -> list[dict]:
    """The committed list of public keys. A missing file is an empty list."""
    path = Path(path or PUBLIC_KEYS_FILE)
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path.name} must hold a list of keys")
    return data


def _public_key(entry: dict) -> Ed25519PublicKey | None:
    """The key an entry lists, or None if the entry is malformed or its key_id doesn't match its key."""
    try:
        raw = base64.b64decode(entry["public_key_b64"], validate=True)
        key = Ed25519PublicKey.from_public_bytes(raw)
    except (KeyError, TypeError, ValueError, binascii.Error):
        return None
    return key if entry.get("alg") == ED25519 and key_id_of(key) == entry.get("key_id") else None


class AuditLog:
    """One session's audit log, stored as JSON lines.

    key is the HMAC secret (may be None if the harness only holds an Ed25519 signing key). signer is the
    Ed25519 private key. A new log is Ed25519 if there is a signer, otherwise HMAC; an existing log keeps
    the scheme it began with."""

    def __init__(self, path: Path, key: bytes | None, signer: Ed25519PrivateKey | None = None):
        self.path, self.key, self.signer = path, key, signer

    def events(self) -> list[dict]:
        """All events in order."""
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def append(self, event_type: str, role: str, data: dict) -> dict:
        """Add an event signed and chained to the previous one, and return it."""
        events = self.events()
        scheme = log_scheme(events) if events else (ED25519 if self.signer else "hmac")
        if event_type == "session_started" and not events:
            data = {k: v for k, v in data.items() if k not in ("signing", "key_id")}   # a fork signs as itself
            if scheme == ED25519:
                data |= {"signing": ED25519, "key_id": key_id_of(self.signer.public_key())}
        event = {"seq": len(events), "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "event": event_type, "role": role, "data": data,
                 "prev": events[-1]["hash"] if events else GENESIS}
        if scheme == ED25519:
            if self.signer is None:
                raise RuntimeError("this log is signed with Ed25519: set AIRP_SIGNING_KEY to add to it")
            if events[:1] and events[0]["data"].get("key_id") != key_id_of(self.signer.public_key()):
                raise RuntimeError("AIRP_SIGNING_KEY is not the key this log was started with")
            event["hash"] = event_hash(event)
            event["sig"] = base64.b64encode(self.signer.sign(signed_message(event["hash"]))).decode("ascii")
        else:
            if not self.key:
                raise RuntimeError("this log is signed with the audit key: set AIRP_AUDIT_KEY to add to it")
            event["hash"] = _sign(event, self.key)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, sort_keys=True) + "\n")
        return event


def _data(e: dict) -> dict:
    d = e.get("data")
    return d if isinstance(d, dict) else {}


def _chain_problems(i: int, e: dict, prev) -> list[str]:
    problems = []
    if e.get("seq") != i:
        problems.append(f"event {i}: sequence number is {e.get('seq')}")
    if e.get("prev") != prev:
        problems.append(f"event {i}: does not follow the event before it")
    return problems


def _speaker_problems(i: int, e: dict) -> list[str]:
    if e.get("event") == "turn" and ROLE_SPEAKER.get(e.get("role")) != _data(e).get("speaker"):
        return [f"event {i}: the speaker doesn't match the role that recorded it"]
    return []


def verify_public(events: list[dict], expected_head: str | None = None,
                  public_keys: list[dict] | None = None) -> list[str]:
    """Problems with an Ed25519 log, checked with public keys only (no secret); empty means intact.
    public_keys defaults to keys/audit-public-keys.json. Refuses a log whose key_id isn't listed."""
    if log_scheme(events) != ED25519:
        return ["this log isn't signed with a public key; it needs the audit key to check"]
    key_id = _data(events[0]).get("key_id")
    listed = [k for k in (load_public_keys() if public_keys is None else public_keys)
              if isinstance(k, dict) and k.get("key_id") == key_id]
    public = next((p for p in map(_public_key, listed) if p is not None), None)
    if public is None:
        return [f"the log was signed with key {key_id}, which isn't in the list of public keys"]
    problems, prev = [], GENESIS
    for i, e in enumerate(events):
        if not isinstance(e, dict):
            problems.append(f"event {i}: isn't an event")
            prev = None
            continue
        if "data" in e and not isinstance(e["data"], dict):
            problems.append(f"event {i}: its data isn't an object")
        problems += _chain_problems(i, e, prev)
        if _data(e).get("key_id", key_id) != key_id and e.get("event") == "session_started":
            problems.append(f"event {i}: names a different signing key")
        h = e.get("hash")
        try:
            right = isinstance(h, str) and hmac.compare_digest(h.encode("utf-8"), event_hash(e).encode("ascii"))
        except (ValueError, TypeError, OverflowError) as exc:
            right = False
            problems.append(f"event {i}: can't be hashed the way a browser would ({str(exc)[:100]})")
        if not right:
            problems.append(f"event {i}: hash doesn't match the event; it was changed")
        sig = e.get("sig")
        if not isinstance(sig, str):
            problems.append(f"event {i}: has no signature")
        else:
            try:
                public.verify(base64.b64decode(sig, validate=True), signed_message(str(h)))
            except (InvalidSignature, ValueError, binascii.Error):
                problems.append(f"event {i}: signature is not valid for the listed public key")
        problems += _speaker_problems(i, e)
        prev = h
    if expected_head is not None and prev != expected_head:
        problems.append("the log doesn't end at the head the harness recorded")
    return problems


def verify(events: list[dict], key: bytes | None, expected_head: str | None = None,
           public_keys: list[dict] | None = None, require_scheme: str | None = None) -> list[str]:
    """Return problems with a chain of events; empty means intact. An Ed25519 log is checked against the
    listed public key (key is not used); an HMAC log against the secret key.
    expected_head (recorded by the harness) also catches a log cut short at the end.
    require_scheme='ed25519' refuses an HMAC log outright (it can't be checked by anyone without the secret)."""
    _check_require(require_scheme)
    if log_scheme(events) == ED25519:
        return verify_public(events, expected_head, public_keys)
    if require_scheme == ED25519:
        return [REFUSE_HMAC]
    if not key:
        return ["this log is signed with the audit key, and no AIRP_AUDIT_KEY is set to check it"]
    problems, prev = [], GENESIS
    for i, e in enumerate(events):
        if not isinstance(e, dict):
            problems.append(f"event {i}: isn't an event")
            prev = None
            continue
        problems += _chain_problems(i, e, prev)
        if not hmac.compare_digest(str(e.get("hash")).encode("utf-8"), _sign(e, key).encode("ascii")):
            problems.append(f"event {i}: signature doesn't match; it was changed or written without the key")
        problems += _speaker_problems(i, e)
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
    if not events or not isinstance(events[-1], dict) or events[-1].get("event") != "exported":
        problems.append("the audit log doesn't end at the export; it may have been cut short")
    signed = approved = pending = confirmed = False
    digest = None
    for i, e in enumerate(events):
        if not isinstance(e, dict) or ("data" in e and not isinstance(e["data"], dict)):
            problems.append(f"event {i} isn't an event with an object for its data")
            continue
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
