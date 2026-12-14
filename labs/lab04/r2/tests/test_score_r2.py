"""Offline checks for the T79 frozen-test scorecard (score_r2.report)."""
import hashlib
import json
import sys
from argparse import Namespace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "harness"))
import score_r2 as s  # noqa: E402


def pack(tmp_path, frozen=True, n=6):
    data, evidence = tmp_path / "pack", tmp_path / "evidence"
    (evidence / "main1").mkdir(parents=True)
    data.mkdir()
    rows = [{"id": "t" + str(i), "codebase": "payval" if i % 2 else "recon", "n_bugs": 2 + i % 3} for i in range(n)]
    text = "".join(json.dumps(r) + "\n" for r in rows)
    (data / "test.jsonl").write_text(text, encoding="utf-8", newline="\n")
    manifest = {"generator_version": "x", "files": {"test.jsonl": hashlib.sha256(text.encode("utf-8")).hexdigest()}}
    if frozen:
        manifest["frozen"] = {"at": "now"}
    (data / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return data, evidence, rows


def write_service(evidence, base, final):
    def step(run_id, scores):
        return {"run_id": run_id, "attempt": 1, "status": "completed", "result_counts": {"errored": 0},
                "items": [{"task_id": k, "score": v, "status": "pass" if v >= 0.5 else "fail"} for k, v in scores.items()]}
    steps = {"Step 0": step("r0", base), "Step 3": step("r3", final)}
    job = {"id": "ftjob-1", "eval": "eval-1", "status": "succeeded", "fine_tuned_model": "ft-model"}
    (evidence / "main1" / "training-submit.json").write_text(json.dumps({"response": {"id": "ftjob-1"}}), encoding="utf-8")
    (evidence / "main1" / "per-task.json").write_text(json.dumps(
        {"job": "ftjob-1", "eval": "eval-1", "job_status": "succeeded", "fine_tuned_model": "ft-model",
         "attempt_starts": [100], "attempt": 1, "step0_attempt": 1, "ambiguous_steps": [], "steps": steps}),
        encoding="utf-8")
    (evidence / "main1" / "collect.json").write_text(json.dumps({
        "job": job, "attempt_starts": [100], "reward_events": [
            {"step": 0, "full_valid_mean_reward": 0.4, "attempt": 1},
            {"step": 3, "full_valid_mean_reward": 0.6, "attempt": 1}]}), encoding="utf-8")


def test_report_pairs_step0_and_final_per_task(tmp_path, monkeypatch):
    data, evidence, rows = pack(tmp_path)
    monkeypatch.setattr(s, "DATA", data)
    monkeypatch.setattr(s, "EVIDENCE", evidence)
    base = {"t0": 0.0, "t1": 0.99, "t2": 0.0, "t3": 0.0, "t4": 1.0, "t5": 0.0}
    final = {"t0": 0.97, "t1": 0.99, "t2": 0.96, "t3": 0.0, "t4": 0.0, "t5": 0.98}
    write_service(evidence, base, final)
    value = s.report(Namespace(run="main1", tuned="tuned-main1", frontier="frontier"))
    service = value["service"]
    assert service["step0_pass"] == [2, 6] and service["final_pass"] == [4, 6]
    assert service["final_step"] == 3 and service["final_mean_reward"] == 0.6
    assert service["mcnemar"]["tuned_only_correct"] == 3 and service["mcnemar"]["base_only_correct"] == 1
    assert service["paired_bootstrap"]["difference"] == pytest.approx(2 / 6)
    assert value["deployed"] == {}


def test_report_refuses_missing_task_and_unfrozen_split(tmp_path, monkeypatch):
    data, evidence, rows = pack(tmp_path)
    monkeypatch.setattr(s, "DATA", data)
    monkeypatch.setattr(s, "EVIDENCE", evidence)
    write_service(evidence, {"t0": 1.0}, {"t0": 1.0})
    with pytest.raises(SystemExit, match="exactly once"):
        s.report(Namespace(run="main1", tuned="tuned-main1", frontier="frontier"))
    data2, _, _ = pack(tmp_path / "b", frozen=False)
    monkeypatch.setattr(s, "DATA", data2)
    with pytest.raises(SystemExit, match="not frozen"):
        s.frozen_test()


def test_frozen_hash_mismatch_is_refused(tmp_path, monkeypatch):
    data, evidence, rows = pack(tmp_path)
    monkeypatch.setattr(s, "DATA", data)
    (data / "test.jsonl").write_text('{"id": "changed"}\n', encoding="utf-8")
    with pytest.raises(SystemExit, match="frozen hash"):
        s.frozen_test()
