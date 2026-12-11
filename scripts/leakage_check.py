#!/usr/bin/env python3
"""Does anything the interviewer reads repeat wording from a test card?

Usage: python3 scripts/leakage_check.py [CARD_FILES...]
With no arguments, checks every card in evals/cards/. For each card, every run of N or more words
(default 5) that appears both in the card (any of its text) and in what the model under test reads (its
agent prompt, the rubric skill, the server's code and messages, the shared library) is reported.
It finds copied wording, not paraphrase: a held-out card is also read by Alex for overlap in substance.
A card whose wording shows up there is no longer held out: the interviewer could score it from memory
of the prompt rather than from judgment. Exits 1 if any overlap is found.

Overlaps of ordinary phrases ("the risk lead", "for six weeks") are expected at shorter lengths; the
default of 5 words is long enough that a match is worth a look. Pass --words N to change it.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from quotes import norm  # noqa: E402

# Everything the model under test reads: its agent prompt, the rubric skill it scores with, the planner's
# tool descriptions, and what the server sends back at run time (replies, errors, "next" hints, gate lines,
# and the shared library's metric and twist names). The brief is built from the card itself, so overlap
# with it isn't a leak and it isn't listed.
INTERVIEWER_READS = [ROOT / ".claude" / "agents" / "rollout-interviewer.md",
                     *sorted((ROOT / "mcp_server").glob("*.py")),
                     *sorted((ROOT / "skills" / "rollout-rubric").rglob("*.md")),
                     *sorted((ROOT / "scenarios" / "library").glob("*.json"))]


def card_text(card) -> list[str]:
    """Every piece of text in a card: its script, workflows, data sources, risks, team, pilot and the rest."""
    if isinstance(card, str):
        return [card]
    if isinstance(card, dict):
        return [t for v in card.values() for t in card_text(v)]
    if isinstance(card, list):
        return [t for v in card for t in card_text(v)]
    return []


def shingles(text: str, n: int) -> set[tuple]:
    words = norm(text).split()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def overlaps(card: dict, reads: str, n: int) -> list[str]:
    seen = shingles(reads, n)
    found = []
    for part in card_text(card):
        hits = [" ".join(s) for s in sorted(shingles(part, n)) if s in seen]
        found += [h for h in hits if h not in found]
    return found


def main(argv: list[str]) -> int:
    args, n = list(argv[1:]), 5
    if any(a in ("-h", "--help") for a in args):
        print(__doc__.strip())
        return 0
    if "--words" in args:
        i = args.index("--words")
        if i + 1 >= len(args) or not args[i + 1].isdigit() or int(args[i + 1]) < 3:
            print(__doc__.strip(), file=sys.stderr)
            return 2
        n = int(args[i + 1])
        del args[i:i + 2]
    cards = [Path(a) for a in args] or sorted((ROOT / "evals" / "cards").glob("card-*.json"))
    reads = "\n".join(p.read_text(encoding="utf-8") for p in INTERVIEWER_READS if p.is_file())
    leaked = 0
    for path in cards:
        try:
            card = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"Could not read {path}: {type(exc).__name__}", file=sys.stderr)
            return 2
        found = overlaps(card, reads, n)
        if found:
            leaked += 1
            print(f"{path.name}: {len(found)} shared run(s) of {n}+ words")
            for f in found[:12]:
                print(f"  - {f}")
    print(f"{leaked} of {len(cards)} card(s) share wording with what the interviewer reads.")
    return 1 if leaked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
