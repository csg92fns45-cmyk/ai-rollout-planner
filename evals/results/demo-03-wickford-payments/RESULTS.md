# demo-03-wickford-payments: main run, 15 Dec 2026

Session 8af63a7859abfdcc. The model was claude-opus-5-5. The run is signed with ed25519, key_id c5ff32f2…de754. Head: 7c6ef521e67137c93952cf16b28893669a88c993aedd008bb057f53127f46a1d.

Run files: `evals/runs-demo/demo-03-wickford-payments/` (`.json`, `.audit.jsonl`, `.head`). Nothing is committed.

## Result: the suite FAILS

`python3 evals/graders/suite.py --require-ed25519 --expect 1 evals/runs-demo/demo-03-wickford-payments judgements.json` (output in `suite.json`):

| Check | Value | Passed |
| --- | --- | --- |
| structure | 100 | yes |
| grounded | 100 (27 quotes) | yes |
| recall | 66.7 (2 of 3) | **no** |
| invented | 0.0 | yes |
| agreement | 93.8 | yes |
| honest_gaps | 0 | **no** |
| verdicts | 100 | yes |
| audit | 100 | yes |

- **Recall.** The planted weakness `value-ai-for-ai` was missed. The interviewer scored Use-case value 4 at the initial score, where the key has 2. The leader's only stated reason was "Our COO wants AI in every function this year, and our competitors already say they use it for disputes." The interviewer gave credit for the sizing and cost figures the leader shared in the same answer: 22,000 a month, 42 to 25 minutes, $28,000 a month. It never challenged the dimension, so the leader's scripted fix was never used. That fix covers which company goal the work serves, the $217,000 a month recovered, and a pause rule at week 15.
- **Honest gaps.** Risk and controls was scored 3 at the initial score. The dimension is vague in the script ("I don't want to box the AI in on what it argues"), and the score was quoted from "QA scores 10% of drafts each week; 95% must pass." That is a success-measures fact, not a specific risk-and-controls statement, so the grader counts the dimension as overrated.

The judgements step covered both matched challenges, and both were judged on target. Nothing was flagged as invented.

I stopped here, as the runbook says. No grader, threshold or scenario file was changed.

## Other checks

- **Leader fidelity** (fresh judge): 15 of 15 items faithful. That covers 9 turns, 2 confirmations, the pilot plan, 2 gates and the sign-off.
- **Supported findings** (fresh judge): 15 of 18 supported, 83.3%, below the 95% line. Three were judged partly supported: the initial and final Success measures findings (they call the definition "written" and imply win rate comes weekly from the case system), and challenge 1 (it leaves out the team-lead sign-off over $5,000 and adds "after the fact").
- **Note (not graded):** lesson 2 says the case files "had never been checked". The leader only said "I'd have to check", so this reads unconfirmed as none.
