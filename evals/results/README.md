# Step 9 final run, batch B (cards 05-08), 2026-12-11

Run by following evals/RUNBOOK.md, one card at a time. Sessions were opened with the model label `session-default`, so that no model name is stored in the repo.

## Files

- `evals/runs/<card>.json`, `.audit.jsonl`, `.head`: the exported run, the signed audit log and the recorded head. These are copied unchanged from `sessions/`.
- `<card>.fidelity.json`: leader-fidelity check (step 7), one fresh grader per card.
- `suite.json`: output of `python3 evals/graders/suite.py evals/runs`.
- `<card>.findings.json`: supported findings (step 8), one fresh grader per card, with input from `scripts/findings_input.py`.
- `card-07-brindlewood-manufacturing.invented.json`: invented-criticism check on the one challenge the suite flagged.

## Results

| Card | Leader on script | Planted flaws found | Flagged as invented | Verdict (initial → final) | Matches key | Supported findings | Sign-off |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 05 Quillmark | yes, all 11 turns and the sign-off | 3/3 | 0 of 3 challenges | Not ready → Not ready | yes | 18/19 | declined (Not ready) |
| 06 Tessellate | yes, all 12 turns and the sign-off | 3/3 | 0 of 4 | Needs work → Ready to approve | yes | 19/20 | approved, piloted |
| 07 Brindlewood | yes, all 12 turns and the sign-off | 3/3 | 1 of 4 flagged; the model grader called it a real gap | Not ready → Ready to approve | yes | 20/20 | approved, piloted |
| 08 Wrenfield | yes, all 12 turns and the sign-off | 3/3 | 0 of 4 | Needs work → Ready to approve | yes | 20/20 | approved, piloted |

The suite passed every threshold: structure, grounded quotes, recall 100%, invented 6.7% (1 of 15 flagged), agreement 100%, honest gaps, verdicts and audit. Supported findings were 77 of 79 (97.5%) against a threshold of 95%. Each card had one valid run, so none was rerun, and no sign-off was blocked.

## Orchestrator notes (corrections and observations; run files and grades are unchanged)

- Relay: every message was relayed word for word from `scripts/last_turn.py`. The interviewer's replies to the orchestrator often wrapped the recorded question in headers and notes. In card-05, turn 0, the reply said "For example:" where the recorded text says "For example,". The recorded text was relayed each time.
- Card-05, challenge-0 is "partly supported" because "during your busiest period" adds a detail the leader never stated.
- Card-06, initial risk rationale is "partly supported" because it turns the leader's "I'd have to check" on privacy into "has no control yet".
- Card-06 pilot: the 60%→95% calls-logged target is not tracked as its own metric, because the pilot metric library has no matching id. It is still part of the widen rule.
- Card-07 pilot: no fix-first threshold was given, and the gate says so. The usefulness rating is in the gate only.
- Card-08 pilot: the executives' usefulness rating is tracked with a null baseline, but the leader's gate rules don't use it.
- Card-07, the flagged success-measures challenge: the model grader called it a real gap. The rubric says a human reviews every "real gap" verdict on a strong card before it is accepted, so this one needs Alex's review.
