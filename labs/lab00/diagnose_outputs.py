"""Re-query only run 1's invalid outputs; preserve complete service responses.

Run with an BuildCoordinator durable job. No training data or labels are sent beyond
the existing frozen classification prompt. Never use reasoning as a prediction.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import time

from azure.identity import AzureCliCredential
from fsi_ft.clients import make_client
from fsi_ft.config import Settings
from fsi_ft.data import read_jsonl
from .run_cloud import DATA, EVIDENCE, LOCAL, OPTIONS, enabled, save, stamp, verify_frozen_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", choices=["original", "low", "schema", "none"], default="original")
    args = parser.parse_args()
    enabled()
    verify_frozen_data()
    settings = Settings.load()
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    original = json.loads((EVIDENCE / "tuned.json").read_text(encoding="utf-8"))
    labels = json.loads((DATA / "labels.json").read_text(encoding="utf-8"))
    invalid = {r["id"] for r in original["rows"] if r["prediction"] not in labels}
    assert len(invalid) == 44, "Expected the 44 original invalid outputs"
    rows = [r for r in read_jsonl(DATA / "test.jsonl") if r["id"] in invalid]
    prompt = (DATA / "prompt.txt").read_text(encoding="utf-8")
    deployment = "fsi-lab00-tuned-b77a"
    options = dict(OPTIONS)
    if args.settings in {"low", "none"}:
        options["reasoning_effort"] = args.settings
    elif args.settings == "schema":
        options["response_format"] = {"type": "json_schema", "json_schema": {
            "name": "banking_intent", "strict": True, "schema": {
                "type": "object", "properties": {"label": {"type": "string", "enum": labels}},
                "required": ["label"], "additionalProperties": False}}}
    client = make_client(settings, timeout=120, max_retries=2,
                         credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120))
    target = EVIDENCE / "diagnosis"
    target.mkdir(exist_ok=True)

    def capture(row):
        messages = [{"role": "system", "content": prompt}, {"role": "user", "content": row["input"]}]
        contract = {"deployment": deployment, "messages": messages, "options": options}
        digest = hashlib.sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()
        path = LOCAL / "diagnosis" / (digest + ".json")
        if path.exists():
            envelope = json.loads(path.read_text(encoding="utf-8"))
            assert envelope["contract"] == contract
        else:
            start = time.perf_counter()
            response = client.chat.completions.create(model=deployment, messages=messages, **options)
            envelope = {"record_id": row["id"], "captured_at": stamp(), "contract": contract,
                        "latency_seconds": time.perf_counter() - start,
                        "request_id": getattr(response, "_request_id", None),
                        "raw_response": response.model_dump(mode="json")}
            save(path, envelope)
        print(json.dumps({"captured": row["id"]}), flush=True)
        return envelope

    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            responses = list(pool.map(capture, rows))
    finally:
        client.close()
    save(target / (args.settings + "-settings-responses.json"), {
        "purpose": "Diagnostic re-query, not reconstruction of missing run 1 responses",
        "created_at": stamp(), "original_invalid_count": len(invalid),
        "options": options, "responses": responses,
    }, settings)
    print(json.dumps({"status": "complete", "items": len(responses)}), flush=True)


if __name__ == "__main__":
    main()
