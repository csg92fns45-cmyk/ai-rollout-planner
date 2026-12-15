# Scoring rules

Claude proposes the scores. The MCP server's `score_plan` tool checks them and does all the math, so the totals, the floor and the verdict are decided by code, not by the model.

## Per dimension

Each dimension gets:

- `score`: an integer from 1 to 5, or `null` with `status: "not_enough_information"`
- `rationale`: one sentence
- `quote`: the leader's own words that support the score, the evidence for it (required whenever there is a score). Never quote the gap or a vague line; the gap goes in the rationale
- `follow_up`: the question that would settle it (required when the status is not enough information)
- `cap_quote`: the leader's own words that show a cap's condition is met (required for a score at or above the cap, see below). Like every quote, it must be words the leader said and did not take back: "Legal has not approved it" can't back "Legal approved it"

## Caps

Some scores are capped unless the leader's own words show why a higher score is earned. The server refuses a score at or above the cap without a `cap_quote`.

| Dimension | Scores 2 at most (3 for value) unless `cap_quote` shows |
| --- | --- |
| Data and tool readiness (3 or more) | The leader confirming permission to use the data for this purpose |
| Success measures and evals (3 or more) | A way to check the quality of the output |
| Risk and controls (3 or more) | A control beyond a person reviewing the output, for the risk the plan most depends on (not a side risk). A leader who declines a control for a named material risk caps this at 2 |
| Rollout and gates (3 or more) | A rule for when to widen or stop |
| Use-case value (4 or more) | The cost, and in the leader's words the company goal the value serves (an AI mandate, wanting to be seen using AI, or "competitors use AI" is not a goal) |

One more limit, from the rubric rather than the server: if the only reason the leader gives is an AI mandate, wanting to be seen using AI, or "competitors use AI", use-case value scores 2 at most, even when the saving is sized.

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

Not enough information is for the initial score only: ask the follow-up before the final score. The final score must score every dimension.

## How the final score can change

Each challenge is closed by the leader, not by the tool: the tool proposes how it closed (fixed, risk accepted, cannot fix yet or disputed) with a quote of the leader's answer, and the leader confirms that or picks another. A proposal the leader hasn't confirmed counts as open, so it blocks the next challenge and the final score.

In the final score, a score may stay or fall. It may rise only on a dimension that has a challenge the leader confirmed as fixed, and its quote must be the leader's own answer to a challenge on that dimension (not something said earlier, and not an answer to a different dimension's challenge). A dimension first marked not enough information counts as 1. It may rise at most 2 points above its initial score for each challenge on that dimension the leader confirmed as fixed: one fixed challenge allows 1 to 3 but not 1 to 4, and two allow 1 to 5. A dimension whose challenges all closed without a fix can't rise. A capped dimension still needs its `cap_quote`.

Before the final score, re-read every leader answer since the initial score and remove any gap they have since answered. Never attach one metric's data source or frequency to another. Write "unconfirmed" only for something the leader said they don't know or would have to check.

## Verdict summary

After scoring, name:

1. The plan's biggest strength (the highest-scoring dimension, with its quote).
2. Its biggest exposure (a floor failure if there is one, otherwise the lowest-weighted-impact gap).
3. The three changes that would most raise its chance of approval, floor fixes first.
