"""Synthetic fixture contracts only; never read real sealed items or call Azure."""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import pytest

from fsi_ft.data import hash_file
from labs.round2 import infer
from labs.round3 import evaluate, heldout, workflow_capture as c, workflow_gold as g, workflow_heldout as h, workflows as w
from labs.round3.tests.test_workflow_capture import world as validation_world, rewrite_plan
from labs.round3.tests.test_workflows import submission_case, sidecar, capture_proof, SOURCE


def save(root, path, value):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, sort_keys=True), encoding="utf-8")
    return {"path": path, "sha256": hash_file(target)}


@pytest.fixture
def world(validation_world, monkeypatch):
    v = validation_world
    v.plan = rewrite_plan(v, lambda plan: plan.update(role="base-managed"))
    validation = c.capture_validation(v.reference, **v.kwargs)
    gate = validation["gate"]
    v.calls.clear()
    v.events.clear()
    for name in h.SOURCES:
        target = v.root / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"# isolated source-binding fixture\n")
    pack, code_pack = w.WORKFLOW_PACKS[v.case["lab"]]
    role = "base-managed"
    gate_ref = save(v.root, "evidence/round3/workflows/fixture-gate/gate.json", gate)
    sidecars = deepcopy(v.value["sidecars"])
    for row in sidecars:
        row["ingress"] = {k: value for k, value in v.case["context"].items() if k != "raw_text"}
    first = sidecars[0]
    review = {"schema_version": 1, "kind": "independent-workflow-gold-review", "split": h.SPLIT,
        "pack": pack, "author": first["provenance"]["author"], "reviewer": first["provenance"]["reviewer"],
        "verdict": "approve", "case_payloads": {row["case_id"]: w.canonical_hash(g.review_payload(row)) for row in sidecars}}
    review_ref = save(v.root, h.REVIEW_DIRECTORY + "fixture.json", review)
    for row in sidecars:
        row["provenance"]["review_receipt_sha256"] = review_ref["sha256"]
    sidecar_path = f"data/packs/{pack}/sealed-v3/workflow.meta.jsonl"
    target = v.root / sidecar_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(json.dumps(row) for row in sidecars) + "\n", encoding="utf-8")
    sidecar_ref = {"path": sidecar_path, "sha256": hash_file(target)}
    gold_ref = save(v.root, f"evidence/round3/workflow-gold/{pack}.sealed-v3.json", {
        "schema_version": 1, "kind": "workflow-sealed-gold-hashes", "split": h.SPLIT, "pack": pack,
        "sidecar": sidecar_ref, "reviews": [review_ref]})
    schema_path = f"data/schemas/round3/{code_pack}.settlement_break.schema.json"
    schema_ref = save(v.root, schema_path, v.case["code_schema"])
    prompt_path = f"data/prompts/round3/{code_pack}.settlement_break.system.txt"
    target = v.root / prompt_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(v.plan["code_prompts"]["fixture-1"], encoding="utf-8")
    evaluation = {"id": "evaluation-fixture", "phase": "workflow", "samples_per_item": 2,
        "plan_sha256": "e" * 64, "splits": [h.SPLIT], "workflows": [v.case["lab"]],
        "gates": {v.case["lab"]: {role: gate_ref}}, "joint_gold_files": {sidecar_path: sidecar_ref["sha256"]},
        "packs": {p: {"options": deepcopy(v.models[step]["options"]),
            "models": {role: {"status": "ready", "identity": deepcopy(v.models[step]["identity"]),
                              "delete_by": v.models[step]["delete_by"]}}}
            for step, p in zip(c.STEPS, (pack, code_pack), strict=True)}}
    evaluation["packs"][code_pack]["datasets"] = {h.SPLIT: {"contracts": {"settlement_break": {
        "schema": schema_path, "prompt": prompt_path}}, "files": {schema_path: schema_ref["sha256"], prompt_path: hash_file(target)}}}
    evaluation_ref = save(v.root, "evidence/round3/heldout/evaluation-fixture/plan.json", evaluation)
    commit = "1" * 40
    monkeypatch.setattr(heldout, "validate_plan_reference", lambda reference, *, root: (deepcopy(evaluation), commit))
    freeze = {"task": "T83", "plan_reference": evaluation_ref, "plan_sha256": evaluation["plan_sha256"],
              "plan_commit": commit, "phase": "workflow"}
    freeze_path = "outputs/round3/heldout/evaluation-fixture/freeze.json"
    save(v.root, freeze_path, freeze)
    records = deepcopy(v.value["records"])
    for record in records:
        record["split"] = h.SPLIT
        record["binding_sha256"] = evaluate.binding(record)
    reads = []
    def read_records(reference, requested_pack, split, *, role, root):
        reads.append((reference, requested_pack, split, role))
        assert requested_pack == pack and split == h.SPLIT
        return deepcopy(records)
    monkeypatch.setattr(heldout, "load_records", read_records)
    plan = h.prepare_plan("sealed-workflow-fixture", evaluation_ref, v.case["lab"], role,
        gold_reference=gold_ref, models=v.models, root=v.root)
    local, public = c.locations(plan["id"], root=v.root)
    reference = save(v.root, (public / "plan.json").relative_to(v.root).as_posix(), plan)
    kwargs = {k: value for k, value in v.kwargs.items() if k != "loader"}
    return SimpleNamespace(v=v, root=v.root, plan=plan, reference=reference, evaluation=evaluation,
        evaluation_ref=evaluation_ref, freeze=freeze, freeze_path=freeze_path, records=records,
        sidecars=sidecars, sidecar_ref=sidecar_ref, review=review, review_ref=review_ref,
        gold_ref=gold_ref, gate=gate, gate_ref=gate_ref, reads=reads, local=local, public=public, kwargs=kwargs)


def run(world, **kwargs):
    return h.capture(world.reference, **(world.kwargs | kwargs))


def test_preparation_never_opens_sealed_items(world):
    assert world.reads == []
    assert set(world.plan["source_hashes"]) == set(h.SOURCES)
    assert world.plan["gate_reference"] == world.gate_ref


def test_join_requires_independent_gold_and_preserves_exact_packet(world):
    result = h.load_cases(world.reference, root=world.root)
    assert result["expected_ids"] == ["fixture-1"]
    row = result["rows"][0]
    assert row["record"] == world.records[0]
    assert row["sidecar"] == world.sidecars[0]
    assert row["context"] == world.v.case["context"]
    assert result["gate"] == world.gate


@pytest.mark.parametrize("failure", ["source", "freeze", "sidecar", "review"])
def test_admission_rejects_changed_dependencies_before_packet_read(world, failure):
    if failure == "source":
        (world.root / h.SOURCES[-1]).write_bytes(b"changed")
    elif failure == "freeze":
        (world.root / world.freeze_path).unlink()
    else:
        ref = world.sidecar_ref if failure == "sidecar" else world.review_ref
        (world.root / ref["path"]).write_bytes(b"changed")
    with pytest.raises(ValueError):
        h.load_cases(world.reference, root=world.root)
    assert world.reads == []


def test_uncommitted_run_plan_rejected_before_packet_read(world, monkeypatch):
    def uncommitted(root, relative, raw):
        if relative == world.reference["path"]:
            raise ValueError("uncommitted")
    monkeypatch.setattr(g, "_committed", uncommitted)
    with pytest.raises(ValueError, match="uncommitted"):
        h.load_cases(world.reference, root=world.root)
    assert world.reads == []


def test_review_cannot_omit_a_sidecar_case(world):
    reviews = {world.review_ref["sha256"]: deepcopy(world.review)}
    reviews[world.review_ref["sha256"]]["case_payloads"] = {}
    with pytest.raises(ValueError, match="full sealed sidecar"):
        h._reviewed(world.sidecars, reviews, "a-extract")


@pytest.mark.parametrize("failure", ["source", "input", "context", "gold", "case_id"])
def test_sidecar_cannot_be_joined_to_changed_record(world, failure):
    record = world.records[0]
    if failure == "source": record["source_sha256"] = "9" * 64
    elif failure == "input": record["messages"][1]["content"] += "changed"
    elif failure == "gold": record["gold"]["quantity"]["value"] = "999"
    elif failure == "case_id": record["id"] = "another-case"
    else:
        world.sidecars[0]["ingress"]["market"] = "UK"
        with pytest.raises(ValueError, match="full sealed sidecar"):
            h._reviewed(world.sidecars, {world.review_ref["sha256"]: world.review}, "a-extract")
        return
    record["binding_sha256"] = evaluate.binding(record)
    with pytest.raises(ValueError):
        h.load_cases(world.reference, root=world.root)


def test_missing_adapters_do_not_open_data_or_claim_completion(world):
    result = h.capture(world.reference, root=world.root)
    assert result["complete"] is False and result["status"] == "not_complete"
    assert world.reads == []


def test_missing_sidecar_is_explicitly_incomplete_without_packet_read(world):
    (world.root / world.sidecar_ref["path"]).unlink()
    result = run(world)
    assert result["complete"] is False and result["status"] == "not_complete"
    assert world.reads == [] and world.v.calls == []


def test_capture_keeps_two_sequential_answers_and_applies_frozen_gate(world):
    result = run(world)
    assert [step for step, _ in world.v.calls] == ["extract", "code", "extract", "code"]
    assert result["complete"] and result["capture_complete"]
    assert result["summary"]["end_to_end_correct"] == 1
    assert result["summary"]["straight_through_at_fixed_precision"] == 1
    assert result["gate_sha256"] == world.gate["gate_sha256"]
    assert result["rows"][0]["split"] == h.SPLIT
    assert len(list(world.local.rglob("*.intent.json"))) == 4
    for step, request in world.v.calls:
        assert set(request) == {"deployment", "messages", "options"}
        text = json.dumps(request)
        assert all(key not in text for key in ("ticket_gold", "code_gold", "extract_gold", "SBR-SEC-01"))
        if step == "code":
            assert "untrusted; verify against the original packet" in request["messages"][1]["content"]


def test_resume_keeps_answers_without_requerying_dead_hosts(world):
    first = run(world)
    def unexpected(*args):
        pytest.fail("Complete resume must not dispatch or require a live host")
    second = run(world, ready=unexpected, before_request=unexpected, call=unexpected)
    assert first == second and len(world.v.calls) == 4


def test_uncertain_dispatch_blocks_resume_without_retry(world):
    original = world.kwargs["call"]
    def interrupted(step, request):
        if step == "code":
            raise RuntimeError("connection lost after possible dispatch")
        return original(step, request)
    with pytest.raises(RuntimeError):
        run(world, call=interrupted)
    count = len(world.v.calls)
    with pytest.raises(infer.PendingInferenceError):
        run(world)
    assert len(world.v.calls) == count


def test_error_answer_stays_in_denominator_and_gate_is_not_recalibrated(world):
    original = world.kwargs["call"]
    def error(step, request):
        if step == "extract":
            return {"output": "", "error": "fixture error", "attempts": 1, "sdk_max_retries": 0}
        return original(step, request)
    result = run(world, call=error)
    assert result["summary"]["n"] == 1 and result["summary"]["end_to_end_correct"] == 0
    assert result["summary"]["accepted_n"] == 0
    assert result["gate_sha256"] == world.gate["gate_sha256"]


def test_missing_role_is_explicit_in_report(world):
    result = run(world)
    report = h.report({"base-managed": result}, gates={"base-managed": world.gate},
                      expected_roles=("base-managed", "round3"))
    assert not report["complete"]
    assert report["roles"]["round3"]["status"] == "not_complete"
    assert report["paired_95_intervals"] == {}


def test_report_rejects_dropped_case_even_with_rehashed_result(world):
    result = run(world)
    result["rows"] = []
    result = h._seal(result, "result_sha256")
    with pytest.raises(ValueError, match="complete declared"):
        h.report({"base-managed": result}, gates={"base-managed": world.gate}, expected_roles=("base-managed",))


def test_paired_report_matches_cases_and_keeps_frozen_acceptance(world):
    base = run(world)
    v = world.v
    plan = c.prepare_plan("workflow-second-validation", v.case["lab"], "round3",
        contexts=v.value["contexts"], code_prompts=v.plan["code_prompts"], models=v.models,
        root=v.root, loader=v.kwargs["loader"])
    _, public = c.locations(plan["id"], root=v.root)
    reference = save(v.root, (public / "plan.json").relative_to(v.root).as_posix(), plan)
    validation = c.capture_validation(reference, **v.kwargs)
    gate = validation["gate"]
    gate_ref = save(v.root, "evidence/round3/workflows/second-gate/gate.json", gate)
    world.evaluation["gates"][v.case["lab"]]["round3"] = gate_ref
    for cell in world.evaluation["packs"].values():
        cell["models"]["round3"] = deepcopy(cell["models"]["base-managed"])
    plan = h.prepare_plan("sealed-workflow-second", world.evaluation_ref, v.case["lab"], "round3",
        gold_reference=world.gold_ref, models=v.models, root=v.root)
    _, public = c.locations(plan["id"], root=v.root)
    reference = save(v.root, (public / "plan.json").relative_to(v.root).as_posix(), plan)
    after = h.capture(reference, **world.kwargs)
    report = h.report({"base-managed": base, "round3": after},
        gates={"base-managed": world.gate, "round3": gate}, expected_roles=("base-managed", "round3"))
    assert report["scope_complete"] and not report["complete"]
    assert report["statistics"]["confidence"] == .95
    assert set(report["paired_95_intervals"]["round3"]) >= {"end_to_end_correct", "straight_through_rate"}
    assert report["roles"]["round3"]["summary"]["observed_precision"] == 1


def test_saved_report_rebuilds_raw_answers_and_exact_case_set(world):
    result = run(world)
    ref = {"path": (world.public / "result.json").relative_to(world.root).as_posix(),
           "sha256": hash_file(world.public / "result.json")}
    replay, gate = h.load_result(ref, root=world.root)
    assert replay == result and gate == world.gate
    report = h.report_saved({"base-managed": ref}, root=world.root, expected_roles=("base-managed",))
    assert not report["complete"] and report["source_verification"] == "replayed saved first answers"
    assert set(report["roles"]) == set(heldout.ROLES)


def test_saved_report_rejects_forged_ticket_after_result_hashes_are_recomputed(world):
    result = run(world)
    case_ref = result["case_references"][0]
    value = json.loads((world.root / case_ref["path"]).read_bytes())
    value["predictions"][0]["ticket"]["queue"] = "forged-queue"
    case_ref["sha256"] = save(world.root, case_ref["path"], value)["sha256"]
    result = h._seal(result, "result_sha256")
    ref = save(world.root, (world.public / "result.json").relative_to(world.root).as_posix(), result)
    with pytest.raises(ValueError, match="does not reproduce"):
        h.load_result(ref, root=world.root)


def test_saved_report_rejects_an_unreported_extra_answer(world):
    run(world)
    ref = {"path": (world.public / "result.json").relative_to(world.root).as_posix(),
           "sha256": hash_file(world.public / "result.json")}
    folder = world.public / "case-extra/sample0/extract"
    folder.mkdir(parents=True)
    (folder / "extra.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="Unreported first answer"):
        h.load_result(ref, root=world.root)


def test_incomplete_cell_keeps_exact_reason_in_report(world):
    incomplete = h.capture(world.reference, root=world.root)
    report = h.report({"base-managed": incomplete}, gates={}, expected_roles=("base-managed", "round3"))
    assert not report["complete"]
    assert report["roles"]["base-managed"]["reason"] == incomplete["reason"]
    assert report["paired_95_intervals"] == {}


def test_pacing_callback_cannot_extend_the_immutable_host_window(world, monkeypatch):
    from datetime import datetime
    frozen = datetime.fromisoformat(world.plan["models"]["extract"]["delete_by"].replace("Z", "+00:00")).timestamp()
    monkeypatch.setattr(h.time, "time", lambda: frozen - 100)
    def mutate(step, request, model):
        model["delete_by"] = "2099-01-01T00:00:00Z"
    with pytest.raises(ValueError, match="immutable host window"):
        run(world, before_request=mutate)
    assert world.v.calls == []


def test_public_validator_cannot_mutate_the_plan_or_answer(world):
    def mutate(value):
        if isinstance(value, dict):
            value.clear()
    result = run(world, public_check=mutate)
    assert result["complete"] and len(world.v.calls) == 4


def test_changed_source_during_pacing_stops_before_dispatch(world):
    def mutate(step, request, model):
        (world.root / h.SOURCES[-1]).write_bytes(b"changed after initial admission")
    with pytest.raises(ValueError, match="changed during capture"):
        run(world, before_request=mutate)
    assert world.v.calls == []


def test_submission_capture_remains_incomplete_without_appetite_stage(tmp_path, monkeypatch):
    case = submission_case()
    del case["appetite_output"]
    gold = sidecar(case)
    # Hand-written expected intake ticket for this fixture, not adapter output.
    gold["ticket_gold"] = {"queue": "submission-intake-review", "computed_totals": deepcopy(case["extraction"]["totals"]),
        "loss_years_reported": 5, "subtask": "submission", "proposed_codes": ["LOB-CP"], "flags": [],
        "missing_fields": [], "inconsistencies": [], "source_references": {},
        "action": "prepare intake for a person; no coverage, liability, underwriting or payment decision",
        "appetite_advisory": None, "stp": False}
    prediction = w.adapt(**case)
    proof = capture_proof(case)
    validation_row = w.score_case(case_id="fixture-1", source_sha256=SOURCE, split=evaluate.SPLIT, role="base",
        prediction=prediction, repeat=deepcopy(prediction), extract_schema=case["extract_schema"], code_schema=case["code_schema"],
        sidecar=gold, capture_proof=proof)
    gate = w.freeze_gate([validation_row], expected_ids=["fixture-1"], role="base")
    models = {step: {"identity": json.loads(proof["steps"][step][0]["raw_json"])["contract"]["identity"],
                    "options": {"max_completion_tokens": 8192}, "lifecycle": {"kind": "fixture"},
                    "delete_by": "2030-01-01T00:00:00Z"} for step in c.STEPS}
    plan = {"id": "submission-missing-appetite", "lab": "3D", "role": "base", "models": models,
            "plan_sha256": "d" * 64, "gate_reference": {"path": "fixture-gate.json", "sha256": "e" * 64}}
    record = {"id": "fixture-1", "pack": "b-extract", "split": h.SPLIT, "subtask": "submission",
              "source_sha256": SOURCE, "schema": case["extract_schema"],
              "messages": [{"role": "system", "content": "Extract the grounded workflow facts."},
                           {"role": "user", "content": case["context"]["raw_text"]}]}
    loaded = {"plan": plan, "gate": gate, "expected_ids": ["fixture-1"], "rows": [{"record": record,
        "context": case["context"], "sidecar": gold, "code_schema": case["code_schema"],
        "code_prompt": proof["code_system_prompt"], "workflow_contract": proof["workflow_contract"]}]}
    monkeypatch.setattr(h, "load_cases", lambda *args, **kwargs: deepcopy(loaded))
    monkeypatch.setattr(h, "_unchanged", lambda *args, **kwargs: None)
    calls = []
    def call(step, request):
        calls.append(step)
        return {"output": json.dumps(case["extraction" if step == "extract" else "coding"]),
                "error": None, "attempts": 1, "sdk_max_retries": 0}
    result = h.capture({"path": "fixture-plan.json", "sha256": "f" * 64}, root=tmp_path,
        ready=lambda step, model: model["identity"], before_request=lambda *args: None,
        call=call, public_check=lambda value: None, enable_check=lambda root: None)
    assert calls == ["extract", "code", "extract", "code"]
    assert result["capture_complete"] and not result["complete"]
    assert result["remaining"] == ["Two genuine appetite responses and independent appetite target"]
    assert result["summary"]["straight_through_rate"] == 0
