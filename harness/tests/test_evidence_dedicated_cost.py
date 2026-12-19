"""Dedicated GPU estimates need lifecycle evidence and never become token prices."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from fsi_ft.evidence import _telemetry, _validate_pair, build_evidence

FIXTURE = Path(__file__).parent / "fixtures/evidence"
RATE_SOURCE = "https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/"


def config_objects():
    config = json.loads((FIXTURE / "config.json").read_text(encoding="utf-8"))
    for role in ("base", "tuned"):
        config[role] = json.loads((FIXTURE / config[role]).read_text(encoding="utf-8"))
    config["comparators"] = []
    config.pop("realistic")
    config["bootstrap_resamples"] = 100
    return config


def ongoing():
    return {"status": "ongoing estimate; reconcile after confirmed deletion",
            "gpu_family": "A100_80GB", "gpu_count": 1, "usd_per_gpu_hour": 3.95,
            "estimated_hourly_usd": 3.95,
            "window_start": "2026-12-10T23:41:55+00:00", "window_end": "2026-12-10T23:56:55+00:00",
            "elapsed_hours_since_create_request": .25, "estimated_usd_through_snapshot": .9875,
            "final_lifetime_usd": None, "token_usd": None, "actual_billed_usd": None,
            "source": RATE_SOURCE, "as_of": "2026-12-10", "note": "Includes provisioning and idle time."}


def dedicated_run():
    run = config_objects()["base"]
    run["telemetry"]["cost"] = {"status": "unavailable", "total_usd": None, "per_1000_items_usd": None}
    run["telemetry"]["dedicated_gpu_cost"] = ongoing()
    return run


def confirm_deletion(run, tmp_path, *, final=True):
    value = run["telemetry"]["dedicated_gpu_cost"]
    receipt = {"name": run["deployment"], "status": "deleted", "accelerators_per_instance": value["gpu_count"],
               "create_requested_at": value["window_start"], "deleted_at": value["window_end"]}
    receipt.update(run.get("serving", {}).get("deployment_incarnation", {}))
    path = tmp_path / "gpu-deleted.json"
    path.write_text(json.dumps(receipt), encoding="utf-8")
    value.update(deletion_status="deleted", deleted_at=value["window_end"], deletion_receipt=path.name)
    if final:
        value["final_lifetime_usd"] = .9875
    return path


def test_ongoing_snapshot_is_preserved_without_token_price_final_amount_or_mutation(tmp_path):
    run = dedicated_run()
    original = deepcopy(run)
    result = _telemetry(run, tmp_path)
    assert run == original
    gpu = result["dedicated_gpu_cost"]
    assert gpu["duration_hours"] == .25 and gpu["estimated_usd_through_snapshot"] == .9875
    assert gpu["gpu_count"] == 1 and gpu["usd_per_gpu_hour"] == 3.95
    assert gpu["source"] == RATE_SOURCE
    assert gpu["final_lifetime_usd"] is None
    assert gpu["experiment_only_full_lifetime_per_1000_items_usd"] is None
    assert gpu["actual_billed_usd"] is gpu["token_usd"] is None
    assert result["cost"]["total_usd"] is result["cost"]["per_1000_items_usd"] is None
    assert "ongoing" in gpu["status"]


def test_final_estimate_requires_matching_receipt_and_allocates_only_to_experiment(tmp_path):
    run = dedicated_run()
    path = confirm_deletion(run, tmp_path)
    result = _telemetry(run, tmp_path)
    gpu = result["dedicated_gpu_cost"]
    assert gpu["final_lifetime_usd"] == .9875
    assert gpu["experiment_only_full_lifetime_per_1000_items_usd"] == pytest.approx(.9875 / 12 * 1000)
    assert gpu["deletion_receipt_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert gpu["status"] == "final lifetime estimate"
    assert "not a steady-state" in gpu["allocation_note"]
    assert result["cost"]["total_usd"] is None


def test_deletion_does_not_fabricate_a_missing_final_amount(tmp_path):
    run = dedicated_run()
    confirm_deletion(run, tmp_path, final=False)
    result = _telemetry(run, tmp_path)["dedicated_gpu_cost"]
    assert result["status"] == "final estimate unavailable"
    assert result["final_lifetime_usd"] is None
    assert result["experiment_only_full_lifetime_per_1000_items_usd"] is None


@pytest.mark.parametrize("mutation", [None, "account", "created", "request", "window_and_receipt", "missing_provenance"])
def test_managed_deletion_must_belong_to_the_evaluated_incarnation(tmp_path, mutation):
    run = dedicated_run()
    run["serving"] = {"type": "GlobalManagedCompute", "deployment_incarnation": {
        "name": run["deployment"], "account_sha256": "a" * 64,
        "created_at": "2026-12-10T23:41:29+00:00", "create_requested_at": "2026-12-10T23:41:55+00:00",
        "accepted_at": "2026-12-10T23:42:08+00:00", "request": {"sku": {"capacity": 1}}}}
    path = confirm_deletion(run, tmp_path)
    receipt = json.loads(path.read_text())
    value = run["telemetry"]["dedicated_gpu_cost"]
    if mutation == "account":
        receipt["account_sha256"] = "b" * 64
    elif mutation == "created":
        receipt["created_at"] = "2026-12-10T23:41:00+00:00"
    elif mutation == "request":
        receipt["request"] = {"sku": {"capacity": 2}}
    elif mutation == "window_and_receipt":
        receipt["create_requested_at"] = value["window_start"] = "2026-12-10T23:42:55+00:00"
        receipt["deleted_at"] = value["window_end"] = value["deleted_at"] = "2026-12-10T23:57:55+00:00"
    elif mutation == "missing_provenance":
        run["serving"].pop("deployment_incarnation")
    path.write_text(json.dumps(receipt), encoding="utf-8")
    if mutation is None:
        assert len(_telemetry(run, tmp_path)["dedicated_gpu_cost"]["deployment_incarnation_sha256"]) == 64
    else:
        with pytest.raises(ValueError, match="incarnation"):
            _telemetry(run, tmp_path)


@pytest.mark.parametrize("field,value", [
    ("gpu_count", 0), ("gpu_count", True), ("gpu_count", 1.5), ("gpu_count", 10 ** 1000),
    ("usd_per_gpu_hour", -1), ("usd_per_gpu_hour", float("nan")), ("usd_per_gpu_hour", float("inf")),
    ("usd_per_gpu_hour", True), ("gpu_family", ""),
    ("source", None), ("source", ""), ("source", "javascript:alert(1)"),
    ("source", "https://user:secret@example.com/rate"), ("source", "//example.com/rate"),
    ("source", "https://example.com:invalid/rate"), ("source", "missing-price.md"),
    ("source", "https://example.com/rate\nheading"), ("as_of", "yesterday"),
    ("window_start", "2026-12-10T23:41:55"), ("window_end", "2026-12-10T23:40:00+00:00"),
    ("elapsed_hours_since_create_request", .5), ("duration_hours", -.1),
    ("estimated_hourly_usd", 0), ("estimated_usd_through_snapshot", 9.875),
    ("token_usd", 0), ("actual_billed_usd", .9875), ("note", []),
])
def test_invalid_rates_sources_windows_and_claims_fail_closed(tmp_path, field, value):
    run = dedicated_run()
    run["telemetry"]["dedicated_gpu_cost"][field] = value
    with pytest.raises(ValueError):
        _telemetry(run, tmp_path)


def test_final_without_confirmed_deletion_is_rejected(tmp_path):
    run = dedicated_run()
    run["telemetry"]["dedicated_gpu_cost"]["final_lifetime_usd"] = .9875
    with pytest.raises(ValueError, match="confirmed deletion"):
        _telemetry(run, tmp_path)


@pytest.mark.parametrize("mutation", ["status", "name", "count", "created", "deleted", "missing", "wrong_final", "nan_final", "wrong_window"])
def test_final_receipt_and_arithmetic_are_independently_verified(tmp_path, mutation):
    run = dedicated_run()
    path = confirm_deletion(run, tmp_path)
    receipt = json.loads(path.read_text())
    value = run["telemetry"]["dedicated_gpu_cost"]
    if mutation == "status":
        receipt["status"] = "deletion_requested"
    elif mutation == "name":
        receipt["name"] = "unrelated-deployment"
    elif mutation == "count":
        receipt["accelerators_per_instance"] = 2
    elif mutation == "created":
        receipt["create_requested_at"] = "2026-12-10T23:40:55+00:00"
    elif mutation == "deleted":
        receipt["deleted_at"] = "2026-12-10T23:57:55+00:00"
    elif mutation == "wrong_final":
        value["final_lifetime_usd"] = .1
    elif mutation == "nan_final":
        value["final_lifetime_usd"] = float("nan")
    elif mutation == "wrong_window":
        value["deleted_at"] = "2026-12-10T23:57:55+00:00"
    path.write_text(json.dumps(receipt), encoding="utf-8")
    if mutation == "missing":
        path.unlink()
    with pytest.raises(ValueError):
        _telemetry(run, tmp_path)


def test_existing_token_pricing_and_strict_lineage_are_unchanged(tmp_path):
    config = config_objects()
    result = _telemetry(config["base"], tmp_path)
    assert "dedicated_gpu_cost" not in result
    assert result["cost"]["total_usd"] == pytest.approx(.000648)
    run = config["base"]
    run["telemetry"]["dedicated_gpu_cost"] = ongoing()
    with pytest.raises(ValueError, match="token rate card"):
        _telemetry(run, tmp_path)
    config["tuned"]["base_model_version"] = "different"
    with pytest.raises(ValueError, match="same base model and version"):
        _validate_pair(config["base"], config["tuned"])


def test_pack_preserves_gpu_cost_and_cross_serving_warning_without_break_even(tmp_path, monkeypatch):
    config = config_objects()
    config["base"] = dedicated_run()
    config["base"].update(model_id="gpt-oss-20b", model_version="10", base_model_id="gpt-oss-20b", base_model_version="10")
    config["tuned"].update(base_model_id="gpt-oss-20b", base_model_version="11")
    config["pairing_caveat"] = {
        "allow_distinct_version_systems": True, "weight_identity": "UNVERIFIED",
        "base": {"model_id": "gpt-oss-20b", "version": "10", "version_system": "Managed Compute asset", "serving": "Managed Compute"},
        "tuned_base": {"model_id": "gpt-oss-20b", "version": "11", "version_system": "Training catalog", "serving": "Serverless"},
        "reason": "Fixture verifies preservation of the explicit serving caveat.",
        "source": "https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed",
    }
    receipt = confirm_deletion(config["base"], tmp_path)
    monkeypatch.chdir(tmp_path)
    manifest = build_evidence(config, tmp_path / "pack")
    gpu = manifest["dedicated_gpu_cost_estimate"]["base"]
    assert gpu == manifest["telemetry"]["base"]["dedicated_gpu_cost"]
    assert gpu["final_lifetime_usd"] == .9875
    assert manifest["cost_estimate"]["base"]["total_usd"] is None
    assert manifest["break_even_items"] is None
    assert manifest["models"]["base"]["model_version"] == "10"
    assert manifest["models"]["tuned"]["base_model_version"] == "11"
    text = (tmp_path / "pack/cost_latency.md").read_text(encoding="utf-8")
    assert "Dedicated GPU lifetime estimates" in text
    assert "not a steady-state per-item rate" in text
    assert "Experiment-only full lifetime" in text
    assert "UNVERIFIED" in text and "does not isolate" in text
    assert RATE_SOURCE in text and "../" + receipt.name in text
    assert "Break-even volume: unavailable" in text
    assert manifest["sources"]["base GPU rate"] == RATE_SOURCE


def test_ongoing_pack_marks_final_allocation_unavailable(tmp_path):
    config = config_objects()
    config["base"] = dedicated_run()
    manifest = build_evidence(config, tmp_path)
    assert manifest["dedicated_gpu_cost_estimate"]["base"]["final_lifetime_usd"] is None
    text = (tmp_path / "cost_latency.md").read_text(encoding="utf-8")
    assert "ongoing estimate; final lifetime unavailable" in text
    assert "Confirmed deletion is unavailable" in text
    assert "not used for break-even" in text
