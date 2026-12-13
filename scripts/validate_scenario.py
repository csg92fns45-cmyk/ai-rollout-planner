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
from quotes import norm  # noqa: E402
from rules import DIMENSIONS, verdict  # noqa: E402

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
    if "sim" in scenario["pilot"]:
        errors += check_sim(scenario["pilot"])
    return errors


def check_sim(pilot: dict) -> list[str]:
    """Problems in an optional pilot.sim block: it must cover exactly the pilot's metrics, and its
    twists and effects must point at things the pilot really has."""
    sim, weeks = pilot["sim"], pilot["weeks"]
    errors = []
    sim_ids = [m["metric"] for m in sim["metrics"]]
    pilot_ids = [m["metric"] for m in pilot["metrics"]]
    if len(set(sim_ids)) != len(sim_ids):
        errors.append("sim: a metric is listed twice")
    if set(sim_ids) != set(pilot_ids):
        errors.append(f"sim: metrics {sorted(sim_ids)} must match the pilot's metrics {sorted(pilot_ids)}")
    planned = {t["twist"]: t["week"] for t in pilot.get("twists", [])}
    seen = set()
    for t in sim.get("twists", []):
        name = t["twist"]
        if name in seen:
            errors.append(f"sim: twist '{name}' is listed twice")
        seen.add(name)
        if name not in planned:
            errors.append(f"sim: twist '{name}' is not one of the pilot's twists")
        elif planned[name] != t["start_week"]:
            errors.append(f"sim: twist '{name}' starts in week {t['start_week']} but the pilot has it in week {planned[name]}")
        if t["start_week"] > weeks:
            errors.append(f"sim: twist '{name}' starts after the pilot ends")
    units = {m["id"]: m["unit"] for m in _load(LIBRARY / "pilot_metrics.json")["metrics"]}
    for m in sim["metrics"]:
        if units.get(m["metric"], "").startswith("%") and m.get("max") != 100:
            errors.append(f"sim: '{m['metric']}' is a percentage, so it needs \"max\": 100")
        if "max" in m and max(m["week1"], m["end"]) > m["max"]:
            errors.append(f"sim: '{m['metric']}' starts or ends above its max")
    effects = [(f"twist '{t['twist']}'", t["effects"]) for t in sim.get("twists", [])]
    effects += [(f"{d}", sim["decisions"][d].get("effects", {})) for d in ("widen", "fix")]
    for label, e in effects:
        errors += [f"sim: {label} changes '{m}', which is not a sim metric" for m in e if m not in sim_ids]
    return errors


def check_coverage(scenario: dict, key: dict) -> list[str]:
    """Every expected score must be backed by tagged facts (coverage.json): a 5 needs every checklist
    item, a 4 all but one, a 3 at least half. After challenges, fixes count too."""
    coverage = _load(LIBRARY / "coverage.json")["dimensions"]
    script = scenario["leader_script"]
    errors = [f"coverage.json has no checklist for {d}" for d in DIMENSIONS if not coverage.get(d)]
    if errors:
        return errors
    for item in script["facts"] + script.get("challenge_responses", []):
        unknown = set(item.get("covers", [])) - {c["id"] for c in coverage.get(item["dimension"], [])}
        if unknown:
            errors.append(f"{item['dimension']}: unknown checklist items {sorted(unknown)}")
    if not any(item.get("covers") for item in script["facts"]):
        return errors + ["facts are not tagged with the checklist items they cover"]
    for i, r in enumerate(script.get("challenge_responses", [])):
        if r["response"] == "fix" and not r.get("covers"):
            errors.append(f"challenge response {i} is a fix but isn't tagged with what it covers")

    def covered(dim: str, with_fixes: bool) -> set:
        items = [f for f in script["facts"] if f["dimension"] == dim]
        if with_fixes:
            items += [r for r in script.get("challenge_responses", []) if r["dimension"] == dim and r["response"] == "fix"]
        return {c for i in items for c in i.get("covers", [])}

    for stage, scores, with_fixes in (("before", key["expected_scores"], False),
                                      ("after", key["expected_after"]["scores"], True)):
        for dim, score in scores.items():
            if score is None or score < 3:
                continue
            n, have = len(coverage[dim]), covered(dim, with_fixes)
            need = n if score == 5 else n - 1 if score == 4 else -(-n // 2)
            required = [c["id"] for c in coverage[dim] if c.get("required_for_3") and c["id"] not in have]
            if required:
                errors.append(f"{dim} {stage}: a {score} needs {required} covered (the rubric caps it at 2 without)")
            if score >= 4:
                for c in coverage[dim]:
                    if c.get("required_for_4") and c["id"] not in have:
                        errors.append(f"{dim} {stage}: a {score} needs {c['id']} covered (the rubric caps it at 3 without)")
            if len(have) < need:
                missing = [c["id"] for c in coverage[dim] if c["id"] not in have]
                errors.append(f"{dim} {stage}: a {score} needs {need} of {n} checklist items covered; "
                              f"has {len(have)}, missing {missing}")
    return errors


def _word_runs(text: str, n: int) -> set[tuple]:
    """Every run of n words in a row, after the quote matcher's own normalising (case and punctuation ignored)."""
    words = norm(text).split()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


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
        start = key["expected_scores"].get(weakness["dimension"])
        if start is not None and start > 3:
            errors.append(f"{p['weakness']}: planted on {weakness['dimension']}, which starts at {start}. The interviewer "
                          "is told never to challenge a 4 or 5, so a weakness planted there can't be found; "
                          "plant it where the starting score is 3 or lower")
        if p["response_index"] < len(responses):
            fix = _word_runs(responses[p["response_index"]]["statement"], 5)
            shared = [i for i, f in enumerate(facts) if fix & _word_runs(f["statement"], 5)]
            if shared:
                errors.append(f"{p['weakness']}: the leader's fix (challenge response {p['response_index']}) repeats "
                              f"5 or more words in a row from fact(s) {shared}, so the leader would already have said "
                              "the fix in the interview; reword the fix or the fact")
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
    errors += check_coverage(scenario, key)  # last, so any other problems are already reported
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
