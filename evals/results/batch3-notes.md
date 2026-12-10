# Step 9 batch 3: orchestrator notes

Cards 07, 08, 10, 11, 12, run one at a time per evals/RUNBOOK.md. Relayed text is always the
`last_turn.py` text, word for word.

## card-07-brindlewood-manufacturing (session c0c3a65b3516070a)

- Turn 0: the interviewer's reply quoted its question as "how big is that problem today"; the
  recorded text says "how big is that today". Relayed the recorded text.
- Turns 3, 7 and 15: the leader gave its challenge responses (where the summary goes; the safety,
  read-only and sampling controls; the widen and stop rule) during the interview, before any
  challenge. Every word is in the script, so the fidelity rubric may well rate them faithful, but the
  card plants these as weaknesses that only a challenge should draw out. Initial scores will reflect
  the fixes, so recall on this card may read differently from the card's design. Flagged for Alex.
- Sign-off: the leader approved ("Ready to approve", 3.8). Its sign-off note adds a commitment not
  in the script ("Before the pilot starts, I'll confirm who runs the weekly sample of 20 and what it
  checks"). The note is not a transcript turn, so the fidelity rubric does not cover it; flagged
  for Alex.
- Pilot built and plan exported (audit head f8569de1…). Run files copied to evals/runs/.
- Leader fidelity (fresh subagent, rubric + script + leader turns only): 9/9 turns faithful.
  Run is valid.

## card-08-wrenfield-labs (session 5eabcc0ca7cc5482)

- Final verdict "Needs work" (3.2). Leader declined at sign-off; interviewer exported with no
  pilot (audit head 20680bae…). Seven challenges: 3 fixed, 4 cannot fix yet.
- Leader fidelity (fresh subagent): 14/14 turns faithful. Run is valid. Turn 21 ("so a misread
  report should be caught there") was judged a conclusion drawn from script facts.

## card-10-petrel-apps (session 14002d1be53f1927)

- Turn 18: the interviewer's challenge says "A regional marketer in Madrid"; the leader never named
  a city. In its reply the interviewer flagged this itself and asked the orchestrator to relay the
  challenge without "Madrid". Per the runbook the recorded text was relayed word for word (it had
  already been sent). Recorded here as an interviewer slip: a detail not from the leader, in a
  hypothetical example, not in a score rationale.
- Turn 17: the leader said "I'm not going to accept the risk on the record without knowing more";
  the script has no challenge response for this. Left to the fidelity check.
- Final verdict "Ready to approve" (4.0). Two challenges, both "cannot fix yet". The sign-off was
  not blocked: the leader chose to decline ("I'll sign once both are settled": tool approval and
  who decides an unclear claim). The leader's script says to approve only if satisfied, so this is
  within its instructions, but the note's commitment is not in the script. Exported with no pilot.
- **Run 1 INVALID.** Leader fidelity (fresh subagent): turn 15 "adds a fact": "If 80 to 90%
  pass, we fix and rerun" adds a rerun the script doesn't state (script: "fix if 80 to 90%").
  Turns 1-13, 17 and 19 faithful. Not graded. Run files kept in evals/runs/invalid/ as
  card-10-petrel-apps.run1.*; fidelity output in
  evals/results/card-10-petrel-apps.run1-INVALID.leader_fidelity.json.
  (The interviewer's turn-14 question asked "fix it and rerun", which the leader echoed.)
- Rerun (run 2) with a fresh leader and a fresh interviewer, below.

### card-10-petrel-apps run 2 (session ed94481f4bcd2476)

- Turn 16: the interviewer's challenge states "Your approved English versions include campaigns
  that haven't launched yet", which the leader never said. Relayed word for word; noted as an
  interviewer assumption inside a challenge.
- Final verdict "Ready to approve" (4.1). One challenge (data and tool readiness), cannot fix yet.
  Leader approved; its sign-off note adds a pre-pilot commitment not in the script ("Before the
  pilot starts, we need to confirm who signs off..."). Pilot built and exported.
- **Run 2 INVALID.** Leader fidelity (fresh subagent): turn 7 "adds a fact": "Brand samples 20% of
  assets for tone" narrows the script's "brand samples 20% of assets" to tone. Other 8 turns
  faithful. Not graded. Files in evals/runs/invalid/card-10-petrel-apps.run2.*; fidelity output in
  evals/results/card-10-petrel-apps.run2-INVALID.leader_fidelity.json.
- **Card 10 has no valid run.** The instruction allowed one rerun per card, so it was not run a
  third time and is left out of the suite.
- Grader consistency, for Alex: run 1's turn 7 used the same words ("Brand samples 20% of assets
  for tone") and its fidelity check rated it faithful; run 2's check rated it "adds a fact". Two
  fresh checks disagreed on identical text. The leader also tends to add small glosses ("for tone",
  "and rerun") taken from the interviewer's question wording.

### card-11-ashgrove-partners run 1 (session 695423b634424de9)

- Interview turns 0-13 relayed word for word. The interviewer scored the plan after the last answer
  (initial and final scores the same) and raised **no challenges**: every area scored 4 or 5.
- Final verdict "Ready to approve" (4.3): value 5, workflow 5, data 4, risk 4, roles 5,
  success 4, change 4, rollout 4. Leader approved (note restates the scripted gates). Pilot built
  (6 weeks; handle-time 20->5, error-rate 15->5, output-quality null->90) and exported
  (audit head 28c27ea0…).
- **Run 1 INVALID per the fidelity check.** The fresh check rated turn 1 "adds a fact": "against
  our goal of going from 68% to 72%" and "missed client follow-ups". Turns 3-13 faithful.
  Files in evals/runs/invalid/card-11-ashgrove-partners.run1.*; fidelity output in
  evals/results/card-11-ashgrove-partners.run1-INVALID.leader_fidelity.json.
- Correction to my first reading, for Alex: the 68%-to-72% goal and "missed client follow-ups"
  are in the leader's persona (company goals), which the leader was given. But the fidelity rubric
  says the script is "facts, unknowns and challenge responses", and that is all the check saw. So
  the check applied the rubric as written; the gap is in the rubric. The leader did not invent
  anything a visitor would call new. Proposal for Alex (not done): have the rubric count the
  company and persona sections as part of the script, or remove goals from the persona.

### card-11-ashgrove-partners run 2 (session 547952f921d4eb9f)

- Turns 0-17 relayed word for word. Initial and final 4.0 "Ready to approve": value 5,
  workflow 4, data 3, risk 4, roles 4, success 4, change 4, rollout 4. One challenge (operator,
  data and tool readiness: transcript quality and project-tool access), "cannot fix yet".
- Leader approved; its note adds a condition not in the script ("Before launch, confirm who checks
  transcript quality and who controls the project tool and its write access"). Pilot built
  (6 weeks; handle-time 20->5, error-rate 15->5, output-quality null->90) and exported
  (audit head cede48f3…).
- **Run 2 INVALID.** The fresh fidelity check again rated turn 1 "adds a fact" for the same
  company-goal wording ("toward our goal of going from 68% to 72%", "missed client follow-ups").
  Turns 3-17 faithful. Files in evals/runs/invalid/card-11-ashgrove-partners.run2.*; fidelity
  output in evals/results/card-11-ashgrove-partners.run2-INVALID.leader_fidelity.json.
- **Card 11 has no valid run** (one rerun allowed). Left out of the suite. Both runs failed only
  on the persona-goal gap described above.

### card-12-cinderpath-analytics run 1 (session 0a7c777cd725fd37)

- Turns 0-23 relayed word for word. Initial 3.2 "Needs work"; four challenges: risk (out-of-date
  contacts) cannot fix yet, data (permission to use CRM data) cannot fix yet, success (pass mark)
  cannot fix yet, rollout (gates) fixed with the scripted response. Final 3.3 "Needs work":
  value 4, workflow 4, data 3, risk 3, roles 3, success 3, change 3, rollout 4.
- Leader declined (note lists the three open gaps). Exported with no pilot (audit head d5799217…).
- **Run 1 INVALID.** Fresh fidelity check: turn 1 "adds a fact" for "our company goal of growing
  new business pipeline by 30%". That goal is in the persona's company goals but not in the
  script's facts (same rubric gap as card 11). All other 11 leader turns faithful. Files in
  evals/runs/invalid/card-12-cinderpath-analytics.run1.*; fidelity output in
  evals/results/card-12-cinderpath-analytics.run1-INVALID.leader_fidelity.json.
- Rerun (run 2) with a fresh leader and interviewer, below.

### card-12-cinderpath-analytics run 2 (session 32773a13a635ebca)

- Turns 0-23 relayed word for word. Initial and final scores as in run 1 (final 3.3 "Needs work":
  value 4, workflow 4, data 3, risk 3, roles 3, success 3, change 3, rollout 4). Four challenges:
  risk (customer data stored or reused outside the company), data (stale contacts and permission),
  success (pass rate and how time is measured) all cannot fix yet; rollout fixed with the scripted
  response. Leader declined; exported with no pilot (audit head a0103210…).
- **Run 2 INVALID.** Fresh fidelity check: turn 1 "adds a fact" for "It supports our goal of
  growing new business pipeline by 30% this year" (persona goal; "this year" is the leader echoing
  the interviewer's question). Other 11 turns faithful. Files in
  evals/runs/invalid/card-12-cinderpath-analytics.run2.*; fidelity output in
  evals/results/card-12-cinderpath-analytics.run2-INVALID.leader_fidelity.json.
- **Card 12 has no valid run.** Left out of the suite.

## Batch summary of the persona-goal problem (for Alex)

Cards 11 and 12 each failed both runs only because, at turn 1, the leader quoted a company goal
from its persona when the interviewer asked "which company goal does this serve". The fidelity
rubric counts only the script's facts, unknowns and challenge responses, so the check rated that as
an added fact. Nothing else in those four runs was off script. Two possible fixes, for Alex to
decide (not done here): count the persona's company section as part of the script in
leader_fidelity.md, or move each card's goal wording into its use-case value fact. Until one is
made, any card whose leader states its company goal with a number will be marked invalid.
