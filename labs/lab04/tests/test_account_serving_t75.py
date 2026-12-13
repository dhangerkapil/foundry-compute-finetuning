"""Offline cost estimates keep missing usage separate from proven zero usage."""
import hashlib
import json
from types import SimpleNamespace

import pytest

from labs.lab04 import account_serving_t75 as account


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def lab(tmp_path):
    public, local = tmp_path / "evidence/lab04/t75", tmp_path / "outputs/lab04/t75"
    public.mkdir(parents=True)
    local.mkdir(parents=True)
    data = tmp_path / "data/packs/mai-code-repair/test.jsonl"
    data.parent.mkdir(parents=True)
    records = [{"id": "case1", "messages": [{"role": "user", "content": "one"}]},
               {"id": "case2", "messages": [{"role": "user", "content": "two"}]}]
    data.write_text("\n".join(json.dumps(row) for row in records), encoding="utf-8")
    test_hash = hashlib.sha256(data.read_bytes()).hexdigest()
    preparation = {"context_sha256": "owned-context", "counts": {"test": 2},
        "data_sha256": {"test.jsonl": test_hash},
        "model": {"model_id": "MAI-Code-1.1-Flash", "version": "2026-09-15"}}
    write(public / "preparation.json", preparation)
    write(public / "intent.json", {"spec_sha256": "spec-hash"})
    job = {"id": "ftjob-owned", "status": "failed", "fine_tuned_model": None}
    write(public / "training-status.json", job)
    write(public / "serving-outcome.json", {"job_id": job["id"], "status": "no_final_model", "deployment_attempts": 0})
    for path, key, values in (("evidence/lab04/prices.json", "tuned", {"input_per_million": 0.2,
            "output_per_million": 1.2, "hosting_per_hour": 0.36, "verified": True}),
            ("evidence/lab00/prices.json", "frontier", {"input_per_million": 10.0,
            "output_per_million": 50.0, "hosting_per_hour": 0.0, "model_id": "gpt-6-astra", "model_version": "2026-09-03"})):
        write(tmp_path / path, {"currency": "USD", "prices": {key: {
            "source": "https://example.invalid/dated-rates", "as_of": "2026-12-11", **values}}})
    return SimpleNamespace(root=tmp_path, public=public, local=local, job=job, records=records, test_hash=test_hash)


def scored(lab, *, error=False):
    lab.job.update(status="succeeded", fine_tuned_model="MAI-Code-1.1-Flash.ft-final")
    write(lab.public / "training-status.json", lab.job)
    write(lab.public / "serving-outcome.json", {"job_id": lab.job["id"], "status": "scored", "final_model": lab.job["fine_tuned_model"]})
    for key in ("tuned", "frontier"):
        contract = {"deployment": "fsi-lab04-tuned-t75a-globalstandard" if key == "tuned" else "frontier-reference",
            "model": lab.job["fine_tuned_model"] if key == "tuned" else "gpt-6-astra",
            "version": "1" if key == "tuned" else "2026-09-03", "dataset_sha256": lab.test_hash,
            "prompt_sha256": "prompt", "grader_sha256": "grader", "options": {"max_completion_tokens": 4096},
            "spec_sha256": "spec-hash", "sample_count": 2}
        rows = [{"id": row["id"], "status": "returned", "request_sha256": account.digest({"messages": row["messages"], **contract}),
                 "response": {"prompt_tokens": 100, "completion_tokens": 50, "latency_seconds": 1 + 2 * index}}
                for index, row in enumerate(lab.records)]
        if error:
            rows[1].update(status="error", response={"prompt_tokens": None, "completion_tokens": None, "latency_seconds": None})
        write(lab.public / (key + ".json"), {**contract, "complete": True, "rows": rows})
    write(lab.public / "frontier-deployment.json", {"status_code": 200, "response": {
        "name": "frontier-reference", "sku": {"name": "GlobalStandard"},
        "properties": {"model": {"name": "gpt-6-astra", "version": "2026-09-03"}}}})
    name = "fsi-lab04-tuned-t75a-globalstandard"
    write(lab.local / "deployments.json", {"context_sha256": "owned-context", "rows": [{
        "name": name, "model": lab.job["fine_tuned_model"], "sku": "GlobalStandard", "status": "deleted",
        "started_epoch": 1000, "put_outcome": "accepted", "request": {"private": "PRIVATE_SECRET"}}]})
    write(lab.public / ("deployment-" + name + "-cleanup.json"), {"name": name, "status": "deleted",
        "at": "1970-01-01T01:16:40Z", "inventory_confirmation": {"status_code": 200, "response": {"value": []}}})


def test_terminal_no_model_has_proven_zero_serving_operations(lab):
    result = account.build(lab.root)
    assert result["status"] == "proven_no_serving_operations"
    assert result["serving_estimate_usd"] == 0
    assert result["owned_hosting"]["deployment_attempts"] == 0
    assert all(row["status"] == "not_run" and row["attempted_requests"] == 0 for row in result["inference"].values())
    assert "Training is accounted for separately" in " ".join(result["limitations"])


def test_pending_training_does_not_turn_missing_receipts_into_zero(lab):
    write(lab.public / "training-status.json", {**lab.job, "status": "running"})
    write(lab.public / "serving-outcome.json", {"job_id": lab.job["id"], "status": "pending_training"})
    result = account.build(lab.root)
    assert result["status"] == "partial_or_unreported"
    assert result["serving_estimate_usd"] is None
    assert result["inference"]["tuned"]["prompt_tokens"] is None


def test_unreported_private_attempt_prevents_false_zero(lab):
    write(lab.local / "evaluations/tuned/case1.json", {"status": "pending", "private": "PRIVATE_SECRET"})
    result = account.build(lab.root)
    assert result["inference"]["tuned"]["status"] == "unreported"
    assert result["serving_estimate_usd"] is None
    assert "PRIVATE_SECRET" not in json.dumps(result)


def test_complete_usage_latency_and_confirmed_hosting_estimates(lab):
    scored(lab)
    result = account.build(lab.root)
    tuned = result["inference"]["tuned"]
    assert (tuned["prompt_tokens"], tuned["completion_tokens"]) == (200, 100)
    assert tuned["latency_p50_seconds"] == 2
    assert tuned["latency_p95_seconds"] == pytest.approx(2.9)
    assert tuned["inference_estimate_usd"] == pytest.approx(0.00016)
    assert result["inference"]["frontier"]["inference_estimate_usd"] == pytest.approx(0.007)
    assert result["owned_hosting"]["hosting_estimate_usd"] == pytest.approx(0.36)
    assert result["serving_estimate_usd"] == pytest.approx(0.36716)
    assert "PRIVATE_SECRET" not in json.dumps(result)


def test_request_errors_and_missing_tokens_never_become_free_inference(lab):
    scored(lab, error=True)
    result = account.build(lab.root)
    tuned = result["inference"]["tuned"]
    assert tuned["request_errors"] == tuned["missing_token_rows"] == 1
    assert tuned["reported_prompt_tokens"] == 100
    assert tuned["prompt_tokens"] is None
    assert tuned["inference_estimate_usd"] is None
    assert tuned["reported_usage_estimate_usd"] == pytest.approx(0.00008)
    assert tuned["latency_observations"] == 1
    assert result["serving_estimate_usd"] is None


@pytest.mark.parametrize("change", ["missing_cleanup", "visible", "incomplete_inventory"])
def test_unconfirmed_cleanup_never_invents_hosting_lifetime(lab, change):
    scored(lab)
    path = lab.public / "deployment-fsi-lab04-tuned-t75a-globalstandard-cleanup.json"
    if change == "missing_cleanup": path.unlink()
    else:
        value = json.loads(path.read_text(encoding="utf-8"))
        inventory = value["inventory_confirmation"]["response"]
        if change == "visible": inventory["value"] = [{"name": value["name"]}]
        else: inventory["nextLink"] = "more"
        write(path, value)
    result = account.build(lab.root)
    assert result["owned_hosting"]["hosting_estimate_usd"] is None
    assert result["serving_estimate_usd"] is None


@pytest.mark.parametrize("change", ["duplicate", "hash", "negative_tokens", "boolean_tokens"])
def test_changed_first_attempt_receipts_are_rejected(lab, change):
    scored(lab)
    path = lab.public / "tuned.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    if change == "duplicate": value["rows"][1] = value["rows"][0]
    elif change == "hash": value["rows"][0]["request_sha256"] = "changed"
    else: value["rows"][0]["response"]["prompt_tokens"] = -1 if change == "negative_tokens" else True
    write(path, value)
    with pytest.raises(ValueError):
        account.build(lab.root)


def test_frontier_sku_mismatch_retains_usage_but_refuses_rate(lab):
    scored(lab)
    path = lab.public / "frontier-deployment.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    value["response"]["sku"]["name"] = "DifferentSku"
    write(path, value)
    frontier = account.build(lab.root)["inference"]["frontier"]
    assert frontier["prompt_tokens"] == 200
    assert frontier["inference_estimate_usd"] is None


def test_rejected_deployment_with_confirmed_absence_has_no_hosting_estimate(lab):
    scored(lab)
    path = lab.local / "deployments.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    value["rows"][0]["put_outcome"] = "rejected"
    write(path, value)
    path = lab.public / "deployment-fsi-lab04-tuned-t75a-globalstandard-cleanup.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    value["status"] = "already_absent"
    write(path, value)
    (lab.public / "tuned.json").unlink()
    (lab.public / "frontier.json").unlink()
    write(lab.public / "serving-outcome.json", {"job_id": lab.job["id"], "final_model": lab.job["fine_tuned_model"],
        "status": "all_advertised_tuned_skus_rejected_or_unready", "attempts": [{"sku": "GlobalStandard", "ready": False}]})
    result = account.build(lab.root)
    assert result["inference"]["tuned"]["status"] == "not_run"
    assert result["owned_hosting"]["hosting_estimate_usd"] == 0
    assert result["serving_estimate_usd"] == 0


def test_rejected_put_that_needed_resource_deletion_does_not_erase_hosting(lab):
    scored(lab)
    path = lab.local / "deployments.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    value["rows"][0]["put_outcome"] = "rejected"
    write(path, value)
    result = account.build(lab.root)
    assert result["owned_hosting"]["hosting_estimate_usd"] == pytest.approx(0.36)
