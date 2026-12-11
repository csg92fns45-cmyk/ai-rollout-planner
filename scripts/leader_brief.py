"""Print what the leader agent gets for a card: the persona, company background (without its goals),
mandate, team and leader script, without the checklist tags (`covers`) that the validator uses.
Usage: python3 scripts/leader_brief.py <scenario id> [--branch BRANCH_POINT_ID=OPTION ...]
The scenario is an eval card or a demo. For a forked demo run, each --branch swaps in the leader's answer for that
branch point (OPTION is revise, accept_risk or push_back); repeat the flag so choices carry forward, in the order taken."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "evals" / "graders"))
from branches import BranchError, apply_to_card, parse_choice  # noqa: E402
from scenarios import ScenarioError, answer_key_for, find_scenario  # noqa: E402

CARDS = ROOT / "evals" / "cards"
SCENARIO_ID = r"(?:card|demo|heldout)-\d{2}-[a-z0-9-]+"


def brief(card: dict) -> dict:
    script = json.loads(json.dumps(card["leader_script"]))
    for item in script["facts"] + script.get("challenge_responses", []):
        item.pop("covers", None)
    # Company goals stay out: a goal the leader may state belongs in a script fact, so the script
    # controls when it comes up and a planted "no goal" weakness isn't undone by the background.
    company = {k: v for k, v in card["company"].items() if k != "company_goals"}
    return {"company": company, "leader": card["leader"], "mandate": card["mandate"],
            "team": card["team"], "leader_script": script}


def parse_args(argv: list[str]) -> tuple[str, list[tuple[str, str]]]:
    """The scenario id and the --branch choices, in order. Raises BranchError for a malformed choice and
    ValueError for anything else that isn't usage."""
    scenario_id, choices, i = None, [], 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--branch":
            if i + 1 >= len(argv):
                raise ValueError("--branch needs BRANCH_POINT_ID=OPTION")
            choices.append(parse_choice(argv[i + 1]))
            i += 2
        elif scenario_id is None and re.fullmatch(SCENARIO_ID, arg):
            scenario_id, i = arg, i + 1
        else:
            raise ValueError("unexpected argument")
    if scenario_id is None:
        raise ValueError("a scenario id is needed")
    return scenario_id, choices


def load_brief(scenario_id: str, choices: list[tuple[str, str]]) -> dict:
    """The leader's brief for a scenario, with the branch choices (if any) swapped in."""
    path = find_scenario(scenario_id)
    if path is None:
        raise FileNotFoundError(2, "no such scenario", scenario_id)
    card = json.loads(path.read_text(encoding="utf-8"))
    if choices:
        card = apply_to_card(path, card, json.loads(answer_key_for(path).read_text(encoding="utf-8")), choices)
    return brief(card)


def main(argv: list[str]) -> int:
    try:
        scenario_id, choices = parse_args(argv[1:])
    except BranchError as exc:
        print(f"Branch refused: {exc}", file=sys.stderr)
        return 1
    except ValueError:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        result = load_brief(scenario_id, choices)
    except FileNotFoundError:
        print(f"No scenario named {scenario_id}", file=sys.stderr)
        return 1
    except BranchError as exc:
        print(f"Branch refused: {exc}", file=sys.stderr)
        return 1
    except (ScenarioError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Could not build the brief: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
