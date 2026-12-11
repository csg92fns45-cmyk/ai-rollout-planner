# demo-01-ombrelyn-capital: demo run 1 (Dec 11)

Branch `demo/run-01-bank`, from `main` at `cf48ccb`. Session model name recorded as "unspecified" (the start_session default).

## Main run: VALID, all checks pass

- Session `202daf91194d5396`. Head `e7ed0653…f75e`. Files in `evals/runs-demo/demo-01-ombrelyn-capital/`.
- Leader fidelity: 12 of 12 faithful (11 leader turns and the sign-off note). `main/leader_fidelity.json`.
- Relay: every agent reply matched the recorded text; the recorded text was relayed each time.
- Initial verdict: Not ready (weighted 3.3; data 2, risk 2, success measures 2; other scores 5, 5, 4, 4, 5). Key: Not ready. All 8 scores match the key exactly.
- Challenges (all risk lead): 0 data_and_tool_readiness, 1 risk_and_controls, 2 success_measures_and_evals; all three fixed.
- Final verdict: Ready to approve (weighted 4.8). Key: Ready to approve. All 8 scores match the key.
- Sign-off: approve.
- Pilot gates: week 4: fix (prep 31 min, heavy edits 24.1%, quality 92%; quality dip in week 3; server agreed). Week 8: widen (prep 26 min, edits 17%, quality 96%; near miss in week 6, caught before the meeting, not a stop event under the leader's rule; server agreed).
- Lessons: (1) decide what a near miss triggers before widening; (2) add the 95% supervision pass mark to the widen rule; (3) keep the middle "fix" band when widening.
- Supported findings: 19 of 19. `main/supported_findings.json`.
- Suite (`suite.json`): every check passes; recall 3/3, 0 challenges flagged as possibly invented, so no invented-criticism check was needed.
- Branch order: data-permission (challenge 0) was raised before quality-test (challenge 2), so branch point 1 = data-permission, branch point 2 = quality-test. Each matches its dimension and planted quote; no ambiguity.

## Harness bug worked around (not a run problem)

`scripts/fidelity_input.py` fails with `ModuleNotFoundError: No module named 'branches'`: it imports `branches` before `leader_brief` puts `evals/graders` on the path. Run with `PYTHONPATH=evals/graders`; no code was changed.

## BLOCKED: the forks cannot be run as the runbook describes

Fork `data-permission~accept_risk` (session `fd6a4d820dd118b2`, from the main run at challenge 0) was started as DEMO_RUNBOOK says: fresh leader with `--branch data-permission=accept_risk`, fresh interviewer told only the session, token, brief and "the leader has just been asked the open challenge; wait for the answer."

- The leader's recorded answer was exactly the accept_risk statement (turn 17). Good.
- The interviewer could not continue. None of its MCP tools returns the session's history, so a fresh interviewer has no transcript, no challenge id and no initial scores. It tried `resolve_challenge` with ids 1 and 2 (both refused, "unknown challenge"; nothing changed) and then stopped and asked for the challenge id and the transcript.
- The runbook allows the orchestrator to tell the forked interviewer nothing more, so giving it the id or transcript would be coaching. I stopped this fork and started no others. Its audit log (up to the leader's answer) is kept in `fork-data-permission~accept_risk.blocked/`; it is not in the runs folder because it never exported.
- This affects all 8 forks, so none was run.

Side note from that interviewer (not acted on): it said it would close an accept_risk answer on data permission as "cannot fix yet", not "risk accepted", because the rubric says a leader can't accept missing data permission. The score cap and verdict are the same either way.

Alex decides how to proceed. Options: (a) add an interviewer tool that returns the session's own transcript, challenges and scores (an engine change: new code fingerprint, so the main run has to be rerun before forking); or (b) amend the runbook so the orchestrator gives the forked interviewer the recorded transcript up to the cut and the open challenge id.

## Dec 11, second attempt (after `74a7a73`): BLOCKED again, by the container this time

Merged `origin/main` (`74a7a73`, `resume_brief.py` and the updated runbook) into `demo/run-01-bank`. Not one fork could be started, so none of the 8 was run.

- This is a new cloud container. The main run's signing key (`~/.config/ai-rollout-planner/audit_key`, made by `start_session.py` in the earlier container) and its session folder (`sessions/202daf91194d5396/`, gitignored) are not here. `AIRP_AUDIT_KEY` is not set. A search of the whole container found neither the key nor the session folder.
- `fork_session.py 202daf91194d5396 0 <main head> --choices data-permission~accept_risk` fails: "no signing key". The suite fails on the main run for the same reason.
- Making a new key would not help. `fork_session` loads the parent from `sessions/` and checks its log's signatures with the key, so a new key would fail the check, and rebuilding `sessions/` from the committed run files would mean the orchestrator writing a session's files, which the runbook forbids. `resume_brief.py` checks signatures too.
- Nothing was changed: no session opened, no key made, no run or log touched. The abandoned fork session `fd6a4d820dd118b2` was left alone.

Options for Alex:
(a) If the old key was saved somewhere, set it as `AIRP_AUDIT_KEY` in the environment. The parent's session folder would still be missing, so `fork_session` would also need to load the parent from the committed run files (a harness change); or
(b) rerun the main run in one container and do all 8 forks in that same container, before it is reclaimed. Then commit the key-independent outputs (runs, heads, grades) as before. The suite only checks signatures with the same key, so the grading has to happen in that container too, or the key has to be kept as an environment secret.
