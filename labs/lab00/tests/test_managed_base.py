from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import threading
from types import SimpleNamespace

import httpx
import pytest

from labs.lab00.managed_base import (API_VERSION, MAX_ACCELERATORS, MODEL, NAME, TEMPLATE,
    ArmFailure, ManagedArm, accelerator_count, deployment_body, prepare_receipt, verify_owned)
import labs.lab00.managed_base as managed


def settings():
    return SimpleNamespace(azure_config_dir="", tenant_id="test-tenant", subscription_id="test-sub",
                           account_resource_id="/subscriptions/test-sub/resourceGroups/rg/providers/Microsoft.CognitiveServices/accounts/account",
                           resource_group="rg", account_name="account", project_name="project",
                           project_endpoint="https://example.services.ai.azure.com/api/projects/project",
                           openai_endpoint="https://example.services.ai.azure.com")


def test_body_has_fixed_capacity_gpu_family_and_only_supported_schema_fields():
    body = deployment_body()
    assert body["sku"] == {"name":"GlobalManagedCompute", "capacity":1}
    assert body["properties"]["model"] == MODEL
    assert body["properties"]["acceleratorType"] == "A100_80GB"
    assert body["properties"]["versionUpgradeOption"] == "NoAutoUpgrade"
    assert "tags" not in body  # This ProxyResource's schema has no tags member.
    assert body["properties"]["deploymentTemplate"] == TEMPLATE
    with pytest.raises(ValueError):
        deployment_body(TEMPLATE.replace("nvidia-a100", "nvidia-h100"))


def test_receipt_bounds_cost_keeps_true_versions_and_never_extends_deadline(tmp_path):
    path=tmp_path/"receipt.json"
    now=datetime(2026,12,10,tzinfo=UTC)
    first=prepare_receipt(path,settings(),now=now)
    second=prepare_receipt(path,settings(),now=now+timedelta(hours=1))
    assert first["delete_by"] == second["delete_by"]
    assert first["maximum_estimated_usd"] == pytest.approx(63.20)
    assert first["model_asset_version"] == "10"
    assert first["training_catalog_version"] == "11"
    assert first["weight_lineage_equivalence"].startswith("UNVERIFIED")
    with pytest.raises(ValueError):
        prepare_receipt(tmp_path/"bad.json",settings(),lifetime_seconds=7201)
    assert "test-sub" not in path.read_text()


def test_refuse_foreign_deployment_and_out_of_bound_accelerators():
    good=deployment_body()
    verify_owned(good,good)
    for field,value in [("workshop","other")]:
        bad=deepcopy(good);bad["tags"]={field:value}
        with pytest.raises(ValueError):verify_owned(bad,good)
    for n in [0,9,True,1.5]:
        with pytest.raises(ValueError):accelerator_count({"properties":{"acceleratorsPerInstance":n}})
    assert accelerator_count({"properties":{"acceleratorsPerInstance":8}})==MAX_ACCELERATORS
    assert accelerator_count({"properties":{}}) is None


def test_latest_template_may_resolve_only_to_same_template_version():
    requested=deployment_body()
    deployed=deepcopy(requested)
    deployed["properties"]["deploymentTemplate"]=TEMPLATE.replace("labels/latest","versions/23")
    verify_owned(deployed,requested)
    deployed["properties"]["deploymentTemplate"]=TEMPLATE.replace("nvidia-a100","nvidia-h100")
    with pytest.raises(ValueError):verify_owned(deployed,requested)


def test_generic_404_needs_successful_bound_inventory():
    calls=[]
    def handler(req):
        calls.append(req)
        if req.url.path.endswith('/'+NAME):
            return httpx.Response(404,json={"error":{"code":"NotFound","message":"missing"}})
        return httpx.Response(200,json={"value":[]})
    arm=ManagedArm(settings(),token_provider=lambda:"t",transport=httpx.MockTransport(handler))
    try:assert arm.get() is None
    finally:arm.close()
    assert len(calls)==2
    assert all(req.url.params["api-version"]==API_VERSION for req in calls)


def test_parent_failure_cannot_be_claimed_as_deleted():
    def handler(req):
        return httpx.Response(404,json={"error":{"code":"NotFound","message":"missing"}})
    arm=ManagedArm(settings(),token_provider=lambda:"t",transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(ArmFailure):arm.get()
    finally:arm.close()


def test_inventory_cannot_escape_configured_account():
    arm=ManagedArm(settings(),token_provider=lambda:"t",transport=httpx.MockTransport(lambda req: None))
    try:
        with pytest.raises(ValueError):arm.request("GET","https://attacker.test/managedComputeDeployments")
    finally:arm.close()


def test_durable_lifecycle_deletes_at_original_deadline_and_records_receipts(tmp_path,monkeypatch):
    monkeypatch.setattr(managed,"ROOT",tmp_path)
    clock=[datetime(2026,12,10,tzinfo=UTC)]
    monkeypatch.setattr(managed,"utcnow",lambda:clock[0])
    class FakeArm:
        settings=settings()
        current=None
        calls=[]
        def get(self):return self.current
        def request(self,method,body=None):
            self.calls.append(method)
            if method=="PUT":
                self.current=deepcopy(body)
                self.current["properties"].update(provisioningState="Succeeded",acceleratorsPerInstance=1)
                return self.current
            if method=="DELETE":self.current=None;return {}
            raise AssertionError(method)
    arm=FakeArm()
    receipt=tmp_path/"receipt.json";registry=tmp_path/"RESOURCES.md"
    result=managed.run_bounded(arm,receipt,registry,lifetime_seconds=1,
                               sleep=lambda seconds:clock.__setitem__(0,clock[0]+timedelta(seconds=seconds)))
    assert result["status"]=="deleted"
    assert arm.calls==["PUT","DELETE"]
    assert result["accepted_at"]
    assert "deleted" in registry.read_text()
    assert "test-sub" not in receipt.read_text()


def test_existing_matching_resource_without_creation_receipt_is_never_adopted_or_deleted(tmp_path,monkeypatch):
    monkeypatch.setattr(managed,"ROOT",tmp_path)
    class FakeArm:
        settings=settings()
        def get(self):return deployment_body()
        def request(self,*args,**kwargs):raise AssertionError("No mutation is permitted")
    with pytest.raises(ValueError,match="already exists"):
        managed.run_bounded(FakeArm(),tmp_path/"receipt.json",tmp_path/"RESOURCES.md")


def accepted_receipt(tmp_path):
    path = tmp_path / "receipt.json"
    now = datetime(2026, 12, 11, tzinfo=UTC)
    prepare_receipt(path, settings(), now=now)
    value = deployment_body()
    value["name"] = NAME
    value["properties"].update(provisioningState="Succeeded", acceleratorsPerInstance=1, totalAccelerators=1)
    managed.update_receipt(path, status="ready", create_requested_at=now.isoformat(),
                           accepted_at=now.isoformat(), deployment=value, accelerators_per_instance=1)
    return path, value, now


@pytest.mark.parametrize("finish_before_stale_poll", [False, True])
def test_concurrent_delete_cannot_be_overwritten_by_stale_lifecycle_poll(tmp_path, monkeypatch, finish_before_stale_poll):
    """Hold a real lifecycle thread's GET while the separate deleter advances."""
    monkeypatch.setattr(managed, "ROOT", tmp_path)
    path, deployment, now = accepted_receipt(tmp_path)
    monkeypatch.setattr(managed, "utcnow", lambda: now)
    registry = tmp_path / "RESOURCES.md"
    snapshot_taken, release_snapshot = threading.Event(), threading.Event()
    delete_sent, release_delete, stale_poll_done = threading.Event(), threading.Event(), threading.Event()
    delete_finished = threading.Event()
    errors, results, cleanup_calls = [], {}, []

    def wait(event):
        if not event.wait(10):
            raise TimeoutError("Concurrent-delete test did not reach its next checkpoint")

    class FakeArm:
        settings = settings()
        current = deepcopy(deployment)
        lifecycle_gets = 0
        methods = []

        def get(self):
            if threading.current_thread().name == "lifecycle":
                self.lifecycle_gets += 1
                if self.lifecycle_gets == 2:
                    stale = deepcopy(self.current)
                    snapshot_taken.set()
                    wait(release_snapshot)
                    return stale
            return deepcopy(self.current)

        def request(self, method, **kwargs):
            assert method == "DELETE"
            self.methods.append(method)
            self.current["properties"]["provisioningState"] = "Deleting"
            delete_sent.set()
            return {}

    arm = FakeArm()
    original_delete = managed.delete_owned

    def tracked_delete(*args, **kwargs):
        cleanup_calls.append(threading.current_thread().name)
        return original_delete(*args, **kwargs)

    monkeypatch.setattr(managed, "delete_owned", tracked_delete)

    def pause(_):
        if threading.current_thread().name == "lifecycle":
            stale_poll_done.set()
            # The stale-poll assertions exercise the receipt race. Let
            # the deleter finish its registry update before final observation,
            # so this test does not also race two unrelated registry rewrites.
            wait(delete_finished)
        else:
            wait(release_delete)

    def worker(name, action):
        try:
            results[name] = action()
        except BaseException as error:
            errors.append(error)
        finally:
            if name == "deleter":
                delete_finished.set()

    lifecycle = threading.Thread(name="lifecycle", daemon=True, target=worker,
        args=("lifecycle", lambda: managed.run_bounded(arm, path, registry, sleep=pause)))
    deleter = threading.Thread(name="deleter", daemon=True, target=worker,
        args=("deleter", lambda: managed.delete_owned(arm, path, registry, sleep=pause)))
    lifecycle.start()
    try:
        wait(snapshot_taken)
        deleter.start()
        wait(delete_sent)
        if finish_before_stale_poll:
            arm.current = None
            release_delete.set()
            deleter.join(10)
            assert not deleter.is_alive()
        release_snapshot.set()
        if not finish_before_stale_poll:
            wait(stale_poll_done)
            local = json.loads(path.read_text())
            public = json.loads((tmp_path / "evidence/lab00/managed-base-deployment.json").read_text())
            assert local["status"] == public["status"] == "deletion_requested"
            assert local["delete_requested_at"] == now.isoformat()
            arm.current = None
            release_delete.set()
        lifecycle.join(10)
        deleter.join(10)
        assert not lifecycle.is_alive() and not deleter.is_alive()
        assert not errors
        local = json.loads(path.read_text())
        public = json.loads((tmp_path / "evidence/lab00/managed-base-deployment.json").read_text())
        assert local == public and local["status"] in managed.CLOSED_STATUSES
        assert results["lifecycle"]["status"] in managed.CLOSED_STATUSES
        assert results["deleter"]["status"] in managed.CLOSED_STATUSES
        assert arm.methods == ["DELETE"]
        assert cleanup_calls == ["deleter"]  # The lifecycle finally block did not retry cleanup.
    finally:
        release_snapshot.set()
        release_delete.set()
        delete_finished.set()
        lifecycle.join(10)
        if deleter.ident is not None:
            deleter.join(10)


def test_service_deleting_maps_to_deleting_and_waits_for_absence(tmp_path, monkeypatch):
    monkeypatch.setattr(managed, "ROOT", tmp_path)
    path, deployment, now = accepted_receipt(tmp_path)
    monkeypatch.setattr(managed, "utcnow", lambda: now)
    deployment["properties"]["provisioningState"] = "Deleting"

    class FakeArm:
        settings = settings()
        current = deployment

        def get(self):
            return self.current

        def request(self, *args, **kwargs):
            raise AssertionError("A deployment already deleting must not receive another DELETE")

    arm = FakeArm()
    states = []

    def advance(_):
        states.append(json.loads(path.read_text())["status"])
        arm.current = None

    result = managed.run_bounded(arm, path, tmp_path / "RESOURCES.md", sleep=advance)
    assert states == ["deleting"] and result["status"] == "already_absent"


def test_cleanup_of_terminal_receipt_does_not_query_or_delete_again(tmp_path, monkeypatch):
    monkeypatch.setattr(managed, "ROOT", tmp_path)
    path, _, now = accepted_receipt(tmp_path)
    managed.publish(path, settings(), {"status": "deleted", "deleted_at": now.isoformat()})

    class NoMoreRequests:
        settings = settings()

        def get(self):
            raise AssertionError("Terminal cleanup receipt needs no second deletion operation")

    result = managed.delete_owned(NoMoreRequests(), path, tmp_path / "RESOURCES.md")
    assert result["status"] == "deleted"
