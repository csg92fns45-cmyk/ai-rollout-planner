# card-02-harbor-and-pine — Dec 11 rerun, session A

- Session `a00a7e5c92625b50`, model `claude-opus-5-5`, code at `f1419f6`. Audit head `670a102b03c92e63d53d3514d7f6f7de5e6e5da78f504e623f8e1c3c0ad15ad3`.
- Fresh leader and fresh interviewer; every relay was the recorded text from `scripts/last_turn.py`.
- Relay note (RUNBOOK step 4): the interviewer's own replies at turns 14, 16 and 18 added status lines ("Initial score recorded…", "Challenge N resolved…") above the recorded question; only the recorded text was relayed.
- Recorded-text note: the challenge record for challenge 2 (data and tool readiness) says "the drafts will draw on them for policy answers", but the transcript turn 18 that was relayed to the leader says only "the drafts will draw on them". The challenge's stored text and the turn the leader saw differ. Nothing was edited; recorded as found.
- Sign-off: leader approved ("I approve the plan, which is rated Ready to approve."). sign_off ran without a permission block.
- Pilot: build_pilot returned no simulated results; no gates or lessons recorded. The interviewer reported entering CSAT target 4.2 (the leader's stop line, not a stated target) because the server required a target, and that the gate rules leave gaps (quality below 80%; quality 80–90% with handle time under 5.5).

## Results
- Leader fidelity: 10 of 10 turns and the sign-off faithful → run valid (turn 7's "otherwise" judged a connector).
- Suite: all checks passed. Verdicts Not ready → Ready to approve, both matching the key. Planted flaws 3 of 3. Challenges flagged as possibly invented: 0 of 3 (no invented-criticism grading needed).
- Supported findings: 17 of 19 (89.5%), below the 95% line for this card.
  - `initial-risk_and_controls`, partly supported: "most drafts" adds a proportion the leader never gave.
  - `challenge-2`, partly supported: the leader never said drafts take policy answers from the help articles (the "for policy answers" wording above).
