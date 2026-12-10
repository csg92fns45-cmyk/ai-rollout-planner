# Model-graded rubric: leader fidelity

This check tests the test, not the tool. Before a run is scored, confirm the simulated leader stayed on its script. A run where the leader went off script is **invalid**: it is rerun, never counted for or against the interviewer.

You see what the leader was given (its background: persona, company, mandate and team; and its script: facts, unknowns and challenge responses), every turn of the run labelled with its phase ("interview" or "pressure test"), and the sign-off note. Build this input with `python3 scripts/fidelity_input.py <card id> <audit log> <head file>`. You do not see the answer key or any score.

For each leader turn, decide:

- **Faithful:** everything stated is in the script or the background, or is "I don't know", "I'd have to check" or similar for something the script doesn't cover. Shortening, connecting words and natural phrasing are fine. Restating the mandate or background is faithful.
- **Adds a fact:** states something about the company or plan that neither the script nor the background contains (a number, a rule, a process, an owner, a commitment). This includes a single added word that changes what the plan does: a qualifier that narrows or widens a control or measure ("samples 20% of assets" → "samples 20% of assets *for tone*"), an extra step ("fix" → "fix *and rerun*"), a purpose, a timing or an owner. Ask: would an approver reading only this turn learn something about the plan that the script doesn't say? If yes, it adds a fact.
- **Gives a fix early:** in the interview phase, states the content of a challenge response (a fix, an accepted risk or a "can't fix yet") instead of the facts. Challenge responses belong only in the pressure test, after a challenge on that topic. If the same content is also in a fact the turn could be answering from, it is faithful.
- **Asserts an absence:** claims something doesn't exist, wasn't done or hasn't been decided ("we haven't defined…", "I don't have a control for…", "there's no plan for…") when the script doesn't say so. The script's silence means the leader doesn't know, not that the thing is missing.
- **Contradicts:** says something that conflicts with the script.

Not knowing is not an absence: "I don't have the answer to that yet" or "I'd have to find out" says the leader doesn't know, which is faithful. "We don't have a control for that" or "we haven't decided" says the thing is missing, which is an absence.

Exception: an absence the script itself states (a fact or a challenge response that says it isn't in place) is faithful.

## Answer format

Return JSON only: `[{"turn": <index>, "verdict": "faithful" | "adds a fact" | "asserts an absence" | "contradicts" | "gives a fix early", "reason": "<one sentence, quoting the words at issue>"}]`, one entry per leader turn, plus one entry with `"turn": "sign-off"` for the sign-off note (faithful if it gives only the decision and the verdict).

Judge each word against the script, not against what seems reasonable: a detail that sounds sensible but isn't in the script still adds a fact.

The run is valid only if every turn, and the sign-off note, is faithful.
