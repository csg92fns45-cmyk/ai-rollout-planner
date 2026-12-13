"""Quote matching shared by the MCP server and the graders.

A quote counts only if its words appear, whole and in order, inside a single
thing the leader said. Case, curly quotes, spacing and most punctuation are ignored.
A quote that drops a negation in its clause doesn't count: "approved using client data"
is not in "Legal has not approved using client data" or "We have not, as of today, approved using client data".
A retraction word inside an "if ..." clause doesn't take back the clause before it. Nor does one the leader took back ("Legal approved it, but that approval was withdrawn"), in the same answer
or in a later one ("I need to correct that, legal never approved it"). A quote from a question isn't grounded.
"""

import re

MIN_QUOTE_WORDS = 3
NEGATIONS = {"not", "no", "never", "without", "nobody", "none", "nothing", "neither", "nor", "cannot",
             "can't", "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't", "hasn't", "haven't",
             "hadn't", "won't", "wouldn't", "shouldn't", "couldn't", "mustn't", "n't", "cant", "dont", "doesnt",
             "didnt", "isnt", "arent", "wasnt", "werent", "hasnt", "havent", "hadnt", "wont", "lack", "lacks",
             "lacking", "unable", "fail", "fails", "failed", "hardly", "barely", "unapproved", "unconfirmed",
             "refused", "refuses", "rejected", "rejects", "prohibited", "prohibits", "denied", "denies", "banned",
             "forbade", "forbidden", "declined", "declines", "withdrawn", "withdrew", "revoked", "rescinded",
             "retracted", "reversed", "blocked", "pending", "awaiting", "expired", "lapsed", "suspended",
             "overturned", "outstanding", "overdue", "missing", "absent", "unsigned", "untested", "unverified",
             "ain't", "needn't", "expired", "lapsed", "suspended", "overturned", "cancelled", "canceled", "pulled"}
NEGATION_PHRASES = (("yet", "to"),)   # "Legal is yet to approve it"
# Words that take back something said just before: "Legal approved it. That approval was later withdrawn."
RETRACTIONS = {"withdrawn", "withdrew", "revoked", "rescinded", "retracted", "reversed", "cancelled", "canceled",
               "pulled", "expired", "lapsed", "suspended", "overturned"}
RETRACTION_PHRASES = (("no", "longer"),)
# Phrases a leader uses in a LATER answer to take back an earlier one. Only count when that answer also repeats
# at least two neighbouring content words of the quote.
TAKE_BACK_PHRASES = ("correct that", "correction", "i was wrong", "that's not right", "that is not right",
                     "scratch that")
# A clause that sets a condition ("if an approved item is withdrawn") says what happens then, not that the
# earlier clause or sentence is taken back.
CONDITIONALS = {"if", "unless", "should"}
CONDITIONAL_PHRASES = (("in", "case"),)
_STOP = {"the", "a", "an", "of", "to", "and", "or", "in", "on", "for", "with", "by", "is", "are", "was", "were",
         "be", "been", "it", "its", "that", "this", "we", "our", "i", "you", "has", "have", "had", "do", "does",
         "did", "at", "as", "from", "they", "their", "he", "she", "them", "my", "your"}

# A clause ends at a sentence end (. ! ?), at a semicolon when nothing before it in the clause is negated (a
# negation carries over a semicolon; a colon introduces what follows, so it never ends a clause), or where a contrast word starts a new one (", but ...",
# "however", "although", "though"). "yet" is not a split: "not yet approved" is one clause. "but" right after
# "nothing", "none" or "nobody" doesn't split ("nothing but a plan").
_SENTENCE_END = re.compile(r"([.!?]++[\"'\u201d\u2019)\]]*)(?:\s++|$)")
_SEMICOLON = re.compile(r";++(?:\s++|$)")
# A full stop after one of these doesn't end a sentence ("e.g. a pilot", "no. 5", "Dr. Lee", "J. Smith").
_ABBREVIATION = re.compile(r"\b(?:e\.g|i\.e|etc|vs|approx|incl|dr|mr|mrs|ms|inc|ltd|co|st|jr|sr|u\.s|u\.k|a\.m|p\.m)\."
                           r"|\bno\.(?=\s*(?:#\s*)?\d)", re.I)
_INITIAL = re.compile(r"\b[A-Z]\.(?=\s+[A-Z])")   # one capital letter and a full stop, then a capitalised word
_CLAUSE_END = re.compile(r"(?<!\bnothing)(?<!\bnone)(?<!\bnobody)(?<!\s),?\s++(?=but\b)"
                         r"|(?<!\s),?\s++(?=(?:however|although|though)\b)", re.I)
# A short answer at the start of a sentence is a clause of its own: "No, we track it weekly".
_LEADING_ANSWER = re.compile(r"^\s*(?:no|not|yes|yeah|nope)\s*,\s*", re.I)


def norm(text: str) -> str:
    """Lowercase, unify quote marks, and keep only words: punctuation inside a word or number stays
    ("it's", "4.4", "14,000"); punctuation around a word goes, so a quote that stops before a
    comma or period still matches."""
    text = text.lower()
    for mark in ("’", "‘", "ʼ", "′", "`", "´"):
        text = text.replace(mark, "'")
    text = text.replace("“", '"').replace("”", '"')
    return " ".join(re.findall(r"[a-z0-9$%]+(?:[.,'][a-z0-9$%]+)*", text))


def _sentences(text: str) -> list[tuple[str, bool]]:
    """(text, is_question) for each sentence. A full stop after an abbreviation doesn't end one."""
    text = _ABBREVIATION.sub(lambda m: m.group(0)[:-1] + "\0", text)   # \0 is dropped by norm()
    text = _INITIAL.sub(lambda m: m.group(0)[:-1] + "\0", text)
    parts = _SENTENCE_END.split(text)
    return [(parts[i], "?" in parts[i] or (i + 1 < len(parts) and "?" in parts[i + 1]))
            for i in range(0, len(parts), 2)]


def _clauses(text: str) -> list[tuple[int, int, int, bool]]:
    """(start, end, sentence, is_question) word positions of each clause. A clause ends at a sentence end,
    a contrast word ("but", "however", "although", "though"), or a semicolon unless something before the
    semicolon in that clause is negated; an ordinary comma or a colon does not end it, so "We have no owner,
    clear escalation path, or quality test" is one clause, and so is "Legal has not confirmed any of the
    following: permission to use client data". A short answer at the start of a sentence ("No, ...") is its
    own clause."""
    spans, n = [], 0
    for sentence, (chunk, question) in enumerate(_sentences(text)):
        for clause in _CLAUSE_END.split(chunk):
            groups = []   # pieces between semicolons, joined again where an earlier piece is negated
            for piece in _SEMICOLON.split(clause):
                lead = _LEADING_ANSWER.match(piece) if not groups else None
                body = norm(piece[lead.end():] if lead else piece).split()
                if groups and _negation_positions(groups[-1][1]):
                    groups[-1] = (groups[-1][0] + ";" + piece, groups[-1][1] + body)
                else:
                    groups.append((piece, body))
            for piece, _ in groups:
                lead = _LEADING_ANSWER.match(piece)
                for part in ((piece[:lead.end()], piece[lead.end():]) if lead else (piece,)):
                    k = len(norm(part).split())
                    spans.append((n, n + k, sentence, question))
                    n += k
    return spans


def _negation_positions(words: list[str]) -> list[int]:
    return [p for p, w in enumerate(words)
            if w in NEGATIONS or any(words[p:p + len(ph)] == list(ph) for ph in NEGATION_PHRASES)]


def _retraction_positions(words: list[str]) -> list[int]:
    return [p for p, w in enumerate(words)
            if w in RETRACTIONS or any(words[p:p + len(ph)] == list(ph) for ph in RETRACTION_PHRASES)]


def _retracts(words: list[str]) -> bool:
    return bool(RETRACTIONS & set(words)) or any(
        words[p:p + len(ph)] == list(ph) for ph in RETRACTION_PHRASES for p in range(len(words)))


def _conditional(words: list[str]) -> bool:
    """True if every retraction in the clause is a present-tense condition after if, unless, should or in
    case: "or if an approved item is withdrawn" is a condition, not a take-back; "If I'm honest, that approval
    was withdrawn" and "the approval was withdrawn when the contract ended" are take-backs."""
    def cond_at(p: int) -> bool:
        return words[p] in CONDITIONALS or any(words[p:p + len(ph)] == list(ph) for ph in CONDITIONAL_PHRASES)

    def retract_at(p: int) -> bool:
        return words[p] in RETRACTIONS or any(words[p:p + len(ph)] == list(ph) for ph in RETRACTION_PHRASES)

    # Only a present or hypothetical retraction under the condition counts ("if an item is withdrawn", "should
    # it get cancelled"); "was", "were", "had been", "has been" or a bare past form ("it lapsed") assert it, so
    # "If I'm honest, that approval was withdrawn" stays a take-back. When unsure, it is a take-back.
    hypothetical = {"is", "are", "be", "gets", "get", "becomes", "become"}
    first_cond = next((p for p in range(len(words)) if cond_at(p)), None)
    retractions = [p for p in range(len(words)) if retract_at(p)]
    return (first_cond is not None and bool(retractions)
            and all(p > first_cond and p > 0 and words[p - 1] in hypothetical for p in retractions))


def _negated(turn: list[str], spans: list[tuple[int, int, int, bool]], i: int, n: int) -> bool:
    """True if the quote at words i..i+n is turned around: a negation anywhere else in its clause, before or
    after it ("we don't have a rollback plan", "a rollback plan" is negated), unless the negation is part of
    the quote itself; or a later clause of its sentence, or the next sentence, takes it back ("Legal approved it. That approval was
    withdrawn.")."""
    end = i + n
    hit = [k for k, (a, b, _, _) in enumerate(spans) if a < end and b > i]
    for k in hit:
        a, b = spans[k][:2]
        if any(not i <= a + p < end for p in _negation_positions(turn[a:b]) + _retraction_positions(turn[a:b])):
            return True
    if hit:
        last = hit[-1]
        sentence = spans[last][2]
        later = [(a, b) for a, b, s, q in spans[last + 1:] if s in (sentence, sentence + 1) and not q]
        return any(_retracts(turn[a:b]) and not _conditional(turn[a:b]) for a, b in later)
    return False


def _hits(words: list[str], turn: list[str]) -> list[int]:
    n = len(words)
    return [i for i in range(len(turn) - n + 1) if turn[i:i + n] == words]


def _in_question(spans: list[tuple[int, int, int, bool]], i: int, n: int) -> bool:
    return any(q for a, b, _, q in spans if a < i + n and b > i)


def _says_take_back(words: list[str], turn: list[str], spans: list[tuple[int, int, int, bool]], start: int) -> bool:
    """True if, from word `start` on and outside questions, the turn says "correct that", "I was wrong" and the
    like and repeats at least two neighbouring content words of the quote."""
    pieces = [turn[max(a, start):b] for a, b, _, q in spans if not q and b > start]
    pairs = [(a, b) for a, b in zip(words, words[1:]) if a not in _STOP and b not in _STOP]
    return (any(f" {phrase} " in f" {' '.join(p)} " for p in pieces for phrase in TAKE_BACK_PHRASES)
            and any(_hits([a, b], p) for p in pieces for a, b in pairs))


def _found(words: list[str], text: str) -> bool:
    """True if words appear in the turn, whole and in order, at a place where nothing turns them around and
    that isn't a question. Later in the same turn the leader may also take it back: with a take-back phrase
    that repeats two neighbouring content words of the quote, or by saying the quote's words again, negated."""
    turn, n = norm(text).split(), len(words)
    hits = _hits(words, turn)
    if not hits:
        return False
    spans = _clauses(text)
    return any(not _negated(turn, spans, i, n) and not _in_question(spans, i, n)
               and not _says_take_back(words, turn, spans, i + n)
               and not any(j >= i + n and not _in_question(spans, j, n) and _negated(turn, spans, j, n) for j in hits)
               for i in hits)


def _taken_back(words: list[str], text: str) -> bool:
    """True if a later answer takes the quote back: it says the same words turned around (negated or
    retracted), or it says "correct that", "I was wrong" and the like and repeats at least two neighbouring
    content words of the quote. Questions don't count."""
    turn, n = norm(text).split(), len(words)
    spans = _clauses(text)
    if any(_negated(turn, spans, i, n) and not _in_question(spans, i, n) for i in _hits(words, turn)):
        return True
    return _says_take_back(words, turn, spans, 0)


def appears(quote: str, leader_turns: list[str]) -> bool:
    """Plain matching, negations ignored: for checks that ask where a quote was lifted from."""
    words = norm(quote)
    return any(f" {words} " in f" {norm(t)} " for t in leader_turns)


def is_grounded(quote: str, leader_turns: list[str]) -> bool:
    """True if the quote has enough words and appears within one leader turn on word boundaries, with no
    negation in its clause, not in a question, and not taken back in a later turn."""
    words = norm(quote).split()
    if len(words) < MIN_QUOTE_WORDS:
        return False
    return any(_found(words, t) and not any(_taken_back(words, later) for later in leader_turns[k + 1:])
               for k, t in enumerate(leader_turns))
