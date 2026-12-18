"""Minimal T83 owner around the reviewed two-hour Managed Compute lifecycle.

Run only as an AgentBus durable job after the committed workload and all capture
adapters are ready. This wrapper adds the round-3 owner lock and immutable ready
snapshot; the existing baseline lifecycle owns GET/PUT/DELETE reconciliation.
It does not inspect held-out items, create evaluation plans, or select models.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import re
import time

from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled
from labs.lab04.run_cloud import resource_lock
from labs.round2.scoped_host import ScopedManagedArm
from labs.round3 import managed_transport as transport
from labs.round3.recovery_validation import _committed
from labs.round3.recovery_guard import locking

ROOT = Path(__file__).resolve().parents[2]
managed = transport.managed
SOURCES = ("labs/round3/managed_owner.py", "labs/round3/managed_transport.py",
           "labs/lab00/managed_base.py", "labs/round2/scoped_host.py")


def forecast(workload):
    """Prospective scheduling estimate; actual latency can still exhaust a host."""
    transport.execution_owner(workload)
    if (workload.get("schema_version") != 1 or workload.get("task") != "T83"
            or workload.get("kind") != "round3-managed-workload"
            or not re.fullmatch(r"fsi-lab03-[a-z0-9-]{1,40}", str(workload.get("name", "")))):
        raise ValueError("Managed workload needs an exact T83 identity")
    for key in ("request_count", "concurrency", "lifetime_seconds", "provisioning_seconds", "cleanup_seconds"):
        if type(workload.get(key)) is not int:
            raise ValueError("Managed workload counts and windows require integers")
    seconds = workload.get("estimated_seconds_per_request")
    if (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0
            or not 1 <= workload["request_count"] <= 6400 or workload["concurrency"] != 1
            or not 1 <= workload["lifetime_seconds"] <= managed.MAX_LIFETIME_SECONDS
            or workload["provisioning_seconds"] < 900 or workload["cleanup_seconds"] < 300
            or not isinstance(workload.get("forecast_basis"), str) or not workload["forecast_basis"].strip()):
        raise ValueError("Managed workload estimate, serial dispatcher or two-hour lifecycle bound is invalid")
    managed.deployment_body(workload.get("template", ""))
    batches = math.ceil(workload["request_count"] / workload["concurrency"])
    inference = batches * seconds
    required = workload["provisioning_seconds"] + workload["cleanup_seconds"] + inference * 1.2
    if required > workload["lifetime_seconds"]:
        raise ValueError("Declared capture does not fit the immutable Managed Compute window")
    return {"request_count": workload["request_count"], "concurrency": workload["concurrency"],
        "estimated_inference_seconds": inference, "required_seconds": required,
        "available_seconds": workload["lifetime_seconds"], "fits": True,
        "basis": workload["forecast_basis"], "limitation": "Planning estimate with 20% inference headroom, not a runtime guarantee"}


def load_workload(reference, *, root=ROOT):
    path = transport.path_in(root, reference.get("path"), "evidence/round3/managed/")
    raw = _committed(Path(root), path.relative_to(root).as_posix())
    if hashlib.sha256(raw).hexdigest() != reference.get("sha256"):
        raise ValueError("Managed workload differs from its committed bytes")
    value = json.loads(raw)
    forecast(value)
    return value


@contextmanager
def owner_lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        # Locking beyond EOF is supported. Reading a sentinel first would
        # itself raise PermissionError on Windows while another owner holds
        # the byte, bypassing the actual nonblocking lock operation.
        locking(handle)
        try: yield
        finally: locking(handle, release=True)


def immutable(path, value):
    if path.exists():
        if json.loads(path.read_bytes()) != value:
            raise ValueError("Managed ownership evidence is immutable")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def reserve_hosting(intent, *, root=ROOT):
    """One pre-PUT line per host; later captures refer to this shared operation."""
    owner = transport.execution_owner(intent)
    marker = "<!-- " + owner + " managed-host " + intent["name"] + " -->"
    with resource_lock("spend.lock"):
        path = Path(root) / "evidence/SPEND.md"
        raw = path.read_bytes()
        if marker.encode() not in raw:
            newline = b"\r\n" if b"\r\n" in raw else b"\n"
            amount = intent["maximum_estimated_usd"]
            relative = f"round3/managed/{intent['name']}/intent.json"
            line = (f"{marker}\n- {owner} `{intent['name']}` dedicated hosting, USD {amount:.6f} fixed-window estimate. "
                f"One A100 GPU at USD {managed.RATE_PER_GPU_HOUR:.2f}/hour; provisioning and idle time included. "
                f"[Immutable intent]({relative}); [dated rate]({transport.RATE_SOURCE}). "
                "No token charge or repeated per-cell allocation. Reconcile after confirmed deletion.\n")
            path.write_bytes(raw + newline + line.encode().replace(b"\n", newline))


class StopRequested(RuntimeError):
    pass


class CreationUnobserved(RuntimeError):
    """A dispatched PUT has no observed service incarnation or final outcome."""


def unobserved_creation(receipt):
    return (bool(receipt.get("create_requested_at")) and receipt.get("status") != "rejected"
            and not receipt.get("deployment", {}).get("systemData", {}).get("createdAt"))


def preserve_uncertain_creation(path):
    """A legacy GET-absent receipt cannot settle an unobserved dispatched PUT."""
    with managed.receipt_lock(path):
        current = managed.read_receipt(path)
        if unobserved_creation(current) and current.get("status") in managed.CLOSED_STATUSES:
            current["t83_unconfirmed_absence"] = {key: current.get(key)
                for key in ("status", "deleted_at", "updated_at")}
            current["status"] = "cleanup_unconfirmed"
            current.pop("deleted_at", None)
            managed.write_receipt(path, current)
        return current


class ReconciledArm:
    """Do not let legacy cleanup equate temporary absence with a failed PUT."""
    def __init__(self, inner, path, *, owner_task=None):
        self.inner, self.path, self.owner_task = inner, path, owner_task

    def get(self):
        value = self.inner.get()
        current = preserve_uncertain_creation(self.path)
        owner = transport.execution_owner(current)
        if (self.owner_task is not None and owner != self.owner_task
                or not str(current.get("ownership", "")).startswith(owner + " ")):
            raise ValueError("Managed reconciliation receipt belongs to another execution owner")
        if not current.get("create_requested_at") or current.get("status") == "rejected":
            return value
        if value is None:
            if unobserved_creation(current):
                raise CreationUnobserved("Dispatched Managed PUT has no observed service incarnation; retain GET-only reconciliation")
            return None
        expected = self.settings.account_resource_id + "/managedComputeDeployments/" + current["name"]
        created = value.get("systemData", {}).get("createdAt")
        if (value.get("name") != current["name"] or str(value.get("id", "")).casefold() != expected.casefold()
                or not created):
            raise ValueError("Managed reconciliation observed another child or no service creation identity")
        managed.verify_owned(value, current["request"])
        observed = transport.instant(created).timestamp()
        requested = transport.instant(current["create_requested_at"]).timestamp()
        prior = current.get("deployment", {}).get("systemData", {}).get("createdAt")
        if (not requested - 60 <= observed <= time.time() + 60 or prior and prior != created):
            raise ValueError("Managed reconciliation observed another service incarnation")
        if unobserved_creation(current):
            # Persist the first verified incarnation before legacy DELETE can
            # dispatch. Its subsequent GET absence can then settle this host.
            managed.publish(self.path, self.settings, {"deployment": value,
                "t83_creation_observed_at": datetime.now(UTC).isoformat()})
        return value

    def __getattr__(self, name):
        return getattr(self.inner, name)


@contextmanager
def configured(name, local, *, owner_task="T83"):
    transport.execution_owner({"execution_owner": owner_task})
    old = managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS, managed.PUBLIC_RECEIPT
    managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS = name, owner_task, 1
    managed.PUBLIC_RECEIPT = local / "shadow.json"
    try: yield
    finally:
        managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS, managed.PUBLIC_RECEIPT = old


def prepare(settings, reference, *, root=ROOT):
    """Local, immutable pre-admission state; no ARM or inference operation."""
    enabled(root)
    root = Path(root).resolve()
    workload = load_workload(reference, root=root)
    name = workload["name"]
    owner = transport.execution_owner(workload)
    local, public = root / "outputs/round3/managed" / name, root / "evidence/round3/managed" / name
    source_hashes = {name: hashlib.sha256(_committed(root, name)).hexdigest() for name in SOURCES}
    with configured(name, local, owner_task=owner), owner_lock(local / "prepare.lock"):
        path = local / "managed.json"
        if (local / "stop.json").exists():
            raise ValueError("A stopped Managed Compute owner cannot prepare another admission")
        receipt = managed.prepare_receipt(path, settings,
            lifetime_seconds=workload["lifetime_seconds"], template=workload["template"])
        # Recover a crash after the legacy receipt's first write, but never
        # relabel a dispatched create or a receipt bearing another owner.
        if ("execution_owner" in workload and "execution_owner" not in receipt
                and "create_requested_at" not in receipt
                and str(receipt.get("ownership", "")).startswith(owner + " ")):
            receipt["execution_owner"] = owner
            managed.write_receipt(path, receipt)
        if (transport.execution_owner(receipt) != owner
                or ("execution_owner" in receipt) != ("execution_owner" in workload)
                or not str(receipt.get("ownership", "")).startswith(owner + " ")):
            raise ValueError("Managed workload cannot adopt another execution owner's receipt")
        intent = {"task": "T83", "kind": "round3-managed-host", "name": name,
            "account_sha256": managed.account_fingerprint(settings),
            "endpoint_sha256": canonical_hash(settings.openai_endpoint),
            "workload_reference": reference, "forecast": forecast(workload),
            "created_at": receipt["created_at"], "delete_by": receipt["delete_by"],
            "request": receipt["request"], "max_accelerators": 1,
            "maximum_estimated_usd": receipt["maximum_estimated_usd"], "source_hashes": source_hashes}
        if "execution_owner" in workload:
            intent["execution_owner"] = owner
        immutable(public / "intent.json", intent)
        intent_reference = {"path": (public / "intent.json").relative_to(root).as_posix(),
                            "sha256": hash_file(public / "intent.json")}
        if receipt.get("t83_intent_reference", intent_reference) != intent_reference:
            raise ValueError("Managed runtime already binds another owner intent")
        if "t83_intent_reference" not in receipt:
            receipt["t83_intent_reference"] = intent_reference
            managed.write_receipt(path, receipt)
        reserve_hosting(intent, root=root)
        return intent


def checked_intent(settings, reference, *, root=ROOT):
    workload = load_workload(reference, root=root)
    name = workload["name"]
    public = Path(root) / "evidence/round3/managed" / name
    path = public / "intent.json"
    intent = json.loads(path.read_bytes())
    if (intent.get("task") != "T83" or intent.get("kind") != "round3-managed-host"
            or transport.execution_owner(intent) != transport.execution_owner(workload)
            or ("execution_owner" in intent) != ("execution_owner" in workload)
            or intent.get("name") != name or intent.get("workload_reference") != reference
            or intent.get("account_sha256") != managed.account_fingerprint(settings)
            or intent.get("endpoint_sha256") != canonical_hash(settings.openai_endpoint)
            or intent.get("forecast") != forecast(workload)
            or intent.get("request") != managed.deployment_body(workload["template"])
            or intent.get("max_accelerators") != 1
            or set(intent.get("source_hashes", {})) != set(SOURCES)
            or (transport.instant(intent["delete_by"]) - transport.instant(intent["created_at"])).total_seconds() != workload["lifetime_seconds"]):
        raise ValueError("Managed guard intent differs from its exact workload and owner")
    return intent, workload, hash_file(path)


def guard_ready(intent, *, root=ROOT, now=None):
    now = time.time() if now is None else now
    local = Path(root) / "outputs/round3/managed" / intent["name"]
    path = Path(root) / "evidence/round3/managed" / intent["name"] / "intent.json"
    state = json.loads((local / "guard-state.json").read_bytes())
    if (not transport.owner_alive(local / "guard.lock") or (local / "stop.json").exists()
            or state.get("status") != "guarding" or state.get("task") != "T83"
            or state.get("intent_sha256") != hash_file(path) or state.get("delete_by") != intent["delete_by"]
            or not 0 <= now - state.get("heartbeat_epoch", 0) <= 90
            or transport.instant(intent["delete_by"]).timestamp() - now <= 300):
        raise ValueError("Managed independent guard is absent, stale, stopped or expiring")


class GuardedArm(ReconciledArm):
    """The independent guard must still be present at the exact PUT boundary."""
    def __init__(self, inner, intent, root):
        self.intent, self.root = intent, root
        super().__init__(inner, Path(root) / "outputs/round3/managed" / intent["name"] / "managed.json",
                         owner_task=transport.execution_owner(intent))
    def request(self, method, *args, **kwargs):
        if method.upper() == "PUT":
            local = Path(self.root) / "outputs/round3/managed" / self.intent["name"]
            with owner_lock(local / "admission.lock"):
                guard_ready(self.intent, root=self.root)
                return self.inner.request(method, *args, **kwargs)
        return self.inner.request(method, *args, **kwargs)
def guard(settings, reference, *, root=ROOT, sleep=time.sleep, arm_factory=ScopedManagedArm):
    """Independent expiry/owner-loss cleanup; no PUT operation is exposed here."""
    enabled(root)
    root = Path(root).resolve()
    intent, workload, intent_sha = checked_intent(settings, reference, root=root)
    local = root / "outputs/round3/managed" / intent["name"]
    public = root / "evidence/round3/managed" / intent["name"]
    final = transport.instant(intent["delete_by"]).timestamp()
    with configured(intent["name"], local, owner_task=transport.execution_owner(intent)), owner_lock(local / "guard.lock"):
        arm = ReconciledArm(arm_factory(settings), local / "managed.json", owner_task=transport.execution_owner(intent))
        def state(status, error_type=None):
            value = {"task": "T83", "status": status, "intent_sha256": intent_sha,
                "delete_by": intent["delete_by"], "heartbeat_epoch": time.time(), "error_type": error_type}
            managed.write_receipt(local / "guard-state.json", value)
            return value
        def guard_pause(seconds):
            state("cleaning")
            sleep(seconds)
        try:
            state("starting")
            while time.time() < final + 600:
                current = preserve_uncertain_creation(local / "managed.json")
                if (current.get("name") != intent["name"] or current.get("account_sha256") != intent["account_sha256"]
                        or transport.execution_owner(current) != transport.execution_owner(intent)
                        or ("execution_owner" in current) != ("execution_owner" in intent)
                        or not str(current.get("ownership", "")).startswith(transport.execution_owner(intent) + " ")
                        or current.get("delete_by") != intent["delete_by"] or current.get("request") != intent["request"]
                        or current.get("t83_intent_reference") != {"path": (public / "intent.json").relative_to(root).as_posix(), "sha256": intent_sha}):
                    raise ValueError("Managed cleanup receipt no longer matches its frozen owner")
                if current.get("status") in managed.CLOSED_STATUSES | {"rejected"}:
                    immutable(public / "terminal.json", current)
                    return state("terminal")
                stopped = (local / "stop.json").exists()
                try:
                    enabled(root)
                    if (hash_file(root / reference["path"]) != reference["sha256"]
                            or any(hash_file(root / name) != digest for name, digest in intent["source_hashes"].items())):
                        stopped = True
                except Exception:
                    stopped = True
                owner_gone = bool(current.get("create_requested_at")) and not transport.owner_alive(local / "owner.lock")
                due = time.time() >= final - workload["cleanup_seconds"]
                if stopped or owner_gone or due:
                    if not (local / "stop.json").exists():
                        immutable(local / "stop.json", {"task": "T83", "intent_sha256": intent_sha,
                            "reason": "expiry" if due else "owner_absent" if owner_gone else "source_or_bus_stop"})
                    state("cleaning")
                    try:
                        # Serialize against the final guard check and entire PUT.
                        # A timed-out PUT may still appear later. ReconciledArm
                        # keeps unobserved creates open after GET absence.
                        with owner_lock(local / "admission.lock"):
                            result = managed.delete_owned(arm, local / "managed.json", root / "evidence/RESOURCES.md", sleep=guard_pause)
                    except Exception as error:
                        state("cleanup_unconfirmed", type(error).__name__)
                    else:
                        if not unobserved_creation(result) and result.get("status") in managed.CLOSED_STATUSES | {"rejected"}:
                            immutable(public / "terminal.json", result)
                            return state("terminal")
                else:
                    state("guarding")
                sleep(min(20, max(0., final + 600 - time.time())))
            return state("cleanup_unconfirmed", "GuardWindowEnded")
        finally:
            arm.close()


def capture_preflight(model, pending_count, *, root=ROOT, dispatcher_concurrency=1, now=None):
    """Gate pending serial calls against their bound workload and remaining time."""
    now = datetime.now(UTC) if now is None else now
    if type(pending_count) is not int or pending_count < 0 or dispatcher_concurrency != 1:
        raise ValueError("Managed held-out capture currently supports a serial dispatcher only")
    receipt = transport.load_reference(root, model.get("lifecycle", {}).get("receipt_reference", {}))
    intent_reference = receipt.get("t83_intent_reference")
    intent = transport.load_reference(root, intent_reference)
    name = model.get("identity", {}).get("deployment")
    if (intent_reference["path"] != f"evidence/round3/managed/{name}/intent.json"
            or intent.get("name") != name or intent.get("delete_by") != model.get("delete_by")
            or receipt.get("delete_by") != intent["delete_by"]
            or transport.receipt_binding(receipt) != model.get("identity", {}).get("managed_compute")):
        raise ValueError("Managed pending forecast differs from its frozen host incarnation")
    workload = load_workload(intent["workload_reference"], root=root)
    if (transport.execution_owner(workload) != transport.execution_owner(intent)
            or transport.execution_owner(receipt) != transport.execution_owner(intent)
            or any(("execution_owner" in item) != ("execution_owner" in intent) for item in (receipt, workload))):
        raise ValueError("Managed pending workload differs from its execution owner")
    if workload["concurrency"] != dispatcher_concurrency or pending_count > workload["request_count"]:
        raise ValueError("Managed pending workload exceeds its declared dispatcher or count")
    required = pending_count * workload["estimated_seconds_per_request"] * 1.2
    available = (transport.instant(intent["delete_by"]) - now).total_seconds() - workload["cleanup_seconds"]
    if required > available:
        raise ValueError("Pending Managed Compute requests do not fit the original hosting window")
    return {"pending_count": pending_count, "dispatcher_concurrency": dispatcher_concurrency,
        "required_seconds": required, "available_seconds": max(0., available),
        "fits_remaining_window": True, "forecast_basis": workload["forecast_basis"]}


def run(settings, reference, *, root=ROOT, sleep=time.sleep, arm_factory=ScopedManagedArm):
    enabled(root)
    root = Path(root).resolve()
    if root != ROOT.resolve():
        raise ValueError("Live Managed Compute ownership belongs to this repository only")
    intent = prepare(settings, reference, root=root)
    workload = load_workload(reference, root=root)
    name = workload["name"]
    local, public = root / "outputs/round3/managed" / name, root / "evidence/round3/managed" / name
    source_hashes = intent["source_hashes"]
    old = (managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS, managed.PUBLIC_RECEIPT)
    # This owner runs in its own durable process. Retain global compatibility
    # only within this call, and restore the legacy module on every exit.
    managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS = name, transport.execution_owner(intent), 1
    managed.PUBLIC_RECEIPT = local / "shadow.json"
    try:
        with owner_lock(local / "owner.lock"):
            path = local / "managed.json"
            guard_ready(intent, root=root)
            stopped = False
            def pause(seconds):
                nonlocal stopped
                if not stopped:
                    try:
                        enabled(root)
                        guard_ready(intent, root=root)
                        if ((local / "stop.json").exists()
                                or hash_file(root / reference["path"]) != reference["sha256"]
                                or any(hash_file(root / name) != digest for name, digest in source_hashes.items())):
                            raise StopRequested("Managed owner was stopped or frozen source changed")
                        current = managed.read_receipt(path)
                        if current.get("status") == "ready" and not (public / "ready.json").exists():
                            transport.validate_receipt(current, settings, name=name,
                                delete_by=intent["delete_by"])
                            immutable(public / "ready.json", current)
                    except Exception:
                        stopped = True
                        raise
                sleep(seconds)
            arm = GuardedArm(arm_factory(settings), intent, root)
            try:
                result = managed.run_bounded(arm, path, root / "evidence/RESOURCES.md",
                    lifetime_seconds=workload["lifetime_seconds"], template=workload["template"], sleep=pause)
            finally:
                arm.close()
                if path.exists():
                    final = preserve_uncertain_creation(path)
                    if not unobserved_creation(final) and final.get("status") in managed.CLOSED_STATUSES | {"rejected"}:
                        immutable(public / "terminal.json", final)
            return result
    finally:
        managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS, managed.PUBLIC_RECEIPT = old


def main():
    enabled(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "guard", "run"))
    parser.add_argument("--workload", required=True)
    parser.add_argument("--workload-sha256", required=True)
    args = parser.parse_args()
    operation = {"prepare": prepare, "guard": guard, "run": run}[args.action]
    result = operation(Settings.load(ROOT / ".env"), {"path": args.workload, "sha256": args.workload_sha256})
    print(json.dumps({"task": "T83", "status": result.get("status"), "name": result.get("name")}))


if __name__ == "__main__":
    try: main()
    except Exception as error:
        print(json.dumps({"task": "T83", "status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None
