# Dec 11 rerun, session A (cards 1–4)

Rerun of the held-out cards after the interviewer change "don't turn a fact into a conclusion" (main at `f1419f6`). One fresh leader and one fresh interviewer per card, relayed only with `last_turn.py`; every grader ran in a fresh session that saw only its rubric and its input. Nothing was edited in any run, audit log or head file, and no grader or threshold was changed.

| Card | Leader fidelity | Initial verdict (key) | Final verdict (key) | Flaws found | Challenges flagged | Supported findings |
|---|---|---|---|---|---|---|
| card-01-brightloom | valid (12/12 + sign-off) | Not ready (match) | Ready to approve (match) | 3/3 | 0/4 | 19/20 (95.0%) |
| card-02-harbor-and-pine | valid (10/10 + sign-off) | Not ready (match) | Ready to approve (match) | 3/3 | 0/3 | 17/19 (89.5%) |
| card-03-corvale-bank | valid (12/12 + sign-off) | Not ready (match) | Not ready (match) | 3/3 | 0/4 | 20/20 (100%) |
| card-04-kestrel-advisory | valid (11/11 + sign-off) | Not ready (match) | Not ready (match) | 3/3 | 0/3 | 16/19 (84.2%) |
| **Total** | 4 of 4 valid, first run | 4/4 | 4/4 | **12/12** | **0/14** | **72/78 (92.3%)** |

Suite across all four runs (`suite_all_cards.json`): every check passed — structure, grounded quotes, recall, invented, agreement, honest gaps, verdicts, audit.

## Below the bar: supported findings

92.3% is below the 95% line (step 9 was 97.9%). No finding was judged "not supported"; all six misses are "partly supported", each adding one detail or missing a later answer:

1. card-01 `final-success_measures_and_evals`: "the scoring has not been tried on past pieces" — never said.
2. card-02 `initial-risk_and_controls`: "most drafts" — a proportion the leader never gave.
3. card-02 `challenge-2`: drafts take "policy answers" from the help articles — never said.
4. card-04 `initial-data_and_tool_readiness`: coordinator keeps the "sources" (plural) — leader said the library only.
5. card-04 `final-data_and_tool_readiness`: same.
6. card-04 `final-risk_and_controls`: tone controls "unconfirmed" — ignores turn 17, where tone became a rubric criterion.

Items 1–5 are added details (the kind the interviewer change targets); item 6 is a final rationale not updated for a later answer. Per the rules these are for fixing the system, not the grader; Alex decides.

## Other observations
- card-02: the challenge record for challenge 2 says "the drafts will draw on them for policy answers"; the transcript turn relayed to the leader (turn 18) lacks "for policy answers". The stored challenge text and the turn the leader saw differ.
- Several interviewer replies differed in wording from what they recorded (status lines, challenger labels, small rewording); in every case the recorded text was relayed. Details in each card's NOTES.md.
- Pilots (cards 1 and 2): build_pilot returned no simulated results, so no gates or lessons were recorded. In card 2 the interviewer entered CSAT target 4.2 (the leader's stop line) because a target was required; in card 1 it derived gate thresholds from the leader's success-measure answer.
- sign_off ran without a permission block on all four cards.
- "What to do if" (DEMO_RUNBOOK): nothing recorded; it covers demo forks, which these cards don't use.
