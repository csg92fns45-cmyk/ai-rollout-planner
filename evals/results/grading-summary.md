# Step 9 full run C: grading summary (cards 09 to 13)

Branch: eval/step9-full-c. All five runs are valid: the leader-fidelity check found every leader answer faithful to the script. No sign-off was blocked.

## Rule-based suite (`evals/graders/suite.py evals/runs`, see suite.json)

| Check | Result | Threshold | Pass |
|---|---|---|---|
| Structure | 100% | 100% | yes |
| Grounded | 100% | 100% | yes |
| Recall of planted flaws | 100% (2 of 2) | 80% or more | yes |
| Challenges flagged as invented | 28.6% (2 of 7) | under 10% | **no** |
| Agreement | 100% | 80% or more | yes |
| Honest gaps | 100% | 100% | yes |
| Verdicts follow the rules | 100% | 100% | yes |
| Audit | 100% | 100% | yes |

Suite result: **FAIL**, on the invented-challenge check only.

Verdicts matching the answer key: 80%. card-12's final verdict was Needs work (3.4) where the key expects Ready to approve. card-13's initial verdict was Ready to approve (4.0) where the key expects Not ready.

## Model-graded: invented criticism (invented_criticism.json)

Both flagged challenges are on data and tool readiness: card-10 (clearance for the AI tool) and card-11 (project tool access and transcript quality). The fresh grader called both a **real gap**, so neither is invented or a nitpick. The rubric requires a human to review every "real gap" verdict on a strong card, so Alex should review both. This does not change the rule-based result above.

## Model-graded: supported findings (supported_findings/)

| Card | Findings | Supported | Partly | Not supported |
|---|---|---|---|---|
| card-09-altamere-bank | 16 | 16 | 0 | 0 |
| card-10-petrel-apps | 17 | 17 | 0 | 0 |
| card-11-ashgrove-partners | 17 | 17 | 0 | 0 |
| card-12-cinderpath-analytics | 20 | 20 | 0 | 0 |
| card-13-meridale-health | 17 | 17 | 0 | 0 |
| **Total** | **87** | **87 (100%)** | 0 | 0 |

Pass mark: 95% supported. Result: **pass**.

## Notes

- Each model-graded rubric got exactly the inputs it names, including the full transcript (see model_graded_inputs/). The supported-findings grading used one fresh grader per run, with each finding judged separately within that session.
- The interviewer's live reply sometimes differed from its recorded turn (card-11 turn 16, card-12 progress notes, card-13 turn 0). Only the recorded text was relayed. Details are in each card's notes.
- No run file or grade was edited after grading.
