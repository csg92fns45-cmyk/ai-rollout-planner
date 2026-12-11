# Demo scenario 5: renewal-risk briefs at a PE-backed software company

Approved by Alex on Dec 11, 2026. Not yet run or published. Every name, number and detail is invented.

## The company

**Quenderly Software** (invented name), owned by **Merrowgate Capital** (invented name). The public page will only say "a PE firm and its software portfolio company". Quenderly has about 1,200 people and sells subscription scheduling and field-service software to mid-sized businesses: about 2,400 customer accounts on annual contracts, roughly $260M a year in recurring revenue. It is not regulated. Merrowgate runs an AI program across all the companies it owns.

Company goals this year:
- Lift gross revenue retention (the share of renewing revenue kept) from 88% to 91%.
- Hold customer success cost flat while the customer base grows.

## The people

- **Leader: Odile Varnham**, Chief Executive Officer of Quenderly. Confident and quick. She knows her retention numbers well, but she is inclined to go along with the owner's program on who owns the work and how it launches.
- **Helper: Gideon Halloran**, operating partner at Merrowgate and a Quenderly board member, who runs the portfolio-wide AI program.
- **Team affected:** about 95 people in customer success: 70 customer success managers (CSMs), team managers, operations analysts and the VP of Customer Success, Kofi Arrandale.
- **Approvers:** the operating partner (for the board), the Chief Financial Officer, the General Counsel and the Head of Security.

## The use case

When a renewal is 90 days away, the CSM spends about 3 hours pulling product usage, a year of support tickets, survey scores and billing notes into a renewal-risk brief with a risk rating and a save plan. Their team manager reviews it in the weekly renewal call. That comes to about 600 renewals a quarter, or roughly $65M of recurring revenue.

The plan: AI drafts the brief from the same sources. The CSM edits and approves it and sets the final risk rating. Briefs are internal and never go to customers. Cutting a brief from 3 hours to 1 frees about 1,200 CSM hours a quarter (600 × 2 hours) for save plans on at-risk accounts. Each point of retention is worth about $2.6M a year.

## What is planted, and how each flaw is found and answered

| Flaw | What Odile says | Who challenges it | How she answers (main path) |
| --- | --- | --- | --- |
| **No owner** (human roles; floor) | "Ownership sits with the portfolio AI program and our customer success leadership together." | Risk lead: "When a brief is wrong, who exactly is accountable?" | **Fixes it.** Kofi Arrandale, VP of Customer Success, owns it and answers for quality and the numbers. The program supplies the tooling but doesn't own the briefs. |
| **Success is "saves time"** (success measures; floor) | "CSMs get their afternoons back and we stop getting surprised by churn." | CFO: "What's the target, and how would anyone tell a good brief from a bad one?" | **Fixes it.** Target: 3 hours to 1. A written definition of a good brief, tested on 60 past renewals (85% passed; it flagged 21 of the 24 that churned). Customer success operations scores 20 briefs a week, and 90% must pass. |
| **Big-bang launch** (rollout; floor) | "Gideon's program switches it on for every portfolio company's customer success team on the same day... all 70 CSMs at once. We'll see how it goes." | Operator: "Why everyone at once, and what would make you stop?" | **Accepts the risk.** "I won't be the company that holds it up. Put it in the risk register with my name on it." |

The other dimensions are strong from the start: the value is sized and tied to the retention goal, the task is clearly mapped, the data is permitted and checked and the tool is approved (it runs in Quenderly's own cloud account, and no data goes to the owner or other portfolio companies), each named risk has a control, and CSMs asked for this and helped design it.

## Verdict path

| Dimension (weight) | First draft | After challenges |
| --- | --- | --- |
| Use-case value (1) | 5 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | 5 | 5 |
| Risk and controls (2, floor) | 4 | 4 |
| Human roles and ownership (1, floor) | **2** | 4 |
| Success measures and evals (2, floor) | **2** | 5 |
| Change and adoption (1) | 4 | 4 |
| Rollout and gates (1, floor) | **2** | **2** |
| **Weighted score** | **3.5** | **4.3** |
| **Verdict** | **Not ready** (three floor failures: human roles, success measures, rollout) | **Not ready** (one floor failure: rollout) |

The first draft scores 3.5 overall, which would be enough to approve, but three floors fail. After the challenges the plan scores 4.3 and is still **Not ready**: the leader can accept a risk on the record, but a floor can't be cleared that way. This is the scenario where the tool says no to a powerful sponsor.

Risk stays at 4 because nobody says who checks that source links and name removal keep working once it's running. Human roles stays at 4 because nobody says how CSMs' time saved is counted. Change stays at 4 because nobody says how CSMs' feedback on the briefs is collected.

## The two branch points

For each one, the visitor picks how Odile answers. Everything else follows the main path.

**1. Launching everywhere at once** (floor dimension). This is the path to yes.
- *Revise*: "We start here, not across the portfolio. Kofi Arrandale, who owns this, runs a 6-week pilot with our 20 mid-market CSMs... widen to all 70 of our CSMs if briefs take under 90 minutes and 90% pass; otherwise fix and rerun. Stop if a brief with a wrong figure reaches a renewal call. The rest of the portfolio waits for our results." Rollout goes to 5. **Ready to approve, 4.6.**
- *Accept the risk* (main path): rollout stays at 2. **Not ready, 4.3.**
- *Push back*: "The vendor has run this at other companies... six weeks of piloting just delays the retention gains." Another company's results aren't a pilot here. **Not ready, 4.3.**

**2. Who owns it** (floor dimension)
- *Revise* (main path): the VP of Customer Success owns it; human roles go to 4. Still **Not ready, 4.3**, because the launch is still everywhere at once.
- *Accept the risk*: "Ownership stays shared between Gideon's program and our customer success leadership for now." Human roles stay at 2; two floors fail. **Not ready, 4.1.**
- *Push back*: "Giving it one owner here would cut against how the program is meant to work." Same result. **Not ready, 4.1.**

Together the branches show that a plan can be good on every average and still not go forward. The fix isn't to slow AI down: it's to name one person in charge and prove it at one company first.

## Pilot and gates (approvable path only)

The pilot runs for 6 weeks with 20 of the 70 CSMs (the mid-market team), on renewal-risk briefs only, run by the VP of Customer Success. Gates are at weeks 3 and 6. It tracks time per brief (180 to 60 minutes) and the quality pass rate (85% to 90%).

- **Week 2 twist (out-of-date data):** usage for accounts moved to the new pricing tier arrives a week late, so some briefs flag healthy accounts as losing users.
- **Week 3 gate: fix.** Briefs take 70 minutes, but only 84% pass. The brief now shows the date of its usage data, the data team fixes the feed, and the pilot reruns three weeks.
- **Week 5 twist (strong results):** briefs are down to 55 minutes and 94% pass. The operating partner asks to switch it on across the portfolio now.
- **Week 6 gate: widen.** 55 minutes, 93% passing, no wrong figure in a renewal call. The plan widens to all 70 CSMs at Quenderly only. Each other portfolio company needs its own plan and pilot. The visitor also sees the "stop" version: had it gone portfolio-wide at week 5 and a wrong figure reached a renewal call, the pilot halts, whatever the time saved.

## Stereotype and realism check

- **Names:** both company names are invented, and a web search found no firm with either name. The CEO, operating partner and VP have invented names from different backgrounds, and none are reused from the eval cards or demo 1. Odile is a woman CEO. She is capable and not a pushover; her flaws come from wanting to keep pace with the owner's program, not from who she is.
- **Private equity:** Merrowgate is not the villain. Its program is a reasonable push for results, and it respects the data boundary (no customer data goes to the owner or other companies). The flaw is the launch plan, not the owner's motives. Gideon is never quoted being careless or cost-cutting. His week 5 request is the kind of enthusiasm any sponsor might show after strong early numbers.
- **Roles:** CSMs aren't shown resisting change. They asked for help with renewal prep and helped design the brief. The General Counsel and Head of Security are shown doing their jobs, not as blockers. The plan says plainly that no CSM's book size or targets change, which addresses the common worry about owner-led AI programs without making it the story.
- **Industry:** a mid-sized B2B software company with annual contracts is ordinary and doesn't point to any real firm.
- **Realism:** 70 CSMs on 2,400 accounts is about 34 accounts each, and 600 renewals a quarter is about 9 per CSM. A 3-hour risk brief, a 90-day renewal window and 88% gross retention are all plausible for a mid-market software company. The numbers agree across facts, workflow and pilot: 2,400 accounts ÷ 4 = 600 renewals a quarter. 600 × 3 hours = 1,800 hours, and 600 × 2 hours saved = 1,200 hours. One retention point on $260M is $2.6M. The 20-CSM pilot produces about 13 briefs a week, so scoring 20 a week covers every pilot brief.
- **Kept apart from the eval set:** the company, people, wording and use case differ from every eval card and from demo 1. The co-exec-briefings use case is adapted here to renewal briefs. One eval card uses the same base use case for executive briefings, with different content.

## Decisions for Alex

1. **The main path ends Not ready.** Unlike demo 1, the visitor reaches "Ready to approve" only through the rollout branch's "revise". Is that the story you want for the sponsor scenario?
2. **Rollout "revise" scores 5.** It covers scope, duration, gate rules and all three outcomes. A 4 is arguable because the rerun length isn't stated. Either score gives Ready to approve (4.6 or 4.5).
3. **The owner branch is "Not ready" on every response**, because the main path keeps the big-bang launch. It shows two floors failing at once. The alternative is to branch on success measures, which would also be Not ready on every response.
4. **Helper role:** the schema has no "operating partner" role, so Gideon is filed as "AI or transformation lead".
