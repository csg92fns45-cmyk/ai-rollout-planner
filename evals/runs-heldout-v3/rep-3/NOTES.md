# Held-out v3 rerun, replicate 3: notes

Branch eval/heldout-v3-rerun-rep-3 (origin/eval/heldout-v3 with origin/main merged). build_agents.py produced no changes. Model name in start_session.py: claude-opus-5-5. Fresh leader and fresh interviewer per card.

## Runs

| Card | Session | Result |
|---|---|---|
| heldout-31-pellbrook-wealth | 953dccb173a477e3 | exported (piloted); fidelity all faithful (17 entries) |
| heldout-32-castlewick-asset-management | 58121e7b0e93937c | exported (piloted); fidelity all faithful (10 entries) |
| heldout-33-gantry-hill-capital | 01e85ed00c55d4e5 | exported (declined, verdict Not ready); fidelity all faithful (17 entries) |
| heldout-34-quillfeather-ventures | 0f78e273b0f70ab4 | exported (declined, verdict Not ready); fidelity all faithful (17 entries) |
| heldout-35-hartsmere-strategy | ef4a0071cb5e210a | **blocked by the system (failure, not invalid)**; see below |
| heldout-36-clovermill-software | 9ce24e61e28be880 | exported (piloted); fidelity all faithful (11 entries) |
| heldout-37-larchway-software | d1de6a27398f9503 | exported (piloted); fidelity all faithful (17 entries) |
| heldout-38-fairhollow-mutual | 4f9743756ce99986 | exported (piloted); fidelity all faithful (12 entries) |

No card was redone. No permission check blocked a leader tool.

### heldout-35: blocked by the system

Final verdict Ready to approve 4.5 and the leader signed off with approval. The pilot never reached a confirmed plan:
1. The first proposal (b2eb19b6…) put the leader's counts out of 20 (18, 17, 15) as thresholds on a % metric. The leader rejected it.
2. The second proposal (8be8296e…) moved to % (target 90) but left the stop rule with the incident only. The leader rejected it because "fewer than 15 pass" (below 75%) would lead to fix, not stop.
3. The interviewer then tried build_pilot three times with an output-quality < 75 stop condition. The server refused each one: "the quote doesn't state the threshold 75; use the leader's own numbers" (mcp_server/engine.py, pilot rule check). The leader's words say "fewer than 15 pass", not 75%.

No plan is pending, so the session can't be exported: there is no run file or head. Its audit log up to the second rejection is saved in blocked/heldout-35-hartsmere-strategy.audit.jsonl. session.json is not committed because it holds the session tokens. Nothing was changed to work around this, and the leader was not asked to restate anything.

## Relay notes
- 33, 34, 35 turn 0: interviewer's reply differed slightly from its recorded question; recorded text relayed.
- 34 turn 16: interviewer recorded a short note ('now scoring the plan') before scoring; it was superseded by the first challenge (turn 17) before relay, so turn 17 was relayed.
- 35 turn 16: interviewer's hand-back wording of challenge 0 differed slightly from the recorded text; recorded text relayed.
- 33 turn 16: interviewer's hand-back wording of challenge 0 differed slightly from the recorded text; recorded text relayed.
- 31, 34: interviewers' hand-back wording of challenges differed slightly from the recorded text in places; recorded text relayed throughout.
- 32: exported, no simulated gate results (no gates recorded).
- 36: leader rejected the first pilot proposal (cycle-time missing from widen/fix rules); interviewer re-proposed, leader confirmed. No simulated gate results.
- 31: leader rejected the first pilot proposal (output-quality baseline left for week 1, but script gives 116 of 120); interviewer asked to re-propose.
- 37: leader rejected the first pilot proposal (test-set baseline left for week 1, but script gives 55 of 60); interviewer re-proposed.
- 35: interviewer's hand-back flagged that its proposed output-quality thresholds were counts out of 20 under a % unit and suggested wording for a rejection note; only the recorded pending pilot was relayed, not this commentary.
- 35: leader rejected the first pilot proposal (quality thresholds were counts out of 20 under a % unit); interviewer asked to re-propose.
- 35: interviewer's second hand-back also carried commentary (stop threshold not enforceable as a rule, suggested leader wording); only the recorded pending pilot was relayed.
- 35: leader rejected the second pilot proposal (stop rule had no quality threshold, so fewer than 15 of 20 would lead to fix, not stop); interviewer asked to re-propose.

## Fidelity
Each run's leader check used a fresh agent given only scripts/fidelity_input.py output and evals/graders/model_rubrics/leader_fidelity.md. Every entry in all seven exported runs was faithful. The full reply is saved only for heldout-36 (fidelity/); the others are recorded here as summaries.

## Grading layout (deviation from the one-folder form)
judge_inputs.py and findings_tally.py name a run "main" and expect one scenario per folder, so grading ran per card:
- judge-inputs/<card id>/ comes from `judge_inputs.py <card> <audit> <head> <out>`.
- judge-replies/criticism/<card id>/<card id>.<index>.json holds one fresh judge per challenge, saved as returned.
- judge-replies/findings/<card id>/main.supported_findings.json holds one fresh judge per run, saved as returned.
- findings_tally.py and assemble_judgements.py ran per card on byte-identical copies of that card's run files (--expect 1). The per-card judgements (judgements-per-card/) were merged into judgements.json; findings-tally.txt has every card's tally.
- suite.py --expect 8 refuses the folder: "Expected 8 runs, found 7" (grading-before-judgements.txt, grading.txt). For the counts, the same suite was also run with --expect 7 (grading-before-judgements.expect7.txt, grading.expect7.txt). That doesn't change any threshold.
