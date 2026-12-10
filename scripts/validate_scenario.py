#!/usr/bin/env python3
"""Validate a scenario file, and optionally its answer key, before Alex reviews it.

Usage: python3 scripts/validate_scenario.py SCENARIO.json [ANSWER_KEY.json]
Exits 1 and lists every problem found; exits 0 when both files are valid.
"""

import json
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from rules import verdict  # noqa: E402

LIBRARY = ROOT / "scenarios" / "library"
MAX_BYTES = 1_000_000


def _load(path: Path) -> dict:
    """Load a JSON object from a file, refusing very large files."""
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path} is larger than {MAX_BYTES} bytes")
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def _ids(filename: str, key: str) -> set[str]:
    """Collect the ids listed under key in a library file."""
    return {item["id"] for item in _load(LIBRARY / filename)[key]}


def check_scenario(scenario: dict) -> list[str]:
    """Return problems with a scenario: schema errors, then unknown library ids."""
    schema = _load(LIBRARY / "scenario.schema.json")
    errors = [f"schema: {'/'.join(map(str, e.path)) or '(top)'}: {e.message}"
              for e in jsonschema.Draft202012Validator(schema).iter_errors(scenario)]
    if errors:
        return errors

    workflows, risks = _ids("workflows.json", "workflows"), _ids("risks.json", "risks")
    metrics, twists = _ids("pilot_metrics.json", "metrics"), _ids("pilot_metrics.json", "twists")
    seen = set()
    for w in scenario["workflows"]:
        if w["archetype"] not in workflows:
            errors.append(f"workflow {w['id']}: unknown use case '{w['archetype']}'")
        if w["id"] in seen:
            errors.append(f"workflow id '{w['id']}' is used twice")
        seen.add(w["id"])
    errors += [f"unknown risk '{r['risk']}'" for r in scenario["risks"] if r["risk"] not in risks]
    errors += [f"unknown pilot metric '{m['metric']}'" for m in scenario["pilot"]["metrics"] if m["metric"] not in metrics]
    for t in scenario["pilot"].get("twists", []):
        if t["twist"] not in twists:
            errors.append(f"unknown pilot twist '{t['twist']}'")
        if t["week"] > scenario["pilot"]["weeks"]:
            errors.append(f"twist '{t['twist']}' is in week {t['week']}, after the pilot ends")
    return errors


def check_answer_key(key: dict, scenario: dict) -> list[str]:
    """Return problems with an answer key and how it matches its scenario."""
    schema = _load(ROOT / "evals" / "cards" / "answer_key.schema.json")
    errors = [f"answer key schema: {'/'.join(map(str, e.path)) or '(top)'}: {e.message}"
              for e in jsonschema.Draft202012Validator(schema).iter_errors(key)]
    if errors:
        return errors

    if key["scenario_id"] != scenario["id"]:
        errors.append(f"answer key is for '{key['scenario_id']}', scenario is '{scenario['id']}'")
    planted, kind = key["planted"], key["kind"]
    if kind == "strong" and planted:
        errors.append("a strong card must not plant any weaknesses")
    if kind == "weak" and not 2 <= len(planted) <= 4:
        errors.append("a weak card plants 2 to 4 weaknesses")
    if kind == "borderline" and not planted:
        errors.append("a borderline card plants at least one weakness")

    catalog = {w["id"]: w for w in _load(LIBRARY / "weaknesses.json")["weaknesses"]}
    facts = scenario["leader_script"]["facts"]
    responses = scenario["leader_script"].get("challenge_responses", [])
    for p in planted:
        weakness = catalog.get(p["weakness"])
        if weakness is None:
            errors.append(f"unknown weakness '{p['weakness']}'")
            continue
        for field, items, label in (("fact_index", facts, "fact"), ("response_index", responses, "challenge response")):
            i = p[field]
            if i >= len(items):
                errors.append(f"{p['weakness']}: {field} {i} is out of range")
            elif items[i]["dimension"] != weakness["dimension"]:
                errors.append(f"{p['weakness']}: {label} {i} is tagged {items[i]['dimension']}, "
                              f"not {weakness['dimension']}")
    if kind != "strong" and not any(r["response"] == "fix" for r in responses):
        errors.append("weak and borderline cards need at least one challenge the leader can fix")

    before, after = key["expected_scores"], key["expected_after"]["scores"]
    for label, scores, stated in (("expected verdict", before, key["expected_verdict"]),
                                  ("expected verdict after challenges", after, key["expected_after"]["verdict"])):
        computed = verdict(scores)["verdict"]
        if computed != stated:
            errors.append(f"{label} is '{stated}' but the scores give '{computed}'")
    for d, b in before.items():
        if (after[d] or 0) < (b or 0):
            errors.append(f"{d}: score after challenges ({after[d]}) is lower than before ({b})")
    if kind == "strong" and after != before:
        errors.append("a strong card's scores should not change after challenges")
    return errors


def main(argv: list[str]) -> int:
    """Validate the files named on the command line and report the result."""
    if len(argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        scenario = _load(Path(argv[1]))
        errors = check_scenario(scenario)
        if len(argv) == 3 and not errors:
            errors += check_answer_key(_load(Path(argv[2])), scenario)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Could not read input: {exc}", file=sys.stderr)
        return 1
    if errors:
        print(f"{len(errors)} problem(s):")
        for e in errors:
            print(f"- {e}")
        return 1
    print("Valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
