from pathlib import Path
from copy import deepcopy
import json
import time
from types import SimpleNamespace

import pytest

from labs.round2.infer import PendingInferenceError
from labs.round3 import capture


def case():
    return {"id": "case1", "source_sha256": "source", "binding_sha256": "bound",
            "messages": [{"role": "user", "content": "invented packet"}],
            "request_options": {"max_completion_tokens": 8192}}


def plan():
    return {"identity": {"deployment": "candidate-host"}}


def test_cached_answer_never_dispatches_again(tmp_path):
    calls = []
    first, path = capture.sample_once(case(), 0, plan(), tmp_path,
        call=lambda c: calls.append(c) or {"output": "", "error": None}, before_call=lambda: None)
    second, _ = capture.sample_once(case(), 0, plan(), tmp_path,
        call=lambda _: pytest.fail("duplicate dispatch"), before_call=lambda: pytest.fail("cached check"))
    assert first == second
    assert len(calls) == 1
    assert path.is_file()
    assert first["response"]["output"] == ""


def test_crashed_dispatch_blocks_entire_cell(tmp_path):
    def interrupted(_):
        raise RuntimeError("interrupted after request may have been sent")
    with pytest.raises(RuntimeError):
        capture.sample_once(case(), 0, plan(), tmp_path, call=interrupted, before_call=lambda: None)
    with pytest.raises(PendingInferenceError):
        capture.assert_resolved(tmp_path)
    with pytest.raises(PendingInferenceError):
        capture.sample_once(case(), 0, plan(), tmp_path,
            call=lambda _: pytest.fail("replayed uncertain request"), before_call=lambda: None)


def test_two_predeclared_samples_have_distinct_journals(tmp_path):
    first, _ = capture.sample_once(case(), 0, plan(), tmp_path,
        call=lambda _: {"output": "first"}, before_call=lambda: None)
    second, _ = capture.sample_once(case(), 1, plan(), tmp_path,
        call=lambda _: {"output": "second"}, before_call=lambda: None)
    assert first["response"]["sample_id"] != second["response"]["sample_id"]
    assert len(list((tmp_path / "responses").glob("*.json"))) == 2
    with pytest.raises(ValueError):
        capture.sample_once(case(), 2, plan(), tmp_path, call=lambda _: {}, before_call=lambda: None)


def test_refused_predispatch_check_writes_no_intent(tmp_path):
    def stopped():
        raise ValueError("host no longer ready")
    with pytest.raises(ValueError):
        capture.sample_once(case(), 0, plan(), tmp_path, call=lambda _: {}, before_call=stopped)
    assert not list(tmp_path.rglob("*.json"))


@pytest.fixture
def recovery_world(tmp_path, monkeypatch):
    from labs.round3 import candidate_lineage, host
    cid = "a-extract-e1-lr03-bs1-r1"
    pack = "a-extract"
    layout = candidate_lineage.paths(cid, root=tmp_path)
    training = layout["training"]
    parameters = {"n_epochs": 1, "batch_size": 1, "learning_rate_multiplier": .3}
    schema = "data/schemas/round3/a-extract.dispute.schema.json"
    admission = {"pack": pack, "hyperparameters": parameters, "response": {"id": "ftjob-recovery"},
                 "schema_hashes": {schema: "d" * 64}}
    status = {"id": "ftjob-recovery", "status": "succeeded", "fine_tuned_model": "gpt-oss-20b-11.ft-recovery"}
    for filename, value in (("intent.json", {"fixture": True}), ("submit.json", admission),
                            ("status.json", status), ("summary.json", {"model": status["fine_tuned_model"]})):
        capture.train.save(training / filename, value)
    registration = tmp_path / "evidence/round3/preregistration.json"
    amendment = tmp_path / "evidence/round3/recovery/bs1-r1/amendment.json"
    capture.train.save(registration, {"registered": True})
    capture.train.save(amendment, {"batch_size": 1})
    lineage = {"candidate_id": cid, "original_candidate_id": cid.removesuffix("-bs1-r1"), "batch_size": 1,
        "model": status["fine_tuned_model"], "job_id": status["id"],
        "amendment_sha256": capture.hash_file(amendment), "recovery_contract_sha256": "c" * 64,
        "preregistration_sha256": capture.hash_file(registration), "preregistration_commit": "a" * 40,
        "training_bindings": {filename: capture.hash_file(training / filename)
                              for filename in ("intent.json", "submit.json", "status.json", "summary.json")}}
    adapter_calls = []
    def checked(candidate, *, root, settings=None, require_success=True):
        assert candidate == cid and root == tmp_path and require_success
        adapter_calls.append(candidate)
        return deepcopy({"admission": admission, "status": status, "lineage": lineage})
    monkeypatch.setattr(candidate_lineage, "checked_training", checked)
    monkeypatch.setattr(capture.train, "checked_admission", lambda *args: pytest.fail("Recovery used original admission path"))
    options = {"max_completion_tokens": 8192, "reasoning_effort": "medium", "temperature": 1}
    spec = {"request_options": {pack: options}}
    monkeypatch.setattr(capture.train, "preregistration", lambda: (deepcopy(spec), {
        "preregistration_sha256": lineage["preregistration_sha256"], "preregistration_commit": "a" * 40}))
    for name in capture.sources_for(cid):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed source fixture " + name)
    monkeypatch.setattr(capture.train, "committed_bytes", lambda path: "a" * 40)
    host_local = tmp_path / "fixture-host"
    capture.train.save(host_local / "state.json", {"delete_by_epoch": time.time() + 3600})
    monkeypatch.setattr(host, "paths", lambda candidate: (host_local, tmp_path / "fixture-host-public"))
    monkeypatch.setattr(host, "pacing_preflight", lambda *args, **kwargs: {"fits_remaining_window": True})
    monkeypatch.setattr(capture, "public_safe", lambda *args: None)
    monkeypatch.setattr(capture, "resource_lock", lambda *args: __import__("contextlib").nullcontext())
    capture.train.save(tmp_path / "evidence/lab00/prices.json", {"prices": {"tuned": {"input_per_million": .1, "output_per_million": .2}}})
    (tmp_path / "evidence/SPEND.md").write_bytes(b"# Spend\r\n")
    records = [{**case(), "id": str(index), "subtask": "dispute", "schema_sha256": "d" * 64,
                "binding_sha256": f"binding-{index}", "request_options": options} for index in range(300)]
    calls, candidates = [], []
    controls = {"before": lambda: None}
    class Pacer:
        def __init__(self, *args): pass
        def acquire(self, request): controls["before"]()
    monkeypatch.setattr(capture.infer, "QuotaPacer", Pacer)
    def answer(client, contract):
        calls.append(contract)
        return {"output": '{"fixture":true}', "prompt_tokens": 1, "completion_tokens": 1,
                "attempts": 1, "sdk_max_retries": 0, "error": None}
    monkeypatch.setattr(capture.infer, "_capture", answer)
    def build_candidate(**kwargs):
        candidates.append(kwargs)
        return {"candidate_id": kwargs["candidate_id"], "model": kwargs["model"], "fixture": True}
    monkeypatch.setattr(capture.evaluate, "build_candidate", build_candidate)
    identity = {"model": {"name": status["fine_tuned_model"]}, "deployment": "fsi-r3-recovery-validation", "rate_limits": []}
    return SimpleNamespace(root=tmp_path, cid=cid, settings=SimpleNamespace(), records=records, identity=identity,
        layout=layout, lineage=lineage, adapter_calls=adapter_calls, calls=calls, candidates=candidates,
        controls=controls, amendment=amendment)


def recovery_capture(world, index=0):
    return capture.capture(world.cid, root=world.root, settings=world.settings, sample_index=index,
        identity_reader=lambda settings, cid: world.identity, loader=lambda *args, **kwargs: deepcopy(world.records),
        enable_check=lambda root: None, client=object(), concurrency=1)


def test_recovery_capture_uses_separate_paths_full_candidate_and_bound_recipe(recovery_world):
    world = recovery_world
    receipt = recovery_capture(world)
    public = world.layout["validation_public"]
    saved_plan = capture.read(public / "plan.json")
    assert len(world.calls) == 300 and receipt["n"] == 300
    assert world.adapter_calls == [world.cid]
    assert world.candidates[0]["candidate_id"] == world.cid
    for key in capture.RECOVERY_PLAN_KEYS:
        assert saved_plan[key] == world.lineage[key]
    assert saved_plan["training_summary_sha256"] == world.lineage["training_bindings"]["summary.json"]
    assert set(saved_plan["source_hashes"]) == set(capture.RECOVERY_SOURCES)
    for ref in receipt["raw_references"]:
        assert ref["path"].startswith(f"evidence/round3/recovery/bs1-r1/validation/{world.cid}/sample0/")
        raw = capture.read(world.root / ref["path"])
        assert raw["contract"]["plan_sha256"] == capture.canonical_hash(saved_plan)
    assert not (world.root / "evidence/round3/validation").exists()
    assert not (world.root / "evidence/round3/training").exists()
    # No other epoch's files are needed to capture this successful candidate.
    assert len(list(world.layout["training"].parent.iterdir())) == 1
    assert recovery_capture(world) == receipt
    assert len(world.calls) == 300


def test_recovery_sample_one_cannot_publish_epoch_selection_candidate(recovery_world):
    receipt = recovery_capture(recovery_world, index=1)
    assert receipt["sample_index"] == 1 and len(recovery_world.calls) == 300
    assert recovery_world.candidates == []
    assert not (recovery_world.layout["validation_public"] / "candidate.json").exists()


def test_changed_recovery_amendment_blocks_dispatch_and_preserves_no_retry_rule(recovery_world):
    world = recovery_world
    world.controls["before"] = lambda: world.amendment.write_bytes(b'{"changed":true}')
    with pytest.raises(ValueError, match="lineage changed"):
        recovery_capture(world)
    assert world.calls == []
    assert not list(world.layout["validation_local"].rglob("intents/*.json"))


@pytest.mark.parametrize("cid", ["../a-extract-e1-lr03-bs1-r1", "a-extract-e4-lr03-bs1-r1", "a-extract-e1-lr03-bs1", 1])
def test_validation_candidate_namespace_rejects_ambiguous_ids(cid):
    with pytest.raises(ValueError, match="Unknown"):
        capture.paths(cid)
