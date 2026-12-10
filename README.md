# AI Rollout Planner

Helps a business leader go from "we should use AI" to a pressure-tested, governed rollout plan that their executives and risk team will approve.

The tool interviews the leader, drafts a plan, challenges it the way a CFO, a risk lead and an operator would, scores it against an eight-dimension rubric, and turns an approved plan into a gated pilot. Claude drafts and challenges; code checks every step; people make the decisions.

**Status:** in development (Phase 0). The scenario explorer will be published here on GitHub Pages.

## What's in this repo

| Folder | What it holds |
| --- | --- |
| `skills/rollout-rubric/` | The rubric, challenge questions, examples and prompts |
| `mcp_server/` | The MCP server whose tools check each step and keep the audit trail |
| `scenarios/` | The scenario schema, shared libraries and the published fictional scenarios |
| `evals/` | Eval scenario cards, the answer key and the graders |
| `docs/` | The static scenario explorer page |

All scenarios are fictional companies. The public page runs no AI and collects no data.
