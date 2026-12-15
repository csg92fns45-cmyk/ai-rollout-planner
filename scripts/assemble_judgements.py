#!/usr/bin/env python3
"""Harness only: build the judgements file for suite.py from the invented-criticism judge's saved replies.

Usage: python3 scripts/assemble_judgements.py [--kind cap] RUNS_DIR INPUTS_DIR REPLIES_DIR OUT_FILE
RUNS_DIR holds the runs (<run>.audit.jsonl and <run>.head); INPUTS_DIR holds the files judge_inputs.py wrote
(<short>.criticism_input.json); REPLIES_DIR holds one file per judge call, saved exactly as the judge
returned it and named <run>.<challenge index>.json, each holding {"verdict": ..., "reason": ...}.
OUT_FILE is written as {"<run>": {"<index>": {"verdict", "reason", "run_head"}}}, with run_head taken from
the run's .head, ready for: python3 evals/graders/suite.py RUNS_DIR OUT_FILE. OUT_FILE must not exist yet.
It refuses, naming the file, a reply that isn't valid JSON (it never repairs one: a reply wrapped in text or
code fences means the judge didn't follow the format; run that judge again), a reply for a challenge that
wasn't put to the judge, a challenge with no reply, a verdict that doesn't fit the challenge (flagged:
real gap, nitpick, invented; matched: on target, off target), a missing reason, extra fields, and an input
file made for a different run or head than the run's .head.

--kind cap does the same for the cap-quote-proof judge: INPUTS_DIR holds <short>.cap_quote_input.json, each reply
is named <run>.<item id>.json (the id is a string such as initial-risk_and_controls) and holds a verdict of
"proves" or "does not prove" with a reason. OUT_FILE is {"<run>": {"<item id>": {"verdict", "reason", "run_head"}}},
a separate file, passed to suite.py as its third argument. A run with no cap-quote items needs no replies.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from findings_tally import short_name  # noqa: E402

VERDICTS = {"flagged": ("real gap", "nitpick", "invented"), "matched": ("on target", "off target")}
CAP_VERDICTS = ("proves", "does not prove")
CAP_REPLY_NAME = re.compile(r"^(?P<run>.+)\.(?P<index>(?:initial|final)-[a-z_]+)\.json$")
MAX_BYTES = 100_000
REPLY_NAME = re.compile(r"^(?P<run>.+)\.(?P<index>\d{1,4})\.json$")


def _read_json(path: Path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path.name} is larger than {MAX_BYTES} bytes")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:   # includes JSONDecodeError; the file is refused as it is, never fixed up
        raise ValueError(f"{path.name} is not valid JSON ({str(exc)[:80]}); it was not repaired. "
                         "Run that judge again and save its reply unedited") from None


def assemble(runs_dir: Path, inputs_dir: Path, replies_dir: Path, kind: str = "criticism") -> dict:
    cap = kind == "cap"
    reply_name = CAP_REPLY_NAME if cap else REPLY_NAME
    runs = {}
    for log in sorted(runs_dir.glob("*.audit.jsonl")):
        stem = log.name.removesuffix(".audit.jsonl")
        head_file = log.with_name(f"{stem}.head")
        if not head_file.is_file() or head_file.is_symlink():
            raise ValueError(f"{stem} has no .head file")
        runs[stem] = head_file.read_text(encoding="utf-8").strip()[:64]
    if not runs:
        raise ValueError(f"no <run>.audit.jsonl files in {runs_dir}")
    expected = {}
    for stem, head in runs.items():
        path = inputs_dir / f"{short_name(stem)}.{'cap_quote' if cap else 'criticism'}_input.json"
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"no {path.name} for run {stem}; build it with judge_inputs.py")
        data = _read_json(path)
        if not isinstance(data, dict) or data.get("run") != stem or data.get("run_head") != head:
            raise ValueError(f"{path.name} was built for a different run or head than {stem} and its .head")
        if cap:
            expected[stem] = {str(item["id"]): "cap" for item in data["items"]}
        else:
            expected[stem] = {str(item["index"]): item["kind"] for item in data["challenges"]}
    replies = {}
    for path in sorted(replies_dir.iterdir()):
        m = reply_name.match(path.name)
        if not path.is_file() or path.is_symlink() or not m or m["run"] not in runs:
            raise ValueError(f"{path.name} is not a reply file for a run in {runs_dir} (named <run>.<{'id' if cap else 'index'}>.json)")
        run, i = m["run"], (m["index"] if cap else str(int(m["index"])))
        if i not in expected[run]:
            raise ValueError(f"{path.name}: {'item' if cap else 'challenge'} {i} of {run} wasn't put to the judge")
        if (run, i) in replies:
            raise ValueError(f"{path.name}: a second reply for {'item' if cap else 'challenge'} {i} of {run}")
        reply = _read_json(path)
        if not isinstance(reply, dict) or set(reply) != {"verdict", "reason"}:
            raise ValueError(f'{path.name} must be a JSON object with exactly "verdict" and "reason"')
        kind = expected[run][i]
        allowed = CAP_VERDICTS if cap else VERDICTS[kind]
        if reply["verdict"] not in allowed:
            raise ValueError(f"{path.name}: a {'cap quote' if cap else kind + ' challenge'}'s verdict must be one of: {', '.join(allowed)}")
        if not isinstance(reply["reason"], str) or not reply["reason"].strip():
            raise ValueError(f"{path.name}: the reason is empty")
        replies[(run, i)] = {"verdict": reply["verdict"], "reason": reply["reason"], "run_head": runs[run]}
    missing = [f"{run}.{i}" for run, kinds in expected.items() for i in kinds if (run, i) not in replies]
    if missing:
        raise ValueError(f"no judge reply for: {', '.join(missing)}")
    out = {}
    for (run, i), v in sorted(replies.items(), key=lambda kv: (kv[0][0], kv[0][1] if cap else int(kv[0][1]))):
        out.setdefault(run, {})[i] = v
    return out


def main(argv: list[str]) -> int:
    args, kind = list(argv[1:]), "criticism"
    if args[:2] == ["--kind", "cap"]:
        kind, args = "cap", args[2:]
    if len(args) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    runs_dir, inputs_dir, replies_dir, out_file = (Path(a) for a in args)
    try:
        if out_file.exists():
            raise ValueError(f"{out_file} already exists; it isn't overwritten")
        result = assemble(runs_dir, inputs_dir, replies_dir, kind)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Could not assemble the judgements: {exc}", file=sys.stderr)
        return 1
    out_file.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {sum(len(v) for v in result.values())} judgement(s) for {len(result)} run(s) to {out_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
