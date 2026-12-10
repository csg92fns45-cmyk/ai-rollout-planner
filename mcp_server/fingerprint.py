"""A fingerprint of the code and instructions that shape a run.

Covers the engine, the shared scenario libraries, the rubric skill and the eval agents
(the scenario card itself is fingerprinted separately, per session). Each process
computes it when it starts; comparing that to the files on disk tells a server still
running code from before a change apart from the current code.
"""

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ("mcp_server/**/*.py", "scenarios/library/*.json", "skills/rollout-rubric/**/*", ".claude/agents/rollout-*.md")


def compute() -> str:
    """SHA-256 over the relevant files' paths and contents, in a fixed order."""
    h = hashlib.sha256()
    try:
        for pattern in PARTS:
            for path in sorted(p for p in ROOT.glob(pattern) if p.is_file() and "__pycache__" not in p.parts):
                h.update(str(path.relative_to(ROOT)).encode() + b"\0" + path.read_bytes() + b"\0")
    except OSError as exc:
        raise RuntimeError(f"couldn't fingerprint the code: {exc}") from exc
    return h.hexdigest()


def file_hash(path: Path) -> str:
    """SHA-256 of one file, used for the scenario card a session runs."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


AT_START = compute()
