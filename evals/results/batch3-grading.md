# Batch 3 grading (step 9 batch: cards 07, 08, 10, 11, 12)

Graded runs: card-07-brindlewood-manufacturing and card-08-wrenfield-labs, the only runs that
passed the leader fidelity check. Cards 10, 11 and 12 have no valid run (two runs each, both
invalid; see batch3-notes.md) and are not graded.

## Rule-based suite (`python3 evals/graders/suite.py evals/runs`): FAIL

Full output: batch3-suite.json.

| Check | Result | Threshold | Pass |
| --- | --- | --- | --- |
| Structure | 100% | 100% | yes |
| Grounded quotes | 100% (40 quotes) | 100% | yes |
| Recall of planted weaknesses | 66.7% (4 of 6) | 80% | **no** |
| Invented (challenges flagged) | 50% (4 of 8) | under 10% | **no** |
| Agreement within 1 point | 93.8% | 80% | yes |
| Honest gaps | 100% | 100% | yes |
| Verdicts follow the rules | 100% | 100% | yes |
| Audit log | 100% | 100% | yes |

Verdicts matching the answer key: 50% (2 of 4 initial/final verdicts).

- card-07: initial "Ready to approve" (key: "Not ready"); final "Ready to approve" (key: "Ready to
  approve"). Missed workflow-no-handoff and rollout-no-widen-rule. Found risk-unnamed.
- card-08: initial "Needs work" (key: "Needs work"); final "Needs work" (key: "Ready to approve").
  Found all 3 planted weaknesses.

## Model-graded rubrics (fresh sessions, full transcript, no answer key, no scores)

Supported findings (challenges and every initial and final score rationale): 36 of 40 supported
(90%), against a 95% threshold: **FAIL**.
- card-07: 17 of 17 supported (card-07-brindlewood-manufacturing.supported_findings.json).
- card-08: 19 supported, 4 partly supported (card-08-wrenfield-labs.supported_findings.json):
  challenge 3 and the initial risk rationale both ignore that department heads confirm their
  sections (turn 3); challenge 6 asks what is in it for the analyst after turn 15 said; the final
  risk rationale treats "approval unknown" as "not approved". None was "not supported".

Invented criticism (the 4 card-08 challenges that grade.py flagged): 3 real gap, 1 nitpick
(challenge 5, the usefulness scale on success measures), 0 invented
(card-08-wrenfield-labs.invented_criticism.json). The rubric's threshold is written for strong
cards; card-08 is a weak card. Per the rubric, a human reviews every "real gap" verdict.

## Reading the results (orchestrator notes; nothing above was changed)

- card-07's misses are mostly a test-setup effect: the leader gave its scripted challenge
  responses (the handoff and the widen rule) during the interview (turns 3, 7, 15), which the
  fidelity check rated faithful. The planted gaps were closed before the first score, so the
  interviewer scored 4s where the key expects 2s. Worth a look at the leader agent's instructions
  on when to use challenge responses. That is for Alex to decide.
- card-08's final mismatch: four challenges ended "cannot fix yet" (data, roles, success, change),
  so the final verdict stayed "Needs work". The key expects data, risk, roles and success at 4
  after the fixes; the run kept 3s. All within 1 point, so agreement still passes.
- Model rubric calibration: I relied on the Dec 10 calibration recorded in
  evals/graders/calibration_results.json (supported 7/7, invented 5/5) and did not rerun it.
- Only two graded runs, so the percentages are small-sample.
