# Adoption rubric

Every plan is scored on the same eight dimensions, 1 to 5. Each score needs a one-line rationale and the quote from the leader's answers it rests on. If the answers don't cover a dimension, or are too vague to score, mark it **Not enough information** and write the one question that would settle it. Never fill a gap with an assumption.

Score anchors used by every dimension:

| Score | Meaning |
| --- | --- |
| 1 | Missing, or contradicts itself |
| 2 | Named but vague; an approver would send it back |
| 3 | Adequate: specific enough to start a small pilot, with gaps an approver would note |
| 4 | Strong: specific, sized and owned, with minor gaps |
| 5 | Ready for an executive and a risk team as written |

The weak, adequate and strong examples below show 2, 3 and 5. They are fictional and illustrate the level, not a required wording.

---

## 1. Use-case value

**What it judges:** whether the use case produces a specific business outcome, sized, and tied to a goal executives already care about.

**Look for:** a named outcome (revenue, cost, cycle time, risk), a size with its basis, the company goal it serves, and a rough cost or effort to get it (licences, build, the review time it adds), so the benefit is net. A 4 or 5 needs that rough cost and, in the leader's own words, the company goal the value serves. An AI mandate, wanting to be seen using AI, or "competitors use AI" is not a goal. If one of those is the only reason the leader gives, use-case value scores 2 at most, even when the time or cost saving is sized: an approver would send it back and ask what the saving is for.

**Typical weakness:** AI for its own sake; value claimed but not sized.

- **Weak (2):** "AI will make the support team more efficient and modern." Also 2: "Billing tickets are about a third of our 12,000 monthly tickets and take 9 minutes each," with volume and handle time but no target saving.
- **Adequate (3):** "Billing tickets are about a third of our 12,000 monthly tickets, at 9 minutes each. Drafting first replies targets 6 minutes, which saves about 200 agent hours a month."
- **Strong (5):** "Billing tickets are 34% of 36,000 monthly tickets at 9 minutes each. Drafting first replies targets 6 minutes, about 600 agent hours a month, which serves this year's goal of holding support cost flat while volume grows 20%. Licences run $4,000 monthly; reviewing drafts takes another 80 hours, leaving roughly 520 hours saved."

## 2. Workflow fit

**What it judges:** whether the plan names the exact task or step AI takes on, how often it happens and who does it today.

**Look for:** the step, its volume or frequency, the current owner, and where AI's output goes next.

**Typical weakness:** a vague area ("use AI for marketing"), or a rare task with little payoff.

- **Weak (2):** "We'll use AI across the marketing team."
- **Adequate (3):** "AI drafts the weekly product-update email that our content manager writes today."
- **Strong (5):** "AI drafts the first version of the 40 product-detail pages we write each month. Today two writers spend about 3 hours per page; AI's draft goes to the writer, then brand review, then publishing, the same path as now."

## 3. Data and tool readiness (floor applies)

**What it judges:** whether the data and tools the use case needs exist, can be accessed, are allowed to be used, and are good enough.

**Look for:** the named sources, who controls access, permission to use the data for this purpose, whether the AI tool itself is approved for this data (by IT, security or legal), and a quality check.

**Typical weakness:** assumes data is clean, available or allowed to be used.

**Cap:** if permission to use the data for this purpose is not confirmed, this dimension scores 2 at most. A leader can't accept that risk on their own: using data without permission isn't theirs to approve.

- **Weak (2):** "We have lots of customer data, so the AI will have what it needs."
- **Adequate (3):** "Replies will draw on the help-center articles and past ticket resolutions in our ticketing system; IT has confirmed read access."
- **Strong (5):** "Sources: 420 help-center articles (owned by support ops, reviewed quarterly) and 18 months of resolved tickets. Legal approved using tickets with customer names removed. A sample of 200 showed 12% of articles out of date; those are being fixed before the pilot."

## 4. Risk and controls (counts double; floor applies)

**What it judges:** whether the plan names what could go wrong (accuracy, privacy, compliance, brand, security) and how each risk is controlled.

**Look for:** specific risks, a specific control for each, and who checks that the control works. Score on the risk the plan most depends on (the one that would hurt most if it went wrong), not the average over the easy ones.

**Typical weakness:** risks unnamed, or a single control of "a human will check".

**Cap:** if a person reviewing the output is the only control named for the material risks, this dimension scores 2 at most. Review is one control, not a set of them: a reviewer can miss things or tire, so a plan needs at least one more control (a limit on what the AI can say or do, content it is blocked from using, or a sample check by someone other than the reviewer) before it can pass the floor. If the leader declines a control for a named material risk (for example, "I don't want to box the AI in on what it argues"), this dimension scores 2 at most, even if other risks have controls. The control that lifts the cap must be for the material risk, not for a side risk.

- **Weak (2):** "A person will review everything, so the risk is low."
- **Adequate (3):** "Risks are wrong account information and tone. Agents approve every draft before it's sent, and no draft can include account balances."
- **Strong (5):** "Risks: wrong amounts (blocked: drafts can't state balances; they link to the account page), privacy (names stripped before the model sees a ticket), tone (brand guide in the prompt; 5% weekly sample reviewed by the QA lead). Agents approve every draft. Compliance signed off on the control list on March 3."

## 5. Human roles and ownership (floor applies)

**What it judges:** whether it's clear who owns the AI's work, who approves what, and where people stay in charge.

**Look for:** a named owner for the use case, approval points, who handles escalations, and how roles change.

**Typical weakness:** no owner; approval points unclear.

- **Weak (2):** "The team will own it together."
- **Adequate (3):** "The support operations manager owns the pilot. Agents approve each draft."
- **Strong (5):** "Owner: the support operations manager, accountable for quality and the pilot metrics. Agents approve or rewrite every draft; anything about refunds over $500 goes to a team lead. The QA lead owns the weekly sample. Agents' scorecards now include draft edits, agreed with the team leads."

## 6. Success measures and evals (counts double; floor applies)

**What it judges:** whether the plan has a baseline, a target and a written definition of what good output means, so quality can be tested.

**Look for:** today's number, the target, how it's measured, and a rubric or test set for output quality.

**Typical weakness:** success defined as "saves time"; no way to test quality.

**Cap:** with no way to check the quality of the AI's output (a test set with known answers, a review sample with a pass mark, or a written definition of a good answer), this dimension scores 2 at most, however good the time or cost targets are. A plan that can't tell good output from bad can't pass the floor.

- **Weak (2):** "Success means the team saves time and customers are happier." Also 2: "Handle time from 9 to 6 minutes," with nothing on how good the drafts are.
- **Adequate (3):** "Target: handle time from 9 to 6 minutes on billing tickets, with customer satisfaction holding at today's 4.3 out of 5. A team lead checks 20 drafts a week for accuracy; 90% must pass."
- **Strong (5):** "Baseline: 9 minutes, CSAT 4.3, 2% reopen rate. Targets: 6 minutes, CSAT at least 4.3, reopens at most 2%. Draft quality is scored weekly against a 4-point rubric (correct, complete, on-brand, no account figures) on 50 tickets, with a pass mark of 90%. The rubric was tested on 30 past tickets before launch."

## 7. Change and adoption

**What it judges:** whether the plan gives the team a reason to change how it works, and the enablement, communication and champions to make it happen.

**Look for:** what's in it for the team, what the team has said about the problem in their terms (a request, a complaint or a survey result: name which), training, champions, a communication plan, and how resistance will be heard.

**Typical weakness:** assumes people will adopt it because it exists.

**Report it as said:** a complaint, a request and a survey result are different evidence. Quote whichever the leader gave as that; never restate a complaint or a survey result as the team asking for the tool.

- **Weak (2):** "Once it's live, the team will start using it."
- **Adequate (3):** "A one-hour training before launch, and the two senior agents will act as champions."
- **Strong (5):** "In interviews before the pilot, agents said billing tickets take up most of their day, and time saved goes to complex cases they prefer. Two senior agents helped design the drafts and run weekly office hours. Training covers when to reject a draft. A feedback channel is reviewed every Friday, and the team lead shares results at each stand-up."

## 8. Rollout and gates (floor applies)

**What it judges:** whether the rollout starts narrow, with go/no-go criteria and a rule for when to widen, fix or stop.

**Look for:** a pilot group and scope, a duration, gate criteria tied to the success measures, and what happens at each outcome.

**Typical weakness:** big-bang rollout; no criteria for stopping or scaling.

- **Weak (2):** "We'll roll it out to the whole team next month."
- **Adequate (3):** "Pilot with 8 agents on billing tickets for 6 weeks. If handle time drops and quality holds, we widen to all billing; if not, we stop." A rule for widening or stopping is needed for a 3, even a rough one; a pilot that only ends in a review, with no rule for what happens next, is a 2.
- **Strong (5):** "Pilot: 8 of 60 agents, billing tickets only, 6 weeks. Gate at week 3 and week 6: widen to all billing if handle time is under 7 minutes and draft quality is above 90%; fix and rerun if quality is 80 to 90%; stop if CSAT drops below 4.2 or any draft states an account figure."
