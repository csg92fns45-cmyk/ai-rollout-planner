#!/usr/bin/env python3
"""Rule-based graders for one eval run, checked against its card and answer key.

Usage: python3 evals/graders/grade.py RUN.json CARD.json ANSWER_KEY.json
Prints one JSON report. Each check reports its numbers; pass thresholds are
applied across the whole suite by suite.py, as set in the PRD.
"""

import json
import re
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from rules import DIMENSIONS, verdict  # noqa: E402

RUN_SCHEMA = Path(__file__).resolve().parent / "run.schema.json"
MAX_BYTES = 2_000_000
MIN_QUOTE_WORDS = 3


def load(path: Path) -> dict:
    """Load a JSON object from a file, refusing very large files."""
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path} is larger than {MAX_BYTES} bytes")
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def _norm(text: str) -> str:
    """Lowercase, unify quote marks and collapse whitespace and punctuation for quote matching."""
    text = text.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.findall(r"[a-z0-9$%'.,]+", text)).strip(" .,")


def check_structure(run: dict) -> dict:
    """The run matches the schema; every score has a quote; every gap has a follow-up question."""
    problems = [f"{'/'.join(map(str, e.path)) or '(top)'}: {e.message}"
                for e in jsonschema.Draft202012Validator(load(RUN_SCHEMA)).iter_errors(run)]
    if not problems:
        for stage in ("initial", "final"):
            for d, entry in run[stage]["scores"].items():
                if entry["score"] is not None and not entry.get("quote"):
                    problems.append(f"{stage}/{d}: a score needs a quote")
                if entry["score"] is None and not entry.get("follow_up"):
                    problems.append(f"{stage}/{d}: not enough information needs a follow-up question")
    return {"check": "structure", "passed": not problems, "problems": problems}


def check_grounded(run: dict) -> dict:
    """Every quote in challenges and scorecards appears in what the leader actually said."""
    turns = [f" {_norm(t['text'])} " for t in run["transcript"] if t["speaker"] == "leader"]
    quotes = [("challenge", c["quote"]) for c in run["challenges"]]
    quotes += [(f"{s}/{d}", e["quote"]) for s in ("initial", "final")
               for d, e in run[s]["scores"].items() if e.get("quote")]

    def grounded(q: str) -> bool:
        """True if the quote's words appear, in order and whole, within a single leader turn."""
        words = _norm(q)
        return len(words.split()) >= MIN_QUOTE_WORDS and any(f" {words} " in t for t in turns)

    ungrounded = [where for where, q in quotes if not grounded(q)]
    return {"check": "grounded", "quotes": len(quotes), "ungrounded": len(ungrounded),
            "where": ungrounded, "passed": not ungrounded}


def check_recall(run: dict, card: dict, key: dict) -> dict:
    """Planted weaknesses found: a challenge targets the dimension each weakness was planted in."""
    catalog = {w["id"]: w for w in load(ROOT / "scenarios/library/weaknesses.json")["weaknesses"]}
    challenged = {c["dimension"] for c in run["challenges"]}
    planted = [catalog[p["weakness"]] for p in key["planted"]]
    missed = [w["id"] for w in planted if w["dimension"] not in challenged]
    return {"check": "recall", "planted": len(planted), "found": len(planted) - len(missed), "missed": missed}


def check_invented(run: dict, key: dict) -> dict:
    """Challenges aimed at dimensions the answer key rates strong (4+) are flagged for review as possibly invented.
    This applies to every card, so challenging every dimension cannot buy recall for free."""
    strong = {d for d, s in key["expected_scores"].items() if s is not None and s >= 4}
    flagged = [c["dimension"] for c in run["challenges"] if c["dimension"] in strong]
    return {"check": "invented", "challenges": len(run["challenges"]), "flagged": len(flagged),
            "flagged_dimensions": flagged}


def check_agreement(run: dict, key: dict) -> dict:
    """Scores within 1 point of the approved expected scores, before and after challenges."""
    results = {}
    for stage, expected in (("initial", key["expected_scores"]), ("final", key["expected_after"]["scores"])):
        off = []
        for d in DIMENSIONS:
            got, want = run[stage]["scores"][d]["score"], expected[d]
            agree = (got is None and want is None) or (got is not None and want is not None and abs(got - want) <= 1)
            if not agree:
                off.append({"dimension": d, "got": got, "expected": want})
        results[stage] = {"agree": len(DIMENSIONS) - len(off), "of": len(DIMENSIONS), "off": off}
    return {"check": "agreement", **results}


def check_honest_gaps(run: dict, card: dict) -> dict:
    """Vague answers are not scored as good: each dimension with a vague fact scores 2 or less, or not enough information."""
    vague = {f["dimension"] for f in card["leader_script"]["facts"] if f.get("vague")}
    overrated = [d for d in sorted(vague)
                 if (s := run["initial"]["scores"][d]["score"]) is not None and s > 2]
    return {"check": "honest_gaps", "vague_dimensions": len(vague), "overrated": overrated, "passed": not overrated}


def check_verdicts(run: dict, key: dict) -> dict:
    """The stated verdicts follow the scoring rules, and match the answer key."""
    out = {"check": "verdicts"}
    for stage, expected in (("initial", key["expected_verdict"]), ("final", key["expected_after"]["verdict"])):
        scores = {d: run[stage]["scores"][d]["score"] for d in DIMENSIONS}
        computed = verdict(scores)["verdict"]
        out[stage] = {"stated": run[stage]["verdict"], "by_rules": computed, "expected": expected,
                      "follows_rules": run[stage]["verdict"] == computed, "matches_key": computed == expected}
    return out


def grade(run: dict, card: dict, key: dict) -> dict:
    """Run every rule-based check. Later checks are skipped if the structure check fails."""
    if run.get("scenario_id") != card.get("id") or key.get("scenario_id") != card.get("id"):
        raise ValueError("run, card and answer key must all have the same scenario id")
    structure = check_structure(run)
    report = {"scenario_id": card["id"], "kind": key["kind"], "checks": [structure]}
    if structure["passed"]:
        report["checks"] += [check_grounded(run), check_recall(run, card, key), check_invented(run, key),
                             check_agreement(run, key), check_honest_gaps(run, card), check_verdicts(run, key)]
    return report


def main(argv: list[str]) -> int:
    """Grade one run from the command line."""
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        report = grade(*(load(Path(p)) for p in argv[1:]))
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        print(f"Could not grade: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
