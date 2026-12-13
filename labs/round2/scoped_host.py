"""Bounded O20 measurement hosting. Invoke run through an BuildCoordinator durable job."""
from __future__ import annotations

import argparse
import base64
from datetime import UTC, datetime
import json
from pathlib import Path
import time

from fsi_ft import deploy
from fsi_ft.cleanup import record_resource, read_registry, _mark
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00 import managed_base as managed
from labs.lab00.run_cloud import enabled, safe, save
from labs.lab01.live import account_hash
from labs.lab04.run_cloud import resource_lock
from . import run, scoped_select

PACKS = ("a-extract", "b-code", "base")
LIFETIME = 7200
TAG = "fsi-ft-o20-intent"
CLOSED = {"deleted", "never_created", "already_absent"}


def date(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


def paths(pack):
    if pack not in PACKS:
        raise ValueError("O20 hosts only its two selected pilots and the base")
    return run.LOCAL / "scoped-hosting" / pack, run.PUBLIC / "scoped-hosting" / pack


def selection(path, digest):
    path = Path(path).resolve()
    if not path.is_relative_to(run.ROOT.resolve()) or hash_file(path) != digest:
        raise ValueError("Selection path or file hash changed")
    return scoped_select.check(run.read(path), root=run.ROOT)


def public_once(path, value):
    if path.exists():
        if run.read(path) != value:
            raise ValueError("Immutable O20 intent changed")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2); handle.write("\n")


def persist(settings, pack, state):
    local, public = paths(pack)
    save(local / "state.json", state)
    if state.get("status") not in CLOSED | {"needs_reconciliation"}:
        return
    target, value = public / "state.json", safe(state, settings)
    if not target.exists() or run.read(target) != value:
        save(target, value)


def account_start(name, delete_by, amount, kind):
    with resource_lock():
        record_resource(name, kind, owner_task="T78", delete_by=delete_by,
                        registry=run.ROOT / "evidence/RESOURCES.md")
        path = run.ROOT / "evidence/SPEND.md"
        raw = path.read_bytes() if path.exists() else b"# Workshop spend\n"
        marker = f"<!-- T78 O20 hosting {name} -->"
        if marker.encode() not in raw:
            addition = (f"\n\n{marker}\nO20 bounded hosting `{name}`: estimate up to USD {amount:.2f}, "
                        f"owner T78, delete by {delete_by}. This is an estimate, not an invoice. "
                        "[Dated pricing](lab00/prices.json).\n")
            path.write_bytes(raw + addition.encode())


def account_end(name, status):
    with resource_lock():
        path = run.ROOT / "evidence/RESOURCES.md"
        for row in read_registry(path):
            if row.name == name and row.owner_task == "T78" and row.status not in CLOSED:
                _mark(path, row, "deleted" if status == "deleted" else "already_absent")


def get(settings, name, runner=None):
    try:
        return deploy.get_deployment(settings, name, runner=runner, timeout=30)
    except deploy.ArmError as error:
        if not error.not_found:
            raise
        return None


def verify(settings, intent, state, value):
    expected = deploy.account_path(settings) + "/deployments/" + intent["name"]
    created = value.get("systemData", {}).get("createdAt")
    if (intent["account_sha256"] != account_hash(settings) or value.get("name") != intent["name"]
            or str(value.get("id", "")).casefold() != expected.casefold()
            or value.get("properties", {}).get("model", {}).get("name") != intent["model"]
            or value.get("properties", {}).get("model", {}).get("format") != "OpenAI-OSS"
            or value.get("sku", {}).get("name") != "GlobalStandard" or value.get("sku", {}).get("capacity") != 100
            or value.get("tags", {}).get("workshop") != "fsi-ft"
            or value.get("tags", {}).get(TAG) != canonical_hash(intent)
            or not isinstance(created, str)
            or state.get("created_at") is not None and state["created_at"] != created):
        raise ValueError("Live host is not the exact O20 deployment incarnation")
    at = datetime.fromisoformat(created.replace("Z", "+00:00")).timestamp()
    if not intent["requested_epoch"] - 60 <= at <= intent["delete_by_epoch"]:
        raise ValueError("Host creation time is outside its immutable intent")
    state["created_at"] = created
    return value


def cleanup(settings, pack, *, runner=None, sleep=time.sleep):
    local, public = paths(pack)
    intent, state = run.read(public / "intent.json"), run.read(local / "state.json")
    if intent["account_sha256"] != account_hash(settings) or state["intent_sha256"] != canonical_hash(intent):
        raise ValueError("Cleanup account or intent changed")
    value = get(settings, intent["name"], runner)
    if value is not None:
        verify(settings, intent, state, value)
        state["status"] = "deleting"
        state.setdefault("delete_requested_at", date(time.time()))
        persist(settings, pack, state)
        deploy.arm_request(settings, "DELETE", deploy.account_path(settings) + "/deployments/" + intent["name"],
                           runner=runner, timeout=30)
        until = time.monotonic() + 300
        while True:
            value = get(settings, intent["name"], runner)
            if value is None:
                break
            verify(settings, intent, state, value)
            if time.monotonic() >= until:
                raise TimeoutError("O20 deletion has not been confirmed")
            sleep(5)
    if state.get("created_at"):
        state.update(status="deleted", absent_at=date(time.time()))
    elif state.get("put_dispatched"):
        state.update(status="needs_reconciliation", absence_observed_at=date(time.time()),
                     error_type="UncertainPutNeverObserved")
    else:
        state.update(status="never_created", absent_at=date(time.time()))
    persist(settings, pack, state)
    if state["status"] in CLOSED:
        account_end(intent["name"], state["status"])
    return state


def serverless(settings, pack, selection_path, digest, *, runner=None, sleep=time.sleep):
    enabled()
    selected = selection(selection_path, digest)["tracks"][pack[0]]
    local, public = paths(pack)
    if pack == "base":
        raise ValueError("Use managed_host for the base")
    if (local / "stop.json").exists():
        raise ValueError("O20 stop marker forbids a new hosting run")
    with run.lock("o20-host-" + pack):
        path = public / "intent.json"
        if path.exists():
            intent, state = run.read(path), run.read(local / "state.json")
            if (intent["selection_sha256"] != digest or intent["model"] != selected["model"]
                    or intent["request_options"] != selected["request_options"]
                    or intent["account_sha256"] != account_hash(settings)
                    or state["intent_sha256"] != canonical_hash(intent)
                    or state["status"] in CLOSED):
                raise ValueError("Existing O20 host cannot be changed or recreated")
        else:
            name = f"fsi-r2-{pack}-o20a"
            if get(settings, name, runner) is not None:
                raise ValueError("O20 name already exists without its creation intent")
            now = time.time()
            intent = {"task": "T78", "pack": pack, "name": name, "model": selected["model"],
                      "account_sha256": account_hash(settings), "selection_sha256": digest,
                      "request_options": selected["request_options"], "requested_epoch": now,
                      "delete_by_epoch": now + LIFETIME, "delete_by": date(now + LIFETIME)}
            public_once(path, intent)
            state = {**intent, "intent_sha256": canonical_hash(intent), "status": "planned", "put_dispatched": False}
            persist(settings, pack, state)
        account_start(intent["name"], intent["delete_by"], .60, "deployment")
        try:
            if not state.get("put_dispatched") and time.time() < intent["delete_by_epoch"]:
                if get(settings, intent["name"], runner) is not None:
                    raise ValueError("O20 name appeared before dispatch")
                state.update(status="put_pending", put_dispatched=True, put_dispatched_at=date(time.time()))
                persist(settings, pack, state)
                body = {"sku": {"name": "GlobalStandard", "capacity": 100},
                        "tags": {"workshop": "fsi-ft", "owner-task": "T78", TAG: canonical_hash(intent)},
                        "properties": {"model": {"format": "OpenAI-OSS", "name": intent["model"]}}}
                try:
                    deploy.arm_request(settings, "PUT", deploy.account_path(settings) + "/deployments/" + intent["name"],
                                       body=body, runner=runner, timeout=60)
                except Exception as error:
                    state["put_error_type"] = type(error).__name__
                    persist(settings, pack, state)
            while time.time() < intent["delete_by_epoch"] - 300 and not (local / "stop.json").exists():
                enabled()
                value = get(settings, intent["name"], runner)
                if value is not None:
                    verify(settings, intent, state, value)
                    status = value.get("properties", {}).get("provisioningState")
                    if status in {"Failed", "Canceled", "Cancelled", "Deleted"}:
                        raise RuntimeError("O20 host entered a failed provisioning state")
                    state["status"] = "ready" if status == "Succeeded" else "provisioning"
                    persist(settings, pack, state)
                sleep(min(20, max(0, intent["delete_by_epoch"] - 300 - time.time())))
        finally:
            state = cleanup(settings, pack, runner=runner, sleep=sleep)
        return state


class ScopedCliCredential:
    """Select the mapped subscription, then verify its tenant in memory."""
    def __init__(self, settings):
        self.tenant = settings.tenant_id
        self.inner = managed.AzureCliCredential(subscription=settings.subscription_id, process_timeout=120)

    def get_token(self, *scopes, **kwargs):
        # az rejects --tenant together with --subscription. Bind the caller's
        # tenant here, select its subscription, and check the returned JWT.
        tenant = kwargs.pop("tenant_id", self.tenant)
        if not isinstance(tenant, str) or tenant.casefold() != self.tenant.casefold():
            raise ValueError("Credential caller named a different tenant")
        token = self.inner.get_token(*scopes, **kwargs)
        try:
            payload = token.token.split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
            tid = claims.get("tid") if isinstance(claims, dict) else None
        except (AttributeError, IndexError, TypeError, ValueError, UnicodeDecodeError):
            raise ValueError("Subscription credential returned malformed tenant claims") from None
        if not isinstance(tid, str) or tid.casefold() != self.tenant.casefold():
            raise ValueError("Subscription credential returned a different or missing tenant")
        return token


class ScopedManagedArm(managed.ManagedArm):
    """Use the inherited CLI profile without changing process environment."""
    def __init__(self, settings):
        self.settings = settings
        self.token = managed.get_bearer_token_provider(
            ScopedCliCredential(settings),
            "https://management.azure.com/.default")
        self.client = managed.httpx.Client(timeout=60, follow_redirects=False)
        self.collection = f"https://management.azure.com{settings.account_resource_id}/managedComputeDeployments"
        self.url = self.collection + "/" + managed.NAME


class StopRequested(RuntimeError):
    pass


def configure_managed():
    local, public = paths("base")
    managed.NAME, managed.OWNER_TASK, managed.MAX_ACCELERATORS = "fsi-lab00-r2-base-o20a", "T78", 1
    managed.PUBLIC_RECEIPT = local / "managed-shadow.json"
    return local, public


def managed_host(settings, selection_path, digest):
    # The receipt lock protects individual writes, not GET/PUT admission.
    # Hold one process lock for the entire lifecycle, as for serverless hosts.
    enabled()
    with run.lock("o20-host-base"):
        return _managed_host(settings, selection_path, digest)


def _managed_host(settings, selection_path, digest):
    enabled()
    selection(selection_path, digest)
    local, public = configure_managed()
    if (local / "stop.json").exists():
        raise ValueError("O20 stop marker forbids a new hosting run")
    arm = ScopedManagedArm(settings)
    path, registry = local / "managed.json", run.ROOT / "evidence/RESOURCES.md"
    stopped = False
    def pause(seconds):
        nonlocal stopped
        if not stopped:
            try:
                enabled()
                if (local / "stop.json").exists():
                    raise StopRequested("O20 measurement requested early cleanup")
            except BaseException:
                stopped = True
                raise
        time.sleep(seconds)
    try:
        receipt = managed.prepare_receipt(path, settings, lifetime_seconds=LIFETIME)
        account_start(managed.NAME, receipt["delete_by"], 7.90, managed.RESOURCE_TYPE)
        try:
            return managed.run_bounded(arm, path, registry, lifetime_seconds=LIFETIME, sleep=pause)
        except StopRequested:
            return managed.read_receipt(path)
    finally:
        arm.close()
        if path.exists():
            value = managed.sanitized(managed.read_receipt(path), settings)
            if value.get("status") in managed.CLOSED_STATUSES | {"rejected", "cleanup_unconfirmed"}:
                save(public / "managed.json", value)


def main():
    enabled()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "request-stop", "delete"))
    parser.add_argument("--pack", choices=PACKS, required=True)
    parser.add_argument("--selection", type=Path, default=run.PUBLIC / "o20-selection.json")
    parser.add_argument("--selection-sha256")
    args = parser.parse_args()
    local, public = paths(args.pack)
    if args.action == "request-stop":
        save(local / "stop.json", {"task": "T78", "at": date(time.time())})
        print(json.dumps({"status": "stop_requested", "pack": args.pack}))
        return
    from fsi_ft.config import Settings
    settings = Settings.load(run.ROOT / ".env")
    if args.action == "run":
        if not args.selection_sha256:
            raise ValueError("A frozen selection file SHA-256 is required")
        result = (managed_host(settings, args.selection, args.selection_sha256) if args.pack == "base" else
                  serverless(settings, args.pack, args.selection, args.selection_sha256))
    elif args.pack == "base":
        configure_managed()
        arm = ScopedManagedArm(settings)
        try:
            result = managed.delete_owned(arm, local / "managed.json", run.ROOT / "evidence/RESOURCES.md")
            save(public / "managed.json", managed.sanitized(result, settings))
        finally:
            arm.close()
    else:
        with run.lock("o20-host-" + args.pack):
            result = cleanup(settings, args.pack)
    print(json.dumps({"status": result.get("status"), "pack": args.pack}))


if __name__ == "__main__":
    main()
