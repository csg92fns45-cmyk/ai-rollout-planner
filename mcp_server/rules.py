"""Scoring rules for AI Rollout Planner, shared by the MCP server and the validators.

Code, not the model, does the scoring math: weights, the floor and the verdict.
The rules follow skills/rollout-rubric/scoring.md.
"""

DIMENSIONS = (
    "use_case_value",
    "workflow_fit",
    "data_and_tool_readiness",
    "risk_and_controls",
    "human_roles_and_ownership",
    "success_measures_and_evals",
    "change_and_adoption",
    "rollout_and_gates",
)

WEIGHTS = {d: 1 for d in DIMENSIONS} | {"risk_and_controls": 2, "success_measures_and_evals": 2}

FLOOR_DIMENSIONS = (
    "data_and_tool_readiness",
    "risk_and_controls",
    "human_roles_and_ownership",
    "success_measures_and_evals",
    "rollout_and_gates",
)
FLOOR_MIN = 3

READY, NEEDS_WORK, NOT_READY = "Ready to approve", "Needs work", "Not ready"
VERDICTS = (READY, NEEDS_WORK, NOT_READY)


def _check_scores(scores: dict) -> None:
    """Raise ValueError unless scores has every dimension, each an int 1-5 or None."""
    if not isinstance(scores, dict):
        raise ValueError("scores must be an object with the eight dimensions")
    missing = [d for d in DIMENSIONS if d not in scores]
    extra = [d for d in scores if d not in DIMENSIONS]
    if missing or extra:
        shown = [repr(k)[:40] for k in extra[:3]]
        raise ValueError(f"scores must have exactly the eight dimensions; missing {missing}, "
                         f"{len(extra)} unexpected (e.g. {shown})")
    for d, s in scores.items():
        if s is not None and (isinstance(s, bool) or not isinstance(s, int) or not 1 <= s <= 5):
            raise ValueError(f"{d}: score must be an integer from 1 to 5, or null for not enough information")


def weighted_score(scores: dict) -> float | None:
    """Weighted average over the dimensions that have a score, to one decimal place."""
    _check_scores(scores)
    scored = [d for d in DIMENSIONS if scores[d] is not None]
    if not scored:
        return None
    total = sum(scores[d] * WEIGHTS[d] for d in scored)
    return round(total / sum(WEIGHTS[d] for d in scored), 1)


def floor_failures(scores: dict) -> list[str]:
    """Floor dimensions that are below 3 or not scored."""
    _check_scores(scores)
    return [d for d in FLOOR_DIMENSIONS if scores[d] is None or scores[d] < FLOOR_MIN]


def verdict(scores: dict) -> dict:
    """Return the weighted score, floor failures, unscored dimensions and the verdict."""
    ws = weighted_score(scores)
    failed = floor_failures(scores)
    unscored = [d for d in DIMENSIONS if scores[d] is None]
    if failed or ws is None or ws < 2.5:
        result = NOT_READY
    elif ws >= 3.5 and len(unscored) <= 1:
        result = READY
    else:
        result = NEEDS_WORK
    return {"weighted_score": ws, "floor_failures": failed, "not_enough_information": unscored, "verdict": result}
