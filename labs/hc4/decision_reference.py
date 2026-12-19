"""Verify a proposed historical Banking77 Decision reference without model calls.

This is dated descriptive evidence from 10 December 2026, not a new HC4 run,
current deployment-availability evidence, a gate result or a paired gain.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path

from labs.hc4 import r0
from fsi_ft.evaluate import classification_metrics, summarize_telemetry

ROOT = r0.ROOT
HISTORICAL_SHA256 = {
    "evidence/lab00/decision.json":"d5238ec9ead94289ebf9364a2b24e55d1d58aa7515114c042433d763316d7c73",
    "evidence/lab00/decision-api-receipts.json.gz":"250923a35c6ad552f10fd615ad29f6f546804ad6add8186ba606fe2fdd74ad4b",
    "evidence/lab00/decision-comparator.md":"f102d75d4ec3f1412efa61ca62ae924765a04ca88dd8caa63bd44bbd8b305faa",
}
SCOPE = ("Proposed historical descriptive reference for Banking77 only. No current availability claim, "
         "new model calls, gate authorization, paired improvement claim, training admission or promotion.")


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _bytes_sha(value):
    return hashlib.sha256(value).hexdigest()


def _timestamp(value):
    result = datetime.fromisoformat(value.replace("Z","+00:00"))
    if result.tzinfo is None:
        raise ValueError("Historical evidence requires timezone-aware dates")
    return result


def _unique_ids(rows, label):
    ids = [row.get("id") for row in rows]
    if len(rows) != 300 or any(not isinstance(value,str) or not value for value in ids) or len(set(ids)) != len(ids):
        raise ValueError(label + " must contain exactly 300 distinct case IDs")


def _usage(response):
    usage = response.get("usage") or {}
    result = {}
    for key,alternatives in {"prompt_tokens":("input_tokens","prompt_tokens"),
                             "completion_tokens":("output_tokens","completion_tokens"),
                             "total_tokens":("total_tokens",)}.items():
        present = [usage[name] for name in alternatives if name in usage]
        if any(type(value) is not int or value < 0 for value in present) or len(set(present)) > 1:
            raise ValueError("Raw Decision usage is invalid or contradictory")
        result[key] = present[0] if present else None
    if result["prompt_tokens"] is not None and result["completion_tokens"] is not None:
        measured_sum = result["prompt_tokens"] + result["completion_tokens"]
        if result["total_tokens"] is not None and result["total_tokens"] != measured_sum:
            raise ValueError("Raw Decision usage total disagrees")
        result["total_tokens"] = measured_sum
    return result


def verify_reference(*, root=ROOT):
    """Bind the untouched historical run to today's identical frozen development set."""
    root = Path(root)
    historical = {path:_bytes_sha((root / path).read_bytes()) for path in HISTORICAL_SHA256}
    if historical != HISTORICAL_SHA256:
        raise ValueError("Frozen historical Decision evidence changed")
    evaluation = _read(root / "evidence/lab00/decision.json")
    rows = evaluation["rows"]
    contract_path = r0.contract_path("banking77")
    contract = _read(root / contract_path)
    entry = contract["splits"]["development"]
    data_path = "data/lab00/test.jsonl"
    if entry.get("path") != data_path or entry.get("rows") != 300 or entry.get("sha256") != r0.sha(root / data_path):
        raise ValueError("Current HC4 development file is not its frozen Banking77 contract")
    records = r0.read_lines(root / data_path)
    _unique_ids(records,"Current development data")
    _unique_ids(rows,"Historical Decision rows")
    fields = ("id","input","gold","source_id")
    current = [{key:record[key] for key in fields} for record in records]
    recorded = [{key:row[key] for key in fields} for row in rows]
    if current != recorded or r0.canonical_hash(current) != evaluation["test_set_sha256"]:
        raise ValueError("Historical and current ordered IDs, inputs, gold or source IDs differ")
    labels = _read(root / "data/lab00/labels.json")
    prompt = (root / "data/lab00/prompt.txt").read_text(encoding="utf-8")
    if (labels != evaluation["labels"] or len(labels) != 77 or len(set(labels)) != 77
            or prompt != evaluation["prompt"] or r0.canonical_hash(prompt) != evaluation["prompt_sha256"]):
        raise ValueError("Historical and current label space or instruction differ")
    if (evaluation.get("model_id") != "Microsoft-Decision-1.1" or evaluation.get("model_version") != "1"
            or evaluation.get("base_model_id") != evaluation["model_id"]
            or evaluation.get("base_model_version") != evaluation["model_version"]
            or evaluation.get("kind") != "classification" or evaluation.get("dataset_type") != "benchmark"
            or evaluation.get("inference_options") != {} or evaluation.get("abstention") is not None):
        raise ValueError("Unexpected historical Decision model or scoring settings")
    created_at = _timestamp(evaluation["created_at"])
    decompressed = gzip.decompress((root / "evidence/lab00/decision-api-receipts.json.gz").read_bytes())
    raw = json.loads(decompressed)
    successful = {}
    for index,receipt in enumerate(raw):
        # Match DecisionChat._record's historical serialization, including spaces.
        request_hash = _bytes_sha(json.dumps(receipt["request"],sort_keys=True,ensure_ascii=False).encode())
        if (request_hash != receipt["request_sha256"] or receipt.get("api_path") != "/providers/microsoft/v1/systemone"
                or _timestamp(receipt["recorded_at"]) > created_at):
            raise ValueError("Raw historical request hash, route or date is invalid")
        if receipt["status_code"] == 200:
            request_id = receipt.get("request_id")
            if not isinstance(request_id,str) or not request_id or request_id in successful:
                raise ValueError("Missing or duplicate successful raw request ID")
            successful[request_id] = (index,receipt)
    row_provenance, used_request_ids = [], set()
    for row in rows:
        request_id = row.get("request_id")
        if request_id not in successful or request_id in used_request_ids:
            raise ValueError("Missing or reused raw response for a scored Decision case")
        used_request_ids.add(request_id)
        index,receipt = successful[request_id]
        expected_request = {"model":evaluation["deployment"],"state":row["input"],
            "questions":{"intent":{"type":"choice","instructions":prompt,
                "criteria":{label:label.replace("_"," ") for label in labels}}}}
        response = receipt["response"]
        if (receipt["request"] != expected_request or receipt.get("error") is not None
                or response.get("model","").casefold() != evaluation["model_id"].casefold()
                or response.get("answers",{}).get("intent",{}).get("choice") != row["prediction"]
                or any(row.get(key) != value for key,value in _usage(response).items())):
            raise ValueError("Scored row differs from its raw request, choice or measured usage")
        row_provenance.append({"case_id":row["id"],"input_sha256":r0.canonical_hash(row["input"]),
            "gold":row["gold"],"prediction":row["prediction"],"correct":row["gold"] == row["prediction"],
            "request_id":request_id,"raw_receipt_index":index,"raw_receipt_sha256":r0.canonical_hash(receipt)})
    metrics = classification_metrics([row["gold"] for row in rows],[row["prediction"] for row in rows],labels)
    if metrics != evaluation["metrics"]:
        raise ValueError("Independent historical regrading differs from recorded metrics")
    telemetry = summarize_telemetry(rows,evaluation["telemetry"]["cost"]["rate_card"])
    if telemetry != evaluation["telemetry"]:
        raise ValueError("Independent historical telemetry differs from recorded telemetry")
    raw_status_counts = dict(sorted(Counter(str(receipt["status_code"]) for receipt in raw).items()))
    if len(raw) != 322 or raw_status_counts != {"200":302,"429":20} or len(successful) - len(used_request_ids) != 2:
        raise ValueError("Historical raw request accounting changed")
    current_files = (data_path,"data/lab00/prompt.txt","data/lab00/labels.json",contract_path)
    report = {"schema_version":1,"task":"T90","stage":"historical-decision-reference", "status":"proposed",
        "acceptance":"Pending lead disposition of Q110; this verifier does not accept the proposal",
        "scope":SCOPE,"verified_at":r0.stamp(),"new_model_calls":0,"resource_mutations":False,
        "gate_authorization":False,"promotion_authorized":False,"paired_gain_claim":False,
        "historical_source_sha256":historical,
        "historical_metadata":{key:value for key,value in evaluation.items() if key not in {"rows","metrics","telemetry"}},
        "historical_comparator_note":(root / "evidence/lab00/decision-comparator.md").read_text(encoding="utf-8"),
        "current_development_binding":{"pack":"banking77","split":"development","rows":300,
            "ordered_id_input_gold_source_id_match":True,"files_sha256":{path:r0.sha(root / path) for path in current_files},
            "test_set_sha256":r0.canonical_hash(current),"prompt_sha256":r0.canonical_hash(prompt),
            "ordered_labels_sha256":r0.canonical_hash(labels)},
        "independently_regraded_metrics":metrics,"verified_historical_telemetry":telemetry,
        "telemetry_limitation":"Dated scored telemetry and retail estimate, not current latency, throughput, current price or an invoice",
        "raw_provenance":{"path":"evidence/lab00/decision-api-receipts.json.gz",
            "compressed_sha256":historical["evidence/lab00/decision-api-receipts.json.gz"],
            "decompressed_sha256":_bytes_sha(decompressed),"decompressed_bytes":len(decompressed),
            "receipts":len(raw),"status_counts":raw_status_counts,"matched_scored_responses":len(used_request_ids),
            "unscored_successful_responses":2,"unscored_note":"Two early smoke responses were excluded after local parser failures; retained in historical API history",
            "request_hash_rule":"SHA256 of json.dumps(request, sort_keys=True, ensure_ascii=False).encode(); default separators retained",
            "earliest_recorded_at":min(receipt["recorded_at"] for receipt in raw),
            "latest_recorded_at":max(receipt["recorded_at"] for receipt in raw)},
        "scored_row_provenance":row_provenance,
        "verifier_source_sha256":{path:r0.sha(ROOT / path) for path in
            ("labs/hc4/decision_reference.py","labs/hc4/r0.py","labs/lab00/decision_client.py","harness/fsi_ft/evaluate.py")}}
    report["receipt_sha256"] = r0.canonical_hash(report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to((ROOT / "outputs").resolve()):
        raise ValueError("Write proposed receipts only under ignored outputs")
    report = verify_reference()
    r0.freeze(out,report)
    print(json.dumps({"status":report["status"],"historical_created_at":report["historical_metadata"]["created_at"],
        "n":report["independently_regraded_metrics"]["n"],"accuracy":report["independently_regraded_metrics"]["accuracy"],
        "scope":SCOPE},indent=2))


if __name__ == "__main__":
    main()
