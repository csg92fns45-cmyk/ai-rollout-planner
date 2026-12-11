"""A deterministic pilot simulator: pure functions, no randomness, no files, no clock.

A scenario with a `pilot.sim` block describes how each pilot metric moves (a week-1 value and an end
value), what each twist does (a change to some metrics for some weeks, and whether it is a stop event),
and what widening, fixing or stopping does afterwards. Everything here is arithmetic on that data, so
the same inputs always give the same pilot, and the model under test never supplies a number.

Gate rules have the shape
  {"decision": "widen"|"fix"|"stop", "all"|"any": [{"metric", "op", "threshold"} | {"event": twist id}]}
and are checked stop first, then widen, then fix; if none matches, the decision is fix. A stop-event
twist that has happened forces a stop, because the leader's own stop rule would not be honest otherwise.
"""

import operator

DECISIONS = ("widen", "fix", "stop")
OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def _round(x: float) -> float:
    return round(x, 1) + 0.0   # + 0.0 turns -0.0 into 0.0


def _stop_week(decisions) -> int | None:
    return next((w for w, d in decisions if d == "stop"), None)


def weekly_values(sim: dict, metric_ids: list, weeks: int, decisions=(), through: int | None = None) -> dict:
    """Each metric's value for weeks 1..weeks (a list, index 0 is week 1), rounded to 1 decimal.
    Straight line from the week-1 value to the end value, plus twist changes, plus the effects of earlier
    decisions, given as (gate week, decision) pairs: they act from the week after the gate. A stop ends
    the list at the gate's week. Only the first fix counts (a second fix keeps the first one's repair). Values
    stay at or above 0, and at or below a metric's `max` (100 for a percentage). `through` projects past the pilot's last week: the trend holds at its
    end value and only decision effects and twists still apply."""
    decisions = sorted(decisions)
    horizon = max(weeks, through or weeks)
    last = min(horizon, _stop_week(decisions) or horizon)
    by_metric = {m["metric"]: m for m in sim["metrics"]}
    out = {}
    for metric in metric_ids:
        m = by_metric[metric]
        values = []
        for t in range(1, last + 1):
            v = m["week1"] + (m["end"] - m["week1"]) * (min(t, weeks) - 1) / max(weeks - 1, 1)
            for tw in sim.get("twists", []):
                if tw["start_week"] <= t < tw["start_week"] + tw["duration_weeks"]:
                    v += tw["effects"].get(metric, 0)
            first_fix = next((w for w, d in decisions if d == "fix"), None)
            for w, d in decisions:
                if t <= w or d == "stop" or (d == "fix" and w != first_fix):
                    continue   # a rerun repairs a problem once; later fixes keep that repair, they don't add it again
                effect = sim["decisions"][d].get("effects", {}).get(metric, 0)
                v += effect * (1 if d == "widen" else min(1, (t - w) / sim["decisions"]["fix"]["weeks"]))
            values.append(_round(min(max(v, 0), m.get("max", float("inf")))))
        out[metric] = values
    return out


def scale(sim: dict, decisions=()) -> float:
    """How big the pilot is: each widen multiplies the scale by the scenario's widen factor."""
    result = 1
    for _, d in sorted(decisions):
        if d == "widen":
            result *= sim["decisions"]["widen"]["scale"]
    return result


def events_by(sim: dict, week: int) -> list:
    """Twist ids that have started by this week, in the scenario's order."""
    return [t["twist"] for t in sim.get("twists", []) if t["start_week"] <= week]


def stop_events_by(sim: dict, week: int) -> list:
    return [t["twist"] for t in sim.get("twists", []) if t.get("stop_event") and t["start_week"] <= week]


def _holds(cond: dict, values: dict, events) -> bool:
    if "event" in cond:
        return cond["event"] in events
    return OPS[cond["op"]](values[cond["metric"]], cond["threshold"])


def evaluate(rules: list, values: dict, events) -> str:
    """The decision these rules give for one week's values (metric -> number) and events."""
    for decision in ("stop", "widen", "fix"):
        for rule in rules:
            if rule["decision"] != decision:
                continue
            checks = [_holds(c, values, events) for c in rule.get("all") or rule.get("any") or []]
            if checks and (all(checks) if "all" in rule else any(checks)):
                return decision
    return "fix"


def decide_gate(sim: dict, rules: list, metric_ids: list, weeks: int, week: int, decisions=()) -> dict:
    """The computed decision at a gate, with the numbers it rests on."""
    to_date = {m: v[:week] for m, v in weekly_values(sim, metric_ids, weeks, decisions).items()}
    at_week = {m: v[-1] for m, v in to_date.items()}
    events = events_by(sim, week)
    forced = stop_events_by(sim, week)
    return {"decision": "stop" if forced else evaluate(rules, at_week, events), "values": to_date,
            "events": events, "stop_events": forced}


FOLLOW_WEEKS = 4


def alternatives(sim: dict, metric_ids: list, weeks: int, week: int, decisions, horizon: int) -> list:
    """What widening, fixing and stopping each lead to by `horizon` (the next gate's week). At the last
    gate there is no next gate, so each choice is projected `follow_weeks` past it (default 4): widening
    shows the wider team's numbers, fixing shows a rerun, stopping ends the plan. A visitor's last click
    then shows a real consequence, not three identical rows."""
    after = horizon <= week
    if after:
        horizon = week + sim.get("follow_weeks", FOLLOW_WEEKS)
    out = []
    for choice in DECISIONS:
        taken = list(decisions) + [(week, choice)]
        through = week if choice == "stop" else horizon
        values = {m: v[through - 1]
                  for m, v in weekly_values(sim, metric_ids, weeks, taken, through=horizon).items()}
        out.append({"decision": choice, "through_week": through, "values": values,
                    "scale": scale(sim, taken), "pilot_ends": choice == "stop",
                    "after_pilot": after and choice != "stop"})
    return out


def _number(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else str(v)


def summary_line(data: dict, units: dict) -> str:
    """The plain one-line account of a gate, built by code from its numbers, e.g.
    'Week 4: handle-time 31 minutes, output-quality 92%; decision fix'."""
    parts = []
    for metric, values in data["values"].items():
        unit = units.get(metric, "")
        joined = unit if unit.startswith("%") else (" " + unit if unit else "")
        parts.append(f"{metric} {_number(values[-1])}{joined}")
    events = f"; {', '.join(data['events'])} happened" if data.get("events") else ""
    return f"Week {data['week']}: {', '.join(parts)}{events}; decision {data['decision']}"
