"""Quote matching shared by the MCP server and the graders.

A quote counts only if its words appear, whole and in order, inside a single
thing the leader said. Case, curly quotes, spacing and most punctuation are ignored.
"""

import re

MIN_QUOTE_WORDS = 3


def norm(text: str) -> str:
    """Lowercase, unify quote marks and collapse whitespace and punctuation."""
    text = text.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.findall(r"[a-z0-9$%'.,]+", text)).strip(" .,")


def is_grounded(quote: str, leader_turns: list[str]) -> bool:
    """True if the quote has enough words and appears within one leader turn on word boundaries."""
    words = norm(quote)
    if len(words.split()) < MIN_QUOTE_WORDS:
        return False
    return any(f" {words} " in f" {norm(t)} " for t in leader_turns)
