# Demo scenario 5: renewal-risk briefs at a PE-backed software company

Approved by Alex on Dec 11, 2026; updated Dec 15, 2026 (new name, score rises, pilot rules in numbers). Not yet run or published. Every name, number and detail is invented.

## The company

**Rowanby Software** (invented name), owned by **Merrowgate Capital** (invented name). The public page will only say "a PE firm and its software portfolio company". Rowanby has about 1,200 people and sells subscription scheduling and field-service software to mid-sized businesses: about 2,400 customer accounts on annual contracts, roughly $260M a year in recurring revenue. It is not regulated. Merrowgate runs an AI program across all the companies it owns.

Company goals this year:
- Lift gross revenue retention (the share of renewing revenue kept) from 88% to 91%.
- Hold customer success cost flat while the customer base grows.

## The people

- **Leader: Odile Varnham**, Chief Executive Officer of Rowanby. Confident and quick. She knows her retention numbers well, but she is inclined to go along with the owner's program on who owns the work and how it launches.
- **Helper: Gideon Halloran**, operating partner at Merrowgate and a Rowanby board member, who runs the portfolio-wide AI program.
- **Team affected:** about 95 people in customer success: 70 customer success managers (CSMs), team managers, operations analysts and the VP of Customer Success, Emeka Arrandale.
- **Approvers:** the operating partner (for the board), the Chief Financial Officer, the General Counsel and the Head of Security.

## The use case

When a renewal is 90 days away, the CSM spends about 3 hours pulling product usage, a year of support tickets, survey scores and billing notes into a renewal-risk brief with a risk rating and a save plan (the steps to keep the customer). Their team manager reviews it in the weekly renewal call. That comes to about 600 renewals a quarter, or roughly $65M of recurring revenue.

The plan: AI drafts the brief from the same sources. The CSM edits and approves it and sets the final risk rating. Briefs are internal and never go to customers. Cutting a brief from 3 hours to 1 frees about 1,200 CSM hours a quarter (600 × 2 hours) for save plans on at-risk accounts. Each point of retention is worth about $2.6M a year.

Where the time goes: today's 3 hours is about 2 pulling the data and 1 on the risk rating and save plan. With AI the hour is about 15 minutes checking the figures against their sources and 45 minutes on the rating and save plan. The tool costs about $8,000 a month, and manager review adds about 150 hours a quarter (600 × 15 minutes), so the net is about 1,050 hours.

## What is planted, and how each flaw is found and answered

| Flaw | What Odile says | Who challenges it | How she answers (main path) |
| --- | --- | --- | --- |
| **No owner** (human roles; floor) | "Ownership sits with the portfolio AI program and our customer success leadership together." | Risk lead: "When a brief is wrong, who exactly is accountable?" | **Fixes it.** Emeka Arrandale, VP of Customer Success, owns it and answers for quality and the numbers. The program supplies the tooling but doesn't own the briefs. |
| **Success is "saves time"** (success measures; floor) | "CSMs get their afternoons back and we stop getting surprised by churn." | CFO: "What's the target, and how would anyone tell a good brief from a bad one?" | **Fixes it.** Target: 3 hours to 1. A written definition of a good brief, tested on 60 past renewals, where 24 customers left and 36 renewed: 85% of the AI briefs passed, they flagged 21 of the 24 who left, and they wrongly flagged 5 of the 36 who renewed. Customer success operations scores up to 20 briefs a week, every brief if there are fewer, and 90% must pass. |
| **Big-bang launch** (rollout; floor) | "Gideon's program switches it on for every portfolio company's customer success team on the same day... all 70 CSMs at once. We'll see how it goes." | Operator: "Why everyone at once, and what would make you stop?" | **Accepts the risk.** "I won't be the company that holds it up. Put it in the risk register with my name on it." |

The other dimensions are strong from the start: the value is sized and tied to the retention goal, the task is clearly mapped, the data is permitted and checked and the tool is approved (it runs in Rowanby's own cloud account, and no data goes to the owner or other portfolio companies), each named risk has a control, and CSMs asked for this and helped design it.

## Verdict path

| Dimension (weight) | First draft | After challenges |
| --- | --- | --- |
| Use-case value (1) | 5 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | 5 | 5 |
| Risk and controls (2, floor) | 3 | 3 |
| Human roles and ownership (1, floor) | **2** | 4 |
| Success measures and evals (2, floor) | **2** | 4 |
| Change and adoption (1) | 4 | 4 |
| Rollout and gates (1, floor) | **2** | **2** |
| **Weighted score** | **3.3** | **3.9** |
| **Verdict** | **Not ready** (three floor failures: human roles, success measures, rollout) | **Not ready** (one floor failure: rollout) |

The first draft scores 3.3 overall (33 ÷ 10) and three floors fail. After the challenges the plan scores 3.9 (39 ÷ 10: 5 + 5 + 5 + 3 × 2 + 4 + 4 × 2 + 4 + 2) and is still **Not ready**: the leader can accept a risk on the record, but a floor can't be cleared that way. This is the scenario where the tool says no to a powerful sponsor.

Success measures rises from 2 to 4 and no further: one fixed challenge can lift a score by 2 points at most, even though the answer covers the whole checklist. Risk is 3 because each of the three risks has a control, but nobody says who checks that source links and name removal keep working once it's running. Human roles rises from 2 to 4 and no further, because nobody says how CSMs' time saved is counted. Change stays at 4 because nobody says how CSMs' feedback on the briefs is collected.

## The two branch points

For each one, the visitor picks how Odile answers. Everything else follows the main path.

**1. Launching everywhere at once** (floor dimension). This is the path to yes.
- *Revise*: "We start here, on our own date. Emeka Arrandale, who owns this, runs a 6-week pilot with our 20 mid-market CSMs, renewal briefs only. At week 3 and week 6: widen to all 70 of our CSMs if briefs take under 90 minutes and at least 90% pass. Stop if under 75% pass or a wrong figure from a brief reaches a customer. Anything in between: fix and rerun 3 weeks." Rollout goes from 2 to 4, the most one fixed challenge allows. **Ready to approve, 4.1** (43 ÷ 10).
- *Accept the risk* (main path): rollout stays at 2. **Not ready, 3.9.**
- *Push back*: "The vendor has run this at other companies... six weeks of piloting just delays the retention gains." Another company's results aren't a pilot here. **Not ready, 3.9.**

**2. Who owns it** (floor dimension)
- *Revise* (main path): the VP of Customer Success owns it; human roles go to 4. Still **Not ready, 3.9**, because the launch is still everywhere at once.
- *Accept the risk*: "Ownership stays shared between Gideon's program and our customer success leadership for now." Human roles stay at 2; two floors fail. **Not ready, 3.7.**
- *Push back*: "Giving it one owner here would cut against how the program is meant to work." Same result. **Not ready, 3.7.**

Together the branches show that a plan can be good on every average and still not go forward. The fix isn't to slow AI down: it's to name one person in charge and prove it at one company first.

## Pilot and gates (approvable path only)

The pilot runs for 6 weeks with 20 of the 70 CSMs (the mid-market team), on renewal-risk briefs only, run by the VP of Customer Success. That is about 13 briefs a week, and customer success operations scores every one, so each gate reads 39 briefs. Gates are at weeks 3 and 6. It tracks time per brief (180 to 60 minutes) and the quality pass rate (85% to 90%).

The rules, the same at both gates: widen to all 70 CSMs if briefs take under 90 minutes and at least 90% pass. Stop if under 75% pass or a wrong figure from a brief reaches a customer. Anything in between: fix and rerun 3 weeks. On 39 briefs, 36 or more passing can widen, 30 to 35 is a fix, and 29 or fewer stops.

- **Week 2 twist (out-of-date data):** usage for accounts moved to the new pricing tier arrives a week late, so some briefs flag healthy accounts as losing users. Team managers catch them in the renewal call, before any CSM speaks to a customer.
- **Week 3 gate: fix.** Briefs take 70 minutes, but only 33 of the 39 briefs pass (85%), 3 short of the 36 needed. The brief now shows the date of its usage data, the data team fixes the feed, and the pilot reruns 3 weeks.
- **Week 5 twist (strong results):** briefs are down to 55 minutes and 12 of the week's 13 pass. The operating partner asks Rowanby to switch it on for all 70 CSMs a week before the gate. Odile waits for the gate.
- **Week 6 gate: widen.** 55 minutes, 36 of 39 passing (92%), and no wrong figure reached a customer. The plan widens to all 70 CSMs at Rowanby only. Each other portfolio company needs its own plan, its own data permission and its own pilot. The visitor also sees the "stop" version: a CSM quotes a wrong usage figure from a brief to a customer, and the pilot ends, whatever the time saved.

## Stereotype and realism check

- **Names:** both company names are invented, and a web search found no software firm called Rowanby Software. It replaced "Quenderly Software" on Dec 15 because it is easier to read and say. The CEO, operating partner and VP have invented names from different backgrounds, and none are reused from the eval cards or the other demos. The VP's first name was changed on Dec 15 because demo 3's leader had the same one. Odile is capable and not a pushover; her flaws come from wanting to keep pace with the owner's program, not from who she is.
- **Private equity:** Merrowgate is not the villain. Its program is a reasonable push for results, and it respects the data boundary (no customer data goes to the owner or other companies). The flaw is the launch plan, not the owner's motives. Gideon is never quoted being careless or cost-cutting. His week 5 request is the kind of enthusiasm any sponsor might show after strong early numbers.
- **Roles:** CSMs aren't shown resisting change. They asked for help with renewal prep and helped design the brief. The General Counsel and Head of Security are shown doing their jobs, not as blockers. The plan says plainly that no CSM's number of accounts or targets change, which addresses the common worry about owner-led AI programs without making it the story.
- **Industry:** a mid-sized B2B software company with annual contracts is ordinary and doesn't point to any real firm.
- **Realism:** 70 CSMs on 2,400 accounts is about 34 accounts each, and 600 renewals a quarter is about 9 per CSM. A 3-hour risk brief, a 90-day renewal window and 88% gross retention are all plausible for a mid-market software company. The numbers agree across facts, workflow and pilot: 2,400 accounts ÷ 4 = 600 renewals a quarter. 600 × 3 hours = 1,800 hours, and 600 × 2 hours saved = 1,200 hours. One retention point on $260M is $2.6M. The 20-CSM pilot produces about 13 briefs a week (600 × 20 ÷ 70, over 13 weeks), fewer than the 20 a week scored at full scale, so every pilot brief is scored: 39 at each gate.
- **Kept apart from the eval set:** the company, people, wording and use case differ from every eval card and from demo 1. The co-exec-briefings use case is adapted here to renewal briefs. One eval card uses the same base use case for executive briefings, with different content.

## Changed on Dec 15, 2026

1. **Name.** Quenderly Software became Rowanby Software. The owner, Merrowgate Capital, keeps its name. The VP of Customer Success became Emeka Arrandale.
2. **Score rises.** One fixed challenge lifts a score by 2 points at most. Success measures after the fix is 4, not 5, so the main path is 4.1, not 4.3. Rollout on the "revise" branch is 4, not 5, so that branch is 4.3, not 4.6; it is still Ready to approve. The ownership branch's other two answers are 3.9, not 4.1.
3. **Pilot rules in numbers.** The rules now give every band: widen, stop, and "anything in between" as fix, with the rerun length as a digit.
4. **Stop rule.** It used to fire when a wrong figure reached the renewal call, which is the internal review where managers are meant to catch wrong figures. It now fires when a wrong figure reaches a customer.
5. **Quality sample.** The plan scored 20 briefs a week, but the pilot writes about 13. It now says up to 20, and every brief if there are fewer. The test on 60 past renewals now says how many customers left, how many of those were flagged, and how many who renewed were flagged wrongly. Each gate now reads an exact count: 33 of 39 (85%) at week 3 and 36 of 39 (92%) at week 6.
6. **One company.** The week 5 request and the week 6 "stop" story used to move to the whole portfolio. They now stay inside Rowanby, the only company this plan covers.

Still open from Dec 11: the schema has no "operating partner" role, so Gideon is filed as "AI or transformation lead".
