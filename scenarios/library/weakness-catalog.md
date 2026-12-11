# Weakness catalog

Generated from `weaknesses.json`; edit the JSON, not this file. Weaknesses marked **floor** can trigger the floor rule.

## Use-case value

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| Value claimed but not sized | Says it will 'save time' or 'improve efficiency' with no number or basis. | Size the outcome from volume, time per unit and cost, and state the basis. |
| AI for its own sake | The reason given is that leadership wants AI, or competitors use it. | Tie the use case to a goal executives already track. |
| Not tied to a company goal | Benefit is real but no link to this year's priorities. | Name the company goal it moves and by how much. |

## Workflow fit

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| Area, not a task | Names a department ('use AI in marketing') instead of a step. | Name the exact step, its volume and who does it today. |
| Rare task, little payoff | The task happens a few times a quarter. | Pick a frequent step, or show why the rare one is high value. |
| No handoff defined | Says AI will produce output but not where it goes next or who uses it. | Map where the output goes and who acts on it. |

## Data and tool readiness

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| Data assumed clean | Says 'we have lots of data' with no quality check. | Sample the data and report its quality before the pilot. |
| Permission to use data not confirmed (**floor**) | Plans to use customer or employee data with no one confirming it's allowed. | Get written sign-off from legal or the data owner. |
| Access assumed (**floor**) | Assumes the AI tool can reach the system where the data lives. | Confirm access with the system owner and IT. |

## Risk and controls

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| 'A human will check' is the only control (**floor**) | Every risk is answered with 'someone reviews it'. | Name what is checked, by whom, how often, and what's blocked by design. |
| Risks not named (**floor**) | Says the risk is low without naming any specific risk. | List accuracy, privacy, compliance, brand and security risks that apply. |
| Customer-facing output without guardrails (**floor**) | AI output reaches customers with no limits on what it can say. | Block high-risk content by design and sample outputs. |

## Human roles and ownership

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| No owner (**floor**) | 'The team' or 'IT' owns it; no named role. | Name one accountable owner. |
| No escalation path | No answer to who acts when the AI gets something wrong. | Define who handles errors and how they find out. |
| Roles assumed unchanged | Expects people to review AI output on top of their current work. | Say what work drops off and how review time is counted. |

## Success measures and evals

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| Success is 'saves time' (**floor**) | Success is described as saving time or making people happier. | Set a baseline and a target for named metrics. |
| No baseline (**floor**) | Has a target but doesn't know today's number. | Measure today's number before the pilot starts. |
| No way to test output quality (**floor**) | No rubric or test set for what good output means. | Write a quality rubric and test it on past examples. |

## Change and adoption

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| 'If we build it, they'll use it' | Assumes adoption because the tool exists. | Give the team a reason to change and a plan to bring them along. |
| No champions or training | No one on the team involved; no training planned. | Name champions and plan training, including when to reject AI output. |
| Team not consulted | The team hasn't heard of the plan; it's top-down only. | Involve the team in design and give them a feedback channel. |

## Rollout and gates

| Weakness | How it shows up in the leader's answers | Fix |
| --- | --- | --- |
| Big-bang rollout (**floor**) | Plans to launch to everyone at once. | Start with a narrow pilot group and scope. |
| No rule for stopping (**floor**) | Pilot has a start date but no criteria to stop or fix. | Set go, fix and stop criteria tied to the success measures. |
| No rule for widening (**floor**) | 'We'll see how it goes, then expand.' | Set the result that triggers widening, and to whom. |
