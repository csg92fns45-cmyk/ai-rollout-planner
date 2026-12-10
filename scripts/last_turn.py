#!/usr/bin/env python3
"""Harness only: print the last turn in a session's signed audit log, word for word.

Usage: python3 scripts/last_turn.py SESSION_ID
The orchestrator relays this text, not the agent's own reply, so what the interviewer reads is
exactly what the audit log holds and what the graders check. The log's signatures are verified
first; a log that fails is refused.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from audit import transcript_from, verify  # noqa: E402
from engine import Engine, StepError  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        engine = Engine()
        _, log = engine._load(argv[1])
        events = log.events()
    except (StepError, RuntimeError, OSError, ValueError, KeyError) as exc:
        print(f"Could not read session: {exc}", file=sys.stderr)
        return 1
    problems = verify(events, engine.key)
    if problems:
        print("The audit log failed its check: " + "; ".join(problems), file=sys.stderr)
        return 1
    turns = transcript_from(events)
    if not turns:
        print("No turns recorded yet.", file=sys.stderr)
        return 1
    turn = turns[-1]
    print(json.dumps({"turn": len(turns) - 1, "speaker": turn["speaker"], "text": turn["text"]},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
