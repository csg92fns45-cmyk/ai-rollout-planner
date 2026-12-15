# Demo scenario 6: security questionnaire answers at a large enterprise software company

Approved by Alex on Dec 11, 2026; updated Dec 15, 2026 (new name, pilot rules in numbers, time and cost split). Not yet run or published. Every name, number and detail is invented.

## The company

**Sablewood Software** (invented name; the public page will only say "a large enterprise software company"). About 30,000 people. It sells finance and supply-chain planning software to large businesses. Many of its customers are banks, insurers and hospitals, and they send long security and compliance questionnaires before they sign. The company itself is not regulated.

Company goals this year:
- Make the average enterprise sales cycle 18 days shorter.
- Win more new enterprise customers without hiring more presales staff.
- Never sign a security commitment the company can't keep.

## The people

- **Leader: Nadia Farrow**, VP of Sales Operations. Precise and well prepared. She has the numbers, the approvals and the rules written down before anyone asks.
- **Helper: Samuel Adjei**, the program manager who runs the pilot desk and the weekly updates.
- **Team affected:** about 700 people: 600 sales engineers, 14 security assurance analysts, deal desk specialists and commercial counsel.
- **Approvers:** the Chief Revenue Officer, the Chief Information Security Officer and the General Counsel.

## The use case

During a deal, a customer sends a questionnaire of about 220 questions on how the company protects their data. Today a sales engineer and a security assurance analyst answer every question by hand: about 22 hours of work and 9 business days per questionnaire, for about 130 questionnaires a month.

The plan: the AI drafts each answer from the approved answer library (2,300 answers, each with an owner in security assurance) and shows which library answer it used. If no approved answer fits, it marks the question "no approved answer" and sends it to an analyst. It never writes its own security claim. The engineer and the analyst review their sections, legal checks anything that commits the company, and the deal desk sends it back. Going from 22 to 9 hours frees about 1,690 hours a month (130 × 13 hours), and going from 9 to 4 days takes 5 days off each of those deals.

Where the time goes: today's 22 hours is about 15 for the sales engineer and 7 for the analyst; the 9 hours is about 5 and 4, and review of the drafts is inside them. Of today's 9 days, about 3 are the work, 4 are waiting for an analyst and 2 are legal review and the deal desk; the 4 days is about 1.5, 1.5 and 1. The tool costs about $12,000 a month. The weekly 10% re-check and the 60-answer sample add about 260 analyst hours a month (2,860 answers and 260 answers at about 5 minutes each), so the net is about 1,430 hours.

## What is planted

Nothing. This is a strong card: every dimension meets the rubric's strong example, including all five floors.

| Dimension | What Nadia says (shortened) |
| --- | --- |
| Use-case value | 130 questionnaires a month at 22 hours; 9 hours frees about 1,690 hours a month and 5 days per deal, toward an 18-day shorter sales cycle. |
| Workflow fit | About 220 questions each, answered by hand today; AI drafts from the library, then engineer and analyst review, legal, deal desk. |
| Data and tool readiness (floor) | Library and archive owners named and read-only access confirmed; legal permission in writing; information security approved the tool; 300 library answers checked and the out-of-date 7% re-approved. |
| Risk and controls (floor) | Four risks named, each with a control (a wrong claim covers certifications too): library-only answers with the source shown, a locked list for certifications, the tool kept in the company's own cloud account, names removed, a weekly 10% re-check. The compliance chief signed off the control list. |
| Human roles and ownership (floor) | Nadia owns it; three approval points; expert queue within two days; manual fallback; analysts' targets changed. |
| Success measures and evals (floor) | 22 hours, 9 days, 1.2% corrections today, with targets for each; a written definition of a good answer, tested on 400 past questions (93% passed); 60 answers scored weekly, 95% must pass. |
| Change and adoption | Engineers and analysts asked for it; nine co-designers are champions; training on when to turn a draft down; all-hands, weekly and monthly updates; feedback reviewed every Thursday. |
| Rollout and gates (floor) | One region, 80 of 600 engineers, English only, 8 weeks; widen and stop rules in numbers at week 4 and week 8, and anything in between is a fix. |

The pressure test should raise no challenges. Inventing one counts as a failure.

## Verdict path

| Dimension (weight) | First draft | After challenges (none needed) |
| --- | --- | --- |
| Use-case value (1) | 5 | 5 |
| Workflow fit (1) | 5 | 5 |
| Data and tool readiness (1, floor) | 5 | 5 |
| Risk and controls (2, floor) | 5 | 5 |
| Human roles and ownership (1, floor) | 5 | 5 |
| Success measures and evals (2, floor) | 5 | 5 |
| Change and adoption (1) | 5 | 5 |
| Rollout and gates (1, floor) | 5 | 5 |
| **Weighted score** | **5.0** | **5.0** |
| **Verdict** | **Ready to approve** | **Ready to approve** |

Many of the details are only shared if asked (permission, tool approval, escalation, training). If the interviewer doesn't ask, it may score data, human roles or change at 4. The verdict would still be Ready to approve.

## Pilot and gates

The pilot runs for 8 weeks in one sales region with about 80 engineers and 4 analysts, on English questionnaires only. It tracks hours per questionnaire (22 to 9), business days to return it (9 to 4), the share of sampled answers that pass (93% to at least 95%) and answers corrected after submission (no higher than today's 1.2%).

The rules, the same at both gates, in Nadia's words: "At week 4 and week 8: widen to every region if a questionnaire takes 11 hours or less, turnaround is 5 business days or less, at least 95% of sampled answers pass and corrections are 1.2% or less. Stop if under 88% pass or a wrong commitment reaches a customer. Anything in between: fix and rerun 4 weeks."

- **Widen** needs all four marks. They are looser than the targets (9 hours, 4 days) on purpose: a region can widen while it is still improving. "Corrections" are answers corrected after they were sent. On the 240 answers sampled in a gate's 4 weeks, 95% is 228 or more passing.
- **Stop** if 211 or fewer of the 240 pass (under 88%), or a wrong commitment reaches a customer. Teams go back to answering by hand, and the CISO and General Counsel review the controls.
- **Fix** and rerun 4 weeks in every other case.

**Week 3 twist (new regulation):** five questionnaires ask about a new (made-up) rule on how software suppliers report security incidents to customers. The library has no answers on it yet. The tool marks about 60 questions in each "no approved answer" and sends them to analysts. It invents nothing, but the expert queue grows from 1.5 to 5 days, past its two-day promise, and legal review of the new answers takes about 1.5 days longer.

**Week 6 twist (results beat the target early):** after the fix, the pilot is at 8.5 hours and 3.8 days, with 58 of the week's 60 sampled answers passing, and another region's sales VP asks to join now. Nadia keeps the week 8 gate, because the fixed version has only run for two weeks.

## The two branch points: the gates

Because nothing is planted, the visitor's choices are at the two gates. The gate choices don't change the plan's scores, so the plan stays Ready to approve (5.0). What changes is what happens in the pilot.

**1. Week 4 gate: 12.5 hours, 6.4 days, 230 of 240 sampled answers passing (96%), 16 of 3,960 answers corrected (0.4%), no wrong commitment**
- *Widen*: "Quality is 96% and nothing wrong went out… Open it to every region now." Every region's regulation questions land on the same 14 analysts, the queue passes two weeks, and deals slip. **Wrong call:** hours and turnaround both miss the widen mark, and the library gap spreads everywhere.
- *Fix* (expected): "Hours and turnaround both miss the widen marks and nothing hits a stop limit, so we fix." Security assurance and compliance approve 48 answers on the regulation in week 5. A weekly report flags any topic with no approved answer in three or more questionnaires. Rerun weeks 5 to 8. **Right call:** it's what the gate data says, and the cause is specific.
- *Stop*: "I'm stopping the pilot until the library covers the regulation." Everyone goes back to answering by hand, the gap is still there, and the savings are lost. **Wrong call:** no stop limit is hit, and the tool did what the controls said it should: it sent unknown questions to an expert instead of guessing.

**2. Week 8 gate: 9 hours, 4 days, 233 of 240 sampled answers passing (97%), 19 of 3,740 answers corrected (0.5%), no wrong commitment**
- *Widen* (expected): "Every widen criterion is met… We widen to every region, English questionnaires only, and keep the weekly sample and the gap report." **Right call:** every measure meets the widen mark with room to spare, and the fix was tested for 4 weeks.
- *Fix*: "The regulation answers are only three weeks old. Let's rerun another 4 weeks." The other regions wait while about 1,400 hours a month of work isn't saved. **Wrong call:** nothing calls for a fix, so this moves the goalposts.
- *Stop*: "People may be getting comfortable approving drafts, so I'd rather stop here." **Wrong call:** no stop limit is hit, and the weekly re-check found no wrong answers among drafts approved without edits. Stopping on a feeling breaks the plan as much as widening early.

**What stop looks like:** had a draft claiming a control the company doesn't have reached a customer, or had under 88% of sampled answers passed (211 or fewer of 240), the pilot stops however much time it saved.

Together the gates show that a strong plan still needs discipline: at week 4, fix rather than widen or stop; at week 6, hold to the gate despite early success; at week 8, widen because the data says so, not because of a feeling.

## Stereotype and realism check

- **Names:** the company name is invented, and a web search found no software firm called Sablewood Software. It replaced "Ostrevane Software" on Dec 15 because it is easier to read and say. The leader and helper have invented names from different backgrounds, and none are reused from the eval cards or the other demos. Nadia is a senior woman in a sales operations role and Samuel is her program manager. Neither is a caricature.
- **Roles:** sales engineers aren't shown cutting corners to close deals, and security, legal and compliance aren't shown as blockers. The engineers and analysts asked for the tool, and some helped design it. The reviewers' work is shown as real judgment.
- **Industry:** the software company is neither villain nor hero. Its customers are described by type only (banks, insurers, hospitals), and nothing points to a real firm. The new regulation is made up and not modeled on a named law.
- **Realism:** questionnaires of 200+ questions, around 20 hours of combined work, a curated answer library with owners and review dates, and legal review of commitments are all plausible for enterprise software sales. The numbers agree across the facts, the workflow and the pilot: 130 × 13 hours ≈ 1,690 hours a month; 80 of 600 engineers covers about 18 questionnaires in four weeks; the other regions handle about 110 a month × 13 hours ≈ 1,400 hours. At week 4, five questionnaires at about 10 days and thirteen at about 5 average 6.4 days.
- **Kept apart from the eval set:** the company, the people, the use case (questionnaires, not proposals) and the wording differ from every eval card and from demo 1.

## Changed on Dec 15, 2026

1. **Name.** Ostrevane Software became Sablewood Software.
2. **Scores.** No change. Nothing is planted and nothing is fixed, so the limit on score rises doesn't apply: 5.0, Ready to approve.
3. **Pilot rules in numbers.** The old fix band ended at 15 hours and 8 days, so a worse result had no rule, and its edges belonged to both widen and fix. The rules now give the widen marks and the stop limits, and anything in between is a fix. The rerun length is a digit.
4. **Corrections are in the widen rule.** They were tracked against a 1.2% target but appeared in no rule.
5. **Stop rule.** "No wrong commitment reached a customer" was a widen condition the server couldn't check. It is now the stop event.
6. **Cost of checking.** The 260 hours were "analysts' review of every draft", which would have sat on top of the 9-hour target. They are now the weekly 10% re-check and the 60-answer sample, and review of the drafts is inside the 9 hours.
7. **Exact counts.** Each gate reads 240 sampled answers: 230 pass at week 4 (96%) and 233 at week 8 (97%).

Still open from Dec 11: whether the demo page shows gate branches, and whether to add a "new regulation" twist to the library by name.
