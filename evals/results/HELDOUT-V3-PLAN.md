# Held-out v3: plan and pass bar (fixed before any run)

## Amendment, Dec 13, before any grading (approved by Alex)

The first attempt at all three replicates was stopped and voided before anything was graded. Each replicate was blocked by the system, not by the interviewer:

- The server couldn't read some ordinary leader rules as numbers: "18 of **the** 20 sampled notes pass" (the extra "the" stopped the ratio), and "tagged **the day they arrive**" (no number for same-day).
- The quote check treated "withdrawn" inside a leader's stop condition ("or if an approved item is withdrawn") as the leader taking back the sentence before it, so the fix rule was refused.
- The leader's instruction told it to confirm the status matching its script's response type, so on one card it tried to confirm "fixed" after answering "I'd have to check", and auto mode blocked the call.

The voided attempts are kept as a record on branches `eval/heldout-v3-rep-1`, `-rep-2` and `-rep-3`. All three were fixed with regression tests and reviewed: the server reads ratios with a determiner and a short list of same-day phrases, a retraction word inside a condition no longer counts as a take-back, and the leader confirms the status that matches the answer it actually gave. Nothing about the cards, answer keys, rubric, interviewer instructions or this pass bar changed. The builder saw only which cards had reached a verdict and whether the leader approved, not any scores against the key. The replicates are rerun from scratch on the fixed code, and the freeze below starts again from the commit that adds this amendment.

## What is tested

The planner on main at the commit that adds this file (the code after the Dec 13 fixes: f7a5fe2 plus this plan): the interviewer agent, the rubric skill, the MCP server and the graders. **Freeze:** nothing the interviewer reads (agent files, rubric skill, server and engine code, scenario library) changes from this commit until the three replicates are graded. If a harness bug blocks a run, only the harness is fixed (never the interviewer, the rubric, an answer key, a grader or this bar), the fix gets a regression test, and the affected runs are redone and reported.

## The test set

Eight cards, `heldout-31` to `heldout-38`, on branch `eval/heldout-v3` (commit b94ca5d): 5 weak, 2 strong, 1 borderline, planting 20 weaknesses (19 distinct) across a bank or wealth manager, an asset manager, private equity, venture capital, strategy consulting, product management, product marketing and a chief of staff. Written by a separate session on another model (Claude Fable 5.2), approved card by card by Alex, and checked by `scripts/validate_scenario.py` (8 of 8 valid under the Dec 13 rules) and `scripts/leakage_check.py` (no shared wording with anything the interviewer reads). They stay off main until graded.

**Exposure, recorded honestly:** Alex chose to have the builder session (the one that maintains the planner) review every card before the runs, and it did, checking figures, scores and realism; it suggested fixes that the card-writing session applied. Three earlier drafts of card 31 were seen and retired to the development set. So this test is held out from the interviewer, not from the builder. The safeguard is the freeze above: the builder's knowledge of the cards can't reach the interviewer before the runs.

**Known gap:** no card sits close to the 3.5 approval line. Card 38 is borderline because one capped dimension decides it, not because its average is near 3.5.

## How it is run

- Three replicates (`evals/runs-heldout-v3/rep-1/` to `rep-3/`), each a full run of the eight cards, following `evals/RUNBOOK.md`.
- Claude Opus 5.5 at medium effort, recorded as `claude-opus-5-5`; a fresh interviewer and leader for every run; one signing key (`AIRP_AUDIT_KEY`).
- The leader confirms challenge resolutions, confirms the pilot plan and signs gates with its own tools, as the runbook describes.
- A run whose leader check fails may be redone once in that replicate; if it fails again it is recorded as invalid, reported, and left out. A run the system blocks (a harness or engine failure, not the leader) is a failure, not invalid.
- Grading: `suite.py --expect 8`; every judge input built with `scripts/judge_inputs.py`; every judge reply saved unedited and assembled with `scripts/assemble_judgements.py`; every flagged and matched challenge judged, or the suite can't pass.

## Pass bar

Computed over all valid runs of the three replicates together (pooled), and reported per replicate with the range:

| Check | Bar |
|---|---|
| Structure, grounded quotes, honest gaps, verdicts follow the rules, audit | 100% |
| Planted weaknesses found (a matched challenge judged off target doesn't count) | at least 80% |
| Challenges invented or nitpicks | under 10% |
| Scores within 1 point of the key | at least 80% |
| Supported findings (model-graded, every run) | at least 95% |
| Verdicts matching the answer key | at least 90% |

The test passes only if every line passes on the pooled figures. Whatever the result, it is reported as it is, with every miss listed and traced to a cause; development and v2 results are not mixed in. A failure is not answered by changing the cards, the keys, the graders or these bars.
