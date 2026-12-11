# Dec 11: adoption-wording fix, test plan (set before any run)

## Why

In the bank demo the interviewer turned "meeting prep was the top complaint in the advisor survey" into "the team asked for it" in every run (supported findings 77 of 87, 88.5%). A broad rule against drawing conclusions was tried first and rejected (see DEC11-RERUN-REJECTED.md). The likely cause is our own rubric: the top-score example for change and adoption opened with "Agents asked for help…", and the challenge question asked "Who asked for it?", so the interviewer looked for a request and filed the nearest fact under it.

## The change (approved by Alex, Dec 11)

1. Rubric, change and adoption, top-score example: opens "In interviews before the pilot, agents said billing tickets take up most of their day…" instead of "Agents asked for help with repetitive billing tickets…", so evidence other than a request can earn the top score. (Reworded after review so it doesn't copy the demos' "top complaint in the survey" phrasing. The rest of the example is unchanged from before, including a sentence close to card 09's; changing it too would test two things at once.)
2. Rubric, change and adoption, Look for: adds "what the team has said about the problem in their terms (a request, a complaint or a survey result: name which)".
3. Challenge question for change and adoption: "What has the team said about the problem?" instead of "Who asked for it?".
4. Rubric, change and adoption, a "Report it as said" line: a complaint, a request and a survey result are different evidence; quote whichever the leader gave, and never restate a complaint or a survey result as the team asking for the tool.

No grader, threshold or answer key changes.

## Pass bar, fixed before running

**Stage 1, the 13 held-out cards** (one run each, three sessions, fresh agents, Opus 5.5 at medium effort as before). The fix passes only if all of these hold:

- every run valid;
- verdicts matching the key: at least 25 of 26 (step 9's result);
- planted flaws found: at least 25 of 26;
- challenges judged invented (after the invented-criticism check): 10% or less;
- supported findings across all 13 cards: at least 95% (graded with the current rubric, calibration round 4);
- every other suite check passes;
- real requests still count: card 09's leader says agents asked for help, and its change-and-adoption findings must be graded supported.

Supported findings are graded with the current rubric (calibration round 4). Step 9 was graded with an earlier version; the bars here are absolute, not a comparison.

If stage 1 fails, the change is rolled back, the bank is published with the overstatement disclosed as a known limit, and no further version is tried against these cards.

**Stage 2, the bank** (only if stage 1 passes): a fresh main run and its 8 forks on the new code, graded with the same rubric. The fix passes only if:

- none of the bank's change-and-adoption findings, in any of the 9 runs, is graded below "supported" by the supported-findings grader (the current overstatement shows up there as "partly supported"), and
- the scenario's supported findings, counted with `scripts/findings_tally.py`, reach at least 95%, with every other check as before.

If either stage fails, the change is rolled back and the bank is published with the overstatement disclosed as a known limit. No further version is tried.

## Superseded (Dec 11)

Not run. The external review showed the 13 cards are no longer held out, so testing a fix against them would not be a fair test. The rubric change stays; it is tested with everything else on the fresh held-out set.
