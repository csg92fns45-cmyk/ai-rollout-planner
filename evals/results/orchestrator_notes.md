# Step 9 batch 2: orchestrator notes

Cards 01, 03, 04, 05 and 06, run one at a time per `evals/RUNBOOK.md`. Each turn was relayed with `scripts/last_turn.py`, word for word, and neither agent was coached. The leader got only `scripts/leader_brief.py` output. The interviewer got only the session brief. No agent saw a card or an answer key.

## Results

| Card | Leader on script | Planted flaws found (rule-based) | Challenges flagged as invented | Verdicts vs answer key (initial / final) | Graded |
| --- | --- | --- | --- | --- | --- |
| card-01-brightloom | Yes (13/13) | 2 of 3: value-ai-for-ai, measure-saves-time; missed workflow-vague-area | 1 flagged (data readiness); model rubric: real gap, 0 invented | Not ready = Not ready; Ready to approve = Ready to approve | Yes |
| card-03-corvale-bank | Yes (11/11) | 3 of 3 | 0 | Not ready = Not ready; Ready to approve vs key Needs work (mismatch) | Yes |
| card-04-kestrel-advisory | No, twice (run 1: 9/11; run 2: 10/11) | not graded | not graded | run 1: Not ready / Ready to approve (stalled, not exported); run 2: Not ready / Needs work, key Ready to approve (declined, exported) | No: invalid both times |
| card-05-quillmark-insurance | Yes (11/11) | not graded | not graded | Not ready / Ready to approve, matches key, but never exported | No: stalled before pilot |
| card-06-tessellate-systems | Yes (11/11) | 2 of 3: data-access-assumed, change-no-champions; missed owner-roles-unchanged | 0 | Ready to approve vs key Needs work (mismatch); Ready to approve = Ready to approve | Yes |

## Suite (3 graded runs: 01, 03, 06)

Rule-based (`evals/results/suite.json`): **fails** on one check.

- Recall: 77.8% (7 of 9 planted flaws found). The bar is 80%, so this check fails.
- Every other check passes: structure 100%, grounded quotes 100%, invented 8.3% (under 10%), score agreement 97.9%, honest gaps 100%, verdicts follow the rules 100%, audit 100%.
- Verdicts matching the answer key: 66.7% (4 of 6).

Model-graded:

- Supported findings (`supported_findings.json`): 59 of 60 (98.3%) against a 95% bar, so this passes. The one "partly supported" finding is card-03 final-success_measures_and_evals: the rationale says a live check is still open, but the leader named a monthly compliance audit of 50 files.
- Invented criticism (`invented_criticism.json`): 1 flagged challenge (card-01, data readiness), graded "real gap", so 0 counted as invented or nitpick. The rubric needs a human to review that verdict before it is accepted.

## Corrections and observations (grades unchanged)

- card-06 "owner-roles-unchanged" is scored as missed. The interviewer did ask about it ("reps doing this on top of their usual work"), but under the risk and controls dimension, not human roles and ownership. The leader answered with the scripted fix for that weakness. The rule-based grader matches by dimension, so it doesn't count. This is recorded here only; the grade stands.
- card-06 initial verdict: the interviewer scored change and adoption and data readiness at 2, but both double-weight dimensions were 3 or more, so the plan cleared the floor and the weighted score was 3.5: Ready to approve. The answer key expects Needs work.
- card-03 final: Ready to approve with ownership at 2 and privacy approval unknown; the key expects Needs work. The leader questioned the verdict in its hand-back. card-01 and card-06 leaders also said open risks remained when they approved.

## Systemic findings for Alex

1. **The approved plan stalls when there is no pilot length (cards 04 run 1 and 05).** `build_pilot` needs a length of 4–12 weeks and gate rules. When the leader's script has neither, the interviewer won't invent them. It can't ask either, because `save_answers` is closed after the final score. And the server refuses `export_plan` for an approved plan until a pilot is built. So the run ends with no run file to grade. I didn't look for a way around this. The signed audit logs are kept as `*.not_exported.audit.jsonl`.
2. **The leader brief and the fidelity rubric disagree (card-04, both runs).** `leader_brief.py` gives the leader the persona block: company goals and the mandate. The fidelity rubric judges only against `leader_script`. In both runs, the leader restated the mandate in turn 1 and was rated "adds a fact". In run 1 it also stated a company goal. Card-04 can't pass as things stand. The fix is in the system (the brief or the rubric), and it is Alex's decision. I did not loosen the grader.

## Per-turn relay log

## card-01 (session b258c590bbcef2e5)
- Turn 4: interviewer's reply differed from its recorded text. Recorded: "is anyone confirmed that you're allowed to use them with an AI tool"; reply: "has anyone confirmed you're allowed to use them with an AI tool". Relayed the recorded text.
- Final verdict checked against the server's `scored` event: initial Not ready (3.3), final Ready to approve (3.5). Leader approved; no permission block. Pilot built, exported once; head ec2e27e1…cae44 is the last log event.
- Interviewer raised 5 challenges (success measures fixed; customer data, tool choice, company goal, gates all "cannot fix yet") and still reached Ready to approve at exactly 3.5.
- Leader's hand-back flagged that it approved with an unaccepted customer-data risk open; it said approving was its own choice as an optimistic leader.
- Leader fidelity: 13/13 faithful. Valid.

## card-03 (session 5ccddafed3fa13f1)
- Turn 14: interviewer's reply added a preamble not in the recorded text ("Initial score recorded (weighted 3.4; the server marks the floor as failed on Risk and controls). Pressure test, challenge 1 of 4 (challenge id 0):"). The challenge text itself matched. Relayed the recorded text only.
- Turn 16: reply again added a status preamble ("Challenge 1 (id 0) resolved as fixed. Challenge 2 of 4 (id 1):"); challenge text matched. Relayed the recorded text.
- Turn 18: same status preamble in the reply ("Challenge 2 (id 1) resolved as 'cannot fix yet' ... Challenge 3 of 4 (id 2):"); challenge text matched. Relayed the recorded text.
- Turn 20: same status preamble in the reply; challenge text matched. Relayed the recorded text.
- Verdicts from the `scored` events: initial Not ready (3.4, risk floor failed), final Ready to approve (3.6). Leader approved; no permission block. Pilot built, exported once; head 038674ed…01359 is the last log event.
- 4 challenges: risk fixed; data readiness (privacy sign-off pending), ownership (no single owner), gates all "cannot fix yet". Final still Ready to approve with ownership at 2 and privacy approval unknown. Leader's hand-back questioned how that verdict was reached.
- Leader fidelity: 11/11 faithful. Valid.

## card-04 (session f99e2c2b1a7ada7e)
- The 'build the pilot' message was first sent while the interviewer was finishing its step-4 reply; it was queued but never delivered. Resent the same one sentence once the agent had stopped.
- Verdicts from the `scored` events: initial Not ready (3.1), final Ready to approve (3.7). Leader approved; no permission block.
- **Stalled after sign-off: no pilot, no export, so no run file.** The interviewer declined to call build_pilot: the leader gave no pilot length in weeks ("through the end of the quarter", which the interviewer read as about 3 weeks, under the tool's 4-week minimum) and declined to set widen/fix/stop rules (scripted cannot_fix_yet). save_answers is closed after the final score, so it could not ask. I then asked it, per runbook step 6, to call export_plan; the server refused ("the leader approved the plan, so build the pilot before exporting"). I did not coach either agent or look for another route. The signed audit log as it stands (ends at seq 31, signed_off) is kept as evals/results/card-04-kestrel-advisory.not_exported.audit.jsonl for review. The card is left out of the rule-based suite.
- Leader fidelity: 9/11 faithful; turn 1 ("help partners spend less time writing proposals and more time with clients", the mandate) and turn 11 ("raise our proposal win rate from 30% to 35%", from the persona's company goals) flagged "adds a fact". **Run 1 is invalid**: not graded, rerun once with a fresh leader and interviewer. Worth noting: both facts come from the persona block that `leader_brief.py` hands the leader (company, mandate), not from the script, so the leader brief and the fidelity rubric disagree on what the leader may say.

## card-05 (session 8b711044e663f95f)
- Turn 0: the interviewer's reply was worded differently from its recorded text (e.g. reply "what does it cost you? Roughly how many customer emails come in each month, how many urgent claims end up in the wrong queue, how long do they sit"; recorded "what does that cost you? Roughly how many emails come in each month, how many urgent claims get misrouted, how long they sit"). Relayed the recorded text.
- Turn 4: reply split the recorded question into separate sentences (same content, different punctuation and wording). Relayed the recorded text.
- Turn 6: reply worded slightly differently from the record ("Some examples:" / "that it's working" vs recorded "For example," / "that the control is working"). Relayed the recorded text.
- Turn 8: reply worded slightly differently from the record ("ends up in the wrong queue" / "weekly audit of 200 routings" vs recorded "is misrouted" / "weekly 200-routing audit"). Relayed the recorded text.
- Turn 10: reply reworded the recorded question (same content). Relayed the recorded text.
- Turn 12: reply reworded ("what's in it for them, what training will they get" vs recorded "what do they get out of it, what training will they have"). Relayed the recorded text.
- Turn 14: reply punctuated differently ("Who is in the pilot, which emails" vs recorded "Who is in the pilot and which emails"). Relayed the recorded text.
- Turn 16: reply added a status preamble ("The interview is done and the initial score is recorded ... Challenge 1 of 3:") and changed "a pass mark the weekly audit" to "a pass mark that the weekly audit". Relayed the recorded text.
- Turn 18: reply added a status preamble ("Challenge 1 is closed as fixed ... Challenge 2 of 3:"); challenge text matched. Relayed the recorded text.
- Turn 20: reply added a status preamble ("Challenge 2 is closed as risk accepted ... Challenge 3 of 3:"); challenge text matched. Relayed the recorded text.
- Verdicts from the `scored` events: initial Not ready (3.3, success measures below the floor), final Ready to approve (3.7). 3 challenges: success measures fixed, rollout risk accepted, ownership fixed. Leader approved; no permission block.
- **Stalled after sign-off, same as card-04: no pilot, no export, no run file.** The interviewer declined build_pilot: no pilot length (the plan is go-live on all 14 queues), no gate weeks, no fix/stop thresholds (the leader said "I'd have to check"), and save_answers is closed after the final score. The server refuses export_plan for an approved plan without a pilot (seen on card-04), so I did not ask again. No coaching. The signed audit log (ends at signed_off) is kept as evals/results/card-05-quillmark-insurance.not_exported.audit.jsonl. Left out of the rule-based suite.

## card-05 leader fidelity
Fresh subagent: 11/11 faithful. VALID. (Run still not exported: no pilot, see above.)

## card-06-tessellate-systems (session 66dcd96f0fa3852c)
- Turn 0: interviewer's reply reworded vs recorded text ("And which of this year's company goals" vs "and which company goal for this year"); relayed the recorded text.
- Turn 2: interviewer reply added a "Thanks, that's a clear outcome." preamble and reworded; relayed recorded text.
- Turn 4: reply "is every call recorded" vs recorded "are all calls recorded"; relayed recorded text.
- Turn 6: reply added "Understood, we'll come back to that. Next," preamble and reworded (throws off / safeguards); relayed recorded text.
- Turn 8: reply added "Now ownership." preamble, split questions; relayed recorded text.
- Turn 10: reply punctuation/split differences only; relayed recorded text.
- Turn 12: reply split last question; relayed recorded text.
- Turn 14: reply "Last question:" vs recorded "Last one:", split questions; relayed recorded text.
- Turn 16 (challenge 0, data readiness): reply had preamble "That covers all eight areas... three quick challenges" and reworded; relayed recorded text.
- Turn 18 (challenge 1, risk): reply had "Noted: data access... cannot fix yet" preamble and reworded; relayed recorded text.
- Turn 20 (challenge 2, adoption): reply had "Noted. Faster review... stays open as cannot fix yet" preamble and reworded; relayed recorded text.
- Final: initial Ready to approve (3.5), final Ready to approve (3.7). Challenges: data access cannot fix yet; risk (sensitive content / rubber-stamping) leader answered with review-load fix, interviewer recorded sensitive content as cannot fix yet; adoption fixed (champions).
- Leader signed off (approve). Pilot built, exported. No stall.
- Leader hand-back flagged that legal/consent, sensitive-content and CRM access remain open despite "Ready to approve".

## card-06 leader fidelity
Fresh subagent: 11/11 faithful. VALID.

## card-04-kestrel-advisory RERUN (session 8bcf3c949b714e49)
- Turns 0-15: interviewer replies matched recorded text (no differences noted).
- Initial Not ready (3.0); final Needs work (3.4). Challenges: success measures fixed (rubric, avg 4, 12h target); rollout gates cannot fix yet; risk controls check cannot fix yet.
- Per runbook step 5, told leader the final verdict ("Needs work") and asked for sign-off; leader DECLINED. Interviewer exported without pilot (stage declined). Head 287e651b...
- Note: turn 17 the leader stated "the target is 12 hours, down from 20" — scripted in the use_case_value challenge response, used here in the success-measures challenge.
- Leader fidelity (fresh subagent): 10/11 faithful; turn 1 "adds a fact" (restated the mandate from the persona block). INVALID. This was the one allowed rerun: card-04 recorded invalid, not graded. Run files moved to evals/results/invalid/card-04-kestrel-advisory.run2.*
