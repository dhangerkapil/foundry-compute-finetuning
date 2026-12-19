"""T83 host admission, ownership, bounded cleanup and capture liveness, offline."""
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.config import Settings
from labs.round3 import host as h

CID = "a-extract-e1-lr03"


def config():
    return Settings(project_endpoint="https://project.example/api/projects/demo",
        openai_endpoint="https://account.example/openai/v1", subscription_id="subscription-fixture",
        tenant_id="tenant-fixture", resource_group="resource-group-fixture", account_name="account-fixture",
        project_name="project-fixture", location="eastus2", azure_config_dir="settings-must-not-replace-profile")


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "ROOT", tmp_path)
    monkeypatch.setattr(h, "LOCAL", tmp_path / "outputs/round3/hosting")
    monkeypatch.setattr(h, "PUBLIC", tmp_path / "evidence/round3/hosting")
    monkeypatch.setattr(h, "enabled", lambda *args: None)
    monkeypatch.setattr(h, "resource_lock", lambda name="resources.lock": nullcontext())
    ticks, calls, resources = [10000.], [], {}
    monkeypatch.setattr(h.time, "time", lambda: ticks[0])
    monkeypatch.setattr(h.time, "monotonic", lambda: ticks[0])
    lineage = {"model": "gpt-oss-20b-11.ft-fixture-fsi-r3-a-extract-e1-lr03-83a1",
               "job_id": "ftjob-fixture", "preregistration_sha256": "a" * 64,
               "training_bindings": {name: "b" * 64 for name in
                                     ("intent.json", "submit.json", "status.json", "summary.json")}}
    monkeypatch.setattr(h, "checked_model", lambda *args: deepcopy(lineage))
    settings = config()

    def get(settings, name, **kwargs):
        assert settings.azure_config_dir == ""
        calls.append(("GET", name))
        if name not in resources:
            raise h.deploy.ArmError("fixture absent", not_found=True)
        return deepcopy(resources[name])

    def request(settings, method, path, *, body=None, **kwargs):
        assert settings.azure_config_dir == ""
        name = path.rsplit("/", 1)[-1]
        calls.append((method, name))
        if method == "PUT":
            local, public = h.paths(CID)
            intent, state = h.read(public / "intent.json"), h.read(local / "state.json")
            assert state["put_dispatched"] and state["intent_sha256"] == h.canonical_hash(intent)
            registry = h.read_registry(tmp_path / "evidence/RESOURCES.md")
            assert len(registry) == 1 and registry[0].owner_task == "T83"
            assert "T83 validation hosting" in (tmp_path / "evidence/SPEND.md").read_text()
            resources[name] = {"name": name, "id": path, **deepcopy(body),
                               "systemData": {"createdAt": h.date(ticks[0])}}
            resources[name]["properties"].update(provisioningState="Succeeded", rateLimits=[
                {"key": "request", "renewalPeriod": 60, "count": 100},
                {"key": "token", "renewalPeriod": 60, "count": 100000}])
        elif method == "DELETE":
            resources.pop(name, None)
        else:
            raise AssertionError(method)
        return deepcopy(resources.get(name, {}))

    monkeypatch.setattr(h.deploy, "get_deployment", get)
    monkeypatch.setattr(h.deploy, "arm_request", request)
    def sleep(seconds):
        ticks[0] += seconds
    return SimpleNamespace(settings=settings, ticks=ticks, calls=calls, resources=resources,
                           lineage=lineage, sleep=sleep, tmp_path=tmp_path)


def run(world, sleep=None):
    # Skip simulated time in large slices for full-lifetime tests. A supplied
    # callback uses the normal clock so readiness and stop boundaries stay exact.
    fast_sleep = lambda seconds: world.sleep(max(seconds, 900))
    return h.run(world.settings, CID, sleep=sleep or fast_sleep)


def stop_on_ready(world, callback=None):
    def stop(seconds):
        if callback:
            callback()
        h.save(h.paths(CID)[0] / "stop.json", {"task": "T83"})
        world.sleep(seconds)
    return stop


def test_bound_one_put_confirmed_delete_and_accounting(world):
    result = run(world)
    assert result["status"] == "deleted" and not world.resources
    assert result["delete_by_epoch"] == 24400
    assert [method for method, _ in world.calls].count("PUT") == 1
    assert [method for method, _ in world.calls].count("DELETE") == 1
    public = h.paths(CID)[1]
    assert h.read(public / "state.json")["status"] == "deleted"
    row, = h.read_registry(world.tmp_path / "evidence/RESOURCES.md")
    assert row.owner_task == "T83" and row.status == "deleted"
    spend = (world.tmp_path / "evidence/SPEND.md").read_text()
    assert spend.count("<!-- T83 validation hosting ") == 2
    assert "unused estimate is released" in spend and "not an invoice" in spend
    with pytest.raises(ValueError, match="closed.*recreated"):
        run(world)
    assert [method for method, _ in world.calls].count("PUT") == 1


def test_stop_cleans_up_and_does_not_reuse_name(world):
    result = run(world, stop_on_ready(world))
    assert result["status"] == "deleted" and world.ticks[0] == 10020
    assert result["delete_by_epoch"] == 24400


def test_accounting_uses_shared_spend_lock_separately_from_registry(world, monkeypatch):
    held, events, writes = [], [], []
    @contextmanager
    def locked(name="resources.lock"):
        assert not held, "Registry and spend locks must never be nested"
        held.append(name)
        events.append(("enter", name))
        try:
            yield
        finally:
            events.append(("exit", name))
            held.pop()
    monkeypatch.setattr(h, "resource_lock", locked)
    original = Path.write_bytes
    def guarded_write(path, content):
        if path.name in {"SPEND.md", "RESOURCES.md"}:
            expected = "spend.lock" if path.name == "SPEND.md" else "resources.lock"
            assert held == [expected]
            writes.append(path.name)
        return original(path, content)
    monkeypatch.setattr(Path, "write_bytes", guarded_write)
    assert run(world, stop_on_ready(world))["status"] == "deleted"
    assert writes.count("SPEND.md") == 2
    assert writes.count("RESOURCES.md") >= 2
    assert events == [(action, name) for _ in range(2)
                      for name in ("resources.lock", "spend.lock") for action in ("enter", "exit")]


def test_preexisting_foreign_name_never_adopted_or_deleted(world):
    world.resources[h.name_for(CID)] = {"foreign": True}
    with pytest.raises(ValueError, match="already exists"):
        run(world)
    assert all(method == "GET" for method, _ in world.calls)
    assert not h.paths(CID)[1].exists()


@pytest.mark.parametrize("field", ["model", "format", "created", "tag", "owner", "account", "capacity"])
def test_changed_incarnation_never_deleted(world, field):
    def change():
        value = world.resources[h.name_for(CID)]
        if field == "model": value["properties"]["model"]["name"] = "foreign"
        elif field == "format": value["properties"]["model"]["format"] = "foreign"
        elif field == "created": value["systemData"]["createdAt"] = h.date(world.ticks[0] + 1)
        elif field == "tag": value["tags"][h.TAG] = "foreign"
        elif field == "owner": value["tags"]["owner-task"] = "other"
        elif field == "account": value["id"] = "/foreign/account/deployments/" + h.name_for(CID)
        else: value["sku"]["capacity"] = 1
    with pytest.raises(ValueError, match="exact T83"):
        run(world, stop_on_ready(world, change))
    assert not any(method == "DELETE" for method, _ in world.calls)
    assert h.read(h.paths(CID)[1] / "state.json")["status"] == "cleanup_unconfirmed"
    assert h.read_registry(world.tmp_path / "evidence/RESOURCES.md")[0].status == "active"


def test_uncertain_put_never_replays_and_expiry_never_renews(world, monkeypatch):
    original = h.deploy.arm_request
    def uncertain(settings, method, path, **kwargs):
        if method == "PUT":
            world.calls.append(("PUT", path.rsplit("/", 1)[-1]))
            raise TimeoutError("fixture ambiguous dispatch")
        return original(settings, method, path, **kwargs)
    monkeypatch.setattr(h.deploy, "arm_request", uncertain)
    with pytest.raises(TimeoutError, match="fifteen-minute"):
        run(world)
    result = h.read(h.paths(CID)[1] / "state.json")
    assert result["status"] == "needs_reconciliation"
    original_intent = (h.paths(CID)[1] / "intent.json").read_bytes()
    world.ticks[0] = result["delete_by_epoch"]
    with pytest.raises(ValueError, match="expired"):
        run(world)
    assert (h.paths(CID)[1] / "intent.json").read_bytes() == original_intent
    assert [method for method, _ in world.calls].count("PUT") == 1
    assert h.read_registry(world.tmp_path / "evidence/RESOURCES.md")[0].status == "active"


def test_transient_get_during_cleanup_does_not_infer_absence(world, monkeypatch):
    def fail_get():
        def failure(*args, **kwargs):
            raise h.deploy.ArmError("fixture throttled", error_code="TooManyRequests")
        monkeypatch.setattr(h.deploy, "get_deployment", failure)
    with pytest.raises(h.deploy.ArmError):
        run(world, stop_on_ready(world, fail_get))
    state = h.read(h.paths(CID)[1] / "state.json")
    assert state["status"] == "cleanup_unconfirmed" and "absent_at" not in state
    assert not any(method == "DELETE" for method, _ in world.calls)
    assert "settled" not in (world.tmp_path / "evidence/SPEND.md").read_text()


def test_delete_error_requires_successful_absence_confirmation(world, monkeypatch):
    original = h.deploy.arm_request
    def uncertain(settings, method, path, **kwargs):
        value = original(settings, method, path, **kwargs)
        if method == "DELETE":
            raise TimeoutError("fixture lost response after deletion")
        return value
    monkeypatch.setattr(h.deploy, "arm_request", uncertain)
    result = run(world, stop_on_ready(world))
    assert result["status"] == "deleted" and result["delete_error_type"] == "TimeoutError"


def test_ready_identity_uses_live_pinned_incarnation_and_no_public_polling(world):
    observed = []
    def check():
        public = h.paths(CID)[1]
        assert sorted(p.name for p in public.iterdir()) == ["intent.json"]
        identity = h.identity(world.settings, CID)
        assert identity["deployment"] == h.name_for(CID)
        assert identity["model"]["name"] == world.lineage["model"]
        assert identity["created_at"] == h.date(10000.)
        assert identity["sku"] == {"name": "GlobalStandard", "capacity": 100}
        assert len(identity["rate_limits"]) == 2
        assert set(identity) == {"deployment", "model", "created_at", "sku", "account_sha256",
                                 "endpoint_sha256", "tenant_sha256", "rate_limits"}
        observed.append(identity)
    run(world, stop_on_ready(world, check))
    assert len(observed) == 1
    with pytest.raises(ValueError, match="stopped, stale, unready"):
        h.identity(world.settings, CID)


@pytest.mark.parametrize("change", ["stale", "stop", "margin", "lineage"])
def test_dispatch_requires_living_owner_and_frozen_training(world, change):
    def check():
        local, _ = h.paths(CID)
        if change == "stale": world.ticks[0] += 91
        elif change == "margin": world.ticks[0] = 24400 - h.CLEANUP_MARGIN - 150
        elif change == "stop": h.save(local / "stop.json", {})
        else: world.lineage["model"] += "changed"
        with pytest.raises(ValueError):
            h.identity(world.settings, CID)
    run(world, stop_on_ready(world, check))


def test_stop_before_intent_forbids_all_cloud_calls(world):
    h.save(h.paths(CID)[0] / "stop.json", {})
    with pytest.raises(ValueError, match="Stop marker"):
        run(world)
    assert world.calls == []


def test_same_candidate_has_one_lifecycle_owner(world):
    with h.lock(CID):
        with pytest.raises(OSError):
            run(world)
    assert world.calls == []


def test_process_lock_detects_owner_death_without_waiting_for_heartbeat(world):
    assert not h.owner_alive(CID)
    with h.lock(CID):
        assert h.owner_alive(CID)
    assert not h.owner_alive(CID)


@pytest.mark.parametrize("cid", ["../a-extract-e1-lr03", "a-extract-e4-lr03", "a-extract-e1-lr01", "base"])
def test_only_frozen_candidate_names(cid):
    with pytest.raises(ValueError):
        h.paths(cid)


def test_generic_arm_keeps_inherited_azure_profile(world, monkeypatch):
    monkeypatch.setenv("AZURE_CONFIG_DIR", "mapped-inherited-profile")
    run(world, stop_on_ready(world))
    import os
    assert os.environ["AZURE_CONFIG_DIR"] == "mapped-inherited-profile"
    assert world.settings.azure_config_dir == "settings-must-not-replace-profile"


def test_four_hour_lifetime_keeps_five_minute_cleanup_margin_and_reports_used_time(world):
    assert h.LIFETIME == 14400 and h.CLEANUP_MARGIN == 300
    def check():
        ready = h.read(h.paths(CID)[0] / "ready.json")
        assert ready["timing"] == {"lifetime_seconds": 14400, "elapsed_seconds": 0.,
            "provisioning_seconds": 0., "ready_elapsed_seconds": 0.,
            "capture_remaining_seconds": 14100., "cleanup_margin_seconds": 300}
    result = run(world, stop_on_ready(world, check))
    assert result["timing"]["elapsed_seconds"] == 20
    assert result["timing"]["capture_remaining_seconds"] == 14080


def test_provisioning_cannot_consume_whole_capture_window(world, monkeypatch):
    original = h.deploy.get_deployment
    def provisioning(settings, name, **kwargs):
        value = original(settings, name, **kwargs)
        value["properties"]["provisioningState"] = "Creating"
        return value
    monkeypatch.setattr(h.deploy, "get_deployment", provisioning)
    with pytest.raises(TimeoutError, match="fifteen-minute"):
        run(world)
    state = h.read(h.paths(CID)[1] / "state.json")
    assert state["status"] == "deleted" and state["timing"]["elapsed_seconds"] == 900
    assert state["timing"]["provisioning_seconds"] is None
    assert state["delete_by_epoch"] == 24400


def test_preflight_matches_exact_quota_pacer_reservations(tmp_path, monkeypatch):
    from labs.round2 import infer
    monkeypatch.setattr(infer, "enabled", lambda: None)
    limits = [{"key": "request", "count": 100, "renewalPeriod": 60},
              {"key": "token", "count": 200000, "renewalPeriod": 60},
              {"key": "token", "count": 100000, "renewalPeriod": 60}]
    options = {"max_completion_tokens": 8192}
    records = [{"messages": [{"role": "user", "content": text}]} for text in
               ("Brief request", "Unicode \u00a3\u20ac\u4e00" * 500, "Table row " * 3000)]
    forecast = h.pacing_preflight(records, limits, options=options, samples=2)
    ticks = [10000.]
    pacer = infer.QuotaPacer(limits, tmp_path / "pacing.json", clock=lambda: ticks[0],
                             sleep=lambda seconds: ticks.__setitem__(0, ticks[0] + seconds))
    reserved = [pacer.acquire({"messages": row["messages"], "options": options})
                for _ in range(2) for row in records]
    assert forecast["pacing_seconds"] == pytest.approx(sum(row["spacing_seconds"] for row in reserved))
    assert forecast["reserved_tokens_per_sample"] * 2 == sum(row["estimated_tokens"] for row in reserved)
    assert forecast["rates_per_second"] == pacer.rates
    assert forecast["latency_margin_seconds"] == max(600., .2 * forecast["pacing_seconds"])
    assert forecast["fits_remaining_window"] is None


def test_slow_ready_get_cannot_cross_admission_deadline(world, monkeypatch):
    original = h.deploy.get_deployment
    def slow_ready(settings, name, **kwargs):
        value = original(settings, name, **kwargs)
        if world.ticks[0] == 10000:
            world.sleep(h.READINESS_TIMEOUT + 1)
        return value
    monkeypatch.setattr(h.deploy, "get_deployment", slow_ready)
    with pytest.raises(TimeoutError, match="fifteen-minute"):
        run(world)
    local, public = h.paths(CID)
    state = h.read(public / "state.json")
    assert state["status"] == "deleted" and not world.resources
    assert state.get("first_ready_epoch") is None
    assert not (local / "ready.json").exists()


def test_preflight_two_samples_need_four_hours_and_sample_remaining_is_checked():
    limits = [{"key": "request", "count": 100, "renewalPeriod": 60},
              {"key": "token", "count": 100000, "renewalPeriod": 60}]
    records = [{"messages": [{"role": "user", "content": "packet " * 3000}],
                "request_options": {"max_completion_tokens": 8192}} for _ in range(300)]
    old = h.pacing_preflight(records, limits, available_seconds=7200 - h.CLEANUP_MARGIN)
    new = h.pacing_preflight(records, limits, available_seconds=h.LIFETIME - h.CLEANUP_MARGIN)
    assert old["fits_remaining_window"] is False and new["fits_remaining_window"] is True
    remaining = h.pacing_preflight(records, limits, samples=1, available_seconds=100)
    assert remaining["fits_remaining_window"] is False
    assert new["requests"] == 600 and remaining["requests"] == 300


@pytest.mark.parametrize("limits", [[], [{"key": "request", "count": 1, "renewalPeriod": 60}],
    [{"key": "request", "count": 0, "renewalPeriod": 60}, {"key": "token", "count": 100, "renewalPeriod": 60}]])
def test_preflight_refuses_missing_or_invalid_quota(limits):
    with pytest.raises(ValueError):
        h.pacing_preflight([{"messages": [{"role": "user", "content": "case"}]}], limits,
                          options={"max_completion_tokens": 8192})


def test_checked_model_requires_successful_exact_training_lineage(tmp_path, monkeypatch):
    monkeypatch.setattr(h.train, "PUBLIC", tmp_path / "evidence/round3")
    folder = h.train.PUBLIC / "training" / CID
    hp = {"n_epochs": 1, "learning_rate_multiplier": .3}
    suffix = "fsi-r3-a-extract-e1-lr03-83a1"
    original = {"id": "ftjob-fixture", "model": "gpt-oss-20b-11", "created_at": 9000,
                "training_file": "file-training", "validation_file": "file-validation", "suffix": suffix}
    model = "gpt-oss-20b-11.ft-fixture-" + suffix
    admission = {"pack": "a-extract", "response": original, "hyperparameters": hp,
                 "suffix": suffix, "preregistration_sha256": "a" * 64}
    monkeypatch.setattr(h.train, "checked_admission", lambda *args: deepcopy(admission))
    h.save(folder / "intent.json", {})
    h.save(folder / "submit.json", admission)
    status = {**original, "status": "succeeded", "fine_tuned_model": model}
    summary = {"task": "T83", "candidate_id": CID, "job_id": original["id"], "status": "succeeded",
               "model": original["model"], "fine_tuned_model": model,
               "requested_hyperparameters": hp, "preregistration_sha256": "a" * 64}
    h.save(folder / "status.json", status)
    h.save(folder / "summary.json", summary)
    result = h.checked_model(config(), CID)
    assert result["model"] == model and len(result["training_bindings"]) == 4
    h.save(folder / "summary.json", {**summary, "fine_tuned_model": "other"})
    with pytest.raises(ValueError, match="checked successful"):
        h.checked_model(config(), CID)
    h.save(folder / "summary.json", summary)
    h.save(folder / "status.json", {**status, "training_file": "file-foreign"})
    with pytest.raises(ValueError, match="checked successful"):
        h.checked_model(config(), CID)


def test_recovery_names_paths_and_checked_model_use_explicit_adapter(tmp_path, monkeypatch):
    cid = CID + "-bs1-r1"
    monkeypatch.setattr(h, "ROOT", tmp_path)
    lineage = {"candidate_id": cid, "original_candidate_id": CID, "batch_size": 1,
               "amendment_sha256": "a" * 64, "recovery_contract_sha256": "b" * 64}
    seen = []
    def checked(candidate_id, *, root, settings):
        seen.append((candidate_id, root, settings))
        return {"lineage": deepcopy(lineage)}
    monkeypatch.setattr(h.candidate_lineage, "checked_training", checked)
    monkeypatch.setattr(h.train, "checked_admission", lambda *args: pytest.fail("recovery entered original admission"))
    settings = config()
    assert h.candidate(cid) == ("a-extract", 1)
    assert h.name_for(cid) == "fsi-r3-a-extract-e1-bs1-83v1"
    local, public = h.paths(cid)
    assert public == tmp_path / "evidence/round3/recovery/bs1-r1/hosting" / cid
    assert local == tmp_path / "outputs/round3/recovery/bs1-r1/hosting" / cid
    assert h.checked_model(settings, cid) == lineage
    assert seen == [(cid, tmp_path, settings)]


def test_recovery_host_keeps_bound_put_cleanup_and_full_lineage(world, monkeypatch):
    # Reuse the actual lifecycle fixture with its candidate changed, so the
    # same PUT intent, owner lock, expiry and confirmed cleanup assertions run.
    cid = CID + "-bs1-r1"
    monkeypatch.setitem(globals(), "CID", cid)
    world.lineage.update(candidate_id=cid, original_candidate_id=cid.removesuffix("-bs1-r1"),
        batch_size=1, amendment_sha256="d" * 64, recovery_contract_sha256="e" * 64,
        preregistration_commit="c" * 40)
    rechecks = []
    def recheck(candidate_id, previous, *, root, settings):
        assert candidate_id == cid and previous["batch_size"] == 1
        rechecks.append(candidate_id)
        return deepcopy(world.lineage)
    monkeypatch.setattr(h.candidate_lineage, "recheck_training", recheck)
    def observe():
        identity = h.identity(world.settings, cid)
        assert identity["deployment"] == h.name_for(cid)
    result = run(world, stop_on_ready(world, observe))
    assert result["status"] == "deleted" and not world.resources
    intent = h.read(h.paths(cid)[1] / "intent.json")
    assert intent["candidate_id"] == cid and intent["original_candidate_id"] == "a-extract-e1-lr03"
    assert intent["batch_size"] == 1 and intent["amendment_sha256"] == "d" * 64
    assert intent["recovery_contract_sha256"] == "e" * 64
    assert rechecks == [cid]
    assert [method for method, _ in world.calls].count("PUT") == 1
    assert [method for method, _ in world.calls].count("DELETE") == 1
    ledger = (world.tmp_path / "evidence/SPEND.md").read_text()
    assert f"round3/recovery/bs1-r1/hosting/{cid}/state.json" in ledger
    assert not (world.tmp_path / "evidence/round3/hosting" / cid).exists()
