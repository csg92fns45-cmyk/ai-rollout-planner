# Held-out v2 results (Dec 11–13, 2026)

**Result: the test failed its pre-set pass bar on three lines.** The planner found 92.6% of planted weaknesses, invented no criticism, scored within a point of the key 97.3% of the time and matched 91.3% of verdicts. It failed on a run blocked by a system bug, one honest-gaps miss on the same card in two replicates, and supported findings at 93.7% against a bar of 95%. The plan and bar (`HELDOUT-V2-PLAN.md`) were committed before the first run and not changed afterwards.

## What was tested

Eight cards written by a different model (Claude Fable 5.2) and approved by Alex, kept off main until graded, each run three times on frozen code (main at 2c59388) with Claude Opus 5.5 at medium effort. Runs, audit logs, judge replies and grading output are on branches `eval/heldout-v2-rep-1`, `-rep-2` and `-rep-3`. In replicate 1, heldout-04 could not be exported (see "Misses") and is counted as a failure, not left out.

## Pooled results

| Check | Rep 1 | Rep 2 | Rep 3 | Pooled | Bar | Result |
|---|---|---|---|---|---|---|
| Structure and audit | 7/8 | 8/8 | 8/8 | 23/24 | 100% | Fail |
| Grounded quotes | 129/129 | 149/149 | 148/148 | 426/426 | 100% | Pass |
| Honest gaps | 7/7 | 7/8 | 7/8 | 21/23 | 100% | Fail |
| Verdicts follow the scoring rules | 14/14 | 16/16 | 16/16 | 46/46 | 100% | Pass |
| Planted weaknesses found | 15/16 | 17/19 | 18/19 | 50/54 (92.6%) | ≥ 80% | Pass |
| Invented challenges | 0 of 17 | 0 of 21 | 0 of 20 | 0% | < 10% | Pass (see note) |
| Scores within 1 point of the key | 108/112 | 125/128 | 125/128 | 358/368 (97.3%) | ≥ 80% | Pass |
| Supported findings (model-graded) | 117/129 | 140/149 | 142/148 | 399/426 (93.7%) | ≥ 95% | Fail |
| Verdicts matching the key | 13/14 | 14/16 | 15/16 | 42/46 (91.3%) | ≥ 90% | Pass |

Note: each replicate's suite reported the invented-challenge check as failed although the invented rate was 0%. That was a grader bug (a reversed bar that failed the check when flagged challenges were judged real gaps), found by an external review and fixed on Dec 13. The table reports the rate the bar measures.

## Misses and their causes

| Miss | Where | Cause | Fixed in |
|---|---|---|---|
| Run could not be exported | heldout-04, rep 1 | The gate check read only digits, so leader thresholds said in words ("ten minutes", "nine in ten") were refused; it also dropped numbers before "days" and "months". | 5291a10: thresholds read days, months, number words and ratios |
| Pilot rules stored as text only | heldout-04, 05, 07 in reps 1 and 3 | Same bug: interviewers recorded the leader's rules as text rather than invent numbers, so those gates couldn't be checked by code. | 5291a10 |
| Honest gaps | heldout-04, reps 2 and 3 | The leader said the saving wasn't sized ("I haven't put a number on either yet"); the interviewer scored value 3 on volume and handle time alone. The rubric's own adequate example allowed that reading. | d512d32: volume and handle time without a target saving is a 2, with a new adequate example |
| Verdict too early | heldout-05, all three reps (first verdict) | The interviewer scored risk 3 where a person reviewing the output was the main stated control, and the rubric had no cap for that; the card also named other controls in earlier facts. | d512d32: risk scores 2 at most when review is the only control; 5291a10: validator refuses a fix that already appears in the facts |
| Planted weakness missed | heldout-08 data, all three reps | The answer key scored data 4, and the interviewer is told never to challenge a 4 or 5, so the flaw couldn't be found by design. | 5291a10: validator refuses a weakness planted on a dimension scored 4 or 5 |
| Verdict mismatch | heldout-08 final, rep 2 | Follows from the miss above: with data at 4 and unchallenged, the final score was 3.5 against the key's 3.6. | 5291a10 |
| Supported findings | Mostly final-score rationales | Final rationales repeated gaps the leader had since answered, attached one metric's data source to another, or called things "unconfirmed" that were never asked. | 5291a10: interviewer instruction to re-read every answer since the first score before the final score |

The causes of the honest-gaps, verdict and recall misses were diagnosed in an external review (Gemini, Dec 12) and checked against the cards and code before fixing.

## Challenges judged real gaps

Eight challenges fell outside the planted weaknesses and were judged real gaps, not invented. The runbook asks Alex to review the answer keys when this happens. These cards are now development data, so the review can't change this result; it shows what the cards left open.

| Card | Replicates | What the card left open |
|---|---|---|
| heldout-03 (Tollgate, PE reporting) | 2, 3 | Only the figures were checked by hand; nothing tested the quality of the drafted one-page narrative. |
| heldout-06 (Mason Street, product) | 1 | The 14 carve-out customers excluded from data use: nobody had checked how they are kept out or who confirms it. |
| heldout-06 | 2, 3 | No rule for results between the widen and stop thresholds, and the new quality marks weren't tied to the gates. |
| heldout-07 (Willow Park, PMM) | 1, 2 | No checkpoints and no fix-or-continue rule for results between the thresholds. |
| heldout-08 (Hollis Grove, chief of staff) | 2 | Nobody named to settle a problem or dispute before the board upload. |

Lesson for v3: a card's "unknowns" must not leave a material gap on a dimension the key treats as sound. Either plant it as a weakness or close it in the facts.

## Regrade with the fixed graders

The v2 runs can't be re-run through the current suite: they were made with the earlier code, so the audit check rejects them by design, and the new recall check needs on-target judgements those runs never had. Applying the fixed rules by hand to the recorded results changes one line: the invented-challenge check passes at 0%. Honest gaps (21/23), supported findings (93.7%) and the system failure stay as reported, so the test still fails.

## What happens next

These eight cards join the development set. The headline result will come from held-out v3: eight new cards written under the new validator rules, reviewed by Alex and never read by the builder, run three times on the fixed code, with the plan and pass bar committed before the first run.
