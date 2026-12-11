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


def test_leader_keeps_the_yes_or_no_rule():
    """Regression: in a demo run, two leaders turned a scripted survey finding into "They asked for it."
    The rule against answering yes-or-no questions the script doesn't answer must stay in the leader's
    instructions, with its guard against holding back facts the script does state."""
    text = (ROOT / ".claude" / "agents" / "rollout-leader.md").read_text(encoding="utf-8")
    assert "Don't answer a yes-or-no question your script doesn't answer." in text
    assert "leave the conclusion to the interviewer" in text
    assert "never hold back a fact the question targets" in text
