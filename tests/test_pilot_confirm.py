"""Tests for two rules: a final score can rise only so far per confirmed "fixed" challenge, and the pilot plan is
a proposal until the leader confirms it (confirm_pilot)."""

import json
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
sys.path.insert(0, str(ROOT / "scripts"))
import build_agents  # noqa: E402
import fidelity_input  # noqa: E402
import last_turn  # noqa: E402
import resume_brief  # noqa: E402
from audit import finished_problems, run_from, state_from  # noqa: E402
from engine import StepError  # noqa: E402
from test_engine import (FACTS, KEY, REPLIES, full_journey, interview, resolve, scores_for, started)  # noqa: E402,F401
from test_fork_and_sim import (GATES, PILOT_METRICS, RUN_SCHEMA, events_of, session_file, sim_started)  # noqa: E402,F401

RISK = "risk_and_controls"
RISK_ANSWER = next(r["statement"] for r in REPLIES if r["dimension"] == RISK)
PLAIN_GATE = [{"week": 3, "widen_if": "a", "fix_if": "b", "stop_if": "c"}]
PLAIN_METRICS = [{"metric": "handle-time", "baseline": 7, "target": 5}]


def mirror(e, sid):
    return {k: v for k, v in session_file(e, sid).items() if k not in ("id", "tokens")}


# -- A. how far a score may rise ---------------------------------------------------------------------

def to_final(e, sid, it, lt, start, extra_fixed_on_risk=0):
    """Interview, initial score with risk_and_controls at `start` (an int, or None for not enough information),
    the card's three challenges, then `extra_fixed_on_risk` more challenges on risk and controls, each fixed.
    Returns the final-score entries, with risk and controls ready to change."""
    interview(e, sid, it, lt)
    initial = scores_for(KEY["expected_scores"])
    initial[RISK] = ({"score": None, "rationale": "Not said.", "follow_up": "What controls are there?"} if start is None
                     else initial[RISK] | {"score": start})
    e.score_plan(sid, it, "initial", initial)
    for reply, status in zip(REPLIES, ("fixed", "fixed", "risk accepted")):
        quote = next(f["statement"] for f in FACTS if f["dimension"] == reply["dimension"])
        cid = e.raise_challenge(sid, it, "risk lead", reply["dimension"], quote, "Challenge.")["challenge_id"]
        e.save_answers(sid, it, "Challenge.")
        e.save_answers(sid, lt, reply["statement"])
        resolve(e, sid, it, lt, cid, status)
    for _ in range(extra_fixed_on_risk):
        quote = next(f["statement"] for f in FACTS if f["dimension"] == RISK)
        cid = e.raise_challenge(sid, it, "cfo", RISK, quote, "Another challenge.")["challenge_id"]
        e.save_answers(sid, it, "Another challenge.")
        e.save_answers(sid, lt, RISK_ANSWER)
        resolve(e, sid, it, lt, cid, "fixed")
    final = scores_for(KEY["expected_after"]["scores"], after=True)
    final[RISK]["cap_quote"] = final[RISK]["quote"]
    return final


def test_one_fixed_challenge_does_not_take_a_score_from_1_to_4(started):
    e, sid, it, lt = started
    final = to_final(e, sid, it, lt, 1)
    final[RISK]["score"] = 4
    with pytest.raises(StepError, match=r"risk_and_controls rose too far.*started at 1.*1 confirmed fixed challenge.*highest it can score is 3"):
        e.score_plan(sid, it, "final", final)
    assert session_file(e, sid)["stage"] == "scored_initial"   # nothing was recorded


def test_one_fixed_challenge_takes_a_score_from_1_to_3(started):
    e, sid, it, lt = started
    final = to_final(e, sid, it, lt, 1)
    final[RISK]["score"] = 3
    assert e.score_plan(sid, it, "final", final)["next"]
    assert session_file(e, sid)["final"]["scores"][RISK]["score"] == 3


def test_two_fixed_challenges_on_a_dimension_take_a_score_from_1_to_5(started):
    e, sid, it, lt = started
    final = to_final(e, sid, it, lt, 1, extra_fixed_on_risk=1)
    final[RISK]["score"] = 5
    e.score_plan(sid, it, "final", final)
    assert session_file(e, sid)["final"]["scores"][RISK]["score"] == 5


def test_one_fixed_challenge_is_not_borrowed_from_another_dimension(started):
    """Risk and controls has one fixed challenge of its own; the other dimension's fixed challenge doesn't add to it."""
    e, sid, it, lt = started
    final = to_final(e, sid, it, lt, 1)
    final[RISK]["score"] = 5
    with pytest.raises(StepError, match="risk_and_controls rose too far"):
        e.score_plan(sid, it, "final", final)


def test_not_enough_information_counts_as_1_for_the_limit(started):
    e, sid, it, lt = started
    final = to_final(e, sid, it, lt, None)
    final[RISK]["score"] = 4
    with pytest.raises(StepError, match=r"started at 1.*highest it can score is 3"):
        e.score_plan(sid, it, "final", final)
    final[RISK]["score"] = 3
    e.score_plan(sid, it, "final", final)
    assert session_file(e, sid)["final"]["scores"][RISK]["score"] == 3


def test_a_rise_of_two_from_a_higher_start_is_still_allowed(started):
    """The card's own key: risk and controls 2 to 4 with one fixed challenge."""
    e, sid, it, lt = started
    final = to_final(e, sid, it, lt, 2)
    assert final[RISK]["score"] == 4
    e.score_plan(sid, it, "final", final)


# -- B. the leader confirms the pilot plan -------------------------------------------------------------

def digest(e, sid):
    """The plan_digest the leader is shown with the pending plan."""
    return e._load(sid)[0]["pilot"]["plan_digest"]


def propose(e, sid, it, metrics=PLAIN_METRICS, gates=PLAIN_GATE):
    return e.build_pilot(sid, it, 6, metrics, gates)


def test_build_pilot_is_a_proposal_and_shows_the_whole_plan(sim_started):
    e, sid, it, lt = sim_started
    reply = propose(e, sid, it, PILOT_METRICS, GATES)
    assert reply["stage"] == "pilot_proposed" and reply["simulated"] is True and "next_gate" not in reply
    plan = reply["pilot_plan"]
    assert plan["weeks"] == 6 and "weekly" not in plan and "weekly" not in json.dumps(reply)
    assert [(m["metric"], m["baseline"], m["target"]) for m in plan["metrics"]] == [("handle-time", 7, 5), ("error-rate", 1.5, 1)]
    assert plan["metrics"][0]["unit"]
    assert [(g["widen_if"], g["fix_if"], g["stop_if"]) for g in plan["gates"]] == [(g["widen_if"], g["fix_if"], g["stop_if"]) for g in GATES]
    assert plan["gates"][0]["rules"] == GATES[0]["rules"] and plan["gates"][0]["rules"][0]["quote"]
    assert session_file(e, sid)["stage"] == "pilot_proposed" and "gate_index" not in session_file(e, sid)["pilot"]


def test_no_gate_lessons_or_export_before_the_leader_confirms(sim_started):
    e, sid, it, lt = sim_started
    propose(e, sid, it, PILOT_METRICS, GATES)
    with pytest.raises(StepError, match="leader has to confirm the pilot plan first"):
        e.record_gate(sid, it, "fix", "Errors are high.")
    with pytest.raises(StepError, match="leader has to confirm the pilot plan first"):
        e.record_lessons(sid, it, [])
    with pytest.raises(StepError, match="leader has to confirm the pilot plan"):
        e.export_plan(sid, it)
    with pytest.raises(StepError, match="pilot plan first"):
        e.sign_gate(sid, lt, "fix", "Signed.")
    with pytest.raises(StepError, match="can't build the pilot now"):   # a plan already waits
        propose(e, sid, it, PILOT_METRICS, GATES)
    assert session_file(e, sid)["stage"] == "pilot_proposed"
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid))
    assert e.record_gate(sid, it, "fix", "Errors are high.")["decision"] == "fix"


def test_no_export_for_a_plan_without_simulated_results_until_confirmed(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    propose(e, sid, it)
    with pytest.raises(StepError, match="leader has to confirm the pilot plan"):
        e.export_plan(sid, it)
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid), "Matches what I said.")
    out = e.export_plan(sid, it)
    run = json.loads((e.dir / out["run_file"]).read_text())
    assert run["pilot"]["confirmed_by_leader"] is True and run["pilot"]["leader_note"] == "Matches what I said."
    jsonschema.validate(run, RUN_SCHEMA)


def test_export_refuses_a_pilot_with_no_confirmation_in_the_log(started):
    """Even if the saved stage were changed to a finished one, the signed log must hold the leader's confirmation."""
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    propose(e, sid, it)
    path = e.dir / sid / "session.json"
    s = json.loads(path.read_text())
    s["stage"] = "piloted"
    path.write_text(json.dumps(s))
    with pytest.raises(StepError, match="no leader confirmation"):
        e.export_plan(sid, it)


def test_only_the_leader_can_confirm_and_only_the_interviewer_can_propose(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    with pytest.raises(StepError, match="only the interviewer can build the pilot"):
        e.build_pilot(sid, lt, 6, PLAIN_METRICS, PLAIN_GATE)
    with pytest.raises(StepError, match="session is at 'signed_off'"):   # nothing proposed yet
        e.confirm_pilot(sid, lt, "confirm", "0" * 64)
    propose(e, sid, it)
    for decision in ("confirm", "reject"):
        with pytest.raises(StepError, match="only the leader can confirm the pilot plan"):
            e.confirm_pilot(sid, it, decision, digest(e, sid), "I am the interviewer.")
    with pytest.raises(StepError, match="not valid"):
        e.confirm_pilot(sid, "not-a-token", "confirm", digest(e, sid))
    assert session_file(e, sid)["stage"] == "pilot_proposed"
    with pytest.raises(StepError, match="'confirm' or 'reject'"):
        e.confirm_pilot(sid, lt, "approve", digest(e, sid))
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid))
    with pytest.raises(StepError, match="session is at 'piloted'"):   # answered once
        e.confirm_pilot(sid, lt, "confirm", digest(e, sid))


def test_reject_clears_the_plan_and_the_interviewer_proposes_again(sim_started):
    e, sid, it, lt = sim_started
    propose(e, sid, it, PILOT_METRICS, GATES)
    with pytest.raises(StepError, match="say in the note what"):
        e.confirm_pilot(sid, lt, "reject", digest(e, sid))
    with pytest.raises(StepError, match="say in the note what"):
        e.confirm_pilot(sid, lt, "reject", digest(e, sid), "   ")
    rejected = e.confirm_pilot(sid, lt, "reject", digest(e, sid), "The widen rule is 6 minutes, not 5.")
    assert rejected["stage"] == "signed_off" and "next_gate" not in rejected
    saved = session_file(e, sid)
    assert saved["pilot"] is None and saved["stage"] == "signed_off"
    with pytest.raises(StepError, match="session is at 'signed_off'"):
        e.record_gate(sid, it, "fix", "No pilot yet.")
    with pytest.raises(StepError, match="build the pilot before exporting"):
        e.export_plan(sid, it)
    again = propose(e, sid, it, [PILOT_METRICS[0] | {"target": 4.5}, PILOT_METRICS[1]], GATES)
    assert again["pilot_plan"]["metrics"][0]["target"] == 4.5
    confirmed = e.confirm_pilot(sid, lt, "confirm", digest(e, sid))
    assert confirmed["stage"] == "piloted" and confirmed["next_gate"]["week"] == 3
    assert session_file(e, sid)["pilot"]["metrics"][0]["target"] == 4.5
    names = [x["event"] for x in events_of(e, sid) if x["event"].startswith("pilot_")]
    assert names == ["pilot_proposed", "pilot_rejected", "pilot_proposed", "pilot_confirmed"]
    assert [x["role"] for x in events_of(e, sid) if x["event"] in ("pilot_rejected", "pilot_confirmed")] == ["leader", "leader"]


def test_the_three_mirrors_agree_with_a_pending_plan_and_after_confirm_and_reject(sim_started):
    e, sid, it, lt = sim_started
    assert state_from(events_of(e, sid)) == mirror(e, sid)
    propose(e, sid, it, PILOT_METRICS, GATES)
    assert state_from(events_of(e, sid)) == mirror(e, sid) and mirror(e, sid)["stage"] == "pilot_proposed"
    assert "pilot" not in run_from(events_of(e, sid))      # nothing about the pilot is final yet
    e.confirm_pilot(sid, lt, "reject", digest(e, sid), "A target is wrong.")
    assert state_from(events_of(e, sid)) == mirror(e, sid) and mirror(e, sid)["pilot"] is None
    assert "pilot" not in run_from(events_of(e, sid))
    propose(e, sid, it, PILOT_METRICS, GATES)
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid), "All of it matches.")
    assert state_from(events_of(e, sid)) == mirror(e, sid)
    pilot = mirror(e, sid)["pilot"]
    assert pilot["confirmed_by_leader"] is True and pilot["leader_note"] == "All of it matches." and pilot["gate_index"] == 0
    run = run_from(events_of(e, sid))
    assert run["pilot"]["confirmed_by_leader"] is True and run["pilot"]["leader_note"] == "All of it matches."
    assert run["pilot"]["weekly"] and "gate_index" not in run["pilot"]
    jsonschema.validate(run, RUN_SCHEMA)
    e.record_gate(sid, it, "fix", "Errors are high.")
    assert state_from(events_of(e, sid)) == mirror(e, sid)


def test_the_mirrors_agree_for_a_plan_without_simulated_results_and_without_a_note(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    propose(e, sid, it)
    assert state_from(events_of(e, sid)) == mirror(e, sid)
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid))
    assert state_from(events_of(e, sid)) == mirror(e, sid)
    assert mirror(e, sid)["pilot"] == {"weeks": 6, "metrics": PLAIN_METRICS, "gates": PLAIN_GATE, "confirmed_by_leader": True,
                                     "plan_digest": digest(e, sid)}
    assert "leader_note" not in run_from(events_of(e, sid))["pilot"]


def test_last_turn_prints_the_whole_pending_plan_for_the_leader(sim_started, monkeypatch, capsys):
    e, sid, it, lt = sim_started
    monkeypatch.setenv("AIRP_SESSIONS_DIR", str(e.dir))
    proposed = propose(e, sid, it, PILOT_METRICS, GATES)
    assert last_turn.main(["last_turn.py", sid]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pending_pilot"] == proposed["pilot_plan"]
    assert out["pending_pilot"]["gates"][1]["rules"][0]["quote"] and '"weekly"' not in json.dumps(out)
    e.confirm_pilot(sid, lt, "reject", digest(e, sid), "A rule is wrong.")
    assert last_turn.main(["last_turn.py", sid]) == 0
    assert "pending_pilot" not in json.loads(capsys.readouterr().out)
    propose(e, sid, it, PILOT_METRICS, GATES)
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid))
    assert last_turn.main(["last_turn.py", sid]) == 0
    assert "pending_pilot" not in json.loads(capsys.readouterr().out)


def test_resume_brief_shows_a_pilot_plan_that_is_pending_at_the_cut():
    """A fork is cut at a challenge, long before any pilot, so this never happens in a real run; the brief still
    prints the whole plan if it ever did, and clears it once it is answered."""
    plan = {"weeks": 6, "metrics": PLAIN_METRICS, "gates": PLAIN_GATE, "weekly": {"handle-time": [7]}}
    start = {"seq": 0, "event": "session_started", "role": "system", "data": {}}
    forked = {"seq": 1, "event": "forked_from", "role": "system", "data": {"cut_seq": 2}}
    proposed = {"seq": 2, "event": "pilot_proposed", "role": "interviewer", "data": plan}
    turn = {"seq": 3, "event": "turn", "role": "interviewer", "data": {"speaker": "tool", "text": "Q?"}}
    brief = resume_brief.build([start, forked, proposed, turn])
    assert brief["pending_pilot"] == {k: v for k, v in plan.items() if k != "weekly"}
    answered = {"seq": 3, "event": "pilot_rejected", "role": "leader", "data": {"note": "Wrong."}}
    turn["seq"] = 4
    assert "pending_pilot" not in resume_brief.build([start, forked | {"data": {"cut_seq": 3}}, proposed, answered, turn])


def test_fidelity_input_carries_each_pilot_answer_with_its_plan(sim_started):
    e, sid, it, lt = sim_started
    propose(e, sid, it, PILOT_METRICS, GATES)
    e.confirm_pilot(sid, lt, "reject", digest(e, sid), "The stop rule isn't what I said.")
    propose(e, sid, it, PILOT_METRICS, GATES)
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid), "Matches.")
    out = fidelity_input.build({"x": 1}, events_of(e, sid))
    first, second = out["pilot_confirmations"]
    assert (first["decision"], first["note"]) == ("reject", "The stop rule isn't what I said.")
    assert (second["decision"], second["note"]) == ("confirm", "Matches.")
    assert second["plan"]["gates"][0]["rules"] == GATES[0]["rules"] and second["plan"]["metrics"][0]["baseline"] == 7
    assert '"weekly"' not in json.dumps(out) and first["after_turn"] == len(out["turns"]) - 1
    assert "pilot_confirmations" in fidelity_input.READING_RULE


def test_fidelity_input_has_no_pilot_answers_for_a_run_without_a_pilot(started):
    e, sid, it, lt = started
    interview(e, sid, it, lt)
    assert fidelity_input.build({}, events_of(e, sid))["pilot_confirmations"] == []


def test_the_fidelity_rubric_judges_pilot_plan_answers():
    text = (ROOT / "evals/graders/model_rubrics/leader_fidelity.md").read_text()
    assert "pilot_confirmations" in text and "A confirmation is faithful if the plan matches the script" in text
    assert "A rejection is faithful if something in the plan doesn't match" in text


def test_a_finished_log_needs_the_leaders_confirmation_of_every_pilot_plan(sim_started):
    e, sid, it, lt = sim_started
    propose(e, sid, it, PILOT_METRICS, GATES)
    events = events_of(e, sid)
    done = [{"event": "exported", "role": "system", "data": {}}]
    assert any("never confirmed" in p for p in finished_problems(events + done))
    e.confirm_pilot(sid, lt, "confirm", digest(e, sid))
    assert not any("pilot" in p for p in finished_problems(events_of(e, sid) + done))
    forged = [x | {"role": "interviewer"} if x["event"] == "pilot_confirmed" else x for x in events_of(e, sid)]
    assert any("someone other than the leader" in p for p in finished_problems(forged + done))


def test_logs_from_before_the_confirmation_step_still_replay():
    start = {"event": "session_started", "role": "system",
             "data": {"scenario_id": "x-card", "model": "m", "prompt_version": "p", "code_fingerprint": "f", "scenario_hash": "h"}}
    old = {"event": "pilot_built", "role": "interviewer", "data": {"weeks": 6, "metrics": PLAIN_METRICS, "gates": PLAIN_GATE}}
    assert state_from([start, old])["stage"] == "piloted"
    assert run_from([start, old])["pilot"] == old["data"]
    # replay still works, but a log graded on current code must not hold the legacy event
    assert any("pilot_built" in p for p in finished_problems([start, old, {"event": "exported", "role": "system", "data": {}}]))


def test_agents_and_server_give_the_leader_confirm_pilot_and_not_the_interviewer():
    import asyncio
    import server
    assert "confirm_pilot" in build_agents.LEADER_TOOLS and "confirm_pilot" not in build_agents.INTERVIEWER_TOOLS
    leader = (ROOT / ".claude/agents/rollout-leader.md").read_text()
    interviewer = (ROOT / ".claude/agents/rollout-interviewer.md").read_text()
    assert "mcp__ai-rollout-planner__confirm_pilot" in leader and "confirm_pilot" not in interviewer.split("# The rubric")[0].split("tools:")[1].split("\n")[0]
    assert "only if every rule, target and baseline matches what the script says" in leader
    assert "reject" in leader and "note saying what doesn't match" in leader
    assert "until the leader confirms the plan" in interviewer
    assert "confirm_pilot" in {t.name for t in asyncio.run(server.mcp.list_tools())}


def test_the_interviewer_and_scoring_rules_state_the_rise_limit():
    assert "at most 2 points above its initial score" in (ROOT / ".claude/agents/rollout-interviewer.md").read_text()
    assert "at most 2 points above its initial score" in (ROOT / "skills/rollout-rubric/scoring.md").read_text()


# -- C. event order, and the confirmation tied to the plan -------------------------------------------

import hashlib  # noqa: E402

from audit import plan_digest  # noqa: E402

START = {"event": "session_started", "role": "system", "seq": 0,
         "data": {"scenario_id": "x-card", "model": "m", "prompt_version": "p", "code_fingerprint": "f", "scenario_hash": "h"}}
DONE = {"event": "exported", "role": "system", "data": {}}
PLAN = {"weeks": 6, "metrics": PLAIN_METRICS, "gates": PLAIN_GATE}


def ev(kind, role="leader", **data):
    return {"event": kind, "role": role, "data": data}


def approve(decision="approve"):
    return ev("signed_off", decision=decision, note="ok")


def proposed(digest="d1"):
    return ev("pilot_proposed", "interviewer", **PLAN, plan_digest=digest)


def confirmed(digest="d1"):
    return ev("pilot_confirmed", plan_digest=digest)


def rejected(digest="d1"):
    return ev("pilot_rejected", plan_digest=digest, note="no")


def gate():
    return ev("gate_proposed", "interviewer", gate=0, week=3)


def problems(*events):
    return finished_problems([START, *events, DONE])


def test_a_finished_log_in_the_right_order_has_no_problems():
    assert problems(approve(), proposed(), confirmed()) == []
    assert problems(approve(), proposed(), rejected(), proposed("d2"), confirmed("d2"), gate()) == []
    assert problems(approve("decline")) == []


def test_finished_problems_needs_signoff_then_proposal_then_confirmation_then_gates():
    assert any("no sign-off" in p for p in problems(proposed(), confirmed()))
    assert any("before the leader approved" in p for p in problems(proposed(), confirmed()))
    assert any("before the leader approved" in p for p in problems(approve("decline"), proposed(), confirmed()))
    assert any("no confirmed pilot plan" in p for p in problems(approve()))
    assert any("before the leader confirmed" in p for p in problems(approve(), proposed(), gate(), confirmed()))
    assert any("before the leader confirmed" in p for p in problems(approve(), gate()))
    # a rejection sends it back to needing a new proposal
    assert any("before the leader confirmed" in p for p in problems(approve(), proposed(), rejected(), gate()))
    assert any("no confirmed pilot plan" in p for p in problems(approve(), proposed(), rejected()))


def test_finished_problems_flags_an_answer_with_no_pending_proposal():
    assert any("no pilot plan waiting" in p for p in problems(approve(), confirmed()))
    assert any("no pilot plan waiting" in p for p in problems(approve(), rejected()))
    assert any("no pilot plan waiting" in p for p in problems(approve(), proposed(), confirmed(), confirmed()))


def test_finished_problems_flags_the_legacy_pilot_built_event():
    old = ev("pilot_built", "interviewer", **PLAN)
    assert any("pilot_built" in p for p in problems(approve(), old))


def test_finished_problems_flags_a_digest_that_is_not_the_proposals():
    assert any("digest mismatch" in p for p in problems(approve(), proposed("d1"), confirmed("d2")))
    assert any("digest mismatch" in p for p in problems(approve(), proposed("d1"), rejected("d2")))
    assert any("digest mismatch" in p for p in problems(approve(), proposed("d1"), ev("pilot_confirmed")))


@pytest.mark.parametrize("log", [
    [ev("pilot_confirmed", plan_digest="d")],
    [ev("pilot_rejected", plan_digest="d")],
    [proposed(), confirmed(), confirmed()],
    [proposed(), rejected(), rejected()],
    [proposed(), confirmed(), proposed("d2")],
    [gate()],
    [ev("gate_signed", gate=0)],
    [ev("lessons_recorded", lessons=[])],
    [proposed(), gate(), confirmed()],
    [proposed(), rejected(), gate()],
])
def test_replay_refuses_impossible_orderings(log):
    with pytest.raises(ValueError):
        state_from([START, *log])
    with pytest.raises(ValueError):
        run_from([START, *log])


def test_run_from_clears_the_proposal_on_confirm():
    with pytest.raises(ValueError):   # a second confirm can't reuse the first proposal
        run_from([START, proposed(), confirmed(), confirmed()])
    assert run_from([START, proposed(), confirmed()])["pilot"]["confirmed_by_leader"] is True


def test_build_pilot_shows_and_logs_a_digest_of_the_plan_the_leader_sees(sim_started):
    e, sid, it, lt = sim_started
    reply = propose(e, sid, it, PILOT_METRICS, GATES)
    shown = hashlib.sha256(json.dumps(reply["pilot_plan"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert reply["plan_digest"] == shown == plan_digest(reply["pilot_plan"])
    assert [x for x in events_of(e, sid) if x["event"] == "pilot_proposed"][-1]["data"]["plan_digest"] == shown
    assert last_turn.pending(e, session_file(e, sid), events_of(e, sid))["pending_pilot_digest"] == shown
    fork = [START, ev("forked_from", "system", cut_seq=2), events_of(e, sid)[-1],
            ev("turn", "interviewer", speaker="tool", text="Here is the plan.")]
    assert fork[2]["event"] == "pilot_proposed"
    assert resume_brief.build(fork)["pending_pilot_digest"] == shown


def test_confirm_pilot_refuses_a_digest_that_is_not_the_pending_plans(started):
    e, sid, it, lt = started
    full_journey(e, sid, it, lt, pilot=False)
    first = propose(e, sid, it)["plan_digest"]
    for bad in ("0" * 64, "", first[:-1], first.upper()):
        with pytest.raises(StepError, match="plan_digest"):
            e.confirm_pilot(sid, lt, "confirm", bad)
    with pytest.raises(StepError, match="plan_digest"):
        e.confirm_pilot(sid, lt, "reject", "0" * 64, "Nope.")
    assert session_file(e, sid)["stage"] == "pilot_proposed"
    e.confirm_pilot(sid, lt, "reject", first, "Wrong target.")
    second = e.build_pilot(sid, it, 6, [{"metric": "handle-time", "baseline": 7, "target": 4}], PLAIN_GATE)["plan_digest"]
    assert second != first
    with pytest.raises(StepError, match="plan_digest"):   # the answer to the old plan can't confirm the new one
        e.confirm_pilot(sid, lt, "confirm", first)
    e.confirm_pilot(sid, lt, "confirm", second)
    confirm_event = [x for x in events_of(e, sid) if x["event"] == "pilot_confirmed"][-1]
    assert confirm_event["data"]["plan_digest"] == second
    assert run_from(events_of(e, sid))["pilot"]["plan_digest"] == second
    assert state_from(events_of(e, sid)) == mirror(e, sid)


def test_the_leader_is_told_to_pass_the_plan_digest():
    import asyncio
    import server
    leader = (ROOT / ".claude/agents/rollout-leader.md").read_text()
    assert "`plan_digest` shown with the plan, copied exactly" in leader
    tool = next(t for t in asyncio.run(server.mcp.list_tools()) if t.name == "confirm_pilot")
    assert "plan_digest" in tool.inputSchema["properties"] and "plan_digest" in tool.inputSchema["required"]
    assert "plan_digest" in (ROOT / "evals/RUNBOOK.md").read_text()


def test_finished_problems_flags_a_proposal_without_digest_and_a_double_proposal():
    """Dec 13 review: every proposal must carry a plan digest, and a second proposal can't arrive while one waits."""
    from audit import finished_problems
    base = [{"event": "signed_off", "role": "leader", "data": {"decision": "approve"}}]
    no_digest = base + [{"event": "pilot_proposed", "role": "interviewer", "data": {}},
                        {"event": "pilot_confirmed", "role": "leader", "data": {}},
                        {"event": "exported", "role": "interviewer", "data": {}}]
    assert any("without a plan digest" in p for p in finished_problems(no_digest))
    double = base + [{"event": "pilot_proposed", "role": "interviewer", "data": {"plan_digest": "a" * 64}},
                     {"event": "pilot_proposed", "role": "interviewer", "data": {"plan_digest": "b" * 64}},
                     {"event": "pilot_confirmed", "role": "leader", "data": {"plan_digest": "b" * 64}},
                     {"event": "exported", "role": "interviewer", "data": {}}]
    assert any("still waiting" in p for p in finished_problems(double))
