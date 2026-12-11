"""Tests for the scoring rules in mcp_server/rules.py."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from rules import DIMENSIONS, NEEDS_WORK, NOT_READY, READY, verdict, weighted_score  # noqa: E402


def scores(default=4, **overrides):
    """Build a full score dict with every dimension set to default unless overridden."""
    return {d: overrides.get(d, default) for d in DIMENSIONS}


def test_weights_double_the_two_floor_dimensions():
    s = scores(3, risk_and_controls=5, success_measures_and_evals=5)
    assert weighted_score(s) == round((6 * 3 + 2 * 5 + 2 * 5) / 10, 1)


def test_strong_plan_is_ready():
    assert verdict(scores(4))["verdict"] == READY


def test_floor_blocks_an_otherwise_strong_plan():
    result = verdict(scores(5, risk_and_controls=2))
    assert result["verdict"] == NOT_READY
    assert result["floor_failures"] == ["risk_and_controls"]


def test_unscored_floor_dimension_fails_the_floor():
    assert verdict(scores(5, success_measures_and_evals=None))["verdict"] == NOT_READY


def test_two_unscored_dimensions_cap_at_needs_work():
    assert verdict(scores(5, workflow_fit=None, change_and_adoption=None))["verdict"] == NEEDS_WORK


def test_middle_band_needs_work():
    assert verdict(scores(3))["verdict"] == NEEDS_WORK


def test_low_scores_not_ready():
    assert verdict(scores(2, risk_and_controls=3, success_measures_and_evals=3))["verdict"] == NOT_READY


@pytest.mark.parametrize("bad", [0, 6, 3.5, "4", True])
def test_rejects_invalid_scores(bad):
    with pytest.raises(ValueError):
        verdict(scores(4, workflow_fit=bad))


def test_rejects_missing_or_extra_dimensions():
    s = scores(4)
    del s["workflow_fit"]
    with pytest.raises(ValueError):
        verdict(s)
    with pytest.raises(ValueError):
        verdict(scores(4) | {"vibes": 5})


@pytest.mark.parametrize("bad", [None, [], "scores", 5])
def test_rejects_non_object_scores(bad):
    with pytest.raises(ValueError):
        verdict(bad)


def test_dimension_lists_match_across_code_and_schemas():
    import json
    root = Path(__file__).resolve().parent.parent
    scenario = json.loads((root / "scenarios/library/scenario.schema.json").read_text())
    key = json.loads((root / "evals/cards/answer_key.schema.json").read_text())
    assert list(DIMENSIONS) == scenario["$defs"]["dimension"]["enum"]
    assert list(DIMENSIONS) == key["$defs"]["scores"]["required"]


@pytest.mark.parametrize("dim", ["data_and_tool_readiness", "human_roles_and_ownership", "rollout_and_gates"])
def test_owner_and_gated_pilot_are_floors(dim):
    result = verdict(scores(5, **{dim: 2}))
    assert result["verdict"] == NOT_READY
    assert result["floor_failures"] == [dim]
    assert verdict(scores(5, **{dim: None}))["verdict"] == NOT_READY


def test_owner_and_rollout_still_count_single():
    s = scores(3, human_roles_and_ownership=5, rollout_and_gates=5)
    assert weighted_score(s) == round((4 * 3 + 2 * 5 + 2 * 3 * 2) / 10, 1)
