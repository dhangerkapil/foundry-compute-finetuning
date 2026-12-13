"""One-off, offline reconciliation for the failed J664 validation process.

Default audit is read-only. Apply requires the reviewed audit digest, a stopped
run key, and exact original sources and receipts. It never calls inference or
changes a pending dispatch. Run this only after reviewing J664's pacing-error
traceback against the archived source order.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path

from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, infer

ROOT = Path(__file__).resolve().parents[2]
PACK, KEY = "b-code", "r1-medium-4096"
RUN = PACK + "/" + KEY
ATTEMPT = "5fb3302e74e44ba0bdbfded92e458de9"
REQUEST = "c65bb5081f368ce1dd4e26d38644421cba7045955c3588d707cbc9264b3d729f"
OLD_SOURCES = {"infer": "e6874fe968b22ad4d42fee77f4ec78d3e0690a66d42f8e124731c36305e5cd1b",
               "evaluate": "078aa553fc8bbb5c638553624737e94609614dc32a4a861a05561e77d9f8bf58"}
ARCHIVES = {"infer": "infer-before-pacing-fix.py", "evaluate": "evaluate-before-empty-metric-fix.py"}


def paths(root):
    return (root / "outputs/round2" / PACK / "validation" / KEY,
            root / "evidence/round2/reconciliation" / "J664-b-code-r1-medium-4096",
            root / "outputs/round2/validation-allowance.json")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def inventory(folder):
    return {p.name: sha(p.read_bytes()) for p in sorted(folder.glob("*.json"))}


def build_plan(root=ROOT, *, records=None):
    """Inspect original receipts and every saved envelope without writing."""
    directory, archive, allowance_path = paths(root)
    intent = archive / "source-amendment.json"
    original_contract = archive / "contract-before.json" if intent.exists() else directory / "contract.json"
    original_budget = archive / "budget-before.json" if intent.exists() else directory / "budget.json"
    contract_bytes, budget_bytes = original_contract.read_bytes(), original_budget.read_bytes()
    contract, budget = json.loads(contract_bytes), json.loads(budget_bytes)
    require(contract["implementation_sha256"] == OLD_SOURCES, "Original implementation hashes changed")
    reconciliation = root / "evidence/round2/reconciliation"
    for kind, filename in ARCHIVES.items():
        require(infer.source_hash(reconciliation / filename) == OLD_SOURCES[kind], "Archived original source differs")
    current_sources = {kind: infer.source_hash(root / "labs/round2" / (kind + ".py")) for kind in OLD_SOURCES}
    require(all(current_sources[k] != OLD_SOURCES[k] for k in OLD_SOURCES), "Both documented fixes must be present")
    require(contract["pack"] == PACK and contract["key"] == KEY and contract["split"] == "val"
            and contract["variant"] == "round2" and contract["n"] == 200 and contract["limit"] is None
            and contract["samples_per_item"] == 1 and contract["sdk_max_retries"] == 0,
            "Only J664's complete, first-sample validation contract is admitted")
    require(contract["options"] == {"reasoning_effort": "medium", "max_completion_tokens": 4096, "temperature": 1.0},
            "Request options changed")
    records = records if records is not None else evaluate.load_records(PACK, "val", "round2", root=root)
    require(len(records) == 200 and canonical_hash(records) == contract["records_sha256"]
            and all(r["source_sha256"] == contract["source_sha256"] for r in records),
            "Validation records, source or prompts changed")
    requests = {}
    for record in records:
        value = infer.request_contract(record, contract["identity"], contract["options"], 0)
        requests[canonical_hash(value)] = value
    require(len(requests) == 200, "Validation request IDs are not unique")
    attempts = budget["attempts"]
    require(len(attempts) == 12 and len({a["id"] for a in attempts}) == 12
            and len({a["request_sha256"] for a in attempts}) == 12, "Expected exactly 12 original distinct reservations")
    require(all(a["request_sha256"] in requests for a in attempts), "Budget includes an unexpected request")
    responses, pending = inventory(directory / "responses"), inventory(directory / "pending")
    require(len(responses) == 11 and set(pending) == set(responses),
            "Expected 11 responses with their intents and no unresolved pending intent")
    by_request = {a["request_sha256"]: a for a in attempts}
    for filename in responses:
        digest = Path(filename).stem
        envelope = infer.read(directory / "responses" / filename)
        dispatch = infer.read(directory / "pending" / filename)
        require(digest in requests and envelope["contract"] == requests[digest]
                and envelope["request_sha256"] == digest and canonical_hash(envelope["contract"]) == digest,
                "Saved response request changed")
        response = envelope["response"]
        require(envelope["response_sha256"] == canonical_hash(response)
                and isinstance(response["output"], str) and response["attempts"] == 1
                and response["sdk_max_retries"] == 0, "Saved response bytes or dispatch policy changed")
        attempt = by_request[digest]
        require(dispatch["contract"] == requests[digest] and dispatch["request_sha256"] == digest
                and dispatch["budget_attempt_id"] == attempt["id"] == response["_budget_attempt_id"],
                "Response, intent and budget attempt disagree")
        require(attempt["status"] in {"response_saved", "error_response_saved"}, "Captured response is not settled")
    remaining = [a for a in attempts if a["request_sha256"] + ".json" not in responses]
    require(len(remaining) == 1 and remaining[0]["id"] == ATTEMPT and remaining[0]["request_sha256"] == REQUEST
            and remaining[0]["status"] == "reserved_before_dispatch"
            and remaining[0]["charged_usd"] == remaining[0]["reserved_usd"] > 0,
            "The exact one J664 pre-pacing reservation was not found")
    require(not (directory / "pending" / (REQUEST + ".json")).exists()
            and not (directory / "responses" / (REQUEST + ".json")).exists(),
            "The target request might have been sent; reconciliation is forbidden")
    new_contract, new_budget = deepcopy(contract), deepcopy(budget)
    new_contract["implementation_sha256"] = current_sources
    for attempt in new_budget["attempts"]:
        if attempt["id"] == ATTEMPT:
            attempt.update(status="not_sent", charged_usd=0.0)
    require({k: v for k, v in contract.items() if k != "implementation_sha256"}
            == {k: v for k, v in new_contract.items() if k != "implementation_sha256"},
            "A non-source contract field changed")
    state = infer.read(allowance_path)
    entry = state["runs"][RUN]
    old_digest, new_digest = canonical_hash(contract), canonical_hash(new_contract)
    require(entry["contract_sha256"] in {old_digest, new_digest}
            and entry["status"] == "reserved" and entry["reserved_or_charged_usd"] == budget["limit_usd"],
            "Global reservation is missing or has changed")
    prior_entry = {**entry, "contract_sha256": old_digest}
    revised_entry = {**entry, "contract_sha256": new_digest}
    plan = {"schema_version": 1, "operation": "J664-pacing-and-F406-source-amendment", "run": RUN,
            "contract_before_sha256": sha(contract_bytes), "contract_after_sha256": sha(json_bytes(new_contract)),
            "budget_before_sha256": sha(budget_bytes), "budget_after_sha256": sha(json_bytes(new_budget)),
            "old_contract_canonical_sha256": old_digest, "new_contract_canonical_sha256": new_digest,
            "original_implementation_sha256": OLD_SOURCES, "current_implementation_sha256": current_sources,
            "response_files_sha256": responses, "pending_files_sha256": pending,
            "response_n": 11, "not_sent_attempt_id": ATTEMPT, "not_sent_request_sha256": REQUEST,
            "released_reservation_usd": remaining[0]["charged_usd"],
            "allowance_entry_before": prior_entry, "allowance_entry_after": revised_entry,
            "contract_changes": ["implementation_sha256.infer", "implementation_sha256.evaluate"],
            "budget_changes": ["exact attempt status reserved_before_dispatch to not_sent", "exact attempt charged_usd to 0"],
            "basis": "J664 pacing exception occurred after reservation and before pending-intent write and _capture in the archived source; root must review the traceback before apply.",
            "preserved": "All 11 response envelopes and their pending receipts remain byte-identical. No data, request options, identity, price or sample policy changes. No inference call or unknown-dispatch replay."}
    return plan, contract_bytes, budget_bytes, new_contract, new_budget


@contextmanager
def stopped_run_lock(path):
    """Acquire the existing cost lock without altering the cost ledger."""
    with path.open("r+b") as handle:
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


def preserve(path, content):
    if path.exists():
        require(path.read_bytes() == content, "Immutable reconciliation archive differs: " + path.name)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())


def replace_json(path, value):
    temporary = path.with_suffix(path.suffix + ".J664-reconciliation.tmp")
    content = json_bytes(value)
    preserve(temporary, content)
    os.replace(temporary, path)


def apply(approved_audit_sha256, root=ROOT, *, records=None):
    """Apply only the exact reviewed plan; safely finish a partially applied plan."""
    infer.enabled()
    directory, archive, allowance_path = paths(root)
    with stopped_run_lock(directory / "budget.lock"), infer.file_lock(allowance_path.with_suffix(".lock")):
        plan, old_contract, old_budget, new_contract, new_budget = build_plan(root, records=records)
        require(canonical_hash(plan) == approved_audit_sha256, "Audit differs from the explicitly reviewed digest")
        for name, old, new in (("contract.json", old_contract, new_contract), ("budget.json", old_budget, new_budget)):
            require((directory / name).read_bytes() in (old, json_bytes(new)), "Live ledger changed after audit: " + name)
        # Archive and publish the complete intent before the first mutation.
        preserve(archive / "contract-before.json", old_contract)
        preserve(archive / "budget-before.json", old_budget)
        if not (archive / "allowance-before.json").exists():
            preserve(archive / "allowance-before.json", allowance_path.read_bytes())
        for kind in OLD_SOURCES:
            preserve(archive / (kind + "-after.py"),
                     (root / "labs/round2" / (kind + ".py")).read_text(encoding="utf-8").encode("utf-8"))
        preserve(archive / "source-amendment.json", json_bytes({**plan, "audit_sha256": approved_audit_sha256}))
        replace_json(directory / "budget.json", new_budget)
        state = infer.read(allowance_path)
        require(state["runs"][RUN] in (plan["allowance_entry_before"], plan["allowance_entry_after"]),
                "Global run reservation changed after audit")
        state["runs"][RUN] = plan["allowance_entry_after"]
        replace_json(allowance_path, state)
        replace_json(directory / "contract.json", new_contract)
        require(inventory(directory / "responses") == plan["response_files_sha256"]
                and inventory(directory / "pending") == plan["pending_files_sha256"], "Capture files changed during apply")
        preserve(archive / "applied.json", json_bytes({"audit_sha256": approved_audit_sha256, "status": "applied",
                 "contract_after_sha256": sha((directory / "contract.json").read_bytes()),
                 "budget_after_sha256": sha((directory / "budget.json").read_bytes()),
                 "response_n_preserved": 11, "network_calls": 0}))
    return {"status": "applied", "audit_sha256": approved_audit_sha256, "response_n_preserved": 11, "network_calls": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("audit", "apply"))
    parser.add_argument("--approved-audit-sha256")
    args = parser.parse_args(argv)
    if args.action == "audit":
        plan = build_plan()[0]
        result = {"audit_sha256": canonical_hash(plan), "plan": plan, "writes": 0, "network_calls": 0}
    else:
        require(bool(args.approved_audit_sha256), "Apply needs the explicitly reviewed audit digest")
        result = apply(args.approved_audit_sha256)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
