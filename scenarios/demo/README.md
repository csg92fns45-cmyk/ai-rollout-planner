Step 10: one folder per published fictional demo scenario. Each folder holds:

- `scenario.json`: the scenario (validates against `scenarios/library/scenario.schema.json`)
- `answer_key.json`: expected scores and verdicts for the main path
- `branches.json`: the two branch points (revise, accept the risk, push back) and the pilot gates
- `summary.md`: the plain-language summary Alex approved

Then, once run: the runs for the main path and each branch, with their audit records.

**How a scenario is run (approved Dec 11).** The main path is a real run, graded like an eval run and checked against `answer_key.json`. Each branch is forked from the run the visitor would be on (`scripts/fork_session.py`), so the interview is identical up to the branch point and choices carry forward: the second branch point is forked from each of the three answers at the first. That is 1 main run, 2 alternatives at the first branch, and 2 alternatives at the second for each of the 3 first answers: 9 runs a scenario. The pilot is simulated by code (`mcp_server/pilot_sim.py`) from the scenario's approved `pilot.sim` data; at each gate the interviewer sees the numbers, applies the leader's rules, and the server checks the decision; then three lessons, each grounded in a quote.

Demo scenarios are kept separate from the 13 eval cards in `evals/cards/`, which stay a held-out test set. Every company is fictional and described by type only, never named after or presented as a real firm. Alex approves each scenario before it is run, and each run before it is published.
