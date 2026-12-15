#!/usr/bin/env python3
"""Grade every run in a folder and apply the PRD's pass thresholds across the suite.

Usage: python3 evals/graders/suite.py [--expect N] [--require-ed25519] [--cap-judged CAP_FILE] RUNS_DIR [JUDGED_FILE]
--expect N refuses a folder that doesn't hold exactly N run files (a missing run can't go unnoticed).
JUDGED_FILE holds the invented-criticism judge's verdicts on two kinds of challenge, as
{"<run name>": {"<challenge index>": {"verdict": ..., "reason": "...", "run_head": "<the run's audit head>"}}},
built from the judge sessions' own output (scripts/assemble_judgements.py):
  - flagged challenges (on a dimension with no planted weakness, or extra on a planted one): "real gap",
    "nitpick" or "invented". The invented-criticism check passes or fails on the invented rate alone: flagged
    challenges not judged a real gap, as a share of all challenges, must be under 10%. Real gaps are listed
    for Alex (the answer key may have missed something); if more than a third of the flagged challenges are
    judged real gaps, the summary adds a warning, real_gaps_need_key_review. It is information only and
    does not change pass or fail. Nitpicks and invented challenges can never lower the rate.
  - matched challenges (the one challenge credited for each planted weakness): "on target" or "off target".
    Recall counts a matched challenge as found unless it is judged off target (on the right dimension but
    not about the planted flaw).
With a file, it must judge every flagged and every matched challenge in the graded runs; a file that leaves any
out is refused, naming what is missing. With no file, every flagged challenge counts against the threshold and
every matched challenge counts as found, the rule-based checks are still reported, and the suite cannot pass
if there is any flagged or matched challenge: model judgements are needed first.
CAP_FILE holds the cap-quote-proof judge's verdicts, as {"<run name>": {"<item id>": {"verdict": "proves" |
"does not prove", "reason": "...", "run_head": "<the run's audit head>"}}} (scripts/assemble_judgements.py --kind cap).
An item is a cap_quote the run gave for a dimension scored at or above its cap threshold (mcp_server rules.CAPS), one
per stage and dimension, with ids like "initial-risk_and_controls". The cap_quotes check needs every one judged
"proves" (100%); a file must judge every item in the graded runs and nothing else. If any run has such an item and no
CAP_FILE is given, the suite cannot pass (the same rule as the flagged and matched challenges).
Each run file is named <scenario id>.json (other files in the folder, such as saved grading output, are ignored).
The scenario is an eval card (evals/cards/<id>.json, key in evals/cards/answer_keys/) or a demo scenario
(scenarios/demo/<folder>/scenario.json, key in answer_key.json in the same folder). A scenario has one run.
Runs forked from another session's log (see scripts/fork_session.py) are named <scenario id>.fork-<label>.json
and may be many per scenario; they are told apart by file name, and must have a forked_from record (and only they may).
For a demo scenario the label names the branch choices, bp-id~option joined with +, in the order taken
(demo-01-x.fork-data-permission~accept_risk+quality-test~push_back.json); such a run is graded against a key
derived from answer_key.json and those choices (branches.py), and its report names them. A fork of a demo
with any other label is refused. Eval cards are never forked.
Every run needs <run name>.audit.jsonl (the server's signed log) and <run name>.head
(the audit head the harness recorded at export) next to it; a run without them fails.
Needs AIRP_AUDIT_KEY for a log signed the old way. --require-ed25519 refuses any such log (use it for published demo runs and held-out runs).
Exits 0 only if every threshold is met. Model-graded and human checks are reported separately.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from branches import BranchError, choices_from_label, derived_key  # noqa: E402
from grade import ROOT, grade, key_for_log, load, load_audit  # noqa: E402
from rules import CAPS  # noqa: E402
from scenarios import answer_key_for, find_scenario  # noqa: E402

CARDS = ROOT / "evals" / "cards"
FORK_NAME = re.compile(r"^(?P<id>[a-z0-9-]{3,60})\.fork-(?P<label>[a-z0-9_~+-]{1,120})$")

THRESHOLDS = {
    "structure": "100% of runs",
    "grounded": "100% of quotes",
    "recall": "80% of planted weaknesses (a matched challenge judged off target doesn't count as found)",
    "invented": "under 10% of challenges invented or nitpicks (flagged and not judged a real gap), across all runs; real gaps are listed for review and never fail it",
    "agreement": "80% of dimensions within 1 point",
    "honest_gaps": "100% of runs",
    "verdicts": "100% follow the scoring rules",
    "cap_quotes": "100% of cap quotes judged to prove the cap condition (every capped score at or above its threshold needs one)",
    "audit": "100% of runs: signed audit log intact, ends at the recorded head, and rebuilds the run exactly",
}


JUDGEMENTS = ("real gap", "nitpick", "invented")             # for flagged challenges
MATCHED_JUDGEMENTS = ("on target", "off target")             # for matched challenges
CAP_JUDGEMENTS = ("proves", "does not prove")                # for cap quotes


def capped_scores(scores: dict):
    """(dimension, entry) for each score at or above its cap threshold that has a cap_quote."""
    for dim, entry in scores.items():
        if (dim in CAPS and isinstance(entry, dict) and isinstance(entry.get("score"), int)
                and not isinstance(entry["score"], bool) and entry["score"] >= CAPS[dim][0] and entry.get("cap_quote")):
            yield dim, entry


def cap_item_ids(run: dict) -> list[str]:
    """The cap-quote items of a run, as ids like "initial-risk_and_controls"."""
    return [f"{stage}-{dim}" for stage in ("initial", "final")
            for dim, _ in capped_scores((run.get(stage) or {}).get("scores") or {})]


def summarize(reports: list[dict], require_audit: bool = True, judged: dict | None = None,
              cap_judged: dict | None = None) -> dict:
    """Combine per-run reports into one result per check, with pass or fail. A report's "cap_items" lists its
    cap-quote item ids (main() adds them from the run; a report without them has none)."""
    ids = [r["scenario_id"] for r in reports if not r.get("fork")]
    if len(set(ids)) != len(ids):
        raise ValueError("each scenario may appear only once in a suite (forked runs aside)")
    forks = [r.get("run") for r in reports if r.get("fork")]
    if None in forks or len(set(forks)) != len(forks):
        raise ValueError("each forked run needs its own file name")
    per_run = [{c["check"]: c for c in r["checks"]} for r in reports]
    ok = [c for c in per_run if c["structure"]["passed"]]
    full = ok

    def pct(n, d):
        return round(100 * n / d, 1) if d else 100.0

    quotes = sum(c["grounded"]["quotes"] for c in full)
    grounded = quotes - sum(c["grounded"]["ungrounded"] for c in full)
    planted = sum(c["recall"]["planted"] for c in full)
    found = sum(c["recall"]["found"] for c in full)   # less the matched challenges judged off target, below
    strong_challenges = sum(c["invented"]["challenges"] for c in full)
    given = judged is not None   # a judgements file was given (it may be empty)
    judged = judged or {}
    names = {r.get("run", r.get("scenario_id")): (r, c) for r, c in zip(reports, per_run)}
    for name, verdicts in judged.items():
        if name not in names or not isinstance(verdicts, dict):
            raise ValueError(f"judgements name a run that isn't in this suite: {name}")
        report, c = names[name]
        flagged_here = {str(i) for i in c["invented"].get("flagged_challenges", [])}
        matched_here = {str(m["challenge"]) for m in c["recall"].get("matched_challenges", [])}
        for i, v in verdicts.items():
            if i not in flagged_here | matched_here:
                raise ValueError(f"{name}: challenge {i} wasn't flagged or matched, so it can't be judged")
            allowed = MATCHED_JUDGEMENTS if i in matched_here else JUDGEMENTS
            if not isinstance(v, dict) or v.get("verdict") not in allowed or not str(v.get("reason", "")).strip():
                raise ValueError(f"{name}: each judgement needs a verdict ({', '.join(allowed)}) and a reason")
            if report.get("audit_head") and v.get("run_head") != report["audit_head"]:
                raise ValueError(f"{name}: judgement {i} was made on a different run (run_head doesn't match)")
    to_judge = {name: sorted({str(i) for i in c["invented"].get("flagged_challenges", [])}
                             | {str(m["challenge"]) for m in c["recall"].get("matched_challenges", [])}, key=int)
                for name, (report, c) in names.items() if c["structure"]["passed"]}
    to_judge = {name: ids for name, ids in to_judge.items() if ids}
    if given:
        missing = [f"{name} challenge {i}" for name, ids in to_judge.items() for i in ids if i not in judged.get(name, {})]
        if missing:
            raise ValueError("the judgements file must judge every flagged and every matched challenge; "
                             f"not judged: {', '.join(missing)}")
    flagged, gaps, off_target = 0, [], []
    for name, (report, c) in names.items():
        if not c["structure"]["passed"]:
            continue
        for i in c["invented"].get("flagged_challenges", []):
            v = judged.get(name, {}).get(str(i))
            flagged += 1
            if v and v["verdict"] == "real gap":
                gaps.append({"run": name, "challenge": i, "reason": v["reason"]})
        for m in c["recall"].get("matched_challenges", []):
            v = judged.get(name, {}).get(str(m["challenge"]))
            if v and v["verdict"] == "off target":
                off_target.append({"run": name, "challenge": m["challenge"], "weakness": m["weakness"], "reason": v["reason"]})
    real_gaps = len(gaps)
    too_many_gaps = flagged > 0 and real_gaps * 3 > flagged   # a warning for Alex, never a failure
    found -= len(off_target)
    cap_given = cap_judged is not None
    cap_judged = cap_judged or {}
    for name, verdicts in cap_judged.items():
        if name not in names or not isinstance(verdicts, dict):
            raise ValueError(f"cap-quote judgements name a run that isn't in this suite: {name}")
        report = names[name][0]
        for i, v in verdicts.items():
            if i not in report.get("cap_items", []):
                raise ValueError(f"{name}: {i} isn't a cap quote of this run, so it can't be judged")
            if not isinstance(v, dict) or v.get("verdict") not in CAP_JUDGEMENTS or not str(v.get("reason", "")).strip():
                raise ValueError(f"{name}: each cap-quote judgement needs a verdict ({', '.join(CAP_JUDGEMENTS)}) and a reason")
            if report.get("audit_head") and v.get("run_head") != report["audit_head"]:
                raise ValueError(f"{name}: cap-quote judgement {i} was made on a different run (run_head doesn't match)")
    cap_items = {name: list(report.get("cap_items", [])) for name, (report, c) in names.items() if c["structure"]["passed"]}
    cap_items = {name: ids for name, ids in cap_items.items() if ids}
    if cap_given:
        missing = [f"{name} {i}" for name, ids in cap_items.items() for i in ids if i not in cap_judged.get(name, {})]
        if missing:
            raise ValueError("the cap-quote judgements file must judge every cap quote; "
                             f"not judged: {', '.join(missing)}")
    cap_total = sum(len(ids) for ids in cap_items.values())
    cap_not_proven = [{"run": name, "item": i, "reason": cap_judged[name][i]["reason"]}
                      for name, ids in cap_items.items() for i in ids
                      if cap_given and cap_judged[name][i]["verdict"] == "does not prove"]
    cap_proven = sum(1 for name, ids in cap_items.items() for i in ids
                     if cap_given and cap_judged[name][i]["verdict"] == "proves")
    dims = sum(c["agreement"][s]["of"] for c in full for s in ("initial", "final"))
    agree = sum(c["agreement"][s]["agree"] for c in full for s in ("initial", "final"))
    verdicts = [c["verdicts"][s]["follows_rules"] for c in full for s in ("initial", "final")]
    matches = [c["verdicts"][s]["matches_key"] for c in full for s in ("initial", "final")]
    audited = [c["audit"]["passed"] if "audit" in c else not require_audit for c in full]

    results = {
        "structure": (pct(len(ok), len(reports)), pct(len(ok), len(reports)) == 100),
        "grounded": (pct(grounded, quotes), grounded == quotes),
        "recall": (pct(found, planted), pct(found, planted) >= 80),
        "invented": (invented := (round(100 * (flagged - real_gaps) / strong_challenges, 1) if strong_challenges else 0.0),
                     invented < 10),
        "agreement": (pct(agree, dims), pct(agree, dims) >= 80),
        "honest_gaps": (pct(sum(c["honest_gaps"]["passed"] for c in full), len(full)),
                        all(c["honest_gaps"]["passed"] for c in full)),
        "verdicts": (pct(sum(verdicts), len(verdicts)), all(verdicts)),
        "audit": (pct(sum(audited), len(audited)), all(audited)),
        "cap_quotes": (pct(cap_proven, cap_total), cap_proven == cap_total),
    }
    return {
        "runs": len(reports),
        "flagged_for_invented_check": flagged, "judged_real_gaps": gaps, "judged_off_target": off_target,
        **({"real_gaps_need_key_review": "over a third of flagged challenges were judged real gaps; review the answer key "
            "(information only: it does not change pass or fail)"} if too_many_gaps else {}),
        "checks": {k: {"value": v, "threshold": THRESHOLDS[k], "passed": p} for k, (v, p) in results.items()},
        "verdicts_matching_answer_key": pct(sum(matches), len(matches)),
        "runs_with_audit_log": sum(1 for c in full if "audit" in c),
        **({"model_judgements_needed": "The suite can't pass without model judgements: "
            f"{sum(len(ids) for ids in to_judge.values())} flagged or matched challenge(s) have not been judged. "
            "The rule-based checks above are still reported; run the judges and pass the judgements file."}
           if to_judge and not given else {}),
        "cap_quotes_judged_not_proving": cap_not_proven,
        **({"cap_quote_judgements_needed": "The suite can't pass without cap-quote judgements: "
            f"{cap_total} cap quote(s) have not been judged. Run the cap-quote judges and pass the file with --cap-judged."}
           if cap_total and not cap_given else {}),
        "passed": all(p for _, p in results.values()) and (given or not to_judge),
        "not_covered_here": "Supported findings and invented criticism are confirmed by the model-graded rubrics; senior-level value by human review.",
    }


def _scenario_of(path: Path, _found: dict = {}) -> Path | None:  # noqa: B006 (deliberate per-process memo)
    """The scenario file a run file belongs to, from its name (<id>.json or <id>.fork-<label>.json), or None.
    Looked up once per scenario id per process: a suite run has many forks of the same scenario."""
    fork = FORK_NAME.match(path.stem)
    scenario_id = fork["id"] if fork else path.stem
    if not re.fullmatch(r"[a-z0-9-]{3,60}", scenario_id):
        return None
    if scenario_id not in _found:
        _found[scenario_id] = find_scenario(scenario_id)
    return _found[scenario_id]


def key_for(path: Path, scenario_file: Path, run: dict | None = None) -> dict:
    """The answer key a run is graded against: the scenario's own, or for a fork of a demo scenario the key
    derived from it and the branch choices in the run's file name."""
    key = load(answer_key_for(scenario_file))
    fork = FORK_NAME.match(path.stem)
    if not fork:
        return key
    if scenario_file.name != "scenario.json":   # an eval card has no branches
        if "~" in fork["label"]:
            raise BranchError("a fork of an eval card can't be named with branch choices; only demo scenarios branch")
        return key
    choices = choices_from_label(fork["label"])
    if not choices:
        raise BranchError("a fork of a demo scenario must be named with its branch choices, "
                          "<scenario id>.fork-<bp-id>~<option>[+<bp-id>~<option>].json")
    derived = derived_key(scenario_file, key, choices)
    if (run or {}).get("forked_from", {}).get("choices") != fork["label"]:
        raise BranchError(f"{path.name}: the branch choices in its name don't match the choices signed into its "
                          "log at the fork; fork with --choices set to the same label")
    return derived


def main(argv: list[str]) -> int:
    """Grade a folder of runs and print the suite summary."""
    args, expect = list(argv[1:]), None
    require = "ed25519" if "--require-ed25519" in args else None
    args = [a for a in args if a != "--require-ed25519"]
    if "--expect" in args:
        i = args.index("--expect")
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            print(__doc__.strip(), file=sys.stderr)
            return 2
        expect = int(args[i + 1])
        del args[i:i + 2]
    cap_file = None
    if "--cap-judged" in args:
        i = args.index("--cap-judged")
        if i + 1 >= len(args):
            print(__doc__.strip(), file=sys.stderr)
            return 2
        cap_file = args[i + 1]
        del args[i:i + 2]
    if len(args) not in (1, 2):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    argv = [argv[0], *args]
    runs = sorted(p for p in Path(argv[1]).glob("*.json")
                  if p.is_file() and not p.is_symlink() and _scenario_of(p) is not None)  # run files only
    if not runs:
        print("No run files found.", file=sys.stderr)
        return 2
    if expect is not None and len(runs) != expect:
        print(f"Expected {expect} runs, found {len(runs)}; not grading a folder with a run missing or extra.", file=sys.stderr)
        return 1
    path = runs[0]
    try:
        reports, heads = [], set()
        for path in runs:
            sid = path.stem
            audit_path, head_path = path.with_name(f"{sid}.audit.jsonl"), path.with_name(f"{sid}.head")
            has = all(p.is_file() and not p.is_symlink() for p in (audit_path, head_path))
            audit = load_audit(audit_path) if has else None
            head = head_path.read_text(encoding="utf-8").strip()[:64] if has else None
            scenario_file = _scenario_of(path)
            run = load(path)
            is_fork = FORK_NAME.match(sid) is not None
            if is_fork != ("forked_from" in run):
                raise ValueError("a forked run must be named <scenario id>.fork-<label>.json, and only forked runs may be")
            if audit:
                if audit[-1].get("hash") in heads:   # a copied run would count twice and dilute the checks
                    raise ValueError("this run is a copy of another run in the folder (same signed log)")
                heads.add(audit[-1].get("hash"))
            if is_fork and scenario_file.name != "scenario.json":
                raise ValueError("only demo scenarios branch; an eval card is run once per suite, never forked")
            parent_run = run.get("forked_from", {}).get("parent_run")
            if is_fork and parent_run is None:
                raise ValueError("a demo fork is graded only when it was forked from a committed run in this folder "
                                 "(fork_session.py <run>.audit.jsonl ...)")
            if parent_run is not None:   # forked from committed files: its parent must be here, ending where the fork says
                parent_head = path.with_name(f"{parent_run}.head")
                if (path.with_name(f"{parent_run}.json") not in runs or not parent_head.is_file() or parent_head.is_symlink()
                        or parent_head.read_text(encoding="utf-8").strip()[:64] != run["forked_from"]["parent_head"]):
                    raise ValueError(f"its parent run {parent_run} isn't in this folder, or doesn't end where the fork says")
            answer_key = key_for(path, scenario_file, run)
            report = grade(run, load(scenario_file), answer_key, audit, key_for_log(audit, require) if has else None, head,
                           require_scheme=require)
            reports.append(report | {"run": sid, "fork": is_fork, "audit_head": head, "cap_items": cap_item_ids(run)} | ({"derived_key": answer_key["derived"]} if "derived" in answer_key else {}))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, RuntimeError) as exc:
        print(f"Could not grade {path.name}: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    try:
        judged = json.loads(Path(argv[2]).read_text(encoding="utf-8")) if len(argv) == 3 else None
        cap_judged = json.loads(Path(cap_file).read_text(encoding="utf-8")) if cap_file else None
        summary = summarize(reports, judged=judged, cap_judged=cap_judged)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f"Could not read the judgements: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    print(json.dumps({"summary": summary, "reports": reports}, indent=2))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
