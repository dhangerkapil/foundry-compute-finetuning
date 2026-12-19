"""Run the Decision comparator on the frozen sample with resumable receipts."""
from dataclasses import asdict
import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import time

from run_cloud import DATA, EVIDENCE, LOCAL, ROOT, enabled, price_for, safe, save, verify_frozen_data
from decision_client import DecisionChat
from fsi_ft.artifacts import compress_json


def main():
    os.chdir(ROOT)
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from fsi_ft.data import read_jsonl
    from fsi_ft.evaluate import run_evaluation
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    verify_frozen_data()
    records = read_jsonl(DATA / "test.jsonl")
    if args.limit is not None:
        if not 1 <= args.limit <= len(records):
            raise ValueError("limit is outside the frozen test set")
        records = records[:args.limit]
    labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
    cache = LOCAL / "responses/decision"
    cache.mkdir(parents=True, exist_ok=True)
    raw = LOCAL / "decision-requests.jsonl"
    started = datetime.now(UTC).isoformat()
    name = "fsi-lab00-decision-b77a"
    # 50 requests/minute stays below the observed 100k-token/minute allocation
    # for these ~1,550-token choice requests. Cached calls need no new admission.
    admission = threading.Lock()
    last_started = [0.0]
    suffix = "-smoke" if args.limit else ""
    try:
        with DecisionChat(settings, labels, raw_output_path=raw,
                          credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)) as decision:
            def call(cfg, deployment, messages, **kwargs):
                contract = {"endpoint_hash": hashlib.sha256(settings.project_endpoint.encode()).hexdigest(),
                            "tenant_hash": hashlib.sha256(settings.tenant_id.encode()).hexdigest(),
                            "deployment": deployment, "version": "1", "api": decision.url.split(".com")[-1],
                            "labels": labels, "messages": messages}
                key = hashlib.sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()
                path = cache / (key + ".json")
                if path.exists():
                    return json.loads(path.read_text(encoding="utf-8"))
                with admission:
                    time.sleep(max(0, 1.2 - (time.monotonic() - last_started[0])))
                    last_started[0] = time.monotonic()
                result = decision(cfg, deployment, messages, **kwargs)
                save(path, result)
                print(json.dumps({"event": "response_saved", "key": "decision", "completed": len(list(cache.glob('*.json'))),
                                  "tokens": result.get("total_tokens")}), flush=True)
                return result
            result = run_evaluation(settings, name, records, prompt, model_id="Microsoft-Decision-1.1",
                                    model_version="1", base_model_id="Microsoft-Decision-1.1", base_model_version="1",
                                    labels=labels, dataset_type="benchmark", concurrency=4, chat_fn=call,
                                    timeout=120, max_retries=8, price=price_for("decision"))
        result["comparator_note"] = "Choice API with 77 criteria. Same inputs, labels and instruction; API differs from chat. Missing usage remains unavailable. Requests paced to50/min; admission wait excluded from request latency."
        save(EVIDENCE / ("decision" + suffix + ".json"), result, settings)
        save(EVIDENCE / "decision-evaluate.json", {"started": started, "finished": datetime.now(UTC).isoformat(),
                                                  "items": len(records), "metrics": result["metrics"],
                                                  "telemetry": result["telemetry"]}, settings)
    except Exception as exc:
        save(EVIDENCE / "decision-evaluate-error.json", {"started": started, "type": type(exc).__name__,
                                                        "message": str(exc)}, settings)
        print(json.dumps({"ok": False, "error": type(exc).__name__}), flush=True)
        return 1
    finally:
        if raw.exists():
            rows = [safe(json.loads(line), settings) for line in raw.read_text(encoding="utf-8").splitlines() if line.strip()]
            save(EVIDENCE / "decision-api-receipts.json", rows)
            compress_json(EVIDENCE / "decision-api-receipts.json", replace_existing=True)
    print(json.dumps({"ok": True, "items": len(records)}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
