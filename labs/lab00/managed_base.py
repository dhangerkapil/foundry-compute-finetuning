"""Bounded gpt-oss-20b Managed Compute baseline. Run through an BuildCoordinator job.

The ``run`` command creates or resumes exactly one owned deployment, records its
receipt before polling, then deletes it at its original two-hour deadline. The
durable job must remain running while inference runs in another job. ``status``
is read-only; ``delete`` performs early cleanup. No training job is submitted.

Sources checked 2026-12-10:
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed
https://ai.azure.com/catalog/models/openai--gpt-oss-20b
See evidence/lab00/research.md for live quota, rates and lineage limitations.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import traceback
from typing import Any
from urllib.parse import urlsplit
import uuid

import httpx
from azure.core.exceptions import ClientAuthenticationError
from azure.identity import AzureCliCredential, get_bearer_token_provider
from fsi_ft.config import Settings
from fsi_ft.cleanup import record_resource

ROOT = Path(__file__).resolve().parents[2]
API_VERSION = "2026-11-01"
NAME = "fsi-lab00-base-mc77"
OWNER_TASK = "T3"
PUBLIC_RECEIPT = None
MODEL = "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10"
TEMPLATE_PREFIX = "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/"
TEMPLATE = TEMPLATE_PREFIX + "labels/latest"
MAX_ACCELERATORS = 8
MAX_LIFETIME_SECONDS = 7200
RATE_PER_GPU_HOUR = 3.95
RESOURCE_TYPE = "managed_compute_deployment"
CLOSED_STATUSES = {"deleted", "already_absent"}
DELETION_STATUSES = {"deletion_requested", "deleting", "cleanup_unconfirmed"}


def utcnow() -> datetime:
    return datetime.now(UTC)


def enabled() -> bool:
    try:
        (ROOT / ".agents/coord").stat()
    except FileNotFoundError:
        return True
    cli = Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator/bin/coordinator.cmd"
    command = str(cli) if cli.is_file() else shutil.which("coordinator")
    if not command:
        raise RuntimeError("BuildCoordinator is required for this repository's live runner")
    return subprocess.run([command, "is-enabled", str(ROOT)], capture_output=True, timeout=30).returncode == 0


def deployment_body(template: str = TEMPLATE) -> dict:
    if not re.fullmatch(re.escape(TEMPLATE_PREFIX) + r"(?:labels/latest|versions/[A-Za-z0-9_.-]+)", template):
        raise ValueError("Use only the catalog's allowed gpt-oss-20b A100 template")
    return {"sku": {"name": "GlobalManagedCompute", "capacity": 1},
            "properties": {"model": MODEL, "deploymentTemplate": template,
                           "acceleratorType": "A100_80GB", "versionUpgradeOption": "NoAutoUpgrade"}}


def sanitized(value: Any, settings: Any) -> Any:
    text = json.dumps(value, default=str)
    names = [settings.subscription_id, settings.tenant_id, settings.resource_group,
             settings.account_name, settings.project_name, settings.project_endpoint, settings.openai_endpoint,
             urlsplit(settings.project_endpoint).hostname, urlsplit(settings.openai_endpoint).hostname]
    for part in sorted({str(v) for v in names if v}, key=len, reverse=True):
        text = text.replace(part, "<redacted>")
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "<redacted-email>", text, flags=re.I)
    text = re.sub(r"[a-z0-9.-]+\.onmicrosoft\.com", "<redacted-tenant-domain>", text, flags=re.I)
    return json.loads(text)


@contextmanager
def receipt_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_suffix(path.suffix + ".lock")
    start = time.monotonic()
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
            break
        except FileExistsError:
            if time.monotonic() - start > 10:
                raise RuntimeError("Managed baseline receipt is locked; reconcile the owning process") from None
            time.sleep(.1)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def receipt_io(operation, *, sleep=None):
    """Retry only transient Windows sharing/permission failures, for at most 7s."""
    pause = sleep or time.sleep
    for attempt in range(8):
        try:
            return operation()
        except PermissionError:
            if attempt == 7:
                raise
            pause(.25 * (attempt + 1))


def read_receipt(path: Path) -> dict:
    return json.loads(receipt_io(lambda: path.read_text(encoding="utf-8")))


def write_receipt(path: Path, value: dict, *, sleep=None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    # Windows readers/virus scanners can briefly deny atomic replacement.
    # Keep the original receipt intact and retry the same fully-written file.
    receipt_io(lambda: temporary.replace(path), sleep=sleep)


def update_receipt(path: Path, **values: Any) -> dict:
    with receipt_lock(path):
        current = read_receipt(path)
        current.update(values, updated_at=utcnow().isoformat())
        write_receipt(path, current)
        return current


def account_fingerprint(settings: Any) -> str:
    return hashlib.sha256(settings.account_resource_id.encode()).hexdigest()


def prepare_receipt(path: Path, settings: Any, *, lifetime_seconds: int = MAX_LIFETIME_SECONDS,
                    template: str = TEMPLATE, now: datetime | None = None) -> dict:
    if type(lifetime_seconds) is not int or not 1 <= lifetime_seconds <= MAX_LIFETIME_SECONDS:
        raise ValueError("Lifetime must be at most two hours")
    body = deployment_body(template)
    now = now or utcnow()
    with receipt_lock(path):
        if path.exists():
            receipt = read_receipt(path)
            if (receipt.get("account_sha256") != account_fingerprint(settings) or
                    receipt.get("name") != NAME or receipt.get("request") != body):
                raise ValueError("Existing receipt belongs to another environment or request")
            if receipt.get("status") in {"deleted", "already_absent", "rejected"}:
                raise ValueError("This experiment is closed; retain its receipt")
            if receipt.get("max_accelerators") != MAX_ACCELERATORS:
                raise ValueError(f"Resume with the original accelerator bound --max-accelerators {receipt.get('max_accelerators')}; it cannot change")
            # Never extend an existing resource's deletion deadline on restart.
            return receipt
        receipt = {"name": NAME, "api_version": API_VERSION,
                   "account_sha256": account_fingerprint(settings),
                   "created_at": now.isoformat(), "delete_by": (now + timedelta(seconds=lifetime_seconds)).isoformat(),
                   "status": "planned", "request": body, "max_accelerators": MAX_ACCELERATORS,
                   "lifetime_seconds": lifetime_seconds,
                   "maximum_estimated_usd": MAX_ACCELERATORS * RATE_PER_GPU_HOUR * lifetime_seconds / 3600,
                   "model_asset_version": "10", "training_catalog_version": "11",
                   "weight_lineage_equivalence": "UNVERIFIED: different registry version systems",
                   "tag_support": "Unavailable: ManagedComputeDeployment ProxyResource schema has no tags field",
                   "ownership": f"{OWNER_TASK} create receipt, fixed name, exact model/template and account fingerprint",
                   "template_version_status": "resolved URI requested" if "/versions/" in template else
                                              "UNVERIFIED: latest label must be resolved in returned metadata",
                   "durable_job_required": True}
        write_receipt(path, receipt)
        return receipt


class ArmFailure(RuntimeError):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"ARM HTTP {status} {code}: {message}")
        self.status, self.code = status, code


class ManagedArm:
    def __init__(self, settings: Any, *, token_provider=None, transport=None):
        self.settings = settings
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
        self.token = token_provider or get_bearer_token_provider(
            AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120),
            "https://management.azure.com/.default")
        self.client = httpx.Client(timeout=60, transport=transport, follow_redirects=False)
        self.collection = f"https://management.azure.com{settings.account_resource_id}/managedComputeDeployments"
        self.url = self.collection + "/" + NAME

    def request(self, method: str, url: str | None = None, *, body=None) -> dict:
        url = url or self.url
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or parsed.netloc != "management.azure.com" or
                not (url.split("?")[0] in {self.url, self.collection})):
            raise ValueError("Managed Compute request left the configured deployment scope")
        response = self.client.request(method, url, params=None if parsed.query else {"api-version": API_VERSION},
                                       json=body, headers={"Authorization": "Bearer " + self.token()})
        try:
            payload = response.json() if response.content else {}
        except ValueError:
            payload = {"error": {"code": "NonJsonResponse", "message": response.text[:1000]}}
        if not response.is_success:
            err = payload.get("error", {}) if isinstance(payload, dict) else {}
            safe = sanitized(err, self.settings)
            raise ArmFailure(response.status_code, str(safe.get("code", "Unknown")), str(safe.get("message", "")))
        if not isinstance(payload, dict):
            raise ValueError("Managed Compute ARM response was not an object")
        return payload

    def get(self) -> dict | None:
        try:
            return self.request("GET")
        except ArmFailure as error:
            if error.status != 404 or error.code not in {"NotFound", "ResourceNotFound", "ManagedComputeDeploymentNotFound"}:
                raise
            # Confirm the same account exists and the entire child inventory
            # excludes this name. A missing parent must not masquerade as cleanup.
            page, visited = self.collection, set()
            while page:
                if page in visited:
                    raise ValueError("Managed deployment inventory repeated a page")
                visited.add(page)
                body = self.request("GET", page)
                if not isinstance(body.get("value"), list):
                    raise ValueError("Managed deployment inventory omitted its value list")
                if any(not isinstance(x, dict) or not isinstance(x.get("name"), str) for x in body["value"]):
                    raise ValueError("Managed deployment inventory contains malformed entries")
                if any(x["name"].casefold() == NAME.casefold() for x in body["value"]):
                    raise error
                page = body.get("nextLink")
                if page is not None and not isinstance(page, str):
                    raise ValueError("Managed deployment inventory contains a malformed nextLink")
            return None

    def close(self):
        self.client.close()


def verify_owned(value: dict, request: dict) -> None:
    props = value.get("properties", {})
    if (value.get("tags", {}).get("workshop") not in {None, "fsi-ft"} or
            props.get("model") != MODEL or props.get("acceleratorType") != "A100_80GB" or
            value.get("sku", {}).get("name") != "GlobalManagedCompute" or
            value.get("sku", {}).get("capacity") != 1):
        raise ValueError("Refusing to reuse or delete a deployment with different ownership or model settings")
    template = props.get("deploymentTemplate", "")
    expected = request["properties"]["deploymentTemplate"]
    if template != expected and not (expected.endswith("/labels/latest") and
                                    re.fullmatch(re.escape(TEMPLATE_PREFIX) + r"versions/[A-Za-z0-9_.-]+", template)):
        raise ValueError("Deployment template differs from the reviewed A100 template")


def accelerator_count(value: dict) -> int | None:
    count = value.get("properties", {}).get("acceleratorsPerInstance")
    if count is None:
        return None
    if type(count) is not int or not 1 <= count <= MAX_ACCELERATORS:
        raise ValueError(f"Returned model instance exceeds the explicit {MAX_ACCELERATORS}-accelerator bound")
    return count


def publish(path: Path, settings: Any, value: dict) -> dict:
    # An ARM poll may have started before another job requested or confirmed
    # deletion. Merge under the same lock as both receipts, so that stale poll
    # cannot restore readiness or overwrite the public terminal receipt.
    incoming = sanitized(value, settings)
    with receipt_lock(path):
        result = read_receipt(path)
        status, next_status = result.get("status"), incoming.get("status")
        stale_poll = status in DELETION_STATUSES and next_status in {
            "planned", "create_pending", "accepted", "provisioning", "ready"}
        if status not in CLOSED_STATUSES and not stale_poll:
            result.update(incoming, updated_at=utcnow().isoformat())
            write_receipt(path, result)
        write_receipt(PUBLIC_RECEIPT or ROOT / "evidence/lab00/managed-base-deployment.json", result)
        return result


def mark_deleted(registry: Path, status: str) -> None:
    # Reuse the existing registry's checked status update while retaining rows
    # for every unrelated resource. A concurrent edit leaves a deletion receipt.
    from fsi_ft.cleanup import read_registry, _mark
    for item in read_registry(registry):
        if item.name == NAME and item.type == RESOURCE_TYPE and item.status not in {"deleted", "already_absent"}:
            _mark(registry, item, status)


def receipt_unavailable(error: BaseException) -> bool:
    return isinstance(error, PermissionError) or (
        isinstance(error, RuntimeError) and str(error).startswith("Managed baseline receipt is locked;"))


def transient_observation(error: BaseException) -> bool:
    return (receipt_unavailable(error) or isinstance(error, (httpx.TransportError, ClientAuthenticationError)) or
            isinstance(error, ArmFailure) and (error.status in {408, 429} or 500 <= error.status <= 599))


def recovery_event(event: str, path: Path, registry: Path, **values) -> None:
    print(json.dumps({"event": event, "name": NAME, "at": utcnow().isoformat(),
                      "receipt": str(path), "registry_recovery_path": str(registry), **values}),
          file=sys.stderr, flush=True)


def cleanup_without_receipts(arm: ManagedArm, path: Path, registry: Path, receipt: dict, *,
                             sleep=time.sleep, delete_progress=None) -> dict:
    """Use already-observed ownership, then verify the live creation before DELETE."""
    progress = delete_progress if delete_progress is not None else {}
    if (receipt.get("name") != NAME or receipt.get("account_sha256") != account_fingerprint(arm.settings) or
            not receipt.get("create_requested_at") or receipt.get("status") in {"planned", "rejected"}):
        raise ValueError("Emergency cleanup has no verified creation ownership")
    created = receipt.get("deployment", {}).get("systemData", {}).get("createdAt")
    value = arm.get()
    if value is not None:
        verify_owned(value, receipt["request"])
        if not created or value.get("name") != NAME or value.get("systemData", {}).get("createdAt") != created:
            raise ValueError("Emergency cleanup refuses an unverified or changed deployment creation")
        recovery_event("receipt_unavailable_owned_cleanup", path, registry, created_at=created)
        if value.get("properties", {}).get("provisioningState") != "Deleting":
            arm.request("DELETE")
            progress["delete_sent_at"] = utcnow().isoformat()
        end = time.monotonic() + 600
        while arm.get() is not None:
            if time.monotonic() >= end:
                raise TimeoutError("Emergency owned deletion remains unconfirmed; use the registry recovery path")
            sleep(10)
        status = "deleted"
    else:
        status = "deleted" if progress.get("delete_sent_at") else "already_absent"
    progress.setdefault("deleted_at", utcnow().isoformat())
    result = sanitized({**receipt, **progress, "status": status,
                        "updated_at": utcnow().isoformat(), "receipt_recovery": "live ownership reverified; local I/O unavailable"}, arm.settings)
    persisted = []
    try:
        # Both ordinary publishers and emergency recovery share this lock.
        # Cleanup is already confirmed; a busy lock only prevents persistence.
        with receipt_lock(path):
            snapshots = []
            targets = dict.fromkeys((path, PUBLIC_RECEIPT or ROOT / "evidence/lab00/managed-base-deployment.json"))
            for target in targets:
                try:
                    try:
                        current = read_receipt(target)
                    except FileNotFoundError:
                        current = {}
                    snapshots.append((target, current))
                except Exception as error:
                    # An unreadable receipt might already be terminal. Leave it intact.
                    recovery_event("cleanup_receipt_persistence_failed", target, registry,
                                   error_type=type(error).__name__, operation="read")
            # Recover the original outcome and timestamp before updating either
            # stale receipt. Prefer the private receipt, as publish() does.
            terminal = next((current for _, current in snapshots if current.get("status") in CLOSED_STATUSES), None)
            if terminal is not None:
                result = sanitized(terminal, arm.settings)
            for target, current in snapshots:
                if current.get("status") in CLOSED_STATUSES:
                    continue
                try:
                    write_receipt(target, result)
                    persisted.append(str(target))
                except Exception as error:
                    recovery_event("cleanup_receipt_persistence_failed", target, registry,
                                   error_type=type(error).__name__, operation="write")
    except Exception as error:
        recovery_event("cleanup_receipt_persistence_failed", path, registry,
                       error_type=type(error).__name__, operation="lock")
    try:
        mark_deleted(registry, result["status"])
    except Exception as error:
        recovery_event("cleanup_registry_persistence_failed", path, registry, error_type=type(error).__name__)
    recovery_event("owned_cleanup_confirmed_receipts_best_effort", path, registry, status=result["status"],
                   delete_sent_at=progress.get("delete_sent_at"), deleted_at=result.get("deleted_at"), persisted=persisted)
    return result


def delete_owned(arm: ManagedArm, path: Path, registry: Path, *, sleep=time.sleep, fallback_receipt=None) -> dict:
    """Local receipt failure cannot suppress safely verified owned cleanup."""
    saved = fallback_receipt
    delete_progress = {}
    try:
        if saved is None:
            saved = read_receipt(path)
        return _delete_owned(arm, path, registry, sleep=sleep, delete_progress=delete_progress)
    except Exception as error:
        if not receipt_unavailable(error) or saved is None:
            raise
        return cleanup_without_receipts(arm, path, registry, saved, sleep=sleep, delete_progress=delete_progress)


def _delete_owned(arm: ManagedArm, path: Path, registry: Path, *, sleep=time.sleep, delete_progress=None) -> dict:
    progress = delete_progress if delete_progress is not None else {}
    receipt = read_receipt(path)
    if receipt.get("name") != NAME or receipt.get("account_sha256") != account_fingerprint(arm.settings):
        raise ValueError("Cleanup receipt belongs to another environment")
    if receipt.get("status") in CLOSED_STATUSES:
        return receipt
    value = arm.get()
    if value is None:
        result = publish(path, arm.settings, {"status": "already_absent", "deleted_at": utcnow().isoformat()})
        mark_deleted(registry, "already_absent")
        return result
    if not receipt.get("create_requested_at") or receipt.get("status") in {"planned", "rejected"}:
        raise ValueError("No local creation receipt authorizes deletion of this existing resource")
    verify_owned(value, receipt["request"])
    created = receipt.get("deployment", {}).get("systemData", {}).get("createdAt")
    if created and value.get("systemData", {}).get("createdAt") != created:
        raise ValueError("Cleanup refuses a changed deployment creation")
    if value.get("properties", {}).get("provisioningState") == "Deleting":
        current = publish(path, arm.settings, {"status": "deleting", "deployment": value})
    else:
        current = publish(path, arm.settings, {"status": "deletion_requested", "delete_requested_at": utcnow().isoformat()})
        if current.get("status") not in CLOSED_STATUSES:
            arm.request("DELETE")
            progress["delete_sent_at"] = utcnow().isoformat()
    if current.get("status") in CLOSED_STATUSES:
        return current
    end = time.monotonic() + 600
    while time.monotonic() < end:
        if arm.get() is None:
            progress["deleted_at"] = utcnow().isoformat()
            result = publish(path, arm.settings, {"status": "deleted", **progress})
            mark_deleted(registry, "deleted")
            return result
        sleep(10)
    raise TimeoutError("Deletion is pending; retain the resource registry and retry this exact cleanup")


def observe_until_deadline(arm, path, registry, receipt, deadline, *, sleep=time.sleep):
    """Observe through transient failures, bounded by last GET and fixed expiry."""
    provisioning_deadline = min(deadline, utcnow() + timedelta(minutes=30))
    last_get = utcnow()
    ready = receipt.get("status") == "ready"
    while utcnow() < deadline:
        if not ready and receipt.get("status") not in DELETION_STATUSES and utcnow() >= provisioning_deadline:
            raise TimeoutError("Managed baseline did not provision within thirty minutes")
        operation = "receipt_read"
        try:
            latest = read_receipt(path)
            receipt.update(latest)
            if latest.get("status") in CLOSED_STATUSES:
                return latest
            operation = "arm_get"
            current = arm.get()
            last_get = utcnow()
            if current is None:
                operation = "receipt_read"
                latest = read_receipt(path)
                receipt.update(latest)
                if latest.get("status") in CLOSED_STATUSES:
                    return latest
                if ready or latest.get("status") in DELETION_STATUSES:
                    operation = "registry_update"
                    mark_deleted(registry, "already_absent")
                    operation = "receipt_publish"
                    return publish(path, arm.settings, {"status": "already_absent", "deleted_at": utcnow().isoformat()})
            else:
                verify_owned(current, receipt["request"])
                saved_created = receipt.get("deployment", {}).get("systemData", {}).get("createdAt")
                if saved_created and current.get("systemData", {}).get("createdAt") != saved_created:
                    raise ValueError("Observed deployment creation differs from the owned receipt")
                # Keep the verified ARM identity before any local persistence can fail.
                receipt["deployment"] = sanitized(current, arm.settings)
                count = accelerator_count(current)
                props = current.get("properties", {})
                state = props.get("provisioningState")
                observation_error = None
                if state in {"Failed", "Canceled", "Cancelled", "Deleted"}:
                    observation_error = RuntimeError(f"Managed deployment entered {state}")
                elif state == "Succeeded" and count is None:
                    observation_error = ValueError("Ready deployment omitted acceleratorsPerInstance; cannot verify the cost bound")
                template = props.get("deploymentTemplate", "")
                values = {"status": "deleting" if state == "Deleting" else
                                    "ready" if state == "Succeeded" and observation_error is None else "provisioning",
                          "deployment": current, "accelerators_per_instance": count,
                          "template_version_status": "resolved in service response" if "/versions/" in template else
                                                     "UNVERIFIED: response retains label",
                          "resolved_template": template,
                          "estimated_hourly_usd": count * RATE_PER_GPU_HOUR if count else None}
                operation = "receipt_publish"
                try:
                    observed = publish(path, arm.settings, values)
                except Exception:
                    # A receipt outage must not hide a fatal ARM observation.
                    if observation_error is not None and receipt.get("status") not in DELETION_STATUSES:
                        raise observation_error
                    raise
                receipt.update(observed)
                if observed.get("status") in CLOSED_STATUSES:
                    return observed
                if observed.get("status") not in DELETION_STATUSES:
                    if observation_error is not None:
                        raise observation_error
                    if observed.get("status") == "ready" and not ready:
                        print(json.dumps({"status": "ready", "name": NAME, "accelerators": count,
                                          "delete_by": receipt["delete_by"], "receipt": str(path)}), flush=True)
                        ready = True
        except Exception as error:
            if not transient_observation(error):
                raise
            recovery_event("transient_observation_retry", path, registry, error_type=type(error).__name__,
                           failed_operation=operation, last_successful_get=last_get.isoformat(),
                           delete_by=receipt["delete_by"])
            if utcnow() - last_get >= timedelta(minutes=10):
                cause = {"receipt_read": "local receipt read", "arm_get": "ARM GET"}.get(operation, operation)
                raise TimeoutError("Observation could not complete an ARM GET for ten minutes "
                                   f"(latest failure: {cause}); owned cleanup required") from error
        sleep(min(20, max(0, (deadline - utcnow()).total_seconds())))
    result = delete_owned(arm, path, registry, sleep=sleep, fallback_receipt=receipt)
    receipt.update(result)
    return result


def run_bounded(arm: ManagedArm, path: Path, registry: Path, *, lifetime_seconds=7200,
                template=TEMPLATE, sleep=time.sleep) -> dict:
    receipt = prepare_receipt(path, arm.settings, lifetime_seconds=lifetime_seconds, template=template)
    deadline = datetime.fromisoformat(receipt["delete_by"])
    if utcnow() >= deadline:
        return delete_owned(arm, path, registry, sleep=sleep)
    attempted = bool(receipt.get("create_requested_at") and receipt.get("status") not in {"planned", "rejected"})
    try:
        initial_get_deadline = min(deadline, utcnow() + timedelta(minutes=10))
        while True:
            try:
                current = arm.get()
                break
            except Exception as error:
                if not transient_observation(error):
                    raise
                recovery_event("initial_observation_retry", path, registry, error_type=type(error).__name__,
                               delete_by=receipt["delete_by"])
                if utcnow() >= initial_get_deadline:
                    raise TimeoutError("Initial ARM observation unavailable for ten minutes or until fixed expiry") from error
                sleep(min(20, max(0, (initial_get_deadline - utcnow()).total_seconds())))
        latest = read_receipt(path)
        if latest.get("status") in CLOSED_STATUSES:
            return latest
        if current is None:
            if receipt["status"] != "planned":
                raise RuntimeError("Prior create may have been sent; absence now is not permission to repeat it")
            receipt.update(publish(path, arm.settings, {"status": "create_pending", "create_requested_at": utcnow().isoformat()}))
            attempted = True
            try:
                current = arm.request("PUT", body=receipt["request"])
            except ArmFailure as exc:
                if 400 <= exc.status < 500 and exc.status != 408:
                    publish(path, arm.settings, {"status": "rejected", "error": str(exc)})
                    attempted = False
                raise
            # First persistent action after the response: keep the full safe
            # response and resource deadline before provisioning waits.
            receipt.update(sanitized({"status": "accepted", "accepted_at": utcnow().isoformat(),
                                      "deployment": current}, arm.settings))
            receipt.update(publish(path, arm.settings, {"status": receipt["status"], "accepted_at": receipt["accepted_at"],
                                                        "deployment": current}))
            record_resource(NAME, RESOURCE_TYPE, owner_task=OWNER_TASK, delete_by=receipt["delete_by"], registry=registry)
        else:
            if receipt.get("status") == "planned" or not receipt.get("create_requested_at"):
                raise ValueError("Managed deployment name already exists without this experiment's creation receipt")
            verify_owned(current, receipt["request"])
            saved_created = receipt.get("deployment", {}).get("systemData", {}).get("createdAt")
            if saved_created and current.get("systemData", {}).get("createdAt") != saved_created:
                raise ValueError("Deployment creation differs from the original receipt")
            receipt["deployment"] = sanitized(current, arm.settings)
            attempted = True
            record_resource(NAME, RESOURCE_TYPE, owner_task=OWNER_TASK, delete_by=receipt["delete_by"], registry=registry)
        return observe_until_deadline(arm, path, registry, receipt, deadline, sleep=sleep)
    except BaseException as exc:
        # Emit the original failure before cleanup can spend ten minutes polling
        # DELETE or raise its own error. Keep the original deadline unchanged.
        diagnostic = sanitized({"event": "lifecycle_failure", "name": NAME,
            "error_type": type(exc).__name__, "error": str(exc),
            "traceback": traceback.format_exc(), "at": utcnow().isoformat()}, arm.settings)
        print(json.dumps(diagnostic), file=sys.stderr, flush=True)
        try:
            publish(path, arm.settings, {"lifecycle_error_type": type(exc).__name__,
                                        "lifecycle_failed_at": utcnow().isoformat()})
        except Exception as receipt_error:
            print(json.dumps({"event": "lifecycle_failure_receipt_unavailable",
                              "error_type": type(receipt_error).__name__}), file=sys.stderr, flush=True)
        raise
    finally:
        # Ordinary exceptions and graceful termination cannot strand an owned
        # paid deployment. A hard-killed job still needs registry-based recovery.
        if attempted and receipt.get("status") not in CLOSED_STATUSES:
            try:
                current = read_receipt(path)
            except Exception as error:
                if not receipt_unavailable(error):
                    raise
                current = receipt
                recovery_event("finally_using_in_memory_ownership", path, registry, error_type=type(error).__name__)
            if current.get("status") not in CLOSED_STATUSES:
                try:
                    delete_owned(arm, path, registry, sleep=sleep, fallback_receipt=receipt)
                except Exception as exc:
                    recovery_event("owned_cleanup_unconfirmed", path, registry, error_type=type(exc).__name__)
                    try:
                        publish(path, arm.settings, {"status":"cleanup_unconfirmed", "cleanup_error":type(exc).__name__})
                    except Exception as persistence_error:
                        recovery_event("cleanup_unconfirmed_receipt_unavailable", path, registry,
                                       error_type=type(persistence_error).__name__)
                    raise


def main() -> None:
    global NAME, OWNER_TASK, PUBLIC_RECEIPT, MAX_ACCELERATORS
    # Every project live script checks enablement before beginning work.
    if not enabled():
        raise SystemExit("BuildCoordinator is disabled; no operation started")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["body", "run", "status", "delete"])
    parser.add_argument("--receipt", type=Path, default=ROOT / "outputs/lab00/managed-base.json")
    parser.add_argument("--registry", type=Path, default=ROOT / "evidence/RESOURCES.md")
    parser.add_argument("--template", default=TEMPLATE)
    parser.add_argument("--lifetime-seconds", type=int, default=MAX_LIFETIME_SECONDS)
    parser.add_argument("--name", default=NAME)
    parser.add_argument("--owner-task", default=OWNER_TASK)
    parser.add_argument("--max-accelerators", type=int, choices=range(1, 9), default=MAX_ACCELERATORS,
                        help="Verified per-instance accelerator ceiling; never changed when resuming a receipt")
    parser.add_argument("--public-receipt", type=Path,
                        help="public receipt under evidence; required when --name changes")
    args = parser.parse_args()
    if not re.fullmatch(r"fsi-lab\d{2}-[a-z0-9-]{1,40}", args.name):
        parser.error("--name must be a workshop deployment name")
    if not re.fullmatch(r"T[1-9][0-9]*", args.owner_task):
        parser.error("--owner-task must be an BuildCoordinator task ID")
    if args.name != NAME and args.public_receipt is None:
        parser.error("A custom --name requires its own explicit --public-receipt")
    public_receipt = (args.public_receipt or PUBLIC_RECEIPT or ROOT / "evidence/lab00/managed-base-deployment.json").resolve()
    try:
        public_receipt.relative_to((ROOT / "evidence").resolve())
    except ValueError:
        parser.error("--public-receipt must be inside this repository's evidence directory")
    NAME, OWNER_TASK, PUBLIC_RECEIPT, MAX_ACCELERATORS = args.name, args.owner_task, public_receipt, args.max_accelerators
    if args.action == "body":
        print(json.dumps(deployment_body(args.template), indent=2))
        return
    settings = Settings.load(ROOT / ".env")
    arm = ManagedArm(settings)
    try:
        if args.action == "run":
            if (ROOT / ".agents/coord").exists() and not os.environ.get("AGENTBUS_JOB_ID"):
                # BuildCoordinator versions need not expose a job-id environment value;
                # require its documented job result path or parent registration.
                print("Run only as a registered BuildCoordinator durable job; it must remain alive until cleanup.", flush=True)
            elif not (ROOT / ".agents/coord").exists():
                print("Keep this process running until deployment cleanup is confirmed.", flush=True)
            result = run_bounded(arm, args.receipt, args.registry,
                                 lifetime_seconds=args.lifetime_seconds, template=args.template)
        elif args.action == "delete":
            result = delete_owned(arm, args.receipt, args.registry)
        else:
            current = arm.get()
            result = {"name": NAME, "state": "absent" if current is None else current.get("properties", {}).get("provisioningState"),
                      "deployment": current}
        print(json.dumps(sanitized(result, settings), indent=2))
    finally:
        arm.close()


if __name__ == "__main__":
    main()
