"""Print what the leader agent gets for a card: the persona and the leader script, without the
checklist tags (`covers`) that the validator uses. Usage: python3 scripts/leader_brief.py <card id>"""

import json
import re
import sys
from pathlib import Path

CARDS = Path(__file__).resolve().parent.parent / "evals" / "cards"


def brief(card: dict) -> dict:
    script = json.loads(json.dumps(card["leader_script"]))
    for item in script["facts"] + script.get("challenge_responses", []):
        item.pop("covers", None)
    return {"company": card["company"], "leader": card["leader"], "mandate": card["mandate"],
            "team": card["team"], "leader_script": script}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not re.fullmatch(r"card-\d{2}-[a-z0-9-]+", argv[1]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = CARDS / f"{argv[1]}.json"
    if not path.is_file():
        print(f"No card named {argv[1]}", file=sys.stderr)
        return 1
    print(json.dumps(brief(json.loads(path.read_text())), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
