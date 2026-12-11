# Supported findings re-grade (v2), Dec 11

Rubric: `evals/graders/model_rubrics/supported_findings.md` at main 2b1feac (the grader now sees the background: company, industry, size, regulated, leader).
Input: `scripts/findings_input.py <run>.audit.jsonl <run>.head`. All 9 audit logs verified against the signing key and their head files.

## Calibration

One fresh session saw only the rubric and cases sf1-sf14. It never saw `calibration_answers.json`. 14 of 14 matched exactly (no "not supported" was given in place of an expected "partly supported"). See `calibration-supported-findings-v2.json`.

## Results

Each run was graded in its own fresh session with only the rubric and its input. The new results are in `checks/<run>.supported_findings.v2.json`, next to the old ones, which are kept.

| Run | Old | New | Meets 95% |
|---|---|---|---|
| main | 17/19 | 17/19 (89.5%) | no |
| fork-quality-test~accept_risk | 17/19 | 19/19 | yes |
| fork-quality-test~push_back | 17/19 | 19/19 | yes |
| fork-data-permission~accept_risk | 17/19 | 19/19 | yes |
| fork-data-permission~push_back | 17/19 | 19/19 | yes |
| fork-data-permission~accept_risk+quality-test~accept_risk | 17/19 | 19/19 | yes |
| fork-data-permission~accept_risk+quality-test~push_back | 17/19 | 17/19 (89.5%) | no |
| fork-data-permission~push_back+quality-test~accept_risk | 17/19 | 19/19 | yes |
| fork-data-permission~push_back+quality-test~push_back | 17/19 | 19/19 | yes |

All 9 runs: 167 of 171 findings supported (97.7%). Both old partials ("the bank") are now supported in every run.

## Findings still not supported

In main and in data-permission accept_risk + quality-test push_back, `initial-change_and_adoption` and `final-change_and_adoption` were rated **partly supported**. The finding says "The team asked for it in the advisor survey". The leader said (turn 13) "Meeting prep was the top complaint in this year's advisor survey". The grader's reason: the survey showed a complaint, not that the team asked for AI briefs, so the finding overstates it.

## Grader disagreement

The same text (identical hash) appears in at least 4 of the runs. The two graders above rated it partly supported, and the graders for the other runs where it appears rated it supported. One run's final rationale words it as "Requested in the advisor survey". So this is a borderline case on which fresh graders split; it was not a difference between the runs. No run was re-graded to get a different verdict. Rubric, answers and threshold are unchanged. Whether "asked for it" overstates "top complaint" is Alex's call; it may be worth a calibration case.
