"""Offline reconciliation of J738's completed A1 and undispatched A3.

Audit never calls Azure. Apply archives the exact original bytes, adopts A1's
existing captures and deletion, and permits A3's first serving attempt only.
It cannot change a model, request, captured answer, selection or deadline.
"""
from __future__ import annotations

import argparse
import base64
from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import time

from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled
from . import reconcile_j677 as h

ROOT = Path(__file__).resolve().parents[2]
OP = "J738-A1-complete-A3-no-dispatch"
A1, A3 = "a-extract-e1-lr03", "a-extract-e3-lr03"
JOBS = {A1: "ftjob-997672a2b1e443c58da05de6f7f658a0", A3: "ftjob-f3fc7ad4360b4e7b8a25c8ca9ba41fc9"}
QUEUE = ("outputs/round2/pilot-validation/state.json", "evidence/round2/pilot-validation/status.json")
PUBLIC = "evidence/round2/reconciliation/J738-overnight"
ARCHIVE = "outputs/round2/reconciliation/J738-overnight"
N = 200
FAILURE_PINS = {
    QUEUE[0]: "8de25ddf858c61d8e639930ca7b1b0605ce9ad71f253e7e8d284b92e48f0f1f4",
    QUEUE[1]: "8de25ddf858c61d8e639930ca7b1b0605ce9ad71f253e7e8d284b92e48f0f1f4",
    f"evidence/round2/serving/{A1}/validation.json": "a43dd4b3dc2609825966a4a84045a5a16d15ae28be0e0af1c5f6c9e252deffa5",
    f"evidence/round2/serving/{A3}/validation.json": "e8725a9070ba8753aa033618d4c3992ce513d5ca3b6836f2c78bb2b853236a31",
}
PINS = {
    "evidence/round2/recipe.json": "da91abc695b31661a47e7cef7011ccddc9ebb1ce6371f81a2788bc602192e3f1",
    "labs/round2/serving.py": "a4f325c386a1b74362a65198323f76cae164b396c3dfb61bef1a4323c9d0e56a",
    "labs/round2/pilot_validation.py": "ee9d9455fd51d6946951de6deb98436eba5925197260da4922cbcd049c7aa885",
    "labs/round2/infer.py": "0465e1cc9392c0bd7c38e2327c3830e03ba827c9dcd5ebaeac94184c3dbdd212",
    "labs/round2/evaluate.py": "4e9cdf1c437347e698aa82ddd7c4143cbbb3e42c0f0997996ebbb84ad9df04ba",
    "labs/round2/reconcile_j677.py": "5e18b54e8fdb11fb9e69249abb83670df1f1b4d281050e25ec7b559fc9686516",
}


def serving(cid, name):
    return f"evidence/round2/serving/{cid}/{name}.json"


def _require_absence(proof, cid, account, now):
    observed = datetime.fromisoformat(proof["observed_at"].replace("Z", "+00:00"))
    h.require(observed.tzinfo is not None and 0 <= now - observed.timestamp() <= 1800,
              "Exact-name absence GET must be at most 30 minutes old")
    h.require(proof.get("task") == "T78" and proof.get("candidate_id") == cid
              and proof.get("name") == f"fsi-r2-a-extract-e{1 if cid == A1 else 3}-78a1"
              and proof.get("account_sha256") == account and proof.get("method") == "GET"
              and proof.get("http_status") == 404 and proof.get("cloud_mutations") == 0
              and proof.get("error_code") in {"NotFound", "DeploymentNotFound", "ResourceNotFound"},
              "Exact-name/account read-only absence evidence changed")


def no_a3_dispatch(root):
    h.require(not (root / "evidence/round2/selection.json").exists(), "Selection already exists")
    h.require(not (root / f"outputs/round2/serving/{A3}").exists(), "A3 local serving state exists")
    directory = root / f"evidence/round2/serving/{A3}"
    h.require(set(p.name for p in directory.iterdir()) <= {"source-submit.json", "source-status.json", "validation.json"},
              "A3 serving intent/state or unexpected evidence exists")
    for area in ("outputs", "evidence"):
        folder = root / area / "round2/a-extract/validation"
        h.require(not any(folder.glob(A3 + "*")), "A3 inference intent/capture exists")
    for cid in (A1, A3):
        h.require(not (root / f"evidence/round2/training/{cid}/operational-cancellation.json").exists(),
                  "Operational cancellation needs a separate disposition")
    path = root / "outputs/round2/validation-allowance.json"
    if path.exists():
        h.require(not any(A3 in k for k in json.loads(path.read_bytes()).get("runs", {})),
                  "A3 inference reservation exists")
    path = root / "evidence/round2/serving/reservations.json"
    if path.exists():
        h.require(A3 not in json.loads(path.read_bytes()).get("candidates", {}), "A3 hosting reservation exists")
    registry = (root / "evidence/RESOURCES.md").read_text(encoding="utf-8")
    h.require("fsi-r2-a-extract-e3-78a1" not in registry, "A3 resource registry evidence exists")


def _source(cid, queue, read):
    receipt = read(serving(cid, "validation"))
    source, ep = receipt["source"], 1 if cid == A1 else 3
    admission, status = read(serving(cid, "source-submit")), read(serving(cid, "source-status"))
    h.require(source.get("candidate_id") == cid and source.get("pack") == "a-extract"
              and source.get("epochs") == ep and source.get("name") == f"fsi-r2-a-extract-e{ep}-78a1"
              and source.get("job_id") == JOBS[cid] and source.get("account_sha256") == queue["account_sha256"]
              and source.get("recipe_sha256") == queue["recipe_sha256"], "Candidate source identity changed")
    h.require(admission.get("candidate_id") == cid and admission.get("pack") == "a-extract"
              and admission.get("response", {}).get("id") == JOBS[cid]
              and admission.get("hyperparameters") == {"n_epochs": ep, "learning_rate_multiplier": .3}
              and admission.get("recipe_sha256") == source["recipe_sha256"]
              and admission.get("account_sha256") == source["account_sha256"]
              and admission["response"].get("model") == status.get("model") == "gpt-oss-20b-11"
              and status.get("id") == JOBS[cid] and status.get("status") == "succeeded"
              and bool(status.get("fine_tuned_model")) and status["fine_tuned_model"] == source.get("model")
              and all(status.get(k) == admission.get(k) and bool(status.get(k)) for k in ("training_file", "validation_file")),
              "Exact training admission/artifact changed")
    terminal = canonical_hash({k: status.get(k) for k in ("id", "status", "model", "fine_tuned_model", "training_file", "validation_file")})
    h.require(queue["candidates"][cid].get("terminal_training_sha256") == terminal, "Queue terminal training binding changed")
    return receipt, source


def _capture(root, effort, entry, source, state, read):
    key = f"{A1}-{effort}-8192"
    public = f"evidence/round2/a-extract/validation/{key}.json"
    local = f"outputs/round2/a-extract/validation/{key}"
    h.require(entry.get("path") == public, "Capture path changed")
    capture, contract = read(public), read(local + "/contract.json")
    rows = capture["rows"]
    h.require(capture.get("complete") is True and capture.get("selection_eligible") is True
              and len(rows) == N and capture.get("summary", {}).get("n") == N
              and capture.get("budget", {}).get("attempts") == N
              and capture.get("budget", {}).get("pending_reservations") == 0
              and capture.get("contract") == contract and capture.get("contract_sha256") == canonical_hash(contract)
              and capture.get("rows_sha256") == canonical_hash(rows)
              and entry.get("contract_sha256") == capture["contract_sha256"]
              and entry.get("rows_sha256") == capture["rows_sha256"] and entry.get("summary") == capture["summary"],
              "Complete capture/contract/rows/summary binding changed")
    identity = contract["identity"]
    h.require(contract.get("pack") == "a-extract" and contract.get("split") == "val"
              and contract.get("variant") == "round2" and contract.get("key") == key
              and contract.get("n") == N and contract.get("samples_per_item") == 1
              and contract.get("limit") is None and contract.get("sdk_max_retries") == 0
              and contract.get("options") == {"reasoning_effort": effort, "max_completion_tokens": 8192, "temperature": 1.0}
              and identity.get("deployment") == source["name"]
              and identity.get("account_sha256") == source["account_sha256"]
              and identity.get("model") == {"name": source["model"], "format": "OpenAI-OSS"}
              and identity.get("created_at") == state["created_at"]
              and identity.get("sku") == {"name": "GlobalStandard", "capacity": 100}, "A1 request/incarnation changed")
    h.require(contract.get("implementation_sha256") == {k: PINS[f"labs/round2/{k}.py"] for k in ("infer", "evaluate")},
              "Captured inference/scoring implementation changed")
    attempts = read(local + "/budget.json")["attempts"]
    h.require(len(attempts) == N and len({a["id"] for a in attempts}) == N
              and all(a.get("status") in {"response_saved", "error_response_saved"} for a in attempts),
              "Unsettled, extra or duplicate A1 reservation")
    by_request = {a["request_sha256"]: a for a in attempts}
    h.require(len(by_request) == N and len({r["id"] for r in rows}) == N, "Duplicate first attempt or record")
    expected = set()
    for row in rows:
        h.require(row.get("pack") == "a-extract" and row.get("split") == "val" and row.get("variant") == "round2"
                  and row.get("source_sha256") == contract["source_sha256"] and len(row.get("samples", [])) == 1,
                  "Validation row identity/sample count changed")
        sample = row["samples"][0]
        request_sha = sample["request_sha256"]
        h.require(request_sha in by_request and sample.get("sample_index") == 0 and sample.get("attempts") == 1
                  and sample.get("sdk_max_retries") == 0 and sample.get("sample_id") == request_sha,
                  "First-attempt sample identity changed")
        expected.add(request_sha + ".json")
        saved = read(local + "/responses/" + request_sha + ".json")
        pending = read(local + "/pending/" + request_sha + ".json")
        request = saved["contract"]
        h.require(canonical_hash(request) == request_sha == saved.get("request_sha256") == pending.get("request_sha256")
                  and pending.get("contract") == request and request.get("record_id") == row["id"]
                  and request.get("sample_index") == 0 and request.get("messages") == row["messages"]
                  and request.get("source_sha256") == contract["source_sha256"]
                  and request.get("incarnation_sha256") == canonical_hash(identity)
                  and request.get("deployment") == identity["deployment"] and request.get("model") == identity["model"]
                  and request.get("options") == contract["options"]
                  and request.get("endpoint_sha256") == identity["endpoint_sha256"]
                  and request.get("route") == "openai/v1/chat/completions", "Saved request identity/hash changed")
        response = saved["response"]
        h.require(saved.get("response_sha256") == canonical_hash(response)
                  and all(sample.get(k) == v for k, v in response.items())
                  and sample.get("captured_at") == saved.get("captured_at")
                  and sample.get("_budget_attempt_id") == pending.get("budget_attempt_id") == by_request[request_sha]["id"],
                  "Saved response/sample/reservation changed")
    for folder in ("pending", "responses"):
        h.require({p.name for p in (root / local / folder).iterdir()} == expected,
                  "Extra or missing local dispatch/response evidence")
    return public


def build(root=ROOT, *, now=None):
    root, now = Path(root), time.time() if now is None else now
    no_a3_dispatch(root)
    raw = {}
    def read(name):
        if name not in raw:
            raw[name] = (root / name).read_bytes()
        return json.loads(raw[name])
    for name, digest in PINS.items():
        raw[name] = (root / name).read_bytes()
        h.require(h.sha(raw[name]) == digest, "Frozen recipe or reviewed source changed: " + name)
    for name, digest in FAILURE_PINS.items():
        read(name)
        h.require(h.sha(raw[name]) == digest, "Original J738 failure bytes changed: " + name)
    raw["labs/round2/reconcile_overnight.py"] = (root / "labs/round2/reconcile_overnight.py").read_bytes()
    queue = read(QUEUE[0])
    read(QUEUE[1])
    h.require(raw[QUEUE[0]] == raw[QUEUE[1]], "Queue byte copies differ")
    h.require(queue.get("task") == "T78" and queue.get("status") == "needs_reconciliation"
              and queue.get("recipe_sha256") == PINS["evidence/round2/recipe.json"]
              and set(queue.get("candidates", {})) == set(h.candidates())
              and queue.get("deadline_epoch") == queue.get("started_epoch", 0) + 58 * 3600
              and now < queue["deadline_epoch"] - 7500, "Original grid or fixed queue window changed/expired")
    for cid, expected in h.candidates().items():
        item = queue["candidates"][cid]
        h.require(all(item.get(k) == v for k, v in expected.items()), "Grid identity changed")
        if cid not in (A1, A3):
            h.require(item.get("status") == "complete", "Another pilot is incomplete")
    for cid in (A1, A3):
        item = queue["candidates"][cid]
        h.require(item.get("status") == "needs_reconciliation" and item.get("job_id") == JOBS[cid]
                  and bool(item.get("attempt_started_at")) and not item.get("validation_receipt_sha256"), "Different queue failure")
        proof = read(f"{PUBLIC}/{'a1' if cid == A1 else 'a3'}-absence.json")
        _require_absence(proof, cid, queue["account_sha256"], now)
    v1, s1 = _source(A1, queue, read)
    v3, s3 = _source(A3, queue, read)
    for cid, source in ((A1, s1), (A3, s3)):
        for key, name in (("submit_sha256", "source-submit"), ("status_sha256", "source-status")):
            h.require(source[key] == h.sha(raw[serving(cid, name)]), "Archived source bytes changed")
        current = read(f"evidence/round2/training/{cid}/submit.json")
        h.require(current == read(serving(cid, "source-submit")), "Current immutable admission changed")
    h.require(v1.get("status") == "needs_reconciliation" and v1.get("completed_at")
              and v1.get("cleanup_error") == {"type": "ArmError", "error_code": "NotFound"}
              and not v1.get("error") and set(v1.get("configurations", {})) == {"medium", "high"}
              and queue["candidates"][A1].get("reason") == "validation_did_not_complete", "Not A1's exact cleanup-only failure")
    h.require(v3.get("status") == "needs_reconciliation" and v3.get("configurations") == {}
              and v3.get("error") == {"type": "ValueError", "error_code": None}
              and v3.get("cleanup_status") == "no_intent" and not v3.get("cleanup_error")
              and queue["candidates"][A3].get("error") == {"type": "ValueError"}, "Not A3's exact pre-intent failure")
    intent = read(serving(A1, "intent"))
    state = read(serving(A1, "state"))
    private_state = read(f"outputs/round2/serving/{A1}/state.json")
    h.require(all(intent.get(k) == v for k, v in s1.items()) and intent.get("delete_by_epoch") == intent.get("requested_epoch", 0) + 7200
              and state == private_state and state.get("intent_sha256") == canonical_hash(intent)
              and state.get("status") == "deleted" and state.get("observed_owned") is True
              and state.get("put_dispatched") is True and state.get("created_at") and state.get("absent_at"),
              "Original A1 incarnation/deletion proof changed")
    h.require(datetime.fromisoformat(state["absent_at"].replace("Z", "+00:00")).timestamp() <= intent["delete_by_epoch"],
              "A1 cleanup was not within its original expiry")
    for effort, entry in v1["configurations"].items():
        public = _capture(root, effort, entry, s1, state, read)
        h.require(h.sha(raw[public]) == entry["sha256"], "Published capture bytes changed")
    originals = {name: raw[name] for name in (*QUEUE, serving(A1, "validation"), serving(A3, "validation"))}
    plan = {"schema_version": 1, "task": "T78", "operation": OP,
            "sources_sha256": {name: h.sha(value) for name, value in raw.items()},
            "directory_members": {f"outputs/round2/a-extract/validation/{A1}-{effort}-8192/{part}":
                sorted(p.name for p in (root / f"outputs/round2/a-extract/validation/{A1}-{effort}-8192/{part}").iterdir())
                for effort in ("medium", "high") for part in ("pending", "responses")},
            "queue_started_epoch": queue["started_epoch"], "queue_deadline_epoch": queue["deadline_epoch"],
            "a1_intent_sha256": canonical_hash(intent), "a1_delete_by_epoch": intent["delete_by_epoch"],
            "a1_absent_at": state["absent_at"], "a1_completed_samples": N * 2,
            "a3_name": s3["name"], "a3_failure_cause": "UNVERIFIED: the original ValueError message was not saved",
            "a3_action": "Archive failed local receipt and reopen first attempt; no serving intent or dispatch existed",
            "cloud_operations": 0, "deadline_changes": 0, "capture_changes": 0}
    return plan, originals


def audit(root=ROOT):
    plan, _ = build(root)
    return {"audit_sha256": canonical_hash(plan), "audit": plan}


def replacements(originals, digest):
    v1 = json.loads(originals[serving(A1, "validation")])
    v1.update(status="complete", cleanup_status="deleted", overnight_reconciliation_sha256=digest)
    v1.pop("cleanup_error")
    value = h.json_bytes(v1)
    queue = json.loads(originals[QUEUE[0]])
    queue.update(status="waiting", reason="audited_J738_receipt_reconciliation", overnight_reconciliation_sha256=digest)
    queue["candidates"][A1].update(status="complete", reason="validated_and_cleaned_up",
        validation_receipt_sha256=h.sha(value), validation_receipt_path=serving(A1, "validation"))
    a3 = queue["candidates"][A3]
    a3.update(status="waiting_for_training", reason="audited_no_dispatch_first_attempt", overnight_reconciliation_sha256=digest)
    for key in ("attempt_started_at", "error"):
        a3.pop(key, None)
    return {QUEUE[0]: h.json_bytes(queue), QUEUE[1]: h.json_bytes(queue), serving(A1, "validation"): value,
            serving(A3, "validation"): None}


def apply(digest, root=ROOT):
    root = Path(root)
    with ExitStack() as locks:
        for name in ("pilot-validation-queue", "validation-worker-" + A1, "validation-worker-" + A3,
                     "serving-" + A1, "serving-" + A3, "serving-reservations"):
            locks.enter_context(h._lock(root / "outputs/round2" / (name + ".lock")))
        tx_path = root / ARCHIVE / "transaction.json"
        if tx_path.exists():
            tx = json.loads(tx_path.read_bytes())
            plan = tx["audit"]
            originals = {name: base64.b64decode(value, validate=True) for name, value in tx["originals"].items()}
        else:
            plan, originals = build(root)
            h.require(canonical_hash(plan) == digest, "Audit hash changed before apply")
            tx = {"audit": plan, "audit_sha256": digest,
                  "originals": {name: base64.b64encode(value).decode() for name, value in originals.items()}}
            h._once(tx_path, h.json_bytes(tx))
        h.require(tx["audit_sha256"] == digest == canonical_hash(plan) and plan.get("operation") == OP,
                  "Immutable transaction differs from reviewed audit")
        h.require(set(originals) == {*QUEUE, serving(A1, "validation"), serving(A3, "validation")}
                  and all(h.sha(value) == plan["sources_sha256"][name] for name, value in originals.items()),
                  "Original transaction bytes changed")
        updated = replacements(originals, digest)
        receipt = {"task": "T78", "operation": OP, "status": "applied", "audit_sha256": digest,
                   "archive": ARCHIVE, "queue_deadline_epoch": plan["queue_deadline_epoch"],
                   "a1_delete_by_epoch": plan["a1_delete_by_epoch"],
                   "updated_sha256": {name: None if value is None else h.sha(value) for name, value in updated.items()},
                   "cloud_operations": 0, "deadline_changes": 0, "capture_changes": 0}
        completed = root / PUBLIC / "applied.json"
        for name, value in originals.items():
            h._once(root / ARCHIVE / "original" / name, value)
        h._once(root / ARCHIVE / "audit.json", h.json_bytes({"audit": plan, "audit_sha256": digest}))
        if completed.exists():
            h.require(completed.read_bytes() == h.json_bytes(receipt), "Applied receipt changed")
            return receipt
        no_a3_dispatch(root)
        now = time.time()
        h.require(now < plan["queue_deadline_epoch"] - 7500, "Original queue deadline is too near")
        for name, members in plan["directory_members"].items():
            h.require(sorted(p.name for p in (root / name).iterdir()) == members,
                      "Dispatch/response directory changed after audit")
        for name, before_sha in plan["sources_sha256"].items():
            path = root / name
            current = path.read_bytes() if path.exists() else None
            if name in updated:
                h.require(current in (originals[name], updated[name]), "Recovery target changed after audit")
            else:
                h.require(current is not None and h.sha(current) == before_sha, "Bound evidence/source changed after audit: " + name)
        account = json.loads(originals[QUEUE[0]])["account_sha256"]
        for cid in (A1, A3):
            proof = json.loads((root / PUBLIC / ("a1-absence.json" if cid == A1 else "a3-absence.json")).read_bytes())
            _require_absence(proof, cid, account, now)
        h._once(root / PUBLIC / "amendment-intent.json", h.json_bytes(receipt))
        for name, value in updated.items():
            path = root / name
            if value is None:
                if path.exists():
                    path.unlink()
            else:
                h._atomic(path, value)
        h._once(completed, h.json_bytes(receipt))
        return receipt


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("audit", "apply"))
    parser.add_argument("--audit-sha256")
    args = parser.parse_args()
    if args.action == "apply" and not args.audit_sha256:
        parser.error("apply requires the reviewed --audit-sha256")
    print(json.dumps(audit() if args.action == "audit" else apply(args.audit_sha256), indent=2), flush=True)


if __name__ == "__main__":
    main()
