"""Interrupted validation preserves old first answers across a fresh host."""
from contextlib import nullcontext
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2.infer import PendingInferenceError
from labs.round3 import measurement_host
from labs.round3 import validation_resume as v
from labs.round3.tests.test_evaluate import record, spec


@pytest.fixture
def world(tmp_path, monkeypatch):
    cid, op = "a-extract-e1-lr03-bs1-r1", "a-extract-e1-resume1"
    settings = SimpleNamespace()
    layout = v.candidate_lineage.paths(cid, root=tmp_path)
    records = [record(i, gold={"value": i}) for i in range(300)]
    config = spec()
    def put(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        return v.reference(path, tmp_path)
    registration_ref = put(tmp_path / v.recovery_validation.REGISTRATION, config)
    window = {"task": "T83", "kind": "fixed-training-window-v2", "decision": {"question": "Q80"},
        "delete_by": v.LATEST_DELETE_BY, "delete_by_epoch": v.LATEST_DELETE_BY_EPOCH,
        "final_until_epoch": v.LATEST_DELETE_BY_EPOCH + 900, "automatic_deadline_renewal": False}
    window["plan_sha256"] = canonical_hash(window)
    put(tmp_path / v.TRAINING_WINDOW, window)
    training_refs = {}
    for key, filename in (("intent", "intent.json"), ("admission", "submit.json"),
                          ("status", "status.json"), ("summary", "summary.json")):
        training_refs[key] = put(layout["training"] / filename, {"fixture": filename})
    lineage = {"candidate_id": cid, "original_candidate_id": cid.removesuffix("-bs1-r1"),
        "batch_size": 1, "model": "gpt-oss-20b-11.ft-fixture", "job_id": "ftjob-fixture",
        "preregistration_sha256": registration_ref["sha256"], "preregistration_commit": "a" * 40,
        "amendment_sha256": "b" * 64, "recovery_contract_sha256": "c" * 64,
        "training_bindings": {name: training_refs[key]["sha256"] for key, name in
            (("intent", "intent.json"), ("admission", "submit.json"), ("status", "status.json"), ("summary", "summary.json"))}}
    old_identity = {"deployment": "fsi-r3-old", "model": {"name": lineage["model"], "format": "OpenAI-OSS"},
        "created_at": "2026-12-14T01:00:00Z", "sku": {"name": "GlobalStandard", "capacity": 100},
        "account_sha256": "1" * 64, "endpoint_sha256": "2" * 64, "tenant_sha256": "3" * 64,
        "rate_limits": [{"key": "request", "count": 100, "renewalPeriod": 60},
                        {"key": "token", "count": 100000, "renewalPeriod": 60}]}
    old_plan = {"task": "T83", "candidate_id": cid, "identity": old_identity,
        "options": config["request_options"]["a-extract"], "model": lineage["model"], "job_id": lineage["job_id"]}
    old_plan_ref = put(layout["validation_public"] / "plan.json", old_plan)
    old_intent = {"task": "T83", "candidate_id": cid, "model": lineage["model"],
        "name": old_identity["deployment"], "delete_by_epoch": 99999}
    intent_ref = put(layout["hosting_public"] / "intent.json", old_intent)
    state = {**old_intent, "status": "deleted", "absent_at": "2026-12-14T02:00:00Z",
        "intent_sha256": canonical_hash(old_intent), "created_at": old_identity["created_at"]}
    state_ref = put(layout["hosting_public"] / "state.json", state)
    lifecycle = {"task": "T83", "candidate_id": cid, "status": "failed", "binding": {"lineage": lineage},
        "cleanup": {"confirmed_absent": True, "owner_joined": True, "intent": intent_ref, "receipt": state_ref}}
    lifecycle_ref = put(layout["validation_public"] / "lifecycle/failed.json", lifecycle)
    reconciliation_ref = put(layout["validation_public"] / "lifecycle/J1170-reconciliation.json",
        {"task": "T83", "candidate_id": cid})
    correction_ref = put(tmp_path / v.AEXTRACT_CORRECTION, {"task": "T83", "candidate_id": cid,
        "kind": "interrupted-validation-cause-correction", "cause": "UNVERIFIED", "corrects": reconciliation_ref,
        "unchanged_facts": {"sample0_saved_first_answers": 3, "unresolved_intents": 0}})
    for source in (v.SOURCE, *v.original.RECOVERY_SOURCES):
        path = tmp_path / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# fixed source fixture\n", encoding="utf-8")
    monkeypatch.setattr(v.recovery_validation, "_committed", lambda root, name: (root / name).read_bytes())
    def committed(root, files):
        if any(v.hash_file(root / name) != sha for name, sha in files.items()):
            raise ValueError("Committed continuation dependency changed")
        return dict(files)
    monkeypatch.setattr(v, "committed_dependencies", committed)
    # Durability/fsync belongs to infer.write_once's own tests. Keep the
    # exclusive-create semantics here without 1,194 physical fixture flushes.
    def fixture_write_once(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(value, handle, indent=2, ensure_ascii=False, allow_nan=False)
            handle.write("\n")
    monkeypatch.setattr(v.infer, "write_once", fixture_write_once)
    monkeypatch.setattr(v.candidate_lineage, "checked_training", lambda candidate, **kwargs:
        deepcopy({"identity": v.candidate_lineage.parse(candidate), "lineage": lineage,
                  "training_references": training_refs}))
    monkeypatch.setattr(v.evaluate, "registration", lambda **kwargs: deepcopy(config))
    monkeypatch.setattr(v.evaluate, "load_validation", lambda *args, **kwargs: deepcopy(records))
    monkeypatch.setattr(v.evaluate, "_capture_plan", lambda *args, **kwargs: (deepcopy(old_plan), deepcopy(training_refs)))
    monkeypatch.setattr(v, "public_safe", lambda *args: None)
    monkeypatch.setattr(v, "resource_lock", lambda *args: nullcontext())
    calls = []
    by_id = {r["id"]: r for r in records}
    def answer(client, request):
        calls.append(deepcopy(request))
        return {"output": json.dumps(by_id[request["record_id"]]["gold"]), "attempts": 1,
            "sdk_max_retries": 0, "error": None, "prompt_tokens": 1, "completion_tokens": 1}
    monkeypatch.setattr(v.infer, "_capture", answer)
    class Pacer:
        def __init__(self, *args): pass
        def acquire(self, *args): pass
    monkeypatch.setattr(v.infer, "QuotaPacer", Pacer)
    put(tmp_path / "evidence/lab00/prices.json", {"prices": {"tuned": {"input_per_million": .1, "output_per_million": .2}}})
    (tmp_path / "evidence/SPEND.md").write_bytes(b"# Existing spend\r\n")
    def prior(indices=(0, 2, 4), sample=0):
        for index in indices:
            row = records[index]
            envelope, raw = v.original.sample_once(row, sample, old_plan,
                layout["validation_local"] / f"sample{sample}", before_call=lambda: None,
                call=lambda request: answer(None, request))
            for folder in ("responses", "intents"):
                source = layout["validation_local"] / f"sample{sample}" / folder / raw.name
                target = layout["validation_public"] / f"sample{sample}" / folder / raw.name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
        calls.clear()
    prior()
    def prepare():
        result = v.prepare(settings, cid, op, lifecycle_ref, root=tmp_path, failure_correction_reference=correction_ref)
        ref = v.publish(result, root=tmp_path)
        return result, ref
    def fresh_host(value, ref):
        identity = {**deepcopy(old_identity), "deployment": "fsi-r3-measure-" + op,
            "created_at": "2026-12-14T03:00:00Z"}
        intent = {"task": "T83", "operation_id": op, "candidate_id": cid, "pack": "a-extract",
            "role": "validation", "validation_reference": ref, "name": identity["deployment"],
            "model": identity["model"], "sku": identity["sku"], "delete_by_epoch": 100000,
            "latest_delete_by_epoch": v.LATEST_DELETE_BY_EPOCH,
            "delete_by": "2026-12-14T07:00:00Z", "workload": {"requests": value["remaining_requests"],
                "message_bytes_ceiling": value["minimum_message_bytes_ceiling"]},
            **{key: identity[key] for key in ("account_sha256", "endpoint_sha256", "tenant_sha256")}}
        put(measurement_host.paths(op, root=tmp_path)[1] / "intent.json", intent)
        segment_ref = v.bind_host(settings, ref, root=tmp_path, identity_reader=lambda *a, **kw: identity)
        return identity, intent, segment_ref
    return SimpleNamespace(root=tmp_path, cid=cid, op=op, settings=settings, records=records, config=config,
        lineage=lineage, layout=layout, old_plan=old_plan, old_identity=old_identity,
        lifecycle=lifecycle, lifecycle_ref=lifecycle_ref, correction_ref=correction_ref, put=put, prior=prior, prepare=prepare,
        fresh_host=fresh_host, calls=calls)


def test_manifest_assigns_every_ordinal_and_preserves_original_gaps(world):
    value, ref = world.prepare()
    assert value["remaining_requests"] == 597
    assert len(value["slots"]) == 600
    assert [(x["sample_index"], x["ordinal"]) for x in value["slots"] if x["source"] == "prior"] == [(0, 0), (0, 2), (0, 4)]
    assert len({(x["sample_index"], x["record_id"]) for x in value["slots"]}) == 600
    artifact = v.validation_artifact(world.settings, "a-extract", ref, root=world.root)
    assert artifact["model"]["name"] == world.lineage["model"]
    assert ref["path"] in artifact["artifact_files"]


def test_unresolved_old_dispatch_forbids_new_registration(world):
    local = world.layout["validation_local"] / "sample0"
    response = next((local / "responses").glob("*.json"))
    response.unlink()
    with pytest.raises(PendingInferenceError):
        world.prepare()
    assert not (v.paths(world.cid, world.op, root=world.root)[1] / "registration.json").exists()


def test_duplicate_or_unknown_old_dispatch_is_rejected(world):
    local = world.layout["validation_local"] / "sample0"
    for folder in ("intents", "responses"):
        original = next((local / folder).glob("*.json"))
        (local / folder / ("f" * 64 + ".json")).write_bytes(original.read_bytes())
    with pytest.raises(ValueError, match="Unexpected or duplicate"):
        world.prepare()


def test_old_envelope_byte_change_fails_even_if_json_equivalent(world):
    public = world.layout["validation_public"] / "sample0/responses"
    raw = next(public.glob("*.json"))
    raw.write_bytes(raw.read_bytes() + b" ")
    with pytest.raises(ValueError, match="byte-for-byte"):
        world.prepare()


def test_unconfirmed_old_cleanup_cannot_admit_new_host(world):
    world.lifecycle["cleanup"]["confirmed_absent"] = False
    world.lifecycle_ref = world.put(world.root / world.lifecycle_ref["path"], world.lifecycle)
    with pytest.raises(ValueError, match="absence"):
        v.prepare(world.settings, world.cid, world.op, world.lifecycle_ref, root=world.root,
            failure_correction_reference=world.correction_ref)


def test_complete_resume_dispatches_only_missing_slots_and_never_repeats(world):
    value, ref = world.prepare()
    original_bytes = {p: p.read_bytes() for p in world.layout["validation_local"].rglob("*.json")}
    identity, intent, segment = world.fresh_host(value, ref)
    kwargs = {"root": world.root, "client": object(), "enable_check": lambda root: None,
        "identity_reader": lambda *a, **kw: deepcopy(identity), "concurrency": 4}
    receipt = v.capture(world.settings, ref, segment, **kwargs)
    assert receipt["n"] == 597 and len(world.calls) == 597
    assert not any(c["sample_index"] == 0 and c["record_id"] in {world.records[i]["id"] for i in (0, 2, 4)} for c in world.calls)
    with pytest.raises(ValueError, match="use verify"):
        v.capture(world.settings, ref, segment, **kwargs)
    assert len(world.calls) == 597
    assert all(p.read_bytes() == raw for p, raw in original_bytes.items())
    proof = v.verify(ref, segment, root=world.root)
    assert proof["n"] == 600
    assert sum(p["source"] == "prior" for p in proof["provenance"]) == 3
    assert {p["identity_sha256"] for p in proof["provenance"]} == {
        canonical_hash(world.old_identity), canonical_hash(identity)}
    assert proof["incarnation_count"] == 2
    assert {r["source"]: r["n"] for r in proof["incarnations"]} == {"prior": 3, "new": 597}
    candidate = v.build_candidate(ref, segment, root=world.root)
    assert candidate["status"] == "complete" and len(candidate["rows"]) == 300
    assert candidate["continuation_reference"] == ref
    assert candidate["provenance_sha256"] == canonical_hash(proof["provenance"])
    assert (world.root / "evidence/SPEND.md").read_bytes().count(b"<!-- T83 validation continuation") == 1


def test_rehosted_model_or_resource_cannot_replace_candidate(world):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    identity["model"] = {"format": "OpenAI-OSS", "name": "another-model"}
    with pytest.raises(ValueError, match="continuation"):
        v.bind_host(world.settings, ref, root=world.root, identity_reader=lambda *a, **kw: identity)


def test_changed_live_incarnation_blocks_dispatch_before_intent(world):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    identity["created_at"] = "2026-12-14T03:01:00Z"
    with pytest.raises(ValueError, match="incarnation"):
        v.capture(world.settings, ref, segment, root=world.root, concurrency=1, client=object(),
            enable_check=lambda root: None, identity_reader=lambda *a, **kw: identity)
    assert world.calls == []
    local = v.paths(world.cid, world.op, root=world.root)[0]
    assert not list(local.rglob("intents/*.json"))


def test_uncertain_new_dispatch_blocks_resume_without_second_call(world, monkeypatch):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    calls = []
    def interrupted(client, request):
        calls.append(request)
        raise RuntimeError("request may have been sent")
    monkeypatch.setattr(v.infer, "_capture", interrupted)
    kwargs = {"root": world.root, "concurrency": 1, "client": object(), "enable_check": lambda root: None,
        "identity_reader": lambda *a, **kw: identity}
    with pytest.raises(RuntimeError):
        v.capture(world.settings, ref, segment, **kwargs)
    first_count = len(calls)
    assert first_count == 1
    with pytest.raises(ValueError, match="use verify"):
        v.capture(world.settings, ref, segment, **kwargs)
    assert len(calls) == first_count


def test_second_operation_cannot_reassign_same_missing_case_ordinals(world):
    value, ref = world.prepare()
    with pytest.raises(ValueError, match="Another continuation"):
        v.prepare(world.settings, world.cid, world.op + "-duplicate", world.lifecycle_ref, root=world.root,
            failure_correction_reference=world.correction_ref)
    duplicate = deepcopy(value)
    duplicate["operation_id"] = world.op + "-duplicate"
    with pytest.raises(ValueError, match="Another continuation"):
        v.publish(duplicate, root=world.root)


def test_registered_workload_cannot_understate_real_message_bytes(world):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    intent["workload"]["message_bytes_ceiling"] = value["minimum_message_bytes_ceiling"] - 1
    world.put(measurement_host.paths(world.op, root=world.root)[1] / "intent.json", intent)
    with pytest.raises(ValueError, match="continuation"):
        v.bind_host(world.settings, ref, root=world.root, identity_reader=lambda *a, **kw: identity)
    assert world.calls == []


@pytest.mark.parametrize("fault", ["orphan", "missing_public", "extra_public", "intent_tamper"])
def test_new_journal_requires_exact_public_intent_and_response_proof(world, fault):
    value, ref = world.prepare()
    identity, intent, segment_ref = world.fresh_host(value, ref)
    segment = json.loads((world.root / segment_ref["path"]).read_bytes())
    # Exercise one exact slot with the actual contract/checker, without a
    # second full 600-case fixture run for each corruption.
    segment["slots"] = segment["slots"][:1]
    slot = segment["slots"][0]
    row = world.records[slot["ordinal"]]
    local, public = v.paths(world.cid, world.op, root=world.root)
    answer, raw = v.original.sample_once(row, slot["sample_index"], segment,
        local / "sample0", before_call=lambda: None,
        call=lambda request: {"output": "{}", "attempts": 1, "sdk_max_retries": 0})
    for folder in ("intents", "responses"):
        v.exact_archive(local / "sample0" / folder / raw.name, public / "sample0" / folder / raw.name)
    v.new_journals(segment, world.records, local, public, complete=True)
    if fault == "orphan":
        (local / "sample0/intents" / raw.name).unlink()
    elif fault == "missing_public":
        (public / "sample0/intents" / raw.name).unlink()
    elif fault == "extra_public":
        (public / "sample0/intents/extra.json").write_text("{}")
    else:
        path = local / "sample0/intents" / raw.name
        value = json.loads(path.read_bytes())
        value["contract"]["record_id"] = "another-case"
        path.write_text(json.dumps(value))
    with pytest.raises((ValueError, PendingInferenceError)):
        v.new_journals(segment, world.records, local, public, complete=True)


def test_failure_correction_is_bound_without_changing_old_lifecycle(world):
    correction = world.correction_ref
    old = (world.root / world.lifecycle_ref["path"]).read_bytes()
    value = v.prepare(world.settings, world.cid, world.op, world.lifecycle_ref, root=world.root,
        failure_correction_reference=correction)
    assert value["failure_correction_reference"] == correction
    assert value["artifact_files"][correction["path"]] == correction["sha256"]
    assert (world.root / world.lifecycle_ref["path"]).read_bytes() == old


def test_required_a_extract_correction_cannot_be_omitted(world):
    with pytest.raises(ValueError, match="requires its exact"):
        v.prepare(world.settings, world.cid, world.op, world.lifecycle_ref, root=world.root)


def test_training_horizon_uses_delete_deadline_not_receipt_drain(world):
    value, ref = world.prepare()
    assert value["latest_delete_by_epoch"] == v.LATEST_DELETE_BY_EPOCH
    assert value["training_window_reference"]["path"] == v.TRAINING_WINDOW
    identity, intent, segment = world.fresh_host(value, ref)
    intent["delete_by_epoch"] = v.LATEST_DELETE_BY_EPOCH + 1
    world.put(measurement_host.paths(world.op, root=world.root)[1] / "intent.json", intent)
    with pytest.raises(ValueError, match="continuation"):
        v.bind_host(world.settings, ref, root=world.root, identity_reader=lambda *a, **kw: identity)
    assert world.calls == []


def test_old_response_hash_change_blocks_before_new_dispatch(world):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    old = next((world.layout["validation_public"] / "sample0/responses").glob("*.json"))
    old.write_bytes(old.read_bytes() + b" ")
    with pytest.raises(ValueError, match="dependency changed"):
        v.capture(world.settings, ref, segment, root=world.root, concurrency=1, client=object(),
            enable_check=lambda root: None, identity_reader=lambda *a, **kw: identity)
    assert world.calls == []


def test_missing_or_overlapping_ordinals_fail_reconstruction(world):
    value, ref = world.prepare()
    value["slots"][1] = deepcopy(value["slots"][0])
    value["registration_sha256"] = canonical_hash({k: x for k, x in value.items() if k != "registration_sha256"})
    ref = world.put(world.root / ref["path"], value)
    with pytest.raises(ValueError, match="no longer reproduces"):
        v.load(ref, root=world.root)


def test_value_error_stops_host_and_preserves_only_sanitized_diagnostic(world, monkeypatch):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    stops = []
    monkeypatch.setattr(measurement_host, "request_stop", lambda operation, reason, **kwargs: stops.append((operation, reason)))
    secret = "private-fixture-token-abcdefghijklmnop"
    settings = SimpleNamespace(tenant_id="00000000-0000-0000-0000-000000000000",
        account_name="private-fixture-account", openai_endpoint="https://private-fixture.example.invalid", access_token=secret)
    def fail(*args, **kwargs):
        raise ValueError("owner stale private-fixture-account https://private-fixture.example.invalid "
            "00000000-0000-0000-0000-000000000000 Bearer " + secret)
    monkeypatch.setattr(v, "_capture", fail)
    with pytest.raises(ValueError):
        v.capture(settings, ref, segment, root=world.root)
    assert stops == [(world.op, "validation_continuation_failed")]
    local = v.paths(world.cid, world.op, root=world.root)[0]
    diagnostic = json.loads(next((local / "diagnostics").glob("*.json")).read_bytes())
    text = json.dumps(diagnostic)
    for private in (secret, settings.tenant_id, settings.account_name, settings.openai_endpoint):
        assert private not in text
    assert "owner stale" in diagnostic["message"] and "ValueError" in diagnostic["traceback"]
    assert diagnostic["automatic_retry"] is False and diagnostic["raw_diagnostic_written"] is False
    assert diagnostic["stop_requested"] is True and world.calls == []


def test_committed_dependency_tamper_blocks_capture(world):
    value, ref = world.prepare()
    identity, intent, segment = world.fresh_host(value, ref)
    (world.root / v.SOURCE).write_text("# changed implementation\n")
    with pytest.raises(ValueError, match="dependency changed"):
        v.capture(world.settings, ref, segment, root=world.root, concurrency=1, client=object(),
            enable_check=lambda root: None, identity_reader=lambda *a, **kw: identity)
    assert world.calls == []


@pytest.mark.parametrize("changed", ["attempts", "sdk_max_retries", "sample_index", "sample_id"])
def test_envelope_requires_unchanged_first_sample_contract(world, changed):
    raw = next((world.layout["validation_public"] / "sample0/responses").glob("*.json"))
    value = json.loads(raw.read_bytes())
    value["response"][changed] = 5
    value["response_sha256"] = canonical_hash(value["response"])
    row = next(r for r in world.records if r["id"] == value["contract"]["record_id"])
    with pytest.raises(ValueError, match="first dispatch"):
        v.envelope_check(value, row, 0, world.old_plan, filename=raw.name)


def test_committed_batch_uses_one_exact_snapshot_and_checks_all_blob_bytes(tmp_path):
    files = {"a.txt": b"one\r\n", "nested/b.bin": b"\0two\xff\n"}
    refs = {}
    for name, raw in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        refs[name] = hashlib.sha256(raw).hexdigest()
    calls = []
    def runner(command, **kwargs):
        calls.append((command, kwargs))
        if command[1] == "rev-parse":
            return SimpleNamespace(stdout=b"a" * 40 + b"\n")
        assert kwargs["input"] == b"".join(b"a" * 40 + b":" + name.encode() + b"\n" for name in files)
        return SimpleNamespace(stdout=b"".join(b"b" * 40 + b" blob " + str(len(raw)).encode() + b"\n" + raw + b"\n" for raw in files.values()))
    assert v.committed_dependencies(tmp_path, refs, runner=runner) == refs
    assert len(calls) == 2
    (tmp_path / "a.txt").write_bytes(b"changed")
    with pytest.raises(ValueError, match="dependency changed"):
        v.committed_dependencies(tmp_path, refs, runner=lambda *a, **kw: pytest.fail("Git reached after local tamper"))


@pytest.mark.parametrize("name", ["../escape", "/absolute", "a\nb", "a\rb", "a\0b", "a\\b"])
def test_committed_batch_rejects_unsafe_paths_before_any_git_call(tmp_path, name):
    with pytest.raises(ValueError, match="Unsafe"):
        v.committed_dependencies(tmp_path, {name: "a" * 64}, runner=lambda *a, **kw: pytest.fail("unsafe Git call"))


def test_cli_error_output_does_not_expose_exception_text(monkeypatch, capsys):
    def fail():
        raise RuntimeError("private endpoint and secret fixture")
    monkeypatch.setattr(v, "main", fail)
    with pytest.raises(SystemExit) as error:
        v.entry()
    assert error.value.code == 1
    captured = capsys.readouterr()
    assert captured.err == "" and "private endpoint" not in captured.out and "secret" not in captured.out
    assert json.loads(captured.out)["error_type"] == "RuntimeError"


@pytest.fixture
def resume2(world, monkeypatch):
    previous, previous_ref = world.prepare()
    operations = []
    for cid, operation in v.Q93_OPERATIONS.items():
        local, public = v.paths(cid, operation, root=world.root)
        value = deepcopy(previous)
        value.update(candidate_id=cid, operation_id=operation)
        value["registration_sha256"] = canonical_hash({k: x for k, x in value.items() if k != "registration_sha256"})
        registration_ref = world.put(public / "registration.json", value)
        host_local, host_public = measurement_host.paths(operation, root=world.root)
        spec = {"task": "T83", "role": "validation", "candidate_id": cid, "operation_id": operation,
                "validation_reference": registration_ref}
        spec["spec_sha256"] = canonical_hash(spec)
        spec_ref = world.put(host_public / "spec.json", spec)
        guard = {"task": "T83", "operation_id": operation, "spec_reference": spec_ref,
            "spec_sha256": spec["spec_sha256"], "created_epoch": 1000., "launch_until_epoch": 1300.}
        guard_ref = world.put(host_public / "guard-intent.json", guard)
        terminal = {"task": "T83", "operation_id": operation, "status": "no_owner_started",
            "guard_intent_sha256": canonical_hash(guard), "heartbeat_epoch": 1301.}
        terminal_ref = world.put(host_public / "guard-state.json", terminal)
        operations.append({"candidate_id": cid, "operation_id": operation,
            "guard": {"guard-intent.json": guard_ref, "guard-state.json": terminal_ref},
            "host_intent_exists": False, "segment_exists": False, "requests_or_responses": 0,
            "process_locks_live": {name: False for name in ("host", "guard", "admission", "cleanup")}})
    receipt = {"task": "T83", "job": "J1247", "kind": "failed-continuation-startup-reconciliation",
        "status": "failed_before_host_or_capture_admission", "operations": operations,
        "cloud_mutations": 0, "model_inference_requests": 0}
    receipt_ref = world.put(world.root / v.Q93_RECONCILIATION, receipt)
    monkeypatch.setattr(measurement_host, "process_alive", lambda *a, **kw: False)
    def prepare():
        return v.prepare(world.settings, world.cid, "a-extract-e1-resume2", world.lifecycle_ref,
            root=world.root, failure_correction_reference=world.correction_ref,
            prior_operation_reference=receipt_ref)
    old_bytes = {p: p.read_bytes() for p in (world.root / "evidence/round3").rglob("*.json")}
    return SimpleNamespace(world=world, receipt=receipt, receipt_ref=receipt_ref, previous=previous,
        previous_ref=previous_ref, prepare=prepare, old_bytes=old_bytes)


def test_q93_resume2_reproduces_all_slots_and_binds_both_old_operations(resume2):
    world = resume2.world
    value = resume2.prepare()
    assert value["slots"] == resume2.previous["slots"]
    assert value["remaining_requests"] == resume2.previous["remaining_requests"]
    assert value["prior_operation_reference"] == resume2.receipt_ref
    assert value["request_options"] == resume2.previous["request_options"]
    assert value["model"] == resume2.previous["model"]
    for cid, operation in v.Q93_OPERATIONS.items():
        public = v.paths(cid, operation, root=world.root)[1]
        host_public = measurement_host.paths(operation, root=world.root)[1]
        for path in (public / "registration.json", host_public / "spec.json",
                     host_public / "guard-intent.json", host_public / "guard-state.json"):
            ref = v.reference(path, world.root)
            assert value["artifact_files"][ref["path"]] == ref["sha256"]
    ref = v.publish(value, root=world.root)
    assert v.load(ref, root=world.root, settings=world.settings) == value
    assert all(path.read_bytes() == raw for path, raw in resume2.old_bytes.items())
    assert world.calls == []


@pytest.mark.parametrize("lock", ["host", "guard", "admission", "cleanup"])
def test_q93_either_prior_live_owner_forbids_resume2(resume2, monkeypatch, lock):
    monkeypatch.setattr(measurement_host, "process_alive",
        lambda operation, name, **kwargs: operation == "a-code-e1-resume1" and name == lock)
    with pytest.raises(ValueError, match="live process"):
        resume2.prepare()
    assert resume2.world.calls == []


@pytest.mark.parametrize("location", ["local-host", "public-host", "local-request", "public-response", "segment"])
def test_q93_either_prior_intent_or_dispatch_forbids_resume2(resume2, location):
    root = resume2.world.root
    local, public = v.paths("a-code-e1-lr03-bs1-r1", "a-code-e1-resume1", root=root)
    host_local, host_public = measurement_host.paths("a-code-e1-resume1", root=root)
    path = {"local-host": host_local / "intent.json", "public-host": host_public / "intent.json",
            "local-request": local / "sample0/intents/uncertain.json",
            "public-response": public / "sample1/responses/saved.json",
            "segment": public / "segment-plan.json"}[location]
    resume2.world.put(path, {})
    with pytest.raises(ValueError, match="host intent|segment, request or answer"):
        resume2.prepare()
    assert resume2.world.calls == []


def test_q93_changed_guard_bytes_and_nonterminal_evidence_fail_closed(resume2):
    root = resume2.world.root
    path = measurement_host.paths("a-code-e1-resume1", root=root)[1] / "guard-state.json"
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="artifact bytes changed"):
        resume2.prepare()


def test_q93_no_third_operation_or_successor_chain(resume2):
    world = resume2.world
    with pytest.raises(ValueError, match="two named resume2"):
        v.prepare(world.settings, world.cid, "a-extract-e1-resume3", world.lifecycle_ref,
            root=world.root, failure_correction_reference=world.correction_ref,
            prior_operation_reference=resume2.receipt_ref)
    value = resume2.prepare()
    ref = v.publish(value, root=world.root)
    # A new old-operation intent after registration blocks every later load.
    host_local = measurement_host.paths("a-code-e1-resume1", root=world.root)[0]
    world.put(host_local / "intent.json", {})
    with pytest.raises(ValueError, match="host intent"):
        v.load(ref, root=world.root, settings=world.settings)
    assert world.calls == []


def test_q93_changed_missing_ordinals_cannot_replace_old_registration(resume2):
    world = resume2.world
    world.prior(indices=(7,))
    correction = json.loads((world.root / world.correction_ref["path"]).read_bytes())
    correction["unchanged_facts"]["sample0_saved_first_answers"] = 4
    world.correction_ref = world.put(world.root / world.correction_ref["path"], correction)
    with pytest.raises(ValueError, match="changes prior answers"):
        resume2.prepare()
