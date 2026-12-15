import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft import deploy


@pytest.fixture
def settings():
    return SimpleNamespace(subscription_id="subscription", resource_group="group", account_name="account",
                           azure_config_dir="test-profile", arm_api_version="2024-10-01")


def runner_for(responses, calls):
    responses = iter(responses)
    def run(command, **kwargs):
        body = None
        if "--body" in command:
            body = json.loads(Path(command[command.index("--body") + 1][1:]).read_text())
        calls.append((command, kwargs, body))
        value = next(responses)
        if isinstance(value, SimpleNamespace):
            return value
        if value == "404":
            return SimpleNamespace(returncode=1, stdout="", stderr="ERROR: (DeploymentNotFound) Deployment was not found.")
        return SimpleNamespace(returncode=0, stdout=json.dumps(value), stderr="")
    return run


@pytest.mark.parametrize("sku", ["GlobalStandard", "DataZoneStandard", "Developer"])
def test_create_has_model_version_sku_and_workshop_tag(settings, sku):
    calls = []
    response = {"name": "fsi-lab0-base-test", "properties": {"provisioningState": "Succeeded"}}
    result = deploy.create_deployment(settings, "fsi-lab0-base-test", model="gpt-oss-20b",
        model_version="1", sku=sku, runner=runner_for(["404", response, response], calls))
    assert result == response
    assert calls[1][2] == {"sku": {"name": sku, "capacity": 1}, "tags": {"workshop": "fsi-ft"},
                           "properties": {"model": {"name": "gpt-oss-20b", "format": "OpenAI", "version": "1"}}}
    assert calls[1][1]["env"]["AZURE_CONFIG_DIR"] == "test-profile"
    assert "--subscription" in calls[1][0]


def test_create_refuses_replacing_existing_deployment(settings):
    calls = []
    with pytest.raises(deploy.DeploymentExists, match="already exists"):
        deploy.create_deployment(settings, "fsi-lab0-base-test", runner=runner_for([
            {"properties": {"model": {"name": "other-model"}}}], calls))
    assert len(calls) == 1
    assert issubclass(deploy.DeploymentExists, ValueError)  # callers catching ValueError still do


def test_delete_requires_live_tag_and_waits_for_absence(settings):
    calls = []
    with pytest.raises(ValueError, match="without workshop"):
        deploy.delete_deployment(settings, "fsi-lab0-base-test", runner=runner_for([{}], calls))
    assert len(calls) == 1
    calls.clear()
    result = deploy.delete_deployment(settings, "fsi-lab0-base-test", runner=runner_for([
        {"tags": {"workshop": "fsi-ft"}}, {}, "404"], calls))
    assert result["status"] == "deleted"
    assert calls[1][0][3] == "DELETE"


def test_cannot_delete_frontier_or_leave_account(settings):
    with pytest.raises(ValueError, match="deployment name"):
        deploy.delete_deployment(settings, "frontier-comparator")
    with pytest.raises(ValueError, match="left the configured account"):
        deploy.arm_request(settings, "GET", "https://evil.example/steal")
    with pytest.raises(ValueError, match="left the configured account"):
        deploy.arm_request(settings, "GET", "/subscriptions/other")


def test_list_paginates(settings):
    calls = []
    second = "https://management.azure.com" + deploy.account_path(settings) + "/deployments?skip=2"
    result = deploy.list_deployments(settings, runner=runner_for([
        {"value": [{"name": "one"}], "nextLink": second}, {"value": [{"name": "two"}]}], calls))
    assert [item["name"] for item in result] == ["one", "two"]


def test_failed_deployment_does_not_wait_to_timeout(settings):
    with pytest.raises(RuntimeError, match="terminal state Failed"):
        deploy.wait_for_deployment(settings, "fsi-lab0-base-test", runner=runner_for([
            {"properties": {"provisioningState": "Failed"}}], []))


def test_deployment_receipt_is_available_before_failed_wait(settings):
    receipt = Mock()
    with pytest.raises(RuntimeError, match="terminal state Failed"):
        deploy.create_deployment(settings, "fsi-lab0-base-test", on_created=receipt,
            runner=runner_for(["404", {"name": "fsi-lab0-base-test"},
                              {"properties": {"provisioningState": "Failed"}}], []))
    receipt.assert_called_once_with({"name": "fsi-lab0-base-test"})


def test_managed_compute_requires_lab_recipe():
    with pytest.raises(NotImplementedError, match="model-specific"):
        deploy.deploy_managed_compute()


@pytest.mark.parametrize("stderr", [
    'ERROR: Not Found({"error": {"code": "DeploymentNotFound", "message": "Missing deployment"}})',
    '{"code": "DeploymentNotFound", "message": "Missing deployment"}',
    'ERROR: (DeploymentNotFound) Missing deployment',
    'ERROR: Missing deployment\nCode: DeploymentNotFound\nMessage: Missing deployment',
])
def test_only_explicit_deployment_not_found_is_absent(settings, stderr):
    runner = Mock(return_value=SimpleNamespace(returncode=1, stdout="", stderr=stderr))
    assert deploy.delete_deployment(settings, "fsi-lab0-base-test", runner=runner)["status"] == "already_absent"
    assert runner.call_count == 1


@pytest.mark.parametrize("stderr", [
    'ERROR: (ParentResourceNotFound) Parent account was not found',
    'ERROR: (ResourceGroupNotFound) Resource group was not found',
    'ERROR: (SubscriptionNotFound) Subscription was not found',
    'ERROR: (404) Not Found',
    'ERROR: DeploymentNotFound occurred in another resource',
    '{"error": {"code": "ParentResourceNotFound", "message": "DeploymentNotFound"}}',
    '{"error": {"code": "ResourceGroupNotFound", "details": [{"code": "DeploymentNotFound"}]}}',
])
def test_ambiguous_or_parent_not_found_never_means_deployment_absent(settings, stderr):
    runner = Mock(return_value=SimpleNamespace(returncode=1, stdout="", stderr=stderr))
    with pytest.raises(deploy.ArmError) as caught:
        deploy.delete_deployment(settings, "fsi-lab0-base-test", runner=runner)
    assert not caught.value.not_found
    assert runner.call_count == 1


def test_deployment_error_code_does_not_prove_account_absence(settings):
    runner = Mock(return_value=SimpleNamespace(returncode=1, stdout="", stderr="ERROR: (DeploymentNotFound) Missing"))
    with pytest.raises(deploy.ArmError) as caught:
        deploy.arm_request(settings, "GET", deploy.account_path(settings), runner=runner)
    assert not caught.value.not_found


def error_response(code):
    return SimpleNamespace(returncode=1, stdout="", stderr="ERROR: Not Found(" +
                           json.dumps({"error": {"code": code, "message": "Unavailable"}}) + ")")


@pytest.mark.parametrize("code", ["NotFound", "ResourceNotFound"])
def test_generic_child_not_found_requires_confirming_parent_inventory(settings, code):
    calls = []
    result = deploy.delete_deployment(settings, "fsi-lab0-base-test",
        runner=runner_for([error_response(code), {"value": [{"name": "other"}]}], calls))
    assert result["status"] == "already_absent"
    assert len(calls) == 2
    assert calls[0][0][calls[0][0].index("--url") + 1].split("?")[0].endswith("/deployments/fsi-lab0-base-test")
    assert calls[1][0][calls[1][0].index("--url") + 1].split("?")[0].endswith("/deployments")


def test_generic_arm_error_retains_code_without_claiming_absence(settings):
    with pytest.raises(deploy.ArmError) as caught:
        deploy.arm_request(settings, "GET", deploy.account_path(settings) + "/deployments/fsi-lab0-base-test",
                           runner=runner_for([error_response("NotFound")], []))
    assert caught.value.error_code == "NotFound"
    assert not caught.value.not_found


@pytest.mark.parametrize("parent_code", ["NotFound", "ResourceNotFound", "ParentResourceNotFound", "Forbidden"])
def test_generic_child_not_found_with_failed_parent_inventory_is_not_absent(settings, parent_code):
    calls = []
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test",
            runner=runner_for([error_response("NotFound"), error_response(parent_code)], calls))
    assert not caught.value.not_found
    assert caught.value.error_code == "NotFound"
    assert len(calls) == 2


@pytest.mark.parametrize("name", ["fsi-lab0-base-test", "FSI-LAB0-BASE-TEST"])
def test_generic_child_error_is_not_absence_when_inventory_contains_target(settings, name):
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test",
            runner=runner_for([error_response("NotFound"), {"value": [{"name": name}]}], []))
    assert not caught.value.not_found


def test_target_on_later_inventory_page_prevents_false_absence(settings):
    calls = []
    next_link = "https://management.azure.com" + deploy.account_path(settings) + "/deployments?skip=2"
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test", runner=runner_for([
            error_response("NotFound"), {"value": [], "nextLink": next_link},
            {"value": [{"name": "FSI-LAB0-BASE-TEST"}]}], calls))
    assert not caught.value.not_found
    assert len(calls) == 3


@pytest.mark.parametrize("page", [
    {}, [], {"value": None}, {"value": {}}, {"value": [None]}, {"value": ["other"]},
    {"value": [{}]}, {"value": [{"name": ""}]}, {"value": [{"name": "other/child"}]},
    {"value": [{"name": "other", "id": "/other/account/deployments/other"}]},
    {"value": [], "nextLink": False}, {"value": [], "nextLink": 123},
])
def test_malformed_inventory_never_confirms_absence(settings, page):
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test",
            runner=runner_for([error_response("NotFound"), page], []))
    assert not caught.value.not_found


@pytest.mark.parametrize("url", [
    "https://evil.example/collection",
    "https://management.azure.com/subscriptions/other/resourceGroups/group/providers/Microsoft.CognitiveServices/accounts/account/deployments",
    "https://management.azure.com{account}/models?skip=2",
    "https://management.azure.com{account}/deployments/other?skip=2",
    "http://management.azure.com{account}/deployments?skip=2",
    "https://management.azure.com{account}/deployments?skip=2#fragment",
])
def test_inventory_pagination_cannot_leave_exact_collection(settings, url):
    calls = []
    page = {"value": [], "nextLink": url.format(account=deploy.account_path(settings))}
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test",
            runner=runner_for([error_response("NotFound"), page], calls))
    assert not caught.value.not_found
    assert len(calls) == 2


def test_creation_works_after_independently_confirming_generic_absence(settings):
    calls = []
    response = {"name": "fsi-lab0-base-test"}
    result = deploy.create_deployment(settings, "fsi-lab0-base-test", wait=False,
        runner=runner_for([error_response("NotFound"), {"value": []}, response], calls))
    assert result == response
    assert [call[0][3] for call in calls] == ["GET", "GET", "PUT"]
    assert calls[-1][2]["tags"] == {"workshop": "fsi-ft"}


def test_delete_waits_for_parent_inventory_after_generic_child_absence(settings):
    calls = []
    result = deploy.delete_deployment(settings, "fsi-lab0-base-test", runner=runner_for([
        {"tags": {"workshop": "fsi-ft"}}, {}, error_response("NotFound"), {"value": []}], calls))
    assert result["status"] == "deleted"
    assert [call[0][3] for call in calls] == ["GET", "DELETE", "GET", "GET"]


def test_lookup_shares_timeout_budget_across_child_and_inventory_pages(settings, monkeypatch):
    clock = {"now": 0.0}
    monkeypatch.setattr(deploy.time, "monotonic", lambda: clock["now"])
    next_link = "https://management.azure.com" + deploy.account_path(settings) + "/deployments?skip=2"
    replies = iter([(4, error_response("NotFound")),
                    (3, SimpleNamespace(returncode=0, stdout=json.dumps({"value": [], "nextLink": next_link}), stderr="")),
                    (2, SimpleNamespace(returncode=0, stdout=json.dumps({"value": []}), stderr=""))])
    budgets = []
    def run(_command, **kwargs):
        budgets.append(kwargs["timeout"])
        elapsed, response = next(replies)
        clock["now"] += elapsed
        return response
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test", timeout=10, runner=run)
    assert caught.value.not_found
    assert budgets == [10, 6, 3]


@pytest.mark.parametrize("elapsed", [6, 11])
def test_expired_lookup_budget_cannot_confirm_absence(settings, monkeypatch, elapsed):
    clock = {"now": 0.0}
    monkeypatch.setattr(deploy.time, "monotonic", lambda: clock["now"])
    budgets = []
    def run(_command, **kwargs):
        budgets.append(kwargs["timeout"])
        if len(budgets) == 1:
            clock["now"] += elapsed
            return error_response("NotFound")
        clock["now"] += 5
        return SimpleNamespace(returncode=0, stdout='{"value": []}', stderr="")
    with pytest.raises(deploy.ArmError) as caught:
        deploy.get_deployment(settings, "fsi-lab0-base-test", timeout=10, runner=run)
    assert not caught.value.not_found
    assert budgets == ([10, 4] if elapsed == 6 else [10])
