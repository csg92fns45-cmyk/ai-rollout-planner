# Demo 2 (AI data platform, battlecards and launch messaging): pilot simulation

First approved by Alex on Dec 11, 2026. Updated Dec 15, 2026: the near miss is now a stop event in week 8, the week of the last gate, so the stop lands in the week it happens; the leader's stop rule names it, and every pilot rule has a number the server can read. Numbers checked against `mcp_server/pilot_sim.py`.

The pilot runs 8 weeks with 8 product marketing managers (PMMs): their 12 battlecards, refreshed monthly (the pace the plan aims for; today each card is refreshed once a quarter), and 2 launches. Gates are at weeks 4 and 8. On the main path, week 4 is **fix** and week 8 is **stop**. The plan itself is Ready to approve; the pilot is halted by the plan's own stop rule.

## Metrics: week 1 and end values

Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-4 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 8 on the main path |
| --- | --- | --- | --- | --- |
| Hours per battlecard draft | 6, then 2.5 | 3.6 | 2.7 | 2.7 |
| Drafts passing the checklist (%) | 80, then 90 | 87 | 94 | 92 |
| Drafts heavily edited (%) | 45, then 25 | 29 | 22 | 23 |

Where the time goes: today's 6 hours per battlecard is about 2 hours pulling intel and 4 hours writing. The 2.5-hour target is 0.5 hours setting up the draft and 2 hours checking and editing it. Week 1 starts at 3.6 hours, not 6, because the AI draft is used from day one; the extra time over the target is slower checking while PMMs learn the tool.

"Heavily edited" means the PMM rewrote more than 30% of the draft's text. The baselines of 80% passing and 45% heavily edited (9 of 20) come from the dry run on 20 past cards.

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| Out-of-date data (`stale-data`) | Starts week 3 and lasts through week 8 (6 weeks) | A competitor renames its product tiers. The intel entry lags, so three drafts compare against tiers that no longer exist. The dated-source rule flags them before any PMM approves them. | Time +0.2 hours, pass rate −6 points, heavily edited +5 points, in every week it lasts. Not a stop event. |
| Near miss (`near-miss`) | Week 8, the week of the last gate | The draft pack for the second launch says the new connector is "twice as fast as" a named competitor. The figure comes from an internal test that was never cleared for publication. The PMM approves the draft and Teodor signs it off. Product counsel catches the line before anything goes out, and the pack is held that day. | None on the battlecard numbers: the draft was a launch pack. **A stop event.** |

Why the near miss stops the pilot: Teodor's stop rule covers "a draft with an unsupported competitor claim is approved, even if counsel catches it". Two people approved the claim before the last check caught it. That is the failure the rule is written for, so it applies even though nothing reached a customer.

Why counsel objects to the claim: a speed comparison with a named competitor has to be backed by a test the company can show. An internal test that was never cleared for publication is not that. Many data platform licences also forbid publishing test results for the vendor's product without its consent.

The out-of-date data lasts 6 weeks, not the library's default of 2. Intel stays out of date until someone changes how it is kept current; only the week-4 fix does that.

## What each decision does

- **Widen:** scale ×3.3 (12 cards to all 40, plus every launch). New competitors and launch types cost a little at first: time +0.2 hours, pass rate −2 points, heavily edited +2 points.
- **Fix:** the intel team updates an entry within two days of a competitor release, the tool won't use entries older than 90 days, and the pilot reruns 4 weeks. The effect builds over those 4 weeks: time −0.2 hours, pass rate +4 points, heavily edited −4 points.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

The same rules apply at both gates. All three quotes are word for word from Teodor's answer to the rollout challenge, and every threshold is a number in its quote. `Engine._rules` accepts all three.

| Decision | Conditions the server checks | Quote |
| --- | --- | --- |
| Stop | the near miss (the `near-miss` event), **or** a wrong claim reaches a customer (the `incident` event), **or** pass rate < 80, **or** heavily edited > 45 | "Stop if under 80% pass, over 45% are heavily edited, or a draft with an unsupported competitor claim is approved, even if counsel catches it" |
| Widen | hours < 3 **and** pass rate ≥ 90 **and** heavily edited < 25 | "At week 4 and week 8: widen to all 40 cards and every launch if drafts take under 3 hours, at least 90% pass and under 25% are heavily edited" |
| Fix | hours ≥ 3 **or** pass rate < 90 **or** heavily edited ≥ 25 | "Fix and rerun 4 weeks if drafts take 3 hours or more, 80% to under 90% pass, or 25% to 45% are heavily edited" |

No band is left open. Hours: under 3 can widen, 3 or more fixes. Pass rate: 90% or more can widen, 80% to under 90% fixes, under 80% stops. Heavily edited: under 25% can widen, 25% to 45% fixes, over 45% stops. The stop limits are the dry-run baselines: a pilot doing worse than the dry run stops. The server checks stop first, then widen, then fix.

## Gate table

| Gate | Hours | Pass rate | Heavily edited | Events so far | Computed decision |
| --- | --- | --- | --- | --- | --- |
| Week 4 | 3.4 | 84% | 31% | out-of-date data | **fix** (3.4 is 3 or more, 84% is in the 80% to under 90% band, 31% is in the 25% to 45% band) |
| Week 8 (after the fix) | 2.7 | 92% | 23% | out-of-date data, near miss (this week) | **stop** (the near miss is a stop event; by the numbers alone this gate would widen) |

Week by week on the main path:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hours | 3.6 | 3.5 | 3.5 | 3.4 | 3.2 | 3.1 | 2.9 | 2.7 |
| Pass rate (%) | 87 | 88 | 83 | 84 | 86 | 88 | 90 | 92 |
| Heavily edited (%) | 29 | 28 | 32 | 31 | 29 | 27 | 25 | 23 |

What the other choices lead to:
- **Week 4, widen instead:** by week 8 it is 3.1 hours, 86% and 29% at 3.3 times the scale, which misses every widen mark. The near miss still happens in week 8, so the week 8 gate is still stop, now with a wider team exposed.
- **Week 4, stop instead:** the pilot ends at week 4 with 3.4 hours, 84% and 31%.
- **Week 8, widen or fix instead:** neither is what the rules give. The visitor can see what they would have led to (2.7 hours, 96% and 20% at full scale after 4 more weeks, or 2.5 hours, 98% and 18% after a rerun), which is the point: the numbers were good and the pilot still stops.

## After the stop

The launch pack was held the day counsel flagged the line. Before any restart, counsel reviews the controls. Speed or cost comparisons with a named competitor need a test counsel has cleared for publication, and that check moves ahead of the PMM's approval so counsel is no longer the only catch.

## Still simplified

- The server applies a stop at a gate, not on the day. The near miss is placed in week 8 so the gate that stops the pilot falls in the same week. A stop-worthy event in an earlier week would wait for the next gate; the server cannot yet stop between gates.
- About 13 card drafts are written in each four-week block. The gate percentages are real fractions of 13 (84% is 11 of 13; 92% is 12 of 13; 31% is 4 of 13; 23% is 3 of 13), but the weekly values between gates are a trend line, not counts from about 3 drafts a week.
- The pilot's time metric covers battlecards only. Launch packs (16 hours today: about 5 pulling inputs and 11 writing; 7 hours with AI: 2 setting up and 5 reviewing) are in the value case but only 2 fall inside the pilot.
- The widen scale of ×3.3 is 40 cards over 12; it ignores the extra launches.
