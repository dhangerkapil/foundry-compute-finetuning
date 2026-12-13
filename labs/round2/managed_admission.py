"""Read-only admission against the existing Managed Compute lifecycle.

This adapter never creates a deployment, a lease, a job or an accounting file.
It observes the real BuildCoordinator exclusive lease and registered cleanup process,
the existing resource registry and both lifecycle receipts, then performs an
exact ARM GET. Call it after pacing and immediately before every dispatch.
The caller still owns the frozen evaluation contract and request journal.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import shlex
import subprocess
import time

from fsi_ft.cleanup import read_registry
from fsi_ft.evaluate import canonical_hash
from labs.lab00 import managed_base
from . import managed_slots

TASK = "T78"
GPU_RESOURCE = "gpu:managed-compute"
# The lifecycle's 600-second deletion polling loop starts only after its
# ownership GET and DELETE. Leave 30 minutes after the original expiry for
# those calls, credential work and receipt persistence. This scheduling margin
# cannot guarantee deletion during an outage or after a hard-killed process.
CLEANUP_SECONDS = 1800
FRESH_SECONDS = 180
RECEIPT_FIELDS = ("name", "api_version", "account_sha256", "created_at", "create_requested_at",
                  "accepted_at", "delete_by", "lifetime_seconds", "request", "max_accelerators",
                  "model_asset_version")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _stamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat()


class ReadOnlyBus:
    """Use supported BuildCoordinator tools; never advance the owner's inbox cursor."""
    def __init__(self, root, *, runner=None, cli=None):
        self.root = Path(root).resolve()
        self.runner = runner or subprocess.run
        self.cli = Path(cli) if cli else Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator/bin/coordinator.cmd"
        _require(self.cli.is_file(), "Installed BuildCoordinator CLI is required for live admission")

    def __call__(self, tool, **arguments):
        _require(tool == "job_status" or tool == "get_inbox" and arguments == {"peek": True},
                 "Admission permits only job status and a non-consuming inbox read")
        command = [str(self.cli), "tool", tool, "--as", "agent_b", "--path", str(self.root)]
        for key, value in arguments.items():
            command.extend(["--arg", f"{key}={json.dumps(value) if isinstance(value, bool) else value}"])
        result = self.runner(command, cwd=self.root, capture_output=True, text=True,
                             encoding="utf-8", timeout=60, stdin=subprocess.DEVNULL)
        _require(result.returncode == 0, "BuildCoordinator observation failed; no dispatch admitted")
        try:
            value = json.loads(result.stdout)
        except (TypeError, ValueError):
            raise ValueError("BuildCoordinator returned no valid observation") from None
        _require(isinstance(value, dict), "BuildCoordinator observation must be an object")
        return value


class ManagedLifecycleAdmission:
    """Pin one existing deployment; derive live controls instead of accepting proofs.

    ``inspect`` returns a normalized receipt, the same identity schema consumed
    by freeze_eval.managed, and factual lease/cleanup controls. Normalizing adds
    owner_task from the matching registry and job; legacy receipt prose is never
    used as ownership authority. No on-disk receipt is changed.

    Test doubles replace observations at their boundaries. Production defaults
    read this project's state.json, supported BuildCoordinator tools and an exact GET.
    A successful observation cannot prevent later process death; every new
    request must call this adapter again, immediately after any pacing wait.
    """
    def __init__(self, *, root, settings, receipt, public_receipt, cleanup_job,
                 registry="evidence/RESOURCES.md", bus=None, arm_factory=None,
                 clock=time.time):
        self.root, self.settings = Path(root).resolve(), settings
        self.clock = clock
        self.receipt = self._path(receipt, "outputs")
        self.public = self._path(public_receipt, "evidence")
        self.registry = self._path(registry, "evidence")
        _require(self.registry == self.root / "evidence/RESOURCES.md", "Use the existing canonical resource registry")
        _require(isinstance(cleanup_job, str) and re.fullmatch(r"J[1-9][0-9]*", cleanup_job),
                 "An exact registered cleanup job is required")
        self.cleanup_job = cleanup_job
        self.bus = bus or ReadOnlyBus(self.root)
        self.arm_factory = arm_factory or managed_base.ManagedArm
        initial = managed_base.read_receipt(self.receipt)
        self.original = self._original(initial)
        self.name = self.original["name"]
        _require(isinstance(self.name, str) and re.fullmatch(r"fsi-lab\d{2}-[a-z0-9-]{1,40}", self.name),
                 "Managed name must match the existing lifecycle runner")
        self._receipts(self.clock())

    def _path(self, value, directory=None):
        path = Path(str(value).replace("\\", "/"))
        path = (path if path.is_absolute() else self.root / path).resolve()
        _require(path.is_relative_to(self.root / directory if directory else self.root),
                 "Admission path must stay inside its project directory")
        return path

    @staticmethod
    def _original(receipt):
        _require(isinstance(receipt, dict) and all(k in receipt for k in RECEIPT_FIELDS),
                 "Managed lifecycle receipt is incomplete")
        return {**{k: deepcopy(receipt[k]) for k in RECEIPT_FIELDS},
                "deployment_created_at": receipt.get("deployment", {}).get("systemData", {}).get("createdAt")}

    def _receipts(self, now):
        _require(type(now) in (int, float) and math.isfinite(now), "Admission clock must be finite")
        local, public = [managed_base.read_receipt(path) for path in (self.receipt, self.public)]
        for receipt in (local, public):
            _require(self._original(receipt) == self.original, "Managed receipt incarnation or original deadline changed")
            _require(receipt.get("status") == "ready", "Managed lifecycle is not ready")
            _require(0 <= now - managed_slots.instant(receipt.get("updated_at")) <= FRESH_SECONDS,
                     "Managed lifecycle receipt is stale")
            _require(receipt.get("account_sha256") == managed_base.account_fingerprint(self.settings)
                     and receipt.get("api_version") == managed_base.API_VERSION,
                     "Managed receipt belongs to another configured account or API")
            created, requested, accepted, expires = [managed_slots.instant(receipt[k]) for k in
                ("created_at", "create_requested_at", "accepted_at", "delete_by")]
            lifetime = receipt["lifetime_seconds"]
            _require(type(lifetime) is int and 0 < lifetime <= managed_base.MAX_LIFETIME_SECONDS
                     and expires - created == lifetime and created <= requested <= accepted <= now
                     and expires - now > managed_slots.REQUEST_TIMEOUT + managed_slots.MARGIN,
                     "Managed original lifetime is expired, renewed or too short for dispatch")
            _require(receipt["max_accelerators"] == 1 and type(receipt["max_accelerators"]) is int,
                     "Managed receipt must retain the one-accelerator bound")
            request = receipt["request"]
            template = request.get("properties", {}).get("deploymentTemplate", "")
            _require(isinstance(template, str) and re.fullmatch(re.escape(managed_slots.TEMPLATE_PREFIX) + r"[A-Za-z0-9_.-]+", template),
                     "Managed template must be pinned to its reviewed version")
            _require(request == managed_base.deployment_body(template) and receipt["model_asset_version"] == "10",
                     "Managed request differs from the pinned base model and runtime")
            self._arm_identity(receipt["deployment"], receipt, check_id=False)
        return local

    def _arm_identity(self, arm, receipt, *, check_id=True):
        expected_id = self.settings.account_resource_id + "/managedComputeDeployments/" + self.name
        props = arm.get("properties", {})
        _require(arm.get("name") == self.name and (not check_id or str(arm.get("id", "")).casefold() == expected_id.casefold()),
                 "Managed ARM deployment is outside its exact configured scope")
        _require(arm.get("sku") == receipt["request"]["sku"] and type(arm.get("sku", {}).get("capacity")) is int
                 and props.get("provisioningState") == "Succeeded"
                 and all(props.get(k) == v for k, v in receipt["request"]["properties"].items())
                 and type(props.get("acceleratorsPerInstance")) is int and props["acceleratorsPerInstance"] == 1
                 and type(receipt.get("accelerators_per_instance")) is int and receipt["accelerators_per_instance"] == 1,
                 "Managed ARM model, template, SKU, accelerator or ready state changed")
        actual_created = arm.get("systemData", {}).get("createdAt")
        _require(actual_created == self.original["deployment_created_at"]
                 and managed_slots.instant(receipt["create_requested_at"]) <= managed_slots.instant(actual_created)
                 < managed_slots.instant(receipt["delete_by"]), "Managed ARM incarnation was replaced")

    def _lease(self, now, expires):
        # BuildCoordinator has no structured resource-holder tool. Read only this known
        # project state field, and verify liveness through the supported inbox.
        state = managed_base.read_receipt(self.root / ".agents/coord/state.json")
        holder = state.get("resources", {}).get(GPU_RESOURCE, {}).get("holder")
        _require(isinstance(holder, dict) and holder.get("task") == TASK
                 and isinstance(holder.get("session"), str) and bool(holder["session"])
                 and holder.get("agent") == "agent_b", "No exclusive T78 GPU lease is held")
        _require(managed_slots.instant(holder.get("since")) <= now < managed_slots.instant(holder.get("until"))
                 and managed_slots.instant(holder["until"]) >= expires + CLEANUP_SECONDS,
                 "GPU lease does not cover the original deletion deadline and cleanup margin")
        sessions = self.bus("get_inbox", peek=True).get("active_sessions")
        _require(isinstance(sessions, list) and sum(isinstance(s, dict) and s.get("session") == holder["session"]
                     and s.get("agent") == holder["agent"] and s.get("task") == TASK
                     and type(s.get("pid")) is int and s["pid"] > 0 for s in sessions) == 1,
                 "GPU lease holder is not a live T78 session")
        return holder

    def _job(self, now, receipt):
        job = self.bus("job_status", job_id=self.cleanup_job, tail_lines=1)
        _require(job.get("job_id") == self.cleanup_job and job.get("task") == TASK and job.get("agent") == "agent_b"
                 and job.get("status") == "running" and job.get("process_alive") is True and not job.get("ended")
                 and isinstance(job.get("cwd"), str) and bool(job["cwd"])
                 and self._path(job.get("cwd") or "") == self.root,
                 "Exact T78 cleanup job is not running")
        started = managed_slots.instant(job.get("started"))
        minutes = job.get("timeout_minutes")
        _require(type(minutes) in (int, float) and math.isfinite(minutes) and minutes > 0
                 and started <= now < started + minutes * 60
                 and started + minutes * 60 >= managed_slots.instant(receipt["delete_by"]) + CLEANUP_SECONDS,
                 "Cleanup job timeout does not cover original expiry and cleanup")
        command = job.get("command")
        _require(isinstance(command, str), "Cleanup job command is missing")
        try:
            argv = [token[1:-1] if len(token) >= 2 and token[0] == token[-1] and token[0] in "\"'" else token
                    for token in shlex.split(command, posix=False)]
        except ValueError:
            raise ValueError("Cleanup command cannot be parsed") from None
        _require(len(argv) >= 4 and self._path(argv[0]) == self.root / ".venv/Scripts/python.exe"
                 and argv[1:4] == ["-m", "labs.lab00.managed_base", "run"] and len(argv[4:]) % 2 == 0,
                 "Cleanup job must run the concrete Managed lifecycle module")
        pairs = list(zip(argv[4::2], argv[5::2]))
        options = dict(pairs)
        wanted = {"--receipt", "--public-receipt", "--registry", "--template", "--lifetime-seconds",
                  "--name", "--owner-task", "--max-accelerators"}
        _require(len(options) == len(pairs) and set(options) == wanted,
                 "Cleanup job options are incomplete, duplicated or unexpected")
        _require(self._path(options["--receipt"]) == self.receipt
                 and self._path(options["--public-receipt"]) == self.public
                 and self._path(options["--registry"]) == self.registry
                 and options["--template"] == receipt["request"]["properties"]["deploymentTemplate"]
                 and options["--name"] == self.name and options["--owner-task"] == TASK
                 and options["--max-accelerators"] == "1"
                 and options["--lifetime-seconds"] == str(receipt["lifetime_seconds"]),
                 "Cleanup job arguments do not match this original deployment")
        return job, started + minutes * 60

    def _registry(self, receipt):
        rows = [row for row in read_registry(self.registry) if row.name.casefold() == self.name.casefold()
                and row.status not in {"deleted", "already_absent", "cancelled", "canceled", "terminal"}]
        _require(len(rows) == 1, "Exactly one active resource ownership row is required")
        row = rows[0]
        _require(row.name == self.name and row.type == managed_base.RESOURCE_TYPE and row.owner_task == TASK
                 and row.status == "active" and row.delete_by == receipt["delete_by"],
                 "Resource registry ownership or original deadline differs")
        # Registry created is intentionally second-resolution and is written
        # after ARM acceptance; it is not the resource incarnation timestamp.
        return {key: getattr(row, key) for key in ("name", "type", "created", "owner_task", "delete_by", "status")}

    def inspect(self):
        if not managed_base.enabled():
            raise ValueError("BuildCoordinator is disabled; no dispatch admitted")
        now = self.clock()
        receipt = self._receipts(now)
        expires = managed_slots.instant(receipt["delete_by"])
        self._registry(receipt)
        first_lease = self._lease(now, expires)
        self._job(self.clock(), receipt)
        arm = self.arm_factory(self.settings)
        try:
            # Change only this client instance's exact URL. Never mutate the
            # legacy lifecycle module's process-global deployment NAME.
            arm.url = arm.collection + "/" + self.name
            actual = arm.request("GET")
            arm_checked = self.clock()
        finally:
            arm.close()
        self._arm_identity(actual, receipt)
        # Time spent in credentials, ARM and CLI work consumes the same window.
        receipt = self._receipts(self.clock())
        registry = self._registry(receipt)
        job, job_expiry = self._job(self.clock(), receipt)
        lease = self._lease(self.clock(), expires)
        _require(all(lease.get(k) == first_lease.get(k) for k in ("session", "agent", "since", "task")),
                 "GPU lease changed hands while admission was in flight")
        _require(managed_base.enabled(), "BuildCoordinator was disabled during admission")
        now = self.clock()
        receipt = self._receipts(now)
        _require(managed_slots.instant(lease["until"]) > now and job_expiry > now,
                 "Lease or cleanup coverage expired during observation")
        _require(0 <= now - arm_checked <= FRESH_SECONDS, "Managed ARM observation became stale before dispatch")
        lifecycle = {k: receipt[k] for k in ("create_requested_at", "accepted_at", "delete_by")}
        lifecycle.update(request_sha256=canonical_hash(receipt["request"]),
                         deployment_created_at=self.original["deployment_created_at"])
        identity = {"deployment": self.name, "created_at": receipt["created_at"],
                    "model": {"name": "gpt-oss-20b", "version": "10", "asset_id": managed_base.MODEL},
                    "sku": deepcopy(receipt["request"]["sku"]), "managed_compute": lifecycle,
                    "account_sha256": managed_base.account_fingerprint(self.settings),
                    "endpoint_sha256": canonical_hash(self.settings.openai_endpoint),
                    "tenant_sha256": canonical_hash(self.settings.tenant_id)}
        normalized = deepcopy(receipt)
        normalized.update(owner_task=TASK, deployment=managed_base.sanitized(actual, self.settings))
        managed_slots.model_binding(normalized, identity)
        common = {"owner_task": TASK, "incarnation_sha256": canonical_hash(identity),
                  "status": "active", "checked_at": _stamp(now)}
        return {"receipt": normalized, "identity": identity, "controls": {
            "owner_task": TASK, "incarnation_sha256": canonical_hash(identity), "delete_by": receipt["delete_by"],
            "resource_entry_sha256": canonical_hash(registry),
            "lease": {**common, "resource": GPU_RESOURCE, "expires_at": lease["until"],
                      "holder_session_sha256": canonical_hash(lease["session"])},
            "cleanup": {**common, "job_id": job["job_id"], "expires_at": _stamp(job_expiry)},
            "observation_only": True}}

    def __call__(self, identity, request):
        result = self.inspect()
        _require(result["identity"] == identity, "Request differs from the pinned live Managed identity")
        _require(request.get("incarnation_sha256") == canonical_hash(identity)
                 and request.get("deployment") == identity["deployment"]
                 and request.get("model") == identity["model"]
                 and request.get("endpoint_sha256") == identity["endpoint_sha256"]
                 and request.get("route") == "openai/v1/chat/completions",
                 "Request is outside the admitted Managed deployment contract")
        return result
