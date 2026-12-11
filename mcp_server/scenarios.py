"""Finding a scenario file and its answer key by scenario id.

Eval cards live in evals/cards/<id>.json (answer key in evals/cards/answer_keys/<id>.json).
Published demo scenarios live in scenarios/demo/<folder>/scenario.json (answer key next to it in
answer_key.json). The engine and the graders share this lookup so they always agree on the file.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENARIO_DIRS = (ROOT / "evals" / "cards", ROOT / "scenarios" / "demo")


class ScenarioError(ValueError):
    """The scenario files are inconsistent: a duplicate id, or a card whose name and id disagree."""


def _inside(path: Path, d: Path) -> bool:
    """True if the path is a real file under the directory, reached without any symlink."""
    try:
        return path.is_file() and not any(p.is_symlink() for p in (path, *path.parents) if p != d.parent) \
            and path.resolve().is_relative_to(d.resolve())
    except OSError:
        return False


def _read_id(path: Path):
    try:
        with path.open(encoding="utf-8") as f:
            found = json.load(f)
    except (OSError, ValueError):
        return None
    return found.get("id") if isinstance(found, dict) else None


def find_scenario(scenario_id: str, dirs=SCENARIO_DIRS) -> Path | None:
    """The one scenario file with this id, or None. A card is named <id>.json and must say the same id
    inside; a demo folder holds scenario.json with a matching "id". Symlinks are ignored. Every
    candidate is checked, and an id defined more than once is refused rather than resolved by order."""
    matches = []
    for d in dirs:
        card = d / f"{scenario_id}.json"
        if _inside(card, d):
            inner = _read_id(card)
            if inner != scenario_id:
                raise ScenarioError(f"{card.name} says its id is {inner!r}; a card's file name and id must match")
            matches.append(card)
        for path in sorted(d.glob("*/scenario.json")):
            if _inside(path, d) and _read_id(path) == scenario_id:
                matches.append(path)
    if len(matches) > 1:
        raise ScenarioError(f"scenario id {scenario_id!r} is defined more than once: "
                            + ", ".join(str(m.relative_to(m.parents[2])) for m in matches))
    return matches[0] if matches else None


def all_scenario_ids(dirs=SCENARIO_DIRS) -> list:
    """Every scenario id found, with repeats, for the uniqueness check."""
    ids = []
    for d in dirs:
        ids += [_read_id(p) for p in sorted(d.glob("*.json")) if _inside(p, d)]
        ids += [_read_id(p) for p in sorted(d.glob("*/scenario.json")) if _inside(p, d)]
    return [i for i in ids if i]


def answer_key_for(scenario_path: Path) -> Path:
    """Where the answer key for a scenario file lives."""
    if scenario_path.name == "scenario.json":
        return scenario_path.parent / "answer_key.json"
    return scenario_path.parent / "answer_keys" / scenario_path.name
