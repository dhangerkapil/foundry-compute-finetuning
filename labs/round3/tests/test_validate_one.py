"""Offline lifecycle tests. No credential acquisition or cloud requests."""
from copy import deepcopy
import json
from pathlib import Path
import threading
from types import SimpleNamespace

import pytest

from fsi_ft.config import Settings
from labs.round3 import validate_one as v

CID = "a-extract-e1-lr03"


def test_capture_failure_retains_only_safe_repository_frame_locations(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    inside = root / "labs/round3/diagnostic_fixture.py"
    inside.parent.mkdir(parents=True)
    inside.write_text("def diagnostic_inner(*args, **kwargs):\n"
                      "    request = 'private-request-data'\n"
                      "    raise ValueError('private-exception-message')\n", encoding="utf-8")
    outside = tmp_path / "private-external.py"
    outside.write_text("def external_call(*args, **kwargs):\n"
                       "    diagnostic_inner(*args, **kwargs)\n", encoding="utf-8")
    namespace = {}
    for path in (inside, outside):
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), namespace)
    monkeypatch.setattr(v, "ROOT", root)
    monkeypatch.setattr(v, "unchanged", lambda *args: None)
    monkeypatch.setattr(v.capture, "capture", namespace["external_call"])
    messages = []
    connection = SimpleNamespace(send=messages.append, close=lambda: messages.append("closed"))
    v.capture_child(connection, None, CID, 0, 1, root, {})
    assert messages == [{"status": "failed", "phase": "sample0", "error_type": "ValueError",
        "frames": [{"file": "labs/round3/diagnostic_fixture.py", "function": "diagnostic_inner", "line": 3}]}, "closed"]
    serialized = json.dumps(messages)
    assert "private-" not in serialized and str(tmp_path) not in serialized


@pytest.fixture
def world(tmp_path, monkeypatch):
    settings = Settings(project_endpoint="https://project-fixture.example/api/projects/fixture",
        openai_endpoint="https://account-fixture.example/openai/v1", subscription_id="subscription-fixture",
        tenant_id="tenant-fixture", resource_group="resource-group-fixture", account_name="account-fixture",
        project_name="project-fixture", location="eastus2", azure_config_dir="inherited-profile")
    monkeypatch.setattr(v, "ROOT", tmp_path)
    monkeypatch.setattr(v.host, "ROOT", tmp_path)
    monkeypatch.setattr(v.host, "LOCAL", tmp_path / "outputs/round3/hosting")
    monkeypatch.setattr(v.host, "PUBLIC", tmp_path / "evidence/round3/hosting")
    monkeypatch.setattr(v, "enabled", lambda root: None)
    events = []
    for name in v.SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed fixture " + name)
    def committed(path):
        events.append(("commit", path.relative_to(tmp_path).as_posix()))
        return "c" * 40
    monkeypatch.setattr(v.train, "committed_bytes", committed)
    lineage = {"model": "gpt-oss-20b-11.ft-fixture-fsi-r3-a-extract-e1-lr03-83a1",
        "job_id": "ftjob-fixture", "preregistration_sha256": "a" * 64,
        "training_bindings": {name: "b" * 64 for name in ("intent.json", "submit.json", "status.json", "summary.json")}}
    monkeypatch.setattr(v.host, "checked_model", lambda *args: deepcopy(lineage))
    schema = "data/schemas/round3/a-extract.dispute.schema.json"
    options = {"max_completion_tokens": 8192, "temperature": 1, "reasoning_effort": "medium"}
    spec = {"task": "T83", "inputs": {p: {} for p in v.evaluate.PACKS}, "epochs": [1, 2, 3],
        "learning_rate_multiplier": .3, "selection": {"n_per_pack": 300},
        "request_options": {p: {**deepcopy(options), "reasoning_effort": "medium" if p.endswith("extract") else "high"}
                            for p in v.evaluate.PACKS}}
    monkeypatch.setattr(v.train, "preregistration", lambda: (deepcopy(spec),
        {"preregistration_sha256": "a" * 64, "preregistration_commit": "c" * 40}))
    admission = {"schema_hashes": {schema: "d" * 64}}
    monkeypatch.setattr(v.train, "checked_admission", lambda *args: deepcopy(admission))
    records = [{"id": str(i), "pack": "a-extract", "split": v.evaluate.SPLIT,
        "subtask": "dispute", "schema_sha256": "d" * 64, "source_sha256": "e" * 64,
        "request_options": deepcopy(options), "gold": {"value": "fixture"},
        "schema": {"type": "object", "properties": {"value": {"type": "string"}},
                   "required": ["value"], "additionalProperties": False},
        "messages": [{"role": "system", "content": "Return the invented fixture value."},
                     {"role": "user", "content": f"Invented validation packet {i}"}]} for i in range(300)]
    for record in records:
        record["binding_sha256"] = v.evaluate.binding(record)
    monkeypatch.setattr(v.evaluate, "load_validation", lambda *args, **kwargs: deepcopy(records))
    # Detailed successful-training admission has separate evaluate/host tests.
    # Keep real raw-envelope checks, scoring and candidate reconstruction here.
    monkeypatch.setattr(v.evaluate, "_registration_reference", lambda spec, root: "a" * 64)
    monkeypatch.setattr(v.evaluate, "_capture_plan", lambda reference, *, root, **kwargs:
                        (v.host.read(root / reference["path"]), {"fixture_training": True}))
    finished = threading.Event()
    def host_run(config, cid):
        assert config == settings and cid == CID
        assert threading.current_thread() is not threading.main_thread()
        assert len([e for e in events if e[0] == "commit"]) == len(v.SOURCES)
        events.append(("host", cid))
        local, public = v.host.paths(cid)
        with v.host.lock(cid):
            v.save(public / "intent.json", {"candidate_id": cid, **lineage})
            v.save(local / "state.json", {"candidate_id": cid, "status": "ready"})
            try:
                while not (local / "stop.json").exists():
                    assert not finished.wait(.005), "Fixture host was not stopped"
            finally:
                v.save(public / "state.json", {"candidate_id": cid, "status": "deleted", "absent_at": v.host.date(10000)})
                events.append(("deleted", cid))
                finished.set()
    monkeypatch.setattr(v.host, "run", host_run)
    def sample(config, cid, index, concurrency, root, source_hashes, owner, deadline):
        assert v.host.owner_alive(cid)
        assert not (v.host.paths(cid)[0] / "stop.json").exists()
        assert not owner.done.is_set()
        events.append(("sample", index))
        public = root / "evidence/round3/validation" / cid
        plan = {"candidate_id": cid, "model": lineage["model"], "job_id": lineage["job_id"],
            "pack": "a-extract", "split": v.evaluate.SPLIT, "options": options,
            "identity": {"deployment": "fsi-fixture", "model": {"name": lineage["model"]}},
            "preregistration_sha256": lineage["preregistration_sha256"],
            "records_sha256": v.canonical_hash([r["binding_sha256"] for r in records]),
            "source_hashes": {name: source_hashes[name] for name in v.capture.SOURCES}}
        v.evaluate.write_candidate(public / "plan.json", plan)
        refs, responses = [], []
        for record in records:
            contract = {"plan_sha256": v.canonical_hash(plan), "record_id": record["id"],
                "source_sha256": record["source_sha256"], "binding_sha256": record["binding_sha256"],
                "sample_index": index, "messages": record["messages"], "options": record["request_options"],
                "deployment": plan["identity"]["deployment"], "identity_sha256": v.canonical_hash(plan["identity"])}
            key = v.canonical_hash(contract)
            response = {"output": json.dumps(record["gold"]), "error": None, "sample_index": index,
                        "sample_id": key, "attempts": 1, "sdk_max_retries": 0}
            path = public / f"sample{index}/responses/{key}.json"
            v.save(path, {"contract": contract, "response": response, "response_sha256": v.canonical_hash(response)})
            refs.append({**v.reference(path, root), "response_sha256": v.canonical_hash(response)})
            responses.append(response)
        v.save(public / f"sample{index}-receipt.json", {"task": "T83", "candidate_id": cid,
            "sample_index": index, "complete": True, "n": 300, "raw_references": refs,
            "plan_sha256": v.canonical_hash(plan)})
        if index == 0:
            candidate = v.evaluate.build_candidate(pack="a-extract", epochs=1, job_id=lineage["job_id"],
                model=lineage["model"], records=records, responses=responses, raw_references=refs,
                preregistration=spec, root=root, capture_plan_reference=v.reference(public / "plan.json", root))
            v.save(public / "candidate.json", candidate)
    monkeypatch.setattr(v, "run_capture", sample)
    return SimpleNamespace(settings=settings, root=tmp_path, events=events, lineage=lineage, spec=spec,
                           records=records, admission=admission, sample=sample, finished=finished)


def run(world, **kwargs):
    return v.run(world.settings, CID, root=world.root, **kwargs)


def test_capacity_200_preflight_retains_deadline_and_live_quota_requirement(world):
    small = v.preflight(world.settings, CID, world.root, v.MAX_RUNTIME)
    large = v.preflight(world.settings, CID, world.root, v.MAX_RUNTIME, capacity=200)
    expected = [{**row, "count": row["count"] * 2} for row in v.CAPACITY_100_LIMITS]
    forecast = large["capacity_200_forecast"]
    assert forecast["quota_assumption"] == expected
    assert forecast["available_seconds"] == small["capacity_100_forecast"]["available_seconds"]
    assert forecast["pacing_seconds"] < small["capacity_100_forecast"]["pacing_seconds"]
    assert "live ARM quota preflight remains authoritative" in forecast["quota_basis"]


@pytest.fixture
def recovery_world(world, monkeypatch):
    from labs.round3 import candidate_lineage
    cid = CID + "-bs1-r1"
    layout = candidate_lineage.paths(cid, root=world.root)
    for name in v.sources_for(cid):
        path = world.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists(): path.write_text("committed recovery fixture " + name)
    for name in ("intent.json", "submit.json", "status.json", "summary.json"):
        v.save(layout["training"] / name, {"fixture": name})
    amendment = world.root / "evidence/round3/recovery/bs1-r1/amendment.json"
    v.save(amendment, {"fixture_batch_size": 1})
    world.lineage.update(candidate_id=cid, original_candidate_id=CID, batch_size=1,
        amendment_sha256=v.hash_file(amendment), recovery_contract_sha256="f" * 64,
        training_bindings={name: v.hash_file(layout["training"] / name)
                           for name in ("intent.json", "submit.json", "status.json", "summary.json")})
    adapters = []
    def checked(candidate, *, root, settings=None, require_success=True):
        assert candidate == cid and root == world.root and require_success
        adapters.append(candidate)
        return {"admission": deepcopy(world.admission), "lineage": deepcopy(world.lineage)}
    monkeypatch.setattr(candidate_lineage, "checked_training", checked)
    monkeypatch.setattr(v.train, "checked_admission", lambda *args: pytest.fail("Recovery used original admission"))
    return SimpleNamespace(**vars(world), cid=cid, layout=layout, adapters=adapters)


def test_recovery_preflight_binds_new_adapter_and_uses_its_own_namespace(recovery_world):
    world = recovery_world
    result = v.preflight(world.settings, world.cid, world.root, v.MAX_RUNTIME)
    assert result["lineage"]["candidate_id"] == world.cid
    assert result["lineage"]["batch_size"] == 1
    assert world.adapters == [world.cid]
    assert set(result["source_hashes"]) == set(v.sources_for(world.cid))
    assert "labs/round3/candidate_lineage.py" in result["source_hashes"]
    assert "labs/round3/recovery_validation.py" in result["source_hashes"]
    assert not (world.root / "outputs/round3/validation" / CID).exists()
    assert not any(event[0] == "host" for event in world.events)


@pytest.mark.parametrize("damaged", ["batch_size", "amendment_sha256", "recovery_contract_sha256", "training_summary_sha256"])
def test_recovery_receipt_rejects_changed_recipe_binding_before_raw_reads(recovery_world, damaged):
    world = recovery_world
    binding = v.preflight(world.settings, world.cid, world.root, v.MAX_RUNTIME)
    plan = {"candidate_id": world.cid, "model": world.lineage["model"], "job_id": world.lineage["job_id"],
        "pack": "a-extract", "split": v.evaluate.SPLIT, "options": world.spec["request_options"]["a-extract"],
        "identity": {"deployment": "fsi-fixture", "model": {"name": world.lineage["model"]}},
        "preregistration_sha256": binding["preregistration_sha256"],
        "records_sha256": binding["validation_records_sha256"],
        "source_hashes": {name: binding["source_hashes"][name] for name in v.capture.sources_for(world.cid)},
        **{key: world.lineage[key] for key in v.capture.RECOVERY_PLAN_KEYS},
        "training_admission_sha256": world.lineage["training_bindings"]["submit.json"],
        "training_status_sha256": world.lineage["training_bindings"]["status.json"],
        "training_summary_sha256": world.lineage["training_bindings"]["summary.json"]}
    plan[damaged] = 32 if damaged == "batch_size" else "changed"
    public = world.layout["validation_public"]
    v.save(public / "plan.json", plan)
    v.save(public / "sample1-receipt.json", {"task": "T83", "candidate_id": world.cid,
        "sample_index": 1, "complete": True, "n": 300, "raw_references": [{} for _ in range(300)],
        "plan_sha256": v.canonical_hash(plan)})
    with pytest.raises(ValueError, match="Recovery capture batch"):
        v.sample_receipt(world.cid, 1, binding, world.root)


@pytest.mark.parametrize("fail_sample", [False, True])
def test_recovery_lifecycle_passes_full_id_to_workers_and_cleans_only_its_host(recovery_world, monkeypatch, fail_sample):
    world = recovery_world
    workers = []
    def recovery_host(settings, cid):
        assert cid == world.cid
        local, public = v.host.paths(cid)
        with v.host.lock(cid):
            v.save(public / "intent.json", {"candidate_id": cid})
            v.save(local / "state.json", {"candidate_id": cid, "status": "ready"})
            try:
                while not (local / "stop.json").exists():
                    world.finished.wait(.005)
            finally:
                v.save(public / "state.json", {"candidate_id": cid, "status": "deleted", "absent_at": v.host.date(10000)})
                world.finished.set()
    def worker(settings, cid, index, concurrency, root, source_hashes, owner, deadline):
        assert cid == world.cid and set(source_hashes) == set(v.sources_for(cid))
        workers.append((cid, index))
        if fail_sample: return {"status": "failed", "error_type": "PendingInferenceError"}
    monkeypatch.setattr(v.host, "run", recovery_host)
    monkeypatch.setattr(v, "run_capture", worker)
    # Raw capture/proof verification is covered separately. This fixture checks
    # namespace and failure/cleanup orchestration without a second 600-case run.
    monkeypatch.setattr(v, "sample_receipt", lambda cid, index, binding, root:
        {"sample_index": index, "status": "complete", "n": 300})
    result = v.run(world.settings, world.cid, root=world.root)
    assert result["status"] == ("failed" if fail_sample else "complete")
    assert result["cleanup"]["confirmed_absent"]
    assert workers == [(world.cid, i) for i in (range(1) if fail_sample else range(2))]
    assert result["receipt"]["path"].startswith(f"evidence/round3/recovery/bs1-r1/validation/{world.cid}/lifecycle/")
    assert not v.host.owner_alive(world.cid)
    assert not (world.root / "outputs/round3/validation" / CID).exists()


def test_both_samples_then_stop_confirmed_cleanup_and_bound_receipt(world):
    result = run(world)
    assert result["status"] == "complete"
    assert [(e[0], e[1]) for e in world.events if e[0] != "commit"] == [
        ("host", CID), ("sample", 0), ("sample", 1), ("deleted", CID)]
    assert result["cleanup"]["confirmed_absent"] and result["cleanup"]["owner_joined"]
    assert result["samples"][0]["selection_candidate"]
    assert "selection_candidate" not in result["samples"][1]
    forecast = result["binding"]["capacity_100_forecast"]
    assert forecast["samples"] == 2 and forecast["requests"] == 600
    assert 0 < forecast["available_seconds"] <= v.host.LIFETIME - v.host.READINESS_TIMEOUT - v.host.CLEANUP_MARGIN
    assert (v.host.READINESS_TIMEOUT + forecast["available_seconds"] + v.CLEANUP_WAIT
            + v.PROCESS_STOP_WAIT + v.FINALIZATION_MARGIN <= v.MAX_RUNTIME)
    assert forecast["quota_assumption"] == v.CAPACITY_100_LIMITS
    receipt = world.root / result["receipt"]["path"]
    assert v.hash_file(receipt) == result["receipt"]["sha256"]
    assert v.host.read(receipt)["status"] == "complete"
    assert not v.host.owner_alive(CID)


@pytest.mark.parametrize("block", ["uncommitted", "training_not_succeeded", "summary_missing", "slow_forecast", "schema_changed"])
def test_offline_preflight_failure_creates_no_host_or_stop(world, monkeypatch, block):
    def fail(*args, **kwargs):
        raise FileNotFoundError("private tenant account material must not leak")
    if block == "uncommitted":
        monkeypatch.setattr(v.train, "committed_bytes", fail)
    elif block in {"training_not_succeeded", "summary_missing"}:
        monkeypatch.setattr(v.host, "checked_model", fail)
    elif block == "slow_forecast":
        world.spec["request_options"]["a-extract"]["max_completion_tokens"] = 100000000
    else:
        world.admission["schema_hashes"] = {}
    result = run(world)
    assert result["status"] == "failed" and result["failures"][0]["phase"] == "preflight"
    assert not any(e[0] == "host" for e in world.events)
    assert not (v.host.paths(CID)[0] / "stop.json").exists()
    assert result["cleanup"]["status"] == "not_started"
    assert "private tenant account" not in str(result)


@pytest.mark.parametrize("sample_index", [0, 1])
def test_capture_failure_requests_stop_and_never_retries(world, monkeypatch, sample_index):
    calls = []
    def failing(*args):
        index = args[2]
        calls.append(index)
        if index == sample_index:
            return {"status": "failed", "error_type": "PendingInferenceError"}
        return world.sample(*args)
    monkeypatch.setattr(v, "run_capture", failing)
    result = run(world)
    assert result["status"] == "failed"
    assert calls == list(range(sample_index + 1))
    assert result["cleanup"]["confirmed_absent"]
    assert result["failures"] == [{"phase": f"sample{sample_index}", "error_type": "PendingInferenceError"}]
    assert result["samples"][sample_index]["status"] == "failed"


def test_capture_exception_is_sanitized_and_still_joins_host(world, monkeypatch):
    def broken(*args):
        raise RuntimeError("https://private.example token=do-not-log")
    monkeypatch.setattr(v, "run_capture", broken)
    result = run(world)
    assert result["cleanup"]["confirmed_absent"] and world.finished.is_set()
    assert result["failures"] == [{"phase": "sample0", "error_type": "RuntimeError"}]
    assert "private.example" not in str(result) and "do-not-log" not in str(result)


def test_zero_worker_exit_without_published_sample_is_failure(world, monkeypatch):
    monkeypatch.setattr(v, "run_capture", lambda *args: None)
    result = run(world)
    assert result["status"] == "failed" and result["samples"][0]["status"] == "failed"
    assert result["samples"][1]["status"] == "not_started"
    assert result["cleanup"]["confirmed_absent"]


@pytest.mark.parametrize("change", ["missing_raw", "wrong_plan", "no_candidate"])
def test_published_sample_requires_bound_complete_artifacts(world, monkeypatch, change):
    def damaged(*args):
        world.sample(*args)
        public = world.root / "evidence/round3/validation" / CID
        if change == "missing_raw":
            first = v.host.read(public / "sample0-receipt.json")["raw_references"][0]
            (world.root / first["path"]).unlink()
        elif change == "no_candidate":
            (public / "candidate.json").unlink()
        else:
            v.save(public / "plan.json", {"model": "foreign"})
    monkeypatch.setattr(v, "run_capture", damaged)
    result = run(world)
    assert result["status"] == "failed" and result["cleanup"]["confirmed_absent"]
    assert result["samples"][1]["status"] == "not_started"


def test_host_failure_is_reported_without_waiting_for_capture(world, monkeypatch):
    def failed(*args):
        raise RuntimeError("private host exception")
    monkeypatch.setattr(v.host, "run", failed)
    result = run(world)
    assert not any(e[0] == "sample" for e in world.events)
    assert result["cleanup"]["status"] == "cleanup_unconfirmed"
    assert result["cleanup"]["owner_joined"]
    assert {"phase": "host", "error_type": "RuntimeError"} in result["failures"]
    assert "private host exception" not in str(result)


def test_existing_lifecycle_is_never_reopened(world):
    first = run(world)
    second = run(world)
    assert first["status"] == "complete" and second["status"] == "failed"
    assert second["cleanup"]["status"] == "not_started"
    assert first["receipt"]["path"] != second["receipt"]["path"]
    assert len([e for e in world.events if e[0] == "host"]) == 1


def test_real_os_host_lock_is_visible_between_threads(world):
    acquired, release = threading.Event(), threading.Event()
    def holder():
        with v.host.lock(CID):
            acquired.set()
            assert release.wait(5)
    thread = threading.Thread(target=holder)
    thread.start()
    try:
        assert acquired.wait(5)
        assert v.host.owner_alive(CID)
        with pytest.raises(OSError):
            with v.host.lock(CID):
                pytest.fail("A second thread acquired the owner's OS lock")
    finally:
        release.set()
        thread.join(5)
    assert not thread.is_alive() and not v.host.owner_alive(CID)


def test_orchestrator_lock_rejects_second_session_without_waiting(tmp_path):
    path = tmp_path / "lifecycle.lock"
    with v.lock(path):
        with pytest.raises(OSError):
            with v.lock(path):
                pytest.fail("Duplicate lifecycle admitted")


@pytest.mark.parametrize("seconds", [0, -1, 15001, float("inf"), float("nan"), True])
def test_runtime_never_exceeds_250_minute_configuration(world, seconds):
    with pytest.raises(ValueError, match="250 minutes"):
        run(world, max_seconds=seconds)


def test_cleanup_timeout_is_never_reported_as_absence(world, monkeypatch):
    release = threading.Event()
    ended = threading.Event()
    def slow_host(settings, cid):
        local, public = v.host.paths(cid)
        with v.host.lock(cid):
            v.save(public / "intent.json", {"candidate_id": cid})
            v.save(local / "state.json", {"candidate_id": cid, "status": "ready"})
            # The test controls completion; elapsed fixture IO must not release
            # this owner before the deliberately tiny cleanup join finishes.
            try:
                release.wait()
            finally:
                ended.set()
    monkeypatch.setattr(v.host, "run", slow_host)
    monkeypatch.setattr(v, "CLEANUP_WAIT", .01)
    try:
        result = run(world)
        assert result["status"] == "failed"
        assert result["cleanup"]["status"] == "cleanup_unconfirmed"
        assert not result["cleanup"]["confirmed_absent"] and not result["cleanup"]["owner_joined"]
        assert (v.host.paths(CID)[0] / "stop.json").exists()
    finally:
        release.set()
        assert ended.wait(5)


@pytest.mark.parametrize("change", ["arbitrary_raw", "wrong_case", "wrong_sample", "retried",
                                     "response_digest", "candidate_score", "unreported"])
def test_complete_sample_rejects_wrong_raw_proofs(world, monkeypatch, change):
    def damaged(*args):
        world.sample(*args)
        index = args[2]
        public = world.root / "evidence/round3/validation" / CID
        receipt_path = public / f"sample{index}-receipt.json"
        receipt = v.host.read(receipt_path)
        if change == "wrong_case":
            receipt["raw_references"][:2] = receipt["raw_references"][1::-1]
        elif change == "candidate_score":
            path = public / "candidate.json"
            candidate = v.host.read(path)
            candidate["rows"][0]["field_f1"] = 0.
            candidate["candidate_sha256"] = v.canonical_hash({k: val for k, val in candidate.items() if k != "candidate_sha256"})
            v.save(path, candidate)
        elif change == "unreported":
            v.save(public / f"sample{index}/responses/extra.json", {"extra": True})
        else:
            ref = receipt["raw_references"][0]
            path = world.root / ref["path"]
            raw = v.host.read(path)
            if change == "arbitrary_raw":
                raw = {"fixture": 0}
            elif change == "wrong_sample":
                raw["contract"]["sample_index"] = 1 - index
                raw["response"]["sample_index"] = 1 - index
            elif change == "retried":
                raw["response"]["attempts"] = 2
            else:
                raw["response"]["output"] = '{"value":"different"}'
            if change in {"wrong_sample", "retried"}:
                raw["response_sha256"] = v.canonical_hash(raw["response"])
                ref["response_sha256"] = raw["response_sha256"]
            v.save(path, raw)
            ref["sha256"] = v.hash_file(path)
        v.save(receipt_path, receipt)
    monkeypatch.setattr(v, "run_capture", damaged)
    result = run(world)
    assert result["status"] == "failed" and result["samples"][0]["status"] == "failed"
    assert result["samples"][1]["status"] == "not_started"
    assert result["cleanup"]["confirmed_absent"]


def test_sample_one_cannot_relabel_a_sample_zero_answer(world, monkeypatch):
    def copied(*args):
        world.sample(*args)
        if args[2] != 1:
            return
        public = world.root / "evidence/round3/validation" / CID
        receipt_path = public / "sample1-receipt.json"
        receipt = v.host.read(receipt_path)
        zero = v.host.read(public / "sample0-receipt.json")["raw_references"][0]
        one = receipt["raw_references"][0]
        target = world.root / one["path"]
        v.save(target, v.host.read(world.root / zero["path"]))
        one.update(sha256=v.hash_file(target), response_sha256=zero["response_sha256"])
        v.save(receipt_path, receipt)
    monkeypatch.setattr(v, "run_capture", copied)
    result = run(world)
    assert result["status"] == "failed" and result["samples"][0]["status"] == "complete"
    assert result["samples"][1]["status"] == "failed"
    assert result["cleanup"]["confirmed_absent"]


def test_capture_worker_preserves_sanitized_failure(world, monkeypatch):
    messages = []
    pipe = SimpleNamespace(send=messages.append, close=lambda: messages.append("closed"))
    def error(*args, **kwargs):
        raise RuntimeError("token=secret")
    monkeypatch.setattr(v.capture, "capture", error)
    hashes = {name: v.hash_file(world.root / name) for name in v.SOURCES}
    v.capture_child(pipe, world.settings, CID, 0, 4, world.root, hashes)
    assert messages == [{"status": "failed", "phase": "sample0", "error_type": "RuntimeError"}, "closed"]


def test_capture_process_is_terminated_on_deadline(world, monkeypatch):
    events = []
    class Process:
        exitcode = None
        alive = True
        def start(self): events.append("start")
        def is_alive(self): return self.alive
        def terminate(self): events.append("terminate")
        def kill(self):
            events.append("kill")
            self.alive = False
        def join(self, seconds): events.append(("join", seconds))
        def close(self): events.append("close")
    pipe = SimpleNamespace(close=lambda: None)
    context = SimpleNamespace(Pipe=lambda **kw: (pipe, pipe), Process=lambda **kw: Process())
    monkeypatch.setattr(v.multiprocessing, "get_context", lambda method: context)
    owner = SimpleNamespace(done=threading.Event())
    # Invoke the real process supervisor, bypassing the fixture replacement.
    with pytest.raises(TimeoutError):
        REAL_RUN_CAPTURE(world.settings, CID, 0, 4, world.root, {}, owner, v.time.monotonic() - 1)
    assert events == ["start", "terminate", ("join", 5), "kill", ("join", 5), "close"]


REAL_RUN_CAPTURE = v.run_capture
