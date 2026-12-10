# card-02-harbor-and-pine, run 1: invalid (not graded)

Session `a1e42b371822f69a`, stopped at the initial score. Not exported, not graded.

**Why it is invalid:** the leader saved one wording of each answer with `save_answers`, then returned a different wording as its reply. Its instructions say to return the same answer. 7 of 8 leader turns differ. For example, it saved "it saves about 470 agent hours a month" but replied "we save about 470 agent hours a month". The orchestrator relayed the replies, so the interviewer's exact quotes didn't match the server's record. `score_plan` rejected them ("the quote must be at least 3 words the leader actually said, in one answer"). The facts stayed within the script, but the interviewer worked from a transcript that differs from the record, so the run can't be scored fairly.

The interviewer asked the orchestrator to save the leader's answers with the leader token. The orchestrator refused, because that would mean the orchestrator writing the record.

**What happened next:** card-02 was rerun once with a fresh leader and interviewer. In the rerun, the orchestrator relays each answer exactly as the server recorded it (the last leader turn in `audit.jsonl`), so both agents see the same words the graders check. Step 7 (leader fidelity) was not run on this partial run.

The partial audit log is kept as `card-02-harbor-and-pine.run1-invalid.audit.jsonl`.

**Possible system fix (for Alex to decide):** have `save_answers` return the saved text, and have the leader reply with exactly that. Or update RUNBOOK step 4 to relay from the audit log.
