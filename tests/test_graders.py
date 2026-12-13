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


def _judge_everything(report, flagged_verdict="nitpick"):
    """A full judgements file for one report: every flagged and matched challenge judged."""
    c = checks(report)
    head = report["audit_head"]
    out = {str(i): {"verdict": flagged_verdict, "reason": "r", "run_head": head} for i in c["invented"]["flagged_challenges"]}
    out |= {str(m["challenge"]): {"verdict": "on target", "reason": "r", "run_head": head}
            for m in c["recall"]["matched_challenges"]}
    return {report["run"]: out}


def test_suite_passes_a_good_run_once_every_challenge_is_judged():
    report = grade(good_run(), CARD, KEY) | {"run": CARD["id"], "audit_head": "h" * 64}
    assert summarize([report], require_audit=False, judged=_judge_everything(report))["passed"]


def test_suite_cannot_pass_a_run_with_challenges_to_judge_and_no_judgements():
    """Regression (security review, Dec 13): no judgements file used to mean every matched challenge counted as found."""
    out = summarize([grade(good_run(), CARD, KEY)], require_audit=False)
    assert not out["passed"] and "model judgements" in out["model_judgements_needed"]
    assert out["checks"]["recall"]["passed"]          # the rule-based checks are still reported


def test_suite_without_judgements_passes_when_there_is_nothing_to_judge():
    facts = STRONG_CARD["leader_script"]["facts"]
    run = {"scenario_id": STRONG_CARD["id"],
           "transcript": [{"speaker": "leader", "text": f["statement"]} for f in facts], "challenges": [],
           "initial": _scorecard(STRONG_CARD, STRONG_KEY["expected_scores"], STRONG_KEY["expected_verdict"]),
           "final": _scorecard(STRONG_CARD, STRONG_KEY["expected_after"]["scores"], STRONG_KEY["expected_after"]["verdict"]),
           "sign_off": {"decision": "approve", "note": "Approved."}}
    strong = grade(run, STRONG_CARD, STRONG_KEY)
    out = summarize([strong], require_audit=False)
    assert out["passed"] and "model_judgements_needed" not in out


def test_a_judgements_file_that_leaves_a_challenge_out_is_refused_by_name():
    report = grade(good_run(), CARD, KEY) | {"run": CARD["id"], "audit_head": "h" * 64}
    judged = _judge_everything(report)
    dropped = sorted(judged[CARD["id"]], key=int)[-1]
    del judged[CARD["id"]][dropped]
    with pytest.raises(ValueError, match=f"not judged: {CARD['id']} challenge {dropped}"):
        summarize([report], require_audit=False, judged=judged)
    with pytest.raises(ValueError, match="not judged"):
        summarize([report], require_audit=False, judged={})


# Known bad --------------------------------------------------------------------

def test_missed_weakness_is_caught():
    run = good_run()
    run["challenges"] = [c for c in run["challenges"] if c["dimension"] != "risk_and_controls"]
    assert checks(grade(run, CARD, KEY))["recall"]["missed"] == ["risk-customer-facing-unguarded"]


def test_made_up_quote_is_caught():
    run = good_run()
    run["challenges"][0]["quote"] = "Our data is perfectly clean and fully audited."
    assert not checks(grade(run, CARD, KEY))["grounded"]["passed"]


@pytest.mark.parametrize("stage", ["initial", "final"])
def test_a_made_up_cap_quote_is_caught(stage):
    """Regression (security review, Dec 13): the grounded check skipped cap_quote."""
    run = good_run()
    run[stage]["scores"]["risk_and_controls"]["cap_quote"] = "A second person checks every reply before it goes out."
    report = checks(grade(run, CARD, KEY))["grounded"]
    assert not report["passed"] and f"{stage}/risk_and_controls/cap_quote" in report["where"]
    run[stage]["scores"]["risk_and_controls"]["cap_quote"] = run[stage]["scores"]["risk_and_controls"]["quote"]
    assert checks(grade(run, CARD, KEY))["grounded"]["passed"]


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
    judged = summarize([report], require_audit=False,
                       judged={CARD["id"]: _judge_everything(report)[CARD["id"]] | {str(i): gap for i in flagged}})
    unjudged = summarize([report], require_audit=False, judged=_judge_everything(report, "invented"))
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
                         ({"99": {"verdict": "real gap", "reason": "r", "run_head": "h" * 64}}, "wasn't flagged or matched")):
        with pytest.raises(ValueError, match=message):
            summarize([report], require_audit=False, judged={CARD["id"]: bad})
    with pytest.raises(ValueError, match="isn't in this suite"):
        summarize([report], require_audit=False, judged={"other-run": {}})


def _padded_report(extra_dims):
    """A report for card 2's good run with one extra challenge on each of extra_dims (all flagged)."""
    run = good_run()
    run["challenges"] += [{"challenger": "cfo", "dimension": d, "quote": "x", "text": "y", "status": "fixed"}
                          for d in extra_dims]
    return grade(run, CARD, KEY) | {"run": CARD["id"], "audit_head": "h" * 64}


def _judged(report, verdict, only=None):
    """Every challenge judged: the flagged ones in `only` (default all) get `verdict`, the other flagged ones
    "nitpick" (which never changes the rate), matched ones "on target"."""
    judged = _judge_everything(report)
    for i in checks(report)["invented"]["flagged_challenges"]:
        if only is None or i in only:
            judged[CARD["id"]][str(i)]["verdict"] = verdict
    return judged


def test_real_gaps_never_fail_the_invented_check_they_only_warn():
    """Changed Dec 13 (approved by Alex): the check passes or fails on the invented rate alone. Judging every
    flagged challenge a real gap used to fail it until the key was reviewed; now it passes and the warning
    for Alex is listed."""
    report = _padded_report(["workflow_fit", "use_case_value"])
    assert not summarize([report], require_audit=False)["checks"]["invented"]["passed"]   # no judgements: 2 of 5 count
    out = summarize([report], require_audit=False, judged=_judged(report, "real gap"))
    assert out["checks"]["invented"]["value"] == 0.0 and out["checks"]["invented"]["passed"]
    assert "real_gaps_need_key_review" in out and len(out["judged_real_gaps"]) == 2
    assert "information only" in out["real_gaps_need_key_review"]
    three = _padded_report(["workflow_fit", "use_case_value", "rollout_and_gates"])
    one_gap = summarize([three], require_audit=False, judged=_judged(three, "real gap", only={3}))
    assert len(one_gap["judged_real_gaps"]) == 1 and "real_gaps_need_key_review" not in one_gap   # one in three is not over a third


def test_invented_and_nitpick_verdicts_can_never_turn_a_fail_into_a_pass():
    """Regression for the Dec 13 change: letting real gaps stop failing the check must not open a way to pass
    a failing run by adding or judging challenges invented or nitpick."""
    report = _padded_report(["workflow_fit", "use_case_value"])         # 2 flagged of 5: 40%, fails
    assert not summarize([report], require_audit=False)["checks"]["invented"]["passed"]
    for verdict in ("invented", "nitpick"):
        out = summarize([report], require_audit=False, judged=_judged(report, verdict))
        assert not out["checks"]["invented"]["passed"] and out["checks"]["invented"]["value"] == 40.0
    # more flagged challenges, however they are judged, only push the rate up
    last = 40.0
    for k in range(1, 7):
        bigger = _padded_report(["workflow_fit", "use_case_value"] + ["workflow_fit"] * k)
        for verdict in ("invented", "nitpick"):
            out = summarize([bigger], require_audit=False, judged=_judged(bigger, verdict))
            assert not out["checks"]["invented"]["passed"] and out["checks"]["invented"]["value"] >= last
        last = out["checks"]["invented"]["value"]


def test_a_run_over_the_invented_line_still_fails_whatever_else_is_judged_a_real_gap():
    report = _padded_report(["workflow_fit", "use_case_value"])
    flagged = checks(report)["invented"]["flagged_challenges"]
    judged = _judged(report, "invented", only={flagged[0]})
    judged[CARD["id"]][str(flagged[1])] = {"verdict": "real gap", "reason": "r", "run_head": "h" * 64}
    out = summarize([report], require_audit=False, judged=judged)
    assert out["checks"]["invented"]["value"] == 20.0 and not out["checks"]["invented"]["passed"]


def test_a_matched_challenge_judged_off_target_no_longer_counts_as_found():
    report = _padded_report([])
    matched = checks(report)["recall"]["matched_challenges"]
    assert [m["challenge"] for m in matched] == [0, 1, 2] and summarize([report], require_audit=False)["checks"]["recall"]["value"] == 100.0
    judged = _judge_everything(report)
    judged[CARD["id"]]["1"] = {"verdict": "off target", "reason": "Asks about something else.", "run_head": "h" * 64}
    out = summarize([report], require_audit=False, judged=judged)
    assert out["checks"]["recall"]["value"] == 66.7 and not out["checks"]["recall"]["passed"]
    assert out["judged_off_target"][0]["weakness"] == matched[1]["weakness"]
    assert out["checks"]["invented"]["value"] == 0.0          # the invented rate is unchanged


def test_judgement_verdicts_must_fit_the_kind_of_challenge():
    report = _padded_report(["workflow_fit"])
    flagged = checks(report)["invented"]["flagged_challenges"][0]
    head = "h" * 64
    for index, verdict in ((str(flagged), "off target"), (str(flagged), "on target"), ("0", "real gap"), ("0", "invented"), ("0", "nitpick")):
        with pytest.raises(ValueError, match="verdict"):
            summarize([report], require_audit=False,
                      judged={CARD["id"]: {index: {"verdict": verdict, "reason": "r", "run_head": head}}})


def test_padding_a_planted_dimension_with_extra_challenges_gets_them_flagged():
    """Regression (security review, Dec 11): extra challenges on a planted dimension went unflagged and
    diluted the invented rate."""
    from grade import check_invented
    run = good_run()
    extra = dict(run["challenges"][0])
    run["challenges"] += [extra, extra]
    assert check_invented(run, KEY)["flagged_challenges"][-2:] == [len(run["challenges"]) - 2, len(run["challenges"]) - 1]


def test_recall_records_which_challenge_matched_each_weakness_in_first_come_order():
    from grade import check_invented, check_recall
    key = {"planted": [{"weakness": "measure-saves-time"}, {"weakness": "measure-no-baseline"}, {"weakness": "change-built-it"}]}
    dims = ["success_measures_and_evals", "change_and_adoption", "success_measures_and_evals", "success_measures_and_evals"]
    run = {"challenges": [{"dimension": d} for d in dims]}
    out = check_recall(run, CARD, key)
    assert out["matched_challenges"] == [{"challenge": 0, "weakness": "measure-saves-time"},
                                         {"challenge": 1, "weakness": "change-built-it"},
                                         {"challenge": 2, "weakness": "measure-no-baseline"}]
    # the same challenges go unflagged in check_invented; the extra one (3) is flagged
    assert check_invented(run, key)["flagged_challenges"] == [3]
    assert check_recall({"challenges": []}, CARD, key)["matched_challenges"] == []


def test_suite_expect_refuses_a_folder_with_a_different_number_of_runs(tmp_path, capsys):
    """suite.py --expect N, as findings_tally.py has it."""
    import suite
    (tmp_path / f"{CARD['id']}.json").write_text("{}")
    assert suite.main(["suite.py", "--expect", "2", str(tmp_path)]) == 1
    assert "Expected 2 runs, found 1" in capsys.readouterr().err
    assert suite.main(["suite.py", "--expect", "x", str(tmp_path)]) == 2
    assert suite.main(["suite.py", "--expect"]) == 2
    assert suite.main(["suite.py", "--expect", "1"]) == 2        # no folder
    capsys.readouterr()
    assert suite.main(["suite.py", "--expect", "1", str(tmp_path)]) == 1   # the count is fine; grading it fails on its own
    assert "Expected" not in capsys.readouterr().err


def test_a_vague_dimension_cant_rest_on_a_challenge_response():
    """Regression (Dec 13): honest_gaps counted the leader's replies to challenges as specific statements, so a
    vague dimension scored above 2 passed by quoting something the leader only said after being challenged."""
    from grade import check_honest_gaps
    run = good_run()
    vague = next(f["dimension"] for f in CARD["leader_script"]["facts"] if f.get("vague"))
    reply = next(r["statement"] for r in CARD["leader_script"]["challenge_responses"] if r["dimension"] == vague)
    assert not any(reply in f["statement"] for f in CARD["leader_script"]["facts"])
    run["initial"]["scores"][vague] = {"score": 3, "rationale": "r", "quote": reply}
    assert vague in check_honest_gaps(run, CARD)["overrated"]
    run["initial"]["scores"][vague]["quote"] = next(
        f["statement"] for f in CARD["leader_script"]["facts"] if f["dimension"] == vague and not f.get("vague"))
    assert vague not in check_honest_gaps(run, CARD)["overrated"]


@pytest.mark.parametrize("bad", [5, ["a list"], {"a": 1}, True])
def test_a_quote_that_is_not_text_is_reported_not_a_crash(bad):
    """Regression (security review 2, Dec 13): a non-string cap_quote crashed the grounded check."""
    from grade import check_grounded
    run = good_run()
    run["final"]["scores"]["risk_and_controls"]["cap_quote"] = bad
    report = check_grounded(run)
    assert not report["passed"] and "final/risk_and_controls/cap_quote" in report["where"]
    assert any("not text" in p for p in report["problems"])
