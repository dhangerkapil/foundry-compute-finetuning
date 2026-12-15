"""Offline regression for existing proposer discovery with real Settings."""
import hashlib
from types import SimpleNamespace

import azure.identity
import httpx

from fsi_ft.config import Settings
from labs.hc4 import r1_preflight


def test_existing_proposer_preserves_real_settings_resource_identity(tmp_path, monkeypatch):
    settings = Settings(
        project_endpoint="https://project.example.invalid",
        openai_endpoint="https://account.example.invalid",
        subscription_id="test", tenant_id="tenant-fixture",
        resource_group="test", account_name="test", project_name="project-fixture",
        location="eastus2", frontier_deployment="existing-reference")
    name = "fsi-hc4-existing-proposer"
    resource_id = settings.account_resource_id + "/deployments/" + name
    deployment = {
        "name": name, "id": resource_id,
        "properties": {
            "model": {"name": "gpt-5.4", "format": "OpenAI", "version": "test-version"},
            "provisioningState": "Succeeded"},
        "sku": {"name": "GlobalStandard", "capacity": 200}}
    requested = []

    def transport(request):
        assert request.method == "GET"
        requested.append(request.url.path)
        if request.url.path == settings.account_resource_id + "/deployments":
            return httpx.Response(200, json={"value": [deployment]})
        if request.url.path == settings.account_resource_id + "/models":
            return httpx.Response(200, json={"value": []})
        assert request.url.path in {
            settings.account_resource_id + "/managedComputeDeployments/fsi-hc4-target-test",
            settings.account_resource_id + "/deployments/fsi-hc4-proposer-test"}
        return httpx.Response(404, json={"error": {"code": "ResourceNotFound"}})

    monkeypatch.setattr(r1_preflight, "ROOT", tmp_path)
    monkeypatch.setattr(r1_preflight.r0, "enabled", lambda: True)
    monkeypatch.setenv("AZURE_CONFIG_DIR", "fixture-profile")
    monkeypatch.setattr(Settings, "load", classmethod(lambda cls, path: settings))
    monkeypatch.setattr(azure.identity, "AzureCliCredential", lambda **kwargs:
                        SimpleNamespace(get_token=lambda scope: SimpleNamespace(token="fixture-token")))
    monkeypatch.setattr(httpx, "HTTPTransport", lambda **kwargs: httpx.MockTransport(transport))
    # Template resolution is independent of proposer Settings and already has its own tests.
    monkeypatch.setattr(r1_preflight.template_identity, "resolve_label", lambda *args, **kwargs:
                        {"resolved_version": "5", "properties_sha256": "a" * 64})
    monkeypatch.setattr(r1_preflight.r0, "validate_template_observation", lambda value: None)

    result = r1_preflight.run(tmp_path / "outputs" / "preflight",
                             target="fsi-hc4-target-test", proposer="fsi-hc4-proposer-test")

    assert result["status"] == "verified_observations"
    assert result["get_operations"] == len(requested) == 4
    assert result["resource_mutations"] is False
    assert len(result["existing_proposer_specs"]) == 1
    proposer = result["existing_proposer_specs"][0]
    assert proposer["mode"] == "existing"
    assert proposer["deployment"] == name
    assert proposer["model"] == "gpt-5.4"
    assert proposer["observation"]["provisioning_state"] == "Succeeded"
    assert proposer["observation"]["resource_id_sha256"] == hashlib.sha256(
        resource_id.casefold().encode()).hexdigest()
    assert proposer["observation"]["account_sha256"] == hashlib.sha256(
        settings.account_resource_id.encode()).hexdigest()
    assert settings.frontier_deployment == "existing-reference"
