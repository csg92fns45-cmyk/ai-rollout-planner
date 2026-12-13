"""Tests for scripts/validate_scenario.py."""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import validate_scenario  # noqa: E402
from validate_scenario import check_answer_key, check_coverage, check_scenario  # noqa: E402

SCENARIO = {
    "id": "test-bank", "schema_version": "1.0", "fictional": True,
    "company": {"name": "Test Bank", "industry": "bank", "employees": 900, "regulated": True, "description": "A test."},
    "leader": {"name": "Pat Doe", "title": "VP", "function": "customer service", "answer_style": "confident but vague"},
    "mandate": "Use AI in support.", "team": {"size": 60, "roles": ["agent"]},
    "workflows": [{"id": "replies", "name": "Reply drafts", "archetype": "cs-reply-drafts", "volume": "12,000 a month", "current_owner": "agents"}],
    "data_sources": [{"name": "Tickets", "owner": "Support ops", "access": "assumed", "permission": "unknown"}],
    "risks": [{"risk": "privacy"}], "approvers": [{"role": "Chief risk officer", "cares_about": "customer harm"}],
    "leader_script": {
        "facts": [
            {"dimension": "use_case_value", "statement": "It will save a lot of time.", "vague": True},
            {"dimension": "risk_and_controls", "statement": "An agent will check everything.", "vague": True},
            {"dimension": "success_measures_and_evals", "statement": "Handle time is 9 minutes today.", "shared": "if_asked"},
        ],
        "challenge_responses": [
            {"dimension": "use_case_value", "topic": "size of the benefit", "response": "fix",
             "statement": "About 600 agent hours a month, from 12,000 tickets at 3 minutes saved."},
            {"dimension": "risk_and_controls", "topic": "what reviewers check", "response": "accept_risk",
             "statement": "We'll keep agent review as the main control for the pilot."},
        ],
        "unknowns": [{"dimension": "success_measures_and_evals", "topic": "today's handle time"}],
    },
    "pilot": {"weeks": 6, "metrics": [{"metric": "handle-time", "baseline": 9, "target": 6}], "twists": [{"week": 3, "twist": "near-miss"}]},
}

KEY = {
    "scenario_id": "test-bank", "kind": "weak",
    "planted": [{"weakness": "value-unsized", "fact_index": 0, "response_index": 0},
                {"weakness": "risk-human-will-check", "fact_index": 1, "response_index": 1}],
    "expected_scores": {"use_case_value": 2, "workflow_fit": 3, "data_and_tool_readiness": 2, "risk_and_controls": 2,
                        "human_roles_and_ownership": 3, "success_measures_and_evals": None, "change_and_adoption": 3,
                        "rollout_and_gates": 3},
    "expected_verdict": "Not ready", "approved_by_alex": False,
    "expected_after": {"scores": {"use_case_value": 4, "workflow_fit": 3, "data_and_tool_readiness": 2, "risk_and_controls": 2,
                                  "human_roles_and_ownership": 3, "success_measures_and_evals": 3, "change_and_adoption": 3,
                                  "rollout_and_gates": 3},
                       "verdict": "Not ready"},
}


def test_valid_scenario_and_key(monkeypatch):
    # The coverage rule has its own tests below; this sample predates it and isn't tagged.
    monkeypatch.setattr(validate_scenario, "check_coverage", lambda scenario, key: [])
    assert check_scenario(SCENARIO) == []
    assert check_answer_key(KEY, SCENARIO) == []


def _tagged(value_covers, fix_covers=None):
    """A sample whose only scored dimension is use-case value (checklist: outcome, size, goal)."""
    s = copy.deepcopy(SCENARIO)
    s["leader_script"]["facts"][0]["covers"] = value_covers
    if fix_covers is not None:
        s["leader_script"]["challenge_responses"][0]["covers"] = fix_covers
    k = copy.deepcopy(KEY)
    k["expected_scores"] = {d: None for d in k["expected_scores"]}
    k["expected_after"]["scores"] = {d: None for d in k["expected_scores"]}
    return s, k


def test_coverage_untagged_card_is_rejected():
    s, k = _tagged([])
    assert any("not tagged" in e for e in check_coverage(s, k))


def test_coverage_unknown_item_is_rejected():
    s, k = _tagged(["outcome", "made_up"])
    assert any("unknown checklist items" in e for e in check_coverage(s, k))


def test_coverage_score_needs_enough_items():
    s, k = _tagged(["outcome"], fix_covers=["size"])
    k["expected_scores"]["use_case_value"] = 4          # a 4 needs 2 of 3
    errors = check_coverage(s, k)
    assert any("use_case_value before" in e and "missing" in e for e in errors)
    k["expected_scores"]["use_case_value"] = 3          # a 3 needs 2 of 3 (half, rounded up)
    assert check_coverage(s, k)
    s["leader_script"]["facts"][0]["covers"] = ["outcome", "size"]
    assert check_coverage(s, k) == []


def test_coverage_fixes_count_only_after_challenges():
    s, k = _tagged(["outcome"], fix_covers=["size", "goal", "cost"])
    k["expected_after"]["scores"]["use_case_value"] = 5
    assert check_coverage(s, k) == []
    k["expected_scores"]["use_case_value"] = 5
    assert any("use_case_value before" in e for e in check_coverage(s, k))


def test_coverage_accepted_risk_does_not_count():
    s, k = _tagged(["outcome"], fix_covers=["size"])
    s["leader_script"]["challenge_responses"][1]["covers"] = ["risks_named", "control_per_risk", "control_checker"]
    k["expected_after"]["scores"]["risk_and_controls"] = 3
    assert any("risk_and_controls after" in e for e in check_coverage(s, k))


def test_non_fictional_scenario_is_rejected():
    s = copy.deepcopy(SCENARIO)
    s["fictional"] = False
    assert check_scenario(s)


def test_answer_key_inside_scenario_is_rejected():
    s = copy.deepcopy(SCENARIO)
    s["planted_weaknesses"] = KEY["planted"]
    assert check_scenario(s)


def test_unknown_library_ids_are_reported():
    s = copy.deepcopy(SCENARIO)
    s["workflows"][0]["archetype"] = "made-up"
    s["risks"][0]["risk"] = "made-up"
    s["pilot"]["twists"][0]["week"] = 9
    errors = check_scenario(s)
    assert len(errors) == 3


def test_weakness_must_sit_in_a_fact_of_its_dimension():
    k = copy.deepcopy(KEY)
    k["planted"][0]["fact_index"] = 1
    assert any("tagged" in e for e in check_answer_key(k, SCENARIO))


def test_expected_verdict_must_match_the_rules():
    k = copy.deepcopy(KEY)
    k["expected_verdict"] = "Ready to approve"
    assert any("expected verdict" in e for e in check_answer_key(k, SCENARIO))


def test_strong_card_cannot_plant_weaknesses():
    k = copy.deepcopy(KEY)
    k["kind"] = "strong"
    assert any("strong card" in e for e in check_answer_key(k, SCENARIO))


def test_every_planted_weakness_needs_a_matching_response():
    k = copy.deepcopy(KEY)
    k["planted"][0]["response_index"] = 1
    assert any("challenge response" in e for e in check_answer_key(k, SCENARIO))


def test_weak_card_needs_a_fixable_challenge():
    s = copy.deepcopy(SCENARIO)
    s["leader_script"]["challenge_responses"][0]["response"] = "cannot_fix_yet"
    assert any("at least one challenge" in e for e in check_answer_key(KEY, s))


def test_scores_cannot_drop_after_challenges():
    k = copy.deepcopy(KEY)
    k["expected_after"]["scores"]["workflow_fit"] = 2
    assert any("lower than before" in e for e in check_answer_key(k, SCENARIO))


def test_after_verdict_must_match_the_rules():
    k = copy.deepcopy(KEY)
    k["expected_after"]["verdict"] = "Ready to approve"
    assert any("after challenges" in e for e in check_answer_key(k, SCENARIO))


def test_coverage_untagged_fix_is_reported():
    s, k = _tagged(["outcome"])
    errors = check_coverage(s, k)
    assert any("challenge response 0 is a fix" in e for e in errors)


def test_coverage_missing_dimension_in_checklist_is_reported(monkeypatch):
    real = validate_scenario._load

    def fake(path):
        data = real(path)
        if path.name == "coverage.json":
            data = {"dimensions": {k: v for k, v in data["dimensions"].items() if k != "workflow_fit"}}
        return data
    monkeypatch.setattr(validate_scenario, "_load", fake)
    s, k = _tagged(["outcome"], fix_covers=["size"])
    assert check_coverage(s, k) == ["coverage.json has no checklist for workflow_fit"]


def test_leader_brief_strips_checklist_tags():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import json as _json
    from leader_brief import CARDS, brief
    for path in sorted(CARDS.glob("card-*.json")):
        text = _json.dumps(brief(_json.loads(path.read_text())))
        assert '"covers"' not in text, path.name


def test_coverage_measures_capped_at_2_without_quality_check():
    s, k = _tagged(["outcome"], fix_covers=["size"])
    s["leader_script"]["facts"][2]["covers"] = ["baseline", "target", "measurement"]
    k["expected_scores"]["success_measures_and_evals"] = 3
    errors = check_coverage(s, k)
    assert any("success_measures_and_evals before" in e and "quality_test" in e for e in errors)
    s["leader_script"]["facts"][2]["covers"] = ["baseline", "quality_test"]
    assert check_coverage(s, k) == []


def test_percentage_sim_metrics_need_a_max_of_100():
    import validate_scenario as vs
    pilot = {"weeks": 4, "metrics": [{"metric": "output-quality", "baseline": 90, "target": 95}],
             "sim": {"metrics": [{"metric": "output-quality", "week1": 90, "end": 95}],
                     "decisions": {"widen": {"scale": 2, "effects": {}}, "fix": {"weeks": 2, "effects": {}}, "stop": {}}}}
    assert any("needs \"max\": 100" in e for e in vs.check_sim(pilot))
    pilot["sim"]["metrics"][0]["max"] = 100
    assert vs.check_sim(pilot) == []


def test_a_value_of_4_or_5_needs_a_rough_cost():
    """Dec 11 (approved by Alex, after the external review): a business case with no cost isn't credible,
    so value scores 4 or 5 only with a rough cost or effort; the rubric caps it at 3 without."""
    import json as _json
    import validate_scenario as vs
    ROOT = Path(__file__).resolve().parent.parent
    card = _json.loads((ROOT / "evals" / "cards" / "card-09-altamere-bank.json").read_text())
    key = _json.loads((ROOT / "evals" / "cards" / "answer_keys" / "card-09-altamere-bank.json").read_text())
    value = lambda errors: [e for e in errors if e.startswith("use_case_value")]  # noqa: E731  (risk items: see the Dec 13 coverage change)
    assert not value(vs.check_coverage(card, key))
    card["leader_script"]["facts"] = [f for f in card["leader_script"]["facts"] if "cost" not in f.get("covers", [])]
    assert any("needs cost" in e for e in value(vs.check_coverage(card, key)))


def test_a_weakness_cant_be_planted_where_the_interviewer_is_told_never_to_challenge():
    """Dec 13: the interviewer never challenges a 4 or 5, so a weakness planted on a dimension that starts there
    can't be found. A 3 or lower, or an unscored (null) dimension, is fine."""
    k = copy.deepcopy(KEY)
    for start, bad in ((5, True), (4, True), (3, False), (2, False), (None, False)):
        k["expected_scores"]["use_case_value"] = start
        errors = [e for e in check_answer_key(k, SCENARIO) if "never to challenge" in e or "never challenge" in e]
        assert bool(errors) is bad, start
        if bad:
            assert "value-unsized" in errors[0] and "use_case_value" in errors[0] and "4 or 5" in errors[0]


def _with_fix(statement):
    s = copy.deepcopy(SCENARIO)
    s["leader_script"]["challenge_responses"][0]["statement"] = statement
    return s


def test_the_planted_fix_cant_repeat_five_words_of_any_fact():
    """Dec 13: if the leader's fix reuses a fact's wording, the leader has effectively said it in the interview."""
    s = _with_fix("Fair point. It will SAVE a lot of time, about 600 hours.")      # fact 0: "It will save a lot of time."
    errors = [e for e in check_answer_key(KEY, s) if "repeats" in e]
    assert len(errors) == 1 and "value-unsized" in errors[0] and "[0]" in errors[0]
    # any fact counts, not only the one the weakness was planted in
    s = _with_fix("Handle time is 9 minutes today, so we saved 3.")                # fact 2
    assert any("[2]" in e for e in check_answer_key(KEY, s) if "repeats" in e)
    # punctuation and case are ignored, as the quote matcher ignores them
    s = _with_fix("it will, save: a LOT of time!")
    assert any("repeats" in e for e in check_answer_key(KEY, s))


def test_four_shared_words_in_a_row_are_fine():
    s = _with_fix("It will save a minute per ticket, from 12,000 tickets at 3 minutes saved.")     # 4 words: "it will save a"
    assert not any("repeats" in e for e in check_answer_key(KEY, s))
    assert not any("repeats" in e for e in check_answer_key(KEY, SCENARIO))
