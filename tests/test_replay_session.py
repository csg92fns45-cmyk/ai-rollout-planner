"""Tests for scripts/replay_session.py: a recorded session is replayed through the current engine, refusals are
reported with their event numbers, extra calls are tried, and a tampered log is refused."""

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "scripts"))
import replay_session  # noqa: E402
from audit import GENESIS, _sign  # noqa: E402
from test_engine import SIGNING_KEY, full_journey, started  # noqa: E402,F401
from test_fork_and_sim import events_of, finish_sim, sim_started  # noqa: E402,F401


def write_log(e, sid, tmp_path, events=None):
    """Save a session's log and head the way a run's files are saved. Returns (log path, head path)."""
    events = events if events is not None else events_of(e, sid)
    log, head = tmp_path / "run.audit.jsonl", tmp_path / "run.head"
    log.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in events), encoding="utf-8")
    head.write_text(events[-1]["hash"], encoding="utf-8")
    return log, head


def resigned(events, change):
    """A log edited by someone who has the key: `change(event)` may alter an event, and the chain is re-signed."""
    out, prev = [], GENESIS
    for e in events:
        e = json.loads(json.dumps(e))
        change(e)
        e["prev"] = prev
        e["hash"] = _sign(e, SIGNING_KEY)
        out.append(e)
        prev = e["hash"]
    return out


def seq_of(events, kind):
    return next(e["seq"] for e in events if e["event"] == kind)


def test_a_full_synthetic_session_replays_with_no_refusals(started, tmp_path, capsys):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    assert replay_session.main(["x", str(log), str(head)]) == 0
    out = capsys.readouterr().out
    assert "the current code refused 0" in out and "Rebuilt state matches the recorded log." in out
    assert "signatures and chain are intact" in out


def test_a_simulated_pilot_with_gates_and_lessons_replays_with_no_refusals(sim_started, tmp_path, capsys):
    e, sid, it, lt = sim_started
    finish_sim(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    assert replay_session.main(["x", str(log), str(head)]) == 0
    out = capsys.readouterr().out
    assert "refused 0" in out and "Rebuilt state matches" in out
    kinds = {x["event"] for x in events_of(e, sid)}
    assert {"gate_proposed", "gate_signed", "lessons_recorded"} <= kinds   # the gates and lessons were part of the replay


def test_until_stops_early(started, tmp_path, capsys):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    events = events_of(e, sid)
    log, head = write_log(e, sid, tmp_path)
    stop = seq_of(events, "signed_off")
    assert replay_session.main(["x", str(log), str(head), "--until", str(stop)]) == 0
    out = capsys.readouterr().out
    assert f"up to event {stop}." in out and f"Re-issued {stop} recorded calls" in out
    assert "pilot" not in out.split("Rebuilt state")[0].lower().replace("pilot plan", "")   # nothing after the sign-off ran


def test_a_call_the_current_code_refuses_is_reported_with_its_event_number(started, tmp_path):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    events = events_of(e, sid)
    target = seq_of(events, "challenge_raised")

    def change(x):
        if x["seq"] == target:
            x["data"]["quote"] = "words the leader never said at all"
    log, head = write_log(e, sid, tmp_path, resigned(events, change))
    report = replay_session.replay(replay_session.read_events(log), tmp_path / "work")
    assert report["refusals"][0]["event"] == target
    assert report["refusals"][0]["tool"] == "raise_challenge"
    assert "the quote must be at least 3 words" in report["refusals"][0]["message"]


def test_try_reports_one_refusal_and_one_acceptance(started, tmp_path, capsys):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    events = events_of(e, sid)
    log, head = write_log(e, sid, tmp_path)
    plan = next(x["data"] for x in events if x["event"] == "pilot_proposed")
    calls = [{"tool": "build_pilot", "role": "interviewer",
              "args": {"weeks": 6, "metrics": [{"metric": "not-a-metric", "baseline": 1, "target": 2}], "gates": plan["gates"]}},
             {"tool": "build_pilot", "role": "interviewer",
              "args": {"weeks": plan["weeks"], "metrics": plan["metrics"], "gates": plan["gates"]}},
             {"tool": "sign_off", "role": "interviewer", "args": {"decision": "approve", "note": "I approve."}}]
    (tmp_path / "calls.json").write_text(json.dumps(calls))
    stop = seq_of(events, "signed_off")
    assert replay_session.main(["x", str(log), str(head), "--until", str(stop), "--try", str(tmp_path / "calls.json")]) == 0
    out = capsys.readouterr().out
    assert "1. build_pilot (interviewer): REFUSED: each metric must be one of" in out
    assert "2. build_pilot (interviewer): ACCEPTED" in out
    assert "3. sign_off (interviewer): REFUSED: only the leader can sign off" in out


def test_a_bad_try_file_is_refused(started, tmp_path, capsys):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    (tmp_path / "calls.json").write_text(json.dumps([{"tool": "start_session", "role": "leader", "args": {}}]))
    assert replay_session.main(["x", str(log), str(head), "--try", str(tmp_path / "calls.json")]) == 1
    assert "--try call 1" in capsys.readouterr().err


def test_a_tampered_log_is_refused(started, tmp_path, capsys):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    log.write_text(log.read_text().replace("Tell me more.", "Tell me less.", 1))
    assert replay_session.main(["x", str(log), str(head)]) == 1
    assert "signature doesn't match" in capsys.readouterr().err


def test_a_log_cut_short_is_refused(started, tmp_path, capsys):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    log.write_text("".join(log.read_text().splitlines(keepends=True)[:-2]))
    assert replay_session.main(["x", str(log), str(head)]) == 1
    assert "head" in capsys.readouterr().err


def test_without_the_key_it_checks_the_chain_only_and_says_so(started, tmp_path, capsys, monkeypatch):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    monkeypatch.delenv("AIRP_AUDIT_KEY")
    # Dec 15 security review: without the key, a replay must be asked for with --unverified.
    assert replay_session.main(["x", str(log), str(head)]) == 1
    assert "--unverified" in capsys.readouterr().err
    assert replay_session.main(["x", str(log), str(head), "--unverified"]) == 0
    out = capsys.readouterr()
    assert "chain only" in out.out and "WARNING: unverified replay" in out.err
    log.write_text("".join(log.read_text().splitlines(keepends=True)[:-2]))   # a broken chain is still caught
    assert replay_session.main(["x", str(log), str(head), "--unverified"]) == 1


def test_replay_calls_only_session_tools(started, tmp_path):
    """Dec 15 security review: the tool whitelist holds inside run_call, not only in the --try loader."""
    e, sid, it, lt = started
    with pytest.raises(ValueError):
        replay_session.run_call(e, sid, {"interviewer": it}, "interviewer", "fork_from_run", {})


def test_the_replay_leaves_the_real_key_and_sessions_alone(started, tmp_path, monkeypatch):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    log, head = write_log(e, sid, tmp_path)
    real_sessions = tmp_path / "real-sessions"
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(real_sessions))
    before = os.environ["AIRP_AUDIT_KEY"]
    replay_session.replay(replay_session.read_events(log), tmp_path / "work")
    assert os.environ["AIRP_AUDIT_KEY"] == before
    assert not real_sessions.exists()   # the replay's sessions went under its own folder
    assert (tmp_path / "work" / "sessions").is_dir()


def test_help_prints_usage_and_exits_2(capsys):
    assert replay_session.main(["x", "--help"]) == 2
    assert "Usage:" in capsys.readouterr().err
    assert replay_session.main(["x", "a", "b", "--until", "oops"]) == 2
