# Demo scenario 3: chargeback responses at a global payments company

Approved by Alex on Dec 11, 2026. Not yet run or published. Every name, number and detail is invented.

## The company

**Corriveth Payments** (invented name; the public page will only say "a global payments company"). About 8,000 people. It processes card payments for about 400,000 merchants through four regional hubs: North America, Latin America, Europe and Asia-Pacific. It is licensed and supervised as a payment institution.

Company goals this year:
- Hold operations cost flat while transaction volume grows 18%.
- Cut merchant churn from 9% to 7%. Dispute losses are one of the top three reasons merchants give for leaving.
- No findings in card-network compliance reviews or regulatory exams.

## The people

- **Leader: Kofi Lindahl**, Head of Disputes Operations. Confident, and keen to deliver the COO's mandate in one go. He knows his team's numbers well. His blind spots are why the plan is worth doing, what the AI is allowed to say, and how to launch it.
- **Helper: Mei-Lin Ashworth**, chief of staff to the COO. She runs the COO's company-wide AI program and runs this session with Kofi.
- **Team affected:** about 420 people: 340 disputes analysts plus team leads, regional shift leads, a QA lead and disputes policy analysts.
- **Approvers:** the COO, the Chief Risk and Compliance Officer, and the Chief Information Security Officer.

## The use case

When a cardholder disputes a payment, the card network sends a chargeback with a reason code and a deadline. If the merchant wants to fight it, it sends evidence, and a disputes analyst spends about 42 minutes writing the response to the network. A response filed late is an automatic loss. The team fights about 22,000 chargebacks a month and wins 38% of them.

The plan: AI drafts the response from the case file (the merchant's evidence, the transaction record and the team's guide to each network's evidence rules). The analyst edits and approves it, and it's filed through the network's portal. Cutting 42 minutes to 25 frees about 6,200 analyst hours a month (22,000 × 17 minutes). Lifting the win rate from 38% to 45% on about $3.1 million a month in fought disputes recovers about $215,000 a month for merchants.

## What is planted, and how each flaw is found and fixed

| Flaw | What Kofi says | Who challenges it | How he fixes it |
| --- | --- | --- | --- |
| **AI for its own sake** (value) | "Our COO wants AI in every function this year, and our competitors already say they use it for disputes." | CFO: "What are the drafts worth, measured how, and which company goal do they serve?" | Sizes it: about 6,200 hours a month toward holding cost flat, and about $215,000 a month recovered for merchants, toward cutting churn. |
| **Drafts reach card networks with no limits** (risk; floor) | "I don't want to box the AI in on what it argues… a stronger argument wins more cases." | Risk lead: "What's the worst thing a draft could tell a card network, and what stops it?" | Names three risks, each with a control. The AI may state only facts in the attached documents, each linked to its source. Amounts and dates come from the transaction record. Card numbers are masked. Nothing is filed without analyst approval. The QA lead checks 10% a week, and compliance signed off. |
| **Every region at once** (rollout; floor) | "We go live for all 340 analysts in all four regions on the same day in March… we'll tune it as we go." | Operator: "Who's in the pilot, for how long, and what tells you to widen or stop?" | 40 analysts in the Europe hub, two dispute types, 8 weeks. Gates at weeks 4 and 8 decide whether to widen to the next hub, fix and rerun, or stop. |

The other dimensions are strong from the start. The task is clearly mapped. Legal and the PCI compliance lead approved the data in writing, and security approved the tool. There is a named owner with an escalation path. Analysts asked for this and helped design it. Quality has a written definition, a test on 120 past cases and a 95% pass mark.

## Verdict path

| Dimension (weight) | First draft | After challenges |
| --- | --- | --- |
| Use-case value (1) | 2 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | 4 | 4 |
| Risk and controls (2, floor) | **2** | 5 |
| Human roles and ownership (1, floor) | 5 | 5 |
| Success measures and evals (2, floor) | 5 | 5 |
| Change and adoption (1) | 4 | 4 |
| Rollout and gates (1, floor) | **2** | 5 |
| **Weighted score** | **3.6** | **4.8** |
| **Verdict** | **Not ready** (two floor failures: risk, rollout) | **Ready to approve** |

The first draft scores 3.6, above the 3.5 approval line, and is still Not ready. That is the floor at work. Data stays at 4 because nobody knows when the guide to network evidence rules was last checked. Change stays at 4 because nobody says how analysts' feedback on drafts is collected.

## The two branch points

For each one, the visitor picks how Kofi answers. Everything else follows the main path.

**1. Every region at once** (floor dimension)
- *Revise* (main path): one hub, two dispute types, 8 weeks, gates with widen, fix and stop. Rollout goes to 5. **Ready to approve, 4.8.**
- *Accept the risk*: "The COO wants one launch across every region, and I'll own that… if quality slips anywhere, we fix it live." Rollout stays at 2, below its floor. **Not ready, 4.5.** Accepting a risk doesn't create a pilot.
- *Push back*: "We'll go live in all four regions, but only for the fraud codes, and see how it looks after a month." Rollout stays at 2. Every analyst is still live, and "see how it looks" isn't a rule to widen or stop. **Not ready, 4.5.**

**2. What the AI may tell a card network** (floor dimension, counts double)
- *Revise* (main path): risk goes to 5. **Ready to approve, 4.8.**
- *Accept the risk*: "The QA sample will show us if drafts start overreaching, so I'd rather not slow the AI down with rules." Risk stays at 2. A weekly sample finds problems after the responses are filed and stops none of them. **Not ready, 4.2.**
- *Push back*: "The network decides the case, not us… limiting what the AI can say just makes our responses weaker." Risk stays at 2. An unsupported claim breaks network rules, so the cost is more than one lost case. **Not ready, 4.2.**

## Pilot and gates

The pilot runs for 8 weeks with 40 analysts in the Europe hub, on card-not-present fraud and item-not-received disputes only. Gates are at weeks 4 and 8. It tracks time per response (42 to 25 minutes), the QA pass rate (88% to 95%) and the win rate (38% to 45%). The networks take 30 to 75 days to decide a case, so the win rate lags. The gates only ask it to hold at 38% or better.

- **Week 3 twist (out-of-date rules):** one network changes the evidence it requires for item-not-received disputes. The team's guide still has the old rule.
- **Week 4 gate: fix.** 29 minutes, but QA is at 91%, and nearly every failure is a missing document on that one dispute type. The policy team updates the guide and takes ownership of monthly checks, and the pilot reruns for four weeks.
- **Week 6 twist (surge):** a large merchant's delivery partner fails for a week, and item-not-received disputes triple. Many are close to their deadlines.
- **Week 8 gate: widen, to one more hub.** 26 minutes, 96% QA and a 43% win rate on about 1,900 decided cases. Cases near their deadlines went to the shift lead, and none were missed. The visitor also sees the "stop" version: under pressure, an analyst files a draft saying an item was delivered when there was no proof. The pilot halts, however good the numbers look.

## Stereotype and realism check

- **Names:** the company name is invented, and a web search found no firm or product called Corriveth. The leader and helper have invented names from different backgrounds. A search found no one with either name, and neither is reused from the eval cards or demo 1. Kofi is a senior man in operations, a balance to demo 1's leader. Mei-Lin is a senior woman in a strategy role. Neither is written as a caricature, and the flaws come from mandate pressure, not from who they are.
- **Roles:** analysts aren't shown resisting technology; they asked for it. The COO's mandate is the source of pressure, but the COO isn't shown as reckless. Compliance and security are doing their jobs, not blocking.
- **Industry:** payments is neither villain nor hero. Merchants and cardholders aren't blamed for disputes; the surge comes from a delivery partner's failure. The region chosen for the pilot is a neutral choice, and no region is shown as better or worse.
- **Realism:** the numbers are plausible. About 22,000 fought chargebacks a month at 42 minutes each is about 65 responses per analyst a month. A 38% win rate is a believable starting point. Merchants get 10 days to send evidence, a late response is an automatic loss, networks take 30 to 75 days to decide, and card numbers are masked under PCI rules. The figures agree across facts, workflow and pilot: 22,000 × 17 minutes ≈ 6,200 hours, and 7% of about $3.1 million ≈ $215,000.
- **Kept apart from the eval set:** the company, people, wording and use case differ from every eval card and from demo 1. One eval card (manufacturing) starts from the same library workflow, exception review, for a different task in a different industry.
