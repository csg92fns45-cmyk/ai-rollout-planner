#!/usr/bin/env python3
"""Harness only: branch a new session off an existing run, just after one challenge is put to the leader.

Usage: python3 scripts/fork_session.py PARENT_ID CHALLENGE_ID [HEAD_FILE]
Copies the parent's signed log up to and including the interviewer turn that voices that challenge,
so the leader can answer it differently. Prints the new session id, fresh tokens (shown once) and
the brief as JSON. HEAD_FILE, if given, holds the audit head the harness recorded for the parent;
the parent's log must end there. Refused if the parent's log was changed, was made with other code,
or ran on a scenario file that has since changed. Needs the signing key (AIRP_AUDIT_KEY or the harness key file).
This is never an MCP tool: the model under test cannot fork sessions.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from engine import Engine  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4) or not argv[2].isdigit():
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        head = Path(argv[3]).read_text(encoding="utf-8").strip()[:64] if len(argv) == 4 else None
        print(json.dumps(Engine().fork_session(argv[1], int(argv[2]), head), indent=2))
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"Could not fork: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
