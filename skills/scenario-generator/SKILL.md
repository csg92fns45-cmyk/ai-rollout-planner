---
name: scenario-generator
description: Draft a new fictional AI Rollout Planner scenario, and its separate answer key, from a few inputs (industry, function, size, regulated or not, weaknesses to plant). Use when creating demo scenarios or eval cards.
---

# Scenario generator

Drafts one fictional scenario that fills `scenarios/library/scenario.schema.json`, plus a separate answer key. Claude proposes; Alex approves every scenario and answer key before it is used.

## Inputs

- **Industry**, **function** and **company size**
- **Regulated** or not
- **Kind**: `weak` (2–4 planted weaknesses), `strong` (none planted) or `borderline` (sits right at the floor or the approval threshold)
- **Weaknesses to plant**: ids from `scenarios/library/weaknesses.json` (for `weak` and `borderline`)
- Optional: a **helper** role (for example, chief of staff)

## Steps

1. **Pick the work.** Choose 1–3 use cases from `workflows.json` for the function. Give them realistic volumes, times and current owners.
2. **Build the company.** Invent a clearly fictional name, a short description and 2–3 company goals. Size the team to the company.
3. **Write the leader script.** List what the leader knows as `facts`, each tagged with its rubric dimension, and what they don't know as `unknowns`.
   - For each planted weakness, write its **tell** into the leader's own words, following the `tell` in the catalog, and mark that fact `vague: true` where it fits. The pressure test must be able to find it by quoting the leader.
   - Dimensions that are not weak get specific, sized facts at the 4–5 level of `skills/rollout-rubric/rubric.md`.
   - Mark each fact `shared: volunteered` (the leader says it unprompted) or `if_asked` (only when a question targets it).
   - Give every planted weakness a **path**: a `challenge_responses` entry saying how the leader reacts when that topic is challenged. Use `fix` (has the fact or agrees to change the plan) for most, so a weak card can reach "Ready to approve"; use `accept_risk` or `cannot_fix_yet` for about one per card. Borderline cards get one small fix that moves them clearly to one side of the line. Describe topics in plain words; never name the planted weakness.
   - Keep the script consistent: the numbers in facts, workflows and pilot metrics must agree.
4. **Fill risks, data sources, approvers and the pilot** from `risks.json` and `pilot_metrics.json`. Add 1–2 twists that test the planted weaknesses.
5. **Write the answer key separately** at `evals/cards/answer_keys/<scenario id>.json` (see `evals/cards/answer_key.schema.json`): the kind, each planted weakness with the fact it hides in and the response that answers it, the expected scores and verdict for the plan as first written, and the expected scores and verdict after every challenge is answered (`expected_after`), both under `skills/rollout-rubric/scoring.md`. Never put any of this in the scenario file.
6. **Check it:** run `python3 scripts/validate_scenario.py <scenario file> [answer key file]`. Fix every error it reports.
7. **Review for fairness and realism:** no real companies or people; names clearly invented; no stereotyped people, industries or roles; nothing a real company could be identified by.
8. **Hand it to Alex** with a one-paragraph summary: the company, the leader, what is planted and the expected verdict.

## Rules

- Fictional only. `fictional` must be `true`.
- The answer key is written in this session, never in the session that will be tested.
- A strong card plants nothing; inventing criticism of it is a test failure, so its facts must genuinely meet the rubric's strong examples.
