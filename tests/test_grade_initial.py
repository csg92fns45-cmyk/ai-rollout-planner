"""Tests for scripts/grade_initial.py: the initial score alone, graded from a signed log that may stop right there."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "scripts"))
import grade_initial  # noqa: E402
from test_engine import CARD_ID, FACTS, KEY, interview, scores_for, started  # noqa: E402,F401
from test_fork_and_sim import events_of  # noqa: E402

KEY_FILE = ROOT / f"evals/cards/answer_keys/{CARD_ID}.json"
VAGUE = "change_and_adoption"


def good_scores():
    """The key's scores, each quoting a specific statement (scores_for takes the first fact, which is the vague one
    on data_and_tool_readiness)."""
    scores = scores_for(KEY["expected_scores"])
    for d in ("data_and_tool_readiness",):
        scores[d]["quote"] = next(f["statement"] for f in FACTS if f["dimension"] == d and not f.get("vague"))
    return scores


def stop_after_initial(e, sid, it, lt, scores=None):
    interview(e, sid, it, lt)
    e.score_plan(sid, it, "initial", scores or good_scores())


def save(e, sid, folder, name):
    folder.mkdir(exist_ok=True)
    events = events_of(e, sid)
    (folder / f"{name}.audit.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in events))
    (folder / f"{name}.head").write_text(events[-1]["hash"])
    return folder / f"{name}.audit.jsonl", folder / f"{name}.head"


def second(e):
    s = e.start_session(CARD_ID, "test-model")
    return s["session_id"], s["interviewer_token"], s["leader_token"]


def test_a_run_stopped_after_the_initial_score_is_graded(started, tmp_path, capsys):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(log), str(head)]) == 0
    out = capsys.readouterr().out
    assert "scores within 1 point of the key: 8 of 8" in out
    assert "initial verdict: 'Not ready', key expects 'Not ready': match" in out
    assert "not a held-out result" in out
    assert "honest gaps: 2 of 2" in out


def test_the_numbers_come_out_of_the_graders_functions(started, tmp_path):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    events = events_of(e, sid)
    card = json.loads((ROOT / f"evals/cards/{CARD_ID}.json").read_text())
    report = grade_initial.grade_initial(grade_initial.initial_run(events), card, KEY)
    quotes = sum(1 for d in good_scores().values() for k in ("quote", "cap_quote") if d.get(k))
    assert report["grounded"] == {"quotes": quotes, "ungrounded": 0, "where": []}
    assert report["honest_gaps"] == {"vague": 2, "overrated": []}
    assert report["agreement"]["agree"] == 8 and report["verdict"]["matches_key"]


def test_a_vague_dimension_scored_high_and_a_score_two_points_off_are_reported(started, tmp_path, capsys):
    e, sid, it, lt = started
    scores = good_scores()
    vague_fact = next(f["statement"] for f in FACTS if f["dimension"] == VAGUE)
    scores[VAGUE] |= {"score": 4, "quote": vague_fact}   # key says 2: two points off, and the quote is the vague words
    scores["rollout_and_gates"]["score"] = 2             # key says 4
    stop_after_initial(e, sid, it, lt, scores)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(log), str(head)]) == 0
    out = capsys.readouterr().out
    assert f"overrated: {VAGUE}" in out
    assert "scores within 1 point of the key: 6 of 8" in out and "rollout_and_gates got 2 want 4" in out


def test_a_folder_of_runs_is_graded_per_run_and_pooled(started, tmp_path, capsys):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    off = good_scores()
    off["rollout_and_gates"]["score"] = 2
    sid2, it2, lt2 = second(e)
    stop_after_initial(e, sid2, it2, lt2, off)
    save(e, sid, tmp_path / "runs", "r1")
    save(e, sid2, tmp_path / "runs", "r2")
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(tmp_path / "runs")]) == 0
    out = capsys.readouterr().out
    assert "Run r1.audit.jsonl:" in out and "Run r2.audit.jsonl:" in out
    assert "All 2 runs together:" in out and "scores within 1 point of the key: 15 of 16" in out
    assert "initial verdict matches the key: 2 of 2 runs" in out


def test_a_card_file_works_as_well_as_a_card_id(started, tmp_path):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    assert grade_initial.main(["x", str(ROOT / f"evals/cards/{CARD_ID}.json"), str(KEY_FILE), str(log), str(head)]) == 0


def test_a_run_that_never_reached_the_initial_score_is_refused(started, tmp_path, capsys):
    e, sid, it, lt = started
    interview(e, sid, it, lt)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(log), str(head)]) == 1
    assert "never reached the initial score" in capsys.readouterr().err


def test_one_refused_run_in_a_folder_means_nothing_is_graded(started, tmp_path, capsys):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    sid2, it2, lt2 = second(e)
    interview(e, sid2, it2, lt2)
    save(e, sid, tmp_path / "runs", "r1")
    save(e, sid2, tmp_path / "runs", "r2")
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(tmp_path / "runs")]) == 1
    captured = capsys.readouterr()
    assert "r2.audit.jsonl" in captured.err and "Run r1" not in captured.out


def test_a_changed_log_or_a_wrong_head_is_refused(started, tmp_path, capsys):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    head.write_text("0" * 64)
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(log), str(head)]) == 1
    assert "head" in capsys.readouterr().err
    log, head = save(e, sid, tmp_path / "runs", "r1")
    log.write_text(log.read_text().replace("Tell me more.", "Tell me less.", 1))
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(log), str(head)]) == 1
    assert "signature" in capsys.readouterr().err


def test_a_log_for_another_card_is_refused(started, tmp_path, capsys):
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    other = "card-11-ashgrove-partners"
    other_key = ROOT / f"evals/cards/answer_keys/{other}.json"
    assert grade_initial.main(["x", other, str(other_key), str(log), str(head)]) == 1
    assert f"not '{other}'" in capsys.readouterr().err


def test_a_card_and_key_from_different_scenarios_are_refused(tmp_path, capsys):
    other_key = ROOT / "evals/cards/answer_keys/card-11-ashgrove-partners.json"
    assert grade_initial.main(["x", CARD_ID, str(other_key), str(tmp_path)]) == 1
    assert "different scenarios" in capsys.readouterr().err


def test_help_prints_usage_and_exits_2(capsys):
    assert grade_initial.main(["x", "--help"]) == 2
    assert "Usage:" in capsys.readouterr().err
    assert grade_initial.main(["x", "only-one"]) == 2


def test_a_different_version_of_the_card_is_refused(started, tmp_path, capsys):
    """Dec 15 security review: a run is graded only against the card it was made with, and the output
    names the card and key it used."""
    e, sid, it, lt = started
    stop_after_initial(e, sid, it, lt)
    log, head = save(e, sid, tmp_path / "runs", "r1")
    changed = tmp_path / "card.json"
    card = json.loads((ROOT / "evals" / "cards" / f"{CARD_ID}.json").read_text())
    card["leader_script"]["facts"][0]["statement"] += " Edited."
    changed.write_text(json.dumps(card))
    assert grade_initial.main(["x", str(changed), str(KEY_FILE), str(log), str(head)]) == 1
    assert "different version of this card" in capsys.readouterr().err
    assert grade_initial.main(["x", CARD_ID, str(KEY_FILE), str(log), str(head)]) == 0
    assert "answer key sha256" in capsys.readouterr().out
