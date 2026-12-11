# Held-out test v2: plan and pass bar (fixed before any run)

## What is tested

The planner as it stands on main at the commit that adds this file: the interviewer agent, the rubric skill, the MCP server and the graders. Nothing in that list changes between now and the end of the runs. If a harness bug blocks a run, only the harness is fixed (never the interviewer, the rubric, an answer key or a grader), the fix gets its own regression test, and the runs it affected are redone.

## The test set

Eight new cards, `heldout-01` to `heldout-08`, on branch `eval/heldout-v2`: 5 weak, 2 strong, 1 borderline, planting 19 different catalog weaknesses. They were written and their answer keys set by a separate session on another model (Claude Fable 5.2), approved by Alex, and checked by `scripts/validate_scenario.py` (all valid) and `scripts/leakage_check.py` (no shared wording with anything the interviewer reads). They stay off main until the runs are graded.

**Exposure, recorded honestly:** the builder (the session that maintains the planner) saw summaries while Alex reviewed the cards, and then, at Alex's request, read the full text to check its quality before the runs. The safeguard is the freeze above: no change to anything the interviewer reads until the runs are done, so that reading can't turn into tuning.

## How it is run

- Each card is run three times, as three separate replicates (`evals/runs-heldout/rep-1/`, `rep-2/`, `rep-3/`), each a full suite of the eight cards, following `evals/RUNBOOK.md`.
- Claude Opus 5.5 at medium effort, the same as every earlier run; the model is recorded as `claude-opus-5-5`.
- A fresh interviewer and a fresh leader for every run. One signing key (`AIRP_AUDIT_KEY`) for all runs.
- A run whose leader check fails may be redone once in that replicate; if it fails again it is recorded as invalid and left out, and reported.

## Pass bar

Computed over all valid runs of the three replicates together (pooled), and reported per replicate with the range:

| Check | Bar |
|---|---|
| Structure, grounded quotes, honest gaps, verdicts follow the rules, audit | 100% (the suite's thresholds) |
| Planted weaknesses found | at least 80% |
| Challenges invented or nitpicks (after the invented-criticism check) | under 10% |
| Scores within 1 point of the key | at least 80% |
| Supported findings (model-graded, every run) | at least 95% |
| Verdicts matching the answer key | at least 90% |

The held-out test passes only if every line passes on the pooled figures. Whatever the result, it is reported as it is, with every miss listed, and the 13 development cards' results are not mixed in. A failure is not answered by changing the cards, the keys, the graders or these bars.
