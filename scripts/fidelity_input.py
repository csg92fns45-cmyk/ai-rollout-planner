#!/usr/bin/env python3
"""Harness only: build the exact input for the leader-fidelity rubric.

Usage: python3 scripts/fidelity_input.py CARD_ID AUDIT_LOG HEAD_FILE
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
from audit import audit_key, verify  # noqa: E402
from leader_brief import CARDS, brief  # noqa: E402


def build(card: dict, events: list[dict]) -> dict:
    turns, phase, sign_off = [], "interview", None
    for e in events:
        if e["event"] == "scored" and e["data"].get("stage") == "initial":
            phase = "pressure test"
        elif e["event"] == "turn":
            turns.append({"turn": len(turns), "phase": phase, "speaker": e["data"]["speaker"],
                          "text": e["data"]["text"]})
        elif e["event"] == "signed_off":
            sign_off = e["data"]
    return {"leader_was_given": brief(card), "turns": turns, "sign_off": sign_off}


def main(argv: list[str]) -> int:
    if len(argv) != 4 or not re.fullmatch(r"card-\d{2}-[a-z0-9-]+", argv[1]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    card_path = CARDS / f"{argv[1]}.json"
    try:
        card = json.loads(card_path.read_text(encoding="utf-8"))
        lines = Path(argv[2]).read_text(encoding="utf-8").splitlines()
        events = [json.loads(line) for line in lines if line.strip()]
        head = Path(argv[3]).read_text(encoding="utf-8").strip()
        problems = verify(events, audit_key(), expected_head=head)
        result = build(card, events)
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
