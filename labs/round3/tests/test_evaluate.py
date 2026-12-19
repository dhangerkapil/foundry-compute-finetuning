"""Selection leakage, first-answer, pairing and acceptance-gate regressions."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round3 import evaluate as ev


def spec():
    return {"task": "T83", "epochs": [1, 2, 3], "learning_rate_multiplier": 0.3,
            "selection": {"n_per_pack": 300},
            "inputs": {pack: {} for pack in ev.PACKS},
            "request_options": {pack: {"reasoning_effort": "medium" if pack.endswith("extract") else "high",
                "max_completion_tokens": 8192, "temperature": 1} for pack in ev.PACKS}}


def record(index=0, *, pack="a-extract", gold=None, schema=None, split=ev.SPLIT):
    gold = gold if gold is not None else {f"f{i}": i for i in range(10)}
    schema = schema or {"type": "object", "properties": {k: {"type": "integer"} for k in gold},
                        "required": list(gold), "additionalProperties": False}
    row = {"id": f"{pack}-{index}", "pack": pack, "split": split, "subtask": "one" if index % 2 else "two",
           "messages": [{"role": "system", "content": "Return the exact object"},
                        {"role": "user", "content": f"Case {index}"}],
           "gold": gold, "schema": schema, "source_sha256": "a" * 64,
           "schema_sha256": canonical_hash(schema), "request_options": spec()["request_options"][pack]}
    row["binding_sha256"] = ev.binding(row)
    return row


def response(value, *, error=None, sample=0, sample_id="sample-0"):
    return {"output": value if isinstance(value, str) else json.dumps(value), "error": error,
            "attempts": 1, "sdk_max_retries": 0, "sample_index": sample, "sample_id": sample_id}


def scored(rec, value=None, **kw):
    return ev.score_response(rec, response(rec["gold"] if value is None else value, **kw))


def seal(value, field):
    value[field] = canonical_hash({k: v for k, v in value.items() if k != field})
    return value


def candidate(tmp_path, records, epoch, *, correct_fields=10, invalid=0, status="complete"):
    responses, refs = [], []
    pack = records[0]["pack"]
    cid, job_id, model = f"{pack}-e{epoch}-lr03", f"ftjob-{epoch}", f"model-{epoch}"
    def publish(relative, value):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return {"path": relative, "sha256": ev.digest(path)}
    reg_ref = publish("evidence/round3/preregistration.json", spec())
    commit = "a" * 40
    admission_ref = publish(f"evidence/round3/training/{cid}/submit.json", {
        "task": "T83", "candidate_id": cid, "pack": pack,
        "preregistration_sha256": reg_ref["sha256"], "preregistration_commit": commit,
        "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": 0.3},
        "response": {"id": job_id}})
    status_ref = publish(f"evidence/round3/training/{cid}/status.json", {
        "id": job_id, "status": "succeeded" if status == "complete" else "failed", "fine_tuned_model": model})
    sources = {}
    for source in ev.CAPTURE_SOURCES:
        path = tmp_path / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Frozen fixture for " + source, encoding="utf-8")
        sources[source] = ev.digest(path)
    plan = {"task": "T83", "candidate_id": cid, "pack": pack, "split": ev.SPLIT,
        "preregistration_sha256": reg_ref["sha256"], "preregistration_commit": commit,
        "job_id": job_id, "model": model, "identity": {"model": {"name": model}, "deployment": "fsi-" + cid},
        "options": spec()["request_options"][pack], "source_hashes": sources,
        "records_sha256": canonical_hash([r["binding_sha256"] for r in records]),
        "training_admission_sha256": admission_ref["sha256"], "training_status_sha256": status_ref["sha256"]}
    plan_ref = publish(f"evidence/round3/validation/{cid}/plan.json", plan) if status == "complete" else None
    rows = records if status == "complete" else []
    for index, rec in enumerate(rows):
        pred = {key: val if i < correct_fields else -1 for i, (key, val) in enumerate(rec["gold"].items())}
        contract = {"plan_sha256": canonical_hash(plan), "record_id": rec["id"],
            "source_sha256": rec["source_sha256"], "binding_sha256": rec["binding_sha256"],
            "sample_index": 0, "messages": rec["messages"], "options": rec["request_options"],
            "deployment": plan["identity"]["deployment"], "identity_sha256": canonical_hash(plan["identity"])}
        ans = response("" if index < invalid else pred, sample_id=canonical_hash(contract))
        envelope = {"contract": contract, "response": ans, "response_sha256": canonical_hash(ans)}
        raw_ref = publish(f"outputs/round3/validation/{cid}/{index}.json", envelope)
        refs.append({**raw_ref, "response_sha256": canonical_hash(ans)})
        responses.append(ans)
    return ev.build_candidate(pack=pack, epochs=epoch, job_id=job_id, model=model,
        records=rows, responses=responses, raw_references=refs, preregistration=spec(), root=tmp_path,
        status=status, failure={"type": "TrainingFailed"} if status == "failed" else None,
        capture_plan_reference=plan_ref, failure_reference=status_ref if status == "failed" else None)


def replace_terminal_state(tmp_path, value, state):
    """Rebind all hashes so rejection must use the status, not stale bytes."""
    reference = value["training_reference"]["status"]
    path = tmp_path / reference["path"]
    terminal = json.loads(path.read_text(encoding="utf-8"))
    terminal["status"] = state
    path.write_text(json.dumps(terminal), encoding="utf-8")
    reference["sha256"] = ev.digest(path)
    value["failure_reference"] = deepcopy(reference)
    value["failure"] = {"type": "TerminalTrainingFailure", "status": state}
    return seal(value, "candidate_sha256")


@pytest.mark.parametrize("state", ["cancelled", "canceled"])
def test_direct_candidate_builder_rejects_cancellation_as_training_failure(tmp_path, state):
    records = [record(i) for i in range(300)]
    old = replace_terminal_state(tmp_path, candidate(tmp_path, records, 1, status="failed"), state)
    with pytest.raises(ValueError, match="operational cancellation.*selection blocked"):
        ev.build_candidate(pack="a-extract", epochs=1, job_id=old["job_id"], model=old["model"],
            records=[], responses=[], raw_references=[], preregistration=spec(), root=tmp_path,
            status="failed", failure=old["failure"], failure_reference=old["failure_reference"])


@pytest.mark.parametrize("state", ["cancelled", "canceled"])
def test_cancelled_epoch_cannot_enter_selection_as_rehashed_legacy_failure(tmp_path, state):
    records = [record(i) for i in range(300)]
    pool = [candidate(tmp_path, records, epoch, status="failed") for epoch in (1, 2, 3)]
    pool[2] = replace_terminal_state(tmp_path, pool[2], state)
    with pytest.raises(ValueError, match="operational cancellation.*selection blocked"):
        ev.select_candidates(pool, spec(), root=tmp_path, records_by_pack={"a-extract": records})


@pytest.mark.parametrize("state", ["failed", "succeeded"])
def test_shared_completion_policy_keeps_actual_terminal_outcomes(state):
    assert ev.require_completed_training({"status": state}, candidate_id="a-extract-e1-lr03-bs1-r1") == state


def workflow(index=0, *, split=ev.SPLIT, correct=True, release=True, escalation=False, value=None):
    rec = record(index, split=split)
    a = scored(rec, value, sample=0, sample_id=f"{index}-0")
    b = scored(rec, value, sample=1, sample_id=f"{index}-1")
    return ev.workflow_case(case_id=str(index), split=split, workflow_id="3A", role="round3",
        samples_by_step={"extract": [a, b]}, joint_correct=correct,
        rules_allow_release=release, escalation=escalation)


def test_loader_refuses_held_out_before_any_file_open(monkeypatch):
    monkeypatch.setattr(Path, "read_bytes", lambda self: pytest.fail("opened a file"))
    monkeypatch.setattr(Path, "read_text", lambda self, **kw: pytest.fail("opened a file"))
    for split in ("sealed-v3", "test", "frozen-round1-test", "train", "../sealed-v3"):
        with pytest.raises(ValueError, match="Only a known pack"):
            ev.load_validation("a-extract", spec(), split=split)


def test_loader_checks_hash_gold_and_composition(tmp_path):
    reg = spec()
    records = [record(i) for i in range(300)]
    chats = [{"messages": [*r["messages"], {"role": "assistant", "content": json.dumps(r["gold"])}]} for r in records]
    metas = [{"id": r["id"], "pack": r["pack"], "split": "r3-val", "subtask": r["subtask"], "target": r["gold"]} for r in records]
    folder = tmp_path / "data/packs/a-extract/round3"
    folder.mkdir(parents=True)
    for name, data in (("val.jsonl", chats), ("val.meta.jsonl", metas)):
        (folder / name).write_text("\n".join(json.dumps(r) for r in data), encoding="utf-8")
    hashes = {name: ev.digest(folder / name) for name in ("val.jsonl", "val.meta.jsonl")}
    manifest = {"pack": "a-extract", "generator_version": "test", "sha256": hashes}
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    hashes["manifest.json"] = ev.digest(folder / "manifest.json")
    reg["inputs"]["a-extract"] = {"hashes": hashes, "sizes": {"val": 300}, "generator_version": "test",
                                  "subtask_counts": {"val": {"one": 150, "two": 150}}}
    schemas = tmp_path / "data/schemas/round3"
    schemas.mkdir(parents=True)
    for sub in ("one", "two"):
        (schemas / f"a-extract.{sub}.schema.json").write_text(json.dumps(records[0]["schema"]), encoding="utf-8")
    assert len(ev.load_validation("a-extract", reg, root=tmp_path)) == 300
    with (folder / "val.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(" ")
    with pytest.raises(ValueError, match="hash changed"):
        ev.load_validation("a-extract", reg, root=tmp_path)


def test_empty_error_and_invalid_object_keep_denominator_and_strict_sensitivity():
    rec = record()
    rows = [scored(rec, ""), scored(record(1), record(1)["gold"], error={"type": "Timeout"}),
            scored(record(2), {**record(2)["gold"], "extra": 1})]
    assert [r["invalid"] for r in rows] == [1, 1, 1]
    assert [r["empty"] for r in rows] == [1, 0, 0]
    assert [r["request_error"] for r in rows] == [0, 1, 0]
    assert all(r["record_exact"] == 0 for r in rows)
    assert rows[2]["field_f1"] > 0.9 and rows[2]["strict_field_f1"] == 0
    summary = ev.summarize(rows)["overall"]
    assert summary["n"] == 3 and summary["invalid_n"] == 3


def test_retried_answers_rejected():
    ans = response(record()["gold"])
    ans["attempts"] = 2
    with pytest.raises(ValueError, match="first answer"):
        ev.score_response(record(), ans)


def test_coding_uses_complete_label_set_and_keeps_first_code_diagnostic():
    rec = record(pack="b-code", gold={"code": ["A", "B"]}, schema={"type": "object",
        "properties": {"code": {"type": "array", "items": {"enum": ["A", "B"]}, "uniqueItems": True}},
        "required": ["code"], "additionalProperties": False})
    reversed_codes = scored(rec, {"code": ["B", "A"]})
    assert reversed_codes["code_exact"] == 1 and reversed_codes["code_set_f1"] == 1
    assert reversed_codes["primary_accuracy"] == 0
    partial = scored(rec, {"code": ["A"]})
    assert partial["code_exact"] == 0 and partial["primary_accuracy"] == 1
    assert partial["code_set_f1"] == pytest.approx(2 / 3)


def test_saved_scores_are_recomputed_from_first_raw_answer():
    row = scored(record(), "")
    row["record_exact"] = 1
    seal(row, "row_sha256")
    with pytest.raises(ValueError, match="Saved score differs"):
        ev.summarize([row])


def test_complete_grid_and_both_primary_metrics_control_selection(tmp_path):
    records = [record(i) for i in range(300)]
    e1 = candidate(tmp_path, records, 1, correct_fields=2)
    e2 = candidate(tmp_path, records, 2, correct_fields=9)
    e3 = candidate(tmp_path, records, 3, correct_fields=9)
    with pytest.raises(ValueError, match="complete registered"):
        ev.select_candidates([e1, e2], spec(), root=tmp_path, records_by_pack={"a-extract": records})
    selected = ev.select_candidates([e3, e1, e2], spec(), root=tmp_path,
        records_by_pack={"a-extract": records}, resamples=20)["selections"]["a-extract"]
    assert selected["selected_candidate_id"] == "a-extract-e2-lr03"
    first = next(r for r in selected["runs"] if r["epochs"] == 1)
    assert first["paired_delta_to_point_best"]["record_exact"]["ci_low"] == 0
    assert first["paired_delta_to_point_best"]["field_f1"]["ci_high"] < 0
    assert first["within_both_intervals"] is False


def test_gate_allows_two_invalid_and_retains_terminal_failure(tmp_path):
    records = [record(i) for i in range(300)]
    e1 = candidate(tmp_path, records, 1, invalid=3)
    e2 = candidate(tmp_path, records, 2, invalid=2)
    e3 = candidate(tmp_path, records, 3, status="failed")
    result = ev.select_candidates([e1, e2, e3], spec(), root=tmp_path,
        records_by_pack={"a-extract": records}, resamples=20)["selections"]["a-extract"]
    assert result["selected_candidate_id"] == "a-extract-e2-lr03"
    assert [(r["epochs"], r["eligible"]) for r in result["runs"]] == [(1, False), (2, True), (3, False)]
    assert result["runs"][2]["failure"] == {"type": "TrainingFailed"}
    raw = tmp_path / e2["rows"][0]["raw_reference"]["path"]
    raw.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="hash changed"):
        ev.select_candidates([e1, e2, e3], spec(), root=tmp_path, records_by_pack={"a-extract": records})


def test_all_failed_requests_fallback_without_exploratory_selection(tmp_path):
    records = [record(i) for i in range(300)]
    candidates = [candidate(tmp_path, records, epoch, status="failed") for epoch in (1, 2, 3)]
    result = ev.select_candidates(candidates, spec(), root=tmp_path,
        records_by_pack={"a-extract": records})["selections"]["a-extract"]
    assert result["status"] == "fallback_required" and result["selected"] is None
    assert len(result["runs"]) == 3


@pytest.mark.parametrize("change", ["model", "epochs", "sample"])
def test_candidate_rejects_model_epoch_or_second_sample_substitution(tmp_path, change):
    records = [record(i) for i in range(300)]
    original = candidate(tmp_path, records, 1)
    responses = [r["response"] for r in original["rows"]]
    references = [r["raw_reference"] for r in original["rows"]]
    if change == "sample":
        path = tmp_path / references[0]["path"]
        raw = json.loads(path.read_text(encoding="utf-8"))
        raw["contract"]["sample_index"] = 1
        raw["response"]["sample_index"] = 1
        raw["response"]["sample_id"] = canonical_hash(raw["contract"])
        raw["response_sha256"] = canonical_hash(raw["response"])
        path.write_text(json.dumps(raw), encoding="utf-8")
        responses[0] = raw["response"]
        references[0] = {"path": references[0]["path"], "sha256": ev.digest(path),
                         "response_sha256": raw["response_sha256"]}
    with pytest.raises(ValueError, match="Capture plan differs|own published capture-plan|Raw response request differs"):
        ev.build_candidate(pack="a-extract", epochs=2 if change == "epochs" else 1,
            job_id="ftjob-1", model="model-2" if change == "model" else "model-1",
            records=records, responses=responses, raw_references=references,
            preregistration=spec(), root=tmp_path, capture_plan_reference=original["capture_plan_reference"])


def test_selection_rechecks_plan_and_training_model_lineage(tmp_path):
    records = [record(i) for i in range(300)]
    candidates = [candidate(tmp_path, records, i) for i in (1, 2, 3)]
    changed = deepcopy(candidates[0])
    changed["model"] = "model-2"
    seal(changed, "candidate_sha256")
    with pytest.raises(ValueError, match="Capture plan differs"):
        ev.select_candidates([changed, *candidates[1:]], spec(), root=tmp_path,
            records_by_pack={"a-extract": records}, resamples=10)
    plan_path = tmp_path / candidates[0]["capture_plan_reference"]["path"]
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    plan["identity"]["deployment"] = "fsi-another-host"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    candidates[0]["capture_plan_reference"]["sha256"] = ev.digest(plan_path)
    seal(candidates[0], "candidate_sha256")
    with pytest.raises(ValueError, match="Raw response request differs"):
        ev.select_candidates(candidates, spec(), root=tmp_path, records_by_pack={"a-extract": records}, resamples=10)


def test_failed_candidate_requires_a_real_terminal_failure_receipt(tmp_path):
    records = [record(i) for i in range(300)]
    original = candidate(tmp_path, records, 1, status="failed")
    with pytest.raises(ValueError, match="exact terminal training failure"):
        ev.build_candidate(pack="a-extract", epochs=1, job_id="ftjob-1", model=None,
            records=[], responses=[], raw_references=[], preregistration=spec(), root=tmp_path,
            status="failed", failure={"type": "TrainingFailed"}, failure_reference=None)
    path = tmp_path / original["failure_reference"]["path"]
    path.write_text(json.dumps({"id": "ftjob-1", "status": "running"}), encoding="utf-8")
    with pytest.raises(ValueError, match="Training grid not completed"):
        ev.build_candidate(pack="a-extract", epochs=1, job_id="ftjob-1", model=None,
            records=[], responses=[], raw_references=[], preregistration=spec(), root=tmp_path,
            status="failed", failure={"type": "TrainingFailed"},
            failure_reference={"path": original["failure_reference"]["path"], "sha256": ev.digest(path)})


def test_candidate_publication_is_immutable(tmp_path):
    path = tmp_path / "candidate.json"
    ev.write_candidate(path, {"status": "failed"})
    ev.write_candidate(path, {"status": "failed"})
    with pytest.raises(ValueError, match="cannot be replaced"):
        ev.write_candidate(path, {"status": "complete"})


@pytest.mark.parametrize("field", ["messages", "gold", "schema", "request_options", "source_sha256"])
def test_pairing_rejects_changed_contract_even_when_ids_match(field):
    before = record()
    after = deepcopy(before)
    if field == "messages":
        after[field][1]["content"] += " changed"
    elif field == "gold":
        after[field]["f0"] = 1
    elif field == "schema":
        after[field]["title"] = "different schema"
    elif field == "request_options":
        after[field]["max_completion_tokens"] = 16384
    else:
        after[field] = "b" * 64
    after["binding_sha256"] = ev.binding(after)
    with pytest.raises(ValueError, match="Paired input"):
        ev.compare_rows([scored(before)], [scored(after)], resamples=10)


def test_paired_statistics_include_subtasks_and_first_answer_failure_rates():
    records = [record(i) for i in range(4)]
    base = [scored(r, "") for r in records]
    tuned = [scored(r) for r in reversed(records)]
    paired = ev.compare_rows(base, tuned, resamples=20)
    assert paired["overall"]["record_exact"]["difference"] == 1
    assert paired["overall"]["empty"]["difference"] == -1
    assert paired["overall"]["empty"]["conclusion"] == "improvement"
    assert set(paired["by_subtask"]) == {"one", "two"}


def test_agreement_needs_independent_samples_and_excludes_unknown_and_null():
    rec = record()
    first = scored(rec)
    with pytest.raises(ValueError, match="independently journalled"):
        ev.agreement_signal([first, first])
    assert ev.agreement_signal([first, scored(rec, sample=1, sample_id="sample-1")]) == 1
    for missing in (None, "UNKNOWN"):
        rec = record(gold={"x": missing}, schema={"type": "object", "properties": {"x": {}}, "required": ["x"]})
        assert ev.agreement_signal([scored(rec), scored(rec, sample=1, sample_id="sample-1")]) == 0


def test_calibration_rejects_heldout_and_never_fits_heldout_threshold():
    rows = [workflow(i, correct=i != 0) for i in range(100)]
    gate = ev.calibrate_gate(rows, expected_ids=[str(i) for i in range(100)])
    assert gate["precision"] == 0.99 and gate["accept_agreement"] is True
    heldout = [workflow(i, split="sealed-v3", correct=False) for i in range(3)]
    with pytest.raises(ValueError, match="round3/val only"):
        ev.calibrate_gate(heldout, expected_ids=["0", "1", "2"])
    result = ev.apply_gate(heldout, gate)
    assert result["accepted_n"] == 3 and result["precision"] == 0
    assert result["coverage"] == 1 and result["straight_through_at_fixed_precision"] == 0
    assert gate["accept_agreement"] is True


def test_bad_validation_precision_or_no_eligible_cases_accepts_none():
    for rows in ([workflow(i, correct=i > 0) for i in range(50)],
                 [workflow(0, escalation=True)], [workflow(0, release=False)]):
        gate = ev.calibrate_gate(rows, expected_ids=[r["id"] for r in rows])
        assert gate["accept_agreement"] is False
        assert ev.apply_gate([workflow(0, split="frozen-round1-test")], gate)["accepted_n"] == 0


def test_calibration_requires_all_cases_and_separate_workflow_roles():
    rows = [workflow(0)]
    with pytest.raises(ValueError, match="every declared"):
        ev.calibrate_gate(rows, expected_ids=["0", "1"])
    gate = ev.calibrate_gate(rows, expected_ids=["0"])
    other = workflow(0)
    other["role"] = "base"
    seal(other, "case_sha256")
    with pytest.raises(ValueError, match="another workflow/role"):
        ev.apply_gate([other], gate)
