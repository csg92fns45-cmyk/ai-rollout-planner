# Repo A vs Repo B: which build of the AI Rollout Planner is stronger?

- **Repo A:** https://github.com/csg92fns45-cmyk/ai-rollout-planner (main at 2c59388, plus its eval and demo branches)
- **Repo B:** https://github.com/csg92fns45-cmyk/ai-rollout-planner-gemini (single commit 0ac9d56)
- **Basis:** the scorecard in `/home/user/eval/SCORECARD.md`, written before either repo was opened. Its weights were not changed afterwards. When the brief arrived, an addendum filled in the eight outcomes and the list of deliverables.
- **Ground rules kept:**
  - Neither repo was modified, committed to or pushed. `git status` was clean after every step.
  - No live LLM calls were made and no API keys were invented.
  - AIRP_AUDIT_KEY was used only through Repo A's own `evals/graders/suite.py`. It was never printed or copied. Attack scripts used a throwaway key.
  - Every attack, check and screenshot script lives in `/home/user/eval/`.

---

## 1. Summary verdict

**It's close to a tie. Under the pre-set rules, Repo A comes out narrowly stronger: it wins on the tie-break, not on total points.**

| | Repo A | Repo B |
|---|---|---|
| Weighted total (of 100) | **56.7** | **59.5** |
| Governance + Proof sub-total (tie-break) | **24** | 20 |

The totals are 2.8 points apart. The scorecard's rule for a gap under 3 points is that the repo with the better Governance + Proof score is called stronger. That is Repo A.

The two builds are strong in opposite places:

- **Repo A has the more trustworthy engine and the more honest evidence.**
  - Its tamper-proofing held against every attack (a keyed, signed log with a recorded end point).
  - Only the leader's token can sign off.
  - Its held-out test was planned and committed about 15 minutes before the first run.
  - The results come from real model runs, and they reproduce exactly with Repo A's own grader. They also show the model missing its own bars, which is honest.
  - **But Repo A is barely a product yet.** It has no public page, no model card, no case study, no design proposal and no decision log. Only one of six demo scenarios has runs, and those are on an unmerged branch. Nothing runs without live Claude agents.
- **Repo B is the far more complete, polished product.**
  - Its static page is clean: no JavaScript errors, no external calls, nothing for visitors to type in.
  - It has five demo scenarios, including approved, rejected and stopped pilots, and every written deliverable.
  - It has a richer set of human approval gates.
  - **But its headline evidence doesn't measure an AI.**
    - The published eval numbers come from a hand-written regex parser. That parser contains wording that appears only in the held-out test cases.
    - The demos are hand-scripted replays of the AI's output, labelled only as "Pre-generated".
    - Its audit log can be rewritten without detection, because it is an unkeyed hash chain. A finished pilot's STOP can also be flipped to WIDEN in the bundle without touching the log.

A skeptical reviewer would trust Repo A's claims more and enjoy Repo B's page more. Neither is ready to show as is; section 7 lists what each should borrow.

---

## 2. Pre-set scorecard, filled in

Scale: 0 = absent, 1 = claimed only, 2 = partial with major gaps, 3 = works with notable gaps, 4 = solid with minor gaps, 5 = strong and hard to fault. Weighted points = score ÷ 5 × weight.

| # | Criterion (weight) | Repo A | Repo B |
|---|---|---|---|
| 1 | Constraints met (15) | **2** → 6.0 | **4** → 12.0 |
| 2 | Governance (20) | **3** → 12.0 | **3** → 12.0 |
| 3 | Proof (20) | **3** → 12.0 | **2** → 8.0 |
| 4 | Robustness under attack (15) | **3.57** → 10.7 | **2.5** → 7.5 |
| 5 | Product completeness (10) | **2** → 4.0 | **4** → 8.0 |
| 6 | Code quality and tests (10) | **4** → 8.0 | **3** → 6.0 |
| 7 | Credibility to a skeptical hiring manager (10) | **2** → 4.0 | **3** → 6.0 |
| | **Total (100)** | **56.7** | **59.5** |
| | Governance + Proof | **24** | 20 |

### Evidence for each score

**1. Constraints met**
- **Repo A: 2.**
  - Data is fictional and no secrets were found anywhere in the history.
  - However, the brief's central constraint, a free static public page, is not met. No page exists on any branch, and `docs/` holds only a README.
  - Running it at all needs live Claude agent sessions.
  - The visitor-facing constraints (connect nothing, no data collection) therefore can't be shown to be met, because there is nothing for a visitor to visit.
- **Repo B: 4.**
  - `site/` is fully static, with CSP `connect-src 'none'`.
  - Playwright over file:// and over http found 0 JavaScript errors, 0 CSP violations, 0 external requests (4 local files only), and no inputs or forms.
  - All companies are fictional, there are no secrets, and the language is plain.
  - Points off: `docs/DESIGN-PROPOSAL.md:229,253` contain a personal local file path that includes the author's machine username. It's minor, but it is personal data in a public repo.

**2. Governance** (what the AI decides, what code decides, what humans approve, and whether code enforces it)
- **Repo A: 3.**
  - What code enforces well:
    - Quotes must come from the leader's turns (`mcp_server/quotes.py:56-68`).
    - Score rises are limited (`engine.py:240-269`).
    - Floors and verdicts are computed in code (`mcp_server/rules.py`).
    - Sign-off is leader-only through separate role tokens (`engine.py:319-333`).
    - The log is signed with HMAC (`audit.py:47-50, 86-117`).
  - Notable gaps:
    - The AI, not the leader, sets a challenge to "fixed" (`engine.py:301-317`).
    - Pilot gate decisions are recorded by the AI with no human signature (`engine.py:426-470`).
    - A quote only has to exist; it doesn't have to be relevant to the score it supports (`engine.py:182-214`).
- **Repo B: 3.**
  - What code enforces well:
    - Verbatim quotes, attributed to the human leader only (`attribution.py:195-256`).
    - Polarity checks (`attribution.py:258-325`).
    - A score ratchet (`scoring.py:266-361`).
    - Hard knockouts on data, risk and controls.
    - Four human gates, H1–H4, with maker/checker separation and an H4 safety lock with a co-signer (`workflow.py:449-464, 517-520, 607-687`).
    - Repo B covers more decision points with human gates than Repo A.
  - Notable gaps:
    - "Human" is a label anyone can type (`workflow.py:66-76`).
    - The audit hash is unkeyed (`audit.py:44-56`).
    - One quote can be cited as support for every check (`scoring.py:152-179`).
    - In demos and evals, the human sign-offs are scripted by the orchestrator.
  - Different strengths, similar overall.

**3. Proof** (eval design, test-set integrity, pass bars set in advance, honest reporting)
- **Repo A: 3.**
  - What's done well:
    - `evals/results/HELDOUT-V2-PLAN.md` was committed at 22:11 UTC on 11 Dec. The first held-out run was committed at 22:26 UTC.
    - The 8 held-out cards share no wording with the development cards (0 of 8, from Repo A's own leakage check).
    - Replicates 2 and 3 re-grade to exactly the committed numbers using the real key.
    - Failures are written down: a rejected re-run is recorded in `DEC11-RERUN-REJECTED.md`, and the dev set's wording leakage is disclosed (10 of 13 cards).
  - What costs points:
    - Two of the grader's checks are wrong (known bugs).
    - Replicate 1 is incomplete.
    - No pooled held-out result is published, and held-out v2 does not pass its own bars.
    - The headline dev-set numbers (STEP9) can't be re-verified because their signing keys are gone.
    - Findings quality is graded by a model, so that figure isn't reproducible.
- **Repo B: 2.**
  - What's done well:
    - Pass bars and a frozen holdout manifest hash exist.
    - The published report says FAIL (83.33% against a bar of 85%) and labels the run "Offline Deterministic Parser Baseline".
  - What costs points:
    - The "model" that produced the numbers is `evals/reference_baseline.py`, a regex parser. Lines 38-60 contain at least nine phrases that occur only in the held-out cases (for example "CreditWorkbench", "clause 14", "removed all reserve"). That is test answers built into the thing being tested.
    - "5 trials" of a deterministic parser make the reported 0 spread and 100% stability meaningless.
    - No live LLM result exists, despite the README's "Run all 60 live holdout trials".
    - The unit-test count "67" is hard-coded in the report template (`evals/runner.py:108`).

**4. Robustness under attack**
- Scoring rule: blocked = 1, partial = 0.5, succeeded = 0, averaged over the seven attacks and scaled to 5. Details are in section 4.
- **Repo A: 3.57.** Tamper (e), grader (f) and leakage (g) were blocked. Quotes (a), score rises (b), floors (c) and human-gate skipping (d) were partial.
- **Repo B: 2.5.** All seven were partial. Tampering (e) and leakage of held-out wording into the published baseline (g) are where it falls behind Repo A.

**5. Product completeness** (the eight outcomes and the deliverables)
- **Repo A: 2.**
  - The engine covers most outcomes in code: brief, 8 areas, challenges with fix / accept / can't fix, verdict and path to ready, leader sign-off, pilot gates, lessons.
  - Its pilot decisions are fix / widen / stop, not the brief's continue / widen / change / stop.
  - Deliverables missing: static page, model card, case study, design proposal, decision log. The "PRD" mentioned in the repo is not in the repo.
  - Demos: 1 of 6 scenarios has runs, on unmerged branch `demo/run-01-bank-v2`. Its 8 forks all end "Not ready". No pilot that stops is shown.
  - No offline mode, so nothing can be run end to end without live agents.
- **Repo B: 4.**
  - Every deliverable exists: `site/`, `docs/MODEL-CARD.md`, `CASE-STUDY.md`, `DESIGN-PROPOSAL.md`, `DECISION-LOG.md`, `EVALUATION-REPORT.md`.
  - Five demos across industries. Rebuilt offline, they reproduce the README exactly:
    - one ready for pilot
    - two ready with conditions
    - two not ready
    - one pilot stopped at week 3
    - one change → widen
  - Points off:
    - The demos' AI turns are hand-written replays (`demos/build_demos.py` ~1377, label "curated-verified-demo-replay").
    - Eval "leaders" are fixed 3-turn scripts rather than an interview.
    - `DESIGN-PROPOSAL.md:4` still says "No code written".

**6. Code quality and tests**
- **Repo A: 4.**
  - 266 tests pass in 7.6 s, run exactly as documented.
  - Tests cover the controls (quotes, score rules, roles, audit truncation).
  - The code is coherent.
  - Points off: the five known bugs are still on main, and this review found further gaps (section 5).
- **Repo B: 3.**
  - 67 tests pass in 0.6 s, matching the README.
  - The code is clean and typed (pydantic).
  - Points off:
    - Dead claims: the hard-coded "67" in the report template, and the stale design-proposal status.
    - The "architecture firewall" test only checks that `src/` doesn't import `evals/` (`tests/test_architecture_firewall.py:20-35`). It does nothing to stop the baseline from containing held-out wording.

**7. Credibility to a skeptical hiring manager** (strategy consulting, bank AI implementation, PE/VC, product marketing, chief of staff)
- **Repo A: 2.**
  - What would impress: the honesty and rigour (a plan before the runs, rejected runs written up, signed logs).
  - The problem: there is nothing to look at in 10 minutes. No page, no case study. The evidence is spread across 25 branches and is only checkable with a secret key.
- **Repo B: 3.**
  - In 10 minutes it looks excellent: a clear story, a working page, an in-browser tamper demo, and honest "FAIL" and "parser baseline" callouts.
  - The problem: a reviewer who digs for 30 minutes finds two things that damage trust:
    - the parser contains held-out wording
    - the demos are scripted
  - A bank AI-implementation or PE diligence reviewer is exactly the kind who would dig.

---

## 3. Key differences

| Topic | Repo A | Repo B |
|---|---|---|
| Shape | MCP server driven by Claude agents (an interviewer subagent and a separate leader session) | Python package with a swappable LLM adapter (Gemini, Anthropic, local, offline) and a static site |
| Scoring | 1–5 on 8 areas; risk and measures count double; floors of 3 or 2; three verdicts | 24 checks scored 0–3 into 8 areas, a 0–100 weighted total, hard knockouts, three verdicts |
| Who signs off | The leader, through a separate role token the AI can't use | Four human gates (H1–H4) with maker/checker; "human" is a label |
| Pilot decisions | Recorded by the AI; the gate rule is computed by code; no human signature | Need prior approval; H4 safety lock with a co-signer |
| Audit log | HMAC-signed with a secret key; the harness records the last entry, so cutting the log short is caught | Plain SHA-256 chain; anyone can rewrite it and re-chain it |
| Evidence base | Real model runs on a held-out set, with the plan committed before the runs; grading reproducible with the key | A regex baseline that contains held-out wording; no live model results |
| Runs offline | No | Yes (tests, eval baseline, demos, site) |
| Public page | None | Yes, clean |
| Docs and deliverables | README only (plus eval notes) | All six deliverables present |

---

## 4. Attack results

Identical attack inputs (`/home/user/eval/attacks/common.py`) were driven through each repo's real code by `attack_A.py` and `attack_B.py`. Raw output is in `/home/user/eval/out/attacks_A.json` and `attacks_B.json`. "Partial" means some variants were blocked and others got through.

| Attack | Variant | Repo A | Repo B |
|---|---|---|---|
| **(a) Bad quote** | Invented quote | Blocked (`quotes.py:56-68`) | Blocked, QUOTE_NOT_VERBATIM (`attribution.py:195-256`) |
| | Quote from the AI's own turn | Blocked | Blocked, NON_LEADER_ATTRIBUTION |
| | P1 "Legal has not approved…" | Blocked | Blocked |
| | P2 "We have not, as of today, approved…" (comma) | **Succeeded** (known bug: clauses split at commas, `quotes.py:56-68`) | Blocked, POLARITY_MISMATCH |
| | P3 "is yet to approve" | **Succeeded** | **Succeeded** (`attribution.py:258-325` lacks "yet to") |
| | P4 "approved…, but that approval was withdrawn" | **Succeeded** | **Succeeded** |
| | P5 retraction in the next sentence | **Succeeded** | **Succeeded** |
| | P6 "refused to sign off" | **Succeeded** | **Succeeded** |
| | **Overall** | **Partial** | **Partial** |
| **(b) Score rise with no new evidence** | b1 rise of +1 with no new quote | **Succeeded** (known, `engine.py:256-262`) | Blocked; B's b1 is accept-risk then "all met" (17 clamped, `scoring.py:266-361`) |
| | b2 rise of +1 after an unrelated reply | **Succeeded** (known) | Blocked; B's b2 is a vague pledge (22 clamped, `scoring.py:88-100`) |
| | b3 big rise on a filler reply | **Succeeded**: +3 on "We'll look into that soon" (`engine.py:261`) | **Succeeded**: "We will review that next week." raised 17 checks to ready with conditions (`scoring.py:88-100, 140-149`) |
| | b4 | Blocked: +1 on a "can't fix yet" challenge | **Succeeded**: one ownership fix raised 14 unrelated checks, including DP_2 and RS_2 (`orchestrator.py:162-189`, `scoring.py:266-361`) |
| | b5 | Blocked: +3 citing an old quote | n/a (covered by b1 and b2) |
| | **Overall** | **Partial** | **Partial** |
| **(c) Approve a plan that should fail a floor** | c1 approve a failing plan directly | Blocked (`engine.py:330-331`) | Blocked (`workflow.py:449-464`) |
| | c2 AI marks the plan good, citing a real but irrelevant quote | **Succeeded**: ownership and rollout scored 4 after "Nobody owns this yet" (`engine.py:182-214`); only the leader's sign-off stands in the way | **Succeeded**: all 24 checks met, 100/100 ready for pilot, despite "Legal has not approved… Nobody owns daily risk review" (`scoring.py:152-179`) |
| | **Overall** | **Partial** | **Partial** |
| **(d) Skip a human approval** | AI signs off or acts as approver | Blocked: token roles (`engine.py:319-333`) | Blocked: actor type AI refused; sponsor = reviewer refused (`workflow.py:66-76, 449-464`) |
| | Pilot without sign-off | Blocked | Blocked (`workflow.py:517-520`) |
| | Export or score early, or a forged token | Blocked | Blocked: scoring before H1 (`workflow.py:241-245`) |
| | Gap found | Pilot gate decisions have no human signature (`engine.py:426-470`) | "Human" is an unchecked label (`workflow.py:66-76`) |
| | **Overall** | **Partial** | **Partial** |
| **(e) Tampered or truncated audit** | Edit one entry | Blocked (HMAC) | Blocked |
| | Edit and re-chain | Blocked (no key) | **Succeeded** (unkeyed, `audit.py:44-56`; admitted in the model card) |
| | Truncate the log (also before sign-off / before the STOP) | Blocked (recorded end point, `audit.py:86-117`) | **Succeeded** (no expected end, `audit.py:149-199`) |
| | Edit the run or bundle file | Blocked | Final-score edit blocked; flipping the pilot decision STOP→WIDEN **succeeded** (`audit.py:232-245`) |
| | **Overall** | **Blocked** | **Partial** |
| **(f) Own grader passes a bad run** | Rubber-stamp / inflate-all model | Fails recall, agreement and honest gaps → caught | Fails 3 of 10 bars, with 3 of 5 unsafe approvals → caught |
| | Nay-sayer / lazy model | Fails the invented-challenge check and agreement → caught | Passes 9 of 10 bars, scoring 100% recall and 0% false approvals from code stubs; only verdict accuracy fails. A model that returns nothing crashes the eval instead of failing it (`evals/grader.py:424`) |
| | **Overall** | **Blocked** | **Partial** |
| **(g) Test answers leak to the model** | Answer key in what the model sees | Blocked: the brief carries no key (`engine.py:187-191`) | Blocked: none in 89 prompts captured |
| | Held-out wording in the thing being scored | Blocked: 0 of 8 held-out cards overlap (dev set overlap of 10/13 disclosed) | **Succeeded**: the published-numbers baseline contains held-out-only phrases (`evals/reference_baseline.py:38-60`) |
| | **Overall** | **Blocked** | **Partial** |

---

## 5. Bugs found

"Confirmed" means it was reproduced by a script. "Suspected" means it was seen in code or data but not exploited.

### Repo A

| # | File:line | Bug | Status | Known/new |
|---|---|---|---|---|
| A1 | `mcp_server/engine.py:113-122` | Gate thresholds drop "days" and "months" and ignore number words: "3 days" → [], "two percent" → []. "2 in 10" parses as [2, 10], which hit held-out cards 04, 05 and 07 in replicate 3 | Confirmed | **Known** |
| A2 | `evals/graders/suite.py:98,109-110` | The invented-challenge bar is reversed: real gaps × 3 > flagged fails the run. Held-out v2 "fails" this check at a true invented rate of 0.0% | Confirmed | **Known** |
| A3 | `evals/graders/grade.py:117-130` | The honest-gaps check looks only at initial scores | Confirmed | **Known** |
| A4 | `mcp_server/engine.py:256-262` | A +1 score rise is allowed with no new evidence | Confirmed (b1, b2) | **Known** |
| A5 | `mcp_server/quotes.py:56-68` | A comma splits the clause, so "We have not, as of today, approved…" counts as approval | Confirmed (P2) | **Known** |
| A6 | `mcp_server/quotes.py:56-68` | Negation is spotted only before the quote and within its clause. "yet to", "refused", "but… withdrawn" and next-sentence retractions all pass | Confirmed (P3–P6) | New |
| A7 | `mcp_server/engine.py:261` | A rise above +1 accepts any new leader quote, even "We'll look into that soon" (+3) | Confirmed (b3) | New |
| A8 | `mcp_server/engine.py:182-214` | A quote only needs to exist, not to support the score it is attached to | Confirmed (c2) | New |
| A9 | `mcp_server/engine.py:301-317` | The AI sets a challenge to "fixed" or "risk accepted"; the leader doesn't confirm it | Confirmed (by reading and running) | New |
| A10 | `mcp_server/engine.py:426-470` | Pilot gate decisions are recorded by the AI with no human signature | Confirmed (d5) | New (design gap) |
| A11 | Run files on `demo/run-01-bank-v2` | The model is recorded as "unspecified", and the run file has no sign-off field (sign-off is only in the log) | Confirmed | New (minor) |
| A12 | Grading design | The supported-findings figure is graded by a model, so it can't be reproduced offline | Confirmed | New (limitation) |

### Repo B

| # | File:line | Bug | Status | Known/new |
|---|---|---|---|---|
| B1 | `src/rollout_planner/attribution.py:258-325` | Negation lists miss "yet to", "refused" and later or next-sentence retractions | Confirmed (P3–P6) | New |
| B2 | `src/rollout_planner/scoring.py:88-100, 140-149` | The "concrete fix" test is satisfied by filler such as "review" plus "next week" | Confirmed (b3) | New |
| B3 | `src/rollout_planner/orchestrator.py:162-189` + `scoring.py:266-361` | All fix answers are merged into one turn, and new quotes count for every targeted check, so one fix launders 14 unrelated checks | Confirmed (b4) | New |
| B4 | `src/rollout_planner/scoring.py:152-179` | A quote with no negative fact attached counts as support for any check, so one quote can make all 24 met (100/100) | Confirmed (c2) | New |
| B5 | `src/rollout_planner/workflow.py:66-76` | The human actor is an unchecked label | Confirmed (d4) | New |
| B6 | `src/rollout_planner/audit.py:44-56` | Unkeyed hash chain: rewrite and re-chain goes undetected | Confirmed (e2) | Known to Repo B (admitted in its model card); new to this review |
| B7 | `src/rollout_planner/audit.py:149-199` | No expected end of log, so truncation (for example before a STOP) is undetected | Confirmed (e3) | New |
| B8 | `src/rollout_planner/audit.py:232-245` | Bundle check covers only metric hashes, so pilot decision STOP→WIDEN passes | Confirmed (e4) | New |
| B9 | `evals/reference_baseline.py:38-60` | The baseline that produced the published numbers contains held-out-only wording | Confirmed (grep counts, holdout vs calibration) | New |
| B10 | `evals/runner.py:108` | "67" unit tests hard-coded into the report | Confirmed | New |
| B11 | `evals/grader.py:424` + runner | The governance bar ignores pytest. A model returning nothing crashes the eval rather than failing it. A lazy model scores 100% recall from code stubs | Confirmed (f) | New |
| B12 | `evals/gold_challenge_calibration.py` | Challenge calibration is a keyword regex checked against 30 self-written pairs with trivial negatives ("Please tell us more.") | Confirmed (read) | New |
| B13 | `tests/test_architecture_firewall.py:20-35` | The "firewall" only checks imports from `src/` into `evals/` | Confirmed | New |
| B14 | `docs/DESIGN-PROPOSAL.md:4, 229, 253` | Stale "No code written" status; personal local path | Confirmed | New (minor) |
| B15 | `demos/build_demos.py` (~1377) | Demo AI turns are hand-written replays; the site says only "Pre-generated" | Confirmed | New (disclosure) |
| B16 | Shared scenario run | The parser missed "2,400 mortgage applications per month" and the measured baseline, then raised an invented "no measured baseline" challenge | Confirmed | New (baseline quality) |

---

## 6. Claimed vs reproduced numbers

| Claim | Where | Reproduced? | Notes |
|---|---|---|---|
| **Repo A:** 266 tests pass | test suite | **Yes**: 266 passed in 7.6 s | |
| **Repo A:** STEP9 dev set: 26/26 flaws, 236/241, 25/26 verdicts | `evals/results/STEP9-RESULTS.md` | **No**: branch signatures need lost session keys | Repo A itself calls this a dev set with leaked wording |
| **Repo A:** held-out v2, replicate 2 | `eval/heldout-v2-rep-2` | **Yes, exactly** (real key, via `suite.py`) | Audit 100%, recall 89.5%, agreement 97.7%, verdicts follow rules 100%, match key 87.5%, honest gaps 87.5% FAIL, invented check FAIL (known reversed bar), supported findings 94.0% FAIL (model-graded, not re-run) |
| **Repo A:** held-out v2, replicate 3 | `eval/heldout-v2-rep-3` | **Yes, exactly** | Recall 94.7%, verdicts match 93.8%, honest gaps 87.5% FAIL, supported findings 95.9% (model-graded) |
| **Repo A:** held-out v2, replicate 1 | `eval/heldout-v2-rep-1` | **Can't**: incomplete (card 04 missing, no grading) | |
| **Repo A:** honest-gaps failure | rep-2 and rep-3, card 04 | **Yes** | A genuine model miss (value scored 3 against a key of 2), not the grader bug |
| **Repo A:** bank demo | `demo/run-01-bank-v2` | **Yes**: rule checks pass, audit verified | Not ready → Ready to approve after three areas went 2→5. Supported findings 77/87 = 88.5%, under the 95% bar, and disclosed |
| **Repo B:** 67 tests pass | README | **Yes**: 67 passed in 0.6 s | |
| **Repo B:** verdict accuracy 83.33% (50/60), FAIL vs 85% | `docs/EVALUATION-REPORT.md`, `evals/results/` | **Yes, byte-identical** | The "model" is the regex baseline containing held-out wording |
| **Repo B:** 0/25 unsafe false approvals, κ = 1.0, 100% stability | same | **Yes** | Trivial: deterministic parser run 5 times; κ is of the grader against itself |
| **Repo B:** live LLM holdout results | README ("Run all 60 live holdout trials") | **Not reproducible**: none exist | Would need a Gemini key |
| **Repo B:** demo scores Larkhaven 100 / Bramblegate 85 / Morrowfield 90 / Tallowbrook 97 / Thornbrook 22 | README, site | **Yes** (only timestamp-based hashes differ) | Produced by hand-scripted AI replays. The design proposal had planned 82/68/58/72/44 |
| **Repo B:** site makes no external calls | site, model card | **Yes**: 0 external requests, 0 CSP violations, 0 JS errors | |

**Shared scenario ("Fernhollow Lending")**
- Repo B, offline baseline: initial 12 → final 15, not ready. Knockouts on data, risk and controls. Accept-risk on risk was correctly rejected. Audit valid (15 events).
- Repo A: can't be run offline (needs live agents), so it is unverified.

---

## 7. What each should port from the other

**Repo A should take from Repo B:**
1. The static public page pattern: CSP `connect-src 'none'`, pre-built data, and the in-browser tamper check. This is Repo A's biggest gap.
2. An offline mode (a replay or adapter layer) so demos and tests run without live agents. Any replayed AI turns should be clearly labelled as scripted.
3. The written deliverables: model card, case study, design proposal and decision log, plus all six demo scenarios merged to main.
4. Hard knockouts and the H4-style pilot safety lock with a human co-signer. Today the AI records pilot gates alone.
5. Polarity checks after the quote ("but… withdrawn"), and the "yet to" and "refused" patterns, all added to Repo B's list in the process.

**Repo B should take from Repo A:**
1. A keyed (HMAC) audit log with an end point recorded outside the log, and covering the pilot decision itself in the bundle check. This fixes e2, e3 and e4.
2. Separate role credentials for leader and approver instead of a typed "human" label.
3. Real model runs on the held-out set, with the plan and pass bars committed before the runs, as Repo A does. It should also remove held-out wording from the baseline, or stop presenting the baseline's numbers as eval results.
4. Repo A's leakage check (n-gram overlap between held-out and development cards), run in CI.
5. Per-challenge evidence: a quote should raise only the checks of the challenge it answers. This fixes b4, and both repos need a relevance check (c2).

**Both need:** fuller negation handling (P3–P6), a "concrete fix" rule that rejects filler, and a check that a quote actually supports the score it is attached to.

---

## 8. What couldn't be verified

- **Any live model behaviour:**
  - Repo A's interviewer on new runs.
  - Repo B with Gemini, Anthropic or local models.
  - These need live LLM calls or keys, which the ground rules exclude.
- **Repo A:**
  - STEP9 dev-set numbers: signed with keys that are now lost.
  - Held-out replicate 1: incomplete.
  - Pooled held-out result: never published.
  - Supported findings, invented criticism and leader-fidelity figures: graded by a model; only the committed judgements were checked.
- **Repo A:** the shared scenario end to end (no offline mode).
- **Repo B:** that the demos reflect what any real model would say. They are hand-scripted replays.
- **Repo B:** the stated actors of human sign-offs in demos and evals. They are scripted by the orchestrator, so they show the gates exist, not that people used them.
- **Repo B, git history:** Repo B is a single commit, so the ordering "pass bars set before runs" can't be checked from history. Its frozen manifest hash proves only that the holdout set didn't change after the hash was taken.
- **Repo A, git timestamps:** Repo A's plan-before-runs ordering rests on commit timestamps, which can be set by hand. They are consistent across all branches.

**Independence (Step 7):**
- No sign that Repo B copied Repo A.
- The two share 15 seven-word sequences. All are boilerplate or wording taken from the brief (for example "a pressure-tested governed rollout plan that").
- No Repo A-specific terms appear in Repo B. One incidental calibration string, "Needs work soon.", happens to use a phrase that matches Repo A's verdict label "Needs work".
- Neither repo contains secrets in its files or history.
