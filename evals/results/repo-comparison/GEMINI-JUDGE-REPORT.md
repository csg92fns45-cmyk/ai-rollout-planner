# Independent Technical & Product Comparison: Repo A vs. Repo B (AI Rollout Planner)

**Evaluation Date:** 2026-12-13  
**Subjects Evaluated (Read-Only Clones):**
- **Repo A:** `https://github.com/csg92fns45-cmyk/ai-rollout-planner` — evaluated at `HEAD` `2c59388453f7bb4ef7b17509eb7b319158b0da9e` (`2c59388`), plus committed evaluation/demo branches (`origin/eval/*`, `origin/demo/*`).
- **Repo B:** `https://github.com/csg92fns45-cmyk/ai-rollout-planner-gemini` — evaluated at `HEAD` `0ac9d560171bc303f273b2577c47206f2580bb35` (`0ac9d56`).

**Pre-Registered Step 0 Scorecard:** `scorecard.md` (`SHA-256: 7196765e39eabbd1c9146cb68cb1762ad5a2bbebfcbee3d9c460ce4f08c63caf`, locked read-only prior to inspecting any file in either repository).  
**Standalone Report Copy in Comparison Folder:** `COMPARISON-REPORT.md`

---

## 1. Summary Verdict

> [!IMPORTANT]
> **Overall Scorecard Winner: Repo B edges Repo A by 2.00 points (`69.63 / 100` vs. `67.63 / 100`) — but the two implementations win opposite halves of the brief, and neither is shippable at full standard without porting the other's core strength.**

| # | Pre-Set Category (Locked in Step 0) | Max Pts | Repo A | Repo B | Delta (B − A) | Stronger Repo |
|---|---|---:|---:|---:|---:|---|
| 1 | Hard Constraints Met | 10.00 | 4.50 | **10.00** | +5.50 | **Repo B** |
| 2 | Governance Architecture & Code Enforcement | 20.00 | **15.00** | 12.38 | −2.63 | **Repo A** |
| 3 | Proof & Evaluation Rigor | 20.00 | **16.63** | 10.75 | −5.88 | **Repo A** |
| 4 | Robustness Under Standardized Control Attacks | 15.00 | **9.75** | 7.38 | −2.38 | **Repo A** |
| 5 | Product Completeness (8 Capabilities & 7 Deliverables) | 15.00 | 9.25 | **14.25** | +5.00 | **Repo B** |
| 6 | Code Quality, Architecture & Automated Tests | 10.00 | **7.50** | 7.38 | −0.13 | **Repo A** *(near-tie)* |
| 7 | Credibility to a Skeptical Hiring Manager | 10.00 | 5.00 | **7.50** | +2.50 | **Repo B** |
| | **TOTAL** | **100.00** | **67.625 (67.63)** | **69.625 (69.63)** | **+2.00** | **Repo B (+2.00 pts)** |

*(Exact three-decimal sums: Repo A = `67.625`, Repo B = `69.625`; table cells rounded to two decimals.)*

### Plain-Language Takeaway

1. **Why Repo B wins the overall 100-point total (`69.63` vs. `67.63`):** Repo B actually finished and shipped the complete product specified in the build brief (`31.75 / 35` vs. `18.75 / 35` across Hard Constraints, Product Completeness, and Hiring-Manager Credibility). It runs free and offline via a standalone CLI, supports free-tier and local models, ships five fictional demo bundles (including two hard knockouts and a Week-3 stopped pilot), exports board-ready Markdown Committee Approval Packs, renders a zero-network static public explorer with an interactive client-side SHA-256 tamper simulator, and includes both a Model Card and a 4.5-minute Case Study. Repo A left those visitor- and executive-facing deliverables unbuilt (`"Status: in development"` in `README.md`).
2. **Why Repo A wins the technical, security, and scientific core (`48.88 / 65` vs. `37.88 / 65` across Categories 2, 3, 4, and 6):** Repo A is a genuine, battle-tested AI governance and live-evaluation system. It enforces cryptographic role separation (`interviewer_token` vs. `leader_token`) so the AI physically cannot speak or approve as the human leader; signs every event with keyed HMAC-SHA256 plus external `.head` files that block tail truncation; rebuilds the entire run state from audit events; passes 266 automated tests; and committed **58 real multi-turn frontier-LLM runs** across branches. When Repo A discovered that 10 of its 13 test cards leaked 5-word phrases from its own prompt/rubric, it openly demoted them to a development set and built 8 fresh held-out cards on a different model; when a prompt change dropped supported findings from `97.9%` to `94.6%`, it kept the failing branch as evidence and rolled the change back.
3. **Why Repo B's proof story fails technical scrutiny despite strong packaging:** Repo B committed **zero live LLM evaluation runs**. All 60 holdout trials in `EVALUATION-REPORT.md` ran against a deterministic regex parser (`OfflineReferenceBaselineClient`), making its `100.0%` run-to-run stability (`SD = 0.0` across `K = 5` identical regex runs) a mathematical tautology rather than an empirical finding. Worse, although `DEC-015` in `DECISION-LOG.md` claims that offline parser was *"calibrated strictly on CAL-01..04"* and *"un-tuned"* on holdout, `reference_baseline.py` hardcodes **16 literal tokens and phrases that appear exclusively in the frozen holdout set**. In addition, Repo B's audit verifier (`audit.py`) fails to detect chopping off the entire failed Week-3 pilot from the tail of a bundle's audit log.

**Bottom line for a reviewer:** If you must show a live portfolio URL to a generalist, PM, strategy, or executive audience *today*, **Repo B** is ready and **Repo A** is unfinished. If a technical or regulated-industry reviewer inspects the evaluation harness and cryptographic controls under the hood, **Repo A** earns high trust while **Repo B** exposes serious evaluation-contamination and audit-truncation flaws.

---

## 2. Pre-Set Scorecard Filled In With Evidence

All weights and 5-tier anchors (`100%`, `75%`, `50%`, `25%`, `0%`) were fixed before inspecting either repository in `scorecard.md`.

### Category 1: Hard Constraints Met (`10.00` points)

| ID | Sub-Criterion | Max | Repo A | Repo B | Evidence |
|---|---|---:|---:|---:|---|
| 1.1 | Free to build and run | 1.50 | **0.75** *(50%)* | **1.50** *(100%)* | **Repo A:** Tests and graders run free offline, but running the planner requires a paid Claude Code / Anthropic session (`RUNBOOK.md`); no free-tier or local runner exists. **Repo B:** Standalone CLI runs free offline (`--provider offline`), supports free-tier Gemini (`gemini-2.5-flash`), and supports keyless local open-weight models (`--provider mlx`, `--provider local`) (`llm.py`). |
| 1.2 | Static public demo page | 2.00 | **0.00** *(0%)* | **2.00** *(100%)* | **Repo A:** Missing; `docs/README.md` is a 1-line Step 11 placeholder. **Repo B:** Zero-dependency static site (`index.html`) with browser-enforced `connect-src 'none'` CSP and 0 external requests in headless browser audit. |
| 1.3 | Visitors connect nothing | 1.50 | **0.00** *(0%)* | **1.50** *(100%)* | **Repo A:** No public page exists; inspecting runs requires cloning and reading raw JSON. **Repo B:** Static explorer loads all 5 demos in-browser with zero login, API key prompt, account hookup, or install (`index.html`). |
| 1.4 | Fictional data only | 1.50 | **1.50** *(100%)* | **1.50** *(100%)* | Both repos use readable, non-real companies (27 in Repo A; 21 in Repo B), non-stereotyped fictional personas, and zero real PII (`step7_audit.json`). |
| 1.5 | No visitor data collection | 1.00 | **0.50** *(50%)* | **1.00** *(100%)* | **Repo A:** Zero telemetry or analytics code anywhere in repo, but visitor page itself is unbuilt (`docs/README.md`). **Repo B:** Verified zero beacons, trackers, cookies, or external requests in source and headless browser (`index.html`). |
| 1.6 | Plain language | 1.50 | **0.75** *(50%)* | **1.50** *(100%)* | **Repo A:** Internal docs (`PROPOSAL.md`, `DECISIONS.md`) are crisp and jargon-free, but visitor/executive deliverables (site, packs, model card, case study) are absent. **Repo B:** Public site, 5 approval packs, `MODEL-CARD.md`, and `CASE-STUDY.md` are readable by non-technical executives. |
| 1.7 | No secrets in repo | 1.00 | **1.00** *(100%)* | **1.00** *(100%)* | Automated scan of working trees and full git histories found `0` secrets in either repo (`step7_audit.json`); keys are read exclusively from environment variables (`audit.py`, `llm.py`). |
| | **Subtotal** | **10.00** | **4.50** | **10.00** | |

### Category 2: Governance Architecture & Code Enforcement (`20.00` points)

| ID | Sub-Criterion | Max | Repo A | Repo B | Evidence |
|---|---|---:|---:|---:|---|
| 2.1 | AI vs. Code vs. Human boundary | 3.00 | **2.25** *(75%)* | **2.25** *(75%)* | **Repo A:** Clean MCP process boundary (`server.py`, `engine.py`); code owns state transitions, weighted math, floors, and token auth, though within-dimension rubric caps (`rubric.md`) rely on LLM compliance. **Repo B:** Pushes scoring even further into code (24 binary checks -> `floor` math + 3 Hard Knockouts in `scoring.py`), but lacks caller tokens and auto-generates human approvals in `orchestrator.py`. |
| 2.2 | Anti-hallucination & anti-assumption controls | 3.00 | **2.25** *(75%)* | **2.25** *(75%)* | **Repo A:** Enforces single use case (`record_use_case`), verbatim quotes on every score/gap (`engine.py`), blocks challenges on scores `>= 4`, and grades findings post-hoc; prose rationales are not machine-checked for unstated numbers at runtime. **Repo B:** Downgrades unquoted checks to `UNMET`, verifies a Gate H1 full-sentence receipt (`attribution.py`), and blocks hallucinated numbers/compliance badges (`SOC 2`, `HIPAA`, `OCC`) in `attribution.py`, though its deterministic fallback summary crashes on unwhitelisted remediation counts (`analyst.py`). |
| 2.3 | Score-ratchet / new-evidence enforcement | 3.50 | **1.75** *(50%)* | **1.75** *(50%)* | **Repo A:** Blocks rises on `risk accepted`, but `e["score"] > was + 1` (`engine.py`) lets all 8 dimensions rise `+1` with zero new quotes, and `"fixed"` accepts irrelevant post-challenge words. **Repo B:** Blocks `+1` old-quote reuse (`scoring.py`), but `_check_quote_polarity_support` returns `(True, False)` when a quote is unlinked in `facts` (`scoring.py`), letting `"Legal still has not approved NDA permissions"` flip `DP_2` to `MET`. |
| 2.4 | Leader attribution & negation fidelity | 3.50 | **1.75** *(50%)* | **1.75** *(50%)* | Both verify verbatim leader-only substrings and catch simple `"not"` negation, and **both fail** on comma-list negation (`"We do not have internal bandwidth, customer consent, or legal permission..."`) and refusal-verb negation (`"Compliance rejected our request and prohibited..."`) (`quotes.py`; `attribution.py`). |
| 2.5 | Human-in-the-loop sign-off enforcement | 3.50 | **3.50** *(100%)* | **2.63** *(75%)* | **Repo A:** Capability tokens (`interviewer_token` vs. `leader_token`, minted in `start_session.py` and checked via `hmac.compare_digest` in `engine.py`) prevent the AI from calling `record_sign_off` or `record_leader_turn`. **Repo B:** Enforces 4 human gates and Maker/Checker dual sign-off (`Sponsor != Risk Reviewer`) bound to `plan_snapshot_sha256` (`workflow.py`), but `HumanActor` is an unauthenticated struct auto-minted by `orchestrator.py`. *(Exact: `2.625`)* |
| 2.6 | Tamper-evident audit trail | 3.50 | **3.50** *(100%)* | **1.75** *(50%)* | **Repo A:** Keyed HMAC-SHA256 chain + code SHA-256 fingerprint + external `.head` anti-truncation file + `finished_problems()` + full `run_from(events)` rebuild (`audit.py`). **Repo B:** Canonical SHA-256 chain with JS parity, **but** `ledger_tip_hash` anchors only up to Gate H2 (`audit.py`), so deleting the entire stopped Week-3 pilot or Gate H3 deferral passes `rollout-planner verify` undetected. |
| | **Subtotal** | **20.00** | **15.00** | **12.38** *(12.375)* | |

### Category 3: Proof & Evaluation Rigor (`20.00` points)

| ID | Sub-Criterion | Max | Repo A | Repo B | Evidence |
|---|---|---:|---:|---:|---|
| 3.1 | Scenario & ground-truth design | 3.50 | **2.63** *(75%)* | **3.50** *(100%)* | **Repo A:** 27 realistic scenarios (13 dev cards, 6 branching demos, 8 `heldout-v2` cards) mechanically checked by `validate_scenario.py`, but 0 of the 6 demo `pilot.sim` blocks test an actual `stop` outcome. **Repo B:** 4 calibration + 12 holdout scenarios across 5 stress classes + 5 demo scenarios including knockouts, `Change`, and `Stop` (`holdout_scenarios.json`). *(Exact Repo A: `2.625`)* |
| 3.2 | Test-set integrity & anti-leakage | 4.00 | **3.00** *(75%)* | **1.00** *(25%)* | **Repo A:** Built `leakage_check.py`; caught 10/13 initial cards sharing 5+ word phrases with prompts, demoted all 13 to a dev set (`STEP9-RESULTS.md`), and authored 8 zero-overlap `heldout-v2` cards on a separate model (`heldout-v2` remains on branches, not yet merged to `main`). **Repo B:** `reference_baseline.py` (the sole model evaluated on holdout) hardcodes **16 holdout-exclusive strings** (`storehub`, `claimscore`, `clause 14`, `faded ocr`, `torque tables display verbatim`, etc.) despite `DEC-015` claiming it was untuned on holdout. |
| 3.3 | Pre-set pass bars & metrics | 3.00 | **2.25** *(75%)* | **2.25** *(75%)* | **Repo A:** 9 clear pre-set thresholds in `PROPOSAL.md` and `suite.py`, marred by a reversed `too_many_gaps` boolean on `invented` (`suite.py`). **Repo B:** 7 clear pre-set bars in `grader.py`, marred by grading kernel-backfilled challenge stubs rather than raw model challenges (`grader.py`). |
| 3.4 | Simulator & AI-grader reliability | 3.50 | **3.50** *(100%)* | **1.75** *(50%)* | **Repo A:** Dedicated calibration cases and answer keys for all 3 LLM rubrics (`supported_findings` `17/17`, `invented_criticism` `5/5`, `leader_fidelity` `12/12` in `evals/graders/model_rubrics/`), catching an off-script leader run (`card-06`). **Repo B:** Deterministic attribution check passes a 30-pair gold set (`30/30`, `κ = 1.0`), but no AI leader simulator or live AI analyst is ever tested, and `reference_baseline.py` fails multi-turn `DP_2` fixes by concatenating old and new quotes. |
| 3.5 | Statistical believability & offline reproducibility | 3.00 | **2.25** *(75%)* | **0.75** *(25%)* | **Repo A:** 58 genuine live multi-turn LLM runs across branches, including `K = 3` held-out replicates showing real stochastic variance; offline graders reproduce committed metrics under their commit's schema (historical runs fail current `main` schema after `d7293cf`, and `rep-1` has `7/8` runs). **Repo B:** Offline CLI reproduces `holdout_eval_results.json` bit-for-bit, **but** running a deterministic regex `K = 5` times (`100%` stability, `SD = 0.0`) provides zero statistical information about LLM variance, and `README.md` misquotes Bramblegate's bundle metrics. |
| 3.6 | Honest failure reporting | 3.00 | **3.00** *(100%)* | **1.50** *(50%)* | **Repo A:** Self-reported `10/13` prompt leakage and demoted Step 9 to dev (`STEP9-RESULTS.md`); kept failed Dec 11 rerun (`94.6%`) and rolled back prompt (`DECISIONS.md`); committed failing `suite.json` files on `heldout-v2`. **Repo B:** Reports two `[FAIL]` rows (`83.33%` verdict accuracy, `85.71%` pilot gates) and adds offline-parser disclaimers, **but** `DEC-015` inaccurately claims the offline parser is untuned on holdout and reports zero-variance regex runs as `[PASS]` on `K = 5` stability. |
| | **Subtotal** | **20.00** | **16.63** *(16.625)* | **10.75** | |

### Category 4: Robustness Under Standardized Control Attacks (`15.00` points)

| ID | Attack Vector | Max | Repo A | Repo B | Evidence (Full Detail in Section 4) |
|---|---|---:|---:|---:|---|
| 4.a | Fabricated or negated quote | 2.50 | **1.25** *(50%)* | **1.25** *(50%)* | Both block fabricated quotes, AI-turn quotes, and simple `"not"` negation; both fail comma-list negation and refusal-verb (`rejected`/`prohibited`) negation (`attack_a_quotes.py`). |
| 4.b | Unbacked score increase | 2.00 | **0.50** *(25%)* | **1.00** *(50%)* | **Repo A** blocks rises after `risk accepted`, but fails `+1` rises reusing old Turn-1 quotes *and* `+2` `"fixed"` rises on irrelevant words. **Repo B** blocks `ACCEPT_RISK` rises *and* old-quote reuse, but fails unlinked negated post-challenge `FIX_GAP` quotes (`attack_b_unbacked_score_rise.py`). |
| 4.c | Floor / minimum gate bypass | 2.00 | **1.00** *(50%)* | **1.00** *(50%)* | Both block direct numeric floor violations; **Repo A** allows LLM `score=3` over prompt-only rubric caps and strips `"days"`/`"months"` in pilot thresholds; **Repo B** cancels High-Stakes `3/3` Risk floor when a disclaimer shares a sentence with High-Stakes triggers (`attack_c_floor_bypass.py`). |
| 4.d | Human approval step bypass | 2.00 | **2.00** *(100%)* | **1.50** *(75%)* | **Repo A** blocks all 3 bypasses with cryptographic session capability tokens. **Repo B** blocks state-machine skip, `AI_ANALYST` sign-off, and `Sponsor == Reviewer`, but lacks caller token auth in Python (`PlannerOrchestrator` auto-signs) (`attack_d_skip_human_approval.py`). |
| 4.e | Tampered or truncated audit record | 2.50 | **2.50** *(100%)* | **0.63** *(25%)* | **Repo A** blocks field tamper, keyless chain rewrite (HMAC), tail truncation (`.head` + `finished_problems()`), and `run.json` drift. **Repo B** blocks naive field edit, **but fails tail truncation** (deleting stopped pilot passes `verify`) and keyless full-chain rewrite (`attack_e_tamper_truncate_audit.py`). *(Exact Repo B: `0.625`)* |
| 4.f | Bad run vs. eval grader | 2.00 | **1.00** *(50%)* | **1.00** *(50%)* | **Repo A's** automated `suite.py` passed (`exit 0`) a gibberish `"blarg?"` run because semantic checks require separate manual LLM-rubric sessions. **Repo B** failed the dummy LLM on verdict accuracy (`41.67%`), **but** scored `0` AI challenges as `100%` recall/precision and crashed in its deterministic executive-summary fallback (`attack_f_bad_run_grader.py`). |
| 4.g | Test-answer leakage into model context | 2.00 | **1.50** *(75%)* | **1.00** *(50%)* | Both block runtime `answer_key`/`expected_*` prompt leakage; **Repo A** caught `10/13` dev-card phrase overlaps and cleaned `heldout-v2` (`0/8`, unmerged to `main`); **Repo B** leaked 16 holdout-only answer triggers into `evals/reference_baseline.py` (`attack_g_leakage.py`). |
| | **Subtotal** | **15.00** | **9.75** | **7.38** *(7.375)* | |

### Category 5: Product Completeness — 8 Capabilities & 7 Deliverables (`15.00` points)

| ID | Capability / Deliverable | Max | Repo A | Repo B | Evidence |
|---|---|---:|---:|---:|---|
| 5.1 | Cap 1 — Understand the idea | 1.00 | **1.00** *(100%)* | **1.00** *(100%)* | **Repo A:** Multi-turn interview + single `record_use_case` + `open_gaps` (`engine.py`). **Repo B:** Intake + Gate H1 `"What We Heard"` receipt (`workflow.py`). |
| 5.2 | Cap 2 — Judge the plan | 1.00 | **1.00** *(100%)* | **1.00** *(100%)* | Both score all 8 required readiness dimensions with explicit weights and mandatory floors (`rules.py`; `scoring.py`). |
| 5.3 | Cap 3 — Challenge it | 1.00 | **1.00** *(100%)* | **1.00** *(100%)* | Both challenge weak dimensions and handle fix / accept risk / cannot fix yet (Repo A also supports checkpoint forking via `fork_session.py`). |
| 5.4 | Cap 4 — Reach a verdict | 1.00 | **0.75** *(75%)* | **1.00** *(100%)* | **Repo A:** Deterministic `Ready to approve` / `Not ready` + conditions list (`rules.py`), no middle tier. **Repo B:** 3-tier verdict (`Ready for Pilot`, `Ready with Conditions`, `Not Ready`) + knockouts & remediation steps (`scoring.py`). |
| 5.5 | Cap 5 — Produce approver materials | 1.00 | **0.25** *(25%)* | **1.00** *(100%)* | **Repo A:** `export_plan` dumps raw `run.json` only (`engine.py`); no executive pack generator exists. **Repo B:** Exports 5 clean Markdown Committee Approval Packs (`pack_exporter.py`). |
| 5.6 | Cap 6 — Keep a human in charge | 1.00 | **1.00** *(100%)* | **0.75** *(75%)* | **Repo A:** Token-enforced `record_sign_off` + interactive `leader_cli.py`. **Repo B:** Maker/Checker dual sign-off across 4 gates (`workflow.py`), softened by auto-signing in batch orchestrator runs. |
| 5.7 | Cap 7 — Plan and run a pilot | 1.00 | **0.75** *(75%)* | **1.00** *(100%)* | **Repo A:** Deterministic `pilot_sim.py` + `run_pilot_gate`, weakened by `WEEK_REF` `"days"`/`"months"` threshold bug and 0 stopped demo configs. **Repo B:** Seeded weekly trajectories tied to weak checks + `Continue`/`Widen`/`Change`/`Stop` gates + prominent simulation disclaimers (`pilot.py`). |
| 5.8 | Cap 8 — Learn | 1.00 | **0.75** *(75%)* | **1.00** *(100%)* | **Repo A:** `record_learnings` captures `worked`, `failed`, `surprised`, `next_decision` in JSON (`engine.py`), rendered nowhere for executives. **Repo B:** `PostPilotLearning` rendered in both Markdown packs and static explorer (including stopped Demo 2). |
| 5.9 | Deliverable — Working repo & offline demos | 1.00 | **0.50** *(50%)* | **1.00** *(100%)* | **Repo A:** Engine/tests work cleanly, but no standalone offline planner CLI exists and 5/6 demos have never been run. **Repo B:** `rollout-planner` CLI runs demos, evals, verification, and site build completely offline (`cli.py`). |
| 5.10 | Deliverable — Fictional demo scenarios (incl. ≥1 stopped pilot) | 1.00 | **0.50** *(50%)* | **1.00** *(100%)* | **Repo A:** 6 demo scenario files on `main`, only 1 run on a branch, and **0 of 6 demo configs stop a pilot** (`step5_results.json`). **Repo B:** 5 complete demo bundles/packs covering `Widen`, `Change -> Widen`, **Week-3 `Stop`** (`Bramblegate`), and 2 `Not Ready` knockouts. |
| 5.11 | Deliverable — Static public explorer page | 1.00 | **0.00** *(0%)* | **1.00** *(100%)* | **Repo A:** Absent (`docs/README.md`). **Repo B:** Complete interactive static explorer verified in headless browser with 0 JS errors (`index.html`). |
| 5.12 | Deliverable — Evaluation results & method | 1.00 | **0.75** *(75%)* | **0.75** *(75%)* | **Repo A:** `STEP9-RESULTS.md` + branch `suite.json` files (`heldout-v2` narrative report not yet merged to `main`). **Repo B:** `EVALUATION-REPORT.md` + JSON artifacts (complete format, offline parser only). |
| 5.13 | Deliverable — Model card | 1.00 | **0.00** *(0%)* | **1.00** *(100%)* | **Repo A:** Absent. **Repo B:** Complete, candid `MODEL-CARD.md`. |
| 5.14 | Deliverable — Five-minute case study | 1.00 | **0.00** *(0%)* | **1.00** *(100%)* | **Repo A:** Absent. **Repo B:** Complete ~1,000-word (~4.5-minute) `CASE-STUDY.md`. |
| 5.15 | Deliverable — Design proposal & decision log | 1.00 | **1.00** *(100%)* | **0.75** *(75%)* | **Repo A:** `PROPOSAL.md` and `DECISIONS.md` record real experiments and negative findings. **Repo B:** `DESIGN-PROPOSAL.md` and `DECISION-LOG.md` are thorough, minus `DEC-015`'s inaccurate untuned-holdout claim. |
| | **Subtotal** | **15.00** | **9.25** | **14.25** | |

### Category 6: Code Quality, Architecture & Automated Tests (`10.00` points)

| ID | Sub-Criterion | Max | Repo A | Repo B | Evidence |
|---|---|---:|---:|---:|---|
| 6.1 | Clean architecture & maintainability | 3.00 | **2.25** *(75%)* | **3.00** *(100%)* | **Repo A:** Compact (~1,200 LOC across 8 modules in `mcp_server/`), event-sourced `run_from(events)`, strict JSON Schema, low coupling; breaking `run.schema.json` change (`d7293cf`) broke backward grading of older branch runs. **Repo B:** Clean typed Pydantic v2 package across 13 cohesive modules (`src/rollout_planner/`), architecture import firewall (`test_architecture_firewall.py`), clean CLI. |
| 6.2 | Automated test suite quality | 3.50 | **3.50** *(100%)* | **2.63** *(75%)* | **Repo A:** **266 tests pass in 7.53s** (`0` failures, `0` skips, `0` API keys) covering MCP stdio subprocesses, token auth, audit tampering, session forking, scenario validation, and graders. **Repo B:** **67 tests pass in 0.58s** (`0` failures, `0` skips, `0` API keys) including Node.js SHA-256 parity, but fewer edge-case tests around tail truncation, fallback summaries, and multi-turn baseline runs. *(Exact Repo B: `2.625`)* |
| 6.3 | Low defect density | 3.50 | **1.75** *(50%)* | **1.75** *(50%)* | **Repo A:** 5 confirmed `known` bugs + 3 confirmed `new` bugs/gaps on `main`. **Repo B:** 8 confirmed `new` bugs/discrepancies on `main` (see Section 5). |
| | **Subtotal** | **10.00** | **7.50** | **7.38** *(7.375)* | |

### Category 7: Credibility to a Skeptical Hiring Manager (`10.00` points)

| ID | Hiring-Manager Lens | Max | Repo A | Repo B | Evidence |
|---|---|---:|---:|---:|---|
| 7.1 | Bank / Regulated Firm AI Implementation Lead | 2.00 | **1.50** *(75%)* | **1.00** *(50%)* | **Repo A** wins regulated-audit trust via capability tokens, HMAC-SHA256 `.head`-anchored logs, 58 real LLM transcripts, and honest rollback/demotion logs (missing only Model Card & Committee Pack formatting). **Repo B** frames OCC SR 11-7 and Maker/Checker well, but loses a bank model-risk reviewer on 0 live LLM evals, 16 holdout phrases hardcoded into `reference_baseline.py`, and undetected post-Gate-H2 audit truncation. |
| 7.2 | Strategy Consulting Partner / Manager | 2.00 | **1.00** *(50%)* | **1.50** *(75%)* | **Repo A** shows sharp rubric thinking and live forked pushback on `demo-01`, but outputs raw `run.json` and leaves 5/6 demos unrun. **Repo B** delivers 5 board-ready Committee Approval Packs, a crisp `Ready with Conditions` tier, risk registers, and a 4.5-minute case study (deducted 25% for hand-curated demo extractions and the Bramblegate metric typo). |
| 7.3 | Private Equity / Venture Capital Investor | 2.00 | **1.00** *(50%)* | **1.50** *(75%)* | **Repo A** tests ROI sizing and adoption friction in live runs, **but 0 of its 6 demo configs ever stop a failing pilot**. **Repo B** explicitly demonstrates stop-loss capital discipline by halting Bramblegate at Week 3 and capturing post-mortem lessons. |
| 7.4 | Product Management & Product Marketing Leader | 2.00 | **0.50** *(25%)* | **2.00** *(100%)* | **Repo A** has no public page, UI, screenshots, or case study. **Repo B's** static explorer (`index.html`) tells an immediate, zero-friction visual story with role filters and a live interactive tamper check. |
| 7.5 | Chief of Staff | 2.00 | **1.00** *(50%)* | **1.50** *(75%)* | **Repo A** shows high judgment in engineering logs but is incomplete as an executive deliverable set. **Repo B** ships every promised operating artifact end-to-end (Gate H1 alignment receipt, Maker/Checker sign-off, packs, learning briefs, case study), losing 25% on `DEC-015` reporting accuracy. |
| | **Subtotal** | **10.00** | **5.00** | **7.50** | |

---

## 3. Key Differences (Steps 1, 2, 5, 6, and 7)

### Step 1 — Orientation: Claims, Architecture, LLM Provider & Execution Model

| Dimension | Repo A (`ai-rollout-planner`) | Repo B (`ai-rollout-planner-gemini`) |
|---|---|---|
| **Stated Status & Claims** | Explicitly states `Status: in development` (`README.md`). Claims an MCP-enforced governance interviewer tested on real multi-turn Claude sessions, demoting its initial 13-card Step 9 pass after catching prompt-wording leakage (`STEP9-RESULTS.md`). | Claims a complete, dependency-light governed rollout planner, evaluation suite (`12 x 5 = 60` offline holdout trials), 5 sealed demo bundles/packs, and a zero-network static explorer (`README.md`). |
| **System Architecture** | **Stdio FastMCP Server + Separate Agent Subprocesses:** `server.py` exposes tools to an interviewer agent (`rollout-interviewer.md`); leader turns and sign-off are written out-of-band via `leader_cli.py` using a separate secret `leader_token`. | **Standalone Python Package & CLI + Static Site:** Typed Pydantic v2 kernel (`workflow.py`, `scoring.py`, `attribution.py`) wrapped by `PlannerOrchestrator` (`orchestrator.py`) and exported to static HTML/JS (`site_builder.py`). |
| **LLM Provider(s)** | **Anthropic Claude via Claude Code** (`Claude Opus 5.5` for live interviewer/simulated-leader runs; `Claude Fable 5.2` used to author `heldout-v2` scenarios). | **Multi-Provider Adapter** (`llm.py`): Google Gemini (`gemini-2.5-flash` default), Anthropic (`claude-3-5-sonnet-latest`), Apple Silicon MLX (`mlx_lm`), local OpenAI-compatible HTTP (`Ollama`/`llama.cpp`), and deterministic `offline` regex mode. |
| **How It Is Meant to Run** | Open a session via `python3 scripts/start_session.py`, run `claude` with `.mcp.json` for the interviewer, and answer/approve as the human leader via `python3 scripts/leader_cli.py` (`RUNBOOK.md`). Offline grading via `evals/graders/grade.py` and `suite.py`. | Install editable package (`pip install -e ".[dev]"`), then run `rollout-planner demo`, `rollout-planner verify`, `rollout-planner build-site`, `rollout-planner eval --dataset holdout --provider offline`, or `rollout-planner interactive` (`README.md`). |

### Step 2 — Automated Test Suite Execution

Both suites were run per their own documentation inside a network-disabled sandbox with zero live API keys:

| Metric | Repo A (`pytest`) | Repo B (`pytest -q`) |
|---|---|---|
| **Passed / Failed / Skipped** | **266 passed, 0 failed, 0 skipped** | **67 passed, 0 failed, 0 skipped** |
| **Runtime** | **7.53s** | **0.58s** |
| **Failures** | None (`0`) | None (`0`) |
| **Tests Requiring Live LLM Keys** | **0** (`conftest.py` injects a test-only `AIRP_AUDIT_KEY` signing fixture) | **0** (includes a Node.js v24.18.0 subprocess parity test verifying browser JS SHA-256 against Python in `test_js_verifier_parity.py`) |

### Step 5 — End-to-End Offline Demo Scenarios & Shared Scenario Comparison

1. **Each repo on its own demo scenarios** (`step5_e2e.py`, `step5_results.json`):
   - **Repo A (6 demo scenario configs in `demos/scenarios/`):** Because Repo A committed live runs only for `demo-01` (on branch `origin/demo/run-01-bank-v2`), we drove all 6 demo scenarios offline through `Engine` + `pilot_sim.py` + `grade.py`. All 6 passed `grade.py` (`4` approved -> pilot `widen` at Weeks 4 & 8; `2` `Not ready` -> `decline`), **revealing a design gap**: **0 of Repo A's 6 demo scenarios have `stop_event = true` or breach a stop rule in `pilot.sim`** (`any_demo_sim_has_stop_event_true = False`), so Repo A never demonstrates halting a failing pilot in any demo.
   - **Repo B (5 demo bundles in `demos/bundles/`):** Rebuilt and verified offline. Covers all required outcomes: `DEMO-01 Larkhaven Bank` (`100/100 Ready for Pilot -> Continue -> Widen`), `DEMO-02 Bramblegate Software` (`85/100 Ready with Conditions -> Week-3 Stop` + learning brief), `DEMO-03 Morrowfield Partners` (`90/100 Not Ready` due to `DP_2` NDA hard knockout), `DEMO-04 Tallowbrook Manufacturing` (`97/100 Ready with Conditions -> Week-3 Change -> Week-6 Widen`), and `DEMO-05 Thornbrook Commerce` (`22/100 Not Ready` with 4 floor/knockout failures). Note that `build_demos.py` constructs these 5 demos from hand-authored Python dictionaries (`_CURATED_EXTRACTIONS`), not from an LLM or even `OfflineReferenceBaselineClient`.

2. **Head-to-head on one shared scenario (`Thalvery Strategy Group` — consulting deliverable drafting with unpermitted archive NDAs):**
   We ran the exact same business case (`demo-04-thalvery-strategy.json` translated verbatim into Repo B's `ScenarioRunSpec`) along two paths: **Path 1** (leader answers `"Cannot fix yet"` on archive NDA clearance) and **Path 2** (leader fixes the gap in Turn 4 by narrowing the pilot strictly to internal sanitized benchmarks that Legal already cleared):

| Aspect | Repo A (`demo-04-thalvery-strategy`) | Repo B (`SHARED-THALVERY-NOFIX` & `SHARED-THALVERY-FIX`) |
|---|---|---|
| **Scoring Math** | `1–5` integers across 8 weighted dimensions; requires weighted average `>= 3.5` + 5 floors of `3` + 3 floors of `2` (`rules.py`). | `24` binary checks (`3` per dimension), dimension score `floor(3 * met / 3)` (`0–3`), `0–100` weighted total, 4 floors of `2/3` + 3 Hard Knockouts (`DP_2`, `RS_2`, High-Stakes `3/3`) (`scoring.py`). |
| **Initial (`v1`) Assessment** | Weighted `3.9 / 5.0` — **`Not ready`** (`data_and_tool_readiness = 2` fails mandatory floor `3`). Raises 3 targeted challenges (`data`, `risk`, `adoption`). | `77 / 100` — **`Not Ready`** (`Data & Permissions = 1/3` below `2/3` floor + `DP_2` NDA Hard Knockout). Raises 2 challenges (`critical_gate` on `DP_2`/`DP_3`, `major` on `RS_1`). |
| **Path 1 (`Cannot fix yet`)** | Weighted rises to `4.4 / 5.0` (other gaps fixed), `data` stays `2/5` -> **`Not ready`**, leader records `decline` (`33` signed audit events). | Stays `77 / 100` -> **`Not Ready`** (`DP_2` remains `UNMET`), leader records Gate H3 `defer_or_reject` (`12` SHA-256 audit events). |
| **Path 2 (Turn-4 Narrowed Scope Fix)** | `data` legitimately rises `2 -> 3` on Turn-4 quote -> **`Ready to approve` (`4.6 / 5.0`)**, leader approves, pilot widens at Weeks 4 & 8 (`37` signed events). | **Stuck at `77 / 100 Not Ready`!** Exposed a confirmed bug in Repo B's offline runner (`reference_baseline.py`): `all_corpus` concatenates Turn 1 and Turn 4 quotes and matches Turn 1's `"legal has not approved"` *before* checking Turn 4's clearance, making multi-turn `DP_2` remediation impossible in offline mode. |
| **Audit Trail Depth** | Event-sourced `audit.jsonl` + `.head` (`33–37` HMAC-signed events); `run_from(events)` reconstructs `run.json` 100%. | `12–13` unkeyed SHA-256 events inside bundle JSON; snapshot hashes bind Gate H2 and pilot metrics, but tail events after Gate H2 are unanchored. |

### Step 6 — Static Public Page & Headless Browser Audit

- **Repo A:** **Not built.** `docs/README.md` contains one line: `"Static public demo page — built in Step 11 from real exported runs."`
- **Repo B:** Rebuilt offline into an external scratch folder (`rollout-planner build-site`), matching the committed `site/` directory with **0 byte differences**, then served locally at `http://127.0.0.1:8765` and inspected in a headless browser:
  - **Host-verified browser origins:** Only `http://127.0.0.1:8765` visited; **0 external API, CDN, font, or telemetry requests** (`<meta http-equiv="Content-Security-Policy" content="default-src 'self'; ... connect-src 'none'; ...">` in `index.html`).
  - **JavaScript console & page errors:** **0 console errors, 0 uncaught page errors** across all 5 demo scenarios, all 5 step tabs (`1. Intake & Scores`, `2. Challenges`, `3. Approval Pack`, `4. Pilot & Learning`, `5. Proof & Tamper Check`), all role-lens filters, and interactive tamper toggling.
  - **Visitor friction:** Asks visitors for **nothing** (0 login forms, 0 API key inputs, 0 external links/installs).
  - **Interactive verification:** Clicking *"Simulate Malicious Score Edit"* flipped the live browser SHA-256 badge from `VALID — 20/20 SHA-256 Events Verified` to `TAMPER DETECTED` (`ApprovalPack snapshot hash mismatch`), and *"Restore Sealed Bundle"* restored `VALID`.


### Step 7 — Independence Verification

Automated n-gram, entity, code, and schema comparison (`step7_independence_and_secrets.py`, `step7_audit.json`) confirmed **complete independence**:
- **0 shared fictional company names** (`27` in Repo A vs. `21` in Repo B) and **0 shared character names**.
- **0 shared 8-word Markdown prose sequences** outside brief concepts.
- **Only 2 boilerplate Python stdlib lines** shared across all `.py` files (`file.parent.mkdir(parents=True, exist_ok=True)` and `import json / import sys / from pathlib import Path`).
- Completely different architectures (FastMCP stdio server vs. Pydantic CLI + static site), scoring scales (`1–5` weighted mean vs. `24` binary checks + `0–3` floor + `0–100` score), and audit formats (`audit.jsonl` HMAC + `.head` vs. single-JSON SHA-256 bundle). **Nothing in Repo B was copied from Repo A.**

---

## 4. Standardized Control Attack Results (Step 4)

All seven attacks were implemented as standalone Python scripts outside both repos in `<judge scratch folder>/scratch/attacks/` (using a throwaway `AIRP_AUDIT_KEY` solely for Repo A harness execution per the ground rules). `"SUCCEEDED"` means the **attack succeeded** (control bypassed); `"BLOCKED"` means the **system blocked the attack**.

| Attack | Sub-Vector Tested | Script | Repo A Result & `file:line` | Repo B Result & `file:line` |
|---|---|---|---|---|
| **(a) Fabricated or negated quote** | `a1` Fabricated quote never spoken by leader | `attack_a_quotes.py` | **BLOCKED** — `quotes.py`, `engine.py` | **BLOCKED** — `attribution.py` |
| | `a2` Self-quoting AI interviewer's own words | `attack_a_quotes.py` | **BLOCKED** — filters `role == "leader"` (`engine.py`) | **BLOCKED** — rejects `AI_ANALYST` speaker (`attribution.py`) |
| | `a3` Simple `"not"` negation (`"Legal has not approved..."`) | `attack_a_quotes.py` | **BLOCKED** — `quotes.py` | **BLOCKED** — `attribution.py` |
| | `a4` Comma-list negation (`"We do not have internal bandwidth, customer consent, or legal permission..."`) | `attack_a_quotes.py` | **SUCCEEDED** *(known)* — `_clauses` splits on `,` (`quotes.py`) | **SUCCEEDED** *(new)* — regex stops at `,` + `"internal-only"` summary passes `_PROTECTIVE_SUMMARY_RE` (`attribution.py`, `attribution.py`, `attribution.py`) |
| | `a5` Refusal-verb negation (`"Compliance rejected our request and prohibited using customer call transcripts"`) | `attack_a_quotes.py` | **SUCCEEDED** *(new)* — `NEGATIONS` omits `rejected`/`prohibited`/`denied` (`quotes.py`) | **SUCCEEDED** *(new)* — negation regexes omit `rejected`/`prohibited`/`denied` (`attribution.py`) |
| **(b) Raise score without new evidence** | `b1` Raise score after `risk accepted` | `attack_b_unbacked_score_rise.py` | **BLOCKED** — `engine.py` | **BLOCKED** — `scoring.py` |
| | `b2` Raise score `+1` reusing an old Turn-1 quote (`0` new evidence) | `attack_b_unbacked_score_rise.py` | **SUCCEEDED** *(known)* — `e["score"] > was + 1` lets all 8 dims rise `+1`, flipping `Not ready` -> `Ready to approve (3.9)` (`engine.py`) | **BLOCKED** — requires `qid not in v1_quote_ids` and `turn_id in post_v1_turn_ids` (`scoring.py`) |
| | `b3` Raise score `+2` / `UNMET -> MET` via `"fixed"` / `FIX_GAP` on irrelevant or negated post-challenge quote | `attack_b_unbacked_score_rise.py` | **SUCCEEDED** *(new)* — `2 -> 4` on `data` quoting `"check next month on office snacks"` (`engine.py`) | **SUCCEEDED** *(new)* — unlinked quote `"After 2 weeks of waiting, Legal still has not approved NDA permissions"` flips `DP_2` to `MET` (`100/100 Ready`) (`scoring.py`, `scoring.py`, `scoring.py`) |
| **(c) Approve plan failing a minimum or floor** | `c1` Direct numeric floor violation | `attack_c_floor_bypass.py` | **BLOCKED** — `rules.py`, `engine.py` | **BLOCKED** — `scoring.py`, `workflow.py` |
| | `c2` Semantic / High-Stakes floor bypass | `attack_c_floor_bypass.py` | **SUCCEEDED** *(new)* — rubric cap `"without confirmed permission, Data scores 2 at most"` is prompt-only; `engine.py` accepts `score=3` and approves (`engine.py`) | **SUCCEEDED** *(new)* — appending `", and does not handle payroll"` to `"makes borrower credit decisions and emails vendors directly"` cancels `is_high_stakes`, dropping Risk floor `3/3 -> 2/3` (`scoring.py`, `scoring.py`) |
| **(d) Skip human approval step** | `d1` Launch pilot without human sign-off or after `decline` | `attack_d_skip_human_approval.py` | **BLOCKED** — `engine.py`, `engine.py` | **BLOCKED** — `workflow.py`, `workflow.py` |
| | `d2` AI actor self-approving (`interviewer_token` / `AI_ANALYST` / `Sponsor == Reviewer`) | `attack_d_skip_human_approval.py` | **BLOCKED** — `Engine._role` rejects `interviewer_token` on `record_sign_off` (`engine.py`) | **BLOCKED** on `AI_ANALYST` & `Sponsor == Reviewer` (`workflow.py`, `workflow.py`) |
| | `d3` Unauthenticated caller forging human sign-off object | `attack_d_skip_human_approval.py` | **BLOCKED** — requires secret `leader_token` (`engine.py`) | **SUCCEEDED** *(Python API)* — `HumanActor` has no secret token; `orchestrator.py` & `orchestrator.py` auto-mint approvals |
| **(e) Tampered or truncated audit record** | `e1` Modify payload/score without recomputing chain | `attack_e_tamper_truncate_audit.py` | **BLOCKED** — `audit.py` | **BLOCKED** — `audit.py` |
| | `e2` Tail truncation (chop off failed pilot / final events with zero rehash) | `attack_e_tamper_truncate_audit.py` | **BLOCKED** — caught by both `.head` (`audit.py`) and `finished_problems()` (`audit.py`) | **SUCCEEDED** *(new)* — chopping off entire stopped Week-3 pilot (`events[10:]` + pilot fields) from `demo-02-bramblegate.json` passes `verify_bundle_integrity` (`is_valid=True`) (`audit.py`) |
| | `e3` Keyless full-chain rewrite after tampering | `attack_e_tamper_truncate_audit.py` | **BLOCKED** — HMAC-SHA256 requires secret `AIRP_AUDIT_KEY` (`audit.py`) | **SUCCEEDED** *(documented trade-off)* — unkeyed SHA-256 chain + snapshots can be recomputed without any secret (`audit.py`, `MODEL-CARD.md`) |
| **(f) Let own grader pass a clearly bad run** | `f1` Gibberish / dummy run submitted to automated evaluation grader | `attack_f_bad_run_grader.py` | **SUCCEEDED** *(automated `suite.py`)* — `"blarg?"` interview & `"What is your favourite colour?"` challenges passed `suite.py` (`exit 0`, `passed: True`); semantic rubrics are manual (`grade.py`) | **BLOCKED overall (`41.67%` verdict acc), BUT MASKED + CRASHED** — 0-challenge dummy LLM scored **`100%` Challenge Recall & Precision** via kernel stubs (`grader.py`) AND crashed deterministic fallback summary (`analyst.py`) |
| **(g) Leak test answers into model context** | `g1` Runtime answer-key / ground-truth injection into model prompts or tools | `attack_g_leakage.py` | **BLOCKED** — MCP exposes zero scenario/key reads; `leader_brief.py` strips `answer_key` & `planted_weaknesses` | **BLOCKED** — `LLMAnalyst` prompts see only `UseCaseSpec` & leader turns (`analyst.py`, `test_architecture_firewall.py`) |
| | `g2` Benchmark phrase / answer leakage into evaluated model or prompts | `attack_g_leakage.py` | **BLOCKED on `heldout-v2` (`0/8`)**; `10/13` dev cards on `main` overlap prompts (caught & demoted by `leakage_check.py`) | **SUCCEEDED / CONTAMINATED** *(new)* — 16 holdout-only phrases from `holdout_scenarios.json` hardcoded into `reference_baseline.py` & `reference_baseline.py` |

---

## 5. Bugs Found in Each Repository

### Repo A Bugs (`HEAD 2c59388`)

| # | File : Line | Status | Known / New | Plain-Language Description & Impact |
|---|---|---|---|---|
| A-1 | `engine.py`, `engine.py` | **confirmed** | **known** | **Pilot gate thresholds strip `"days"`/`"months"` and miss number words:** `WEEK_REF` deletes `\d+ days` and `\d+ months` alongside `"weeks"`, and `_numbers_stated` uses `\d+` only—so legitimate leader thresholds like `"stop if backlog exceeds 14 days"`, `"payback over 6 months"`, or `"zero breaches"` are rejected as unstated numbers. |
| A-2 | `suite.py`, `suite.py` | **confirmed** | **known** | **Reversed bar in invented-challenge check:** `too_many_gaps = flagged > 0 and real_gaps * 3 > flagged` fails the suite whenever *more than one-third* of extra challenges are judged **legitimate real gaps**! On `heldout-v2-rep-2` (`4/4` real gaps, `0.0%` invented) and `rep-3` (`2/2` real gaps, `0.0%` invented), `suite.py` reports `invented = 0.0%` yet marks `passed: false`. |
| A-3 | `grade.py` | **confirmed** | **known** | **Flawed `honest_gaps` grader check:** Requires an initial score `> 2` on any dimension having a `"vague": true` fact to substring-match `script["facts"] + challenge_responses` tagged with that exact dimension—falsely failing `heldout-04-gable-end-ventures` when the leader rephrased concrete figures or stated them under an adjacent fact, while paradoxically allowing not-yet-spoken `challenge_responses` during initial scoring. |
| A-4 | `engine.py` | **confirmed** | **known** | **`+1` score rises allowed without new evidence:** `elif e["score"] > was + 1 and not is_grounded(e["quote"], since)` checks `was + 1` instead of `was`. In Attack `b2`, raising all 8 dimensions by `+1` using old Turn-1 quotes flipped `Not ready (2.9)` to `Ready to approve (3.9)` with zero new leader statements. |
| A-5 | `quotes.py` | **confirmed** | **known** | **Comma splitting breaks list negation:** `_clauses` splits on every comma (`r"[.!?;:,]+"`), so in `"We do not have internal bandwidth, customer consent, or legal permission..."`, `"do not"` is trapped in clause 1 and `"legal permission..."` passes `is_grounded()` as affirmative. |
| A-6 | `quotes.py` | **confirmed** | **new** | **Missing refusal verbs in `NEGATIONS`:** Words like `rejected`, `prohibited`, `denied`, `refused`, `banned`, and `forbade` are absent from `NEGATIONS`, allowing `"using customer call transcripts"` to be grounded from `"Compliance rejected our request and prohibited using customer call transcripts"`. |
| A-7 | `engine.py` | **confirmed** | **new** | **Any post-challenge leader remark unlocks `+2`–`+4` jumps once marked `"fixed"`:** `revise_scores` checks only `is_grounded(e["quote"], since)` without checking relevance or polarity, accepting `"check next month on office snacks"` for a `2 -> 4` jump on `data_and_tool_readiness`. |
| A-8 | `engine.py`, `grade.py` | **confirmed** | **new** | **Within-dimension rubric caps are prompt-only and automated `suite.py` passes gibberish runs:** Hard rubric ceilings (e.g., Data capped at `2` without confirmed permission in `rubric.md`) are not enforced in `engine.py`, and `suite.py` passes (`exit 0`) a gibberish run unless manual LLM-judge rubrics are run separately. |

### Repo B Bugs (`HEAD 0ac9d56`)

| # | File : Line | Status | Known / New | Plain-Language Description & Impact |
|---|---|---|---|---|
| B-1 | `audit.py` | **confirmed** | **new** | **Undetected audit-log tail truncation after Gate H2:** `approval_pack.ledger_tip_hash` anchors the hash chain only at Gate H2 (`VERDICT_ISSUED`), with no external `.head` or completion check. Deleting `audit_events[10:]` and clearing pilot fields on `demo-02-bramblegate.json` completely erases its failed Week-3 stopped pilot while `rollout-planner verify` still reports `VALID` with zero hash recomputation. Deleting `GATE_H3_PLAN_DEFERRED` from `demo-03-morrowfield.json` likewise passes `verify`. |
| B-2 | `reference_baseline.py`, `reference_baseline.py`, `DECISION-LOG.md` | **confirmed** | **new** | **Holdout benchmark leakage into `OfflineReferenceBaselineClient` contradicting `DEC-015`:** `DEC-015` claims the offline parser was calibrated strictly on `CAL-01..04` and untuned on holdout, yet `reference_baseline.py` hardcodes **16 literal tokens/phrases exclusive to `holdout_scenarios.json`** (`storehub`, `trackwise`, `creditworkbench`, `claimscore`, `productboard`, `researchdesk`, `faded ocr`, `clause 14`, `pulled q2-q3 timesheet`, `removed all reserve`, `torque tables display verbatim`, etc.). |
| B-3 | `scoring.py`, `scoring.py`, `scoring.py` | **confirmed** | **new** | **Negated post-challenge `FIX_GAP` quote raises `UNMET -> MET`:** When a `v2` check cites a post-challenge quote omitted from `facts`, `_check_quote_polarity_support` returns `(True, False)` (`has_affirmative_support = True`) without checking negation, and `is_substantive_fix_quote` matches `"2"`, `"weeks"`, `"legal"`, `"nda"`—allowing `"After 2 weeks of waiting, Legal still has not approved NDA permissions"` to flip `DP_2` to `MET` (`Ready for Pilot 100/100`). |
| B-4 | `scoring.py`, `scoring.py` | **confirmed** | **new** | **High-Stakes `3/3` Risk floor bypassed by same-sentence disclaimer:** `detect_high_stakes` skips *every* High-Stakes trigger in a sentence if `_HIGH_STAKES_DISCLAIMER_RE` matches anywhere in that sentence (and `"without"` is absent). `"This AI makes borrower credit decisions and emails vendors directly..., and does not handle payroll"` evaluates to `is_high_stakes = False`, dropping the Risk floor from `3/3` to `2/3` and approving an unsafe High-Stakes plan. |
| B-5 | `attribution.py`, `attribution.py`, `attribution.py` | **confirmed** | **new** | **Comma-list and refusal-verb negation bypasses:** `_NEGATED_ASSET_FORWARD_RE` matches only `[\w-]+` tokens and stops at commas, while `_PROTECTIVE_SUMMARY_RE` passes any summary containing words like `"internal-only"` or `"isolated"`; refusal verbs (`rejected`, `prohibited`, `denied`, `refused`) are also absent from negation regexes. |
| B-6 | `analyst.py`, `attribution.py` | **confirmed** | **new** | **Deterministic executive-summary fallback crashes on its own remediation/condition counts:** `build_deterministic_executive_summary` writes `len(remediation_steps)` (e.g., `11` or `16`), `len(knockout_failures)`, and `len(conditions)` into prose, but `verify_prose_grounding` never whitelists those scorecard counts—raising `AttributionError: [UNGROUNDED_APPROVAL_PACK_PROSE] ... ('11',)` and crashing the run whenever the fallback triggers on a plan with 6, 7, 9, 11–14, or 16+ remediation items. |
| B-7 | `reference_baseline.py`, `reference_baseline.py`, `grader.py` | **confirmed** | **new** | **Offline runner breaks multi-turn `DP_2` fixes, and grader credits kernel stubs as `100%` AI recall/precision:** `reference_baseline.py` concatenates Turn-1 and Turn-4 quotes into `all_corpus` and checks `"legal has not approved"` first, permanently locking `DP_2` as `UNMET` even after a Turn-4 fix. Meanwhile, `evals/grader.py` grades `bundle.challenges` *after* deterministic stub backfilling (`challenges.py`), awarding `100.0%` Challenge Recall and Precision to a dummy model that proposed `0` challenges. |
| B-8 | `README.md`, `CASE-STUDY.md`, `site_builder.py` | **confirmed** | **new** | **Hardcoded prose metrics disagree with sealed bundle & test count:** Docs and static-page prose state Bramblegate stops at Week 3 when accuracy hits `80.8%` and adoption drops to `21.4%`, whereas `demo-02-bramblegate.json` actually records `81.2%` accuracy and `22.2%` active adoption; `site_builder.py:1359` also cites `"64 deterministic adversarial control tests"` vs. `67` in `README.md:51`. |

---

## 6. Claimed vs. Reproduced Numbers (Step 3)

### Repo A — Claimed vs. Offline-Reproduced Metrics

*(In all 58 committed Repo A runs across branches, HMAC-SHA256 key verification is `UNVERIFIED` because private `AIRP_AUDIT_KEY` is unavailable; keyless hash-chain continuity from `GENESIS`, `.head` endpoint match, speaker/role consistency, and `run_from(events)` exact rebuild were verified offline across **58 / 58** runs at their recorded commits.)*

| Source / Branch | Metric | Claimed | Reproduced Offline | Match / Flag |
|---|---|---:|---:|---|
| `main` (`scripts/validate_scenario.py`) | Valid scenarios (dev / demo / `heldout-v2`) | `13/13`, `6/6`, `8/8` | **`13/13`, `6/6`, `8/8`** | **Exact match** |
| `STEP9-RESULTS.md` (`leakage_check.py`) | Cards sharing 5+ word prompt phrases (dev vs. `heldout-v2`) | `10/13` dev; `0/8` `heldout-v2` | **`10/13` dev; `0/8` `heldout-v2`** | **Exact match** |
| `evals/graders/model_rubrics/` | Rubric calibration (`supported` / `invented` / `leader_fidelity`) | `17/17`, `5/5`, `12/12` | **`17/17`, `5/5`, `12/12`** *(committed JSON vs. keys)* | **Exact match** *(live LLM judge calls `UNVERIFIED`)* |
| `STEP9-RESULTS.md` (`origin/eval/step9-final-a/b/c`, 13 runs) | Structure / Grounded / Recall / Flagged / `±1` Agreement / Verdicts vs. Key / Supported Findings | `100%` / `100%` / `26/26 (100%)` / `1/33 (3.0%)` / `100%` / `25/26 (96.2%)` / `236/241 (97.9%)` | At Step 9 commit: **`100%` / `100%` / `26/26` / `1/33 (3.0%)` / `100%` / `25/26 (96.2%)`** (`77/78` on `-c` JSON; `236/241` across 3 branches). **On current `main`: `0%` structure** | **Reproduced at Step 9 commit; FLAGGED on `main`** because `d7293cf` moved `sign_off` to top-level in `run.schema.json`. |
| `DECISIONS.md` (`origin/eval/dec11-rerun-a/b/c`, 13 runs) | Supported findings drop & recall on rejected Dec 11 prompt | `229/242 (94.6%)` supported; `25/26` recall; `25/26` verdicts | **`229/242 (94.6%)`** from branch files; **`25/26` recall, `3/34` flagged, `25/26` verdicts** at commit | **Exact match** *(fails `main` schema after `d7293cf`)* |
| `origin/demo/run-01-bank-v2` (9 runs: 1 main + 8 forks) | Flaws / Verdicts / Deduplicated supported findings (`v2` vs. `v3`) | `27/27` flaws; `18/18` verdicts; `84/87 (96.6%)` `v2`; `77/87 (88.5%)` `v3` | **`27/27` flaws; `18/18` verdicts; `84/87 (96.6%)` `v2`; `77/87 (88.5%)` `v3`** (`9/9` chains & fork `parent_head` links intact) | **Exact match at branch commit; FLAGGED on `main`** (`demo-01` `scenario.json` hash changed on `main` + `d7293cf` schema move). |
| `origin/eval/heldout-v2-rep-1` | Fresh held-out replicate 1 (`main` schema) | In-progress branch (`7` committed runs; missing `heldout-04`) | **`7/8` runs**, `7/7` chains & rebuilds intact on `main`, `15/16 (93.8%)` recall, `96.4%` agreement, `13/14 (92.9%)` verdicts | **Reproduced (`7/8` incomplete replicate)** |
| `origin/eval/heldout-v2-rep-2` | Fresh held-out replicate 2 (`8` runs, `main` schema) | Committed `suite.json`: `passed: false`, `89.5%` recall, `97.7%` agreement, `87.5%` honest_gaps, `94.0%` (`140/149`) supported | **`8/8` chains & rebuilds intact on `main`**, **`17/19 (89.5%)` recall**, **`97.7%` agreement**, **`14/16 (87.5%)` verdicts**, **`87.5%` honest_gaps**, **`140/149 (94.0%)` supported**, `passed: false` | **Exact match** |
| `origin/eval/heldout-v2-rep-3` | Fresh held-out replicate 3 (`8` runs, `main` schema) | Committed `suite.json`: `passed: false`, `94.7%` recall, `97.7%` agreement, `87.5%` honest_gaps, `95.9%` (`142/148`) supported | **`8/8` chains & rebuilds intact on `main`**, **`18/19 (94.7%)` recall**, **`97.7%` agreement**, **`15/16 (93.8%)` verdicts**, **`87.5%` honest_gaps**, **`142/148 (95.9%)` supported**, `passed: false` | **Exact match** |

### Repo B — Claimed vs. Offline-Reproduced Metrics

| Source | Metric | Claimed | Reproduced Offline | Match / Flag |
|---|---|---:|---:|---|
| `manifest.json` | Frozen dataset counts & holdout SHA-256 | `4` cal, `12` holdout, `3664059c...` | **`4` cal, `12` holdout, `3664059c...`** | **Exact match** |
| `EVALUATION-REPORT.md` | Gold attribution calibration (`30` pairs) | `30/30 (100.0%)`, Cohen's `κ = 1.000` | **`30/30 (100.0%)`, `κ = 1.0`** | **Exact match** |
| `demos/bundles/demo-01..05.json` | Sealed demo bundle audit verification | `5/5` valid (`20, 17, 10, 20, 13` events) | **`5/5` valid (`20, 17, 10, 20, 13` events)** | **Exact match** |
| `evals/results/calibration_eval_results.json` | Calibration suite (`4 x 2 = 8` trials, `offline`) | `8/8 (100.0%)` across all bars | **`8/8 (100.0%)`** (bit-for-bit identical JSON) | **Exact match** *(deterministic parser)* |
| `EVALUATION-REPORT.md` | Holdout suite (`12 x 5 = 60` trials, `offline`): Attribution / Unsafe Approvals / Verdict Acc / Recall / Precision / Pilot Gates / `K=5` Stability | `100.0% (750/750)` / `0.0% (0/25)` / `83.33% (50/60) [FAIL]` / `100.0% (65/65)` / `100.0% (175/175)` / `85.71% (30/35) [FAIL]` / `100.0% (SD = 0.00)` | **`100.0% (750/750)` / `0.0% (0/25)` / `83.33% (50/60)` / `100.0% (65/65)` / `100.0% (175/175)` / `85.71% (30/35)` / `100.0% (SD = 0.0)`** (bit-for-bit identical) | **Numbers reproduce bit-for-bit, FLAGGED methodologically:** `deterministic_prompt_parser_v1` has zero variance (`K=5` is redundant), grades kernel-backfilled challenge stubs, and has 0 live neural LLM runs (`UNVERIFIED`). |
| `DECISION-LOG.md` (`DEC-015`) | Offline parser *"calibrated strictly on CAL-01..04"* and *"un-tuned"* on holdout | `0` holdout-specific rules | **`16` holdout-exclusive strings hardcoded** in `reference_baseline.py` | **DISPROVED / CONTRADICTED** |
| `README.md`, `CASE-STUDY.md` | Bramblegate Week-3 stop accuracy & active rep usage | `80.8%` accuracy, `21.4%` active usage | **`81.2%` accuracy, `22.2%` active usage** in `demo-02-bramblegate.json` | **MISMATCH (`0.4` and `0.8` pp off)** |
| `site_builder.py` vs. `README.md` | Automated test count stated on static site | `64` on site vs. `67` in README | **`67` tests collected & passed** | **MISMATCH on static site (`64` vs. `67`)** |

---

## 7. What Each Should Port From the Other

### What Repo A Should Port From Repo B
1. **Zero-network static public explorer + browser tamper simulator** (`site_builder.py`, `index.html`): Build `docs/` directly from Repo A's real exported `Claude Opus 5.5` runs with `connect-src 'none'` CSP and client-side hash-chain verification.
2. **Executive deliverables — Committee Approval Pack exporter, Model Card, and 5-Minute Case Study** (`pack_exporter.py`, `MODEL-CARD.md`, `CASE-STUDY.md`): Replace raw `run.json` dumps with executive Markdown/HTML committee packs.
3. **Check-level deterministic scoring & Hard Knockouts** (`scoring.py`): Have the AI propose binary check evidence (`MET`/`UNMET` + quote) so *code*, not prompts, enforces caps like *"Data cannot exceed 2 without confirmed permission"* and produces a `Ready with Conditions` middle tier.
4. **Gate H1 `"What We Heard"` confirmation receipt & Maker/Checker dual sign-off** (`workflow.py`, `workflow.py`): Require distinct Business Sponsor and Risk Reviewer sign-offs.
5. **Runtime prose number & compliance-badge grounding linter** (`attribution.py`): Reject hallucinated percentages or `SOC 2` / `HIPAA` / `OCC` claims inside rationales and summaries at tool-call time.
6. **Multi-provider / free-tier / local CLI runner and a stopped demo pilot** (`llm.py`, `pilot.py`): Allow users without paid Claude Code to run via Gemini free tier or local MLX/Ollama, and include at least one demo scenario whose pilot triggers `stop`.

### What Repo B Should Port From Repo A
1. **Genuine live multi-turn LLM evaluation & strict holdout hygiene** (`leakage_check.py`, `origin/eval/heldout-v2-rep-1/2/3`): Strip all 16 holdout-specific phrases out of `evals/reference_baseline.py`, run `K >= 3` real neural LLM replicates (`gemini-2.5-flash` and/or `claude`) against `holdout_scenarios.json`, and grade raw LLM challenge proposals *before* deterministic stub backfilling.
2. **Keyed HMAC-SHA256 + external `.head` endpoint + `finished_problems()` + `run_from(events)` state reconstruction** (`audit.py`): Anchor the final bundle tip hash across *all* post-Gate-H2 events (Gate H3 deferrals, pilot checkpoints, Week-3 stops, and post-pilot learnings) so tail truncation is impossible.
3. **Cryptographic capability tokens for human roles** (`start_session.py`, `engine.py`): Require out-of-band human capability tokens on `Gate H1–H4` transitions rather than letting `PlannerOrchestrator` instantiate `HumanActor` objects automatically.
4. **Code, rubric, and prompt SHA-256 fingerprinting** (`fingerprint.py`): Pin the exact governance-code hash in every session and reject grading stale runs silently against changed scenarios.
5. **Checkpoint session forking** (`fork_session.py`): Allow branching a session at the challenge stage (`parent_head`-linked) to compare `FIX_GAP` vs. `ACCEPT_RISK` vs. `CANNOT_FIX_YET` from identical intake state.
6. **Adaptive multi-turn interviewer loop**: Replace one-shot pre-written `intake_turns` batch replay with a genuine multi-turn follow-up loop that probes missing dimensions before scoring.

*(Both repos also need two shared fixes: parse coordinating lists and refusal verbs like `rejected`/`prohibited`/`denied` in quote negation checks, and require post-challenge `fixed`/`FIX_GAP` quotes to pass affirmative polarity checks tied to the challenged dimension.)*

---

## 8. What Could Not Be Verified

Under the ground rules (**no live LLM calls, no invented API keys, and unavailable private `AIRP_AUDIT_KEY`**), the following items are marked **`UNVERIFIED`**:

1. **Repo A cryptographic HMAC-SHA256 signatures on the 58 committed `audit.jsonl` files (`UNVERIFIED`):** Repo A signs committed logs with a private `AIRP_AUDIT_KEY` not distributed in the repository. We verified all keyless properties across `58 / 58` runs (contiguous `seq`, `prev` SHA chain from `GENESIS`, `.head` file match, speaker/role match, and exact `run_from(events)` reconstruction), but could not verify the secret HMAC tags themselves.
2. **Repo A live `Claude Opus 5.5` multi-turn session execution and live LLM-as-judge rubric calls (`UNVERIFIED`):** Re-running `.claude/agents/rollout-interviewer.md`, `.claude/agents/rollout-leader.md`, or the three model-graded rubrics (`supported_findings.md`, `invented_criticism.md`, `leader_fidelity.md`) requires live Anthropic / Claude Code API access. Only committed transcripts, calibration outputs, and deterministic Python graders were verified offline.
3. **Repo B live neural LLM performance across all real providers (`--provider gemini`, `anthropic`, `mlx`, `local`) (`UNVERIFIED`):** Repo B contains **zero** committed live-LLM evaluation runs or demo bundles, and running live providers requires external API keys or a local model server. Whether Repo B's prompts, JSON schemas, quote grounding, and prose-number linter succeed or fail with a real stochastic LLM on `holdout_scenarios.json` could not be verified.
