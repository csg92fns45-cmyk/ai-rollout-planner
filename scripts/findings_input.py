#!/usr/bin/env python3
"""Harness only: build the input for the supported-findings rubric.

Usage: python3 scripts/findings_input.py AUDIT_LOG HEAD_FILE
Each finding is judged against what had been said when it was made, so the output groups findings by
the point they were made, each group with the transcript up to that point:
  - initial score rationales: every turn before the initial score
  - each challenge: every turn before it was raised
  - final score rationales: every turn before the final score
It also gives who the company and the leader are, from the brief the interviewer was handed (company,
industry, size, whether it is regulated, the leader's name and title; never the mandate, which can carry
plan details), built from the run's own scenario file, which must be unchanged since the run. No answer key, no scores and no verdicts. The log must verify
against the signing key and end at the head recorded in HEAD_FILE.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from audit import audit_key, finished_problems, verify  # noqa: E402
from engine import Engine  # noqa: E402
from fingerprint import file_hash  # noqa: E402
from scenarios import find_scenario  # noqa: E402


def background(events: list[dict]) -> dict:
    """The brief the interviewer was given at the start: built by the engine's own code from the run's
    scenario file, refused if that file has changed since the run."""
    started = events[0]["data"] if events and events[0]["event"] == "session_started" else None
    if started is None:
        raise ValueError("the audit log has no session_started event")
    path = find_scenario(started["scenario_id"])
    if path is None or file_hash(path) != started["scenario_hash"]:
        raise ValueError("the run's scenario file is missing or has changed since the run")
    brief = Engine._brief(json.loads(path.read_text(encoding="utf-8")))
    return {k: brief[k] for k in BACKGROUND_KEYS}


BACKGROUND_KEYS = ("company", "industry", "employees", "regulated", "leader")


def build(events: list[dict]) -> dict:
    turns, groups = [], []
    for e in events:
        d = e["data"]
        if e["event"] == "turn":
            turns.append({"turn": len(turns), "speaker": d["speaker"], "text": d["text"]})
        elif e["event"] == "scored":
            findings = [{"id": f"{d['stage']}-{dim}", "kind": f"{d['stage']} score rationale", "dimension": dim,
                         "quote": v.get("quote"), "finding": v.get("rationale")}
                        for dim, v in d.get("card", {}).items() if isinstance(v, dict) and v.get("rationale")]
            groups.append({"made_after_turn": len(turns) - 1, "known_turns": list(turns), "findings": findings})
        elif e["event"] == "challenge_raised":
            groups.append({"made_after_turn": len(turns) - 1, "known_turns": list(turns),
                           "findings": [{"id": f"challenge-{d['id']}", "kind": f"{d['challenger']} challenge",
                                         "dimension": d["dimension"], "quote": d["quote"], "finding": d["text"]}]})
    return {"background": background(events), "groups": groups}


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        lines = Path(argv[1]).read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines if line.strip()]
        head = Path(argv[2]).read_text(encoding="utf-8").strip()
        problems = verify(events, audit_key(), expected_head=head) + finished_problems(events)
        result = None if problems else build(events)
    except FileNotFoundError as exc:
        print(f"File not found: {exc.filename}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"Could not read the input: {type(exc).__name__}", file=sys.stderr)
        return 1
    if problems:
        print("The audit log failed its check: " + "; ".join(problems), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
