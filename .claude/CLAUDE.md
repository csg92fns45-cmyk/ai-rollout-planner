# AI Rollout Planner

Portfolio project by Alex Dal Canto. It helps a business leader go from "we should use AI" to a pressure-tested, governed rollout plan that executives and a risk team would approve. The goal of the project is to show that Alex can use, implement, govern and lead with AI in any scenario.

## How the product works

Fixed steps, no open-ended agent: interview → draft plan → pressure test (loops until each challenge is answered) → score (8 dimensions, with a floor) → approval pack → leader sign-off → simulated pilot with gates → lessons → Alex approves → published.

- Claude drafts and challenges. Code decides: the MCP server's tools check each step's output, do the scoring math, enforce the step order and the floor, and write the audit record.
- Scoring: Risk and Controls, and Success Measures and Evals, count double. If either scores below 3, the verdict cannot be "ready to approve".
- Every scenario is fictional and generated in advance. The public page in `docs/` is static: no AI, no API key, nothing sent anywhere.

## Folders

- `skills/rollout-rubric/` – the rubric, challenge questions, examples and prompts
- `mcp_server/` – the MCP server (Python, FastMCP, `mcp<2`) with the rule checks
- `scenarios/library/` – schema and shared libraries (weakness catalog, workflows, risks, pilot metrics)
- `scenarios/demo/` – one JSON file per published scenario, with its audit record
- `evals/cards/` – eval scenario cards and the answer key; `evals/graders/` – the graders
- `docs/` – the explorer page served by GitHub Pages

## Workflow

For non-trivial changes, use the project agents in `.claude/agents/`:

1. **Research**: `researcher` maps the files and patterns involved.
2. **Implement**: `implementer` makes the change from the spec and the research.
3. **Review**: `security-reviewer` and `performance-reviewer` run in parallel on the changed files. Both are read-only.
4. **Report**: summarise the change and both reviews. Do not commit until Alex approves.

## Rules

- Claude proposes; Alex approves. That covers the rubric examples, the weakness catalog, the answer key, scenario names and every published scenario.
- Evals come before features. Write the answer key in a session separate from the one being tested; the tested session never sees it.
- Fix the system, not the grader. Never loosen a grader or lower a threshold to make a run pass; every fixed failure becomes a regression test.
- Fictional data only. No real people, companies or personal data. Check scenarios for stereotyped people, industries or roles.
- Never commit secrets. Keys stay in environment variables; `.claude/settings.local.json` and `.env` are gitignored.
- Plain language in everything a visitor reads.
