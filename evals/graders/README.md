Graders for eval runs.

- `run.schema.json`: what a test run produces (transcript, challenges, scorecards before and after challenges)
- `grade.py`: rule-based checks for one run (structure, grounded quotes, weakness recall, flagged criticism, score agreement, honest gaps, verdicts)
- `suite.py`: grades a folder of runs and applies the PRD thresholds. Scenarios come from the eval cards or the demo folders; forked runs (`<id>.fork-<label>.json`) may repeat a scenario
- `branches.py`: branch choices for forked demo runs, and `derived_key`, the expected results a fork is graded against (the main key with each chosen option's score changes applied). A fork's choices are in its file name: `<id>.fork-<bp id>~<option>[+<bp id>~<option>].json`
- `model_rubrics/`: model-graded checks for supported findings and invented criticism, with calibration examples

The rule-based graders are calibrated in `tests/test_graders.py` on known good, bad and borderline runs. The model-graded rubrics are calibrated on known examples at the start of step 8, before scaling.

## Known limit, handled in step 7

The grounded check compares quotes to the run's own transcript. If the model under test wrote the transcript, it could invent dialogue that its quotes then match. So in step 7 the MCP server records each leader answer in its audit record as it is saved, the run file is exported by the server (not written by the model), and the leader is played in a separate session. The grader will then confirm the run's transcript matches the server's audit record.

## Calibration of the model-graded rubrics

`model_rubrics/calibration_cases.json` holds known cases; their expected verdicts are in `calibration_answers.json`, which a grader never sees. Each rubric grades its cases in a fresh session; `calibration_results.json` records the outcome (supported findings 16/16 on Dec 11, round 3; invented criticism 5/5 on Dec 10).
