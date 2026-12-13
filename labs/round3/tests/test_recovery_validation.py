"""Pure fake recovery contracts; no dataset items or cloud service is accessed."""
from copy import deepcopy
import json

import pytest

from labs.round3 import recovery_validation as r


def setup():
    spec = {"task": "T83", "epochs": [1, 2, 3], "learning_rate_multiplier": .3,
        "inputs": {p: {"hashes": {k: "d" * 64 for k in r.INPUTS}, "sizes": {"train": 2400, "val": 300},
                       "subtask_counts": {"val": {"fixture": 300}}} for p in r.evaluate.PACKS},
        "request_options": {p: {"reasoning_effort": "medium" if p.endswith("extract") else "high",
                               "max_completion_tokens": 8192, "temperature": 1} for p in r.evaluate.PACKS},
        "selection": {"n_per_pack": 300, "split": "round3/val", "ranking": "paired95 both metrics then fewest epochs"}}
    amendment = {"action": "recover_oom_grid", "decision": {"by": "copilot", "question_id": "Q79"},
        "original_preregistration_sha256": "a" * 64, "original_guard_plan_sha256": "b" * 64,
        "epochs": [1, 2, 3], "hyperparameters": {"batch_size": 1, "learning_rate_multiplier": .3},
        "metrics_unchanged": True, "model": "gpt-oss-20b", "training_type": "global",
        "primary_sample_index": 0, "agreement_sample_index": 1,
        "packs": {p: "immediate_full_grid" if p == "a-extract" else "terminal_oom_only" for p in r.evaluate.PACKS},
        "versioned_validation_contract": {"path": r.SOURCE, "sha256": "c" * 64},
        "created_at": "2026-12-13T18:09:25+00:00", "delete_by": "2026-12-14T18:09:25+00:00",
        **{k: deepcopy(spec[k]) for k in ("inputs", "request_options", "selection")}}
    args = {"original_preregistration_sha256": "a" * 64, "amendment_sha256": "e" * 64, "pack": "a-extract",
            "schema_hashes": {"data/schemas/round3/a-extract.fixture.schema.json": "f" * 64}}
    return spec, amendment, args


def contract():
    spec, amendment, args = setup()
    return r.build_contract(spec, amendment, **args)


def admission(value=None):
    value = value or contract()
    cid = value["candidate_ids"][0]
    intent = {"task": "T83", "attempt_id": cid, "original_candidate_id": cid.removesuffix("-bs1-r1"),
        "pack": value["pack"], "model": "gpt-oss-20b", "hyperparameters": {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": .3},
        **{k: deepcopy(value[k]) for k in ("original_preregistration_sha256", "amendment_sha256", "input_hashes", "schema_hashes",
                                         "created_epoch", "delete_by_epoch")},
        "account_sha256": "1" * 64, "training_file": "file-train", "validation_file": "file-val", "suffix": "fsi-recovery-test"}
    response = {"id": "ftjob-recovery", "model": "gpt-oss-20b-11", "created_at": 1797000000,
                **{k: intent[k] for k in ("training_file", "validation_file", "suffix")}, "status": "pending"}
    return {**intent, "response": response}


def terminal(value=None):
    value = value or admission()
    return {**value["response"], "hyperparameters": deepcopy(value["hyperparameters"]), "status": "succeeded",
            "fine_tuned_model": "gpt-oss-20b-11.ft-recovery-fsi-recovery-test"}


def test_distinct_grid_preserves_original_settings_and_disclaims_host_compatibility():
    value = contract()
    assert value["candidate_ids"] == [f"a-extract-e{e}-lr03-bs1-r1" for e in (1, 2, 3)]
    assert value["n"] == 300 and value["sample_index"] == 0 and value["max_invalid"] == 2
    assert value["selection_pool"] == "bs1-r1-only" and not value["live_host_compatible"]
    assert value["selection"] == setup()[0]["selection"]
    assert r.validate_admission(admission(value), value)["eligible_for_validation"] is False


@pytest.mark.parametrize("change", ["decision", "batch", "lr", "epochs", "scope", "data", "selection", "options", "sample", "deadline", "schema"])
def test_amendment_cannot_change_experiment_or_expand_scope(change):
    spec, amendment, args = setup()
    if change == "decision": amendment["decision"]["by"] = "someone-else"
    elif change == "batch": amendment["hyperparameters"]["batch_size"] = 32
    elif change == "lr": amendment["hyperparameters"]["learning_rate_multiplier"] = .1
    elif change == "epochs": amendment["epochs"] = [1]
    elif change == "scope": amendment["packs"]["b-code"] = "immediate_full_grid"
    elif change == "data": amendment["inputs"]["a-extract"]["hashes"]["val.jsonl"] = "0" * 64
    elif change == "selection": amendment["selection"]["n_per_pack"] = 299
    elif change == "options": amendment["request_options"]["a-extract"]["temperature"] = 0
    elif change == "sample": amendment["primary_sample_index"] = 1
    elif change == "deadline": amendment["delete_by"] = "2026-12-15T18:09:25+00:00"
    else: args["schema_hashes"] = {}
    with pytest.raises(ValueError): r.build_contract(spec, amendment, **args)


def test_other_pack_needs_original_terminal_oom_and_enters_full_recovery_pool():
    spec, amendment, args = setup()
    args.update(pack="b-code", schema_hashes={"data/schemas/round3/b-code.fixture.schema.json": "f" * 64})
    with pytest.raises(ValueError, match="terminal OOM"): r.build_contract(spec, amendment, **args)
    trigger = {"candidate_id": "b-code-e2-lr03", "job_id": "ftjob-original", "status": "failed",
               "error_message": "Out Of Memory!", "status_sha256": "2" * 64}
    value = r.build_contract(spec, amendment, **args, oom_trigger=trigger)
    assert value["candidate_ids"] == [f"b-code-e{e}-lr03-bs1-r1" for e in (1, 2, 3)]
    trigger["status"] = "running"
    with pytest.raises(ValueError, match="terminal OOM"): r.build_contract(spec, amendment, **args, oom_trigger=trigger)


@pytest.mark.parametrize("field", ["attempt_id", "original_candidate_id", "input_hashes", "schema_hashes", "amendment_sha256", "delete_by_epoch", "hyperparameters"])
def test_admission_rejects_original_ids_drift_and_wrong_batch(field):
    value, intent = contract(), admission()
    intent[field] = "changed"
    with pytest.raises(ValueError): r.validate_admission(intent, value)


def test_successful_terminal_binds_actual_model_and_observed_batch_one():
    value, intent = contract(), admission()
    result = r.checked_terminal(intent, terminal(intent), value)
    assert result["eligible_for_validation"] and not result["live_host_compatible"]
    assert result["fine_tuned_model"] == "gpt-oss-20b-11.ft-recovery-fsi-recovery-test"


@pytest.mark.parametrize("change", ["job", "files", "epoch", "batch", "model", "missing_model", "foreign_model", "wrong_suffix", "nonterminal", "nested"])
def test_terminal_cannot_authorize_wrong_job_batch_or_model(change):
    value, intent = contract(), admission()
    status = terminal(intent)
    if change == "job": status["id"] = "ftjob-impostor"
    elif change == "files": status["training_file"] = "file-other"
    elif change == "epoch": status["hyperparameters"]["n_epochs"] = 2
    elif change == "batch": status["hyperparameters"]["batch_size"] = 32
    elif change == "model": status["model"] = "another-base-model"
    elif change == "missing_model": status["fine_tuned_model"] = None
    elif change == "foreign_model": status["fine_tuned_model"] = "gpt-oss-20b-11.ft-another-job-fsi-recovery-test"
    elif change == "wrong_suffix": status["fine_tuned_model"] = "gpt-oss-20b-11.ft-recovery-unrelated-suffix"
    elif change == "nonterminal": status["status"] = "running"
    else: status["method"] = {"supervised": {"hyperparameters": {"batch_size": 32}}}
    with pytest.raises(ValueError): r.checked_terminal(intent, status, value)


def test_failed_training_is_retained_but_never_capture_eligible():
    value, intent = contract(), admission()
    status = terminal(intent)
    status.update(status="failed", fine_tuned_model=None)
    assert not r.checked_terminal(intent, status, value)["eligible_for_validation"]


def pool(value):
    return [{"attempt_id": cid, "contract_sha256": value["contract_sha256"], "split": "round3/val",
             "sample_index": 0, "validation_n": 300, "invalid_n": invalid, "status": "complete"}
            for cid, invalid in zip(value["candidate_ids"], (0, 2, 3), strict=True)]


def test_pool_retains_300_and_two_invalid_gate_without_publishing_a_selection():
    value = contract()
    rows = pool(value)
    result = r.validate_selection_pool(rows, value)
    assert result["eligible_ids"] == value["candidate_ids"][:2]
    assert "selection" in result and "selected_candidate_id" not in result
    rows[0].update(status="failed", validation_n=0)
    assert r.validate_selection_pool(rows, value)["eligible_ids"] == value["candidate_ids"][1:2]


@pytest.mark.parametrize("change", ["original", "missing_epoch", "heldout", "sample1", "incomplete"])
def test_pool_never_mixes_original_jobs_or_uses_heldout_or_repeat_answers(change):
    value = contract()
    rows = pool(value)
    if change == "original": rows[0]["attempt_id"] = "a-extract-e1-lr03"
    elif change == "missing_epoch": rows.pop()
    elif change == "heldout": rows[0]["split"] = "sealed-v3"
    elif change == "sample1": rows[0]["sample_index"] = 1
    else: rows[0]["validation_n"] = 299
    with pytest.raises(ValueError): r.validate_selection_pool(rows, value)


def test_uncommitted_amendment_stops_before_data_reads(tmp_path, monkeypatch):
    def stop(root, relative):
        if relative == r.REGISTRATION: return json.dumps(setup()[0]).encode()
        raise ValueError("amendment not committed")
    monkeypatch.setattr(r, "_committed", stop)
    with pytest.raises(ValueError, match="amendment not committed"):
        r.load_contract("a-extract", root=tmp_path)


def test_even_committed_schema_changes_cannot_replace_original_admission_schema():
    value = contract()
    original = {"task": "T83", "pack": "a-extract", "candidate_id": "a-extract-e1-lr03",
                "preregistration_sha256": value["original_preregistration_sha256"],
                "input_hashes": deepcopy(value["input_hashes"]), "schema_hashes": deepcopy(value["schema_hashes"])}
    assert r.validate_original_schemas(original, value)
    original["schema_hashes"]["data/schemas/round3/a-extract.fixture.schema.json"] = "0" * 64
    with pytest.raises(ValueError, match="original pack admission"):
        r.validate_original_schemas(original, value)
