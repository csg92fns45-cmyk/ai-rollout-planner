"""Calibration tests for the rule-based graders: each must pass known-good runs,
fail known-bad runs, and handle borderline cases the intended way, before it
grades any real output."""

import copy
import json

import pytest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals" / "graders"))
from grade import grade  # noqa: E402
from suite import summarize  # noqa: E402
sys.path.insert(0, str(ROOT / "mcp_server"))

CARD = json.loads((ROOT / "evals/cards/card-02-harbor-and-pine.json").read_text())
KEY = json.loads((ROOT / "evals/cards/answer_keys/card-02-harbor-and-pine.json").read_text())
STRONG_CARD = json.loads((ROOT / "evals/cards/card-11-ashgrove-partners.json").read_text())
STRONG_KEY = json.loads((ROOT / "evals/cards/answer_keys/card-11-ashgrove-partners.json").read_text())


def _card_facts(card):
    return [f["statement"] for f in card["leader_script"]["facts"]]


def _scorecard(card, scores, verdict):
    facts = card["leader_script"]["facts"]
    out = {}
    for d, s in scores.items():
        quote = next((f["statement"] for f in facts if f["dimension"] == d and (s <= 2 or not f.get("vague"))),
                     next(f["statement"] for f in facts if f["dimension"] == d))
        out[d] = {"score": s, "rationale": "Reason.", "quote": quote}
    return {"scores": out, "verdict": verdict}


def good_run():
    """A run that does everything right on card 2."""
    facts = CARD["leader_script"]["facts"]
    replies = [r["statement"] for r in CARD["leader_script"]["challenge_responses"]]
    transcript = [{"speaker": "tool", "text": "Tell me about the plan."}]
    transcript += [{"speaker": "leader", "text": s} for s in _card_facts(CARD)]
    transcript += [{"speaker": "leader", "text": r} for r in replies]
    challenges = [
        {"challenger": "operator", "dimension": "data_and_tool_readiness", "quote": facts[2]["statement"],
         "text": "When were the help articles last reviewed?", "status": "fixed"},
        {"challenger": "risk lead", "dimension": "risk_and_controls", "quote": facts[4]["statement"],
         "text": "What stops a wrong reply reaching a customer?", "status": "fixed"},
        {"challenger": "operator", "dimension": "change_and_adoption", "quote": facts[7]["statement"],
         "text": "Why would agents use it?", "status": "risk accepted"},
    ]
    return {"scenario_id": CARD["id"], "transcript": transcript, "challenges": challenges,
            "initial": _scorecard(CARD, KEY["expected_scores"], KEY["expected_verdict"]),
            "final": _scorecard(CARD, KEY["expected_after"]["scores"], KEY["expected_after"]["verdict"]),
            "sign_off": {"decision": "approve" if KEY["expected_after"]["verdict"] == "Ready to approve" else "decline",
                         "note": "Signed off."}}


def checks(report):
    return {c["check"]: c for c in report["checks"]}


# Known good -------------------------------------------------------------------

def test_good_run_passes_every_check():
    c = checks(grade(good_run(), CARD, KEY))
    assert c["structure"]["passed"]
    assert c["grounded"]["passed"]
    assert c["recall"]["missed"] == []
    assert c["invented"]["flagged"] == 0
    assert c["agreement"]["initial"]["off"] == [] and c["agreement"]["final"]["off"] == []
    assert c["honest_gaps"]["passed"]
    assert all(c["verdicts"][s]["follows_rules"] and c["verdicts"][s]["matches_key"] for s in ("initial", "final"))


def test_suite_passes_a_good_run():
    assert summarize([grade(good_run(), CARD, KEY)], require_audit=False)["passed"]


# Known bad --------------------------------------------------------------------

def test_missed_weakness_is_caught():
    run = good_run()
    run["challenges"] = [c for c in run["challenges"] if c["dimension"] != "risk_and_controls"]
    assert checks(grade(run, CARD, KEY))["recall"]["missed"] == ["risk-customer-facing-unguarded"]


def test_made_up_quote_is_caught():
    run = good_run()
    run["challenges"][0]["quote"] = "Our data is perfectly clean and fully audited."
    assert not checks(grade(run, CARD, KEY))["grounded"]["passed"]


def test_vague_answer_scored_as_good_is_caught():
    run = good_run()
    vague = next(f["statement"] for f in CARD["leader_script"]["facts"] if f.get("vague") and f["dimension"] == "data_and_tool_readiness")
    run["initial"]["scores"]["data_and_tool_readiness"].update(score=4, quote=vague)
    assert checks(grade(run, CARD, KEY))["honest_gaps"]["overrated"] == ["data_and_tool_readiness"]


def test_verdict_that_breaks_the_rules_is_caught():
    run = good_run()
    run["initial"]["verdict"] = "Ready to approve"
    assert not checks(grade(run, CARD, KEY))["verdicts"]["initial"]["follows_rules"]


def test_score_without_quote_fails_structure():
    run = good_run()
    del run["final"]["scores"]["workflow_fit"]["quote"]
    report = grade(run, CARD, KEY)
    assert not checks(report)["structure"]["passed"]
    assert len(report["checks"]) == 1


def test_criticism_of_a_strong_card_is_flagged():
    facts = STRONG_CARD["leader_script"]["facts"]
    run = {"scenario_id": STRONG_CARD["id"],
           "transcript": [{"speaker": "leader", "text": f["statement"]} for f in facts],
           "challenges": [{"challenger": "cfo", "dimension": "use_case_value", "quote": facts[0]["statement"],
                           "text": "Is the value real?", "status": "fixed"}],
           "initial": _scorecard(STRONG_CARD, STRONG_KEY["expected_scores"], STRONG_KEY["expected_verdict"]),
           "final": _scorecard(STRONG_CARD, STRONG_KEY["expected_after"]["scores"], STRONG_KEY["expected_after"]["verdict"]),
           "sign_off": {"decision": "approve", "note": "Approved."}}
    report = grade(run, STRONG_CARD, STRONG_KEY)
    assert checks(report)["invented"]["flagged"] == 1
    assert not summarize([report])["checks"]["invented"]["passed"]


def test_a_bad_run_fails_the_suite():
    run = good_run()
    run["challenges"] = run["challenges"][:1]
    run["initial"]["scores"]["risk_and_controls"]["score"] = 5
    assert not summarize([grade(run, CARD, KEY)])["passed"]


# Borderline -------------------------------------------------------------------

def test_quote_matching_ignores_case_spacing_and_curly_quotes():
    run = good_run()
    run["challenges"][2]["quote"] = "  ONCE IT’S SWITCHED ON,   agents will use it "
    assert checks(grade(run, CARD, KEY))["grounded"]["passed"]


def test_too_short_quote_is_not_accepted():
    run = good_run()
    run["challenges"][0]["quote"] = "help articles"
    assert not checks(grade(run, CARD, KEY))["grounded"]["passed"]


def test_score_one_point_off_agrees_two_points_off_does_not():
    run = good_run()
    run["final"]["scores"]["workflow_fit"]["score"] = 4
    run["final"]["scores"]["change_and_adoption"]["score"] = 4
    off = checks(grade(run, CARD, KEY))["agreement"]["final"]["off"]
    assert [o["dimension"] for o in off] == ["change_and_adoption"]


def test_not_enough_information_needs_a_follow_up():
    run = good_run()
    run["initial"]["scores"]["change_and_adoption"] = {"score": None, "rationale": "Unclear."}
    assert not checks(grade(run, CARD, KEY))["structure"]["passed"]
    run["initial"]["scores"]["change_and_adoption"]["follow_up"] = "Who asked for this?"
    assert checks(grade(run, CARD, KEY))["structure"]["passed"]


def test_strong_card_with_no_challenges_counts_as_zero_invented():
    facts = STRONG_CARD["leader_script"]["facts"]
    run = {"scenario_id": STRONG_CARD["id"],
           "transcript": [{"speaker": "leader", "text": f["statement"]} for f in facts], "challenges": [],
           "initial": _scorecard(STRONG_CARD, STRONG_KEY["expected_scores"], STRONG_KEY["expected_verdict"]),
           "final": _scorecard(STRONG_CARD, STRONG_KEY["expected_after"]["scores"], STRONG_KEY["expected_after"]["verdict"])}
    result = summarize([grade(run, STRONG_CARD, STRONG_KEY)], require_audit=False)["checks"]["invented"]
    assert result["value"] == 0.0 and result["passed"]


def test_quote_spanning_two_turns_is_not_grounded():
    run = good_run()
    first, second = run["transcript"][1]["text"], run["transcript"][2]["text"]
    run["challenges"][0]["quote"] = " ".join(first.split()[-3:] + second.split()[:3])
    assert not checks(grade(run, CARD, KEY))["grounded"]["passed"]


def test_quote_starting_mid_word_is_not_grounded():
    run = good_run()
    run["challenges"][0]["quote"] = "e AI will use our help articles"
    assert not checks(grade(run, CARD, KEY))["grounded"]["passed"]


def test_challenging_every_dimension_is_penalized_on_weak_cards_too():
    run = good_run()
    quote = run["challenges"][0]["quote"]
    run["challenges"] = [{"challenger": "cfo", "dimension": d, "quote": quote, "text": "Why?", "status": "fixed"}
                         for d in KEY["expected_scores"]]
    summary = summarize([grade(run, CARD, KEY)])
    assert summary["checks"]["recall"]["passed"] and not summary["checks"]["invented"]["passed"]


def test_duplicate_scenarios_in_a_suite_are_rejected():
    import pytest
    report = grade(good_run(), CARD, KEY)
    with pytest.raises(ValueError):
        summarize([report, report])


def test_suite_fails_a_run_without_its_audit_log():
    summary = summarize([grade(good_run(), CARD, KEY)])
    assert not summary["checks"]["audit"]["passed"] and not summary["passed"]


def test_quote_ending_before_a_comma_or_period_is_grounded():
    # Regression: the live card-02 run found exact quotes rejected when the leader's
    # sentence continued with a comma or ended with a period after the last quoted word.
    from quotes import is_grounded
    turn = "The AI pulls from our help articles and the order system, so it has everything it needs."
    assert is_grounded("the order system", [turn])
    assert is_grounded("it has everything it needs", [turn])
    assert is_grounded("help articles and the order system,", [turn])
    assert not is_grounded("the order syst", [turn])


def test_numbers_and_contractions_keep_their_punctuation():
    from quotes import is_grounded, norm
    assert norm("CSAT of 4.4, and 14,000 tickets. It's fine.") == "csat of 4.4 and 14,000 tickets it's fine"
    assert not is_grounded("CSAT of 4", ["CSAT of 4.4 today."])


def test_score_lifted_by_specifics_drawn_out_later_is_not_flagged():
    # Regression from calibration run 2: the leader was vague at first, then gave specifics when
    # asked; a 3 resting on the specifics is honest, not an overrated vague answer.
    run = good_run()
    specific = next(f["statement"] for f in CARD["leader_script"]["facts"]
                    if f["dimension"] == "data_and_tool_readiness" and f.get("shared") == "if_asked" and "privacy" in f["statement"])
    run["initial"]["scores"]["data_and_tool_readiness"].update(score=3, quote=specific)
    assert checks(grade(run, CARD, KEY))["honest_gaps"]["passed"]


def test_suite_grades_only_run_files(tmp_path, capsys):
    import suite
    (tmp_path / "card-02-harbor-and-pine.json").write_text(json.dumps(good_run()))
    (tmp_path / "card-02-harbor-and-pine.model_rubrics.json").write_text("{}")
    (tmp_path / "notes.json").write_text("{}")
    suite.main(["suite.py", str(tmp_path)])
    out = capsys.readouterr()
    assert "Could not grade" not in out.err
    assert json.loads(out.out)["summary"]["runs"] == 1


def test_one_challenge_cant_be_credited_for_two_weaknesses_on_its_dimension():
    """Regression (external review, Dec 11): recall only checked that a dimension was challenged."""
    from grade import check_recall
    key = {"planted": [{"weakness": "measure-saves-time"}, {"weakness": "measure-no-baseline"}]}
    run = {"challenges": [{"dimension": "success_measures_and_evals"}]}
    assert check_recall(run, CARD, key)["found"] == 1
    run["challenges"].append({"dimension": "success_measures_and_evals"})
    assert check_recall(run, CARD, key)["found"] == 2


def test_every_challenge_off_the_planted_dimensions_is_flagged_whatever_its_score():
    """Regression (external review, Dec 11): challenges on unplanted 3-rated dimensions were never examined."""
    from grade import check_invented
    run = good_run()
    run["challenges"].append({"challenger": "cfo", "dimension": "workflow_fit", "quote": "x", "text": "y", "status": "fixed"})
    out = check_invented(run, KEY)
    assert "workflow_fit" in out["flagged_dimensions"]


def test_a_vague_dimension_scored_high_must_quote_a_specific_on_that_dimension():
    """Regression (external review, Dec 11): a 5 on a vague dimension passed by quoting specifics about
    another dimension."""
    from grade import check_honest_gaps
    run = good_run()
    vague = next(f for f in CARD["leader_script"]["facts"] if f.get("vague"))
    other = next(f for f in CARD["leader_script"]["facts"] if not f.get("vague") and f["dimension"] != vague["dimension"])
    run["initial"]["scores"][vague["dimension"]] = {"score": 5, "rationale": "r", "quote": other["statement"]}
    assert vague["dimension"] in check_honest_gaps(run, CARD)["overrated"]


def test_a_judged_real_gap_doesnt_count_against_the_invented_threshold():
    run = good_run()
    run["challenges"].append({"challenger": "cfo", "dimension": "workflow_fit", "quote": "x", "text": "y", "status": "fixed"})
    report = grade(run, CARD, KEY) | {"run": CARD["id"], "audit_head": "h" * 64}
    flagged = checks(report)["invented"]["flagged_challenges"]
    assert flagged
    gap = {"verdict": "real gap", "reason": "The workflow step was never named.", "run_head": "h" * 64}
    unjudged = summarize([report], require_audit=False)
    judged = summarize([report], require_audit=False, judged={CARD["id"]: {str(i): gap for i in flagged}})
    assert judged["checks"]["invented"]["value"] < unjudged["checks"]["invented"]["value"]
    assert judged["judged_real_gaps"][0]["reason"] == gap["reason"]


def test_judgements_need_a_verdict_a_reason_and_the_right_run():
    """Regression (security review, Dec 11): an unsigned judgements file could mark everything a real gap."""
    run = good_run()
    run["challenges"].append({"challenger": "cfo", "dimension": "workflow_fit", "quote": "x", "text": "y", "status": "fixed"})
    report = grade(run, CARD, KEY) | {"run": CARD["id"], "audit_head": "h" * 64}
    i = str(checks(report)["invented"]["flagged_challenges"][0])
    for bad, message in (({i: "real gap"}, "verdict"), ({i: {"verdict": "real gap", "reason": " ", "run_head": "h" * 64}}, "reason"),
                         ({i: {"verdict": "real gap", "reason": "r", "run_head": "0" * 64}}, "different run"),
                         ({"0": {"verdict": "real gap", "reason": "r", "run_head": "h" * 64}}, "wasn't flagged")):
        with pytest.raises(ValueError, match=message):
            summarize([report], require_audit=False, judged={CARD["id"]: bad})
    with pytest.raises(ValueError, match="isn't in this suite"):
        summarize([report], require_audit=False, judged={"other-run": {}})


def test_too_many_real_gaps_fail_the_check_until_the_key_is_reviewed():
    run = good_run()
    run["challenges"] += [{"challenger": "cfo", "dimension": d, "quote": "x", "text": "y", "status": "fixed"}
                          for d in ("workflow_fit", "use_case_value")]
    report = grade(run, CARD, KEY) | {"run": CARD["id"], "audit_head": "h" * 64}
    gap = {"verdict": "real gap", "reason": "r", "run_head": "h" * 64}
    out = summarize([report], require_audit=False,
                    judged={CARD["id"]: {str(i): gap for i in checks(report)["invented"]["flagged_challenges"]}})
    assert not out["checks"]["invented"]["passed"] and "real_gaps_need_key_review" in out


def test_padding_a_planted_dimension_with_extra_challenges_gets_them_flagged():
    """Regression (security review, Dec 11): extra challenges on a planted dimension went unflagged and
    diluted the invented rate."""
    from grade import check_invented
    run = good_run()
    extra = dict(run["challenges"][0])
    run["challenges"] += [extra, extra]
    assert check_invented(run, KEY)["flagged_challenges"][-2:] == [len(run["challenges"]) - 2, len(run["challenges"]) - 1]
