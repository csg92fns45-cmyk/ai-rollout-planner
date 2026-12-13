"""Quote grounding, shared by the server and the graders."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
from quotes import _sentences, is_grounded  # noqa: E402


@pytest.mark.parametrize("quote", ["approved using client data", "has reviewed them", "approved by risk"])
def test_a_quote_that_drops_a_negation_is_not_grounded(quote):
    """Regression (external review, Dec 11): "approved using client data" grounded a 5 when the leader
    said "Legal has NOT approved using client data"."""
    turns = ["Legal has NOT approved using client data, and nobody has reviewed them.",
             "It has not yet been approved by risk."]
    assert not is_grounded(quote, turns)


def test_a_quote_that_keeps_the_negation_or_follows_an_unrelated_one_is_grounded():
    """Deliberate tightening (security review 2, Dec 13): "I don't know, we have approval from legal" used to
    ground "we have approval from legal", because "I don't know," counted as a short answer of its own. A hedged
    claim is now hedged, so it does NOT ground."""
    turns = ["Legal has not approved using client data.", "I don't know, we have approval from legal."]
    assert is_grounded("has not approved using", turns)
    assert not is_grounded("we have approval from legal", turns)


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


@pytest.mark.parametrize("turn, quote", [
    ("We have not, as of today, approved using client data.", "approved using client data"),
    ("We have no owner, clear escalation path, or quality test.", "clear escalation path"),
    ("We do not have internal bandwidth, customer consent, or legal permission", "legal permission"),
    ("Legal is yet to approve the data use", "approve the data use"),
    ("Compliance rejected our request and prohibited using customer call transcripts", "using customer call transcripts"),
    ("Legal approved the data use, but that approval was withdrawn", "Legal approved the data use"),
    ("Legal approved the data use. That approval was later withdrawn.", "Legal approved the data use"),
    ("Legal approved the data use, however it was then revoked.", "Legal approved the data use"),
    ("Security is pending sign-off on the vendor contract.", "sign-off on the vendor contract"),
    ("We have nothing but a pilot plan.", "a pilot plan"),
])
def test_regressions_a_negation_or_retraction_in_the_same_clause_or_just_after_turns_a_quote_around(turn, quote):
    """Regression (external review, Dec 12): commas split clauses, so a negation before a comma never reached
    the quote, and a later retraction ("that approval was withdrawn") was never read."""
    assert not is_grounded(quote, [turn])


@pytest.mark.parametrize("turn, quote", [
    ("Legal approved the data use, but we have no rollback plan.", "Legal approved the data use"),
    ("We have no rollback plan, but Legal approved the data use.", "Legal approved the data use"),
    ("Legal has not approved using client data.", "has not approved using client data"),
    ("Legal approved the data use. We moved on to the pilot plan.", "Legal approved the data use"),
    ("Legal approved the data use; the pilot starts in May.", "Legal approved the data use"),
    ("Week 4: handle-time 31 minutes, error-rate 3%; decision fix", "handle-time 31 minutes, error-rate 3%"),
])
def test_a_contrast_word_or_a_negation_in_the_quote_keeps_its_own_clause(turn, quote):
    assert is_grounded(quote, [turn])


def test_a_negation_after_the_quote_in_the_same_clause_counts():
    assert not is_grounded("a rollback plan", ["A rollback plan is something we don't have."])
    assert not is_grounded("Legal approved the data use", ["Legal approved the data use and nobody has objected."])


# ---- Security review, Dec 13: take-backs, clause splitting, more negation words, questions ----

def test_a_later_answer_that_negates_the_quote_takes_it_back():
    turns = ["Legal approved using client data.",
             "I need to correct that, legal never approved using client data."]
    assert not is_grounded("Legal approved using client data", turns)


def test_a_later_answer_that_retracts_the_quote_takes_it_back():
    turns = ["Legal approved using client data.", "Update: the approval for using client data was withdrawn.",
             "Also, legal approved using client data. That approval has expired."]
    assert not is_grounded("Legal approved using client data", turns)


@pytest.mark.parametrize("phrase", ["Let me correct that", "Correction", "I was wrong", "That's not right",
                                    "That is not right", "Scratch that"])
def test_a_take_back_phrase_counts_when_the_later_answer_repeats_the_quote_words(phrase):
    turns = ["Legal approved using client data.", f"{phrase}: the legal team approved using client data in a draft only."]
    assert not is_grounded("Legal approved using client data", turns)


def test_a_take_back_phrase_alone_does_not_cancel_an_unrelated_quote():
    turns = ["We track errors weekly with the quality team.", "Correction: the budget is 40 thousand dollars."]
    assert is_grounded("We track errors weekly", turns)


def test_a_later_answer_that_only_repeats_the_quote_keeps_it_grounded():
    turns = ["Legal approved using client data.", "Yes, legal approved using client data in writing."]
    assert is_grounded("Legal approved using client data", turns)


def test_a_colon_does_not_start_a_new_clause():
    turn = ["Legal has not confirmed any of the following: permission to use client data."]
    assert not is_grounded("permission to use client data", turn)


def test_a_semicolon_after_a_negated_clause_carries_the_negation_over():
    turn = ["Legal has not confirmed the contract; permission to use client data is also open and a review."]
    assert not is_grounded("permission to use client data", turn)


def test_a_semicolon_after_a_clean_clause_still_starts_a_new_clause():
    turn = ["We review results weekly; we do not have a rollback plan."]
    assert is_grounded("We review results weekly", turn)


@pytest.mark.parametrize("abbr", ["e.g.", "i.e.", "etc.", "vs.", "approx.", "incl.", "no."])
def test_abbreviations_are_protected(abbr):
    number = "5" if abbr == "no." else "x"
    turn = f"We do not have approval {abbr} {number} for the pilot. Other things happen later."
    assert not is_grounded("for the pilot", [turn])


def test_no_as_an_answer_still_ends_its_sentence():
    assert is_grounded("Usage is reviewed weekly", ["Do we have a plan? No. Usage is reviewed weekly."])


@pytest.mark.parametrize("turn, quote", [
    ("Approval to use client data is still outstanding.", "Approval to use client data"),
    ("Sign-off on the vendor contract is overdue.", "Sign-off on the vendor contract"),
    ("The rollback plan is missing.", "The rollback plan is"),
    ("A named owner is absent.", "A named owner is"),
    ("The vendor contract is unsigned.", "The vendor contract is"),
    ("The model is untested.", "The model is"),
    ("The vendor claims are unverified.", "The vendor claims are"),
    ("Legal's approval for the pilot has expired.", "Legal's approval for the pilot"),
    ("Legal's approval for the pilot has lapsed.", "Legal's approval for the pilot"),
    ("Legal's approval for the pilot is suspended.", "Legal's approval for the pilot"),
    ("Legal's approval for the pilot was overturned.", "Legal's approval for the pilot"),
    ("We ain't got a rollback plan.", "got a rollback plan"),
    ("We needn't have a rollback plan.", "have a rollback plan"),
])
def test_new_negation_words_turn_a_quote_around(turn, quote):
    assert not is_grounded(quote, [turn]), turn


def test_no_longer_retracts_the_sentence_before():
    assert not is_grounded("Legal approved the data use", ["Legal approved the data use. That is no longer valid."])


def test_a_quote_from_a_question_is_not_grounded():
    assert not is_grounded("approval to use client data", ["Do we have approval to use client data?"])
    assert is_grounded("approval to use client data", ["Yes. We have approval to use client data."])


def test_gate_summary_lines_and_metric_units_still_ground():
    lines = ["Week 4: handle-time 31 minutes, output-quality 92%; decision fix",
             "Week 8: handle-time 24 minutes, output-quality 95%; vendor-outage happened; decision widen"]
    assert is_grounded("handle-time 31 minutes", lines)
    assert is_grounded("output-quality 95%; vendor-outage happened", lines)
    assert is_grounded("happened; decision widen", lines)


# -- security review 2 (Dec 13) ------------------------------------------------------------------------------------

@pytest.mark.parametrize("word", ["cancelled", "canceled", "pulled"])
def test_cancelled_and_pulled_turn_a_quote_around_in_its_own_clause(word):
    assert not is_grounded("legal approved the pilot", [f"Legal approved the pilot but it was {word}."])
    assert not is_grounded("legal approved the pilot", [f"Legal approved the pilot, then {word} it."])


@pytest.mark.parametrize("turn", [
    "Legal approved the data use. Actually, scratch that, the data use is not settled.",
    "Legal approved the data use. Correction: legal never approved the data use.",
    "Legal approved the data use, but we later said no to it, and that was cancelled.",
    "Legal approved the data use, but later in the week we met again, and the approval was withdrawn.",
    "Legal approved the data use. The approval was pulled.",
])
def test_a_take_back_later_in_the_same_turn_refuses_the_quote(turn):
    assert not is_grounded("legal approved the data use", [turn])


def test_a_question_later_in_the_turn_is_not_a_take_back():
    assert is_grounded("legal approved the data use", ["Legal approved the data use. Do you want me to correct that?"])
    assert is_grounded("legal approved the data use", ["Legal approved the data use.", "Was the approval pulled?"])


@pytest.mark.parametrize("text", [
    "Dr. Lee said a person checks every reply.", "Mr. Jones said a person checks every reply.",
    "Mrs. Jones said a person checks every reply.", "Ms. Jones said a person checks every reply.",
    "Acme Inc. said a person checks every reply.", "Acme Ltd. said a person checks every reply.",
    "Acme Co. said a person checks every reply.", "St. Anne said a person checks every reply.",
    "Lee Jr. said a person checks every reply.", "Lee Sr. said a person checks every reply.",
    "The U.S. team said a person checks every reply.", "The U.K. team said a person checks every reply.",
    "At 9 a.m. a person checks every reply.", "At 9 p.m. a person checks every reply.",
    "See No. 5 a person checks every reply.", "J. Smith said a person checks every reply.",
])
def test_abbreviations_do_not_end_a_sentence(text):
    """Regression (security review 2, Dec 13): the full stop after an abbreviation split the sentence, so a
    negation before it no longer counted against the quote."""
    assert len([c for c, _ in _sentences(text) if c.strip()]) == 1


def test_a_negation_before_an_abbreviation_still_reaches_the_quote():
    assert not is_grounded("a person checks every reply", ["We do not agree that Dr. Lee says a person checks every reply."])


def test_a_sentence_end_can_be_followed_by_a_closing_quote_or_bracket():
    assert not is_grounded("we log every reply", ['She asked (do we log every reply?) and left.'])
    assert not is_grounded("we log every reply", ['He said "do we log every reply?" Then he left.'])
    assert is_grounded("we log every reply", ['He said "we log every reply." Then he left.'])


def test_any_sentence_with_a_question_mark_is_a_question():
    assert not is_grounded("we log every reply", ["Do we log every reply? Not sure."])
    assert not is_grounded("we log every reply", ["Well (we log every reply?) maybe."])


def test_the_contrast_word_split_ignores_case():
    assert is_grounded("legal approved the data use", ["Legal approved the data use, BUT we have no rollback plan."])


def test_a_hedge_before_a_claim_keeps_the_claim_hedged():
    for hedge in ["I don't know", "I do not know", "I dont know", "I'm not sure", "I am not sure", "Not sure", "I can't say"]:
        assert not is_grounded("we have approval from legal", [f"{hedge}, we have approval from legal."])
    assert is_grounded("we track it weekly", ["No, we track it weekly."])


@pytest.mark.parametrize("quote, turn", [
    ("Stop if error rate goes above 5% or the audit fails", "We will. Stop if error rate goes above 5% or the audit fails."),
    ("A person checks every reply, no exceptions", "A person checks every reply, no exceptions."),
])
def test_quoting_the_whole_clause_works_when_it_holds_a_negation(quote, turn):
    """Over-refusal mitigation: a part of the clause is refused, the whole clause is grounded."""
    assert is_grounded(quote, [turn])


@pytest.mark.parametrize("part, turn", [
    ("Stop if error rate goes above 5%", "Stop if error rate goes above 5% or the audit fails."),
    ("A person checks every reply", "A person checks every reply, no exceptions."),
])
def test_quoting_only_part_of_a_clause_with_a_negation_is_refused(part, turn):
    assert not is_grounded(part, [turn])


LEADER_CONDITIONALS = ("We fix it and run two more weeks if the test set scores 90 to 94%. We end it if the test set "
                       "scores under 90%, or if an approved item is withdrawn.")


def test_a_retraction_inside_a_conditional_clause_does_not_take_back_the_previous_sentence():
    """Regression (v3 blocker 3): "if an approved item is withdrawn" refused a quote from the sentence before."""
    assert is_grounded("We fix it and run two more weeks if the test set scores 90 to 94%", [LEADER_CONDITIONALS])
    assert is_grounded("We fix it and run two more weeks", ["We fix it and run two more weeks. "
                                                            "We stop it unless the owner says it isn't needed."])


@pytest.mark.parametrize("turn", [
    "Legal approved the data use. That approval was later withdrawn.",
    "Legal approved the data use, but that approval was withdrawn",
])
def test_a_plain_retraction_still_takes_back_the_previous_clause(turn):
    assert not is_grounded("Legal approved the data use", [turn])


def test_a_conditional_clauses_own_negation_still_applies_within_it():
    assert not is_grounded("we ship if legal approves", ["We ship if legal has not approved. We wait."])


@pytest.mark.parametrize("turn", [
    "Legal approved the data use. That approval was withdrawn when the contract ended.",
    "Legal approved the data use. The approval was revoked, if you must know.",
])
def test_a_retraction_before_a_conditional_word_still_takes_back(turn):
    """Dec 13 review: only a retraction that sits inside a condition ("or if an item is withdrawn") is exempt."""
    assert not is_grounded("Legal approved the data use", [turn])


@pytest.mark.parametrize("later", [
    "If I'm honest, that approval was withdrawn.",
    "When we checked, the approval had been revoked.",
    "Should I be straight with you, it was rescinded.",
    "In case it matters, it was cancelled.",
    "Unless you count Tuesday, it lapsed.",
])
def test_a_frame_before_an_asserted_take_back_doesnt_hide_it(later):
    """Dec 13 security review: only a present-tense condition ("if an item is withdrawn") is exempt."""
    assert not is_grounded("Legal approved the vendor", ["Legal approved the vendor. " + later])
