# Running a live eval

How to run one scenario card through the real system. The roles are kept apart on purpose: the **orchestrator** (your Claude Code session) holds both tokens and relays messages; the **interviewer** (the model under test) has only the planner's MCP tools; the **leader** has only `save_answers` and `sign_off` and knows only the card's script.

## Setup

Nothing to set by hand. Start Claude Code in the repo and approve the `ai-rollout-planner` MCP server from `.mcp.json`; its launcher installs the Python packages. Every session signs with the key in `AIRP_AUDIT_KEY`, set once in the cloud environment's environment variables, so runs can be checked from any later session; check it with `test ${#AIRP_AUDIT_KEY} -ge 32 && echo ok` before starting. Never print it, commit it or give it to an agent. (Without it, `start_session.py` makes a key file that lives only in that workspace and is lost with it.) If the rubric skill has changed, run `python3 scripts/build_agents.py` first.

Code versions are checked automatically: the server refuses to work on a session opened with different code, and the graders reject a run made with a different engine, rubric skill or agent files than the repo has. After any change to those, open a fresh Claude Code session so the server restarts with the new code.

## For each card

1. **Open the session (harness):** `python3 scripts/start_session.py <card id> <model name>`. Note the session id, both tokens and the brief.
2. **Start the leader:** spawn `rollout-leader` with its session id, leader token, and the persona and `leader_script` from `evals/cards/<card id>.json`, with every `covers` tag removed (`python3 scripts/leader_brief.py <card id>` prints it that way). Never give it the answer key.
3. **Start the interviewer:** spawn `rollout-interviewer` with its session id, interviewer token and the brief only. Never give it the card or the answer key.
4. **Relay:** after each agent replies, run `python3 scripts/last_turn.py <session id>` and pass on its `text` word for word: the interviewer's recorded question to the leader, the leader's recorded answer to the interviewer (continue each agent with SendMessage). Never pass on the agent's own reply instead, and never reword. If the agent's reply differs from what it recorded, note it in `evals/results/` and relay the recorded text. Continue until the interviewer has recorded the final score.
5. **Sign-off:** tell the leader the final verdict and ask it, in one plain sentence, to sign off. The project settings allow only the leader's `sign_off` tool to run without a prompt; if the permission check still blocks it, stop and record that in `evals/results/`, and don't look for another way to approve. If approved, ask the interviewer to build the pilot.
6. **Export:** the interviewer calls `export_plan`. Copy `sessions/<session id>/run.json` to `evals/runs/<card id>.json`, `sessions/<session id>/audit.jsonl` to `evals/runs/<card id>.audit.jsonl`, and write the returned `audit_head` to `evals/runs/<card id>.head`.
7. **Check the leader first:** build the input with `python3 scripts/fidelity_input.py <card id> evals/runs/<card id>.audit.jsonl evals/runs/<card id>.head` and give exactly that, with `evals/graders/model_rubrics/leader_fidelity.md`, to a fresh session. If any turn or the sign-off note is anything but faithful, the run is **invalid**: record that in `evals/results/`, don't grade it, and rerun the card once with a fresh leader and interviewer.
8. **Grade:** `python3 evals/graders/suite.py evals/runs`, then the two model-graded rubrics in `evals/graders/model_rubrics/`, each in a fresh session that never sees the answer key or any score:
   - **Supported findings:** build the input with `python3 scripts/findings_input.py evals/runs/<card id>.audit.jsonl evals/runs/<card id>.head` and give exactly that and the rubric to one fresh session per card. Each finding is judged against the transcript up to the moment it was made. The input also carries who the company and the leader are, from the interviewer's brief (not the mandate); the rubric says what that may support.
   - **Invented criticism:** for each challenge the suite flags, give the rubric the challenge, its quote and the full transcript.
9. **Share the results for review:** commit the three run files (they are gitignored, so use `git add -f`) and the grading output to a branch named `eval/<card id>`, push it, and report the verdicts. Don't merge to main; Alex reviews first.

The orchestrator must not edit the run, the audit log or the head file; the graders will catch it if anything changes.
