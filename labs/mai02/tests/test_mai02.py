"""Offline checks of the MAI-2 companion module. It reads committed evidence only; nothing reaches Azure."""
import json
import shutil
import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mai02 as m  # noqa: E402


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("MAI-2 offline code opened a socket")
    monkeypatch.setattr(socket.socket, "connect", refuse)


@pytest.fixture(scope="module")
def rows():
    return m.load_test_rows()


@pytest.fixture(scope="module")
def replayed(rows):
    return m.regrade(0, rows), m.regrade(m.FINAL_STEP, rows)


def test_frozen_test_rows_match_the_manifest_hash(rows):
    assert len(rows) == 40
    assert {r["split"] for r in rows} == {"test"}


def test_a_tampered_test_file_is_refused(monkeypatch, tmp_path):
    shutil.copytree(m.REPLAY, tmp_path / "main2")
    path = tmp_path / "main2" / "test.jsonl"
    path.write_bytes(path.read_bytes().replace(b"Incident", b"Incldent", 1))
    monkeypatch.setattr(m, "REPLAY", tmp_path / "main2")
    with pytest.raises(ValueError, match="frozen hash"):
        m.load_test_rows()


def test_the_reference_repair_passes_and_the_unchanged_files_fail(rows):
    row = rows[0]
    good = m.grade(m.reference_answer(row), row)
    bad = m.grade(m.unchanged_answer(row), row)
    assert good["outcome"] == "passed" and good["reward"] > 0.95 and good["passed"] == good["total"]
    assert bad["outcome"] == "incorrect" and bad["reward"] == 0.0 and bad["passed"] < bad["total"]


def test_task_summary_reports_unreported_defects(rows):
    s = m.task_summary(rows[0])
    assert s["defects"] >= s["not_in_ticket"] >= 0
    assert s["hidden_tests"] == len(rows[0]["hidden_tests"])
    assert m.ticket(rows[0]).startswith("Incident")


def test_replay_reproduces_the_committed_scorecard(replayed):
    base, tuned = replayed
    card = json.loads((m.MAIN2 / "scorecard.json").read_text(encoding="utf-8"))["service"]
    sb, st = m.summary(base), m.summary(tuned)
    assert [sb["passed"], sb["tasks"]] == card["step0_pass"]
    assert [st["passed"], st["tasks"]] == card["final_pass"]
    assert sb["wilson95"] == card["step0_wilson95"] and st["wilson95"] == card["final_wilson95"]
    assert sb["mismatches_with_service"] == [] and st["mismatches_with_service"] == []
    paired = m.paired_result(base, tuned)
    boot = card["paired_bootstrap"]
    assert paired["ci95"] == [round(boot["ci_low"], 4), round(boot["ci_high"], 4)]
    assert paired["conclusion"] == boot["conclusion"] == "no significant difference"
    assert paired["mcnemar"] == card["mcnemar"]


def test_paired_result_refuses_different_task_sets(replayed):
    base, tuned = replayed
    with pytest.raises(ValueError):
        m.paired_result(base, dict(list(tuned.items())[:-1]))


def test_reward_curve_covers_every_step():
    curve = m.reward_curve()
    assert list(curve) == list(range(m.FINAL_STEP + 1))
    assert all(0 <= v <= 1 for v in curve.values())


def test_the_curve_plot_writes_a_file(tmp_path):
    out = tmp_path / "curve.png"
    m.plot_reward_curve(path=out)
    assert out.stat().st_size > 0


def test_tuned_request_uses_the_developer_role_and_an_explicit_effort(rows):
    body = m.tuned_request(rows[0], "my-tuned-deployment")
    assert [x["role"] for x in body["messages"]] == ["developer", "user"]
    assert body["reasoning_effort"] == "low" and body["max_completion_tokens"] == 16000
    assert rows[0]["messages"][0]["role"] == "system"  # the frozen row itself is not changed


def test_serving_lessons_keep_every_setting_and_label_it():
    lessons = m.serving_lessons()
    assert [x.get("passed") for x in lessons] == [1, 3, None, 20]
    assert lessons[2]["decision"]["winner"] == {"role": "developer", "reasoning_effort": "low"}
    assert "not a gain" in lessons[3]["use"]


def test_rft_request_is_the_committed_main2_recipe():
    req = m.rft_request()
    assert req["model"] == "MAI-Code-1.1-Flash-2026-09-15"
    assert req["hyperparameters"]["n_epochs"] == 1
    assert req["rows"] == {"train.jsonl": 83, "validation.jsonl": 40}
    assert req["billed_hours"] == 11.25
