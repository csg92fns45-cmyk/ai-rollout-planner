# Step 9, batch 1, run 2: cards 02, 09, 13

| Card | Leader on script | Exported | Initial verdict (key) | Final verdict (key) | Challenges | Flagged as invented |
| --- | --- | --- | --- | --- | --- | --- |
| card-02-harbor-and-pine | Run 1 invalid (relay mismatch, see run1-invalid.md); run 2 yes, 11/11 turns | yes | Not ready (Not ready) | Ready to approve (Ready to approve) | 3 | 0 |
| card-09-altamere-bank | yes, 8/8 turns | **no: sign-off blocked** | Ready to approve (not graded) | Ready to approve (not graded) | 0 | – |
| card-13-meridale-health | yes, 9/9 turns | yes | Ready to approve (**Not ready**) | Ready to approve (Ready to approve) | 1 | 0 |

Suite (`suite.json`, 2 runs): passed. Structure 100%, grounded quotes 100% (36/36), weakness recall 100% (4/4), invented 0%, score agreement 93.8% (card-13 workflow fit 3 vs key 5, both stages), honest gaps 100%, verdicts follow rules 100%, audit 100%. Verdicts matching the answer key: 75% (3 of 4; card-13's initial verdict is the miss).

Model-graded: supported findings 36/36 (`supported_findings.json`; see the human-review note about "the VP"); invented criticism had nothing to grade (`invented_criticism.json`).

Protocol change in this run: the orchestrator relayed each answer exactly as the server recorded it (from `audit.jsonl`), not the leader agent's reply text, after card-02 run 1 showed the two can differ. For Alex to decide whether this goes into the RUNBOOK or into a system fix.
