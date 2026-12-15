# Demo scenario 4: research briefs at a strategy consulting firm

Approved by Alex on Dec 11, 2026; updated Dec 15, 2026 (new name, score rises, pilot rules in numbers). Not yet run or published.

## The company

**Alderway Strategy Group** (invented name; the public page will only say "a strategy consulting firm"). About 15,000 people in 60 offices. Case teams advise large companies on strategy, operations and deals, and a central knowledge and research team supports them. The firm is not regulated, but every engagement comes with client confidentiality terms.

Company goals this year:
- Serve 15% more case teams without adding research staff.
- No client confidentiality incidents.

## The people

- **Leader: Devraj Kalloway**, Global Head of Knowledge and Research. Confident and quick with numbers. He assumes that because the firm wrote its case documents, it is free to reuse them.
- **Helper: Ilse Varrendahl**, the innovation lead.
- **Team affected:** about 640 people: 520 research specialists, knowledge managers, case team managers and confidentiality officers.
- **Approvers:** the General Counsel, the Chief Operating Officer and the Chief Information Security Officer.

## The use case

When a case team starts work, it files a research request. A research specialist then spends about 7 hours on a first-draft brief: about 2.5 searching the knowledge library, 2.5 reading expert-call notes, earlier case documents and market reports, and 2 writing. That comes to about 2,200 briefs a month for roughly 900 active case teams. A case team waits about 4 working days for its first brief: about 3 days for a specialist to be free, and 1 day of work.

The plan: AI writes the first draft, with a source link on every point. The specialist checks and edits it, then sends it to the case team manager. Briefs stay inside the firm. The 3 hours that remain are about 0.5 scoping the request, 2 checking every source link and 0.5 editing. Cutting the work from 7 hours to 3 frees about 8,800 hours a month (2,200 briefs × 4 hours). That is about 12% of the research team's time, and covers most of the goal of serving 15% more case teams. The weekly 10% quality sample takes back about 220 hours a month (220 briefs at about an hour each), so the net is about 8,600 hours.

The knowledge library holds about 186,000 documents: 142,000 from past client cases, 31,000 expert-call notes (27,000 of them from calls on client cases), 9,000 licensed market reports and 4,000 pieces of the firm's own published research.

## What is planted, and how each flaw is found and fixed

| Flaw | What Devraj says | Who challenges it | How he responds |
| --- | --- | --- | --- |
| **Permission to reuse past clients' documents not confirmed** (data readiness; floor) | "We wrote those case documents ourselves, so that knowledge is the firm's to reuse." | Risk lead: "Are we allowed to use one client's case documents to write briefs for other clients? Who said so?" | **He can't fix this yet.** The general counsel's office says most engagement letters limit a client's materials to that client's work, and some let the client veto any reuse. He can't get consent from hundreds of past clients before the pilot. |
| **Review added on top of current work** (human roles) | "Specialists will review the AI drafts on top of their normal request load. It shouldn't add much." | Operator: "Where do specialists find the time to review drafts?" | Review time is part of the 3 hours per brief in each specialist's weekly quota, and it is logged. The freed hours go to a quick-answer desk that case teams have asked for. |
| **No rule for stopping** (rollout; floor) | "At the end of the eight weeks we'll look at how it went and decide whether to keep going." | CFO: "What result means you widen, fix or stop?" | Gates at weeks 4 and 8. Widen if briefs take under 3.5 hours, at least 90% pass the five checks and first briefs arrive in under 3 working days. Stop if under 80% pass, or if any brief that reaches a case team contains another client's information. Anything in between: fix and rerun 4 weeks. |

Everything else is strong from the start. The value is sized, the task is clearly mapped, and every risk has a control: source links on every claim, conflict walls carried over, names removed, and a 10% weekly sample. The quality check has five written checks, a test on 60 past requests and a 90% pass mark. Specialists asked for help with this work, and some of them designed the template.

## Verdict path

| Dimension (weight) | First draft | After challenges (main path) |
| --- | --- | --- |
| Use-case value (1) | 5 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | **2** | **2** |
| Risk and controls (2, floor) | 4 | 4 |
| Human roles and ownership (1, floor) | 3 | 5 |
| Success measures and evals (2, floor) | 5 | 5 |
| Change and adoption (1) | 4 | 4 |
| Rollout and gates (1, floor) | **2** | 4 |
| **Weighted score** | **3.9** | **4.3** |
| **Verdict** | **Not ready** (two floor failures: data, rollout) | **Not ready** (data floor) |

Rollout rises from 2 to 4, not 5: it has one fixed challenge, and one fixed challenge lifts a score by 2 points at most. Human roles rises from 3 to 5, which is within that limit. The arithmetic: 5 + 5 + 2 + (4 × 2) + 5 + (5 × 2) + 4 + 4 = 43, and 43 ÷ 10 = 4.3.

Data stays at 2: the sources, access, a quality sample and the tool's approval are all in place, but the rubric caps data at 2 without permission. Risk is a 4, not a 5, because nobody says the general counsel's office has reviewed the controls. Change is a 4 because nobody says how pilot users' feedback will be heard.

The point of this scenario is that a plan can be well built and still not be approvable. A score of 4.3 does not get past the data floor.

## The two branch points

For each one, the visitor picks how Devraj answers. Everything else follows the main path.

**1. Permission to reuse past clients' documents** (floor dimension: no permission, no plan)
- *Cannot fix yet* (main path): data stays at 2. **Not ready, 4.3.**
- *Revise:* "Then let's narrow it." The pilot draws only on the firm's own published research, the 4,000 expert-call notes from its own practice research, the licensed market reports and public sources. The general counsel's office confirms this in writing, including the report licences. Data readiness goes to 4: not 5, because one fixed challenge lifts a score by 2 points at most, and because the quality sample was taken mostly from the case archive, which is now left out. **Ready to approve, 4.5**, at a smaller scope (45 ÷ 10).
- *Accept the risk:* "Clients hire us for what we've learned across hundreds of cases… put it in the risk register with my name on it." Data stays at 2, because breaking client confidentiality terms isn't a risk one leader can accept. **Not ready, 4.3.**
- *Push back:* "Our consultants already read old case documents for ideas every day." Data stays at 2, because a person reading a document doesn't make reuse across clients allowed. **Not ready, 4.3.**

**2. When to widen, fix or stop** (floor dimension)
- *Revise* (main path): rollout goes to 4. **Not ready, 4.3**, because the data floor still fails. With the narrowed scope from branch 1 it is **Ready to approve, 4.5.**
- *Accept the risk:* "I'd rather judge the results when we see them." Rollout stays at 2. **Not ready**: 4.1 on the main path, and still 4.3 with the narrowed scope.
- *Push back:* "If the drafts are poor we'll know straight away." Rollout stays at 2. **Not ready**: 4.1 on the main path, 4.3 with the narrowed scope.

Together the branches show that no score can make up for a floor failure. The only way to approval is to make the plan smaller.

## Pilot and gates (narrowed-scope branch only)

The pilot runs for 8 weeks with 40 research specialists serving the consumer goods and energy practices in four offices, on first-draft briefs only. Gates are at weeks 4 and 8. It tracks hours per brief (7 to 3), the share of briefs passing the five checks (84% to 90%) and working days to the first brief (4 to 2).

- **Week 3 twist (stale data):** energy briefs lean on market reports more than three years old, and without the case archive there is less to balance them.
- **Week 4 gate: fix.** Briefs take 3.8 hours and arrive in 2.5 working days, but only 86% pass. Drafts now leave out old reports unless the specialist adds them, and the pilot reruns 4 weeks.
- **Week 6 twist (near miss):** a past client's case summary had been misfiled in the firm's own research folder, and a draft quotes it. The specialist spots it before the brief goes out.
- **Week 8 gate: widen.** 3.2 hours, 92% passing, first briefs in 2 working days. The near miss was caught before the brief reached a case team, so the stop rule was not triggered. It is logged, and the folder is checked for other misfiled case documents. The visitor also sees the "stop" version: had that draft reached the case team, the pilot stops, however much time it saved.

## Stereotype and realism check

- **Names:** the firm's name is invented, and a web search found no consulting firm called Alderway Strategy Group. It replaced "Thalvery Strategy Group" on Dec 15 because it is easier to read and say. The leader and helper have invented names, chosen to avoid real public figures, and none come from the eval cards or demo 1. An earlier choice of surname for the helper matched a real academic, so it was replaced.
- **People:** Devraj's blind spot comes from how firms often treat their knowledge as their own, not from who he is. He accepts the legal answer when it comes. The general counsel's office is shown giving a clear answer, not blocking for the sake of it.
- **Roles:** research specialists aren't shown as resisting technology. They named first drafts as the most repetitive part of their week, and some designed the template. Case teams are shown as busy and waiting on research, not as careless.
- **Industry:** consulting is shown as neither villain nor hero, and nothing points to a real firm. The firm's size, office count and structure are generic.
- **Realism:** about 900 active case teams each asking for 2 to 3 briefs a month gives 2,200 briefs. 520 specialists × about 140 hours a month is about 72,800 hours, so 8,800 hours saved is about 12%. Engagement letters that limit reuse of client materials, conflict walls between teams serving competitors, and licences on paid market reports are all common in this industry. The numbers agree across the facts, the workflow and the pilot: 2.5 + 2.5 + 2 = 7 hours today and 0.5 + 2 + 0.5 = 3 with AI; 3 + 1 = 4 working days today and 1 + 1 = 2 as the target; 40 pilot specialists × 2,200 ÷ 520 ≈ 169 briefs a month, about 39 a week, of which knowledge managers score 25.
- **Kept apart from the eval set:** the company, people, wording and use case differ from every eval card. The two consulting cards cover proposal drafting and meeting notes; this one covers research briefs.
