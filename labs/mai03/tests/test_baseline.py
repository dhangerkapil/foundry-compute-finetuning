"""Offline checks of the R0 and gate 1 record (baseline.py). Fixture splits only; nothing reaches Azure."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import baseline as b  # noqa: E402
import serving as s  # noqa: E402
from fsi_ft.ledger import ExperimentLedger  # noqa: E402
from fsi_ft.splits import SPLIT_NAMES, build_contract, freeze_evaluation_policy, input_identity  # noqa: E402

TRAIN = s.ROOT / "data" / "packs" / "mai-code-repair-r2" / "train.jsonl"


@pytest.fixture
def climb(tmp_path):
    """A fixture contract whose development split is 20 real task rows (from train), with a frozen policy."""
    rows = [json.loads(line) for line in TRAIN.read_text(encoding="utf-8").splitlines()[:20]]
    paths = {}
    for split in SPLIT_NAMES:
        paths[split] = tmp_path / f"{split}.jsonl"
        lines = [json.dumps(r) for r in rows] if split == "development" else \
            [json.dumps({"input": f"{split} case {i}"}) for i in range(8)]
        paths[split].write_text("\n".join(lines) + "\n", encoding="utf-8")
    contract = build_contract(paths, {name: 0 for name in SPLIT_NAMES}, root=tmp_path,
                              provenance={"development_dataset_type": "synthetic", "sealed_final_dataset_type": "synthetic"})
    (tmp_path / "contract.json").write_text(json.dumps(contract), encoding="utf-8")
    ids = [input_identity(r) for r in rows]
    freeze_evaluation_policy(contract, root=tmp_path, output=tmp_path / "policy", policy={
        "metric": "reward", "minimum_gain": 0, "pass_threshold": .5, "agent": True, "fixture": True,
        "slice_cases": {"first": ids[:10], "second": ids[10:]}, "n_resamples": 1000,
        "sla": {"max_cost_per_accepted_usd": 1, "max_latency_p95_seconds": 600},
        "escalation_flags": {"applicable": False, "reason": "Code repair has no escalation labels"}})
    return tmp_path, rows


def summary(rows, failing=8, **change):
    """3 rollouts per case; the first `failing` cases fail every rollout."""
    detail = [{"case_id": r["id"], "row_sha256": s.digest(r), "repeat_id": k, "score": 0.0 if i < failing else 1.0,
               "outcome": "incorrect" if i < failing else "passed"} for k in range(3) for i, r in enumerate(rows)]
    return {"split": "development", "package_sha256": s.digest(s.package()), "episodes_detail": detail, **change}


def record(tmp_path, value):
    (tmp_path / "summary.json").write_text(json.dumps(value), encoding="utf-8")
    return b.record(tmp_path / "summary.json", tmp_path / "contract.json", tmp_path / "policy" / "evaluation-policy.json",
                    tmp_path / "ledger", root=tmp_path)


def test_r0_is_recorded_once_as_the_baseline_and_the_rft_gate_1(climb):
    tmp_path, rows = climb
    row = record(tmp_path, summary(rows))
    assert row["kind"] == "baseline" and row["configuration"]["rft"] is True
    assert row["gates"]["G1"]["passed"] is True  # 8 of 20 cases fail: 40 percent, inside 25 to 50
    assert row["package"]["model"] == s.MODEL and row["package"]["job_id"] == b.JOB
    assert row["package"]["prompt_hash"] == s.digest(s.package())
    assert len(ExperimentLedger(tmp_path / "ledger").read()) == 1


def test_too_little_headroom_is_recorded_as_a_failed_gate_1(climb):
    tmp_path, rows = climb
    row = record(tmp_path, summary(rows, failing=2))
    assert row["gates"]["G1"]["passed"] is False


@pytest.mark.parametrize("change, message", [
    ({"split": "validation"}, "development summary"),
    ({"package_sha256": "0" * 64}, "another package"),
])
def test_a_summary_of_another_split_or_package_is_refused(climb, change, message):
    tmp_path, rows = climb
    with pytest.raises(ValueError, match=message):
        record(tmp_path, summary(rows, **change))
    assert not (tmp_path / "ledger" / "ledger.jsonl").exists()


@pytest.mark.parametrize("scored", ["edited", "missing"])
def test_episodes_scored_on_other_rows_under_the_same_ids_are_refused(climb, scored):
    """F834: the contract's development rows are bound to the scored rows by content, not by id alone."""
    tmp_path, rows = climb
    value = summary(rows)
    edited = {**rows[3], "messages": rows[3]["messages"] + [{"role": "user", "content": "recalibrated"}]}
    for e in value["episodes_detail"]:
        if e["case_id"] == rows[3]["id"]:
            e["row_sha256"] = s.digest(edited) if scored == "edited" else None
    with pytest.raises(ValueError, match="rows other than the contract's"):
        record(tmp_path, value)
    assert not (tmp_path / "ledger" / "ledger.jsonl").exists()


def test_an_ungraded_episode_must_be_rerun_first(climb):
    tmp_path, rows = climb
    value = summary(rows)
    value["episodes_detail"][5].update(outcome="stopped", score=0.0)
    with pytest.raises(ValueError, match="no grade"):
        record(tmp_path, value)


def test_every_case_needs_each_rollout_once(climb):
    tmp_path, rows = climb
    value = summary(rows)
    value["episodes_detail"].pop()
    with pytest.raises(ValueError, match="rollouts 0 to 2"):
        record(tmp_path, value)


def test_development_reads_the_frozen_test_file():
    assert s.rows("development") == [json.loads(line) for line in
                                     (s.PACK / "test.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert "R0" in s.KIND["development"] and "not a gate record" in s.KIND["validation"]
