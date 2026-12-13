"""Evidence indexes must not turn missing results into quality conclusions."""
import json
from copy import deepcopy
from pathlib import Path

import pytest

from labs.lab02 import preview_index as index


def write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


@pytest.fixture
def saved(tmp_path):
    folder = tmp_path / "evidence/lab02/preview"
    original = {"source_sha256": {"test.jsonl": "test-hash"}, "evaluation": {"test": {"rows": 300}},
                "prepared_splits": {s: {"prompt_messages_sha256": s} for s in ("train", "val")}}
    write(folder / "prepared-manifest.json", original)
    prepared = {**original, "prepared_splits": {s: {"source_prompt_messages_sha256": s} for s in ("train", "val")},
                "training_message_transform": {"name": "single-user"},
                "output_sha256": {"train.rft.jsonl": "train-hash", "val.rft.jsonl": "val-hash"}}
    write(folder / "prepared-single-user-manifest.json", prepared)
    grader = {"type": "python", "source": "def grade(sample, item): return 0"}
    write(folder / "prepared-single-user-grader.json", grader)
    predictions = tmp_path / "evidence/lab02/trackA/runs/base.json"
    write(predictions, {"saved_predictions": []})
    write(folder / "baseline-reuse.json", {"status": "passed",
        "prepared_manifest_sha256": index.sha(folder / "prepared-manifest.json"),
        "models": {"base": {"source": predictions.relative_to(tmp_path).as_posix(), "sha256": index.sha(predictions),
            "model": "base", "role": "same-model baseline", "metrics":
            {s: {"exact_code_correct": 1, "rows": 2} for s in ("val", "test", "realistic")}}}})
    request = {"model": "gpt-oss-120b", "training_file": "file-train", "validation_file": "file-val",
        "route": "project", "endpoint_sha256": "endpoint-hash",
        "prepared_manifest_sha256": index.preparation_sha(prepared), "training_sha256": "train-hash",
        "validation_sha256": "val-hash", "hyperparameters": {"n_epochs": 1}, "grader": grader,
        "estimate_usd": 80, "cancel_after_minutes": 55, "cancellation_buffer_minutes": 5}
    write(folder / "test/training-request.json", request)
    job = {k: request[k] for k in ("model", "training_file", "validation_file")}
    job.update(id="job-one", status="pending", created_at=100, fine_tuned_model=None, metadata={"model_version": "1"})
    write(folder / "test/training-status.json", job)
    return tmp_path, folder


def test_pending_index_has_no_quality_result_and_marks_every_artifact(saved):
    root, folder = saved
    result = index.refresh(root, "test")
    assert result["phase"] == "awaiting_training_outcome"
    assert result["repair_routes_exhausted"] is False
    assert result["comparison"]["paired_ci95"] is None
    assert result["comparison"]["quality_conclusion"] == "not_assessed"
    assert len(result["required_artifacts"]) == 7
    assert result["required_artifacts"]["manifest.json"]["status"] == "partial"
    assert all(v["status"] == "unavailable" for k, v in result["required_artifacts"].items() if k != "manifest.json")
    assert not list((folder / "trackA").rglob("*.png"))
    text = (folder / "trackA/README.md").read_text(encoding="utf-8")
    assert "../test/training-request.json" in text
    assert "oss120b-project-v1" not in text


def test_completed_training_still_requires_evaluation_and_protects_final_pack(saved):
    root, folder = saved
    job = index.read(folder / "test/training-status.json")
    job.update(status="succeeded", fine_tuned_model="adapter-one")
    write(folder / "test/training-status.json", job)
    result = index.refresh(root, "test")
    assert result["phase"] == "trained_model_reported_evaluation_required"
    assert result["status"] == "incomplete" and result["comparison"]["paired_difference"] is None
    write(folder / "trackA/manifest.json", {"kind": "completed_comparison"})
    with pytest.raises(ValueError, match="comparison-pack manifest"):
        index.refresh(root, "test")


def test_changed_predictions_refused_before_writing_index(saved):
    root, folder = saved
    write(root / "evidence/lab02/trackA/runs/base.json", {"changed": True})
    with pytest.raises(ValueError, match="prediction hash mismatch"):
        index.refresh(root, "test")
    assert not (folder / "trackA").exists()


@pytest.mark.parametrize("location", ["absolute", "outside_evidence"])
def test_prediction_sources_must_remain_evidence_relative(saved, location):
    root, folder = saved
    audit = index.read(folder / "baseline-reuse.json")
    value = audit["models"]["base"]
    original = root / value["source"]
    if location == "absolute":
        value["source"] = str(original)
    else:
        outside = root / "outside.json"
        outside.write_bytes(original.read_bytes())
        value["source"] = outside.relative_to(root).as_posix()
    write(folder / "baseline-reuse.json", audit)
    with pytest.raises(ValueError, match="prediction hash mismatch"):
        index.refresh(root, "test")
    assert not (folder / "trackA").exists()


@pytest.fixture
def extension(saved):
    root, folder = saved
    directory = folder / "test/extensions/gen-one"
    budget = {"generation": "gen-one", "old_generation": "old-gen", "key": "test", "job_id": "job-one",
        "route": "project", "endpoint_sha256": "endpoint-hash", "created_at": 100,
        "cancel_at": 300, "absolute_deadline": 400, "estimate_usd": 280,
        "prior_estimate_usd": 80, "additional_reservation_usd": 200, "cancellation_buffer_seconds": 100}
    write(directory / "extension-budget.json", budget)
    handoff = {"at": 120, "generation": "gen-one", "old_generation": "old-gen",
               "receipt_sha256": index.sha(directory / "extension-budget.json")}
    write(directory / "handoff.json", handoff)
    job = index.read(folder / "test/training-status.json")
    write(directory / "status-00001.json", {"at": 140, "response": job})
    write(directory / "status-99999.json", {"at": 130, "response": {**job, "status": "validating_files"}})
    return root, folder, directory, job


def test_handed_off_pending_extension_uses_timestamp_and_current_allowance(extension):
    root, _, _, _ = extension
    result = index.refresh(root, "test")
    assert result["status_selection"]["mode"] == "verified_extension"
    assert result["cost"]["training_reservation_usd"] == 280
    assert result["cost"]["original_training_reservation_usd"] == 80
    assert result["job"]["status"] == "pending"
    assert result["receipts"]["status"]["path"].endswith("status-00001.json")
    assert result["comparison"]["quality_conclusion"] == "not_assessed"


def test_extension_terminal_result_still_requires_full_evaluation(extension):
    root, _, directory, job = extension
    write(directory / "result.json", {"at": 150, "generation": "gen-one", "handoff_completed": True,
        "response": {**job, "status": "succeeded", "fine_tuned_model": "adapter-one"}})
    result = index.refresh(root, "test")
    assert result["job"]["status"] == "succeeded" and result["cost"]["training_allowance_usd"] == 280
    assert result["cost"]["training_reservation_usd"] is None
    assert result["cost"]["allowance_status"] == "historical_terminal_attempt"
    assert result["phase"] == "trained_model_reported_evaluation_required"
    assert result["receipts"]["status"]["path"].endswith("result.json")
    assert result["status"] == "incomplete" and result["comparison"]["paired_ci95"] is None


@pytest.mark.parametrize("status", [None, 42, "made_up_state"])
def test_malformed_newest_status_does_not_displace_valid_observation(extension, status):
    root, _, directory, job = extension
    write(directory / "status-99998.json", {"at": 200, "response": {**job, "status": status}})
    result = index.refresh(root, "test")
    assert result["job"]["status"] == "pending"
    assert result["receipts"]["status"]["path"].endswith("status-00001.json")
    assert result["cost"]["training_allowance_usd"] == 280
    assert result["cost"]["training_reservation_usd"] == 280


def test_cancelled_extension_has_unavailable_comparison(extension):
    root, _, directory, job = extension
    write(directory / "result.json", {"at": 150, "generation": "gen-one", "handoff_completed": True,
        "response": {**job, "status": "cancelled", "fine_tuned_model": None}})
    result = index.refresh(root, "test")
    assert result["phase"] == "attempt_terminal_without_trained_model"
    assert result["comparison"]["paired_difference"] is None
    assert result["repair_routes_exhausted"] is False


def test_confirmed_cancel_receipt_overrides_stale_running_without_result_file(extension):
    root, _, directory, job = extension
    write(directory / "status-00002.json", {"at": 900, "response": {**job, "status": "running"}})
    write(directory / "cancel.json", {"confirmed": True, "cancel_requested": True,
        "attempts": [
            {"at": 150, "operation": "cancel", "response": {**job, "status": "cancelled"}},
            {"at": 160, "operation": "retrieve", "response": {**job, "status": "cancelled", "finished_at": 155}}]})
    result = index.refresh(root, "test")
    assert not (directory / "result.json").exists()
    assert result["job"]["status"] == "cancelled" and result["job"]["finished_at"] == 155
    assert result["receipts"]["status"]["path"].endswith("cancel.json")
    assert result["cost"]["training_allowance_usd"] == 280
    assert result["cost"]["training_reservation_usd"] is None
    assert result["cost"]["allowance_status"] == "historical_terminal_attempt"
    assert result["comparison"]["paired_ci95"] is None


@pytest.mark.parametrize("fault", ["unconfirmed", "post_only", "job_id", "training_file", "generation", "nonterminal"])
def test_invalid_cancel_receipt_does_not_override_owned_status(extension, fault):
    root, _, directory, job = extension
    cancellation = {"confirmed": True, "attempts": [{"at": 160, "operation": "retrieve",
                    "response": {**job, "status": "cancelled"}}]}
    if fault == "unconfirmed": cancellation["confirmed"] = False
    elif fault == "post_only": cancellation["attempts"][0]["operation"] = "cancel"
    elif fault == "generation": cancellation["generation"] = "unrelated"
    else:
        field = {"job_id": "id", "training_file": "training_file", "nonterminal": "status"}[fault]
        cancellation["attempts"][0]["response"][field] = "running" if fault == "nonterminal" else "unrelated"
    write(directory / "cancel.json", cancellation)
    result = index.refresh(root, "test")
    assert result["job"]["status"] == "pending"
    assert result["receipts"]["status"]["path"].endswith("status-00001.json")


@pytest.mark.parametrize("fault", ["no_handoff", "generation", "hash", "job", "missing_budget_field", "status_id", "malformed_json"])
def test_invalid_extension_falls_back_to_original_receipt(extension, fault):
    root, _, directory, _ = extension
    handoff = index.read(directory / "handoff.json")
    if fault == "no_handoff":
        (directory / "handoff.json").unlink()
    elif fault in {"generation", "hash"}:
        handoff["generation" if fault == "generation" else "receipt_sha256"] = "wrong"
        write(directory / "handoff.json", handoff)
    elif fault in {"job", "missing_budget_field"}:
        budget = index.read(directory / "extension-budget.json")
        if fault == "job": budget["job_id"] = "unrelated"
        else: del budget["cancellation_buffer_seconds"]
        write(directory / "extension-budget.json", budget)
        handoff["receipt_sha256"] = index.sha(directory / "extension-budget.json")
        write(directory / "handoff.json", handoff)
    elif fault == "status_id":
        for path in directory.glob("status-*.json"):
            receipt = index.read(path); receipt["response"]["id"] = "unrelated"
            write(path, receipt)
    else:
        (directory / "handoff.json").write_text('{"partial":', encoding="utf-8")
    result = index.refresh(root, "test")
    assert result["status_selection"]["mode"] == "original"
    assert result["cost"]["training_reservation_usd"] == 80
    assert result["receipts"]["status"]["path"].endswith("test/training-status.json")
    assert result["status_selection"]["ignored_extensions"]


@pytest.fixture
def pilot(saved):
    root, folder = saved
    full = index.read(folder / "prepared-single-user-manifest.json")
    full["prepared_splits"]["train"]["rows"] = 1000
    full["prepared_splits"]["val"]["rows"] = 100
    write(folder / "prepared-single-user-manifest.json", full)
    request = index.read(folder / "test/training-request.json")
    grader = request["grader"]
    for name, value in [("grader.json", grader), ("selected-train-ids.json", {"selected_ids": ["row-one"]}),
                        ("label-counts.json", [{"code": "one", "selected_rows": 1}])]:
        write(folder / "test/preparation" / name, value)
    prepared = deepcopy(full)
    prepared.update(experiment="all_label_feasibility_pilot",
        original_preparation_manifest_sha256=index.preparation_sha(full),
        original_prepared_splits=deepcopy(full["prepared_splits"]),
        original_output_sha256=deepcopy(full["output_sha256"]),
        subset_selection={"selected_training_rows": 364, "source_training_rows": 1000})
    prepared["prepared_splits"]["train"].update(rows=364, source_prompt_messages_sha256="subset-prompts")
    prepared["output_sha256"]["train.rft.jsonl"] = "subset-hash"
    prepared["output_sha256"].update({name: index.sha(folder / "test/preparation" / name)
                                    for name in ("grader.json", "selected-train-ids.json", "label-counts.json")})
    write(folder / "test/prepared-manifest.json", prepared)
    write(folder / "test/preparation/manifest.json", prepared)
    request.update(decision="Q28", prepared_manifest_sha256=index.preparation_sha(prepared),
        training_sha256="subset-hash", grader_sha256="grader-hash", budget_sha256="budget-hash",
        suffix="fsi-test", estimate_usd=280, cancel_after_minutes=195, cancellation_buffer_minutes=15)
    del request["training_file"], request["validation_file"]
    write(folder / "test/training-request.json", request)
    job = index.read(folder / "test/training-status.json")
    job.update(suffix="fsi-test", estimated_finish=job["created_at"] + 910 * 60,
               method={"type": "reinforcement", "reinforcement": {"grader": grader}})
    write(folder / "test/training-status.json", job)
    write(folder / "test/training-submit.json", {"at": "fixture", "response": job})
    bindings = {name: request[name] for name in ("model", "route", "endpoint_sha256",
                                               "prepared_manifest_sha256", "grader_sha256")}
    bindings.update(job_id=job["id"], created_at=job["created_at"],
        training={"id": job["training_file"], "sha256": request["training_sha256"]},
        validation={"id": job["validation_file"], "sha256": request["validation_sha256"]})
    write(folder / "test/submission-bindings.json", bindings)
    write(folder / "test/active-bound.json", {"job_id": job["id"], "created_at": job["created_at"],
        "budget_sha256": request["budget_sha256"], "estimate_usd": 280, "generation": "pilot-gen",
        "cancel_at": job["created_at"] + 195 * 60, "absolute_deadline": job["created_at"] + 210 * 60})
    return root, folder, job


def test_pilot_index_binds_subset_and_shows_estimate_without_quality_claim(pilot):
    root, folder, _ = pilot
    result = index.refresh(root, "test")
    assert result["data"]["experiment"] == "all_label_feasibility_pilot"
    assert result["receipts"]["preparation"]["path"].endswith("test/prepared-manifest.json")
    assert result["saved_baselines"] == index.read(folder / "baseline-reuse.json")["models"]
    assert result["duration_feasibility"]["service_estimate_to_window_ratio"] == pytest.approx(910 / 195)
    assert result["comparison"]["paired_ci95"] is None
    text = (folder / "trackA/README.md").read_text(encoding="utf-8")
    assert "4.67 times the 195-minute cancellation window" in text
    assert "not measured step throughput" in text
    assert "364-row all-label feasibility pilot" in text


def test_pilot_terminal_receipt_overrides_stale_status(pilot):
    root, folder, job = pilot
    write(folder / "test/result.json", {"at": 900, "generation": "pilot-gen",
        "response": {**job, "status": "cancelled", "finished_at": 899}})
    result = index.refresh(root, "test")
    assert result["status_selection"]["mode"] == "verified_terminal_receipt"
    assert result["job"]["status"] == "cancelled"
    assert result["phase"] == "attempt_terminal_without_trained_model"
    assert result["cost"]["training_reservation_usd"] is None
    assert result["repair_routes_exhausted"] is False


@pytest.mark.parametrize("fault", ["job_id", "training_sha", "validation_id", "endpoint", "bound", "selection", "source", "grader"])
def test_pilot_rejects_broken_binding_before_overwriting_index(pilot, fault):
    root, folder, _ = pilot
    bindings_path = folder / "test/submission-bindings.json"
    bindings = index.read(bindings_path)
    if fault == "job_id": bindings["job_id"] = "another-job"
    elif fault == "training_sha": bindings["training"]["sha256"] = "changed"
    elif fault == "validation_id": bindings["validation"]["id"] = "another-file"
    elif fault == "endpoint": bindings["endpoint_sha256"] = "another-endpoint"
    elif fault == "bound":
        path = folder / "test/active-bound.json"
        value = index.read(path); value["cancel_at"] += 10
        write(path, value)
    elif fault == "selection":
        write(folder / "test/preparation/selected-train-ids.json", {"selected_ids": ["changed"]})
    elif fault == "source":
        path = folder / "test/prepared-manifest.json"
        value = index.read(path); value["source_sha256"]["test.jsonl"] = "changed"
        write(path, value)
    else:
        path = folder / "test/training-status.json"
        value = index.read(path); value["method"]["reinforcement"]["grader"]["source"] = "changed"
        write(path, value)
    write(bindings_path, bindings)
    with pytest.raises(ValueError):
        index.refresh(root, "test")
    assert not (folder / "trackA").exists()


def test_unrelated_terminal_pilot_receipt_cannot_override_accepted_job(pilot):
    root, folder, job = pilot
    write(folder / "test/cancel.json", {"confirmed": True, "attempts": [
        {"at": 900, "operation": "retrieve", "response": {**job, "id": "different", "status": "cancelled"}}]})
    assert index.refresh(root, "test")["job"]["status"] == "pending"


def test_supporting_telemetry_binds_archive_and_never_supplies_quality_result(pilot):
    root, folder, job = pilot
    archive = folder / "test/terminal-artifacts.json"
    write(archive, {"files": [{"file_id": "file-result", "data": []}]})
    write(folder / "test/guard-loss-rescue.json", {"job_id": job["id"]})
    write(folder / "test/training-telemetry.json", {"job_id": job["id"], "source_sha256": index.sha(archive)})
    (folder / "test/training-telemetry.png").write_bytes(b"test-image-presence-only")
    result = index.refresh(root, "test")
    assert result["receipts"]["terminal_artifacts"]["sha256"] == index.sha(archive)
    assert "guard_loss_rescue" in result["receipts"]
    assert result["supporting_telemetry"]["chart"]["path"].endswith("training-telemetry.png")
    assert result["comparison"]["quality_conclusion"] == "not_assessed"
    write(archive, {"files": [], "changed": True})
    with pytest.raises(ValueError, match="telemetry no longer matches"):
        index.refresh(root, "test")


def test_delivery_disposition_is_separate_from_missing_comparison_and_job_bound(pilot):
    root, folder, job = pilot
    write(folder / "test/result.json", {"at": 900, "generation": "pilot-gen",
        "response": {**job, "status": "cancelled", "finished_at": 899}})
    path = folder / "test/delivery-disposition.json"
    disposition = {"schema_version": 1, "decision": "Q29", "decided_by": "copilot", "job_id": job["id"],
        "delivery_disposition": "bounded_preview_limitation", "no_new_training": True,
        "full_comparison_produced": False, "technical_recovery_routes_exhausted": False,
        "future_preconditions": ["Independent guard survival proof", "New budget and frozen comparison"]}
    write(path, disposition)
    result = index.refresh(root, "test")
    assert result["delivery_disposition"]["delivery_disposition"] == "bounded_preview_limitation"
    assert result["receipts"]["delivery_disposition"]["sha256"] == index.sha(path)
    assert result["status"] == "incomplete"
    assert result["comparison"]["quality_conclusion"] == "not_assessed"
    assert result["repair_routes_exhausted"] is False
    assert "No new training is planned" in result["next_required_action"]
    disposition["job_id"] = "unrelated-job"
    write(path, disposition)
    with pytest.raises(ValueError, match="Delivery disposition does not match"):
        index.refresh(root, "test")
