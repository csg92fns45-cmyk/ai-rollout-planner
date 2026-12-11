"""The committed agent files must match what scripts/build_agents.py builds from the rubric skill.
If this fails, run `python3 scripts/build_agents.py` and commit the result: a stale interviewer
would be tested against an older rubric, and the server's code fingerprint would refuse it."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_agents  # noqa: E402


def test_interviewer_agent_is_current():
    on_disk = (build_agents.AGENTS / "rollout-interviewer.md").read_text(encoding="utf-8")
    assert on_disk == build_agents.INTERVIEWER, "run python3 scripts/build_agents.py and commit"


def test_leader_agent_is_current():
    on_disk = (build_agents.AGENTS / "rollout-leader.md").read_text(encoding="utf-8")
    assert on_disk == build_agents.LEADER, "run python3 scripts/build_agents.py and commit"
