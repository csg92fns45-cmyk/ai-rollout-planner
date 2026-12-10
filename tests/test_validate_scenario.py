"""Tests for scripts/validate_scenario.py."""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from validate_scenario import check_answer_key, check_scenario  # noqa: E402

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
        ],
        "unknowns": [{"dimension": "success_measures_and_evals", "topic": "today's handle time"}],
    },
    "pilot": {"weeks": 6, "metrics": [{"metric": "handle-time", "baseline": 9, "target": 6}], "twists": [{"week": 3, "twist": "near-miss"}]},
}

KEY = {
    "scenario_id": "test-bank", "kind": "weak",
    "planted": [{"weakness": "value-unsized", "fact_index": 0}, {"weakness": "risk-human-will-check", "fact_index": 1}],
    "expected_scores": {"use_case_value": 2, "workflow_fit": 3, "data_and_tool_readiness": 2, "risk_and_controls": 2,
                        "human_roles_and_ownership": 3, "success_measures_and_evals": None, "change_and_adoption": 3,
                        "rollout_and_gates": 3},
    "expected_verdict": "Not ready", "approved_by_alex": False,
}


def test_valid_scenario_and_key():
    assert check_scenario(SCENARIO) == []
    assert check_answer_key(KEY, SCENARIO) == []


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
