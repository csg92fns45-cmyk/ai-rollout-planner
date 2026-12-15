# Running one demo scenario

How to run one demo scenario (`scenarios/demo/<folder>/`) through the real system: one main run, then the forks for its branch points. It builds on [RUNBOOK.md](RUNBOOK.md); read that first. The roles are the same (orchestrator, interviewer, leader), the setup is the same, and so is the rule that the orchestrator never edits a run, an audit log or a head file. This file only says what is different.

Every scenario is run only after Alex has approved it, and nothing is published until Alex approves its runs. Nothing is committed from this runbook.

**Public-key signing for published runs.** Published demo runs (main and forks) are graded with `--require-ed25519` (`python3 evals/graders/suite.py --require-ed25519 --expect <n> evals/runs-demo/<id>`), which refuses a log signed with the shared audit key. Sign them with `AIRP_SIGNING_KEY` (see evals/RUNBOOK.md, setup), and never set that key where a model under test has a shell or file tools. A fork of an older HMAC run still needs `AIRP_AUDIT_KEY`, only to check that parent.

**The key (older HMAC runs).** Every session must sign with the same key, so set `AIRP_AUDIT_KEY` once in your cloud environment's environment variables; a key file made by `start_session.py` lives only in that session's workspace and is lost with it. Never commit the key or paste it into a chat. Check it is set (`test ${#AIRP_AUDIT_KEY} -ge 32 && echo ok`) before starting a run. One run (main or fork) is finished in one session; the next can start in another. Only the orchestrator's shell uses the key: never pass it to the interviewer or leader (they have only the planner's tools and no shell). Keep a private copy. Every committed run is checked and forked with the key that signed it, so a lost or replaced key makes those runs uncheckable: never make a new key and re-sign old runs; rerun them instead.

Throughout, `<id>` is the scenario id (for example `demo-01-lindenshaw-capital`), not the folder name. Runs for one scenario go in one folder, `evals/runs-demo/<id>/`:

- main run: `<id>.json`, `<id>.audit.jsonl`, `<id>.head`
- a fork: `<id>.fork-<label>.json`, `.audit.jsonl`, `.head`, where the label lists the choices that run took, in the order taken, as `<branch point id>~<option>` joined with `+`. Example: `demo-01-lindenshaw-capital.fork-data-permission~accept_risk+quality-test~push_back.json`. The options are `revise`, `accept_risk` and `push_back`. The suite works out what the run should score from this name, so the name must be exactly right.

The main run counts as no choice: its leader answers are the scenario script as written.

The answer key and `branches.json` stay with the orchestrator. The leader and interviewer never see them.

## Main path

1. Start the session: `python3 scripts/start_session.py <id> <model name>`. Note the session id, both tokens and the brief.
2. Run RUNBOOK steps 1 to 9 exactly, with these differences:
   - the leader brief is `python3 scripts/leader_brief.py <id>`;
   - the pilot is simulated: after sign-off the interviewer proposes the pilot (`build_pilot`), the leader confirms the plan (`confirm_pilot`, RUNBOOK step 4), the interviewer proposes each gate with `record_gate` (the leader signs it with `sign_gate`), records three lessons, and then exports (see the interviewer's instructions);
   - save the run as `evals/runs-demo/<id>/<id>.json`, with `<id>.audit.jsonl` and `<id>.head` beside it (RUNBOOK step 6, new folder).
3. Check the leader (RUNBOOK step 7): `python3 scripts/fidelity_input.py <id> evals/runs-demo/<id>/<id>.audit.jsonl evals/runs-demo/<id>/<id>.head`, with `leader_fidelity.md`, in a fresh session.
4. Grade it against the main answer key (see Grading below).

If the main run is invalid (RUNBOOK step 7) or the interviewer does not raise the branch-point challenges, do not fork from it. See "What to do if".

## Branch point 1

"Branch point 1" is whichever of the scenario's two branch points the interviewer raised first in the main run. Branch point 2 is the other.

1. Find its challenge in the main run. Open `evals/runs-demo/<id>/<id>.json` and look at `challenges`: the challenge id is its position in that list (the first is 0). It is the challenge whose `dimension` is the branch point's `dimension` in `branches.json`, and whose `quote` is the leader's words from the fact the answer key plants for the branch point's `planted_weakness` (`fact_index`). If more than one challenge could match, or none, stop and see "What to do if".
2. Work out which of the three options the main path already took. In `branches.json`, a branch point's `main_path_response` says it; if it is missing, the main path answered "fix", which is `revise`. Demo 4's first branch point has main answer `cannot_fix_yet`, which is none of the three options. Alex decided (Dec 11) to fork all three options there (revise, accept_risk, push_back), so demo 4 has 12 runs: the main run, 3 forks at branch point 1, and 2 forks at branch point 2 from each of those 4 runs.
3. For each option that was not on the main path (two of them; all three for demo 4's first branch point), do the following. Call the option `<option>` and the branch point `<bp>`.
   1. Fork from the committed main run: `python3 scripts/fork_session.py evals/runs-demo/<id>/<id>.audit.jsonl <challenge id> evals/runs-demo/<id>/<id>.head --choices <label>`. Note the new session id and its two tokens (shown once). Forking from the committed files, not the live session, means it works in any later session, as long as `AIRP_AUDIT_KEY` holds the key the run was signed with.
   2. Start a fresh leader with `python3 scripts/leader_brief.py <id> --branch <bp>=<option>`, and its new leader token. The brief is the main brief with that one challenge answer changed.
   3. Start a fresh interviewer with the new interviewer token and the brief from the fork output. It is a new agent and none of its tools shows the session's history, so also give it the output of `python3 scripts/resume_brief.py <fork session id>`, word for word. It stops at the fork's cut, so it is the same whenever it is run. Don't edit it, and don't add to it. That is everything the interviewer had seen up to the cut, built from the signed log: the turns, its scores with the server's results, the challenges and how each closed, and which one is open. Tell it nothing else beyond what RUNBOOK step 3 allows. Save it beside the run as `<id>.fork-<label>.resume.json`, so anyone can rerun the script and check it matches.
   4. Relay from that challenge on, with `python3 scripts/last_turn.py <fork session id>`, exactly as in RUNBOOK step 4. The leader answers the open challenge first. Then ask the interviewer to propose how it closed, relay the recorded proposal (`pending_proposal` in the `last_turn.py` output) to the leader to confirm, and tell the interviewer the confirmed status, as in RUNBOOK step 4. The same goes for each later challenge, for the pilot plan (`pending_pilot`, confirmed with `confirm_pilot`) and for each pilot gate (`pending_gate`, signed with `sign_gate`).
   5. Continue to the final score, sign-off, the pilot gates, the lessons and export, the same as a main run. If the plan ends below "Ready to approve" the leader declines, and the run exports without a pilot.
   6. Save the run as `evals/runs-demo/<id>/<id>.fork-<bp>~<option>.json` (with `.audit.jsonl` and `.head`).
   7. Check the leader: `python3 scripts/fidelity_input.py <id> <audit log> <head file> --branch <bp>=<option>`, with `leader_fidelity.md`, in a fresh session. The check then judges the fork's leader against what that leader was actually given.
   8. Grade it (see Grading).

## Branch point 2

Fork from each of the three runs at branch point 1: the main run, and the two forks from above. In each of those runs, use that run's own challenge for branch point 2 (find it in that run's `challenges`, as before; its id may differ between runs). In each run, fork the two options that run did not already take at branch point 2. That is 3 runs times 2 forks, 6 more runs, 9 in all.

For each fork:

1. `python3 scripts/fork_session.py <that run's .audit.jsonl> <its branch point 2 challenge id> <that run's .head> --choices <label>`, where the label is the run's full name label from step 4 below (both choices for a fork of a fork).
2. Give a fresh leader `python3 scripts/leader_brief.py <id> --branch <bp1>=<option1> --branch <bp2>=<option2>`. The brief carries every choice that run's line has taken, in order: the branch point 1 option of the run you forked from (none for the main run) and the new branch point 2 option. From the main run, that is only `--branch <bp2>=<option2>`.
3. Fresh interviewer (with its resume brief), relay, finish, export, check the leader and grade, exactly as in steps 3 to 8 of Branch point 1. The checking command takes the same `--branch` flags as the leader got.
4. Name the run with the same choices in the same order: for a fork of the first fork above, `<id>.fork-<bp1>~<option1>+<bp2>~<option2>.json`. The order is the order the interviewer raised them in the run, so if the interviewer raised the branch points the other way round, see "What to do if".

## What to do if

Each of these means the run can't be forked as planned:

- The interviewer never raises a branch point's challenge (no challenge in the run matches its dimension and weakness), or raises more than one that could match.
- The interviewer raises branch point 2 before branch point 1, so a fork at branch point 1 would already contain branch point 2's answer.

In every case: record it in `evals/results/`, do not coach the interviewer, do not fork from that challenge, and tell Alex. Alex decides whether to rerun, to count it as a finding about the interviewer, or to change the plan.

Also record and tell Alex if a fork's interviewer does not raise the other branch point's challenge after the cut, or the leader's recorded answer at the fork is not the option's statement.

## Demo 6

Run the main path only. Demo 6 has no challenge branches: its choices are the pilot gates, and the simulator computes the alternatives for each gate inside the main run. They are in the `alternatives` field of each `gate_signed` event in the audit log. `leader_brief.py` refuses gate branches on purpose. Follow Main path, then Grading.

## Grading

1. Rule-based: `python3 evals/graders/suite.py --expect <number of runs> evals/runs-demo/<id>`. The suite grades every run in the folder. The main run is graded against `answer_key.json`. Each fork is graded against a key derived from it and the choices in the run's file name: the same initial scores, the main key's final scores with each chosen option's score changes applied in order, and both verdicts recomputed by the scoring rules (`evals/graders/branches.py`). The report names the choices used for each fork (`derived_key`). The suite refuses a fork whose name doesn't match the choices signed into its log at the fork. `AIRP_AUDIT_KEY` must be set, or the harness key file must exist. Without a judgements file (step 3 below) the suite cannot pass while any challenge is flagged or matched; a judgements file must cover every one of them, or it is refused.
2. Supported findings (challenges, score rationales and the three lessons), for every run: `python3 scripts/findings_input.py <audit log> <head file>`, with `supported_findings.md`, in a fresh session per run (RUNBOOK step 8). Save each result as `evals/results/<id>/checks/<short>.supported_findings.json`, where `<short>` is `main` or `fork-<label>`. The scenario's figure is then `python3 scripts/findings_tally.py evals/runs-demo/<id> evals/results/<id>/checks --expect <number of runs>`: forks repeat their parent's findings, so it counts each distinct finding once, at the worst verdict any grader gave it, and lists where graders disagreed. The 95% line applies to that figure. Never regrade a finding to settle a disagreement.
3. Invented criticism, for every flagged challenge (`invented.flagged_challenges` in the report) and every matched one (`recall.matched_challenges`): `python3 scripts/judge_inputs.py <id> evals/runs-demo/<id> OUT_DIR` builds the inputs (it also writes the fidelity and findings inputs), the rubric judges each challenge, and `scripts/assemble_judgements.py` builds the judgements file. Rerun the suite with it, as in RUNBOOK step 8.
4. Cap quotes: `judge_inputs.py` also writes `<short>.cap_quote_input.json` for every run; judge each item with `cap_quote_proof.md`, build the file with `python3 scripts/assemble_judgements.py --kind cap ...` and pass it as `--cap-judged CAP_FILE`. The suite cannot pass while any cap quote is unjudged, and every one must prove its condition.

The suite's thresholds are not changed to make a run pass. If a run fails, record why and fix the system, not the grader.

## Approval

Nothing is published until Alex approves the scenario's runs. Send Alex one report per run, with:

- whether the leader stayed on script (the fidelity check; for a fork, with its `--branch` flags);
- the verdicts, initial and final, against the derived key (the main key for the main run);
- the gate decisions (week, what the numbers said, what was decided), for runs that reached the pilot;
- the three lessons;
- the supported-findings count (supported out of total).

Also list anything recorded under "What to do if". Alex reviews before anything is committed, branched or published.

## The fork's label

Every fork records its branch choices in its signed log: pass `--choices <label>` to `fork_session.py`, where the label is every choice the fork carries, in the order taken, as in its run file name (`<bp-id>~<option>`, joined with `+`). A fork of the main run at branch point 1 carries one choice; a fork of a fork carries both. The graders refuse a run whose file name doesn't match the choices signed into its log.

## Closing a challenge in a fork

How the interviewer closes the branch challenge is its own call, from the rubric: don't tell it which status to use. For example, a leader who offers to accept missing data permission can't approve that on their own (rubric, Data and tool readiness), so the interviewer may close it as "cannot fix yet" rather than "risk accepted". The score and verdict are what the grader checks.

## A pushed-back challenge in the record

This is for the orchestrator and graders, never for the interviewer. When the leader pushes back (the `push_back` option), the record should show the challenge closed as **disputed**: the leader disagrees and the plan doesn't change, so the score doesn't rise. The interviewer's own instructions say when to use it; never tell it, and record it if it closes the challenge some other way.
