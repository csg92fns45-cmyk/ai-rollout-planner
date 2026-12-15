"""Regression test for the Dec 15 dev reruns (demo-03, held-out v3 card 37): a mandate-only reason caps value at 2."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE = "only reason the leader gives"


def test_the_interviewer_and_rubric_say_a_mandate_only_reason_caps_value_at_2():
    for path in ("skills/rollout-rubric/rubric.md", "skills/rollout-rubric/scoring.md",
                 ".claude/agents/rollout-interviewer.md"):
        text = (ROOT / path).read_text()
        assert RULE in text and "2 at most" in text and "saving is sized" in text, path
