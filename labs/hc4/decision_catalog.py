"""Q110 additive Decision reference proof; optional GET-only catalog check.

This script never creates a deployment or dispatches inference. It writes only
fresh files under the repository's ignored outputs directory.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "harness"))
from labs.hc4 import decision_reference, r0


def run(out: Path, check_live_catalog: bool = False) -> dict:
    out = out.resolve()
    if not out.is_relative_to(ROOT / "outputs") or out.exists():
        raise ValueError("Choose a fresh directory inside repository outputs")
    proof = decision_reference.verify_reference()
    proposed_path = ROOT / "evidence/v2/hc4/decision-reference-proposed.json.gz"
    proposed = json.loads(gzip.decompress(proposed_path.read_bytes()))
    if proposed["receipt_sha256"] != r0.canonical_hash({
            k: v for k, v in proposed.items() if k != "receipt_sha256"}):
        raise ValueError("Existing proposed receipt integrity failed")
    stable = lambda value: {k: v for k, v in value.items()
                            if k not in {"verified_at", "receipt_sha256"}}
    if stable(proof) != stable(proposed):
        raise ValueError("Reproduced proof differs from the preserved proposed proof")
    out.mkdir(parents=True)
    r0.freeze(out / "binding-regrade.json", proof)
    name = proof["historical_metadata"]["model_id"]
    version = proof["historical_metadata"]["model_version"]
    receipt = {
        "schema_version": 1, "task": "T90", "decision": "Q110",
        "status": "binding_regraded_catalog_pending", "checked_at": r0.stamp(),
        "historical_label": "HISTORICAL comparator, captured 10 Dec 2026, Choice API",
        "model_id": name, "model_version": version,
        "proposed_path": proposed_path.relative_to(ROOT).as_posix(),
        "proposed_file_sha256": r0.sha(proposed_path),
        "proposed_receipt_sha256": proposed["receipt_sha256"],
        "regrade_path": (out / "binding-regrade.json").relative_to(ROOT).as_posix(),
        "regrade_file_sha256": r0.sha(out / "binding-regrade.json"),
        "regrade_receipt_sha256": proof["receipt_sha256"],
        "historical_source_sha256": proof["historical_source_sha256"],
        "current_development_binding": proof["current_development_binding"],
        "reproduced_proposed_proof": True,
        "n": proof["independently_regraded_metrics"]["n"],
        "accuracy": proof["independently_regraded_metrics"]["accuracy"],
        "correct": sum(x["correct"] for x in proof["scored_row_provenance"]),
        "invalid_label_rate": proof["independently_regraded_metrics"]["invalid_label_rate"],
        "raw_provenance": proof["raw_provenance"],
        "historical_created_at": proof["historical_metadata"]["created_at"],
        "historical_inference_options": proof["historical_metadata"]["inference_options"],
        "target_settings_for_contrast": r0.SETTINGS,
        "api_difference": "Choice API /providers/microsoft/v1/systemone versus target Chat Completions; Choice API uses structured state, instructions and 77 choice criteria, not target chat messages",
        "telemetry_limitation": "Latency and cost are from 10 Dec 2026, are not same-day and are not comparable for G5",
        "scope": "Descriptive Banking77 comparator only; no gate, training, prompt-selection or paired-gain claim",
        "new_model_calls": 0, "resource_mutations": False,
        "gate_authorization": False, "training_authorization": False,
        "paired_gain_claim": False,
        "script_sha256": r0.sha(Path(__file__)),
    }
    if check_live_catalog:
        if not r0.enabled():
            raise RuntimeError("AgentBus is disabled")
        if not os.environ.get("AZURE_CONFIG_DIR"):
            raise RuntimeError("Mapped owner Azure CLI environment was not inherited")
        from azure.identity import AzureCliCredential
        from azure.mgmt.cognitiveservices import CognitiveServicesManagementClient
        from fsi_ft.config import Settings
        settings = Settings.load(ROOT / ".env")
        credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=90)
        rows, scanned = [], 0
        started = r0.stamp()
        with CognitiveServicesManagementClient(
                credential, settings.subscription_id, retry_total=0,
                connection_timeout=30, read_timeout=90) as client:
            for model in client.accounts.list_models(settings.resource_group, settings.account_name):
                scanned += 1
                value = model.as_dict()
                item = value.get("model") or value
                if str(item.get("name", "")).casefold() == name.casefold():
                    rows.append(value)
        raw = {"started_at": started, "finished_at": r0.stamp(),
               "scanned_models": scanned, "matching_models": rows}
        r0.freeze(out / "catalog-raw.json", raw)
        versions = sorted({str((item.get("model") or item).get("version")) for item in rows})
        same = version in versions
        receipt["catalog"] = {
            "started_at": started, "finished_at": raw["finished_at"],
            "method": "GET", "operation": "CognitiveServicesManagementClient.accounts.list_models",
            "account_sha256": r0.canonical_hash(settings.account_resource_id.lower()),
            "location": settings.location, "scanned_models": scanned,
            "observed_versions": versions, "same_version_listed": same,
            "raw_path": (out / "catalog-raw.json").relative_to(ROOT).as_posix(),
            "raw_file_sha256": r0.sha(out / "catalog-raw.json"),
            "limitation": "Catalog listing confirms the same offered version; it does not establish live deployment readiness or immutable weights",
        }
        receipt["status"] = "binding_and_catalog_verified" if same else "fresh_registered_capture_required"
    receipt["receipt_sha256"] = r0.canonical_hash(receipt)
    r0.freeze(out / "summary.json", receipt)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--check-live-catalog", action="store_true")
    args = parser.parse_args()
    result = run(args.out, args.check_live_catalog)
    print(json.dumps({k: result[k] for k in ("status", "model_id", "model_version", "n", "correct", "accuracy", "invalid_label_rate", "new_model_calls", "resource_mutations")}, indent=2))
    if args.check_live_catalog and result["status"] != "binding_and_catalog_verified":
        raise SystemExit(2)
