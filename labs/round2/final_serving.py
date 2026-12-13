"""Selected round-2 serverless lifecycle; no inference or held-out loader.

This library has no create CLI. The owner must separately validate the guard,
workload and spending plan before calling create_or_reconcile. A successful
pilot gate permits calibration deployment; freeze_eval still requires each
final pack's own 200-item gate before any held-out capture.
"""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlsplit

from fsi_ft import deploy
from fsi_ft.cleanup import record_resource, read_registry, _mark
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, safe, save, stamp
from labs.lab01.live import account_hash
from labs.lab04.run_cloud import resource_lock
from . import run, select
from .model_identity import training_model_matches

MAX_LIFETIME_SECONDS = 4 * 3600
RATE = .30
INTENT_TAG = "fsi-ft-final-intent"
MONITOR = "t78-round2-final-safety"
TERMINAL = {"deleted", "never_created"}
SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()
LOADED_DEPENDENCIES = {name: hashlib.sha256(Path(__file__).with_name(name + ".py")
                       .read_text(encoding="utf-8").encode()).hexdigest()
                       for name in ("run", "select", "model_identity")}


class NeedsReconciliation(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, *, minimum=0):
    return type(value) in (int, float) and math.isfinite(value) and value >= minimum


def paths(pack):
    require(pack in run.PACKS, "Unknown final pack")
    return run.LOCAL / "final-serving" / pack, run.PUBLIC / "final-serving" / pack


def immutable(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(run.read(path) == value, "Immutable final serving receipt changed")
        return
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.write("\n"); handle.flush(); os.fsync(handle.fileno())


def sources():
    from . import final_serving_guard
    values = {name: hashlib.sha256((run.ROOT / "labs/round2" / (name + ".py"))
              .read_text(encoding="utf-8").encode()).hexdigest()
              for name in ("final_serving", "final_serving_guard", *LOADED_DEPENDENCIES)}
    expected = {**LOADED_DEPENDENCIES, "final_serving": SOURCE_SHA256,
                "final_serving_guard": final_serving_guard.SOURCE_SHA256}
    require(values == expected, "Final lifecycle source changed after import")
    return values


def workload(plan, chosen):
    """Check an explicit conservative time envelope, not a promise of duration.

    Input ceilings are checked again against every actual request by the
    dispatch admission method. No test data is opened to size this envelope.
    The implemented capture runner is serial. latency_seconds must estimate
    its complete serial dispatch path, including live identity/ownership
    checks, lifecycle and budget checks, inference and response persistence.
    It is not just the model's service latency.
    """
    keys = {"request_count", "input_token_ceiling", "output_token_cap", "requests_per_minute",
            "tokens_per_minute", "concurrency", "latency_seconds", "provision_seconds",
            "cleanup_seconds", "lifetime_seconds", "capacity", "managed_gpu_reserve_usd"}
    require(isinstance(plan, dict) and set(plan) == keys, "Use the explicit final workload plan")
    for key in keys:
        require(number(plan[key], minimum=1 if key != "managed_gpu_reserve_usd" else 0), "Invalid workload " + key)
    require(plan["request_count"] == 1240 and type(plan["request_count"]) is int,
            "Final workload must cover 400 calibration and 840 held-out samples")
    require(all(type(plan[k]) is int for k in ("input_token_ceiling", "output_token_cap", "concurrency", "capacity")),
            "Token, worker and capacity counts must be integers")
    require(plan["concurrency"] == 1, "Final workload requires concurrency=1 until a bounded concurrent runner is reviewed")
    require(1 <= plan["capacity"] <= 1000, "Final capacity is outside the explicit supported range")
    require(plan["output_token_cap"] == chosen["request_options"]["max_completion_tokens"]
            and 1800 <= plan["lifetime_seconds"] <= MAX_LIFETIME_SECONDS
            and plan["provision_seconds"] >= 900 and plan["cleanup_seconds"] >= 600,
            "Final workload needs selected output cap, startup/cleanup margins and at most four hours")
    # Reserve the forecast's separate four-hour one-A100 envelope. It stays
    # reserved even though this helper neither creates nor owns that GPU.
    require(plan["managed_gpu_reserve_usd"] >= 15.80,
            "Hosting plan must retain at least the separately recorded USD15.80 Managed Compute envelope")
    interval = max(1., 60 / plan["requests_per_minute"],
                   (plan["input_token_ceiling"] + plan["output_token_cap"]) * 60 / plan["tokens_per_minute"])
    estimated = (plan["request_count"] * (interval + plan["latency_seconds"])
                 + plan["provision_seconds"] + plan["cleanup_seconds"])
    require(estimated <= plan["lifetime_seconds"], "Explicit workload estimate does not fit the original final lifetime")
    return {**plan, "estimated_required_seconds": estimated, "dispatch_spacing_seconds": interval,
            "hosting_reservation_usd": plan["lifetime_seconds"] / 3600 * RATE,
            "latency_estimate_scope": "Complete serial dispatch path, including live identity/ownership checks, lifecycle/budget checks, inference and response persistence; not model service latency alone",
            "estimate_note": "Conservative serial workload scenario; not measured completion or a billing guarantee"}


def selected_artifact(settings, pack):
    paths(pack)
    spec = run.recipe()
    selection = run.read(run.PUBLIC / "selection.json")
    select.check(selection, root=run.ROOT)
    chosen = selection["tracks"][pack[0]]
    require(chosen.get("eligible") is True and chosen.get("validation_n") == 200
            and type(chosen.get("invalid_n")) is int and 0 <= chosen["invalid_n"] < 2,
            "Final creation requires the selected pilot's measured validation gate")
    cid = run.candidate_id(pack, chosen["epochs"])
    folder = run.PUBLIC / "training" / cid
    admission = run.read(folder / "submit.json")
    status = run.read(folder / "status.json")
    hp = {"n_epochs": chosen["epochs"], "learning_rate_multiplier": chosen["learning_rate_multiplier"]}
    require(admission.get("candidate_id") == cid and admission.get("pack") == pack
            and admission.get("account_sha256") == account_hash(settings)
            and admission.get("recipe_sha256") == hash_file(run.PUBLIC / "recipe.json")
            and admission.get("hyperparameters") == hp
            and status.get("id") == admission.get("response", {}).get("id")
            and status.get("training_file") == admission.get("training_file")
            and status.get("validation_file") == admission.get("validation_file")
            and status.get("status") == "succeeded"
            and all(status.get("hyperparameters", {}).get(k) == v for k, v in hp.items())
            and training_model_matches(spec["model"], admission.get("response", {}).get("model"), status.get("model"))
            and isinstance(status.get("fine_tuned_model"), str)
            and re.fullmatch(r"gpt-oss-20b-\d+\.ft-[A-Za-z0-9_.-]+", status["fine_tuned_model"]),
            "Final serving needs the exact successful selected training artifact")
    require(pack not in run.PILOTS or status["id"] == chosen["job_id"], "Pilot final is not the selected job")
    require(not (folder / "operational-cancellation.json").exists(), "Interrupted training needs disposition")
    return {"pack": pack, "candidate_id": cid, "epochs": chosen["epochs"],
            "name": f"fsi-r2-final-{pack}-e{chosen['epochs']}-78a1", "model": status["fine_tuned_model"],
            "job_id": status["id"], "account_sha256": account_hash(settings),
            "recipe_sha256": hash_file(run.PUBLIC / "recipe.json"),
            "selection_sha256": hash_file(run.PUBLIC / "selection.json"),
            "request_options": chosen["request_options"], "admission": admission, "training_status": status}, chosen


def prepare(settings, pack, plan):
    """Offline preparation only. No resource, paid call or hosting reservation."""
    source, chosen = selected_artifact(settings, pack)
    return {"task": "T78", "role": "round2", **source, "workload": workload(plan, chosen)}


def persist(settings, pack, state):
    local, public = paths(pack)
    save(local / "state.json", state)
    path, value = public / "state.json", safe(state, settings)
    if not path.exists() or run.read(path) != value:
        save(path, value)


def load(settings, pack):
    local, public = paths(pack)
    intent, state = run.read(public / "intent.json"), run.read(local / "state.json")
    require(intent.get("pack") == pack and intent.get("task") == "T78" and intent.get("role") == "round2"
            and intent.get("account_sha256") == account_hash(settings)
            and state.get("intent_sha256") == canonical_hash(intent)
            and intent.get("delete_by_epoch") == intent["requested_epoch"] + intent["workload"]["lifetime_seconds"]
            and 0 < intent["workload"]["lifetime_seconds"] <= MAX_LIFETIME_SECONDS,
            "Final ownership, incarnation journal or fixed deadline differs")
    for name in ("selection", "source-submit", "source-status"):
        require(hash_file(public / (name + ".json")) == intent["sources_sha256"][name],
                "Final immutable source snapshot changed")
    status = run.read(public / "source-status.json")
    require(status.get("id") == intent["job_id"] and status.get("fine_tuned_model") == intent["model"],
            "Final model differs from its successful snapshot")
    return intent, state


def reserve_hosting(pack, prepared):
    """Same ledger and lock as pilot serving, including the retained GPU envelope."""
    allowance = run.read(run.PUBLIC / "allowance.json")
    require(allowance.get("task") == "T78" and allowance.get("recipe_sha256") == prepared["recipe_sha256"]
            and number(allowance.get("hosting_usd"), minimum=.01), "Missing matching final hosting allowance")
    with run.lock("serving-reservations"):
        path = run.PUBLIC / "serving/reservations.json"
        value = run.read(path) if path.exists() else {"recipe_sha256": prepared["recipe_sha256"], "candidates": {}}
        require(value.get("recipe_sha256") == prepared["recipe_sha256"] and isinstance(value.get("candidates"), dict),
                "Hosting ledger belongs to another recipe")
        amounts = value["candidates"]
        require(all(number(v) for v in amounts.values()), "Invalid historical hosting reservation")
        additions = {"final/managed-gpu-envelope": prepared["workload"]["managed_gpu_reserve_usd"],
                     "final/" + pack: prepared["workload"]["hosting_reservation_usd"]}
        require(all(k not in amounts or amounts[k] == v for k, v in additions.items()), "Fixed hosting reserve changed")
        amounts.update(additions)
        require(sum(amounts.values()) <= allowance["hosting_usd"], "Cumulative pilot, final and GPU hosting allowance exhausted")
        save(path, value)


def check_coverage(settings, recipe_sha, seconds):
    """No callback can waive this read of actual independent monitor receipts."""
    from .final_serving_guard import check_coverage as check
    return check(settings, recipe_sha, seconds)


def verify_live(settings, intent, state, arm):
    expected_id = deploy.account_path(settings) + "/deployments/" + intent["name"]
    require(arm.get("name") == intent["name"] and str(arm.get("id", "")).casefold() == expected_id.casefold()
            and arm.get("properties", {}).get("model", {}).get("name") == intent["model"]
            and arm.get("properties", {}).get("model", {}).get("format") == "OpenAI-OSS"
            and arm.get("sku", {}).get("name") == "GlobalStandard"
            and arm.get("sku", {}).get("capacity") == intent["workload"]["capacity"]
            and arm.get("tags", {}).get("workshop") == "fsi-ft"
            and arm.get("tags", {}).get("owner-task") == "T78"
            and arm.get("tags", {}).get(INTENT_TAG) == canonical_hash(intent), "Live final deployment ownership differs")
    created = arm.get("systemData", {}).get("createdAt")
    require(isinstance(created, str), "Final deployment omitted incarnation time")
    at = datetime.fromisoformat(created.replace("Z", "+00:00"))
    require(at.tzinfo is not None and intent["requested_epoch"] - 60 <= at.timestamp() <= time.time() + 60
            and (state.get("created_at") is None or state["created_at"] == created), "Final deployment incarnation changed")
    state.update(created_at=created, observed_owned=True)
    return arm


def get_owned(settings, intent, state, *, runner=None):
    try:
        arm = deploy.get_deployment(settings, intent["name"], runner=runner, timeout=30)
    except deploy.ArmError as error:
        if error.not_found:
            return None
        raise
    return verify_live(settings, intent, state, arm)


def verify_quota(intent, arm):
    limits = arm.get("properties", {}).get("rateLimits", [])
    for key, planned in (("request", "requests_per_minute"), ("token", "tokens_per_minute")):
        entries = [row for row in limits if row.get("key") == key]
        require(entries and all(number(r.get("count"), minimum=.01) and number(r.get("renewalPeriod"), minimum=.01)
                                for r in entries), "Final live quota is missing or invalid")
        require(min(r["count"] * 60 / r["renewalPeriod"] for r in entries) >= intent["workload"][planned],
                "Final live quota cannot sustain the immutable workload plan")


def ensure_registered(intent):
    """Restore a missing pre-PUT row, but never change recorded ownership.

    Intent/state can survive a crash before registration. Every first-PUT
    path therefore validates the registry independently of intent creation.
    """
    registry = run.ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        matching = lambda: [row for row in read_registry(registry)
                            if row.name.casefold() == intent["name"].casefold()]
        rows = matching()
        if not rows:
            record_resource(intent["name"], "deployment", owner_task="T78", delete_by=intent["delete_by"],
                            registry=registry)
            rows = matching()
        require(len(rows) == 1, "Final resource registry has missing or duplicate ownership")
        row = rows[0]
        require(row.name == intent["name"] and row.type == "deployment" and row.owner_task == "T78"
                and row.status == "active", "Final resource registry ownership or status differs")
        recorded = datetime.fromisoformat(row.delete_by.replace("Z", "+00:00"))
        original = datetime.fromisoformat(intent["delete_by"].replace("Z", "+00:00"))
        require(recorded.tzinfo is not None and recorded == original,
                "Final resource registry differs from the original delete-by time")


def scoped_runner(settings, intent, state, *, runner=None, allow_put=False):
    delegate = runner or subprocess.run
    expected_path = deploy.account_path(settings) + "/deployments/" + intent["name"]
    def execute(command, **kwargs):
        method = command[command.index("--method") + 1]
        target = urlsplit(command[command.index("--url") + 1])
        require(target.scheme == "https" and target.netloc == "management.azure.com" and target.path == expected_path
                and method in {"GET", "PUT", "DELETE"}, "Final ARM call left its exact owned resource")
        if method == "PUT":
            require(allow_put and not state.get("put_dispatched"), "Uncertain final PUT must never be repeated")
            check_coverage(settings, intent["recipe_sha256"], max(0, intent["delete_by_epoch"] - time.time()))
            ensure_registered(intent)
            require(time.time() < intent["delete_by_epoch"] - intent["workload"]["cleanup_seconds"], "Final PUT is too late")
            body_path = Path(command[command.index("--body") + 1][1:])
            body = run.read(body_path)
            require(body.get("properties", {}).get("model", {}).get("name") == intent["model"]
                    and body.get("sku") == {"name": "GlobalStandard", "capacity": intent["workload"]["capacity"]},
                    "Final PUT differs from its immutable model/SKU intent")
            body["tags"].update({INTENT_TAG: canonical_hash(intent), "owner-task": "T78"})
            body_path.write_text(json.dumps(body), encoding="utf-8")
            state.update(status="put_pending", put_dispatched=True, put_dispatched_at=stamp())
            persist(settings, intent["pack"], state)
        elif method == "DELETE":
            if get_owned(settings, intent, state, runner=delegate) is None:
                return subprocess.CompletedProcess(command, 0, "{}", "")
        return delegate(command, **kwargs)
    return execute


def create_or_reconcile(settings, pack, plan, *, runner=None):
    enabled()
    prepared = prepare(settings, pack, plan)
    local, public = paths(pack)
    with run.lock("final-serving-" + pack):
        if (public / "intent.json").exists():
            intent, state = load(settings, pack)
            require(intent["workload"] == prepared["workload"] and intent["model"] == prepared["model"]
                    and intent["selection_sha256"] == prepared["selection_sha256"], "Final intent cannot adopt a changed plan/model")
        else:
            check_coverage(settings, prepared["recipe_sha256"], prepared["workload"]["lifetime_seconds"])
            reserve_hosting(pack, prepared)
            try:
                deploy.get_deployment(settings, prepared["name"], runner=runner, timeout=30)
            except deploy.ArmError as error:
                if not error.not_found:
                    raise
            else:
                raise ValueError("Final name already exists without this intent")
            snapshots = {"selection": run.read(run.PUBLIC / "selection.json"),
                         "source-submit": prepared["admission"], "source-status": prepared["training_status"]}
            for name, value in snapshots.items():
                immutable(public / (name + ".json"), value)
            now = time.time()
            intent = {k: v for k, v in prepared.items() if k not in {"admission", "training_status"}}
            intent.update(requested_epoch=now, requested_at=datetime.fromtimestamp(now, UTC).isoformat(),
                          delete_by_epoch=now + prepared["workload"]["lifetime_seconds"],
                          delete_by=datetime.fromtimestamp(now + prepared["workload"]["lifetime_seconds"], UTC).isoformat(),
                          sources_sha256={name: hash_file(public / (name + ".json")) for name in snapshots})
            immutable(public / "intent.json", intent)
            state = {"intent_sha256": canonical_hash(intent), "status": "prepared", "put_dispatched": False,
                     "observed_owned": False}
            persist(settings, pack, state)
        if state["status"] in TERMINAL or time.time() >= intent["delete_by_epoch"] - intent["workload"]["cleanup_seconds"]:
            raise NeedsReconciliation("Final incarnation ended; never recreate or extend it")
        try:
            if not state.get("put_dispatched"):
                ensure_registered(intent)
                deploy.create_deployment(settings, intent["name"], model=intent["model"], model_format="OpenAI-OSS",
                    sku="GlobalStandard", capacity=intent["workload"]["capacity"], wait=False,
                    runner=scoped_runner(settings, intent, state, runner=runner, allow_put=True))
            arm = get_owned(settings, intent, state, runner=runner)
            if arm is None:
                state["status"] = "put_unknown_absent"
                raise NeedsReconciliation("Prior final PUT outcome is absent; only exact GET reconciliation is permitted")
            state["status"] = "ready" if arm.get("properties", {}).get("provisioningState") == "Succeeded" else "creating"
            if state["status"] == "ready":
                verify_quota(intent, arm)
                immutable(public / "deployment-receipt.json", safe({"account_sha256": intent["account_sha256"],
                    "name": intent["name"], "deployment": arm}, settings))
            persist(settings, pack, state)
            return {"intent": intent, "state": state}
        except Exception as error:
            state.update(status="needs_reconciliation", error={"type": type(error).__name__})
            persist(settings, pack, state)
            raise


def _account(settings, intent, state):
    with resource_lock():
        registry = run.ROOT / "evidence/RESOURCES.md"
        for item in read_registry(registry):
            if item.name == intent["name"] and item.owner_task == "T78" and item.status not in {"deleted", "already_absent"}:
                _mark(registry, item, "deleted" if state["status"] == "deleted" else "already_absent")
        ledger = run.ROOT / "evidence/SPEND.md"
        marker = f"<!-- T78 final serving {intent['pack']} -->"
        content = ledger.read_text(encoding="utf-8") if ledger.exists() else "# Workshop spend ledger\n"
        if marker not in content:
            content += (f"\n\n{marker}\nFinal `{intent['name']}` confirmed absent at {state['absent_at']}. "
                f"Observed lifetime estimate USD {state['estimated_hosting_usd']:.6f} at dated USD0.30/hour; not an invoice. "
                f"Owner T78. [Receipt](round2/final-serving/{intent['pack']}/state.json), [rate basis](lab00/prices.json).\n")
            ledger.write_text(content, encoding="utf-8")


def cleanup(settings, pack, *, force=False, runner=None):
    enabled()
    _, public = paths(pack)
    if not (public / "intent.json").exists():
        return {"status": "no_intent"}
    with run.lock("final-serving-" + pack):
        intent, state = load(settings, pack)
        if state["status"] in TERMINAL:
            _account(settings, intent, state)
            return state
        arm = get_owned(settings, intent, state, runner=runner)
        # Start deletion inside the planned cleanup buffer, so a five-minute
        # scheduled cycle and bounded ARM deletion fit the original deadline.
        if arm is not None and (force or time.time() >= intent["delete_by_epoch"] - intent["workload"]["cleanup_seconds"]):
            state["status"] = "deleting"
            state.setdefault("deletion_requested_at", stamp())
            persist(settings, pack, state)
            deploy.delete_deployment(settings, intent["name"], runner=scoped_runner(settings, intent, state, runner=runner),
                                     timeout=300, poll_interval=10)
            arm = get_owned(settings, intent, state, runner=runner)
        if arm is None:
            if state.get("put_dispatched") and not state.get("observed_owned"):
                state["status"] = "put_unknown_absent"
                state.setdefault("absence_observed_at", stamp())
            elif state.get("put_dispatched") or force or time.time() >= intent["delete_by_epoch"]:
                start = datetime.fromisoformat(state["created_at"].replace("Z", "+00:00")).timestamp() if state.get("created_at") else time.time()
                seconds = max(0, time.time() - start) if state.get("observed_owned") else 0.
                state.update(status="deleted" if state.get("observed_owned") else "never_created", absent_at=stamp(),
                             lifetime_seconds=seconds, estimated_hosting_usd=seconds / 3600 * RATE)
                _account(settings, intent, state)
        persist(settings, pack, state)
        return state


class FinalDispatchAdmission:
    """Concrete callback for FrozenServerlessCapture's round2 role only.

    It checks lifecycle coverage, hosting reservation, live ownership, quota,
    selected request settings and the workload's per-request input ceiling.
    It grants no dataset or evaluation-freeze permission of its own.
    """
    def __init__(self, settings, pack, *, runner=None):
        paths(pack)
        self.settings, self.pack, self.runner = settings, pack, runner

    def __call__(self, identity, request):
        enabled()
        intent, state = load(self.settings, self.pack)
        require(state.get("status") == "ready", "Final dispatch requires its recorded ready incarnation")
        remaining = intent["delete_by_epoch"] - time.time()
        require(remaining > intent["workload"]["cleanup_seconds"] + 120, "Final dispatch leaves insufficient response/cleanup time")
        check_coverage(self.settings, intent["recipe_sha256"], remaining)
        reserve_hosting(self.pack, intent)
        require(request.get("options") == intent["request_options"], "Final request differs from validation-selected settings")
        input_ceiling = len(json.dumps(request.get("messages"), ensure_ascii=False).encode("utf-8")) + 1024
        require(input_ceiling <= intent["workload"]["input_token_ceiling"], "Actual request exceeds the frozen workload input envelope")
        require(identity.get("deployment") == intent["name"] and identity.get("model", {}).get("name") == intent["model"]
                and identity.get("created_at") == state.get("created_at")
                and identity.get("account_sha256") == intent["account_sha256"], "Dispatch identity differs from final incarnation")
        arm = get_owned(self.settings, intent, state, runner=self.runner)
        require(arm is not None and arm.get("properties", {}).get("provisioningState") == "Succeeded", "Final deployment is no longer ready")
        verify_quota(intent, arm)
        # The exact identity lookup above can consume up to 30 seconds. This
        # final check, after all network work, protects the response and
        # cleanup windows at the moment admission is returned to the caller.
        require(intent["delete_by_epoch"] - time.time() > intent["workload"]["cleanup_seconds"] + 120,
                "Final dispatch leaves insufficient response/cleanup time after identity lookup")

