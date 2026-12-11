# Demo 4 (strategy consulting): simulated pilot

Approved by Alex on Dec 11, 2026. Numbers checked against `mcp_server/pilot_sim.py`. Since this was written: percentages are capped at 100 (`"max": 100`), a second fix keeps the first repair rather than adding it again, and the last gate now projects each choice 4 weeks past the pilot.

The main path ends "Not ready", so the pilot runs on the approvable path: branch 1 "revise" (narrowed sources) with the main-path fixes for human roles and rollout. The pilot is 8 weeks, with 40 specialists in the consumer goods and energy practices, and gates at weeks 4 and 8.

Files: `scenario.json` (copy with `pilot.sim` added), `check.py`, `repo/` (scratch copy for validation). No repository file was changed.

## Metrics

| Metric | Baseline → target | Week 1 | End of the straight line (week 8, before decisions) | Week 8 on the intended path |
| --- | --- | --- | --- | --- |
| Hours per brief (`handle-time`) | 7 → 3 | 4.2 | 3.2 | 3.2 |
| Briefs passing the five checks (`output-quality`) | 84% → 90% | 88% | 88% | 92% (after the fix) |
| Working days to first brief (`cycle-time`) | 4 → 2 | 2.9 | 2.0 | 2.0 |

The pass rate is flat at 88% without help. That is deliberate: without the week 4 fix the pilot never reaches the 90% bar, so the fix is what earns the widen.

## Twists

- **Stale data, weeks 3 to 4.** Energy briefs lean on market reports more than three years old, and without the case archive there is less to balance them. Pass rate −2 points (88% → 86%). The library default is −5 points and +1 on error rate; error rate isn't a metric in this pilot, and −5 would push week 4 to 83%, too far from the 86% in `branches.json`.
- **Near miss, week 6 only.** A misfiled past-client case summary is quoted in a draft. The specialist catches it before the brief goes out. Pass rate −1 point that week (the draft fails the "not cleared to see" check). **`stop_event` is false**, because nothing reached a case team. The library default is `true`; I changed it because the leader's stop rule is about a brief that *reaches* a case team.

## Decisions

- **Widen** (to every practice in the four offices): scale ×3; hours +0.3, pass rate −2 points, days +0.2 (new practices and specialists, and fewer sources for some practices without the case archive).
- **Fix** (drafts leave out reports over three years old unless the specialist adds them; rerun four weeks): pass rate +4 points, phased in over 4 weeks.
- **Stop:** the pilot ends at the gate.

## Gates

| Gate | Values | Computed decision | Other choices lead to |
| --- | --- | --- | --- |
| Week 4 | 3.8 hours, 86%, 2.5 days; stale data happened | **Fix** (86% is in the 80 to 90% band; 3.8 hours is not under 3.5) | **Widen:** by week 8, 3.5 hours, 86%, 2.2 days, at 3× scale. That misses both widen thresholds, and the week 8 gate would say fix. **Stop:** ends at week 4 with 3.8 hours, 86%, 2.5 days. |
| Week 8 | 3.2 hours, 92%, 2.0 days; stale data and near miss happened (no stop event) | **Widen** (under 3.5 hours and at least 90%) | **Fix:** same numbers, stays at 1× scale. **Stop:** pilot ends at 3.2 hours, 92%, 2.0 days. At the last gate the three choices have the same week 8 numbers; only the scale and whether the pilot continues differ. |

Week by week on the intended path (fix at 4, widen at 8):
- Hours: 4.2, 4.1, 3.9, 3.8, 3.6, 3.5, 3.3, 3.2
- Pass rate: 88, 88, 86, 86, 89, 89, 91, 92
- Days: 2.9, 2.8, 2.6, 2.5, 2.4, 2.3, 2.1, 2.0

The "stop version" the visitor sees at week 8: if the near miss had reached the case team (`stop_event: true`), the simulator forces **stop** at week 8, whatever the numbers. I checked this separately; it is not in the scenario.

## Gate rules and the leader's words

The rules come from the rollout challenge response in `scenario.json` (the main-path fix). Its text is the same as branch 2's "revise" text in `branches.json`. Branch 1's revise text, which becomes the data challenge response on the fork, states no gate rules. I didn't change it.

> "Agreed. Gates at weeks 4 and 8: widen to every practice in the four offices if briefs take under 3.5 hours and at least 90% pass the five checks; fix and rerun four weeks if the pass rate is 80 to 90%; stop at once if any brief that reaches a case team contains another client's information."

- Widen: hours < 3.5 and pass rate ≥ 90. Quote: "widen to every practice in the four offices if briefs take under 3.5 hours and at least 90% pass the five checks".
- Fix: pass rate ≥ 80 and ≤ 90. Quote: "fix and rerun four weeks if the pass rate is 80 to 90%".
- Both gates use the same rules.

**I changed no wording.** The statement already gives every threshold (3.5, 90, 80) as a number in one turn.

## What doesn't match exactly, and what Alex needs to decide

1. **No structured stop rule.** "Stop if any brief that reaches a case team contains another client's information" has no number. No library twist means "reached a case team": `near-miss` means caught *before* it reached anyone. Mapping the rule to `{"event": "near-miss"}` would force a stop at week 8 and contradict the story. So the stop rule stays in prose (`stop_if`), and the gates carry widen and fix rules only. **Decision for Alex:** keep it this way, or add a library twist for a leak that reaches a client or case team (a library change that needs approval).
2. **`near-miss` `stop_event` is set to false,** against the library default of true, for the reason above.
3. **Pass rates below 80% have no rule.** The leader gives no rule for that case, so the simulator's default is fix. The intended path never goes below 86%.
4. **Units in the summary line.** `pilot_metrics.json` gives `handle-time` in minutes, so `pilot_sim.summary_line` prints "3.8 minutes" for what are hours here. The scenario's own unit says "hours per brief". This is cosmetic, but a visitor would see it if the page uses the library unit.
5. **Week 8 fix branch.** `branches.json` says the fix alternative at week 8 applies if the pass rate is still under 90% or the walls don't cover misfiled documents. On the intended numbers the rules give widen, so the fix branch shows only as a choice, not as what the rules give.
6. All gate values in `branches.json` (3.8 / 86 / 2.5 and 3.2 / 92 / 2) are matched exactly.

## Validation

`python3 scripts/validate_scenario.py <copy>/scenario.json scenarios/demo/demo-04-strategy-consulting/answer_key.json`, run from the scratch repo, printed **Valid.** The answer key is unchanged. `check.py` passes: the quotes are grounded, the thresholds are stated, and the computed decisions are [fix, widen], as intended.
