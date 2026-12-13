"""Exact-owned temporary serving for T78 pilot validation only.

Start ``watch`` in an independent durable job before ``validate-candidate``.
An intent precedes PUT, an unknown PUT is never repeated, and both worker and
watcher clean up exact owned incarnations. No held-out data is accepted here.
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
import subprocess
import time
from types import SimpleNamespace

from fsi_ft import deploy
from fsi_ft.cleanup import record_resource, read_registry, _mark
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, safe, save, stamp
from labs.lab01.live import account_hash
from labs.lab04.run_cloud import resource_lock
from . import infer, run
from .model_identity import training_model_matches

SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()
LIFETIME_SECONDS = 2 * 3600
# A2 took at most 1,594 seconds from its first reservation to publication.
# Add 25% plus 180 seconds for cleanup, then round up to five minutes: 40m.
# Evidence: serving/a-extract-e2-lr03/configuration-timing.json.
# This is admission headroom, not permission to renew the original expiry.
VALIDATION_CONFIGURATION_SECONDS = 40 * 60
HOSTING_USD_PER_HOUR = .30
INTENT_TAG = "fsi-ft-intent"
TERMINAL = {"deleted", "never_created"}


class NeedsReconciliation(RuntimeError):
    pass


class ServingBusy(RuntimeError):
    pass


@contextmanager
def mutation_lock(cid):
    manager = run.lock("serving-" + cid)
    try:
        manager.__enter__()
    except OSError as exc:
        raise ServingBusy("Another worker owns this candidate mutation lock") from exc
    try:
        yield
    finally:
        manager.__exit__(None, None, None)


@contextmanager
def wait_mutation_lock(cid, *, deadline):
    """Retry acquisition only; never replay anything executed while holding it."""
    while time.time() < deadline:
        enabled()
        manager = mutation_lock(cid)
        try:
            manager.__enter__()
        except ServingBusy:
            remaining = deadline - time.time()
            if remaining > 0:
                time.sleep(min(1.0, remaining))
            continue
        break
    else:
        raise TimeoutError("Candidate mutation lock remained busy until its bounded deadline")
    try:
        if time.time() >= deadline:
            raise TimeoutError("Candidate mutation lock was acquired after its bounded deadline")
        yield
    finally:
        manager.__exit__(None, None, None)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def paths(cid):
    if not re.fullmatch(r"(?:a-extract|b-code)-e[123]-lr03", cid):
        raise ValueError("Only initial-grid pilot candidates may use temporary serving")
    return run.LOCAL / "serving" / cid, run.PUBLIC / "serving" / cid


def _error(exc):
    return {"type": type(exc).__name__, "error_code": getattr(exc, "error_code", None)}


def _once(path, value):
    if path.exists():
        if read(path) != value:
            raise ValueError("Immutable serving source or intent changed")
        return
    save(path, value)


def artifact(settings, pack, epochs):
    cid = run.candidate_id(pack, epochs)
    _, public = paths(cid)
    spec = run.recipe()
    submitted = read(run.PUBLIC / "training" / cid / "submit.json")
    snapshot = public / "source-status.json"
    status = read(snapshot if snapshot.exists() else run.PUBLIC / "training" / cid / "status.json")
    expected_hp = {"n_epochs": epochs, "learning_rate_multiplier": .3}
    if (submitted.get("candidate_id") != cid or submitted.get("pack") != pack
            or submitted.get("account_sha256") != account_hash(settings)
            or submitted.get("recipe_sha256") != hash_file(run.PUBLIC / "recipe.json")
            or submitted.get("hyperparameters") != expected_hp
            or status.get("id") != submitted["response"]["id"]
            or status.get("training_file") != submitted.get("training_file")
            or status.get("validation_file") != submitted.get("validation_file")
            or not training_model_matches(spec["model"], submitted["response"].get("model"), status.get("model"))
            or status.get("status") != "succeeded"
            or not isinstance(status.get("fine_tuned_model"), str) or not status["fine_tuned_model"].strip()):
        raise ValueError("Temporary serving needs a successful, exact owned training artifact")
    _once(public / "source-submit.json", submitted)
    _once(snapshot, status)
    return {"candidate_id": cid, "pack": pack, "epochs": epochs,
            "name": f"fsi-r2-{pack}-e{epochs}-78a1", "model": status["fine_tuned_model"],
            "job_id": status["id"], "account_sha256": account_hash(settings),
            "recipe_sha256": hash_file(run.PUBLIC / "recipe.json"),
            "submit_sha256": hash_file(public / "source-submit.json"),
            "status_sha256": hash_file(snapshot)}


def persist(cid, state, settings):
    local, public = paths(cid)
    save(local / "state.json", state)
    # Cleanup polls may see the same state many times. Do not reset the
    # repository's quiet clock for an unchanged public lifecycle receipt.
    path, value = public / "state.json", safe(state, settings)
    if not path.exists() or read(path) != value:
        save(path, value)


def load_intent(cid, settings):
    local, public = paths(cid)
    intent = read(public / "intent.json")
    state = read(local / "state.json")
    if (intent.get("candidate_id") != cid or intent.get("account_sha256") != account_hash(settings)
            or state.get("intent_sha256") != canonical_hash(intent)
            or hash_file(public / "source-submit.json") != intent.get("submit_sha256")
            or hash_file(public / "source-status.json") != intent.get("status_sha256")):
        raise ValueError("Serving journal/source ownership changed")
    status = read(public / "source-status.json")
    if status.get("fine_tuned_model") != intent["model"] or status.get("id") != intent["job_id"]:
        raise ValueError("Serving model differs from archived training artifact")
    return intent, state


def check_guard(settings, recipe_sha):
    guard = read(run.LOCAL / "serving/guard.json")
    now = time.time()
    observed = datetime.fromisoformat(guard["at"].replace("Z", "+00:00")).timestamp()
    if (guard.get("status") != "running" or guard.get("ready_for_admission") is not True
            or guard.get("account_sha256") != account_hash(settings)
            or guard.get("recipe_sha256") != recipe_sha or guard.get("source_sha256") != SOURCE_SHA256
            or not 0 <= now - observed <= 90 or guard.get("deadline_epoch", 0) - now < LIFETIME_SECONDS + 300):
        raise ValueError("Independent serving watcher is stale, mismatched or too near its deadline")
    if SOURCE_SHA256 != hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest():
        raise ValueError("Serving worker is not running the current reviewed source")


def reserve_hosting(cid, recipe_sha):
    allowance = read(run.PUBLIC / "allowance.json")
    maximum = allowance.get("hosting_usd")
    if (allowance.get("task") != "T78" or allowance.get("recipe_sha256") != recipe_sha
            or type(maximum) not in (int, float) or not math.isfinite(maximum) or maximum <= 0):
        raise ValueError("Hosting allowance must bind this recipe and a finite reserve")
    with run.lock("serving-reservations"):
        path = run.PUBLIC / "serving/reservations.json"
        value = read(path) if path.exists() else {"recipe_sha256": recipe_sha, "candidates": {}}
        if value["recipe_sha256"] != recipe_sha:
            raise ValueError("Hosting reservations belong to another recipe")
        value["candidates"][cid] = LIFETIME_SECONDS / 3600 * HOSTING_USD_PER_HOUR
        if sum(value["candidates"].values()) > maximum:
            raise ValueError("Cumulative pilot hosting allowance exhausted")
        save(path, value)


def await_guard(settings, recipe_sha):
    end = time.monotonic() + 120
    while True:
        enabled()
        try:
            check_guard(settings, recipe_sha)
            return
        except (ValueError, FileNotFoundError):
            if time.monotonic() >= end:
                raise
            time.sleep(5)


def verify_live(settings, intent, state, value):
    expected_id = deploy.account_path(settings) + "/deployments/" + intent["name"]
    props = value.get("properties", {})
    if (value.get("name") != intent["name"] or str(value.get("id", "")).casefold() != expected_id.casefold()
            or props.get("model", {}).get("name") != intent["model"]
            or props.get("model", {}).get("format") != "OpenAI-OSS"
            or value.get("tags", {}).get("workshop") != "fsi-ft"
            or value.get("tags", {}).get(INTENT_TAG) != canonical_hash(intent)
            or value.get("sku", {}).get("name") != "GlobalStandard"
            or value.get("sku", {}).get("capacity") != 100):
        raise ValueError("Live deployment is not the exact owned pilot artifact")
    created = value.get("systemData", {}).get("createdAt")
    if state.get("created_at") is not None and created != state["created_at"]:
        raise ValueError("Deployment incarnation changed")
    if created is not None:
        at = datetime.fromisoformat(created.replace("Z", "+00:00")).timestamp()
        if not intent["requested_epoch"] - 60 <= at <= time.time() + 60:
            raise ValueError("Deployment creation time falls outside this serving intent")
        state["created_at"] = created
    state["observed_owned"] = True
    return value


def _get(settings, intent, state, *, runner=None):
    try:
        value = deploy.get_deployment(settings, intent["name"], runner=runner, timeout=45)
    except deploy.ArmError as exc:
        if exc.not_found:
            return None
        raise
    return verify_live(settings, intent, state, value)


def _scoped_runner(settings, intent, state, *, runner=None, allow_put=False):
    """Attach an incarnation tag while keeping the shared ARM helper contract."""
    delegate = runner or subprocess.run

    def execute(command, **kwargs):
        method = command[command.index("--method") + 1]
        if method == "PUT":
            if not allow_put or state.get("put_dispatched") or time.time() >= intent["delete_by_epoch"]:
                raise NeedsReconciliation("PUT cannot be replayed or dispatched after expiry")
            await_guard(settings, intent["recipe_sha256"])
            if time.time() >= intent["delete_by_epoch"]:
                raise NeedsReconciliation("PUT cannot be dispatched after expiry")
            body_path = Path(command[command.index("--body") + 1][1:])
            body = read(body_path)
            if body.get("properties", {}).get("model", {}).get("name") != intent["model"]:
                raise ValueError("Unexpected deployment payload")
            body["tags"].update({INTENT_TAG: canonical_hash(intent), "owner-task": "T78"})
            body_path.write_text(json.dumps(body), encoding="utf-8")
            state.update(status="put_pending", put_dispatched=True, put_dispatched_at=stamp())
            persist(intent["candidate_id"], state, settings)
        elif method == "DELETE":
            current = _get(settings, intent, state, runner=delegate)
            if current is None:
                return subprocess.CompletedProcess(command, 0, "{}", "")
        return delegate(command, **kwargs)

    return execute


def create_or_reconcile(settings, pack, epochs, *, runner=None, timeout=900):
    enabled()
    source = artifact(settings, pack, epochs)
    cid = source["candidate_id"]
    local, public = paths(cid)
    end = time.time() + timeout
    if (public / "intent.json").exists():
        end = min(end, read(public / "intent.json")["delete_by_epoch"] - 180)
        if time.time() >= end:
            raise NeedsReconciliation("Candidate provisioning window expired; never recreate its validation incarnation")
    with wait_mutation_lock(cid, deadline=end):
        if (public / "intent.json").exists():
            intent, state = load_intent(cid, settings)
            if any(intent.get(k) != value for k, value in source.items()):
                raise ValueError("Serving intent belongs to another recipe or artifact")
        else:
            await_guard(settings, source["recipe_sha256"])
            reserve_hosting(cid, source["recipe_sha256"])
            # Never adopt any resource that preceded our immutable intent.
            try:
                deploy.get_deployment(settings, source["name"], runner=runner, timeout=45)
            except deploy.ArmError as exc:
                if not exc.not_found:
                    raise
            else:
                raise ValueError("Candidate deployment name already exists without this intent")
            now = time.time()
            intent = {**source, "requested_at": datetime.fromtimestamp(now, UTC).isoformat(),
                      "requested_epoch": now, "delete_by_epoch": now + LIFETIME_SECONDS,
                      "delete_by": datetime.fromtimestamp(now + LIFETIME_SECONDS, UTC).isoformat(),
                      "hosting_rate_usd_per_hour": HOSTING_USD_PER_HOUR,
                      "hosting_price_source": "https://azure.microsoft.com/en-us/pricing/details/azure-openai/"}
            _once(public / "intent.json", intent)
            state = {"intent_sha256": canonical_hash(intent), "status": "prepared", "put_dispatched": False,
                     "observed_owned": False}
            persist(cid, state, settings)
            with resource_lock():
                record_resource(intent["name"], "deployment", owner_task="T78", delete_by=intent["delete_by"],
                                registry=run.ROOT / "evidence/RESOURCES.md")
        if state["status"] in TERMINAL:
            raise NeedsReconciliation("This candidate was cleaned up; never recreate its validation incarnation")
        if time.time() >= intent["delete_by_epoch"]:
            raise NeedsReconciliation("Candidate deployment lifetime expired")
        try:
            if state.get("put_dispatched"):
                value = _get(settings, intent, state, runner=runner)
                if value is None:
                    state["status"] = "put_unknown_absent"
                    raise NeedsReconciliation("Uncertain prior PUT is currently absent; GET-only reconciliation required")
            else:
                value = deploy.create_deployment(settings, intent["name"], model=intent["model"],
                    model_format="OpenAI-OSS", sku="GlobalStandard", capacity=100, wait=False,
                    runner=_scoped_runner(settings, intent, state, runner=runner, allow_put=True))
                # Some PUT responses omit resource fields. A following exact GET
                # is the authority before serving, never the requested model.
                value = _get(settings, intent, state, runner=runner)
                if value is None:
                    state["status"] = "put_pending"
            state["status"] = "ready" if value and value.get("properties", {}).get("provisioningState") == "Succeeded" else "creating"
            persist(cid, state, settings)
        except Exception as exc:
            state.update(status="needs_reconciliation", error=_error(exc))
            persist(cid, state, settings)
            raise
    # Release the mutation lock while provisioning so the independent watcher
    # can enforce expiry even if the worker is stopped here.
    end = min(end, intent["delete_by_epoch"] - 180)
    while time.time() < end:
        enabled()
        with wait_mutation_lock(cid, deadline=end):
            intent, state = load_intent(cid, settings)
            value = _get(settings, intent, state, runner=runner)
            if value is not None:
                status = value.get("properties", {}).get("provisioningState")
                state["status"] = "ready" if status == "Succeeded" else "creating"
                persist(cid, state, settings)
                if status == "Succeeded":
                    return intent
                if status in {"Failed", "Canceled", "Cancelled", "Deleted"}:
                    raise NeedsReconciliation("Owned deployment entered a failed provisioning state")
        time.sleep(10)
    raise TimeoutError("Pilot deployment not ready within its bounded provisioning window")


def _account_cleanup(settings, intent, state):
    with resource_lock():
        registry = run.ROOT / "evidence/RESOURCES.md"
        for item in read_registry(registry):
            if item.name == intent["name"] and item.owner_task == "T78" and item.status not in {"deleted", "already_absent"}:
                _mark(registry, item, "deleted" if state["status"] == "deleted" else "already_absent")
        ledger = run.ROOT / "evidence/SPEND.md"
        marker = f"<!-- T78 temporary serving {intent['candidate_id']} -->"
        text = ledger.read_text(encoding="utf-8") if ledger.exists() else "# Workshop spend ledger\n"
        if marker not in text:
            text += (f"\n\n{marker}\nTemporary pilot `{intent['name']}` was confirmed absent at {state['absent_at']}. "
                     f"Observed lifetime estimate: {state['lifetime_seconds'] / 3600:.6f} hours at USD 0.30/hour, "
                     f"**USD {state['estimated_hosting_usd']:.6f}**. Basis: {state['lifetime_basis']}; not an invoice. "
                     f"Owner T78. [Receipt](round2/serving/{intent['candidate_id']}/state.json), "
                     "[dated pricing](lab00/prices.json).\n")
            ledger.parent.mkdir(parents=True, exist_ok=True)
            ledger.write_text(text, encoding="utf-8")


def cleanup(settings, cid, *, force=False, runner=None, wait_for_lock=False):
    enabled()
    _, public = paths(cid)
    if not (public / "intent.json").exists():
        return {"status": "no_intent"}
    manager = mutation_lock(cid)
    if wait_for_lock:
        # Waiting never extends the immutable resource lifetime. After expiry,
        # try once and leave a busy candidate to its independent watcher.
        deadline = min(time.time() + 60, read(public / "intent.json")["delete_by_epoch"])
        if deadline > time.time():
            manager = wait_mutation_lock(cid, deadline=deadline)
    with manager:
        intent, state = load_intent(cid, settings)
        if state["status"] in TERMINAL:
            _account_cleanup(settings, intent, state)
            return state
        value = _get(settings, intent, state, runner=runner)
        if value is None and not state.get("put_dispatched") and not force and time.time() < intent["delete_by_epoch"]:
            return state
        if value is not None and (force or time.time() >= intent["delete_by_epoch"]):
            state["status"] = "deleting"
            state.setdefault("deletion_requested_at", stamp())
            persist(cid, state, settings)
            result = deploy.delete_deployment(settings, intent["name"], runner=_scoped_runner(settings, intent, state, runner=runner),
                                              timeout=300, poll_interval=10)
            if result.get("status") not in {"deleted", "already_absent"}:
                raise NeedsReconciliation("Deletion not confirmed")
            value = _get(settings, intent, state, runner=runner)
        if value is None:
            if state.get("put_dispatched") and not state.get("observed_owned"):
                # A delayed accepted PUT can still appear. Keep its exact name
                # under the watcher; current absence does not erase ambiguity.
                state["status"] = "put_unknown_absent"
                state.setdefault("absence_observed_at", stamp())
            else:
                now = time.time()
                start = (datetime.fromisoformat(state["created_at"].replace("Z", "+00:00")).timestamp()
                         if state.get("created_at") else intent["requested_epoch"])
                seconds = max(0, now - start) if state.get("observed_owned") else 0.0
                state.update(status="deleted" if state.get("observed_owned") else "never_created", absent_at=stamp(),
                             lifetime_seconds=seconds, estimated_hosting_usd=seconds / 3600 * HOSTING_USD_PER_HOUR,
                             lifetime_basis="ARM createdAt to confirmed absence" if state.get("created_at") else "request to confirmed absence proxy")
                _account_cleanup(settings, intent, state)
        persist(cid, state, settings)
        return state


def validate_candidate(settings, pack, epochs, *, runner=None):
    enabled()
    cid = run.candidate_id(pack, epochs)
    _, public = paths(cid)
    with run.lock("validation-worker-" + cid):
        source = artifact(settings, pack, epochs)
        done = public / "validation.json"
        if done.exists() and read(done).get("status") == "complete":
            receipt = read(done)
            if receipt.get("source") != source:
                raise ValueError("Completed validation belongs to another artifact")
            for effort in ("medium", "high"):
                item = receipt["configurations"][effort]
                expected = run.PUBLIC / pack / "validation" / f"{cid}-{effort}-8192.json"
                if item["path"] != expected.relative_to(run.ROOT).as_posix() or hash_file(expected) != item["sha256"]:
                    raise ValueError("Completed validation evidence changed")
            cleanup(settings, cid, force=True, runner=runner, wait_for_lock=True)
            return receipt
        receipt = {"source": source, "status": "running", "started_at": stamp(), "configurations": {}}
        if done.exists():
            old = read(done)
            if old.get("source") != source:
                raise ValueError("Validation receipt artifact changed")
            receipt = old
        save(done, receipt)
        try:
            intent = create_or_reconcile(settings, pack, epochs, runner=runner)
            for effort in ("medium", "high"):
                if intent["delete_by_epoch"] - time.time() < VALIDATION_CONFIGURATION_SECONDS:
                    raise NeedsReconciliation(
                        "Insufficient owned lifetime: a full validation configuration needs 40 minutes including margin")
                args = SimpleNamespace(pack=pack, deployment=intent["name"], key=f"{cid}-{effort}-8192",
                    reasoning_effort=effort, max_completion_tokens=8192, samples=1, max_cost_usd=1.0,
                    limit=None, concurrency=4, expected_model=intent["model"])
                result = infer.run_validation(args, settings=settings, root=run.ROOT)
                if result.get("complete") is not True:
                    raise NeedsReconciliation("Validation configuration is incomplete")
                path = run.PUBLIC / pack / "validation" / (args.key + ".json")
                receipt["configurations"][effort] = {"path": path.relative_to(run.ROOT).as_posix(),
                    "sha256": hash_file(path), "contract_sha256": result["contract_sha256"],
                    "rows_sha256": result["rows_sha256"], "summary": result["summary"]}
                save(done, receipt)
            receipt.update(status="complete", completed_at=stamp())
        except Exception as exc:
            receipt.update(status="needs_reconciliation", error=_error(exc), stopped_at=stamp())
            raise
        finally:
            try:
                cleaned = cleanup(settings, cid, force=True, runner=runner, wait_for_lock=True)
                receipt["cleanup_status"] = cleaned["status"]
                if cleaned["status"] not in TERMINAL | {"no_intent"}:
                    receipt["status"] = "needs_reconciliation"
            except Exception as exc:
                receipt.update(status="needs_reconciliation", cleanup_error=_error(exc))
            save(done, receipt)
        return receipt


def watch(settings, *, hours=4, poll_seconds=20, once=False):
    if type(hours) not in (int, float) or not math.isfinite(hours) or not 2.25 <= hours <= 72:
        raise ValueError("Serving watcher duration must be between 2.25 and 72 hours")
    if type(poll_seconds) not in (int, float) or not 1 <= poll_seconds <= 60:
        raise ValueError("Watcher polling interval must be 1 to 60 seconds")
    enabled()
    recipe_sha = hash_file(run.PUBLIC / "recipe.json")
    deadline = time.time() + hours * 3600
    path = run.LOCAL / "serving/guard.json"
    with run.lock("serving-watcher"):
        def heartbeat(status, ready, errors):
            value = {"at": stamp(), "status": status, "ready_for_admission": ready,
                     "recipe_sha256": recipe_sha, "account_sha256": account_hash(settings),
                     "source_sha256": SOURCE_SHA256, "deadline_epoch": deadline, "errors": errors}
            save(path, value)
            return value
        try:
            while time.time() < deadline:
                enabled()
                heartbeat("running", False, [])
                errors = []
                for intent_path in (run.PUBLIC / "serving").glob("*/intent.json"):
                    cid = intent_path.parent.name
                    try:
                        intent = read(intent_path)
                        if intent.get("recipe_sha256") != recipe_sha:
                            raise ValueError("Serving intent belongs to another frozen recipe")
                        cleanup(settings, cid)
                    except ServingBusy:
                        # A worker owns the bounded mutation lock. Skip this
                        # iteration; never race its PUT or cleanup operation.
                        continue
                    except Exception as exc:
                        errors.append({"candidate_id": cid, **_error(exc)})
                ready = (not errors and hash_file(run.PUBLIC / "recipe.json") == recipe_sha
                         and deadline - time.time() > LIFETIME_SECONDS + 300)
                value = heartbeat("running", ready, errors)
                if once:
                    return value
                time.sleep(min(poll_seconds, max(0, deadline - time.time())))
        finally:
            unresolved = []
            for state_path in (run.LOCAL / "serving").glob("*/state.json"):
                try:
                    if read(state_path).get("status") not in TERMINAL:
                        unresolved.append({"candidate_id": state_path.parent.name, "type": "UnresolvedServingIntent"})
                except Exception as exc:
                    unresolved.append({"candidate_id": state_path.parent.name, **_error(exc)})
            heartbeat("needs_reconciliation" if unresolved else "stopped", False, unresolved)
    return read(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("watch", "validate-candidate", "cleanup"))
    parser.add_argument("--pack", choices=run.PILOTS)
    parser.add_argument("--epochs", type=int, choices=(1, 2, 3))
    parser.add_argument("--hours", type=float, default=4)
    args = parser.parse_args()
    enabled()
    from fsi_ft.config import Settings
    settings = Settings.load()
    try:
        if args.action == "watch":
            result = watch(settings, hours=args.hours)
        elif args.action == "cleanup":
            result = cleanup(settings, run.candidate_id(args.pack, args.epochs), force=True)
        else:
            result = validate_candidate(settings, args.pack, args.epochs)
        print(json.dumps({"status": result.get("status"), "action": args.action}), flush=True)
        return 0 if result.get("status") in TERMINAL | {"complete", "stopped", "no_intent"} else 2
    except Exception as exc:
        print(json.dumps({"status": "needs_reconciliation", "error": _error(exc)}), flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
