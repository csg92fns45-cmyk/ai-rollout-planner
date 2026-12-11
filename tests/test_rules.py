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


def test_unscored_dimensions_fail_their_floor_and_count_as_1():
    v = verdict(scores(5, workflow_fit=None, change_and_adoption=None))
    assert v["verdict"] == NOT_READY and v["weighted_score"] == 4.2
    assert set(v["floor_failures"]) == {"workflow_fit", "change_and_adoption"}


def test_not_enough_information_never_beats_a_low_score():
    """Regression (external review, Dec 11): leaving value unscored used to give 3.6, Ready to approve,
    where an honest 2 gave 3.4, Needs work."""
    base = dict(data_and_tool_readiness=3, risk_and_controls=4, human_roles_and_ownership=3,
                success_measures_and_evals=4, rollout_and_gates=3, workflow_fit=4, change_and_adoption=3)
    by_value = {v: verdict(scores(3, use_case_value=v, **base)) for v in (None, 1, 2, 3)}
    same = ("weighted_score", "floor_failures", "verdict")
    assert {k: by_value[None][k] for k in same} == {k: by_value[1][k] for k in same}
    assert by_value[None]["weighted_score"] < by_value[2]["weighted_score"] < by_value[3]["weighted_score"]
    assert by_value[None]["verdict"] != READY


def test_no_value_blocks_approval_however_well_governed():
    """Regression (external review, Dec 11): value 1, adoption 1 used to reach Ready to approve."""
    v = verdict(scores(5, use_case_value=1, workflow_fit=2, change_and_adoption=1,
                       data_and_tool_readiness=4, risk_and_controls=4, human_roles_and_ownership=4))
    assert v["verdict"] == NOT_READY and set(v["floor_failures"]) == {"use_case_value", "change_and_adoption"}


def test_a_2_on_value_workflow_or_adoption_passes_the_low_floor():
    for dim in ("use_case_value", "workflow_fit", "change_and_adoption"):
        assert verdict(scores(5, **{dim: 2}))["verdict"] == READY


def test_ready_needs_every_dimension_scored():
    assert verdict(scores(5, use_case_value=None))["verdict"] != READY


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
