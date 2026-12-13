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


def test_leader_confirms_the_status_of_the_answer_it_gave():
    """Regression (v3 blocker 4): the leader confirmed "fixed" from its script's response type even after
    saying "I'd have to check". The confirmation must record what it actually answered."""
    text = (ROOT / ".claude" / "agents" / "rollout-leader.md").read_text(encoding="utf-8")
    assert "the status that matches the answer you actually gave to that challenge" in text
    assert '"fixed" only if your answer gave the whole fix' in text
    assert "would have to check, or can't do it yet" in text
    assert "choose the status that does; if your answer was mixed, choose the less favourable status." in text
    assert "the confirmation records what you answered" in text
    assert "matches your script's response type" not in text
