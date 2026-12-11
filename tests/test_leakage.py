"""The leakage check: a held-out card must share no wording with what the interviewer reads."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import leakage_check  # noqa: E402


def test_a_card_repeating_rubric_wording_is_reported_and_a_fresh_one_is_not():
    reads = "\n".join(p.read_text() for p in leakage_check.INTERVIEWER_READS if p.is_file())
    leaky = {"leader_script": {"facts": [{"statement": "Agents approve every draft before it's sent."}]}}
    fresh = {"leader_script": {"facts": [{"statement": "Dispatchers in Tarrow County log each call by radio code."}]}}
    assert leakage_check.overlaps(leaky, reads, 5)
    assert not leakage_check.overlaps(fresh, reads, 5)


def test_no_card_specific_patch_is_left_in_the_interviewers_prompt():
    """Regression (external review, Dec 11): fixes for single cards ("no Madrid") had crept into the
    interviewer's instructions, teaching it the test."""
    text = (ROOT / ".claude" / "agents" / "rollout-interviewer.md").read_text()
    for phrase in ("Madrid", "campaigns that haven't launched", "content nobody has checked", "then decide", "then see"):
        assert phrase not in text
