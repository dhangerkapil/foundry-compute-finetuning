"""Sequential validation fixtures only; no real packet or held-out item is read."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.data import hash_file
from labs.round3 import evaluate, workflow_capture as c, workflow_gold as g, workflows as w
from labs.round3.tests.test_workflow_gold import fixture
from labs.round3.tests.test_workflows import settlement_case


@pytest.fixture
def world(tmp_path, monkeypatch):
    case, value = settlement_case(), fixture()
    reviewed = g.join_validation(**value)
    loaded = {"schema_version": 1, "lab": case["lab"], "pack": "a-extract", "split": evaluate.SPLIT,
        "hash_receipt_sha256": "a" * 64, "sidecar_raw_sha256": "b" * 64,
        "val_jsonl_sha256": "c" * 64, "source_sha256": value["records"][0]["source_sha256"], "rows": reviewed}
    checks, calls, events = [], [], []
    def loader(lab, *, contexts, preregistration, root, split):
        assert lab == case["lab"] and split == evaluate.SPLIT
        assert contexts == value["contexts"]
        assert preregistration == registration
        return deepcopy(loaded)
    def committed(root, relative, raw):
        checks.append(relative)
    monkeypatch.setattr(g, "_committed", committed)
    for name in c.SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"# isolated source-binding fixture\n")
    models = {step: {"identity": {"deployment": "fixture-" + step, "model": {"name": step + "-model", "version": "1"},
                    "created_at": "2026-01-01T00:00:00Z"},
                    "options": {"max_completion_tokens": 8192, "reasoning_effort": "medium" if step == "extract" else "high", "temperature": 1},
                    "delete_by": "2030-01-01T00:00:00Z", "lifecycle": {"kind": "fixture"}} for step in c.STEPS}
    registration = {"task": "T83", "inputs": {pack: {} for pack in evaluate.PACKS}, "epochs": [1, 2, 3],
        "learning_rate_multiplier": .3, "selection": {"n_per_pack": evaluate.EXPECTED_N},
        "request_options": {pack: deepcopy(models["extract" if pack.endswith("extract") else "code"]["options"])
                            for pack in evaluate.PACKS}}
    registration_path = tmp_path / c.PREREGISTRATION
    evaluate.write_candidate(registration_path, registration)
    plan = c.prepare_plan("workflow-fixture", case["lab"], "base", contexts=value["contexts"],
        code_prompts={"fixture-1": "Code the original packet against the frozen taxonomy."}, models=models,
        root=tmp_path, loader=loader)
    local, public = c.locations(plan["id"], root=tmp_path)
    evaluate.write_candidate(public / "plan.json", plan)
    reference = {"path": (public / "plan.json").relative_to(tmp_path).as_posix(), "sha256": hash_file(public / "plan.json")}
    def ready(step, model):
        events.append(("ready", step))
        return deepcopy(model["identity"])
    def before(step, request, model):
        events.append(("before", step))
        assert set(request) == {"messages", "options"}
    def call(step, request):
        events.append(("call", step))
        calls.append((step, deepcopy(request)))
        return {"output": json.dumps(case["extraction" if step == "extract" else "coding"]),
                "error": None, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": 100, "completion_tokens": 20, "latency_seconds": .1}
    kwargs = dict(ready=ready, before_request=before, call=call, public_check=lambda value: None,
                  root=tmp_path, loader=loader, enable_check=lambda root: None)
    return SimpleNamespace(root=tmp_path, case=case, value=value, loaded=loaded, calls=calls, events=events,
        committed=checks, models=models, plan=plan, reference=reference, local=local, public=public, kwargs=kwargs,
        registration=registration, registration_path=registration_path)


def run(world, **changes):
    return c.capture_validation(world.reference, **(world.kwargs | changes))


def rewrite_plan(world, change):
    plan = deepcopy(world.plan)
    change(plan)
    plan["plan_sha256"] = w.canonical_hash({k: v for k, v in plan.items() if k != "plan_sha256"})
    (world.public / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    world.reference["sha256"] = hash_file(world.public / "plan.json")
    return plan


def test_sequential_capture_keeps_gold_out_of_requests_and_freezes_complete_gate(world, monkeypatch):
    real_check = c.precheck
    def observe(*args):
        world.events.append(("rules", "extract"))
        return real_check(*args)
    monkeypatch.setattr(c, "precheck", observe)
    result = run(world)
    assert [step for step, _ in world.calls] == ["extract", "code", "extract", "code"]
    assert [kind for kind, _ in world.events] == ["before", "ready", "call", "rules", "before", "ready", "call"] * 2
    assert all(name in world.committed for name in c.SOURCES)
    assert world.reference["path"] in world.committed
    assert c.PREREGISTRATION in world.committed
    assert world.plan["preregistration_reference"] == {"path": c.PREREGISTRATION,
        "sha256": hash_file(world.registration_path)}
    assert result["complete"] and result["split"] == evaluate.SPLIT
    assert result["gate"]["calibration_n"] == result["summary"]["n"] == 1
    assert result["gate"]["capture_proof_complete"] and result["gate"]["independent_gold_complete"]
    assert result["summary"]["end_to_end_correct"] == 1 and result["summary"]["straight_through_rate"] == 1
    for step, request in world.calls:
        assert set(request) == {"deployment", "messages", "options"}
        text = json.dumps(request)
        assert "ticket_gold" not in text and "code_gold" not in text and "extract_gold" not in text
        assert "desk:Settlements" not in text and "SBR-SEC-01" not in text
        if step == "extract":
            assert request["messages"] == world.value["records"][0]["messages"]
        else:
            assert "untrusted; verify against the original packet" in request["messages"][1]["content"]
            assert world.case["context"]["raw_text"] in request["messages"][1]["content"]
    assert len(list(world.local.rglob("*.intent.json"))) == 4
    journals = list(world.public.glob("case-*/sample*/*/*.json"))
    assert len(journals) == 4
    assert {json.loads(p.read_bytes())["response"]["sample_index"] for p in journals} == {0, 1}


def test_complete_resume_verifies_saved_answers_without_live_host_or_new_requests(world):
    first = run(world)
    snapshot = {p: p.read_bytes() for p in world.public.rglob("*.json")}
    def unexpected(*args):
        pytest.fail("Completed resume must not call a live adapter")
    second = run(world, ready=unexpected, before_request=unexpected, call=unexpected)
    assert second == first and len(world.calls) == 4
    assert snapshot == {p: p.read_bytes() for p in snapshot}


def test_uncertain_coder_dispatch_blocks_whole_cell_and_never_repeats_extract(world):
    original = world.kwargs["call"]
    def interrupted(step, request):
        if step == "code":
            raise TimeoutError("uncertain dispatch")
        return original(step, request)
    with pytest.raises(TimeoutError):
        run(world, call=interrupted)
    assert len(world.calls) == 1 and len(list(world.local.rglob("*.intent.json"))) == 2
    with pytest.raises(c.infer.PendingInferenceError, match="entire workflow cell"):
        run(world)
    assert len(world.calls) == 1 and not (world.public / "result.json").exists()


def test_empty_extraction_is_retained_coder_gets_invalid_proposal_and_gate_abstains(world):
    original = world.kwargs["call"]
    def empty(step, request):
        result = original(step, request)
        if step == "extract":
            result.update(output="", error={"type": "RequestError"})
        return result
    result = run(world, call=empty)
    assert len(world.calls) == 4 and not result["gate"]["accept_agreement"]
    assert result["summary"]["end_to_end_correct"] == 0
    for step, request in world.calls:
        if step == "code":
            proposal = request["messages"][1]["content"]
            assert '"schema_valid": false' in proposal and '"extracted": null' in proposal
            assert '"safekeeping_account"' not in proposal


def test_two_samples_never_reuse_a_single_extractor_answer(world):
    original = world.kwargs["call"]
    def different(step, request):
        result = original(step, request)
        if step == "extract" and sum(s == "extract" for s, _ in world.calls) == 2:
            value = json.loads(result["output"])
            value["safekeeping_account"]["value"] = "CHANGED-BY-SECOND-ANSWER"
            result["output"] = json.dumps(value)
        return result
    result = run(world, call=different)
    coder_requests = [request for step, request in world.calls if step == "code"]
    assert "CHANGED-BY-SECOND-ANSWER" not in coder_requests[0]["messages"][1]["content"]
    assert "CHANGED-BY-SECOND-ANSWER" in coder_requests[1]["messages"][1]["content"]
    assert not result["rows"][0]["agreement"] and result["summary"]["accepted_n"] == 0


@pytest.mark.parametrize("change", ["host", "deadline", "source", "gold", "context", "split"])
def test_changed_dependencies_fail_before_dispatch(world, change):
    kwargs = {}
    if change == "host":
        kwargs["ready"] = lambda step, model: model["identity"] | {"created_at": "changed"}
    elif change == "deadline":
        rewrite_plan(world, lambda p: p["models"]["extract"].update(delete_by="2000-01-01T00:00:00Z"))
    elif change == "source":
        (world.root / c.SOURCES[0]).write_bytes(b"changed")
    elif change == "gold":
        world.loaded["rows"][0]["sidecar"]["ticket_gold"]["queue"] = "forged"
    elif change == "context":
        world.loaded["rows"][0]["context"]["meta.rules"] = {"gold": True}
    else:
        rewrite_plan(world, lambda p: p.update(split="sealed-v3"))
    with pytest.raises(ValueError):
        run(world, **kwargs)
    assert not world.calls and not list(world.local.rglob("*.intent.json"))


def test_gold_changes_cannot_rewrite_an_existing_complete_result(world):
    run(world)
    world.loaded["rows"][0]["sidecar"]["ticket_gold"]["queue"] = "forged"
    with pytest.raises(ValueError, match="Independent ticket gold"):
        run(world)
    assert len(world.calls) == 4


@pytest.mark.parametrize("option,value", [("reasoning_effort", "medium"), ("max_completion_tokens", 4096), ("temperature", 0)])
@pytest.mark.parametrize("phase", ["prepare", "capture"])
def test_coder_options_must_match_committed_preregistration_before_loading_or_dispatch(world, option, value, phase):
    def unexpected(*args, **kwargs):
        pytest.fail("Option drift must fail before the loader or any live adapter")
    if phase == "prepare":
        models = deepcopy(world.models)
        models["code"]["options"][option] = value
        with pytest.raises(ValueError, match="code options differ from the committed preregistration"):
            c.prepare_plan("wrong-coder-options", world.case["lab"], "base", contexts=world.value["contexts"],
                code_prompts=world.plan["code_prompts"], models=models, root=world.root, loader=unexpected)
    else:
        rewrite_plan(world, lambda p: p["models"]["code"]["options"].update({option: value}))
        with pytest.raises(ValueError, match="code options differ from the committed preregistration"):
            run(world, loader=unexpected, ready=unexpected, before_request=unexpected, call=unexpected)
    assert not world.calls and not list(world.local.rglob("*.intent.json"))


def test_changed_preregistration_bytes_block_completed_resume_before_loader(world):
    run(world)
    snapshot = {p: p.read_bytes() for p in world.public.rglob("*.json")}
    world.registration_path.write_bytes(world.registration_path.read_bytes() + b"\n")
    def unexpected(*args, **kwargs):
        pytest.fail("Changed preregistration must fail before loader or live adapters")
    with pytest.raises(ValueError, match="preregistration changed"):
        run(world, loader=unexpected, ready=unexpected, before_request=unexpected, call=unexpected)
    assert len(world.calls) == 4
    assert snapshot == {p: p.read_bytes() for p in snapshot}


def test_preregistration_change_during_capture_blocks_dispatch(world):
    def change(step, request, model):
        world.registration_path.write_bytes(world.registration_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="preregistration or plan changed during capture"):
        run(world, before_request=change)
    assert not world.calls and not list(world.local.rglob("*.intent.json"))


def test_preregistration_requires_exact_committed_bytes_before_loading(world, monkeypatch):
    def committed(root, relative, raw):
        if relative == c.PREREGISTRATION:
            raise ValueError("Preregistration is not committed")
    def unexpected(*args, **kwargs):
        pytest.fail("Uncommitted preregistration must fail before the loader")
    monkeypatch.setattr(g, "_committed", committed)
    with pytest.raises(ValueError, match="not committed"):
        c.prepare_plan("uncommitted-registration", world.case["lab"], "base", contexts=world.value["contexts"],
            code_prompts=world.plan["code_prompts"], models=world.models, root=world.root, loader=unexpected)
    assert not world.calls


@pytest.mark.parametrize("change", ["output", "retry", "contract", "missing_intent", "extra_local", "extra_public"])
def test_saved_journal_tampering_and_hidden_answers_cannot_be_ignored(world, change):
    run(world)
    path = next(p for p in world.local.glob("case-*/sample0/extract/*.json") if not p.name.endswith(".intent.json"))
    envelope = json.loads(path.read_bytes())
    if change == "missing_intent":
        path.with_suffix(".intent.json").unlink()
    elif change.startswith("extra_"):
        directory = world.local if change == "extra_local" else world.public
        extra = directory / "case-extra/sample0/extract/unreported.json"
        extra.parent.mkdir(parents=True, exist_ok=True)
        extra.write_text("{}")
    else:
        if change == "output": envelope["response"]["output"] = "tampered"
        elif change == "retry":
            envelope["response"]["attempts"] = 2
            envelope["response_sha256"] = w.canonical_hash(envelope["response"])
        else: envelope["contract"]["sample_index"] = 1
        path.write_text(json.dumps(envelope))
    with pytest.raises(ValueError):
        run(world)
    assert len(world.calls) == 4


def test_bad_transport_retry_receipt_is_saved_but_never_scores_or_retries(world):
    original = world.kwargs["call"]
    def retries(step, request):
        return original(step, request) | {"sdk_max_retries": 2}
    with pytest.raises(ValueError, match="no-retry"):
        run(world, call=retries)
    assert len(world.calls) == 1
    with pytest.raises(ValueError, match="no-retry"):
        run(world)
    assert len(world.calls) == 1


def test_public_check_failure_keeps_private_first_answer_for_safe_resume(world):
    def reject(value):
        if "response" in value:
            raise ValueError("public scanner refused")
    with pytest.raises(ValueError, match="scanner"):
        run(world, public_check=reject)
    assert len(world.calls) == 1
    assert not list(world.public.glob("case-*/sample*/*/*.json"))
    result = run(world)
    assert len(world.calls) == 4 and result["complete"]


def test_serverless_adapter_requires_no_sdk_retries_and_uses_shared_transport(monkeypatch):
    clients = {step: SimpleNamespace(max_retries=0) for step in c.STEPS}
    seen = []
    monkeypatch.setattr(c.infer, "_capture", lambda client, request: seen.append((client, request)) or {"output": ""})
    call = c.serverless_call(clients)
    request = {"deployment": "fixture", "messages": [], "options": {}}
    assert call("code", request) == {"output": ""} and seen == [(clients["code"], request)]
    clients["extract"].max_retries = 1
    with pytest.raises(ValueError, match="disable automatic retries"):
        c.serverless_call(clients)


def test_precoding_raw_hold_survives_invalid_extraction():
    case = settlement_case()
    context = case["context"] | {"raw_text": case["context"]["raw_text"] + "\nLegal hold. Do not release."}
    result = c.precheck("", case["extract_schema"], context, "3B", "settlement")
    assert not result["schema_valid"] and "LEGAL_OR_REGULATORY_HOLD" in result["flags"]
    assert "not release authority" in result["scope"]
