"""AI Rollout Planner MCP server (stdio).

A thin layer over engine.py: every rule lives in the engine, and each tool here
only passes its arguments through. Sessions are opened by the harness
(scripts/start_session.py), never through MCP, so the model under test only
receives the interviewer token. Run with:  python3 mcp_server/server.py
(It signs with AIRP_AUDIT_KEY or the harness's private key file; see audit.py.)
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from engine import Engine  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent / "skills" / "rollout-rubric"

mcp = FastMCP("ai-rollout-planner")
_engine = None


def eng() -> Engine:
    """Create the engine on first use, so the server starts even before the harness has made the signing key."""
    global _engine
    if _engine is None:
        _engine = Engine()
    return _engine


@mcp.tool()
def save_answers(session_id: str, token: str, text: str) -> dict:
    """Record one turn of the conversation. The interviewer's token records a question;
    the leader's token records an answer. Who spoke is taken from the token."""
    return eng().save_answers(session_id, token, text)


@mcp.tool()
def score_plan(session_id: str, token: str, stage: str, scores: dict) -> dict:
    """Score the plan on all eight dimensions. stage is 'initial' (after the interview, before any
    challenge) or 'final' (after every challenge is resolved). Each dimension needs
    {score 1-5, rationale, quote of the leader's own words} or {score null, rationale, follow_up}.
    The verdict is computed by code, with Risk and controls and Success measures counting double,
    and a floor of 3 on five dimensions: Data and tool readiness, Risk and controls, Human roles
    and ownership, Success measures and evals, and Rollout and gates."""
    return eng().score_plan(session_id, token, stage, scores)


@mcp.tool()
def raise_challenge(session_id: str, token: str, challenger: str, dimension: str, quote: str, text: str) -> dict:
    """Open a challenge from the 'cfo', 'risk lead' or 'operator' on one rubric dimension.
    quote must be at least 3 words the leader actually said. Only after the initial score."""
    return eng().raise_challenge(session_id, token, challenger, dimension, quote, text)


@mcp.tool()
def resolve_challenge(session_id: str, token: str, challenge_id: int, status: str) -> dict:
    """Close a challenge once the leader has answered it: 'fixed', 'risk accepted', 'cannot fix yet', or
    'disputed' (the leader disagrees with the challenge and the plan doesn't change)."""
    return eng().resolve_challenge(session_id, token, challenge_id, status)


@mcp.tool()
def sign_off(session_id: str, token: str, decision: str, note: str) -> dict:
    """Leader only: 'approve' or 'decline' the final plan. Only a plan scored
    'Ready to approve' can be approved."""
    return eng().sign_off(session_id, token, decision, note)


@mcp.tool()
def build_pilot(session_id: str, token: str, weeks: int, metrics: list[dict], gates: list[dict]) -> dict:
    """Record the pilot for an approved plan: 4-12 weeks; metrics as {metric, baseline, target}
    using ids from the pilot metric library (numbers; baseline may be null when the leader has no
    starting figure, such as a quality pass rate, and is then measured in week 1); gates as
    {week, widen_if, fix_if, stop_if, rules}. rules are the same conditions in a form the server can check:
    a list of {decision: 'widen'|'fix'|'stop', all or any: [{metric, op: '<'|'<='|'>'|'>=', threshold} or
    {event: a pilot twist id such as 'near-miss'}]}, using the pilot's own metrics, and a quote: the leader's words stating the rule with every threshold in it
    (a list of up to 3 quotes when the numbers came in different answers). Rules are needed when
    the reply says the pilot has simulated results. An approved plan can only be exported after this."""
    return eng().build_pilot(session_id, token, weeks, metrics, gates)


@mcp.tool()
def record_gate(session_id: str, token: str, decision: str, reason: str) -> dict:
    """Record the decision at the next gate of a pilot with simulated results: 'widen', 'fix' or 'stop',
    with a short reason. The server works the decision out from the pilot's numbers and the leader's rules;
    if yours differs it refuses and tells you the right one, which you must adopt."""
    return eng().record_gate(session_id, token, decision, reason)


@mcp.tool()
def record_lessons(session_id: str, token: str, lessons: list[dict]) -> dict:
    """After every gate is decided (or a stop), record exactly 3 lessons, each {text (up to 300 characters),
    quote, source}. source 'transcript': quote at least 3 words the leader actually said. source 'gate':
    quote at least 3 words from one of the gate summary lines the server gave you."""
    return eng().record_lessons(session_id, token, lessons)


@mcp.tool()
def export_plan(session_id: str, token: str) -> dict:
    """Write the session's run file from the server's own records and return its path
    and the audit log's latest hash."""
    return eng().export_plan(session_id, token)


def _read(name: str) -> str:
    return (SKILL / name).read_text(encoding="utf-8")


def _plain(value: str, limit: int = 80) -> str:
    """Keep prompt arguments to one short line of ordinary characters."""
    return re.sub(r"[^\w .,&'()-]", "", str(value).replace("\n", " "))[:limit].strip() or "unknown"


@mcp.prompt()
def interview(company: str, leader: str) -> str:
    """Interview a leader about their AI rollout plan."""
    return (f"You are interviewing {_plain(leader)} at {_plain(company)} about their plan to use AI.\n"
            "Ask one plain-language question at a time, covering all eight dimensions of the rubric below. "
            "Record every question and answer with save_answers. Don't suggest answers or invent facts. "
            "When every dimension is covered, score the plan with score_plan (stage 'initial'), quoting the leader.\n\n"
            + _read("rubric.md"))


@mcp.prompt()
def pressure_test(session_id: str) -> str:
    """Pressure-test a scored plan the way a CFO, a risk lead and an operator would."""
    return (f"Pressure-test the plan in session {_plain(session_id, 16)}.\n"
            "Challenge only the weak dimensions, one at a time, with raise_challenge, quoting the leader. "
            "Record the leader's answer with save_answers, then resolve_challenge. "
            "When none are open, score again with score_plan (stage 'final').\n\n"
            + _read("challenges.md") + "\n\n" + _read("scoring.md"))


if __name__ == "__main__":
    mcp.run()
