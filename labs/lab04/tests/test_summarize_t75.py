"""Telemetry and cost estimates must not turn missing data into model evidence."""
from copy import deepcopy
import json

import pytest

from labs.lab04 import summarize_t75 as summary


def event(step, reward, *, kind="validation", created_at=None):
    field = "valid_reward_mean" if kind == "validation" else "train_mean_reward"
    return {"id": f"event-{kind}-{step}", "type": "metrics", "created_at": created_at or 1000 + step,
            "data": {"step": step, field: reward}}


def phase(message, at):
    return {"id": f"phase-{at}", "created_at": at, "type": "message", "message": message}


def test_sparse_validation_keeps_actual_steps_and_missing_values_absent():
    events = [event(5, .6), event(1, .5), event(3, .8, kind="training")]
    rows = [("csv:result-file-owned.csv:row2", {"step": "1", "full_valid_mean_reward": "0.5", "train_mean_reward": "0.9"}),
            ("csv:result-file-owned.csv:row3", {"step": "2", "full_valid_mean_reward": "", "train_mean_reward": "0.8"})]
    points = summary.reward_points(events, rows)
    assert [(p["step"], p["reward"]) for p in points["validation"]] == [(1, .5), (5, .6)]
    assert len(points["validation"][0]["observations"]) == 2
    assert [p["step"] for p in points["training"]] == [1, 2, 3]


def test_validation_step_zero_must_exist_in_source():
    assert summary.reward_points([event(0, .4)], [])["validation"][0]["step"] == 0
    assert not any(p["step"] == 0 for p in summary.reward_points([event(1, .4)], [])["validation"])


def test_nested_event_scores_preserve_outer_step_without_duplicate_points():
    nested = {"id": "event-nested", "type": "metrics", "created_at": 1005,
              "data": {"step": 5, "valid_reward_mean": .5,
                       "scores": {"valid_reward_mean": .5, "train_mean_reward": .7}}}
    points = summary.reward_points([nested], [("csv:result.csv:row2", {
        "step": "5", "full_valid_mean_reward": "0.5", "train_mean_reward": "0.7"})])
    assert [(p["step"], p["reward"]) for p in points["validation"]] == [(5, .5)]
    assert [(p["step"], p["reward"]) for p in points["training"]] == [(5, .7)]
    assert {x["field"] for x in points["validation"][0]["observations"]} == {
        "valid_reward_mean", "scores.valid_reward_mean", "full_valid_mean_reward"}


def test_nested_event_step_conflict_is_rejected():
    nested = {"id": "event-nested", "data": {"step": 5, "scores": {"step": 6, "valid_reward_mean": .5}}}
    with pytest.raises(ValueError, match="Conflicting outer and nested"):
        summary.reward_points([nested], [])


def test_conflicting_csv_and_event_values_are_not_silently_selected():
    with pytest.raises(ValueError, match="Conflicting"):
        summary.reward_points([event(1, .2)], [("csv:result.csv:row2", {"step": 1, "full_valid_mean_reward": .8})])


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -0.1, 1.1, True])
def test_invalid_reward_never_becomes_a_chart_point(value):
    with pytest.raises(ValueError):
        summary.reward_points([event(1, value)], [])


def test_incomplete_event_page_cannot_establish_first_evaluation():
    with pytest.raises(ValueError, match="Incomplete"):
        summary.event_rows({"response": {"data": [event(1, .5)], "has_more": True}})


def test_duration_excludes_only_paired_explicit_pauses_and_keeps_wall_time():
    job = {"created_at": 100, "finished_at": 1000, "status": "succeeded"}
    events = [phase("Job started.", 180), phase("Finetuning started.", 200),
              phase("Training paused.", 300), phase("Training resumed.", 400),
              phase("Model creation started.", 800)]
    value = summary.timeline(job, events)
    assert value["start"]["at"] == 200
    assert value["end"]["at"] == 800
    assert value["training_timeline_proxy_seconds"] == 500
    assert value["known_paired_pause_seconds"] == 100
    assert value["creation_to_finish_seconds"] == 900


def test_unmatched_pause_is_disclosed_but_no_duration_is_invented():
    job = {"created_at": 100, "finished_at": 1000, "status": "cancelled"}
    events = [phase("Finetuning started.", 200), phase("Training paused.", 600)]
    value = summary.timeline(job, events)
    assert value["training_timeline_proxy_seconds"] == 800
    assert value["known_paired_pause_seconds"] == 0
    assert len(value["unpaired_pause_events"]) == 1
    assert value["end"]["kind"] == "terminal_finish_proxy"


def test_finish_without_training_start_does_not_establish_training_hours():
    value = summary.timeline({"created_at": 100, "finished_at": 1000, "status": "failed"}, [])
    assert value["training_timeline_proxy_seconds"] is None
    assert value["creation_to_finish_seconds"] == 900


def test_specific_training_start_excludes_earlier_import_and_gpu_queue():
    job = {"created_at": 100, "finished_at": 1000, "status": "succeeded"}
    events = [phase("Finetuning started.", 200), phase("Data Import started.", 200),
              phase("Job queued, waiting for GPUs.", 250), phase("Training started.", 600),
              phase("Training completed.", 900)]
    value = summary.timeline(job, events)
    assert value["start"]["kind"] == "training_start"
    assert value["start"]["at"] == 600
    assert value["training_timeline_proxy_seconds"] == 300
    assert any(x["kind"] == "finetuning_start_proxy" for x in value["observations"])


def test_running_job_without_finished_timestamp_has_no_complete_duration():
    value = summary.timeline({"created_at": 100, "finished_at": None, "status": "running"},
                             [phase("Finetuning started.", 200), event(1, .5)])
    assert value["training_timeline_proxy_seconds"] is None
    assert value["creation_to_finish_seconds"] is None


def test_job_running_fallback_is_labeled_as_a_proxy():
    value = summary.timeline({"created_at": 100, "finished_at": 1000, "status": "succeeded"},
                             [phase("Job started.", 200)])
    assert value["start"]["kind"] == "running_proxy"
    assert value["training_timeline_proxy_seconds"] == 800


def test_elapsed_and_ambiguous_duration_fields_are_not_billing():
    value = summary.service_billing({"created_at": 100, "finished_at": 1000,
                                     "trained_tokens": 999, "training_duration": 800,
                                     "billed_duration": 700})
    assert value["billed_duration_seconds"] is None
    assert value["billed_job_hours"] is None
    assert value["status"] == "not_reported"
    assert value["raw_billing_or_duration_fields"]["billed_duration"] == 700


def test_explicit_service_billed_seconds_are_used_but_not_called_invoice():
    value = summary.service_billing({"usage": {"billed_duration_seconds": 5400}})
    assert value["billed_job_hours"] == 1.5
    assert value["invoice_verified"] is False
    assert value["fields_used"][0]["field"] == "job.usage.billed_duration_seconds"


def test_conflicting_service_billing_units_require_reconciliation():
    with pytest.raises(ValueError, match="Conflicting"):
        summary.service_billing({"billed_duration_seconds": 5400, "billed_job_hours": 9})


def test_zero_billed_hours_event_preserves_exact_provenance_without_invoice_claim():
    billed = phase("Training hours billed: 0.000", 1000)
    value = summary.service_billing({"status": "failed"}, [billed])
    assert value["billed_duration_seconds"] == 0
    assert value["billed_job_hours"] == 0
    assert value["status"] == "service_reported_duration_not_invoice"
    assert value["invoice_verified"] is False
    assert value["fields_used"] == []
    assert value["events_used"] == [{
        "source": "event:phase-1000", "event_id": "phase-1000", "field": "message",
        "message": "Training hours billed: 0.000", "created_at": 1000,
        "raw": "0.000", "unit": "hours", "hours": 0.0, "seconds": 0.0,
    }]


def test_agreeing_billing_field_and_events_retain_all_sources():
    value = summary.service_billing({"usage": {"billed_duration_seconds": 5400}}, [
        phase("Training hours billed: 1.500", 900),
        phase("Training hours billed: 1.500", 1000),
    ])
    assert value["billed_job_hours"] == 1.5
    assert len(value["fields_used"]) == 1
    assert len(value["events_used"]) == 2


@pytest.mark.parametrize("job,events", [
    ({"billing": {"billed_job_hours": 1}}, [phase("Training hours billed: 0.000", 1000)]),
    ({}, [phase("Training hours billed: 0.000", 900), phase("Training hours billed: 0.001", 1000)]),
])
def test_conflicting_billing_events_or_fields_require_reconciliation(job, events):
    with pytest.raises(ValueError, match="Conflicting service-reported"):
        summary.service_billing(job, events)


@pytest.mark.parametrize("hours", ["-0.001", "nan", "inf", "unknown", ""])
def test_invalid_explicit_billed_hours_event_is_rejected(hours):
    with pytest.raises(ValueError, match="Training hours billed event"):
        summary.service_billing({}, [phase("Training hours billed: " + hours, 1000)])


def test_elapsed_estimated_and_unitless_messages_do_not_establish_billing():
    events = [phase(message, 1000 + index) for index, message in enumerate([
        "Training hours: 0.500", "Training billed: 0.500", "Estimated training hours billed: 0.500",
        "Elapsed hours: 0.500", "Training duration: 1800",
    ])]
    value = summary.service_billing({}, events)
    assert value["billed_job_hours"] is None
    assert value["events_used"] == []
    assert value["status"] == "not_reported"


@pytest.fixture
def receipts(tmp_path):
    job = {"id": "ftjob-owned", "created_at": 100, "finished_at": 1000, "status": "succeeded",
           "model": "MAI-Code-1.1-Flash-2026-09-15", "trainingType": "developerTier",
           "training_file": "file-training", "validation_file": "file-validation",
           "result_files": ["file-result"], "trained_tokens": 12345}
    summary.write(tmp_path / "training-status.json", job)
    summary.write(tmp_path / "training-submit.json", {"response": deepcopy(job)})
    summary.write(tmp_path / "training-request.json", {
        "training_file": "file-training", "validation_file": "file-validation",
        "counts": {"train": 40, "validation": 10, "test": 20}, "training_allowance_usd": 120})
    summary.write(tmp_path / "training-events.json", [phase("Finetuning started.", 200), event(1, .4), event(5, .5)])
    summary.write(tmp_path / "pricing.json", {"source": "https://prices.azure.com/api/retail/prices",
        "retained_items": [{"skuName": "MAI code flash 11 RFT Dev", "type": "Consumption", "currencyCode": "USD",
                            "unitOfMeasure": "1 Hour", "unitPrice": 40, "meterName": "MAI code flash 11 RFT Dev Unit"}]})
    (tmp_path / "result-file-result.csv").write_text(
        "step,train_mean_reward,full_valid_mean_reward\n1,0.5,0.4\n2,0.6,\n5,0.7,0.5\n", encoding="utf-8")
    # A result from another run must never contribute to this run's graph.
    (tmp_path / "result-unrelated.csv").write_text("step,full_valid_mean_reward\n0,1\n", encoding="utf-8")
    return tmp_path


def test_end_to_end_summary_keeps_reward_cost_and_quality_boundaries(receipts):
    result = summary.summarize(receipts, plot=False)
    telemetry = summary.load(receipts / "telemetry.json")
    accounting = summary.load(receipts / "accounting-summary.json")
    assert result["step_zero_validation_reported"] is False
    assert result["validation_points"] == 2
    assert telemetry["first_validation"]["step"] == 1
    assert telemetry["final_observed_validation"]["step"] == 5
    assert telemetry["observed_first_to_final_reward_difference"] == pytest.approx(.1)
    assert telemetry["paired_ci95"] is None
    assert "no paired significance test" in telemetry["significance"]
    assert telemetry["frozen_test_tasks"] == 20
    assert accounting["service_billing"]["billed_job_hours"] is None
    assert accounting["training_timeline_estimate_job_hours"] == pytest.approx(800 / 3600)
    assert accounting["training_timeline_estimate_usd"] == pytest.approx(800 / 3600 * 40)
    assert accounting["wall_clock_hours"] == .25
    assert accounting["trained_tokens"] == 12345
    assert accounting["trained_tokens_are_pricing_basis"] is False
    assert accounting["completion_cost_established"] is False
    assert accounting["invoice_cost_usd"] is None
    assert not (receipts / "training.png").exists()


def test_failed_job_with_explicit_zero_billing_does_not_establish_completion_cost(receipts):
    job = summary.load(receipts / "training-status.json")
    job.update(status="failed", trained_tokens=None, result_files=None)
    summary.write(receipts / "training-status.json", job)
    summary.write(receipts / "training-events.json", [
        phase("Training started.", 705), phase("Training hours billed: 0.000", 1000),
    ])
    result = summary.summarize(receipts, plot=False)
    accounting = summary.load(receipts / "accounting-summary.json")
    assert result["billed_job_hours"] == 0
    assert result["validation_points"] == 0
    assert result["training_points"] == 0
    assert result["final_validation_step"] is None
    assert result["step_zero_validation_reported"] is False
    assert accounting["service_reported_duration_cost_estimate_usd"] == 0
    assert accounting["service_billing"]["events_used"][0]["event_id"] == "phase-1000"
    assert accounting["completion_cost_established"] is False
    assert accounting["invoice_cost_usd"] is None
    assert accounting["trained_tokens"] is None
    assert accounting["timeline"]["training_timeline_proxy_seconds"] == 295
    assert accounting["training_timeline_estimate_usd"] == pytest.approx(295 / 3600 * 40)
    assert "training-events.json" in {source["file"] for source in accounting["sources"]}


def test_rebuild_uses_current_finish_and_source_hashes_preserving_archived_snapshot(receipts):
    summary.summarize(receipts, plot=False)
    original_status = (receipts / "training-status.json").read_bytes()
    original_hash = summary.sha(receipts / "training-status.json")
    archive = receipts / "artifact-archive"
    archive.mkdir()
    (archive / "training-status.json").write_bytes(original_status)
    summary.write(receipts / "artifact-archive.json", {"job_id": "ftjob-owned", "at": "2026-12-11T19:46:36+00:00",
        "archive_sha256": {"training-status.json": original_hash}})
    current = summary.load(receipts / "training-status.json")
    current["finished_at"] = 1221
    summary.write(receipts / "training-status.json", current)
    summary.summarize(receipts, plot=False)
    accounting = summary.load(receipts / "accounting-summary.json")
    telemetry = summary.load(receipts / "telemetry.json")
    assert accounting["timeline"]["creation_to_finish_seconds"] == 1121
    assert accounting["timeline"]["training_timeline_proxy_seconds"] == 1021
    assert accounting["status_snapshots"][0]["finished_at"] == 1000
    assert accounting["status_snapshots"][0]["sha256"] == original_hash
    assert accounting["status_snapshots"][0]["used_for_current_elapsed_totals"] is False
    assert accounting["status_snapshots"][1]["finished_at"] == 1221
    assert accounting["status_snapshots"][1]["used_for_current_elapsed_totals"] is True
    assert (archive / "training-status.json").read_bytes() == original_status
    for artifact in (accounting, telemetry):
        assert all(source["sha256"] == summary.sha(receipts / source["file"]) for source in artifact["sources"])
        current_source = next(source for source in artifact["sources"] if source["file"] == "training-status.json")
        assert current_source["sha256"] != original_hash


def test_changed_archived_status_cannot_be_presented_as_original_provenance(receipts):
    archive = receipts / "artifact-archive"
    archive.mkdir()
    (archive / "training-status.json").write_bytes((receipts / "training-status.json").read_bytes())
    summary.write(receipts / "artifact-archive.json", {"job_id": "ftjob-owned",
        "archive_sha256": {"training-status.json": "different-hash"}})
    with pytest.raises(ValueError, match="immutable archive hash"):
        summary.summarize(receipts, plot=False)


def test_status_from_another_job_is_rejected(receipts):
    job = summary.load(receipts / "training-status.json")
    job["id"] = "ftjob-someone-else"
    summary.write(receipts / "training-status.json", job)
    with pytest.raises(ValueError, match="different accepted job"):
        summary.summarize(receipts, plot=False)


def test_missing_reward_file_is_disclosed_and_no_step_zero_is_fabricated(receipts):
    (receipts / "result-file-result.csv").unlink()
    result = summary.summarize(receipts, plot=False)
    telemetry = summary.load(receipts / "telemetry.json")
    assert telemetry["missing_result_files"] == ["file-result"]
    assert result["validation_points"] == 2
    assert result["step_zero_validation_reported"] is False


def test_live_event_fallback_is_provisional_and_has_no_final_reward(receipts):
    job = summary.load(receipts / "training-status.json")
    job.update(status="running", finished_at=None)
    summary.write(receipts / "training-status.json", job)
    (receipts / "training-events.json").rename(receipts / "training-events-live.json")
    result = summary.summarize(receipts, plot=False)
    telemetry = summary.load(receipts / "telemetry.json")
    assert telemetry["snapshot_status"] == "provisional_live_observations"
    assert telemetry["last_observed_validation"]["step"] == 5
    assert telemetry["final_observed_validation"] is None
    assert telemetry["observed_first_to_final_reward_difference"] is None
    assert telemetry["observed_first_to_latest_reward_difference"] == pytest.approx(.1)
    assert result["final_validation_step"] is None
    assert result["last_observed_validation_step"] == 5
    assert "training-events-live.json" in {source["file"] for source in telemetry["sources"]}


def test_guard_refresh_during_summary_cannot_change_parsed_source_hash(receipts, monkeypatch):
    path = receipts / "training-status.json"
    original_bytes = path.read_bytes()
    original_hash = summary.sha(path)
    updated = json.loads(original_bytes)
    updated["finished_at"] = 1221
    read = summary.SnapshotReader.read
    refreshed = []
    def race(reader, candidate):
        data = read(reader, candidate)
        if candidate == path and not refreshed:
            refreshed.append(True)
            summary.write(path, updated)
        return data
    monkeypatch.setattr(summary.SnapshotReader, "read", race)
    summary.summarize(receipts, plot=False)
    accounting = summary.load(receipts / "accounting-summary.json")
    assert accounting["timeline"]["creation_to_finish_seconds"] == 900
    source = next(item for item in accounting["sources"] if item["file"] == "training-status.json")
    assert source["sha256"] == original_hash
    assert (receipts / source["snapshot_file"]).read_bytes() == original_bytes
    assert summary.sha(path) != original_hash
    snapshot = accounting["status_snapshots"][-1]
    assert snapshot["finished_at"] == 1000 and snapshot["sha256"] == original_hash
    assert snapshot["snapshot_file"] == source["snapshot_file"]
    assert all(summary.sha(receipts / item["snapshot_file"]) == item["sha256"] for item in accounting["sources"])
