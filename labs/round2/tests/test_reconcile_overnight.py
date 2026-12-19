"""Invented evidence verifies fail-closed, no-replay overnight reconciliation."""
from copy import deepcopy
from datetime import UTC, datetime
import json
from pathlib import Path

import pytest
from labs.round2 import reconcile_overnight as r


def put(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(r.h.json_bytes(value))


def read(root, name):
    return json.loads((root / name).read_bytes())


def change(root, name, mutate):
    value = read(root, name)
    mutate(value)
    put(root, name, value)


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(r.time, "time", lambda: 20000.)
    monkeypatch.setattr(r, "N", 3)
    pins = {}
    for name in r.PINS:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(r.h.json_bytes({"model": "gpt-oss-20b"}) if name.endswith("recipe.json") else b"fixture source\n")
        pins[name] = r.h.sha(path.read_bytes())
    monkeypatch.setattr(r, "PINS", pins)
    (tmp_path / "labs/round2/reconcile_overnight.py").write_bytes(b"fixture recovery\n")
    recipe = pins["evidence/round2/recipe.json"]
    queue = {"task": "T78", "status": "needs_reconciliation", "recipe_sha256": recipe,
             "account_sha256": "account", "started_epoch": 500., "deadline_epoch": 500. + 58 * 3600,
             "candidates": {cid: {**item, "status": "complete"} for cid, item in r.h.candidates().items()}}
    sources = {}
    for cid, ep in ((r.A1, 1), (r.A3, 3)):
        admission = {"candidate_id": cid, "pack": "a-extract", "account_sha256": "account", "recipe_sha256": recipe,
                     "response": {"id": r.JOBS[cid], "model": "gpt-oss-20b-11"},
                     "hyperparameters": {"n_epochs": ep, "learning_rate_multiplier": .3},
                     "training_file": "file-train", "validation_file": "file-val"}
        status = {"id": r.JOBS[cid], "status": "succeeded", "model": "gpt-oss-20b-11", "fine_tuned_model": "tuned-" + cid,
                  "training_file": "file-train", "validation_file": "file-val"}
        put(tmp_path, r.serving(cid, "source-submit"), admission)
        put(tmp_path, r.serving(cid, "source-status"), status)
        put(tmp_path, f"evidence/round2/training/{cid}/submit.json", admission)
        source = {"candidate_id": cid, "pack": "a-extract", "epochs": ep, "name": f"fsi-r2-a-extract-e{ep}-78a1",
                  "job_id": r.JOBS[cid], "account_sha256": "account", "recipe_sha256": recipe, "model": status["fine_tuned_model"],
                  "submit_sha256": r.h.sha((tmp_path / r.serving(cid, "source-submit")).read_bytes()),
                  "status_sha256": r.h.sha((tmp_path / r.serving(cid, "source-status")).read_bytes())}
        sources[cid] = source
        queue["candidates"][cid].update(status="needs_reconciliation", job_id=r.JOBS[cid], attempt_started_at="original-attempt",
            terminal_training_sha256=r.canonical_hash({k: status.get(k) for k in
                ("id", "status", "model", "fine_tuned_model", "training_file", "validation_file")}))
        put(tmp_path, f"{r.PUBLIC}/{'a1' if cid == r.A1 else 'a3'}-absence.json",
            {"task": "T78", "candidate_id": cid, "name": source["name"], "account_sha256": "account",
             "method": "GET", "http_status": 404, "error_code": "DeploymentNotFound", "cloud_mutations": 0,
             "observed_at": datetime.fromtimestamp(20000, UTC).isoformat()})
    queue["candidates"][r.A1]["reason"] = "validation_did_not_complete"
    queue["candidates"][r.A3].update(reason="validation_or_receipt_needs_reconciliation", error={"type": "ValueError"})
    for name in r.QUEUE:
        put(tmp_path, name, queue)
    put(tmp_path, r.serving(r.A3, "validation"), {"source": sources[r.A3], "status": "needs_reconciliation", "configurations": {},
        "error": {"type": "ValueError", "error_code": None}, "cleanup_status": "no_intent"})
    intent = {**sources[r.A1], "requested_epoch": 1000., "delete_by_epoch": 8200.}
    state = {"intent_sha256": r.canonical_hash(intent), "status": "deleted", "observed_owned": True, "put_dispatched": True,
             "created_at": datetime.fromtimestamp(1010, UTC).isoformat(), "absent_at": datetime.fromtimestamp(5000, UTC).isoformat()}
    put(tmp_path, r.serving(r.A1, "intent"), intent)
    put(tmp_path, r.serving(r.A1, "state"), state)
    put(tmp_path, f"outputs/round2/serving/{r.A1}/state.json", state)
    validation = {"source": sources[r.A1], "status": "needs_reconciliation", "completed_at": "completed",
                  "cleanup_error": {"type": "ArmError", "error_code": "NotFound"}, "configurations": {}}
    for effort in ("medium", "high"):
        key = f"{r.A1}-{effort}-8192"
        local = f"outputs/round2/a-extract/validation/{key}"
        identity = {"deployment": sources[r.A1]["name"], "account_sha256": "account", "endpoint_sha256": "endpoint",
                    "model": {"name": sources[r.A1]["model"], "format": "OpenAI-OSS"}, "created_at": state["created_at"],
                    "sku": {"name": "GlobalStandard", "capacity": 100}}
        options = {"reasoning_effort": effort, "max_completion_tokens": 8192, "temperature": 1.0}
        contract = {"identity": identity, "pack": "a-extract", "split": "val", "variant": "round2", "key": key,
                    "n": r.N, "samples_per_item": 1, "limit": None, "sdk_max_retries": 0, "source_sha256": "validation-only",
                    "options": options, "implementation_sha256": {k: pins[f"labs/round2/{k}.py"] for k in ("infer", "evaluate")}}
        put(tmp_path, local + "/contract.json", contract)
        rows, attempts = [], []
        for i in range(r.N):
            messages = [{"role": "user", "content": f"invented validation {i}"}]
            request = {"record_id": str(i), "sample_index": 0, "messages": messages, "source_sha256": "validation-only",
                       "incarnation_sha256": r.canonical_hash(identity), "deployment": identity["deployment"],
                       "model": identity["model"], "options": options, "endpoint_sha256": "endpoint", "route": "openai/v1/chat/completions"}
            request_sha = r.canonical_hash(request)
            attempt = f"{effort}-attempt-{i}"
            response = {"output": "{}", "error": None, "attempts": 1, "sdk_max_retries": 0, "_budget_attempt_id": attempt}
            saved = {"contract": request, "request_sha256": request_sha, "response": response,
                     "response_sha256": r.canonical_hash(response), "captured_at": "captured"}
            put(tmp_path, local + f"/responses/{request_sha}.json", saved)
            put(tmp_path, local + f"/pending/{request_sha}.json", {"contract": request, "request_sha256": request_sha,
                "budget_attempt_id": attempt, "status": "dispatch_may_have_been_sent"})
            attempts.append({"id": attempt, "request_sha256": request_sha, "status": "response_saved"})
            rows.append({"id": str(i), "pack": "a-extract", "split": "val", "variant": "round2", "source_sha256": "validation-only",
                         "messages": messages, "samples": [{**response, "sample_id": request_sha, "sample_index": 0,
                             "request_sha256": request_sha, "captured_at": "captured"}]})
        put(tmp_path, local + "/budget.json", {"attempts": attempts})
        capture = {"complete": True, "selection_eligible": True, "contract": contract, "contract_sha256": r.canonical_hash(contract),
                   "rows": rows, "rows_sha256": r.canonical_hash(rows), "summary": {"n": r.N},
                   "budget": {"attempts": r.N, "pending_reservations": 0}}
        cap_path = f"evidence/round2/a-extract/validation/{key}.json"
        put(tmp_path, cap_path, capture)
        validation["configurations"][effort] = {"path": cap_path, "sha256": r.h.sha((tmp_path / cap_path).read_bytes()),
            "contract_sha256": capture["contract_sha256"], "rows_sha256": capture["rows_sha256"], "summary": capture["summary"]}
    put(tmp_path, r.serving(r.A1, "validation"), validation)
    (tmp_path / "evidence/RESOURCES.md").write_text("# Resources\n", encoding="utf-8")
    put(tmp_path, "outputs/round2/validation-allowance.json", {"runs": {}})
    put(tmp_path, "evidence/round2/serving/reservations.json", {"candidates": {r.A1: .6}})
    monkeypatch.setattr(r, "FAILURE_PINS", {name: r.h.sha((tmp_path / name).read_bytes()) for name in r.FAILURE_PINS})
    return tmp_path


def test_apply_preserves_every_capture_deadline_and_other_candidate(world):
    audit = r.audit(world)
    original = {name: (world / name).read_bytes() for name in (*r.QUEUE, r.serving(r.A1, "validation"), r.serving(r.A3, "validation"))}
    unchanged = {name: (world / name).read_bytes() for name in audit["audit"]["sources_sha256"] if name not in original}
    result = r.apply(audit["audit_sha256"], world)
    assert result["cloud_operations"] == result["deadline_changes"] == result["capture_changes"] == 0
    for name, data in unchanged.items():
        assert (world / name).read_bytes() == data
    for name, data in original.items():
        assert (world / r.ARCHIVE / "original" / name).read_bytes() == data
    queue = read(world, r.QUEUE[0])
    before = json.loads(original[r.QUEUE[0]])
    assert queue["deadline_epoch"] == before["deadline_epoch"] and queue["started_epoch"] == before["started_epoch"]
    assert queue["candidates"][r.A1]["attempt_started_at"] == "original-attempt"
    assert queue["candidates"][r.A1]["status"] == "complete"
    assert "attempt_started_at" not in queue["candidates"][r.A3]
    assert not (world / r.serving(r.A3, "validation")).exists()
    for cid in set(queue["candidates"]) - {r.A1, r.A3}:
        assert queue["candidates"][cid] == before["candidates"][cid]
    assert r.apply(audit["audit_sha256"], world) == result


@pytest.mark.parametrize("kind", ["a3_intent", "a3_local", "a3_capture", "a3_reservation", "a3_hosting", "a3_registry",
                                 "source", "recipe", "capture", "extra_pending", "pending_budget", "response", "wrong_proof",
                                 "stale_proof", "ttl", "identity", "queue_bytes"])
def test_rejects_any_changed_or_uncertain_evidence(world, kind):
    audit = r.audit(world)
    local = f"outputs/round2/a-extract/validation/{r.A1}-medium-8192"
    if kind == "a3_intent":
        put(world, r.serving(r.A3, "intent"), {})
    elif kind == "a3_local":
        put(world, f"outputs/round2/serving/{r.A3}/state.json", {})
    elif kind == "a3_capture":
        put(world, f"outputs/round2/a-extract/validation/{r.A3}-medium-8192/pending/a.json", {})
    elif kind == "a3_reservation":
        put(world, "outputs/round2/validation-allowance.json", {"runs": {r.A3: {}}})
    elif kind == "a3_hosting":
        put(world, "evidence/round2/serving/reservations.json", {"candidates": {r.A3: .6}})
    elif kind == "a3_registry":
        (world / "evidence/RESOURCES.md").write_text("fsi-r2-a-extract-e3-78a1", encoding="utf-8")
    elif kind in {"source", "recipe"}:
        (world / ("labs/round2/serving.py" if kind == "source" else "evidence/round2/recipe.json")).write_text("changed", encoding="utf-8")
    elif kind == "extra_pending":
        put(world, local + "/pending/unmatched.json", {})
    elif kind == "pending_budget":
        change(world, local + "/budget.json", lambda x: x["attempts"][0].update(status="reserved"))
    elif kind == "response":
        path = next((world / local / "responses").glob("*.json"))
        change(world, path.relative_to(world).as_posix(), lambda x: x["response"].update(output="changed"))
    elif kind in {"wrong_proof", "stale_proof"}:
        change(world, r.PUBLIC + "/a3-absence.json", lambda x: x.update(name="wrong") if kind == "wrong_proof"
               else x.update(observed_at=datetime.fromtimestamp(0, UTC).isoformat()))
    elif kind == "ttl":
        change(world, r.serving(r.A1, "intent"), lambda x: x.update(delete_by_epoch=99999))
    elif kind == "identity":
        change(world, r.serving(r.A3, "source-status"), lambda x: x.update(fine_tuned_model="other"))
    elif kind == "queue_bytes":
        (world / r.QUEUE[1]).write_bytes((world / r.QUEUE[1]).read_bytes() + b"\n")
    else:
        change(world, f"evidence/round2/a-extract/validation/{r.A1}-medium-8192.json", lambda x: x.update(complete=False))
    with pytest.raises((ValueError, KeyError)):
        r.apply(audit["audit_sha256"], world)


def test_partial_transaction_resumes_without_repeating_work(world, monkeypatch):
    audit = r.audit(world)
    atomic = r.h._atomic
    def crash(path, data):
        if path == world / r.QUEUE[1]:
            raise RuntimeError("fixture crash")
        atomic(path, data)
    monkeypatch.setattr(r.h, "_atomic", crash)
    with pytest.raises(RuntimeError):
        r.apply(audit["audit_sha256"], world)
    monkeypatch.setattr(r.h, "_atomic", atomic)
    assert r.apply(audit["audit_sha256"], world)["status"] == "applied"


def test_partial_transaction_rejects_late_unmatched_dispatch(world, monkeypatch):
    audit = r.audit(world)
    atomic = r.h._atomic
    def crash(path, data):
        if path == world / r.QUEUE[1]:
            raise RuntimeError("fixture crash")
        atomic(path, data)
    monkeypatch.setattr(r.h, "_atomic", crash)
    with pytest.raises(RuntimeError):
        r.apply(audit["audit_sha256"], world)
    monkeypatch.setattr(r.h, "_atomic", atomic)
    put(world, f"outputs/round2/a-extract/validation/{r.A1}-medium-8192/pending/new.json", {})
    with pytest.raises(ValueError, match="directory changed"):
        r.apply(audit["audit_sha256"], world)


def test_audit_does_not_write_anything(world):
    before = {p.relative_to(world).as_posix(): p.read_bytes() for p in world.rglob("*") if p.is_file()}
    r.audit(world)
    assert before == {p.relative_to(world).as_posix(): p.read_bytes() for p in world.rglob("*") if p.is_file()}


def test_original_invalid_gate_is_not_rewritten(world):
    path = r.serving(r.A1, "validation")
    # The helper copies the summaries exactly, regardless of gate failure.
    audit = r.audit(world)
    original = read(world, path)["configurations"]
    r.apply(audit["audit_sha256"], world)
    assert read(world, path)["configurations"] == original
