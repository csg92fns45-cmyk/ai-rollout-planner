Step 10: one folder per published fictional demo scenario. Each folder holds:

- `scenario.json`: the scenario (validates against `scenarios/library/scenario.schema.json`)
- `answer_key.json`: expected scores and verdicts for the main path
- `branches.json`: the two branch points (revise, accept the risk, push back) and the pilot gates
- `summary.md`: the plain-language summary Alex approved

Then, once run: the runs for the main path and each branch, with their audit records.

Demo scenarios are kept separate from the 13 eval cards in `evals/cards/`, which stay a held-out test set. Every company is fictional and described by type only, never named after or presented as a real firm. Alex approves each scenario before it is run, and each run before it is published.
