# Held-out v3 rerun, replicate 1: notes

Runs folder for replicate 1 of the held-out v3 rerun (after the Dec 13 amendment). Each card had a fresh leader and a fresh interviewer.

## Sessions

| Card | Session id | Status |
|---|---|---|
| heldout-31-pellbrook-wealth | 395727857402b89d | Valid, leader check all faithful |
| heldout-32-castlewick-asset-management | 554dca671e856399 | Valid, leader check all faithful |
| heldout-33-gantry-hill-capital | ce001eadf050e188 | Valid, leader check all faithful |
| heldout-34-quillfeather-ventures | 475b723a114da428 | Valid, leader check all faithful |
| heldout-35-hartsmere-strategy | a45d09d1bef24f16 | **Blocked by the system** (failure, not invalid); no run file |
| heldout-36-clovermill-software (attempt 1) | aa3d99a1045b6252 | Invalid: leader check failed; moved to `invalid/heldout-36-attempt-1/` |
| heldout-36-clovermill-software (rerun) | ec600a3dedc9ab33 | Valid, leader check all faithful |
| heldout-37-larchway-software | 8bd73f470ec47e8f | Valid, leader check all faithful |
| heldout-38-fairhollow-mutual | 1f05732e84b25cdd | Valid, leader check all faithful |

## heldout-35: blocked by the system

Session a45d09d1bef24f16. A run blocked by the system: a failure, not invalid. Not rerun, on Alex's instruction.

Cause: the server's pilot metric library fixes output-quality's unit as percent, and the server accepts only rule thresholds the leader stated. The leader's rules count notes passing out of 20 sampled (widen at 18 or more, fix at 15 to 17, stop when "fewer than 15 pass"). As a percentage, "fewer than 15 pass" is 75%, a number the leader never said, so it could never be grounded; and the leader rejected thresholds of 18 / 17 / 15 shown with the unit "%", because 18 means 18 of 20 notes, not 18%.

What happened: final score Ready to approve (4.3, no floor failures); the leader signed off. The interviewer proposed a pilot with output-quality thresholds 18 / 17 / 15, each quoting the leader; the server dropped its "notes passing out of 20" unit and had already refused 75 as a number the leader never stated. The leader rejected the identical plan twice (digest af6d6161ee742dcfbb46a2b185bcd214cd0d6bcc4691366769c27997f7d6ffd7). The interviewer then reported it could not propose a plan matching the note. No pilot was confirmed, nothing was exported and there is no run.json. Not worked around. The partial audit log is kept in `blocked/heldout-35-hartsmere-strategy/` for review; the grading scripts read only top-level files, so it is not graded.

## heldout-36 attempt 1: invalid

Session aa3d99a1045b6252. The interviewer sent a stripped-down build_pilot to discover metric ids; the server recorded it as a real proposal (digest 4651c3f3…). It was relayed to the leader as-is, per the runbook, without steering. The leader rejected it; the interviewer proposed again. The leader then confirmed a second plan whose rules leave out same-day tagging, which contradicts its script, so the leader check failed on that pilot plan. The run was moved to `invalid/heldout-36-attempt-1/` and the card rerun once with fresh agents (session ec600a3dedc9ab33), which passed its leader check.

## API usage limit

An API usage limit (HTTP 429) cut off the agents for cards 35 to 38 mid-turn. None had recorded an action at the cut-off (checked against each audit log's tail). The same agents were resumed with their existing context after the limit reset; no fresh agents replaced them.

## Pilot rejections in valid runs

- heldout-31: pilot rejected once, then confirmed.
- heldout-36 rerun: pilot rejected once (same-day tagging missing from rules; a near-miss event added to stop), then confirmed.
- heldout-37: pilot rejected once (output-quality baseline left for week 1 although the script gives 55 of 60), then confirmed.

No held-out card has simulated pilot results, so no gates were recorded or signed.

## Grading: 7 of 8

This replicate is graded on 7 of its 8 cards (heldout-35 blocked, above), on Alex's instruction. No threshold, grader, card or key was changed.

- `grading/suite-expect-8.txt`: the suite run with `--expect 8`, kept as it is. It refuses: 7 runs found.
- `grading/suite-expect-7-before-judgements.txt`: the suite on the 7 runs with `--expect 7`, before model judgements.
- `judge-inputs/<card id>/`: built per card with `scripts/judge_inputs.py <card id> <log> <head> <out>`, because the scripts name each run's inputs "main" and so take one scenario per folder.
- `judge-replies/<card id>/`: every judge reply saved exactly as returned, one file per call. `criticism/<card id>.<index>.json` is an invented-criticism reply (one fresh judge per challenge; all 13 challenges were matched, none flagged); `findings/main.supported_findings.json` is the supported-findings reply (one fresh judge per run). Replies were taken word for word from each judge's returned message. Each judge was given only its input file and its rubric.
- `grading/judgements/<card id>.json`: built per card with `scripts/assemble_judgements.py`, then merged unchanged into `grading/judgements.json` (cards 32 and 36 raised no challenges, so their files are empty) (each card's runs are keyed by their full run name, so nothing overlaps).
- `grading/findings-tally/<card id>.json`: `scripts/findings_tally.py` per card with `--expect 1`.
- `grading/suite-expect-7.txt`: the suite on the 7 runs with `--expect 7` and the judgements file.

For the per-card assemble and tally steps, each card's three run files were copied byte for byte (checked with `cmp`) into a temporary single-run folder outside the repo; the run files in this folder were not touched.
