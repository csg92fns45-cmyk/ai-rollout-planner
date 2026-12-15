#!/usr/bin/env python3
"""Harness only: the supported-findings result for one demo scenario, counting each finding once.

Usage: python3 scripts/findings_tally.py RUNS_DIR CHECKS_DIR [SUFFIX] [--expect N]
Forks copy their parent's log up to the fork, so the same finding (the main run's first-round score
rationales, say) appears in many runs. Counting it in every run would let one finding count up to nine
times, for or against. This counts each distinct finding (same kind, dimension, quote and wording, made
after the same conversation, and for a lesson the same gate results) once per scenario. Where graders gave the same finding different verdicts, the worst one counts, and the
disagreement is listed.

For each run <name>.json in RUNS_DIR (with its .audit.jsonl and .head), the grader's result is read from
CHECKS_DIR/<short>.<SUFFIX>, where <short> is "main" for the main run and "fork-<label>" for a fork, and
SUFFIX defaults to supported_findings.json. Each log is verified against the signing key first. --expect N
refuses a folder that doesn't hold exactly N runs (9 for most demos), so a missing run can't go unnoticed.
"""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "scripts"))
from audit import finished_problems, key_for_log, verify  # noqa: E402
from findings_input import build  # noqa: E402

RANK = {"supported": 0, "partly supported": 1, "not supported": 2}
THRESHOLD = 0.95


def short_name(run_stem: str) -> str:
    _, sep, label = run_stem.partition(".fork-")
    return f"fork-{label}" if sep else "main"


def tally(runs_dir: Path, checks_dir: Path, suffix: str = "supported_findings.json", expect: int | None = None) -> dict:
    runs = sorted(p for p in runs_dir.glob("*.json") if not p.name.endswith(".resume.json"))
    if not runs:
        raise ValueError("no run files found")
    if expect is not None and len(runs) != expect:
        raise ValueError(f"expected {expect} runs, found {len(runs)}")
    seen: dict[tuple, dict] = {}
    heads: set[str] = set()
    for run in runs:
        stem = run.name.removesuffix(".json")
        log, head = run.with_name(f"{stem}.audit.jsonl"), run.with_name(f"{stem}.head")
        events = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
        problems = verify(events, key_for_log(events), expected_head=head.read_text(encoding="utf-8").strip()[:64]) + finished_problems(events)
        if problems:
            raise ValueError(f"{log.name} failed its check: {problems[0]}")
        if events[-1]["hash"] in heads:
            raise ValueError(f"{run.name} is a copy of another run in the folder (same signed log)")
        heads.add(events[-1]["hash"])
        findings = {}
        for g in build(events)["groups"]:
            seen_by = [g["known_turns"], g["gate_lines"]] if "gate_lines" in g else g["known_turns"]   # a lesson also rests on its gates
            context = hashlib.sha256(json.dumps(seen_by, sort_keys=True).encode()).hexdigest()
            for f in g["findings"]:
                findings[f["id"]] = f | {"context": context}
        result_file = checks_dir / f"{short_name(stem)}.{suffix}"
        verdicts = {r["id"]: r for r in json.loads(result_file.read_text(encoding="utf-8"))}
        if set(verdicts) != set(findings):
            raise ValueError(f"{result_file.name} doesn't grade exactly the findings in {run.name}")
        for fid, f in findings.items():
            v = verdicts[fid]
            if v["verdict"] not in RANK:
                raise ValueError(f"{result_file.name}: unknown verdict for {fid}")
            k = (f["kind"], f["dimension"], f["quote"], f["finding"], f["context"])
            entry = seen.setdefault(k, {"id": fid, "finding": f["finding"], "verdicts": {}})
            earlier = entry["verdicts"].get(stem)
            if earlier is None or RANK[v["verdict"]] > RANK[earlier["verdict"]]:   # a repeat in one run: the worse counts
                entry["verdicts"][stem] = v
    unique, supported, flagged, split = len(seen), 0, [], []
    for entry in seen.values():
        worst = max((v["verdict"] for v in entry["verdicts"].values()), key=RANK.get)
        if len({v["verdict"] for v in entry["verdicts"].values()}) > 1:
            split.append({"id": entry["id"], "finding": entry["finding"],
                          "verdicts": {run: v["verdict"] for run, v in entry["verdicts"].items()}})
        if worst == "supported":
            supported += 1
        else:
            reason = next(v["reason"] for v in entry["verdicts"].values() if v["verdict"] == worst)
            flagged.append({"id": entry["id"], "finding": entry["finding"], "verdict": worst, "reason": reason,
                            "runs": len(entry["verdicts"])})
    return {"runs": len(runs), "distinct_findings": unique, "supported": supported,
            "rate": round(supported / unique, 4), "meets_95": supported / unique >= THRESHOLD,
            "not_supported": flagged, "graders_disagreed": split}


def main(argv: list[str]) -> int:
    args, expect = list(argv[1:]), None
    if "--expect" in args:
        i = args.index("--expect")
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            print(__doc__.strip(), file=sys.stderr)
            return 2
        expect = int(args[i + 1])
        del args[i:i + 2]
    if len(args) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        result = tally(Path(args[0]), Path(args[1]), *args[2:], expect=expect)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"Could not tally: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["meets_95"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
