"""O20 bounded hosts: fake cloud only, with unchanged request/expiry checks."""
from contextlib import nullcontext
from copy import deepcopy
from types import SimpleNamespace

import pytest

from labs.round2 import scoped_host as h
from labs.round2.tests.test_guard import cfg


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(h.run, "ROOT", tmp_path)
    monkeypatch.setattr(h.run, "PUBLIC", tmp_path / "evidence/round2")
    monkeypatch.setattr(h.run, "LOCAL", tmp_path / "outputs/round2")
    monkeypatch.setattr(h, "enabled", lambda: None)
    monkeypatch.setattr(h, "resource_lock", lambda: nullcontext())
    monkeypatch.setattr(h, "LIFETIME", 320)
    ticks, calls, resources, accounting = [10000.], [], {}, []
    monkeypatch.setattr(h.time, "time", lambda: ticks[0])
    monkeypatch.setattr(h, "account_start", lambda *args: accounting.append(args))
    monkeypatch.setattr(h, "account_end", lambda *args: accounting.append(args))
    selected = {"tracks": {"a": {"model": "gpt-oss-20b.selected", "request_options": {"max_completion_tokens": 8192}}}}
    monkeypatch.setattr(h, "selection", lambda *args: deepcopy(selected))
    settings = cfg()
    def get(settings, name, **kwargs):
        calls.append(("GET", name))
        if name not in resources:
            raise h.deploy.ArmError("absent", not_found=True)
        return deepcopy(resources[name])
    def request(settings, method, path, *, body=None, **kwargs):
        name = path.rsplit("/", 1)[-1]
        calls.append((method, name))
        if method == "PUT":
            intent = h.run.read(h.paths("a-extract")[1] / "intent.json")
            state = h.run.read(h.paths("a-extract")[0] / "state.json")
            assert accounting and state["put_dispatched"] and state["intent_sha256"] == h.canonical_hash(intent)
            resources[name] = {"name": name, "id": path, **body, "systemData": {"createdAt": h.date(ticks[0])}}
            resources[name]["properties"]["provisioningState"] = "Succeeded"
        elif method == "DELETE":
            resources.pop(name, None)
        else:
            raise AssertionError(method)
        return deepcopy(resources.get(name, {}))
    monkeypatch.setattr(h.deploy, "get_deployment", get)
    monkeypatch.setattr(h.deploy, "arm_request", request)
    return SimpleNamespace(settings=settings, ticks=ticks, calls=calls, resources=resources,
        accounting=accounting, selected=selected, sleep=lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))


def launch(world):
    return h.serverless(world.settings, "a-extract", "selection.json", "a" * 64, sleep=world.sleep)


def test_bounded_host_has_one_put_immutable_deadline_and_confirmed_delete(world):
    result = launch(world)
    assert result["status"] == "deleted" and not world.resources
    assert result["delete_by_epoch"] == 10320
    assert [method for method, _ in world.calls].count("PUT") == 1
    assert [method for method, _ in world.calls].count("DELETE") == 1
    with pytest.raises(ValueError, match="recreated"):
        launch(world)


def test_existing_name_is_not_adopted_or_deleted(world):
    world.resources["fsi-r2-a-extract-o20a"] = {"foreign": True}
    with pytest.raises(ValueError, match="already exists"):
        launch(world)
    assert all(method == "GET" for method, _ in world.calls)


def test_pending_unknown_put_is_never_replayed(world, monkeypatch):
    original = h.deploy.arm_request
    def uncertain(settings, method, path, **kwargs):
        if method == "PUT":
            world.calls.append(("PUT", path.rsplit("/", 1)[-1]))
            raise TimeoutError("unknown result")
        return original(settings, method, path, **kwargs)
    monkeypatch.setattr(h.deploy, "arm_request", uncertain)
    assert launch(world)["status"] == "needs_reconciliation"
    assert launch(world)["status"] == "needs_reconciliation"
    assert [method for method, _ in world.calls].count("PUT") == 1


def test_stop_marker_prevents_new_put(world):
    h.save(h.paths("a-extract")[0] / "stop.json", {"task": "T78"})
    with pytest.raises(ValueError, match="stop marker"):
        launch(world)
    assert not world.calls


@pytest.mark.parametrize("changed", ["model", "createdAt", "tag", "account"])
def test_cleanup_rejects_changed_identity(world, changed):
    def stop_on_ready(seconds):
        local, public = h.paths("a-extract")
        intent, state = h.run.read(public / "intent.json"), h.run.read(local / "state.json")
        value = world.resources[intent["name"]]
        if changed == "model": value["properties"]["model"]["name"] = "foreign"
        elif changed == "createdAt": value["systemData"]["createdAt"] = h.date(world.ticks[0] + 1)
        elif changed == "tag": value["tags"][h.TAG] = "foreign"
        else: value["id"] = "/foreign/account/deployments/" + intent["name"]
        h.save(local / "stop.json", {"task": "T78"})
    with pytest.raises(ValueError, match="exact O20"):
        h.serverless(world.settings, "a-extract", "selection.json", "a" * 64, sleep=stop_on_ready)
    assert not any(method == "DELETE" for method, _ in world.calls)


def test_managed_wrapper_keeps_poll_receipts_ignored(world, monkeypatch):
    calls = []
    arm = SimpleNamespace(settings=world.settings, close=lambda: calls.append("close"))
    monkeypatch.setattr(h, "ScopedManagedArm", lambda settings: arm)
    monkeypatch.setattr(h.managed, "prepare_receipt", lambda *args, **kwargs: {"delete_by": h.date(17200)})
    def bounded(arm, path, registry, **kwargs):
        assert kwargs["lifetime_seconds"] == 320
        assert h.managed.NAME == "fsi-lab00-r2-base-o20a" and h.managed.MAX_ACCELERATORS == 1
        assert h.managed.OWNER_TASK == "T78"
        assert h.managed.PUBLIC_RECEIPT.is_relative_to(h.run.LOCAL)
        value = {"status": "deleted", "name": h.managed.NAME}
        h.save(path, value)
        return value
    monkeypatch.setattr(h.managed, "run_bounded", bounded)
    assert h.managed_host(world.settings, "selection.json", "a" * 64)["status"] == "deleted"
    assert calls == ["close"] and (h.paths("base")[1] / "managed.json").exists()


def test_second_managed_lifecycle_is_rejected_before_cloud(world, monkeypatch):
    monkeypatch.setattr(h, "ScopedManagedArm", lambda settings: pytest.fail("Second owner reached ARM"))
    with h.run.lock("o20-host-base"):
        with pytest.raises(OSError):
            h.managed_host(world.settings, "selection.json", "a" * 64)


@pytest.mark.parametrize("tid", ["expected-tenant", "EXPECTED-TENANT", "different-tenant", None])
def test_scoped_credential_uses_subscription_and_checks_returned_tenant(monkeypatch, tid):
    import base64
    import json
    import os
    payload = base64.urlsafe_b64encode(json.dumps({"tid": tid}).encode()).decode().rstrip("=")
    token = SimpleNamespace(token="e30." + payload + ".fixture", expires_on=4_000_000_000)
    constructors, forwarded = [], []
    def get_token(*scopes, **kwargs):
        forwarded.append((scopes, kwargs))
        return token
    def credential(**kwargs):
        constructors.append(kwargs)
        return SimpleNamespace(get_token=get_token)
    monkeypatch.setattr(h.managed, "AzureCliCredential", credential)
    monkeypatch.setenv("AZURE_CONFIG_DIR", "inherited-profile")
    value = h.ScopedCliCredential(SimpleNamespace(tenant_id="expected-tenant", subscription_id="mapped-subscription"))
    assert constructors == [{"subscription": "mapped-subscription", "process_timeout": 120}]
    if isinstance(tid, str) and tid.casefold() == "expected-tenant":
        assert value.get_token("scope", tenant_id="expected-tenant", claims="fixture-claims") is token
    else:
        with pytest.raises(ValueError, match="different or missing tenant"):
            value.get_token("scope", tenant_id="expected-tenant", claims="fixture-claims")
    assert forwarded == [(("scope",), {"claims": "fixture-claims"})]
    assert os.environ["AZURE_CONFIG_DIR"] == "inherited-profile"
    with pytest.raises(ValueError, match="caller named"):
        value.get_token("scope", tenant_id="other-tenant")
    assert len(forwarded) == 1


def test_scoped_credential_rejects_malformed_token_without_logging_it(monkeypatch):
    marker = "fixture-private-token"
    monkeypatch.setattr(h.managed, "AzureCliCredential", lambda **kwargs:
        SimpleNamespace(get_token=lambda *a, **k: SimpleNamespace(token=marker)))
    value = h.ScopedCliCredential(SimpleNamespace(tenant_id="expected-tenant", subscription_id="mapped-subscription"))
    with pytest.raises(ValueError, match="malformed tenant claims") as error:
        value.get_token("scope")
    assert marker not in str(error.value)
