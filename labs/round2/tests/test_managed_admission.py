"""Invented lifecycle/BuildCoordinator fixtures; no cloud calls or workshop data reads."""
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from fsi_ft.cleanup import HEADER, SEPARATOR
from fsi_ft.evaluate import canonical_hash
from labs.round2 import managed_admission as live
from labs.round2.freeze_eval import managed


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(live.managed_base, "enabled", lambda: True)
    created = 1_797_105_600.
    w = SimpleNamespace(root=tmp_path, now=created + 600, calls=[], closes=0, bus_calls=[], after_get=None)
    w.settings = SimpleNamespace(account_resource_id="/subscriptions/fixture/resourceGroups/fixture/providers/Microsoft.CognitiveServices/accounts/fixture",
        tenant_id="fixture-tenant", subscription_id="fixture-subscription", resource_group="fixture-group",
        account_name="fixture-account", project_name="fixture-project", project_endpoint="https://project.invalid",
        openai_endpoint="https://inference.invalid", azure_config_dir="unused")
    w.name = "fsi-lab01-r2-base-fixture"
    w.template = live.managed_slots.TEMPLATE_PREFIX + "fixture-version"
    request = live.managed_base.deployment_body(w.template)
    w.arm = {"id": w.settings.account_resource_id + "/managedComputeDeployments/" + w.name,
        "name": w.name, "sku": deepcopy(request["sku"]), "systemData": {"createdAt": live._stamp(created + 30)},
        "properties": {**request["properties"], "provisioningState": "Succeeded", "acceleratorsPerInstance": 1}}
    w.receipt = {"name": w.name, "api_version": live.managed_base.API_VERSION,
        "account_sha256": live.managed_base.account_fingerprint(w.settings),
        "created_at": live._stamp(created), "create_requested_at": live._stamp(created + 10),
        "accepted_at": live._stamp(created + 40), "delete_by": live._stamp(created + 7200),
        "lifetime_seconds": 7200, "updated_at": live._stamp(w.now), "request": request,
        "max_accelerators": 1, "model_asset_version": "10", "accelerators_per_instance": 1,
        "status": "ready", "deployment": deepcopy(w.arm), "ownership": "Legacy prose has no authority"}
    w.local = tmp_path / "outputs/round2/managed/receipt.json"
    w.public = tmp_path / "evidence/round2/managed/receipt.json"
    w.registry = tmp_path / "evidence/RESOURCES.md"
    w.state_path = tmp_path / ".agents/coord/state.json"
    w.holder = {"agent": "agent_b", "session": "run:fixture", "task": "T78",
                "since": live._stamp(created - 60), "until": live._stamp(created + 9600), "purpose": "fixture"}
    w.state = {"resources": {live.GPU_RESOURCE: {"holder": w.holder}}}
    w.sessions = [{"agent": "agent_b", "session": "run:fixture", "task": "T78", "pid": 1}]
    w.job = {"job_id": "J1", "task": "T78", "agent": "agent_b", "status": "running", "process_alive": True,
             "ended": None, "started": live._stamp(created - 60), "timeout_minutes": 160, "cwd": str(tmp_path),
             "command": ".venv\\Scripts\\python.exe -m labs.lab00.managed_base run "
                "--receipt outputs/round2/managed/receipt.json --public-receipt evidence/round2/managed/receipt.json "
                "--registry evidence/RESOURCES.md --template " + w.template + " --lifetime-seconds 7200 "
                "--name " + w.name + " --owner-task T78 --max-accelerators 1"}

    def save_receipts():
        write(w.local, w.receipt)
        write(w.public, w.receipt)
    w.save = save_receipts
    w.save()
    write(w.state_path, w.state)
    w.registry.write_text(HEADER + "\n" + SEPARATOR + "\n| " + w.name + " | managed_compute_deployment | "
        + live._stamp(created + 40) + " | T78 | " + w.receipt["delete_by"] + " | active |\n", encoding="utf-8")

    def bus(tool, **args):
        w.bus_calls.append((tool, args))
        if tool == "job_status":
            assert args == {"job_id": "J1", "tail_lines": 1}
            return deepcopy(w.job)
        assert (tool, args) == ("get_inbox", {"peek": True})
        return {"active_sessions": deepcopy(w.sessions)}

    class Arm:
        def __init__(self, settings):
            assert settings is w.settings
            self.collection = "https://management.azure.com" + settings.account_resource_id + "/managedComputeDeployments"
            self.url = "wrong-until-scoped"
        def request(self, method):
            w.calls.append((method, self.url))
            if w.after_get:
                w.after_get()
            return deepcopy(w.arm)
        def close(self):
            w.closes += 1

    w.make = lambda: live.ManagedLifecycleAdmission(root=tmp_path, settings=w.settings,
        receipt=w.local, public_receipt=w.public, cleanup_job="J1", bus=bus, arm_factory=Arm, clock=lambda: w.now)
    return w


def test_real_observation_schema_normalizes_without_writing(world):
    before = {p: p.read_bytes() for p in world.root.rglob("*") if p.is_file()}
    original_name = live.managed_base.NAME
    result = world.make().inspect()
    assert result["receipt"]["owner_task"] == "T78"
    assert "owner_task" not in world.receipt
    assert managed(result["receipt"], result["identity"])["lifetime_seconds"] == 7200
    assert result["controls"]["cleanup"]["job_id"] == "J1"
    assert result["controls"]["lease"]["resource"] == live.GPU_RESOURCE
    assert result["controls"]["observation_only"] is True
    assert "spend_entry_sha256" not in result["controls"]
    assert world.calls == [("GET", "https://management.azure.com" + world.arm["id"])]
    assert world.closes == 1 and live.managed_base.NAME == original_name
    assert {p: p.read_bytes() for p in world.root.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("field,value", [("status", "cancelled"), ("process_alive", False), ("task", "T9"),
    ("agent", "agent_a"), ("timeout_minutes", 125), ("ended", "finished"), ("cwd", "")])
def test_cleanup_must_be_live_owned_and_cover_original_expiry(world, field, value):
    world.job[field] = value
    with pytest.raises(ValueError, match="cleanup|Cleanup"):
        world.make().inspect()
    assert world.calls == []


@pytest.mark.parametrize("old,new", [("--owner-task T78", "--owner-task T3"),
    ("--max-accelerators 1", "--max-accelerators 8"), ("--lifetime-seconds 7200", "--lifetime-seconds 3600"),
    ("--receipt outputs/round2/managed/receipt.json", "--receipt outputs/other.json"),
    ("managed_base run", "managed_base delete"), ("--registry evidence/RESOURCES.md", "--registry evidence/other.md")])
def test_cleanup_command_must_address_exact_receipt(world, old, new):
    world.job["command"] = world.job["command"].replace(old, new)
    with pytest.raises(ValueError, match="Cleanup"):
        world.make().inspect()
    assert world.calls == []


@pytest.mark.parametrize("suffix", [" --name ignored", " & echo unrelated", " --unknown value"])
def test_cleanup_rejects_ambiguous_or_extra_options(world, suffix):
    world.job["command"] += suffix
    with pytest.raises(ValueError, match="Cleanup"):
        world.make().inspect()


def test_cleanup_timeout_accepts_exact_scheduling_margin_but_not_less(world):
    # Job starts 60 seconds before receipt creation:151 minutes covers the
    # original120-minute lifetime plus the explicit30-minute cleanup margin.
    world.job["timeout_minutes"] = 151
    assert world.make().inspect()["controls"]["cleanup"]["expires_at"] == live._stamp(
        live.managed_slots.instant(world.receipt["delete_by"]) + live.CLEANUP_SECONDS)
    world.job["timeout_minutes"] = 151 - 1 / 60
    with pytest.raises(ValueError, match="timeout"):
        world.make().inspect()


def test_lease_accepts_exact_cleanup_margin_and_same_session_renewal(world):
    boundary = live.managed_slots.instant(world.receipt["delete_by"]) + live.CLEANUP_SECONDS
    world.holder["until"] = live._stamp(boundary)
    write(world.state_path, world.state)
    admission = world.make()
    assert admission.inspect()["controls"]["lease"]["expires_at"] == live._stamp(boundary)
    def renew():
        world.holder["until"] = live._stamp(boundary + 600)
        write(world.state_path, world.state)
    world.after_get = renew
    assert admission.inspect()["controls"]["lease"]["expires_at"] == live._stamp(boundary + 600)
    world.after_get = None
    world.holder["until"] = live._stamp(boundary - 1)
    write(world.state_path, world.state)
    with pytest.raises(ValueError, match="cleanup margin"):
        admission.inspect()


@pytest.mark.parametrize("change", ["missing", "expired", "short", "wrong_task", "dead_session", "queue_only",
                                    "missing_pid", "zero_pid", "boolean_pid"])
def test_gpu_lease_comes_from_actual_holder_and_live_session(world, change):
    if change == "missing":
        world.state["resources"] = {}
    elif change == "expired":
        world.holder["until"] = live._stamp(world.now - 1)
    elif change == "short":
        world.holder["until"] = live._stamp(world.now + 1200)
    elif change == "wrong_task":
        world.holder["task"] = "T3"
    elif change == "dead_session":
        world.sessions = []
    elif change == "queue_only":
        world.state["resources"][live.GPU_RESOURCE] = {"queue": [world.holder], "holder": None}
    elif change == "missing_pid":
        world.sessions[0].pop("pid")
    elif change == "zero_pid":
        world.sessions[0]["pid"] = 0
    else:
        world.sessions[0]["pid"] = True
    write(world.state_path, world.state)
    with pytest.raises(ValueError, match="lease|GPU"):
        world.make().inspect()
    assert world.calls == []


@pytest.mark.parametrize("change", ["wrong_task", "expired", "duplicate"])
def test_registry_is_actual_ownership_authority(world, change):
    source = world.registry.read_text(encoding="utf-8")
    if change == "wrong_task":
        source = source.replace(" | T78 | ", " | T3 | ")
    elif change == "expired":
        source = source.replace(" | active |", " | deleted |")
    else:
        source += source.splitlines()[-1] + "\n"
    world.registry.write_text(source, encoding="utf-8")
    with pytest.raises(ValueError, match="registry|ownership"):
        world.make().inspect()
    assert world.calls == []


@pytest.mark.parametrize("change", ["stale", "latest_template", "eight_gpus", "not_ready", "too_late"])
def test_receipt_must_be_pinned_fresh_and_inside_original_window(world, change):
    if change == "stale":
        world.receipt["updated_at"] = live._stamp(world.now - 181)
    elif change == "latest_template":
        world.receipt["request"]["properties"]["deploymentTemplate"] = live.managed_base.TEMPLATE
    elif change == "eight_gpus":
        world.receipt["max_accelerators"] = 8
    elif change == "not_ready":
        world.receipt["status"] = "deleting"
    else:
        world.now = live.managed_slots.instant(world.receipt["delete_by"]) - 300
        world.receipt["updated_at"] = live._stamp(world.now)
    world.save()
    with pytest.raises(ValueError):
        world.make()
    assert world.calls == []


def test_pinned_original_deadline_cannot_be_renewed(world):
    admission = world.make()
    world.receipt["delete_by"] = live._stamp(live.managed_slots.instant(world.receipt["delete_by"]) + 600)
    world.save()
    with pytest.raises(ValueError, match="original deadline"):
        admission.inspect()


@pytest.mark.parametrize("change", ["replaced", "wrong_account", "wrong_name", "wrong_model", "eight_gpus", "deleting"])
def test_arm_get_validates_exact_incarnation_and_runtime(world, change):
    if change == "replaced":
        world.arm["systemData"]["createdAt"] = live._stamp(world.now - 100)
    elif change == "wrong_account":
        world.arm["id"] = world.arm["id"].replace("accounts/fixture", "accounts/other")
    elif change == "wrong_name":
        world.arm["name"] = "fsi-lab01-other"
    elif change == "wrong_model":
        world.arm["properties"]["model"] += "-wrong"
    elif change == "eight_gpus":
        world.arm["properties"]["acceleratorsPerInstance"] = 8
    else:
        world.arm["properties"]["provisioningState"] = "Deleting"
    with pytest.raises(ValueError, match="ARM"):
        world.make().inspect()
    assert len(world.calls) == world.closes == 1


@pytest.mark.parametrize("change", ["receipt_deleted", "lease_lost", "cleanup_stopped", "lease_handover", "receipt_stale"])
def test_network_races_are_rechecked_before_return(world, change):
    def race():
        if change == "receipt_deleted":
            world.receipt["status"] = "deleted"
            world.save()
        elif change == "lease_lost":
            world.state["resources"] = {}
            write(world.state_path, world.state)
        elif change == "cleanup_stopped":
            world.job["process_alive"] = False
        elif change == "lease_handover":
            world.holder["session"] = "run:other"
            world.sessions[0]["session"] = "run:other"
            write(world.state_path, world.state)
        else:
            world.now += 181
    world.after_get = race
    with pytest.raises(ValueError):
        world.make().inspect()
    assert len(world.calls) == world.closes == 1


def test_dispatch_callback_checks_request_identity(world):
    admission = world.make()
    identity = admission.inspect()["identity"]
    request = {"incarnation_sha256": canonical_hash(identity), "deployment": identity["deployment"],
        "model": identity["model"], "endpoint_sha256": identity["endpoint_sha256"], "route": "openai/v1/chat/completions"}
    assert admission(identity, request)["identity"] == identity
    request["deployment"] = "different"
    with pytest.raises(ValueError, match="contract"):
        admission(identity, request)


def test_public_receipt_must_agree_with_local_incarnation(world):
    public = deepcopy(world.receipt)
    public["accepted_at"] = live._stamp(world.now - 200)
    write(world.public, public)
    with pytest.raises(ValueError, match="incarnation"):
        world.make()


def test_agentbus_disabled_prevents_any_arm_observation(world, monkeypatch):
    admission = world.make()
    monkeypatch.setattr(live.managed_base, "enabled", lambda: False)
    with pytest.raises(ValueError, match="disabled"):
        admission.inspect()
    assert world.calls == []


def test_agentbus_disablement_during_arm_check_prevents_admission(world, monkeypatch):
    world.after_get = lambda: monkeypatch.setattr(live.managed_base, "enabled", lambda: False)
    with pytest.raises(ValueError, match="disabled during"):
        world.make().inspect()


def test_readonly_bus_permits_only_nonmutating_tools(tmp_path):
    cli = tmp_path / "coordinator.cmd"
    cli.write_text("fixture", encoding="utf-8")
    calls = []
    def runner(command, **kwargs):
        calls.append((command, kwargs))
        return SimpleNamespace(returncode=0, stdout='{"active_sessions": []}')
    bus = live.ReadOnlyBus(tmp_path, cli=cli, runner=runner)
    assert bus("get_inbox", peek=True) == {"active_sessions": []}
    assert "peek=true" in calls[0][0]
    for tool, args in [("get_inbox", {}), ("lease", {}), ("start_job", {}), ("get_inbox", {"peek": False})]:
        with pytest.raises(ValueError, match="permits only"):
            bus(tool, **args)
    assert len(calls) == 1
