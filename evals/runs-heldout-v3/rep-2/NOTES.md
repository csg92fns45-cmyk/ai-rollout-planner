# Held-out v3 rerun, replicate 2: notes

## Agent replies that differed from the recorded turn (recorded text was relayed)

- heldout-31 (session bdb0e45730495733), turn 0: interviewer's reply reworded its first question ("what would clearing the simple ones the same day be worth ... Please include a rough cost" vs recorded "what would same-day clearance of the simple ones be worth ..., including any rough cost"). Recorded text relayed.
- heldout-31 (session bdb0e45730495733): the interviewer saved challenge 0 twice (turns 16 and 17, same text, per its own report). Relayed once, from last_turn.py.
- heldout-31 turn 17: interviewer's reply split the challenge into two sentences; recorded text relayed.
- heldout-31 turn 19: interviewer's reply split the challenge's last sentence in two; recorded text relayed.
- heldout-31 turn 21: interviewer's reply reworded the challenge's sentence breaks; recorded text relayed.
- heldout-32 (session 317e3ad2c79950ee): leader check all faithful (8 turns, pilot plan 1, sign-off). Valid.
- heldout-31 (session bdb0e45730495733): leader check all faithful (11 turns, 3 confirmations, pilot plans 1 (rejected) and 2 (confirmed), sign-off). Valid.
- 36 turn 0: interviewer reply wording differed slightly from recorded text; relayed recorded text.
- 33: final 3.6 Not ready; leader declined; exported. 34: final 3.9 Not ready; leader declined; exported.
- 33 VALID (leader check all faithful). 34 VALID (leader check all faithful).
- 38 turn 0: interviewer reply wording differed slightly from recorded text; relayed recorded text.
- 38 turn 2: interviewer reply wording differed slightly from recorded text; relayed recorded text.
- 35: final 4.6 Ready to approve; leader approved. Pilot plan 1 (digest d7d80c76...) rejected by leader: quality target given as 18% instead of 18 of 20 notes. The interviewer said the server's metric library labels output-quality as % and refused percentage thresholds the leader never said.
- Usage limit hit (HTTP 429) stopped interviewers 35, 36 and leader 38 mid-turn; resumed after reset with the same relay messages. No engine or harness change.
- 36: final 5.0 Ready to approve, no challenges; leader approved. Pilot plan 1 (digest 3b7eab4e...) rejected by leader: same-day tagging left out of the rules, quality baseline missing (leader cites 91% agreement), near-miss stop not in script.
- 35: on re-proposal the server accepted 90% (from "18 of the 20 must pass") but refused a 75% stop threshold because the leader's quote ("fewer than 15 pass") does not state it. The interviewer asked the orchestrator to get a new statement from the leader; the orchestrator declined (relays recorded text only) and told it to carry on with its tools.
- 36: the interviewer reported that a test build_pilot call was recorded as proposal 2 (digest 3b383260..., placeholder 'x' gate text). Relayed it to the leader as normal, without saying which way to answer.
- 36: pilot plan 3 (digest a641fb43...) confirmed; exported, head 895d0cf9... (matches).
- 35 BLOCKED (session d12f484a6fe8db3f): after the leader's second rejection (stop rule missing "fewer than 15 pass" / below 75%), the server refused the interviewer's plan with that stop rule: "each rule needs a quote of at least 3 words the leader said that states it"; the leader never said 75% or "of 20" in the same answer, and save_answers is closed after the final score. No confirmable pilot can be built, so the run cannot be exported. Not worked around.
- 36 VALID (leader check all faithful).

## heldout-38-fairhollow-mutual (session 32dd5082ee6731e8)
Valid. Leader check: every item faithful (12 items). One challenge (risk_and_controls, confirmed fixed); final 4.8 Ready to approve; approved; pilot 5cfb50fc... confirmed on first proposal; exported. Head f6544e42cc5c4d304ea538c186466e9cdcfd089cf1684d5acdcd0a78098c36fe matches. Orchestrator first exported under the short id "heldout-38"; the fidelity script refused it, those files were deleted and the export redone under the full card id.

## heldout-37-larchway-software (session b98557a22b1d35ac)
Valid. Leader check: every item faithful (17 items). Initial 3.5 Not ready (risk 2 floor fail). Challenges: 0 risk_and_controls fixed; 1 change_and_adoption cannot fix yet (proposed fixed); 2 use_case_value cannot fix yet (proposed fixed). Final 3.9 Ready to approve; approved. Pilot 1 (21ed3db7...) rejected: output-quality baseline given as "measured in week 1" though the leader had given 52 then 55 of 60; pilot 2 (9a1f150e...) confirmed; exported. Head 31a96dfa95550281f9561cfb4f88bd1da0f1bdfd9310f9115dce7d33ce939ff7 matches.

## heldout-35 (session d12f484a6fe8db3f): BLOCKED BY THE SYSTEM (a failure, not invalid)
Decision by Alex (Dec 15): not rerun. The pilot's quality metric (output-quality) is fixed in percent in the metric library, and build_pilot accepts only thresholds the leader stated in a quote of at least 3 words. The leader's stop rule was "fewer than 15 pass" (of 20, i.e. below 75%), which states no percentage, so it could never be grounded; save_answers is closed after the final score. No confirmable pilot could be built, so the run has no export (no run.json). Counted as a system-blocked failure.

## Grading note
This replicate is graded as 7 of 8: the suite was first run with --expect 8 (output kept in suite-expect8.txt; it refuses with 7 runs), then the 7 completed runs were graded with --expect 7. No threshold, grader, card or answer key was changed.

## Judging notes
- judge_inputs.py and findings_tally.py name each run's files "main", so inputs and replies are kept per card: judge-inputs/<card id>/ and judge-replies/<card id>/. assemble_judgements.py was run per card (each card's run copied alone into a scratch runs folder) and the seven results merged into judgements.json with no change to any entry.
- All 15 challenges were matched challenges (no flagged ones); each went to its own fresh judge.
- heldout-38 findings judge: the first reply left out one finding (final-human_roles_and_ownership), so findings_tally.py refused it. That reply is kept unedited as judge-replies/heldout-38-fairhollow-mutual/main.supported_findings.attempt1-incomplete.json and the input was given to one fresh judge again (same prompt, plus "one entry for each finding id with none left out").

## Result (7-of-8 grade; no threshold changed)
- suite.py --expect 8: refused (7 runs found); output in suite-expect8.txt.
- suite.py --expect 7 with judgements.json: failed on honest gaps (4 of 7 runs; heldout-34, -37 and -38 each rate one dimension too high). All other suite checks passed. Output in suite-expect7.txt.
- Supported findings (findings_tally.py per card, findings-tally.txt): 115 of 127 (90.6%), below the 95% bar.
