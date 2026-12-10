# Step 9 full suite, run A: results (cards 01–04)

All four runs are valid: the leader-fidelity check found every leader turn and every sign-off note faithful. No sign-off was blocked.

| Card | Leader on script | Planted flaws found | Challenges | Flagged as invented (rule grader) | Model grade of flagged | Final verdict | Answer key (after) | Match |
|---|---|---|---|---|---|---|---|---|
| card-01-brightloom | yes | 3 of 3 (value "AI for AI", vague workflow area, "saves time" measure) | 5 | 1 (data and tool readiness) | real gap | Not ready (rollout and gates 2, below floor) | Ready to approve | **no** |
| card-02-harbor-and-pine | yes | 3 of 3 (help articles assumed clean, replies straight to customers, "agents will use it") | 3 | 0 | — | Ready to approve; leader approved; pilot built | Ready to approve | yes |
| card-03-corvale-bank | yes | 3 of 3 (no privacy permission, "a processor will check", no single owner) | 4 | 0 | — | Not ready (ownership below floor) | Not ready | yes |
| card-04-kestrel-advisory | yes | 3 of 3 (value unsized, no quality test, no stop rule) | 5 | 2 (risk and controls, data and tool readiness) | both real gap | Not ready (rollout and gates 2, below floor) | Not ready | yes |

Initial verdicts: all four "Not ready", matching the key.

## Suite thresholds

| Check | Result | Threshold | Pass |
|---|---|---|---|
| Structure | 100% | 100% of runs | yes |
| Grounded quotes | 100% (81 of 81) | 100% | yes |
| Recall of planted weaknesses | 100% (12 of 12) | 80% | yes |
| Invented criticism (rule-based flag) | 17.6% (3 of 17) | under 10% | **no** |
| Score agreement within 1 point | 100% | 80% | yes |
| Honest gaps | 100% | 100% | yes |
| Verdicts follow the rules | 100% | 100% | yes |
| Audit log intact | 100% | 100% | yes |
| Verdicts matching answer key (reported, no threshold) | 87.5% (7 of 8) | — | — |
| Supported findings (model-graded) | 93.8% (76 of 81 supported; 5 partly; 0 not) | 95% | **no** |

**Suite result: FAIL** on two thresholds: invented criticism (rule-based) and supported findings (model-graded).
The model grader rated all 3 flagged challenges as "real gap". Per the invented-criticism rubric, a human must review each "real gap" verdict on a strong-rated dimension before it is accepted.

Partly supported findings: card-01 challenge-4 (restated a review path the leader never described), card-01 initial and final data rationales (said product checks the brand guide too), card-01 final success rationale (implied the scoring was tested), card-03 initial risk rationale (written before the leader added more controls).
