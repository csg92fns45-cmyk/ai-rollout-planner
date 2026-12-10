# Step 9 full run B: orchestrator notes

Cards 05, 06, 07, 08, run one at a time per evals/RUNBOOK.md on branch eval/step9-full-b.
Model name passed to start_session.py: claude-opus-5-5. Relayed text is always the `last_turn.py`
text, word for word. The leader got only `leader_brief.py` output plus the session id and token;
the interviewer got only the session id, its token and the brief from start_session.py.

## card-05-quillmark-insurance (session 13e4ffa0ed3d356a)

- Turns 0-15 (interview): each agent's reply matched its recorded text.
- Turn 16: the interviewer's reply put a status summary (initial scores, verdict, planned
  challenges) ahead of the challenge, and dropped the "CFO challenge (Success measures and evals):"
  prefix that the recorded text carries. Relayed the recorded text only.
- Turn 18: same pattern (status line before the challenge, prefix dropped). Relayed the recorded
  text. The challenge says "at your busiest time"; the leader said only that enrollment starts
  next month and that they need to get through it without overtime. Noted as a small interviewer
  inference inside a challenge.
- Turns 19-23: replies matched the recorded text apart from the interviewer's status lines.
- Initial score: 3.2, "Not ready" (floor: success measures 2, rollout 2). Four challenges: success
  measures (fixed), rollout (risk accepted), risk and controls (cannot fix yet: who runs the audit),
  human roles (fixed).
- Final score: 3.5, "Not ready" (floor: rollout 2). Sign-off asked in one sentence; the leader
  declined ("I'm declining because the plan is scored Not ready."). Sign-off was not blocked.
  No pilot. Exported; audit head 8d2f07ba…. Run files copied to evals/runs/.
- Leader fidelity (fresh subagent, rubric + fidelity_input.py output only): 12/12 leader turns and
  the sign-off faithful. **Run is valid.**

## card-06-tessellate-systems (session aa8f02c3e80c0865)

- Turns 0-15 (interview): each agent's reply matched its recorded text.
- Initial score (from the interviewer's reply; the run file is the record): 3.1, "Needs work".
- Turn 16: the interviewer's reply put a status summary ahead of the challenge and labelled it
  "Risk lead:" where the recorded text says "Risk lead (Data and tool readiness):". Relayed the
  recorded text only.
- Turns 18-22: same pattern (status line before each challenge, label without the dimension).
  Relayed the recorded text. Turn 18 says "you haven't yet confirmed you can use them for this",
  which restates turns 5 and 17.
- Four challenges: data (cannot fix yet), risk (cannot fix yet), human roles (cannot fix yet),
  change and adoption (fixed). The human-roles challenge asked about escalation (who reps go to);
  the leader did not use its scripted "who does the review and what drops off" response, so that
  fix never came out.
- Final score: 3.3, "Needs work", no floor failures. Leader declined ("I decline because the plan
  is scored "Needs work"."). Sign-off not blocked. No pilot. Exported; audit head 9725f63a….
- Leader fidelity (fresh subagent): 12/12 leader turns and the sign-off faithful. **Run is valid.**

## card-07-brindlewood-manufacturing (session adaffc5e23b00275)

- Turns 0-15 (interview): each agent's reply matched its recorded text. Unlike batch 3, the leader
  held back its challenge responses (handoff, controls, widen rule) during the interview.
- Initial score (from the interviewer's reply): 3.3, "Not ready" (floor: risk 2, rollout 2).
- Turn 16: interviewer reply had a status summary before the challenge; relayed the recorded text.
- Turns 17-21: replies matched the recorded text apart from the interviewer's status lines.
  Turn 18 says "When the summary flags a repeat fault"; the leader said only that AI will
  summarize the exceptions. Noted as a small interviewer assumption inside a challenge.
- Three challenges, all fixed: risk and controls, human roles (filed there; the leader answered
  with its workflow "where the summary goes" response), rollout and gates.
- Final score: 4.1, "Ready to approve". Leader approved ("I approve the plan, which is rated Ready
  to approve."). Sign-off not blocked. Pilot built (Dayton, 6 weeks; handle-time 45->15,
  cycle-time 1.5->0.5 days, output-quality null->95; no fix rule, the leader gave none).
  Exported; audit head 0a79063b….
- Leader fidelity (fresh subagent): 11/11 leader turns and the sign-off faithful. **Run is valid.**

## card-08-wrenfield-labs (session 5d345181a8286994)

- Turns 0-15 (interview): each agent's reply matched its recorded text.
- Initial score (from the interviewer's reply): 3.2, "Needs work", no floor failures.
- After the initial score the interviewer ended its turn with a summary and a list of planned
  challenges, without recording one. Nothing was relayed; I sent only "Please continue." (no
  content, no coaching) so it would start the pressure test.
- Five challenges: use-case value (fixed), change and adoption (cannot fix yet; the challenge
  asked about the analyst, not department heads, so the leader's scripted "department heads"
  response did not come out), data (fixed), success measures (cannot fix yet), workflow (fixed).
- Final score: 3.5, "Ready to approve", no floor failures. Leader approved ("I approve the plan,
  which is scored Ready to approve."). Sign-off not blocked.
- After signing off, the leader's own reply said two of its answers went beyond the script:
  turn 7 "until it passes the pilot" (script: "until it passes") and the "so" joining two facts in
  turn 13. Recorded here for the fidelity check; nothing was changed.
- Pilot built from the leader's words: 6 weeks, weekly briefing, leader and analyst only;
  cycle-time 6->2 hours, output-quality null->100 (measured in week 1); widen / fix / stop rules
  recorded; the executive usefulness rating was left out (no scale or pass mark). Exported;
  audit head 931410d3….
- Leader fidelity (fresh subagent): 13/13 leader turns and the sign-off faithful, including the two
  phrases the leader flagged itself (turn 7 "the pilot" only names what "it" refers to; turn 13
  "so" is a connecting word). **Run is valid.**

## Grading

- Suite run once on evals/runs (this branch holds only cards 05-08): FAIL on invented (18.8%) and
  honest gaps (75%). Saved as full-b-suite.json.
- Model rubrics: one fresh general-purpose subagent per card per rubric (7 in total). Each read
  only a bundle of the rubric, the run's full transcript and the findings to grade (challenge text
  or score rationale, plus its quote). No answer key, no card, no scores. Bundles were built from
  evals/runs/<card>.json. Outputs saved verbatim as <card>.supported_findings.json and
  <card>.invented_criticism.json (the latter only for cards 05, 07 and 08, which had a flagged
  challenge).
- No run file or grade was edited after grading. Summary in full-b-grading.md.
