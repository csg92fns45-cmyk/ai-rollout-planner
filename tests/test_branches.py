"""Tests for the demo-run harness: branch answers for the leader, the leader check for a fork, the
expected results (derived keys) a fork is graded against, and a fake end-to-end demo run."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
sys.path.insert(0, str(ROOT / "scripts"))
import branches  # noqa: E402
import fidelity_input  # noqa: E402
import leader_brief  # noqa: E402
import suite  # noqa: E402
from branches import BranchError, derived_key  # noqa: E402
from engine import Engine, StepError  # noqa: E402
from test_engine import build_and_confirm, resolve  # noqa: E402
from rules import CAPS, verdict  # noqa: E402
from scenarios import answer_key_for, find_scenario  # noqa: E402

DEMO_DIR = ROOT / "scenarios" / "demo"
DEMO1 = "demo-01-lindenshaw-capital"
CARD = "card-02-harbor-and-pine"
DP, QT = "data-permission", "quality-test"


def demo(scenario_id):
    path = find_scenario(scenario_id)
    return path, json.loads(path.read_text()), json.loads(answer_key_for(path).read_text())


def branch_file(path):
    return json.loads((path.parent / "branches.json").read_text())


def all_demos():
    return sorted(json.loads(p.read_text())["id"] for p in DEMO_DIR.glob("*/scenario.json"))


def responses(brief_):
    return brief_["leader_script"]["challenge_responses"]


def run_brief(capsys, *args):
    code = leader_brief.main(["leader_brief.py", *args])
    out = capsys.readouterr()
    return code, (json.loads(out.out) if out.out else None), out.err


# -- 1. the leader's brief with branch answers ----------------------------------------------

def test_without_branch_the_brief_is_what_it_was_for_a_card_and_for_a_demo(capsys):
    for sid in (CARD, DEMO1):
        path, scenario, _ = demo(sid)
        code, out, _ = run_brief(capsys, sid)
        assert code == 0 and out == leader_brief.brief(scenario)
    assert '"covers"' not in json.dumps(out)


def test_a_branch_swaps_exactly_the_planted_challenge_response(capsys):
    path, scenario, key = demo(DEMO1)
    bps = {b["id"]: b for b in branch_file(path)["branch_points"]}
    main = responses(leader_brief.brief(scenario))
    for option, kind in (("revise", "fix"), ("accept_risk", "accept_risk"), ("push_back", "push_back")):
        code, out, _ = run_brief(capsys, DEMO1, "--branch", f"{QT}={option}")
        assert code == 0
        got = responses(out)
        assert got[2]["statement"] == bps[QT]["responses"][option]["statement"] and got[2]["response"] == kind
        assert got[2]["dimension"] == main[2]["dimension"] and got[2]["topic"] == main[2]["topic"]
        assert "covers" not in got[2]
        assert got[:2] == main[:2]                                  # nothing else moves
        assert {k: v for k, v in out.items() if k != "leader_script"} == \
               {k: v for k, v in leader_brief.brief(scenario).items() if k != "leader_script"}


def test_choices_carry_forward(capsys):
    path, scenario, _ = demo(DEMO1)
    bps = {b["id"]: b for b in branch_file(path)["branch_points"]}
    code, out, _ = run_brief(capsys, DEMO1, "--branch", f"{DP}=accept_risk", "--branch", f"{QT}=push_back")
    got = responses(out)
    assert code == 0
    assert (got[0]["response"], got[0]["statement"]) == ("accept_risk", bps[DP]["responses"]["accept_risk"]["statement"])
    assert (got[2]["response"], got[2]["statement"]) == ("push_back", bps[QT]["responses"]["push_back"]["statement"])
    assert got[1] == responses(leader_brief.brief(scenario))[1]


def test_demo_4_and_5_branches_find_their_own_response_slot(capsys):
    for sid, bp in (("demo-04-alderway-strategy", "pilot-stop-rule"), ("demo-05-rowanby-software", "ownership")):
        path, scenario, key = demo(sid)
        point = next(b for b in branch_file(path)["branch_points"] if b["id"] == bp)
        index = next(p["response_index"] for p in key["planted"] if p["weakness"] == point["planted_weakness"])
        code, out, _ = run_brief(capsys, sid, "--branch", f"{bp}=push_back")
        assert code == 0 and responses(out)[index]["response"] == "push_back"
        assert responses(out)[index]["dimension"] == point["dimension"]


def test_every_challenge_branch_in_every_demo_maps_to_one_response():
    for sid in all_demos():
        path, scenario, key = demo(sid)
        for bp in branch_file(path)["branch_points"]:
            if "week" in bp:
                continue
            index = branches.response_slot(bp, key, scenario["leader_script"]["challenge_responses"])
            assert scenario["leader_script"]["challenge_responses"][index]["dimension"] == bp["dimension"]


@pytest.mark.parametrize("args, message", [
    ([DEMO1, "--branch", "no-such-point=revise"], "no branch point named"),
    ([DEMO1, "--branch", f"{DP}=agree"], "unknown option"),
    ([DEMO1, "--branch", f"{DP}=revise", "--branch", f"{DP}=push_back"], "chosen twice"),
    ([DEMO1, "--branch", f"{DP}=revise", "--branch", f"{DP}=revise"], "chosen twice"),
    ([CARD, "--branch", f"{DP}=revise"], "eval card"),
    (["demo-06-sablewood-software", "--branch", "gate-week-4=revise"], "pilot gate"),
    (["demo-06-sablewood-software", "--branch", "gate-week-4=push_back"], "simulator"),
    ([DEMO1, "--branch", "Data Permission=revise"], "must look like"),
    ([DEMO1, "--branch", f"{DP}"], "must look like"),
])
def test_brief_refusals(capsys, args, message):
    code, out, err = run_brief(capsys, *args)
    assert code == 1 and out is None and message in err


def test_brief_usage_and_unknown_scenario(capsys):
    assert run_brief(capsys)[0] == 2
    assert run_brief(capsys, DEMO1, "--branch")[0] == 2
    assert run_brief(capsys, "../x")[0] == 2
    assert run_brief(capsys, DEMO1, "extra")[0] == 2
    code, _, err = run_brief(capsys, "demo-99-nothing")
    assert code == 1 and "No scenario named" in err


def test_a_missing_or_ambiguous_mapping_is_refused():
    path, scenario, key = demo(DEMO1)
    bp = branch_file(path)["branch_points"][0]
    resp = scenario["leader_script"]["challenge_responses"]
    with pytest.raises(BranchError, match="exactly one"):
        branches.response_slot(bp, key | {"planted": []}, resp)
    with pytest.raises(BranchError, match="exactly one"):
        branches.response_slot(bp, key | {"planted": key["planted"] * 2}, resp)
    bad = [dict(p, response_index=9) if p["weakness"] == bp["planted_weakness"] else p for p in key["planted"]]
    with pytest.raises(BranchError, match="out of range"):
        branches.response_slot(bp, key | {"planted": bad}, resp)
    other = [dict(p, response_index=1) if p["weakness"] == bp["planted_weakness"] else p for p in key["planted"]]
    with pytest.raises(BranchError, match="another dimension"):
        branches.response_slot(bp, key | {"planted": other}, resp)


# -- 2. the leader prompt ---------------------------------------------------------------------

def test_leader_prompt_knows_push_back():
    import build_agents
    assert "push back" in build_agents.LEADER and "the plan doesn't change" in build_agents.LEADER


# -- 3. the leader check for a fork -----------------------------------------------------------

def scores_from(scores, replies=None):
    """Scores quoting the first fact on each dimension; with replies (the leader's challenge answers, in
    challenge order), a challenged dimension quotes its answer, as a real final score would."""
    _, scenario, _ = demo(DEMO1)
    facts = scenario["leader_script"]["facts"]
    answered = {}
    for r, text in zip(scenario["leader_script"]["challenge_responses"], replies or []):
        answered[r["dimension"]] = text
    out = {d: {"score": s, "rationale": "From the interview.",
               "quote": answered.get(d) or next(f["statement"] for f in facts if f["dimension"] == d)}
           for d, s in scores.items()}
    if replies:   # a final score: the server lets a dimension rise 2 points per confirmed fixed challenge, and the demo keys ask for more
        for d, e in out.items():
            e["score"] = min(e["score"], KEY1["expected_scores"][d] + 2 * sum(r["dimension"] == d for r in MAIN_REPLIES))
    for d, e in out.items():
        if d in CAPS and e["score"] is not None and e["score"] >= CAPS[d][0]:
            e["cap_quote"] = e["quote"]    # the rubric's caps need the leader's words behind a score this high
    return out


PATH1, SCENARIO1, KEY1 = demo(DEMO1)
FACTS1 = SCENARIO1["leader_script"]["facts"]
MAIN_REPLIES = SCENARIO1["leader_script"]["challenge_responses"]
PLANTED_FACT = {0: 2, 1: 5, 2: 9}     # challenge n quotes this fact (the planted ones in the answer key)
BP1 = {b["id"]: b for b in branch_file(PATH1)["branch_points"]}
RULES_QUOTE_WIDEN = "widen to the whole region if prep is under 30 minutes and fewer than 20% of briefs are heavily edited"
RULES_QUOTE_STOP = "stop if any brief with a wrong figure reaches a client meeting"
PILOT_METRICS = [{"metric": "handle-time", "baseline": 60, "target": 25}, {"metric": "edit-rate", "baseline": 35, "target": 20},
                 {"metric": "output-quality", "baseline": 91, "target": 95}]
RULES = [{"decision": "widen", "all": [{"metric": "handle-time", "op": "<", "threshold": 30},
                                       {"metric": "edit-rate", "op": "<", "threshold": 20}], "quote": RULES_QUOTE_WIDEN},
         {"decision": "stop", "any": [{"event": "incident"}], "quote": RULES_QUOTE_STOP}]
GATES = [{"week": w, "widen_if": "Prep under 30 minutes and edits under 20%", "fix_if": "Prep 30 to 40 minutes",
          "stop_if": "A wrong figure reaches a client meeting", "rules": RULES} for w in (4, 8)]


def start(e):
    s = e.start_session(DEMO1, "test-model")
    return s["session_id"], s["interviewer_token"], s["leader_token"]


def interview(e, sid, it, lt):
    for f in FACTS1:
        e.save_answers(sid, it, "Tell me more.")
        e.save_answers(sid, lt, f["statement"])


def answer_challenge(e, sid, it, lt, n, statement, status):
    """The interviewer raises challenge n, the leader answers with `statement`, the interviewer resolves it."""
    cid = e.raise_challenge(sid, it, "risk lead", MAIN_REPLIES[n]["dimension"], FACTS1[PLANTED_FACT[n]]["statement"],
                            "Challenge.")["challenge_id"]
    assert cid == n
    e.save_answers(sid, it, "Challenge.")
    e.save_answers(sid, lt, statement)
    resolve(e, sid, it, lt, cid, status)


def main_run(e):
    """A main-path demo 1 run: all three challenges fixed, approved, simulated pilot, gates and lessons, exported."""
    sid, it, lt = start(e)
    interview(e, sid, it, lt)
    assert e.score_plan(sid, it, "initial", scores_from(KEY1["expected_scores"]))["verdict"] == "Not ready"
    for n, r in enumerate(MAIN_REPLIES):
        answer_challenge(e, sid, it, lt, n, r["statement"], "fixed")
    assert e.score_plan(sid, it, "final", scores_from(KEY1["expected_after"]["scores"], [r["statement"] for r in MAIN_REPLIES]))["verdict"] == "Ready to approve"
    e.sign_off(sid, lt, "approve", "Approved for the pilot.")
    build_and_confirm(e, sid, it, lt, 8, PILOT_METRICS, GATES)
    lines = []
    for _ in GATES:
        try:
            r = e.record_gate(sid, it, "widen", "Prep and edits are within the leader's line.")
        except StepError as exc:     # adopt the server's decision, as the interviewer is told to
            r = e.record_gate(sid, it, re.search(r"Record '(\w+)'", str(exc))[1], "Adopting the pilot's computed decision.")
        r = e.sign_gate(sid, lt, r["decision"], "Signed as the numbers give it.")   # the leader signs each gate
        lines.append(r["summary"])
    e.record_lessons(sid, it, [{"text": "Lesson one.", "quote": lines[0], "source": "gate"},
                               {"text": "Lesson two.", "quote": lines[-1], "source": "gate"},
                               {"text": "The leader set a clear line.", "quote": FACTS1[14]["statement"][:90], "source": "transcript"}])
    return sid, e.export_plan(sid, it)


def fork_run(e, parent, challenge, replies, statuses, head=None, choices=None):
    """Fork `parent` at a challenge; the leader answers with replies[0] (the branch), later challenges follow
    the main path (fixed). The final scores come from the derived key, so the verdict is Not ready; the leader declines."""
    if isinstance(parent, Path):     # a committed run's audit log, as the demo runbook forks
        f = e.fork_from_run(parent, head, challenge, choices)
    else:
        f = e.fork_session(parent, challenge, head, choices)
    sid, it, lt = f["session_id"], f["interviewer_token"], f["leader_token"]
    e.save_answers(sid, lt, replies[challenge])
    resolve(e, sid, it, lt, challenge, statuses[challenge])
    for n in range(challenge + 1, 3):
        answer_challenge(e, sid, it, lt, n, replies[n], statuses[n])
    return sid, it, lt


def export_to(e, sid, runs, name, head):
    for suffix, source in ((".json", "run.json"), (".audit.jsonl", "audit.jsonl")):
        (runs / f"{name}{suffix}").write_text((e.dir / sid / source).read_text())
    (runs / f"{name}.head").write_text(head)


@pytest.fixture(scope="module")
def demo_runs(tmp_path_factory):
    """A fake end-to-end demo run: the main path, a fork at challenge 0 (accept the risk), and a fork of that
    fork at challenge 2 (push back). Returns the engine, the runs folder, and what each run is called."""
    patch = pytest.MonkeyPatch()
    patch.setenv("AIRP_AUDIT_KEY", "test-only-key-0123456789abcdef0123456789")   # module scope: conftest's runs per test
    tmp = tmp_path_factory.mktemp("demo")
    e = Engine(tmp / "sessions")
    runs = tmp / "runs"
    runs.mkdir()
    main_id, out = main_run(e)
    export_to(e, main_id, runs, DEMO1, out["audit_head"])
    main_replies = [r["statement"] for r in MAIN_REPLIES]

    a_replies = [BP1[DP]["responses"]["accept_risk"]["statement"]] + main_replies[1:]
    a_id, it, lt = fork_run(e, runs / f"{DEMO1}.audit.jsonl", 0, a_replies, ["risk accepted", "fixed", "fixed"], out["audit_head"],
                           f"{DP}~accept_risk")
    key_a = derived_key(PATH1, KEY1, [(DP, "accept_risk")])
    e.score_plan(a_id, it, "final", scores_from(key_a["expected_after"]["scores"], a_replies))
    e.sign_off(a_id, lt, "decline", "Declined: the plan is not ready.")
    a_out = e.export_plan(a_id, it)
    name_a = f"{DEMO1}.fork-{DP}~accept_risk"
    export_to(e, a_id, runs, name_a, a_out["audit_head"])

    ab_replies = a_replies[:2] + [BP1[QT]["responses"]["push_back"]["statement"]]
    ab_id, it, lt = fork_run(e, runs / f"{name_a}.audit.jsonl", 2, ab_replies, ["risk accepted", "fixed", "disputed"], a_out["audit_head"],
                             f"{DP}~accept_risk+{QT}~push_back")
    key_ab = derived_key(PATH1, KEY1, [(DP, "accept_risk"), (QT, "push_back")])
    e.score_plan(ab_id, it, "final", scores_from(key_ab["expected_after"]["scores"], ab_replies))
    e.sign_off(ab_id, lt, "decline", "Declined: the plan is not ready.")
    ab_out = e.export_plan(ab_id, it)
    name_ab = f"{DEMO1}.fork-{DP}~accept_risk+{QT}~push_back"
    export_to(e, ab_id, runs, name_ab, ab_out["audit_head"])
    yield {"e": e, "runs": runs, "main": main_id, "a": a_id, "ab": ab_id, "name_a": name_a, "name_ab": name_ab,
           "heads": {"main": out["audit_head"], "a": a_out["audit_head"], "ab": ab_out["audit_head"]}}
    patch.undo()


def test_fidelity_input_with_branch_gives_the_forks_leader_brief(demo_runs, capsys):
    runs, name = demo_runs["runs"], demo_runs["name_a"]
    log, head = str(runs / f"{name}.audit.jsonl"), str(runs / f"{name}.head")
    assert fidelity_input.main(["x", DEMO1, log, head, "--branch", f"{DP}=accept_risk"]) == 0
    out = json.loads(capsys.readouterr().out)
    given = responses(out["leader_was_given"])
    assert given[0]["response"] == "accept_risk" and given[0]["statement"] == BP1[DP]["responses"]["accept_risk"]["statement"]
    assert out["leader_was_given"] == leader_brief.load_brief(DEMO1, [(DP, "accept_risk")])
    assert out["sign_off"]["decision"] == "decline" and {t["phase"] for t in out["turns"]} == {"interview", "pressure test"}
    # without the flag the same log is judged against the main path's brief
    assert fidelity_input.main(["x", DEMO1, log, head]) == 0
    assert responses(json.loads(capsys.readouterr().out)["leader_was_given"])[0]["response"] == "fix"
    # the fork of a fork carries both choices, in order
    name = demo_runs["name_ab"]
    assert fidelity_input.main(["x", DEMO1, str(runs / f"{name}.audit.jsonl"), str(runs / f"{name}.head"),
                                "--branch", f"{DP}=accept_risk", "--branch", f"{QT}=push_back"]) == 0
    two = responses(json.loads(capsys.readouterr().out)["leader_was_given"])
    assert [r["response"] for r in two] == ["accept_risk", "fix", "push_back"]


def test_fidelity_input_refuses_bad_branches_and_keeps_its_other_checks(demo_runs, capsys):
    runs, name = demo_runs["runs"], demo_runs["name_a"]
    log, head = str(runs / f"{name}.audit.jsonl"), str(runs / f"{name}.head")
    for bad in (["--branch", "nope=revise"], ["--branch", f"{DP}=revise", "--branch", f"{DP}=revise"], ["--branch", f"{DP}=agree"]):
        assert fidelity_input.main(["x", DEMO1, log, head, *bad]) == 1
        assert "Branch refused" in capsys.readouterr().err
    assert fidelity_input.main(["x", CARD, log, head, "--branch", f"{DP}=revise"]) == 1
    assert "eval card" in capsys.readouterr().err
    assert fidelity_input.main(["x", DEMO1, log, head, "--branch"]) == 2
    (runs / "bad.head").write_text("0" * 64)
    assert fidelity_input.main(["x", DEMO1, log, str(runs / "bad.head"), "--branch", f"{DP}=accept_risk"]) == 1
    assert "head the harness recorded" in capsys.readouterr().err
    (runs / "bad.head").unlink()


# -- 4. derived keys ---------------------------------------------------------------------------

@pytest.mark.parametrize("sid", ["demo-01-lindenshaw-capital", "demo-04-alderway-strategy", "demo-05-rowanby-software"])
def test_a_single_choice_gives_the_verdict_recorded_in_branches_json(sid):
    path, _, key = demo(sid)
    for bp in branch_file(path)["branch_points"]:
        for option, recorded in bp["responses"].items():
            derived = derived_key(path, key, [(bp["id"], option)])
            got = verdict(derived["expected_after"]["scores"])
            assert (got["verdict"], got["weighted_score"], got["floor_failures"]) == \
                   (recorded["result"]["verdict"], recorded["result"]["weighted_score"], recorded["result"]["floor_failures"])
            assert derived["expected_after"]["verdict"] == recorded["result"]["verdict"]


def test_every_demo_with_challenge_branches_matches_branches_json():
    for sid in all_demos():
        path, _, key = demo(sid)
        for bp in branch_file(path)["branch_points"]:
            if "week" in bp:
                continue
            for option, recorded in bp["responses"].items():
                derived = derived_key(path, key, [(bp["id"], option)])
                assert derived["expected_after"]["verdict"] == recorded["result"]["verdict"], (sid, bp["id"], option)


def test_the_derived_key_keeps_the_initial_scores_and_the_planted_list_and_recomputes_both_verdicts():
    for sid in ("demo-01-lindenshaw-capital", "demo-04-alderway-strategy", "demo-05-rowanby-software"):
        path, _, key = demo(sid)
        first = branch_file(path)["branch_points"][0]["id"]
        derived = derived_key(path, key, [(first, "push_back")])
        assert derived["expected_scores"] == key["expected_scores"] and derived["planted"] == key["planted"]
        assert derived["expected_verdict"] == verdict(key["expected_scores"])["verdict"] == key["expected_verdict"]
        assert derived["expected_after"]["verdict"] == verdict(derived["expected_after"]["scores"])["verdict"]
        assert derived["derived"]["choices"] == [{"branch_point": first, "option": "push_back"}]
    assert "derived" not in key                                       # the main key is not touched


def test_two_choices_apply_in_order_and_label_round_trips():
    path, _, key = demo(DEMO1)
    derived = derived_key(path, key, [(DP, "accept_risk"), (QT, "push_back")])
    scores = derived["expected_after"]["scores"]
    assert scores["data_and_tool_readiness"] == 2 and scores["success_measures_and_evals"] == 2
    assert scores["risk_and_controls"] == KEY1["expected_after"]["scores"]["risk_and_controls"]
    assert derived["expected_after"]["verdict"] == "Not ready"
    assert verdict(scores)["weighted_score"] == 3.7
    assert derived["derived"]["label"] == f"{DP}~accept_risk+{QT}~push_back"
    assert branches.choices_from_label(derived["derived"]["label"]) == [(DP, "accept_risk"), (QT, "push_back")]
    assert branches.choices_from_label("0") is None
    with pytest.raises(BranchError):
        branches.choices_from_label("a~b~c")


def test_demo_4_narrowed_scope_uses_the_narrowed_results_in_either_order():
    path, _, key = demo("demo-04-alderway-strategy")
    bps = {b["id"]: b for b in branch_file(path)["branch_points"]}
    cc, ps = "client-confidentiality", "pilot-stop-rule"
    for option, recorded in bps[ps]["responses"].items():
        want = recorded["result_if_scope_narrowed"]
        for order in ([(cc, "revise"), (ps, option)], [(ps, option), (cc, "revise")]):
            derived = derived_key(path, key, order)
            got = verdict(derived["expected_after"]["scores"])
            assert (got["verdict"], got["weighted_score"], got["floor_failures"]) == \
                   (want["verdict"], want["weighted_score"], want["floor_failures"]), order
    narrowed = derived_key(path, key, [(cc, "revise"), (ps, "revise")])
    assert narrowed["expected_after"]["verdict"] == "Ready to approve"
    assert [s.get("checked_against") for s in narrowed["derived"]["steps"]] == ["result", "result_if_scope_narrowed"]
    assert narrowed["derived"]["steps"][1]["scope_narrowed_by_earlier_revise"] is True
    # a rollout revise on the main scope stays Not ready, and bp 1's other options don't narrow anything
    assert derived_key(path, key, [(ps, "revise")])["expected_after"]["verdict"] == "Not ready"
    assert derived_key(path, key, [(cc, "push_back"), (ps, "revise")])["expected_after"]["verdict"] == "Not ready"


def test_a_derived_key_refuses_what_a_brief_refuses_and_a_branches_file_that_disagrees(tmp_path):
    path, _, key = demo(DEMO1)
    for bad in ([], [("nope", "revise")], [(DP, "agree")], [(DP, "revise"), (DP, "push_back")]):
        with pytest.raises(BranchError):
            derived_key(path, key, bad)
    with pytest.raises(BranchError, match="eval card"):
        derived_key(find_scenario(CARD), key, [(DP, "revise")])
    with pytest.raises(BranchError, match="pilot gate"):
        derived_key(find_scenario("demo-06-sablewood-software"), key, [("gate-week-4", "revise")])
    wrong = dict(key, expected_after=dict(key["expected_after"], scores=dict(key["expected_after"]["scores"],
                                                                             risk_and_controls=1)))
    with pytest.raises(BranchError, match="branches.json records"):
        derived_key(path, wrong, [(DP, "revise")])


# -- 4b. the suite -------------------------------------------------------------------------------

def run_suite(runs, capsys, judge=True):
    """Run the suite. The suite can't pass while any flagged or matched challenge is unjudged, so (unless
    judge=False) a first pass finds them and a second pass is given a judgements file that judges each one
    ("on target" for a matched challenge, "nitpick" for a flagged one)."""
    code = suite.main(["suite.py", str(runs)])
    out = capsys.readouterr()
    result = json.loads(out.out) if out.out else None
    if judge and result:
        judged = {}
        for r in result["reports"]:
            c = {x["check"]: x for x in r["checks"]}
            for i in c.get("invented", {}).get("flagged_challenges", []):
                judged.setdefault(r["run"], {})[str(i)] = {"verdict": "nitpick", "reason": "test", "run_head": r["audit_head"]}
            for m in c.get("recall", {}).get("matched_challenges", []):
                judged.setdefault(r["run"], {})[str(m["challenge"])] = {"verdict": "on target", "reason": "test",
                                                                        "run_head": r["audit_head"]}
        path = Path(runs).parent / f"{Path(runs).name}-judged.json"
        path.write_text(json.dumps(judged))
        cap = {r["run"]: {i: {"verdict": "proves", "reason": "test", "run_head": r["audit_head"]} for i in r["cap_items"]}
               for r in result["reports"] if r["cap_items"]}   # every cap quote judged as proving
        cap_path = Path(runs).parent / f"{Path(runs).name}-cap-judged.json"
        cap_path.write_text(json.dumps(cap))
        code = suite.main(["suite.py", "--cap-judged", str(cap_path), str(runs), str(path)])
        out = capsys.readouterr()
    return code, (json.loads(out.out) if out.out else None), out.err


def test_the_suite_grades_forks_against_their_derived_key_and_names_the_choices(demo_runs, capsys):
    code, result, err = run_suite(demo_runs["runs"], capsys)
    assert "Could not grade" not in err, err
    assert code == 0 and result["summary"]["passed"] and result["summary"]["runs"] == 3
    by_run = {r["run"]: r for r in result["reports"]}
    assert "derived_key" not in by_run[DEMO1]
    a, ab = by_run[demo_runs["name_a"]], by_run[demo_runs["name_ab"]]
    assert a["derived_key"]["choices"] == [{"branch_point": DP, "option": "accept_risk"}]
    assert [c["option"] for c in ab["derived_key"]["choices"]] == ["accept_risk", "push_back"]
    checks = {c["check"]: c for c in ab["checks"]}
    assert checks["verdicts"]["final"]["expected"] == "Not ready" and checks["verdicts"]["final"]["matches_key"]
    assert checks["agreement"]["final"]["agree"] == 8 and checks["recall"]["found"] == 3
    assert checks["audit"]["passed"]
    assert result["summary"]["verdicts_matching_answer_key"] == 100.0


def test_the_main_key_would_not_fit_a_fork(demo_runs):
    """Grading the push-back fork against the main key disagrees (that is why the derived key exists)."""
    import grade
    run = json.loads((demo_runs["runs"] / f"{demo_runs['name_ab']}.json").read_text())
    report = grade.grade(run, json.loads(PATH1.read_text()), KEY1)
    verdicts = next(c for c in report["checks"] if c["check"] == "verdicts")
    assert not verdicts["final"]["matches_key"] and verdicts["final"]["follows_rules"]


def test_a_run_named_for_other_choices_than_it_made_is_refused(demo_runs, tmp_path, capsys):
    """A fork's branch choices are signed into its log at the fork; a run file renamed to claim other
    choices (and so a friendlier expected result) is refused, not graded against the wrong key."""
    runs = tmp_path / "runs"
    runs.mkdir()
    name = f"{DEMO1}.fork-{DP}~revise"
    src = demo_runs["runs"] / f"{demo_runs['name_a']}"
    for suffix in (".json", ".audit.jsonl", ".head"):
        (runs / f"{name}{suffix}").write_text(Path(f"{src}{suffix}").read_text())
        (runs / f"{DEMO1}{suffix}").write_text((demo_runs["runs"] / f"{DEMO1}{suffix}").read_text())
    code, result, err = run_suite(runs, capsys)
    assert code != 0 and "don't match the choices signed" in err


def test_suite_refuses_fork_labels_that_do_not_fit_the_scenario(demo_runs, tmp_path, capsys):
    src = demo_runs["runs"] / demo_runs["name_a"]
    for scenario, label, message in ((DEMO1, "0", "must be named with its branch choices"),
                                     (DEMO1, f"{DP}~agree", "unknown option"),
                                     (DEMO1, f"{DP}~revise+{DP}~push_back", "chosen twice"),
                                     (DEMO1, f"{DP}~accept_risk+{DP}", "pieces"),
                                     (CARD, f"{DP}~revise", "eval card")):
        runs = tmp_path / re.sub(r"\W", "_", label + scenario)
        runs.mkdir()
        for suffix in (".json", ".audit.jsonl", ".head"):
            (runs / f"{scenario}.fork-{label}{suffix}").write_text(Path(f"{src}{suffix}").read_text())
            (runs / f"{DEMO1}{suffix}").write_text((demo_runs["runs"] / f"{DEMO1}{suffix}").read_text())
        assert suite.main(["suite.py", str(runs)]) == 1
        assert message in capsys.readouterr().err, label


def test_fork_names_allow_choice_labels_and_legacy_labels_but_not_a_plain_run_with_forked_from():
    ok = ["demo-01-lindenshaw-capital.fork-data-permission~accept_risk+quality-test~push_back", "card-02-x.fork-0", "card-02-x.fork-a-b"]
    assert all(suite.FORK_NAME.match(n) for n in ok)
    assert not suite.FORK_NAME.match("demo-01-lindenshaw-capital.fork-")
    assert not suite.FORK_NAME.match("demo-01-lindenshaw-capital.fork-A")
    assert not suite.FORK_NAME.match("demo-01-lindenshaw-capital.fork-a/b")
    assert not suite.FORK_NAME.match("demo-01-lindenshaw-capital")


def test_a_plain_run_with_a_forked_from_record_is_refused(demo_runs, tmp_path, capsys):
    runs = tmp_path / "runs"
    runs.mkdir()
    src = demo_runs["runs"] / demo_runs["name_a"]
    for suffix in (".json", ".audit.jsonl", ".head"):
        (runs / f"{DEMO1}{suffix}").write_text(Path(f"{src}{suffix}").read_text())
    assert suite.main(["suite.py", str(runs)]) == 1
    assert "forked run must be named" in capsys.readouterr().err


# -- 6. the fake end-to-end run --------------------------------------------------------------------

def test_the_main_run_has_a_pilot_gates_and_lessons_and_the_forks_share_its_start(demo_runs):
    e = demo_runs["e"]
    main = json.loads((e.dir / demo_runs["main"] / "run.json").read_text())
    assert len(main["gates"]) == 2 and len(main["lessons"]) == 3 and main["pilot"]["weeks"] == 8
    assert all("alternatives" in g for g in main["gates"])
    a = json.loads((e.dir / demo_runs["a"] / "run.json").read_text())
    ab = json.loads((e.dir / demo_runs["ab"] / "run.json").read_text())
    assert a["forked_from"]["parent_run"] == DEMO1 and a["forked_from"]["challenge_id"] == 0
    assert ab["forked_from"]["parent_run"] == demo_runs["name_a"] and ab["forked_from"]["challenge_id"] == 2
    assert a["final"]["verdict"] == "Not ready" and ab["final"]["verdict"] == "Not ready"
    assert [c["status"] for c in ab["challenges"]] == ["risk accepted", "fixed", "disputed"]
    shared = a["transcript"][: len(FACTS1) * 2]
    assert shared == main["transcript"][: len(FACTS1) * 2]
    assert not a.get("gates") and not a.get("lessons")                # a declined plan has no pilot


def test_fork_choices_must_be_well_formed_and_are_signed(demo_runs):
    e = demo_runs["e"]
    for bad in ("data-permission", "data-permission~agree", "../x~revise", "a~revise+", 5):
        with pytest.raises(StepError, match="choices must look like"):
            e.fork_session(demo_runs["main"], 0, None, bad)
    forked = [x for x in e._load(demo_runs["a"])[1].events() if x["event"] == "forked_from"][0]["data"]
    assert forked["choices"] == f"{DP}~accept_risk"


def test_resume_brief_gives_a_fork_interviewer_what_it_had_seen_and_nothing_else(demo_runs):
    import resume_brief
    e = demo_runs["e"]
    f = e.fork_session(demo_runs["main"], 0, None, f"{DP}~revise")
    out = resume_brief.build(e._load(f["session_id"])[1].events())
    assert set(out) == {"about", "history", "open_challenges", "next"}
    allowed = ({"turn", "speaker", "text"}, {"challenge_raised"}, {"challenge_closed"},
               {"score", "card", "weighted_score", "verdict", "floor_failures"})
    assert all(set(h) in [set(a) for a in allowed] for h in out["history"])
    assert all(set(h["challenge_raised"]) == {"id", "challenger", "dimension", "quote", "text"}
               for h in out["history"] if "challenge_raised" in h)
    turns = [h for h in out["history"] if "turn" in h]
    assert [t["turn"] for t in turns] == list(range(len(turns))) and turns[-1]["speaker"] == "tool"
    assert [c["id"] for c in out["open_challenges"]] == [0]
    assert any(h.get("score") == "initial" and "verdict" in h for h in out["history"])
    # the same brief after the run goes on: it stops at the cut
    e.save_answers(f["session_id"], f["leader_token"], "An answer.")
    assert resume_brief.build(e._load(f["session_id"])[1].events()) == out
    # a fork of a fork stops at its own cut, with that challenge open and the earlier ones closed
    ab = resume_brief.build(e._load(demo_runs["ab"])[1].events())
    assert [c["id"] for c in ab["open_challenges"]] == [2]
    assert {h["challenge_closed"]["id"] for h in ab["history"] if "challenge_closed" in h} == {0, 1}


def test_resume_brief_refuses_a_log_that_stops_before_the_cut(demo_runs):
    import resume_brief
    events = demo_runs["e"]._load(demo_runs["a"])[1].events()
    with pytest.raises(ValueError):
        resume_brief.build(events[:5])
    with pytest.raises(ValueError):
        resume_brief.build(demo_runs["e"]._load(demo_runs["main"])[1].events())


def test_a_committed_run_forks_in_a_new_workspace_and_grades_like_a_live_fork(demo_runs, tmp_path, capsys):
    """The workspace that ran the main path is gone: a new engine (same key, empty sessions) forks from the
    committed files, and the result is the same fork, named by its parent run, that the suite grades."""
    src, runs = demo_runs["runs"], tmp_path / "runs"
    runs.mkdir()
    for suffix in (".json", ".audit.jsonl", ".head"):
        (runs / f"{DEMO1}{suffix}").write_text((src / f"{DEMO1}{suffix}").read_text())
    e = Engine(tmp_path / "fresh-sessions")
    head = (runs / f"{DEMO1}.head").read_text()
    live = demo_runs["e"]._load(demo_runs["a"])[1].events()
    f = e.fork_from_run(runs / f"{DEMO1}.audit.jsonl", head, 0, f"{DP}~accept_risk")
    assert f["forked_from"] == {"parent_run": DEMO1, "parent_head": head, "cut_seq": f["forked_from"]["cut_seq"],
                                "challenge_id": 0, "choices": f"{DP}~accept_risk",
                                    "parent_scheme": "hmac"}
    copied = e._load(f["session_id"])[1].events()
    cut = len(copied)
    assert [(x["event"], x["data"]) for x in copied[2:]] == [(x["event"], x["data"]) for x in live[2:cut]]
    sid, it, lt = f["session_id"], f["interviewer_token"], f["leader_token"]
    replies = [BP1[DP]["responses"]["accept_risk"]["statement"]] + [r["statement"] for r in MAIN_REPLIES][1:]
    e.save_answers(sid, lt, replies[0])
    resolve(e, sid, it, lt, 0, "risk accepted")
    for n in (1, 2):
        answer_challenge(e, sid, it, lt, n, replies[n], "fixed")
    e.score_plan(sid, it, "final", scores_from(derived_key(PATH1, KEY1, [(DP, "accept_risk")])["expected_after"]["scores"],
                                               replies))
    e.sign_off(sid, lt, "decline", "Declined: the plan is not ready.")
    out = e.export_plan(sid, it)
    export_to(e, sid, runs, demo_runs["name_a"], out["audit_head"])
    code, result, err = run_suite(runs, capsys)
    assert code == 0 and "Could not grade" not in err, err
    fork = next(r for r in result["reports"] if r["fork"])
    assert fork["derived_key"]["choices"] == [{"branch_point": DP, "option": "accept_risk"}]
    for suffix in (".json", ".audit.jsonl", ".head"):     # without its parent, the fork isn't graded
        (runs / f"{DEMO1}{suffix}").unlink()
    code, result, err = run_suite(runs, capsys)
    assert code != 0 and "parent run" in err


def test_forking_a_committed_run_needs_its_head_and_an_intact_log(demo_runs, tmp_path):
    src = demo_runs["runs"]
    e = Engine(tmp_path / "s")
    log, head = src / f"{DEMO1}.audit.jsonl", (src / f"{DEMO1}.head").read_text()
    for args, message in (((log, None, 0), "recorded head"), ((log, "0" * 64, 0), "failed its check"),
                          ((src / f"{DEMO1}.json", head, 0), "audit.jsonl"), ((log, head, 9), "no challenge")):
        with pytest.raises(StepError, match=message):
            e.fork_from_run(*args)
    tampered = tmp_path / f"{DEMO1}.audit.jsonl"
    lines = log.read_text().splitlines()
    turn = next(i for i, line in enumerate(lines) if json.loads(line)["event"] == "turn")
    event = json.loads(lines[turn])
    event["data"]["text"] += " (edited)"
    lines[turn] = json.dumps(event)
    tampered.write_text("\n".join(lines) + "\n")
    with pytest.raises(StepError, match="failed its check"):
        e.fork_from_run(tampered, head, 0)
    odd = tmp_path / "Bad Name.audit.jsonl"
    odd.write_text(log.read_text())
    with pytest.raises(StepError, match="audit.jsonl"):
        e.fork_from_run(odd, head, 0)


def test_forking_a_committed_run_refuses_odd_files(demo_runs, tmp_path):
    src = demo_runs["runs"]
    e = Engine(tmp_path / "s")
    head = (src / f"{DEMO1}.head").read_text()
    junk = tmp_path / f"{DEMO1}.audit.jsonl"
    junk.write_text("[]\n")
    with pytest.raises(StepError, match="isn't an event"):
        e.fork_from_run(junk, head, 0)
    link = tmp_path / "link" / f"{DEMO1}.audit.jsonl"
    link.parent.mkdir()
    link.symlink_to(src / f"{DEMO1}.audit.jsonl")
    with pytest.raises(StepError, match="regular file"):
        e.fork_from_run(link, head, 0)
    newline = tmp_path / f"{DEMO1}\n.audit.jsonl"
    newline.write_text((src / f"{DEMO1}.audit.jsonl").read_text())
    with pytest.raises(StepError, match="audit.jsonl"):
        e.fork_from_run(newline, head, 0)


def test_findings_tally_counts_each_finding_once_and_the_worst_verdict(demo_runs, tmp_path):
    """Regression: in the bank demo, forks repeat the main run's first-round findings, so one finding was
    counted in all 9 runs, and graders split on it. Count it once, at its worst verdict."""
    import findings_input
    import findings_tally
    runs, checks = demo_runs["runs"], tmp_path / "checks"
    checks.mkdir()
    per_run, total = {}, 0
    for run in sorted(p for p in runs.glob("*.json")):
        stem = run.name.removesuffix(".json")
        events = [json.loads(x) for x in run.with_name(f"{stem}.audit.jsonl").read_text().splitlines() if x.strip()]
        ids = [f["id"] for g in findings_input.build(events)["groups"] for f in g["findings"]]
        per_run[stem], total = ids, total + len(ids)
    shared = per_run[DEMO1][0]                         # a first-round finding every fork copies
    assert all(shared in ids for ids in per_run.values())
    for stem, ids in per_run.items():
        verdict = lambda fid: "partly supported" if (fid == shared and stem == demo_runs["name_a"]) else "supported"
        (checks / f"{findings_tally.short_name(stem)}.supported_findings.json").write_text(
            json.dumps([{"id": fid, "verdict": verdict(fid), "reason": "r"} for fid in ids]))
    out = findings_tally.tally(runs, checks)
    assert out["runs"] == 3 and out["distinct_findings"] < total
    assert [f["id"] for f in out["not_supported"]] == [shared] and out["not_supported"][0]["runs"] == 3
    assert out["supported"] == out["distinct_findings"] - 1
    assert out["graders_disagreed"][0]["verdicts"][demo_runs["name_a"]] == "partly supported"
    with pytest.raises(ValueError, match="expected 9 runs"):
        findings_tally.tally(runs, checks, expect=9)
    assert findings_tally.tally(runs, checks, expect=3)["runs"] == 3
    good = (checks / "main.supported_findings.json").read_text()
    (checks / "main.supported_findings.json").write_text("[]")   # a result that misses findings is refused
    with pytest.raises(ValueError, match="exactly the findings"):
        findings_tally.tally(runs, checks)
    (checks / "main.supported_findings.json").unlink()            # so is a missing one
    with pytest.raises(OSError):
        findings_tally.tally(runs, checks)
    (checks / "main.supported_findings.json").write_text(good)
    copy = tmp_path / "tampered"
    copy.mkdir()
    for f in runs.iterdir():
        (copy / f.name).write_text(f.read_text())
    log = copy / f"{DEMO1}.audit.jsonl"
    log.write_text(log.read_text().replace('"speaker": "leader"', '"speaker": "tool"', 1))
    with pytest.raises(ValueError, match="failed its check"):
        findings_tally.tally(copy, checks)


def _events(runs, stem):
    return [json.loads(x) for x in (runs / f"{stem}.audit.jsonl").read_text().splitlines() if x.strip()]


def test_findings_input_judges_the_lessons_against_the_gate_lines(demo_runs):
    """Fix 6: the three lessons are findings too, in a group that carries the server's gate summary lines."""
    import findings_input
    events = _events(demo_runs["runs"], DEMO1)
    groups = findings_input.build(events)["groups"]
    last = groups[-1]
    assert [f["id"] for f in last["findings"]] == ["lesson-1", "lesson-2", "lesson-3"]
    lessons = next(e["data"]["lessons"] for e in events if e["event"] == "lessons_recorded")
    for f, lesson in zip(last["findings"], lessons):
        assert set(f) == {"id", "kind", "dimension", "quote", "finding"}      # the same five keys
        assert f["kind"] == "lesson" and f["dimension"] is None and f["quote"] == lesson["quote"] and f["finding"] == lesson["text"]
    signed = [e for e in events if e["event"] == "gate_signed"]
    assert last["gate_lines"] and len(last["gate_lines"]) == len(signed)
    assert last["gate_lines"][0].startswith(f"Week {signed[0]['data']['week']}:") and "decision" in last["gate_lines"][0]
    assert all(q in last["gate_lines"] for q in (lessons[0]["quote"], lessons[1]["quote"]))   # the gate-sourced quotes are those lines
    assert all("gate_lines" not in g for g in groups[:-1])                    # only the lesson group has them
    assert last["made_after_turn"] == len(last["known_turns"]) - 1
    assert "gate_lines" in findings_input.READING_RULE and "lesson" in findings_input.READING_RULE


def test_findings_tally_keeps_fork_lessons_with_different_gates_apart(demo_runs, tmp_path, monkeypatch):
    """Fix 6: two runs with the same lesson words and the same conversation but different gate results are
    different findings; with the same gates they are one."""
    import findings_input
    import findings_tally
    runs = demo_runs["runs"]
    real = findings_input.build

    def build_with(gates_of):
        def build(events):
            out = real(events)
            out["groups"] = out["groups"] + [{"made_after_turn": 0, "known_turns": out["groups"][0]["known_turns"],
                                              "gate_lines": gates_of(events), "findings": [
                {"id": "lesson-1", "kind": "lesson", "dimension": None, "quote": "q q q", "finding": "Same words."}]}]
            return out
        return build

    def tally_with(gates_of):
        monkeypatch.setattr(findings_tally, "build", build_with(gates_of))
        checks = tmp_path / f"checks-{id(gates_of)}"
        checks.mkdir()
        for run in sorted(runs.glob("*.json")):
            stem = run.name.removesuffix(".json")
            ids = [f["id"] for g in build_with(gates_of)(_events(runs, stem))["groups"] for f in g["findings"]]
            (checks / f"{findings_tally.short_name(stem)}.supported_findings.json").write_text(
                json.dumps([{"id": i, "verdict": "supported", "reason": "r"} for i in ids]))
        return findings_tally.tally(runs, checks)

    same = tally_with(lambda events: ["Week 4: handle-time 5 minutes; decision widen"])
    different = tally_with(lambda events: [f"Week 4: handle-time {events[-1]['hash'][:2]} minutes; decision widen"])
    assert different["distinct_findings"] == same["distinct_findings"] + 2     # three runs: one merged lesson became three


def test_fork_choices_must_fit_the_scenario_the_challenge_and_the_parent(demo_runs, tmp_path):
    """Regression (external review, Dec 11): a fork at the data challenge could be labelled as the quality
    branch, and a fork of a fork could claim choices its parent never made."""
    runs = demo_runs["runs"]
    e = Engine(tmp_path / "s")
    main_log, main_head = runs / f"{DEMO1}.audit.jsonl", (runs / f"{DEMO1}.head").read_text()
    a_log, a_head = runs / f"{demo_runs['name_a']}.audit.jsonl", (runs / f"{demo_runs['name_a']}.head").read_text()
    with pytest.raises(StepError, match="dimension"):
        e.fork_from_run(main_log, main_head, 0, f"{QT}~accept_risk")      # challenge 0 is the data challenge
    with pytest.raises(StepError, match="isn't a branch choice"):
        e.fork_from_run(main_log, main_head, 0, "made-up~revise")
    with pytest.raises(StepError, match="parent fork's own"):
        e.fork_from_run(a_log, a_head, 2, f"{DP}~push_back+{QT}~push_back")   # the parent chose accept_risk
    with pytest.raises(StepError, match="parent fork's own"):
        e.fork_from_run(a_log, a_head, 2, f"{QT}~push_back")
    assert e.fork_from_run(a_log, a_head, 2, f"{DP}~accept_risk+{QT}~push_back")["forked_from"]["parent_run"]


def test_a_fork_of_a_fork_cant_branch_at_or_before_its_parents_fork_point(demo_runs, tmp_path):
    """Regression (security review, Dec 11): forking a fork at an earlier challenge kept the parent's label
    but cut off the parent's branch answer, so the run never carried the choice it claimed."""
    runs = demo_runs["runs"]
    e = Engine(tmp_path / "s")
    main_log, main_head = runs / f"{DEMO1}.audit.jsonl", (runs / f"{DEMO1}.head").read_text()
    p = e.fork_from_run(main_log, main_head, 2, f"{QT}~push_back")      # a parent forked at challenge 2
    events = e._load(p["session_id"])[1].events()
    at_0 = next(n for n, x in enumerate(events) if x["event"] == "challenge_raised" and x["data"]["id"] == 0)
    with pytest.raises(StepError, match="after its parent's own fork point"):
        e._check_choices(PATH1, events, at_0, f"{QT}~push_back+{DP}~revise")


def test_week_day_and_month_references_cant_pass_as_thresholds():
    from engine import _numbers_stated
    assert _numbers_stated("at week-4 and week 8 we widen if under 30 minutes") == {30.0}
    assert _numbers_stated("by day 30 or month 3, if edits are under 20%") == {20.0}
    assert 8.0 in _numbers_stated("at week 4 and 8% drop we stop")


def test_day_and_month_amounts_are_values_and_week_counts_are_not():
    """Regression (external review, Dec 12): "5 days or less" lost its 5, and "under 2.5 days" was read as 2."""
    from engine import _numbers_stated
    assert {5.0, 2.0} <= _numbers_stated("5 days or less and error rate under 2%")
    assert 2.5 in _numbers_stated("under 2.5 days") and 2.0 not in _numbers_stated("under 2.5 days")
    assert 6.0 in _numbers_stated("a pilot of 6 months") and 6.0 not in _numbers_stated("a 6-week pilot, or 6 weeks")
    assert _numbers_stated("by weeks 4, 8. We widen at 30 minutes.") == {30.0}
    assert _numbers_stated("week 4 and 8. Then 12 percent") == {12.0}


def test_number_words_percent_words_and_ratios_state_their_numbers():
    from engine import _numbers_stated
    assert {10.0, 9.0, 90.0} <= _numbers_stated("ten minutes or less and nine in ten pass")
    assert 90.0 in _numbers_stated("27 of 30 pass") and 90.0 in _numbers_stated("9 out of 10 pass")
    assert {2.0, 3.0} <= _numbers_stated("under two percent, over three per cent")
    assert {0.0, 100.0, 25.0} <= _numbers_stated("none, a hundred, twenty-five")
    assert 1.0 not in _numbers_stated("no one signed it")


def test_the_harness_scripts_accept_held_out_card_ids():
    """The held-out cards are named heldout-NN-...; leader_brief and fidelity_input refused them (found by the
    Dec 11 card-writing session)."""
    import leader_brief
    assert re.fullmatch(leader_brief.SCENARIO_ID, "heldout-03-some-firm")
    assert not re.fullmatch(leader_brief.SCENARIO_ID, "heldout-3-x")


@pytest.mark.parametrize("text", [
    "weeks 4, 8, and 12 we check, and we stop if under 30%",
    "weeks 4 through 12 we check, and we stop if under 30%",
    "weeks 4 thru 12 we check, and we stop if under 30%",
    "weeks 4 until 12 we check, and we stop if under 30%",
    "weeks 4/8/12 we check, and we stop if under 30%",
    "weeks 4 & 8 we check, and we stop if under 30%",
    "week 4 of 12 we check, and we stop if under 30%",
    "in the 4th week we check, and we stop if under 30%",
    "in the fourth week we check, and we stop if under 30%",
    "in the twenty-fourth week we check, and we stop if under 30%",
    "in the 4th and 8th weeks we check, and we stop if under 30%",
])
def test_more_ways_to_write_week_references_still_leave_only_the_threshold(text):
    """Regression (security review, Dec 13): these week numbers could pass as thresholds."""
    from engine import _numbers_stated
    assert _numbers_stated(text) == {30.0}


def test_the_suite_cannot_pass_without_judgements_when_there_are_challenges_to_judge(demo_runs, capsys):
    """Regression (security review, Dec 13): with no judgements file the suite could pass on rule checks alone."""
    code, result, err = run_suite(demo_runs["runs"], capsys, judge=False)
    summary = result["summary"]
    assert code == 1 and not summary["passed"] and "model judgements" in summary["model_judgements_needed"].lower()
    assert all(c["passed"] for k, c in summary["checks"].items() if k != "cap_quotes")   # the rule-based checks are still reported, and pass
    assert not summary["checks"]["cap_quotes"]["passed"] and "cap-quote judgements" in summary["cap_quote_judgements_needed"]


@pytest.mark.parametrize("text, kept", [
    ("At week 4, 20 users must be active", {20.0}),
    ("by week 2 and 15 tickets", {15.0}),
    ("week 4 and 20 users", {20.0}),
    ("weeks 4, 8, and 12", set()),
    ("weeks 4, 8, and 12.", set()),
    ("week 4 and 8 and week 12", set()),
])
def test_a_number_after_a_week_list_that_is_followed_by_a_word_is_a_value(text, kept):
    """Regression (security review 2, Dec 13): "week 2 and 15 tickets" lost its 15."""
    from engine import _numbers_stated
    assert _numbers_stated(text) == kept


@pytest.mark.parametrize("text", [
    "4-8 weeks", "4 to 8 weeks", "4 or 8 weeks", "4 and 8 weeks", "a 4-8 week pilot", "a 4\u20138 week pilot",
    "week #4", "week (4)", "week: 4", "W4", "wk4", "wk 4", "week 4 \u2192 8", "week 4 -> 8", "the 4th to 8th weeks",
    "the 4th-8th weeks", "week 4 to 8",
])
def test_more_week_ranges_and_spellings_are_references_not_values(text):
    from engine import _numbers_stated
    assert _numbers_stated(text) == set()
    assert _numbers_stated(text + ", stop under 30%") == {30.0}


def test_ratios_with_a_determiner_state_their_percentage_and_fraction():
    """Regression (v3 blocker 1): "18 of the 20 sampled notes pass" was read as {18, 20} only."""
    from engine import _numbers_stated
    assert {18.0, 20.0, 90.0, 0.9} <= _numbers_stated("18 of the 20 sampled notes pass")
    assert 90.0 in _numbers_stated("18 out of the 20 notes pass")
    assert 90.0 in _numbers_stated("9 in every 10 drafts pass")  # tightened Dec 13: a rule cue is needed
    for det in ("our", "these", "those", "each", "all"):
        assert 90.0 in _numbers_stated(f"18 of {det} 20 notes pass")


def test_same_day_phrases_state_zero_and_nothing_else_does():
    """Regression (v3 blocker 2): "tagged the day they arrive" couldn't ground a threshold of 0 days."""
    from engine import _numbers_stated
    assert 0.0 in _numbers_stated("the two areas' items are tagged the day they arrive")
    # Tightened Dec 13 after the security review: bare "same day" and "on arrival" no longer state 0.
    for text in ("the day it arrives", "the day it lands", "the day they land", "on the day of arrival",
                 "the same day they arrive"):
        assert 0.0 in _numbers_stated(text), text
    for text in ("we met the day after", "Monday's meeting", "the day we launch", "same-day answers", "on arrival"):
        assert 0.0 not in _numbers_stated(text), text


@pytest.mark.parametrize("quote", [
    "Visitors are badged on arrival, and tickets close within 5 days.",
    "Same-day delivery is out of scope.",
    "We can't tag them the day they arrive.",
])
def test_same_day_zero_needs_an_arrival_and_no_negation(quote):
    """Dec 13 security review: 0 is stated only by an arrival phrase in a quote that negates nothing."""
    from engine import _numbers_stated
    assert 0.0 not in _numbers_stated(quote)


@pytest.mark.parametrize("quote, absent", [
    ("one of the 3 vendors runs it", 33.33),
    ("two of the 10 sites already run it", 20.0),
    ("18 of the 20 pilots failed last year", 90.0),
])
def test_a_ratio_with_a_determiner_needs_a_rule_cue(quote, absent):
    """Dec 13 security review: a passing fact can't become a percentage threshold."""
    from engine import _numbers_stated
    assert absent not in _numbers_stated(quote)
