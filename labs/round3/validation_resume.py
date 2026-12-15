"""Continue an interrupted validation sample without replacing its first answers.

The old plan, deployment incarnation, requests and answers stay immutable.
A committed 600-slot registration assigns each case/sample ordinal either to
an existing answer or to one fresh bounded measurement host. This module
does not train, create hosts, choose epochs, or read any held-out split.
"""
from __future__ import annotations

import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import traceback
import uuid
from urllib.parse import urlparse

from fsi_ft.clients import TOKEN_SCOPE, make_client
from fsi_ft.config import Settings
from fsi_ft.data import hash_file, _SECRET_PATTERNS, _has_secret
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, stamp
from labs.lab01.evaluate import SerialTokenCredential
from labs.lab04.run_cloud import resource_lock
from labs.round2 import infer
from labs.round2.scoped_eval import public_safe
from labs.round2.scoped_host import ScopedCliCredential
from . import candidate_lineage, capture as original, evaluate, host, recovery_validation, train

ROOT = Path(__file__).resolve().parents[2]
KIND = "round3-validation-continuation"
SOURCE = "labs/round3/validation_resume.py"
SOURCES = (SOURCE, *original.RESOURCE_SOURCES)
TRAINING_WINDOW = "evidence/round3/training-window-v2/plan.json"
LATEST_DELETE_BY = "2026-12-20T19:30:00+00:00"
LATEST_DELETE_BY_EPOCH = 1797795000.0
AEXTRACT_CID = "a-extract-e1-lr03-bs1-r1"
AEXTRACT_CORRECTION = ("evidence/round3/recovery/bs1-r1/validation/" + AEXTRACT_CID
    + "/lifecycle/J1170-cause-correction.json")
Q93_RECONCILIATION = "evidence/round3/verification/J1247-startup-reconciliation.json"
Q93_OPERATIONS = {
    "a-code-e1-lr03-bs1-r1": "a-code-e1-resume1",
    AEXTRACT_CID: "a-extract-e1-resume1",
}
Q94_CLEANUPS = {
    "a-extract-e2-lr03-bs1-r1": ("a-extract-e2-cont1", "153863f0f92e4882a317664caf3ae74a", "J1203"),
    "b-code-e1-lr03-bs1-r1": ("b-code-e1-cont1", "0a77d83e76264781866edd2b0261e9f7", "J1213"),
}


def paths(cid, operation_id, *, root=ROOT):
    if not candidate_lineage.parse(cid)["recovery"]:
        raise ValueError("Continuation supports the registered batch-one candidates only")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,38}", str(operation_id)):
        raise ValueError("Use a unique safe continuation operation ID")
    local, public = original.paths(cid, root=Path(root))
    return local / "continuations" / operation_id, public / "continuations" / operation_id


def reference(path, root):
    return {"path": Path(path).relative_to(root).as_posix(), "sha256": hash_file(path)}


def committed_dependencies(root, references, *, runner=None):
    """Check many exact HEAD blobs in one batch, with one snapshotted commit."""
    root, runner = Path(root), runner or subprocess.run
    names = list(references)
    for name in names:
        if (not isinstance(name, str) or any(c in name for c in "\r\n\0\\")
                or Path(name).is_absolute() or ".." in Path(name).parts
                or not (root / name).resolve().is_relative_to(root.resolve())
                or not re.fullmatch(r"[a-f0-9]{64}", str(references[name]))):
            raise ValueError("Unsafe committed dependency path or digest")
        if hash_file(root / name) != references[name]:
            raise ValueError("Committed continuation dependency changed")
    if not names:
        return dict(references)
    revision = runner(["git", "rev-parse", "--verify", "HEAD"], cwd=root,
        capture_output=True, timeout=60, check=True).stdout.strip()
    if not re.fullmatch(rb"[a-f0-9]{40}", revision):
        raise ValueError("No exact committed continuation snapshot")
    request = b"".join(revision + b":" + name.encode("utf-8") + b"\n" for name in names)
    output = runner(["git", "cat-file", "--batch"], cwd=root, input=request,
        capture_output=True, timeout=120, check=True).stdout
    offset = 0
    for name in names:
        newline = output.find(b"\n", offset)
        header = output[offset:newline].split() if newline >= 0 else []
        if len(header) != 3 or header[1] != b"blob" or not header[2].isdigit():
            raise ValueError("A committed continuation dependency is missing or not a blob")
        size, start = int(header[2]), newline + 1
        end = start + size
        if (end >= len(output) or output[end:end + 1] != b"\n"
                or hashlib.sha256(output[start:end]).hexdigest() != references[name]):
            raise ValueError("Committed continuation dependency bytes differ")
        offset = end + 1
    if offset != len(output):
        raise ValueError("Unexpected committed dependency batch output")
    return dict(references)


def prior_operation(cid, operation_id, receipt_reference, *, root=ROOT):
    """Q93 permits one fresh successor to two zero-dispatch startup failures."""
    from . import measurement_host as mh
    root = Path(root)
    old_operation = Q93_OPERATIONS.get(cid)
    if old_operation is None or operation_id != old_operation.removesuffix("1") + "2":
        raise ValueError("Q93 permits only the two named resume2 operations")
    receipt = checked(receipt_reference, root, expected=Q93_RECONCILIATION)
    rows = receipt.get("operations", [])
    if (receipt.get("task") != "T83" or receipt.get("job") != "J1247"
            or receipt.get("kind") != "failed-continuation-startup-reconciliation"
            or receipt.get("status") != "failed_before_host_or_capture_admission"
            or receipt.get("cloud_mutations") != 0 or receipt.get("model_inference_requests") != 0
            or len(rows) != 2
            or {(row.get("candidate_id"), row.get("operation_id")) for row in rows}
               != set(Q93_OPERATIONS.items())):
        raise ValueError("Q93 requires both preserved zero-dispatch startup failures")
    files, prior = {receipt_reference["path"]: receipt_reference["sha256"]}, None
    for row in rows:
        candidate, operation = row["candidate_id"], row["operation_id"]
        local, public = paths(candidate, operation, root=root)
        host_local, host_public = mh.paths(operation, root=root)
        registration_ref = reference(public / "registration.json", root)
        registration = checked(registration_ref, root)
        spec_ref = reference(host_public / "spec.json", root)
        spec = checked(spec_ref, root)
        guard_refs = row.get("guard", {})
        if set(guard_refs) != {"guard-intent.json", "guard-state.json"}:
            raise ValueError("Q93 needs both exact guard references")
        guard = checked(guard_refs.get("guard-intent.json"), root,
            expected=(host_public / "guard-intent.json").relative_to(root).as_posix())
        terminal = checked(guard_refs.get("guard-state.json"), root,
            expected=(host_public / "guard-state.json").relative_to(root).as_posix())
        if (registration.get("task") != "T83" or registration.get("kind") != KIND
                or registration.get("candidate_id") != candidate or registration.get("operation_id") != operation
                or registration.get("registration_sha256") != canonical_hash(
                    {k: value for k, value in registration.items() if k != "registration_sha256"})
                or registration.get("prior_operation_reference") is not None
                or spec.get("task") != "T83" or spec.get("role") != "validation"
                or spec.get("operation_id") != operation or spec.get("candidate_id") != candidate
                or spec.get("validation_reference") != registration_ref
                or spec.get("spec_sha256") != canonical_hash({k: value for k, value in spec.items() if k != "spec_sha256"})
                or guard.get("task") != "T83" or guard.get("operation_id") != operation
                or guard.get("spec_reference") != spec_ref or guard.get("spec_sha256") != spec["spec_sha256"]
                or terminal.get("task") != "T83" or terminal.get("operation_id") != operation
                or terminal.get("status") != "no_owner_started"
                or terminal.get("guard_intent_sha256") != canonical_hash(guard)
                or row.get("host_intent_exists") is not False or row.get("segment_exists") is not False
                or row.get("requests_or_responses") != 0
                or row.get("process_locks_live") != {name: False for name in ("host", "guard", "admission", "cleanup")}):
            raise ValueError("Q93 prior operation identity or terminal evidence differs")
        for base in (host_local, host_public):
            if (base / "intent.json").exists() or (base / "state.json").exists():
                raise ValueError("Q93 prior operation has a host intent or state")
            for name, ref in guard_refs.items():
                path = base / name
                if path.is_file() and hash_file(path) != ref["sha256"]:
                    raise ValueError("Q93 prior guard bytes changed")
        if any(mh.process_alive(operation, name, root=root) for name in ("host", "guard", "admission", "cleanup")):
            raise ValueError("Q93 prior operation still has a live process owner")
        if (any((base / name).exists() for base in (local, public)
                for name in ("segment-plan.json", "segment-receipt.json", "candidate.json", "verification.json"))
                or any(p.is_file() for base in (local, public) for index in (0, 1)
                       for kind in ("intents", "responses") for p in (base / f"sample{index}" / kind).glob("*"))):
            raise ValueError("Q93 prior operation has a segment, request or answer")
        for ref in (registration_ref, spec_ref, *guard_refs.values()):
            files[ref["path"]] = ref["sha256"]
        if candidate == cid:
            prior = registration
    return {"files": files, "registration": prior, "operation_id": old_operation}


def unique_continuation(cid, operation_id, *, root=ROOT, prior_operation_reference=None):
    """Keep one dispatch owner; only Q93's failed startup may have a successor."""
    _, public = original.paths(cid, root=Path(root))
    existing = {p.parent.name for p in (public / "continuations").glob("*/registration.json")}
    prior = (prior_operation(cid, operation_id, prior_operation_reference, root=root)
             if prior_operation_reference is not None else None)
    allowed = {operation_id} | ({prior["operation_id"]} if prior else set())
    if existing - allowed:
        raise ValueError("Another continuation already owns this candidate's missing sample ordinals")
    return prior


def exact_archive(source, target):
    """Publish the exact journal bytes, never recanonicalize or replace them."""
    raw = Path(source).read_bytes()
    target = Path(target)
    if target.exists():
        if target.read_bytes() != raw:
            raise ValueError("Archived first-dispatch bytes changed")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as handle:
        handle.write(raw)


def workload_ceiling(records, slots):
    by_id = {r["id"]: r for r in records}
    return max(len(json.dumps(by_id[s["record_id"]]["messages"], ensure_ascii=False).encode("utf-8"))
               for s in slots if s.get("source", "new") == "new")


def training_window(root):
    raw = recovery_validation._committed(root, TRAINING_WINDOW)
    value = json.loads(raw)
    if (value.get("task") != "T83" or value.get("kind") != "fixed-training-window-v2"
            or value.get("decision", {}).get("question") != "Q80"
            or value.get("delete_by") != LATEST_DELETE_BY
            or type(value.get("delete_by_epoch")) not in (int, float)
            or value["delete_by_epoch"] != LATEST_DELETE_BY_EPOCH
            or datetime.fromisoformat(value["delete_by"]).timestamp() != value["delete_by_epoch"]
            or value.get("automatic_deadline_renewal") is not False
            or value.get("plan_sha256") != canonical_hash({k: v for k, v in value.items() if k != "plan_sha256"})):
        raise ValueError("Continuation must retain the exact Q80 training horizon")
    return value, {"path": TRAINING_WINDOW, "sha256": hashlib.sha256(raw).hexdigest()}


def checked(reference, root, *, expected=None, committed=False):
    if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
        raise ValueError("An exact path and byte hash are required")
    relative = reference["path"]
    if (not isinstance(relative, str) or "\\" in relative or ".." in Path(relative).parts
            or Path(relative).is_absolute() or not relative.startswith("evidence/round3/")):
        raise ValueError("Continuation reference escapes round-3 evidence")
    if expected is not None and relative != expected:
        raise ValueError("Continuation reference names a different artifact")
    path = (Path(root) / relative).resolve()
    if not path.is_relative_to(Path(root).resolve()):
        raise ValueError("Continuation reference escapes repository")
    raw = recovery_validation._committed(root, relative) if committed else path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError("Continuation artifact bytes changed")
    return json.loads(raw)


def _dated_epoch(value):
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.utcoffset() is None:
            raise ValueError("A timezone is required")
        return parsed.timestamp()
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("Cleanup provenance needs an explicit dated timestamp") from error


def build_cleanup_reconciliation(cid, operation_id, *, root=ROOT, created_at=None):
    """Build Q94's later record without modifying any original observation."""
    root = Path(root)
    allowed = Q94_CLEANUPS.get(cid)
    if allowed is None or operation_id != allowed[0]:
        raise ValueError("Q94 cleanup reconciliation is limited to its two named operations")
    _, attempt, job = allowed
    layout = candidate_lineage.paths(cid, root=root)
    public, hosting = layout["validation_public"], layout["hosting_public"]
    sources = {
        "original_lifecycle": public / f"lifecycle/{attempt}.json",
        "initial_state": public / "lifecycle/J1200-initial-host-state.json",
        "cleanup_receipt": public / f"lifecycle/{job}-cleanup.json",
        "interruption_receipt": public / "lifecycle/J1200-reconciliation.json",
        "host_intent": hosting / "intent.json", "final_state": hosting / "state.json",
        "capture_plan": public / "plan.json",
    }
    refs = {key: reference(path, root) for key, path in sources.items()}
    values = {key: checked(ref, root) for key, ref in refs.items()}
    old, initial, receipt, interruption, intent, state, plan = (
        values[key] for key in ("original_lifecycle", "initial_state", "cleanup_receipt",
            "interruption_receipt", "host_intent", "final_state", "capture_plan"))
    old_cleanup, lineage = old.get("cleanup", {}), old.get("binding", {}).get("lineage", {})
    preserved_ref = {"path": refs["final_state"]["path"], "sha256": refs["initial_state"]["sha256"]}
    if (old.get("task") != "T83" or old.get("candidate_id") != cid or old.get("attempt_id") != attempt
            or old.get("status") != "failed" or old_cleanup.get("status") != "cleanup_unconfirmed"
            or old_cleanup.get("confirmed_absent") is not False or old_cleanup.get("owner_joined") is not True
            or old_cleanup.get("intent") != refs["host_intent"] or old_cleanup.get("receipt") != preserved_ref
            or not lineage or lineage.get("candidate_id") != cid
            or any(intent.get(key) != value for key, value in lineage.items())
            or intent.get("task") != "T83" or intent.get("candidate_id") != cid
            or initial.get("status") != "cleanup_unconfirmed" or initial.get("absent_at") is not None
            or initial.get("intent_sha256") != canonical_hash(intent)
            or any(initial.get(key) != value for key, value in intent.items())
            or state.get("status") not in {"deleted", "already_absent"}
            or state.get("intent_sha256") != canonical_hash(intent)
            or any(state.get(key) != value for key, value in intent.items())
            or plan.get("task") != "T83" or plan.get("candidate_id") != cid
            or plan.get("identity", {}).get("deployment") != intent.get("name")
            or plan["identity"].get("model", {}).get("name") != lineage.get("model")
            or plan["identity"].get("created_at") != state.get("created_at")
            or initial.get("created_at") != state.get("created_at")):
        raise ValueError("Q94 original lifecycle, snapshot or exact host identity differs")
    if (receipt.get("task") != "T83" or receipt.get("candidate_id") != cid
            or receipt.get("kind") != "interrupted-validation-exact-cleanup" or receipt.get("job_id") != job
            or receipt.get("status") != state["status"] or receipt.get("confirmed_absent") is not True
            or receipt.get("cleanup_job_exit_code") != 0 or receipt.get("deployment") != intent["name"]
            or receipt.get("absent_at") != state.get("absent_at")
            or receipt.get("intent_reference") != refs["host_intent"]
            or receipt.get("initial_failure_reference") != refs["original_lifecycle"]
            or receipt.get("initial_host_state_snapshot_reference") != refs["initial_state"]
            or receipt.get("final_state_reference") != refs["final_state"]
            or receipt.get("interruption_reconciliation_reference") != refs["interruption_receipt"]
            or receipt.get("initial_snapshot_matches_failed_receipt_hash") is not True
            or receipt.get("prior_failure_and_journals_unchanged") is not True
            or receipt.get("answers_replayed") != 0 or receipt.get("scoring_performed") is not False
            or interruption.get("task") != "T83" or interruption.get("candidate_id") != cid
            or interruption.get("kind") != "interrupted-validation-reconciliation"
            or interruption.get("job_id") != "J1200" or interruption.get("failure") != refs["original_lifecycle"]
            or interruption.get("plan") != refs["capture_plan"]
            or interruption.get("initial_host_receipt", {}).get("original_reference") != preserved_ref
            or interruption["initial_host_receipt"].get("preserved_copy") != refs["initial_state"]
            or interruption["initial_host_receipt"].get("same_sha256") is not True):
        raise ValueError("Q94 exact cleanup receipt or preserved snapshot provenance differs")
    created_at = stamp() if created_at is None else created_at
    times = [_dated_epoch(value) for value in (old.get("started_at"), initial.get("created_at"),
        initial.get("cleanup_checked_at"), old.get("finished_at"), interruption.get("created_at"),
        state.get("absent_at"), receipt.get("created_at"), created_at)]
    if times != sorted(times):
        raise ValueError("Q94 later cleanup chronology differs from the original failure")
    result = {"schema_version": 1, "task": "T83", "kind": "later-validation-cleanup-reconciliation",
        "decision": "Q94", "candidate_id": cid, "operation_id": operation_id, "created_at": created_at,
        "references": refs, "original_cleanup": deepcopy(old_cleanup),
        "effective_cleanup": {"confirmed_absent": True, "owner_joined": True,
            "intent": refs["host_intent"], "receipt": refs["final_state"],
            "status": state["status"], "absent_at": state["absent_at"]},
        "artifact_files": {ref["path"]: ref["sha256"] for ref in refs.values()},
        "meaning": "Later Q94 reconciliation only. The original failed lifecycle and unconfirmed snapshot remain unchanged."}
    result["reconciliation_sha256"] = canonical_hash(result)
    return result


def reconciled_cleanup(cid, operation_id, reconciliation_reference, lifecycle_reference, *, root=ROOT):
    """Require the whole additive proof, not a caller-supplied absence flag."""
    _, public = original.paths(cid, root=Path(root))
    value = checked(reconciliation_reference, root,
        expected=(public / "lifecycle/Q94-cleanup-reconciliation.json").relative_to(root).as_posix())
    expected = build_cleanup_reconciliation(cid, operation_id, root=root, created_at=value.get("created_at"))
    if value != expected or value["references"]["original_lifecycle"] != lifecycle_reference:
        raise ValueError("Q94 cleanup reconciliation does not reproduce its exact original evidence")
    return value["effective_cleanup"], {**value["artifact_files"],
        reconciliation_reference["path"]: reconciliation_reference["sha256"]}


def contract(record, index, plan):
    return {"plan_sha256": canonical_hash(plan), "record_id": record["id"],
        "source_sha256": record["source_sha256"], "binding_sha256": record["binding_sha256"],
        "sample_index": index, "messages": record["messages"], "options": record["request_options"],
        "deployment": plan["identity"]["deployment"], "identity_sha256": canonical_hash(plan["identity"])}


def envelope_check(value, record, index, plan, *, filename):
    expected = contract(record, index, plan)
    key = canonical_hash(expected)
    response = value.get("response", {})
    if (value.get("contract") != expected or filename != key + ".json"
            or value.get("response_sha256") != canonical_hash(response)
            or response.get("sample_id") != key or type(response.get("sample_index")) is not int
            or response["sample_index"] != index or response.get("attempts") != 1
            or response.get("sdk_max_retries") != 0):
        raise ValueError("Answer is not the exact immutable first dispatch")
    return response


def records_for(cid, root):
    parsed = candidate_lineage.parse(cid)
    spec = evaluate.registration(root=root)
    records = evaluate.load_validation(parsed["pack"], spec, root=root)
    if len(records) != 300 or len({r["id"] for r in records}) != 300:
        raise ValueError("Continuation requires all 300 registered validation cases")
    for record in records:
        evaluate.check_record(record, validation=True)
        if record["pack"] != parsed["pack"] or record["request_options"] != spec["request_options"][parsed["pack"]]:
            raise ValueError("Continuation case or options differ from registration")
    return spec, records


def prior_snapshot(cid, records, plan, *, root=ROOT, allow_archived=False):
    """Check every prior journal entry, including gaps and duplicate case IDs."""
    local, public = original.paths(cid, root=Path(root))
    slots, references = [], {}
    for index in (0, 1):
        directory = local / f"sample{index}"
        if not directory.exists() and allow_archived:
            directory = public / f"sample{index}"
        intents = {p.name: p for p in (directory / "intents").glob("*.json")}
        responses = {p.name: p for p in (directory / "responses").glob("*.json")}
        if set(intents) != set(responses):
            raise infer.PendingInferenceError("Unresolved or orphan prior dispatch forbids continuation")
        expected_names = {canonical_hash(contract(r, index, plan)) + ".json": r for r in records}
        if not set(intents) <= set(expected_names):
            raise ValueError("Unexpected or duplicate prior case dispatch")
        for ordinal, record in enumerate(records):
            name = canonical_hash(contract(record, index, plan)) + ".json"
            slot = {"sample_index": index, "ordinal": ordinal, "record_id": record["id"],
                "binding_sha256": record["binding_sha256"], "source": "prior" if name in intents else "new"}
            if name in intents:
                intent = json.loads(intents[name].read_bytes())
                if (intent.get("contract") != contract(record, index, plan)
                        or intent.get("status") != "dispatch_may_have_been_sent"):
                    raise ValueError("Prior intent differs from its first-dispatch contract")
                value = json.loads(responses[name].read_bytes())
                envelope_check(value, record, index, plan, filename=name)
                for kind, source in (("intent", intents[name]), ("raw", responses[name])):
                    target = public / f"sample{index}" / ("intents" if kind == "intent" else "responses") / name
                    if not target.is_file() or target.read_bytes() != source.read_bytes():
                        raise ValueError("Archive prior intents and answers byte-for-byte before continuation")
                    ref = reference(target, root)
                    slot[kind + "_reference"] = ref
                    references[ref["path"]] = ref["sha256"]
                slot["response_sha256"] = value["response_sha256"]
            slots.append(slot)
        # The public archive must also have no extra unreported first answers.
        for kind, names in (("intents", intents), ("responses", responses)):
            if {p.name for p in (public / f"sample{index}" / kind).glob("*.json")} != set(names):
                raise ValueError("Public and local prior dispatch inventories differ")
    return slots, references


def prepare(settings, cid, operation_id, lifecycle_reference, *, root=ROOT, _allow_archived=False,
            failure_correction_reference=None, prior_operation_reference=None, cleanup_reconciliation_reference=None):
    """Offline continuation admission, before the new host is created."""
    root = Path(root)
    _, public = paths(cid, operation_id, root=root)
    prior = unique_continuation(cid, operation_id, root=root, prior_operation_reference=prior_operation_reference)
    if prior is not None and not _allow_archived:
        committed_dependencies(root, prior["files"])
    if cid == AEXTRACT_CID and (not isinstance(failure_correction_reference, dict)
            or failure_correction_reference.get("path") != AEXTRACT_CORRECTION):
        raise ValueError("This A-extract continuation requires its exact UNVERIFIED-cause correction")
    lineage = candidate_lineage.checked_training(cid, root=root, settings=settings)
    parsed, training = lineage["identity"], lineage["lineage"]
    spec, records = records_for(cid, root)
    old_local, old_public = original.paths(cid, root=root)
    old_plan_ref = reference(old_public / "plan.json", root)
    plan, training_refs = evaluate._capture_plan(old_plan_ref, root=root, cid=cid, pack=parsed["pack"],
        epochs=parsed["epochs"], job_id=training["job_id"], model=training["model"], records=records,
        spec=spec, prereg_sha=training["preregistration_sha256"])
    if not lifecycle_reference.get("path", "").startswith(old_public.relative_to(root).as_posix() + "/lifecycle/"):
        raise ValueError("Prior lifecycle belongs to another candidate")
    lifecycle = checked(lifecycle_reference, root)
    old_host_public = candidate_lineage.paths(cid, root=root)["hosting_public"]
    intent_ref = reference(old_host_public / "intent.json", root)
    state_ref = reference(old_host_public / "state.json", root)
    intent, state = checked(intent_ref, root), checked(state_ref, root)
    cleanup, cleanup_files = lifecycle.get("cleanup", {}), {}
    if cleanup_reconciliation_reference is not None:
        cleanup, cleanup_files = reconciled_cleanup(cid, operation_id, cleanup_reconciliation_reference,
            lifecycle_reference, root=root)
    if (lifecycle.get("task") != "T83" or lifecycle.get("candidate_id") != cid
            or lifecycle.get("status") != "failed" or lifecycle.get("binding", {}).get("lineage") != training
            or cleanup.get("confirmed_absent") is not True
            or cleanup.get("intent") != intent_ref or cleanup.get("receipt") != state_ref
            or cleanup.get("owner_joined") is not True
            or state.get("status") not in {"deleted", "already_absent"} or not state.get("absent_at")
            or state.get("intent_sha256") != canonical_hash(intent)
            or any(state.get(k) != v for k, v in intent.items())
            or intent.get("candidate_id") != cid or intent.get("model") != training["model"]
            or intent.get("name") != plan["identity"]["deployment"]
            or state.get("created_at") != plan["identity"]["created_at"]):
        raise ValueError("Prior exact host absence and failed lifecycle are required")
    slots, files = prior_snapshot(cid, records, plan, root=root, allow_archived=_allow_archived)
    if not any(s["source"] == "new" for s in slots):
        raise ValueError("A complete capture does not need a new host")
    for ref in (old_plan_ref, lifecycle_reference, intent_ref, state_ref, *training_refs.values()):
        files[ref["path"]] = ref["sha256"]
    files.update(cleanup_files)
    files[recovery_validation.REGISTRATION] = training["preregistration_sha256"]
    window, window_ref = training_window(root)
    files[window_ref["path"]] = window_ref["sha256"]
    if failure_correction_reference is not None:
        if not failure_correction_reference.get("path", "").startswith(old_public.relative_to(root).as_posix() + "/lifecycle/"):
            raise ValueError("Failure correction belongs to another candidate")
        correction = checked(failure_correction_reference, root)
        if correction.get("task") != "T83" or correction.get("candidate_id") != cid:
            raise ValueError("Failure correction does not name this task and candidate")
        if cid == AEXTRACT_CID:
            corrected_ref = correction.get("corrects", {})
            corrected = checked(corrected_ref, root,
                expected=old_public.relative_to(root).as_posix() + "/lifecycle/J1170-reconciliation.json")
            if (correction.get("kind") != "interrupted-validation-cause-correction"
                    or correction.get("cause") != "UNVERIFIED"
                    or corrected.get("task") != "T83" or corrected.get("candidate_id") != cid
                    or correction.get("unchanged_facts", {}).get("sample0_saved_first_answers") !=
                       sum(s["source"] == "prior" and s["sample_index"] == 0 for s in slots)
                    or correction["unchanged_facts"].get("unresolved_intents") != 0):
                raise ValueError("A-extract cause correction differs from its preserved observations")
            files[corrected_ref["path"]] = corrected_ref["sha256"]
        files[failure_correction_reference["path"]] = failure_correction_reference["sha256"]
    sources = {name: hashlib.sha256(recovery_validation._committed(root, name)).hexdigest()
               for name in (SOURCE, *original.sources_for(cid, root=root))}
    value = {"schema_version": 1, "kind": KIND, "task": "T83", "operation_id": operation_id,
        "candidate_id": cid, "pack": parsed["pack"], "epochs": parsed["epochs"],
        "job_id": training["job_id"], "model": training["model"], "lineage": training,
        "request_options": spec["request_options"][parsed["pack"]],
        "preregistration_sha256": training["preregistration_sha256"],
        "records_sha256": canonical_hash([r["binding_sha256"] for r in records]),
        "old_plan_reference": old_plan_ref, "old_lifecycle_reference": lifecycle_reference,
        "old_host_intent_reference": intent_ref, "old_host_state_reference": state_ref,
        "training_reference": training_refs, "artifact_files": files, "source_hashes": sources,
        "slots": slots, "remaining_requests": sum(s["source"] == "new" for s in slots),
        "minimum_message_bytes_ceiling": workload_ceiling(records, slots),
        "failure_correction_reference": failure_correction_reference,
        "training_window_reference": window_ref, "training_window_plan_sha256": window["plan_sha256"],
        "latest_delete_by_epoch": window["delete_by_epoch"], "latest_delete_by": window["delete_by"],
        "fixed_sample_indices": [0, 1], "selection_sample_index": 0,
        "deadline_policy": "A fresh measurement operation has its own immutable lifetime; no prior deadline is renewed"}
    if cleanup_reconciliation_reference is not None:
        value["cleanup_reconciliation_reference"] = cleanup_reconciliation_reference
    if prior is not None:
        previous = prior["registration"]
        unchanged_keys = ("candidate_id", "pack", "epochs", "job_id", "model", "lineage", "request_options",
            "preregistration_sha256", "records_sha256", "old_plan_reference", "old_lifecycle_reference",
            "old_host_intent_reference", "old_host_state_reference", "training_reference", "slots",
            "remaining_requests", "minimum_message_bytes_ceiling", "failure_correction_reference",
            "training_window_reference", "training_window_plan_sha256", "latest_delete_by_epoch",
            "latest_delete_by", "fixed_sample_indices", "selection_sample_index")
        if any(previous.get(key) != value[key] for key in unchanged_keys):
            raise ValueError("Q93 successor changes prior answers, missing ordinals or the validation contract")
        value["prior_operation_reference"] = prior_operation_reference
        value["artifact_files"].update(prior["files"])
    value["registration_sha256"] = canonical_hash(value)
    if settings is not None:
        public_safe(value, settings)
    return value


def publish(registration, *, root=ROOT):
    _, public = paths(registration["candidate_id"], registration["operation_id"], root=Path(root))
    target = public / "registration.json"
    candidate_local, _ = original.paths(registration["candidate_id"], root=Path(root))
    with infer.file_lock(candidate_local / "capture.lock"):
        unique_continuation(registration["candidate_id"], registration["operation_id"], root=root,
                            prior_operation_reference=registration.get("prior_operation_reference"))
        evaluate.write_candidate(target, registration)
    return reference(target, Path(root))


def load(reference_value, *, root=ROOT, settings=None, rebuild=True):
    root = Path(root)
    value = checked(reference_value, root, committed=True)
    _, public = paths(value.get("candidate_id"), value.get("operation_id"), root=root)
    if (reference_value["path"] != (public / "registration.json").relative_to(root).as_posix()
            or value.get("kind") != KIND or value.get("schema_version") != 1 or value.get("task") != "T83"
            or value.get("registration_sha256") != canonical_hash({k: v for k, v in value.items() if k != "registration_sha256"})):
        raise ValueError("Continuation registration identity changed")
    unique_continuation(value["candidate_id"], value["operation_id"], root=root,
                        prior_operation_reference=value.get("prior_operation_reference"))
    committed_dependencies(root, {**value["artifact_files"], **value["source_hashes"]})
    if rebuild:
        expected = prepare(settings, value["candidate_id"], value["operation_id"], value["old_lifecycle_reference"],
                           root=root, _allow_archived=True, failure_correction_reference=value.get("failure_correction_reference"),
                           prior_operation_reference=value.get("prior_operation_reference"),
                           cleanup_reconciliation_reference=value.get("cleanup_reconciliation_reference"))
        if expected != value:
            raise ValueError("Continuation registration no longer reproduces")
    return value


def validation_artifact(settings, pack, reference_value, *, root=ROOT):
    """Artifact resolver for measurement_host's explicit validation role."""
    value = load(reference_value, root=root, settings=settings)
    if value["pack"] != pack:
        raise ValueError("Validation host belongs to another pack")
    files = {**value["artifact_files"], **value["source_hashes"], reference_value["path"]: reference_value["sha256"]}
    return {"model": {"format": "OpenAI-OSS", "name": value["model"]},
        "candidate_id": value["candidate_id"], "request_options": value["request_options"], "artifact_files": files,
        "latest_delete_by_epoch": value["latest_delete_by_epoch"]}


def bind_host(settings, registration_ref, *, root=ROOT, identity_reader=None):
    """Bind a new, live host; this function never creates or adopts one."""
    from . import measurement_host
    root = Path(root)
    value = load(registration_ref, root=root, settings=settings)
    operation = value["operation_id"]
    identity = (identity_reader or measurement_host.identity)(settings, operation, root=root)
    _, host_public = measurement_host.paths(operation, root=root)
    host_ref = reference(host_public / "intent.json", root)
    intent = checked(host_ref, root, committed=True)
    if (intent.get("role") != "validation" or intent.get("validation_reference") != registration_ref
            or intent.get("candidate_id") != value["candidate_id"] or intent.get("pack") != value["pack"]
            or intent.get("model", {}).get("name") != value["model"]
            or identity.get("model", {}).get("name") != value["model"]
            or identity.get("deployment") != intent.get("name")
            or identity == checked(value["old_plan_reference"], root)["identity"]
            or intent["workload"]["requests"] != value["remaining_requests"]
            or type(intent["workload"].get("message_bytes_ceiling")) is not int
            or intent["workload"]["message_bytes_ceiling"] < value["minimum_message_bytes_ceiling"]
            or intent.get("latest_delete_by_epoch") != value["latest_delete_by_epoch"]
            or intent["delete_by_epoch"] > value["latest_delete_by_epoch"]):
        raise ValueError("Fresh validation host differs from the committed continuation")
    plan = {"schema_version": 1, "kind": KIND + "-segment", "task": "T83",
        "candidate_id": value["candidate_id"], "operation_id": operation, "pack": value["pack"],
        "job_id": value["job_id"], "model": value["model"], "registration_reference": registration_ref,
        "registration_sha256": value["registration_sha256"], "identity": identity,
        "options": value["request_options"], "host_intent_reference": host_ref,
        "delete_by": intent["delete_by"], "delete_by_epoch": intent["delete_by_epoch"],
        "slots": [{k: s[k] for k in ("sample_index", "ordinal", "record_id", "binding_sha256")}
                  for s in value["slots"] if s["source"] == "new"]}
    _, public = paths(value["candidate_id"], operation, root=root)
    public_safe(plan, settings)
    evaluate.write_candidate(public / "segment-plan.json", plan)
    return reference(public / "segment-plan.json", root)


def _segment(registration, segment_ref, root):
    _, public = paths(registration["candidate_id"], registration["operation_id"], root=root)
    plan = checked(segment_ref, root, expected=(public / "segment-plan.json").relative_to(root).as_posix(), committed=True)
    registration_ref = reference(public / "registration.json", root)
    if (plan.get("kind") != KIND + "-segment" or plan.get("registration_sha256") != registration["registration_sha256"]
            or plan.get("schema_version") != 1 or plan.get("task") != "T83"
            or plan.get("registration_reference") != registration_ref
            or plan.get("candidate_id") != registration["candidate_id"]
            or plan.get("operation_id") != registration["operation_id"] or plan.get("pack") != registration["pack"]
            or plan.get("model") != registration["model"] or plan.get("job_id") != registration["job_id"]
            or plan.get("options") != registration["request_options"]
            or plan.get("slots") != [{k: s[k] for k in ("sample_index", "ordinal", "record_id", "binding_sha256")}
                for s in registration["slots"] if s["source"] == "new"]):
        raise ValueError("Segment differs from the registered disjoint missing slots")
    from . import measurement_host
    _, host_public = measurement_host.paths(registration["operation_id"], root=root)
    intent = checked(plan["host_intent_reference"], root, committed=True,
        expected=(host_public / "intent.json").relative_to(root).as_posix())
    old = checked(registration["old_plan_reference"], root)["identity"]
    identity = plan.get("identity", {})
    if (intent.get("role") != "validation" or intent.get("validation_reference") != registration_ref
            or intent.get("candidate_id") != registration["candidate_id"] or intent.get("pack") != registration["pack"]
            or intent.get("model", {}).get("name") != registration["model"]
            or identity.get("model", {}).get("name") != registration["model"]
            or identity.get("model", {}).get("format") != "OpenAI-OSS"
            or identity.get("deployment") != intent.get("name") or identity.get("sku") != intent.get("sku")
            or any(identity.get(k) != old.get(k) or identity.get(k) != intent.get(k)
                   for k in ("account_sha256", "endpoint_sha256", "tenant_sha256"))
            or identity.get("deployment") == old.get("deployment") or not identity.get("created_at")
            or plan.get("delete_by_epoch") != intent.get("delete_by_epoch") or plan.get("delete_by") != intent.get("delete_by")
            or intent.get("workload", {}).get("requests") != registration["remaining_requests"]
            or type(intent.get("workload", {}).get("message_bytes_ceiling")) is not int
            or intent["workload"]["message_bytes_ceiling"] < registration["minimum_message_bytes_ceiling"]
            or intent.get("latest_delete_by_epoch") != registration["latest_delete_by_epoch"]
            or intent["delete_by_epoch"] > registration["latest_delete_by_epoch"]):
        raise ValueError("Segment host provenance differs from its fresh bounded candidate lifecycle")
    return plan


def new_journals(plan, records, local, public, *, complete=False):
    """Reject uncertain, orphaned and unreported new dispatches before reuse."""
    by_id = {r["id"]: r for r in records}
    for index in (0, 1):
        expected = {canonical_hash(contract(by_id[s["record_id"]], index, plan)) + ".json": by_id[s["record_id"]]
                    for s in plan["slots"] if s["sample_index"] == index}
        archived = public / f"sample{index}"
        directory = local / f"sample{index}"
        if complete and not directory.exists():
            directory = archived
        intents = {p.name: p for p in (directory / "intents").glob("*.json")}
        responses = {p.name: p for p in (directory / "responses").glob("*.json")}
        if set(intents) != set(responses):
            raise infer.PendingInferenceError("Unresolved or orphan new dispatch forbids continuation")
        if not set(intents) <= set(expected) or complete and set(intents) != set(expected):
            raise ValueError("New journal is incomplete or contains unreported dispatches")
        for name in intents:
            row = expected[name]
            intent = json.loads(intents[name].read_bytes())
            if (intent.get("contract") != contract(row, index, plan)
                    or intent.get("status") != "dispatch_may_have_been_sent"):
                raise ValueError("New intent differs from its exact dispatch contract")
            envelope_check(json.loads(responses[name].read_bytes()), row, index, plan, filename=name)
            for folder, source in (("intents", intents[name]), ("responses", responses[name])):
                target = archived / folder / name
                if target.exists() and target.read_bytes() != source.read_bytes():
                    raise ValueError("Public new journal differs from captured bytes")
                if complete and not target.is_file():
                    raise ValueError("Complete continuation lacks its public intent or answer")
        for folder in ("intents", "responses"):
            names = {p.name for p in (archived / folder).glob("*.json")}
            if not names <= set(intents) or complete and names != set(expected):
                raise ValueError("Unreported public new dispatch exists")


def _spend(registration, plan, records, root):
    marker = f"<!-- T83 validation continuation {registration['operation_id']} -->"
    rate = infer.price_for({"model": plan["identity"]["model"]}, price_file=root / "evidence/lab00/prices.json")[1]
    lookup = {r["id"]: r for r in records}
    input_tokens = sum(len(json.dumps(lookup[s["record_id"]]["messages"], ensure_ascii=False).encode()) / 2 for s in plan["slots"])
    estimate = (input_tokens * rate["input_per_million"] + len(plan["slots"]) * plan["options"]["max_completion_tokens"] * rate["output_per_million"]) / 1e6
    with resource_lock("spend.lock"):
        ledger = root / "evidence/SPEND.md"
        raw = ledger.read_bytes()
        if marker.encode() not in raw:
            ledger.write_bytes(raw + (f"\n{marker}\n- {stamp()}: T83 `{registration['candidate_id']}` continuation, "
                f"{len(plan['slots'])} previously undispatched case/sample slots, USD {estimate:.6f} planning estimate. "
                "Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json).\n").encode())
    return rate, estimate


def _capture(settings, registration_ref, segment_ref, *, root=ROOT, concurrency=4,
            client=None, identity_reader=None, enable_check=enabled):
    """Issue only registered missing slots, preserving each first observation."""
    from . import measurement_host
    root = Path(root)
    if type(concurrency) is not int or not 1 <= concurrency <= 4:
        raise ValueError("Concurrency must be one to four")
    enable_check(root)
    value = load(registration_ref, root=root, settings=settings)
    plan = _segment(value, segment_ref, root)
    spec, records = records_for(value["candidate_id"], root)
    local, public = paths(value["candidate_id"], value["operation_id"], root=root)
    identity_reader = identity_reader or measurement_host.identity
    candidate_local, _ = original.paths(value["candidate_id"], root=root)
    with infer.file_lock(candidate_local / "capture.lock"), ExitStack() as stack:
        unique_continuation(value["candidate_id"], value["operation_id"], root=root,
                            prior_operation_reference=value.get("prior_operation_reference"))
        # Q86: this operation is single-use. Verification may read saved
        # results, but a capture invocation never resumes or skips a dispatch.
        if any(p.is_file() for base in (local, public) for index in (0, 1)
               for kind in ("intents", "responses") for p in (base / f"sample{index}" / kind).glob("*.json")):
            raise ValueError("Continuation already has a first dispatch; use verify, never capture again")
        rate, estimate = _spend(value, plan, records, root)
        if client is None:
            credential = SerialTokenCredential(ScopedCliCredential(settings), settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
            client = stack.enter_context(make_client(settings, timeout=120, max_retries=0, credential=credential))
        pacer = infer.QuotaPacer(plan["identity"]["rate_limits"], local / "pacing.json")
        by_id = {r["id"]: r for r in records}
        def before(record):
            pacer.acquire({"messages": record["messages"], "options": plan["options"]})
            enable_check(root)
            unique_continuation(value["candidate_id"], value["operation_id"], root=root,
                                prior_operation_reference=value.get("prior_operation_reference"))
            for relative, expected in {**value["artifact_files"], **value["source_hashes"],
                    registration_ref["path"]: registration_ref["sha256"], segment_ref["path"]: segment_ref["sha256"]}.items():
                if hash_file(root / relative) != expected:
                    raise ValueError("Continuation dependency changed before dispatch")
            if identity_reader(settings, value["operation_id"], root=root) != plan["identity"]:
                raise ValueError("Continuation deployment incarnation changed")
        def one(slot):
            record = by_id[slot["record_id"]]
            name = canonical_hash(contract(record, slot["sample_index"], plan)) + ".json"
            directory = local / f"sample{slot['sample_index']}"
            intent = directory / "intents" / name
            if intent.exists() or (directory / "responses" / name).exists():
                raise ValueError("Previously dispatched new ordinal cannot be skipped or requested again")
            try:
                answer, raw = original.sample_once(record, slot["sample_index"], plan,
                    directory, before_call=lambda: before(record), call=lambda request: infer._capture(client, request))
            finally:
                if intent.exists():
                    public_safe(json.loads(intent.read_bytes()), settings)
                    exact_archive(intent, public / f"sample{slot['sample_index']}/intents" / name)
            public_safe(answer, settings)
            target = public / f"sample{slot['sample_index']}" / "responses" / raw.name
            exact_archive(raw, target)
            print(json.dumps({"operation_id": value["operation_id"], "sample_index": slot["sample_index"],
                "record_id": slot["record_id"], "captured": True}), flush=True)
            return reference(target, root)
        # Keep only a small in-flight window. Unexpected failures stop new
        # scheduling; genuine API errors returned as observations remain data.
        pending, refs, slots = deque(), [], iter(plan["slots"])
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            try:
                for _ in range(concurrency):
                    slot = next(slots, None)
                    if slot is not None:
                        pending.append(pool.submit(one, slot))
                while pending:
                    refs.append(pending.popleft().result())
                    slot = next(slots, None)
                    if slot is not None:
                        pending.append(pool.submit(one, slot))
            finally:
                for future in pending:
                    future.cancel()
        new_journals(plan, records, local, public, complete=True)
        receipt = {"task": "T83", "kind": KIND + "-capture", "registration_reference": registration_ref,
            "segment_reference": segment_ref, "n": len(refs), "raw_references": refs,
            "planning_estimate_usd": estimate, "complete": True}
        evaluate.write_candidate(public / "segment-receipt.json", receipt)
        return receipt


def sanitized_failure(error, settings, *, root=ROOT):
    """Keep useful full diagnostics in memory until private material is removed."""
    message = str(error)
    trace = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    values = {str(Path(root)), str(Path(root)).replace("\\", "/"), str(Path.home())}
    for key in ("project_endpoint", "openai_endpoint", "subscription_id", "tenant_id",
                "resource_group", "account_name", "project_name", "api_key", "client_secret", "password", "access_token"):
        item = getattr(settings, key, None)
        if isinstance(item, str) and item:
            values.add(item)
            if key.endswith("endpoint") and urlparse(item).hostname:
                values.add(urlparse(item).hostname)
    def redact(text):
        for value in sorted(values, key=len, reverse=True):
            text = text.replace(value, "[REDACTED]")
        text = re.sub(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----.*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "[REDACTED KEY]", text, flags=re.S)
        text = re.sub(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", "[REDACTED JWT]", text)
        for pattern in _SECRET_PATTERNS:
            text = pattern.sub("[REDACTED SECRET]", text)
        text = re.sub(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", "[REDACTED ID]", text, flags=re.I)
        text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[REDACTED EMAIL]", text, flags=re.I)
        text = re.sub(r"https?://[^\s\"'<>]+", "[REDACTED URL]", text, flags=re.I)
        return text
    value = {"error_type": type(error).__name__, "message": redact(message), "traceback": redact(trace),
        "redacted": True, "raw_diagnostic_written": False}
    public_safe(value, settings)
    if _has_secret(value):
        raise ValueError("Sanitized diagnostic still contains a possible secret")
    return value


def capture(settings, registration_ref, segment_ref, *, root=ROOT, **kwargs):
    """One fresh operation; any failure stops its owned host without replay."""
    try:
        return _capture(settings, registration_ref, segment_ref, root=root, **kwargs)
    except BaseException as error:
        from . import measurement_host
        # Cleanup authorization needs the immutable operation identity, even
        # if a source/hash check is the cause of the failure.
        try:
            value = checked(registration_ref, root, committed=True)
            local, public = paths(value["candidate_id"], value["operation_id"], root=Path(root))
            if (registration_ref["path"] != (public / "registration.json").relative_to(root).as_posix()
                    or value.get("task") != "T83" or value.get("kind") != KIND):
                raise ValueError("No exact operation authorizes failure cleanup")
            stop_error = None
            try:
                measurement_host.request_stop(value["operation_id"], "validation_continuation_failed", root=Path(root))
            except Exception as cleanup_error:
                stop_error = type(cleanup_error).__name__
            try:
                diagnostic = sanitized_failure(error, settings, root=root)
            except Exception:
                diagnostic = {"error_type": type(error).__name__, "sanitization_failed": True,
                    "raw_diagnostic_written": False}
            diagnostic.update(task="T83", candidate_id=value["candidate_id"], operation_id=value["operation_id"],
                at=stamp(), automatic_retry=False, stop_requested=stop_error is None, stop_error_type=stop_error)
            infer.write_once(local / "diagnostics" / (uuid.uuid4().hex + ".json"), diagnostic)
        except Exception:
            # Preserve the original exception. Never print an unsafe chain or
            # claim that cleanup or diagnostic publication succeeded.
            pass
        raise


def verify(registration_ref, segment_ref, *, root=ROOT, settings=None):
    """Rebuild all 600 ordinals from exact old/new envelopes, without requests."""
    root = Path(root)
    value = load(registration_ref, root=root, settings=settings)
    plan = _segment(value, segment_ref, root)
    spec, records = records_for(value["candidate_id"], root)
    old_plan = checked(value["old_plan_reference"], root)
    if canonical_hash([r["binding_sha256"] for r in records]) != value["records_sha256"]:
        raise ValueError("Registered validation records changed")
    local, public = paths(value["candidate_id"], value["operation_id"], root=root)
    new_journals(plan, records, local, public, complete=True)
    rows, provenance = {0: [], 1: []}, []
    expected_new = {0: set(), 1: set()}
    for slot in value["slots"]:
        index, ordinal = slot["sample_index"], slot["ordinal"]
        record = records[ordinal]
        if (slot["record_id"] != record["id"] or slot["binding_sha256"] != record["binding_sha256"]):
            raise ValueError("Continuation slot order or case changed")
        source_plan = old_plan if slot["source"] == "prior" else plan
        name = canonical_hash(contract(record, index, source_plan)) + ".json"
        if slot["source"] == "prior":
            ref = slot["raw_reference"]
            intent_ref = slot["intent_reference"]
        else:
            expected_new[index].add(name)
            ref = reference(public / f"sample{index}/responses" / name, root)
            intent_ref = reference(public / f"sample{index}/intents" / name, root)
        envelope = checked(ref, root)
        response = envelope_check(envelope, record, index, source_plan, filename=Path(ref["path"]).name)
        raw_ref = {**ref, "response_sha256": canonical_hash(response)}
        rows[index].append(evaluate.score_response(record, response, raw_ref))
        provenance.append({**slot, "raw_reference": raw_ref, "intent_reference": intent_ref,
            "plan_reference": value["old_plan_reference"] if slot["source"] == "prior" else segment_ref,
            "identity_sha256": canonical_hash(source_plan["identity"])})
    if any(len(rows[index]) != 300 for index in (0, 1)) or len({(s["sample_index"], s["record_id"]) for s in value["slots"]}) != 600:
        raise ValueError("Every case/sample ordinal must occur exactly once")
    for index in (0, 1):
        if {p.name for p in (public / f"sample{index}/responses").glob("*.json")} != expected_new[index]:
            raise ValueError("Unreported new response exists")
        original.assert_resolved(local / f"sample{index}")
        evaluate._rows(rows[index], validation=True)
    incarnations = [{"source": label, "identity": identity,
        "identity_sha256": canonical_hash(identity),
        "n": sum(s["source"] == label for s in value["slots"])}
        for label, identity in (("prior", old_plan["identity"]), ("new", plan["identity"]))]
    return {"task": "T83", "kind": KIND + "-verified", "candidate_id": value["candidate_id"],
        "registration_reference": registration_ref, "segment_reference": segment_ref,
        "complete": True, "samples": rows, "provenance": provenance, "n": 600,
        "incarnations": incarnations, "incarnation_count": 2,
        "registration": value, "preregistration": spec, "records": records}


def build_candidate(registration_ref, segment_ref, *, root=ROOT, settings=None):
    """Additive selector handoff. Existing single-plan selector needs its hook."""
    proof = verify(registration_ref, segment_ref, root=root, settings=settings)
    value, spec, records = proof["registration"], proof["preregistration"], proof["records"]
    rows = proof["samples"][0]
    result = {"schema_version": 1, "task": "T83", "candidate_id": value["candidate_id"],
        "pack": value["pack"], "epochs": value["epochs"], "learning_rate_multiplier": .3,
        "job_id": value["job_id"], "model": value["model"], "status": "complete", "failure": None,
        "preregistration_sha256": value["preregistration_sha256"], "preregistration_content_sha256": canonical_hash(spec),
        "capture_plan_reference": value["old_plan_reference"], "continuation_reference": registration_ref,
        "continuation_segment_reference": segment_ref, "training_reference": value["training_reference"],
        "failure_reference": None, "request_options": value["request_options"], "rows": rows,
        "rows_sha256": canonical_hash(rows), "data_reference": evaluate._data_reference(records),
        "summary": evaluate.summarize(rows), "batch_size": 1, "selection_pool": "bs1-r1-only",
        "original_candidate_id": value["lineage"]["original_candidate_id"],
        "amendment_sha256": value["lineage"]["amendment_sha256"],
        "recovery_contract_sha256": value["lineage"]["recovery_contract_sha256"],
        "provenance_sha256": canonical_hash(proof["provenance"])}
    result.update({key: value["lineage"][key] for key in candidate_lineage.resource_keys(value["lineage"])})
    result["candidate_sha256"] = canonical_hash(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "bind", "capture", "verify"))
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--operation", required=True)
    parser.add_argument("--env-file", default=".env")
    parser.add_argument("--lifecycle-path")
    parser.add_argument("--lifecycle-sha256")
    parser.add_argument("--registration-sha256")
    parser.add_argument("--segment-sha256")
    parser.add_argument("--failure-correction-path")
    parser.add_argument("--failure-correction-sha256")
    parser.add_argument("--prior-operation-path")
    parser.add_argument("--prior-operation-sha256")
    parser.add_argument("--cleanup-reconciliation-path")
    parser.add_argument("--cleanup-reconciliation-sha256")
    args = parser.parse_args()
    settings = Settings.load(original.env_file_path(args.env_file, root=ROOT))
    _, public = paths(args.candidate, args.operation)
    registration_ref = {"path": (public / "registration.json").relative_to(ROOT).as_posix(), "sha256": args.registration_sha256}
    segment_ref = {"path": (public / "segment-plan.json").relative_to(ROOT).as_posix(), "sha256": args.segment_sha256}
    if args.action == "prepare":
        result = publish(prepare(settings, args.candidate, args.operation,
            {"path": args.lifecycle_path, "sha256": args.lifecycle_sha256},
            failure_correction_reference={"path": args.failure_correction_path, "sha256": args.failure_correction_sha256}
                if args.failure_correction_path else None,
            prior_operation_reference={"path": args.prior_operation_path, "sha256": args.prior_operation_sha256}
                if args.prior_operation_path else None,
            cleanup_reconciliation_reference={"path": args.cleanup_reconciliation_path,
                "sha256": args.cleanup_reconciliation_sha256} if args.cleanup_reconciliation_path else None))
    elif args.action == "bind":
        result = bind_host(settings, registration_ref)
    elif args.action == "capture":
        result = capture(settings, registration_ref, segment_ref)
    else:
        proof = verify(registration_ref, segment_ref, settings=settings)
        receipt = {k: proof[k] for k in ("task", "kind", "candidate_id", "registration_reference", "segment_reference",
            "complete", "n", "incarnations", "incarnation_count", "provenance")}
        evaluate.write_candidate(public / "verification.json", receipt)
        result = build_candidate(registration_ref, segment_ref, settings=settings)
        evaluate.write_candidate(public / "candidate.json", result)
        result = {"candidate": reference(public / "candidate.json", ROOT), "status": "complete"}
    print(json.dumps(result), flush=True)


def entry():
    try:
        main()
    except Exception as error:
        print(json.dumps({"task": "T83", "action": "validation-continuation", "status": "failed",
            "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    entry()
