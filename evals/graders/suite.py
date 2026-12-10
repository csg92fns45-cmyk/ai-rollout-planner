#!/usr/bin/env python3
"""Grade every run in a folder and apply the PRD's pass thresholds across the suite.

Usage: python3 evals/graders/suite.py RUNS_DIR
Each run file is named <scenario id>.json; its card and answer key are found in evals/cards/.
Exits 0 only if every threshold is met. Model-graded and human checks are reported separately.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade import ROOT, grade, load  # noqa: E402

CARDS = ROOT / "evals" / "cards"

THRESHOLDS = {
    "structure": "100% of runs",
    "grounded": "100% of quotes",
    "recall": "80% of planted weaknesses",
    "invented": "under 10% of challenges flagged, across all cards",
    "agreement": "80% of dimensions within 1 point",
    "honest_gaps": "100% of runs",
    "verdicts": "100% follow the scoring rules",
}


def summarize(reports: list[dict]) -> dict:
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

    results = {
        "structure": (pct(len(ok), len(reports)), pct(len(ok), len(reports)) == 100),
        "grounded": (pct(grounded, quotes), grounded == quotes),
        "recall": (pct(found, planted), pct(found, planted) >= 80),
        "invented": (invented := (round(100 * flagged / strong_challenges, 1) if strong_challenges else 0.0), invented < 10),
        "agreement": (pct(agree, dims), pct(agree, dims) >= 80),
        "honest_gaps": (pct(sum(c["honest_gaps"]["passed"] for c in full), len(full)),
                        all(c["honest_gaps"]["passed"] for c in full)),
        "verdicts": (pct(sum(verdicts), len(verdicts)), all(verdicts)),
    }
    return {
        "runs": len(reports),
        "checks": {k: {"value": v, "threshold": THRESHOLDS[k], "passed": p} for k, (v, p) in results.items()},
        "verdicts_matching_answer_key": pct(sum(matches), len(matches)),
        "passed": all(p for _, p in results.values()),
        "not_covered_here": "Supported findings and invented criticism are confirmed by the model-graded rubrics; senior-level value by human review.",
    }


def main(argv: list[str]) -> int:
    """Grade a folder of runs and print the suite summary."""
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    runs = sorted(p for p in Path(argv[1]).glob("*.json") if p.is_file() and not p.is_symlink())
    if not runs:
        print("No run files found.", file=sys.stderr)
        return 2
    try:
        reports = []
        for path in runs:
            sid = path.stem
            reports.append(grade(load(path), load(CARDS / f"{sid}.json"), load(CARDS / "answer_keys" / f"{sid}.json")))
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        print(f"Could not grade {path.name}: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    summary = summarize(reports)
    print(json.dumps({"summary": summary, "reports": reports}, indent=2))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
