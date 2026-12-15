# Demo scenario 2: battlecards and launch messaging at an AI data platform company

Approved by Alex on Dec 11, 2026; updated Dec 15, 2026 (new name, score rises, pilot stop). Not yet run or published. Every name, number and detail is invented.

## The company

**Pinewell Data** (invented name; the public page will only say "an AI data platform company"). About 7,000 people. It sells a data platform to enterprise data teams, with four product areas: integration, governance, analytics and model operations. Most deals involve some of about ten competitors. It is not regulated.

Company goals this year:
- Raise the win rate in deals against competitors from 29% to 33%.
- Get launch materials to sellers at least two weeks before every launch.
- Keep sales and marketing headcount flat while the number of launches grows.

## The people

- **Leader: Teodor Akinyemi**, VP of Product Marketing. Confident and quick. He knows his numbers well but treats risk as something brand review already handles.
- **Helper: Maren Solberg**, a product marketing director who runs the pilot as its program manager.
- **Team affected:** 42 people: 28 product marketing managers (PMMs), product marketing directors, competitive intelligence analysts and brand reviewers. About 1,400 sellers use the battlecards.
- **Approvers:** the Chief Marketing Officer, the General Counsel and the Chief Information Security Officer.

## The use case

A battlecard is a short guide that tells sellers how to win against a named competitor. Each quarter the PMMs update 40 of them, covering 10 competitors, at about 6 hours each. They also write messaging for about 9 product launches, at about 16 hours each.

The plan: AI writes the first draft from the company's competitive intelligence library, positioning documents, release notes and win/loss interview summaries (with customer names removed). The PMM edits and approves it. Battlecards then go to the sellers' content hub. Launch messaging goes to Teodor for sign-off and then to brand review. Every figure here is per quarter. Today: 40 × 6 + 9 × 16 = 384 hours. With drafts at 2.5 and 7 hours: 40 × 2.5 + 9 × 7 = 163 hours. That frees 221 hours a quarter. The plan puts 200 of them into updating every battlecard monthly, not quarterly: 120 updates a quarter in place of 40, so 80 extra updates at 2.5 hours each.

Where the time goes: a battlecard's 6 hours today is about 2 hours pulling intelligence and 4 hours writing. With AI it is 0.5 hours setting up the draft and 2 hours checking and editing it. A launch pack's 16 hours is about 5 and 11 today, and 2 and 5 with AI.

## What is planted, and how each flaw is found and fixed

| Flaw | What Teodor says | Who challenges it | How he fixes it |
| --- | --- | --- | --- |
| **Risks not named** (risk; floor) | "Honestly, I see the risk here as low. Battlecards are internal sales material, and launch messaging goes through the usual brand review." | Risk lead: "What's the worst thing a draft could say about a competitor, and what stops it?" | He names four risks: a wrong claim about a competitor, a comparison made public without legal review, unreleased features in public copy, and off-brand tone. Every claim about a competitor needs a dated source or it's cut, and no competitor prices are stated. Product counsel reviews any comparison that goes outside the company. Public copy covers released features only. The intelligence lead checks 10 battlecards a month, and counsel signed off the list. |
| **Review piled on top of current work** (human roles) | "The PMMs will review the AI drafts on top of what they do now. It's a few extra minutes each, so nothing else needs to change." | Operator: "Who reviews these drafts, and what comes off their plate?" | PMMs stop writing first drafts, so reviewing replaces drafting. Their plans count 2 hours per battlecard and 5 per launch pack. Counsel reviews only comparisons going outside, about 10 a month at about 1.5 hours each, with a 2-day turnaround and 4 extra hours a week set aside. |
| **No rule for widening or stopping** (rollout; floor) | "…for about two months. Then we'll see how it goes and roll it out to everyone." | CFO: "What result tells you to widen this, fix it or stop spending?" | Gates at weeks 4 and 8. Widen to all 40 battlecards and every launch if drafts take under 3 hours, at least 90% pass the checklist and under 25% are heavily edited. Fix and rerun 4 weeks if drafts take 3 hours or more, 80% to under 90% pass, or 25% to 45% are heavily edited. Stop if under 80% pass, over 45% are heavily edited, or a draft with an unsupported claim about a competitor is approved, even if counsel catches it. |

The rest is strong from the start. The value is sized and tied to the win-rate goal, and the task is clearly mapped. Permission to use the data is confirmed in writing, analyst reports the license doesn't allow are kept out, and security approved the tool. There is a written checklist for a good battlecard with a 90% pass mark, and the team asked for this.

## Verdict path

| Dimension (weight) | First draft | After challenges |
| --- | --- | --- |
| Use-case value (1) | 5 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | 5 | 5 |
| Risk and controls (2, floor) | **2** | 4 |
| Human roles and ownership (1, floor) | 3 | 4 |
| Success measures and evals (2, floor) | 5 | 5 |
| Change and adoption (1) | 4 | 4 |
| Rollout and gates (1, floor) | **2** | 4 |
| **Weighted score** | **3.8** | **4.5** |
| **Verdict** | **Not ready** (two floor failures: risk and rollout) | **Ready to approve** |

Risk and rollout each rise from 2 to 4, not 5. Each has one fixed challenge, and one fixed challenge lifts a score by 2 points at most, even when the fix covers the whole checklist. The arithmetic: 5 + 5 + 5 + (4 × 2) + 4 + (5 × 2) + 4 + 4 = 45, and 45 ÷ 10 = 4.5.

Human roles rises from 3 to 4 and no further because nobody says who acts when the tool is down in a launch week, or when a seller reports a wrong battlecard. Change stays at 4 because nobody says how sellers will be told which battlecards were drafted with AI.

The first draft scores 3.8, which would be "Ready to approve" on points alone. It is still "Not ready", because two floor dimensions fail.

## The two branch points

For each one, the visitor picks how Teodor answers. Everything else follows the main path.

**1. What could go wrong with claims about competitors** (floor dimension)
- *Revise* (main path): risk goes to 4. **Ready to approve, 4.5.**
- *Accept the risk*: "Battlecards are internal and brand already reviews launches… log it in the risk register under my name." Risk stays at 2, below its floor. **Not ready, 4.1.** Accepting a risk that nobody has named doesn't close the gap.
- *Push back*: "The AI writes the same kind of content we write today, so the risk is no different." Risk stays at 2, because the AI can invent a competitor feature that a PMM never would. **Not ready, 4.1.**

**2. When to widen, fix or stop** (floor dimension)
- *Revise* (main path): rollout goes to 4. **Ready to approve, 4.5.**
- *Accept the risk*: "I need room to adjust… I'll decide on widening from what I see." Rollout stays at 2, below its floor. **Not ready, 4.3.**
- *Push back*: "If the drafts are good, the team will tell me, and we'll expand." Rollout stays at 2. **Not ready, 4.3.**

Like demo 1, both branches show the floor at work. A plan that scores 4.1 to 4.3 overall is still blocked. Here the blocks come from risk and rollout, not from data and quality.

## Pilot and gates

The pilot runs for 8 weeks with 8 PMMs on the integration and governance products. It covers their 12 battlecards, updated monthly, and next quarter's 2 launches. Gates are at weeks 4 and 8. It tracks hours per battlecard draft (6 to 2.5), the share of drafts passing the checklist (80% to 90%) and the share heavily edited (45% to 25%). Heavily edited means the PMM rewrote more than 30% of the text.

- **Week 3 twist (out-of-date data):** a competitor renames its product tiers. The intelligence entry hasn't caught up, so three drafts compare against tiers that no longer exist. The dated-source rule flags them before any PMM approves them.
- **Week 4 gate: fix.** Drafts take 3.4 hours, 84% pass and 31% are heavily edited. The intelligence team now updates entries within two days of a competitor release, the tool won't use entries older than 90 days, and the pilot reruns 4 weeks. Widening here would skip the gate.
- **Week 8 twist (near miss, a stop event):** the draft pack for the pilot's second launch says the new connector is "twice as fast as" a named competitor, from an internal test that was never cleared for publication. The PMM approves it and Teodor signs it off. Counsel catches the line before anything goes out, and the launch pack is held that day.
- **Week 8 gate: stop.** The gate is held that same week, so the pilot stops in the week of the incident. Drafts take 2.7 hours, 92% pass and 23% are heavily edited, which would meet every widen mark. But Teodor's own stop rule covers an unsupported competitor claim that is approved, even if counsel catches it. So the pilot stops. Before any restart, counsel reviews the controls, and speed or cost comparisons with a named competitor need a test counsel has cleared for publication, checked before the PMM approves. The lesson: the stop rule has to be applied honestly even when the numbers look good.

The plan is Ready to approve and the pilot is still halted. Both are the system working: the plan had a stop rule, and the pilot obeyed it.

## Stereotype and realism check

- **Names:** "Pinewell Data" is invented, and a web search found no data or software firm with that name. It replaced "Tamsorrel Data" on Dec 15 because it is easier to read and say. The leader and helper have invented names from different backgrounds, and none are reused from demo 1 or the eval cards. Teodor's flaw comes from confidence about his own team's habits, not from who he is.
- **Roles:** product marketers aren't shown as careless or as writing hype. Their quality checklist is thorough; they just haven't thought about legal exposure. Legal and security do their jobs, quickly, and aren't shown as blockers. Sellers aren't shown as misusing materials.
- **Industry:** the company is neither villain nor hero. It's a generic data platform vendor with no detail that points to a real firm. Competitors are never named.
- **Realism:** 40 battlecards for 10 competitors across four product areas, about 9 launches a quarter, 28 PMMs for a 7,000-person company, a 29% competitive win rate and battlecards opened in 38% of competitive deals are all plausible for enterprise software. Analyst-report licenses that forbid AI use, and counsel reviewing comparative claims, are common practice. So is counsel refusing a speed claim against a named competitor that rests on an unpublished internal test: such claims need a test the company can show, and many data platform licences forbid publishing test results without the vendor's consent. The numbers agree across facts, workflow and pilot: 40 × 6 + 9 × 16 = 384 hours a quarter today, and 40 × 2.5 + 9 × 7 = 163 hours, so 221 hours a quarter are freed; monthly updates for all 40 battlecards are 120 a quarter, and the 80 extra take 80 × 2.5 = 200 hours. The pilot's 12 battlecards are updated monthly because that is the pace the plan is aiming for. Counsel's 4 hours a week covers about 10 comparisons a month at about 1.5 hours each. The checks fit the pilot's volume: the intelligence lead scores every pilot draft (about 13 per four-week block) and audits 10 battlecards a month.
- **Kept apart from the eval set:** eval card 1 also uses AI to draft marketing copy, but for a 40-person company, with different weaknesses (AI for its own sake, a vague area, "saves time", no stop rule) and different wording. This scenario shares no names, numbers or sentences with it or with demo 1.
