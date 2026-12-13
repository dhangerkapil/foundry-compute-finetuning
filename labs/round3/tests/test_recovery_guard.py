"""Offline recovery guard: real owner lock, fixture metadata and mocked SDK."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from labs.round3 import recovery_guard as g


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "ROOT", tmp_path)
    ticks, calls = [1000.], []
    monkeypatch.setattr(g.time, "time", lambda: ticks[0])
    monkeypatch.setattr(g.time, "monotonic", lambda: ticks[0])
    monkeypatch.setattr(g.time, "sleep", lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    monkeypatch.setattr(g.train, "enabled", lambda root: None)
    monkeypatch.setattr(g.train, "account_hash", lambda settings: "a" * 64)
    monkeypatch.setattr(g.train, "committed_bytes", lambda path: "c" * 40)
    for name in (*g.SOURCES, "labs/round3/recovery_validation.py"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture " + name)
    original = {"plan_sha256": "g" * 64, "preregistration_sha256": "r" * 64,
        "scope": {g.train.candidate_id(p, e): {"job_id": "ftjob-original-" + g.train.candidate_id(p, e)}
                  for p in g.train.PACKS for e in (1, 2, 3)}}
    monkeypatch.setattr(g.guard, "freeze", lambda settings: deepcopy(original))
    amendment = {"task": "T83", "action": "recover_oom_grid", "decision": {"by": "copilot", "question_id": "Q79", "note": "approved"},
        "created_at": g.guard.date(1000), "delete_by": g.guard.date(1600), "epochs": [1, 2, 3],
        "hyperparameters": {"batch_size": 1, "learning_rate_multiplier": .3}, "metrics_unchanged": True,
        "original_guard_plan_sha256": original["plan_sha256"], "original_preregistration_sha256": original["preregistration_sha256"],
        "packs": {p: "immediate_full_grid" if p == "a-extract" else "terminal_oom_only" for p in g.train.PACKS},
        "versioned_validation_contract": {"path": "labs/round3/recovery_validation.py", "sha256": g.hash_file(tmp_path / "labs/round3/recovery_validation.py")}}
    amendment_path = tmp_path / "evidence/round3/recovery/bs1-r1/amendment.json"
    g.train.save(amendment_path, amendment)
    settings = object()
    plan = g.freeze(settings, "a-extract")
    admissions, statuses = {}, {}
    def publish():
        for cid in plan["expected_candidate_ids"]:
            row = {"attempt_id": cid, "guard_scope_hash": plan["scope_hash"], "delete_by_epoch": plan["delete_by_epoch"],
                "amendment_sha256": plan["amendment_sha256"], "original_preregistration_sha256": plan["original_preregistration_sha256"],
                "response": {"id": "ftjob-recovery-" + cid, "model": "gpt-oss-20b-11", "training_file": "file-train-" + cid,
                             "validation_file": "file-val-" + cid, "created_at": 1000, "suffix": cid}}
            admissions[cid], statuses[cid] = row, "running"
            g.train.save(tmp_path / "evidence/round3/recovery/bs1-r1/training" / cid / "submit.json", row)
    def reader(settings, cid):
        return deepcopy(admissions[cid])
    def get(settings, jid, client=None):
        cid = jid.removeprefix("ftjob-recovery-")
        calls.append(("GET", cid))
        return {**admissions[cid]["response"], "status": statuses[cid]}
    def cancel(settings, jid, client=None):
        cid = jid.removeprefix("ftjob-recovery-")
        assert g.train.read(g.paths("a-extract")[1] / "cancel" / (cid + ".json"))["status"] == "dispatch_may_have_been_sent"
        calls.append(("POST", cid))
        statuses[cid] = "cancelled"
        return {**admissions[cid]["response"], "status": "cancelling"}
    class Client:
        def with_options(self, **options):
            assert options["max_retries"] == 0 and 0 < options["timeout"] <= 30
            return self
        def close(self):
            calls.append(("close", None))
    monkeypatch.setattr(g.jobs, "get_job", get)
    monkeypatch.setattr(g.jobs, "cancel_job", cancel)
    return SimpleNamespace(root=tmp_path, settings=settings, ticks=ticks, calls=calls, plan=plan, publish=publish,
        admissions=admissions, statuses=statuses, reader=reader, client=Client(), get=get, cancel=cancel,
        amendment=amendment, amendment_path=amendment_path, original=original)


def run(w):
    return g.run(w.settings, "a-extract", poll_seconds=30, admission_reader=w.reader, client=w.client)


def test_guard_can_start_before_upload_then_register_and_expire_exact_three(world, monkeypatch):
    w = world
    def sleep(seconds):
        if not w.admissions:
            assert g.admission_ready(w.settings, w.plan["expected_candidate_ids"][0]) == w.plan
            w.publish()
        w.ticks[0] += seconds
    monkeypatch.setattr(g.time, "sleep", sleep)
    result = run(w)
    assert result["status"] == "all_terminal"
    assert [cid for method, cid in w.calls if method == "POST"] == w.plan["expected_candidate_ids"]
    assert len(result["known_job_ids"]) == len(result["terminal_candidate_ids"]) == 3
    assert w.ticks[0] <= w.plan["delete_by_epoch"]
    assert not g.owner_alive("a-extract")


def test_admission_requires_live_owner_fresh_heartbeat_and_time(world):
    w = world
    local, _ = g.paths("a-extract")
    row = {"scope_hash": w.plan["scope_hash"], "status": "guarding", "heartbeat_epoch": 1000}
    g.train.save(local / "state.json", row)
    cid = w.plan["expected_candidate_ids"][0]
    with pytest.raises(ValueError): g.admission_ready(w.settings, cid)
    with g.owner_lock("a-extract"):
        assert g.admission_ready(w.settings, cid) == w.plan
        with pytest.raises(OSError):
            with g.owner_lock("a-extract"): pass
        w.ticks[0] = 1121
        with pytest.raises(ValueError): g.admission_ready(w.settings, cid)
        w.ticks[0] = 1270
        row["heartbeat_epoch"] = 1270
        g.train.save(local / "state.json", row)
        with pytest.raises(ValueError): g.admission_ready(w.settings, cid)


def test_lost_cancel_response_is_never_replayed(world, monkeypatch):
    w = world
    w.publish()
    first = w.plan["expected_candidate_ids"][0]
    def lost(settings, jid, client=None):
        if jid == w.admissions[first]["response"]["id"]:
            w.calls.append(("POST", first))
            raise TimeoutError("private token must not leak")
        return w.cancel(settings, jid, client)
    monkeypatch.setattr(g.jobs, "cancel_job", lost)
    result = run(w)
    assert result["status"] == "deadline_reached" and len(result["terminal_candidate_ids"]) == 2
    assert w.calls.count(("POST", first)) == 1
    assert "private token" not in str(result)
    run(w)
    assert w.calls.count(("POST", first)) == 1


@pytest.mark.parametrize("field", ["guard_scope_hash", "amendment_sha256", "original_preregistration_sha256", "delete_by_epoch"])
def test_foreign_admission_never_gets_or_cancels(world, field):
    w = world
    w.publish()
    first = w.plan["expected_candidate_ids"][0]
    w.admissions[first][field] = "foreign"
    result = run(w)
    assert ("GET", first) not in w.calls and ("POST", first) not in w.calls
    assert result["status"] == "deadline_reached"


def test_wrong_live_identity_is_never_cancelled(world, monkeypatch):
    w = world
    w.publish()
    first = w.plan["expected_candidate_ids"][0]
    def wrong(settings, jid, client=None):
        value = w.get(settings, jid, client)
        if jid == w.admissions[first]["response"]["id"]: value["training_file"] = "foreign"
        return value
    monkeypatch.setattr(g.jobs, "get_job", wrong)
    assert run(w)["status"] == "deadline_reached"
    assert ("POST", first) not in w.calls


def test_sources_and_frozen_deadline_cannot_change(world):
    w = world
    (w.root / g.SOURCES[0]).write_text("changed")
    with pytest.raises(ValueError): g.freeze(w.settings, "a-extract")
    assert not w.calls


def test_conditional_pack_needs_exact_original_oom(world):
    w = world
    with pytest.raises(ValueError): g.freeze(w.settings, "b-code")
    path = w.root / "evidence/round3/training/b-code-e1-lr03/status.json"
    g.train.save(path, {"id": "foreign", "status": "failed", "error": {"message": "Out Of Memory!"}})
    with pytest.raises(ValueError): g.freeze(w.settings, "b-code")
    g.train.save(path, {"id": w.original["scope"]["b-code-e1-lr03"]["job_id"], "status": "failed", "error": {"message": "Out Of Memory!"}})
    assert len(g.freeze(w.settings, "b-code")["expected_candidate_ids"]) == 3


def test_expired_window_never_gets_or_cancels(world):
    w = world
    w.publish()
    w.ticks[0] = 1600
    assert run(w)["status"] == "deadline_reached"
    assert not any(method in {"GET", "POST"} for method, _ in w.calls)
