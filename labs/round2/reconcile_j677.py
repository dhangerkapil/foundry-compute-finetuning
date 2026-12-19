"""Offline, audited recovery of J677's exact six no-dispatch model failures.

Audit is read-only. Apply requires its reviewed digest, takes the queue and
candidate locks, preserves original evidence, and never calls a cloud API.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
from copy import deepcopy
from datetime import UTC, datetime
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled
from .model_identity import training_model_matches

ROOT = Path(__file__).resolve().parents[2]
REVIEWED_STATE_SHA256 = "1fb2e30a07ba43eabf36df0a189f86c4555c50c47fb997f19a7d5f8cbcd6a731"
OPERATION = "J677-no-dispatch-model-binding-and-58h-deadline"
SOURCES = (".agents/coord/jobs/J677/job.json", ".agents/coord/jobs/J677/output.log",
           "evidence/round2/recipe.json", "labs/round2/pilot_validation.py", "labs/round2/serving.py",
           "labs/round2/select.py", "labs/round2/model_identity.py", "labs/round2/reconcile_j677.py")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def candidates():
    return {f"{pack}-e{ep}-lr03": {"candidate_id": f"{pack}-e{ep}-lr03", "pack": pack, "epochs": ep}
            for pack in ("a-extract", "b-code") for ep in (1, 2, 3)}


def paths(root):
    return (root / "outputs/round2/pilot-validation/state.json",
            root / "evidence/round2/pilot-validation/status.json",
            root / "outputs/round2/reconciliation/J677",
            root / "evidence/round2/reconciliation/J677")


def no_dispatch(root):
    require(not (root / "evidence/round2/selection.json").exists(), "A selection already exists")
    for cid, item in candidates().items():
        for area in ("outputs", "evidence"):
            require(not (root / area / "round2/serving" / cid).exists(), "Candidate serving intent/state/receipt exists: " + cid)
            folder = root / area / "round2" / item["pack"] / "validation"
            require(not any(folder.glob(cid + "*")), "Candidate capture or response directory exists: " + cid)
        require(not (root / "evidence/round2/training" / cid / "operational-cancellation.json").exists(),
                "Operational cancellation requires its own disposition: " + cid)
    allowance = root / "outputs/round2/validation-allowance.json"
    if allowance.exists():
        entries = json.loads(allowance.read_bytes()).get("runs", {})
        require(not any(any(cid in key for cid in candidates()) for key in entries), "Candidate inference reservation exists")


def validate_training(root, state, read):
    recipe = json.loads(read("evidence/round2/recipe.json"))
    require(sha(read("evidence/round2/recipe.json")) == state["recipe_sha256"]
            and recipe.get("model") == "gpt-oss-20b", "Recipe differs from the failed queue")
    evidence = {}
    for cid, item in candidates().items():
        folder = "evidence/round2/training/" + cid + "/"
        admission_bytes, status_bytes = read(folder + "submit.json"), read(folder + "status.json")
        admission, status = json.loads(admission_bytes), json.loads(status_bytes)
        require(admission.get("candidate_id") == cid and admission.get("pack") == item["pack"]
                and admission.get("recipe_sha256") == state["recipe_sha256"]
                and admission.get("account_sha256") == state["account_sha256"]
                and admission.get("hyperparameters") == {"n_epochs": item["epochs"], "learning_rate_multiplier": .3}
                and status.get("id") == admission.get("response", {}).get("id") and bool(status.get("id"))
                and status.get("training_file") == admission.get("training_file") and bool(status.get("training_file"))
                and status.get("validation_file") == admission.get("validation_file") and bool(status.get("validation_file")),
                "Exact candidate admission/status binding changed: " + cid)
        require(training_model_matches(recipe["model"], admission["response"].get("model"), status.get("model"))
                and status["model"] == "gpt-oss-20b-11", "J677 requires the exact observed admitted model version")
        require(status.get("status") not in {"cancelled", "canceled"}, "Cancelled training is not a model-alias failure")
        evidence[cid] = {"admission_sha256": sha(admission_bytes), "status_sha256": sha(status_bytes),
                         "job_id": status["id"], "admitted_model": admission["response"]["model"],
                         "observed_model": status["model"]}
    return evidence


def _build(root):
    local, public, _, _ = paths(root)
    sources = {}
    def read(relative):
        if relative not in sources:
            sources[relative] = (root / relative).read_bytes()
        return sources[relative]
    for path in (local, public):
        require(sha(read(path.relative_to(root).as_posix())) == REVIEWED_STATE_SHA256,
                "Failed queue differs from the exact reviewed state hash")
    state = json.loads(read(local.relative_to(root).as_posix()))
    require(state.get("task") == "T78" and state.get("schema_version") == 1
            and state.get("status") == "needs_reconciliation" and set(state.get("candidates", {})) == set(candidates()),
            "Only J677's exact six-candidate failed queue can be reopened")
    for cid, expected in candidates().items():
        item = state["candidates"][cid]
        require(set(item) == {"candidate_id", "pack", "epochs", "status", "reason", "error"}
                and all(item.get(key) == value for key, value in expected.items())
                and item["status"] == "needs_reconciliation"
                and item["reason"] == "validation_or_receipt_needs_reconciliation"
                and item["error"] == {"type": "ValueError"},
                "Candidate has an attempt, validation receipt or a different failure: " + cid)
    start, old_end = state["started_epoch"], state["deadline_epoch"]
    require(type(start) in (int, float) and math.isfinite(start) and old_end == start + 12 * 3600,
            "Original 12-hour deadline changed")
    no_dispatch(root)
    training = validate_training(root, state, read)
    for relative in SOURCES:
        read(relative)
    job = json.loads(sources[SOURCES[0]])
    failure = json.loads(sources[SOURCES[1]])
    require(job.get("id") == "J677" and job.get("task") == "T78" and job.get("status") == "failed"
            and job.get("rc") not in (None, 0) and job.get("ended")
            and "labs.round2.pilot_validation" in job.get("command", "") and "--hours 12" in job["command"]
            and failure.get("status") == "needs_reconciliation", "J677's terminal failure evidence changed")
    plan = {"schema_version": 1, "task": "T78", "operation": OPERATION,
            "original_state_sha256": REVIEWED_STATE_SHA256, "training": training,
            "source_sha256": {name: sha(data) for name, data in sources.items()},
            "original_started_epoch": start, "original_deadline_epoch": old_end,
            "amended_deadline_epoch": start + 58 * 3600,
            "deadline_basis": "48h training + 6h sequential validation pacing + 4h buffer, all from ORIGINAL queue start",
            "source_scope": "J677 job/failure files and current corrected source are preserved. Original runtime source was not archived and is not reconstructed.",
            "reopen_basis": "Exact reviewed failure bytes; no attempt, serving state, capture or reservation; all six immutable admissions/statuses bind gpt-oss-20b-11",
            "undo": "Before any subsequent dispatch, restore only the two archived original state files while holding the queue/worker locks. Never restore over later work."}
    return plan, sources, state


def audit(root=ROOT):
    plan, _, _ = _build(root)
    return {"audit_sha256": canonical_hash(plan), "audit": plan}


def _replacement(original, plan, digest, at):
    state = deepcopy(original)
    state.update(status="waiting", reason="audited_J677_no_dispatch_model_binding_reconciliation", updated_at=at,
                 original_deadline_epoch=original["deadline_epoch"], deadline_epoch=plan["amended_deadline_epoch"],
                 deadline_amendment={"operation": OPERATION, "audit_sha256": digest,
                     "original_started_epoch": original["started_epoch"], "old_deadline_epoch": original["deadline_epoch"],
                     "new_deadline_epoch": plan["amended_deadline_epoch"], "basis": plan["deadline_basis"], "at": at})
    state["candidates"] = {cid: {**item, "status": "waiting_for_training", "reason": "audited_no_dispatch_reopen"}
                           for cid, item in candidates().items()}
    return json_bytes(state)


def _atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def _once(path, data):
    if path.exists():
        require(path.read_bytes() == data, "Immutable reconciliation evidence changed: " + str(path))
    else:
        _atomic(path, data)


@contextmanager
def _lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0"); handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def apply(reviewed_audit_sha256, root=ROOT):
    local, public, archive, published = paths(root)
    with ExitStack() as locks:
        for name in ["pilot-validation-queue", *["validation-worker-" + cid for cid in candidates()],
                     *["serving-" + cid for cid in candidates()]]:
            locks.enter_context(_lock(root / "outputs/round2" / (name + ".lock")))
        transaction = archive / "transaction.json"
        if transaction.exists():
            tx = json.loads(transaction.read_bytes())
        else:
            plan, sources, original = _build(root)
            require(canonical_hash(plan) == reviewed_audit_sha256, "Audit differs from the exact reviewed audit hash")
            at = datetime.now(UTC).isoformat()
            tx = {"audit": plan, "audit_sha256": reviewed_audit_sha256, "at": at,
                  "sources": {name: base64.b64encode(data).decode("ascii") for name, data in sources.items()},
                  "replacement": base64.b64encode(_replacement(original, plan, reviewed_audit_sha256, at)).decode("ascii")}
            _once(transaction, json_bytes(tx))
        plan = tx["audit"]
        require(tx["audit_sha256"] == reviewed_audit_sha256 == canonical_hash(plan)
                and plan["operation"] == OPERATION and plan["original_state_sha256"] == REVIEWED_STATE_SHA256,
                "Stored amendment differs from the reviewed audit")
        sources = {name: base64.b64decode(data, validate=True) for name, data in tx["sources"].items()}
        require({name: sha(data) for name, data in sources.items()} == plan["source_sha256"], "Archived source evidence changed")
        original = json.loads(sources[local.relative_to(root).as_posix()])
        replacement = base64.b64decode(tx["replacement"], validate=True)
        require(sha(sources[local.relative_to(root).as_posix()]) == REVIEWED_STATE_SHA256
                and sha(sources[public.relative_to(root).as_posix()]) == REVIEWED_STATE_SHA256
                and replacement == _replacement(original, plan, reviewed_audit_sha256, tx["at"]),
                "Original failure or replacement state changed")
        intent = {"operation": OPERATION, "audit_sha256": reviewed_audit_sha256, "audit": plan,
                  "transaction_sha256": sha(transaction.read_bytes()), "replacement_state_sha256": sha(replacement), "at": tx["at"]}
        _once(published / "amendment-intent.json", json_bytes(intent))
        for name, data in sources.items():
            _once(archive / "original" / name, data)
        receipt = {"operation": OPERATION, "status": "applied", "audit_sha256": reviewed_audit_sha256,
                   "state_before_sha256": REVIEWED_STATE_SHA256, "state_after_sha256": sha(replacement),
                   "original_started_epoch": original["started_epoch"], "original_deadline_epoch": original["deadline_epoch"],
                   "amended_deadline_epoch": plan["amended_deadline_epoch"], "at": tx["at"],
                   "archive": archive.relative_to(root).as_posix(), "cloud_operations": 0}
        completed = published / "applied.json"
        if completed.exists():
            require(completed.read_bytes() == json_bytes(receipt), "Applied receipt changed")
            return receipt
        no_dispatch(root)
        validate_training(root, original, lambda name: (root / name).read_bytes())
        for name in SOURCES:
            require(sha((root / name).read_bytes()) == plan["source_sha256"][name], "Reviewed source changed before apply: " + name)
        for cid in candidates():
            name = "evidence/round2/training/" + cid + "/submit.json"
            require(sha((root / name).read_bytes()) == plan["source_sha256"][name], "Immutable admission changed before apply")
        for path in (local, public):
            require(path.read_bytes() in (sources[path.relative_to(root).as_posix()], replacement),
                    "Queue progressed or changed after audit; refusing overwrite")
        # Each replace is atomic. If interrupted between them, both permitted
        # byte states remain bound to the same durable immutable transaction.
        for path in (local, public):
            if path.read_bytes() != replacement:
                _atomic(path, replacement)
        _once(completed, json_bytes(receipt))
        return receipt


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("audit", "apply"))
    parser.add_argument("--audit-sha256")
    args = parser.parse_args()
    if args.action == "apply" and not args.audit_sha256:
        parser.error("apply requires --audit-sha256 from the reviewed read-only audit")
    result = audit() if args.action == "audit" else apply(args.audit_sha256)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
