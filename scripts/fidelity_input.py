#!/usr/bin/env python3
"""Harness only: build the exact input for the leader-fidelity rubric.

Usage: python3 scripts/fidelity_input.py SCENARIO_ID AUDIT_LOG HEAD_FILE [--branch BRANCH_POINT_ID=OPTION ...]
For a forked demo run, pass the same --branch choices the leader was given (see leader_brief.py).
Prints JSON with what the leader was given (the brief from leader_brief.py) and every turn from the
signed audit log, each labelled with its phase: "interview" (before the initial score) or
"pressure test" (after it), plus the sign-off note. No answer key and no scores; the sign-off note is
included on purpose (it states the server's verdict) because the rubric checks it. The log must verify
against the signing key and end at the head recorded in HEAD_FILE, so a cut-short log is refused.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
from audit import audit_key, verify  # noqa: E402
from branches import BranchError  # noqa: E402
from leader_brief import SCENARIO_ID, load_brief, parse_choice  # noqa: E402


def build(brief: dict, events: list[dict]) -> dict:
    turns, phase, sign_off = [], "interview", None
    for e in events:
        if e["event"] == "scored" and e["data"].get("stage") == "initial":
            phase = "pressure test"
        elif e["event"] == "turn":
            turns.append({"turn": len(turns), "phase": phase, "speaker": e["data"]["speaker"],
                          "text": e["data"]["text"]})
        elif e["event"] == "signed_off":
            sign_off = e["data"]
    return {"leader_was_given": brief, "turns": turns, "sign_off": sign_off}


def main(argv: list[str]) -> int:
    args, choices, i = [], [], 1
    try:
        while i < len(argv):
            if argv[i] == "--branch" and i + 1 < len(argv):
                choices.append(parse_choice(argv[i + 1]))
                i += 2
            else:
                args.append(argv[i])
                i += 1
    except BranchError as exc:
        print(f"Branch refused: {exc}", file=sys.stderr)
        return 1
    if len(args) != 3 or not re.fullmatch(SCENARIO_ID, args[0]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        leader_was_given = load_brief(args[0], choices)
        lines = Path(args[1]).read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines if line.strip()]
        head = Path(args[2]).read_text(encoding="utf-8").strip()
        problems = verify(events, audit_key(), expected_head=head)
        result = build(leader_was_given, events)
    except BranchError as exc:
        print(f"Branch refused: {exc}", file=sys.stderr)
        return 1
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
