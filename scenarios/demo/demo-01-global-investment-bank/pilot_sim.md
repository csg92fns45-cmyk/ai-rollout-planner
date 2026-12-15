# Demo 1 (global investment bank, meeting prep briefs): pilot simulation

First approved by Alex on Dec 11, 2026. Updated Dec 15, 2026: every pilot rule now has a number the server can read, the stop rule has a structured form, and the week 6 near miss no longer contradicts the plan's own controls. Numbers checked against `mcp_server/pilot_sim.py`.

The pilot runs 8 weeks with 60 advisors and their 30 client associates in two offices. Gates are at weeks 4 and 8. On the main path, week 4 is **fix** and week 8 is **widen**.

## Metrics: week 1 and end values

Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-4 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 8 on the main path |
| --- | --- | --- | --- | --- |
| Prep time per brief (minutes, associate plus advisor) | 60, then 25 | 34 | 27 | 26 |
| Briefs heavily edited (%) | 35, then 20 | 26 | 17 | 17 |
| Quality pass rate (%) | 91, then 95 | 92.5 | 96 | 96 |

Where the time goes: today's 60 minutes is about 40 for the client associate, who pulls the data and writes the brief, and about 20 for the advisor, who reads and corrects it. The 25-minute target is 15 for the associate (checking the draft and every figure) and 10 for the advisor. Prep starts at 34 minutes in week 1, not 60, because the AI draft is used from day one.

"Heavily edited" means more than a quarter of the brief's text was changed. The brief tool counts it.

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| Quality dip (`quality-dip`) | Starts week 3 and lasts through week 8 (6 weeks) | Briefs for clients with family trusts or several linked accounts miss holdings. The problem lasts until it is fixed. | Quality −2 points, edits +2 points, in every week it lasts |
| Near miss (`near-miss`) | Week 6, for 1 week | Three weeks before a review meeting, a client emailed a guess at what their portfolio was worth. The draft brief repeats the guess in its summary of the client's emails. The associate's figure check catches the mismatch the day before the meeting. | Edits +1, quality −1, in week 6 only. **Not a stop event.** No wrong figure reached a client. |

The near miss fits the plan's controls. The email is three weeks old, inside the 90 days the brief may use. The rule that figures are copied from the holdings system covers the figures section of a brief; it did not cover a number quoted inside an email summary. That is the gap the near miss finds, and the associate's check of every figure is the control that catches it.

The dip lasts 6 weeks, not the library's default of 2. The cause is structural, so it does not go away by itself; only the week-4 fix offsets it.

## What each decision does

- **Widen:** scale ×6 (60 advisors to about 400 in one region). New offices have no champions yet, so prep goes up 2 minutes, edits up 3 points and quality down 1 point.
- **Fix:** the holdings feed adds linked accounts the advisor is already cleared to see, compliance confirms its approval covers that view, and the pilot reruns 4 weeks. The effect builds over those 4 weeks: prep down 1 minute, edits down 2 points, quality up 2 points. At full effect it cancels the dip.
- **Stop:** the pilot ends at that gate.

## Gate rules, from the leader's own words

The same rules apply at both gates. Every quote is word for word from one leader answer, and every threshold is a number in its quote. `Engine._rules` accepts all four.

| Decision | Conditions the server checks | Quote | Source |
| --- | --- | --- | --- |
| Stop | a wrong figure reaches a client (the `incident` event), **or** prep > 40, **or** edits > 35 | "stop if any brief with a wrong figure reaches a client meeting, or if prep is over 40 minutes or edits are over 35%" | Rollout fact (fact 14) |
| Widen | prep < 30 **and** edits < 20 **and** quality ≥ 95 | "widen to the whole region if prep is under 30 minutes and fewer than 20% of briefs are heavily edited" and "Supervision scores 40 briefs a week, and 95% must pass" | Rollout fact, and the quality challenge response |
| Fix | prep ≥ 30 **or** edits ≥ 20 | "fix and rerun 4 weeks if prep is 30 to 40 minutes or edits are 20 to 35%" | Rollout fact (fact 14) |
| Fix | quality < 95 | "Under 95% at a gate means fix and rerun before any widening" | Quality challenge response |

No band is left open. Prep: under 30 widens, 30 to 40 fixes, over 40 stops. Edits: under 20% widens, 20% to 35% fixes, over 35% stops. Quality: 95% or more is needed to widen, and anything under it fixes. The server checks stop first, then widen, then fix.

## Gate table

| Gate | Prep | Edits | Quality | Events so far | Computed decision |
| --- | --- | --- | --- | --- | --- |
| Week 4 | 31.0 | 24.1% | 92.0% | quality dip | **fix** (31 is in the 30 to 40 band, 24.1% is in the 20% to 35% band, 92% is under 95%) |
| Week 8 (after the fix) | 26.0 | 17.0% | 96.0% | quality dip, near miss (caught) | **widen** (26 < 30, 17% < 20%, 96% ≥ 95%) |

Week by week on the main path:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Prep (min) | 34.0 | 33.0 | 32.0 | 31.0 | 29.8 | 28.5 | 27.2 | 26.0 |
| Edits (%) | 26.0 | 24.7 | 25.4 | 24.1 | 22.4 | 21.6 | 18.8 | 17.0 |
| Quality (%) | 92.5 | 93.0 | 91.5 | 92.0 | 93.0 | 93.0 | 95.0 | 96.0 |

What the other choices lead to:
- **Week 4, widen instead:** by week 8, prep is 29 minutes, edits 22% and quality 93%, at 6 times the scale. The week 8 gate would then say fix. This is why widening at week 4 would skip the gate.
- **Week 4, stop instead:** the pilot ends at week 4 with 31 minutes, 24.1% and 92%.
- **Week 8, fix or stop instead:** neither is what the rules give. Fix keeps the pilot at its current size for 4 more weeks; stop ends it.

## Still simplified

- The weekly quality score is 40 briefs, so a real week moves in steps of 2.5 points (37 of 40 is 92.5%). The simulator draws a straight trend line, so it shows values such as 92.0% and 96.0% that a single week of 40 could not give exactly.
- The widen scale of ×6 (to about one region) is an assumption.
- The week 8 "stop" story (the client's guess reaching the meeting) is told on the page. The simulator's stop alternative only shows the pilot ending with the same numbers, because no wrong figure reaches a client in this pilot.
