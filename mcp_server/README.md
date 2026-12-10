# MCP server

The engine of AI Rollout Planner. Claude drafts and challenges; this server decides. It checks every step, enforces the order and who may do what, does the scoring through `rules.py`, and writes a tamper-evident audit log.

Run it over stdio: `python3 mcp_server/server.py`. It needs `AIRP_AUDIT_KEY` (a secret of 32+ characters that signs the audit log) and stores sessions in `sessions/`, or the folder in `AIRP_SESSIONS_DIR`.

Sessions are opened by the harness, not over MCP: `python3 scripts/start_session.py <scenario id>`. The harness gives the interviewer token to the model under test and the leader token only to the separate session that plays the leader, so the model under test can never speak or sign off as the leader. The model under test should run with MCP tools only (no shell or file access), so it can't read the key or the session files.

## Steps, in order

| Tool | Who | What it enforces |
| --- | --- | --- |
| `scripts/start_session.py` (harness, not MCP) | harness | Fictional scenarios only, from the cards or demo folders. Returns separate interviewer and leader tokens and a public brief (never the leader's script). |
| `save_answers` | both | Records one turn. Who spoke comes from the token, not from the caller. |
| `score_plan` (`initial`) | interviewer | Needs an interview first. Every score quotes at least 3 words the leader actually said; gaps need a follow-up question. The verdict is computed by code. |
| `raise_challenge` | interviewer | Only after the initial score; must quote the leader. |
| `resolve_challenge` | interviewer | Only after the leader has answered. |
| `score_plan` (`final`) | interviewer | Only when no challenge is open and every dimension that scored below 3 (or had too little information) has been challenged. |
| `sign_off` | leader | Only the leader decides. A plan that isn't "Ready to approve" can only be declined. |
| `build_pilot` | interviewer | Only after approval. Known metrics with targets and baselines (a baseline may be null when there is no starting figure yet, such as a quality pass rate; it is then measured in week 1); every gate has widen, fix and stop rules inside the pilot's length. |
| `export_plan` | both | Only after the leader declines, or after the pilot is built for an approved plan. Checks the signed audit log, then rebuilds the run file entirely from it. The harness records the returned audit head; the graders check the run against the log and that head. |

Prompts: `interview` and `pressure_test`, built from `skills/rollout-rubric/`.

## Files

- `engine.py`: every rule above
- `rules.py`: weights, floor and verdict
- `quotes.py`: quote matching, shared with the graders
- `fingerprint.py`: a fingerprint of the engine, rubric skill and eval agents, recorded in the signed log; the server refuses sessions opened with different code, and the graders reject runs made with it
- `audit.py`: the signed (HMAC) hash-chained audit log, its checker, and the run rebuilt from it
- `server.py`: the thin FastMCP layer

Tested by `tests/test_engine.py` (the full journey and each rule) and in the MCP Inspector.
