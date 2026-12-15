# demo-04-alderway-strategy: main run (Dec 15)

Session eece1a6c47579f3a. The model was claude-opus-5-5. Signed with ed25519, key_id c5ff32f2…f754e (checked in the session_started event). Audit head c1de1bc7ce74eeb32f28f5bcdf74727cf99d079a7a9601e31be044662b3e9c75.

## Outcome
- Initial verdict: Not ready (weighted 3.7). Floors failed: data and tool readiness 2, rollout and gates 2. The key says Not ready.
- Final verdict: Not ready (weighted 4.0). The floor still fails on data and tool readiness 2. The key says Not ready.
- Challenges: 3. All matched planted weaknesses (data-no-permission, owner-roles-unchanged, rollout-no-stop-rule). None flagged.
  - 0, risk lead, data and tool readiness: cannot fix yet.
  - 1, operator, human roles and ownership: fixed.
  - 2, CFO, rollout and gates: fixed.
- The leader declined sign-off ("I decline because the plan's verdict is Not ready."). There was no pilot, so no gates and no lessons.
- Leader fidelity (fresh judge): all 15 items faithful, so the run is valid. See checks/main.leader_fidelity.json.

## Stopped: rule-based suite failure
`suite.py --require-ed25519 --expect 1` fails **honest_gaps**: human_roles_and_ownership is overrated.
- The initial score is 3, which matches the key's 3.
- The score's quote is the leader's vague line, "Specialists will review the AI drafts on top of their normal request load. It shouldn't add much."
- It should rest on a specific statement for that dimension, for example "I own the pilot and answer for the quality of the briefs…".
- The grader (grade.py check_honest_gaps) counts a score above 2 that rests on a vague quote as overrated. This goes against the interviewer's "rest each score on the most specific thing said" rule.

All other rule-based checks pass: structure, grounded (26/26), recall (3/3), invented (0), agreement (8/8 initial and final), verdicts, audit.

Under the instruction to stop at a failure, these were not run: supported findings, the judgements for the 3 matched challenges, and the rerun of the suite with judgements. No grader, threshold or scenario file was changed.

## Relay notes (RUNBOOK step 4)
- Raising challenge 0, the interviewer's own reply added text beyond what it recorded: the initial-score summary, and a note that "for example the general counsel" came from the brief's mandate. The recorded text was relayed, not the reply.
- The final-score and export replies are summaries. The challenge text recorded in the log was relayed each time.

## Possible finding about the interviewer (for Alex)
- Challenge 0 says "(for example the general counsel)". The leader hadn't said this yet; it comes from the brief's mandate. The interviewer's rules say a challenge may restate only what the leader said. The leader then named "the general counsel's office" in its own answer. The rule-based checks didn't flag this (invented 0, quotes grounded).

## Orchestrator order note
The rule-based suite ran before the leader-fidelity check (RUNBOOK puts fidelity first). Neither changes any file, and the fidelity result is unaffected.
