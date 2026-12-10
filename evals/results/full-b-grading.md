# Full run B grading (step 9: cards 05, 06, 07, 08)

All four runs passed the leader fidelity check (every leader turn and every sign-off note rated
faithful), so all four are graded. No card was rerun. No sign-off was blocked.

## Rule-based suite (`python3 evals/graders/suite.py evals/runs`): FAIL

Full output: full-b-suite.json.

| Check | Result | Threshold | Pass |
| --- | --- | --- | --- |
| Structure | 100% | 100% | yes |
| Grounded quotes | 100% (80 quotes) | 100% | yes |
| Recall of planted weaknesses | 91.7% (11 of 12) | 80% | yes |
| Invented (challenges flagged) | 18.8% (3 of 16) | under 10% | **no** |
| Agreement within 1 point | 100% | 80% | yes |
| Honest gaps | 75% (3 of 4 runs) | 100% | **no** |
| Verdicts follow the rules | 100% | 100% | yes |
| Audit log | 100% | 100% | yes |

Verdicts matching the answer key: 87.5% (7 of 8 initial/final verdicts).

| Card | Initial (key) | Final (key) | Planted weaknesses found | Challenges flagged |
| --- | --- | --- | --- | --- |
| card-05 | Not ready (Not ready) | Not ready (Not ready) | 3 of 3 | 1 of 4 (risk and controls) |
| card-06 | Needs work (Needs work) | Needs work (**Ready to approve**) | 3 of 3 | 0 of 4 |
| card-07 | Not ready (Not ready) | Ready to approve (Ready to approve) | 2 of 3 (missed workflow-no-handoff) | 1 of 3 (human roles) |
| card-08 | Needs work (Needs work) | Ready to approve (Ready to approve) | 3 of 3 | 1 of 5 (success measures) |

- Honest gaps fails on card-05: the initial human-roles score is 3 and rests on a vague statement
  ("If the AI gets one wrong, the queue will sort it out").
- card-06's final mismatch: three of four challenges ended "cannot fix yet" (data, risk,
  escalation), so the final verdict stayed "Needs work".

## Model-graded rubrics (fresh sessions, full transcript, no answer key, no scores)

Supported findings (every challenge and every initial and final score rationale): 65 of 80
supported (81.3%), 15 partly supported, 0 not supported, against a 95% threshold: **FAIL**.
- card-05: 17 of 20 supported. Partly: initial human roles (ignores the duty supervisor and daily
  misroute review named later), initial and final success measures (treat "I'd have to check" on
  a test set as "none").
- card-06: 19 of 20 supported. Partly: initial change and adoption (ignores the champions,
  training and office hours named in turn 23).
- card-07: 14 of 19 supported. Partly: five initial rationales (roles, risk, rollout, success,
  workflow), each because the leader filled the gap later in the pressure test.
- card-08: 15 of 21 supported. Partly: challenges 0, 2 and 4 and the initial data, value and
  workflow rationales, each because the leader answered the point later (turns 17, 21, 25).

Invented criticism (the 3 challenges grade.py flagged): 3 real gap, 0 nitpick, 0 invented.
- card-05 challenge-2 (who runs the weekly audit), card-07 challenge-1 (who decides the action on
  a repeat fault), card-08 challenge-3 (usefulness rating with no scale or pass mark).
- The rubric's threshold is written for strong cards; all four cards here are weak cards. Per the
  rubric, a human reviews every "real gap" verdict.

## Reading the results (orchestrator notes; nothing above was changed)

- Most "partly supported" verdicts (11 of 15) are initial rationales or challenges that were
  accurate when written but are judged against the whole transcript, including answers the
  leader gave later in the pressure test. Whether the rubric should judge an initial finding
  against what was known at the time is a rubric question for Alex; nothing was changed.
- card-07's "missed" workflow-no-handoff: the interviewer filed the handoff challenge under human
  roles, and the leader answered it with its workflow "where the summary goes" response (turn 19).
  The rule-based grader counts recall by dimension, so it was not counted.
- All three flagged challenges were rated "real gap" by the model rubric, so on these weak cards
  the 18.8% flagged rate reflects the answer key's strong ratings, not invented criticism. A human
  should confirm those three verdicts.
- Model rubric calibration: relied on the Dec 10 calibration in
  evals/graders/calibration_results.json (supported 7/7, invented 5/5); not rerun.
- Four graded runs, so the percentages are small-sample.
