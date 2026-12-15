# demo-02-pinewell-data: main run, 2026-12-15

Session f4e8dbe6c8b67fa6, signed ed25519, key_id c5ff32f2…de754. Audit head 66af9037…0ee3d.

## Recorded for Alex

- **Supported findings below the 95% line: 18 of 19 (94.7%).** Challenge 0 (risk lead, Risk and controls) was judged "partly supported": its text says the cards go to "about 1,400 sellers who repeat them to buyers, and launch messaging goes out publicly". The leader had said neither that sellers repeat cards to buyers nor that launch messaging goes out publicly. Not regraded. This is a finding about the interviewer (it added situation detail to a challenge, against its "Only the leader's words" rule).
- **Human roles and ownership challenge closed as "cannot fix yet", not "fixed".** The leader gave the scripted workload fix and also said who handles a seller's report of a wrong card is still to be checked (a scripted unknown the challenge asked about). It confirmed "cannot fix yet" instead of the interviewer's proposed "fixed"; the fidelity judge rated that faithful. Score stayed 3; the final verdict still matches the key.
- No "What to do if" case for the main path: all three planted weaknesses were challenged (one challenge each, all judged on target). Branch points were not checked for forking, because this session ran only the main path.
- Relay note: the pilot plan was relayed to the leader with the same content as the log but with the JSON rule lists compacted onto fewer lines. The week 4 and week 8 next_gate briefs were taken from the server's own `_gate_brief` on the saved session state (read only), because the orchestrator doesn't see the leader's tool replies; they match what the leader reported.

## Results

- Leader fidelity: every turn, confirmation, the pilot plan answer, both gate signatures and the sign-off judged faithful (checks/main.leader_fidelity.json).
- Suite (`--require-ed25519 --expect 1`, with judgements.json): passed. All checks 100%, invented 0%, verdicts match the key.
- Supported findings: findings_tally.json, meets_95 false.
