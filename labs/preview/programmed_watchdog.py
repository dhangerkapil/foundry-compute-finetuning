"""Durable cleanup for one T11 session. Never creates or sweeps sessions."""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import time

from labs.lab00.run_cloud import enabled, save, stamp

ROOT = Path(__file__).resolve().parents[2]
OWNED_MODELS = {"openai/gpt-oss-120b", "Qwen/Qwen3.8-27B"}


def owned_id(intent, endpoint):
    if intent.get("endpoint_sha256") != hashlib.sha256(endpoint.rstrip("/").encode()).hexdigest():
        raise ValueError("Watchdog endpoint differs from session intent")
    if intent.get("model") not in OWNED_MODELS or not intent.get("user_metadata", {}).get("run_nonce"):
        raise ValueError("Session intent lacks model or run identity")
    sid = intent.get("resource_session_id") or intent.get("session_id")
    if not sid:
        return None
    if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,200}", sid):
        raise ValueError("Malformed owned session identifier")
    return sid if sid.startswith(("model_", "session_")) else "model_" + sid


def inspect_and_unload(settings, intent):
    """Independently inspect, then unload only the recorded owned create ID."""
    import httpx
    from azure.identity import AzureCliCredential

    endpoint = settings.project_endpoint.rstrip("/")
    sid = owned_id(intent, endpoint)
    if not sid:
        return {"status": "no_recorded_id_requires_create_reconciliation", "mutations": 0}
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=30)
    headers = {"Authorization": "Bearer " + credential.get_token("https://ai.azure.com/.default").token,
               "Foundry-Features": "FineTuningSessions=V1Preview"}
    url = endpoint + f"/fine_tuning_sessions/{sid}"
    result = {"at": stamp(), "session_id": sid, "mutations": 0, "observations": []}
    try:
        with httpx.Client(timeout=30, follow_redirects=False) as client:
            before = client.get(url, params={"api-version": "v1"}, headers=headers)
            body = before.json() if before.content else {}
            result["observations"].append({"phase": "before", "http": before.status_code, "body": body})
            if before.status_code != 200:
                result["status"] = "inspection_failed_release_unverified"
                return result
            model = body.get("model_data", {}).get("base_model", body.get("base_model"))
            if not model or model.lower() != intent["model"].lower():
                raise ValueError("Remote base model differs from owned intent; no unload")
            metadata = body.get("user_metadata")
            if metadata is not None and metadata != intent["user_metadata"]:
                raise ValueError("Remote metadata differs from owned intent; no unload")
            result["ownership_basis"] = ("exact remote model and metadata" if metadata is not None else
                                         "exact accepted-response ID bound locally to endpoint, model and run nonce; remote metadata absent")
            response = client.post(url + "/complete", params={"api-version": "v1"}, headers=headers)
            result["mutations"] = 1
            result["observations"].append({"phase": "unload", "http": response.status_code,
                                           "body": response.json() if response.content else {}})
            for _ in range(6):
                after = client.get(url, params={"api-version": "v1"}, headers=headers)
                data = after.json() if after.content else {}
                result["observations"].append({"phase": "after", "http": after.status_code, "body": data})
                if after.status_code == 200 and data.get("status") in {"succeeded", "failed"}:
                    result["status"] = "unload_requested_terminal_observed_billing_unverified"
                    return result
                time.sleep(2)
            result["status"] = "unload_requested_release_unverified"
            return result
    finally:
        credential.close()


def main():
    from fsi_ft.config import Settings

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--check-now", action="store_true")
    args = parser.parse_args()
    enabled()
    settings = Settings.load(ROOT / ".env")
    lifecycle = args.output.resolve() / "lifecycle.json"
    state = {"pid": os.getpid(), "lifecycle_path": str(lifecycle), "ready_at": stamp(),
             "status": "watching", "deadline_minutes": 15}
    receipt = args.state.with_name(args.state.stem + "-cleanup.json")
    start = time.monotonic()
    cleanup_attempts = 0
    limit_minutes = 35
    while time.monotonic() - start < limit_minutes * 60:
        state["touched_at"] = stamp()
        save(args.state, state)
        if lifecycle.exists():
            intent = json.loads(lifecycle.read_text(encoding="utf-8"))
            created = datetime.fromisoformat(intent["at"])
            minutes = min(60, int(intent.get("deadline_minutes", 15)))
            limit_minutes = max(35, minutes + 20)
            state["deadline_minutes"] = minutes
            deadline = (datetime.now(UTC) - created).total_seconds() >= minutes * 60
            try:
                enabled()
                disabled = False
            except SystemExit:
                disabled = True
            if deadline or intent.get("finished_at") or disabled or args.check_now:
                Path(str(args.output) + ".stop").write_text("Owned session cleanup requested\n", encoding="utf-8")
                cleanup_attempts += 1
                try:
                    result = inspect_and_unload(settings, intent)
                except Exception as exc:
                    result = {"status": "cleanup_error_release_unverified", "error_type": type(exc).__name__,
                              "error": str(exc), "at": stamp()}
                result["cleanup_attempt"] = cleanup_attempts
                save(receipt, result, settings)
                if (result["status"] in {"unload_requested_terminal_observed_billing_unverified",
                                         "no_recorded_id_requires_create_reconciliation"} or cleanup_attempts >= 6):
                    state.update(status="finished", cleanup_receipt=str(receipt), finished_at=stamp())
                    save(args.state, state)
                    return
        elif args.check_now:
            raise ValueError("No lifecycle receipt to inspect")
        time.sleep(5)
    state.update(status="expired_without_dispatch", finished_at=stamp())
    save(args.state, state)


if __name__ == "__main__":
    main()
