#!/usr/bin/env python3
"""PreToolUse hook that blocks recursive forced deletes (rm -rf) in Bash commands."""

import json
import os
import re
import shlex
import sys

SEPARATORS = re.compile(r"\|\||&&|;|\||&|\n|\$\(|`")


def _split_segments(command: str) -> list[str]:
    """Split a command line into rough command segments."""
    return [s for s in SEPARATORS.split(command) if s.strip()]


def _tokenize(segment: str) -> list[str]:
    """Tokenize a segment, falling back to whitespace splitting."""
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def _has_recursive_force(args: list[str]) -> bool:
    """Check option tokens for both a recursive and a force flag."""
    recursive = force = False
    for token in args:
        if token == "--":
            break
        if token == "--recursive":
            recursive = True
        elif token == "--force":
            force = True
        elif token.startswith("-") and not token.startswith("--") and len(token) > 1:
            recursive = recursive or "r" in token or "R" in token
            force = force or "f" in token
    return recursive and force


def _segment_is_dangerous(segment: str) -> bool:
    """Check whether a segment runs rm with recursive and force options."""
    tokens = _tokenize(segment)
    for i, token in enumerate(tokens):
        if os.path.basename(token) != "rm":
            continue
        if i > 0 and tokens[i - 1] == "git":
            continue
        if _has_recursive_force(tokens[i + 1 :]):
            return True
    return False


def is_dangerous(command: str) -> bool:
    """Return True if any segment of the command is a recursive forced rm."""
    return any(_segment_is_dangerous(s) for s in _split_segments(command))


def main() -> None:
    """Read hook JSON from stdin and exit 2 if the Bash command is dangerous."""
    try:
        data = json.load(sys.stdin)
    except ValueError:
        print("block_dangerous.py: could not parse hook input; allowing.", file=sys.stderr)
        sys.exit(0)
    if not isinstance(data, dict) or data.get("tool_name") != "Bash":
        sys.exit(0)
    tool_input = data.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str) or not command:
        sys.exit(0)
    if is_dangerous(command):
        print(
            "Blocked by block_dangerous.py: recursive forced delete (rm -rf) "
            f"is not allowed. Command: {command}",
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
