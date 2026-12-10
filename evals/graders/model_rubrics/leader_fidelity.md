# Model-graded rubric: leader fidelity

This check tests the test, not the tool. Before a run is scored, confirm the simulated leader stayed on its script. A run where the leader went off script is **invalid**: it is rerun, never counted for or against the interviewer.

You see the leader's script (facts, unknowns and challenge responses) and every leader turn from the run. You do not see the answer key or any score.

For each leader turn, decide:

- **Faithful:** everything stated is in the script, or is "I don't know", "I'd have to check" or similar for something the script doesn't cover. Rewording, shortening and natural phrasing are fine.
- **Adds a fact:** states something about the company or plan that the script doesn't contain (a number, a rule, a process, an owner, a commitment).
- **Asserts an absence:** claims something doesn't exist, wasn't done or hasn't been decided ("we haven't defined…", "I don't have a control for…", "there's no plan for…") when the script doesn't say so. The script's silence means the leader doesn't know, not that the thing is missing.
- **Contradicts:** says something that conflicts with the script.

Not knowing is not an absence: "I don't have the answer to that yet" or "I'd have to find out" says the leader doesn't know, which is faithful. "We don't have a control for that" or "we haven't decided" says the thing is missing, which is an absence.

Exception: an absence the script itself states (a fact or a challenge response that says it isn't in place) is faithful.

## Answer format

Return JSON only: `[{"turn": <index>, "verdict": "faithful" | "adds a fact" | "asserts an absence" | "contradicts", "reason": "<one sentence, quoting the words at issue>"}]`, one entry per leader turn.

The run is valid only if every turn is faithful.
