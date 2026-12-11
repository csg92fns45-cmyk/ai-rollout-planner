"""Branch choices for forked demo runs: parsing and checking them, the leader's changed challenge
response, and the expected results (derived key) a fork is graded against.

A demo's branches.json lists branch points, each with three leader options (revise, accept_risk,
push_back). A fork carries one or more choices, in the order taken. They appear
- on the command line as BP_ID=OPTION (scripts/leader_brief.py, scripts/fidelity_input.py), and
- in the run file's name as <scenario id>.fork-<bp_id>~<option>[+<bp_id>~<option>...].json (suite.py).
"""

import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp_server"))
from rules import DIMENSIONS, verdict  # noqa: E402

OPTIONS = ("revise", "accept_risk", "push_back")
# The challenge response type the leader is given for each option (the leader prompt knows these words).
RESPONSE_TYPE = {"revise": "fix", "accept_risk": "accept_risk", "push_back": "push_back"}
BP_ID = r"[a-z0-9-]{1,60}"
LABEL_CHARS = r"[a-z0-9_~+-]{1,120}"   # what a fork's label may hold (legacy labels such as "0" are plain)
MAX_BYTES = 2_000_000


class BranchError(ValueError):
    """The branch choices can't be used: say why in plain words."""


def parse_choice(text: str) -> tuple[str, str]:
    """BP_ID=OPTION from the command line."""
    m = re.fullmatch(rf"({BP_ID})=([a-z_]+)", text or "")
    if not m:
        raise BranchError(f"a branch must look like BRANCH_POINT_ID=OPTION, got {str(text)[:60]!r}")
    return m[1], m[2]


def label_for(choices) -> str:
    """The run-file label for choices, in the order taken: bp~option+bp~option."""
    return "+".join(f"{bp}~{option}" for bp, option in choices)


def choices_from_label(label: str) -> list[tuple[str, str]] | None:
    """The choices a fork label encodes, or None if it is not a choice label (it has no '~')."""
    if "~" not in label:
        return None
    out = []
    for part in label.split("+"):
        m = re.fullmatch(rf"({BP_ID})~([a-z_]+)", part)
        if not m:
            raise BranchError(f"the fork label {label[:80]!r} must be bp-id~option pieces joined with +")
        out.append((m[1], m[2]))
    return out


def _read(path: Path) -> dict:
    if path.stat().st_size > MAX_BYTES:
        raise BranchError(f"{path.name} is larger than {MAX_BYTES} bytes")
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise BranchError(f"{path.name} must contain a JSON object")
    return data


def load_branches(scenario_path: Path) -> dict:
    """branches.json beside a demo's scenario.json. Eval cards have none: branching is for demos only."""
    path = Path(scenario_path)
    if path.name != "scenario.json":
        raise BranchError("branches are for demo scenarios; an eval card has none")
    branches = path.parent / "branches.json"
    if not branches.is_file() or branches.is_symlink():
        raise BranchError("this demo scenario has no branches.json")
    data = _read(branches)
    if data.get("scenario_id") != _read(path).get("id"):
        raise BranchError("branches.json belongs to a different scenario")
    return data


def check_choices(branches: dict, choices) -> list[tuple[dict, str]]:
    """Each choice as (branch point, option). Refuses an unknown branch point or option, a gate branch
    (those have a week: the simulator computes the gate alternatives inside the main run), and a branch
    point chosen twice."""
    by_id = {bp["id"]: bp for bp in branches.get("branch_points", [])}
    seen, out = set(), []
    for bp_id, option in choices:
        if bp_id not in by_id:
            raise BranchError(f"no branch point named {bp_id!r}; this demo has: {', '.join(by_id)}")
        bp = by_id[bp_id]
        if "week" in bp:
            raise BranchError(f"{bp_id!r} is a pilot gate, not a challenge branch. Gate alternatives are computed "
                              "by the simulator inside the main run (see `alternatives` in each gate_decided event), not forked")
        if option not in OPTIONS:
            raise BranchError(f"unknown option {option!r} for {bp_id!r}; use one of: {', '.join(OPTIONS)}")
        if bp_id in seen:
            raise BranchError(f"branch point {bp_id!r} was chosen twice")
        seen.add(bp_id)
        out.append((bp, option))
    return out


def response_slot(bp: dict, key: dict, script_responses: list) -> int:
    """Which challenge response a branch point replaces: its planted weakness -> the answer key's planted
    entry -> response_index. Refused if the mapping is missing, ambiguous or points at another dimension."""
    weakness = bp.get("planted_weakness")
    entries = [p for p in key.get("planted", []) if p.get("weakness") == weakness]
    if not weakness or len(entries) != 1:
        raise BranchError(f"branch point {bp['id']!r}: its planted weakness {weakness!r} must match exactly one "
                          f"entry in the answer key (found {len(entries)})")
    index = entries[0].get("response_index")
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(script_responses):
        raise BranchError(f"branch point {bp['id']!r}: the answer key's response_index is missing or out of range")
    if script_responses[index].get("dimension") != bp.get("dimension"):
        raise BranchError(f"branch point {bp['id']!r}: the response it maps to is on another dimension")
    return index


def apply_to_card(scenario_path: Path, card: dict, key: dict, choices) -> dict:
    """A copy of the scenario with each chosen option's statement and response type in place of the main
    path's challenge response (dimension and topic stay). `covers` is removed."""
    branches = load_branches(scenario_path)
    checked = check_choices(branches, choices)
    out = copy.deepcopy(card)
    responses = out["leader_script"]["challenge_responses"]
    for bp, option in checked:
        chosen = bp.get("responses", {}).get(option)
        if not isinstance(chosen, dict) or not isinstance(chosen.get("statement"), str):
            raise BranchError(f"branch point {bp['id']!r} has no statement for {option!r}")
        slot = responses[response_slot(bp, key, responses)]
        slot["statement"], slot["response"] = chosen["statement"], RESPONSE_TYPE[option]
        slot.pop("covers", None)
    return out


def derived_key(scenario_path: Path, main_key: dict, choices) -> dict:
    """The expected results for a fork of a demo scenario, from the main answer key and the choices.

    - expected_scores: the main key's, unchanged (the fork happens after the initial score).
    - expected_after scores: the main key's, with each chosen option's `scores_changed` applied in the
      order taken. An option that has `result_if_scope_narrowed` (demo 4's rollout branch) was recorded
      twice: once on the main scope and once after an earlier revise narrowed the scope. Applying the
      earlier revise's scores_changed first gives the narrowed scores, so nothing special is done to the
      scores; the narrowed result recorded in branches.json is used as a cross-check when it applies
      (see "checked_against"), and the order of the two choices does not change the scores.
    - both verdicts are recomputed with rules.verdict.
    - planted: the main key's, unchanged.
    The result carries "derived" with its provenance."""
    branches = load_branches(scenario_path)
    checked = check_choices(branches, choices)
    if not checked:
        raise BranchError("a derived key needs at least one branch choice")
    scores = dict(main_key["expected_after"]["scores"])
    steps = []
    for n, (bp, option) in enumerate(checked):
        chosen = bp["responses"][option]
        changed = chosen["scores_changed"]
        unknown = [d for d in changed if d not in DIMENSIONS]
        if unknown:
            raise BranchError(f"branch point {bp['id']!r} changes unknown dimensions: {unknown}")
        scores.update(changed)
        earlier_revise = n > 0 and any(o == "revise" for _, o in checked[:n])
        narrowed = "result_if_scope_narrowed" in chosen and earlier_revise
        step = {"branch_point": bp["id"], "option": option, "scores_changed": dict(changed),
                "scope_narrowed_by_earlier_revise": narrowed}
        recorded = chosen["result_if_scope_narrowed"] if narrowed and n == 1 else (chosen["result"] if n == 0 else None)
        if recorded is not None:
            got = verdict(scores)
            if got["verdict"] != recorded["verdict"] or got["weighted_score"] != recorded["weighted_score"]:
                raise BranchError(f"branches.json records {recorded['verdict']} ({recorded['weighted_score']}) for "
                                  f"{bp['id']}~{option}, but the scores give {got['verdict']} ({got['weighted_score']})")
            step["checked_against"] = "result_if_scope_narrowed" if narrowed else "result"
        steps.append(step)
    key = copy.deepcopy(main_key)
    key["expected_verdict"] = verdict(main_key["expected_scores"])["verdict"]
    key["expected_after"] = {"scores": scores, "verdict": verdict(scores)["verdict"]}
    key["derived"] = {"from": "answer_key.json plus branch choices", "label": label_for((bp["id"], o) for bp, o in checked),
                      "choices": [{"branch_point": bp["id"], "option": o} for bp, o in checked], "steps": steps}
    return key
