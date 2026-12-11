"""Tests for the deterministic pilot simulator (pure functions, no randomness)."""

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
import pilot_sim  # noqa: E402

SIM = {
    "metrics": [{"metric": "handle-time", "week1": 7, "end": 5}, {"metric": "output-quality", "week1": 88, "end": 94}],
    "twists": [{"twist": "quality-dip", "start_week": 3, "duration_weeks": 2, "effects": {"output-quality": -8}},
               {"twist": "near-miss", "start_week": 5, "duration_weeks": 1, "effects": {}, "stop_event": True}],
    "decisions": {"widen": {"scale": 2, "effects": {"handle-time": 0.5}},
                  "fix": {"weeks": 2, "effects": {"output-quality": 5}},
                  "stop": {}},
}
IDS = ["handle-time", "output-quality"]


def test_weekly_values_interpolate_then_add_twist_deltas():
    v = pilot_sim.weekly_values(SIM, IDS, 6)
    assert v["handle-time"] == [7.0, 6.6, 6.2, 5.8, 5.4, 5.0]
    assert v["output-quality"] == [88.0, 89.2, 82.4, 83.6, 92.8, 94.0]   # the dip lasts weeks 3 and 4


def test_the_simulator_is_deterministic():
    a = pilot_sim.weekly_values(SIM, IDS, 6, [(3, "fix")])
    assert a == pilot_sim.weekly_values(copy.deepcopy(SIM), IDS, 6, [(3, "fix")])


def test_fix_ramps_up_and_widen_changes_scale():
    fixed = pilot_sim.weekly_values(SIM, IDS, 6, [(3, "fix")])["output-quality"]
    assert fixed[:3] == [88.0, 89.2, 82.4] and fixed[3] == 86.1 and fixed[4] == 97.8 and fixed[5] == 99.0
    widened = pilot_sim.weekly_values(SIM, IDS, 6, [(3, "widen")])["handle-time"]
    assert widened[2] == 6.2 and widened[3] == 6.3
    assert pilot_sim.scale(SIM, [(3, "widen"), (5, "widen")]) == 4 and pilot_sim.scale(SIM, [(3, "fix")]) == 1


def test_stop_ends_the_pilot():
    v = pilot_sim.weekly_values(SIM, IDS, 6, [(3, "stop")])
    assert all(len(x) == 3 for x in v.values())


def test_rules_are_checked_stop_then_widen_then_fix_and_default_to_fix():
    rules = [{"decision": "fix", "any": [{"metric": "handle-time", "op": ">", "threshold": 5}]},
             {"decision": "widen", "all": [{"metric": "handle-time", "op": "<=", "threshold": 6.5}]},
             {"decision": "stop", "any": [{"event": "near-miss"}, {"metric": "output-quality", "op": "<", "threshold": 80}]}]
    values = {"handle-time": 6.2, "output-quality": 90}
    assert pilot_sim.evaluate(rules, values, set()) == "widen"          # widen beats fix
    assert pilot_sim.evaluate(rules, values, {"near-miss"}) == "stop"   # stop beats widen
    assert pilot_sim.evaluate(rules, values | {"output-quality": 70}, set()) == "stop"
    assert pilot_sim.evaluate(rules[:1][:0], values, set()) == "fix"    # no rules at all
    assert pilot_sim.evaluate([rules[1]], {"handle-time": 9}, set()) == "fix"   # nothing matched


def test_all_needs_every_condition_and_any_needs_one():
    c1, c2 = {"metric": "a", "op": ">=", "threshold": 1}, {"metric": "b", "op": "<", "threshold": 1}
    v = {"a": 2, "b": 5}
    assert pilot_sim.evaluate([{"decision": "widen", "all": [c1, c2]}], v, set()) == "fix"
    assert pilot_sim.evaluate([{"decision": "widen", "any": [c1, c2]}], v, set()) == "widen"


def test_a_stop_event_forces_a_stop_whatever_the_rules_say():
    rules = [{"decision": "widen", "all": [{"metric": "handle-time", "op": "<", "threshold": 99}]}]
    early = pilot_sim.decide_gate(SIM, rules, IDS, 6, 4, [])
    late = pilot_sim.decide_gate(SIM, rules, IDS, 6, 5, [])
    assert early["decision"] == "widen" and late["decision"] == "stop" and late["stop_events"] == ["near-miss"]


def test_alternatives_cover_widen_fix_and_stop():
    alts = pilot_sim.alternatives(SIM, IDS, 6, 3, [], 5)
    assert [a["decision"] for a in alts] == ["widen", "fix", "stop"]
    assert alts[1]["values"]["output-quality"] == 97.8 and alts[0]["scale"] == 2
    assert alts[2]["pilot_ends"] is True and alts[2]["through_week"] == 3


def test_summary_line_reads_in_plain_words():
    data = {"week": 4, "values": {"handle-time": [7, 6, 5, 31.0], "output-quality": [1, 2, 3, 92.0]},
            "decision": "fix", "events": []}
    units = {"handle-time": "minutes", "output-quality": "%"}
    assert pilot_sim.summary_line(data, units) == "Week 4: handle-time 31 minutes, output-quality 92%; decision fix"


def test_the_last_gate_projects_each_choice_past_the_pilot():
    """At the last gate, widen, fix and stop must show different futures, not three identical rows."""
    sim = {"metrics": [{"metric": "handle-time", "week1": 10, "end": 6}],
           "decisions": {"widen": {"scale": 4, "effects": {"handle-time": 2}},
                         "fix": {"weeks": 2, "effects": {"handle-time": -1}},
                         "stop": {}}}
    alts = {a["decision"]: a for a in pilot_sim.alternatives(sim, ["handle-time"], 6, 6, [], 6)}
    assert alts["widen"]["through_week"] == 10 and alts["widen"]["after_pilot"]
    assert alts["widen"]["values"]["handle-time"] == 8 and alts["widen"]["scale"] == 4
    assert alts["fix"]["values"]["handle-time"] == 5
    assert alts["stop"]["pilot_ends"] and alts["stop"]["through_week"] == 6 and not alts["stop"]["after_pilot"]
    sim["follow_weeks"] = 2
    assert {a["decision"]: a for a in pilot_sim.alternatives(sim, ["handle-time"], 6, 6, [], 6)}["fix"]["through_week"] == 8


def test_projection_keeps_the_trend_at_its_end_value():
    sim = {"metrics": [{"metric": "handle-time", "week1": 10, "end": 6}],
           "decisions": {"widen": {"scale": 2, "effects": {}}, "fix": {"weeks": 1, "effects": {}}, "stop": {}}}
    v = pilot_sim.weekly_values(sim, ["handle-time"], 5, through=8)["handle-time"]
    assert v == [10, 9, 8, 7, 6, 6, 6, 6]


def test_percent_units_sit_next_to_the_number():
    line = pilot_sim.summary_line({"week": 4, "values": {"output-quality": [92], "handle-time": [3.4]},
                                   "events": [], "decision": "fix"},
                                  {"output-quality": "% passing", "handle-time": "hours per draft"})
    assert line == "Week 4: output-quality 92% passing, handle-time 3.4 hours per draft; decision fix"


def test_a_second_fix_keeps_the_first_repair_and_percentages_stay_in_range():
    sim = {"metrics": [{"metric": "output-quality", "week1": 90, "end": 96, "max": 100},
                       {"metric": "handle-time", "week1": 4, "end": 1}],
           "decisions": {"widen": {"scale": 2, "effects": {}},
                         "fix": {"weeks": 1, "effects": {"output-quality": 5, "handle-time": -2}},
                         "stop": {}}}
    v = pilot_sim.weekly_values(sim, ["output-quality", "handle-time"], 4, [(2, "fix"), (3, "fix")], through=8)
    assert max(v["output-quality"]) == 100          # capped, and the second fix doesn't add another 5
    assert v["output-quality"][2] == 99 and v["output-quality"][-1] == 100
    assert min(v["handle-time"]) == 0               # never below zero
