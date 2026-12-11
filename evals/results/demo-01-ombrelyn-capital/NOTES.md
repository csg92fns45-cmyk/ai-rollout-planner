# demo-01-ombrelyn-capital: demo run 1, v2 (Dec 11)

Branch `demo/run-01-bank-v2`, from `origin/main` at `cc4a091`. `AIRP_AUDIT_KEY` set (length check ok). Session model name recorded as "unspecified" (as in v1). The old `demo/run-01-bank` branch is untouched.

## Main run, attempt 1: INVALID (leader fidelity), kept in `main-attempt1.invalid/`

- Session `99f31d426dd41f08`, head `59c69a9a…4de2`. Fresh interviewer and fresh leader.
- Relay: every turn relayed from `last_turn.py`. Agent replies matched the recorded text. The one difference: the interviewer's replies showed the challenge label ("Risk lead challenge (...)") as a heading, while the recorded text has it as a prefix on the same line. The recorded text was relayed.
- **Sign-off first blocked.** The leader's `sign_off` call was blocked by the auto-mode permission check ("Destructive or Unwanted Actions"), even though `.claude/settings.json` allows it. I stopped as RUNBOOK step 5 says and told Alex. Alex then approved the leader's sign_off calls (approve or decline) for all 9 demo-01 runs on this branch, and the same leader retried: approve, note "I approve the plan, which is rated Ready to approve."
- Initial score: Not ready, 3.4 (data 2, risk 2, success measures 2, ownership 4, others 5). Challenges 0 data, 1 risk, 2 success measures (all risk lead), all closed fixed. Final score: Ready to approve, 4.7 (risk 4, ownership 4, others 5). The interviewer held Risk and controls at 4 over a gap it had first raised itself, one client's file showing up in another's brief. The leader never mentioned it ("I'd have to check").
- Pilot: week 4 fix (prep 31 min, edits 24.1%, quality 92%; quality dip), week 8 widen (26 min, 17%, 96%; near miss caught before the meeting). The server agreed both times.
- **Leader fidelity: 11 of 12 faithful. Turn 13 "adds a fact":** the turn opens with "They asked for it, really." The script says only that meeting prep was the top complaint in the advisor survey, not that staff asked for AI briefs. Per RUNBOOK step 7 the run is invalid: it is not graded, nothing is forked from it, and the main run is rerun once with a fresh leader and interviewer. (`leader_fidelity.json`)
- Supported findings, run before the fidelity result came in: 19 of 19 (`supported_findings.json`). Not counted, because the run is invalid.
- The run files were moved here unchanged from `evals/runs-demo/`, so the suite doesn't grade them.

## Main run, attempt 2 (the one rerun RUNBOOK step 7 allows): INVALID, same turn, kept in `main-attempt2.invalid/`

- Session `b46b843194c7d242`, head `a3792d63…2677`. Fresh interviewer and fresh leader; same leader brief (byte-identical `leader_brief.py` output).
- Relay: recorded text relayed every time. Agent replies differed from the record in two places: before challenge 0 the interviewer's reply began "Thanks, that covers all eight areas. Before scoring the final plan, the approvers have three challenges. Here is the first." and the reply before each later challenge opened with a similar line. None of these lines is in the record, and none was relayed.
- Initial: Not ready, 3.4 (data 2, risk 2, success measures 2, ownership 4, others 5). Key: Not ready, 3.3.
- Challenges: 0 data_and_tool_readiness (risk lead), 1 risk_and_controls (risk lead), 2 success_measures_and_evals (raised as **CFO**; `branches.json` lists Risk lead for this branch point; matching is by dimension and quote, so this would not block forking). All three closed fixed. Order: data-permission before quality-test, as in attempt 1.
- Final: Ready to approve, 4.9 (ownership 4, all others 5). Key: Ready to approve, 4.8.
- Sign-off: approve, "Approved: the plan is rated Ready to approve." (allowed by Alex's go-ahead).
- Pilot: week 4 fix (31 min, 24.1%, 92%), week 8 widen (26 min, 17%, 96%; near miss caught before the meeting). The server agreed both times. Lessons: (1) decide what a near-miss triggers before widening; (2) quality was under 95% in weeks 1-6 but the gates never checked it, so add the pass mark to the widen rule; (3) the fix band was worth having.
- **Leader fidelity: 11 of 12. Turn 13 "adds a fact" again:** the leader opened with "They asked for it." (attempt 1: "They asked for it, really."). Both interviewers' adoption questions asked who asked for it ("did any of them ask for this?" / "Who asked for it"). Both leaders turned the script's "Meeting prep was the top complaint in this year's advisor survey" into a yes. This looks reproducible, a leader-side failure the interviewer's question sets off, not a one-off.
- Supported findings: 19 of 19 (not counted; the run is invalid).

## Result: BLOCKED, waiting for Alex

The main run is invalid after its one allowed rerun. DEMO_RUNBOOK: "If the main run is invalid … do not fork from it." All 8 forks start from the main run, so none was started. The suite was not run, because there is no valid run in `evals/runs-demo/demo-01-ombrelyn-capital/`. No grader, threshold, agent file or scenario file was changed.
