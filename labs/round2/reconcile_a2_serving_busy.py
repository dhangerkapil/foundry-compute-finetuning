"""Audited offline recovery of A2's exact ServingBusy failure before inference.

Apply never invokes serving. Resume its existing validation worker explicitly
with the queue stopped; only then let the queue adopt the completed receipt.
"""
from copy import deepcopy
from contextlib import ExitStack
from datetime import UTC, datetime
import argparse
import base64
import json
from pathlib import Path
import time

from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled
from . import reconcile_j677 as helper

ROOT = Path(__file__).resolve().parents[2]
CID = "a-extract-e2-lr03"
JOB = "ftjob-5a6bc7bf8c7241229f5ccb4a73fb7a59"
NAME = "fsi-r2-a-extract-e2-78a1"
OP = "A2-ServingBusy-no-inference-existing-incarnation"
PUBLIC = "evidence/round2/serving/" + CID + "/"
PRIVATE = "outputs/round2/serving/" + CID + "/"
QUEUE = ("outputs/round2/pilot-validation/state.json", "evidence/round2/pilot-validation/status.json")
FILES = (*QUEUE, PUBLIC + "validation.json", PUBLIC + "intent.json", PRIVATE + "state.json",
         PUBLIC + "state.json", PUBLIC + "source-submit.json", PUBLIC + "source-status.json",
         PUBLIC + "independent-verification.json", "evidence/round2/recipe.json")


def no_inference(root):
    for area in ("outputs", "evidence"):
        folder = root / area / "round2/a-extract/validation"
        helper.require(not any(folder.glob(CID + "*")), "A2 inference capture or dispatch directory exists")
    path = root / "outputs/round2/validation-allowance.json"
    if path.exists():
        helper.require(not any(CID in key for key in json.loads(path.read_bytes()).get("runs", {})),
                       "A2 inference reservation exists")
    helper.require(not (root / "evidence/round2/training" / CID / "operational-cancellation.json").exists(),
                   "A2 training cancellation requires separate disposition")


def build(root=ROOT, *, now=None):
    no_inference(root)
    data = {name: (root / name).read_bytes() for name in FILES}
    parsed = {name: json.loads(value) for name, value in data.items()}
    helper.require(data[QUEUE[0]] == data[QUEUE[1]], "Queue state copies differ")
    queue, validation = parsed[QUEUE[0]], parsed[PUBLIC + "validation.json"]
    item = queue["candidates"][CID]
    helper.require(item.get("status") == "needs_reconciliation" and item.get("error") == {"type": "ServingBusy"}
                   and item.get("job_id") == JOB and bool(item.get("attempt_started_at"))
                   and not item.get("validation_receipt_sha256"), "Not A2's exact no-inference queue failure")
    helper.require(validation.get("status") == "needs_reconciliation" and validation.get("configurations") == {}
                   and validation.get("error", {}).get("type") == "ServingBusy"
                   and validation.get("cleanup_error", {}).get("type") == "ServingBusy", "Different validation failure or captured work")
    intent, state = parsed[PUBLIC + "intent.json"], parsed[PRIVATE + "state.json"]
    proof = parsed[PUBLIC + "independent-verification.json"]
    source, admission, status = validation["source"], parsed[PUBLIC + "source-submit.json"], parsed[PUBLIC + "source-status.json"]
    helper.require(intent.get("candidate_id") == CID and intent.get("pack") == "a-extract" and intent.get("epochs") == 2
                   and intent.get("job_id") == JOB and intent.get("name") == NAME
                   and intent.get("recipe_sha256") == queue["recipe_sha256"] == helper.sha(data["evidence/round2/recipe.json"])
                   and intent.get("account_sha256") == queue["account_sha256"]
                   and all(intent.get(key) == value for key, value in source.items()), "Original source/intent/queue identity changed")
    helper.require(intent["delete_by_epoch"] == intent["requested_epoch"] + 7200
                   and (time.time() if now is None else now) < intent["delete_by_epoch"] - 180,
                   "Original two-hour TTL changed or has insufficient time")
    helper.require(state == parsed[PUBLIC + "state.json"] and state.get("status") in {"creating", "ready"}
                   and state.get("put_dispatched") is True and state.get("observed_owned") is True
                   and state.get("intent_sha256") == canonical_hash(intent), "Original serving state is not exact-owned")
    helper.require(source["submit_sha256"] == helper.sha(data[PUBLIC + "source-submit.json"])
                   and source["status_sha256"] == helper.sha(data[PUBLIC + "source-status.json"])
                   and admission.get("candidate_id") == CID and admission.get("response", {}).get("id") == JOB
                   and admission.get("pack") == "a-extract" and admission.get("hyperparameters") == {"n_epochs": 2, "learning_rate_multiplier": .3}
                   and admission.get("recipe_sha256") == intent["recipe_sha256"] and admission.get("account_sha256") == intent["account_sha256"]
                   and admission["response"].get("model") == status.get("model") == "gpt-oss-20b-11"
                   and all(status.get(key) == admission.get(key) for key in ("training_file", "validation_file"))
                   and status.get("id") == JOB and status.get("status") == "succeeded"
                   and status.get("fine_tuned_model") == intent["model"], "Archived admission/training proof changed")
    helper.require(proof.get("identity_verified") is True and proof.get("provisioning_state") == "Succeeded"
                   and proof.get("account_sha256") == intent["account_sha256"] and proof.get("name") == NAME
                   and proof.get("model") == {"format": "OpenAI-OSS", "name": intent["model"]}
                   and proof.get("created_at") == state.get("created_at")
                   and proof.get("delete_by") == intent["delete_by"]
                   and proof.get("tags", {}).get("fsi-ft-intent") == canonical_hash(intent)
                   and proof.get("tags", {}).get("workshop") == "fsi-ft"
                   and proof.get("sku") == {"capacity": 100, "name": "GlobalStandard"}, "Independent exact-incarnation proof changed")
    plan = {"operation": OP, "candidate_id": CID, "job_id": JOB,
            "sources_sha256": {name: helper.sha(value) for name, value in data.items()},
            "intent_sha256": canonical_hash(intent), "delete_by_epoch": intent["delete_by_epoch"],
            "queue_deadline_epoch": queue["deadline_epoch"], "created_at": state["created_at"],
            "resume": "Explicit serving validate-candidate for A2 while queue is stopped; queue adopts completion only",
            "cloud_operations": 0}
    return plan, data


def audit(root=ROOT):
    plan, _ = build(root)
    return {"audit_sha256": canonical_hash(plan), "audit": plan}


def replacements(data, digest):
    queue = json.loads(data[QUEUE[0]])
    queue["candidates"][CID].update(status="waiting_for_training", reason="audited_existing_incarnation_resume_required")
    queue["candidates"][CID].pop("error", None)
    queue["candidates"][CID]["serving_busy_reconciliation_sha256"] = digest
    validation = json.loads(data[PUBLIC + "validation.json"])
    validation["status"] = "running"
    for key in ("error", "cleanup_error", "stopped_at"):
        validation.pop(key, None)
    validation["serving_busy_reconciliation_sha256"] = digest
    return {QUEUE[0]: helper.json_bytes(queue), QUEUE[1]: helper.json_bytes(queue),
            PUBLIC + "validation.json": helper.json_bytes(validation)}


def apply(digest, root=ROOT):
    archive = root / "outputs/round2/reconciliation/A2-ServingBusy"
    public = root / "evidence/round2/reconciliation/A2-ServingBusy"
    with ExitStack() as locks:
        for name in ("pilot-validation-queue", "validation-worker-" + CID, "serving-" + CID):
            locks.enter_context(helper._lock(root / "outputs/round2" / (name + ".lock")))
        tx_path = archive / "transaction.json"
        if tx_path.exists():
            tx = json.loads(tx_path.read_bytes())
            plan = tx["audit"]
            data = {name: base64.b64decode(value, validate=True) for name, value in tx["original"].items()}
        else:
            plan, data = build(root)
            helper.require(canonical_hash(plan) == digest, "Reviewed audit hash changed")
            tx = {"audit": plan, "audit_sha256": digest,
                  "original": {name: base64.b64encode(value).decode() for name, value in data.items()}}
            helper._once(tx_path, helper.json_bytes(tx))
        helper.require(tx["audit_sha256"] == digest == canonical_hash(plan)
                       and {name: helper.sha(value) for name, value in data.items()} == plan["sources_sha256"], "Immutable audit evidence changed")
        updated = replacements(data, digest)
        receipt = {**plan, "status": "applied", "audit_sha256": digest,
                   "updated_sha256": {name: helper.sha(value) for name, value in updated.items()},
                   "archive": archive.relative_to(root).as_posix()}
        for name, value in data.items():
            helper._once(archive / "original" / name, value)
        if (public / "applied.json").exists():
            helper.require((public / "applied.json").read_bytes() == helper.json_bytes(receipt), "Applied receipt changed")
            return receipt
        no_inference(root)
        helper.require(time.time() < plan["delete_by_epoch"] - 180, "Original TTL is too near expiry")
        for name, value in data.items():
            helper.require((root / name).read_bytes() in (value, updated.get(name, value)), "Queue/resource/proof changed after audit")
        helper._once(public / "amendment-intent.json", helper.json_bytes(receipt))
        for name, value in updated.items():
            helper._atomic(root / name, value)
        helper._once(public / "applied.json", helper.json_bytes(receipt))
        return receipt


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("audit", "apply"))
    parser.add_argument("--audit-sha256")
    args = parser.parse_args()
    if args.action == "apply" and not args.audit_sha256:
        parser.error("apply requires the reviewed --audit-sha256")
    print(json.dumps(audit() if args.action == "audit" else apply(args.audit_sha256), indent=2))


if __name__ == "__main__":
    main()
