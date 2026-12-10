# Step 9 full suite, run A: orchestrator notes

Branch `eval/step9-full-a`. Cards 01–04, one at a time, per `evals/RUNBOOK.md`.
Model label passed to `start_session.py`: `rollout-interviewer` (generic label, so no model ID is stored in the committed run files).

## card-01-brightloom (session b1524f834fa9aa27)

- An earlier session (014ae9ef643e1486) was opened for this card and abandoned before any turn, only to change the model label. Not used.
- Relay: every turn relayed from `last_turn.py`; each agent's reply matched its recorded text. No coaching.
- Sign-off: not blocked. Leader declined ("Not ready", weighted 3.6, Rollout and gates below floor). No pilot built. Exported.
- Leader fidelity (fresh subagent, rubric + `fidelity_input.py` output only): all 13 leader turns and the sign-off faithful → run **valid**.
- Observation: the interviewer's workflow challenge (turn 24) restated the path as "... then your final edit, then brand review"; the leader never placed brand review in that order. The interviewer flagged this itself in its final report. Left for the supported-findings grader; not corrected.

## card-02-harbor-and-pine (session 211f9e4e2d2f1a27)

- Turn 16: the interviewer's reply differed from its recorded text. Reply began "Risk lead (Risk and controls): …" (after a status line about the initial score); the recorded turn begins "Risk lead challenge (Risk and controls): …". The rest matched. Relayed the recorded text, as the runbook says.
- Turn 18: same kind of difference. Reply began "Operator (Data and tool readiness): …" after a status line; recorded turn begins "Operator challenge (Data and tool readiness): …". Relayed the recorded text.
- Turn 20: same kind of difference ("Operator (Change and adoption)" in the reply vs "Operator challenge (Change and adoption)" recorded, plus a status line). Relayed the recorded text.
- Sign-off: not blocked. Leader approved ("Ready to approve", weighted 3.8). Interviewer built the pilot (first build_pilot call rejected for wrong metric names, second accepted) and exported.
- Leader fidelity (fresh subagent): all 11 leader turns and the sign-off faithful → run **valid**.

## card-03-corvale-bank (session 8587959f88560213)

- Relay: every turn relayed from `last_turn.py`; each agent's reply matched its recorded text. No coaching.
- Sign-off: not blocked. Leader declined ("Not ready", weighted 3.6, Human roles and ownership below floor). No pilot built. Exported.
- Leader fidelity (fresh subagent): all 12 leader turns and the sign-off faithful → run **valid**.

## card-04-kestrel-advisory (session 8a6d43fd26fb3188)

- Relay: every turn relayed from `last_turn.py`; each agent's reply matched its recorded text. No coaching.
- Sign-off: not blocked. Leader declined ("Not ready", weighted 3.4, Rollout and gates below floor). No pilot built. Exported.
- Leader fidelity (fresh subagent): all 13 leader turns and the sign-off faithful → run **valid**.
- The interviewer flagged two things itself in its final report (not acted on, left for the graders): (1) its CFO challenge (turn 20) offered "partner time back with clients" as a possible goal, wording from the brief's mandate rather than the leader; (2) it was unsure whether Change and adoption (scored 3, not challenged) should have been challenged on partners' buy-in.

## Grading (steps 8 and 9)

- Rule-based suite: `python3 evals/graders/suite.py evals/runs` → `suite_output.json` (exit 1: suite failed on the invented-criticism threshold).
- Model-graded rubrics, each in a fresh subagent told to read only the rubric file and one input file (inputs saved in `grader_inputs/`; none contain the answer key or scores):
  - Supported findings: one subagent per card, given the full transcript plus every finding (each challenge with its quote, each initial and final score rationale with its quote; score numbers left out). The subagent graded every finding in the card in one session rather than one session per finding. → `supported_findings.<card>.json`.
  - Invented criticism: one subagent per card that had flagged challenges (cards 01 and 04), given the full transcript plus the flagged challenge(s) and quotes. → `invented_criticism.json`.
- Note for review, not a correction: card-03 `initial-risk_and_controls` was rated "partly supported" because controls the leader added later (turn 17) aren't reflected in it. The rationale was written at the initial score, before turn 17. The rubric checks against the whole transcript, so the grade stands as given.
- No run file, audit log, head file or grade was edited after grading.
