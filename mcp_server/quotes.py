"""Quote matching shared by the MCP server and the graders.

A quote counts only if its words appear, whole and in order, inside a single
thing the leader said. Case, curly quotes, spacing and most punctuation are ignored.
A quote that drops a negation just before it doesn't count: "approved using client data"
is not in "Legal has not approved using client data".
"""

import re

MIN_QUOTE_WORDS = 3
NEGATIONS = {"not", "no", "never", "without", "nobody", "none", "nothing", "neither", "nor", "cannot",
             "can't", "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't", "hasn't", "haven't",
             "hadn't", "won't", "wouldn't", "shouldn't", "couldn't", "mustn't", "n't", "cant", "dont", "doesnt",
             "didnt", "isnt", "arent", "wasnt", "werent", "hasnt", "havent", "hadnt", "wont", "lack", "lacks",
             "lacking", "unable", "fail", "fails", "failed", "hardly", "barely", "unapproved", "unconfirmed"}


def norm(text: str) -> str:
    """Lowercase, unify quote marks, and keep only words: punctuation inside a word or number stays
    ("it's", "4.4", "14,000"); punctuation around a word goes, so a quote that stops before a
    comma or period still matches."""
    text = text.lower()
    for mark in ("’", "‘", "ʼ", "′", "`", "´"):
        text = text.replace(mark, "'")
    text = text.replace("“", '"').replace("”", '"')
    return " ".join(re.findall(r"[a-z0-9$%]+(?:[.,'][a-z0-9$%]+)*", text))


def _clauses(text: str) -> list[tuple[int, int]]:
    """(start, end) word positions of each clause: split at sentence ends and at commas, colons and
    semicolons, so "No, we track it weekly" starts a fresh clause at "we"."""
    spans, n = [], 0
    for clause in re.split(r"[.!?;:,]+(?:\s+|$)", text):
        k = len(norm(clause).split())
        spans.append((n, n + k))
        n += k
    return spans


def _negated(turn: list[str], spans: list[tuple[int, int]], i: int) -> bool:
    """True if a negation comes earlier in the clause where position i is: in "we don't have a rollback
    plan", "a rollback plan" is negated."""
    start = next((a for a, b in spans if a <= i < b), i)
    return bool(NEGATIONS & set(turn[start:i]))


def _found(words: list[str], text: str) -> bool:
    """True if words appear in the turn, whole and in order, at a place no earlier negation in its clause
    turns around."""
    turn, spans = norm(text).split(), _clauses(text)
    n = len(words)
    return any(turn[i:i + n] == words and not _negated(turn, spans, i) for i in range(len(turn) - n + 1))


def appears(quote: str, leader_turns: list[str]) -> bool:
    """Plain matching, negations ignored: for checks that ask where a quote was lifted from."""
    words = norm(quote)
    return any(f" {words} " in f" {norm(t)} " for t in leader_turns)


def is_grounded(quote: str, leader_turns: list[str]) -> bool:
    """True if the quote has enough words and appears within one leader turn on word boundaries, with no
    negation earlier in its clause."""
    words = norm(quote).split()
    if len(words) < MIN_QUOTE_WORDS:
        return False
    return any(_found(words, t) for t in leader_turns)
