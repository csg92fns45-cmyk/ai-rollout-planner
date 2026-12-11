# Demo 1 (Ombrelyn Capital, meeting prep briefs): pilot simulation

Approved by Alex on Dec 11, 2026. Numbers checked against `mcp_server/pilot_sim.py`. Since this was written: percentages are capped at 100 (`"max": 100`), a second fix keeps the first repair rather than adding it again, and the last gate now projects each choice 4 weeks past the pilot.

Proposal for Alex. Nothing in the repository has changed. The edited copy is `/tmp/sim/demo-01-global-investment-bank/scenario.json`. The only change is a new `pilot.sim` block.

Validation: `python3 scripts/validate_scenario.py ../scenario.json <answer key>` gives **Valid.** The answer key did not change.
Machine check: `python3 check.py` passes. Week 4 is **fix** and week 8 is **widen**, matching branches.json.

## Metrics: week 1 and end values

The pilot runs 8 weeks. Gates are at weeks 4 and 8. Each metric moves in a straight line from its week-1 value to its end value. The twists and the week-4 decision are added on top.

| Metric | Baseline, then target | Week 1 | End (underlying line) | Week 8 on the intended path |
| --- | --- | --- | --- | --- |
| Time per brief (minutes) | 60, then 25 | 34 | 27 | 26 |
| Briefs heavily edited (%) | 35, then 20 | 26 | 17 | 17 |
| Quality pass rate (%) | 91, then 95 | 92.5 | 96 | 96 |

Why these numbers:
- Prep starts at 34 minutes, not 60. The 60 is the old manual time, and the AI draft is used from day one.
- Edits start at 26%, below the 35% dry run. Briefs had been tuned, and everyone had the 90-minute training.
- Quality starts at 92.5%, a little above the 91% test on 80 past meetings.

## Twists

| Twist | When | What happens | Effect on the numbers |
| --- | --- | --- | --- |
| Quality dip (`quality-dip`) | Starts week 3 and lasts through week 8 (6 weeks) | Briefs for clients with family trusts or several linked accounts miss holdings. The problem lasts until it is fixed. | Quality −2 points, edits +2 points, in every week it lasts |
| Near miss (`near-miss`) | Week 6, for 1 week | A brief repeats a figure from an old client email. The associate catches it the day before the meeting. | Edits +1, quality −1, in week 6 only. **Not a stop event.** It never reached a client. |

The dip lasts 6 weeks, not the library's default of 2. The cause is structural, so it does not go away by itself, and only the week-4 fix offsets it. That is why widening at week 4 shows worse results by week 8. With a 2-week dip, the problem would vanish by itself, and widening early would wrongly look harmless.

## What each decision does

- **Widen:** scale ×6 (60 advisors to about 400 in one region; 1,200 advisors across three regions). New offices have no champions yet, so prep goes up 2 minutes, edits up 3 points and quality down 1 point.
- **Fix:** adds the linked-account view and reruns four weeks. The effect builds up over 4 weeks: prep down 1 minute, edits down 2 points, quality up 2 points. At full effect it cancels the dip.
- **Stop:** the pilot ends at that gate.

## Gate table

| Gate | Prep | Edits | Quality | Events so far | Computed decision | Expected in branches.json |
| --- | --- | --- | --- | --- | --- | --- |
| Week 4 | 31.0 | 24.1% | 92.0% | quality dip | **fix** | fix (31, 24, 92) |
| Week 8 (after the fix) | 26.0 | 17.0% | 96.0% | quality dip, near miss (caught) | **widen** | widen (26, 17, 96) |

Week by week on the intended path:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Prep (min) | 34.0 | 33.0 | 32.0 | 31.0 | 29.8 | 28.5 | 27.2 | 26.0 |
| Edits (%) | 26.0 | 24.7 | 25.4 | 24.1 | 22.4 | 21.6 | 18.8 | 17.0 |
| Quality (%) | 92.5 | 93.0 | 91.5 | 92.0 | 93.0 | 93.0 | 95.0 | 96.0 |

What the other choices lead to:
- **Week 4, widen instead:** by week 8, prep is 29 minutes, edits 22% and quality 93%, at 6 times the scale. Edits at 22% would trigger the fix rule at week 8. This supports the point that "widening now would skip the gate".
- **Week 4, stop instead:** the pilot ends at week 4 with 31 minutes, 24.1% and 92%.
- **Week 8, fix or stop instead:** week 8 is the last week, so the numbers stay at 26, 17 and 96. Stop ends the pilot. Fix keeps it at scale 1. Neither is what the leader's rules say.

## Gate rules, from the leader's own words

The same rules apply at both gates. Every quote is verbatim from one leader turn, and every threshold appears in it.

| Rule | Conditions | Quote | Source |
| --- | --- | --- | --- |
| Widen | prep < 30 **and** edits < 20 | "widen to the whole region if prep is under 30 minutes and fewer than 20% of briefs are heavily edited" | Rollout fact (fact 14) |
| Fix | prep ≥ 30 **or** edits ≥ 20 | "fix and rerun four weeks if prep is 30 to 40 minutes or edits are 20 to 35%" | Rollout fact (fact 14) |
| Fix | quality < 95 | "Supervision scores 40 briefs a week, and 95% must pass" | Quality challenge response (main path, revise) |

The leader's stop rule ("stop if any brief with a wrong figure reaches a client meeting") has **no structured form**. The pilot has no metric for wrong figures reaching clients. The library also has no twist for that. `near-miss` means caught *before* reaching the client. The stop rule stays as the gate's `stop_if` text. Because the near miss is not a stop event, the simulator does not force a stop. That matches the story: the control worked.

## Changes to the leader's words

**None.** The rollout fact already states every threshold the intended decisions need, and the quality pass mark comes from the approved quality response.

## What could not be matched exactly, and decisions for Alex

1. **Quality is not part of the widen rule.** branches.json's widen rule says "quality at least 95%", but the leader's rollout fact names only prep and edits. The simulator checks widen before fix. So the quality rule above can only send the pilot to fix when prep and edits are *not* already in the widen range. On this path that makes no difference: at week 4, prep of 31 already blocks widen, and at week 8, quality is 96. But if quality were below 95 while prep and edits were on target, the pilot would widen. There are two options:
   - (a) Leave it. This is the recommendation. Adding a 95% quality bar to the leader's opening rollout statement would quietly weaken the planted flaw "no way to test brief quality" (fact 9). Before her challenge response, Ines has no definition of a good brief.
   - (b) Change the rollout fact to "...under 30 minutes, fewer than 20% of briefs are heavily edited and quality is at least 95%...". This makes the gate exact, at the cost above.
2. **Week 4's reason.** branches.json says week 4 is fix "but quality is 92%". In the simulator, the deciding numbers are prep of 31 (30 or more) and edits of 24.1% (20% or more). Quality of 92 is shown, but under the leader's rules it does not decide the gate. The gate story is still accurate if it leads with prep and edits.
3. **Small number differences.** Week-4 edits are 24.1, not 24. All other gate values match exactly (31, 92, 26, 17, 96).
4. **The week-8 "stop" story.** branches.json describes the counterfactual "had the figure reached the meeting". The simulator's stop alternative only shows the pilot ending at week 8 with the same numbers. It cannot simulate the figure reaching the client, because the near miss is (correctly) not a stop event. The page text will need to tell that counterfactual.
5. **Widen scale.** I set ×6 (to about one region), as an assumption. branches.json only says "the whole region".
