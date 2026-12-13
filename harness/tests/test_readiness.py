import json
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest

from fsi_ft.config import Settings
from fsi_ft.readiness import ARM_SCOPE, check_environment


@pytest.fixture
def settings():
    return Settings(
        project_endpoint="https://sample.services.ai.azure.com/api/projects/project",
        openai_endpoint="https://sample.openai.azure.com", subscription_id="test-subscription",
        tenant_id="test-tenant", resource_group="test-resource-group", account_name="sample",
        project_name="project", location="test-region", frontier_deployment="frontier-existing",
    )


def _credential():
    return SimpleNamespace(get_token=Mock(return_value=SimpleNamespace(token="fixture-token-do-not-print")))


def _handler(settings, *, empty_models=False, fail=None, next_link=None, deployment_extra=None):
    def handle(request):
        assert request.headers["authorization"] == "Bearer fixture-token-do-not-print"
        assert request.method == "GET"
        assert request.url.params["api-version"] == settings.arm_api_version
        path = request.url.path
        if fail and path.endswith(fail):
            return httpx.Response(403, json={"error": {"message": "private account details"}})
        if path.endswith("/projects/project"):
            return httpx.Response(200, json={"properties": {"displayName": "private project", "endpoints": {"AIProject API": settings.project_endpoint}}})
        if path.endswith("/deployments"):
            item = {"name": "frontier-existing", "properties": {
                "provisioningState": "Succeeded",
                "model": {"name": "fixture-frontier", "version": "test", "format": "OpenAI", **(deployment_extra or {})},
            }}
            body = {"value": [item]}
            if next_link:
                body["nextLink"] = next_link
            return httpx.Response(200, json=body)
        if path.endswith("/models"):
            return httpx.Response(200, json={"value": [] if empty_models else [{"model": {"name": "gpt-oss-20b", "version": "test"}}]})
        if path.endswith("/usages"):
            return httpx.Response(200, json={"value": [{"name": {"value": "gpt-oss-20b"}, "currentValue": 0, "limit": 10, "unit": "Count"}]})
        raise AssertionError("Unexpected readiness request")
    return handle


def test_readiness_success_is_read_only_and_redacts_environment(settings):
    credential = _credential()
    result = check_environment(settings, credential=credential, transport=httpx.MockTransport(_handler(settings)))
    assert result["ok"]
    assert result["base_model_versions"] == ["test"]
    assert result["model_quota"][0]["limit"] == 10
    assert result["training_submission_verified"] is False
    credential.get_token.assert_called_once_with(ARM_SCOPE, tenant_id=settings.tenant_id)
    serialized = json.dumps(result)
    for private in (settings.subscription_id, settings.tenant_id, settings.resource_group, "fixture-token-do-not-print"):
        assert private not in serialized


def test_readiness_auth_failure_never_makes_network_call(settings):
    credential = SimpleNamespace(get_token=Mock(side_effect=RuntimeError("private credential detail")))
    handle = Mock(side_effect=AssertionError("Network must not be reached"))
    result = check_environment(settings, credential=credential, transport=httpx.MockTransport(handle))
    assert not result["ok"]
    assert result["checks"] == [{"check": "authentication", "ok": False, "error": "RuntimeError"}]
    assert "private credential" not in json.dumps(result)
    handle.assert_not_called()


def test_readiness_missing_base_model_fails(settings):
    result = check_environment(settings, credential=_credential(), transport=httpx.MockTransport(_handler(settings, empty_models=True)))
    assert not result["ok"]
    assert {"check": "base_model_in_catalog", "ok": False} in result["checks"]


def test_readiness_http_error_is_redacted_and_other_checks_continue(settings):
    result = check_environment(settings, credential=_credential(), transport=httpx.MockTransport(_handler(settings, fail="/projects/project")))
    assert not result["ok"]
    assert {"check": "project", "ok": False, "error": "HTTP 403"} in result["checks"]
    assert any(check["check"] == "quota_inventory" for check in result["checks"])
    assert "private account" not in json.dumps(result)


@pytest.mark.parametrize("url", [
    "https://evil.example/subscriptions/test-subscription/next?api-version=2025-06-01",
    "http://management.azure.com/subscriptions/test-subscription/next?api-version=2025-06-01",
    "https://management.azure.com/subscriptions/other-subscription/next?api-version=2025-06-01&back=/subscriptions/test-subscription/",
])
def test_readiness_rejects_unsafe_pagination_before_sending_token(settings, url):
    base_handler = _handler(settings, next_link=url)
    followup_sent = []

    def handle(request):
        if str(request.url) == url:
            followup_sent.append(str(request.url))
            return httpx.Response(200, json={"value": []})
        return base_handler(request)

    result = check_environment(settings, credential=_credential(), transport=httpx.MockTransport(handle))
    assert not followup_sent
    assert not result["ok"]
    assert {"check": "deployments", "ok": False, "error": "ValueError"} in result["checks"]


def test_readiness_does_not_copy_private_model_metadata_into_evidence(settings):
    private_source = settings.account_resource_id + "/private-source"
    result = check_environment(settings, credential=_credential(), transport=httpx.MockTransport(
        _handler(settings, deployment_extra={"source": private_source, "sourceAccount": private_source})))
    assert private_source not in json.dumps(result)
    assert result["deployments"][0]["model"]["name"] == "fixture-frontier"
