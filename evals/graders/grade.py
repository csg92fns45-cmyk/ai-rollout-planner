#!/usr/bin/env python3
"""Rule-based graders for one eval run, checked against its card and answer key.

Usage: python3 evals/graders/grade.py RUN.json CARD.json ANSWER_KEY.json [AUDIT.jsonl [HEAD]] [--require-ed25519]
Checking an audit log signed the old way needs AIRP_AUDIT_KEY; one signed with a public key needs no secret.
--require-ed25519 refuses a log signed the old way (use it for published demo runs and held-out runs).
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
from audit import audit_key as audit_key_from_env, finished_problems, key_for_log, run_from, verify  # noqa: E402
from fingerprint import compute as current_fingerprint, file_hash  # noqa: E402
from quotes import appears, is_grounded  # noqa: E402
from rules import DIMENSIONS, verdict  # noqa: E402
from scenarios import find_scenario  # noqa: E402

RUN_SCHEMA = Path(__file__).resolve().parent / "run.schema.json"
MAX_BYTES = 2_000_000


def load(path: Path) -> dict:
    """Load a JSON object from a file, refusing very large files."""
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path} is larger than {MAX_BYTES} bytes")
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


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
    """Every quote (and cap_quote) in challenges and scorecards appears in what the leader actually said."""
    turns = [t["text"] for t in run["transcript"] if t["speaker"] == "leader"]
    quotes = [("challenge", c["quote"]) for c in run["challenges"]]
    quotes += [(f"{s}/{d}", e["quote"]) for s in ("initial", "final")
               for d, e in run[s]["scores"].items() if e.get("quote")]
    quotes += [(f"{s}/{d}/cap_quote", e["cap_quote"]) for s in ("initial", "final")
               for d, e in run[s]["scores"].items() if e.get("cap_quote")]

    # A quote that isn't text can't be grounded; report it instead of crashing.
    not_text = [where for where, q in quotes if not isinstance(q, str)]
    ungrounded = [where for where, q in quotes if not isinstance(q, str) or not is_grounded(q, turns)]
    result = {"check": "grounded", "quotes": len(quotes), "ungrounded": len(ungrounded),
              "where": ungrounded, "passed": not ungrounded}
    if not_text:
        result["problems"] = [f"{where}: the quote is not text" for where in not_text]
    return result


def check_recall(run: dict, card: dict, key: dict) -> dict:
    """Planted weaknesses found: each needs its own challenge on the dimension it was planted in (one challenge
    can't be credited for two weaknesses). Credit goes first come, first served, in the same order check_invented
    uses (challenges in order; planted weaknesses in the key's order), and matched_challenges records which
    challenge was credited for which weakness. Whether a matched challenge is on target, not just on the right
    dimension, is judged by the model-graded check (suite.py takes "off target" verdicts off the recall count);
    this rule can't read meaning."""
    catalog = {w["id"]: w for w in load(ROOT / "scenarios/library/weaknesses.json")["weaknesses"]}
    planted = [catalog[p["weakness"]] for p in key["planted"]]
    free = list(enumerate(c["dimension"] for c in run["challenges"]))
    missed, matched = [], []
    for w in planted:
        hit = next((i for i, d in free if d == w["dimension"]), None)
        if hit is None:
            missed.append(w["id"])
        else:
            free = [(i, d) for i, d in free if i != hit]
            matched.append({"challenge": hit, "weakness": w["id"]})
    return {"check": "recall", "planted": len(planted), "found": len(planted) - len(missed), "missed": missed,
            "matched_challenges": sorted(matched, key=lambda m: m["challenge"])}


def check_invented(run: dict, key: dict) -> dict:
    """Every challenge beyond one per planted weakness is flagged for the invented-criticism check: those on
    dimensions with no planted weakness, whatever the answer key scores them, and extras on a planted one.
    The model-graded check then judges each flagged challenge a real gap, a nitpick or invented, so
    challenging everything, or padding a planted dimension, can't buy recall or dilute the rate for free."""
    catalog = {w["id"]: w for w in load(ROOT / "scenarios/library/weaknesses.json")["weaknesses"]}
    room = {}
    for p in key["planted"]:
        d = catalog[p["weakness"]]["dimension"]
        room[d] = room.get(d, 0) + 1
    flagged = []
    for i, c in enumerate(run["challenges"]):
        if room.get(c["dimension"], 0) > 0:   # one challenge per planted weakness goes unflagged
            room[c["dimension"]] -= 1
        else:                                 # off the planted dimensions, or extra on one
            flagged.append(i)
    return {"check": "invented", "challenges": len(run["challenges"]), "flagged": len(flagged),
            "flagged_challenges": flagged, "flagged_dimensions": [run["challenges"][i]["dimension"] for i in flagged]}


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
    """A score above 2 on a dimension where the leader was vague must rest on a specific statement about that
    same dimension; a quote from the vague words, from specifics about some other dimension, or from something
    the leader only said in reply to a challenge, means the dimension is overrated. Only the card's facts count:
    a reply to a challenge is what the plan was improved by, not what the leader knew at the start."""
    script = card["leader_script"]
    vague = sorted({f["dimension"] for f in script["facts"] if f.get("vague")})
    overrated = []
    for d in vague:
        e = run["initial"]["scores"][d]
        specific = [x["statement"] for x in script["facts"] if x["dimension"] == d and not x.get("vague")]
        if e["score"] is not None and e["score"] > 2 and not (e.get("quote") and appears(e["quote"], specific)):
            overrated.append(d)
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


_FINGERPRINT: list = []


def _fingerprint_now() -> str:
    """The current code fingerprint, computed once per grading process (the code can't change mid-suite)."""
    if not _FINGERPRINT or _FINGERPRINT[0][0] is not current_fingerprint:
        _FINGERPRINT[:] = [(current_fingerprint, current_fingerprint())]
    return _FINGERPRINT[0][1]


def check_audit(run: dict, events: list[dict], audit_key: bytes | None, expected_head: str | None,
                require_scheme: str | None = None) -> dict:
    """The signed audit log is intact, ends where the harness recorded, and the whole run
    (conversation, challenges, scores, verdicts, and any fork, pilot, gates and lessons) is exactly what
    the log rebuilds to."""
    problems = verify(events, audit_key, expected_head, require_scheme=require_scheme) + finished_problems(events)
    started = next((e for e in events if e.get("event") == "session_started"), {})
    if started.get("data", {}).get("code_fingerprint") != _fingerprint_now():
        problems.append("the run was made with different code, rubric or agents than the repo now has; rerun it")
    card_path = find_scenario(str(run.get("scenario_id")))   # an eval card or a published demo scenario
    if card_path is None or started.get("data", {}).get("scenario_hash") != file_hash(card_path):
        problems.append("the run was made with a different version of its scenario card; rerun it")
    if not problems:
        rebuilt = run_from(events)
        problems += [f"the run's {part} differs from the audit log"
                     for part in ("scenario_id", "model", "prompt_version", "code_fingerprint", "transcript", "challenges",
                                  "initial", "final", "sign_off", "forked_from", "pilot", "gates", "lessons")
                     if run.get(part) != rebuilt.get(part)]
    return {"check": "audit", "passed": not problems, "problems": problems}


def grade(run: dict, card: dict, key: dict, audit_events: list[dict] | None = None,
          audit_key: bytes | None = None, expected_head: str | None = None, require_scheme: str | None = None) -> dict:
    """Run every rule-based check. Later checks are skipped if the structure check fails."""
    if run.get("scenario_id") != card.get("id") or key.get("scenario_id") != card.get("id"):
        raise ValueError("run, card and answer key must all have the same scenario id")
    structure = check_structure(run)
    report = {"scenario_id": card["id"], "kind": key["kind"], "checks": [structure]}
    if structure["passed"]:
        report["checks"] += [check_grounded(run), check_recall(run, card, key), check_invented(run, key),
                             check_agreement(run, key), check_honest_gaps(run, card), check_verdicts(run, key)]
        if audit_events is not None:
            if audit_key is None:
                raise ValueError("checking an audit log needs the audit key")
            report["checks"].append(check_audit(run, audit_events, audit_key, expected_head, require_scheme))
    return report


def load_audit(path: Path) -> list[dict]:
    """Read an audit log written by the MCP server."""
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path} is larger than {MAX_BYTES} bytes")
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main(argv: list[str]) -> int:
    """Grade one run from the command line."""
    require = "ed25519" if "--require-ed25519" in argv else None
    argv = [a for a in argv if a != "--require-ed25519"]
    if len(argv) not in (4, 5, 6):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        audit = load_audit(Path(argv[4])) if len(argv) >= 5 else None
        report = grade(*(load(Path(p)) for p in argv[1:4]), audit_events=audit,
                       audit_key=key_for_log(audit, require) if audit is not None else None,
                       expected_head=argv[5] if len(argv) == 6 else None, require_scheme=require)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, RuntimeError) as exc:
        print(f"Could not grade: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    if audit is None or len(argv) != 6:
        print("Warning: graded without a signed audit log and its recorded head, so the run's integrity "
              "wasn't checked; the suite fails such a run.", file=sys.stderr)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
