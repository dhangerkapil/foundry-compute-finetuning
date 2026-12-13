"""Offline successor-window handoff, identity, expiry and no-replay checks."""
from copy import deepcopy
from types import SimpleNamespace
import json

import pytest

from labs.round3 import terminal_collection, training_window as w


@pytest.fixture
def world(tmp_path, monkeypatch):
    ticks, calls, observed_states = [1000.], [], []
    settings = SimpleNamespace(account="a" * 64,
        project_endpoint="https://project-fixture.example.test", openai_endpoint="https://openai-fixture.example.test",
        subscription_id="fixture-subscription", tenant_id="fixture-tenant", resource_group="fixture-rg",
        account_name="fixture-account", project_name="fixture-project")
    monkeypatch.setattr(w, "ROOT", tmp_path)
    monkeypatch.setattr(w, "PUBLIC", tmp_path / "evidence/round3/training-window-v2")
    monkeypatch.setattr(w, "LOCAL", tmp_path / "outputs/round3/training-window-v2")
    monkeypatch.setattr(w, "PLAN", w.PUBLIC / "plan.json")
    monkeypatch.setattr(w.train, "PUBLIC", tmp_path / "evidence/round3")
    monkeypatch.setattr(w.train, "LOCAL", tmp_path / "outputs/round3")
    monkeypatch.setattr(w.recover_grid, "PUBLIC", tmp_path / "evidence/round3/recovery/bs1-r1")
    monkeypatch.setattr(w.recover_grid, "LOCAL", tmp_path / "outputs/round3/recovery/bs1-r1")
    monkeypatch.setattr(w.train, "enabled", lambda root: None)
    monkeypatch.setattr(w.train, "account_hash", lambda s: s.account)
    monkeypatch.setattr(w.time, "time", lambda: ticks[0])
    monkeypatch.setattr(w.time, "monotonic", lambda: ticks[0])
    monkeypatch.setattr(w.time, "sleep", lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    committed = {"handoff": True}
    def committed_bytes(path):
        if path == w.PUBLIC / "handoff.json" and not committed["handoff"]:
            raise ValueError("not committed yet")
        return "a" * 40
    monkeypatch.setattr(w.train, "committed_bytes", committed_bytes)
    save = w.train.save
    def save_and_observe(path, value, *args):
        if path == w.LOCAL / "state.json":
            observed_states.append(deepcopy(value))
        return save(path, value, *args)
    monkeypatch.setattr(w.train, "save", save_and_observe)
    for name in w.SOURCE_NAMES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# pinned fixture " + name)
    admissions, statuses, resources = {}, {}, {}
    for kind in ("original", "recovery"):
        packs = w.train.PACKS if kind == "original" else ("a-extract",)
        for pack in packs:
            for epoch in (1, 2, 3):
                cid = w.train.candidate_id(pack, epoch) + ("-bs1-r1" if kind == "recovery" else "")
                initial = {"id": "ftjob-" + cid, "model": "gpt-oss-20b-11", "created_at": 100,
                    "training_file": "file-train-" + pack + kind, "validation_file": "file-val-" + pack + kind,
                    "suffix": cid, "status": "pending"}
                value = {"task": "T83", "candidate_id": cid, "pack": pack, "created_at": "1969-12-31T00:26:40+00:00",
                    "delete_by": w.iso(1800), "response": initial,
                    **{k: initial[k] for k in ("training_file", "validation_file")}}
                if kind == "recovery": value["attempt_id"] = cid
                admissions[cid], statuses[cid] = value, "running"
                public, local = w.paths(cid, kind)
                save(public / "submit.json", value)
                save(public / "intent.json", {k: v for k, v in value.items() if k != "response"})
                save(local / "job.json", {"status": "recorded", "response": initial})
                old = value["delete_by"] if kind == "recovery" else w.train._deadline(value["created_at"])
                for name, resource_type in ((initial["id"], "job"), (initial["training_file"], "file"),
                                            (initial["validation_file"], "file")):
                    resources[(name, resource_type)] = SimpleNamespace(name=name, type=resource_type,
                        owner_task="T83", delete_by=old)
    monkeypatch.setattr(w.train, "read_registry", lambda path: list(resources.values()))
    monkeypatch.setattr(w.train, "checked_admission", lambda settings, cid: deepcopy(admissions[cid]))
    monkeypatch.setattr(w.recover_grid, "checked_admission", lambda settings, cid: deepcopy(admissions[cid]))
    plan = w.prepare(settings, until=w.iso(2000), question="Q80")
    for jid in w.PREDECESSORS:
        save(tmp_path / ".agents/coord/jobs" / jid / "job.json",
             {"id": jid, "task": "T83", "status": "cancelled", "ended": w.iso(900), "rc": 1})
    save(tmp_path / ".agents/coord/config.json", {"monitors": {
        "t83-training-expiry": {"id": "M4", "enabled": False}}})
    def get(settings, jid, client=None):
        cid = jid.removeprefix("ftjob-")
        calls.append(("GET", cid))
        return {**admissions[cid]["response"], "status": statuses[cid]}
    def cancel(settings, jid, client=None):
        cid = jid.removeprefix("ftjob-")
        intent = w.train.read(w.PUBLIC / "cancel" / (cid + ".json"))
        assert intent["job_id"] == jid and intent["status"] == "dispatch_may_have_been_sent"
        calls.append(("POST", cid))
        statuses[cid] = "cancelled"
        return {**admissions[cid]["response"], "status": "cancelling"}
    class Client:
        def __enter__(self): return self
        def __exit__(self, *args): calls.append(("close", None))
        def with_options(self, **options):
            assert options["max_retries"] == 0
            assert 0 < options["timeout"] <= 30
            return self
    client = Client()
    monkeypatch.setattr(w.train, "client_for", lambda settings: client)
    monkeypatch.setattr(w.jobs, "get_job", get)
    monkeypatch.setattr(w.jobs, "cancel_job", cancel)
    monkeypatch.setattr(terminal_collection, "collect_existing", lambda *a, **k: None)
    def collect(settings, value, observed, kind, **kwargs):
        calls.append(("COLLECT", value["candidate_id"]))
        return {"status": observed["status"]}
    monkeypatch.setattr(terminal_collection, "collect_terminal", collect)
    monkeypatch.setattr(terminal_collection, "update_resource_deadline",
                        lambda name, kind, **kwargs: calls.append(("RESOURCE", name)))
    def handoff():
        receipt = {"task": "T83", "plan_sha256": plan["plan_sha256"], "at": w.iso(ticks[0]),
            "predecessors": w.predecessor_state(), "M4": "paused", "cloud_training_cancelled_for_handoff": False}
        save(w.PUBLIC / "handoff.json", receipt)
        return receipt
    return SimpleNamespace(root=tmp_path, settings=settings, ticks=ticks, calls=calls, plan=plan,
        admissions=admissions, statuses=statuses, resources=resources, client=client, get=get, cancel=cancel,
        handoff=handoff, committed=committed, states=observed_states, save=save)


def test_passive_guard_never_gets_or_cancels_without_committed_handoff(world):
    result = w.run(world.settings)
    assert result["status"] == "deadline_reached_incomplete"
    assert world.ticks[0] == world.plan["final_until_epoch"]
    assert not any(kind in {"GET", "POST", "COLLECT", "RESOURCE"} for kind, _ in world.calls)
    assert any(state["status"] == "awaiting_handoff" for state in world.states)


def test_uncommitted_handoff_waits_then_activates_without_restarting(world, monkeypatch):
    world.handoff(); world.committed["handoff"] = False
    def sleep(seconds):
        assert not any(kind in {"GET", "POST", "RESOURCE"} for kind, _ in world.calls)
        world.committed["handoff"] = True
        world.statuses.update({cid: "failed" for cid in world.statuses})
        world.ticks[0] += seconds
    monkeypatch.setattr(w.time, "sleep", sleep)
    result = w.run(world.settings)
    assert result["status"] == "all_terminal_collected"
    assert any(state["status"] == "awaiting_handoff_commit" for state in world.states)
    assert len([c for c in world.calls if c[0] == "COLLECT"]) == 15
    assert not any(c[0] == "POST" for c in world.calls)


def test_live_legacy_expiry_must_drain_before_successor_updates_or_cloud_calls(world, monkeypatch):
    world.handoff()
    legacy = w.train.lock("expiry")
    legacy.__enter__()
    released = [False]
    def drain(seconds):
        assert not any(kind in {"GET", "POST", "RESOURCE", "COLLECT"} for kind, _ in world.calls)
        if not released[0]:
            legacy.__exit__(None, None, None)
            released[0] = True
        world.statuses.update({cid: "failed" for cid in world.statuses})
        world.ticks[0] += seconds
    monkeypatch.setattr(w.time, "sleep", drain)
    try:
        result = w.run(world.settings)
    finally:
        if not released[0]: legacy.__exit__(None, None, None)
    assert released[0]
    assert result["status"] == "all_terminal_collected"


def test_successor_holds_legacy_expiry_lock_until_exit(world, monkeypatch):
    world.handoff()
    world.statuses.update({cid: "failed" for cid in world.statuses})
    checked = []
    def collect(settings, value, observed, kind, **kwargs):
        with pytest.raises(OSError):
            with w.train.lock("expiry"):
                pytest.fail("Legacy monitor entered expiry during successor ownership")
        checked.append(value["candidate_id"])
        return {"status": observed["status"]}
    monkeypatch.setattr(terminal_collection, "collect_terminal", collect)
    assert w.run(world.settings)["status"] == "all_terminal_collected"
    assert len(checked) == 15
    with w.train.lock("expiry"):
        pass


def test_exact_fifteen_jobs_cancel_once_and_collect_terminal_evidence(world):
    world.handoff()
    result = w.run(world.settings)
    assert result["status"] == "all_terminal_collected"
    assert sorted(cid for kind, cid in world.calls if kind == "POST") == sorted(world.plan["scope"])
    assert len(result["collected_terminal"]) == 15
    assert world.ticks[0] <= world.plan["final_until_epoch"]


def test_lost_cancellation_response_is_get_reconciled_never_replayed(world, monkeypatch):
    world.handoff()
    first = next(iter(world.plan["scope"]))
    def lost(settings, jid, client=None):
        if jid == world.admissions[first]["response"]["id"]:
            world.calls.append(("POST", first))
            raise TimeoutError("private detail must not appear")
        return world.cancel(settings, jid, client)
    monkeypatch.setattr(w.jobs, "cancel_job", lost)
    result = w.run(world.settings)
    assert result["status"] == "deadline_reached_incomplete"
    assert world.calls.count(("POST", first)) == 1
    assert "private detail" not in str(result)
    world.ticks[0] = world.plan["delete_by_epoch"] + 1
    assert w.cancel_once(world.settings, world.plan, first, world.admissions[first], world.client) == "awaiting_terminal"
    assert world.calls.count(("POST", first)) == 1


@pytest.mark.parametrize("state", ["succeeded", "failed", "cancelled", "canceled", "cancelling", "canceling"])
def test_terminal_or_cancelling_jobs_receive_no_post(world, state):
    cid = next(iter(world.plan["scope"]))
    world.statuses[cid], world.ticks[0] = state, world.plan["delete_by_epoch"]
    w.cancel_once(world.settings, world.plan, cid, world.admissions[cid], world.client)
    assert not any(call[0] == "POST" for call in world.calls)


@pytest.mark.parametrize("defect", ["account", "source", "admission", "intent", "journal"])
def test_changed_scope_or_execution_binding_stops_before_cloud(world, defect):
    cid = next(iter(world.plan["scope"]))
    if defect == "account": world.settings.account = "b" * 64
    elif defect == "source": (world.root / w.SOURCE_NAMES[0]).write_text("changed")
    else:
        public, local = w.paths(cid, "original")
        target = local / "job.json" if defect == "journal" else public / ("submit.json" if defect == "admission" else "intent.json")
        target.write_text("{}")
    with pytest.raises(ValueError): w.run(world.settings)
    assert not world.calls


@pytest.mark.parametrize("defect", ["narrowed_scope", "foreign_predecessor", "wrong_monitor", "extended_deadline"])
def test_rehashed_plan_cannot_change_required_scope_or_finite_window(world, defect):
    plan = deepcopy(world.plan)
    if defect == "narrowed_scope": plan["scope"].pop(next(iter(plan["scope"])))
    elif defect == "foreign_predecessor": plan["predecessor_jobs"] = ["J1"]
    elif defect == "wrong_monitor": plan["predecessor_monitor"] = "M1"
    else:
        plan["delete_by_epoch"] = plan["created_epoch"] + w.MAX_WINDOW + 1
        plan["delete_by"] = w.iso(plan["delete_by_epoch"])
        plan["final_until_epoch"] = plan["delete_by_epoch"] + w.FINAL_MARGIN
    plan["plan_sha256"] = w.canonical_hash({k: v for k, v in plan.items() if k != "plan_sha256"})
    world.save(w.PLAN, plan)
    with pytest.raises(ValueError): w.check(world.settings, plan)
    assert not world.calls


@pytest.mark.parametrize("change", ["job", "files", "created", "suffix", "model"])
def test_foreign_live_identity_is_never_cancelled(world, monkeypatch, change):
    cid = next(iter(world.plan["scope"]))
    def wrong(settings, jid, client=None):
        observed = world.get(settings, jid, client)
        key = {"job": "id", "files": "training_file", "created": "created_at", "suffix": "suffix", "model": "model"}[change]
        observed[key] = "foreign"
        return observed
    monkeypatch.setattr(w.jobs, "get_job", wrong)
    world.ticks[0] = world.plan["delete_by_epoch"]
    with pytest.raises(ValueError): w.cancel_once(world.settings, world.plan, cid, world.admissions[cid], world.client)
    assert not any(kind == "POST" for kind, _ in world.calls)


def test_cancel_rejects_a_value_from_another_slot(world):
    one, two = list(world.plan["scope"])[:2]
    world.ticks[0] = world.plan["delete_by_epoch"]
    with pytest.raises(ValueError): w.cancel_once(world.settings, world.plan, one, world.admissions[two], world.client)
    assert not world.calls


def test_no_cloud_action_at_or_after_final_horizon(world):
    cid = next(iter(world.plan["scope"]))
    world.ticks[0] = world.plan["final_until_epoch"]
    assert w.cancel_once(world.settings, world.plan, cid, world.admissions[cid], world.client) == "outside_window"
    assert w.run(world.settings)["status"] == "deadline_reached_incomplete"
    assert not any(kind in {"GET", "POST"} for kind, _ in world.calls)


def test_before_cancellation_margin_never_gets_or_cancels(world):
    cid = next(iter(world.plan["scope"]))
    assert w.cancel_once(world.settings, world.plan, cid, world.admissions[cid], world.client) == "not_due"
    assert not world.calls


def test_predecessor_restarted_after_handoff_blocks_successor_cloud_calls(world):
    world.handoff()
    jid = w.PREDECESSORS[0]
    world.save(world.root / ".agents/coord/jobs" / jid / "job.json",
               {"id": jid, "task": "T83", "status": "running", "ended": None})
    with pytest.raises(ValueError): w.run(world.settings)
    assert not any(kind in {"GET", "POST", "COLLECT", "RESOURCE"} for kind, _ in world.calls)


def test_get_crossing_final_horizon_cannot_dispatch_cancel(world, monkeypatch):
    cid = next(iter(world.plan["scope"]))
    world.ticks[0] = world.plan["final_until_epoch"] - 1
    def slow_get(settings, jid, client=None):
        result = world.get(settings, jid, client)
        world.ticks[0] += 2
        return result
    monkeypatch.setattr(w.jobs, "get_job", slow_get)
    assert w.cancel_once(world.settings, world.plan, cid, world.admissions[cid], world.client) == "outside_window"
    assert not any(kind == "POST" for kind, _ in world.calls)


def test_source_change_during_get_blocks_cancel(world, monkeypatch):
    cid = next(iter(world.plan["scope"]))
    world.ticks[0] = world.plan["delete_by_epoch"]
    def changed(settings, jid, client=None):
        result = world.get(settings, jid, client)
        (world.root / w.SOURCE_NAMES[0]).write_text("changed while reading service")
        return result
    monkeypatch.setattr(w.jobs, "get_job", changed)
    with pytest.raises(ValueError): w.cancel_once(world.settings, world.plan, cid, world.admissions[cid], world.client)
    assert not any(kind == "POST" for kind, _ in world.calls)


@pytest.mark.parametrize("defect", ["live", "missing_end", "foreign_id", "foreign_task", "M4_enabled", "M4_missing"])
def test_predecessors_and_monitor_must_be_confirmed_stopped(world, defect):
    path = world.root / ".agents/coord/jobs" / w.PREDECESSORS[0] / "job.json"
    value = w.train.read(path)
    if defect == "live": value["status"] = "running"
    elif defect == "missing_end": value["ended"] = None
    elif defect == "foreign_id": value["id"] = "J0"
    elif defect == "foreign_task": value["task"] = "T0"
    elif defect == "M4_enabled":
        world.save(world.root / ".agents/coord/config.json", {"monitors": {"t83-training-expiry": {"id": "M4", "enabled": True}}})
    else: world.save(world.root / ".agents/coord/config.json", {"monitors": {}})
    world.save(path, value)
    with pytest.raises(ValueError): w.predecessor_state()


def awaiting(world, *, age=0):
    world.save(w.LOCAL / "state.json", {"plan_sha256": world.plan["plan_sha256"],
        "status": "awaiting_handoff", "heartbeat_epoch": world.ticks[0] - age})


def test_activation_requires_live_owner_not_just_a_fresh_state_file(world):
    awaiting(world)
    assert not w.owner_alive()
    with pytest.raises(ValueError): w.activate(world.settings)
    assert not (w.PUBLIC / "handoff.json").exists()
    with w.lock():
        assert w.owner_alive()
        receipt = w.activate(world.settings)
        assert receipt["cloud_training_cancelled_for_handoff"] is False
    assert not w.owner_alive()
    assert not world.calls


def test_activation_refuses_stale_owner_heartbeat(world):
    awaiting(world, age=121)
    with w.lock(), pytest.raises(ValueError): w.activate(world.settings)
    assert not (w.PUBLIC / "handoff.json").exists()


@pytest.mark.parametrize("delta", [0, 300, w.MAX_WINDOW + 1])
def test_prepare_rejects_invalid_prospective_window(world, delta):
    with pytest.raises(ValueError):
        w.prepare(world.settings, until=w.iso(world.ticks[0] + delta), question="Q80")
    assert not world.calls
