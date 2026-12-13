#!/usr/bin/env python3
"""Harness only: what a forked session's new interviewer needs to pick up where the run left off.

Usage: python3 scripts/resume_brief.py SESSION_ID
A fork's interviewer is a fresh agent, and none of its tools shows the session's history. This prints,
from the session's own signed audit log, exactly what the interviewer had seen by then: every turn,
each score it recorded with the server's result, each challenge raised and how each closed, and which
challenge is still open. (A fork is cut when the interviewer voices the challenge, before any proposed
resolution or pilot plan, so none is ever pending here; last_turn.py shows one once the interviewer has made it.
If a pilot plan were ever pending at the cut, it is printed whole under "pending_pilot", for the same reason.)
Nothing else: no answer key, no scenario file, no branch file, no tokens, no hashes. The orchestrator passes the output to the new interviewer word for word, so anyone can
rerun this and check it. The log's signatures are verified first; a log that fails is refused, and so
is a session that is not a fork.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from audit import verify  # noqa: E402
from engine import Engine, StepError  # noqa: E402

SCORE_KEYS = ("weighted_score", "verdict", "floor_failures")


def at_cut(events: list[dict]) -> list[dict]:
    """The fork's log up to its cut and no further. A fork's log is session_started, its own forked_from,
    then the parent's events 1..cut, so the brief is the same whenever it is run, before or after the
    fork's run goes on."""
    forks = [e for e in events if e["event"] == "forked_from"]
    if not forks or events[1] is not forks[0]:
        raise ValueError("not a fork")
    end = forks[0]["data"]["cut_seq"] + 2
    if len(events) < end or events[end - 1]["event"] != "turn" or events[end - 1]["role"] != "interviewer":
        raise ValueError("the log does not reach the interviewer turn the fork was cut at")
    return events[:end]


def build(events: list[dict]) -> dict:
    events = at_cut(events)
    history, raised, closed, turns, pilot = [], {}, set(), 0, None
    for e in events:
        d, kind = e["data"], e["event"]
        if kind == "turn":
            history.append({"turn": turns, "speaker": d["speaker"], "text": d["text"]})
            turns += 1
        elif kind == "scored":
            history.append({"score": d["stage"], "card": d.get("card", {}),
                            **{k: d[k] for k in SCORE_KEYS if k in d}})
        elif kind == "challenge_raised":
            c = {k: d[k] for k in ("id", "challenger", "dimension", "quote", "text")}
            raised[c["id"]] = c
            history.append({"challenge_raised": c})
        elif kind == "challenge_resolved":
            closed.add(d["id"])
            history.append({"challenge_closed": {"id": d["id"], "status": d["status"]}})
        elif kind == "pilot_proposed":
            pilot = {k: v for k, v in d.items() if k != "weekly"}   # the plan, not the simulated numbers
            history.append({"pilot_proposed": pilot})
        elif kind in ("pilot_confirmed", "pilot_rejected"):
            pilot = None
            history.append({kind: d})
    out = {
        "about": "This session continues a recorded run. This is everything you had seen so far, from the "
                 "session's signed log. You have already done every step listed here; do not repeat them. "
                 "Messages relayed to you from now on are the leader's own recorded words, passed on unchanged.",
        "history": history,
        "open_challenges": [raised[i] for i in raised if i not in closed],
        "next": "The open challenge has been put to the leader. Wait for their answer, then propose how it "
                "closed with resolve_challenge (a status and a quote of the leader's answer). The leader "
                "confirms it or picks another status, and the orchestrator tells you the result; wait for "
                "that before you carry on.",
    }
    if pilot is not None:
        out["pending_pilot"] = pilot
        if pilot.get("plan_digest"):
            out["pending_pilot_digest"] = pilot["plan_digest"]
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        engine = Engine()
        _, log = engine._load(argv[1])
        events = log.events()
    except (StepError, RuntimeError, OSError, ValueError, KeyError) as exc:
        print(f"Could not read session: {exc}", file=sys.stderr)
        return 1
    problems = verify(events, engine.key)
    if problems:
        print("The audit log failed its check: " + "; ".join(problems), file=sys.stderr)
        return 1
    if not any(e["event"] == "forked_from" for e in events):
        print("This session is not a fork; its interviewer already has the whole conversation.", file=sys.stderr)
        return 1
    try:
        brief = build(events)
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        print(f"Could not build the resume brief: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(brief, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
