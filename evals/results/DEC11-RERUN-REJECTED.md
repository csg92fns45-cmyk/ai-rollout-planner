# Dec 11 eval rerun: a rejected interviewer change

## The change

After the bank demo, the interviewer wrote "the team asked for it" from the leader's "meeting prep was the top complaint in this year's advisor survey". We added a rule to the interviewer: don't turn a fact into a conclusion. Because the interviewer changed, the 13 held-out cards were rerun before the demos continued (branches `eval/dec11-rerun-a`, `-b`, `-c`; the findings grader was recalibrated first, 16 of 16, branch `eval/calibration-dec11`).

## Result

| Check | Step 9 | With the rule |
|---|---|---|
| Valid runs | 13 of 13 | 13 of 13 |
| Verdicts matching the key | 25 of 26 | 25 of 26 (card 08's first verdict: Not ready, key Needs work) |
| Planted flaws found | 26 of 26 | 25 of 26 (one missed on card 07) |
| Challenges flagged as possibly invented | 1 of 33 (judged a real gap) | 3 of 34; on review 1 invented (card 08, under the 10% line) and 2 real gaps (cards 06 and 07, for Alex to confirm) |
| Supported findings | 236 of 241 (97.9%) | 229 of 242 (94.6%), below the 95% line |

## Decision (Alex, Dec 11): roll it back

The rule didn't help and probably hurt: on cards 04 and 13 the interviewer now called things unstated that the leader had said (for example, "the benefit to staff is not stated" after the leader gave 12 minutes down to 3). Told not to draw conclusions, it stopped making obvious links and then reported them missing. Part of the difference is run-to-run variation; the direction is still against the rule.

The rule is removed. That restores exactly the interviewer the bank's 9 demo runs used: `git diff 2a04555` shows the engine, library, rubric skill and agent files identical to the commit those runs were made on (the data floor and other Dec 11 rule changes landed before it), so those runs stand, and step 9 remains the interviewer's eval result. The overstatement the rule targeted is recorded as a known limit for the model card.

We also stop tuning the interviewer against these 13 cards: fixes aimed at their specific failures would turn the held-out set into a training set.

Kept from this round: the findings grader's background input, calibration cases sf13 to sf16, and `scripts/findings_tally.py`.

## Open for Alex

- Cards 06 and 07: confirm or overturn the two "real gap" judgements.
- The pilot step asks for a target for every metric, so on cards 01 and 02 (no simulated results) the interviewer filled targets in from other numbers. A planner fix, to make before publishing.
