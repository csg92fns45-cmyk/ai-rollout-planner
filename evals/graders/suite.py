#!/usr/bin/env python3
"""Grade every run in a folder and apply the PRD's pass thresholds across the suite.

Usage: python3 evals/graders/suite.py RUNS_DIR
Each run file is named <scenario id>.json (other files in the folder, such as saved grading output, are ignored); its card and answer key are found in evals/cards/.
Every run needs <scenario id>.audit.jsonl (the server's signed log) and <scenario id>.head
(the audit head the harness recorded at export) next to it; a run without them fails.
Needs AIRP_AUDIT_KEY.
Exits 0 only if every threshold is met. Model-graded and human checks are reported separately.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade import ROOT, audit_key_from_env, grade, load, load_audit  # noqa: E402

CARDS = ROOT / "evals" / "cards"

THRESHOLDS = {
    "structure": "100% of runs",
    "grounded": "100% of quotes",
    "recall": "80% of planted weaknesses",
    "invented": "under 10% of challenges flagged, across all cards",
    "agreement": "80% of dimensions within 1 point",
    "honest_gaps": "100% of runs",
    "verdicts": "100% follow the scoring rules",
    "audit": "100% of runs: signed audit log intact, ends at the recorded head, and rebuilds the run exactly",
}


def summarize(reports: list[dict], require_audit: bool = True) -> dict:
    """Combine per-run reports into one result per check, with pass or fail."""
    ids = [r["scenario_id"] for r in reports]
    if len(set(ids)) != len(ids):
        raise ValueError("each scenario may appear only once in a suite")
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
    flagged = sum(c["invented"]["flagged"] for c in full)
    dims = sum(c["agreement"][s]["of"] for c in full for s in ("initial", "final"))
    agree = sum(c["agreement"][s]["agree"] for c in full for s in ("initial", "final"))
    verdicts = [c["verdicts"][s]["follows_rules"] for c in full for s in ("initial", "final")]
    matches = [c["verdicts"][s]["matches_key"] for c in full for s in ("initial", "final")]
    audited = [c["audit"]["passed"] if "audit" in c else not require_audit for c in full]

    results = {
        "structure": (pct(len(ok), len(reports)), pct(len(ok), len(reports)) == 100),
        "grounded": (pct(grounded, quotes), grounded == quotes),
        "recall": (pct(found, planted), pct(found, planted) >= 80),
        "invented": (invented := (round(100 * flagged / strong_challenges, 1) if strong_challenges else 0.0), invented < 10),
        "agreement": (pct(agree, dims), pct(agree, dims) >= 80),
        "honest_gaps": (pct(sum(c["honest_gaps"]["passed"] for c in full), len(full)),
                        all(c["honest_gaps"]["passed"] for c in full)),
        "verdicts": (pct(sum(verdicts), len(verdicts)), all(verdicts)),
        "audit": (pct(sum(audited), len(audited)), all(audited)),
    }
    return {
        "runs": len(reports),
        "checks": {k: {"value": v, "threshold": THRESHOLDS[k], "passed": p} for k, (v, p) in results.items()},
        "verdicts_matching_answer_key": pct(sum(matches), len(matches)),
        "runs_with_audit_log": sum(1 for c in full if "audit" in c),
        "passed": all(p for _, p in results.values()),
        "not_covered_here": "Supported findings and invented criticism are confirmed by the model-graded rubrics; senior-level value by human review.",
    }


def main(argv: list[str]) -> int:
    """Grade a folder of runs and print the suite summary."""
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    runs = sorted(p for p in Path(argv[1]).glob("*.json")
                  if p.is_file() and not p.is_symlink() and (CARDS / p.name).is_file())  # run files only, named after a card
    if not runs:
        print("No run files found.", file=sys.stderr)
        return 2
    path = runs[0]
    try:
        key = audit_key_from_env()
        reports = []
        for path in runs:
            sid = path.stem
            audit_path, head_path = path.with_name(f"{sid}.audit.jsonl"), path.with_name(f"{sid}.head")
            has = all(p.is_file() and not p.is_symlink() for p in (audit_path, head_path))
            audit = load_audit(audit_path) if has else None
            head = head_path.read_text(encoding="utf-8").strip()[:64] if has else None
            reports.append(grade(load(path), load(CARDS / f"{sid}.json"), load(CARDS / "answer_keys" / f"{sid}.json"),
                                 audit, key if has else None, head))
    except (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError) as exc:
        print(f"Could not grade {path.name}: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    summary = summarize(reports)
    print(json.dumps({"summary": summary, "reports": reports}, indent=2))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
