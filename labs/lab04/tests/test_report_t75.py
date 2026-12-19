"""A retry report must not relabel or overwrite the first attempt's evidence."""
import json

import pytest

from labs.lab04 import report_t75 as report


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def attempts(tmp_path, monkeypatch):
    evidence = tmp_path / "evidence"
    data = tmp_path / "data"
    data.mkdir()
    records = [{"id": f"case-{i}", "cohort": "synthetic" if i < 10 else "realistic"} for i in range(20)]
    (data / "test.jsonl").write_text("\n".join(json.dumps(row) for row in records), encoding="utf-8")
    monkeypatch.setattr(report, "EVIDENCE", evidence)
    monkeypatch.setattr(report, "DATA", data)
    put(evidence / "manifest.json", {"expected_evaluation_contract": {"frozen": True}})
    request = {"model": {"model_id": "MAI-Code-1.1-Flash", "version": "2026-09-15"},
               "hyperparameters": {"eval_interval": 1}, "data_sha256": {"test.jsonl": report.sha(data / "test.jsonl")},
               "prepared_sha256": {"train.jsonl": "frozen"}, "grader_sha256": "configured-grader",
               "grader_source_sha256": "unchanged-executable-grader"}
    for key, job_id, status, billed in (("t75", "ftjob-first", "failed", 0),
                                        ("t75-retry1", "ftjob-retry", "running", None)):
        folder = evidence / key
        job = {"id": job_id, "created_at": 100 if key == "t75" else 200,
               "status": status, "fine_tuned_model": None, "trained_tokens": None,
               "error": {"message": "First attempt missing pass threshold"} if key == "t75" else None}
        put(folder / "training-submit.json", {"response": job})
        put(folder / "training-status.json", job)
        put(folder / "training-request.json", request)
        put(folder / "telemetry.json", {"job_id": job_id})
        put(folder / "accounting-summary.json", {"job_id": job_id,
            "service_billing": {"billed_job_hours": billed}})
        put(folder / "preparation.json", {})
        put(folder / "pricing.json", {})
    put(evidence / "t75/serving-outcome.json", {"job_id": "ftjob-first", "status": "no_final_model"})
    put(evidence / "t75/artifact-cleanup.json", {"job_id": "ftjob-first", "status": "complete"})
    put(evidence / "t75-retry1/retry-payload-diff.json", {
        "outgoing_contract": {"method": {"reinforcement": {"grader": {"pass_threshold": 0.5}}}}})
    (evidence / "t75/README.md").write_text("Original attempt stays unchanged.\n", encoding="utf-8")
    return evidence, records


def test_retry_report_links_to_selected_run_and_preserves_first_attempt(attempts):
    evidence, _ = attempts
    original = {path.name: path.read_bytes() for path in (evidence / "t75").iterdir()}
    result = report.build(run_key="t75-retry1")
    scorecard = (evidence / "scorecard.md").read_text(encoding="utf-8")
    readme = (evidence / "README.md").read_text(encoding="utf-8")
    manifest = report.read(evidence / "manifest.json")
    assert result["run_key"] == "t75-retry1"
    assert result["job_status"] == "running"
    assert "[Accepted job](t75-retry1/training-submit.json)" in scorecard
    assert "[saved telemetry](t75-retry1/telemetry.json)" in scorecard
    assert "[accounting summary](t75-retry1/accounting-summary.json)" in scorecard
    assert "[First attempt](t75/training-status.json) | `ftjob-first` | failed | 0.000 | No final model" in scorecard
    assert "[Q34 corrected retry](t75-retry1/report-status.json) | `ftjob-retry` | running | UNREPORTED | Not yet reported" in scorecard
    assert "[our test subscription probe](t75/mai-code-2-probe.json)" in readme
    assert "Q34 authorizes this one corrected retry" in scorecard
    assert "This run's archive and cleanup are not yet recorded as complete" in scorecard
    assert "This run's uploaded files are archived and deleted" not in scorecard
    assert manifest["service_telemetry"] == "t75-retry1/telemetry.json"
    assert [row["run_key"] for row in manifest["attempts"]] == ["t75", "t75-retry1"]
    assert "t75/training-status.json" in manifest["input_sha256"]
    assert "t75-retry1/training-submit.json" in manifest["input_sha256"]
    assert "t75-retry1/training-status.json" not in manifest["input_sha256"]
    assert "t75-retry1/report-status.json" in manifest["input_sha256"]
    # Polling is allowed to advance the live status without invalidating the
    # report's explicit, captured snapshot.
    put(evidence / "t75-retry1/training-status.json", {"id": "ftjob-retry", "status": "running", "created_at": 200, "observed_at": "later"})
    assert report.sha(evidence / "t75-retry1/report-status.json") == manifest["input_sha256"]["t75-retry1/report-status.json"]
    assert {path.name: path.read_bytes() for path in (evidence / "t75").iterdir()} == original


def test_retry_failure_reason_comes_from_current_job(attempts):
    evidence, _ = attempts
    path = evidence / "t75-retry1/training-status.json"
    job = report.read(path)
    job.update(status="failed", error={"message": "Current retry GPU allocation failed"})
    put(path, job)
    report.build("t75-retry1")
    scorecard = (evidence / "scorecard.md").read_text(encoding="utf-8")
    assert "Service error: `Current retry GPU allocation failed`" in scorecard
    assert "First attempt missing pass threshold" not in scorecard
    assert "No second job was submitted" not in scorecard


def test_evaluation_source_uses_selected_folder(attempts):
    evidence, records = attempts
    put(evidence / "t75-retry1/tuned.json", {"complete": True,
        "dataset_sha256": report.sha(report.DATA / "test.jsonl"), "model": "tuned-retry-model",
        "deployment": "retry-deployment", "rows": [{**row, "pass_at_1": True, "status": "ok"} for row in records]})
    measured = report.evaluations(evidence / "t75-retry1")
    assert measured["tuned"]["source"] == "t75-retry1/tuned.json"
    assert measured["tuned"]["cohorts"]["all"]["n"] == 20


@pytest.mark.parametrize("key", ["../t75", "T75", "t75/other", "successor", "t75-retry2"])
def test_only_two_authorized_run_folders_can_use_no_base_report(key):
    with pytest.raises(ValueError, match="Run key|authorized only"):
        report.build(key)


def test_retry_rejects_cross_run_accounting(attempts):
    evidence, _ = attempts
    put(evidence / "t75-retry1/accounting-summary.json", {"job_id": "ftjob-first"})
    with pytest.raises(ValueError, match="different accepted job"):
        report.build("t75-retry1")


def test_retry_rejects_a_changed_executable_grader(attempts):
    evidence, _ = attempts
    path = evidence / "t75-retry1/training-request.json"
    request = report.read(path)
    request["grader_source_sha256"] = "different-source"
    put(path, request)
    with pytest.raises(ValueError, match="executable grader source"):
        report.build("t75-retry1")
