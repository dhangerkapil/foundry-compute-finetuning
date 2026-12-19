"""Offline Q80 resource, eligibility and finite lifecycle regressions."""
from contextlib import nullcontext
from copy import deepcopy
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import resource_recovery as r
from labs.round3.tests.test_recovery_validation import setup as q79_setup


@pytest.fixture
def world(tmp_path, monkeypatch):
    primary = SimpleNamespace(account_resource_id="primary", openai_endpoint="https://primary.invalid/")
    target = SimpleNamespace(account_resource_id="target", openai_endpoint="https://target.invalid/")
    spec, old, args = q79_setup()
    trigger = {"candidate_id": "a-code-e1-lr03", "job_id": "ftjob-original", "status": "failed",
               "error_message": "Out of memory", "status_sha256": "2" * 64}
    args.update(pack="a-code", schema_hashes={"data/schemas/round3/a-code.fixture.schema.json": "f" * 64}, oom_trigger=trigger)
    base = r.q79.build_contract(spec, old, **args)
    value = {"schema_version": 1, "task": "T83", "kind": r.KIND, "authority_question": "Q80",
        "created_at": "2026-12-13T20:00:00+00:00", "delete_by": r.FINAL_HORIZON,
        "cancel_margin_seconds": r.CANCEL_MARGIN, "terminal_receipt_drain_seconds": r.RECEIPT_DRAIN_SECONDS,
        "primary": r._binding(primary), "target": r._binding(target), "packs": list(r.PACKS),
        "epochs": [1, 2, 3], "hyperparameters": {"batch_size": 1, "learning_rate_multiplier": .3},
        "expected_candidate_ids": [r._cid(p, e) for e in (1, 2, 3) for p in r.PACKS],
        "source_hashes": {name: "0" * 64 for name in r.ADMISSION_SOURCES},
        "source_commits": {name: "1" * 40 for name in r.ADMISSION_SOURCES},
        "original_preregistration_sha256": base["original_preregistration_sha256"],
        "q79_amendment_sha256": base["amendment_sha256"],
        "input_hashes": {pack: deepcopy(base["input_hashes"]) for pack in r.PACKS}}
    r.train.save(r.amendment_path(root=tmp_path), value)
    monkeypatch.setattr(r, "load_amendment", lambda **kwargs: deepcopy(value))
    monkeypatch.setattr(r.q79, "load_contract", lambda *args, **kwargs: deepcopy(base))
    monkeypatch.setattr(r, "_trigger", lambda *args, **kwargs: deepcopy(trigger))
    return SimpleNamespace(root=tmp_path, primary=primary, target=target, value=value, base=base,
        contract=r.load_contract("a-code", root=tmp_path), trigger=trigger)


def test_explicit_resource_contract_preserves_frozen_experiment(world):
    w = world
    assert r._check_amendment(w.value) == w.value
    assert w.contract["q79_contract"] == w.base
    assert w.contract["created_epoch"] != w.base["created_epoch"]
    assert w.contract["delete_by_epoch"] == r._date(r.FINAL_HORIZON)
    assert w.contract["amendment_sha256"] == w.base["amendment_sha256"]
    assert w.contract["target_serving_endpoint_sha256"] == canonical_hash(w.target.openai_endpoint)
    assert w.contract["target_endpoint_sha256"] != w.contract["target_serving_endpoint_sha256"]
    for key in ("preregistration_content_sha256", "oom_trigger", "request_options", "selection", "schema_hashes"):
        assert w.contract[key] == w.base[key]


@pytest.mark.parametrize("field", ["input_hashes", "schema_hashes", "request_options", "n", "sample_index", "selection", "delete_by_epoch", "target_account_sha256"])
def test_derived_contract_rejects_drift(world, field):
    value = deepcopy(world.contract)
    value[field] = value["primary_account_sha256"] if field == "target_account_sha256" else "changed"
    value.pop("contract_sha256")
    value["contract_sha256"] = canonical_hash(value)
    with pytest.raises(ValueError): r.validate_contract(value)


def test_a_extract_cannot_be_duplicated_and_primary_cannot_be_target(world):
    with pytest.raises(ValueError): r._cid("a-extract", 1)
    with pytest.raises(ValueError): r.amendment_path("a-extract", root=world.root)
    with pytest.raises(ValueError): r._settings(world.target, world.primary, world.value)


def test_earliest_exact_primary_oom_before_admission(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "_committed", lambda root, name: (root / name).read_bytes())
    value = {"primary": {"account_sha256": "a" * 64}, "original_preregistration_sha256": "b" * 64,
             "input_hashes": {"a-code": {"train.jsonl": "c" * 64}}}
    for epoch, finished in ((1, 400), (2, 300)):
        cid = r.train.candidate_id("a-code", epoch)
        folder = tmp_path / "evidence/round3/training" / cid
        intent = {"task": "T83", "pack": "a-code", "candidate_id": cid, "account_sha256": "a" * 64,
            "preregistration_sha256": "b" * 64, "input_hashes": value["input_hashes"]["a-code"],
            "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3},
            "training_file": "file-train", "validation_file": "file-val", "suffix": cid}
        response = {"id": "ftjob-" + cid, "model": "gpt-oss-20b-11", "created_at": 100,
                    **{k: intent[k] for k in ("training_file", "validation_file", "suffix")}}
        r.train.save(folder / "intent.json", intent)
        r.train.save(folder / "submit.json", {**intent, "response": response})
        r.train.save(folder / "status.json", {**response, "status": "failed", "finished_at": finished,
            "hyperparameters": {**intent["hyperparameters"], "batch_size": 32}, "error": {"message": "Out Of Memory"}})
    assert r._trigger("a-code", value, root=tmp_path, before=350)["candidate_id"] == "a-code-e2-lr03"
    with pytest.raises(ValueError, match="no committed original terminal OOM"):
        r._trigger("a-code", value, root=tmp_path, before=250)
    path = tmp_path / "evidence/round3/training/a-code-e1-lr03/submit.json"
    admission = r.train.read(path); admission["account_sha256"] = "z" * 64; r.train.save(path, admission)
    with pytest.raises(ValueError, match="exact primary OOM"): r._trigger("a-code", value, root=tmp_path)


def test_higher_epochs_need_verified_lower_admissions_across_eligible_packs(world, monkeypatch):
    w = world; checked = []
    def trigger(pack, *args, **kwargs):
        if pack == "b-extract": raise ValueError("This pack has no committed original terminal OOM")
        return w.trigger
    monkeypatch.setattr(r, "_trigger", trigger)
    monkeypatch.setattr(r, "checked_admission", lambda primary, target, cid, **kwargs: checked.append(cid))
    for pack in ("a-code", "b-code"):
        r.train.save(r._base(w.root) / "training" / r._cid(pack, 1) / "submit.json", {})
    r._epoch_order(w.primary, w.target, 2, w.value, root=w.root)
    assert checked == [r._cid("a-code", 1), r._cid("b-code", 1)]
    with pytest.raises(ValueError, match="lower epochs"): r._epoch_order(w.primary, w.target, 3, w.value, root=w.root)


def test_admission_requires_live_fresh_guard_and_window(world, monkeypatch):
    w = world; now = [r._date(w.value["created_at"]) + 100]
    monkeypatch.setattr(r.time, "time", lambda: now[0])
    monkeypatch.setattr(r, "_unchanged", lambda *args, **kwargs: None)
    monkeypatch.setattr(r, "_alive", lambda root: False)
    path = r._guard_paths(w.root)[0] / "state.json"
    row = {"status": "guarding", "amendment_sha256": r.hash_file(r.amendment_path(root=w.root)), "heartbeat_epoch": now[0]}
    r.train.save(path, row)
    with pytest.raises(ValueError): r.guard_ready(w.value, root=w.root)
    monkeypatch.setattr(r, "_alive", lambda root: True)
    r.guard_ready(w.value, root=w.root)
    now[0] += 121
    with pytest.raises(ValueError): r.guard_ready(w.value, root=w.root)
    now[0] = r._date(w.value["delete_by"]) - r.MARGIN
    row["heartbeat_epoch"] = now[0]; r.train.save(path, row)
    with pytest.raises(ValueError): r.guard_ready(w.value, root=w.root)


@pytest.fixture
def collection(world, monkeypatch):
    w = world; calls, pulses, admissions, states, budgets = [], [], {}, {}, []
    ticks = [r._date(w.value["delete_by"]) - 100]
    w.value["expected_candidate_ids"] = [r._cid("a-code", e) for e in (1, 2)]
    for cid in w.value["expected_candidate_ids"]:
        admissions[cid] = {"attempt_id": cid, "response": {"id": "ftjob-" + cid, "created_at": 100,
            "model": "gpt-oss-20b-11", "training_file": "file-train", "validation_file": "file-val", "suffix": cid}}
        states[cid] = "running"
        r.train.save(r._base(w.root) / "training" / cid / "submit.json", admissions[cid])
    class Client:
        def with_options(self, **options):
            assert options["max_retries"] == 0 and 0 < options["timeout"] <= 30
            budgets.append(options["timeout"])
            return self
    def get(settings, jid, client=None):
        cid = jid.removeprefix("ftjob-"); calls.append(("GET", cid))
        return {**admissions[cid]["response"], "status": states[cid]}
    def cancel(settings, jid, client=None):
        cid = jid.removeprefix("ftjob-"); calls.append(("POST", cid))
        assert (r._guard_paths(w.root)[1] / "cancel" / (cid + ".json")).is_file()
        return {**admissions[cid]["response"], "status": "cancelling"}
    monkeypatch.setattr(r.time, "time", lambda: ticks[0])
    monkeypatch.setattr(r.time, "sleep", lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    monkeypatch.setattr(r.train, "client_for", lambda settings: nullcontext(Client()))
    monkeypatch.setattr(r, "_unchanged", lambda *args, **kwargs: None)
    monkeypatch.setattr(r, "checked_admission", lambda primary, target, cid, **kwargs: admissions[cid])
    monkeypatch.setattr(r.terminal_collection, "collect_existing", lambda *args, **kwargs: None)
    monkeypatch.setattr(r.terminal_collection, "collect_terminal", lambda *args, **kwargs: None)
    monkeypatch.setattr(r.jobs, "get_job", get); monkeypatch.setattr(r.jobs, "cancel_job", cancel)
    return SimpleNamespace(w=w, ticks=ticks, calls=calls, pulses=pulses, admissions=admissions,
                           states=states, budgets=budgets, get=get, cancel=cancel)


def collect(c):
    return r.collect(c.w.primary, c.w.target, root=c.w.root, amendment=c.w.value, cancel_due=True,
        deadline_epoch=r._date(c.w.value["delete_by"]), pulse=lambda: c.pulses.append(c.ticks[0]))


def test_one_get_failure_does_not_starve_later_expiry(collection, monkeypatch):
    c = collection; first, second = c.w.value["expected_candidate_ids"]
    def get(settings, jid, client=None):
        if jid == c.admissions[first]["response"]["id"]: raise TimeoutError("private detail")
        return c.get(settings, jid, client)
    monkeypatch.setattr(r.jobs, "get_job", get)
    result = collect(c)
    assert result[first] == "error:TimeoutError"
    assert ("POST", second) in c.calls and c.pulses
    assert "private detail" not in str(result)


def test_cancel_unknown_outcome_never_replayed_and_budget_is_fresh(collection, monkeypatch):
    c = collection; first = c.w.value["expected_candidate_ids"][0]
    c.w.value["expected_candidate_ids"] = [first]
    def get(settings, jid, client=None):
        c.ticks[0] = r._date(c.w.value["delete_by"]) - 2
        return c.get(settings, jid, client)
    def cancel(settings, jid, client=None):
        c.cancel(settings, jid, client)
        raise TimeoutError("lost response")
    monkeypatch.setattr(r.jobs, "get_job", get); monkeypatch.setattr(r.jobs, "cancel_job", cancel)
    collect(c); collect(c)
    assert c.calls.count(("POST", first)) == 1 and 2 in c.budgets


def test_expired_collection_has_no_cloud_call(collection):
    c = collection; c.ticks[0] = r._date(c.w.value["delete_by"])
    assert collect(c) == {} and not c.calls


def test_terminal_receipt_failure_is_not_reported_complete(collection, monkeypatch):
    c = collection; first, second = c.w.value["expected_candidate_ids"]
    c.states[first] = "succeeded"
    monkeypatch.setattr(r.terminal_collection, "collect_terminal", lambda *args, **kwargs: (_ for _ in ()).throw(ValueError("bad telemetry")))
    result = collect(c)
    assert result[first] == "terminal_collection_error:ValueError"
    assert ("POST", second) in c.calls


def test_guard_relaunch_never_renews_final_horizon(world, monkeypatch):
    w = world; ticks = [r._date(w.value["created_at"]) + 100]
    monkeypatch.setattr(r.time, "time", lambda: ticks[0])
    monkeypatch.setattr(r.time, "sleep", lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    monkeypatch.setattr(r, "_lock", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(r, "_unchanged", lambda *args, **kwargs: None)
    monkeypatch.setattr(r, "collect", lambda *args, **kwargs: {})
    first = r.guard(w.primary, w.target, root=w.root, seconds=30)
    second = r.guard(w.primary, w.target, root=w.root, seconds=30)
    assert first["status"] == second["status"] == "slice_complete"
    assert first["delete_by"] == second["delete_by"] == r.FINAL_HORIZON
    with pytest.raises(ValueError): r.guard(w.primary, w.target, root=w.root, seconds=24 * 3600)


def test_runner_discovers_later_oom_pack_in_epoch_order(world, monkeypatch):
    w = world; ticks = [r._date(w.value["created_at"]) + 100]; calls = []; admitted = set()
    beginning = ticks[0]
    monkeypatch.setattr(r.time, "time", lambda: ticks[0])
    monkeypatch.setattr(r.time, "sleep", lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    monkeypatch.setattr(r, "_lock", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(r, "_unchanged", lambda *args, **kwargs: None)
    monkeypatch.setattr(r, "guard_ready", lambda *args, **kwargs: None)
    monkeypatch.setattr(r, "_checked_upload", lambda *args, **kwargs: {})
    def trigger(pack, *args, **kwargs):
        if pack != "a-code" and ticks[0] == beginning:
            raise ValueError("This pack has no committed original terminal OOM")
        return w.trigger
    def upload(primary, target, pack, **kwargs):
        for split in ("train", "val"):
            r.train.save(r._base(w.root) / "uploads" / pack / (split + ".json"), {})
    def submit(primary, target, pack, epoch, **kwargs):
        cid = r._cid(pack, epoch)
        if cid not in admitted:
            calls.append((pack, epoch)); admitted.add(cid)
            r.train.save(r._base(w.root) / "training" / cid / "submit.json", {})
    monkeypatch.setattr(r, "_trigger", trigger); monkeypatch.setattr(r, "upload", upload); monkeypatch.setattr(r, "submit", submit)
    result = r.run(w.primary, w.target, root=w.root, seconds=60)
    assert result["status"] == "all_admitted"
    assert calls[:3] == [("a-code", e) for e in (1, 2, 3)]
    assert calls[3:] == [(pack, e) for e in (1, 2, 3) for pack in ("b-extract", "b-code")]
    r.run(w.primary, w.target, root=w.root, seconds=30)
    assert len(calls) == 9


def test_supplied_trigger_is_checked_against_primary_before_admission(world, monkeypatch):
    w = world; cutoffs = []
    def trigger(pack, value, **kwargs):
        cutoffs.append(kwargs["before"])
        return deepcopy(w.trigger)
    monkeypatch.setattr(r, "_trigger", trigger)
    first = r._base(w.root) / "training" / r._cid("a-code", 1) / "submit.json"
    r.train.save(first, {"account_sha256": w.value["target"]["account_sha256"],
        "resource_amendment_sha256": r.hash_file(r.amendment_path(root=w.root)), "response": {"created_at": 1000}})
    assert r.load_contract("a-code", root=w.root, oom_trigger=w.trigger)["oom_trigger"] == w.trigger
    assert cutoffs == [1000]
    forged = {**w.trigger, "job_id": "ftjob-foreign"}
    with pytest.raises(ValueError, match="exact primary"):
        r.load_contract("a-code", root=w.root, oom_trigger=forged)


def test_prepare_resume_never_generates_a_new_window(world, monkeypatch):
    w = world
    r.amendment_path(root=w.root).unlink()
    spec, old, _ = q79_setup()
    for name in r.ADMISSION_SOURCES:
        path = w.root / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text(name)
    r.train.save(w.root / r.q79.AMENDMENT, old)
    monkeypatch.setattr(r.train, "enabled", lambda root: None)
    monkeypatch.setattr(r.train, "preregistration", lambda: (spec, {"preregistration_sha256": "a" * 64}))
    monkeypatch.setattr(r.train, "committed_bytes", lambda path: "1" * 40)
    monkeypatch.setattr(r, "_committed", lambda root, name: (root / name).read_bytes())
    monkeypatch.setattr(r.train, "stamp", lambda: "2026-12-13T20:00:00+00:00")
    first = r.prepare(w.primary, w.target, root=w.root)
    before = r.amendment_path(root=w.root).read_bytes()
    monkeypatch.setattr(r.train, "stamp", lambda: (_ for _ in ()).throw(AssertionError("must preserve timestamp")))
    assert r.prepare(w.primary, w.target, root=w.root) == first
    assert r.amendment_path(root=w.root).read_bytes() == before


def test_post_horizon_drain_is_get_only(collection):
    c = collection; c.ticks[0] = r._date(c.w.value["delete_by"]) + 10
    result = r.collect(c.w.primary, c.w.target, root=c.w.root, amendment=c.w.value, cancel_due=True,
        deadline_epoch=r._date(c.w.value["delete_by"]) + r.RECEIPT_DRAIN_SECONDS)
    assert result and all(method == "GET" for method, _ in c.calls)
    assert r.CANCEL_MARGIN >= 1800 and r.MARGIN > r.CANCEL_MARGIN


def test_recorded_admission_rechecks_exact_journal_and_lifecycle(world):
    w = world; cid = r._cid("a-code", 1); value = w.value
    intent = {"task": "T83", "attempt_id": cid, "candidate_id": cid, "pack": "a-code",
        "original_candidate_id": "a-code-e1-lr03", "account_sha256": value["target"]["account_sha256"],
        "target_endpoint_sha256": value["target"]["endpoint_sha256"], "model": "gpt-oss-20b", "training_type": "global",
        "original_preregistration_sha256": value["original_preregistration_sha256"],
        "amendment_sha256": value["q79_amendment_sha256"], "input_hashes": value["input_hashes"]["a-code"],
        "source_hashes": value["source_hashes"], "source_commits": value["source_commits"],
        "created_at": value["created_at"], "created_epoch": r._date(value["created_at"]),
        "delete_by": value["delete_by"], "delete_by_epoch": r._date(value["delete_by"]),
        "resource_amendment_sha256": r.hash_file(r.amendment_path(root=w.root)),
        "hyperparameters": {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": .3},
        "training_file": "file-train", "validation_file": "file-val", "suffix": "fsi-fixture"}
    response = {"id": "ftjob-fixture", "created_at": int(intent["created_epoch"]), "model": "gpt-oss-20b-11",
                **{k: intent[k] for k in ("training_file", "validation_file", "suffix")}}
    journal = {"status": "recorded", "response": response, "contract": {
        "api_version": r.jobs.API_VERSION, "endpoint_sha256": value["target"]["endpoint_sha256"],
        "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b",
        **{k: intent[k] for k in ("training_file", "validation_file", "suffix")},
        "method": {"type": "supervised", "supervised": {"hyperparameters": intent["hyperparameters"]}}}}
    public, local = r._base(w.root) / "training" / cid, r._base(w.root, False) / "training" / cid
    def save(row, journal_value=journal):
        r.train.save(public / "intent.json", row); r.train.save(public / "submit.json", {**row, "response": response})
        r.train.save(local / "job.json", journal_value)
    save(intent)
    assert r.checked_admission(w.primary, w.target, cid, root=w.root)["response"] == response
    for key in ("account_sha256", "resource_amendment_sha256", "created_epoch", "source_commits", "input_hashes"):
        save({**intent, key: "changed"})
        with pytest.raises(ValueError): r.checked_admission(w.primary, w.target, cid, root=w.root)
    save(intent, {**journal, "status": "pending"})
    with pytest.raises(ValueError): r.checked_admission(w.primary, w.target, cid, root=w.root)


def test_replay_repairs_local_receipts_without_cloud_post(world, monkeypatch):
    w = world; cid = r._cid("a-code", 1); calls = []
    admission = {"response": {"id": "ftjob-existing"}}
    r.train.save(r._base(w.root) / "training" / cid / "submit.json", admission)
    monkeypatch.setattr(r, "checked_admission", lambda *args, **kwargs: admission)
    monkeypatch.setattr(r.train, "checked_admission", lambda *args: {"estimated_training_usd": 2})
    monkeypatch.setattr(r.train, "register", lambda *args: calls.append(("register", args)))
    monkeypatch.setattr(r.ledger, "spend", lambda *args: calls.append(("spend", args)))
    monkeypatch.setattr(r.train, "client_for", lambda *args: (_ for _ in ()).throw(AssertionError("no cloud")))
    assert r.submit(w.primary, w.target, "a-code", 1, root=w.root) == admission["response"]
    assert [kind for kind, _ in calls] == ["register", "spend"]
