"""Lab 5 build demo: serve a gpt-oss-120b LoRA checkpoint on Managed Compute, then delete it.

The target deployment is created in the portal adapter flow (Build > Models > Models >
adapter > Deploy > Create lora-enabled target deployment), as Learn describes. Two
durable modes then run outside the creating session:

    guard  fixes delete-by at the target's creation time + 1 hour, then deletes every
           adapter deployment on the target and the target, and confirms absence.
    run    waits for the target, attaches the adapter by REST, calls the base and the
           adapter once each with the same prompt, then deletes adapter and target.

Both modes are mutating maintainer helpers; the notebook and check scripts are not.
A failed GET, token refresh or receipt write never ends enforcement: the guard keeps
polling, retries cleanup for CLEANUP_WINDOW after delete-by, and exits non-zero with
a visible state if cleanup is still unconfirmed. A restarted guard takes an
unfinished guard receipt's delete-by before any read, so a retry never moves the
deadline later and read errors at startup cannot skip it. Receipt and log output is
best-effort: a full disk or a closed pipe never stops deletion. Give the guard job a
timeout above 1 hour + CLEANUP_WINDOW. Before a new demo, the last guard receipt must
show a finished state, or the new guard enforces the old deadline.

The adapter is a 10-step partial RFT checkpoint from a cancelled pilot job, used only
to show adapter serving. No quality claim is made from these two calls.

Sources checked 2026-12-11:
https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute
https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
TARGET = "fsi-lab05-lora-41a1"
ADAPTER = "fsi-lab05-rftckpt-41a1"
SOURCE_MODEL = ("model_381d4bf8-10", "1")
MANAGED_API = "2026-11-01"
ADAPTER_API = "2026-09-15-preview"
LIFETIME = timedelta(hours=1)
CLEANUP_WINDOW = timedelta(hours=2)  # guard keeps retrying cleanup this long after delete-by
RUN_CLEANUP_WINDOW = timedelta(minutes=10)  # then the guard takes over
POLL_SECONDS = RETRY_SECONDS = 60
# 2 x H100_80GB at the Global rate dated 2026-12-10 (serving_costs.GPU_RATES, evidence/lab00/research.md)
GPUS, RATE = 2, 7.91
PROMPT = ("A cardholder says a restaurant charged them twice for the same meal. "
          "Which card dispute category fits best? Answer in one short sentence.")
EVIDENCE = ROOT / "evidence/lab05/lora-demo"
TERMINAL_OK = {"Succeeded"}
TERMINAL_BAD = {"Failed", "Canceled", "Cancelled"}
UNFINISHED_GUARD = {"armed", "poll_error", "deleting_at_delete_by", "cleanup_retrying"}
FAILED_STATES = {"target_unknown", "cleanup_failed"}


def now() -> datetime:
    return datetime.now(UTC)


def stamp(value: datetime | None = None) -> str:
    return (value or now()).isoformat(timespec="seconds")


def delete_by(created: datetime) -> datetime:
    return created + LIFETIME


def max_cost(hours: float) -> float:
    return round(GPUS * RATE * hours, 2)


def created_at(resource: dict, fallback: datetime) -> datetime:
    """The service's creation time when reported, else when the guard first saw it."""
    try:
        raw = (resource.get("systemData") or {}).get("createdAt")
        return min(datetime.fromisoformat(raw.replace("Z", "+00:00")), fallback) if raw else fallback
    except (ValueError, TypeError, AttributeError):
        return fallback


class Arm:
    """GET, PUT and DELETE on this demo's two named deployments only."""

    def __init__(self, settings: Any):
        import httpx
        from azure.identity import AzureCliCredential
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
        self.settings = settings
        self.credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)
        self.client = httpx.Client(timeout=60)
        account = f"https://management.azure.com{settings.account_resource_id}"
        self.target_url = f"{account}/managedComputeDeployments/{TARGET}?api-version={MANAGED_API}"
        self.adapter_url = f"{account}/adapterDeployments/{ADAPTER}?api-version={ADAPTER_API}"
        self.adapter_list = (f"{account}/adapterDeployments?api-version={ADAPTER_API}"
                             f"&$filter=properties%2FtargetDeploymentName%20eq%20%27{TARGET}%27")
        self.adapter_base = f"{account}/adapterDeployments/"

    def call(self, method: str, url: str, body: dict | None = None) -> tuple[int, dict]:
        # Only this target, and adapter deployments in this account (list pages included).
        allowed = url == self.target_url or url.startswith(self.adapter_base.rstrip("/") + "?")             or url.startswith(self.adapter_base)
        if not allowed:
            raise ValueError("request left this demo's deployments")
        token = self.credential.get_token("https://management.azure.com/.default").token
        response = self.client.request(method, url, json=body, headers={"Authorization": f"Bearer {token}"})
        try:
            payload = response.json() if response.content else {}
        except ValueError:
            payload = {"text": response.text[:500]}
        return response.status_code, payload if isinstance(payload, dict) else {"value": payload}

    def get(self, url: str) -> dict | None:
        status, body = self.call("GET", url)
        if status == 404:
            return None
        if status != 200:
            raise RuntimeError(f"GET {status}: {json.dumps(body)[:300]}")
        return body

    def delete_and_confirm(self, url: str, timeout: float = 1800) -> dict:
        start, status, body = now(), *self.call("DELETE", url)
        if status not in (200, 202, 204, 404):
            raise RuntimeError(f"DELETE {status}: {json.dumps(body)[:300]}")
        deadline = time.monotonic() + timeout
        while self.get(url) is not None:
            if time.monotonic() > deadline:
                raise RuntimeError("deletion not confirmed in time")
            time.sleep(15)
        return {"delete_status": status, "requested_at": stamp(start), "confirmed_absent_at": stamp()}

    def adapters_on_target(self) -> list[str]:
        names, url = [], self.adapter_list
        while url:
            status, body = self.call("GET", url)
            if status == 404:
                return names
            if status != 200:
                raise RuntimeError(f"adapter list {status}")
            names += [x["name"] for x in body.get("value", []) if isinstance(x, dict) and x.get("name")]
            url = body.get("nextLink")
            if url and not url.startswith(self.adapter_base.rstrip("/")):
                raise ValueError("adapter list nextLink left the account")
        return names

    def cleanup(self) -> dict:
        """Adapters first, then the target, as Learn requires."""
        result: dict[str, Any] = {"adapters": {}}
        for name in self.adapters_on_target():
            url = f"{self.adapter_base}{name}?api-version={ADAPTER_API}"
            result["adapters"][name] = self.delete_and_confirm(url)
        if self.get(self.adapter_url) is not None:
            result["adapters"][ADAPTER] = self.delete_and_confirm(self.adapter_url)
        result["target"] = self.delete_and_confirm(self.target_url)
        return result


def save(name: str, value: dict, settings: Any) -> None:
    sys.path.insert(0, str(ROOT / "labs/lab00"))
    from managed_base import sanitized, write_receipt
    write_receipt(EVIDENCE / name, sanitized(value, settings))


def describe(exc: BaseException, limit: int = 300) -> str:
    try:
        return f"{type(exc).__name__}: {str(exc)[:limit]}"
    except Exception:
        return type(exc).__name__


def say(text: str, stream: Any = None) -> None:
    """Best-effort output: a full disk or a closed pipe must not stop deletion."""
    try:
        print(text, file=stream or sys.stderr)
    except Exception:
        pass


def record(name: str, receipt: dict, settings: Any) -> None:
    """Save a receipt. A failed write is noted on the receipt and never stops deletion."""
    try:
        save(name, receipt, settings)
    except Exception as exc:
        errors = receipt.setdefault("receipt_errors", [])
        errors.append(f"{stamp()} {describe(exc, 200)}")
        del errors[:-5]
        say(f"receipt {name} not written: {describe(exc)}")


def note_error(receipt: dict, exc: BaseException) -> None:
    receipt["transient_errors"] = receipt.get("transient_errors", 0) + 1
    receipt["last_error"] = f"{stamp()} {describe(exc)}"


def prior_guard() -> tuple[dict, datetime] | None:
    """An unfinished guard receipt for this target and its delete-by, if one exists."""
    try:
        prior = json.loads((EVIDENCE / "guard.json").read_text(encoding="utf-8"))
        if prior.get("state") in UNFINISHED_GUARD and (prior.get("target") or {}).get("name") == TARGET:
            limit = datetime.fromisoformat(prior["delete_by"])
            return prior, limit if limit.tzinfo else limit.replace(tzinfo=UTC)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


def retry_cleanup(arm: Arm, receipt: dict, give_up: datetime, write: Any) -> bool:
    """Retry cleanup through transient failures until absence is confirmed or give_up passes."""
    while True:
        receipt["cleanup_attempts"] = receipt.get("cleanup_attempts", 0) + 1
        try:
            receipt["cleanup"] = arm.cleanup()
            return True
        except Exception as exc:
            note_error(receipt, exc)
            write()
        if now() >= give_up:
            return False
        time.sleep(RETRY_SECONDS)


def summary(resource: dict | None) -> dict | None:
    if resource is None:
        return None
    props, system = (x if isinstance(x, dict) else {} for x in (resource.get("properties"),
                                                                resource.get("systemData")))
    return {"name": resource.get("name"), "sku": resource.get("sku"),
            "provisioningState": props.get("provisioningState"),
            **{k: props.get(k) for k in ("model", "deploymentTemplate", "acceleratorType", "sourceModelId",
                                         "targetDeploymentName") if k in props},
            "createdAt": system.get("createdAt")}


def guard(arm: Arm, settings: Any, wait_for_target: float = 1800) -> dict:
    receipt: dict[str, Any] = {"mode": "guard", "state": "waiting_for_target"}
    write = lambda: record("guard.json", receipt, settings)  # noqa: E731
    # A restart takes the unfinished receipt's deadline before any read, so read
    # errors at startup cannot skip a delete-by that is already fixed.
    prior = prior_guard()
    if prior is not None:
        old, limit = prior
        receipt.update(target=old["target"], created_at=old.get("created_at"), resumed_at=stamp())
    else:
        deadline = time.monotonic() + wait_for_target
        while True:
            try:
                target, failed = arm.get(arm.target_url), False
            except Exception as exc:
                target, failed = None, True
                note_error(receipt, exc)
            if target is not None:
                break
            if time.monotonic() > deadline:
                # After a read error the target may exist: fail visibly rather than report it absent.
                receipt.update(state="target_unknown" if failed else "target_never_appeared",
                               checked_until=stamp())
                write()
                return receipt
            time.sleep(20)
        created = created_at(target, now())
        limit = delete_by(created)
        receipt.update(target=summary(target), created_at=stamp(created))
    receipt.update(delete_by=stamp(limit), max_usd=max_cost(LIFETIME.total_seconds() / 3600), state="armed")
    write()
    while now() < limit:
        try:
            if arm.get(arm.target_url) is None and arm.get(arm.adapter_url) is None:
                receipt.update(state="already_absent", checked_at=stamp())
                write()
                return receipt
            receipt["state"] = "armed"
        except Exception as exc:
            note_error(receipt, exc)
            receipt["state"] = "poll_error"
            write()
        time.sleep(min(POLL_SECONDS, max(1, (limit - now()).total_seconds())))
    receipt.update(state="deleting_at_delete_by", deleting_at=stamp())
    write()
    receipt["state"] = "cleanup_retrying"
    deleted = retry_cleanup(arm, receipt, limit + CLEANUP_WINDOW, write)
    receipt.update(state="deleted_by_guard" if deleted else "cleanup_failed", finished_at=stamp())
    write()
    return receipt


def wait_state(arm: Arm, url: str, until: datetime) -> dict:
    while now() < until:
        resource = arm.get(url)
        state = ((resource or {}).get("properties") or {}).get("provisioningState")
        if state in TERMINAL_OK:
            return resource
        if state in TERMINAL_BAD:
            raise RuntimeError(f"provisioning ended {state}")
        time.sleep(30)
    raise TimeoutError("not ready before the delete-by margin")


def chat(settings: Any, model: str) -> dict:
    from azure.identity import AzureCliCredential, get_bearer_token_provider
    from openai import OpenAI
    token = get_bearer_token_provider(AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=60),
                                      "https://ai.azure.com/.default")
    client = OpenAI(base_url=settings.openai_endpoint.rstrip("/") + "/openai/v1/", api_key=token,
                    timeout=180, max_retries=0)
    started = time.monotonic()
    try:
        response = client.chat.completions.create(model=model, messages=[{"role": "user", "content": PROMPT}],
                                                  max_tokens=600)
    except Exception as exc:
        return {"model_requested": model, "ok": False, "error": f"{type(exc).__name__}: {str(exc)[:300]}",
                "seconds": round(time.monotonic() - started, 2)}
    body = response.model_dump(warnings=False)
    choice = (body.get("choices") or [{}])[0]
    return {"model_requested": model, "ok": True, "model_returned": body.get("model"),
            "content": (choice.get("message") or {}).get("content"), "finish_reason": choice.get("finish_reason"),
            "usage": body.get("usage"), "seconds": round(time.monotonic() - started, 2)}


def run(arm: Arm, settings: Any, wait_for_target: float = 1800) -> dict:
    receipt: dict[str, Any] = {"mode": "run", "started_at": stamp(), "prompt": PROMPT,
                               "adapter_source": f"{SOURCE_MODEL[0]} version {SOURCE_MODEL[1]}",
                               "label": "10-step partial RFT checkpoint from a cancelled pilot job, "
                                        "used only to show adapter serving; no quality claim"}
    try:
        deadline = time.monotonic() + wait_for_target
        while (target := arm.get(arm.target_url)) is None:
            if time.monotonic() > deadline:
                receipt["state"] = "target_never_appeared"
                return receipt
            time.sleep(20)
        limit = delete_by(created_at(target, now())) - timedelta(minutes=8)
        receipt["target_ready"] = summary(wait_state(arm, arm.target_url, limit))
        receipt["target_ready_at"] = stamp()
        account, project = settings.account_name, settings.project_name
        body = {"properties": {"sourceModelId": f"azureai://accounts/{account}/projects/{project}/models/"
                                                f"{SOURCE_MODEL[0]}/versions/{SOURCE_MODEL[1]}",
                               "targetDeploymentName": TARGET}}
        status, created = arm.call("PUT", arm.adapter_url, body)
        receipt["adapter_put"] = {"status": status, "at": stamp(), "error": created.get("error")}
        if status not in (200, 201, 202):
            raise RuntimeError(f"adapter PUT {status}")
        receipt["adapter_ready"] = summary(wait_state(arm, arm.adapter_url, limit))
        receipt["adapter_ready_at"] = stamp()
        receipt["calls"] = {"base": chat(settings, TARGET), "adapter": chat(settings, ADAPTER)}
        receipt["state"] = "called"
    except Exception as exc:
        receipt["error"] = describe(exc, 400)
        receipt["state"] = "failed_before_calls" if "calls" not in receipt else receipt.get("state")
    finally:
        write = lambda: record("lifecycle.json", receipt, settings)  # noqa: E731
        write()
        # If this window passes unconfirmed, the guard job still enforces delete-by.
        deleted = retry_cleanup(arm, receipt, now() + RUN_CLEANUP_WINDOW, write)
        receipt["cleanup_state"] = "deleted" if deleted else f"cleanup_failed: {receipt.get('last_error')}"
        receipt["finished_at"] = stamp()
        write()
    return receipt


def exit_code(receipt: dict) -> int:
    """Non-zero when deletion is unconfirmed, so the durable job shows the failure."""
    if receipt.get("state") in FAILED_STATES:
        return 1
    return 1 if receipt.get("mode") == "run" and receipt.get("cleanup_state") != "deleted" else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=["guard", "run", "cleanup"])
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "harness"))
    from fsi_ft.config import Settings
    settings = Settings.load(ROOT / ".env")
    arm = Arm(settings)
    if args.mode == "guard":
        receipt = guard(arm, settings)
        say(json.dumps(receipt, default=str)[:2000], sys.stdout)
    elif args.mode == "run":
        receipt = run(arm, settings)
        say(json.dumps(receipt, default=str)[:4000], sys.stdout)
    else:
        receipt = {"mode": "cleanup", "at": stamp(), "cleanup": arm.cleanup()}
        record("cleanup.json", receipt, settings)
        say(json.dumps(receipt, default=str)[:2000], sys.stdout)
    sys.exit(exit_code(receipt))


if __name__ == "__main__":
    main()
