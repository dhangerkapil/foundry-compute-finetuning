"""Cancellation admission, exact identity and lost-response fixtures; offline."""
from contextlib import contextmanager
from copy import deepcopy
from types import SimpleNamespace

import pytest

from labs.round3 import cancel_original as c


@pytest.fixture
def world(tmp_path, monkeypatch):
    ticks, calls, held = [10000.], [], []
    monkeypatch.setattr(c, "ROOT", tmp_path)
    amendment = tmp_path / "evidence/round3/recovery/bs1-r1/amendment.json"
    monkeypatch.setattr(c, "AMENDMENT", amendment)
    monkeypatch.setattr(c, "PUBLIC", amendment.parent / "original-cancellation")
    monkeypatch.setattr(c, "LOCAL", tmp_path / "outputs/round3/recovery/bs1-r1/original-cancellation")
    monkeypatch.setattr(c.guard, "LOCAL", tmp_path / "outputs/round3/training-guard")
    c.train.save(c.guard.LOCAL / "plan.json", {})
    monkeypatch.setattr(c.time, "time", lambda: ticks[0])
    monkeypatch.setattr(c.time, "monotonic", lambda: ticks[0])
    monkeypatch.setattr(c.time, "sleep", lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    monkeypatch.setattr(c.train, "enabled", lambda root: None)
    for name in c.SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed fixture " + name)
    monkeypatch.setattr(c.train, "committed_bytes", lambda path: "c" * 40)
    ids = [c.train.candidate_id(pack, epoch) for pack in c.train.PACKS for epoch in (1, 2, 3)]
    admissions = {cid: {"response": {"id": "ftjob-" + cid, "model": "gpt-oss-20b-11",
        "training_file": "file-training-" + cid, "validation_file": "file-validation-" + cid,
        "created_at": 9000, "suffix": "fsi-r3-" + cid + "-83a1"}} for cid in ids}
    statuses = {cid: "running" for cid in ids}
    plan = {"task": "T83", "plan_sha256": "p" * 64, "preregistration_sha256": "r" * 64,
        "scope": {cid: {"job_id": admissions[cid]["response"]["id"], "admission_sha256": "a" * 64,
                         "delete_by_epoch": 86400} for cid in ids}}
    decision = {"task": "T83", "action": "cancel_original_grid", "decision": {"by": "copilot", "question_id": "Q79"},
        "original_guard_plan_sha256": plan["plan_sha256"], "original_preregistration_sha256": plan["preregistration_sha256"],
        "original_job_ids": [item["job_id"] for item in plan["scope"].values()],
        "created_at": c.guard.date(10000), "cancel_by": c.guard.date(10004)}
    c.train.save(amendment, decision)
    monkeypatch.setattr(c.guard, "freeze", lambda settings: deepcopy(plan))
    monkeypatch.setattr(c.guard, "check_scope", lambda settings, plan: calls.append(("scope", None)))
    def checked(settings, cid):
        calls.append(("admission", cid))
        return deepcopy(admissions[cid])
    monkeypatch.setattr(c.train, "checked_admission", checked)
    @contextmanager
    def locked(name):
        assert name == "expiry" and not held
        held.append(name)
        try: yield
        finally: held.pop()
    monkeypatch.setattr(c.train, "lock", locked)
    class Client:
        def with_options(self, **options):
            assert options["max_retries"] == 0 and 0 < options["timeout"] <= 30
            return self
        def __enter__(self): return self
        def __exit__(self, *args): return False
    monkeypatch.setattr(c.train, "client_for", lambda settings: Client())
    def get(settings, job_id, client=None):
        assert held == ["expiry"]
        cid = job_id.removeprefix("ftjob-")
        assert calls[-2:] == [("scope", None), ("admission", cid)]
        calls.append(("GET", cid))
        return {**admissions[cid]["response"], "status": statuses[cid]}
    def cancel(settings, job_id, client=None):
        assert held == ["expiry"]
        cid = job_id.removeprefix("ftjob-")
        assert calls[-2:] == [("scope", None), ("admission", cid)]
        intent = c.train.read(c.PUBLIC / (cid + ".json"))
        assert intent["status"] == "dispatch_may_have_been_sent"
        assert intent["contract"]["job_id"] == job_id
        calls.append(("POST", cid))
        statuses[cid] = "cancelled"
        return {**admissions[cid]["response"], "status": "cancelling"}
    monkeypatch.setattr(c.jobs, "get_job", get)
    monkeypatch.setattr(c.jobs, "cancel_job", cancel)
    return SimpleNamespace(settings=object(), root=tmp_path, ids=ids, calls=calls, ticks=ticks,
        admissions=admissions, statuses=statuses, plan=plan, decision=decision, get=get, cancel=cancel)


def run(world):
    return c.run(world.settings, poll_seconds=1)


def test_exact_twelve_cancel_once_terminal_get_and_preserved_admissions(world):
    originals = deepcopy(world.admissions)
    result = run(world)
    assert result["status"] == "all_terminal" and result["verified_terminal_n"] == 12
    assert [cid for method, cid in world.calls if method == "POST"] == world.ids
    assert len([x for x in world.calls if x[0] == "GET"]) == 24
    assert world.admissions == originals and result["admission_authority"] is False
    assert len(list(c.PUBLIC.glob("*-terminal.json"))) == 12
    run(world)
    assert len([x for x in world.calls if x[0] == "POST"]) == 12


@pytest.mark.parametrize("defect", ["lead", "question", "action", "scope", "registration", "deadline", "naive_time"])
def test_authorization_failure_never_gets_or_cancels(world, defect):
    value = deepcopy(world.decision)
    if defect == "lead": value["decision"]["by"] = "codex"
    elif defect == "question": value["decision"]["question_id"] = "Q0"
    elif defect == "action": value["action"] = "training_recovery"
    elif defect == "scope": value["original_job_ids"][-1] = "ftjob-foreign"
    elif defect == "registration": value["original_preregistration_sha256"] = "other"
    elif defect == "deadline": value["cancel_by"] = c.guard.date(10000 + c.MAX_SECONDS + 1)
    else: value["cancel_by"] = "2026-12-13T18:00:00"
    c.train.save(c.AMENDMENT, value)
    with pytest.raises(ValueError): run(world)
    assert not any(method in {"GET", "POST"} for method, _ in world.calls)


def test_source_and_decision_must_be_committed(world, monkeypatch):
    def fail(path): raise ValueError("not committed")
    monkeypatch.setattr(c.train, "committed_bytes", fail)
    with pytest.raises(ValueError): run(world)
    assert not any(method in {"GET", "POST"} for method, _ in world.calls)


def test_terminal_and_already_cancelling_jobs_never_get_duplicate_post(world):
    first, second, third = world.ids[:3]
    world.statuses[first], world.statuses[second], world.statuses[third] = "succeeded", "failed", "cancelling"
    result = run(world)
    assert result["status"] == "deadline_reached" and world.ticks[0] == 10004
    assert not any(("POST", cid) in world.calls for cid in (first, second, third))
    assert result["verified_terminal_n"] == 11


def test_lost_post_response_is_never_replayed_on_poll_or_rerun(world, monkeypatch):
    first = world.ids[0]
    def lost(settings, job_id, client=None):
        if job_id == "ftjob-" + first:
            world.calls.append(("POST", first))
            raise TimeoutError("private endpoint and token must not leak")
        return world.cancel(settings, job_id, client)
    monkeypatch.setattr(c.jobs, "cancel_job", lost)
    result = run(world)
    assert world.calls.count(("POST", first)) == 1
    assert result["status"] == "deadline_reached"
    assert not (c.PUBLIC / (first + "-response.json")).exists()
    assert "private endpoint" not in str(result)
    world.ticks[0] = 10001  # New invocation still uses the same immutable absolute deadline.
    run(world)
    assert world.calls.count(("POST", first)) == 1
    world.statuses[first] = "cancelled"
    world.ticks[0] = 10002
    assert run(world)["status"] == "all_terminal"
    assert world.calls.count(("POST", first)) == 1


def test_mismatched_live_identity_never_cancels(world, monkeypatch):
    first = world.ids[0]
    def foreign(settings, job_id, client=None):
        value = world.get(settings, job_id, client)
        if job_id == "ftjob-" + first: value["training_file"] = "file-foreign"
        return value
    monkeypatch.setattr(c.jobs, "get_job", foreign)
    result = run(world)
    assert ("POST", first) not in world.calls
    assert result["candidates"][first]["error_type"] == "ValueError"
    assert not (c.PUBLIC / (first + ".json")).exists()


def test_guard_scope_changed_between_get_and_cancel_blocks_post(world, monkeypatch):
    def scope(settings, plan):
        world.calls.append(("scope", None))
        if any(method == "GET" for method, _ in world.calls):
            raise ValueError("frozen original scope changed")
    monkeypatch.setattr(c.guard, "check_scope", scope)
    result = run(world)
    assert not any(method == "POST" for method, _ in world.calls)
    assert result["status"] == "deadline_reached"


def test_expired_decision_has_no_live_calls_or_deadline_renewal(world):
    world.ticks[0] = 10004
    result = run(world)
    assert result["status"] == "deadline_reached"
    assert not any(method in {"GET", "POST"} for method, _ in world.calls)
    assert result["cancel_by"] == world.decision["cancel_by"]


def test_source_mutation_after_get_blocks_cancel(world, monkeypatch):
    def changed(settings, job_id, client=None):
        value = world.get(settings, job_id, client)
        (world.root / c.SOURCES[0]).write_text("changed after GET")
        return value
    monkeypatch.setattr(c.jobs, "get_job", changed)
    run(world)
    assert not any(method == "POST" for method, _ in world.calls)


def test_disabled_switch_exits_before_live_calls(world, monkeypatch):
    def disabled(root): raise SystemExit("disabled")
    monkeypatch.setattr(c.train, "enabled", disabled)
    with pytest.raises(SystemExit): run(world)
    assert world.calls == []


def test_wall_clock_rollback_at_start_cannot_extend_runtime(world, monkeypatch):
    monkeypatch.setattr(c, "MAX_SECONDS", 3)
    world.decision["cancel_by"] = c.guard.date(10002)
    c.train.save(c.AMENDMENT, world.decision)
    for cid in world.ids:
        world.statuses[cid] = "cancelling"
    original = c.authorize
    def rollback(settings):
        value = original(settings)
        world.ticks[0] = 9990.
        return value
    monkeypatch.setattr(c, "authorize", rollback)
    result = run(world)
    assert result["status"] == "deadline_reached"
    assert world.ticks[0] == 9993.
    assert not any(method == "POST" for method, _ in world.calls)
