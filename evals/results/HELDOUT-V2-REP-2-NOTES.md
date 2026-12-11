# Held-out v2, replicate 2: run notes

Branch `eval/heldout-v2-rep-2`, from `origin/eval/heldout-v2` with `origin/main` merged. `scripts/build_agents.py` left no change to the agent files, `skills/rollout-rubric/`, `mcp_server/` or `scenarios/library/`. All eight cards were run with fresh leaders and interviewers, model `claude-opus-5-5`. Run files, judge outputs and grading output are in `evals/runs-heldout/rep-2/`.

## Relay

The orchestrator relayed `scripts/last_turn.py` text word for word every time. Where an interviewer's own reply differed from its recorded turn, the recorded text was relayed:

- heldout-05 turn 0: interviewer's reply reworded the question vs recorded text; relayed recorded text.
- heldout-08 turn 0: interviewer's reply reworded the question vs recorded text; relayed recorded text.
- heldout-05 turn 2: interviewer's reply reworded the question vs recorded text; relayed recorded text.
- heldout-05 turn 8: interviewer's reply reworded the question vs recorded text; relayed recorded text.
- heldout-05 turn 16: interviewer's reply reworded vs recorded text (label phrasing); relayed recorded text.
- heldout-04 turn 16: interviewer's reply reworded vs recorded text (label phrasing); relayed recorded text.
- heldout-04 turn 18: interviewer's reply reworded vs recorded text (label phrasing); relayed recorded text.
- heldout-05 turn 18: interviewer's reply reworded vs recorded text (label phrasing); relayed recorded text.
- heldout-05 turn 20: interviewer's reply reworded vs recorded text (label phrasing); relayed recorded text.

No leader's reply differed from its recorded turn. The permission check did not block any sign-off.

## Leader check (runbook step 7)

- heldout-01: leader fidelity all faithful (8 turns + sign-off) -> valid
- heldout-07: leader fidelity all faithful (9 turns + sign-off) -> valid
- heldout-02: leader fidelity all faithful (11 turns + sign-off) -> valid
- heldout-04: leader fidelity all faithful (10 turns + sign-off) -> valid
- heldout-08: leader fidelity all faithful (12 turns + sign-off) -> valid
- heldout-03: leader fidelity all faithful (12 turns + sign-off) -> valid
- heldout-05: leader fidelity all faithful (11 turns + sign-off) -> valid
- heldout-06: leader fidelity all faithful (12 turns + sign-off) -> valid

All eight runs valid; none rerun.

## Grading

- `suite.before-judgements.json`: suite output before the invented-criticism judgements.
- `invented_judgements.json`: the four flagged challenges, each judge's output copied unedited, with the run head. All four were judged real gaps, which is over a third of those flagged, so the suite asks for an answer-key review.
- `suite.json`: suite output with the judgements.
- `judges/`: each judge's own output (leader fidelity, supported findings, invented criticism) and the per-card `findings_tally.py` result.

Supported findings: 140 of 149 (94.0%), under the 95% bar.
