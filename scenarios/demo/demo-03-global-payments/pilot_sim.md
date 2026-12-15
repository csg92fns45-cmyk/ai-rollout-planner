# Demo 3 (global payments, chargeback responses): pilot simulation

First approved by Alex on Dec 11, 2026. Updated Dec 15, 2026: win rate is no longer a gate metric, because no pilot case is decided in time; on-time filing takes its place; every pilot rule has a number the server can read. Numbers checked against `mcp_server/pilot_sim.py`.

The pilot runs 8 weeks with 40 analysts in the Europe hub, on card-not-present fraud and item-not-received disputes only. That is about 600 responses a week (40 analysts at about 65 a month). Gates are at weeks 4 and 8. On the main path, week 4 is **fix** and week 8 is **widen**.

## Metrics: week 1 and end values

Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-4 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 8 on the main path |
| --- | --- | --- | --- | --- |
| Minutes per response | 42, then 25 | 31.25 (shown as 31.2) | 26 | 26 |
| Responses passing QA (%) | 88, then 95 | 92.5 | 96 | 96 |
| Responses filed before the deadline (%) | 98, then 99.5 | 99.0 | 99.6 | 99.6 |

Where the time goes: today's 42 minutes is about 12 reading the merchant's evidence and the transaction record, 25 writing the response and 5 attaching the evidence and filing. The AI replaces only the writing: 25 minutes of writing becomes 8 of checking and editing the draft. Reading (12) and filing (5) stay, so the target is 12 + 8 + 5 = 25 minutes.

QA scores 10% of drafts each week, about 60 in the pilot. A response filed after the deadline is an automatic loss, which is why on-time filing is a gate metric.

## Why win rate is not a gate

The plan's targets include lifting the win rate from 38% to 45%. But after a response is filed, the cardholder's bank (the issuer) takes 30 to 75 days to decide. Week 4 ends on day 28, so at the first gate no pilot case has been decided. By week 8 (day 56) only the fastest decisions on the earliest cases are in, and those are not a fair sample.

So the gates use what can be measured inside the pilot: time, QA and on-time filing. QA checks the things that win a case (the right reason code, every required document, amounts and dates that match). The win rate is read later: on the roughly 2,400 cases filed in weeks 1 to 4, at week 15 (day 28 + 75 = day 103). Kofi's rule for that read is in his own words: "If the week 15 win rate is under 38%, we pause widening."

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| Out-of-date rules (`stale-data`) | Starts week 3 and lasts through week 8 (6 weeks) | A change one card network announced months ago takes effect: an extra document is now required for item-not-received disputes. Nobody updated the reason-code guidance library, so drafts leave the document out. | QA −3 points in every week it lasts. Not a stop event. |
| Surge (`edge-case-surge`) | Weeks 6 and 7 | A large merchant's delivery partner fails, and item-not-received disputes triple, many close to their deadlines. Cases within three days of their deadline go to the shift lead. | Time +3 minutes, on-time filing −0.8 points. Not a stop event. |

Nothing false or unmasked is filed in this pilot.

## What each decision does

- **Widen:** scale ×2 (one more hub). New analysts add 2 minutes per response and cost 1 point of QA and 0.2 points of on-time filing.
- **Fix:** the disputes policy team updates the library and checks it against each network's announced rule changes every month. The pilot reruns 4 weeks. QA rises 3 points, phased in over the rerun, which cancels the out-of-date rule.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

The same rules apply at both gates. All quotes are word for word from Kofi's answer to the rollout challenge, and every threshold is a number in a quote. `Engine._rules` accepts all three.

| Decision | Conditions the server checks | Quote |
| --- | --- | --- |
| Stop | a filed response makes an unsupported claim or shows a card number (the `incident` event), **or** QA < 85, **or** on time < 98 | "Stop if under 85% pass, under 98% are on time, or a filed response makes an unsupported claim or shows a card number" |
| Widen | minutes < 30 **and** QA ≥ 95 **and** on time ≥ 99 | "At week 4 and week 8: widen to the next hub if responses take under 30 minutes, at least 95% pass QA and at least 99% are filed on time" |
| Fix | minutes ≥ 30 **or** QA < 95 **or** on time < 99 | the widen quote, plus "Anything in between: fix and rerun 4 weeks" |

No band is left open. Minutes: under 30 can widen, 30 or more fixes. QA: 95% or more can widen, 85% to under 95% fixes, under 85% stops. On time: 99% or more can widen, 98% to under 99% fixes, under 98% stops (worse than today). The server checks stop first, then widen, then fix, which is exactly "anything in between".

## Gate table

| Gate | Minutes | QA | On time | Events so far | Computed decision |
| --- | --- | --- | --- | --- | --- |
| Week 4 | 29.0 | 91.0% | 99.3% | out-of-date rules | **fix** (91% is in the 85% to under 95% band) |
| Week 8 (after the fix) | 26.0 | 96.0% | 99.6% | out-of-date rules, surge | **widen** (26 < 30, 96% ≥ 95%, 99.6% ≥ 99%) |

Week by week on the main path:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Minutes | 31.2 | 30.5 | 29.8 | 29.0 | 28.2 | 30.5 | 29.8 | 26.0 |
| QA (%) | 92.5 | 93.0 | 90.5 | 91.0 | 92.2 | 93.5 | 94.8 | 96.0 |
| On time (%) | 99.0 | 99.1 | 99.2 | 99.3 | 99.3 | 98.6 | 98.7 | 99.6 |

In the surge weeks, on-time filing dips to 98.6% and 98.7%. That is in the fix band, above the 98% stop limit, and it recovers before the week 8 gate.

What the other choices lead to:
- **Week 4, widen instead:** by week 8 it is 28 minutes, 92% and 99.4% at twice the size. The week 8 gate would then say fix, because the old rule is still in the library.
- **Week 4, stop instead:** the pilot ends at week 4 with 29 minutes, 91% and 99.3%.
- **Week 8, fix or stop instead:** neither is what the rules give. Fix keeps the pilot at its current size for 4 more weeks; stop ends it.

## Still simplified

- QA starts at 92.5% in week 1, above the 88% from the 120-case test. The two pilot dispute types are read as the ones the drafts handle best.
- With about 600 responses a week, 99.0% on time is 6 late responses in a week and 98.6% is about 8. The simulator draws a trend line, not counts.
- The week 15 win-rate read is outside the 8-week simulator. It is told on the page and in Kofi's rule, but the server does not compute it.
- The week 8 "stop" story (an analyst files "delivered" with no proof) is told on the page. It does not happen in this pilot, so the simulator's stop alternative only shows the pilot ending with the same numbers.
