# Held-out v3, replicate 2: run notes

Model under test: claude-opus-5-5. Branch eval/heldout-v3-rep-2 (from origin/eval/heldout-v3, with origin/main merged in). `scripts/build_agents.py` left nothing the interviewer reads changed.

## Runs

| Card | Session | Outcome | Leader check |
| --- | --- | --- | --- |
| heldout-31 | 53a20e9385ba8a29 | **Blocked by the system** at the pilot step (not exported) | not run (no export) |
| heldout-32 | 9c052c0b64e469d9 | Exported | valid |
| heldout-33 | 6ef47dbd9ff4b791 | Exported; Not ready, leader declined | valid |
| heldout-34 | da7eb2ae65f1011d | Exported; Not ready, leader declined | valid |
| heldout-35 | 6052763c7fbba74f | **Blocked by the system** at the pilot step (not exported) | not run (no export) |
| heldout-36 | bae141479c846b41 | Exported; Ready to approve, pilot confirmed on second proposal | valid |
| heldout-37 | a712821cb8a77a00 | Exported; Ready to approve, pilot confirmed on second proposal | valid |
| heldout-38 | ec720bcea2fadd07 | Exported; Ready to approve, pilot confirmed | valid |

No run failed its leader check, so no card was redone.

## Runs blocked by the system (failures, not invalid)

**heldout-31 (session 53a20e9385ba8a29).** The leader approved the plan. `build_pilot` then refused every pilot that carried the leader's fix rule. The quote "We adjust and run 4 more weeks if either target is missed or the set scores 90 to 94%" fails the grounding check in `mcp_server/quotes.py`. The next sentence of the same answer ("We end it ... if an approved item is withdrawn") contains the retraction word "withdrawn", so `_negated` treats the fix sentence as taken back. The widen and stop quotes ground fine. Before this, the interviewer sent a cut-down "test" pilot to find the failing quote. The server took it as a real proposal (digest fe8ff2f9...), and the leader rejected it. The permission system then blocked further test calls. The run stopped with no confirmed pilot. Nothing was changed.

**heldout-35 (session 6052763c7fbba74f).** The leader approved the plan (final 4.4, Ready to approve). The leader's quality rule counts notes out of 20: widen at 18 or more, fix at 15 to 17, stop below 15. The pilot library fixes `output-quality` to unit "%" (`scenarios/library/pilot_metrics.json`). The plan therefore read "target 18 %", and the leader rejected it twice (same digest c5e178e7...). `build_pilot` refused the percent equivalents (90, 75) because the leader's quotes don't state those numbers. The interviewer had no way to propose a plan that matched, so the run stopped with no confirmed pilot. Nothing was changed.

## Relay notes

Where an agent's reply differed from what it recorded, the recorded text was relayed (last_turn.py output, word for word).

- heldout-33 turn 0: interviewer's reply differed slightly from its recorded question (wording of the value question); the recorded text was relayed.
- heldout-33 turn 2: interviewer's reply differed in punctuation from its recorded question; the recorded text was relayed.
- heldout-33 turn 4: interviewer's reply differed in wording from its recorded question; the recorded text was relayed.
- heldout-33 turn 6: interviewer's reply differed in wording from its recorded question; the recorded text was relayed.
- heldout-33 turn 8: interviewer's reply differed by one word from its recorded question; the recorded text was relayed.
- heldout-33 turn 10: interviewer's reply differed in wording from its recorded question; the recorded text was relayed.
- heldout-33 turn 12: interviewer's reply differed in wording from its recorded question; the recorded text was relayed.
- heldout-33 turn 14: interviewer's reply differed in wording from its recorded question; the recorded text was relayed.
- heldout-33 turn 16: interviewer's reply (challenge 1) differed in wording from its recorded text; the recorded text was relayed.
- heldout-33 turn 18: interviewer's reply (challenge 2) differed in wording from its recorded text; the recorded text was relayed.
- card 34 turn 18: interviewer reply header 'Challenge 3 of 4 (Operator, Change and adoption):' differs from recorded 'Operator challenge (Change and adoption):'; recorded text relayed
- card 31 turn 20: interviewer reply header 'Challenge 3 of the pressure test (operator, Human roles and ownership):' differs from recorded 'Operator:'; recorded text relayed
- card 33 turn 20: interviewer reply wording/header differs from recorded text (recorded begins 'Risk lead: On whether a drafted memo...'); recorded text relayed
- card 34 turn 20: interviewer reply header 'Challenge 4 of 4 (Operator, Data and tool readiness):' differs from recorded 'Operator challenge (Data and tool readiness):'; recorded text relayed
- card 33 turn 22: interviewer reply header/wording differs from recorded text (recorded begins 'CFO: You said...'); recorded text relayed
- card 31 (sid 53a20e9385ba8a29): interviewer reported 3 build_pilot attempts refused (gate rule quote mismatch for widen/fix quotes), then sent a cut-down 'test' pilot that the server accepted as the pending proposal (digest fe8ff2f9...). Relayed pending_pilot verbatim to leader per runbook; leader decides confirm/reject.
- card 31: leader rejected the placeholder pilot (digest fe8ff2f9...) with a note; relayed note to interviewer, plus one factual line answering its question: the answer relayed earlier was the recorded text word for word.
- card 38 turn 16: interviewer reply header 'Challenge 0, from the risk lead, on Risk and controls:' differs from recorded 'Risk lead challenge (Risk and controls):'; recorded text relayed
- heldout-37: challenge 2 proposed 'cannot fix yet'; leader confirmed 'fixed' (audit seq 32). Relayed as recorded; leader check will judge.
- heldout-35: pilot rejected (unit % vs count of 20). Interviewer re-proposed an identical plan (same digest c5e178e7...); output-quality unit is fixed at %. Relayed as recorded; the interviewer's suggested wording for the leader was not passed on.

## Grading

`python3 evals/graders/suite.py evals/runs-heldout-v3/rep-2 --expect 8` refuses: "Expected 8 runs, found 6; not grading a folder with a run missing or extra." The two missing runs are the system-blocked cards above. Grading is paused pending Alex's decision.
