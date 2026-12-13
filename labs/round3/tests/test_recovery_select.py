"""Recovery terminal-pool gate uses only synthetic metadata fixtures."""
from copy import deepcopy
import hashlib
import json

import pytest

from labs.round3 import recovery_select as select
from labs.round3.tests.test_recovery_validation import setup
from labs.round3.tests.test_evaluate import record, response


def world(pack="a-extract"):
    spec, amendment, args = setup()
    trigger = None
    if pack != "a-extract":
        trigger = {"candidate_id": f"{pack}-e1-lr03", "job_id": "ftjob-original1", "status": "failed",
                   "error_message": "Out Of Memory", "status_sha256": "2" * 64}
    args.update(pack=pack, schema_hashes={f"data/schemas/round3/{pack}.fixture.schema.json": "f" * 64})
    contract = select.recovery.build_contract(spec, amendment, **args, oom_trigger=trigger)
    originals, recoveries = {}, {}
    for epoch in (1, 2, 3):
        cid = f"{pack}-e{epoch}-lr03"
        original = {"task": "T83", "candidate_id": cid, "pack": pack,
            "model": "gpt-oss-20b", "training_type": "global", "account_sha256": "1" * 64,
            "preregistration_sha256": contract["original_preregistration_sha256"],
            "input_hashes": deepcopy(contract["input_hashes"]), "schema_hashes": deepcopy(contract["schema_hashes"]),
            "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3},
            "training_file": "file-original-train", "validation_file": "file-original-val", "suffix": f"fsi-original-{epoch}"}
        response = {"id": f"ftjob-original{epoch}", "model": "gpt-oss-20b-11", "created_at": 1700000000 + epoch,
                    **{k: original[k] for k in ("training_file", "validation_file", "suffix")}, "status": "pending"}
        original["response"] = response
        terminal = {**deepcopy(response), "status": "failed", "fine_tuned_model": None,
                    "error": {"message": "Out Of Memory"}, "hyperparameters": {**original["hyperparameters"], "batch_size": 32}}
        originals[cid] = {"admission": original, "terminal": terminal}
        recovery_id = cid + "-bs1-r1"
        admission = {"task": "T83", "attempt_id": recovery_id, "original_candidate_id": cid, "pack": pack,
            "model": "gpt-oss-20b", "account_sha256": "1" * 64,
            "hyperparameters": {"n_epochs": epoch, "learning_rate_multiplier": .3, "batch_size": 1},
            **{k: deepcopy(contract[k]) for k in ("original_preregistration_sha256", "amendment_sha256", "input_hashes",
                "schema_hashes", "created_epoch", "delete_by_epoch")},
            "training_file": "file-recovery-train", "validation_file": "file-recovery-val", "suffix": f"fsi-recovery-{epoch}"}
        initial = {"id": f"ftjob-recovery{epoch}", "model": "gpt-oss-20b-11", "created_at": 1700001000 + epoch,
                   **{k: admission[k] for k in ("training_file", "validation_file", "suffix")}, "status": "pending"}
        admission["response"] = initial
        terminal = {**deepcopy(initial), "status": "succeeded", "hyperparameters": deepcopy(admission["hyperparameters"]),
                    "fine_tuned_model": f"gpt-oss-20b-11.ft-recovery{epoch}-fsi-recovery-{epoch}"}
        recoveries[recovery_id] = {"admission": admission, "terminal": terminal}
    return contract, originals, recoveries


def test_complete_terminal_grid_retains_failed_originals_without_claiming_a_selection():
    contract, originals, recoveries = world()
    result = select.validate_terminal_pool(originals, recoveries, contract)
    assert result["terminal_grid_complete"]
    assert result["selection_pool"] == "bs1-r1-only"
    assert {row["role"] for row in result["originals"]} == {"supplementary"}
    assert len(result["recoveries"]) == len(result["originals"]) == 3
    assert not result["capture_proof_complete"] and not result["heldout_eligible"]
    assert result["selection_status"] == "not_implemented"
    assert "selected_candidate_id" not in result


@pytest.mark.parametrize("which", ["original", "recovery"])
@pytest.mark.parametrize("state", ["cancelled", "canceled"])
@pytest.mark.parametrize("model", [None, "a-model-does-not-rescue-cancellation"])
def test_every_cancelled_grid_blocks_even_with_model(which, state, model):
    contract, originals, recoveries = world()
    values = originals if which == "original" else recoveries
    values[next(iter(values))]["terminal"].update(status=state, fine_tuned_model=model)
    with pytest.raises(ValueError, match="operational cancellation.*selection blocked"):
        select.validate_terminal_pool(originals, recoveries, contract)


@pytest.mark.parametrize("which", ["original", "recovery"])
@pytest.mark.parametrize("state", [None, "pending", "running"])
def test_no_missing_or_nonterminal_epoch_may_enter_pool(which, state):
    contract, originals, recoveries = world()
    values = originals if which == "original" else recoveries
    first = next(iter(values))
    if state is None:
        del values[first]
    else:
        values[first]["terminal"]["status"] = state
    with pytest.raises(ValueError, match="required|not completed"):
        select.validate_terminal_pool(originals, recoveries, contract)


@pytest.mark.parametrize("which", ["original", "recovery"])
@pytest.mark.parametrize("change", ["job", "file", "suffix", "epoch", "lr", "account", "source_schema", "model"])
def test_changed_lineage_never_enters_pool(which, change):
    contract, originals, recoveries = world()
    values = originals if which == "original" else recoveries
    entry = values[next(iter(values))]
    terminal, admission = entry["terminal"], entry["admission"]
    if change == "job": terminal["id"] = "ftjob-another"
    elif change == "file": terminal["training_file"] = "file-another"
    elif change == "suffix": terminal["suffix"] = "another"
    elif change == "epoch": terminal["hyperparameters"]["n_epochs"] = 3
    elif change == "lr": terminal["hyperparameters"]["learning_rate_multiplier"] = .1
    elif change == "account": admission["account_sha256"] = "a" * 64
    elif change == "source_schema": admission["schema_hashes"] = {}
    else: terminal["model"] = "gpt-oss-120b-11"
    with pytest.raises(ValueError):
        select.validate_terminal_pool(originals, recoveries, contract)


def test_original_success_stays_supplementary_and_recovery_failure_stays_in_pool():
    contract, originals, recoveries = world()
    originals["a-extract-e2-lr03"]["terminal"].update(status="succeeded",
        fine_tuned_model="gpt-oss-20b-11.ft-original2-fsi-original-2")
    recoveries["a-extract-e3-lr03-bs1-r1"]["terminal"].update(status="failed", fine_tuned_model=None)
    result = select.validate_terminal_pool(originals, recoveries, contract)
    assert result["originals"][1]["role"] == "supplementary"
    assert result["recoveries"][2]["status"] == "failed"
    assert not result["recoveries"][2]["eligible_for_validation"]


def test_duplicate_service_job_cannot_fill_two_epoch_slots():
    contract, originals, recoveries = world()
    row = recoveries["a-extract-e1-lr03-bs1-r1"]
    row["admission"]["response"]["id"] = "ftjob-original1"
    row["terminal"].update(id="ftjob-original1", fine_tuned_model="gpt-oss-20b-11.ft-original1-fsi-recovery-1")
    with pytest.raises(ValueError, match="same service job"):
        select.validate_terminal_pool(originals, recoveries, contract)


def test_original_success_cannot_supply_a_model_from_another_job():
    contract, originals, recoveries = world()
    originals["a-extract-e2-lr03"]["terminal"].update(status="succeeded",
        fine_tuned_model="gpt-oss-20b-11.ft-original3-fsi-original-2")
    with pytest.raises(ValueError, match="exact job and suffix model"):
        select.validate_terminal_pool(originals, recoveries, contract)


def test_conditional_pack_must_retain_its_actual_original_oom_trigger():
    contract, originals, recoveries = world("b-code")
    assert select.validate_terminal_pool(originals, recoveries, contract)["pack"] == "b-code"
    originals["b-code-e1-lr03"]["terminal"]["error"]["message"] = "different error"
    with pytest.raises(ValueError, match="trigger differs"):
        select.validate_terminal_pool(originals, recoveries, contract)


def test_loader_refuses_uncommitted_code_before_reading_candidate_receipts(tmp_path, monkeypatch):
    visited = []
    def refuse(root, name):
        visited.append(name)
        raise ValueError("uncommitted")
    monkeypatch.setattr(select.recovery, "_committed", refuse)
    with pytest.raises(ValueError, match="uncommitted"):
        select.load_terminal_pool("a-extract", root=tmp_path)
    assert visited == [select.SOURCES[0]]


def committed_fixture(monkeypatch, contract, originals, recoveries):
    files = {name: ("# " + name).encode() for name in select.SOURCES}
    for prefix, values in (("evidence/round3/training/", originals),
                           ("evidence/round3/recovery/bs1-r1/training/", recoveries)):
        for cid, entry in values.items():
            admission, terminal = entry["admission"], entry["terminal"]
            for name, content in (("intent.json", {k: v for k, v in admission.items() if k != "response"}),
                                  ("submit.json", admission), ("status.json", terminal)):
                files[prefix + cid + "/" + name] = json.dumps(content).encode()
    monkeypatch.setattr(select.recovery, "_committed", lambda root, name: files[name])
    calls = []
    def frozen_contract(pack, *, root, oom_trigger):
        calls.append((pack, oom_trigger))
        return contract
    monkeypatch.setattr(select.recovery, "load_contract", frozen_contract)
    return files, calls


def test_loader_binds_all_committed_receipts_and_calls_frozen_q79_contract(tmp_path, monkeypatch):
    contract, originals, recoveries = world()
    files, calls = committed_fixture(monkeypatch, contract, originals, recoveries)
    result = select.load_terminal_pool("a-extract", root=tmp_path)
    assert calls == [("a-extract", None)]
    assert len(result["receipt_sha256"]) == 18
    assert all(hashlib.sha256(files[name]).hexdigest() == sha for name, sha in result["receipt_sha256"].items())
    assert not result["ranking_performed"] and not result["published"]


def test_loader_rejects_changed_operation_intent(tmp_path, monkeypatch):
    contract, originals, recoveries = world()
    files, calls = committed_fixture(monkeypatch, contract, originals, recoveries)
    key = "evidence/round3/training/a-extract-e1-lr03/intent.json"
    value = json.loads(files[key]); value["suffix"] = "different"
    files[key] = json.dumps(value).encode()
    with pytest.raises(ValueError, match="exact operation intent"):
        select.load_terminal_pool("a-extract", root=tmp_path)
    assert not calls


@pytest.fixture
def captured(tmp_path, monkeypatch):
    """Real scoring/raw-envelope checks; adapter has independently tested fixture lineage."""
    from labs.round3 import candidate_lineage
    contract, originals, recoveries = world()
    spec = setup()[0]
    def put(relative, value):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return {"path": relative, "sha256": select.evaluate.digest(path)}
    reg = put("evidence/round3/preregistration.json", spec)
    contract["original_preregistration_sha256"] = reg["sha256"]
    contract["contract_sha256"] = select.canonical_hash({k: v for k, v in contract.items() if k != "contract_sha256"})
    for entry in originals.values(): entry["admission"]["preregistration_sha256"] = reg["sha256"]
    for entry in recoveries.values(): entry["admission"]["original_preregistration_sha256"] = reg["sha256"]
    refs = {}
    for prefix, values in (("evidence/round3/training/", originals),
                           ("evidence/round3/recovery/bs1-r1/training/", recoveries)):
        for cid, entry in values.items():
            for name, value in (("submit.json", entry["admission"]), ("status.json", entry["terminal"])):
                ref = put(prefix + cid + "/" + name, value)
                refs[ref["path"]] = ref["sha256"]
            if cid.endswith("-bs1-r1"):
                put(prefix + cid + "/summary.json", {"fixture": "summary lineage checked by adapter tests", "job_id": entry["terminal"]["id"]})
    for name in set(select.SOURCES) | set(select.evaluate.RECOVERY_CAPTURE_SOURCES):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# frozen capture fixture " + name)
    def checked_training(cid, *, root, require_success=True, settings=None):
        entry = recoveries[cid]
        folder = f"evidence/round3/recovery/bs1-r1/training/{cid}/"
        terminal = json.loads((root / (folder + "status.json")).read_bytes())
        checked = select.recovery.checked_terminal(entry["admission"], terminal, contract)
        select.evaluate.require_completed_training(terminal, candidate_id=cid)
        if require_success and not checked["eligible_for_validation"]: raise ValueError("requires success")
        training_refs = {key: {"path": folder + name, "sha256": select.evaluate.digest(root / (folder + name))}
            for key, name in (("admission", "submit.json"), ("status", "status.json"), ("summary", "summary.json"))}
        return {"admission": entry["admission"], "status": terminal, "contract": contract,
            "training_references": training_refs, "lineage": {"batch_size": 1, "amendment_sha256": contract["amendment_sha256"],
                "recovery_contract_sha256": contract["contract_sha256"], "preregistration_commit": "a" * 40}}
    monkeypatch.setattr(candidate_lineage, "checked_training", checked_training)
    def terminal_bundle(pack, *, root):
        assert pack == "a-extract"
        for prefix, values in (("evidence/round3/training/", originals),
                               ("evidence/round3/recovery/bs1-r1/training/", recoveries)):
            for cid, entry in values.items():
                path = prefix + cid + "/status.json"
                entry["terminal"] = json.loads((root / path).read_bytes())
                refs[path] = select.evaluate.digest(root / path)
        return {"pool": select.validate_terminal_pool(originals, recoveries, contract), "contract": contract,
            "receipt_sha256": deepcopy(refs), "source_sha256": {name: select.evaluate.digest(root / name) for name in select.SOURCES}}
    monkeypatch.setattr(select, "load_terminal_pool", terminal_bundle)
    records = [record(i) for i in range(300)]
    monkeypatch.setattr(select.evaluate, "load_validation", lambda pack, spec, root: deepcopy(records))
    def candidate(epoch, *, invalid=0, wrong=0, status="complete"):
        cid = f"a-extract-e{epoch}-lr03-bs1-r1"
        entry = recoveries[cid]
        if status == "failed":
            entry["terminal"].update(status="failed", fine_tuned_model=None)
            terminal_ref = put(f"evidence/round3/recovery/bs1-r1/training/{cid}/status.json", entry["terminal"])
            return select.evaluate.build_candidate(pack="a-extract", epochs=epoch, candidate_id=cid,
                job_id=entry["terminal"]["id"], model=None, records=[], responses=[], raw_references=[],
                root=tmp_path, status="failed", failure={"type": "TerminalTrainingFailure", "status": "failed"},
                failure_reference=terminal_ref)
        checked = checked_training(cid, root=tmp_path)
        train_refs = checked["training_references"]
        model = entry["terminal"]["fine_tuned_model"]
        plan = {"task": "T83", "candidate_id": cid, "pack": "a-extract", "split": "round3/val",
            "preregistration_sha256": reg["sha256"], "preregistration_commit": "a" * 40,
            "job_id": entry["terminal"]["id"], "model": model,
            "identity": {"model": {"name": model}, "deployment": "fsi-" + cid},
            "options": spec["request_options"]["a-extract"],
            "source_hashes": {name: select.evaluate.digest(tmp_path / name) for name in select.evaluate.RECOVERY_CAPTURE_SOURCES},
            "records_sha256": select.canonical_hash([r["binding_sha256"] for r in records]),
            "training_admission_sha256": train_refs["admission"]["sha256"],
            "training_status_sha256": train_refs["status"]["sha256"], "training_summary_sha256": train_refs["summary"]["sha256"],
            **checked["lineage"]}
        plan_ref = put(f"evidence/round3/recovery/bs1-r1/validation/{cid}/plan.json", plan)
        responses, raw_refs = [], []
        for index, rec in enumerate(records):
            prediction = deepcopy(rec["gold"])
            if index < wrong: prediction["f0"] = -1
            request = {"plan_sha256": select.canonical_hash(plan), "record_id": rec["id"], "source_sha256": rec["source_sha256"],
                "binding_sha256": rec["binding_sha256"], "sample_index": 0, "messages": rec["messages"],
                "options": rec["request_options"], "deployment": plan["identity"]["deployment"],
                "identity_sha256": select.canonical_hash(plan["identity"])}
            ans = response("" if index < invalid else prediction, sample_id=select.canonical_hash(request))
            envelope = {"contract": request, "response": ans, "response_sha256": select.canonical_hash(ans)}
            reference = put(f"outputs/round3/recovery/bs1-r1/validation/{cid}/{index}.json", envelope)
            responses.append(ans); raw_refs.append({**reference, "response_sha256": select.canonical_hash(ans)})
        return select.evaluate.build_candidate(pack="a-extract", epochs=epoch, candidate_id=cid,
            job_id=entry["terminal"]["id"], model=model, records=records, responses=responses, raw_references=raw_refs,
            root=tmp_path, capture_plan_reference=plan_ref)
    return {"root": tmp_path, "contract": contract, "records": records, "candidate": candidate,
            "recoveries": recoveries, "originals": originals, "put": put, "bundle": terminal_bundle}


def test_recovery_full_raw_selection_keeps_batch_label_and_fewest_epoch_tie(captured):
    values = [captured["candidate"](e, invalid=invalid) for e, invalid in ((1, 0), (2, 2), (3, 3))]
    output = select.select_candidates(values, "a-extract", root=captured["root"], resamples=40)
    choice = output["selections"]["a-extract"]
    assert choice["selected_candidate_id"] == "a-extract-e1-lr03-bs1-r1"
    assert [r["eligible"] for r in choice["runs"]] == [True, True, False]
    assert len(choice["original_outcomes"]) == 3
    assert all(row["role"] == "supplementary" for row in choice["original_outcomes"])
    assert choice["batch_size"] == 1 and output["heldout_eligible"]


def test_recovery_paired_tie_selects_fewer_epochs_when_both_intervals_include_zero(captured):
    values = [captured["candidate"](1, wrong=1), captured["candidate"](2), captured["candidate"](3)]
    choice = select.select_candidates(values, "a-extract", root=captured["root"], resamples=200)["selections"]["a-extract"]
    assert choice["point_best_candidate_id"] == "a-extract-e2-lr03-bs1-r1"
    assert choice["selected_candidate_id"] == "a-extract-e1-lr03-bs1-r1"
    assert choice["runs"][0]["within_both_intervals"]


def test_recovery_clear_difference_selects_best_then_fewest_epochs(captured):
    values = [captured["candidate"](1, wrong=300), captured["candidate"](2), captured["candidate"](3)]
    choice = select.select_candidates(values, "a-extract", root=captured["root"], resamples=40)["selections"]["a-extract"]
    assert choice["selected_candidate_id"] == "a-extract-e2-lr03-bs1-r1"
    assert not choice["runs"][0]["within_both_intervals"]


def test_failed_recovery_retained_and_all_ineligible_cannot_unlock_heldout(captured):
    values = [captured["candidate"](1, invalid=3), captured["candidate"](2, status="failed"),
              captured["candidate"](3, invalid=4)]
    output = select.select_candidates(values, "a-extract", root=captured["root"], resamples=40)
    choice = output["selections"]["a-extract"]
    assert choice["status"] == "fallback_required" and choice["selected_candidate_id"] is None
    assert choice["runs"][1]["status"] == "failed" and choice["runs"][1]["validation_n"] == 0
    assert not output["heldout_eligible"]


@pytest.mark.parametrize("defect", ["raw_missing", "raw_changed", "sample1", "score", "truncated", "relabelled", "batch", "summary"])
def test_recovery_selector_rejects_forged_or_incomplete_capture_proof(captured, defect):
    values = [captured["candidate"](e) for e in (1, 2, 3)]
    value, root = values[0], captured["root"]
    first = value["rows"][0]
    raw = root / first["raw_reference"]["path"]
    if defect == "raw_missing": raw.unlink()
    elif defect == "raw_changed": raw.write_text("{}")
    elif defect == "sample1":
        first["response"]["sample_index"] = 1
        first["response_sha256"] = select.canonical_hash(first["response"])
    elif defect == "score": first["record_exact"] = 0
    elif defect == "truncated": value["rows"].pop()
    elif defect == "relabelled": value["candidate_id"] = "a-extract-e1-lr03"
    elif defect == "batch": value["batch_size"] = 32
    else: (root / "evidence/round3/recovery/bs1-r1/training/a-extract-e1-lr03-bs1-r1/summary.json").write_text("{}")
    # Even an attacker who recomputes the top-level hashes lacks raw proof.
    value["rows_sha256"] = select.canonical_hash(value["rows"])
    value["candidate_sha256"] = select.canonical_hash({k: v for k, v in value.items() if k != "candidate_sha256"})
    with pytest.raises((ValueError, FileNotFoundError)):
        select.select_candidates(values, "a-extract", root=root, resamples=20)


def test_recovery_cancelled_original_blocks_otherwise_complete_capture_pool(captured):
    values = [captured["candidate"](e) for e in (1, 2, 3)]
    root = captured["root"]
    relative = "evidence/round3/training/a-extract-e3-lr03/status.json"
    terminal = json.loads((root / relative).read_bytes()); terminal["status"] = "cancelled"
    captured["put"](relative, terminal)
    with pytest.raises(ValueError, match="operational cancellation"):
        select.select_candidates(values, "a-extract", root=root, resamples=20)


def test_recovery_candidate_namespace_cannot_read_original_validation_files(captured):
    value = captured["candidate"](1)
    row = value["rows"][0]
    ref = deepcopy(row["raw_reference"])
    ref["path"] = "outputs/round3/validation/a-extract-e1-lr03/0.json"
    original = captured["root"] / ref["path"]
    original.parent.mkdir(parents=True, exist_ok=True)
    original.write_bytes((captured["root"] / row["raw_reference"]["path"]).read_bytes())
    plan = json.loads((captured["root"] / value["capture_plan_reference"]["path"]).read_bytes())
    with pytest.raises(ValueError, match="validation folders"):
        select.evaluate._raw_reference(ref, row["response"], captured["root"], captured["records"][0], plan)


def test_recovery_publication_rejects_uncommitted_source_before_any_outcome_read(tmp_path, monkeypatch):
    def uncommitted(root, name): raise ValueError("uncommitted source")
    monkeypatch.setattr(select.recovery, "_committed", uncommitted)
    monkeypatch.setattr(select, "load_terminal_pool", lambda *a, **k: pytest.fail("read outcomes first"))
    with pytest.raises(ValueError, match="uncommitted source"):
        select.publish("a-extract", root=tmp_path, enable_check=lambda root: None)
    assert not (tmp_path / "evidence/round3/recovery/bs1-r1/selection").exists()


def test_missing_successful_capture_blocks_recovery_publication(captured, monkeypatch):
    root = captured["root"]
    monkeypatch.setattr(select.recovery, "_committed", lambda root, name: (root / name).read_bytes())
    for epoch in (1, 2):
        value = captured["candidate"](epoch)
        captured["put"](f"evidence/round3/recovery/bs1-r1/validation/{value['candidate_id']}/candidate.json", value)
    with pytest.raises(ValueError, match="incomplete validation"):
        select.publish("a-extract", root=root, enable_check=lambda root: None)
    assert not (root / "evidence/round3/recovery/bs1-r1/selection").exists()


def test_complete_recovery_publication_is_immutable_and_separate_from_original(captured, monkeypatch):
    root = captured["root"]
    monkeypatch.setattr(select.recovery, "_committed", lambda root, name: (root / name).read_bytes())
    for epoch in (1, 2, 3):
        value = captured["candidate"](epoch)
        captured["put"](f"evidence/round3/recovery/bs1-r1/validation/{value['candidate_id']}/candidate.json", value)
    reference, selected = select.publish("a-extract", root=root, enable_check=lambda root: None)
    assert reference["path"] == "evidence/round3/recovery/bs1-r1/selection/a-extract.json"
    assert selected["heldout_eligible"]
    assert not (root / "evidence/round3/selection").exists()
    assert not (root / "evidence/round3/validation").exists()
    with pytest.raises(ValueError, match="cannot be replaced"):
        select.evaluate.write_candidate(root / reference["path"], {**selected, "heldout_eligible": False})
