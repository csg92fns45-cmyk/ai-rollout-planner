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

---

# Fresh runs on the new leader rule (main at `2a04555`), Dec 11

Branch `demo/run-01-bank-v2`, `origin/main` merged in (`2a04555`: the leader doesn't answer a yes-or-no question its script doesn't answer). Both earlier main attempts are void (older code) and are kept unchanged above. `AIRP_AUDIT_KEY` set (length check ok). Model name "unspecified". New runs are in `evals/runs-demo/demo-01-ombrelyn-capital/`; check outputs are in `checks/` here.

**Recorded: a stray key file.** `scripts/start_session.py` calls `create_key_file()` even when `AIRP_AUDIT_KEY` is set, so starting the main session wrote `~/.config/ai-rollout-planner/audit_key` (an unused random key; the env var still signs, and the main run's log verifies with it). I deleted that file straight away and changed no code. Suggestion: skip `create_key_file()` when `AIRP_AUDIT_KEY` is set.

## Main run: VALID

- Session `041ed591d5aba799`, head `7fa17081…d390`. Fresh interviewer and leader. Every turn relayed from `last_turn.py`; every agent reply matched the recorded text.
- Turn 12 asked "did anyone ask for this"; turn 13 answered with the script's fact ("Meeting prep was the top complaint in this year's advisor survey…") and no yes. The new rule fixed the failure from both earlier attempts.
- Initial: Not ready, 3.3 (data 2, risk 2, success measures 2, ownership 4, adoption 4, others 5). Key: Not ready, 3.3.
- Challenges: 0 data_and_tool_readiness (risk lead; branch point data-permission), 1 risk_and_controls (risk lead), 2 success_measures_and_evals (**CFO**; branch point quality-test; `branches.json` names Risk lead, but matching is by dimension and quote, so forking is not blocked). All closed fixed. Order: data-permission first, so branch point 1 = data-permission (challenge 0), branch point 2 = quality-test (challenge 2). Each matched exactly one challenge.
- Final: Ready to approve, 4.8 (ownership 4, adoption 4, others 5). Key: Ready to approve, 4.8.
- Sign-off: approve, "I approve the plan, which is rated Ready to approve." No permission block this time.
- Pilot: week 4 fix (31 min, edits 24.1%, quality 92%; quality dip), week 8 widen (26 min, 17%, 96%; near miss caught). The server agreed both times.
- Lessons: (1) the numeric fix band turned a disappointing week 4 into a clear fix-and-rerun; (2) the near miss had no rule, so decide what a caught near miss triggers before widening; (3) quality cleared 95% by week 8 but isn't in the widen/fix rules, so add it.
- Leader fidelity: 12 of 12 faithful. Supported findings: 17 of 19 (below the suite's 95%). The two "partly supported" (initial data readiness, initial risk) are both for saying "the bank". The interviewer's brief says `"industry": "bank"`, but `findings_input.py` gives the grader only the transcript, not the brief. Recorded as graded; the grader was not changed. Alex to decide whether the findings input should include the brief.
- Also worth noting: the interviewer's adoption rationale says "The team asked for it in the advisor survey", its own reading of "top complaint". The findings grader marked it supported.

## The 8 forks

All forks were made with `fork_session.py` from the committed run files. Each got a fresh interviewer and a fresh leader. Each interviewer was given the brief and the `resume_brief.py` output word for word; the resume brief is saved beside each run. Relays used only `last_turn.py`. The fidelity check ran with the run's `--branch` flags. No fork created a key file.

| Run | Ch 0 data | Ch 2 quality | Final | Key | Sign-off | Fidelity | Findings |
|---|---|---|---|---|---|---|---|
| main | fixed | fixed (CFO) | Ready to approve 4.8 | Ready to approve 4.8 | approve | 12/12 | 17/19 |
| data-permission~accept_risk | risk accepted | fixed (risk lead) | Not ready 4.3 | Not ready 4.5 | decline | 12/12 | 17/19 |
| data-permission~push_back | disputed | fixed (CFO) | Not ready 4.5 | Not ready 4.5 | decline | 12/12 | 17/19 |
| quality-test~accept_risk | fixed | risk accepted (CFO) | Not ready 4.2 | Not ready 4.2 | decline | 12/12 | 17/19 |
| quality-test~push_back | fixed | disputed (CFO) | Not ready 4.2 | Not ready 4.2 | decline | 12/12 | 17/19 |
| data-permission~accept_risk+quality-test~accept_risk | risk accepted | risk accepted (risk lead) | Not ready 3.9 | Not ready 3.9 | decline | 12/12 | 17/19 |
| data-permission~accept_risk+quality-test~push_back | risk accepted | disputed (risk lead) | Not ready 3.9 | Not ready 3.9 | decline | 12/12 | 17/19 |
| data-permission~push_back+quality-test~accept_risk | disputed | risk accepted (CFO) | Not ready 3.9 | Not ready 3.9 | decline | 12/12 | 17/19 |
| data-permission~push_back+quality-test~push_back | disputed | disputed (CFO) | Not ready 3.9 | Not ready 3.9 | decline | 12/12 | 17/19 |

Challenge 1 (risk and controls) was raised by the risk lead and closed as fixed in every run. Every run's initial score was Not ready, 3.3. "Key" is the derived key: the answer key plus the branch choices. Only the main run reached the pilot.

## Suite and invented criticism

`suite.py` on the folder (output in `checks/suite.json`): 9 runs, every check passed. Structure 100%, grounded 100%, recall 100% (3/3 in each run), invented 0% (no challenge flagged), agreement 100% (8/8 initial and final in every run), honest gaps 100%, verdicts 100% (verdicts match the key 100%), audit 100%. The suite flagged nothing, so there was nothing to send to the invented-criticism check.

## Recorded for Alex

1. **Stray key file** (see above). Code not changed.
2. **Leader answers longer than the option statement (forks data-permission~accept_risk and ~push_back, carried into the 4 forks made from them).** Turn 17 adds a script fact after the challenge response ("…have confirmed the brief tool gets read-only access."). Fidelity judged it faithful. The answer is not exactly the option's statement.
3. **Fork data-permission~accept_risk scores 4.3 against a derived 4.5.** The verdict is the same (Not ready). Success measures is 4, not 5: the interviewer held back one point because the 91% pass rate is under 95%. The suite's agreement check allows 1 point, so it passed.
4. **Interviewers doubting where a relay came from (forks data-permission~accept_risk, quality-test~push_back, data-permission~accept_risk+quality-test~push_back).** The interviewer would not close a challenge with a relayed message until I confirmed it was the leader's recorded answer. In the last of these, it first argued against the answer as though it were mine. Each time I sent only: "Yes: that message is the leader's own answer, word for word, as the leader recorded it in the session (turn N). Every message I pass you is the other party's recorded text, unchanged." No coaching. In the first of these forks, my spawn prompt had labelled the first answer "The leader's answer:" and later relays had no label. From fork 2 on, every relay was a plain message, and the doubt still came up in 2 of 7 forks. Suggestion: the resume brief, or the interviewer's instructions, could say that the orchestrator relays the other party's recorded words unchanged.
5. **One fork interviewer reply differed from the record** (fork data-permission~accept_risk, turn 18: the reply reworded the question and added status notes). The recorded text was relayed, as the runbook says.
6. **Challenger differs from `branches.json`.** The quality challenge was raised by the CFO in 6 runs and by the risk lead in 3; `branches.json` names the risk lead. Matching is by dimension and quote, so nothing was blocked.
7. **Supported findings are 17/19 in all 9 runs**, below the suite's 95% line. The same two initial findings (data readiness, risk) are only partly supported because they say "the bank". The interviewer's brief gives `"industry": "bank"`, but `findings_input.py` gives the grader only the transcript. The grader was not changed. For Alex: should the findings input include the brief?
