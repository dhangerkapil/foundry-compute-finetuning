"""Read-only probing, provenance and fail-closed successor selection."""
from dataclasses import replace
import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from labs.lab04 import model_config as config
from labs.lab04 import probe_access as probe


def settings():
    return SimpleNamespace(
        account_resource_id="/subscriptions/test-sub/resourceGroups/test-group/providers/Microsoft.CognitiveServices/accounts/test-account",
        subscription_id="test-sub", tenant_id="test-tenant", resource_group="test-group",
        account_name="test-account", project_name="test-project", azure_config_dir="",
        project_endpoint="https://test.services.ai.azure.com/api/projects/test-project",
        openai_endpoint="https://test.openai.azure.com", location="eastus2", arm_api_version="2025-06-01")


def model(name=probe.TARGET_MODEL, *, techniques=None, finetune=False):
    result = {"name": name, "version": "1", "format": "Microsoft",
              "capabilities": {"devTierFineTune": "true"},
              "skus": [{"name": "GlobalStandard",
                        "usageName": f"AIServices.GlobalStandard.{name}" + ("-finetune" if finetune else "")}]}
    if techniques is not None:
        result["fineTuningMethods"] = techniques
    return result


def test_probe_follows_pagination_and_uses_get_only():
    requests = []
    def serve(request):
        requests.append(request)
        if request.url.path.endswith("/models"):
            if "page=2" not in str(request.url):
                return httpx.Response(200, json={"value": [], "nextLink": str(request.url) + "&page=2"})
            return httpx.Response(200, json={"value": [model(finetune=True)]})
        return httpx.Response(200, json={"value": []})
    credential = SimpleNamespace(get_token=lambda *a, **kw: SimpleNamespace(token="test-secret"))
    result = probe.run(settings(), credential=credential, transport=httpx.MockTransport(serve))
    assert len(requests) == 5
    assert all(request.method == "GET" for request in requests)
    assert result["ok"] and result["summary"]["visible"] is True
    assert result["summary"]["deployable"] == "UNVERIFIED"
    assert result["summary"]["catalog_tuned_sku_advertised"] is True
    assert result["summary"]["catalog_base_or_unspecified_sku_advertised"] is False
    text = json.dumps(result)
    assert all(secret not in text for secret in ("test-secret", "test-sub", "test-account", "test-project"))


@pytest.mark.parametrize("next_link", [
    "https://evil.example/models", "https://management.azure.com/subscriptions/other/models",
    "https://management.azure.com/subscriptions/test/models/another",
    "http://management.azure.com/subscriptions/test/models",
    "https://user:pass@management.azure.com/subscriptions/test/models",
])
def test_untrusted_pagination_does_not_receive_token(next_link):
    requests = []
    def serve(request):
        requests.append(request)
        return httpx.Response(200, json={"value": [], "nextLink": next_link})
    with httpx.Client(transport=httpx.MockTransport(serve)) as client:
        rows, check = probe.get_collection(client, "https://management.azure.com/subscriptions/test/models", "secret")
    assert len(requests) == 1
    assert rows is None and check["complete"] is False and check["error_type"] == "ValueError"


def test_error_is_unknown_not_model_absence_and_does_not_leak_message():
    def serve(request):
        return httpx.Response(403, json={"error": {"code": "Forbidden", "message": "secret tenant details"}})
    credential = SimpleNamespace(get_token=lambda *a, **kw: SimpleNamespace(token="test-secret"))
    result = probe.run(settings(), credential=credential, transport=httpx.MockTransport(serve))
    assert not result["ok"]
    assert result["summary"]["visible"] is None
    assert result["summary"]["existing_base_deployment_observed"] is None
    assert "secret tenant details" not in json.dumps(result)


def test_quota_is_not_deployment_proof():
    row = model()
    quotas = [{"name": {"value": row["skus"][0]["usageName"]}, "currentValue": 0, "limit": 2000, "unit": "Count"}]
    summary = probe.summarize([row], quotas, [])
    assert summary["versions"][0]["skus"][0]["quota_available_units"] == 2000
    assert summary["deployable"] == "UNVERIFIED"
    assert summary["inference_verified"] is False


def test_only_existing_succeeded_exact_base_deployment_is_observed():
    deployments = [{"name": "unrelated", "properties": {"model": {"name": "other"}, "provisioningState": "Succeeded"}},
                   {"name": "pending", "properties": {"model": {"name": probe.TARGET_MODEL}, "provisioningState": "Creating"}}]
    assert probe.summarize([model()], [], deployments)["deployable"] == "UNVERIFIED"
    deployments[1]["properties"]["provisioningState"] = "Succeeded"
    summary = probe.summarize([model()], [], deployments)
    assert summary["deployable"] == "observed_existing_deployment"
    assert len(summary["existing_base_deployments"]) == 1
    assert summary["inference_verified"] is False


def test_notices_deduplicate_positive_signals_and_skip_errors():
    absent = {"ok": True, "summary": probe.summarize([], [], [])}
    present = {"ok": True, "summary": probe.summarize([model()], [], [])}
    assert not probe.should_notify(absent, {})
    assert probe.should_notify(present, {})
    previous = {"last_announced_signal": probe.signal(present)}
    assert not probe.should_notify(present, previous)
    assert not probe.should_notify({**present, "ok": False}, {})


def test_registration_change_notifies_without_catalog_or_quota_change():
    before = [{"name": "Microsoft.CognitiveServices/MAIExperimental", "state": "NotRegistered"}]
    after = [{**before[0], "state": "Registered"}]
    result = {"ok": True, "summary": probe.summarize([], [], []), "mai_feature_registrations": after}
    previous = {"last_observed_features": before}
    assert probe.should_notify(result, previous)
    assert result["summary"]["deployable"] == "UNVERIFIED"
    assert not probe.should_notify(result, {"last_observed_features": after})
    assert not probe.should_notify({**result, "ok": False}, previous)


def test_feature_selection_preserves_only_mai_names_and_states():
    rows = [{"name": "Microsoft.CognitiveServices/MAIExperimental", "properties": {"state": "Registered"},
             "id": "/subscriptions/private-scope/feature"},
            {"name": "Microsoft.CognitiveServices/OtherFeature", "properties": {"state": "Registered"}},
            {"name": "Microsoft.CognitiveServices/CustomDomain", "properties": {"state": "Registered"}}]
    assert probe.summarize_features(rows) == [
        {"name": "Microsoft.CognitiveServices/MAIExperimental", "state": "Registered"}]
    assert probe.summarize_features(None) is None


def test_initial_unregistered_feature_observation_is_quiet():
    result = {"ok": True, "summary": probe.summarize([], [], []),
              "mai_feature_registrations": [{"name": "MAIExperimental", "state": "NotRegistered"}]}
    assert not probe.should_notify(result, {})


def test_disabled_agentbus_prevents_settings_or_cloud_access(monkeypatch, tmp_path):
    (tmp_path / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(probe, "ROOT", tmp_path)
    monkeypatch.setattr(probe, "agentbus_command", lambda: "coordinator")
    monkeypatch.setattr(probe.subprocess, "run", lambda *a, **kw: SimpleNamespace(returncode=1))
    monkeypatch.setattr(probe, "run", lambda *a, **kw: pytest.fail("Azure access after disabled"))
    with pytest.raises(SystemExit, match="disabled"):
        probe.main([])


def test_model_config_defaults_use_exact_historical_rft_admission():
    selected = config.load_model_config()
    row = model(selected.model_id)
    row["version"] = selected.version
    result = config.validate_catalog(selected, [row])
    assert selected.training_model == "MAI-Code-1.1-Flash-2026-09-15"
    assert selected.method_type == "reinforcement"
    assert selected.training_type_wire == "developerTier"
    assert result["technique_source"] == "historical_job_admission"
    assert result["current_admission_verified"] is False


def test_successor_does_not_inherit_old_model_method_proof():
    selected = replace(config.load_model_config(), model_id=probe.TARGET_MODEL, version="1")
    with pytest.raises(ValueError, match="UNVERIFIED"):
        config.validate_catalog(selected, [model()])


def test_sft_requires_explicit_method_and_tier():
    selected = config.ModelConfig(probe.TARGET_MODEL, "1", "sft")
    result = config.validate_catalog(selected, [model(techniques=["supervised"])])
    assert result["technique_source"] == "current_catalog"
    with pytest.raises(ValueError, match="conflicts"):
        config.validate_catalog(selected, [model(techniques=["reinforcement"])])
    without_tier = model(techniques=["supervised"])
    without_tier["capabilities"] = {}
    with pytest.raises(ValueError, match="tier"):
        config.validate_catalog(selected, [without_tier])


def test_current_explicit_method_rejects_stale_admission():
    selected = config.load_model_config()
    row = {**model(selected.model_id, techniques=["supervised"]), "version": selected.version}
    with pytest.raises(ValueError, match="conflicts"):
        config.validate_catalog(selected, [row])


def test_changed_version_does_not_inherit_admission_proof():
    selected = replace(config.load_model_config(), version="2")
    row = {**model(selected.model_id), "version": "2"}
    with pytest.raises(ValueError, match="UNVERIFIED"):
        config.validate_catalog(selected, [row])


def test_invalid_config_technique_fails_before_catalog(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"model_id": "example", "version": "1", "technique": "guess"}))
    with pytest.raises(ValueError, match="rft or sft"):
        config.load_model_config(path)
