# Demo 6 (Sablewood Software, security questionnaires): pilot simulation

First approved by Alex on Dec 11, 2026. Updated Dec 15, 2026: every pilot rule has a number the server can read with no gap or overlap between the bands, the stop rule has a structured form, corrections are part of the widen rule, each gate reads an exact count, and the hours and the wait are split by where the time goes. Numbers checked against `mcp_server/pilot_sim.py`.

This is a strong card: the plan is Ready to approve as first drafted, so the pilot runs on the main path. It is 8 weeks in one sales region, with about 80 of the 600 sales engineers and 4 of the 14 analysts, on English questionnaires only. That is about 4 questionnaires a week (130 a month × 80 ÷ 600), each with about 220 questions. Gates are at weeks 4 and 8. Week 4 is **fix** and week 8 is **widen**.

## Metrics: week 1 and end values

Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-4 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 8 on the main path |
| --- | --- | --- | --- | --- |
| Hours per questionnaire | 22, then 9 | 13 | 9 | 9.0 |
| Business days to return it | 9, then 4 | 5.6 | 4 | 4.0 |
| Sampled answers passing (%) | 93, then 95 | 95.3 | 97 | 97 |
| Answers corrected later (%) | 1.2, then 1.2 or lower | 0.4 | 0.5 | 0.5 |

Where the hours go: today's 22 hours is about 15 for the sales engineer, finding and writing answers, and 7 for the security assurance analyst. With AI the 9-hour target is about 5 for the engineer and 4 for the analyst, reviewing drafts and answering the questions the library can't. Review of the drafts is inside the 9 hours, not on top of them.

Where the wait goes: of today's 9 business days, about 3 are the work itself, 4 are waiting for an analyst and 2 are legal review and the deal desk. The 4-day target is about 1.5 days of work, 1.5 waiting for an analyst and 1 for legal and the deal desk. The wait shortens because analysts review drafts and no longer write every security answer.

What the checking costs: each week 10% of approved answers are re-checked, and 60 drafted answers are scored. At full scale that is 2,860 re-checked answers a month (130 × 220 × 10%) at about 5 minutes each, 238 hours, plus 260 scored answers a month at about 5 minutes, 22 hours: about 260 analyst hours a month. The 1,690 hours freed (130 × 13) less 260 is the 1,430 net.

How quality is read at a gate: security assurance scores 60 drafted answers a week, so each gate reads the 240 answers sampled in its 4 weeks. Corrections are counted on every answer returned in those weeks.

| Gate | Sampled answers passing | Pass rate | Answers corrected | Correction rate |
| --- | --- | --- | --- | --- |
| Week 4 | 230 of 240 | 96% | 16 of 3,960 (18 questionnaires) | 0.4% |
| Week 8 | 233 of 240 | 97% | 19 of 3,740 (17 questionnaires) | 0.5% |

At least 95% means 228 or more of 240. Under 88% means 211 or fewer. Corrections of 1.2% or less means 47 or fewer of 3,960. The 93% baseline is the test on 400 past questions, 372 of 400.

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| New kind of case (`edge-case-surge`) | From week 3 until fixed | Five questionnaires ask about a new (made-up) rule on how software suppliers report security incidents to customers. The library has no approved answers on it. The tool marks about 60 questions in each "no approved answer" and sends them to analysts. The analyst queue grows from 1.5 to 5 business days, past its two-day promise. | +1.2 hours and +1.5 days. Quality is unchanged, because nothing is invented. Not a stop event. |
| Strong results (`strong-results`) | Weeks 6 and 7 | After the fix, results beat the target early: 8.5 hours, 3.8 days, and 58 of the week's 60 sampled answers pass. Another region's sales VP asks to join now. Nadia keeps the week 8 gate. | −1.6 hours, −0.7 days, +0.5 points of quality. Not a stop event. |

## What each decision does

- **Widen:** scale ×7.5 (80 to 600 engineers). At week 4 that would send every region's regulation questions to the same 14 analysts: +2 hours, +6 days, −3 points of quality, +0.6 points of corrections.
- **Fix:** security assurance and compliance approve 48 library answers on the new rule in week 5, and the pilot reruns 4 weeks. −1.2 hours and −1.5 days, half in week 5 and all from week 6, which cancels the surge.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

The same rules apply at both gates. All quotes are word for word from Nadia's rollout answer, and every threshold is a number in a quote. `Engine._rules` accepts all three.

| Decision | Conditions the server checks | Quote |
| --- | --- | --- |
| Stop | a wrong commitment reaches a customer (the `incident` event), **or** pass rate < 88 | "Stop if under 88% pass or a wrong commitment reaches a customer" |
| Widen | hours ≤ 11 **and** days ≤ 5 **and** pass rate ≥ 95 **and** corrections ≤ 1.2 | "At week 4 and week 8: widen to every region if a questionnaire takes 11 hours or less, turnaround is 5 business days or less, at least 95% of sampled answers pass and corrections are 1.2% or less" |
| Fix | hours > 11 **or** days > 5 **or** pass rate < 95 **or** corrections > 1.2 | the widen quote, plus "Anything in between: fix and rerun 4 weeks" |

No band is left open. Hours: 11 or less can widen, over 11 fixes. Days: 5 or less can widen, over 5 fixes. Pass rate: 95% or more can widen, 88% to under 95% fixes, under 88% stops (5 points worse than the 93% test on past questions). Corrections: 1.2% or less can widen, over 1.2% (worse than today) fixes. The server checks stop first, then widen, then fix, which is exactly "anything in between".

The widen marks (11 hours, 5 days) are looser than the targets (9 hours, 4 days) on purpose: a region can widen while it is still improving toward the target.

What changed from the old rules: the fix band used to end at 15 hours and 8 days, so a worse result had no rule. Its edges (11 hours, 5 days, 95%) also belonged to both widen and fix. "No wrong commitment reached a customer" was a widen condition the server can't check; it is now the stop event. Corrections were tracked but in no rule.

## Gate table

| Gate | Hours | Days | Pass rate | Corrections | Events so far | Computed decision |
| --- | --- | --- | --- | --- | --- | --- |
| Week 4 | 12.5 | 6.4 | 96% (230 of 240) | 0.4% | new kind of case | **fix** (12.5 is over 11 and 6.4 is over 5) |
| Week 8 (after the fix) | 9.0 | 4.0 | 97% (233 of 240) | 0.5% | new kind of case, strong results | **widen** (9.0 ≤ 11, 4.0 ≤ 5, 97% ≥ 95%, 0.5% ≤ 1.2%) |

At week 4 the averages cover 18 questionnaires: the five about the new rule took about 10 days and the other 13 about 5, which is 6.4 days overall ((5 × 10 + 13 × 5) ÷ 18). The five extra days are about 3.5 more in the analyst queue and about 1.5 more in legal review, because the new answers are commitments.

Week by week on the main path (the simulator's trend line):

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hours | 13.0 | 12.4 | 13.1 | 12.5 | 11.3 | 8.5 | 8.0 | 9.0 |
| Days | 5.6 | 5.4 | 6.6 | 6.4 | 5.4 | 3.8 | 3.5 | 4.0 |
| Pass rate (%) | 95.3 | 95.5 | 95.8 | 96.0 | 96.3 | 97.0 | 97.3 | 97.0 |
| Corrected (%) | 0.4 | 0.4 | 0.4 | 0.4 | 0.5 | 0.5 | 0.5 | 0.5 |

What the other choices lead to:
- **Week 4, widen instead:** by week 8 it is 12.2 hours, 11.5 days, 94% and 1.1% corrected at 7.5 times the size. Turnaround is worse than today's 9 days, and the week 8 gate would say fix.
- **Week 4, stop instead:** the pilot ends at week 4 with 12.5 hours, 6.4 days, 96% and 0.4%, and the work goes back to being done by hand.
- **Week 8, fix or stop instead:** neither is what the rules give. Fix keeps the pilot at one region for 4 more weeks; stop ends it.

## Still simplified

- The simulator reads the gate week's value on its trend line (96 at week 4, 97 at week 8). Those equal the pass rates of the gate counts, 230 of 240 and 233 of 240, rounded to whole points. A single week of 60 sampled answers moves in steps of about 1.7 points.
- "Corrected later" is a slow measure: a correction can surface weeks after a questionnaire goes back. The gate counts what has surfaced so far, which is why the weekly 10% re-check continues after the widen.
- The week 6 request has no decision attached: the server decides at gates only, so holding to the week 8 gate is prose. On the trend line the rules would already say widen at week 6.
- Week 7 is better than week 8 (8.0 hours, 3.5 days) because the early strong results last two weeks.
- The "stop" story (a draft claiming a control the company doesn't have reaches a customer) is told on the page. It does not happen in this pilot.
- Twist settings differ from the library defaults so the story holds: the surge lasts until fixed, and only the week 4 fix removes its effect. The widen effects are estimates.
