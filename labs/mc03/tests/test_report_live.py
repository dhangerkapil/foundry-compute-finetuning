"""Report-only integrity checks, including terminal incomplete captures."""
import copy
import json
from pathlib import Path
import tempfile

import pytest

from labs.mc03 import report_live as report


def load_fixture():
    rows = [{"batch_id": number, "arm": arm, "concurrency": 1, "repeat_id": "1", "case_id": case,
             "status": "attempted", "error": None, "latency_seconds": 1.0, "completion_tokens": 10,
             "input_safety": {"passed": True}, "output_safety": {"passed": True}, "finish_reason": "stop"}
            for number, arm in enumerate(("base", "adapter")) for case in ("one", "two")]
    batches = [{"batch_id": number, "arm": arm, "concurrency": 1, "repeat_id": "1", "batch_wall_seconds": 2.0}
               for number, arm in enumerate(("base", "adapter"))]
    return {"status": "complete", "configuration": {"concurrency": [1], "case_ids": ["one", "two"], "repeats": 1},
            "rows": rows, "batches": batches}


def test_load_report_pools_tokens_over_batch_wall():
    got = report.summarize_load(load_fixture())
    assert got["status"] == "complete"
    assert all(g["known_completion_tokens_per_second"] == 10 for g in got["groups"])


@pytest.mark.parametrize("mutation", ["missing", "unsafe_input", "unsafe_output"])
def test_report_cannot_repeat_complete_claim_for_incomplete_load(mutation):
    load = load_fixture()
    if mutation == "missing":
        load["rows"].pop()
    elif mutation == "unsafe_input":
        load["rows"][0]["input_safety"] = {"passed": None}
    else:
        load["rows"][0]["output_safety"] = {"passed": False}
    got = report.summarize_load(load)
    assert got["recorded_status"] == "complete" and got["status"] == "incomplete"


def test_unregistered_batch_is_rejected():
    load = load_fixture()
    load["batches"].append({"batch_id": 9, "arm": "unexpected", "concurrency": 1, "repeat_id": "1"})
    with pytest.raises(ValueError, match="outside"):
        report.summarize_load(load)


def teacher_fixture():
    return {"status": "complete", "requested": 1, "captured": 1, "successful": 1,
            "rows": [{"case_id": "one", "error": None, "finish_reason": "stop",
                      "input_safety": {"passed": True}, "output_safety": {"passed": True}}]}


def test_teacher_rejects_duplicate_cases_and_orphan_student_bytes():
    teacher = teacher_fixture()
    teacher.update(requested=2, captured=2, successful=2)
    teacher["rows"].append(copy.deepcopy(teacher["rows"][0]))
    with pytest.raises(ValueError, match="identities"):
        report.summarize_teacher(teacher, None, None)
    with pytest.raises(ValueError, match="without a manifest"):
        report.summarize_teacher(teacher_fixture(), None, b"{}\n")


@pytest.mark.parametrize("tamper", ["teacher", "student"])
def test_teacher_student_hash_tampering_is_rejected(tamper):
    teacher = teacher_fixture()
    student_bytes = b"{}\n"
    student = {"teacher_capture_sha256": report._sha(json.dumps(teacher, sort_keys=True).encode()),
               "student_train_sha256": report._sha(student_bytes), "captured": 1, "accepted": 1,
               "rejected": 0, "decisions": [{"case_id": "one", "accepted": True, "reasons": []}],
               "training_status": "not_submitted", "evaluation_status": "not_performed"}
    assert report.summarize_teacher(teacher, student, student_bytes)["student_status"] == "hash_and_counts_verified"
    if tamper == "teacher":
        teacher["rows"][0]["response"] = "changed after acceptance"
    else:
        student_bytes = b'{"changed": true}\n'
    with pytest.raises(ValueError, match="bound|match"):
        report.summarize_teacher(teacher, student, student_bytes)


def test_hosting_includes_guard_cleanup_after_summary():
    summary = {"hosting_estimate": {"hours": 0.2, "estimate_usd": 0.8, "gpus": 2, "usd_per_gpu_hour": 2}}
    got = report.hosting_from_lifecycle(summary, {"create_requested_at": "2026-12-15T00:00:00Z"},
                                        "2026-12-15T02:00:00Z")
    assert got["hours"] == 2 and got["estimate_usd"] == 8


def test_owner_deleted_terminal_incomplete_run_can_be_reported(monkeypatch):
    # Use this repo's ignored scratch directory, because the exporter refuses
    # paths outside its own repository. No actual live directory is touched.
    scratch = report.ROOT / "outputs"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="test-mc3-report-", dir=scratch) as directory:
        live, out = Path(directory) / "live", Path(directory) / "report"
        live.mkdir()
        lifecycle = {"status": "deleted", "create_requested_at": "2026-12-15T00:00:00Z",
                     "teardown": {"target": {"already_absent_at": "2026-12-15T01:00:00Z"}}}
        summary = {"status": "interrupted_by_owner", "finished_at": "2026-12-15T00:50:00Z",
                   "hosting_estimate": {"gpus": 2, "usd_per_gpu_hour": 2}}
        for name, data in (("lifecycle.json", lifecycle), ("summary.json", summary)):
            (live / name).write_text(json.dumps(data), encoding="utf-8")
        originals = {p.name: p.read_bytes() for p in live.iterdir()}
        monkeypatch.setattr(report, "render", lambda data, path: path.write_bytes(b"offline chart fixture"))
        result = report.build(live, out)
        saved = json.loads((out / "report.json").read_text(encoding="utf-8"))
        assert result["run_status"] == "interrupted_by_owner"
        assert saved["target_absence_evidence"] == "already_absent_at"
        assert saved["hosting_estimate"]["estimate_usd"] == 4
        assert saved["load"]["status"] == "not_captured" and saved["teacher"]["status"] == "not_captured"
        assert originals == {p.name: p.read_bytes() for p in live.iterdir()}


@pytest.fixture
def terminal_live(tmp_path, monkeypatch):
    # Keep repo source hashing real while allowing isolated pytest paths.
    original_root = report.ROOT
    scratch = original_root / "outputs"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="test-mc3-report-", dir=scratch) as directory:
        live, out = Path(directory) / "live", Path(directory) / "report"
        live.mkdir()
        (live / "lifecycle.json").write_text(json.dumps({"status": "deleted", "teardown": {
            "target": {"confirmed_absent_at": "2026-12-15T01:00:00Z"}}}), encoding="utf-8")
        (live / "summary.json").write_text(json.dumps({"status": "incomplete", "finished_at":
            "2026-12-15T01:00:00Z"}), encoding="utf-8")
        monkeypatch.setattr(report, "render", lambda data, path: path.write_bytes(b"offline chart fixture"))
        yield live, out


@pytest.mark.parametrize("lifecycle", [
    {"status": "running", "teardown": {"target": {"confirmed_absent_at": "2026-12-15T01:00:00Z"}}},
    {"status": "deleted", "teardown": {"target": {}}},
])
def test_report_rejects_nonterminal_or_unconfirmed_cleanup(terminal_live, lifecycle):
    live, out = terminal_live
    (live / "lifecycle.json").write_text(json.dumps(lifecycle), encoding="utf-8")
    with pytest.raises(ValueError, match="confirmed target absence"):
        report.build(live, out)
    assert not out.exists()


def test_report_does_not_overwrite_different_existing_output(terminal_live):
    live, out = terminal_live
    report.build(live, out)
    (out / "README.md").write_bytes(b"preserve existing report")
    originals = {p.name: p.read_bytes() for p in out.iterdir()}
    with pytest.raises(FileExistsError, match="Preserving different existing report"):
        report.build(live, out)
    assert originals == {p.name: p.read_bytes() for p in out.iterdir()}


def test_before_load_telemetry_is_hashed_and_separate(terminal_live):
    live, out = terminal_live
    for phase, count in (("before-load", 2), ("active", 5)):
        for kind in ("target", "adapter"):
            receipt = {"target": f"example-{kind}", "resource_kind": kind, "token_status": "observed",
                       "gpu_status": "not_observed", "scopes": {"account": {"status": "queried", "metrics": {
                           "OutputTokens": {"kind": "token", "status": "observed", "sample_count": 1, "total": count}}}}}
            (live / f"metrics-{kind}-{phase}.json").write_text(json.dumps(receipt), encoding="utf-8")
    report.build(live, out)
    saved = json.loads((out / "report.json").read_text(encoding="utf-8"))
    for kind in ("target", "adapter"):
        assert saved["metrics_before_load"][kind]["scopes"]["account"]["metrics"]["OutputTokens"]["total"] == 2
        assert saved["metrics"][kind]["scopes"]["account"]["metrics"]["OutputTokens"]["total"] == 5
        path = live / f"metrics-{kind}-before-load.json"
        source = next(s for s in saved["sources"] if s["path"].endswith(path.name))
        assert source["sha256"] == report._sha(path.read_bytes())
        assert path.name not in saved["missing_inputs"]
    assert "Before load" in (out / "README.md").read_text(encoding="utf-8")


def test_legacy_adapter_scope_is_not_evidence_of_gpu_unavailability():
    got = report.summarize_metrics({"gpu_status": "not_observed", "scopes": {
        "target": {"status": "definitions_unavailable", "definitions_http_status": 404, "metrics": {}}}},
        resource_kind="adapter")
    assert got["scopes"]["target"]["status"] == "invalid_adapter_resource_scope"
    assert got["scopes"]["target"]["recorded_status"] == "definitions_unavailable"


def test_reconciliation_preserves_runner_failure_while_verifying_evidence():
    summary = {"status": "incomplete", "cleanup_status": None}
    before = copy.deepcopy(summary)
    got = report.reconcile_status(summary, {"status": "complete"}, {
        "status": "complete", "student_status": "hash_and_counts_verified", "accepted": 12})
    assert got["recorded_run_status"] == "incomplete" and got["recorded_cleanup_status"] is None
    assert got["verified_measurement_evidence"] == "complete"
    assert "no status field" in got["explanation"]
    assert summary == before


def test_reconciliation_never_completes_missing_measurements():
    got = report.reconcile_status({"status": "incomplete", "cleanup_status": None},
                                  {"status": "incomplete"}, {"status": "not_captured"})
    assert got["verified_measurement_evidence"] == "incomplete"
    assert "no status field" not in got["explanation"]
