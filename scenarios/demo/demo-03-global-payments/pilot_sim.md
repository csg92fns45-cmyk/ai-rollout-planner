# Demo 3 (global payments): simulated pilot

Approved by Alex on Dec 11, 2026. Numbers checked against `mcp_server/pilot_sim.py`. Since this was written: percentages are capped at 100 (`"max": 100`), a second fix keeps the first repair rather than adding it again, and the last gate now projects each choice 4 weeks past the pilot.

The pilot runs 8 weeks with 40 analysts in the Europe hub, on two dispute types. Gates are at weeks 4 and 8. The simulator gives **fix at week 4** and **widen at week 8**, as `branches.json` intends. The validator passes. `check.py` passes.

## Metrics

Each metric moves in a straight line from its week-1 value to its end value. Twists and decisions are added on top.

| Metric | Baseline → target | Week 1 | End (week 8, before twists and decisions) |
| --- | --- | --- | --- |
| Time per response (handle-time) | 42 → 25 min | 31.25 (shown as 31.2) | 26 |
| QA pass rate (output-quality) | 88 → 95% | 92.5 | 96 |
| Win rate (conversion) | 38 → 45% | 36 | 43 |

## Twists

- **Out-of-date rules (stale-data), weeks 3 to 8.** A card network changes the evidence it requires for item-not-received disputes. The guide still has the old rule. QA falls by 3 points and stays down until the guide is fixed. The fix decision cancels it.
- **Surge (edge-case-surge), weeks 6 to 7.** A delivery partner fails and item-not-received disputes triple. Time per response rises by 3 minutes. It is over by the week 8 gate.

Neither twist is a stop event. Nothing false or unmasked reaches a card network.

## Decisions

- **Widen:** the pilot doubles to one more hub. New analysts add 2 minutes per response and cost 1 point of QA.
- **Fix:** the policy team updates the guide and checks it monthly. QA rises by 3 points, phased in over the 4-week rerun.
- **Stop:** the pilot ends at the gate.

## Gates

| Gate | Values | Computed | Widen leads to | Fix leads to | Stop |
| --- | --- | --- | --- | --- | --- |
| Week 4 | 29 min, 91% QA, 39% won; stale-data has happened | **fix** (QA is between 85 and 95%) | By week 8: 28 min, 92% QA, 43% won, twice the size. Week 8 then says fix, because the old rule is still in the guide. | By week 8: 26 min, 96%, 43%. Week 8 then says widen. | Ends at week 4 with 29 min, 91%, 39%. |
| Week 8 | 26 min, 96% QA, 43% won; both twists have happened | **widen** (under 30, at least 95, at least 38) | 26 min, 96%, 43%, twice the size | Same numbers at the current size | The pilot ends at week 8. |

Week by week on the intended path:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Minutes | 31.2 | 30.5 | 29.8 | 29.0 | 28.2 | 30.5 | 29.8 | 26.0 |
| QA % | 92.5 | 93.0 | 90.5 | 91.0 | 92.2 | 93.5 | 94.8 | 96.0 |
| Won % | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 |

## Gate rules and the leader's words

The rules come from Kofi's rollout challenge response on the main path, word for word. Each quote is grounded, and each threshold appears as a number in its quote.

- **Stop:** "stop if any filed response makes an unsupported claim or shows a card number" → the `near-miss` event.
- **Widen:** "widen to the next hub if a response takes under 30 minutes, 95% pass QA and the win rate holds at 38% or more" → time < 30, QA ≥ 95, win rate ≥ 38.
- **Fix:** "fix and rerun if QA is 85 to 95%" → 85 ≤ QA < 95. The simulator also falls back to fix when no rule matches.

**No changes to the leader's words.** The statement already gives every threshold the gates need, in one turn.

## What couldn't be matched exactly

1. **QA starts at 92.5% in week 1, above the 88% from the 120-case test.** With a straight-line trend, a 3-point dip and a fix that cancels it, the dip to 91 at week 4 and the 96 at week 8 both need a week-1 value that high. The two pilot dispute types could be read as the ones the drafts handle best. A lower week 1 would need a larger fix effect than the dip, or a different week-8 value.
2. **The win rate starts at 36% in week 1, below the 38% baseline.** That is what a straight line through 39 at week 4 and 43 at week 8 gives. It rests on very few decided cases, and no gate looks at week 1. The twists and decisions don't touch the win rate, because networks take 30 to 75 days to decide.
3. **Week 1 time per response is 31.25 minutes, shown as 31.2.** That value makes weeks 4 and 8 land exactly on 29 and 26.
4. **The stop rule uses the `near-miss` event.** The library has no twist for a false claim that actually reaches a network. `near-miss` is the only stop event, and its name says "caught just before reaching a customer". It never happens on this path, so the decisions don't depend on it. The week 8 "stop" story in `branches.json` (an analyst files "delivered" with no proof) is a story the visitor reads. The sim doesn't produce it. At week 8, the stop alternative only shows the pilot ending with the same numbers.
5. **At week 8, widen, fix and stop all show the same week-8 numbers.** Week 8 is the last week, and decisions take effect the week after a gate. Only the scale (2 vs 1) and whether the pilot ends differ.
6. **The `branches.json` prose has a second fix trigger: time of 30 minutes or more.** Kofi doesn't say it, so there is no rule for it. It makes no difference, because fix is the fallback whenever widen fails.

## Files

- `/tmp/sim/demo-03-global-payments/scenario.json`: the copy with `pilot.sim` added. Nothing else changed.
- `/tmp/sim/demo-03-global-payments/answer_key.json`: an unchanged copy.
- `/tmp/sim/demo-03-global-payments/check.py`: the machine check.
- `/tmp/sim/demo-03-global-payments/repo/`: a scratch copy of the repo used for validation.

## For Alex to decide

- Is a week-1 QA of 92.5% acceptable (item 1)?
- Is `near-miss` acceptable as the stand-in event for "a filed response makes an unsupported claim" (item 4)?
