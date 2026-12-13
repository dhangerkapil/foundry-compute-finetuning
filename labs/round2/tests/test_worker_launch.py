"""Watcher launcher tests use fake bus calls and temporary local receipts only."""
from contextlib import nullcontext
from copy import deepcopy
import json
import subprocess
from types import SimpleNamespace

import pytest

from labs.round2 import worker_launch as w


class Bus:
    def __init__(self, world):
        self.world, self.jobs, self.calls = world, {}, []
        self.fail_after_start = False
        self.hide_jobs = False

    def __call__(self, tool, **args):
        self.calls.append((tool, deepcopy(args)))
        if tool == "list_jobs":
            assert args == {"task_id": "T78"}
            return [] if self.hide_jobs else [
                {"id": job["job_id"], **{key: job.get(key) for key in ("task", "name", "agent", "status")}}
                for job in self.jobs.values()]
        if tool == "job_status":
            return deepcopy(self.jobs[args["job_id"]])
        if tool == "start_job":
            receipt = w._read(self.world.root / "outputs/round2/worker-launch/op-one.json")
            assert receipt["status"] == "dispatch_pending"
            jid = "J" + str(len(self.jobs) + 1)
            self.jobs[jid] = {"job_id": jid, **args, "task": args["task_id"], "agent": "agent_b",
                              "run": None, "status": "running", "process_alive": True}
            if self.fail_after_start:
                raise TimeoutError("synthetic uncertain CLI response")
            return {"job_id": jid, "status": "running"}
        raise AssertionError(tool)


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(w, "enabled", lambda: None)
    w.save(tmp_path / "evidence/round2/recipe.json", {"task": "T78", "model": "gpt-oss-20b"})
    files = {"worker_launch.py"}.union(*(set(value) for value in w.MODULES.values()))
    for name in files:
        path = tmp_path / "labs/round2" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# fixture " + name, encoding="utf-8")
    value = SimpleNamespace(root=tmp_path, env={"AGENTBUS_REPO": str(tmp_path)})
    value.bus = Bus(value)
    return value


def launch(world, worker="training-guard", operation="op-one"):
    return w.launch(operation, worker, root=world.root, bus=world.bus, environ=world.env, lock=nullcontext())


def starts(world):
    return [args for tool, args in world.bus.calls if tool == "start_job"]


@pytest.mark.parametrize("worker", ["training-guard", "serving-watcher", "collector"])
def test_fixed_worker_starts_once_and_is_adopted_on_repeated_monitor_tick(world, worker):
    first = launch(world, worker)
    second = launch(world, worker)
    assert first["status"] == "started" and second["status"] == "adopted"
    assert first["job"]["job_id"] == second["job"]["job_id"] == "J1"
    assert len(starts(world)) == 1
    assert first["binding"]["resource_deadlines_renewed"] is False
    assert first["binding"]["owner_exit_survival_verified"] is False
    local = world.root / "outputs/round2/worker-launch/op-one.json"
    public = world.root / "evidence/round2/worker-launch/op-one.json"
    assert w._read(local) == w._read(public) == second
    assert str(world.root) not in public.read_text(encoding="utf-8")


@pytest.mark.parametrize("status", sorted(w.TERMINAL))
def test_same_operation_never_relaunches_terminal_job(world, status):
    launch(world)
    world.bus.jobs["J1"]["status"] = status
    world.bus.jobs["J1"]["process_alive"] = False
    result = launch(world)
    assert result["status"] == "terminal" and result["job"]["status"] == status
    assert len(starts(world)) == 1


def test_uncertain_launch_is_recovered_by_exact_name_without_second_dispatch(world):
    world.bus.fail_after_start = True
    with pytest.raises(TimeoutError):
        launch(world)
    assert w._read(world.root / "outputs/round2/worker-launch/op-one.json")["status"] == "dispatch_pending"
    world.bus.fail_after_start = False
    result = launch(world)
    assert result["status"] == "adopted" and len(starts(world)) == 1


def test_missing_local_receipt_adopts_the_existing_named_job(world):
    launch(world)
    (world.root / "outputs/round2/worker-launch/op-one.json").unlink()
    result = launch(world)
    assert result["status"] == "adopted" and len(starts(world)) == 1


def test_uncertain_launch_without_visible_job_refuses_replay(world):
    world.bus.fail_after_start = True
    with pytest.raises(TimeoutError):
        launch(world)
    world.bus.hide_jobs = True
    with pytest.raises(w.LaunchNeedsReconciliation, match="never replay"):
        launch(world)
    assert len(starts(world)) == 1


def test_duplicate_operation_names_are_never_adopted(world):
    launch(world)
    world.bus.jobs["J2"] = {**world.bus.jobs["J1"], "job_id": "J2"}
    with pytest.raises(w.LaunchNeedsReconciliation, match="More than one"):
        launch(world)
    assert len(starts(world)) == 1


@pytest.mark.parametrize("key,value", [
    ("command", "unexpected command"), ("task", "T-other"), ("agent", "owner"),
    ("run", "run:owner"), ("timeout_minutes", 1), ("cwd", "unexpected-directory"),
])
def test_adoption_requires_exact_task_agent_command_origin_and_cwd(world, key, value):
    launch(world)
    world.bus.jobs["J1"][key] = value
    with pytest.raises(w.LaunchNeedsReconciliation):
        launch(world)
    assert len(starts(world)) == 1


def test_other_active_operation_running_same_worker_prevents_duplicate(world):
    launch(world)
    world.bus.jobs["J1"]["name"] = "legacy guard"
    with pytest.raises(w.LaunchNeedsReconciliation, match="already runs this worker"):
        launch(world, operation="different-op")
    assert len(starts(world)) == 1


def test_changed_source_cannot_reuse_operation_identity(world):
    launch(world)
    (world.root / "labs/round2/guard.py").write_text("changed", encoding="utf-8")
    with pytest.raises(w.LaunchNeedsReconciliation, match="binding changed"):
        launch(world)
    assert len(starts(world)) == 1


@pytest.mark.parametrize("operation", ["../escape", "x; invoke", "", "a" * 41, "UpperCase"])
def test_invalid_operation_rejected_before_any_bus_call(world, operation):
    with pytest.raises(ValueError):
        launch(world, operation=operation)
    assert not world.bus.calls


@pytest.mark.parametrize("env", [{}, {"AGENTBUS_REPO": "elsewhere"}, {"AGENTBUS_RUN": "owner"}])
def test_non_watcher_environment_is_rejected_before_any_bus_call(world, env):
    world.env.update(env) if "AGENTBUS_RUN" in env else setattr(world, "env", env)
    with pytest.raises(ValueError):
        launch(world)
    assert not world.bus.calls


def test_disabled_repo_stops_before_inspection_or_receipts(world, monkeypatch):
    def disabled():
        raise SystemExit("disabled")
    monkeypatch.setattr(w, "enabled", disabled)
    with pytest.raises(SystemExit):
        launch(world)
    assert not world.bus.calls and not (world.root / "outputs").exists()


def make_queue_ready(world):
    cid = "a-extract-e2-lr03"
    spec = w.binding("op-one", "pilot-queue", world.root)
    configs = {}
    for effort in ("medium", "high"):
        relative = f"evidence/round2/a-extract/validation/{cid}-{effort}-8192.json"
        w.save(world.root / relative, {"complete": True})
        configs[effort] = {"path": relative, "sha256": w.hash_file(world.root / relative)}
    w.save(world.root / f"evidence/round2/serving/{cid}/validation.json", {
        "status": "complete", "cleanup_status": "deleted", "configurations": configs,
        "source": {"candidate_id": cid, "recipe_sha256": spec["recipe_sha256"]}})
    w.save(world.root / "outputs/round2/pilot-validation/state.json", {
        "task": "T78", "recipe_sha256": spec["recipe_sha256"],
        "started_epoch": w.time.time() - 3600, "deadline_epoch": w.time.time() + 3600})


def test_queue_is_refused_until_a2_is_complete(world):
    with pytest.raises(FileNotFoundError):
        launch(world, "pilot-queue")
    assert not starts(world)


def test_explicit_queue_launch_preserves_original_state_and_deadline(world):
    make_queue_ready(world)
    path = world.root / "outputs/round2/pilot-validation/state.json"
    original = path.read_bytes()
    result = launch(world, "pilot-queue")
    assert result["status"] == "started" and len(starts(world)) == 1
    assert path.read_bytes() == original


def test_queue_rejects_changed_a2_result_before_dispatch(world):
    make_queue_ready(world)
    path = world.root / "evidence/round2/a-extract/validation/a-extract-e2-lr03-high-8192.json"
    w.save(path, {"complete": False})
    with pytest.raises(ValueError, match="evidence differs"):
        launch(world, "pilot-queue")
    assert not starts(world)


def test_bus_cli_uses_supported_codex_tool_route_and_no_raw_output_in_error(world, tmp_path):
    cli = tmp_path / "coordinator.cmd"
    cli.touch()
    calls = []
    def runner(command, **kwargs):
        calls.append((command, kwargs))
        return subprocess.CompletedProcess(command, 0, json.dumps({"job_id": "J1"}), "")
    client = w.BusCLI(world.root, runner=runner, cli=cli)
    result = client("start_job", task_id="T78", name="fixture", command="fixed worker")
    assert result == {"job_id": "J1"}
    command, options = calls[0]
    assert command[1:5] == ["tool", "start_job", "--as", "agent_b"]
    assert "command=fixed worker" in command and options["timeout"] == 60
    assert options["stdin"] == subprocess.DEVNULL


def test_bus_cli_does_not_expose_failed_command_output(world, tmp_path):
    cli = tmp_path / "coordinator.cmd"
    cli.touch()
    def runner(command, **kwargs):
        return subprocess.CompletedProcess(command, 1, "sensitive stdout", "sensitive stderr")
    with pytest.raises(w.LaunchNeedsReconciliation) as caught:
        w.BusCLI(world.root, runner=runner, cli=cli)("list_jobs", task_id="T78")
    assert "sensitive" not in str(caught.value)
