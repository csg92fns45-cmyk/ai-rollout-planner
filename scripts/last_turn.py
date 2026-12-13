#!/usr/bin/env python3
"""Harness only: print the last turn in a session's signed audit log, word for word.

Usage: python3 scripts/last_turn.py SESSION_ID
The orchestrator relays this text, not the agent's own reply, so what the interviewer reads is
exactly what the audit log holds and what the graders check. The log's signatures are verified
first; a log that fails is refused.

If the interviewer has proposed something the leader still has to confirm, it is printed too, from the
same log: "pending_proposal" (a challenge's proposed status and the leader's quote it rests on) or
"pending_gate" (the gate's summary line and the proposed decision), or "pending_pilot" (the whole pilot plan the
leader has to confirm: the weeks, each metric with its unit, baseline and target, and each gate's widen, fix and
stop text with its structured rules and their quotes). The orchestrator relays it to the leader word for word.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
import pilot_sim  # noqa: E402
from audit import state_from, transcript_from, verify  # noqa: E402
from engine import Engine, StepError  # noqa: E402


def pending(engine: Engine, saved: dict, events: list[dict]) -> dict:
    """What the interviewer has proposed that the leader hasn't yet confirmed or signed. The session's saved
    state is used (its metrics are in the order the server's own summary lines use), after checking that it
    is exactly what the signed log replays to."""
    state = {k: v for k, v in saved.items() if k not in ("id", "tokens")}
    if state != state_from(events):
        raise ValueError("the session's saved state doesn't match its audit log")
    out = {}
    for c in state["challenges"]:
        if c["status"] == "proposed":
            out["pending_proposal"] = {"challenge_id": c["id"], "challenger": c["challenger"], "dimension": c["dimension"],
                                       "challenge": c["text"], "proposed_status": c["proposed_status"],
                                       "quote": c["resolution_quote"]}
    if state["stage"] == "pilot_proposed":
        out["pending_pilot"] = engine.pilot_plan(state)
        out["pending_pilot_digest"] = state["pilot"]["plan_digest"]   # the leader quotes this with its answer
    gate = (state.get("pilot") or {}).get("pending_gate")
    if gate:
        line = pilot_sim.summary_line(gate | {"decision": gate["computed"]}, engine._units(state))
        out["pending_gate"] = {"gate": gate["gate"], "week": gate["week"], "proposed_decision": gate["decision"],
                               "summary": line}
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        engine = Engine()
        saved, log = engine._load(argv[1])
        events = log.events()
    except (StepError, RuntimeError, OSError, ValueError, KeyError) as exc:
        print(f"Could not read session: {exc}", file=sys.stderr)
        return 1
    problems = verify(events, engine.key)
    if problems:
        print("The audit log failed its check: " + "; ".join(problems), file=sys.stderr)
        return 1
    turns = transcript_from(events)
    if not turns:
        print("No turns recorded yet.", file=sys.stderr)
        return 1
    turn = turns[-1]
    try:
        waiting = pending(engine, saved, events)
    except (StepError, KeyError, ValueError) as exc:
        print(f"Could not read what is waiting for the leader: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"turn": len(turns) - 1, "speaker": turn["speaker"], "text": turn["text"]} | waiting,
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
