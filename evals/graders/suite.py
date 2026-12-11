#!/usr/bin/env python3
"""Grade every run in a folder and apply the PRD's pass thresholds across the suite.

Usage: python3 evals/graders/suite.py RUNS_DIR [JUDGED_FILE]
JUDGED_FILE holds the invented-criticism check's verdicts on the flagged challenges, as
{"<run name>": {"<challenge index>": {"verdict": "real gap" | "nitpick" | "invented", "reason": "...",
"run_head": "<the run's audit head>"}}}, copied from the judge session's own output. A flagged challenge counts
against the threshold unless judged a real gap. Every real gap is listed in the summary for Alex: it means
the answer key may have missed something. If more than a third of the flagged challenges are judged real
gaps, the check fails until the key is reviewed. With no file, every flagged challenge counts.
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
Needs AIRP_AUDIT_KEY.
Exits 0 only if every threshold is met. Model-graded and human checks are reported separately.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from branches import BranchError, choices_from_label, derived_key  # noqa: E402
from grade import ROOT, audit_key_from_env, grade, load, load_audit  # noqa: E402
from scenarios import answer_key_for, find_scenario  # noqa: E402

CARDS = ROOT / "evals" / "cards"
FORK_NAME = re.compile(r"^(?P<id>[a-z0-9-]{3,60})\.fork-(?P<label>[a-z0-9_~+-]{1,120})$")

THRESHOLDS = {
    "structure": "100% of runs",
    "grounded": "100% of quotes",
    "recall": "80% of planted weaknesses",
    "invented": "under 10% of challenges invented or nitpicks (flagged and not judged a real gap), across all runs",
    "agreement": "80% of dimensions within 1 point",
    "honest_gaps": "100% of runs",
    "verdicts": "100% follow the scoring rules",
    "audit": "100% of runs: signed audit log intact, ends at the recorded head, and rebuilds the run exactly",
}


JUDGEMENTS = ("real gap", "nitpick", "invented")


def summarize(reports: list[dict], require_audit: bool = True, judged: dict | None = None) -> dict:
    """Combine per-run reports into one result per check, with pass or fail."""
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
    found = sum(c["recall"]["found"] for c in full)
    strong_challenges = sum(c["invented"]["challenges"] for c in full)
    judged = judged or {}
    names = {r.get("run", r.get("scenario_id")): (r, c) for r, c in zip(reports, per_run)}
    for name, verdicts in judged.items():
        if name not in names or not isinstance(verdicts, dict):
            raise ValueError(f"judgements name a run that isn't in this suite: {name}")
        report, c = names[name]
        flagged_here = {str(i) for i in c["invented"].get("flagged_challenges", [])}
        for i, v in verdicts.items():
            if i not in flagged_here:
                raise ValueError(f"{name}: challenge {i} wasn't flagged, so it can't be judged")
            if not isinstance(v, dict) or v.get("verdict") not in JUDGEMENTS or not str(v.get("reason", "")).strip():
                raise ValueError(f"{name}: each judgement needs a verdict ({', '.join(JUDGEMENTS)}) and a reason")
            if report.get("audit_head") and v.get("run_head") != report["audit_head"]:
                raise ValueError(f"{name}: judgement {i} was made on a different run (run_head doesn't match)")
    flagged, gaps = 0, []
    for name, (report, c) in names.items():
        if not c["structure"]["passed"]:
            continue
        for i in c["invented"].get("flagged_challenges", []):
            v = judged.get(name, {}).get(str(i))
            flagged += 1
            if v and v["verdict"] == "real gap":
                gaps.append({"run": name, "challenge": i, "reason": v["reason"]})
    real_gaps = len(gaps)
    too_many_gaps = flagged > 0 and real_gaps * 3 > flagged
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
                     invented < 10 and not too_many_gaps),
        "agreement": (pct(agree, dims), pct(agree, dims) >= 80),
        "honest_gaps": (pct(sum(c["honest_gaps"]["passed"] for c in full), len(full)),
                        all(c["honest_gaps"]["passed"] for c in full)),
        "verdicts": (pct(sum(verdicts), len(verdicts)), all(verdicts)),
        "audit": (pct(sum(audited), len(audited)), all(audited)),
    }
    return {
        "runs": len(reports),
        "flagged_for_invented_check": flagged, "judged_real_gaps": gaps,
        **({"real_gaps_need_key_review": "over a third of flagged challenges were judged real gaps"} if too_many_gaps else {}),
        "checks": {k: {"value": v, "threshold": THRESHOLDS[k], "passed": p} for k, (v, p) in results.items()},
        "verdicts_matching_answer_key": pct(sum(matches), len(matches)),
        "runs_with_audit_log": sum(1 for c in full if "audit" in c),
        "passed": all(p for _, p in results.values()),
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
    if len(argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    runs = sorted(p for p in Path(argv[1]).glob("*.json")
                  if p.is_file() and not p.is_symlink() and _scenario_of(p) is not None)  # run files only
    if not runs:
        print("No run files found.", file=sys.stderr)
        return 2
    path = runs[0]
    try:
        key = audit_key_from_env()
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
            report = grade(run, load(scenario_file), answer_key, audit, key if has else None, head)
            reports.append(report | {"run": sid, "fork": is_fork, "audit_head": head} | ({"derived_key": answer_key["derived"]} if "derived" in answer_key else {}))
    except (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError) as exc:
        print(f"Could not grade {path.name}: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    try:
        judged = json.loads(Path(argv[2]).read_text(encoding="utf-8")) if len(argv) == 3 else {}
        summary = summarize(reports, judged=judged)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f"Could not read the judgements: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    print(json.dumps({"summary": summary, "reports": reports}, indent=2))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
