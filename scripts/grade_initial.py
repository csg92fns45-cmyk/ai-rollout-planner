#!/usr/bin/env python3
"""Harness only, development only: grade just the interviewer's initial score from one or more runs.

Usage: python3 scripts/grade_initial.py CARD ANSWER_KEY LOG HEAD [--require-ed25519]
       python3 scripts/grade_initial.py CARD ANSWER_KEY FOLDER [--require-ed25519]
--require-ed25519 refuses a log signed the old way.
CARD is a card id (such as card-02-harbor-and-pine) or a card file. ANSWER_KEY is that card's answer key file.
LOG is a run's audit log with HEAD its head file; or give a FOLDER holding <name>.audit.jsonl logs, each with
its <name>.head beside it. The runs may stop right after the initial score. For each run it rebuilds the
conversation up to the initial score from the signed log and reports, using the graders' own checks:
  - quotes grounded in what the leader said (every quote and cap_quote in the initial score)
  - honest gaps (no score above 2 where the leader was vague, unless it rests on a specific statement)
  - scores within 1 point of the answer key
  - the initial verdict against the key's expected verdict
then the same four, added up across the runs. A log is refused if it doesn't verify (with AIRP_AUDIT_KEY for an old HMAC log, or the committed public key for a new one),
doesn't end at its head, is for another card, or never reached the initial score; if any log is refused,
nothing is graded. A run need not be finished. This is for testing a fix on chosen cards; it is
never a held-out result (see evals/RUNBOOK.md). Exit codes: 0 graded, 1 refused or unreadable, 2 usage.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
from audit import key_for_log, run_from, verify  # noqa: E402
import fingerprint  # noqa: E402
import grade  # noqa: E402


def initial_run(events: list[dict]) -> dict:
    """The run as it stood at the initial score: the conversation up to it and the score. Raises ValueError if
    the log never reached it."""
    stop = next((i for i, e in enumerate(events) if e["event"] == "scored" and e["data"]["stage"] == "initial"), None)
    if stop is None:
        raise ValueError("the run never reached the initial score")
    return run_from(events[:stop + 1])


def grade_initial(run: dict, card: dict, key: dict) -> dict:
    """The four checks on the initial score, by the graders' own functions. They look at both scores, so the
    final one is stood in for by a copy of the initial one and its results are ignored."""
    as_initial = run | {"challenges": [], "final": run["initial"]}
    grounded = grade.check_grounded(run | {"challenges": [], "final": {"scores": {}}})   # initial quotes only
    gaps = grade.check_honest_gaps(as_initial, card)
    agree = grade.check_agreement(as_initial, key)["initial"]
    verdicts = grade.check_verdicts(as_initial, key)["initial"]
    return {"grounded": {"quotes": grounded["quotes"], "ungrounded": grounded["ungrounded"], "where": grounded["where"]},
            "honest_gaps": {"vague": gaps["vague_dimensions"], "overrated": gaps["overrated"]},
            "agreement": {"agree": agree["agree"], "of": agree["of"], "off": agree["off"]},
            "verdict": {"stated": verdicts["stated"], "by_rules": verdicts["by_rules"], "expected": verdicts["expected"],
                        "matches_key": verdicts["matches_key"]}}


def card_path(arg: str) -> Path:
    path = Path(arg)
    if path.is_file():
        return path
    if not arg.replace("-", "").isalnum():
        raise ValueError("a card id has only letters, digits and hyphens")
    return ROOT / "evals" / "cards" / f"{arg}.json"


def load_card(arg: str) -> dict:
    return grade.load(card_path(arg))


def find_runs(path: Path, head: str | None) -> list[tuple[Path, Path]]:
    if path.is_dir():
        logs = sorted(path.glob("*.audit.jsonl"))
        if not logs:
            raise ValueError(f"no *.audit.jsonl logs in {path}")
        return [(p, p.with_name(p.name[:-len(".audit.jsonl")] + ".head")) for p in logs]
    if head is None:
        raise ValueError("give the head file with the log")
    return [(path, Path(head))]


def pool(reports: list[dict]) -> dict:
    return {"runs": len(reports),
            "grounded": {"quotes": sum(r["grounded"]["quotes"] for r in reports),
                         "ungrounded": sum(r["grounded"]["ungrounded"] for r in reports)},
            "honest_gaps": {"vague": sum(r["honest_gaps"]["vague"] for r in reports),
                            "overrated": sum(len(r["honest_gaps"]["overrated"]) for r in reports)},
            "agreement": {"agree": sum(r["agreement"]["agree"] for r in reports),
                          "of": sum(r["agreement"]["of"] for r in reports)},
            "verdict": {"matches_key": sum(r["verdict"]["matches_key"] for r in reports), "runs": len(reports)}}


def line(r: dict) -> list[str]:
    g, h, a, v = r["grounded"], r["honest_gaps"], r["agreement"], r["verdict"]
    return [f"  quotes grounded: {g['quotes'] - g['ungrounded']} of {g['quotes']}" + (f" (not grounded: {', '.join(g['where'])})" if g["where"] else ""),
            f"  honest gaps: {h['vague'] - len(h['overrated'])} of {h['vague']} vague dimensions scored honestly"
            + (f" (overrated: {', '.join(h['overrated'])})" if h["overrated"] else ""),
            f"  scores within 1 point of the key: {a['agree']} of {a['of']}"
            + ("" if not a["off"] else " (off: " + ", ".join(f"{o['dimension']} got {o['got']} want {o['expected']}" for o in a["off"]) + ")"),
            f"  initial verdict: '{v['by_rules']}', key expects '{v['expected']}': " + ("match" if v["matches_key"] else "no match")]


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--require-ed25519"]
    require = "ed25519" if "--require-ed25519" in argv[1:] else None
    if "--help" in args or "-h" in args or len(args) not in (3, 4):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        card, key = load_card(args[0]), grade.load(Path(args[1]))
        if key.get("scenario_id") != card.get("id"):
            raise ValueError("the card and the answer key are for different scenarios")
        card_hash, key_hash = fingerprint.file_hash(card_path(args[0])), fingerprint.file_hash(Path(args[1]))
        pairs = find_runs(Path(args[2]), args[3] if len(args) == 4 else None)
        reports, refused = [], []
        for log_path, head_path in pairs:
            try:
                events = grade.load_audit(log_path)
                problems = verify(events, key_for_log(events, require), expected_head=head_path.read_text(encoding="utf-8").strip(),
                                  require_scheme=require)
                if not problems and events[0]["data"]["scenario_id"] != card["id"]:
                    problems = [f"the run is for '{events[0]['data']['scenario_id']}', not '{card['id']}'"]
                if not problems and events[0]["data"].get("scenario_hash") != card_hash:
                    problems = ["the run was made with a different version of this card than the one given"]
                if problems:
                    raise ValueError("it failed its check: " + "; ".join(problems))
                reports.append((log_path.name, grade_initial(initial_run(events), card, key)))
            except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, RuntimeError) as exc:
                refused.append(f"{log_path.name}: {exc if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__}")
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"Could not grade: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    if refused:
        print("Refused, so nothing was graded:\n  " + "\n  ".join(refused), file=sys.stderr)
        return 1
    out = [f"Initial score only, card {card['id']} (development check, not a held-out result)",
           f"Card file sha256 {card_hash[:16]}…, answer key sha256 {key_hash[:16]}…"]
    for name, r in reports:
        out += [f"Run {name}:"] + line(r)
    if len(reports) > 1:
        p = pool([r for _, r in reports])
        out += [f"All {p['runs']} runs together:",
                f"  quotes grounded: {p['grounded']['quotes'] - p['grounded']['ungrounded']} of {p['grounded']['quotes']}",
                f"  honest gaps: {p['honest_gaps']['vague'] - p['honest_gaps']['overrated']} of {p['honest_gaps']['vague']} vague dimensions scored honestly",
                f"  scores within 1 point of the key: {p['agreement']['agree']} of {p['agreement']['of']}",
                f"  initial verdict matches the key: {p['verdict']['matches_key']} of {p['verdict']['runs']} runs"]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
