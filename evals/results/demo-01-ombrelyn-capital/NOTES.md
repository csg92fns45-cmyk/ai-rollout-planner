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
