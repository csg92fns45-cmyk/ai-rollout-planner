# Scoring rules

Claude proposes the scores. The MCP server's `score_plan` tool checks them and does all the math, so the totals, the floor and the verdict are decided by code, not by the model.

## Per dimension

Each dimension gets:

- `score`: an integer from 1 to 5, or `null` with `status: "not_enough_information"`
- `rationale`: one sentence
- `quote`: the leader's own words the score rests on (required whenever there is a score)
- `follow_up`: the question that would settle it (required when the status is not enough information)

## Weights

| Dimension | Weight |
| --- | --- |
| Use-case value | 1 |
| Workflow fit | 1 |
| Data and tool readiness | 1 |
| Risk and controls | 2 |
| Human roles and ownership | 1 |
| Success measures and evals | 2 |
| Change and adoption | 1 |
| Rollout and gates | 1 |

Weighted score = sum of (score × weight) ÷ sum of weights over the dimensions that have a score, to one decimal place.

## The floor

If any of these five dimensions scores below 3, or is marked not enough information, the plan cannot be "Ready to approve", whatever its weighted score. Its fixes are listed first.

- **Data and tool readiness**: the data is reachable and permitted for this use, and the AI tool is approved for it. No permission, no plan.
- **Risk and controls**: every named risk has a control.
- **Human roles and ownership**: one named owner is accountable for the AI's work.
- **Success measures and evals**: there is a baseline, a target and a way to check output quality.
- **Rollout and gates**: there is a limited pilot with at least a rough rule for when to widen or stop.

Weighting says how good a plan is; the floor says whether it can go forward. An approved plan goes straight into a gated pilot, so a plan without permission for its data, without an owner or without a gated pilot can't be approved, however strong the rest is. (Sources: OpenAI's evals course, on automatic fails; the Claude Enterprise course, on the constraint that must hold and on a named owner for each deployment.)

## Verdict (draft thresholds for Alex to approve)

| Verdict | Rule |
| --- | --- |
| Ready to approve | Floor passes, weighted score of 3.5 or more, and no more than one dimension marked not enough information |
| Needs work | Floor passes and weighted score of 2.5 to 3.4; or a score of 3.5+ with two or more dimensions marked not enough information |
| Not ready | Floor fails, or weighted score below 2.5 |

## Verdict summary

After scoring, name:

1. The plan's biggest strength (the highest-scoring dimension, with its quote).
2. Its biggest exposure (a floor failure if there is one, otherwise the lowest-weighted-impact gap).
3. The three changes that would most raise its chance of approval, floor fixes first.
