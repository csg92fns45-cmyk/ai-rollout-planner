#!/usr/bin/env python3
"""Harness only: open a session for a fictional scenario.

Usage: python3 scripts/start_session.py SCENARIO_ID [MODEL]
Prints the session id, both tokens and the public brief as JSON. Give the
interviewer token to the model under test and the leader token only to the
separate session that plays the leader. Creates the private signing key file
(~/.config/ai-rollout-planner/audit_key) the first time; AIRP_AUDIT_KEY overrides it.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from audit import create_key_file  # noqa: E402
from engine import Engine, StepError  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        create_key_file()
        print(json.dumps(Engine().start_session(argv[1], argv[2] if len(argv) == 3 else "unspecified"), indent=2))
    except (StepError, RuntimeError) as exc:
        print(f"Could not start: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
