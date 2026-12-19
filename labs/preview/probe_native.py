"""One token-native session admission request, immediately handed to cleanup.

This is not an RL smoke. It probes admission without sampling or training.
Keep the intent and response; never rerun an ambiguous POST.
"""
import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import secrets

from labs.lab00.run_cloud import enabled, save
from labs.preview.programmed_smoke import _check_watchdog, session_ids

ROOT = Path(__file__).resolve().parents[2]


def main():
    import httpx
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from fsi_ft.cleanup import record_resource

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--watchdog-state", type=Path, required=True)
    parser.add_argument("--training-type", choices=["DeveloperTier", "GlobalStandard"], default="DeveloperTier")
    args = parser.parse_args()
    enabled()
    _check_watchdog(args.watchdog_state, args.output)
    args.output.mkdir(parents=True, exist_ok=False)
    settings = Settings.load(ROOT / ".env")
    endpoint = settings.project_endpoint.rstrip("/")
    os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    nonce = secrets.token_hex(4)
    metadata = {"name": f"fsi-day3-native-{nonce}", "owner_task": "T11", "workshop": "fsi-ft", "run_nonce": nonce}
    payload = {"type": "training", "base_model": "openai/gpt-oss-120b", "lora_config": {"rank": 32, "alpha": 32, "seed": 42},
               "training_type": args.training_type, "user_metadata": metadata}
    intent = {"at": datetime.now(UTC).isoformat(), "status": "create_intent", "model": payload["base_model"],
              "endpoint_sha256": hashlib.sha256(endpoint.encode()).hexdigest(), "user_metadata": metadata,
              "run_nonce": nonce, "session_id": None, "text_only": False, "training_type": args.training_type,
              "purpose": "native admission only; no sampling/training",
              "reservation": "t11-preview-reservation-20261211", "estimate_usd": 1}
    save(args.output / "lifecycle.json", intent)
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=30)
    try:
        token = credential.get_token("https://ai.azure.com/.default").token
        _check_watchdog(args.watchdog_state, args.output)
        with httpx.Client(timeout=30, follow_redirects=False) as client:
            response = client.post(endpoint + "/fine_tuning/sessions", params={"api-version": "v1"}, json=payload,
                headers={"Authorization": "Bearer " + token, "Foundry-Features": "FineTuningSessions=V1Preview"})
            body = response.json() if response.content else {}
            intent.update(http_status=response.status_code, response=body,
                          response_sha256=hashlib.sha256(response.content).hexdigest())
            if response.is_success and isinstance(body.get("session_id"), str):
                intent.update(**session_ids(body["session_id"]), status="create_accepted_cleanup_required")
                save(args.output / "lifecycle.json", intent)
                record_resource(intent["resource_session_id"], "programmed_training_session", owner_task="T11",
                                registry=ROOT / "evidence/RESOURCES.md", delete_by=datetime.now(UTC).isoformat())
            else:
                intent["status"] = "rejected" if 400 <= response.status_code < 500 and response.status_code != 408 else "unknown_create_outcome"
    except Exception as exc:
        intent.update(status="unknown_create_outcome", error_type=type(exc).__name__)
        raise
    finally:
        intent["finished_at"] = datetime.now(UTC).isoformat()
        save(args.output / "lifecycle.json", intent)
        save(ROOT / f"evidence/preview/programmed/native-admission-{args.training_type.lower()}.json", intent, settings)
        credential.close()
    print(json.dumps({"status": intent["status"], "http_status": intent.get("http_status"), "session_id": intent["session_id"]}))


if __name__ == "__main__":
    main()
