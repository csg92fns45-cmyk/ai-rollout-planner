# Demo 5 (Quenderly Software): simulated pilot

Approved by Alex on Dec 11, 2026. Numbers checked against `mcp_server/pilot_sim.py`. Since this was written: percentages are capped at 100 (`"max": 100`), a second fix keeps the first repair rather than adding it again, and the last gate now projects each choice 4 weeks past the pilot.

The main path ends "Not ready", so the pilot runs on the path that can be approved: the "revise" answer at the rollout branch. Everything else follows the main path. The pilot runs 6 weeks with 20 of the 70 CSMs, and the gates fall at weeks 3 and 6. The only change to `scenario.json` is the new `pilot.sim` block. The validator says **Valid.**, and the answer key is unchanged.

## Metrics

| Metric | Baseline | Target | Week 1 | End (straight line, before twists and decisions) |
| --- | --- | --- | --- | --- |
| Time per brief (handle-time) | 180 min | 60 min | 80 min | 55 min |
| Quality pass rate (output-quality) | 85% | 90% | 85% | 92.5% |

Week by week on the intended path (fix at week 3, then widen at week 6):

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Minutes per brief | 80 | 75 | 70 | 65 | 55 | 55 |
| % passing | 85 | 82.5 | 84 | 87 | 94 | 93 |

## Twists

- **Out-of-date data (stale-data), from week 2 for 5 weeks: quality -4 points.** Usage for accounts on the new pricing tier arrives a week late, so some briefs flag healthy accounts as losing users. The lag lasts until it is fixed. Here the week 3 "fix" makes up for it: +4.5 points, phased in over the 3-week rerun.
- **Strong results (strong-results), week 5 only: time -5 minutes, quality +4 points.** Briefs reach 55 minutes and 94% pass, and the operating partner asks to switch it on everywhere now. This is not a stop event.

## What each decision does

- **Widen:** the pilot grows 3.5 times (20 to 70 CSMs). New users and more pricing-tier accounts add 5 minutes per brief and cost 2 points of quality.
- **Fix:** the brief shows the date of its usage data and the feed is fixed. Quality rises 4.5 points, phased in over 3 weeks, the rerun the leader described.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

They come from the rollout "revise" statement in `branches.json`, which becomes the leader's challenge answer on the fork:

- **Widen** if time < 90 **and** quality >= 90. Quote: "widen to all 70 of our CSMs if briefs take under 90 minutes and 90% pass".
- **Stop** on a near-miss event. Quote: "Stop if a brief with a wrong figure reaches a renewal call".
- **Fix** is the simulator's default ("otherwise fix and rerun"). That quote has no numbers, so it doesn't need a structured rule.

Both quotes pass `quotes.is_grounded`, and the engine's own `_rules` check accepts them.

## Gate table

| Gate | Values | Computed decision | If widen | If fix | If stop |
| --- | --- | --- | --- | --- | --- |
| Week 3 | 70 min, 84% (stale data under way) | **fix** (matches branches.json) | Week 6: 60 min, 86.5%, 3.5 times the size. Quality stays under the bar at full scale | Week 6: 55 min, 93% | Ends at week 3: 70 min, 84% |
| Week 6 | 55 min, 93% (strong results in week 5) | **widen** (matches branches.json) | 55 min, 93%, grows to all 70 CSMs | 55 min, 93%, stays at 20 CSMs | Ends: 55 min, 93% |

At week 6 the three choices show the same numbers, because a decision only takes effect after its gate and this is the pilot's last week. Only the size and whether the pilot ends differ.

## Changes to the leader's words

**None.** The revise statement already gives both widen thresholds as numbers, "under 90 minutes and 90% pass", in one turn. It also says "otherwise fix and rerun" and states the stop rule. Nothing in `scenario.json`'s leader script was changed. The main path keeps the accepted big-bang launch, and every planted weakness is intact.

## What doesn't match branches.json exactly

1. **The stop event.** The leader's stop rule is "a brief with a wrong figure reaches a renewal call". The closest twist in the library is `near-miss` ("a risky output is caught just before reaching a customer"). The renewal call is internal, so the fit isn't exact. On the intended path no near-miss happens, so the stop rule never fires. **Decision for Alex:** keep the stop rule mapped to `near-miss`, or drop it from the structured rules and leave it as text only.
2. **The week 6 "stop" story can't be simulated.** branches.json says: had it gone portfolio-wide at week 5 and a wrong figure reached a renewal call, the pilot halts. The simulator has no week 5 decision and no near-miss twist on this path, so the week 6 alternatives are identical apart from size. That story stays as prose.
3. **The week 6 "fix" alternative** in branches.json has quality slipping back under 90%. In the simulator, fix at week 6 shows the same 93%, because there are no weeks after it.
4. **Twist settings differ from the library defaults.** Stale data lasts 5 weeks at -4 (default: 2 weeks at -5), so that it lasts until fixed. Strong results lasts 1 week, at -5 minutes and +4 points (default: 3 weeks, +3 quality and +3 throughput), so that week 5 shows exactly 55 min and 94%, and week 6 shows 55 min and 93%. The default effects on metrics this pilot doesn't track (error-rate, throughput) are left out, because the validator only allows sim metrics.
5. Every gate value in branches.json is reproduced exactly: week 3 is 70 min and 84%, week 5 is 55 min and 94%, and week 6 is 55 min and 93%.
