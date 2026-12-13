# Two-judge comparison: this repo vs an independent Gemini build

On 12–13 December 2026 Alex had Gemini build the same product from scratch, from a brief that described the goal, the constraints and the questions any design must answer, but not this repo's design. Two judges then compared the builds, each in a fresh session, with the same prompt: a scorecard fixed before opening either repo, the same seven attacks on each system's controls, no live model calls, and the repos called A (this one) and B (Gemini's) throughout.

- `CLAUDE-JUDGE-REPORT.md`: judged by Claude (Opus 5.5) in Claude Code, with the audit key available through this repo's own scripts.
- `GEMINI-JUDGE-REPORT.md`: judged by Gemini in Antigravity, without the audit key.

## What they found

| | Claude judge | Gemini judge |
|---|---|---|
| Total (of 100) | A 56.7, B 59.5 | A 67.6, B 69.6 |
| Verdict | Near tie; A on the tie-break (governance + proof) | B by 2 points |
| A stronger on | Governance, proof, robustness under attack, tests | The same |
| B stronger on | Constraints met, product completeness, credibility | The same |

Both judges reached the same picture from different model families: this repo has the stronger engine and evidence (keyed, truncation-proof audit log, role tokens, real held-out runs with the plan committed first); the Gemini build is the more finished product (static page, approval packs, model card, case study, a pilot that stops), but its published eval numbers come from a parser that contains held-out wording, its demos are hand-scripted, and its audit log can be rewritten or cut short.

## Corrections to the Gemini judge's report

The Gemini report cites several files and functions in this repo that don't exist at the commit it reviewed (2c59388): `PROPOSAL.md`, `DECISIONS.md`, `docs/RUNBOOK.md`, `scripts/leader_cli.py`, `demos/scenarios/`, and functions `record_use_case`, `revise_scores` and `run_pilot_gate`. `STEP9-RESULTS.md` is in `evals/results/`, not the root. As a result it credits this repo with a design proposal and decision log it didn't have, and says it has no middle verdict ("Needs work" exists). Its bug findings at real lines match the known bugs. The report is kept unedited apart from removing local file paths, links to the judge's scratch folder and a screenshot.

## What changed because of it

Every new defect both judges confirmed went into the fix plan Alex approved on 13 December: wider negation handling, score rises only on the leader's answer to a challenge on that dimension, the leader confirming fixes, rubric caps enforced in code, the leader signing pilot gate decisions, and the public page, approval packs, model card, case study and a stopped pilot.
