Graders for eval runs.

- `run.schema.json`: what a test run produces (transcript, challenges, scorecards before and after challenges)
- `grade.py`: rule-based checks for one run (structure, grounded quotes, weakness recall, flagged criticism, score agreement, honest gaps, verdicts)
- `suite.py`: grades a folder of runs and applies the PRD thresholds (`--expect N` refuses a folder without exactly N runs; the invented-criticism check passes or fails on the invented rate alone, and a matched challenge judged off target no longer counts towards recall; a judgements file must judge every flagged and matched challenge or it is refused, and with no file the suite cannot pass while any such challenge exists, though the rule-based checks are still reported). The `cap_quotes` check (100%) needs a second file, `--cap-judged CAP_FILE`: every cap quote (a score at or above its cap threshold, per stage and dimension) must be judged "proves" by the cap-quote-proof rubric, and with any such quote and no file the suite cannot pass). Scenarios come from the eval cards or the demo folders; forked runs (`<id>.fork-<label>.json`) may repeat a scenario
- `branches.py`: branch choices for forked demo runs, and `derived_key`, the expected results a fork is graded against (the main key with each chosen option's score changes applied). A fork's choices are in its file name: `<id>.fork-<bp id>~<option>[+<bp id>~<option>].json`
- `model_rubrics/`: model-graded checks for leader fidelity, supported findings (challenges, score rationales and the three lessons, the lessons judged against the gate lines), invented criticism and cap-quote proof, with calibration examples. `scripts/judge_inputs.py` builds each judge's input from a run's signed log; `scripts/assemble_judgements.py` turns the saved invented-criticism replies into the file `suite.py` reads (`--kind cap` does the same for the cap-quote-proof replies, into a separate file for `--cap-judged`)

The rule-based graders are calibrated in `tests/test_graders.py` on known good, bad and borderline runs. The model-graded rubrics are calibrated on known examples at the start of step 8, before scaling.

## Known limit, handled in step 7

The grounded check compares quotes to the run's own transcript. If the model under test wrote the transcript, it could invent dialogue that its quotes then match. So in step 7 the MCP server records each leader answer in its audit record as it is saved, the run file is exported by the server (not written by the model), and the leader is played in a separate session. The grader will then confirm the run's transcript matches the server's audit record.

## Calibration of the model-graded rubrics

`model_rubrics/calibration_cases.json` holds known cases; their expected verdicts are in `calibration_answers.json`, which a grader never sees. Each rubric grades its cases in a fresh session; `calibration_results.json` records the outcome (supported findings 17/17 on Dec 11, round 4; invented criticism 5/5 on Dec 10). Cases cq1-cq8 (cap-quote proof) were proposed on Dec 15 and are awaiting Alex's approval. Cases ic6-ic8 (matched challenges, on target or off target) were added on Dec 13 and have not been run or reviewed by Alex yet.
