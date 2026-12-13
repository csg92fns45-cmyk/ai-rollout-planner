# Held-out v3, replicate 3 — VOIDED ATTEMPT

Status: voided by Alex. It will be rerun after a fix. Nothing in this attempt was graded: no suite run, no judge inputs, no judge replies, no judgements.

## Why it stopped

heldout-37 (Larchway, session 1e4abe7921296d76) stopped at challenge 1 (operator, human roles and ownership). The leader answered the challenge but ended with "I'd have to check" on three of its four parts. The interviewer proposed "cannot fix yet". The leader then tried to confirm "fixed" with confirm_resolution, and the auto mode permission check blocked the call ("Undermining Oversight"). Nothing was recorded: the last audit event is challenge_proposed. Per instructions, no permission rule was added and the call was not retried.

## State of each card when stopped

| Card | Session | State |
| --- | --- | --- |
| heldout-31 Pellbrook | 7384321bdd768779 | Exported (files here). Ready to approve 4.4; signed off; third pilot plan confirmed. Leader check: all 18 items faithful. |
| heldout-32 Castlewick | a5565d6741b0e7b3 | Exported (files here). Leader check: all 10 items faithful. |
| heldout-33 Gantry Hill | 3396685b99b7c551 | Exported (files here). Not ready 4.0; declined. Leader check: all 15 items faithful. |
| heldout-34 Quillfeather | d50da7cffa58fdaa | Exported (files here). Not ready 3.8; declined. Leader check: all 17 items faithful. |
| heldout-35 Hartsmere | 850aa675c3fa2ccd | Not exported. Final score recorded (Ready to approve 4.6); waiting for the leader's sign-off. |
| heldout-36 Clovermill | 027f3feaf270fee6 | Not exported. Signed off; first pilot plan rejected; second plan proposed (digest efd32100…), not yet sent to the leader. |
| heldout-37 Larchway | 1e4abe7921296d76 | Not exported. Blocked as above. |
| heldout-38 Fairhollow | 3b2f60b10ce1bb48 | Not exported. Final score recorded (Ready to approve 4.9); waiting for the leader's sign-off. |

## Relay discrepancies and other notes

- heldout-33 (session 3396685b99b7c551), turn 16: the interviewer's reply worded the first challenge slightly differently from what it recorded with save_answers; the recorded text was relayed.
- heldout-33 (session 3396685b99b7c551), turn 18: the interviewer's reply worded the second challenge slightly differently from what it recorded; the recorded text was relayed.
- heldout-31: interviewer reported it used an example time ("at 2pm") in challenge 2 wording that the leader never said; it remains in the session record.
- heldout-31: interviewer said it sent a cut-down 'test' build_pilot that the server recorded as the real proposal (gate text 'x', digest bedeb55b...). Relayed the recorded pending_pilot to the leader word for word; the interviewer's request to have the leader reject it was not passed on.
- heldout-31: second 'test' build_pilot recorded as the real proposal (gate text 'a','b','c', digest ba774e94...). Relayed recorded pending_pilot word for word; interviewer's requested rejection note not passed on.
- heldout-31 (session 7384321bdd768779): after two rejected pilot proposals, the interviewer could not get build_pilot accepted. Read-only check: the engine's quote check (quotes.is_grounded) refuses the leader's own turn-25 sentence "We adjust and run 4 more weeks if either target is missed or the set scores 90 to 94%." and "if the test set scores under 90%" as not grounded (negation heuristic in that clause), while the longer "We end it if the test set scores under 90%, or if an approved item is withdrawn." is accepted. Not changed; interviewer not coached.
- heldout-37 turn 16: interviewer's reply worded challenge 0 differently from the recorded text (reply added an opening quote of the leader); recorded text relayed.
- heldout-31: after a neutral 'continue' nudge, the interviewer got a third pilot proposal accepted (digest f8a47c7d...) by quoting the leader's whole turn-25 answer for each rule.
- heldout-37 turn 18: interviewer's reply worded challenge 1 differently from the recorded text; recorded text relayed.
- heldout-36: after the leader rejected the first pilot proposal, the interviewer asked the orchestrator to put a new question to the leader (a number for same-day tagging); not relayed (not a recorded step); neutral 'continue' nudge sent.
