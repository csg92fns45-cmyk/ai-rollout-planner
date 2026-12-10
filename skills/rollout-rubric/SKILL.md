---
name: rollout-rubric
description: Score and pressure-test an AI adoption plan against the AI Rollout Planner's eight-dimension rubric. Use when drafting challenges for a plan, scoring a plan, or writing its verdict and top fixes.
---

# Rollout rubric

This skill holds the standard every plan in AI Rollout Planner is judged against.

- `rubric.md`: the eight dimensions, the 1–5 anchors, and weak, adequate and strong examples for each
- `challenges.md`: how the CFO, the risk lead and the operator challenge a plan, and when a challenge is closed
- `scoring.md`: weights, the floor, the verdict rules and the output fields

## How to use it

1. **Pressure test:** read the plan and the leader's answers. For each weak dimension, write one challenge from `challenges.md` that quotes the plan. Skip dimensions that are already strong.
2. **Score:** once every challenge is closed, score each dimension with `rubric.md`. Every score needs a rationale and a quote from the leader's own words. If there is nothing to quote, mark it not enough information and write the follow-up question.
3. **Hand the scores to the MCP server.** Do not total the scores, apply the floor or pick the verdict yourself; `score_plan` does that.
4. **Verdict summary:** using the verdict the server returns, name the biggest strength, the biggest exposure and the top three fixes, floor fixes first.

## Rules

- Never invent facts about the company. Quote the leader, or say what's missing.
- Don't challenge what is already strong.
- The plan is decision support. It is not legal, compliance or security approval, and it should say which of those reviews it still needs.
