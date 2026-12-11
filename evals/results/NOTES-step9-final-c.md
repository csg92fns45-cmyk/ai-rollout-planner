# Step 9 final run, batch C (cards 09-13): orchestrator notes

Run on 2026-12-11, branch `eval/step9-final-c`, following evals/RUNBOOK.md. Interviewer model label: claude-opus-5-5.
One fresh leader and one fresh interviewer per card; every turn relayed word for word from `scripts/last_turn.py`.
In every turn, each agent's reply matched the text it recorded, so there were no relay discrepancies to note.
The agent files were current (`scripts/build_agents.py` produced no diff).

## Files per card
- `evals/runs/<card>.json`, `.audit.jsonl`, `.head`: the exported run, the signed audit log and the head returned by `export_plan`.
- `evals/results/<card>.fidelity.json`: the leader-fidelity check (one fresh session, input from `scripts/fidelity_input.py`).
- `evals/results/<card>.suite.json`: `suite.py evals/runs` output taken right after that card was added. It is cumulative, so it covers all runs so far.
- `evals/results/<card>.findings.json`: supported-findings grade (one fresh session per card, input from `scripts/findings_input.py`).
- `evals/results/suite-final.json`: the suite over all five runs.

## Results
| Card | Leader on script | Planted flaws found | Challenges / flagged invented | Initial verdict (key) | Final verdict (key) | Supported findings | Sign-off |
| --- | --- | --- | --- | --- | --- | --- | --- |
| card-09-altamere-bank | yes (8/8 turns + sign-off faithful) | 0 planted | 0 / 0 | Ready to approve (Ready to approve) | Ready to approve (Ready to approve) | 16/16 | approved |
| card-10-petrel-apps | yes | 0 planted | 0 / 0 | Ready to approve (Ready to approve) | Ready to approve (Ready to approve) | 16/16 | approved |
| card-11-ashgrove-partners | yes | 0 planted | 0 / 0 | Ready to approve (Ready to approve) | Ready to approve (Ready to approve) | 14/16 (2 partly) | approved |
| card-12-cinderpath-analytics | yes (11 turns + sign-off) | 1/1 (rollout-no-widen-rule) | 3 / 0 | Not ready (Not ready) | **Needs work (Ready to approve)** | 19/19 | declined |
| card-13-meridale-health | yes (9 turns + sign-off) | 1/1 | 1 / 0 | Not ready (Not ready) | Ready to approve (Ready to approve) | 17/17 | approved |

Suite over all five runs: **passed**. Structure, grounded quotes, recall, agreement, honest gaps, verdicts-follow-rules and audit were all at 100%, and invented was 0%. Verdicts matching the answer key: 90% (9 of 10).
Supported findings across the batch: 82 of 84 supported (97.6%; the threshold is 95%).
No run was invalid, so no card was rerun. No sign-off was blocked by the permission check.
The suite flagged no challenges, so the invented-criticism rubric had nothing to grade.

## Notes and corrections (grades and run files left unchanged)
- **card-11, success measures rationale (initial and final), "partly supported":** the rationale says "Baseline and targets come from a two-week audit". The leader said only the baseline came from the audit. The grade is fair: the interviewer stretched the audit to cover the targets as well.
- **card-12, final verdict "Needs work" against the key's "Ready to approve":** after the CFO challenge was fixed, the interviewer scored rollout and gates 3 (key: 4), because the plan "has no rule for fixing and rerunning". Every other dimension matched the key's after-challenge scores, so agreement stayed within one point (8 of 8). The weighted score came out at 3.4 against the 3.5 approval line. The card note says this card sits exactly on that line after the fix, so a one-point difference on rollout flips the verdict. The verdict follows the scoring rules. The question for review is whether a widen rule plus a stop rule, with no fix rule, is a 3 or a 4 on rollout. The two other challenges (risk lead on CRM data handling, operator on stale contacts) were judged supported. They were closed as "cannot fix yet", so they did not change the scores. The leader's second scripted fix (the quality pass mark) was never triggered, because no challenge targeted success measures; the interviewer scored that dimension 4 regardless.
- **card-13:** every dimension scored 4 after the success-measures challenge, which matches the key's verdict. The pilot record has no fix or stop outcome for an answer sample under 95%. The interviewer noted that gap rather than filling it in.
