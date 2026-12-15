"""Fault and competing-owner checks for HC4's one-dispatch mutation journal."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread

import pytest

from labs.hc4 import training_journal as journal


NOW = datetime(2026, 12, 15, tzinfo=UTC)


def transport(resource="resource-one", endpoint="https://example.invalid/project/openai/v1/", **kwargs):
    return journal.transport(resource, endpoint, route=kwargs.get("route", "project"),
                             scope=kwargs.get("scope", "https://ai.azure.com/.default"))


def fixture(kind="create_job", request=None, operation_id=None):
    request = request or {"model": "gpt-oss-120b", "training_file": "file-train", "validation_file": "file-val",
                          "suffix": "attempt-one", "extra_body": {"trainingType": "GlobalStandard"},
                          "method": {"type": "supervised", "supervised": {"hyperparameters": {
                              "batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": 0.3}}}}
    route = transport()
    binding = journal.bind(attempt_id="attempt-one", operation_id=operation_id or kind, kind=kind,
                           registration_sha256="a" * 64, actual_transport=route, request=request)
    return binding, request, route


def dispatch(root, binding, request, route, callback):
    return journal.dispatch(root, binding, request, route, callback, clock=lambda: NOW)


def response(object_id="ftjob-one", status="running"):
    return {"id": object_id, "created_at": int(NOW.timestamp()), "status": status}


def get_observation(request, route, object_id="ftjob-one", status="running"):
    raw = response(object_id, status)
    if "model" in request:
        raw.update(deepcopy(request))
        if "extra_body" in raw:
            raw.update(raw.pop("extra_body"))
    return {"method": "GET", "transport": deepcopy(route), "request": deepcopy(request),
            "object_id": object_id, "observed_at": NOW.isoformat(),
            "response": raw, "response_sha256": journal.digest(raw)}


def reconcile(root, binding, request, route, observations, name="get-one", complete=True):
    return journal.reconcile(root, binding, request, route, reconciliation_id=name,
                             observations=observations, enumeration_complete=complete, clock=lambda: NOW)


def replace_receipt(path, value):
    """Simulate a well-formed but foreign or internally invalid receipt."""
    value.pop("receipt_sha256", None)
    value["receipt_sha256"] = journal.digest(value)
    path.write_text(json.dumps(value), encoding="utf-8")


def test_read_binding_is_verified_read_only_and_returns_a_copy(tmp_path):
    binding, request, route = fixture()
    dispatch(tmp_path, binding, request, route, lambda _: response())
    before = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    loaded = journal.read_binding(tmp_path, "create_job")
    assert loaded == binding
    loaded["transport"]["route"] = "account"
    assert journal.read_binding(tmp_path, "create_job") == binding
    assert before == {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with pytest.raises(ValueError, match="fixed HC4 mutation kind"):
        journal.read_binding(tmp_path, "../create_job")


@pytest.mark.parametrize("defect", ["task", "kind", "schema_version", "binding_sha256", "operation_id", "extra_key"])
def test_read_binding_refuses_invalid_stored_identity(tmp_path, defect):
    binding, request, route = fixture()
    dispatch(tmp_path, binding, request, route, lambda _: response())
    path = tmp_path / "create_job/intent.json"
    receipt = journal._read(path)
    changes = {"task": "T91", "kind": "cancel_job", "schema_version": True,
               "binding_sha256": "b" * 64, "operation_id": "../foreign", "extra_key": "unexpected"}
    receipt["binding"][defect] = changes[defect]
    if defect != "binding_sha256":
        receipt["binding"]["binding_sha256"] = journal.digest({
            k: v for k, v in receipt["binding"].items() if k != "binding_sha256"})
    replace_receipt(path, receipt)
    with pytest.raises(ValueError):
        journal.read_binding(tmp_path, "create_job")


@pytest.mark.parametrize("field,value", [("task", "T91"), ("attempt_id", "other-attempt"),
                                         ("registration_sha256", "b" * 64)])
def test_read_binding_refuses_foreign_attempt_receipt(tmp_path, field, value):
    binding, request, route = fixture()
    dispatch(tmp_path, binding, request, route, lambda _: response())
    path = tmp_path / "attempt.json"
    receipt = journal._read(path)
    receipt[field] = value
    replace_receipt(path, receipt)
    with pytest.raises(ValueError, match="another registered attempt"):
        journal.read_binding(tmp_path, "create_job")
    with pytest.raises(ValueError, match="another registered attempt"):
        journal.accepted(tmp_path, binding)


@pytest.mark.parametrize("kind", ["upload_train", "upload_validation", "create_job"])
def test_one_immutable_intent_precedes_callback_and_never_replays(tmp_path, kind):
    binding, request, route = fixture(kind)
    calls = []
    def mutate(received):
        intent = journal._read(tmp_path / kind / "intent.json")
        assert intent["binding"] == binding
        assert received == request
        received["model"] = "callback-local-change"
        calls.append(True)
        return response()
    accepted = dispatch(tmp_path, binding, request, route, mutate)
    assert accepted["object_id"] == "ftjob-one"
    assert journal.accepted(tmp_path, binding) == accepted
    assert request["model"] == "gpt-oss-120b"
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Redispatched"))
    assert calls == [True]


@pytest.mark.parametrize("code,expected", [(400, "rejected"), (403, "rejected"), (408, "unknown"), (429, "unknown"), (500, "unknown")])
def test_rejected_and_uncertain_requests_both_require_fresh_successor(tmp_path, code, expected):
    binding, request, route = fixture()
    class HTTPError(Exception):
        status_code = code
    with pytest.raises(HTTPError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(HTTPError("private response never logged")))
    error = journal._read(tmp_path / "create_job/error.json")
    assert error["status"] == expected
    assert "private response" not in (tmp_path / "create_job/error.json").read_text()
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Retried rejection"))


@pytest.mark.parametrize("change", ["request", "resource", "base_url", "scope", "route", "operation"])
def test_binding_drift_refuses_before_callback(tmp_path, change):
    binding, request, route = fixture()
    if change == "request":
        request["model"] = "different"
    elif change == "resource":
        route = transport(resource="resource-two")
    elif change == "base_url":
        route = transport(endpoint="https://example.invalid/other/openai/v1/")
    elif change == "scope":
        route = transport(scope="https://cognitiveservices.azure.com/.default")
    elif change == "route":
        route = transport(route="account")
    else:
        binding["operation_id"] = "other-operation"
    with pytest.raises(ValueError, match="drifted"):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Drift reached mutation"))
    assert not (tmp_path / "create_job/intent.json").exists()


def test_changing_operation_id_cannot_allocate_second_fixed_slot(tmp_path):
    binding, request, route = fixture()
    dispatch(tmp_path, binding, request, route, lambda _: response())
    changed, _, _ = fixture(operation_id="another-name")
    with pytest.raises(ValueError, match="another operation"):
        dispatch(tmp_path, changed, request, route, lambda _: pytest.fail("Second create slot"))


def test_lost_response_reconciles_get_only_without_redispatch(tmp_path):
    binding, request, route = fixture()
    posts = []
    def lose_response(_):
        posts.append(True)
        raise TimeoutError("response lost after service accepted")
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lose_response)
    result = reconcile(tmp_path, binding, request, route, [get_observation(request, route)])
    assert result["status"] == "resolved" and result["mutation_dispatched"] is False
    assert journal.accepted(tmp_path, binding)["object_id"] == "ftjob-one"
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lose_response)
    assert posts == [True]


def test_get_identity_is_derived_without_adjacent_request_assertion(tmp_path):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route)
    del observed["request"]
    result = reconcile(tmp_path, binding, request, route, [observed])
    assert result["status"] == "resolved"
    assert result["observations"][0]["request"] == request
    assert journal.accepted(tmp_path, binding)["object_id"] == "ftjob-one"


@pytest.mark.parametrize("field", ["model", "training_file", "validation_file", "suffix", "trainingType", "method"])
@pytest.mark.parametrize("missing", [False, True])
def test_copied_request_cannot_rescue_foreign_or_missing_raw_job_identity(tmp_path, field, missing):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route)
    if missing:
        del observed["response"][field]
    else:
        observed["response"][field] = {"type": "reinforcement"} if field == "method" else "different"
    observed["response_sha256"] = journal.digest(observed["response"])
    assert observed["request"] == request
    with pytest.raises(ValueError):
        reconcile(tmp_path, binding, request, route, [observed])
    assert not (tmp_path / "create_job/resolution.json").exists()


@pytest.mark.parametrize("setting", [None, "auto", True, 1.0, 2])
def test_normalized_or_changed_raw_hyperparameter_cannot_resolve(tmp_path, setting):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route)
    observed["response"]["method"]["supervised"]["hyperparameters"]["batch_size"] = setting
    observed["response_sha256"] = journal.digest(observed["response"])
    with pytest.raises(ValueError, match="Raw GET identity differs"):
        reconcile(tmp_path, binding, request, route, [observed])


def test_contemporaneous_job_id_and_timestamp_are_not_complete_identity(tmp_path):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route)
    observed["response"] = response()
    observed["response_sha256"] = journal.digest(observed["response"])
    with pytest.raises(ValueError, match="omits explicit job identity"):
        reconcile(tmp_path, binding, request, route, [observed])


@pytest.mark.parametrize("defect", ["source", "missing_source", "missing_grader", "name", "response_format", "seed"])
def test_rft_grader_format_and_seed_are_derived_from_raw_get(tmp_path, defect):
    _, request, _ = fixture()
    request["method"] = {"type": "reinforcement", "reinforcement": {
        "hyperparameters": {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1},
        "grader": {"name": "exact_code", "type": "python", "source": "def grade(): return 1"},
        "response_format": {"type": "json_object"}}}
    request["seed"] = 7
    binding, request, route = fixture(request=request)
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route)
    body = observed["response"]["method"]["reinforcement"]
    if defect == "source": body["grader"]["source"] = "def grade(): return 0"
    elif defect == "missing_source": del body["grader"]["source"]
    elif defect == "missing_grader": del body["grader"]
    elif defect == "name": body["grader"]["name"] = "different"
    elif defect == "response_format": body["response_format"] = {"type": "text"}
    else: del observed["response"]["seed"]
    observed["response_sha256"] = journal.digest(observed["response"])
    with pytest.raises(ValueError):
        reconcile(tmp_path, binding, request, route, [observed])


@pytest.mark.parametrize("location", ["top", "extra_body", "method", "method_body", "hyperparameters"])
def test_unknown_request_settings_are_not_silently_excluded(tmp_path, location):
    _, request, _ = fixture()
    body = request["method"]["supervised"]
    target = {"top": request, "extra_body": request["extra_body"], "method": request["method"],
              "method_body": body, "hyperparameters": body["hyperparameters"]}[location]
    target["unknown_setting"] = 1
    binding, request, route = fixture(request=request)
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    with pytest.raises(ValueError):
        reconcile(tmp_path, binding, request, route, [get_observation(request, route)])


def upload_fixture(kind="upload_train", content=b'{"synthetic":true}\n'):
    request = {"filename": "attempt-one-train.jsonl", "purpose": "fine-tune",
               "content_sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}
    binding, request, route = fixture(kind, request)
    raw = {**response("file-one"), "filename": request["filename"], "purpose": "fine-tune", "bytes": len(content)}
    observed = {"method": "GET", "transport": route, "object_id": "file-one", "observed_at": NOW.isoformat(),
                "request": deepcopy(request), "response": raw, "response_sha256": journal.digest(raw),
                "download": {"method": "GET", "transport": deepcopy(route), "object_id": "file-one",
                             "observed_at": NOW.isoformat(), "content": content}}
    return binding, request, route, observed


@pytest.mark.parametrize("kind", ["upload_train", "upload_validation"])
def test_upload_get_recovery_hashes_retains_and_rechecks_actual_downloaded_bytes(tmp_path, kind):
    binding, request, route, observed = upload_fixture(kind)
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    result = reconcile(tmp_path, binding, request, route, [observed])
    retained = result["observations"][0]["download"]
    assert base64.b64decode(retained["content_base64"], validate=True) == observed["download"]["content"]
    assert retained["content_sha256"] == request["content_sha256"]
    assert retained["bytes"] == request["bytes"]
    assert retained["metadata_response_sha256"] == observed["response_sha256"]
    assert journal.accepted(tmp_path, binding)["object_id"] == "file-one"
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Reuploaded"))


@pytest.mark.parametrize("defect", ["content_hash", "content_size", "no_content", "asserted_hash_only", "filename",
    "purpose", "metadata_size", "missing_metadata_size", "download_id", "download_transport", "download_method"])
def test_upload_recovery_refuses_metadata_only_foreign_or_changed_content(tmp_path, defect):
    binding, request, route, observed = upload_fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    if defect == "content_hash": observed["download"]["content"] = b'x' * request["bytes"]
    elif defect == "content_size": observed["download"]["content"] += b'\n'
    elif defect == "no_content": del observed["download"]
    elif defect == "asserted_hash_only":
        del observed["download"]["content"]
        observed["download"]["content_sha256"] = request["content_sha256"]
    elif defect == "filename": observed["response"]["filename"] = "another-attempt.jsonl"
    elif defect == "purpose": observed["response"]["purpose"] = "assistants"
    elif defect == "metadata_size": observed["response"]["bytes"] += 1
    elif defect == "missing_metadata_size": del observed["response"]["bytes"]
    elif defect == "download_id": observed["download"]["object_id"] = "file-another"
    elif defect == "download_transport": observed["download"]["transport"] = transport(resource="foreign")
    else: observed["download"]["method"] = "POST"
    observed["response_sha256"] = journal.digest(observed["response"])
    with pytest.raises(ValueError):
        reconcile(tmp_path, binding, request, route, [observed])
    assert not (tmp_path / "upload_train/resolution.json").exists()


@pytest.mark.parametrize("defect", ["changed_content", "invalid_base64", "noncanonical_base64", "hash", "bytes", "metadata_link"])
def test_accepted_upload_rechecks_content_even_if_receipt_hashes_are_recomputed(tmp_path, defect):
    binding, request, route, observed = upload_fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    reconcile(tmp_path, binding, request, route, [observed])
    proof_path = tmp_path / "upload_train/reconciliations/get-one.json"
    proof = journal._read(proof_path)
    download = proof["observations"][0]["download"]
    if defect == "changed_content": download["content_base64"] = base64.b64encode(b'x' * request["bytes"]).decode()
    elif defect == "invalid_base64": download["content_base64"] += "!"
    elif defect == "noncanonical_base64": download["content_base64"] += "\n"
    elif defect == "hash": download["content_sha256"] = "b" * 64
    elif defect == "bytes": download["bytes"] += 1
    else: download["metadata_response_sha256"] = "b" * 64
    replace_receipt(proof_path, proof)
    resolution_path = tmp_path / "upload_train/resolution.json"
    resolution = journal._read(resolution_path)
    resolution["reconciliation_sha256"] = journal._read(proof_path)["receipt_sha256"]
    replace_receipt(resolution_path, resolution)
    with pytest.raises(ValueError):
        journal.accepted(tmp_path, binding)


def test_accepted_receipt_write_failure_retains_intent_and_returned_id(tmp_path, monkeypatch):
    binding, request, route = fixture()
    original_write = journal._write
    def failed_write(path, value):
        if Path(path).name == "accepted.json":
            raise OSError("simulated persistence failure")
        return original_write(path, value)
    monkeypatch.setattr(journal, "_write", failed_write)
    with pytest.raises(OSError):
        dispatch(tmp_path, binding, request, route, lambda _: response())
    error = journal._read(tmp_path / "create_job/error.json")
    assert error["phase"] == "persist_response" and error["returned_object_id"] == "ftjob-one"
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Replay after persistence failure"))
    with pytest.raises(ValueError, match="contradicts"):
        reconcile(tmp_path, binding, request, route, [get_observation(request, route, "ftjob-other")])
    assert reconcile(tmp_path, binding, request, route, [get_observation(request, route)])["status"] == "resolved"


@pytest.mark.parametrize("field", ["intent_sha256", "binding_sha256"])
def test_reconciliation_refuses_foreign_error_receipt(tmp_path, field):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    path = tmp_path / "create_job/error.json"
    receipt = journal._read(path)
    receipt[field] = "b" * 64
    replace_receipt(path, receipt)
    with pytest.raises(ValueError, match="Error receipt belongs to another intent"):
        reconcile(tmp_path, binding, request, route, [get_observation(request, route)])
    assert not (tmp_path / "create_job/resolution.json").exists()


def test_partial_accepted_receipt_is_preserved_without_automatic_recovery(tmp_path, monkeypatch):
    binding, request, route = fixture()
    original_write = journal._write
    def partial_write(path, value):
        if Path(path).name == "accepted.json":
            Path(path).write_text('{"status":', encoding="utf-8")
            raise OSError("interrupted acknowledgment persistence")
        return original_write(path, value)
    monkeypatch.setattr(journal, "_write", partial_write)
    with pytest.raises(OSError):
        dispatch(tmp_path, binding, request, route, lambda _: response())
    damaged = tmp_path / "create_job/accepted.json"
    before = damaged.read_bytes()
    with pytest.raises(ValueError):
        journal.accepted(tmp_path, binding)
    with pytest.raises(ValueError):
        reconcile(tmp_path, binding, request, route, [get_observation(request, route)])
    assert damaged.read_bytes() == before
    assert not (tmp_path / "create_job/resolution.json").exists()
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Replayed after corrupt acknowledgment"))


@pytest.mark.parametrize("count,complete,status", [(0, True, "unresolved_no_match"),
    (1, False, "unresolved_incomplete_enumeration"), (2, True, "unresolved_ambiguous")])
def test_zero_partial_or_multiple_matches_never_resolve(tmp_path, count, complete, status):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observations = [get_observation(request, route, "ftjob-" + str(i)) for i in range(count)]
    assert reconcile(tmp_path, binding, request, route, observations, complete=complete)["status"] == status
    with pytest.raises(journal.AlreadyAttempted):
        journal.accepted(tmp_path, binding)
    if count == 2:
        assert reconcile(tmp_path, binding, request, route, observations[:1], name="get-two")["status"] == "unresolved_prior_ambiguity"


@pytest.mark.parametrize("defect", ["method", "request", "transport", "missing_response", "response_hash", "old_object"])
def test_reconciliation_refuses_insufficient_or_foreign_identity(tmp_path, defect):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route)
    if defect == "method": observed["method"] = "POST"
    elif defect == "request": observed["request"] = {"suffix": "missing-full-identity"}
    elif defect == "transport": observed["transport"] = transport(resource="foreign")
    elif defect == "missing_response": del observed["response"]
    elif defect == "response_hash": observed["response_sha256"] = "b" * 64
    else:
        observed["response"]["created_at"] -= 3600
        observed["response_sha256"] = journal.digest(observed["response"])
    with pytest.raises(ValueError):
        reconcile(tmp_path, binding, request, route, [observed])
    assert not (tmp_path / "create_job/resolution.json").exists()


def test_resolution_requires_unchanged_linked_get_proof(tmp_path):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    reconcile(tmp_path, binding, request, route, [get_observation(request, route)])
    (tmp_path / "create_job/reconciliations/get-one.json").write_text('{}')
    with pytest.raises(ValueError, match="receipt changed"):
        journal.accepted(tmp_path, binding)


def test_accepted_create_rechecks_raw_identity_with_recomputed_proof_checksums(tmp_path):
    binding, request, route = fixture()
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, binding, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    reconcile(tmp_path, binding, request, route, [get_observation(request, route)])
    proof_path = tmp_path / "create_job/reconciliations/get-one.json"
    proof = journal._read(proof_path)
    observed = proof["observations"][0]
    observed["response"]["model"] = "unrelated-model"
    observed["response_sha256"] = journal.digest(observed["response"])
    replace_receipt(proof_path, proof)
    resolution_path = tmp_path / "create_job/resolution.json"
    resolution = journal._read(resolution_path)
    resolution["reconciliation_sha256"] = journal._read(proof_path)["receipt_sha256"]
    replace_receipt(resolution_path, resolution)
    with pytest.raises(ValueError, match="Raw GET identity differs"):
        journal.accepted(tmp_path, binding)


def test_cancel_requires_exact_accepted_job_and_is_sent_once(tmp_path):
    create, create_request, route = fixture()
    dispatch(tmp_path, create, create_request, route, lambda _: response())
    wrong, wrong_request, _ = fixture("cancel_job", {"job_id": "ftjob-foreign"})
    with pytest.raises(ValueError, match="job ID differs"):
        dispatch(tmp_path, wrong, wrong_request, route, lambda _: pytest.fail("Cancelled foreign job"))
    cancel, request, _ = fixture("cancel_job", {"job_id": "ftjob-one"})
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, cancel, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, cancel, request, route, lambda _: pytest.fail("Repeated cancellation"))
    pending = reconcile(tmp_path, cancel, request, route, [get_observation(request, route)])
    assert pending["status"] == "unresolved_cancellation_not_confirmed"
    terminal = reconcile(tmp_path, cancel, request, route, [get_observation(request, route, status="cancelled")], name="get-two")
    assert terminal["status"] == "observed_cancelled"


@pytest.mark.parametrize("defect", ["different_job", "missing_status", "different_acceptance"])
def test_cancel_get_identity_remains_bound_to_the_exact_accepted_job(tmp_path, defect):
    create, create_request, route = fixture()
    dispatch(tmp_path, create, create_request, route, lambda _: response())
    cancel, request, _ = fixture("cancel_job", {"job_id": "ftjob-one"})
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, cancel, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    observed = get_observation(request, route, status="cancelled")
    if defect == "different_job":
        observed["object_id"] = observed["response"]["id"] = "ftjob-other"
    elif defect == "missing_status":
        del observed["response"]["status"]
    else:
        path = tmp_path / "create_job/accepted.json"
        receipt = journal._read(path)
        receipt["at"] = (NOW + timedelta(seconds=1)).isoformat()
        replace_receipt(path, receipt)
    observed["response_sha256"] = journal.digest(observed["response"])
    with pytest.raises(ValueError):
        reconcile(tmp_path, cancel, request, route, [observed])


@pytest.mark.parametrize("status", ["running", "succeeded", "failed", "cancelling"])
def test_other_job_states_do_not_establish_cancelled(tmp_path, status):
    create, create_request, route = fixture()
    dispatch(tmp_path, create, create_request, route, lambda _: response())
    cancel, request, _ = fixture("cancel_job", {"job_id": "ftjob-one"})
    with pytest.raises(TimeoutError):
        dispatch(tmp_path, cancel, request, route, lambda _: (_ for _ in ()).throw(TimeoutError()))
    receipt = reconcile(tmp_path, cancel, request, route, [get_observation(request, route, status=status)])
    assert receipt["status"] == "unresolved_cancellation_not_confirmed"


def test_concurrent_mutations_have_one_callback_under_os_lock(tmp_path):
    binding, request, route = fixture()
    entered, release = Event(), Event()
    errors, calls = [], []
    def mutate(_):
        calls.append(True)
        entered.set()
        assert release.wait(10)
        return response()
    def owner():
        try: dispatch(tmp_path, binding, request, route, mutate)
        except BaseException as exc: errors.append(exc)
    thread = Thread(target=owner)
    thread.start()
    try:
        assert entered.wait(5)
        with pytest.raises(journal.JournalBusy):
            dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Competing mutation sent"))
    finally:
        release.set()
        thread.join(10)
    assert not thread.is_alive() and not errors and calls == [True]


def test_real_process_crash_releases_lock_but_never_allows_redispatch(tmp_path):
    binding, request, route = fixture()
    (tmp_path / "spec.json").write_text(json.dumps({"binding": binding, "request": request, "route": route}))
    code = """import json,os,sys
from pathlib import Path
from labs.hc4 import training_journal as journal
root=Path(sys.argv[1]); spec=json.loads((root/'spec.json').read_text())
def mutation(request):
    (root/'service-side-effect').write_text('one request')
    os._exit(7)
journal.dispatch(root,spec['binding'],spec['request'],spec['route'],mutation)
"""
    child = subprocess.run([sys.executable, "-B", "-c", code, str(tmp_path)],
                           cwd=Path(__file__).resolve().parents[3], capture_output=True, timeout=15)
    assert child.returncode == 7, child.stderr.decode()
    assert (tmp_path / "service-side-effect").read_text() == "one request"
    assert (tmp_path / "create_job/intent.json").exists()
    assert not (tmp_path / "create_job/accepted.json").exists()
    assert not (tmp_path / "create_job/error.json").exists()
    with pytest.raises(journal.AlreadyAttempted):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Replayed crashed POST"))


def test_malformed_response_and_nonfinite_request_fail_closed(tmp_path):
    binding, request, route = fixture()
    with pytest.raises(ValueError):
        dispatch(tmp_path, binding, request, route, lambda _: {"status": "accepted-but-missing-id"})
    assert journal._read(tmp_path / "create_job/error.json")["status"] == "unknown"
    with pytest.raises(ValueError):
        fixture(request={"temperature": float("nan")})


def test_partial_intent_never_invokes_callback(tmp_path):
    binding, request, route = fixture()
    (tmp_path / "create_job").mkdir()
    (tmp_path / "create_job/intent.json").write_text('{"binding":')
    with pytest.raises(ValueError):
        dispatch(tmp_path, binding, request, route, lambda _: pytest.fail("Partial intent replayed"))


def test_transport_receipt_contains_only_fingerprints_and_public_route(tmp_path):
    actual = transport(resource="private resource identity", endpoint="https://private.example.invalid/project/openai/v1/")
    assert "private" not in json.dumps(actual)
    with pytest.raises(ValueError, match="credential-bearing"):
        transport(endpoint="https://user:password@example.invalid/openai/v1/")
