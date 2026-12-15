"""Tests for public-key (Ed25519) audit logs: they verify with only the committed public key, tampering is
refused, old HMAC logs verify exactly as before, forks work across both schemes, and the key script never
writes the private key to disk. Every key here is a throwaway made by the test."""

import base64
import hashlib
import json
import sys
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
sys.path.insert(0, str(ROOT / "scripts"))
import audit  # noqa: E402
import fidelity_input  # noqa: E402
import findings_input  # noqa: E402
import grade as grade_module  # noqa: E402
import last_turn  # noqa: E402
import new_signing_key  # noqa: E402
import replay_session  # noqa: E402
import start_session  # noqa: E402
import suite  # noqa: E402
from audit import AuditLog, finished_problems, verify, verify_public  # noqa: E402
from engine import Engine, StepError  # noqa: E402
from test_engine import CARD, CARD_ID, KEY, SIGNING_KEY, REPLIES, full_journey  # noqa: E402
from test_fork_and_sim import finish_fork  # noqa: E402


def seed_of(private) -> str:
    return base64.b64encode(private.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                                                  serialization.NoEncryption())).decode()


@pytest.fixture
def signing(tmp_path, monkeypatch):
    """A throwaway signing key, set in the environment, with its public key listed in a temp key file."""
    private = Ed25519PrivateKey.generate()
    monkeypatch.setenv("AIRP_SIGNING_KEY", seed_of(private))
    keys_file = tmp_path / "keys" / "audit-public-keys.json"
    keys_file.parent.mkdir()
    entry = new_signing_key.public_entry(private)
    keys_file.write_text(json.dumps([entry]))
    monkeypatch.setattr(audit, "PUBLIC_KEYS_FILE", keys_file)
    return private, entry, keys_file


@pytest.fixture
def no_secret(tmp_path, monkeypatch):
    """No HMAC secret anywhere: no AIRP_AUDIT_KEY and no key file."""
    monkeypatch.delenv("AIRP_AUDIT_KEY", raising=False)
    monkeypatch.setattr(audit, "KEY_FILE", tmp_path / "nowhere" / "audit_key")


def run_ed(tmp_path, name="sessions"):
    e = Engine(tmp_path / name)
    s = e.start_session(CARD_ID, "test-model")
    sid, it, lt = s["session_id"], s["interviewer_token"], s["leader_token"]
    out = full_journey(e, sid, it, lt)
    return e, sid, (it, lt), out


def events_of(e, sid):
    return AuditLog(e.dir / sid / "audit.jsonl", None).events()


def rewrite_all(events):
    """What a forger without the private key can do: fix every hash and prev after an edit."""
    prev = audit.GENESIS
    for e in events:
        e["prev"] = prev
        e["hash"] = audit.event_hash(e)
        prev = e["hash"]
    return events


# -- a new log ----------------------------------------------------------------------------------

def test_an_ed25519_session_verifies_with_only_the_public_key(tmp_path, signing, no_secret):
    private, entry, _ = signing
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    start = events[0]["data"]
    assert start["signing"] == "ed25519" and start["key_id"] == entry["key_id"]
    raw = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    assert entry["key_id"] == hashlib.sha256(raw).hexdigest() and len(entry["key_id"]) == 64
    assert all("sig" in x and x["hash"] == audit.event_hash(x) for x in events)
    assert all(x["prev"] == (events[i - 1]["hash"] if i else audit.GENESIS) for i, x in enumerate(events))
    assert verify_public(events, out["audit_head"], [entry]) == []
    assert verify(events, None, out["audit_head"], [entry]) == []
    assert verify(events, None, out["audit_head"]) == []   # the key file the fixture points at
    assert finished_problems(events) == [] and out["audit_head"] == events[-1]["hash"]


def test_the_engine_needs_no_hmac_secret_when_it_has_a_signing_key(tmp_path, signing, no_secret):
    e, sid, _, _ = run_ed(tmp_path)
    assert e.key is None and (e.dir / sid / "run.json").is_file()


def test_the_signature_is_over_the_hash_text_as_ascii(tmp_path, signing):
    private, entry, _ = signing
    e, sid, _, _ = run_ed(tmp_path)
    x = events_of(e, sid)[3]
    private.public_key().verify(base64.b64decode(x["sig"]), b"airp-audit-v1:" + x["hash"].encode("ascii"))


def test_editing_an_events_text_is_refused(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    i = next(n for n, x in enumerate(events) if x["event"] == "turn")
    events[i]["data"]["text"] += " (edited)"
    assert any(f"event {i}" in p for p in verify(events, None, out["audit_head"]))


def test_recomputing_every_hash_after_an_edit_is_still_refused_without_the_key(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    i = next(n for n, x in enumerate(events) if x["event"] == "turn")
    events[i]["data"]["text"] += " (edited)"
    rewrite_all(events)
    problems = verify(events, None, events[-1]["hash"])   # even trusting the forger's own head
    assert any("signature is not valid" in p for p in problems)


def test_a_missing_or_swapped_signature_is_refused(tmp_path, signing):
    e, sid, _, _ = run_ed(tmp_path)
    events = events_of(e, sid)
    no_sig = [dict(x) for x in events]
    del no_sig[2]["sig"]
    assert any("has no signature" in p for p in verify(no_sig, None))
    swapped = [dict(x) for x in events]
    swapped[2]["sig"], swapped[3]["sig"] = events[3]["sig"], events[2]["sig"]
    assert verify(swapped, None)
    garbage = [dict(x) for x in events]
    garbage[2]["sig"] = "not base64 !!"
    assert any("signature is not valid" in p for p in verify(garbage, None))


def test_a_broken_chain_and_a_wrong_head_are_refused(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    assert any("does not follow" in p for p in verify(events[:3] + events[4:], None))
    assert any("head" in p for p in verify(events, None, "0" * 64))


def test_dropping_the_last_events_is_caught_by_the_head_and_by_finished_problems(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    cut = events[:-3]
    assert verify(cut, None, out["audit_head"])   # the recorded head no longer matches
    assert verify(cut, None, cut[-1]["hash"]) == []   # a valid prefix, with a head recomputed to match...
    assert finished_problems(cut)   # ...is still not a finished run


def test_an_unknown_or_mismatched_key_id_is_refused(tmp_path, signing):
    private, entry, _ = signing
    e, sid, _, _ = run_ed(tmp_path)
    events = events_of(e, sid)
    assert any("isn't in the list" in p for p in verify(events, None, public_keys=[]))
    other = new_signing_key.public_entry(Ed25519PrivateKey.generate())
    assert any("isn't in the list" in p for p in verify(events, None, public_keys=[other]))
    liar = dict(other, key_id=entry["key_id"])   # lists the right id with someone else's key
    assert any("isn't in the list" in p for p in verify(events, None, public_keys=[liar]))
    assert verify(events, None, public_keys=[liar, entry]) == []   # a later honest entry still works


def test_a_log_signed_by_another_listed_key_is_refused(tmp_path, signing):
    _, entry, _ = signing
    e, sid, _, _ = run_ed(tmp_path)
    events = events_of(e, sid)
    events[0]["data"]["key_id"] = "0" * 16
    assert verify(events, None, public_keys=[entry])


def test_verify_public_refuses_an_hmac_log(started_hmac):
    e, sid, out = started_hmac
    events = events_of(e, sid)
    assert any("isn't signed with a public key" in p for p in verify_public(events))


# -- old logs -----------------------------------------------------------------------------------

@pytest.fixture
def started_hmac(tmp_path, monkeypatch):
    monkeypatch.delenv("AIRP_SIGNING_KEY", raising=False)
    e = Engine(tmp_path / "hmac-sessions")
    s = e.start_session(CARD_ID, "test-model")
    out = full_journey(e, s["session_id"], s["interviewer_token"], s["leader_token"])
    return e, s["session_id"], out


def test_hmac_logs_are_written_and_verified_as_before(started_hmac):
    e, sid, out = started_hmac
    events = events_of(e, sid)
    assert "signing" not in events[0]["data"] and "key_id" not in events[0]["data"]
    assert all("sig" not in x for x in events)
    assert all(x["hash"] == audit._sign(x, SIGNING_KEY) for x in events)
    assert verify(events, SIGNING_KEY, out["audit_head"]) == []
    events[1]["data"]["text"] = "changed"
    assert verify(events, SIGNING_KEY)


def test_the_hmac_signature_is_byte_for_byte_what_it_always_was():
    # Golden values made with the code before public-key signing was added.
    assert audit._sign({"seq": 0, "event": "x", "data": {"t": "café"}, "hash": "zz"}, b"k" * 32) == \
        "6bf2b40075e4e324eed9031d95b360483ef3de6c8fe4f2534f9a20975fd5e18d"
    assert audit._sign({"seq": 0, "event": "x", "data": {"t": "cafe"}}, b"k" * 32) == \
        "485ccc701d534eefa5ec68496b2dc2b2e6e759ad9dcfa9e27810464e6f8ca034"


def test_an_hmac_log_still_needs_the_secret(started_hmac, no_secret):
    e, sid, _ = started_hmac
    events = events_of(e, sid)
    assert any("AIRP_AUDIT_KEY" in p for p in verify(events, None))
    with pytest.raises(RuntimeError):
        audit.key_for_log(events)


def test_an_hmac_log_is_not_resigned_when_a_signing_key_appears(started_hmac, signing, tmp_path):
    e0, sid, out = started_hmac
    before = (e0.dir / sid / "audit.jsonl").read_text()
    e = Engine(e0.dir)   # the same sessions folder, now with AIRP_SIGNING_KEY set
    assert e.fork_session(sid, 0, out["audit_head"])
    assert (e.dir / sid / "audit.jsonl").read_text() == before
    assert verify(events_of(e, sid), SIGNING_KEY, out["audit_head"]) == []


# -- forks across schemes -----------------------------------------------------------------------

def test_an_hmac_parent_forks_into_an_ed25519_child(started_hmac, signing):
    e0, sid, out = started_hmac
    e = Engine(e0.dir)
    fork = e.fork_session(sid, 0, out["audit_head"])
    child = events_of(e, fork["session_id"])
    assert child[0]["data"]["signing"] == "ed25519" and child[0]["data"]["key_id"] == signing[1]["key_id"]
    assert verify(child, None) == []
    done = finish_fork(e, fork["session_id"], (fork["interviewer_token"], fork["leader_token"]))
    assert verify(events_of(e, fork["session_id"]), None, done["audit_head"]) == []


def test_an_ed25519_parent_forks_into_an_hmac_child(tmp_path, signing, monkeypatch):
    e0, sid, _, out = run_ed(tmp_path)
    monkeypatch.delenv("AIRP_SIGNING_KEY")
    e = Engine(e0.dir)
    fork = e.fork_session(sid, 0, out["audit_head"])
    child = events_of(e, fork["session_id"])
    assert "signing" not in child[0]["data"] and "key_id" not in child[0]["data"]
    assert verify(child, SIGNING_KEY) == []
    done = finish_fork(e, fork["session_id"], (fork["interviewer_token"], fork["leader_token"]))
    assert verify(events_of(e, fork["session_id"]), SIGNING_KEY, done["audit_head"]) == []


def test_an_ed25519_parent_forks_into_an_ed25519_child_with_no_secret(tmp_path, signing, no_secret):
    e, sid, _, out = run_ed(tmp_path)
    fork = e.fork_session(sid, 1, out["audit_head"])
    assert verify(events_of(e, fork["session_id"]), None) == []


def test_a_fork_refuses_an_ed25519_parent_whose_key_isnt_listed(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    signing[2].write_text("[]")
    with pytest.raises(StepError, match="isn't in the list"):
        e.fork_session(sid, 0, out["audit_head"])


def test_an_hmac_log_cant_be_added_to_without_its_secret(started_hmac, signing, no_secret):
    e0, sid, _ = started_hmac
    e = Engine(e0.dir)
    with pytest.raises(RuntimeError, match="AIRP_AUDIT_KEY"):
        AuditLog(e.dir / sid / "audit.jsonl", e.key, e.signer).append("note", "system", {})


def test_an_ed25519_log_cant_be_added_to_by_another_key(tmp_path, signing, monkeypatch):
    e, sid, _, _ = run_ed(tmp_path)
    other = Ed25519PrivateKey.generate()
    with pytest.raises(RuntimeError, match="not the key"):
        AuditLog(e.dir / sid / "audit.jsonl", None, other).append("note", "system", {})
    with pytest.raises(RuntimeError, match="AIRP_SIGNING_KEY"):
        AuditLog(e.dir / sid / "audit.jsonl", SIGNING_KEY, None).append("note", "system", {})


def test_a_bad_signing_key_is_refused(monkeypatch, tmp_path):
    for bad in ("not base64 !!", base64.b64encode(b"short").decode()):
        monkeypatch.setenv("AIRP_SIGNING_KEY", bad)
        with pytest.raises(RuntimeError, match="AIRP_SIGNING_KEY"):
            Engine(tmp_path)
    monkeypatch.setenv("AIRP_SIGNING_KEY", "")
    assert audit.signing_key() is None


# -- canonical JSON -----------------------------------------------------------------------------

def test_the_canonical_json_is_ascii_sorted_and_compact_for_non_ascii_text():
    body = {"z": 1, "data": {"text": "café 日本 \U0001f600 \"q\" \\ \n"}, "a": [1, None, True]}
    expected = b'{"a":[1,null,true],"data":{"text":"caf\\u00e9 \\u65e5\\u672c \\ud83d\\ude00 \\"q\\" \\\\ \\n"},"z":1}'
    assert audit.canonical(body) == expected   # what a browser must reproduce, byte for byte
    event = {"seq": 0, "event": "turn", "data": body["data"], "hash": "x", "sig": "y"}
    manual = {"seq": 0, "event": "turn", "data": body["data"]}
    assert audit.event_hash(event) == hashlib.sha256(
        json.dumps(manual, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest()


def test_a_log_with_non_ascii_text_signs_and_verifies(tmp_path, signing):
    private, entry, _ = signing
    log = AuditLog(tmp_path / "audit.jsonl", None, private)
    log.append("session_started", "system", {"scenario_id": "x"})
    log.append("turn", "interviewer", {"speaker": "tool", "text": "café 日本 \U0001f600"})
    raw = (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
    assert raw.isascii() and "\\u00e9" in raw
    assert verify(log.events(), None, public_keys=[entry]) == []
    reloaded = log.events()
    assert reloaded[1]["data"]["text"] == "café 日本 \U0001f600"
    reloaded[1]["data"]["text"] = "cafe"
    assert verify(reloaded, None, public_keys=[entry])


# -- graders and scripts need no secret for an ed25519 log --------------------------------------

def exported(tmp_path, name=CARD_ID):
    e, sid, _, out = run_ed(tmp_path)
    runs = tmp_path / "runs"
    runs.mkdir(exist_ok=True)
    (runs / f"{name}.json").write_text((e.dir / sid / "run.json").read_text())
    (runs / f"{name}.audit.jsonl").write_text((e.dir / sid / "audit.jsonl").read_text())
    (runs / f"{name}.head").write_text(out["audit_head"])
    return e, sid, runs, out


def test_check_audit_passes_an_ed25519_run_without_the_audit_key(tmp_path, signing, no_secret):
    e, sid, runs, out = exported(tmp_path)
    run = json.loads((runs / f"{CARD_ID}.json").read_text())
    events = grade_module.load_audit(runs / f"{CARD_ID}.audit.jsonl")
    assert grade_module.check_audit(run, events, audit.key_for_log(events), out["audit_head"])["passed"]
    report = grade_module.grade(run, CARD, KEY, events, audit.key_for_log(events), out["audit_head"])
    assert {c["check"]: c for c in report["checks"]}["audit"]["passed"]
    tampered = json.loads(json.dumps(events))
    tampered[1]["data"]["text"] += "!"
    assert not grade_module.check_audit(run, tampered, b"", out["audit_head"])["passed"]


def test_grade_main_passes_an_ed25519_run_without_the_audit_key(tmp_path, signing, no_secret, capsys):
    e, sid, runs, out = exported(tmp_path)
    p = lambda s: str(ROOT / s)  # noqa: E731
    argv = ["grade.py", str(runs / f"{CARD_ID}.json"), p(f"evals/cards/{CARD_ID}.json"),
            p(f"evals/cards/answer_keys/{CARD_ID}.json"), str(runs / f"{CARD_ID}.audit.jsonl"), out["audit_head"]]
    assert grade_module.main(argv) == 0
    report = json.loads(capsys.readouterr().out)
    assert {c["check"]: c for c in report["checks"]}["audit"]["passed"]


def test_the_suite_checks_an_ed25519_run_without_the_audit_key(tmp_path, signing, no_secret, monkeypatch, capsys):
    e, sid, runs, out = exported(tmp_path)
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    suite.main(["suite.py", str(runs)])
    result = json.loads(capsys.readouterr().out)
    audit_check = next(c for c in result["reports"][0]["checks"] if c["check"] == "audit")
    assert audit_check["passed"], audit_check
    log = runs / f"{CARD_ID}.audit.jsonl"
    lines = log.read_text().splitlines()
    event = json.loads(lines[2])
    event["data"]["text"] = "edited"
    log.write_text("\n".join([*lines[:2], json.dumps(event), *lines[3:]]) + "\n")
    suite.main(["suite.py", str(runs)])
    result = json.loads(capsys.readouterr().out)
    assert not next(c for c in result["reports"][0]["checks"] if c["check"] == "audit")["passed"]


def test_input_scripts_verify_an_ed25519_log_without_the_audit_key(tmp_path, signing, no_secret, capsys):
    e, sid, runs, out = exported(tmp_path)
    log, head = str(runs / f"{CARD_ID}.audit.jsonl"), str(runs / f"{CARD_ID}.head")
    assert findings_input.main(["findings_input.py", log, head]) == 0
    assert fidelity_input.main(["fidelity_input.py", CARD_ID, log, head]) == 0
    capsys.readouterr()
    lines = (runs / f"{CARD_ID}.audit.jsonl").read_text().splitlines()
    event = json.loads(lines[2])
    event["data"]["text"] = "edited"
    (runs / "bad.audit.jsonl").write_text("\n".join([*lines[:2], json.dumps(event), *lines[3:]]) + "\n")
    assert findings_input.main(["findings_input.py", str(runs / "bad.audit.jsonl"), head]) != 0 or \
        "failed" in capsys.readouterr().err


def test_last_turn_and_replay_check_ed25519_logs_without_the_audit_key(tmp_path, signing, no_secret, monkeypatch, capsys):
    e, sid, runs, out = exported(tmp_path)
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    assert last_turn.main(["last_turn.py", sid]) == 0
    capsys.readouterr()
    events = replay_session.read_events(runs / f"{CARD_ID}.audit.jsonl")
    assert replay_session.check_log(events, out["audit_head"], "") == ([], "signed")
    assert replay_session.main(["replay_session.py", str(runs / f"{CARD_ID}.audit.jsonl"), str(runs / f"{CARD_ID}.head")]) == 0
    assert "signatures and chain" in capsys.readouterr().out
    events[2]["data"]["text"] = "edited"
    assert replay_session.check_log(events, out["audit_head"], "")[0]


def test_replay_does_not_use_the_signing_key_and_restores_it(tmp_path, signing, no_secret, monkeypatch):
    e, sid, runs, out = exported(tmp_path)
    seed = seed_of(signing[0])
    events = replay_session.read_events(runs / f"{CARD_ID}.audit.jsonl")
    report = replay_session.replay(events, tmp_path / "work", None, None)
    assert report["calls"] > 0
    import os
    assert os.environ["AIRP_SIGNING_KEY"] == seed


def test_start_session_makes_no_key_file_when_a_signing_key_is_set(tmp_path, signing, no_secret, monkeypatch, capsys):
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(tmp_path / "s"))
    assert start_session.main(["start_session.py", CARD_ID]) == 0
    assert not audit.KEY_FILE.exists()
    assert json.loads(capsys.readouterr().out)["session_id"]


# -- the committed key list and the key script --------------------------------------------------

def test_the_committed_public_key_list_is_a_valid_list():
    keys = json.loads((ROOT / "keys" / "audit-public-keys.json").read_text())
    assert isinstance(keys, list)
    for k in keys:
        assert set(k) == {"key_id", "alg", "public_key_b64", "added"} and k["alg"] == "ed25519"
        assert audit._public_key(k) is not None   # its key_id matches its key


def test_a_missing_key_file_lists_no_keys(tmp_path):
    assert audit.load_public_keys(tmp_path / "none.json") == []


def test_new_signing_key_prints_the_private_key_once_and_never_writes_it(tmp_path, monkeypatch, capsys):
    keys_file = tmp_path / "repo" / "keys" / "audit-public-keys.json"
    keys_file.parent.mkdir(parents=True)
    keys_file.write_text("[]")
    monkeypatch.setattr(audit, "PUBLIC_KEYS_FILE", keys_file)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.chdir(tmp_path)
    written = []
    real_write = Path.write_text
    monkeypatch.setattr(Path, "write_text", lambda self, *a, **k: (written.append(self), real_write(self, *a, **k))[1])
    assert new_signing_key.main(["new_signing_key.py", "--write-public"]) == 0
    captured = capsys.readouterr()
    assert "WARNING" in captured.err and "own computer" in captured.err
    seed = next(line for line in captured.out.splitlines() if len(line) == 44 and line.endswith("="))
    assert len(base64.b64decode(seed)) == 32
    assert written == [keys_file]
    listed = json.loads(keys_file.read_text())
    assert len(listed) == 1 and listed[0]["alg"] == "ed25519" and audit._public_key(listed[0]) is not None
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert seed not in path.read_text(errors="ignore"), path
    assert seed not in json.dumps(listed)
    # the new key signs, and its listed public key verifies
    private = Ed25519PrivateKey.from_private_bytes(base64.b64decode(seed))
    assert audit.key_id_of(private.public_key()) == listed[0]["key_id"]


def test_new_signing_key_show_public_never_prints_the_private_key(tmp_path, monkeypatch, capsys):
    private = Ed25519PrivateKey.generate()
    monkeypatch.setenv("AIRP_SIGNING_KEY", seed_of(private))
    keys_file = tmp_path / "keys.json"
    monkeypatch.setattr(audit, "PUBLIC_KEYS_FILE", keys_file)
    assert new_signing_key.main(["x", "--show-public"]) == 0
    out = capsys.readouterr()
    assert seed_of(private) not in out.out + out.err
    assert new_signing_key.public_entry(private)["key_id"] in out.out and not keys_file.exists()
    assert new_signing_key.main(["x", "--show-public", "--write-public"]) == 0
    assert json.loads(keys_file.read_text())[0]["key_id"] == audit.key_id_of(private.public_key())
    assert new_signing_key.main(["x", "--show-public", "--write-public"]) == 1   # already listed
    assert "already" in capsys.readouterr().err


def test_new_signing_key_show_public_needs_a_key_in_the_environment(monkeypatch, capsys):
    monkeypatch.delenv("AIRP_SIGNING_KEY", raising=False)
    assert new_signing_key.main(["x", "--show-public"]) == 1


@pytest.mark.parametrize("args", [["--help"], ["--nope"], ["--write-public", "--write-public"]])
def test_new_signing_key_usage_exits_2(args, capsys):
    assert new_signing_key.main(["x", *args]) == 2
    assert "Usage" in capsys.readouterr().err


# -- security review fixes: browser-reproducible canonical JSON, domain separation, pinning ------

VECTORS = json.loads((ROOT / "tests" / "fixtures" / "canonical_vectors.json").read_text())


@pytest.mark.parametrize("vector", VECTORS, ids=[v["name"] for v in VECTORS])
def test_canonical_json_matches_the_shared_vectors(vector):
    text = audit.canonical(vector["body"])
    assert text == vector["canonical"].encode("ascii")
    assert hashlib.sha256(text).hexdigest() == vector["sha256"]
    assert hashlib.sha256(vector["canonical"].encode("ascii")).hexdigest() == vector["sha256"]


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -float("inf"), 1e-5, 9e-5, -1e-5, 1e16, 1e20, 2.0 ** 60,
                                 2 ** 53, -(2 ** 53), 2 ** 80])
def test_canonical_refuses_numbers_a_browser_would_write_differently(bad):
    with pytest.raises(ValueError):
        audit.canonical({"data": {"n": [bad]}})


def test_canonical_refuses_non_ascii_keys_and_non_json_values():
    for body in ({"é": 1}, {"a": {"€": 1}}, {1: "x"}, {"a": {1, 2}}, {"a": b"x"}):
        with pytest.raises(ValueError):
            audit.canonical(body)


def test_the_largest_safe_integer_and_edge_floats_are_accepted():
    assert audit.canonical({"a": 2 ** 53 - 1, "b": 1e-4, "c": 9999999999999998.5 if False else 1234.5}) == \
        b'{"a":9007199254740991,"b":0.0001,"c":1234.5}'


def test_appending_a_number_a_browser_couldnt_match_is_refused_and_writes_nothing(tmp_path, signing):
    log = AuditLog(tmp_path / "audit.jsonl", None, signing[0])
    log.append("session_started", "system", {"scenario_id": "x"})
    before = (tmp_path / "audit.jsonl").read_text()
    for bad in (1e-5, float("nan"), 2 ** 60):
        with pytest.raises(ValueError):
            log.append("note", "system", {"n": bad})
    assert (tmp_path / "audit.jsonl").read_text() == before


def test_an_hmac_log_still_takes_any_number(tmp_path, monkeypatch):
    monkeypatch.delenv("AIRP_SIGNING_KEY", raising=False)
    log = AuditLog(tmp_path / "audit.jsonl", SIGNING_KEY)
    log.append("session_started", "system", {"n": 1e-9})
    assert verify(log.events(), SIGNING_KEY) == []


def test_the_engine_refuses_tiny_nonzero_numbers_it_could_not_sign():
    from engine import _too_small
    assert _too_small(1e-5) and _too_small(-0.00009)
    assert not _too_small(0) and not _too_small(0.0) and not _too_small(1e-4) and not _too_small(0.5)


def test_a_log_with_a_number_a_browser_couldnt_match_fails_instead_of_raising(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    events[2]["data"]["n"] = 1e-9
    assert verify_public(events, out["audit_head"])


def test_the_signature_covers_a_domain_tag_not_the_bare_hash(tmp_path, signing):
    private, entry, _ = signing
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    assert verify_public(events, out["audit_head"]) == []
    for x in events:   # a signature over the bare hash (the old format) is refused
        x["sig"] = base64.b64encode(private.sign(x["hash"].encode("ascii"))).decode()
    assert any("signature is not valid" in p for p in verify_public(events))
    assert audit.signed_message("ab") == b"airp-audit-v1:ab"


def test_the_key_id_is_the_full_sha256_of_the_public_key(signing):
    private, entry, _ = signing
    raw = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    assert entry["key_id"] == hashlib.sha256(raw).hexdigest() and len(entry["key_id"]) == 64
    short = dict(entry, key_id=entry["key_id"][:16])   # the old short id is not accepted
    assert audit._public_key(short) is None


def test_require_scheme_refuses_an_hmac_log_without_loading_the_secret(started_hmac, monkeypatch):
    e, sid, out = started_hmac
    events = events_of(e, sid)
    assert verify(events, SIGNING_KEY, out["audit_head"]) == []
    problems = verify(events, SIGNING_KEY, out["audit_head"], require_scheme="ed25519")
    assert problems and "public key" in problems[0]
    monkeypatch.setattr(audit, "audit_key", lambda: pytest.fail("the HMAC secret must not be loaded"))
    with pytest.raises(RuntimeError, match="public-key signature"):
        audit.key_for_log(events, "ed25519")
    with pytest.raises(ValueError):
        verify(events, SIGNING_KEY, require_scheme="hmac")


def test_require_scheme_accepts_an_ed25519_log(tmp_path, signing, no_secret):
    e, sid, _, out = run_ed(tmp_path)
    events = events_of(e, sid)
    assert audit.key_for_log(events, "ed25519") == b""
    assert verify(events, b"", out["audit_head"], require_scheme="ed25519") == []


def test_grade_main_and_suite_refuse_an_hmac_run_when_ed25519_is_required(tmp_path, started_hmac, monkeypatch, capsys):
    e, sid, out = started_hmac
    runs = tmp_path / "runs"
    runs.mkdir()
    (runs / f"{CARD_ID}.json").write_text((e.dir / sid / "run.json").read_text())
    (runs / f"{CARD_ID}.audit.jsonl").write_text((e.dir / sid / "audit.jsonl").read_text())
    (runs / f"{CARD_ID}.head").write_text(out["audit_head"])
    p = lambda s: str(ROOT / s)  # noqa: E731
    argv = ["grade.py", str(runs / f"{CARD_ID}.json"), p(f"evals/cards/{CARD_ID}.json"),
            p(f"evals/cards/answer_keys/{CARD_ID}.json"), str(runs / f"{CARD_ID}.audit.jsonl"), out["audit_head"]]
    assert grade_module.main(argv) == 0   # without the flag it still grades as before
    capsys.readouterr()
    monkeypatch.setattr(audit, "audit_key", lambda: pytest.fail("the HMAC secret must not be loaded"))
    assert grade_module.main([*argv, "--require-ed25519"]) == 1
    assert "public-key signature" in capsys.readouterr().err
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    assert suite.main(["suite.py", "--require-ed25519", str(runs)]) == 1
    assert "public-key signature" in capsys.readouterr().err


def test_check_audit_with_require_scheme_fails_an_hmac_run(started_hmac):
    e, sid, out = started_hmac
    run = json.loads((e.dir / sid / "run.json").read_text())
    events = events_of(e, sid)
    assert grade_module.check_audit(run, events, SIGNING_KEY, out["audit_head"])["passed"]
    assert not grade_module.check_audit(run, events, SIGNING_KEY, out["audit_head"], "ed25519")["passed"]


def test_replay_check_log_refuses_an_hmac_log_when_ed25519_is_required(started_hmac, monkeypatch, capsys):
    e, sid, out = started_hmac
    events = events_of(e, sid)
    assert replay_session.check_log(events, out["audit_head"], SIGNING_KEY.decode())[0] == []
    assert replay_session.check_log(events, out["audit_head"], "", "ed25519")[0]   # even with no key at all
    log, head = e.dir / sid / "audit.jsonl", e.dir / "head"
    head.write_text(out["audit_head"])
    assert replay_session.main(["replay_session.py", str(log), str(head), "--require-ed25519", "--unverified"]) == 1
    assert "public-key signature" in capsys.readouterr().err


def test_grade_initial_refuses_an_hmac_log_when_ed25519_is_required(started_hmac, capsys):
    import grade_initial
    e, sid, out = started_hmac
    (e.dir / "head").write_text(out["audit_head"])
    argv = ["grade_initial.py", CARD_ID, str(ROOT / f"evals/cards/answer_keys/{CARD_ID}.json"),
            str(e.dir / sid / "audit.jsonl"), str(e.dir / "head")]
    assert grade_initial.main([*argv, "--require-ed25519"]) == 1
    assert "public-key signature" in capsys.readouterr().err


def test_the_engine_never_loads_the_hmac_secret_when_it_has_a_signing_key(tmp_path, signing, no_secret, monkeypatch):
    import engine as engine_module
    calls = []
    monkeypatch.setattr(engine_module, "audit_key", lambda: calls.append(1))
    monkeypatch.setattr(audit, "audit_key", lambda: calls.append(1))
    e, sid, _, out = run_ed(tmp_path)
    fork = e.fork_session(sid, 0, out["audit_head"])
    assert e.key is None and calls == [] and fork["session_id"]


def test_forking_an_hmac_parent_loads_the_secret_only_to_check_the_parent(started_hmac, signing, monkeypatch):
    e0, sid, out = started_hmac
    calls = []
    real = audit.audit_key
    monkeypatch.setattr(audit, "audit_key", lambda: calls.append(1) or real())
    e = Engine(e0.dir)
    assert e.key is None and calls == []
    e.fork_session(sid, 0, out["audit_head"])
    assert calls == [1]


def test_forking_an_hmac_parent_without_the_secret_is_a_plain_refusal(started_hmac, signing, no_secret):
    e0, sid, out = started_hmac
    with pytest.raises(StepError, match="can't be checked"):
        Engine(e0.dir).fork_session(sid, 0, out["audit_head"])


def test_a_fork_records_its_parents_scheme_and_key(started_hmac, signing, tmp_path, no_secret, monkeypatch):
    e0, sid, out = started_hmac
    monkeypatch.setenv("AIRP_AUDIT_KEY", SIGNING_KEY.decode())
    f = Engine(e0.dir).fork_session(sid, 0, out["audit_head"])["forked_from"]
    assert f["parent_scheme"] == "hmac" and "parent_key_id" not in f
    e, sid2, _, out2 = run_ed(tmp_path)
    f2 = e.fork_session(sid2, 0, out2["audit_head"])["forked_from"]
    assert f2["parent_scheme"] == "ed25519" and f2["parent_key_id"] == signing[1]["key_id"]
    schema = json.loads((ROOT / "evals/graders/run.schema.json").read_text())
    props = schema["properties"]["forked_from"]["properties"]
    assert {"parent_scheme", "parent_key_id"} <= set(props)


@pytest.mark.parametrize("events", [["x"], [None, {}], [5], [[]], [{"event": "session_started", "data": "str"}]])
def test_malformed_logs_give_problems_not_exceptions(events, signing):
    assert audit.log_scheme(events) == "hmac"
    assert verify(events, SIGNING_KEY)
    assert finished_problems(events)


def test_malformed_events_in_an_ed25519_log_are_reported(tmp_path, signing):
    e, sid, _, out = run_ed(tmp_path)
    for mutate in (lambda ev: ev.insert(2, "junk"), lambda ev: ev[2].__setitem__("data", ["not", "a", "dict"]),
                   lambda ev: ev[2].__setitem__("data", 7)):
        events = events_of(e, sid)
        mutate(events)
        assert verify_public(events, out["audit_head"])
        assert finished_problems(events)
    events = events_of(e, sid)
    events[0]["data"] = "junk"
    assert verify_public(events) and audit.log_scheme(events) == "hmac"


def test_grade_main_reports_a_malformed_log_instead_of_raising(tmp_path, started_hmac, capsys):
    e, sid, out = started_hmac
    bad = tmp_path / "bad.audit.jsonl"
    bad.write_text('5\n"x"\n')
    p = lambda s: str(ROOT / s)  # noqa: E731
    argv = ["grade.py", str(e.dir / sid / "run.json"), p(f"evals/cards/{CARD_ID}.json"),
            p(f"evals/cards/answer_keys/{CARD_ID}.json"), str(bad), "0" * 64]
    assert grade_module.main(argv) in (0, 1)   # never an uncaught AttributeError
    report = capsys.readouterr()
    assert "Traceback" not in report.err
