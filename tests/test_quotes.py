"""Quote grounding, shared by the server and the graders."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from quotes import is_grounded  # noqa: E402


@pytest.mark.parametrize("quote", ["approved using client data", "has reviewed them", "approved by risk"])
def test_a_quote_that_drops_a_negation_is_not_grounded(quote):
    """Regression (external review, Dec 11): "approved using client data" grounded a 5 when the leader
    said "Legal has NOT approved using client data"."""
    turns = ["Legal has NOT approved using client data, and nobody has reviewed them.",
             "It has not yet been approved by risk."]
    assert not is_grounded(quote, turns)


def test_a_quote_that_keeps_the_negation_or_follows_an_unrelated_one_is_grounded():
    turns = ["Legal has not approved using client data.", "I don't know, we have approval from legal."]
    assert is_grounded("has not approved using", turns)
    assert is_grounded("we have approval from legal", turns)


def test_a_negation_ending_the_sentence_before_doesnt_count():
    turn = ["Details could end up where they shouldn't. The tool keeps no copy of a recording."]
    assert is_grounded("The tool keeps no copy", turn)


def test_a_quote_can_still_span_two_sentences():
    assert is_grounded("by Friday. Then we widen", ["It ships by Friday. Then we widen to all teams."])


@pytest.mark.parametrize("turn, quote, ok", [
    ("We don't have a rollback plan.", "a rollback plan", False),
    ("We do not have approved vendor contracts.", "approved vendor contracts", False),
    ("No one has approved it yet.", "has approved it", False),
    ("Legal hasn’t approved using client data.", "approved using client data", False),
    ("No, we track it weekly with the CFO.", "we track it weekly", True),
    ("We don't track churn. Usage is reviewed weekly by the team.", "Usage is reviewed weekly", True),
    ("We don't have a rollback plan.", "don't have a rollback plan", True),
])
def test_a_negation_earlier_in_the_clause_turns_a_quote_around(turn, quote, ok):
    """Regression (security review, Dec 11): the first negation check looked one word back only."""
    assert is_grounded(quote, [turn]) is ok
