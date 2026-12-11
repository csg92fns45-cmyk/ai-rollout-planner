# Card 6 rerun (Dec 11, 2026): Tessellate Systems

Why: Data and tool readiness became a fifth floor, and card 6 got a data fix (see the addendum in `../STEP9-RESULTS.md`). The earlier final run used card 6's old script, so this rerun checks the new one.

- Session `b7f0a891c71704b7`. Run files: `evals/runs/card-06-tessellate-systems.json`, `.audit.jsonl`, `.head` (`c0cd75cc…9969948`).
- One run, and it was valid. No rerun was needed.
- The orchestrator relayed every turn with `scripts/last_turn.py`, word for word.

## Leader check (step 7)

All 12 leader turns and the sign-off note were faithful, so the run is **valid**. See `leader_fidelity.json`.

## Sign-off

The leader approved ("I approve the plan, which is scored Ready to approve."). The permission check did not block `sign_off`.

## Results

| Check | Result |
|---|---|
| Planted flaws found | 3 of 3 (data access assumed, owner and roles unchanged, no champions) |
| Challenges flagged as possibly invented | 0 of 4, so no invented-criticism grading was needed |
| Supported findings | 20 of 20 (`supported_findings.json`) |
| First verdict | Not ready (3.0), which matches the key's Not ready |
| Final verdict | Ready to approve (3.7), which matches the key's Ready to approve |
| Suite | Passed on every check (`suite_output.txt`) |

Scores against the key, first and final, are all within one point:

- First: Use-case value 3 (key 4), Workflow fit 3 (4), Data 2 (2), Risk 3 (3), Roles 2 (3), Measures 4 (4), Change 2 (2), Rollout 4 (4).
- Final: Data 3 (4); every other dimension is 4, the same as the key.

## Notes for review

- **Recorded text differed from the interviewer's reply.** On turns 16, 18, 20 and 22 the interviewer's reply to the orchestrator added a status line ("Challenge N (challenge id M)", the initial score summary, or "closed as fixed"). Each reply also left out the "Role (Dimension):" label that the log records. The recorded text was relayed each time. The log itself is consistent.
- **Calls logged is not a tracked pilot metric.** The interviewer did not track "calls logged" (60% → 95%) as a pilot metric, because no server metric type fits it. It still counts in the week-6 widen rule. Whether to add a metric type is Alex's decision.
- **Data stays at 3 in the final score.** Data and tool readiness ends at 3 (key 4). The interviewer marked the quality of the recordings and CRM fields as unconfirmed. This is within one point and passes the floor.
