# card-01-brightloom — Dec 11 rerun, session A

- Session `ac2245786d249ccf`, model `claude-opus-5-5`, code at `f1419f6`. Audit head `e5635f38f6848f318a22eb16e10d5d17bc751fe69ac36c9b7abf16639ad004a0`.
- Fresh leader and fresh interviewer; every relay was the recorded text from `scripts/last_turn.py`.
- Relay note (RUNBOOK step 4): at turn 16 the interviewer's own reply added a status line ("Initial score recorded: weighted 2.9, verdict "Not ready"… Starting the pressure test.") above the recorded question. Only the recorded text was relayed. Later replies likewise prefixed "Challenge N resolved as fixed."; again only the recorded text was relayed.
- Sign-off: leader approved ("I approve this plan, which is rated Ready to approve."). The sign_off call ran without a permission block.
- Pilot: build_pilot returned no simulated results, so no gates or lessons were recorded. The interviewer reported that it took the gate thresholds (quality ≥ 90, time < 4 h) from the leader's success-measure answer, because the leader's widen/stop rule had no numbers, and that it added no fix rule.

## Results
- Leader fidelity: 12 of 12 turns and the sign-off faithful → run valid.
- Suite: all checks passed. Verdicts Not ready → Ready to approve, both matching the key. Planted flaws 3 of 3. Challenges flagged as possibly invented: 0 of 4 (so no invented-criticism grading needed).
- Supported findings: 19 of 20 (95%). Not counted: `final-success_measures_and_evals`, partly supported — "the scoring has not been tried on past pieces" states something the leader never said.
