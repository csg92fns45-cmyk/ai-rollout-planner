# MCP server

The engine of AI Rollout Planner. Claude drafts and challenges; this server decides. It checks every step, enforces the order and who may do what, does the scoring through `rules.py`, and writes a tamper-evident audit log.

Run it over stdio: `python3 mcp_server/server.py`. It needs `AIRP_AUDIT_KEY` (a secret of 32+ characters that signs the audit log the original way) or, for public-key signing, `AIRP_SIGNING_KEY` (see the audit section) and stores sessions in `sessions/`, or the folder in `AIRP_SESSIONS_DIR`.

Sessions are opened by the harness, not over MCP: `python3 scripts/start_session.py <scenario id>`. The harness gives the interviewer token to the model under test and the leader token only to the separate session that plays the leader, so the model under test can never speak or sign off as the leader. The model under test should run with MCP tools only (no shell or file access), so it can't read the key or the session files.

## Steps, in order

| Tool | Who | What it enforces |
| --- | --- | --- |
| `scripts/start_session.py` (harness, not MCP) | harness | Fictional scenarios only, from the cards or demo folders. Returns separate interviewer and leader tokens and a public brief (never the leader's script). |
| `save_answers` | both | Records one turn. Who spoke comes from the token, not from the caller. |
| `score_plan` (`initial`) | interviewer | Needs an interview first. Every score quotes at least 3 words the leader actually said; gaps need a follow-up question. The verdict is computed by code. |
| `raise_challenge` | interviewer | Only after the initial score; must quote the leader. |
| `resolve_challenge` | interviewer | Only after the leader has answered. A proposal, not a closing: it names a status and quotes the leader's answer to this challenge. The challenge stays open (status `proposed`). |
| `confirm_resolution` | leader | Confirms the proposed status or picks another one (fixed, risk accepted, cannot fix yet, disputed). Only now is the challenge closed. |
| `score_plan` (`final`) | interviewer | Only when no challenge is open or proposed-but-unconfirmed, and every dimension that scored below 3 (or had too little information) has been challenged. A score may rise only on a dimension with a challenge the leader confirmed as fixed, by at most 2 points above its initial score (not enough information counts as 1) for each such challenge, and its quote must be the leader's answer to that challenge. Scores that the rubric caps (data, success measures, risk and controls, and rollout at 3 or more; use-case value at 4 or more) need a `cap_quote`. |
| `sign_off` | leader | Only the leader decides. A plan that isn't "Ready to approve" can only be declined. |
| `build_pilot` | interviewer | Only after approval. A proposal, not a pilot: the reply holds the whole plan (`pilot_plan`: weeks, each metric with unit, baseline and target, each gate's text and structured rules with their quotes), and `last_turn.py` prints it as `pending_pilot` for the orchestrator to relay word for word. The session waits at `pilot_proposed`; no gate can be recorded and nothing can be exported until the leader answers. Known metrics with targets and baselines (a baseline may be null when there is no starting figure yet, such as a quality pass rate; it is then measured in week 1); every gate has widen, fix and stop rules inside the pilot's length. |
| `confirm_pilot` | leader | `confirm` or `reject` the proposed pilot plan, passing the `plan_digest` shown with the plan (refused if it doesn't match the plan waiting), with a note (needed to reject: say what doesn't match; optional to confirm). Confirm starts the pilot (and, with simulated results, returns the first gate's numbers). Reject clears the plan and the interviewer proposes again. Logged as `pilot_proposed`, then `pilot_confirmed` or `pilot_rejected`; the run's `pilot` carries `confirmed_by_leader` and the leader's note. |
| `record_gate` | interviewer | Only for a scenario with simulated pilot results (`pilot.sim`), after the leader confirms the pilot plan. Works through the gates in order. The server works out the decision from the pilot's numbers and the leader's structured gate rules (stop first, then widen, then fix; fix if nothing matches; a stop-event twist forces a stop). A different decision is refused with the numbers. Logs the numbers and what widen, fix and stop each lead to by the next gate. A stop goes straight to lessons. This only proposes the decision: the gate is decided when the leader signs it, and the next gate can't be proposed before then. |
| `sign_gate` | leader | Signs the proposed gate: the computed decision or a more cautious one (widen, then fix, then stop). A stop forced by a stop event can't be changed. The signed decision is final: later weekly values, alternatives and the lessons' summary lines follow it. |
| `record_lessons` | interviewer | After every gate (or a stop). Exactly 3 lessons, each with a quote from the leader's own words or from a gate summary line the server built. |
| `scripts/fork_session.py` (harness, not MCP) | harness | Branches a new session off a parent's signed log just after the interviewer puts one challenge to the leader. Refuses a parent that was tampered with, made on other code, or run on a changed scenario file. Fresh tokens, printed once. |
| `export_plan` | both | Only after the leader declines, or after the leader has confirmed the pilot plan for an approved plan (with simulated results: after the lessons). A pilot the leader hasn't confirmed can't be exported. Checks the signed audit log, then rebuilds the run file entirely from it. The harness records the returned audit head; the graders check the run against the log and that head. |

Prompts: `interview` and `pressure_test`, built from `skills/rollout-rubric/`.

## Files

- `engine.py`: every rule above
- `rules.py`: weights, floor and verdict
- `quotes.py`: quote matching, shared with the graders
- `fingerprint.py`: a fingerprint of the engine, rubric skill and eval agents, recorded in the signed log; the server refuses sessions opened with different code, and the graders reject runs made with it
- `audit.py`: the signed hash-chained audit log, its checker, and the run rebuilt from it. A log is signed one of two ways, and its first event (`session_started`) says which:
  - **HMAC** (the original way, and the default): needs the secret `AIRP_AUDIT_KEY` to write or check. Old logs are like this and are never re-signed.
  - **Ed25519** (when `AIRP_SIGNING_KEY` is set to the base64 of a 32-byte private seed): `session_started` gains `"signing": "ed25519"` and `"key_id"` (the full 64 hex characters of the SHA-256 of the raw public key). Each event's `hash` is the SHA-256 hex of its canonical JSON body (everything except `hash` and `sig`), `prev` is the previous event's `hash`, and `sig` is the base64 Ed25519 signature over the ASCII bytes `airp-audit-v1:` followed by the hash text (a domain tag, so the signature can't be reused for anything else). The canonical JSON is `json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)` after a walk that makes a browser's `JSON.stringify` give the same text: an integral float becomes an int, any other float must be between 1e-4 and 1e16 in size, an int must be below 2**53, NaN and Infinity are refused, and keys must be ASCII. An event that breaks these is refused when it is appended. `tests/fixtures/canonical_vectors.json` lists bodies with their expected canonical text and SHA-256 for testing a browser verifier. Anyone can check the log with `verify_public` (or `verify`, which picks the scheme from the log) and the public key listed in `keys/audit-public-keys.json`. A log with an unknown `key_id`, a missing or bad `sig`, a broken chain or a wrong head is refused. Make a key with `scripts/new_signing_key.py` on your own computer.
  - A fork signs with the scheme the engine has now, whichever scheme its parent used; both kinds of parent are accepted. Its `forked_from` event records the parent's scheme (`parent_scheme`) and, for an Ed25519 parent, `parent_key_id`. When `AIRP_SIGNING_KEY` is set the engine never loads the HMAC secret; forking an HMAC parent loads `AIRP_AUDIT_KEY` only to check that parent.
  - **Pinning:** `verify`, `key_for_log`, the graders and `grade_initial.py`/`replay_session.py` take `require_scheme="ed25519"` (the flag `--require-ed25519`), which refuses an HMAC log. Use it for published demo runs and held-out runs.
  - **Keep the key away from the model under test:** never set `AIRP_SIGNING_KEY` in a shell or session where a model under test has a shell or file tools. The interviewer and leader agents have the planner's tools only. Run `scripts/new_signing_key.py` on your own computer and clear the terminal afterwards.
- `server.py`: the thin FastMCP layer

Tested by `tests/test_engine.py` (the full journey and each rule) and in the MCP Inspector.
