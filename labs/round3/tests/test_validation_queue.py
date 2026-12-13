"""Finite local scheduler fixtures; no subprocess or cloud call is real."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from fsi_ft.config import Settings
from labs.round3 import validation_queue as q


@pytest.fixture
def world(tmp_path, monkeypatch):
    settings = Settings(project_endpoint="https://project-fixture.example/api/projects/fixture",
        openai_endpoint="https://account-fixture.example/openai/v1", subscription_id="subscription-fixture",
        tenant_id="tenant-fixture", resource_group="resource-group-fixture", account_name="account-fixture",
        project_name="project-fixture", location="eastus2")
    ticks, launched, terminated, events = [10000.], [], [], []
    monkeypatch.setattr(q.time, "monotonic", lambda: ticks[0])
    monkeypatch.setattr(q.time, "time", lambda: ticks[0])
    def sleep(seconds):
        assert 0 <= seconds <= 1
        ticks[0] += seconds
    monkeypatch.setattr(q.time, "sleep", sleep)
    monkeypatch.setattr(q, "ADMISSION_SECONDS", 4)
    monkeypatch.setattr(q, "MAX_SECONDS", 50)
    monkeypatch.setattr(q, "POLL_SECONDS", 1)
    monkeypatch.setattr(q, "STOP_GRACE", 5)
    monkeypatch.setattr(q, "SHUTDOWN_MARGIN", 2)
    monkeypatch.setattr(q.v, "MAX_RUNTIME", 10)
    monkeypatch.setattr(q.v, "enabled", lambda root: events.append(("enabled", ticks[0])))
    monkeypatch.setattr(q.v.host, "LOCAL", tmp_path / "outputs/round3/hosting")
    monkeypatch.setattr(q.v.host, "PUBLIC", tmp_path / "evidence/round3/hosting")
    monkeypatch.setattr(q.v.host, "owner_alive", lambda cid: False)
    for name in q.SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed fixture " + name)
    monkeypatch.setattr(q.v.train, "committed_bytes", lambda path: "c" * 40)
    monkeypatch.setattr(q.v.train, "collect_one", lambda *args: pytest.fail("Queue must never collect training"))
    monkeypatch.setattr(q.v.train.jobs, "get_job", lambda *args, **kwargs: pytest.fail("No training GET"))
    lineages = {cid: {"model": "gpt-oss-20b-11.ft-" + cid, "job_id": "ftjob-" + cid,
        "preregistration_sha256": "a" * 64, "training_bindings": {"summary.json": "b" * 64}}
        for cid in q.CANDIDATES}
    monkeypatch.setattr(q.v.host, "checked_model", lambda settings, cid: deepcopy(lineages[cid]))

    def training(cid, status="succeeded", summary=True):
        public = tmp_path / "evidence/round3/training" / cid
        q.v.save(public / "status.json", {"status": status})
        if summary:
            q.v.save(public / "summary.json", {"status": status, "candidate_id": cid})
        elif (public / "summary.json").exists():
            (public / "summary.json").unlink()
    for cid in q.CANDIDATES:
        training(cid, "failed")
    durations, processes = {}, []
    controls = {"respect_stop": True, "raise_launch": set(), "publish": True, "unconfirmed": set()}

    class Process:
        def __init__(self, cid):
            self.cid, self.pid = cid, 100 + len(processes)
            self.started, self.until = ticks[0], ticks[0] + durations.get(cid, 2)
            self.returncode = None
            self.published = False
        def poll(self):
            stopped = (q.v.host.paths(self.cid)[0] / "stop.json").exists()
            if self.returncode is None and ((controls["respect_stop"] and stopped) or ticks[0] >= self.until):
                self.returncode = 1 if stopped or self.cid in controls["unconfirmed"] else 0
            if self.returncode is not None and not self.published and controls["publish"]:
                self.published = True
                path = tmp_path / "evidence/round3/validation" / self.cid / "lifecycle/fixture.json"
                q.v.save(path, {"task": "T83", "candidate_id": self.cid,
                    "status": "complete" if self.returncode == 0 else "failed",
                    "binding": {"lineage": lineages[self.cid]},
                    "cleanup": {"confirmed_absent": self.cid not in controls["unconfirmed"]},
                    "samples": [{"status": "complete"}, {"status": "complete"}]})
            return self.returncode

    def popen(command, **kwargs):
        cid = command[-1]
        assert command == [q.sys.executable, "-m", "labs.round3.validate_one", "--candidate", cid]
        assert kwargs["cwd"] == tmp_path and kwargs["stderr"] == q.subprocess.STDOUT
        intent = tmp_path / "evidence/round3/validation-queue" / cid / "intent.json"
        assert intent.exists(), "Launch intent must precede Popen"
        assert q.v.host.read(intent)["lineage"] == lineages[cid]
        assert sum(p.poll() is None for p in processes) < 2
        launched.append((cid, ticks[0]))
        if cid in controls["raise_launch"]:
            raise OSError("private launch failure must not leak")
        process = Process(cid)
        processes.append(process)
        return process
    monkeypatch.setattr(q.subprocess, "Popen", popen)
    def terminate(process):
        terminated.append(process.cid)
        process.returncode = -9
    monkeypatch.setattr(q, "terminate_tree", terminate)
    return SimpleNamespace(root=tmp_path, settings=settings, ticks=ticks, launched=launched,
        terminated=terminated, events=events, training=training, durations=durations,
        processes=processes, controls=controls, lineages=lineages, sleep=sleep)


def run(world):
    return q.run(world.settings, root=world.root)


def test_two_children_local_successful_summaries_and_follow_on_batch(world):
    for cid in q.CANDIDATES[:5]:
        world.training(cid)
    result = run(world)
    assert [cid for cid, _ in world.launched] == list(q.CANDIDATES[:4])
    assert [when - 10000 for _, when in world.launched] == [0, 0, 2, 2]
    assert result["candidates"][q.CANDIDATES[4]]["status"] == "ready"
    assert all(result["candidates"][cid]["status"] == "validated" for cid in q.CANDIDATES[:4])
    assert result["elapsed_seconds"] <= 50 and not world.terminated
    assert result["remaining_candidates_need_an_explicit_follow_on_queue"]
    again = run(world)
    assert [cid for cid, _ in world.launched] == list(q.CANDIDATES[:5])
    assert again["queue_id"] != result["queue_id"]
    assert again["candidates"][q.CANDIDATES[4]]["status"] == "validated"


@pytest.mark.parametrize("kind", ["missing_summary", "running", "failed", "prior_host"])
def test_never_launches_incomplete_failed_or_previously_hosted_candidate(world, kind):
    cid = q.CANDIDATES[0]
    if kind == "missing_summary": world.training(cid, summary=False)
    elif kind == "running": world.training(cid, "running")
    elif kind == "prior_host":
        world.training(cid)
        q.v.save(q.v.host.paths(cid)[1] / "intent.json", {"candidate_id": cid})
    result = run(world)
    assert not world.launched
    assert result["status"] == "finished"
    assert result["candidates"][cid]["status"] in {
        "waiting_for_terminal_summary", "training_failed", "prior_validation"}


def test_terminal_summary_arriving_at_cutoff_cannot_launch(world, monkeypatch):
    cid = q.CANDIDATES[0]
    world.training(cid, "running")
    def arrive(seconds):
        world.sleep(seconds)
        if world.ticks[0] >= 10004:
            world.training(cid)
    monkeypatch.setattr(q.time, "sleep", arrive)
    assert run(world)["status"] == "finished"
    assert world.launched == []


def test_unknown_launch_is_not_retried_and_consumes_a_safe_slot(world):
    first, second, third = q.CANDIDATES[:3]
    for cid in (first, second, third): world.training(cid)
    world.controls["raise_launch"].add(first)
    world.durations[second] = 20
    result = run(world)
    assert [cid for cid, _ in world.launched] == [first, second]
    assert result["candidates"][first]["status"] == "uncertain_launch"
    assert (q.v.host.paths(first)[0] / "stop.json").exists()
    assert "private launch" not in str(result)
    run(world)
    assert [cid for cid, _ in world.launched].count(first) == 1


def test_two_prior_unknown_admissions_block_new_concurrent_work(world):
    public = world.root / "evidence/round3/validation-queue"
    for cid in q.CANDIDATES[:2]:
        q.v.save(public / cid / "intent.json", {"task": "T83", "candidate_id": cid})
    world.training(q.CANDIDATES[2])
    result = run(world)
    assert not world.launched
    assert result["candidates"][q.CANDIDATES[2]]["status"] == "ready"


def direct_host(world, cid, status="deleted"):
    local, public = q.v.host.paths(cid)
    intent = {"task": "T83", "candidate_id": cid, "name": q.v.host.name_for(cid),
        "account_sha256": q.v.train.account_hash(world.settings), "requested_epoch": 9900.,
        "delete_by_epoch": 10800., "delete_by": q.v.host.date(10800.), **world.lineages[cid]}
    state = {**intent, "intent_sha256": q.v.canonical_hash(intent), "status": status,
             "absent_at": q.v.host.date(9999.), "put_dispatched": status != "never_created"}
    if status != "never_created":
        state["created_at"] = q.v.host.date(9910.)
    q.v.save(public / "intent.json", intent)
    q.v.save(local / "state.json", state)
    q.v.save(public / "state.json", state)
    return local, public


def test_direct_orphan_without_queue_intent_consumes_host_slot(world):
    direct, first, second = q.CANDIDATES[:3]
    q.v.save(q.v.host.paths(direct)[1] / "intent.json", {"candidate_id": direct})
    for cid in (first, second): world.training(cid)
    world.durations[first] = 20
    result = run(world)
    assert [cid for cid, _ in world.launched] == [first]
    assert result["candidates"][direct]["status"] == "prior_validation"
    assert result["candidates"][second]["status"] == "ready"


@pytest.mark.parametrize("status", ["deleted", "already_absent", "never_created"])
def test_direct_confirmed_matching_absence_releases_host_slot(world, status):
    direct, first, second = q.CANDIDATES[:3]
    direct_host(world, direct, status)
    for cid in (first, second): world.training(cid)
    result = run(world)
    assert [cid for cid, _ in world.launched] == [first, second]
    assert world.launched[0][1] == world.launched[1][1]
    assert result["candidates"][direct]["status"] == "prior_validation"


@pytest.mark.parametrize("defect", ["mismatched_receipt", "live_owner", "uncertain_put"])
def test_direct_cleanup_needs_matching_receipt_and_stopped_owner(world, monkeypatch, defect):
    direct, first, second = q.CANDIDATES[:3]
    local, public = direct_host(world, direct, "never_created" if defect == "uncertain_put" else "deleted")
    if defect == "mismatched_receipt":
        q.v.save(public / "state.json", {"status": "deleted", "absent_at": q.v.host.date(9999.)})
    elif defect == "live_owner":
        monkeypatch.setattr(q.v.host, "owner_alive", lambda cid: cid == direct)
    else:
        state = q.v.host.read(local / "state.json")
        state["put_dispatched"] = True
        q.v.save(local / "state.json", state)
        q.v.save(public / "state.json", state)
    for cid in (first, second): world.training(cid)
    world.durations[first] = 20
    run(world)
    assert [cid for cid, _ in world.launched] == [first]


def test_exited_child_with_unconfirmed_cleanup_blocks_third_host(world):
    first, second, third = q.CANDIDATES[:3]
    for cid in (first, second, third): world.training(cid)
    world.controls["unconfirmed"].add(first)
    world.durations[second] = 20
    result = run(world)
    assert [cid for cid, _ in world.launched] == [first, second]
    assert result["candidates"][first]["status"] == "failed"
    assert result["candidates"][first]["exit_code"] == 1
    assert result["candidates"][first]["cleanup_confirmed"] is False
    assert result["candidates"][third]["status"] == "ready"


@pytest.mark.parametrize("exit_code", [0, 1, -9])
def test_prior_unconfirmed_cleanup_still_occupies_slots_after_process_exit(world, exit_code):
    public = world.root / "evidence/round3/validation-queue"
    for cid in q.CANDIDATES[:2]:
        q.v.save(public / cid / "intent.json", {"task": "T83", "candidate_id": cid})
        q.v.save(public / cid / "receipt.json", {"status": "failed", "exit_code": exit_code,
                                               "cleanup_confirmed": False})
    world.training(q.CANDIDATES[2])
    result = run(world)
    assert not world.launched
    assert result["candidates"][q.CANDIDATES[2]]["status"] == "ready"


def test_source_change_blocks_next_admission_and_stops_owned_host(world, monkeypatch):
    for cid in q.CANDIDATES[:3]: world.training(cid)
    def change(seconds):
        world.sleep(seconds)
        (world.root / q.SOURCES[-1]).write_text("changed after launch")
    monkeypatch.setattr(q.time, "sleep", change)
    result = run(world)
    assert len(world.launched) == 2
    assert result["status"] == "stopped" and result["halt"] == "source_or_enable_check_failed"
    assert all((q.v.host.paths(cid)[0] / "stop.json").exists() for cid, _ in world.launched)
    assert not world.terminated


def test_disabled_queue_requests_stop_then_terminates_only_owned_children(world, monkeypatch):
    for cid in q.CANDIDATES[:3]: world.training(cid)
    for cid in q.CANDIDATES[:2]: world.durations[cid] = 100
    world.controls.update(respect_stop=False, publish=False)
    def enabled(root):
        if world.ticks[0] >= 10001:
            raise SystemExit("disabled fixture")
    monkeypatch.setattr(q.v, "enabled", enabled)
    result = run(world)
    assert result["status"] == "stopped" and len(world.launched) == 2
    assert world.terminated == list(q.CANDIDATES[:2])
    for cid in world.terminated:
        assert (q.v.host.paths(cid)[0] / "stop.json").exists()
        assert result["candidates"][cid]["status"] == "uncertain"
        assert not result["candidates"][cid]["cleanup_confirmed"]
    assert result["elapsed_seconds"] <= 50


def test_zero_exit_without_lifecycle_receipt_stays_uncertain_and_never_retries(world):
    world.training(q.CANDIDATES[0])
    world.controls["publish"] = False
    result = run(world)
    assert result["candidates"][q.CANDIDATES[0]]["status"] == "uncertain"
    run(world)
    assert len(world.launched) == 1


def test_child_runtime_timeout_reserves_cleanup_and_never_replays(world):
    cid = q.CANDIDATES[0]
    world.training(cid)
    world.durations[cid] = 100
    world.controls.update(respect_stop=False, publish=False)
    result = run(world)
    assert world.terminated == [cid]
    assert result["candidates"][cid]["stop_requested"]
    assert result["elapsed_seconds"] == 10
    run(world)
    assert len(world.launched) == 1


def test_uncommitted_source_blocks_all_admissions(world, monkeypatch):
    world.training(q.CANDIDATES[0])
    def uncommitted(path): raise ValueError("uncommitted")
    monkeypatch.setattr(q.v.train, "committed_bytes", uncommitted)
    with pytest.raises(ValueError): run(world)
    assert not world.launched


def test_queue_has_exclusive_real_os_lock(world):
    with q.v.lock(world.root / "outputs/round3/validation-queue/queue.lock"):
        with pytest.raises(OSError):
            run(world)
    assert not world.launched


def test_budgets_and_concurrency_are_bounded_constants():
    assert ORIGINAL_BUDGETS == (4 * 3600, 500 * 60, 2)


ORIGINAL_BUDGETS = (q.ADMISSION_SECONDS, q.MAX_SECONDS, q.MAX_CHILDREN)
