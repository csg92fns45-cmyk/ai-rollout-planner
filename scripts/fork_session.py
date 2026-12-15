#!/usr/bin/env python3
"""Harness only: branch a new session off an existing run, just after one challenge is put to the leader.

Usage: python3 scripts/fork_session.py PARENT CHALLENGE_ID [HEAD_FILE] [--choices BP~OPTION[+BP~OPTION]]
PARENT is either a committed run's audit log (<run>.audit.jsonl; then HEAD_FILE, its .head, is required)
or a live session id in this workspace.
Copies the parent's signed log up to and including the interviewer turn that voices that challenge,
so the leader can answer it differently. Prints the new session id, fresh tokens (shown once) and
the brief as JSON. HEAD_FILE, if given, holds the audit head the harness recorded for the parent;
the parent's log must end there. For a demo branch, --choices records every branch choice the fork carries
(the same label its run file will have) in the signed log, so the graders can check the name. Refused if the parent's log was changed, was made with other code,
or ran on a scenario file that has since changed. Needs the signing key (AIRP_SIGNING_KEY, or for an old log AIRP_AUDIT_KEY or the harness key file).
This is never an MCP tool: the model under test cannot fork sessions.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from engine import Engine  # noqa: E402


def main(argv: list[str]) -> int:
    args, choices = list(argv[1:]), None
    if "--choices" in args:
        i = args.index("--choices")
        if i + 1 >= len(args):
            print(__doc__.strip(), file=sys.stderr)
            return 2
        choices = args[i + 1]
        del args[i:i + 2]
    if len(args) not in (2, 3) or not args[1].isascii() or not args[1].isdigit():
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        head = Path(args[2]).read_text(encoding="utf-8").strip()[:64] if len(args) == 3 else None
        if args[0].endswith(".audit.jsonl"):
            if head is None:
                print("A committed run is forked only against its recorded head: give its .head file.", file=sys.stderr)
                return 2
            result = Engine().fork_from_run(args[0], head, int(args[1]), choices)
        else:
            result = Engine().fork_session(args[0], int(args[1]), head, choices)
        print(json.dumps(result, indent=2))
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"Could not fork: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
