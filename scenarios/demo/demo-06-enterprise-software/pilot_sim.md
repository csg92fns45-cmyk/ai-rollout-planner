# Demo 6 (Ostrevane Software): pilot simulation

Approved by Alex on Dec 11, 2026. Numbers checked against `mcp_server/pilot_sim.py`. Since this was written: percentages are capped at 100 (`"max": 100`), a second fix keeps the first repair rather than adding it again, and the last gate now projects each choice 4 weeks past the pilot.

Files:
- `/tmp/sim/demo-06-enterprise-software/scenario.json`: a copy of the scenario. The only change is the new `pilot.sim` block.
- `/tmp/sim/demo-06-enterprise-software/check.py`: the machine check.
- `/tmp/sim/demo-06-enterprise-software/repo/`: a scratch copy of the repo used to run the validator.

No repository file was edited. The answer key is unchanged.

## Metrics: week 1 and end values

The pilot runs 8 weeks. Each metric moves in a straight line from its week-1 value to its end value. Twists and decisions are added on top of that line.

| Metric | Baseline today | Target | Week 1 | End (week 8) |
| --- | --- | --- | --- | --- |
| Hours per questionnaire (`handle-time`) | 22 | 9 | 13 | 9 |
| Business days to return it (`cycle-time`) | 9 | 4 | 5.6 | 4 |
| Sampled answers passing (`output-quality`) | 93% | 95% | 95.3% | 97% |
| Answers corrected later (`error-rate`) | 1.2% | 1.2% or lower | 0.4% | 0.5% |

## Twists

| Twist | When | What happens | Effect |
| --- | --- | --- | --- |
| `edge-case-surge` (new regulation) | Starts week 3 and lasts 6 weeks (to week 8) | Questionnaires about the new (fictional) incident-reporting rule have no approved library answers. Their questions are sent to the security assurance queue, and the queue slows down. | +1.2 hours and +1.5 days. Quality is unchanged because nothing is invented. Not a stop event. |
| `strong-results` | Weeks 6 and 7 | After the fix, results beat the target early, and another region asks to join. | −1.6 hours, −0.7 days, +0.5 points of quality. Not a stop event. |

The surge lasts until the pilot ends because those questionnaires keep coming in. Only the week 4 fix (new library answers) removes its effect. Without the fix, the surge would still be there at week 8.

No twist is a stop event. The plan has no case where a wrong commitment reaches a customer.

## What each decision does

- **Widen**: the scale goes up 7.5 times (600 engineers ÷ 80). The effects are +2 hours, +6 days, −3 points of quality and +0.6 points of corrections. All of the regulation questions land on the same 14 analysts, so the queue passes two weeks and analysts rush.
- **Fix**: −1.2 hours and −1.5 days, which cancels the surge. The effect builds over 2 weeks: half of it in week 5 and all of it from week 6. That matches the 48 answers being written in week 5. The sim's `fix.weeks` sets only how long this ramp takes. The four-week rerun itself is the time from week 5 to week 8.
- **Stop**: the pilot ends at the gate.

## Week by week on the intended path (fix at week 4, widen at week 8)

| Week | Hours | Days | Passing | Corrected |
| --- | --- | --- | --- | --- |
| 1 | 13.0 | 5.6 | 95.3% | 0.4% |
| 2 | 12.4 | 5.4 | 95.5% | 0.4% |
| 3 | 13.1 | 6.6 | 95.8% | 0.4% |
| **4 (gate)** | **12.5** | **6.4** | **96.0%** | **0.4%** |
| 5 | 11.3 | 5.4 | 96.3% | 0.5% |
| 6 | 8.5 | 3.8 | 97.0% | 0.5% |
| 7 | 8.0 | 3.5 | 97.3% | 0.5% |
| **8 (gate)** | **9.0** | **4.0** | **97.0%** | **0.5%** |

At week 6 the leader's rules would already say widen. Because no gate falls in week 6, the plan keeps to the week 8 gate, which is the story in `branches.json`.

## Gate table

| Gate | Values | Computed decision | Widen leads to | Fix leads to | Stop leads to |
| --- | --- | --- | --- | --- | --- |
| Week 4 | 12.5 h, 6.4 days, 96%, 0.4% | **fix** (hours and days are in the fix band, quality is at least 88%) | Week 8: 12.2 h, 11.5 days, 94%, 1.1% corrected, at 7.5× scale. The queue passes two weeks, and both quality and corrections get worse. | Week 8: 9.0 h, 4.0 days, 97%, 0.5%. Every widen criterion is met. | The pilot ends at week 4 values (12.5 h, 6.4 days, 96%, 0.4%), and work goes back to being done by hand. |
| Week 8 | 9.0 h, 4.0 days, 97%, 0.5% | **widen** (≤11 h, ≤5 days, ≥95%) | Scale 7.5×. Values at week 8 are 9.0 h, 4.0 days, 97%, 0.5%. | Scale stays at 1. Same week 8 values. | The pilot ends with the same week 8 values. |

These match the expected choices in `branches.json`: fix at week 4 and widen at week 8. The week 4 values and the week 8 values are exactly the ones written there.

## The leader's gate rules

The rules come from Nadia's volunteered `rollout_and_gates` fact: "Gates at weeks 4 and 8. Widen to every region if a questionnaire takes 11 hours or less, turnaround is 5 days or less, 95% of sampled answers pass, and no wrong commitment reached a customer. Fix and rerun four weeks if it's 11 to 15 hours, 5 to 8 days, or 88 to 95% passing. Stop if a wrong commitment reaches a customer or fewer than 88% pass."

The same structured rules apply at both gates:

| Decision | Rule | Quote (verbatim) |
| --- | --- | --- |
| Stop | quality < 88 | "Stop if a wrong commitment reaches a customer or fewer than 88% pass" |
| Widen | hours ≤ 11 and days ≤ 5 and quality ≥ 95 | "Widen to every region if a questionnaire takes 11 hours or less, turnaround is 5 days or less, 95% of sampled answers pass" |
| Fix | hours > 11 or days > 5 or quality < 95 | "Fix and rerun four weeks if it's 11 to 15 hours, 5 to 8 days, or 88 to 95% passing" |

**Changes to the leader's words: none.** The statement already gives every threshold as a number in one turn. `check.py` asserts that each quote is grounded (`quotes.is_grounded`) and that each threshold appears in its quote.

## What couldn't be matched exactly, and notes

1. **The "wrong commitment reaches a customer" condition is not a structured rule.** The rule format cannot say "no event happened" as a widen condition. The library also has no twist for a wrong commitment reaching a customer. `near-miss` is a risky output caught *before* it reaches a customer, which is not what Nadia's stop rule describes, so I didn't map it. This doesn't change any outcome: no such event happens in this pilot, and a stop-event twist would force a stop anyway.
2. **Corrections (`error-rate`) are not in any gate rule.** Nadia's gate statement gives no threshold for corrections. The 1.2% target appears only as a metric target. The sim keeps corrections at 0.4–0.5%, which is under the target, as `branches.json` says.
3. **There is a gap above the fix band.** Above 15 hours or 8 days, with quality at 88% or higher, Nadia's words give neither fix nor stop. The simulator then defaults to fix. No path in this pilot gets there.
4. **The branch figures are averages, while the sim gives values per week.** `branches.json` describes week 4 as the "overall" average across 18 questionnaires (12.5 h, 6.4 days). The sim gives the value for each week, set to the same numbers at the gate.
5. **Week 7 is better than week 8 (8.0 h, 3.5 days).** The early strong results last two weeks (6 and 7). `branches.json` mentions week 6 only. I could have limited the twist to week 6, but then week 7 would jump to 9.6 h before dropping back to 9.0, so either choice leaves a small wobble.
6. **The week 8 alternatives all show the same numbers.** Week 8 is the last week of the pilot, so the simulator can't show anything after it. What differs is the scale (7.5× for widen) and whether the pilot ends. The consequences in `branches.json`, such as the other regions waiting with about 1,400 hours a month unsaved, or everyone going back to answering by hand, are told in prose and are not simulated.
7. **The widen effects are my estimate.** In the week 4 widen branch, turnaround reaches 11.5 days ("the expert queue passes two weeks"). It is worse than today's 9 days, so deals slip. Quality falls to 94%, below the 95% mark, which reflects analysts rushing.
8. **The fix rule is technically redundant.** The simulator already defaults to fix when no stop or widen rule holds. I kept the rule anyway, because it is what the interviewer would build from Nadia's words.

## Validation

From the scratch copy:

```
python3 scripts/validate_scenario.py /tmp/sim/demo-06-enterprise-software/scenario.json /tmp/sim/demo-06-enterprise-software/answer_key.json
```

The result was `Valid.` with no errors, and the answer key is unchanged.

## Decisions for Alex

1. Approve the sim numbers, especially the widen effects (+6 days, −3 points of quality) and the 7.5× widen scale.
2. Should corrections (`error-rate`) be part of a gate? Adding it would mean changing Nadia's words, for example "corrections stay at or under 1.2%". I left them as they are.
3. Optional: add a library twist for "a wrong commitment reaches a customer" as a stop event, so that Nadia's stop trigger can be simulated and structured. That would also cover the "new regulation" twist idea in `summary.md`, decision 4.
