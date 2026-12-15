# Demo 4 (strategy consulting, research briefs): pilot simulation

First approved by Alex on Dec 11, 2026. Updated Dec 15, 2026: every pilot rule has a number the server can read, the stop rule has a structured form, and the hours and the wait are split by where the time goes. Numbers checked against `mcp_server/pilot_sim.py`.

The main path ends "Not ready", so the pilot runs on the only path that can be approved: branch 1 "revise" (narrowed sources) with the main-path fixes for human roles and rollout. The pilot is 8 weeks, with 40 research specialists serving the consumer goods and energy practices in four offices. That is about 39 briefs a week (40 × 2,200 ÷ 520 a month). Gates are at weeks 4 and 8. Week 4 is **fix** and week 8 is **widen**.

## Metrics: week 1 and end values

Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-4 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 8 on the main path |
| --- | --- | --- | --- | --- |
| Hours per brief | 7, then 3 | 4.2 | 3.2 | 3.2 |
| Briefs passing the five checks (%) | 84, then 90 | 88 | 88 | 92 (after the fix) |
| Working days to first brief | 4, then 2 | 2.9 | 2.0 | 2.0 |

Where the hours go: today's 7 hours is about 2.5 searching the library and public sources, 2.5 reading and 2 writing. With AI the 3-hour target is about 0.5 scoping the request, 2 checking every source link and 0.5 editing. Review is inside the 3 hours, not on top of them.

Where the wait goes: of today's 4 working days, about 3 are the request waiting for a free specialist and 1 is the work. The 2-day target is 1 day waiting and 1 day working. The wait shortens because each brief ties a specialist up for 3 hours, not 7.

Knowledge managers score 25 pilot briefs a week, 100 in each four-week block. Read over a block, 86% is 86 of 100. A single week of 25 moves in 4-point steps, which the simulator's trend line smooths out.

The pass rate is flat at 88% without help. That is deliberate: without the week 4 fix the pilot never reaches the 90% mark, so the fix is what earns the widen.

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| Out-of-date sources (`stale-data`) | Weeks 3 and 4 | Energy briefs lean on market reports more than three years old, and without the case archive there is less to balance them. | Pass rate −2 points. Not a stop event. |
| Near miss (`near-miss`) | Week 6, for 1 week | A past client's case summary had been misfiled in the firm's own research folder, and a draft quotes from it. The specialist spots the client's figures before the brief goes to the case team. | Pass rate −1 point that week. **Not a stop event:** Devraj's stop rule is about a brief that reaches a case team, and this one did not. |

## What each decision does

- **Widen:** scale ×3 (every practice in the four offices). New practices and specialists cost a little at first: hours +0.3, pass rate −2 points, days +0.2.
- **Fix:** drafts leave out reports over three years old unless the specialist adds them, and the pilot reruns 4 weeks. Pass rate +4 points, phased in over the rerun.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

The same rules apply at both gates. All quotes are word for word from Devraj's answer to the rollout challenge, and every threshold is a number in a quote. `Engine._rules` accepts all three.

| Decision | Conditions the server checks | Quote |
| --- | --- | --- |
| Stop | a brief with another client's information reaches a case team (the `incident` event), **or** pass rate < 80 | "Stop if under 80% pass or any brief that reaches a case team contains another client's information" |
| Widen | hours < 3.5 **and** pass rate ≥ 90 **and** days < 3 | "At week 4 and week 8: widen to every practice in the four offices if briefs take under 3.5 hours, at least 90% pass the five checks and first briefs arrive in under 3 working days" |
| Fix | hours ≥ 3.5 **or** pass rate < 90 **or** days ≥ 3 | the widen quote, plus "Anything in between: fix and rerun 4 weeks" |

No band is left open. Hours: under 3.5 can widen, 3.5 or more fixes. Pass rate: 90% or more can widen, 80% to under 90% fixes, under 80% stops (worse than the 84% dry run). Days: under 3 can widen, 3 or more fixes. The server checks stop first, then widen, then fix, which is exactly "anything in between".

## Gate table

| Gate | Hours | Pass rate | Days | Events so far | Computed decision |
| --- | --- | --- | --- | --- | --- |
| Week 4 | 3.8 | 86% | 2.5 | out-of-date sources | **fix** (3.8 is 3.5 or more, and 86% is in the 80% to under 90% band) |
| Week 8 (after the fix) | 3.2 | 92% | 2.0 | out-of-date sources, near miss (caught) | **widen** (3.2 < 3.5, 92% ≥ 90%, 2.0 < 3) |

Week by week on the main path:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hours | 4.2 | 4.1 | 3.9 | 3.8 | 3.6 | 3.5 | 3.3 | 3.2 |
| Pass rate (%) | 88 | 88 | 86 | 86 | 89 | 89 | 91 | 92 |
| Days | 2.9 | 2.8 | 2.6 | 2.5 | 2.4 | 2.3 | 2.1 | 2.0 |

What the other choices lead to:
- **Week 4, widen instead:** by week 8 it is 3.5 hours, 86% and 2.2 days at 3 times the scale. That misses two widen marks, and the week 8 gate would say fix.
- **Week 4, stop instead:** the pilot ends at week 4 with 3.8 hours, 86% and 2.5 days.
- **Week 8, fix or stop instead:** neither is what the rules give. Fix keeps the pilot at its current size for 4 more weeks; stop ends it.

## Still simplified

- Hours are measured on the narrowed source set. Savings per brief may be smaller than the 7-to-3 claim, which was made for the full library.
- The week 8 "stop" story (the misfiled summary reaching the case team) is told on the page. It does not happen in this pilot, so the simulator's stop alternative only shows the pilot ending with the same numbers.
- The server applies a stop at a gate, not on the day. Nothing in this pilot needs a stop between gates.
