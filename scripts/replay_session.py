#!/usr/bin/env python3
"""Harness only: replay a recorded session against the current code, then try a call.

Usage: python3 scripts/replay_session.py AUDIT_LOG HEAD_FILE [--until N] [--try CALLS.json] [--unverified] [--require-ed25519]
Reads a recorded run's audit log and the head file saved with it. Builds a fresh session in a temporary
folder, signed with a throwaway key made for this one run (it is never saved), and re-issues each recorded
tool call in order through the engine as it is now: the same turns, scores, challenges, resolutions,
sign-off, pilot plan, gates and lessons, with the data from each event. Every call the current code
refuses is listed with its event number and the refusal. That shows what a fix changes on a real log.
  --until N        stop after event number N (events are numbered from 0)
  --try CALLS.json then make extra calls against the rebuilt session, in order, and say for each
                   whether it was accepted or refused. The file is a list of
                   {"tool": ..., "role": "interviewer" or "leader", "args": {...}}.
                   Tools: save_answers, score_plan, raise_challenge, resolve_challenge, confirm_resolution,
                   sign_off, build_pilot, confirm_pilot, record_gate, sign_gate, record_lessons, export_plan.
  --require-ed25519 refuse a log signed the old way (with the shared audit key)
  --unverified     replay without AIRP_AUDIT_KEY, checking only the chain (every event follows the one
                   before, and the log ends at the head). That can't tell whether an event's text was changed,
                   so it must be asked for, and a warning is printed.
How the log is checked: if AIRP_AUDIT_KEY is set, the log's signatures are checked with it. If it isn't,
the replay refuses unless --unverified is given. A log signed with a public key needs no key to check. The real key is never printed and
never used to sign anything here. Nothing is written to the real sessions folder or to any key file.
Exit codes: 0 the replay ran (refusals are the result, not a failure), 1 the input could not be used, 2 usage.
"""

import json
import os
import secrets
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from audit import AuditLog, log_scheme, state_from, verify  # noqa: E402
from engine import Engine, StepError  # noqa: E402
from fingerprint import file_hash  # noqa: E402

MAX_BYTES = 5_000_000
TRY_TOOLS = ("save_answers", "score_plan", "raise_challenge", "resolve_challenge", "confirm_resolution", "sign_off",
             "build_pilot", "confirm_pilot", "record_gate", "sign_gate", "record_lessons", "export_plan")
STATE_PARTS = ("stage", "turns", "challenges", "initial", "final", "sign_off", "pilot")


def read_events(path: Path) -> list[dict]:
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("the audit log is too large")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def check_log(events: list[dict], head: str, real_key: str, require_scheme: str | None = None) -> tuple[list[str], str]:
    """Problems with the recorded log, and how it was checked ('signed' or 'chain only')."""
    if not events or events[0].get("event") != "session_started":
        return ["the audit log doesn't start with session_started"], "chain only"
    if require_scheme == "ed25519" and log_scheme(events) != "ed25519":
        return verify(events, None, require_scheme=require_scheme), "signed"   # refused: never replayed unverified
    if log_scheme(events) == "ed25519" or len(real_key) >= 32:   # a public-key log needs no secret
        return verify(events, real_key.encode(), expected_head=head, require_scheme=require_scheme), "signed"
    problems = verify(events, b"unused-placeholder-key-0123456789", expected_head=head)
    return [p for p in problems if "signature doesn't match" not in p], "chain only"


def recorded_call(e: dict, digest: str | None):
    """The tool call that produced a recorded event: (role, tool, kwargs), or None if it was not a tool call."""
    d, kind = e["data"], e["event"]
    if kind == "turn":
        return e["role"], "save_answers", {"text": d["text"]}
    if kind == "scored":
        return e["role"], "score_plan", {"stage": d["stage"], "scores": d["card"]}
    if kind == "challenge_raised":
        return e["role"], "raise_challenge", {k: d[k] for k in ("challenger", "dimension", "quote", "text")}
    if kind == "challenge_proposed":
        return e["role"], "resolve_challenge", {"challenge_id": d["id"], "status": d["status"], "quote": d["quote"]}
    if kind == "challenge_resolved":
        return e["role"], "confirm_resolution", {"challenge_id": d["id"], "status": d["status"]}
    if kind == "signed_off":
        return e["role"], "sign_off", {"decision": d["decision"], "note": d["note"]}
    if kind == "pilot_proposed":
        return e["role"], "build_pilot", {k: d[k] for k in ("weeks", "metrics", "gates")}
    if kind in ("pilot_confirmed", "pilot_rejected"):
        return e["role"], "confirm_pilot", {"decision": "confirm" if kind == "pilot_confirmed" else "reject",
                                            "plan_digest": digest or d["plan_digest"], "note": d.get("note")}
    if kind == "gate_proposed":
        return e["role"], "record_gate", {"decision": d["decision"], "reason": d["reason"]}
    if kind == "gate_signed":
        return e["role"], "sign_gate", {"decision": d["signed_decision"], "note": d["signed_note"]}
    if kind == "lessons_recorded":
        return e["role"], "record_lessons", {"lessons": d["lessons"]}
    return None


def run_call(engine: Engine, sid: str, tokens: dict, role: str, tool: str, kwargs: dict):
    """Make one call. Returns (reply, None) if accepted, (None, message) if refused."""
    if tool not in TRY_TOOLS:
        raise ValueError(f"{tool} is not a session tool replay may call")
    try:
        return getattr(engine, tool)(sid, tokens[role], **kwargs), None
    except StepError as exc:
        return None, str(exc)
    except TypeError as exc:   # arguments that don't fit the tool (only reachable from a --try file)
        return None, f"bad arguments for {tool}: {exc}"


def replay(events: list[dict], work: Path, until: int | None = None, extra: list[dict] | None = None) -> dict:
    """Rebuild the recorded session in `work` and report what the current code refused."""
    started = events[0]["data"]
    scenario_path = Engine._find(started["scenario_id"])
    out = {"scenario_id": started["scenario_id"], "refusals": [], "skipped": [], "notes": [], "tries": [],
           "calls": 0, "last_event": None}
    if scenario_path is None:
        raise ValueError(f"no scenario named '{started['scenario_id']}' in this repo")
    if file_hash(scenario_path) != started["scenario_hash"]:
        out["notes"].append("the scenario file has changed since the run, so the replay uses today's version")
    wanted = events if until is None else [e for e in events if e["seq"] <= until]
    previous = os.environ.get("AIRP_AUDIT_KEY")
    os.environ["AIRP_AUDIT_KEY"] = secrets.token_hex(32)   # throwaway: lives in this process only
    previous_signing = os.environ.pop("AIRP_SIGNING_KEY", None)   # the scratch session is always throwaway-HMAC
    try:
        engine = Engine(work / "sessions")
        s = engine.start_session(started["scenario_id"], started.get("model") or "replay")
        sid = s["session_id"]
        tokens = {"interviewer": s["interviewer_token"], "leader": s["leader_token"]}
        digest = None
        for e in wanted[1:]:
            out["last_event"] = e["seq"]
            call = recorded_call(e, digest) if e["event"] != "pilot_built" else None
            if call is None:
                out["skipped"].append({"event": e["seq"], "kind": e["event"]})
                continue
            role, tool, kwargs = call
            reply, refusal = run_call(engine, sid, tokens, role, tool, kwargs)
            out["calls"] += 1
            if refusal:
                out["refusals"].append({"event": e["seq"], "tool": tool, "role": role, "message": refusal})
            elif tool == "build_pilot":
                digest = reply["plan_digest"]
        mine = AuditLog(work / "sessions" / sid / "audit.jsonl", engine.key).events()
        if not out["refusals"]:
            try:
                same = state_from(mine)
                theirs = state_from(wanted)
                differ = [p for p in STATE_PARTS if same.get(p) != theirs.get(p)]
                out["state_differs"] = differ
            except ValueError as exc:
                out["notes"].append(f"could not compare the rebuilt state with the recorded one: {exc}")
        for n, t in enumerate(extra or [], 1):
            reply, refusal = run_call(engine, sid, tokens, t["role"], t["tool"], t.get("args") or {})
            out["tries"].append({"n": n, "tool": t["tool"], "role": t["role"], "accepted": refusal is None,
                                 "message": refusal or "accepted"})
    finally:
        if previous is None:
            os.environ.pop("AIRP_AUDIT_KEY", None)
        else:
            os.environ["AIRP_AUDIT_KEY"] = previous
        if previous_signing is not None:
            os.environ["AIRP_SIGNING_KEY"] = previous_signing
    return out


def load_tries(path: Path) -> list[dict]:
    if path.stat().st_size > 1_000_000:
        raise ValueError("the --try file is too large")
    calls = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(calls, list):
        raise ValueError("the --try file must hold a list of calls")
    for i, c in enumerate(calls, 1):
        if not isinstance(c, dict) or c.get("tool") not in TRY_TOOLS or c.get("role") not in ("interviewer", "leader") \
                or not isinstance(c.get("args", {}), dict):
            raise ValueError(f"--try call {i} needs a tool ({', '.join(TRY_TOOLS)}), a role (interviewer or leader) and args")
    return calls


def render(report: dict, how: str, total_events: int) -> str:
    lines = [f"Replay of a recorded '{report['scenario_id']}' session ({total_events} events), "
             f"up to event {report['last_event']}.",
             "Log check: " + ("signatures and chain are intact." if how == "signed" else
                              "chain only (AIRP_AUDIT_KEY is not set). Every event follows the one before and the log ends at its "
                              "head, but this can't show whether the text of an event was changed.")]
    lines += [f"Note: {n}" for n in report["notes"]]
    n = len(report["refusals"])
    lines.append(f"Re-issued {report['calls']} recorded calls; the current code refused {n}."
                 + ("" if n else " Nothing the log recorded is refused now."))
    lines += [f"  event {r['event']}: {r['tool']} ({r['role']}) refused: {r['message']}" for r in report["refusals"]]
    if report["skipped"]:
        lines.append("Not re-issued (not tool calls, or an old format): "
                     + ", ".join(f"event {s['event']} {s['kind']}" for s in report["skipped"]))
    if "state_differs" in report:
        lines.append("Rebuilt state matches the recorded log." if not report["state_differs"] else
                     "Rebuilt state differs from the recorded log in: " + ", ".join(report["state_differs"]))
    if report["tries"]:
        lines.append("Extra calls:")
        lines += [f"  {t['n']}. {t['tool']} ({t['role']}): " + ("ACCEPTED" if t["accepted"] else f"REFUSED: {t['message']}")
                  for t in report["tries"]]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    args = list(argv[1:])
    if "--help" in args or "-h" in args:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    until = tries = None
    try:
        for flag in ("--until", "--try"):
            if flag in args:
                i = args.index(flag)
                value = args[i + 1]
                del args[i:i + 2]
                if flag == "--until":
                    until = int(value)
                    if until < 0:
                        raise ValueError
                else:
                    tries = value
    except (IndexError, ValueError):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    unverified = "--unverified" in args
    require = "ed25519" if "--require-ed25519" in args else None
    args = [a for a in args if a not in ("--unverified", "--require-ed25519")]
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        events = read_events(Path(args[0]))
        head = Path(args[1]).read_text(encoding="utf-8").strip()
        extra = load_tries(Path(tries)) if tries else None
        real_key = os.environ.get("AIRP_AUDIT_KEY", "")
        if len(real_key) < 32 and not unverified and log_scheme(events) != "ed25519" and require is None:
            print("AIRP_AUDIT_KEY is not set, so the log's signatures can't be checked. Set it, or pass "
                  "--unverified to replay on the hash chain alone (edited event text would not be caught).",
                  file=sys.stderr)
            return 1
        problems, how = check_log(events, head, real_key, require)
        if how == "chain only":
            print("WARNING: unverified replay: signatures not checked.", file=sys.stderr)
        if problems:
            print("The audit log failed its check: " + "; ".join(problems), file=sys.stderr)
            return 1
        with tempfile.TemporaryDirectory(prefix="airp-replay-") as tmp:
            report = replay(events, Path(tmp), until, extra)
    except FileNotFoundError as exc:
        print(f"File not found: {exc.filename}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError, StepError) as exc:
        print(f"Could not replay: {type(exc).__name__}: {str(exc)[:200]}", file=sys.stderr)
        return 1
    print(render(report, how, len(events)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
