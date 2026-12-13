**Development set, not a held-out test (Dec 11).** These 13 cards were used repeatedly while the planner was built: several were edited after failures, and card-specific wording had leaked into the interviewer's instructions (removed Dec 11). They stay as a development and regression set. Known issue, left as is: card 12's key expects success measures to rise 3→4, which needs the interviewer to challenge a dimension nothing plants a flaw in; changing the key after seeing runs would be fitting the key to the results, so the new held-out set avoids the pattern instead.

**Dec 13 (approved by Alex).** The validator now needs a risk control beyond a person reviewing the output for a risk score of 3 or more. Facts that already named such a control were tagged `control_beyond_review`, with no wording changed, in 12 cards and all 6 demos. Card 12 names no such control, so its expected risk score is now 2 before and after, and its final verdict is Not ready; it no longer tests the approval line. In demo 1, one word of a fix changed ("last 90 days" to "past 90 days") so the fix doesn't repeat a fact.

Headline results come from a fresh held-out set written in a separate session and kept off main until it has been run; `python3 scripts/leakage_check.py` confirms a card shares no wording with what the interviewer reads.

Eval scenario cards (13) and, in answer_keys/, their answer keys. Each answer key is written in a separate session from the one being tested and approved by Alex.

- 8 weak cards: together they plant all 24 catalog weaknesses once
- 3 strong cards: nothing planted; any criticism that is not a genuine gap is a failure
- 2 borderline cards: sit exactly at the floor or the approval line

Check a card with `python3 scripts/validate_scenario.py evals/cards/<card>.json evals/cards/answer_keys/<card>.json`.
