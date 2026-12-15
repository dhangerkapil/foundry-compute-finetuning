"""Archive and delete only this Lab 6 run's terminal, locally owned session."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time


def receipt_history(path: Path, session_id: str) -> list[dict]:
    """Retain prior attempts without recursively nesting their history."""
    if not path.exists():
        return []
    previous = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(previous, dict) or previous.get("session_id") != session_id:
        raise ValueError("Existing deletion receipt belongs to a different session")
    history = previous.get("history", [])
    if not isinstance(history, list) or any(not isinstance(item, dict) for item in history):
        raise ValueError("Existing deletion receipt has malformed history")
    return [*history, {key: value for key, value in previous.items() if key != "history"}]


def main():
    import httpx
    from azure.identity import AzureCliCredential
    from fsi_ft.config import Settings
    from labs.lab00.run_cloud import enabled, save, stamp
    from labs.preview.programmed_watchdog import owned_id

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    enabled()
    settings = Settings.load()
    intent = json.loads((args.run / "lifecycle.json").read_text(encoding="utf-8"))
    if intent.get("user_metadata", {}).get("owner_task") != "T96":
        raise ValueError("Only an owned Lab 6 run can be deleted")
    sid = owned_id(intent, settings.project_endpoint)
    if not sid or not intent.get("finished_at"):
        raise ValueError("Need a recorded session and finished worker before deletion")
    receipt = args.run / "deletion.json"
    result = {"at": stamp(), "session_id": sid, "scope": "one locally accepted Lab 6 session",
              "execute": args.execute, "session_absence_confirmed": False,
              "checkpoint_scope_absent": False, "history": receipt_history(receipt, sid)}
    credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=90)
    try:
        headers = {"Authorization": "Bearer " + credential.get_token("https://ai.azure.com/.default").token,
                   "Foundry-Features": "FineTuningSessions=V1Preview"}
        url = settings.project_endpoint.rstrip("/") + f"/fine_tuning_sessions/{sid}"
        with httpx.Client(timeout=30, follow_redirects=False) as client:
            before = client.get(url, params={"api-version": "v1"}, headers=headers)
            result["before_http"] = before.status_code
            if before.status_code == 404:
                checkpoints = client.get(url + "/checkpoints", params={"api-version": "v1"}, headers=headers)
                result.update(after_get_http=404, after_checkpoints_http=checkpoints.status_code)
                if checkpoints.status_code != 404:
                    result["status"] = "session_absent_checkpoint_scope_unverified"
                    raise RuntimeError(
                        "Session is absent but checkpoint scope returned HTTP "
                        f"{checkpoints.status_code}; cleanup absence is unverified"
                    )
                result.update(session_absence_confirmed=True, checkpoint_scope_absent=True,
                              status="already_absent_no_delete")
                save(receipt, result, settings)
                return
            before.raise_for_status()
            body = before.json()
            remote_model = body.get("model_data", {}).get("base_model", body.get("base_model"))
            if not remote_model or remote_model.lower() != intent["model"].lower():
                raise ValueError("Remote model does not match owned intent")
            if body.get("user_metadata") is not None and body["user_metadata"] != intent["user_metadata"]:
                raise ValueError("Remote metadata does not match owned intent")
            if body.get("status") not in {"succeeded", "failed"}:
                raise ValueError("Session is not terminal; independent watchdog must unload first")
            result["terminal_before"] = body
            checkpoints = client.get(url + "/checkpoints", params={"api-version": "v1"}, headers=headers)
            checkpoints.raise_for_status()
            result["checkpoints_before"] = checkpoints.json()
            result["intent_sha256"] = hashlib.sha256((args.run / "lifecycle.json").read_bytes()).hexdigest()
            result["status"] = "archived_ready_for_delete"
            save(receipt, result, settings)  # The archive must exist before deletion.
            if not args.execute:
                return
            response = client.delete(url, params={"api-version": "v1"}, headers=headers)
            result["delete_http"] = response.status_code
            save(receipt, result, settings)
            if response.status_code not in {200, 202, 204, 404}:
                response.raise_for_status()
            for _ in range(12):
                after = client.get(url, params={"api-version": "v1"}, headers=headers)
                cp = client.get(url + "/checkpoints", params={"api-version": "v1"}, headers=headers)
                result.update(after_get_http=after.status_code, after_checkpoints_http=cp.status_code)
                if after.status_code == 404 and cp.status_code == 404:
                    result.update(session_absence_confirmed=True, checkpoint_scope_absent=True,
                                  status="deleted_and_absence_confirmed")
                    save(receipt, result, settings)
                    return
                time.sleep(2)
            raise RuntimeError("Deletion requested but absence not confirmed; inspect before any replay")
    finally:
        credential.close()
        save(receipt, result, settings)


if __name__ == "__main__":
    main()
