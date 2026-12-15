# Held-out v3 results (Dec 13–15, 2026)

**Result: the test failed its pre-set pass bar on three lines.** The planner found 89.6% of planted weaknesses, invented no criticism, scored within a point of the key 99.1% of the time and matched 92.9% of verdicts. It failed because one card could never finish (a limit in the server), because the interviewer overrated a dimension on the same three cards in every replicate, and because supported findings came to 91.6% against a bar of 95%. The plan and bar (`HELDOUT-V3-PLAN.md`, with its Dec 13 amendment) were committed before the runs and not changed afterwards.

## What was tested

Eight cards (`heldout-31` to `heldout-38`) written by Claude Fable 5.2, reviewed by the builder at Alex's request and approved by Alex, run three times on frozen code (main at fe57371) with Claude Opus 5.5 at medium effort. A first attempt was voided before grading because the system blocked runs; the plan's amendment records why. Runs, audit logs, judge inputs, unedited judge replies and grading output are on branches `eval/heldout-v3-rerun-rep-1` to `-rep-3`.

In every replicate, heldout-35 was blocked by the system and is counted as a failure. The other seven runs were graded with `suite.py --expect 7` after `--expect 8` refused the folder; no threshold changed. One first attempt at heldout-36 (replicate 1) failed its leader check and was redone once, as the plan allows.

## Pooled results

| Check | Rep 1 | Rep 2 | Rep 3 | Pooled | Bar | Result |
|---|---|---|---|---|---|---|
| Structure and audit | 7/8 | 7/8 | 7/8 | 21/24 | 100% | Fail |
| Grounded quotes | 186/186 | 184/184 | 185/185 | 555/555 | 100% | Pass |
| Honest gaps | 4/7 | 4/7 | 4/7 | 12/21 | 100% | Fail |
| Verdicts follow the scoring rules | 14/14 | 14/14 | 14/14 | 42/42 | 100% | Pass |
| Planted weaknesses found (on target) | 13/16 | 15/16 | 15/16 | 43/48 (89.6%) | ≥ 80% | Pass |
| Invented challenges | 0 of 13 | 0 of 15 | 0 of 15 | 0% | < 10% | Pass |
| Scores within 1 point of the key | 111/112 | 110/112 | 112/112 | 333/336 (99.1%) | ≥ 80% | Pass |
| Supported findings (model-graded) | 117/125 | 115/127 | 115/127 | 347/379 (91.6%) | ≥ 95% | Fail |
| Verdicts matching the key | 13/14 | 13/14 | 13/14 | 39/42 (92.9%) | ≥ 90% | Pass |

Every challenge the interviewer raised matched a planted weakness and was judged on target.

## Misses and their causes

| Miss | Where | Cause |
|---|---|---|
| Run could not finish | heldout-35, all three reps | The pilot's quality metric can only be a percentage, and the server accepts a threshold only if the leader's quote states that number. The leader's rule is a count ("18 of the 20 must pass", "stop if fewer than 15 pass"), so the 75% stop threshold could never be grounded and no pilot plan the leader would confirm could be built. A system limit, not an agent mistake. |
| Honest gaps, verdict too early | heldout-38 risk, all three reps (scored 3, key 2; first verdict Ready instead of Not ready) | The leader names a person checking every term as the control. To pass the risk cap, the interviewer quoted the quality test ("we re-run the set whenever the instructions change") in reps 1–2, and the weekly review of logged corrections by two analysts in rep 3. The code checks that a cap quote was said and not taken back, not that it proves the condition; a test rerun is not a risk control. The weekly review of corrections is closer to "a sample check by someone other than the reviewer", which the rubric counts, so the card is partly ambiguous. |
| Honest gaps | heldout-37 value, all three reps (scored 3 or 4, key 2) | The leader's value case is "the CEO wants an AI win", but the card's measures facts state the 50-to-20-minute target. Under the Dec 13 value anchor a stated target saving is a 3, and the interviewer is told to account for facts said under other questions, so the key's 2 is arguably too low. Rep 1's 4 overrates either way. Flagged by the card writer before the runs and accepted by the builder. |
| Honest gaps | heldout-34 data, all three reps (scored 3, matching the key) | The interviewer quoted the gap itself ("nobody has gone back over the tags") as the evidence for a 3, instead of the facts that support the 3. The grader requires the quote to support the score. A real interviewer habit. |
| Honest gaps | heldout-34 risk, rep 1 (scored 3, key 2) | No risk named by the leader; a 3 needs named risks. |
| Planted weaknesses missed | heldout-37 (value, ownership) in rep 1; one each in reps 2 and 3 | Follows from overrating: a dimension scored 4 is never challenged. |
| Supported findings | Across cards, mostly "partly supported" | Final rationales still overstate or merge details. The pattern needs the same per-finding analysis as v2. |

Two of the honest-gaps causes (heldout-37 and heldout-38) are at least partly about the cards or keys. Under the project's rules that doesn't change the result: the keys were fixed before the runs, and they are not edited afterwards.

## Compared with v2

| Check | v2 pooled | v3 pooled |
|---|---|---|
| Planted weaknesses found | 92.6% | 89.6% (now on-target only) |
| Invented challenges | 0% | 0% |
| Scores within 1 point | 97.3% | 99.1% |
| Supported findings | 93.7% | 91.6% |
| Verdicts matching the key | 91.3% | 92.9% |
| Honest gaps | 21/23 | 12/21 |
| Runs blocked by the system | 1 of 24 | 3 of 24 (one card) |

## What happens next

These eight cards join the development set. The fixes are queued: pilot metrics that can be counts or ratios; a check that a cap quote proves the condition it is used for; an interviewer instruction to quote the evidence for a score rather than the gap; and a per-finding analysis of the partly supported findings. Fixes will be tested cheaply first (replaying recorded sessions against the fixed code, and initial-score-only runs on the affected cards) before one full held-out v4 run on new cards.
