"""Offline restart safety: no cloud requests, BuildCoordinator runs, or sealed inputs."""
import json
from types import SimpleNamespace

import pytest

from scripts import t83_resource_liveness as live


@pytest.fixture
def world(tmp_path, monkeypatch):
    amendment = {"delete_by": live.resource.FINAL_HORIZON,
                 "expected_candidate_ids": ["a-code-e1-lr03-bs1-r1"]}
    path = live.resource.amendment_path(root=tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(amendment))
    ticks = [live.resource._date(amendment["delete_by"]) - 3600]
    registered, held, launched, records, ready = [], set(), [], [], [True]
    monkeypatch.setattr(live, "enabled", lambda **k: True)
    monkeypatch.setattr(live.resource, "load_amendment", lambda **k: amendment)
    monkeypatch.setattr(live.time, "time", lambda: ticks[0])
    monkeypatch.setattr(live, "list_jobs", lambda **k: registered)
    monkeypatch.setattr(live, "lock_alive", lambda name, **k: name in held)
    def launch(action, **kwargs):
        launched.append(action)
        return "J123"
    monkeypatch.setattr(live, "launch", launch)
    monkeypatch.setattr(live, "record_launch", lambda *a, **k: records.append(a))
    def guard_ready(*args, **kwargs):
        if not ready[0]: raise ValueError("stale guard")
    monkeypatch.setattr(live.resource, "guard_ready", guard_ready)
    return SimpleNamespace(root=tmp_path, amendment=amendment, ticks=ticks,
        registered=registered, held=held, launched=launched, records=records, ready=ready)


def check(w):
    return live.check(root=w.root)


def guard_present(w):
    w.registered.append({"name": live.NAMES["guard"], "status": "running", "command": live.COMMANDS["guard"]})
    w.held.add("owner")


def complete(w, action, **changes):
    sha = live.hashlib.sha256(live.resource.amendment_path(root=w.root).read_bytes()).hexdigest()
    folder = "resource-guard-q80" if action == "guard" else "resource-runner-q80"
    path = live.resource._base(w.root, False) / folder / "state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    value = {"task": "T83", "amendment_sha256": sha, "delete_by": w.amendment["delete_by"],
        "status": "all_terminal" if action == "guard" else "all_admitted",
        "candidates": {w.amendment["expected_candidate_ids"][0]: "failed" if action == "guard" else "admitted"}}
    value.update(changes)
    path.write_text(json.dumps(value))


def test_guard_relaunch_precedes_runner_and_records_same_horizon(world):
    w = world
    assert check(w) == {"status": "guard_started", "launched": ["J123"]}
    assert w.launched == ["guard"]
    assert w.records[0][2] is w.amendment


def test_ready_guard_allows_one_runner_restart(world):
    guard_present(world)
    assert check(world)["status"] == "runner_started"
    assert world.launched == ["run"]


@pytest.mark.parametrize("owner", ["registry", "lock"])
def test_existing_runner_prevents_duplicate(world, owner):
    guard_present(world)
    if owner == "registry":
        world.registered.append({"name": live.NAMES["run"], "status": "running", "command": live.COMMANDS["run"]})
    else:
        world.held.add("runner")
    assert check(world)["status"] == "runner_present"
    assert not world.launched


def test_unready_guard_never_starts_runner(world):
    guard_present(world)
    world.ready[0] = False
    assert check(world)["status"] == "guard_not_ready"
    assert not world.launched


def test_changed_command_under_same_job_name_fails_closed(world):
    world.registered.append({"name": live.NAMES["guard"], "status": "running", "command": "other-command"})
    with pytest.raises(ValueError, match="different resource command"):
        check(world)
    assert not world.launched


def test_final_horizon_never_renews_and_receipt_drain_only_relaunches_guard(world):
    w = world
    final = live.resource._date(w.amendment["delete_by"])
    w.ticks[0] = final + 1
    assert check(w)["status"] == "guard_started"
    guard_present(w)
    assert check(w)["status"] == "admission_window_ended"
    w.ticks[0] = final + live.resource.RECEIPT_DRAIN_SECONDS
    assert check(w)["status"] == "fixed_window_ended"
    assert w.launched == ["guard"]


def test_admission_margin_never_starts_runner(world):
    guard_present(world)
    world.ticks[0] = live.resource._date(world.amendment["delete_by"]) - live.resource.MARGIN
    assert check(world)["status"] == "admission_window_ended"
    assert not world.launched


@pytest.mark.parametrize("action", ["guard", "run"])
def test_completed_grid_does_not_restart(world, action):
    guard_present(world)
    complete(world, action)
    expected = "all_terminal" if action == "guard" else "all_admitted"
    assert check(world)["status"] == expected
    assert not world.launched


@pytest.mark.parametrize("change", [{"amendment_sha256": "old"}, {"candidates": {}}, {"delete_by": "later"}])
def test_foreign_or_incomplete_terminal_state_does_not_suppress_guard(world, change):
    complete(world, "guard", **change)
    assert check(world)["status"] == "guard_started"


def test_disabled_bus_never_reads_amendment_or_jobs(world, monkeypatch):
    monkeypatch.setattr(live, "enabled", lambda **k: False)
    monkeypatch.setattr(live.resource, "load_amendment", lambda **k: pytest.fail("amendment read"))
    assert check(world)["status"] == "disabled"
    assert not world.launched


def test_missing_amendment_is_not_automatically_prepared(world):
    live.resource.amendment_path(root=world.root).unlink()
    assert check(world)["status"] == "amendment_missing"
    assert not world.launched


def test_commit_verification_failure_prevents_every_launch(world, monkeypatch):
    def changed(**kwargs): raise ValueError("source changed")
    monkeypatch.setattr(live.resource, "load_amendment", changed)
    with pytest.raises(ValueError, match="source changed"): check(world)
    assert not world.launched


def test_unconfirmed_registry_prevents_every_launch(world, monkeypatch):
    def failed(**kwargs): raise RuntimeError("registry unknown")
    monkeypatch.setattr(live, "list_jobs", failed)
    with pytest.raises(RuntimeError, match="registry unknown"): check(world)
    assert not world.launched


def test_compact_registry_uses_exact_job_status_before_owner_check(tmp_path, monkeypatch):
    calls = []
    def bus(arguments, **kwargs):
        calls.append(arguments)
        if arguments[1] == "list_jobs":
            value = [{"id": "J12", "name": live.NAMES["guard"], "status": "running"}]
        else:
            value = {"job_id": "J12", "task": "T83", "name": live.NAMES["guard"],
                     "status": "running", "command": live.COMMANDS["guard"]}
        return SimpleNamespace(returncode=0, stdout=json.dumps(value))
    monkeypatch.setattr(live, "bus_call", bus)
    jobs = live.list_jobs(root=tmp_path)
    assert live.registered_owner("guard", jobs)
    assert len(calls) == 2 and "job_id=J12" in calls[1]


def test_compact_registry_refuses_foreign_job_detail(tmp_path, monkeypatch):
    def bus(arguments, **kwargs):
        if arguments[1] == "list_jobs":
            value = [{"id": "J12", "name": live.NAMES["guard"], "status": "running"}]
        else:
            value = {"job_id": "J12", "task": "T99", "name": live.NAMES["guard"],
                     "status": "running", "command": live.COMMANDS["guard"]}
        return SimpleNamespace(returncode=0, stdout=json.dumps(value))
    monkeypatch.setattr(live, "bus_call", bus)
    with pytest.raises(ValueError, match="registered identity"):
        live.list_jobs(root=tmp_path)
