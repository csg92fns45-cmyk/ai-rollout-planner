#!/usr/bin/env python3
"""Harness only: open a session for a fictional scenario.

Usage: python3 scripts/start_session.py SCENARIO_ID [MODEL]
Prints the session id, both tokens and the public brief as JSON. Give the
interviewer token to the model under test and the leader token only to the
separate session that plays the leader. Signs with AIRP_AUDIT_KEY when it is set (as it must be
for demo runs), or signs with a public-key signing key when AIRP_SIGNING_KEY is set (no key file is made then); only otherwise creates the private key file ~/.config/ai-rollout-planner/audit_key.
"""

import json
import os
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
        env_key = os.environ.get("AIRP_AUDIT_KEY", "")
        if env_key and len(env_key) < 32:
            print("Could not start: AIRP_AUDIT_KEY is set but shorter than 32 characters.", file=sys.stderr)
            return 1
        if not env_key and not os.environ.get("AIRP_SIGNING_KEY"):   # a set key is used as is; no stray key file
            create_key_file()
        print(json.dumps(Engine().start_session(argv[1], argv[2] if len(argv) == 3 else "unspecified"), indent=2))
    except (StepError, RuntimeError) as exc:
        print(f"Could not start: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
