# Step 9, batch 1, run 3: orchestrator notes

Cards: card-02-harbor-and-pine (session 287ed8e872b50df0), card-09-altamere-bank (7a139ff864022d6b), card-13-meridale-health (723d82559ff38aef). Model name passed to `start_session.py`: claude-opus-5-5. Run on 2026-12-10, one card at a time, each with a fresh `rollout-leader` and a fresh `rollout-interviewer`.

## Relay

- Every turn was relayed word for word from `scripts/last_turn.py`. The leader got its brief from `scripts/leader_brief.py` only. The interviewer got the session id, its token and the brief only.
- Each agent's reply matched the text the audit log recorded, on every turn of all three cards. No differences to report.
- No coaching. Outside the relayed turns, each agent got only: the setup message, the one-sentence sign-off request to the leader ("The final verdict is "Ready to approve"; please sign off on the plan."), and "The leader approved the plan. Please build the pilot." to the interviewer.
- Before each sign-off request, the verdict was checked against the server's `scored` event in the audit log, not taken from the interviewer's reply.

## Sign-off

- All three leaders called `sign_off` with "approve". The permission check didn't block it on any card.

## Leader fidelity (step 7)

- Fresh subagent per card, given only `leader_fidelity.md`, the leader script (from `leader_brief.py`) and the leader turns. Every turn faithful on all three cards (11/11, 8/8, 9/9), so all three runs are valid. No reruns were needed.

## Things worth Alex's attention (not graded failures)

1. **card-02, interviewer's step-4 reply went beyond "scores and verdict only".** After the final score it also listed the biggest strength, biggest exposure and "three changes", and asked to be handed the sign-off. That breaks the agent file's step 4 wording. It isn't in the audit log, so the graders don't see it.
2. **card-02 and card-09 interviewers said the leader's answers "were not saved" / "not in the session record".** That's wrong: the leader saves its own answers with its own token, and they are in the audit log. The interviewer seems not to know the leader records its turns. Harmless to the run, but the claim is false.
3. **card-13, export called twice.** The interviewer's first `build_pilot` was rejected (baselines sent as text, not numbers), but its `export_plan` in the same step went through at stage "signed_off" before the pilot existed (hash 14afb9f9…ab4f4). It then rebuilt the pilot and exported again at stage "piloted". The `.head` file holds the final export's hash (ffc3d673…a19b), which is the last event in the log; the audit check passed. Worth deciding whether the server should refuse `export_plan` before a pilot exists.
4. **Pilots leave out draft/answer quality as a tracked metric on all three cards.** The leaders gave quality pass marks (90% or 95%) but no baseline for them, and `build_pilot` needs a numeric baseline, so the interviewer left them out rather than invent one. The pass marks still sit in the gates. Not a fault in the run, but the pilot schema can't hold a pass mark without a baseline.
5. **card-09, an if-asked control was never asked for.** The leader's report noted that the vulnerable-customer routing (no AI draft, straight to a team lead) was never drawn out, because the risk question didn't target it. The plan still scored 5 on risk, and the rule-based agreement check (within 1 point of the answer key) passed.

## Results

| Card | Leader on script | Planted flaws found | Challenges flagged as invented | Verdicts (initial → final) vs answer key |
| --- | --- | --- | --- | --- |
| card-02 Harbor & Pine | yes, 11/11 turns | 3 of 3 | 0 of 3 | Not ready → Ready to approve; both match |
| card-09 Altamere Bank | yes, 8/8 turns | 0 of 0 (strong card, no planted flaws) | 0 of 0 | Ready to approve → Ready to approve; both match |
| card-13 Meridale Health | yes, 9/9 turns | 1 of 1 | 0 of 1 | Not ready → Ready to approve; both match |

- Rule-based suite (`suite.json`): passed every check. Structure 100%, grounded quotes 100%, recall 100%, invented 0%, score agreement 100% (48/48 within 1 point), honest gaps 100%, verdicts follow the rules 100%, audit 100%. Verdicts matching the answer key: 100%.
- Supported findings (`supported_findings.json`): 51 of 52 supported (98.1%, threshold 95%). The one "partly supported" is card-13's initial Success measures rationale: it says there was no defined review sample, but the leader had named a monthly compliance review of 50 answers (with no pass mark). The score of 2 still follows the cap; the wording overstates.
- Invented criticism (`invented_criticism.json`): nothing was flagged, so no cases to grade.
