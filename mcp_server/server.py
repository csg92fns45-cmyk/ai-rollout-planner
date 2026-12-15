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
    Some scores also need a cap_quote, the leader's own words showing the cap condition is met (a quote the
    leader took back, such as "has not approved", doesn't count): data_and_tool_readiness 3 or more needs the
    leader confirming permission to use the data for this purpose; success_measures_and_evals 3 or more, a way
    to check the quality of the output; risk_and_controls 3 or more, a control beyond a person reviewing the
    output for the risk the plan most depends on (if the leader declines a control for a named material risk,
    risk_and_controls is 2 at most, and the cap_quote can't be a control for a side risk); rollout_and_gates 3 or
    more, a rule for widening or stopping; use_case_value 4 or more, the cost, and in the leader's words the company
    goal the value serves (an AI mandate, wanting to be seen using AI, or "competitors use AI" is not a goal;
    with only such a reason, value scores 2 at most, even if the saving is sized).
    The quote is the leader's words that support the score, never the gap or the vague line; put gaps in the
    rationale. Rationales state only what the leader said: no added people, roles, audiences or facts from the brief.
    In the final score a dimension may rise only if it has a challenge the leader confirmed as fixed, and its
    quote is the leader's answer to that challenge. It may rise at most 2 points above its initial score (not enough
    information counts as 1) for each confirmed fixed challenge on it.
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
def resolve_challenge(session_id: str, token: str, challenge_id: int, status: str, quote: str) -> dict:
    """Interviewer: PROPOSE how a challenge closed, once the leader has answered it: 'fixed', 'risk accepted',
    'cannot fix yet', or 'disputed' (the leader disagrees with the challenge and the plan doesn't change).
    quote is at least 3 words from the leader's answer to this challenge. The challenge stays open until the
    leader confirms or changes the status with confirm_resolution."""
    return eng().resolve_challenge(session_id, token, challenge_id, status, quote)


@mcp.tool()
def confirm_resolution(session_id: str, token: str, challenge_id: int, status: str) -> dict:
    """Leader only: confirm the interviewer's proposed resolution of a challenge, or pick another one: 'fixed',
    'risk accepted', 'cannot fix yet' or 'disputed'. The challenge is closed with the status you give."""
    return eng().confirm_resolution(session_id, token, challenge_id, status)


@mcp.tool()
def sign_off(session_id: str, token: str, decision: str, note: str) -> dict:
    """Leader only: 'approve' or 'decline' the final plan. Only a plan scored
    'Ready to approve' can be approved."""
    return eng().sign_off(session_id, token, decision, note)


@mcp.tool()
def build_pilot(session_id: str, token: str, weeks: int, metrics: list[dict], gates: list[dict]) -> dict:
    """PROPOSE the pilot for an approved plan: 4-12 weeks; metrics as {metric, baseline, target}
    using ids from the pilot metric library (numbers; baseline may be null when the leader has no
    starting figure, such as a quality pass rate, and is then measured in week 1); gates as
    {week, widen_if, fix_if, stop_if, rules}. rules are the same conditions in a form the server can check:
    a list of {decision: 'widen'|'fix'|'stop', all or any: [{metric, op: '<'|'<='|'>'|'>=', threshold} or
    {metric, op, threshold, out_of} or {event: a pilot twist id such as 'near-miss'}]}, using the pilot's own metrics.
    When the leader gives a count out of a total for a metric measured in % ("18 of the 20 must pass", "stop if
    fewer than 15 pass"), give the count as threshold and the total as out_of: both numbers must be in the quote,
    the count can't be more than the total, and the server converts the count to the metric's unit (90%) but keeps
    the count and out_of in the plan, so the leader sees what they said. Each rule also needs a quote: the leader's words stating the rule with every threshold in it
    (a list of up to 3 quotes when the numbers came in different answers). Rules are needed when
    the reply says the pilot has simulated results. Nothing about the pilot is final: the leader has to confirm
    the plan with confirm_pilot (or reject it, and you propose it again). The reply holds the full plan
    (pilot_plan) for the orchestrator to relay word for word. You can't record a gate, or export, until the
    leader confirms."""
    return eng().build_pilot(session_id, token, weeks, metrics, gates)


@mcp.tool()
def confirm_pilot(session_id: str, token: str, decision: str, plan_digest: str, note: str | None = None) -> dict:
    """Leader only: confirm or reject the pilot plan the interviewer proposed. decision is 'confirm' or 'reject'.
    plan_digest is the plan_digest shown with the plan you were given, copied exactly; it ties your answer to that
    exact plan, and the server refuses if it doesn't match the plan waiting for you.
    Confirm only if every rule, target and baseline in the plan matches what your script says; otherwise reject,
    and say in the note what doesn't match (the note is needed to reject, optional to confirm, one short sentence).
    On confirm the pilot starts; on reject the plan is cleared and the interviewer proposes it again."""
    return eng().confirm_pilot(session_id, token, decision, plan_digest, note)


@mcp.tool()
def record_gate(session_id: str, token: str, decision: str, reason: str) -> dict:
    """Propose the decision at the next gate of a pilot with simulated results: 'widen', 'fix' or 'stop',
    with a short reason. The server works the decision out from the pilot's numbers and the leader's rules;
    if yours differs it refuses and tells you the right one, which you must adopt. The gate is decided only
    when the leader signs it with sign_gate; you can't propose the next gate before then. Only after the leader
    has confirmed the pilot plan (confirm_pilot)."""
    return eng().record_gate(session_id, token, decision, reason)


@mcp.tool()
def sign_gate(session_id: str, token: str, decision: str, note: str) -> dict:
    """Leader only: sign the gate the interviewer proposed. decision is 'widen', 'fix' or 'stop': the one the
    pilot's numbers give, or a more cautious one (widen, then fix, then stop). A stop forced by a stop event
    can't be changed. note is one short sentence. The signed decision is final and the pilot carries on from it."""
    return eng().sign_gate(session_id, token, decision, note)


@mcp.tool()
def record_lessons(session_id: str, token: str, lessons: list[dict]) -> dict:
    """After every gate is decided (or a stop), record exactly 3 lessons, each {text (up to 300 characters),
    quote, source}. source 'transcript': quote at least 3 words the leader actually said. source 'gate':
    quote at least 3 words from one of the gate summary lines the server gave you. Each lesson states only what the
    gate numbers and the leader's words show: no causes, trends or figures that are not in that data (for example,
    no "while volume rose" with no volume figure, and no saying a control "is what kept" a result)."""
    return eng().record_lessons(session_id, token, lessons)


@mcp.tool()
def export_plan(session_id: str, token: str) -> dict:
    """Write the session's run file from the server's own records and return its path
    and the audit log's latest hash. A pilot can be exported only once the leader has confirmed its plan."""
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
            "When every dimension is covered, score the plan with score_plan (stage 'initial'), quoting the leader "
            "(and a cap_quote for a capped dimension scored at or above its cap).\n\n"
            + _read("rubric.md"))


@mcp.prompt()
def pressure_test(session_id: str) -> str:
    """Pressure-test a scored plan the way a CFO, a risk lead and an operator would."""
    return (f"Pressure-test the plan in session {_plain(session_id, 16)}.\n"
            "Challenge only the weak dimensions, one at a time, with raise_challenge, quoting the leader. "
            "Record the leader's answer with save_answers, then propose how it closed with resolve_challenge "
            "(a status and a quote of the leader's answer). The leader confirms it with confirm_resolution, "
            "or picks another status; until then the challenge counts as open. "
            "When none are open, score again with score_plan (stage 'final'): a score may rise only on a "
            "dimension with a confirmed fixed challenge (at most 2 points above its initial score for each one), "
            "quoting the leader's answer to it, and capped "
            "dimensions need a cap_quote.\n\n"
            + _read("challenges.md") + "\n\n" + _read("scoring.md"))


if __name__ == "__main__":
    mcp.run()
