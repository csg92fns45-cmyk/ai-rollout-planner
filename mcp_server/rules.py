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

# Value, workflow fit and adoption don't block a weak-but-present answer, but a 1 (missing or
# contradictory) does: a plan with no business value can't be approved however well it is governed.
LOW_FLOOR_DIMENSIONS = ("use_case_value", "workflow_fit", "change_and_adoption")
LOW_FLOOR_MIN = 2

# A dimension marked "not enough information" counts as the lowest score, so leaving a gap open
# can never do better than an honest low score.
UNSCORED_AS = 1

# Scores the rubric caps unless the leader's own words show the cap condition is met. The code can't judge
# meaning, so it asks for a quote (cap_quote) that is grounded in what the leader said and not negated.
# dimension -> (lowest score that needs the quote, what the quote must show)
CAPS = {
    "data_and_tool_readiness": (3, "data scores 2 at most unless you quote the leader confirming permission "
                                   "to use the data for this purpose"),
    "success_measures_and_evals": (3, "success measures score 2 at most unless you quote the leader describing "
                                      "a way to check the quality of the output"),
    "risk_and_controls": (3, "risk and controls score 2 at most unless you quote the leader describing a control "
                             "beyond a person reviewing the output"),
    "rollout_and_gates": (3, "rollout and gates score 2 at most unless you quote the leader giving a rule for "
                             "widening or stopping"),
    "use_case_value": (4, "use case value scores 3 at most unless you quote the leader stating the cost"),
}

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


def weighted_score(scores: dict) -> float:
    """Weighted average over all eight dimensions, to one decimal place. A dimension marked
    not enough information counts as 1, never as missing from the average."""
    _check_scores(scores)
    total = sum((UNSCORED_AS if scores[d] is None else scores[d]) * WEIGHTS[d] for d in DIMENSIONS)
    return round(total / sum(WEIGHTS.values()), 1)


def floor_failures(scores: dict) -> list[str]:
    """Dimensions below their floor: the five floor dimensions below 3, and value, workflow fit and
    adoption at 1. A dimension marked not enough information fails its floor."""
    _check_scores(scores)
    failed = [d for d in FLOOR_DIMENSIONS if scores[d] is None or scores[d] < FLOOR_MIN]
    return failed + [d for d in LOW_FLOOR_DIMENSIONS if scores[d] is None or scores[d] < LOW_FLOOR_MIN]


def verdict(scores: dict) -> dict:
    """Return the weighted score, floor failures, unscored dimensions and the verdict."""
    ws = weighted_score(scores)
    failed = floor_failures(scores)
    unscored = [d for d in DIMENSIONS if scores[d] is None]
    if failed or ws < 2.5:
        result = NOT_READY
    elif ws >= 3.5 and not unscored:
        result = READY
    else:
        result = NEEDS_WORK
    return {"weighted_score": ws, "floor_failures": failed, "not_enough_information": unscored, "verdict": result}
