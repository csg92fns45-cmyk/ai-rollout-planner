# Demo 2 (Tamsorrel Data): simulated pilot

Approved by Alex on Dec 11, 2026. Numbers checked against `mcp_server/pilot_sim.py`. Since this was written: percentages are capped at 100 (`"max": 100`), a second fix keeps the first repair rather than adding it again, and the last gate now projects each choice 4 weeks past the pilot.

For Alex to review. Nothing in the repository was changed. The edited copy of the scenario is `/tmp/sim/demo-02-ai-data-platform/scenario.json`. The only change is a new `pilot.sim` block.

The pilot runs 8 weeks with gates at weeks 4 and 8. On the main path, week 4 says **fix** and week 8 says **widen**, the same as `branches.json`. Every gate value matches `branches.json` exactly.

## Metrics: week 1 and end values

The simulator draws a straight line from week 1 to the end value. Twists and decisions then push it up or down.

| Metric | Baseline → target | Week 1 | End of trend line | Week 8 on the main path |
| --- | --- | --- | --- | --- |
| Hours per battlecard draft (`handle-time`) | 6 → 2.5 | 3.6 | 2.7 | 2.7 |
| % passing the checklist (`output-quality`) | 80 → 90 | 87 | 94 | 92 |
| % heavily edited (`edit-rate`) | 45 → 25 | 29 | 22 | 23 |

Why these numbers:
- Week 1 already beats the old baselines, because the prompts and checklist were tried on 20 past cards first.
- The quality trend line ends at 94 because the out-of-date intel keeps costing 6 points until it is fixed. That nets out to 92 at week 8.

## Twists

| Twist | When | What happens | Numeric effect |
| --- | --- | --- | --- |
| Out-of-date data (`stale-data`) | Starts week 3 and lasts 6 weeks (weeks 3 to 8) | A competitor renames its tiers. The intel entry lags, so three drafts compare against tiers that no longer exist. The dated-source rule flags them. | Time +0.2 hours, pass rate −6 points, heavily edited +5 points. Not a stop event. |
| Near miss (`near-miss`) | Week 6, for 1 week | A launch draft claims the connector is "twice as fast as" a named competitor, from an unpublished internal test. Counsel catches it before it goes out. | Heavily edited +2 points that week. **Not a stop event** (see note 1). |

The stale data lasts through week 8 on purpose. Out-of-date intel stays out of date until someone fixes how it is kept current. Only the **fix** decision repairs it: entries updated within two days, and nothing older than 90 days used. So widening at week 4 would carry the problem into the wider rollout.

## What widen, fix and stop do

- **Widen:** the pilot grows 3.3 times, from 12 cards to all 40, plus every launch. New competitors and launch types cost a little at first: time +0.2 hours, pass rate −2, heavily edited +2.
- **Fix:** the rerun lasts 4 weeks, which is the leader's "rerun four weeks". It phases in over those 4 weeks: time −0.2 hours, pass rate +4, heavily edited −4. Together these cancel most of the stale-data damage.
- **Stop:** the pilot ends at that gate.

## Gate table (main path)

| Gate | Hours | Pass rate | Heavily edited | Events so far | Computed decision | What the other two choices lead to |
| --- | --- | --- | --- | --- | --- | --- |
| Week 4 | 3.4 | 84% | 31% | stale-data | **fix** (pass rate is in the 80 to 90% band; 3.4 hours misses the under-3 widen mark) | **Widen:** by week 8 it reaches 3.1 hours, 86% and 29% at 3.3 times the scale, so it would miss every widen mark. This is the "widening now would skip the gate" lesson. **Stop:** the pilot ends at week 4 with 3.4 hours, 84% and 31%. |
| Week 8 | 2.7 | 92% | 23% | stale-data, near-miss (caught) | **widen** (under 3 hours, at least 90%, under 25%) | **Fix:** the same week 8 numbers, but the pilot stays at 1 times the scale. **Stop:** the pilot ends at week 8 with the same numbers. That is the "had the claim gone out" story (see note 1). Week 8 is the last week, so no alternative changes the metrics. |

Weekly values on the main path:
- Hours: 3.6, 3.5, 3.5, **3.4**, 3.2, 3.1, 2.9, **2.7**
- Pass rate %: 87, 88, 83, **84**, 86, 88, 90, **92**
- Heavily edited %: 29, 28, 32, **31**, 29, 29, 25, **23**

## Gate rules and the leader's words

The rules come from Teodor's rollout challenge response on the approved path. That is challenge response 2 in `scenario.json`, the same as the "revise" text in `branches.json`. Both gates use the same rules:

| Decision | Rule | Quote (verbatim) |
| --- | --- | --- |
| Widen | hours < 3 and pass rate ≥ 90 and heavily edited < 25 | "widen to all 40 cards and every launch if drafts take under 3 hours, at least 90% pass the checklist and under 25% are heavily edited" |
| Fix | 80 ≤ pass rate < 90 | "fix and rerun four weeks if the pass rate is 80 to 90%" |
| Fix | 25 ≤ heavily edited ≤ 45 | "edits are 25 to 45%" |

The 90 boundary belongs to widen ("at least 90%") and the 25 boundary to widen ("under 25%"). That is why the fix bands are 80 to under 90 and 25 to 45. `check.py` confirms every quote is grounded in that one turn and states every threshold. The engine's own rule checker (`Engine._rules`) also accepts all three rules.

**Changes to the leader's words: none.** His statement already gives every number the gates need.

## Machine check

- `python3 check.py`: all asserts pass. The computed decisions are week 4 **fix** and week 8 **widen**, matching the intended path.
- `python3 scripts/validate_scenario.py`, run on the edited scenario and the unchanged answer key in the scratch repo copy: **Valid.** The answer key did not need to change.

## Things that couldn't be matched exactly, and decisions for Alex

1. **The stop rule has no structured form.** Teodor's stop rule is "a draft with a false claim about a competitor reaches a customer or goes public". It has no number, and none of the library's twists means "reached a customer". The `near-miss` twist means "caught just before reaching a customer". If the near miss counted as the stop event (`stop_event: true`, or a `{"event": "near-miss"}` stop rule), week 8 would be forced to stop, and that contradicts the approved story. So the near miss is `stop_event: false`, and the stop rule stays as gate text (`stop_if`) only. The "had it gone out" outcome in `branches.json` appears only as the stop alternative at week 8. That alternative shows the pilot ending, but it has no separate "claim went out" event. **Decision:** accept this, or add a library twist for "a false claim reaches a customer or goes public". That twist would be a stop event used only in that alternative.
2. **Unit label for time per draft.** In `pilot_metrics.json`, `handle-time` is in **minutes**. This scenario measures it in **hours** (its pilot unit says "hours per battlecard draft"). The engine's `summary_line` and `_units()` read the library unit, so the gate summary would print "handle-time 3.4 minutes". Converting to minutes (204 and 162) would break the quote rule, because Teodor says "3 hours". **Decision:** let a scenario's own pilot unit override the library unit, or relabel the metric. This is a code change, so it was not made here.
3. **The stale-data effect differs from the library default.** The library default is pass rate −5 for 2 weeks, plus error-rate +1. Here it is pass rate −6, time +0.2 and heavily edited +5 for 6 weeks. The pilot does not track error-rate. The longer run lets the fix-or-widen choice at week 4 matter.
4. **Rules outside both bands.** If the pass rate fell below 80% or heavy edits rose above 45%, Teodor's rules say nothing. The simulator then defaults to fix. This never happens on the main path or in any alternative.
5. **Week 8 alternatives look alike.** Week 8 is the last week, so widen, fix and stop all show the same numbers and differ only in scale and in whether the pilot ends. The "fix" story in `branches.json` ("still short of the mark after the rerun") would need different numbers, so it is not shown by the simulator.
