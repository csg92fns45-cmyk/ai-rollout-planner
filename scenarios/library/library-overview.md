# Scenario library overview

Generated from the JSON files in this folder; edit the JSON, not this file.

## Scenario fields (scenario.schema.json)

| Field | Required | What it holds |
| --- | --- | --- |
| `id` | Yes | Short id, lowercase with hyphens |
| `schema_version` | Yes | Always 1.0 |
| `fictional` | Yes | Every scenario is invented. Must be true. |
| `company` | Yes | Name, industry, employees, regulated or not, description, company goals |
| `leader` | Yes | Name, title, function, and how they answer (precise, confident but vague, cautious, optimistic) |
| `helper` | No | Optional person helping the leader, such as a chief of staff or AI lead. |
| `mandate` | Yes | What the leader has been asked to do, in their words. |
| `team` | Yes | Team size and roles |
| `workflows` | Yes | 1-6 tasks: name, use-case type, steps, volume, time per task, who does it today |
| `data_sources` | Yes | Each source: owner, access (confirmed, assumed, none), permission (approved, pending, unknown, not allowed), quality notes |
| `risks` | Yes | Risks from the risk catalog, with notes |
| `constraints` | No | Up to 8 constraints |
| `approvers` | Yes | Who must approve, and what each cares about |
| `leader_script` | Yes | Everything the simulated leader knows. The leader answers only from here; anything not listed is unknown to them. |
| `pilot` | Yes | Length in weeks (4-12), metrics with baseline and target, and twists by week |

## Typical AI use cases (workflows.json)

| Function | Use case | Typical volume | Output goes to |
| --- | --- | --- | --- |
| Marketing | First drafts of product and campaign copy | 20-60 pieces a month | writer, then brand review |
| Marketing | Weekly campaign performance summaries | weekly | marketing lead |
| Marketing | Adapting content for regional markets | 10-30 assets a month | regional marketer |
| Sales | Account research before first calls | 50-200 accounts a month | account executive |
| Sales | First drafts of proposals and RFP answers | 5-20 a month | deal team, then legal |
| Sales | Call notes and CRM updates | hundreds of calls a month | rep, then CRM |
| Customer service | Draft replies to customer tickets | thousands of tickets a month | agent approves, then customer |
| Customer service | Ticket routing and tagging | thousands of tickets a month | queue owner |
| Customer service | Keeping help articles current | 20-50 articles a month | knowledge manager |
| Operations | Extracting fields from incoming documents | hundreds to thousands a month | operations analyst |
| Operations | Summarizing exceptions for review | daily | team lead |
| Operations | Answering staff questions from procedures | hundreds of questions a month | staff member |
| Company-wide | Executive briefings from internal reports | weekly | chief of staff, then executives |
| Company-wide | Meeting summaries and action tracking | hundreds of meetings a month | meeting owner |

## Risks and controls (risks.json)

| Risk | Controls |
| --- | --- |
| Wrong or made-up information | Ground answers in named sources; Sample and score outputs weekly; Block statements of figures the tool can't verify |
| Personal data exposed or misused | Remove names and identifiers before processing; Confirm permission to use the data; Limit who can see inputs and outputs |
| Output breaks a rule or regulation | Compliance reviews the control list before the pilot; Block regulated topics by design; Keep an audit record of outputs |
| Off-brand or inappropriate tone | Brand guide in the instructions; Human approval before anything is published; Weekly tone sample |
| Data leaves approved systems | Use only approved tools and connections; Read-only access by default; Security review of each connection |
| People stop checking the output | Train reviewers on when to reject output; Track how often drafts are edited; Spot-check approved outputs |
| Unfair treatment of people or groups | Test outputs across customer groups; Human decision for anything affecting eligibility or pricing; Review complaints for patterns |
| Usage costs more than planned | Spending cap for the pilot; Default to a mid-range model; Weekly cost review |
| Locked into one tool or supplier | Keep prompts, rubrics and data in our own systems; Review the contract's exit terms |
| Team fears for roles or workload | Say plainly what changes and what doesn't; Involve the team in design; Count review time in workloads |

## Pilot metrics (pilot_metrics.json)

| Metric | Unit | Better when |
| --- | --- | --- |
| Time per task | minutes | lower |
| Output quality pass rate (against the rubric) | % | higher |
| Share of AI drafts heavily edited | % | lower |
| Customer satisfaction | score out of 5 | higher |
| Errors reaching customers or systems | % | lower |
| Tasks completed per person per week | count | higher |
| Share of pilot users using it weekly | % | higher |
| Days from request to done | days | lower |
| Cost per task, including AI usage | USD | lower |
| Conversion or win rate | % | higher |
| Share of items completed or recorded (calls logged, disputes answered on time) | % | higher |

## Pilot twists

| Twist | What it tests |
| --- | --- |
| Quality dips on a new type of request | Whether the gate catches it and the plan says fix, not widen. |
| Some pilot users stop using it | Whether the change plan has champions and a feedback loop. |
| Answers draw on out-of-date sources | Whether data ownership and upkeep were planned. |
| A spike in unusual cases | Whether escalation paths work. |
| Usage costs rise faster than expected | Whether spend caps and model defaults were set. |
| A risky output is caught just before reaching a customer | Whether the controls worked and the stop rule is applied honestly. |
| Results beat the target early | Whether the widen rule is followed rather than skipping the gate. |
