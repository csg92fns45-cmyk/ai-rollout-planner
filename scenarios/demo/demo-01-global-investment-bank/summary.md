# Demo scenario 1: meeting prep briefs at a global investment bank

First approved by Alex on Dec 11, 2026; updated Dec 15, 2026 (score rises, time split, pilot rules, near miss). Not yet run or published. Every name, number and detail is invented.

## The company

**Lindenshaw Capital Group** (invented name; the public page will only say "a global investment bank"). About 45,000 people across investment banking, global markets, and asset and wealth management. It is regulated.

Company goals this year:
- Give private wealth advisors 15% more time with clients (about 31 hours a month each today), without adding headcount.
- No serious findings in this year's supervision and records reviews.

## The people

- **Leader: Ines Valcourt**, Head of Wealth Management Operations. Upbeat and keen to move fast. She knows her numbers but assumes some approvals are a formality.
- **Helper: Tariq Benali**, the AI implementation lead.
- **Team affected:** about 1,800 people: 1,200 private wealth advisors, client associates, supervision officers and operations analysts.
- **Approvers:** the wealth division's Chief Risk Officer, the Head of Wealth Management, and the Chief Information Security Officer.

## The use case

Before each client review meeting, a client associate pulls the client's holdings, past meeting notes and recent emails into a prep brief, and the advisor reads and corrects it. Prep takes about 60 minutes a meeting: about 40 for the associate and 20 for the advisor. That comes to about 9,600 meetings a month.

The plan: AI drafts the brief from the same sources. The associate checks it, and the advisor reads and approves it the day before the meeting. Briefs are internal and never go to clients. Cutting prep from 60 to 25 minutes (15 for the associate, 10 for the advisor) gives advisors back about 1,600 hours a month (9,600 meetings × 10 minutes), which is 1.3 hours each. The 15% goal needs about 4.7 hours each (15% of 31 hours), so the briefs deliver a bit over a quarter of it, not all of it. Separately, associates get back about 4,000 hours a month (9,600 × 25 minutes) for client service requests. The plan does not count those hours toward the advisor goal.

## What is planted, and how each flaw is found and fixed

| Flaw | What Ines says | Who challenges it | How she fixes it |
| --- | --- | --- | --- |
| **Permission to use client data not confirmed** (data readiness) | "It's our clients' data and we already hold it, so we're fine to use it." | Risk lead: "Are we allowed to use this data for this, and who said so?" | Compliance and the privacy office approve the use in writing. The tool reads only wealth-division records for that client, nothing from investment banking or markets. Information security approves the tool for client data. No pilot starts without those approvals. |
| **"A human will check" is the only control** (risk; floor) | "The advisor reads every brief before the meeting, so that covers it." | Risk lead: "What exactly does the advisor check, and what stops a wrong figure?" | Figures are copied from the holdings system, never written by the AI. Briefs can't recommend products. Every brief is kept for seven years. Associates check every figure, supervision samples 10% a month, and compliance has signed off the control list. |
| **No way to test brief quality** (success measures; floor) | "Whether a brief is actually good, the advisors will know when they read it." | Risk lead: "How will you test the quality of a brief?" | A written definition of a good brief in four checks, tested on 80 past meetings (91% passed). Supervision scores 40 briefs a week, and 95% must pass; under 95% at a gate means fix, not widen. |

The other dimensions are strong from the start: the value is sized, the task is clearly mapped, there is a named owner with an escalation path, advisors asked for this, and the pilot has widen, fix and stop rules.

## Verdict path

| Dimension (weight) | First draft | After challenges |
| --- | --- | --- |
| Use-case value (1) | 5 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | **2** | 4 |
| Risk and controls (2, floor) | **2** | 4 |
| Human roles and ownership (1, floor) | 4 | 4 |
| Success measures and evals (2, floor) | **2** | 4 |
| Change and adoption (1) | 4 | 4 |
| Rollout and gates (1, floor) | 5 | 5 |
| **Weighted score** | **3.3** | **4.3** |
| **Verdict** | **Not ready** (three floor failures: data, risk, success measures) | **Ready to approve** |

A fixed challenge lifts a dimension by 2 points at most, so data, risk and success measures each go from 2 to 4, not 5. The sum is 5 + 5 + 4 + (4 × 2) + 4 + (4 × 2) + 4 + 5 = 43, and 43 ÷ 10 = 4.3.

Human roles stays at 4 because nobody says how associates' workload targets change. Change stays at 4 because nobody says how the pilot is announced beyond the two pilot offices.

## The two branch points

For each one, the visitor picks how Ines answers. Everything else follows the main path.

**1. Permission to use client data** (floor dimension: no permission, no plan)
- *Revise* (main path): data readiness goes to 4. **Ready to approve, 4.3.**
- *Accept the risk*: "Our client agreements already let us use this data… put it in the risk register with my name on it." Data readiness stays at 2, below its floor. **Not ready, 4.1**: a strong plan is still blocked because the data isn't permitted.
- *Push back*: "Associates already use this exact data… there's nothing new to approve." Data readiness stays at 2, below its floor. **Not ready, 4.1**: a strong plan is still blocked because the data isn't permitted.

**Decided Dec 11 (Alex):** Data and tool readiness became a floor dimension, "no permission, no plan", so this branch now blocks the plan.

**2. How brief quality is tested** (floor dimension)
- *Revise* (main path): success measures go to 4. **Ready to approve, 4.3.**
- *Accept the risk*: "I'd rather start now than spend a month writing a scoring sheet." This stays at 2 and fails the floor. **Not ready, even at 3.9.**
- *Push back*: "The edit rate already is our quality measure." This stays at 2, because edit rate doesn't say whether a brief is correct. **Not ready, 3.9.**

Together the two branches show the difference between weighting, which says how good a plan is, and the floor, which says whether it can go forward: in both, a plan scoring 3.9 to 4.1 overall, above the 3.5 approval line, is still blocked.

## Pilot and gates

The pilot runs for 8 weeks with 60 advisors and their 30 associates in two offices, for review meetings only. Gates are at weeks 4 and 8. It tracks time per brief (60 to 25 minutes), share of briefs heavily edited (35% to 20%; "heavily" means more than a quarter of the text changed) and quality pass rate (91% to 95%).

The rules, all in numbers: widen if prep is under 30 minutes, under 20% of briefs are heavily edited and at least 95% pass; fix and rerun 4 weeks if prep is 30 to 40 minutes, 20% to 35% are heavily edited, or under 95% pass; stop if a brief with a wrong figure reaches a client meeting, prep is over 40 minutes, or more than 35% are heavily edited.

- **Week 3 twist:** quality drops for clients who hold assets through family trusts or several linked accounts.
- **Week 4 gate: fix.** Prep is 31 minutes (30 to 40 band), 24.1% of briefs are heavily edited (20% to 35% band) and quality is 92% (under 95%). The holdings feed adds linked accounts the advisor is already cleared to see, compliance confirms its approval covers that view, and the pilot reruns 4 weeks. Widening here would skip the gate.
- **Week 6 twist (near miss):** three weeks before a meeting, a client emailed a guess at what their portfolio was worth, and the draft brief repeats it in its summary of the client's emails. The associate's check of every figure against the holdings system catches the mismatch the day before the meeting.
- **Week 8 gate: widen.** Prep is 26 minutes, edits 17%, quality 96%, and no wrong figure reached a client. One rule is added: a figure quoted from a client's email is shown next to the holdings-system figure and marked as the client's own. The visitor also sees the "stop" version: had the client's guess reached the meeting as a figure, the pilot halts, whatever the time saved.

## Stereotype and realism check

- **Names:** the bank's name is invented and matched no firm in a web search. The leader and helper have invented names from different backgrounds, and none are reused from the eval cards. Ines is a senior woman in an operations role. Neither person is written as a caricature, and the flaws come from her optimism, not from who she is.
- **Roles:** advisors aren't shown as resisting technology. They asked for it, and some helped design it. Compliance and supervision are shown doing their jobs, not as blockers.
- **Industry:** the bank is neither villain nor hero, and nothing in it points to a real firm.
- **Realism:** 8 review meetings per advisor a month, an hour of prep, records kept for seven years, supervision sampling and info-security approval of the tool are all plausible for a regulated wealth business. The numbers agree across facts, workflow and pilot: 1,200 × 8 = 9,600 meetings; 9,600 × 10 minutes = 1,600 advisor hours, and 1,600 ÷ 1,200 ≈ 1.3 hours per advisor; 15% of 31 hours ≈ 4.7, so the plan covers 1.3 ÷ 4.7 ≈ 29% of the goal; 9,600 × 25 minutes = 4,000 associate hours, counted separately. The brief tool sits on the wealth side of the bank's information barrier and reads nothing from investment banking or markets.
- **Kept apart from the eval set:** the company, people, wording and use case differ from every eval card.
