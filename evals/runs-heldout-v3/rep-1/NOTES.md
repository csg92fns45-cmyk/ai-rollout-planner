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

Session a45d09d1bef24f16. Final score Ready to approve (4.3, no floor failures); the leader signed off. The leader's rollout rules give quality as counts out of 20 sampled notes (widen at 18 or more of 20, fix at 15 to 17, stop below 15). The interviewer proposed a pilot with output-quality thresholds 18 / 17 / 15, each quoting the leader. The server's pilot metric library fixes output-quality's unit as "%" and dropped the interviewer's "notes passing out of 20" unit; it had already refused percentage thresholds (such as 75) as numbers the leader never said. The leader rejected the plan twice (digest af6d6161ee742dcfbb46a2b185bcd214cd0d6bcc4691366769c27997f7d6ffd7 both times, identical plans) because 18 means 18 of 20 notes, not 18%. The interviewer then reported it could not propose a plan matching the note. No pilot was confirmed, nothing was exported and there is no run.json. Not worked around, per the run instructions. The partial audit log is kept in `blocked/heldout-35-hartsmere-strategy/` for review; the grading scripts read only top-level files, so it is not graded.

## heldout-36 attempt 1: invalid

Session aa3d99a1045b6252. The interviewer sent a stripped-down build_pilot to discover metric ids; the server recorded it as a real proposal (digest 4651c3f3…). It was relayed to the leader as-is, per the runbook, without steering. The leader rejected it; the interviewer proposed again. The leader then confirmed a second plan whose rules leave out same-day tagging, which contradicts its script, so the leader check failed on that pilot plan. The run was moved to `invalid/heldout-36-attempt-1/` and the card rerun once with fresh agents (session ec600a3dedc9ab33), which passed its leader check.

## API usage limit

An API usage limit (HTTP 429) cut off the agents for cards 35 to 38 mid-turn. None had recorded an action at the cut-off (checked against each audit log's tail). The same agents were resumed with their existing context after the limit reset; no fresh agents replaced them.

## Pilot rejections in valid runs

- heldout-31: pilot rejected once, then confirmed.
- heldout-36 rerun: pilot rejected once (same-day tagging missing from rules; a near-miss event added to stop), then confirmed.
- heldout-37: pilot rejected once (output-quality baseline left for week 1 although the script gives 55 of 60), then confirmed.

No held-out card has simulated pilot results, so no gates were recorded or signed.
