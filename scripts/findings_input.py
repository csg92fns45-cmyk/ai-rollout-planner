#!/usr/bin/env python3
"""Harness only: build the input for the supported-findings rubric.

Usage: python3 scripts/findings_input.py AUDIT_LOG HEAD_FILE
Each finding is judged against what had been said when it was made, so the output groups findings by
the point they were made, each group with the transcript up to that point:
  - initial score rationales: every turn before the initial score
  - each challenge: every turn before it was raised
  - final score rationales: every turn before the final score
No answer key, no scores and no verdicts. The log must verify against the signing key and end at the
head recorded in HEAD_FILE.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from audit import audit_key, verify  # noqa: E402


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
    return {"groups": groups}


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        lines = Path(argv[1]).read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines if line.strip()]
        head = Path(argv[2]).read_text(encoding="utf-8").strip()
        problems = verify(events, audit_key(), expected_head=head)
        result = build(events)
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
