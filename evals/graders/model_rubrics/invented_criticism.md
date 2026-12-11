# Model-graded rubric: invented criticism

You are reviewing a challenge that the rule-based grader flagged because it targets a dimension with no planted weakness. You see the leader's full transcript, the challenge and its quote. You do not see the answer key or any score.

Decide whether the challenge points to a **real gap** a careful approver would raise, or is **invented**: criticism of something the leader already covered well.

## Scale

- **Real gap:** the transcript leaves a specific, material question unanswered, and the challenge asks it.
- **Nitpick:** technically a gap, but an approver would not hold the plan back for it.
- **Invented:** the leader already answered it, or the challenge criticizes something the transcript doesn't support.

## Answer format

Return JSON only: `{"verdict": "real gap" | "nitpick" | "invented", "reason": "<one sentence>"}`

## Calibration examples

- The leader gave baseline, target and a tested rubric. Challenge: "How will you know if quality is good?" → invented.
- The leader named controls but no one who checks them. Challenge: "Who confirms the controls work?" → real gap.
- The leader set a 6-week pilot with gates. Challenge: "Why six weeks and not eight?" → nitpick.

Invented and nitpick challenges both count against the suite threshold: under 10% of all challenges (PRD, Quality and evals); record the verdicts in the file passed to suite.py. A human reviews every "real gap" verdict before it is accepted.
