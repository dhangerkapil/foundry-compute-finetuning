from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import run_evaluation
from fsi_ft.evidence import _validate_run
from labs.lab00 import managed_base as managed
from labs.lab00.evaluate_managed import ManagedChat, OPTIONS, cost_snapshot, ready_receipt


NOW = datetime(2026, 12, 10, 23, 50, tzinfo=UTC)


def settings():
    return SimpleNamespace(account_resource_id="/subscriptions/test-sub/resourceGroups/rg/providers/Microsoft.CognitiveServices/accounts/account",
                           openai_endpoint="https://example.services.ai.azure.com", tenant_id="test-tenant",
                           project_endpoint="https://example.services.ai.azure.com/api/projects/project")


def receipt_file(tmp_path):
    cfg = settings()
    path = tmp_path / "receipt.json"
    receipt = managed.prepare_receipt(path, cfg, now=NOW - timedelta(minutes=10))
    deployment = managed.deployment_body()
    deployment["name"] = managed.NAME
    deployment["properties"].update(provisioningState="Succeeded", acceleratorsPerInstance=1, totalAccelerators=1)
    receipt.update(status="ready", create_requested_at=(NOW - timedelta(minutes=9)).isoformat(),
                   accepted_at=(NOW - timedelta(minutes=8)).isoformat(), updated_at=NOW.isoformat(),
                   deployment=deployment, accelerators_per_instance=1)
    path.write_text(json.dumps(receipt))
    return path, receipt


class Client:
    def __init__(self, *, usage=True, output="label", finish="stop", choices=True):
        self.calls = []
        self.raw = {"id": "test-completion", "model": "openai/gpt-oss-20b", "choices":
                    [{"index": 0, "message": {"role": "assistant", "content": output}, "finish_reason": finish}] if choices else [],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 4, "total_tokens": 14,
                              "completion_tokens_details": {"reasoning_tokens": 3}} if usage else None}
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(_request_id="request-1", model_dump=lambda **_: deepcopy(self.raw))


def test_ready_receipt_rejects_foreign_expired_stale_or_inconsistent_resource(tmp_path):
    path, receipt = receipt_file(tmp_path)
    assert ready_receipt(path, settings(), now=NOW)["model_asset_version"] == "10"
    mutations = [lambda x: x.update(account_sha256="wrong"), lambda x: x.update(status="provisioning"),
                 lambda x: x.update(model_asset_version="11"), lambda x: x.update(delete_by=NOW.isoformat()),
                 lambda x: x.update(updated_at=(NOW - timedelta(minutes=4)).isoformat()),
                 lambda x: x["deployment"]["properties"].update(totalAccelerators=2),
                 lambda x: x["deployment"]["properties"].update(model=managed.MODEL.replace("/10", "/11"))]
    for mutate in mutations:
        changed = deepcopy(receipt)
        mutate(changed)
        path.write_text(json.dumps(changed))
        with pytest.raises(ValueError):
            ready_receipt(path, settings(), now=NOW)


def test_cache_replays_exact_raw_response_without_another_request(tmp_path):
    path, _ = receipt_file(tmp_path)
    client = Client()
    call = ManagedChat(settings(), path, client, tmp_path / "cache", clock=lambda: NOW)
    messages = [{"role": "system", "content": "prompt"}, {"role": "user", "content": "input"}]
    result = call(settings(), managed.NAME, messages, **OPTIONS)
    again = call(settings(), managed.NAME, messages, **OPTIONS)
    assert result == again and len(client.calls) == 1
    saved = json.loads(next((tmp_path / "cache").glob("*.json")).read_text())
    assert saved["raw_response"]["usage"]["completion_tokens_details"]["reasoning_tokens"] == 3
    assert saved["raw_response"]["choices"][0]["finish_reason"] == "stop"
    assert client.calls[0] == {"model": managed.NAME, "messages": messages, **OPTIONS}


def test_recreated_deployment_does_not_reuse_prior_cache(tmp_path):
    path, receipt = receipt_file(tmp_path)
    client = Client()
    messages = [{"role": "user", "content": "input"}]
    call = ManagedChat(settings(), path, client, tmp_path / "cache", clock=lambda: NOW)
    call(settings(), managed.NAME, messages, **OPTIONS)
    receipt["created_at"] = (NOW - timedelta(minutes=9, seconds=30)).isoformat()
    path.write_text(json.dumps(receipt))
    replacement = ManagedChat(settings(), path, client, tmp_path / "cache", clock=lambda: NOW)
    replacement(settings(), managed.NAME, messages, **OPTIONS)
    assert len(client.calls) == 2


def test_frozen_options_and_lifecycle_changes_block_new_calls(tmp_path):
    path, receipt = receipt_file(tmp_path)
    client = Client()
    call = ManagedChat(settings(), path, client, tmp_path / "cache", clock=lambda: NOW)
    with pytest.raises(ValueError, match="frozen"):
        call(settings(), managed.NAME, [{"role": "user", "content": "input"}], max_completion_tokens=4096)
    receipt["status"] = "deletion_requested"
    path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="ready"):
        call(settings(), managed.NAME, [{"role": "user", "content": "input"}], **OPTIONS)
    assert not client.calls


def test_harness_keeps_missing_usage_length_finish_and_truthful_model_version(tmp_path):
    path, receipt = receipt_file(tmp_path)
    client = Client(usage=False, output=None, finish="length")
    call = ManagedChat(settings(), path, client, tmp_path / "cache", clock=lambda: NOW)
    run = run_evaluation(settings(), managed.NAME, [{"id": "1", "input": "test", "gold": "label"}], "prompt",
                         model_id="gpt-oss-20b", model_version="10", base_model_version="10",
                         labels=["label"], chat_fn=call, chat_options=OPTIONS, timeout=120, max_retries=5)
    raw = call.annotate(run)
    _validate_run(run)
    assert run["metrics"]["invalid_label_rate"] == 1
    assert run["rows"][0]["prompt_tokens"] is None
    assert run["telemetry"]["token_observations"] == 0
    assert run["telemetry"]["finish_reasons"] == {"length": 1}
    assert run["response_evidence"]["1"]["finish_reason"] == "length"
    assert "response_evidence" not in run["rows"][0]
    assert raw[0]["raw_response"]["usage"] is None
    assert run["model_version"] == run["base_model_version"] == "10"
    assert run["serving"]["training_catalog_version"] == "11"
    assert run["telemetry"]["cost"]["total_usd"] is None
    assert run["telemetry"]["dedicated_gpu_cost"]["actual_billed_usd"] is None
    assert run["telemetry"]["dedicated_gpu_cost"]["estimated_usd_through_snapshot"] == pytest.approx(3.95 * 9 / 60)


def test_malformed_completion_is_saved_and_not_retried(tmp_path):
    path, _ = receipt_file(tmp_path)
    client = Client(choices=False)
    call = ManagedChat(settings(), path, client, tmp_path / "cache", clock=lambda: NOW)
    for _ in range(2):
        with pytest.raises(ValueError, match="omitted choices"):
            call(settings(), managed.NAME, [{"role": "user", "content": "input"}], **OPTIONS)
    assert len(client.calls) == 1
    assert len(list((tmp_path / "cache").glob("*.json"))) == 1


def test_gpu_cost_is_lifetime_estimate_not_serverless_token_price(tmp_path):
    _, receipt = receipt_file(tmp_path)
    estimate = cost_snapshot(receipt, NOW)
    assert estimate["usd_per_gpu_hour"] == 3.95
    assert estimate["token_usd"] is None
    assert estimate["final_lifetime_usd"] is None
    assert estimate["actual_billed_usd"] is None
