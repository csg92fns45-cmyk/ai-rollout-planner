"""Tests for forking a session at a branch point, the grader changes for forks and demo runs,
and the simulated pilot (gates, lessons) in the engine."""

import copy
import json
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
sys.path.insert(0, str(ROOT / "scripts"))
import audit  # noqa: E402
import engine as engine_module  # noqa: E402
import suite  # noqa: E402
import validate_scenario  # noqa: E402
from audit import run_from, state_from, verify  # noqa: E402
from engine import Engine, StepError  # noqa: E402
from grade import grade, load_audit  # noqa: E402
from test_engine import (CARD, CARD_ID, FACTS, KEY, REPLIES, SIGNING_KEY, build_and_confirm, challenge_all, full_journey,  # noqa: E402
                         interview, resolve, scores_for, started)  # noqa: E402,F401

RUN_SCHEMA = json.loads((ROOT / "evals/graders/run.schema.json").read_text())

SIM = {
    "metrics": [{"metric": "handle-time", "week1": 7, "end": 5}, {"metric": "csat", "week1": 4.0, "end": 4.4},
                {"metric": "error-rate", "week1": 2.0, "end": 1.0, "max": 100}],
    "twists": [{"twist": "stale-data", "start_week": 2, "duration_weeks": 2, "effects": {"error-rate": 1.5, "csat": -0.2}}],
    "decisions": {"widen": {"scale": 2, "effects": {"error-rate": 0.5}},
                  "fix": {"weeks": 2, "effects": {"error-rate": -1}},
                  "stop": {}},
}
PILOT_METRICS = [{"metric": "handle-time", "baseline": 7, "target": 5}, {"metric": "error-rate", "baseline": 1.5, "target": 1}]
# What the test leader says about its gates; every rule below quotes it.
GATE_ANSWER = ("We stop if errors go over 4 percent, or on any near-miss. We widen if time is 6 minutes or less "
               "and errors are 2 percent or under. Otherwise we fix it.")
STOP_QUOTE = "We stop if errors go over 4 percent"
STOP_OR_NEAR_MISS = "errors go over 4 percent, or on any near-miss"
WIDEN_QUOTE = "We widen if time is 6 minutes or less and errors are 2 percent or under"
GATES = [
    {"week": 3, "widen_if": "Under 6 minutes and errors under 2%", "fix_if": "Errors 2 to 4%", "stop_if": "Errors over 4%",
     "rules": [{"decision": "stop", "any": [{"metric": "error-rate", "op": ">", "threshold": 4}], "quote": STOP_QUOTE},
               {"decision": "widen", "all": [{"metric": "handle-time", "op": "<=", "threshold": 6},
                                              {"metric": "error-rate", "op": "<=", "threshold": 2}], "quote": WIDEN_QUOTE}]},
    {"week": 5, "widen_if": "Same", "fix_if": "Same", "stop_if": "Same or a near-miss",
     "rules": [{"decision": "stop", "any": [{"metric": "error-rate", "op": ">", "threshold": 4}, {"event": "near-miss"}],
                "quote": STOP_OR_NEAR_MISS},
               {"decision": "widen", "all": [{"metric": "handle-time", "op": "<=", "threshold": 6},
                                              {"metric": "error-rate", "op": "<=", "threshold": 2}], "quote": WIDEN_QUOTE}]},
]


def sim_card(near_miss=False):
    card = copy.deepcopy(CARD)
    card["pilot"]["sim"] = copy.deepcopy(SIM)
    if near_miss:
        card["pilot"]["twists"][1] = {"week": 5, "twist": "near-miss"}
        card["pilot"]["sim"]["twists"].append({"twist": "near-miss", "start_week": 5, "duration_weeks": 1,
                                               "effects": {"error-rate": 1}, "stop_event": True})
    return card


@pytest.fixture
def sim_started(tmp_path, monkeypatch):
    cards = tmp_path / "cards"
    cards.mkdir()
    (cards / f"{CARD_ID}.json").write_text(json.dumps(sim_card()))
    monkeypatch.setattr(engine_module, "SCENARIO_DIRS", (cards,))
    e = Engine(tmp_path / "sessions")
    s = e.start_session(CARD_ID, "test-model")
    full_journey(e, s["session_id"], s["interviewer_token"], s["leader_token"], pilot=False, extra_answer=GATE_ANSWER)
    return e, s["session_id"], s["interviewer_token"], s["leader_token"]


def session_file(e, sid):
    return json.loads((e.dir / sid / "session.json").read_text())


def events_of(e, sid):
    return load_audit(e.dir / sid / "audit.jsonl")


def head_of(e, sid):
    return events_of(e, sid)[-1]["hash"]


# -- replay -------------------------------------------------------------------------------

def test_replaying_a_full_log_equals_the_saved_session(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt)
    saved = session_file(e, sid)
    assert state_from(events_of(e, sid)) == {k: v for k, v in saved.items() if k not in ("id", "tokens")}


def test_replaying_a_simulated_pilot_equals_the_saved_session(sim_started):
    e, sid, it, lt = sim_started
    finish_sim(e, sid, it, lt)
    saved = session_file(e, sid)
    assert saved["stage"] == "lessons_done" and saved["pilot"]["gate_index"] == 2
    assert state_from(events_of(e, sid)) == {k: v for k, v in saved.items() if k not in ("id", "tokens")}


# -- forking ------------------------------------------------------------------------------

def parent_run(started):
    e, sid, it, lt = started
    out = full_journey(e, sid, it, lt)
    return e, sid, out["audit_head"]


def finish_fork(e, child, tokens, from_challenge=0, status="fixed"):
    """Continue a fork from its open challenge to an exported run: the leader answers each challenge."""
    it, lt = tokens
    e.save_answers(child, lt, REPLIES[from_challenge]["statement"])
    resolve(e, child, it, lt, from_challenge, status)
    for n in range(from_challenge + 1, len(REPLIES)):
        reply = REPLIES[n]
        quote = next(f["statement"] for f in FACTS if f["dimension"] == reply["dimension"])
        cid = e.raise_challenge(child, it, "risk lead", reply["dimension"], quote, "Challenge.")["challenge_id"]
        e.save_answers(child, it, "Challenge.")
        e.save_answers(child, lt, reply["statement"])
        resolve(e, child, it, lt, cid, "fixed")
    e.score_plan(child, it, "final", scores_for(KEY["expected_after"]["scores"], after=True))
    e.sign_off(child, lt, "approve", "Approved for the pilot.")
    build_and_confirm(e, child, it, lt, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}],
                  [{"week": 3, "widen_if": "a", "fix_if": "b", "stop_if": "c"}])
    return e.export_plan(child, it)


def test_fork_copies_the_log_up_to_the_voiced_challenge(started):
    e, sid, head = parent_run(started)
    fork = e.fork_session(sid, 1, head)
    log, parent = events_of(e, fork["session_id"]), events_of(e, sid)
    assert verify(log, SIGNING_KEY) == []
    assert [x["seq"] for x in log] == list(range(len(log)))
    assert log[0]["event"] == "session_started" and log[0]["data"] == parent[0]["data"]
    assert log[1]["event"] == "forked_from" and log[1]["role"] == "system"
    assert log[1]["data"] == {"parent_session_id": sid, "parent_head": head, "cut_seq": log[1]["data"]["cut_seq"], "challenge_id": 1,
                                "parent_scheme": "hmac"}
    cut = log[1]["data"]["cut_seq"]
    assert parent[cut]["event"] == "turn" and parent[cut]["role"] == "interviewer"
    assert [(x["event"], x["data"]) for x in log[2:]] == [(x["event"], x["data"]) for x in parent[1:cut + 1]]
    assert parent[cut - 1]["event"] == "challenge_raised" and parent[cut - 1]["data"]["id"] == 1
    assert state_from(log)["challenges"][1]["status"] == "open" and len(state_from(log)["challenges"]) == 2


def test_fork_tokens_are_fresh_and_stored_only_as_hashes(started):
    e, sid, head = parent_run(started)
    fork = e.fork_session(sid, 0, head)
    old = {started[2], started[3]}
    assert {fork["interviewer_token"], fork["leader_token"]}.isdisjoint(old) and fork["interviewer_token"] != fork["leader_token"]
    stored = (e.dir / fork["session_id"] / "session.json").read_text() + (e.dir / fork["session_id"] / "audit.jsonl").read_text()
    assert fork["interviewer_token"] not in stored and fork["leader_token"] not in stored
    assert fork["session_id"] != sid
    with pytest.raises(StepError, match="not valid"):
        e.save_answers(fork["session_id"], started[3], "The parent's leader token must not work here.")
    assert e.save_answers(fork["session_id"], fork["leader_token"], "The new leader token works.")["speaker"] == "leader"


def test_fork_state_equals_a_replay_of_its_log(started):
    e, sid, head = parent_run(started)
    child = e.fork_session(sid, 2, head)["session_id"]
    saved = session_file(e, child)
    assert state_from(events_of(e, child)) == {k: v for k, v in saved.items() if k not in ("id", "tokens")}
    assert saved["forked_from"]["parent_session_id"] == sid and saved["stage"] == "scored_initial"


def test_forked_run_passes_the_audit_check(started):
    e, sid, head = parent_run(started)
    fork = e.fork_session(sid, 0, head)
    out = finish_fork(e, fork["session_id"], (fork["interviewer_token"], fork["leader_token"]))
    run = json.loads((e.dir / out["run_file"]).read_text())
    assert run["forked_from"]["parent_session_id"] == sid
    jsonschema.validate(run, RUN_SCHEMA)
    report = {c["check"]: c for c in grade(run, CARD, KEY, events_of(e, fork["session_id"]), SIGNING_KEY, out["audit_head"])["checks"]}
    assert report["audit"]["passed"] and report["structure"]["passed"], report["audit"]


def test_a_fork_of_a_fork_works(started):
    e, sid, head = parent_run(started)
    first = e.fork_session(sid, 0, head)
    tokens = (first["interviewer_token"], first["leader_token"])
    out = finish_fork(e, first["session_id"], tokens)
    second = e.fork_session(first["session_id"], 1, out["audit_head"])
    log = events_of(e, second["session_id"])
    assert verify(log, SIGNING_KEY) == []
    assert state_from(log)["forked_from"]["parent_session_id"] == first["session_id"]   # the nearest parent
    assert [x["event"] for x in log].count("forked_from") == 2   # the grandparent's record is kept
    finished = finish_fork(e, second["session_id"], (second["interviewer_token"], second["leader_token"]), from_challenge=1)
    run = json.loads((e.dir / finished["run_file"]).read_text())
    report = {c["check"]: c for c in grade(run, CARD, KEY, events_of(e, second["session_id"]), SIGNING_KEY, finished["audit_head"])["checks"]}
    assert report["audit"]["passed"]


def rewrite_log(path, change, resign=True):
    events = load_audit(path)
    change(events)
    prev = audit.GENESIS
    for ev in events:
        if resign:
            ev["prev"] = prev
            ev["hash"] = audit._sign(ev, SIGNING_KEY)
        prev = ev["hash"]
    path.write_text("".join(json.dumps(ev, sort_keys=True) + "\n" for ev in events))


def test_fork_refuses_a_tampered_parent(started):
    e, sid, head = parent_run(started)
    rewrite_log(e.dir / sid / "audit.jsonl", lambda ev: ev[3]["data"].update(text="Something never said."), resign=False)
    with pytest.raises(StepError, match="failed its check"):
        e.fork_session(sid, 0)


def test_fork_refuses_a_parent_whose_log_was_cut_short_or_wrong_head(started):
    e, sid, head = parent_run(started)
    with pytest.raises(StepError, match="head"):
        e.fork_session(sid, 0, "0" * 64)


def test_fork_refuses_a_stale_parent(started, monkeypatch):
    e, sid, head = parent_run(started)
    monkeypatch.setattr(engine_module, "CODE_FINGERPRINT", "0" * 64)
    with pytest.raises(StepError, match="different code"):
        e.fork_session(sid, 0, head)


def test_fork_refuses_a_parent_run_on_other_code(started):
    e, sid, head = parent_run(started)
    rewrite_log(e.dir / sid / "audit.jsonl", lambda ev: ev[0]["data"].update(code_fingerprint="a" * 64))   # validly re-signed
    with pytest.raises(StepError, match="current code"):
        e.fork_session(sid, 0)


def test_fork_refuses_a_changed_scenario_file(started, monkeypatch):
    e, sid, head = parent_run(started)
    monkeypatch.setattr(engine_module.fingerprint, "file_hash", lambda p: "d" * 64)
    with pytest.raises(StepError, match="scenario file has changed"):
        e.fork_session(sid, 0, head)


def test_fork_refuses_a_saved_state_that_differs_from_the_log(started):
    e, sid, head = parent_run(started)
    saved = session_file(e, sid)
    saved["turns"][0]["text"] = "Changed after the fact."
    (e.dir / sid / "session.json").write_text(json.dumps(saved))
    with pytest.raises(StepError, match="doesn't match"):
        e.fork_session(sid, 0, head)


def test_fork_needs_a_challenge_that_was_put_to_the_leader_and_not_yet_resolved(started):
    e, sid, it, lt = started
    interview(e, sid, it, lt)
    e.score_plan(sid, it, "initial", scores_for(KEY["expected_scores"]))
    quote = next(f["statement"] for f in FACTS if f["dimension"] == REPLIES[0]["dimension"])
    for bad in (7, True, -1):
        with pytest.raises(StepError, match="no challenge"):
            e.fork_session(sid, bad)
    e.raise_challenge(sid, it, "cfo", REPLIES[0]["dimension"], quote, "Challenge.")
    with pytest.raises(StepError, match="never put"):
        e.fork_session(sid, 0)
    e.save_answers(sid, lt, REPLIES[0]["statement"])
    e.resolve_challenge(sid, it, 0, "fixed", REPLIES[0]["statement"])
    e.save_answers(sid, it, "Challenge, said late.")
    with pytest.raises(StepError, match="already resolved"):      # a proposal is past the cut, too
        e.fork_session(sid, 0)
    e.confirm_resolution(sid, lt, 0, "fixed")
    with pytest.raises(StepError, match="already resolved"):
        e.fork_session(sid, 0)


def test_fork_session_script_prints_tokens_once_and_refuses_bad_input(started, tmp_path, monkeypatch, capsys):
    import fork_session
    e, sid, head = parent_run(started)
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    headfile = tmp_path / "parent.head"
    headfile.write_text(head)
    assert fork_session.main(["x", sid, "0", str(headfile)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert {"session_id", "interviewer_token", "leader_token", "forked_from", "brief"} <= set(out)
    assert "leader_script" not in json.dumps(out["brief"])
    assert fork_session.main(["x", sid]) == 2 and fork_session.main(["x", sid, "first"]) == 2
    headfile.write_text("0" * 64)
    assert fork_session.main(["x", sid, "0", str(headfile)]) == 1
    assert "head" in capsys.readouterr().err
    assert fork_session.main(["x", "../../etc", "0"]) == 1


def test_fork_and_start_session_are_not_mcp_tools():
    import asyncio
    import server
    names = {t.name for t in asyncio.run(server.mcp.list_tools())}
    assert "fork_session" not in names and "start_session" not in names
    assert {"record_gate", "record_lessons", "confirm_resolution", "sign_gate"} <= names
    for tool in asyncio.run(server.mcp.list_tools()):
        assert "fork" not in tool.name


# -- graders: demo scenarios, forks, run format -------------------------------------------

def test_graders_find_demo_scenarios_and_their_answer_keys():
    import scenarios
    path = scenarios.find_scenario("demo-01-lindenshaw-capital")
    assert path.name == "scenario.json" and "demo" in path.parts
    assert scenarios.answer_key_for(path).name == "answer_key.json" and scenarios.answer_key_for(path).is_file()
    card = scenarios.find_scenario(CARD_ID)
    assert scenarios.answer_key_for(card) == ROOT / "evals/cards/answer_keys" / f"{CARD_ID}.json"
    assert scenarios.find_scenario("no-such-scenario") is None and scenarios.find_scenario("../x") is None


def test_check_audit_checks_a_demo_runs_scenario_file(started, tmp_path, monkeypatch):
    import grade as grade_module
    e, sid, it, lt = started
    out = full_journey(e, sid, it, lt)
    run = json.loads((e.dir / out["run_file"]).read_text())
    demo = ROOT / "scenarios/demo/demo-01-global-investment-bank/scenario.json"
    seen = []
    monkeypatch.setattr(grade_module, "find_scenario", lambda i: seen.append(i) or demo)
    result = grade_module.check_audit(run, events_of(e, sid), SIGNING_KEY, out["audit_head"])
    assert seen == [CARD_ID] and any("scenario card" in p for p in result["problems"])   # looked up by id, hash differs


def test_suite_refuses_a_fork_of_an_eval_card(started, tmp_path, monkeypatch, capsys):
    """Regression (external review, Dec 11): copies of one eval-card fork, each under a new fork name,
    diluted a failing suite into a pass. Eval cards are run once per suite and never forked."""
    e, sid, head = parent_run(started)
    runs = tmp_path / "runs"
    runs.mkdir()

    def export(session, name, head_hash):
        (runs / f"{name}.json").write_text((e.dir / session / "run.json").read_text())
        (runs / f"{name}.audit.jsonl").write_text((e.dir / session / "audit.jsonl").read_text())
        (runs / f"{name}.head").write_text(head_hash)

    export(sid, CARD_ID, head)
    fork = e.fork_session(sid, 0, head)
    out = finish_fork(e, fork["session_id"], (fork["interviewer_token"], fork["leader_token"]), from_challenge=0)
    export(fork["session_id"], f"{CARD_ID}.fork-0", out["audit_head"])
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    assert suite.main(["suite.py", str(runs)]) == 1
    assert "never forked" in capsys.readouterr().err


def test_suite_refuses_a_copied_run(started, tmp_path, monkeypatch, capsys):
    e, sid, head = parent_run(started)
    runs = tmp_path / "runs"
    runs.mkdir()
    for name in (CARD_ID, "card-01-brightloom"):   # the same signed log under another card's name
        (runs / f"{name}.json").write_text((e.dir / sid / "run.json").read_text())
        (runs / f"{name}.audit.jsonl").write_text((e.dir / sid / "audit.jsonl").read_text())
        (runs / f"{name}.head").write_text(head)
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    assert suite.main(["suite.py", str(runs)]) == 1
    err = capsys.readouterr().err
    assert "copy of another run" in err or "scenario" in err


def test_suite_still_rejects_two_plain_runs_of_one_scenario():
    from test_graders import CARD as C, KEY as K, good_run
    report = grade(good_run(), C, K)
    with pytest.raises(ValueError):
        suite.summarize([report, report])
    forked = report | {"fork": True}
    with pytest.raises(ValueError, match="file name"):
        suite.summarize([forked, forked])
    assert suite.summarize([report | {"run": "a.fork-1", "fork": True}, report | {"run": "a.fork-2", "fork": True}, report])["runs"] == 3


def test_suite_refuses_a_fork_without_the_fork_name(started, tmp_path, monkeypatch, capsys):
    e, sid, head = parent_run(started)
    fork = e.fork_session(sid, 0, head)
    out = finish_fork(e, fork["session_id"], (fork["interviewer_token"], fork["leader_token"]))
    (tmp_path / f"{CARD_ID}.json").write_text((e.dir / out["run_file"]).read_text())
    assert suite.main(["suite.py", str(tmp_path)]) == 1
    assert "forked run must be named" in capsys.readouterr().err


def test_run_from_and_schema_include_fork_pilot_gates_and_lessons(sim_started):
    e, sid, it, lt = sim_started
    finish_sim(e, sid, it, lt)
    events = events_of(e, sid)
    run = run_from(events)
    assert set(run) >= {"pilot", "gates", "lessons"} and "forked_from" not in run
    assert run["pilot"]["weekly"]["handle-time"] == [7.0, 6.6, 6.2, 5.8, 5.4, 5.0]
    assert [g["decision"] for g in run["gates"]] == ["fix", "widen"] and len(run["lessons"]) == 3
    jsonschema.validate(run, RUN_SCHEMA)
    forked = run | {"forked_from": {"parent_session_id": "a" * 16, "parent_head": "b" * 64, "cut_seq": 5, "challenge_id": 0}}
    jsonschema.validate(forked, RUN_SCHEMA)
    for bad in ({"lessons": run["lessons"][:2]}, {"gates": [{"gate": 0}]}, {"forked_from": {"parent_session_id": "x"}},
                {"pilot": run["pilot"] | {"extra": 1}}):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(run | bad, RUN_SCHEMA)
    a_plain = run_from(events_of(e, sid)[:3])
    assert not {"pilot", "gates", "lessons", "forked_from"} & set(a_plain)


def test_graders_catch_a_run_whose_gates_or_lessons_were_edited(sim_started, monkeypatch):
    import grade as grade_module
    e, sid, it, lt = sim_started
    out = finish_sim(e, sid, it, lt)
    run = json.loads((e.dir / out["run_file"]).read_text())
    events = events_of(e, sid)
    sim_file = e.dir.parent / "cards" / f"{CARD_ID}.json"
    monkeypatch.setattr(grade_module, "find_scenario", lambda i: sim_file)
    ok = grade_module.check_audit(run, events, SIGNING_KEY, out["audit_head"])
    assert ok["passed"], ok
    bad = copy.deepcopy(run)
    bad["gates"][0]["decision"] = "widen"
    bad["lessons"][0]["text"] = "Changed."
    problems = grade_module.check_audit(bad, events, SIGNING_KEY, out["audit_head"])["problems"]
    assert any("gates" in p for p in problems) and any("lessons" in p for p in problems)


# -- simulated pilot ----------------------------------------------------------------------

def gate(e, sid, it, lt, decision, reason, sign=None, note="Signed."):
    """One gate in two steps: the interviewer proposes `decision`, the leader signs it (or `sign`, a more
    cautious one). Returns the leader's signature reply."""
    e.record_gate(sid, it, decision, reason)
    return e.sign_gate(sid, lt, sign or decision, note)


def finish_sim(e, sid, it, lt, gates=GATES):
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, gates)
    gate(e, sid, it, lt, "fix", "Errors are still high after the stale data.")
    gate(e, sid, it, lt, "widen", "Errors are back under the leader's line.")
    e.record_lessons(sid, it, [
        {"text": "Out-of-date articles pushed errors up.", "quote": "handle-time 6.2 minutes, error-rate 3.1% wrong details", "source": "gate"},
        {"text": "Fixing worked.", "quote": "error-rate 0.2% wrong details", "source": "gate"},
        {"text": "The leader named a clear line.", "quote": FACTS[0]["statement"], "source": "transcript"}])
    return e.export_plan(sid, it)


def test_build_pilot_computes_weekly_values_on_the_server(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    pilot = [x for x in events_of(e, sid) if x["event"] == "pilot_proposed"][0]["data"]
    assert pilot["weekly"] == {"handle-time": [7.0, 6.6, 6.2, 5.8, 5.4, 5.0], "error-rate": [2.0, 3.3, 3.1, 1.4, 1.2, 1.0]}
    assert session_file(e, sid)["pilot"]["gate_index"] == 0
    assert "csat" not in pilot["weekly"]


def test_caller_cannot_supply_weekly_values(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, [m | {"weekly": [1, 2, 3, 4, 5, 6]} for m in PILOT_METRICS], GATES)
    pilot = session_file(e, sid)["pilot"]
    assert pilot["weekly"]["handle-time"][0] == 7.0 and "weekly" not in pilot["metrics"][0]


def test_a_simulated_pilot_needs_rules_on_every_gate_that_use_the_pilots_metrics(sim_started):
    e, sid, it, lt = sim_started
    no_rules = [{k: v for k, v in GATES[0].items() if k != "rules"}]
    with pytest.raises(StepError, match="rules"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, no_rules)
    other_metric = [GATES[0] | {"rules": [{"decision": "stop", "any": [{"metric": "csat", "op": "<", "threshold": 3}]}]}]
    with pytest.raises(StepError, match="pilot's own metrics"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, other_metric)
    bad = {"decision": "stop", "any": [{"metric": "error-rate", "op": "=", "threshold": 3}]}
    with pytest.raises(StepError, match="op must be"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, [GATES[0] | {"rules": [bad]}])
    with pytest.raises(StepError, match="unknown event"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, [GATES[0] | {"rules": [{"decision": "stop", "any": [{"event": "lightning"}]}]}])
    with pytest.raises(StepError, match="'all' or 'any'"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, [GATES[0] | {"rules": [{"decision": "stop"}]}])
    with pytest.raises(StepError, match="in order of week"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, GATES[::-1])
    with pytest.raises(StepError, match="cover 6 weeks"):
        e.build_pilot(sid, it, 8, PILOT_METRICS, GATES)
    with pytest.raises(StepError, match="no simulated results for output-quality"):
        e.build_pilot(sid, it, 6, [{"metric": "output-quality", "baseline": None, "target": 90}], GATES)
    assert session_file(e, sid)["stage"] == "signed_off"


def test_record_gate_refuses_a_mismatch_with_the_numbers_and_accepts_a_match(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    with pytest.raises(StepError) as err:
        e.record_gate(sid, it, "widen", "The leader wants to go wider.")
    assert "give 'fix'" in str(err.value) and "handle-time 6.2 minutes, error-rate 3.1% wrong details" in str(err.value)
    assert session_file(e, sid)["pilot"]["gate_index"] == 0 and len(events_of(e, sid)) == events_of(e, sid)[-1]["seq"] + 1
    assert not any(x["event"] in ("gate_proposed", "gate_signed") for x in events_of(e, sid))
    result = e.record_gate(sid, it, "fix", "Errors are still high.")
    assert result["summary"] == "Week 3: handle-time 6.2 minutes, error-rate 3.1% wrong details; stale-data happened; decision fix"
    assert session_file(e, sid)["stage"] == "gates"
    assert session_file(e, sid)["pilot"]["gate_index"] == 0      # a proposal doesn't decide the gate
    with pytest.raises(StepError, match="decision must be"):
        e.record_gate(sid, it, "pause", "Not a choice.")


def test_record_gate_is_interviewer_only_and_in_order(sim_started):
    e, sid, it, lt = sim_started
    with pytest.raises(StepError, match="session is at 'signed_off'"):
        e.record_gate(sid, it, "fix", "Too early.")
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    with pytest.raises(StepError, match="only the interviewer"):
        e.record_gate(sid, lt, "fix", "Leader cannot.")
    with pytest.raises(StepError, match="not valid"):
        e.record_gate(sid, "nope", "fix", "No token.")
    with pytest.raises(StepError, match="decide every gate"):
        e.record_lessons(sid, it, [])
    e.record_gate(sid, it, "fix", "First.")
    with pytest.raises(StepError, match="leader has to sign the week 3 gate"):
        e.record_gate(sid, it, "widen", "Too soon.")
    with pytest.raises(StepError, match="decide every gate"):
        e.record_lessons(sid, it, [])
    e.sign_gate(sid, lt, "fix", "Signed.")
    gate(e, sid, it, lt, "widen", "Second.")
    with pytest.raises(StepError, match="every gate is decided"):
        e.record_gate(sid, it, "widen", "Third.")


def test_gate_event_has_the_numbers_and_alternatives_for_all_three_choices(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    gate(e, sid, it, lt, "fix", "Errors are still high.")
    gate(e, sid, it, lt, "widen", "Errors are back under the line.")
    first, last = [x["data"] for x in events_of(e, sid) if x["event"] == "gate_signed"]
    assert first["gate"] == 0 and first["week"] == 3 and first["computed"] == first["decision"] == first["signed_decision"] == "fix"
    assert first["values"] == {"handle-time": [7.0, 6.6, 6.2], "error-rate": [2.0, 3.3, 3.1]}
    alts = {a["decision"]: a for a in first["alternatives"]}
    assert set(alts) == {"widen", "fix", "stop"}
    assert alts["fix"]["through_week"] == 5 and alts["fix"]["values"]["error-rate"] == 0.2   # next gate is week 5
    assert alts["widen"]["values"]["error-rate"] == 1.7 and alts["widen"]["scale"] == 2
    assert alts["stop"]["pilot_ends"] and alts["stop"]["through_week"] == 3
    assert last["values"]["error-rate"] == [2.0, 3.3, 3.1, 0.9, 0.2]   # the fix at week 3 shows in the later gate
    assert {a["through_week"] for a in last["alternatives"] if a["decision"] != "stop"} == {6}   # no next gate: the end


def test_a_stop_event_stops_the_pilot_and_goes_straight_to_lessons(tmp_path, monkeypatch):
    cards = tmp_path / "cards"
    cards.mkdir()
    (cards / f"{CARD_ID}.json").write_text(json.dumps(sim_card(near_miss=True)))
    monkeypatch.setattr(engine_module, "SCENARIO_DIRS", (cards,))
    e = Engine(tmp_path / "sessions")
    s = e.start_session(CARD_ID)
    sid, it, lt = s["session_id"], s["interviewer_token"], s["leader_token"]
    full_journey(e, sid, it, lt, pilot=False, extra_answer=GATE_ANSWER)
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES + [GATES[1] | {"week": 6}])
    gate(e, sid, it, lt, "fix", "Errors high.")
    with pytest.raises(StepError, match="stop event happened: near-miss"):
        e.record_gate(sid, it, "widen", "Looks fine.")
    result = gate(e, sid, it, lt, "stop", "A near-miss means we stop.")
    assert "record_lessons" in result["next"] and "near-miss happened" in result["summary"].replace("stale-data happened, ", "")
    with pytest.raises(StepError, match="every gate is decided"):
        e.record_gate(sid, it, "fix", "A third gate after a stop.")
    with pytest.raises(StepError, match="record each gate"):
        e.export_plan(sid, it)
    lines = result["gate_summaries"]
    e.record_lessons(sid, it, [{"text": f"Lesson {n}.", "quote": " ".join(lines[1].split()[:6]), "source": "gate"} for n in range(3)])
    assert e.export_plan(sid, it)["stage"] == "lessons_done"
    gates = run_from(events_of(e, sid))["gates"]
    assert [g["decision"] for g in gates] == ["fix", "stop"] and len(gates) == 2


def test_lessons_must_be_three_and_each_quote_must_be_real(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    gate(e, sid, it, lt, "fix", "First.")
    gate(e, sid, it, lt, "widen", "Second.")
    good = {"text": "A lesson.", "quote": "handle-time 6.2 minutes, error-rate 3.1% wrong details", "source": "gate"}
    with pytest.raises(StepError, match="exactly 3"):
        e.record_lessons(sid, it, [good, good])
    ungrounded_gate = good | {"quote": "handle-time 2 minutes, error-rate 0%"}
    with pytest.raises(StepError, match="lesson 2: .*gate summary"):
        e.record_lessons(sid, it, [good, ungrounded_gate, good])
    ungrounded_talk = {"text": "A lesson.", "quote": "We will triple the budget next year", "source": "transcript"}
    with pytest.raises(StepError, match="lesson 3: .*leader actually said"):
        e.record_lessons(sid, it, [good, good, ungrounded_talk])
    leader_quote_as_gate = good | {"quote": FACTS[0]["statement"]}
    with pytest.raises(StepError, match="gate summary"):
        e.record_lessons(sid, it, [good, good, leader_quote_as_gate])
    with pytest.raises(StepError, match="source must be"):
        e.record_lessons(sid, it, [good, good, good | {"source": "guess"}])
    with pytest.raises(StepError, match="at most 300"):
        e.record_lessons(sid, it, [good, good, good | {"text": "x" * 301}])
    with pytest.raises(StepError, match="text, quote and source"):
        e.record_lessons(sid, it, [good, good, {"text": "Only text."}])
    assert session_file(e, sid)["stage"] == "gates"


def test_export_needs_lessons_for_a_simulated_pilot_and_stays_idempotent(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    with pytest.raises(StepError, match="record each gate"):
        e.export_plan(sid, it)
    gate(e, sid, it, lt, "fix", "First.")
    with pytest.raises(StepError, match="record each gate"):
        e.export_plan(sid, it)
    gate(e, sid, it, lt, "widen", "Second.")
    with pytest.raises(StepError, match="record each gate"):
        e.export_plan(sid, it)
    e.record_lessons(sid, it, [{"text": "A lesson.", "quote": "handle-time 6.2 minutes, error-rate 3.1% wrong details", "source": "gate"}] * 3)
    first = e.export_plan(sid, it)
    assert first["stage"] == "lessons_done" and e.export_plan(sid, it) == first
    run = json.loads((e.dir / first["run_file"]).read_text())
    jsonschema.validate(run, RUN_SCHEMA)
    assert events_of(e, sid)[-1]["event"] == "exported"


def test_a_declined_simulated_plan_still_exports_directly(tmp_path, monkeypatch):
    cards = tmp_path / "cards"
    cards.mkdir()
    (cards / f"{CARD_ID}.json").write_text(json.dumps(sim_card()))
    monkeypatch.setattr(engine_module, "SCENARIO_DIRS", (cards,))
    e = Engine(tmp_path / "sessions")
    s = e.start_session(CARD_ID)
    sid, it, lt = s["session_id"], s["interviewer_token"], s["leader_token"]
    interview(e, sid, it, lt)
    e.score_plan(sid, it, "initial", scores_for(KEY["expected_scores"]))
    challenge_all(e, sid, it, lt)
    assert e.score_plan(sid, it, "final", scores_for(KEY["expected_scores"]))["verdict"] == "Not ready"
    e.sign_off(sid, lt, "decline", "Not ready, so declined.")
    out = e.export_plan(sid, it)
    run = json.loads((e.dir / out["run_file"]).read_text())
    assert out["stage"] == "declined" and not {"pilot", "gates", "lessons"} & set(run)


def test_the_eval_card_flow_without_sim_is_unchanged(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    gate = {"week": 3, "widen_if": "a", "fix_if": "b", "stop_if": "c"}
    reply = build_and_confirm(e, sid, it, lt, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}], [gate])
    assert reply["stage"] == "piloted" and "simulated" not in reply and "next_gate" not in reply
    saved = session_file(e, sid)
    assert saved["pilot"] == {"weeks": 6, "metrics": [{"metric": "handle-time", "baseline": 7, "target": 5}], "gates": [gate],
                              "confirmed_by_leader": True, "plan_digest": saved["pilot"]["plan_digest"]}
    with pytest.raises(StepError, match="no simulated results"):
        e.record_gate(sid, it, "fix", "There is nothing to decide.")
    with pytest.raises(StepError, match="no simulated results"):
        e.record_lessons(sid, it, [])
    out = e.export_plan(sid, it)
    assert out["stage"] == "piloted"
    run = json.loads((e.dir / out["run_file"]).read_text())
    assert "gates" not in run and "lessons" not in run and "forked_from" not in run and "weekly" not in run["pilot"]
    assert not any(x["event"] in ("gate_decided", "lessons_recorded") for x in events_of(e, sid))


def test_rules_are_optional_without_sim_but_checked_when_given(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    gate = {"week": 3, "widen_if": "a", "fix_if": "b", "stop_if": "c"}
    bad = gate | {"rules": [{"decision": "stop", "any": [{"metric": "csat", "op": "<", "threshold": 4}]}]}
    with pytest.raises(StepError, match="pilot's own metrics"):
        e.build_pilot(sid, it, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}], [bad])
    # The card's leader said: "Widen if handle time is under 5.5 and quality above 90%".
    unquoted = gate | {"rules": [{"decision": "widen", "any": [{"metric": "handle-time", "op": "<", "threshold": 5.5}]}]}
    with pytest.raises(StepError, match="quote"):
        e.build_pilot(sid, it, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}], [unquoted])
    invented = gate | {"rules": [{"decision": "widen", "quote": "Widen if handle time is under 5.5",
                                  "any": [{"metric": "handle-time", "op": "<", "threshold": 9}]}]}
    with pytest.raises(StepError, match="doesn't state the threshold 9"):
        e.build_pilot(sid, it, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}], [invented])
    not_said = gate | {"rules": [{"decision": "widen", "quote": "Widen if handle time is under 9",
                                  "any": [{"metric": "handle-time", "op": "<", "threshold": 9}]}]}
    with pytest.raises(StepError, match="quote"):
        e.build_pilot(sid, it, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}], [not_said])
    good = gate | {"rules": [{"decision": "widen", "quote": "Widen if handle time is under 5.5",
                              "any": [{"metric": "handle-time", "op": "<", "threshold": 5.5}]}]}
    build_and_confirm(e, sid, it, lt, 6, [{"metric": "handle-time", "baseline": 7, "target": 5}], [good])
    assert session_file(e, sid)["pilot"]["gates"][0]["rules"] == good["rules"]
    out = e.export_plan(sid, it)
    jsonschema.validate(json.loads((e.dir / out["run_file"]).read_text()), RUN_SCHEMA)


def test_a_sim_session_refuses_a_scenario_file_that_changed(sim_started, tmp_path):
    e, sid, it, lt = sim_started
    card = tmp_path / "cards" / f"{CARD_ID}.json"
    card.write_text(card.read_text().replace("Harbor", "Harbour"))
    with pytest.raises(StepError, match="scenario file has changed"):
        e.build_pilot(sid, it, 6, PILOT_METRICS, GATES)


# -- scenario validation ------------------------------------------------------------------

def test_validator_accepts_a_good_sim_block_and_every_existing_card():
    assert validate_scenario.check_scenario(sim_card()) == []
    assert validate_scenario.check_scenario(sim_card(near_miss=True)) == []
    for path in sorted((ROOT / "evals/cards").glob("card-*.json")) + [ROOT / "scenarios/demo/demo-01-global-investment-bank/scenario.json"]:
        assert validate_scenario.check_scenario(json.loads(path.read_text())) == [], path.name


def test_validator_reports_sim_problems():
    def problems(change):
        card = sim_card()
        change(card["pilot"]["sim"])
        return validate_scenario.check_scenario(card)

    assert any("must match the pilot's metrics" in p for p in problems(lambda s: s["metrics"].pop()))
    assert any("not one of the pilot's twists" in p for p in problems(lambda s: s["twists"][0].update(twist="near-miss")))
    assert any("starts in week 5" in p for p in problems(lambda s: s["twists"][0].update(start_week=5)))
    assert any("not a sim metric" in p for p in problems(lambda s: s["twists"][0]["effects"].update(adoption=3)))
    assert any("not a sim metric" in p for p in problems(lambda s: s["decisions"]["fix"]["effects"].update(adoption=3)))
    assert any("schema" in p for p in problems(lambda s: s["decisions"].pop("stop")))
    assert any("schema" in p for p in problems(lambda s: s["metrics"][0].pop("end")))
    assert any("schema" in p for p in problems(lambda s: s["decisions"]["widen"].update(scale=0)))


def test_interviewer_sees_gate_numbers_before_deciding(sim_started):
    """The interviewer gets each gate's numbers and the leader's rules before it decides, never only from a refusal."""
    e, sid, it, lt = sim_started
    built = build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    brief = built["next_gate"]
    assert brief["week"] == e._load(sid)[0]["pilot"]["gates"][0]["week"]
    assert set(brief["results_to_date"]) == {m["metric"] for m in e._load(sid)[0]["pilot"]["metrics"]}
    assert all(len(v) == brief["week"] for v in brief["results_to_date"].values())
    assert "your_rules" in brief and "decision" not in brief
    first = e._load(sid)[0]["pilot"]["gates"][0]
    from pilot_sim import evaluate
    decision = evaluate(first["rules"], {m: v[-1] for m, v in brief["results_to_date"].items()}, brief["events_so_far"])
    reply = e.record_gate(sid, it, decision, "applying the leader's rules to the week's numbers")
    assert reply["decision"] == decision and "next_gate" not in reply     # the next gate comes once the leader signs
    signed = e.sign_gate(sid, lt, decision, "Signed.")
    assert signed["signed"] == decision and signed["next_gate"]["week"] == e._load(sid)[0]["pilot"]["gates"][1]["week"]


def test_every_scenario_id_in_the_repo_is_unique():
    from scenarios import all_scenario_ids
    ids = all_scenario_ids()
    assert len(ids) == len(set(ids)) and len(ids) >= 19


def test_scenario_lookup_refuses_duplicates_mismatched_names_and_symlinks(tmp_path):
    from scenarios import ScenarioError, find_scenario
    cards, demos = tmp_path / "cards", tmp_path / "demo"
    (demos / "a").mkdir(parents=True)
    cards.mkdir()
    (cards / "card-x.json").write_text(json.dumps({"id": "card-x"}))
    (demos / "a" / "scenario.json").write_text(json.dumps({"id": "demo-y"}))
    assert find_scenario("card-x", (cards, demos)) == cards / "card-x.json"
    assert find_scenario("demo-y", (cards, demos)) == demos / "a" / "scenario.json"
    (demos / "b").mkdir()
    (demos / "b" / "scenario.json").write_text(json.dumps({"id": "demo-y"}))
    with pytest.raises(ScenarioError, match="more than once"):
        find_scenario("demo-y", (cards, demos))
    (cards / "card-z.json").write_text(json.dumps({"id": "card-other"}))
    with pytest.raises(ScenarioError, match="must match"):
        find_scenario("card-z", (cards, demos))
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "scenario.json").write_text(json.dumps({"id": "demo-sneaky"}))
    (demos / "link").symlink_to(outside, target_is_directory=True)
    assert find_scenario("demo-sneaky", (cards, demos)) is None


def test_incident_is_a_library_stop_event_and_near_miss_is_not():
    twists = {t["id"]: t for t in json.loads((ROOT / "scenarios/library/pilot_metrics.json").read_text())["twists"]}
    assert twists["incident"]["default_effects"]["stop_event"] is True
    assert twists["near-miss"]["default_effects"]["stop_event"] is False


def test_gate_lines_use_the_scenarios_own_units(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    result = gate(e, sid, it, lt, "fix", "Errors are still high after the stale data.")
    assert "% wrong details" in result["summary"]


def test_a_unit_that_could_read_as_a_gate_result_is_ignored():
    from engine import UNIT
    assert UNIT.match("% wrong details") and UNIT.match("hours per draft")
    assert not UNIT.match("% ; decision widen") and not UNIT.match("")


def test_a_rule_can_quote_numbers_given_in_different_answers():
    """Regression (external review, Dec 11): a widen rule whose numbers came in two answers (time and
    edits in the interview, a quality mark under challenge) couldn't be checked, so the 95% was dropped."""
    leader = ["We widen if prep is under 30 minutes and fewer than 20% of briefs are heavily edited.",
              "And quality has to reach 95% before we widen."]
    rule = {"decision": "widen", "all": [{"metric": "handle-time", "op": "<", "threshold": 30},
                                         {"metric": "error-rate", "op": "<", "threshold": 20},
                                         {"metric": "error-rate", "op": "<=", "threshold": 95}],
            "quote": ["widen if prep is under 30 minutes and fewer than 20%", "quality has to reach 95% before"]}
    assert Engine._rules([rule], ["handle-time", "error-rate"], "gate", leader)[0]["quote"] == rule["quote"]
    with pytest.raises(StepError, match="threshold 95"):
        Engine._rules([rule | {"quote": rule["quote"][:1]}], ["handle-time", "error-rate"], "gate", leader)
    with pytest.raises(StepError, match="up to 3"):
        Engine._rules([rule | {"quote": rule["quote"] * 2}], ["handle-time", "error-rate"], "gate", leader)


def test_a_week_number_cant_pass_as_a_threshold():
    """Regression (external review, Dec 11): "At weeks 4 and 8" let 4 and 8 pass as metric thresholds."""
    leader = ["At weeks 4 and 8 we widen if prep is under 30 minutes, over a 6-week pilot."]
    rule = {"decision": "widen", "all": [{"metric": "handle-time", "op": "<", "threshold": 4}],
            "quote": "At weeks 4 and 8 we widen if prep is under 30 minutes"}
    with pytest.raises(StepError, match="threshold 4"):
        Engine._rules([rule], ["handle-time"], "gate", leader)
    rule["all"][0]["threshold"] = 30
    assert Engine._rules([rule], ["handle-time"], "gate", leader)


def test_the_run_schema_allows_the_longest_projection():
    """Regression (external review, Dec 11): a 10-week pilot projects 4 weeks past its last gate, to week
    14, which the run schema capped at 12, so the export failed."""
    schema = json.loads((ROOT / "evals" / "graders" / "run.schema.json").read_text())
    scen = json.loads((ROOT / "scenarios" / "library" / "scenario.schema.json").read_text())
    found = []

    def walk(o, key=None):
        if isinstance(o, dict):
            if key in ("through_week", "weeks", "follow_weeks") and "maximum" in o:
                found.append((key, o["maximum"]))
            for k, v in o.items():
                walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
    walk(schema)
    through = min(m for k, m in found if k == "through_week")
    found.clear()
    walk(scen)
    longest = max(m for k, m in found if k == "weeks") + max(m for k, m in found if k == "follow_weeks")
    assert through >= longest


# -- the leader signs each gate ----------------------------------------------------------------------------

def test_a_gate_is_decided_only_when_the_leader_signs_it(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    with pytest.raises(StepError, match="no gate is waiting"):
        e.sign_gate(sid, lt, "fix", "Nothing proposed yet.")
    proposed = e.record_gate(sid, it, "fix", "Errors are still high.")
    assert "sign_gate" in proposed["next"]
    pilot = session_file(e, sid)["pilot"]
    assert pilot["gate_index"] == 0 and pilot["decisions"] == [] and pilot["pending_gate"]["decision"] == "fix"
    with pytest.raises(StepError, match="only the leader"):
        e.sign_gate(sid, it, "fix", "The interviewer can't sign.")
    with pytest.raises(StepError, match="decision must be"):
        e.sign_gate(sid, lt, "pause", "Not a choice.")
    with pytest.raises(StepError, match="note"):
        e.sign_gate(sid, lt, "fix", " ")
    signed = e.sign_gate(sid, lt, "fix", "Fix it first.")
    assert signed["signed"] == "fix" and signed["summary"] == proposed["summary"]
    pilot = session_file(e, sid)["pilot"]
    assert pilot["gate_index"] == 1 and "pending_gate" not in pilot
    assert pilot["decisions"][0]["signed_decision"] == "fix" and pilot["decisions"][0]["signed_note"] == "Fix it first."
    assert [x["event"] for x in events_of(e, sid)][-2:] == ["gate_proposed", "gate_signed"]


def test_a_leader_cannot_sign_a_less_cautious_gate_than_the_numbers_give(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    e.record_gate(sid, it, "fix", "Errors are still high.")
    with pytest.raises(StepError, match="more cautious"):
        e.sign_gate(sid, lt, "widen", "Let's go wider anyway.")
    pilot = session_file(e, sid)["pilot"]
    assert pilot["gate_index"] == 0 and "pending_gate" in pilot
    assert not any(x["event"] == "gate_signed" for x in events_of(e, sid))


def test_a_more_cautious_signature_is_final_and_later_numbers_and_lessons_follow_it(sim_started):
    from pilot_sim import weekly_values
    e, sid, it, lt = sim_started
    widen_first = [GATES[0] | {"rules": [{"decision": "widen", "any": [{"metric": "error-rate", "op": "<=", "threshold": 4}],
                                          "quote": STOP_QUOTE}]}, GATES[1]]
    built = build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, widen_first)
    assert built["next_gate"]["week"] == 3
    e.record_gate(sid, it, "widen", "Errors are under the line.")
    signed = e.sign_gate(sid, lt, "fix", "Fix before we widen.")      # more cautious than widen
    assert signed["signed"] == "fix" and signed["summary"].endswith("decision fix")
    first = session_file(e, sid)["pilot"]["decisions"][0]
    assert first["computed"] == first["decision"] == "widen" and first["signed_decision"] == "fix"
    sim = session_file(e, sid)["pilot"]
    ids = [m["metric"] for m in sim["metrics"]]
    by_signature = weekly_values(SIM, ids, 6, [(3, "fix")])
    by_proposal = weekly_values(SIM, ids, 6, [(3, "widen")])
    assert by_signature != by_proposal
    assert signed["next_gate"]["results_to_date"]["error-rate"] == by_signature["error-rate"][:5]
    gate(e, sid, it, lt, "widen", "Errors are back under the line.")
    assert run_from(events_of(e, sid))["gates"][0]["signed_decision"] == "fix"
    lines = signed["gate_summaries"]
    assert lines[0].endswith("decision fix")
    with pytest.raises(StepError, match="gate summary"):                    # the proposal's wording is no longer a line
        e.record_lessons(sid, it, [{"text": "L.", "quote": lines[0].replace("decision fix", "decision widen"),
                                    "source": "gate"}] * 3)
    e.record_lessons(sid, it, [{"text": "L.", "quote": lines[0], "source": "gate"}] * 3)
    jsonschema.validate(run_from(events_of(e, sid)), RUN_SCHEMA)


def test_signing_stop_ends_the_pilot(sim_started):
    e, sid, it, lt = sim_started
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    e.record_gate(sid, it, "fix", "Errors are still high.")
    out = e.sign_gate(sid, lt, "stop", "Too risky; stop here.")
    assert out["next_gate"] is None and "record_lessons" in out["next"]
    with pytest.raises(StepError, match="every gate is decided"):
        e.record_gate(sid, it, "fix", "A second gate after a stop.")
    e.record_lessons(sid, it, [{"text": "L.", "quote": out["summary"], "source": "gate"}] * 3)
    run = run_from(events_of(e, sid))
    assert [(g["decision"], g["signed_decision"]) for g in run["gates"]] == [("fix", "stop")]
    jsonschema.validate(run, RUN_SCHEMA)


def test_a_stop_forced_by_a_stop_event_cannot_be_changed(tmp_path, monkeypatch):
    cards = tmp_path / "cards"
    cards.mkdir()
    (cards / f"{CARD_ID}.json").write_text(json.dumps(sim_card(near_miss=True)))
    monkeypatch.setattr(engine_module, "SCENARIO_DIRS", (cards,))
    e = Engine(tmp_path / "sessions")
    s = e.start_session(CARD_ID)
    sid, it, lt = s["session_id"], s["interviewer_token"], s["leader_token"]
    full_journey(e, sid, it, lt, pilot=False, extra_answer=GATE_ANSWER)
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES + [GATES[1] | {"week": 6}])
    gate(e, sid, it, lt, "fix", "Errors high.")
    e.record_gate(sid, it, "stop", "A near-miss means we stop.")
    for other in ("widen", "fix"):
        with pytest.raises(StepError, match="stop event happened.*can't be changed"):
            e.sign_gate(sid, lt, other, "Carry on anyway.")
    assert e.sign_gate(sid, lt, "stop", "Stopping.")["signed"] == "stop"


def test_replaying_the_log_equals_the_session_with_a_proposal_waiting(sim_started):
    """The three mirrors (engine state, state_from, run_from) agree after each new event, not only at the end."""
    e, sid, it, lt = sim_started
    saved = lambda: {k: v for k, v in session_file(e, sid).items() if k not in ("id", "tokens")}   # noqa: E731
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    e.record_gate(sid, it, "fix", "Errors are still high.")
    assert "pending_gate" in saved()["pilot"] and state_from(events_of(e, sid)) == saved()
    e.sign_gate(sid, lt, "stop", "Stop.")
    assert state_from(events_of(e, sid)) == saved()


def test_replaying_the_log_equals_the_session_with_a_challenge_proposal_waiting(started):
    e, sid, it, lt = started
    interview(e, sid, it, lt)
    e.score_plan(sid, it, "initial", scores_for(KEY["expected_scores"]))
    quote = next(f["statement"] for f in FACTS if f["dimension"] == REPLIES[0]["dimension"])
    e.raise_challenge(sid, it, "cfo", REPLIES[0]["dimension"], quote, "Challenge.")
    e.save_answers(sid, it, "Challenge.")
    e.save_answers(sid, lt, REPLIES[0]["statement"])
    saved = lambda: {k: v for k, v in session_file(e, sid).items() if k not in ("id", "tokens")}   # noqa: E731
    e.resolve_challenge(sid, it, 0, "fixed", REPLIES[0]["statement"])
    assert saved()["challenges"][0]["status"] == "proposed" and state_from(events_of(e, sid)) == saved()
    run = run_from(events_of(e, sid))
    assert run["challenges"][0] | {} == {"challenger": "cfo", "dimension": REPLIES[0]["dimension"], "quote": quote,
                                         "text": "Challenge.", "status": "proposed", "proposed_status": "fixed",
                                         "resolution_quote": REPLIES[0]["statement"]}
    e.confirm_resolution(sid, lt, 0, "disputed")
    assert state_from(events_of(e, sid)) == saved()
    final = run_from(events_of(e, sid))["challenges"][0]
    assert final["status"] == "disputed" and final["proposed_status"] == "fixed"


def test_the_run_schema_accepts_the_new_fields_and_still_refuses_unknown_ones(sim_started):
    e, sid, it, lt = sim_started
    finish_sim(e, sid, it, lt)
    run = run_from(events_of(e, sid))
    jsonschema.validate(run, RUN_SCHEMA)
    assert all("signed_decision" in g for g in run["gates"]) and "cap_quote" in json.dumps(run["final"])
    bad = copy.deepcopy(run)
    bad["gates"][0]["signed_decision"] = "pause"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, RUN_SCHEMA)
    bad = copy.deepcopy(run)
    bad["challenges"][0]["surprise"] = 1
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, RUN_SCHEMA)


def test_last_turn_shows_what_waits_for_the_leader(sim_started, monkeypatch, capsys):
    import last_turn
    e, sid, it, lt = sim_started
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    build_and_confirm(e, sid, it, lt, 6, PILOT_METRICS, GATES)
    assert last_turn.main(["last_turn.py", sid]) == 0
    assert set(json.loads(capsys.readouterr().out)) == {"turn", "speaker", "text"}          # nothing waiting
    proposed = e.record_gate(sid, it, "fix", "Errors are still high.")
    assert last_turn.main(["last_turn.py", sid]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pending_gate"] == {"gate": 0, "week": 3, "proposed_decision": "fix", "summary": proposed["summary"]}
    e.sign_gate(sid, lt, "fix", "Signed.")
    assert last_turn.main(["last_turn.py", sid]) == 0
    assert "pending_gate" not in json.loads(capsys.readouterr().out)


def test_last_turn_shows_a_challenge_proposal_with_its_quote(started, monkeypatch, capsys):
    import last_turn
    e, sid, it, lt = started
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    interview(e, sid, it, lt)
    e.score_plan(sid, it, "initial", scores_for(KEY["expected_scores"]))
    quote = next(f["statement"] for f in FACTS if f["dimension"] == REPLIES[0]["dimension"])
    e.raise_challenge(sid, it, "cfo", REPLIES[0]["dimension"], quote, "Challenge.")
    e.save_answers(sid, it, "Challenge.")
    e.save_answers(sid, lt, REPLIES[0]["statement"])
    e.resolve_challenge(sid, it, 0, "fixed", REPLIES[0]["statement"])
    assert last_turn.main(["last_turn.py", sid]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pending_proposal"] == {"challenge_id": 0, "challenger": "cfo", "dimension": REPLIES[0]["dimension"],
                                       "challenge": "Challenge.", "proposed_status": "fixed",
                                       "quote": REPLIES[0]["statement"]}
    e.confirm_resolution(sid, lt, 0, "fixed")
    assert last_turn.main(["last_turn.py", sid]) == 0
    assert "pending_proposal" not in json.loads(capsys.readouterr().out)


def test_a_fork_cuts_before_any_proposal_and_a_forked_log_replays(started):
    """The fork's cut is the interviewer voicing the challenge; the leader's answer, the proposal and the
    confirmation all come after it, so a fork never carries the parent's resolution."""
    e, sid, head = parent_run(started)
    fork = e.fork_session(sid, 0, head)
    events = e._load(fork["session_id"])[1].events()
    assert not any(x["event"] in ("challenge_proposed", "challenge_resolved") for x in events)
    saved = {k: v for k, v in session_file(e, fork["session_id"]).items() if k not in ("id", "tokens")}
    assert saved["challenges"][0]["status"] == "open" and "proposed_status" not in saved["challenges"][0]
    out = finish_fork(e, fork["session_id"], (fork["interviewer_token"], fork["leader_token"]))
    assert out["stage"] == "piloted"
    kinds = [x["event"] for x in e._load(fork["session_id"])[1].events()]
    assert kinds.count("challenge_proposed") == kinds.count("challenge_resolved") == 3
