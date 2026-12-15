# Demo 5 (Rowanby Software, renewal-risk briefs): pilot simulation

First approved by Alex on Dec 11, 2026. Updated Dec 15, 2026: every pilot rule has a number the server can read, the stop rule has a structured form and no longer fires on the internal review, the time per brief is split by where it goes, and each gate reads an exact count of briefs. Numbers checked against `mcp_server/pilot_sim.py`.

The main path ends "Not ready", so the pilot runs on the only path that can be approved: the "revise" answer at the rollout branch, with every other challenge on the main path. The pilot is 6 weeks, with the 20 mid-market CSMs of 70, renewal-risk briefs only, run by the VP of Customer Success. That is about 13 briefs a week (600 a quarter × 20 ÷ 70, over 13 weeks). Gates are at weeks 3 and 6. Week 3 is **fix** and week 6 is **widen**.

## Metrics: week 1 and end values

Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-3 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 6 on the intended path |
| --- | --- | --- | --- | --- |
| Minutes per brief | 180, then 60 | 80 | 55 | 55 |
| Briefs passing the quality check (%) | 85, then 90 | 87 | 92 | 92 (after the fix) |

Where the time goes: today's 3 hours is about 2 pulling usage, tickets, survey scores and billing notes, and 1 on the risk rating and the save plan (the steps to keep the customer). With AI the 1-hour target is about 15 minutes checking the figures against their sources and 45 on the rating and save plan. The AI removes the pulling; the judgment stays with the CSM. In week 1 the checking takes longer while CSMs learn the tool, which is why briefs start at 80 minutes.

How quality is scored: customer success operations scores up to 20 briefs a week, and every brief if there are fewer. The pilot writes about 13 a week, so all of them are scored, and each gate reads the 39 briefs of its 3 weeks.

| Gate | Briefs passing | Pass rate | What the rules need |
| --- | --- | --- | --- |
| Week 3 | 33 of 39 | 85% | 3 short of the widen mark |
| Week 6 | 36 of 39 | 92% | meets the widen mark |

At least 90% means 36 or more of 39 (35 is 89.7%). Under 75% means 29 or fewer (30 is 76.9%). The 85% baseline is the test on 60 past renewals, 51 of 60. Week 1 starts a little higher, at 87%, because CSMs edit the drafts before they are scored.

The weekly numbers further down are the simulator's trend line. A real week of 13 briefs moves in steps of about 8 points: 11 of 13 is 85% and 12 of 13 is 92%. The trend sits at about 11 of 13 a week before the fix and 12 of 13 after it, which adds up to the gate counts.

The pilot measures brief time and quality only. Retention can't show inside 6 weeks, because a brief is written 90 days before its renewal.

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| Out-of-date data (`stale-data`) | From week 2 until fixed | Usage for accounts moved to the new pricing tier arrives a week late, so several briefs flag healthy accounts as losing users. Scored against the current usage data, those figures no longer match. Team managers catch the misread accounts in the renewal call, before any CSM speaks to a customer. | Pass rate −4 points. Not a stop event. |
| Strong results (`strong-results`) | Week 5 only | Briefs are down to 55 minutes and 12 of the week's 13 pass. The operating partner asks the company to switch it on for all 70 of its CSMs a week before the gate. The request is declined until the gate. | Time −5 minutes, pass rate +1 point that week. Not a stop event. |

## What each decision does

- **Widen:** scale ×3.5 (20 to 70 CSMs). New users and more accounts on the new pricing tier add 5 minutes per brief and cost 2 points of quality at first.
- **Fix:** the brief shows the date of its usage data, the data platform team fixes the feed, and the pilot reruns 3 weeks. Pass rate +4 points from week 4, which cancels the lag. The rerun covers weeks 4 to 6.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

The same rules apply at both gates. All quotes are word for word from the rollout "revise" statement in `branches.json`, which becomes Odile's challenge answer on that branch. Every threshold is a number in a quote, and `Engine._rules` accepts all three.

| Decision | Conditions the server checks | Quote |
| --- | --- | --- |
| Stop | a wrong figure from a brief reaches a customer (the `incident` event), **or** pass rate < 75 | "Stop if under 75% pass or a wrong figure from a brief reaches a customer" |
| Widen | minutes < 90 **and** pass rate ≥ 90 | "At week 3 and week 6: widen to all 70 of our CSMs if briefs take under 90 minutes and at least 90% pass" |
| Fix | minutes ≥ 90 **or** pass rate < 90 | the widen quote, plus "Anything in between: fix and rerun 3 weeks" |

No band is left open. Minutes: under 90 can widen, 90 or more fixes. Pass rate: 90% or more can widen, 75% to under 90% fixes, under 75% stops (10 points worse than the 85% test on past renewals). On a gate's 39 briefs that is 36 or more to widen, 30 to 35 to fix, and 29 or fewer to stop. The server checks stop first, then widen, then fix, which is exactly "anything in between".

Why the stop event changed: the old rule was "a brief with a wrong figure reaches a renewal call". The renewal call is the weekly internal meeting where team managers review briefs, so the old rule would have stopped the pilot every time the review did its job. Briefs never go to customers. The harm is a CSM repeating a wrong figure to a customer or acting on it with them, and that is what the rule now names. It maps to the library's `incident` event, not `near-miss`.

## Gate table

| Gate | Minutes | Pass rate | Events so far | Computed decision |
| --- | --- | --- | --- | --- |
| Week 3 | 70 | 85% (33 of 39) | out-of-date data | **fix** (85% is in the 75% to under 90% band) |
| Week 6 (after the fix) | 55 | 92% (36 of 39) | out-of-date data, strong results | **widen** (55 < 90 and 92% ≥ 90%) |

Week by week on the intended path (the simulator's trend line):

| Week | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Minutes per brief | 80 | 75 | 70 | 65 | 55 | 55 |
| Pass rate (%) | 87 | 84 | 85 | 90 | 92 | 92 |

What the other choices lead to:
- **Week 3, widen instead:** by week 6 it is 60 minutes and 86% at 3.5 times the size. That misses the 90% mark, and the week 6 gate would say fix.
- **Week 3, stop instead:** the pilot ends at week 3 with 70 minutes and 85%.
- **Week 6, fix or stop instead:** neither is what the rules give. Fix keeps the pilot at 20 CSMs for 3 more weeks; stop ends it.

## Still simplified

- 39 briefs per gate is a small sample: one brief is about 2.6 points. Week 3 is 3 briefs short of the 90% mark (33 passing, 36 needed). Week 6 passes with the minimum of 36. A result one brief either side of a mark is the owner's call to rerun.
- The simulator reads the gate week's value on its trend line (85 at week 3, 92 at week 6). Those are set to equal the pass rates of the gate counts, 33 of 39 and 36 of 39, rounded to whole points.
- The week 6 "stop" story (a CSM quotes a wrong usage figure from a brief to a customer) is told on the page. It does not happen in this pilot, so the simulator's stop alternative only shows the pilot ending with the same numbers.
- The week 5 request has no decision attached: the server decides at gates only, so declining it is prose.
- Twist settings differ from the library defaults so the story holds. Out-of-date data lasts until fixed (5 weeks at −4; default 2 weeks at −5). Strong results lasts 1 week (−5 minutes, +1 point; default 3 weeks). Default effects on metrics this pilot doesn't track are left out.
- The widen covers this company's 70 CSMs only. Other portfolio companies are outside this plan: each needs its own plan, its own data permission and its own pilot.
