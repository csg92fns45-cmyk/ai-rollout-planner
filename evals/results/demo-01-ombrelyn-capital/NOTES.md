# demo-01-ombrelyn-capital: demo run 1, v2 (Dec 11)

Branch `demo/run-01-bank-v2`, from `origin/main` at `cc4a091`. `AIRP_AUDIT_KEY` set (length check ok). Session model name recorded as "unspecified" (as in v1). The old `demo/run-01-bank` branch is untouched.

## Main run: STOPPED at sign-off (RUNBOOK step 5)

- Session `99f31d426dd41f08`. Fresh `rollout-interviewer` and fresh `rollout-leader` (brief from `leader_brief.py demo-01-ombrelyn-capital` only).
- Relay: every turn relayed from `last_turn.py`. Agent replies matched the recorded text. The one difference: the interviewer's replies showed the challenge label ("Risk lead challenge (...)") as a heading, while the recorded text has it as a prefix on the same line. The recorded text was relayed.
- Interview: 8 questions, 8 answers (turns 0-15).
- Initial score: Not ready, weighted 3.4 (data 2, risk 2, success measures 2, ownership 4, the other four 5). The key expects Not ready, 3.3.
- Challenges (all risk lead): 0 data_and_tool_readiness (turn 16), 1 risk_and_controls (turn 18), 2 success_measures_and_evals (turn 20). The leader gave the scripted fix to each, and the interviewer closed each as fixed.
- Final score: Ready to approve, weighted 4.7, no floor failures (data 5, risk 4, success measures 5, ownership 4, the other four 5). The key expects Ready to approve, 4.8. The difference is Risk and controls at 4: the interviewer kept open one gap it raised itself, one client's file showing up in another's brief. The interviewer first raised that risk as an example in its own question (turn 6). The leader never mentioned it and answered "I'd have to check", and again "I'd still have to check" at turn 19. Worth a look under invented criticism and supported findings once the run can be graded.
- Branch order seen: data-permission (challenge 0) raised before quality-test (challenge 2). This matches v1.
- **Sign-off blocked.** The leader called `sign_off` ("approve", note "I approve the plan, which is rated Ready to approve."). The auto-mode permission check blocked the call (reason given: "Destructive or Unwanted Actions"), even though `.claude/settings.json` allows `mcp__ai-rollout-planner__sign_off`. As RUNBOOK step 5 says, I stopped here. Nobody retried the call or looked for another way to approve. No pilot, no export, no head file.
- The signed log up to the final score (31 events, ending at `scored` final) is copied to `main.blocked/` for the record. It is not a run file and is not in `evals/runs-demo/`.

## Effect on the other 8 runs

All 8 forks start from the committed main run (`<id>.audit.jsonl` + `<id>.head`), which doesn't exist without an export. Every fork also ends in a `sign_off` (approve or decline), which is the same blocked call. So no fork was started.
