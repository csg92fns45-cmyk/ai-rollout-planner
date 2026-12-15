"""A leader's count rule ("18 of the 20 must pass") on a percentage metric: the optional `out_of` on a rule
condition. Regression for held-out card 35, where the plan was blocked because the leader's rule was a count
and the metric was a percent."""

import json
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
from engine import Engine, StepError  # noqa: E402

RUN_SCHEMA = json.loads((ROOT / "evals/graders/run.schema.json").read_text())

EARLIER = "For quality, project managers score 20 drafted notes a week against the transcript. 18 of the 20 must pass."
SAID = ("Then here's the rule. After the two projects we widen to every diligence team if write-up time is 20 minutes "
        "or less and at least 18 of 20 sampled notes pass each week. If write-up time is over 20 minutes, or 15 to 17 "
        "notes pass, we fix the template and run one more project. We stop if fewer than 15 pass, or if a wrong "
        "number from a note reaches a client report.")
WIDEN_QUOTE = "we widen to every diligence team if write-up time is 20 minutes or less and at least 18 of 20 sampled notes pass each week"
STOP_QUOTE = "We stop if fewer than 15 pass, or if a wrong number from a note reaches a client report."
METRICS = ["handle-time", "output-quality"]
UNITS = {"handle-time": "minutes", "output-quality": "%", "throughput": "count", "share": "fraction"}


def rules(rs, units=UNITS, metrics=METRICS + ["throughput", "share"]):
    return Engine._rules(rs, metrics, "gate week 6", [SAID], units)


def widen(**over):
    cond = {"metric": "output-quality", "op": ">=", "threshold": 18, "out_of": 20} | over
    return {"decision": "widen", "all": [{"metric": "handle-time", "op": "<=", "threshold": 20}, cond], "quote": WIDEN_QUOTE}


def test_card_35_count_rules_are_converted_and_keep_what_the_leader_said():
    stop = {"decision": "stop", "any": [{"metric": "output-quality", "op": "<", "threshold": 15, "out_of": 20},
                                        {"event": "incident"}], "quote": [EARLIER, STOP_QUOTE]}
    out = Engine._rules([widen(), stop], METRICS, "gate week 6", [EARLIER, SAID], UNITS)
    assert out[0]["all"][1] == {"metric": "output-quality", "op": ">=", "threshold": 90.0, "count": 18, "out_of": 20}
    assert out[1]["any"][0] == {"metric": "output-quality", "op": "<", "threshold": 75.0, "count": 15, "out_of": 20}
    assert out[0]["all"][0] == {"metric": "handle-time", "op": "<=", "threshold": 20}   # plain rules are unchanged
    jsonschema.validate({"c": out[0]["all"][1]}, {"properties": {"c": RUN_SCHEMA["$defs"]["condition"]}})


def test_a_0_to_1_metric_converts_to_a_fraction():
    out = rules([widen(metric="share")])
    assert out[0]["all"][1]["threshold"] == 0.9 and out[0]["all"][1]["out_of"] == 20


def test_out_of_must_be_stated_in_the_quote():
    with pytest.raises(StepError, match="doesn't state the threshold 30"):
        rules([widen(out_of=30)])


def test_the_count_must_be_stated_in_the_quote():
    with pytest.raises(StepError, match="doesn't state the threshold 19"):
        rules([widen(threshold=19)])


def test_count_above_out_of_is_refused():
    r = widen(threshold=25, out_of=20)
    r["quote"] = "at least 25 of 20 sampled notes pass, over 20 minutes"
    with pytest.raises(StepError, match="more than out_of"):
        Engine._rules([r], METRICS, "gate week 6", [r["quote"]], UNITS)


@pytest.mark.parametrize("zero", [0, -5, True, "20", 10**400, 2_000_000])
def test_out_of_must_be_above_zero(zero):
    with pytest.raises(StepError, match="out_of must be a number above 0"):
        rules([widen(out_of=zero)])


def test_a_unit_that_cant_be_converted_is_refused_in_plain_words():
    with pytest.raises(StepError, match="can't be turned into its unit"):
        rules([widen(metric="throughput")])


def test_a_ratio_in_the_quote_still_works_without_out_of():
    """The determiner-ratio form: "18 of 20" states 90, so the percent threshold needs no out_of."""
    plain = widen()
    plain["all"][1] = {"metric": "output-quality", "op": ">=", "threshold": 90}
    assert rules([plain])[0]["all"][1] == {"metric": "output-quality", "op": ">=", "threshold": 90}
