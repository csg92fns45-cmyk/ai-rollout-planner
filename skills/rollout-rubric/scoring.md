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

Weighted score = sum of (score × weight) ÷ sum of all weights (10), to one decimal place. A dimension marked not enough information counts as 1: leaving a gap open never scores better than an honest low score.

## The floor

If any of these five dimensions scores below 3, or is marked not enough information, the plan cannot be "Ready to approve", whatever its weighted score. Its fixes are listed first.

- **Data and tool readiness**: the data is reachable and permitted for this use, and the AI tool is approved for it. No permission, no plan.
- **Risk and controls**: every named risk has a control.
- **Human roles and ownership**: one named owner is accountable for the AI's work.
- **Success measures and evals**: there is a baseline, a target and a way to check output quality.
- **Rollout and gates**: there is a limited pilot with at least a rough rule for when to widen or stop.

Value, workflow fit, and change and adoption have a lower floor: a 1 (missing, or contradicts itself) or not enough information blocks "Ready to approve"; a 2 doesn't. A plan with no business value, no workable step or no reason for the team to use it can't be approved however well it is governed.

Weighting says how good a plan is; the floor says whether it can go forward. An approved plan goes straight into a gated pilot, so a plan without permission for its data, without an owner or without a gated pilot can't be approved, however strong the rest is. (Sources: OpenAI's evals course, on automatic fails; the Claude Enterprise course, on the constraint that must hold and on a named owner for each deployment.)

## Verdict

| Verdict | Rule |
| --- | --- |
| Ready to approve | Every floor passes, weighted score of 3.5 or more, and every dimension scored |
| Needs work | Every floor passes and weighted score of 2.5 to 3.4 |
| Not ready | A floor fails, or weighted score below 2.5 |

Not enough information is for the initial score only: ask the follow-up before the final score. The final score must score every dimension, and a dimension whose challenges all closed without a fix (risk accepted, cannot fix yet or disputed) can't score higher than it did before.

## Verdict summary

After scoring, name:

1. The plan's biggest strength (the highest-scoring dimension, with its quote).
2. Its biggest exposure (a floor failure if there is one, otherwise the lowest-weighted-impact gap).
3. The three changes that would most raise its chance of approval, floor fixes first.
