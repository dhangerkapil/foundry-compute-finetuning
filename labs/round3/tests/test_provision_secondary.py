"""Safety checks for the Q80 account provisioner's request boundary."""
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from labs.round3 import provision_secondary as provision


@pytest.mark.parametrize("endpoint", ["https://example.invalid", "https://example.invalid/",
    "https://example.invalid/openai/", "https://example.invalid/openai/v1/"])
def test_service_endpoint_has_exactly_one_v1_path(endpoint):
    assert provision.openai_v1_endpoint(endpoint) == "https://example.invalid/openai/v1"


@pytest.mark.parametrize("endpoint", ["http://example.invalid", "https://u:p@example.invalid",
    "https://example.invalid?token=secret", "https://example.invalid/unexpected"])
def test_unexpected_service_endpoint_is_rejected(endpoint):
    with pytest.raises(ValueError):
        provision.openai_v1_endpoint(endpoint)


@pytest.mark.parametrize("fail", [False, True])
def test_private_request_exists_only_during_dispatch(tmp_path, monkeypatch, fail):
    monkeypatch.setattr(provision, "PRIVATE_REQUESTS", tmp_path)
    runner = object.__new__(provision.Runner)
    runner.primary = SimpleNamespace(subscription_id="private-subscription")
    observed = []

    def dispatch(operation, args, **kwargs):
        request = Path(args[args.index("--body") + 1][1:])
        assert request.parent == tmp_path
        assert json.loads(request.read_text()) == {"name": "private-resource"}
        assert "private-resource" not in " ".join(args)
        observed.append(request)
        if fail:
            raise RuntimeError("simulated CLI failure")
        return {"ok": True}

    runner.command = dispatch
    with patch.object(provision.subprocess, "run", return_value=SimpleNamespace(returncode=0)):
        if fail:
            with pytest.raises(RuntimeError):
                runner.arm("create", "put", "/target", body={"name": "private-resource"}, mutation=True)
        else:
            assert runner.arm("create", "put", "/target", body={"name": "private-resource"}, mutation=True) == {"ok": True}
    assert len(observed) == 1 and not observed[0].exists()


def test_get_body_never_reaches_cli():
    runner = object.__new__(provision.Runner)
    runner.primary = SimpleNamespace(subscription_id="private-subscription")
    with pytest.raises(ValueError, match="cannot carry"):
        runner.arm("read", "get", "/target", body={})


def test_foreign_target_or_missing_tags_is_rejected():
    target = SimpleNamespace(account_resource_id="/expected", project_name="child")
    with pytest.raises(ValueError, match="no write"):
        provision.verify_owned({"id": "/other", "tags": provision.TAGS}, target)
    with pytest.raises(ValueError, match="no write"):
        provision.verify_owned({"id": "/expected", "tags": {}}, target)


def test_renamed_foundry_roles_are_recognized():
    assert {"Foundry Owner", "Foundry User", "Foundry Account Owner"} <= provision.ROLE_ALLOWLIST


@pytest.mark.parametrize("project_exists", [False, True])
def test_reconciliation_reads_only_exact_owned_resources(monkeypatch, project_exists):
    monkeypatch.setattr(provision, "persist", lambda receipt: None)
    target = SimpleNamespace(account_resource_id="/expected", project_name="child")
    calls = []
    runner = SimpleNamespace(receipt={"primary_endpoint_keys": {"account": ["irrelevant", "AI Foundry API"],
                                                               "project": ["AI Foundry API"]}})

    def arm(operation, method, resource_id, **kwargs):
        calls.append((method, resource_id, kwargs))
        if resource_id.endswith("/projects/child") and not project_exists:
            return None
        return {"id": resource_id, "tags": provision.TAGS, "properties": {"provisioningState": "Succeeded"}}

    runner.arm = arm
    provision.reconcile(None, target, runner)
    assert calls == [("get", "/expected", {"missing": True}),
                     ("get", "/expected/projects/child", {"missing": True})]
    assert runner.receipt["secondary_exists"] is True
    assert runner.receipt["secondary_project_exists"] is project_exists
    assert runner.receipt["status"] == "reconciled_incomplete"
    assert runner.receipt["primary_endpoint_keys"]["account"] == ["AI Foundry API"]
