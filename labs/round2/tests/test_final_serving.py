"""Final lifecycles use invented artifacts, temporary journals and fake ARM."""
from contextlib import nullcontext
from copy import deepcopy
from datetime import UTC, datetime
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest

from fsi_ft import deploy
from labs.round2 import final_serving as f, final_serving_guard as g


class Arm:
    def __init__(self, world):
        self.world, self.resources, self.calls = world, {}, []
        self.put_behavior = "ok"

    def __call__(self, command, **kwargs):
        method = command[command.index("--method") + 1]
        name = urlsplit(command[command.index("--url") + 1]).path.rsplit("/", 1)[-1]
        self.calls.append((method, name))
        if method == "GET":
            return (subprocess.CompletedProcess(command, 0, json.dumps(self.resources[name]), "") if name in self.resources else
                    subprocess.CompletedProcess(command, 1, "", '{"error":{"code":"DeploymentNotFound"}}'))
        if method == "PUT":
            body = f.run.read(Path(command[command.index("--body") + 1][1:]))
            local, public = f.paths(self.world.pack)
            assert f.run.read(local / "state.json")["put_dispatched"] is True
            assert (public / "intent.json").exists()
            assert name in (f.run.ROOT / "evidence/RESOURCES.md").read_text()
            arm = {"id": deploy.account_path(self.world.settings) + "/deployments/" + name,
                   "name": name, **deepcopy(body),
                   "systemData": {"createdAt": datetime.fromtimestamp(self.world.clock[0], UTC).isoformat()},
                   "properties": {**body["properties"], "provisioningState": "Succeeded", "rateLimits": [
                       {"key": "request", "count": 210, "renewalPeriod": 60},
                       {"key": "token", "count": 350000, "renewalPeriod": 60}]}}
            if self.put_behavior != "timeout_absent":
                self.resources[name] = arm
            if self.put_behavior.startswith("timeout"):
                raise TimeoutError("fixture uncertain PUT")
            return subprocess.CompletedProcess(command, 0, json.dumps(arm), "")
        if method == "DELETE":
            self.resources.pop(name, None)
            return subprocess.CompletedProcess(command, 0, "{}", "")
        raise AssertionError(method)


@pytest.fixture
def world(tmp_path, monkeypatch):
    original = f.run.ROOT
    clock = [datetime(2026, 12, 12, 2, tzinfo=UTC).timestamp()]
    monkeypatch.setattr(f.time, "time", lambda: clock[0])
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromtimestamp(clock[0], tz)
    monkeypatch.setattr(g, "datetime", FixedDateTime)
    for module in (f, g):
        monkeypatch.setattr(module, "enabled", lambda: None)
    monkeypatch.setattr(f, "resource_lock", nullcontext)
    monkeypatch.setattr(f.run, "ROOT", tmp_path)
    monkeypatch.setattr(f.run, "PUBLIC", tmp_path / "evidence/round2")
    monkeypatch.setattr(f.run, "LOCAL", tmp_path / "outputs/round2")
    for name in ("final_serving", "final_serving_guard", "model_identity", "run", "select"):
        target = tmp_path / "labs/round2" / (name + ".py")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text((original / "labs/round2" / target.name).read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    settings = SimpleNamespace(account_resource_id="fixture-account-resource", subscription_id="fixture-subscription",
        resource_group="fixture-rg", account_name="fixture-account", arm_api_version="2025-06-01", azure_config_dir="",
        tenant_id="fixture-tenant", project_endpoint="https://fixture-project.invalid", openai_endpoint="https://fixture-openai.invalid",
        project_name="fixture-project")
    spec = {"task": "T78", "model": "gpt-oss-20b", "learning_rate_multiplier": .3}
    monkeypatch.setattr(f.run, "recipe", lambda: deepcopy(spec))
    f.save(f.run.PUBLIC / "recipe.json", spec)
    recipe = f.hash_file(f.run.PUBLIC / "recipe.json")
    chosen = {"epochs": 1, "eligible": True, "validation_n": 200, "invalid_n": 1, "learning_rate_multiplier": .3,
              "job_id": "ftjob-a-extract", "request_options": {"temperature": 1, "max_completion_tokens": 8192, "reasoning_effort": "medium"}}
    selection = {"status": "selected", "recipe_sha256": recipe, "tracks": {"a": deepcopy(chosen), "b": {**chosen, "job_id": "ftjob-b-code"}}}
    f.save(f.run.PUBLIC / "selection.json", selection)
    checks = []
    monkeypatch.setattr(f.select, "check", lambda value, root: checks.append(deepcopy(value)))
    for pack in f.run.PACKS:
        cid = f.run.candidate_id(pack, 1)
        hp = {"n_epochs": 1, "learning_rate_multiplier": .3}
        admission = {"pack": pack, "candidate_id": cid, "account_sha256": f.account_hash(settings), "recipe_sha256": recipe,
                     "hyperparameters": hp, "training_file": "file-" + pack + "-train", "validation_file": "file-" + pack + "-val",
                     "response": {"id": "ftjob-" + pack, "model": "gpt-oss-20b-11"}}
        status = {"id": "ftjob-" + pack, "status": "succeeded", "model": "gpt-oss-20b-11", "hyperparameters": hp,
                  "fine_tuned_model": "gpt-oss-20b-11.ft-" + pack, "training_file": admission["training_file"],
                  "validation_file": admission["validation_file"]}
        f.save(f.run.PUBLIC / "training" / cid / "submit.json", admission)
        f.save(f.run.PUBLIC / "training" / cid / "status.json", status)
    f.save(f.run.PUBLIC / "allowance.json", {"task": "T78", "recipe_sha256": recipe, "hosting_usd": 35})
    f.save(f.run.PUBLIC / "serving/reservations.json", {"recipe_sha256": recipe, "candidates": {"fixture-pilot": 3.60}})
    plan = {"request_count": 1240, "input_token_ceiling": 14000, "output_token_cap": 8192,
            "requests_per_minute": 210, "tokens_per_minute": 350000, "concurrency": 1, "latency_seconds": 2,
            "provision_seconds": 900, "cleanup_seconds": 600, "lifetime_seconds": 14400, "capacity": 350,
            "managed_gpu_reserve_usd": 15.80}
    world = SimpleNamespace(settings=settings, clock=clock, pack="a-extract", recipe=recipe, plan=plan, selection=selection, checks=checks)
    world.arm = Arm(world)
    install_coverage(world)
    return world


def install_coverage(world):
    now, account = world.clock[0], f.account_hash(world.settings)
    sources, until = f.sources(), int(now + 12 * 3600)
    f.save(f.run.LOCAL / "final-serving/guard.json", {"task": "T78", "kind": "final-serving", "status": "running",
        "ready_for_admission": True, "at": g._date(now), "started_at_epoch": now, "deadline_epoch": now + 10 * 3600,
        "recipe_sha256": world.recipe, "account_sha256": account, "sources_sha256": sources, "errors": []})
    checked = {"task": "T78", "kind": "final-serving", "status": "checked", "recipe_sha256": world.recipe,
        "account_sha256": account, "sources_sha256": sources, "admission_authority": False, "until_epoch": until,
        "started_at": g._date(now - 10), "finished_at": g._date(now - 2), "errors": [], "packs": {}}
    f.save(f.run.LOCAL / "final-serving/scheduled-safety.json", checked)
    coord = f.run.ROOT / ".agents/coord"
    command = (rf".venv\Scripts\python.exe -m labs.round2.final_serving_guard cycle --recipe-sha256 {world.recipe} "
               f"--account-sha256 {account} --until-epoch {until} --cycle-seconds 240")
    f.save(coord / "config.json", {"monitors": {f.MONITOR: {"id": "M-test", "enabled": True, "precheck": "always",
                                                            "every_minutes": 5, "command": command}}})
    f.save(coord / "state.json", {"watch": {"last_tick": g._date(now), "monitors": {f.MONITOR: {
        "last_run": g._date(now - 1), "last_result": {"rc": 0, "output": json.dumps({"status": "checked", "until_epoch": until, "errors": 0})}}}}})
    (coord / "enabled").write_text("fixture enabled", encoding="utf-8")


def create(world):
    return f.create_or_reconcile(world.settings, world.pack, world.plan, runner=world.arm)


def test_offline_preparation_covers_all_four_selected_models_without_cloud_or_reservation(world):
    before = (f.run.PUBLIC / "serving/reservations.json").read_bytes()
    for pack in f.run.PACKS:
        prepared = f.prepare(world.settings, pack, world.plan)
        assert prepared["pack"] == pack and prepared["workload"]["estimated_required_seconds"] <= 14400
    assert len(world.checks) == 4 and not world.arm.calls
    assert before == (f.run.PUBLIC / "serving/reservations.json").read_bytes()


@pytest.mark.parametrize("field,value", [("request_count", 1239), ("lifetime_seconds", 14401),
    ("output_token_cap", 4096), ("cleanup_seconds", 1), ("provision_seconds", 1),
    ("managed_gpu_reserve_usd", 0), ("tokens_per_minute", 1000), ("capacity", True)])
def test_incomplete_unbounded_or_infeasible_workload_is_rejected_before_cloud(world, field, value):
    world.plan[field] = value
    with pytest.raises(ValueError):
        create(world)
    assert not world.arm.calls


@pytest.mark.parametrize("workers", [2, 4, 8])
def test_final_workload_refuses_unimplemented_concurrency_before_cloud(world, workers):
    world.plan["concurrency"] = workers
    with pytest.raises(ValueError, match="requires concurrency=1"):
        create(world)
    assert not world.arm.calls


def test_serial_latency_is_not_discounted_by_unimplemented_workers(world):
    prepared = f.prepare(world.settings, world.pack, world.plan)
    estimate = prepared["workload"]
    expected = (world.plan["request_count"] * (estimate["dispatch_spacing_seconds"] + world.plan["latency_seconds"])
                + world.plan["provision_seconds"] + world.plan["cleanup_seconds"])
    assert estimate["estimated_required_seconds"] == expected
    assert "live identity/ownership checks" in estimate["latency_estimate_scope"]
    assert "not model service latency alone" in estimate["latency_estimate_scope"]
    world.plan["latency_seconds"] = 20
    with pytest.raises(ValueError, match="does not fit"):
        f.prepare(world.settings, world.pack, world.plan)
    assert not world.arm.calls


def test_create_uses_distinct_final_name_and_journals_once_with_original_deadline(world):
    first = create(world)
    before = (f.paths(world.pack)[1] / "intent.json").read_bytes()
    second = create(world)
    assert first == second and first["state"]["status"] == "ready"
    assert first["intent"]["name"] == "fsi-r2-final-a-extract-e1-78a1"
    assert first["intent"]["delete_by_epoch"] == world.clock[0] + 14400
    assert sum(m == "PUT" for m, _ in world.arm.calls) == 1
    assert (f.paths(world.pack)[1] / "intent.json").read_bytes() == before
    receipt = f.run.read(f.paths(world.pack)[1] / "deployment-receipt.json")
    assert receipt["name"] == first["intent"]["name"] and receipt["deployment"]["tags"]["workshop"] == "fsi-ft"
    assert first["intent"]["name"] in (f.run.ROOT / "evidence/RESOURCES.md").read_text()


@pytest.mark.parametrize("fail_after_write", [False, True])
def test_registration_failure_resumes_original_intent_before_only_put(world, monkeypatch, fail_after_write):
    original = f.record_resource
    def failed_registration(*args, **kwargs):
        if fail_after_write:
            original(*args, **kwargs)
        raise OSError("fixture interrupted registration")
    monkeypatch.setattr(f, "record_resource", failed_registration)
    with pytest.raises(OSError, match="interrupted registration"):
        create(world)
    local, public = f.paths(world.pack)
    intent_bytes = (public / "intent.json").read_bytes()
    intent = f.run.read(public / "intent.json")
    assert f.run.read(local / "state.json")["put_dispatched"] is False
    assert not any(method == "PUT" for method, _ in world.arm.calls)
    world.clock[0] += 5
    monkeypatch.setattr(f, "record_resource", original)
    made = create(world)
    assert made["state"]["status"] == "ready"
    assert made["intent"]["delete_by_epoch"] == intent["delete_by_epoch"]
    assert (public / "intent.json").read_bytes() == intent_bytes
    rows = [r for r in f.read_registry(f.run.ROOT / "evidence/RESOURCES.md") if r.name == intent["name"]]
    assert len(rows) == 1 and rows[0].owner_task == "T78" and rows[0].delete_by == intent["delete_by"]
    create(world)
    assert sum(method == "PUT" for method, _ in world.arm.calls) == 1


@pytest.mark.parametrize("change", ["owner", "type", "deadline", "status", "duplicate"])
def test_pre_put_registration_rejects_changed_or_duplicate_ownership(world, monkeypatch, change):
    original = f.record_resource
    monkeypatch.setattr(f, "record_resource", lambda *a, **k: (_ for _ in ()).throw(OSError("fixture interrupted registry")))
    with pytest.raises(OSError):
        create(world)
    intent = f.run.read(f.paths(world.pack)[1] / "intent.json")
    monkeypatch.setattr(f, "record_resource", original)
    registry = f.run.ROOT / "evidence/RESOURCES.md"
    f.record_resource(intent["name"], "file" if change == "type" else "deployment",
                      owner_task="other" if change == "owner" else "T78",
                      delete_by="2099-01-01T00:00:00+00:00" if change == "deadline" else intent["delete_by"], registry=registry)
    if change == "status":
        f._mark(registry, f.read_registry(registry)[0], "deleted")
    elif change == "duplicate":
        lines = registry.read_text().splitlines()
        registry.write_text("\n".join([*lines, lines[-1]]) + "\n")
    before = registry.read_bytes()
    with pytest.raises(ValueError, match="registry"):
        create(world)
    assert registry.read_bytes() == before
    assert not any(method == "PUT" for method, _ in world.arm.calls)


def test_shared_hosting_includes_existing_pilots_all_finals_and_gpu_once(world):
    for pack in f.run.PACKS:
        prepared = f.prepare(world.settings, pack, world.plan)
        f.reserve_hosting(pack, prepared)
    values = f.run.read(f.run.PUBLIC / "serving/reservations.json")["candidates"]
    assert sum(values.values()) == pytest.approx(24.20)
    assert values["final/managed-gpu-envelope"] == 15.80
    prepared = f.prepare(world.settings, world.pack, world.plan)
    f.reserve_hosting(world.pack, prepared)
    assert f.run.read(f.run.PUBLIC / "serving/reservations.json")["candidates"] == values


def test_insufficient_hosting_budget_blocks_before_any_arm_call(world):
    path = f.run.PUBLIC / "allowance.json"
    allowance = f.run.read(path); allowance["hosting_usd"] = 20
    f.save(path, allowance)
    with pytest.raises(ValueError, match="hosting allowance exhausted"):
        create(world)
    assert not world.arm.calls


@pytest.mark.parametrize("change", ["gate", "model", "account", "job", "epoch", "cancelled"])
def test_wrong_selected_training_artifact_or_failed_pilot_gate_blocks(world, change):
    folder = f.run.PUBLIC / "training/a-extract-e1-lr03"
    if change == "gate":
        selection = f.run.read(f.run.PUBLIC / "selection.json"); selection["tracks"]["a"]["invalid_n"] = 2
        f.save(f.run.PUBLIC / "selection.json", selection)
    elif change == "account":
        value = f.run.read(folder / "submit.json"); value["account_sha256"] = "other"; f.save(folder / "submit.json", value)
    elif change == "cancelled":
        f.save(folder / "operational-cancellation.json", {})
    else:
        value = f.run.read(folder / "status.json")
        if change == "model": value["model"] = "gpt-oss-120b"
        elif change == "job": value["id"] = "ftjob-other"
        else: value["hyperparameters"]["n_epochs"] = 2
        f.save(folder / "status.json", value)
    with pytest.raises(ValueError):
        create(world)
    assert not world.arm.calls


@pytest.mark.parametrize("kind", ["timeout", "timeout_absent"])
def test_uncertain_put_is_never_replayed_or_absence_marked_terminal(world, kind):
    world.arm.put_behavior = kind
    with pytest.raises(TimeoutError):
        create(world)
    if kind == "timeout":
        assert create(world)["state"]["status"] == "ready"
    else:
        with pytest.raises(f.NeedsReconciliation):
            create(world)
        assert f.cleanup(world.settings, world.pack, force=True, runner=world.arm)["status"] == "put_unknown_absent"
    assert sum(m == "PUT" for m, _ in world.arm.calls) == 1


def test_foreign_same_name_resource_is_not_adopted_or_mutated(world):
    world.arm.resources["fsi-r2-final-a-extract-e1-78a1"] = {"name": "existing"}
    with pytest.raises(ValueError, match="already exists"):
        create(world)
    assert not any(method in {"PUT", "DELETE"} for method, _ in world.arm.calls)


@pytest.mark.parametrize("change", ["tag", "model", "incarnation"])
def test_cleanup_refuses_changed_owned_resource(world, change):
    made = create(world)
    arm = world.arm.resources[made["intent"]["name"]]
    if change == "tag": arm["tags"][f.INTENT_TAG] = "foreign"
    elif change == "model": arm["properties"]["model"]["name"] = "other"
    else: arm["systemData"]["createdAt"] = datetime.fromtimestamp(world.clock[0] + 1, UTC).isoformat()
    with pytest.raises(ValueError):
        f.cleanup(world.settings, world.pack, force=True, runner=world.arm)
    assert not any(method == "DELETE" for method, _ in world.arm.calls)


def test_expiry_deletes_exact_final_once_and_cannot_recreate(world):
    made = create(world)
    world.clock[0] = made["intent"]["delete_by_epoch"]
    cleaned = f.cleanup(world.settings, world.pack, runner=world.arm)
    assert cleaned["status"] == "deleted" and cleaned["estimated_hosting_usd"] == pytest.approx(1.2)
    assert f.cleanup(world.settings, world.pack, runner=world.arm) == cleaned
    assert sum(m == "DELETE" for m, _ in world.arm.calls) == 1
    with pytest.raises(f.NeedsReconciliation, match="never recreate"):
        create(world)
    assert (f.run.ROOT / "evidence/SPEND.md").read_text().count("<!-- T78 final serving") == 1


def test_cleanup_begins_inside_planned_buffer_before_delete_by(world):
    made = create(world)
    world.clock[0] = made["intent"]["delete_by_epoch"] - world.plan["cleanup_seconds"] - 1
    assert f.cleanup(world.settings, world.pack, runner=world.arm)["status"] == "ready"
    world.clock[0] += 1
    assert f.cleanup(world.settings, world.pack, runner=world.arm)["status"] == "deleted"


def test_guard_cycle_cleans_only_exact_admitted_final_deployments(world):
    made = create(world)
    world.clock[0] = made["intent"]["delete_by_epoch"]
    result = g.cycle(world.settings, world.recipe, f.account_hash(world.settings), world.clock[0] + 3600,
                     runner=world.arm)
    assert result["status"] == "checked" and result["packs"][world.pack]["status"] == "deleted"
    assert not any(m == "PUT" for m, _ in world.arm.calls[3:])  # Only original creation can PUT.


def test_final_monitor_and_watcher_no_change_cycles_leave_evidence_untouched(world):
    create(world)
    def evidence():
        return {p.relative_to(f.run.ROOT): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in (f.run.ROOT / "evidence").rglob("*") if p.is_file()}
    before = evidence()
    until = world.clock[0] + 10 * 3600
    for _ in range(2):
        world.clock[0] += 20
        assert g.cycle(world.settings, world.recipe, f.account_hash(world.settings), until,
                       runner=world.arm)["status"] == "checked"
        assert evidence() == before
    g.watch(world.settings, world.recipe, f.account_hash(world.settings), until,
            runner=world.arm, max_cycles=1)
    assert evidence() == before
    assert f.run.read(f.run.LOCAL / "final-serving/guard.json")["status"] == "stopped"
    assert (f.run.LOCAL / "final-serving/scheduled-safety.json").exists()


@pytest.mark.parametrize("target", ["watcher", "monitor", "cycle", "command", "source", "horizon", "disabled_repo"])
def test_missing_changed_or_stale_independent_guard_blocks_creation(world, target):
    if target == "disabled_repo":
        (f.run.ROOT / ".agents/coord/enabled").unlink()
    elif target == "source":
        path = f.run.ROOT / "labs/round2/final_serving_guard.py"
        path.write_text(path.read_text() + "\n# changed fixture\n")
    elif target in {"monitor", "command"}:
        path = f.run.ROOT / ".agents/coord/config.json"; value = f.run.read(path)
        if target == "monitor": value["monitors"][f.MONITOR]["enabled"] = False
        else: value["monitors"][f.MONITOR]["command"] += " --unexpected"
        f.save(path, value)
    else:
        path = f.run.LOCAL / "final-serving" / ("guard.json" if target == "watcher" else "scheduled-safety.json")
        value = f.run.read(path)
        if target == "watcher": value["at"] = g._date(world.clock[0] - 91)
        elif target == "cycle": value["status"] = "attention"
        else: value["until_epoch"] = world.clock[0] + 14400
        f.save(path, value)
    with pytest.raises(ValueError):
        create(world)
    assert not world.arm.calls


def test_concrete_dispatch_admission_rechecks_identity_quota_options_and_deadline(world):
    made = create(world); intent, state = made["intent"], made["state"]
    identity = {"deployment": intent["name"], "model": {"name": intent["model"]},
                "created_at": state["created_at"], "account_sha256": intent["account_sha256"]}
    request = {"messages": [{"role": "user", "content": "fixture"}], "options": intent["request_options"]}
    admit = f.FinalDispatchAdmission(world.settings, world.pack, runner=world.arm)
    assert admit(identity, request) is None
    with pytest.raises(ValueError, match="input envelope"):
        admit(identity, {**request, "messages": [{"role": "user", "content": "x" * 15000}]})
    with pytest.raises(ValueError, match="selected settings"):
        admit(identity, {**request, "options": {}})
    arm = world.arm.resources[intent["name"]]
    arm["properties"]["rateLimits"][1]["count"] = 100
    with pytest.raises(ValueError, match="quota cannot sustain"):
        admit(identity, request)
    world.clock[0] = intent["delete_by_epoch"] - 719
    with pytest.raises(ValueError, match="response/cleanup"):
        admit(identity, request)


def test_dispatch_rechecks_headroom_after_slow_identity_lookup(world):
    made = create(world); intent, state = made["intent"], made["state"]
    world.clock[0] = intent["delete_by_epoch"] - 721
    install_coverage(world)
    identity = {"deployment": intent["name"], "model": {"name": intent["model"]},
                "created_at": state["created_at"], "account_sha256": intent["account_sha256"]}
    request = {"messages": [{"role": "user", "content": "fixture"}], "options": intent["request_options"]}
    def slow_get(command, **kwargs):
        assert command[command.index("--method") + 1] == "GET"
        world.clock[0] += 30
        return world.arm(command, **kwargs)
    admit = f.FinalDispatchAdmission(world.settings, world.pack, runner=slow_get)
    with pytest.raises(ValueError, match="response/cleanup time after identity lookup"):
        admit(identity, request)
    assert intent["delete_by_epoch"] - world.clock[0] == 691

