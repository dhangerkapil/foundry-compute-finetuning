"""Bounded validation hosts for the twelve pre-registered T83 candidates.

Run ``run`` only as an AgentBus durable job. The host publishes an ignored
ready receipt for a separate validation worker, then waits for ``request-stop``
or its immutable four-hour expiry. First readiness must arrive within fifteen
minutes. Its finally block deletes only the exact
deployment incarnation and confirms absence. This module reads no data items.

    python -m labs.round3.host run --candidate a-extract-e1-lr03
    python -m labs.round3.host request-stop --candidate a-extract-e1-lr03
    python -m labs.round3.host delete --candidate a-extract-e1-lr03

A name is never reused after its lifecycle closes. An uncertain PUT is never
replayed. Polling stays under outputs; intent and terminal receipts are public.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, datetime
import errno
import json
import math
import os
from pathlib import Path
import re
import time

from fsi_ft import deploy
from fsi_ft.cleanup import _mark, read_registry, record_resource
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save
from labs.lab04.run_cloud import resource_lock
from labs.round2.model_identity import training_model_matches
from . import train, candidate_lineage

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "outputs/round3/hosting"
PUBLIC = ROOT / "evidence/round3/hosting"
LIFETIME = 4 * 3600
CLEANUP_MARGIN = 300
READINESS_TIMEOUT = 15 * 60
HEARTBEAT_MAX_AGE = 90
LOOKUP_TIMEOUT = 90
HOSTING_USD_PER_HOUR = .30
TAG = "fsi-ft-t83-host-intent"
CLOSED = {"deleted", "already_absent", "never_created"}


def date(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def candidate(cid):
    value = candidate_lineage.parse(cid)
    return value["pack"], value["epochs"]


def paths(cid):
    value = candidate_lineage.parse(cid)
    if value["recovery"]:
        layout = candidate_lineage.paths(cid, root=ROOT)
        return layout["hosting_local"], layout["hosting_public"]
    return LOCAL / cid, PUBLIC / cid


def hosting_options(owner_task="T83", sku="GlobalStandard", capacity=100):
    """Validate execution ownership without changing the T83 experiment ID."""
    if (owner_task not in {"T83", "T107"} or sku not in {"GlobalStandard", "DeveloperTier"}
            or type(capacity) is not int or not 1 <= capacity <= 1000):
        raise ValueError("Use T83/T107, GlobalStandard/DeveloperTier and capacity 1 to 1000")
    return {"execution_owner": owner_task, "sku": {"name": sku, "capacity": capacity}}


def intent_options(intent):
    if ("execution_owner" in intent) != ("sku" in intent):
        raise ValueError("Execution ownership and SKU must be bound together")
    sku = intent.get("sku", {"name": "GlobalStandard", "capacity": 100})
    if not isinstance(sku, dict) or set(sku) != {"name", "capacity"}:
        raise ValueError("Hosting intent needs its exact deployment SKU and capacity")
    return hosting_options(intent.get("execution_owner", "T83"), sku["name"], sku["capacity"])


def name_for(cid, owner_task="T83"):
    pack, epochs = candidate(cid)
    hosting_options(owner_task)
    task_number = owner_task.removeprefix("T")
    suffix = f"bs1-{task_number}v1" if candidate_lineage.parse(cid)["recovery"] else f"{task_number}v1"
    return f"fsi-r3-{pack}-e{epochs}-{suffix}"


def pacing_preflight(records, rate_limits, *, options=None, samples=2, available_seconds=None):
    """Forecast the same conservative dispatch spacing as infer.QuotaPacer.

    Pure calculation: no files, clock reads, requests or sleep. The final
    dispatch's reservation is included, plus max(ten minutes, 20% of pacing)
    for response latency and dispatch checks. This is a planning estimate,
    not a runtime guarantee. ``available_seconds`` must exclude cleanup time.
    """
    if type(samples) is not int or samples not in (1, 2) or not records:
        raise ValueError("Pacing preflight requires nonempty records and one or two samples")
    if (available_seconds is not None and (type(available_seconds) not in (int, float)
            or not math.isfinite(available_seconds) or available_seconds < 0)):
        raise ValueError("Available capture time must be finite and nonnegative")
    rates = {}
    for key in ("request", "token"):
        found = [row for row in rate_limits if row.get("key") == key]
        if not found:
            raise ValueError("Live ARM quota omits " + key + " pacing limit")
        values = []
        for row in found:
            count, seconds = row.get("count"), row.get("renewalPeriod")
            if (type(count) not in (int, float) or type(seconds) not in (int, float)
                    or not math.isfinite(count) or not math.isfinite(seconds) or count <= 0 or seconds <= 0):
                raise ValueError("Invalid ARM quota rate")
            values.append(count / seconds)
        rates[key] = min(values)
    intervals, reservations = [], []
    for row in records:
        messages = row.get("messages")
        request_options = options if options is not None else row.get("request_options")
        if (not isinstance(messages, list) or not messages or not isinstance(request_options, dict)
                or type(request_options.get("max_completion_tokens")) is not int
                or request_options["max_completion_tokens"] <= 0):
            raise ValueError("Every pacing record needs messages and a positive completion-token budget")
        tokens = len(json.dumps(messages, ensure_ascii=False).encode("utf-8")) + 1024
        tokens += request_options["max_completion_tokens"]
        reservations.append(tokens)
        intervals.append(max(1., 1. / rates["request"], tokens / rates["token"]))
    per_sample = sum(intervals)
    pacing = per_sample * samples
    margin = max(600., .20 * pacing)
    required = pacing + margin
    return {"records": len(records), "samples": samples, "requests": len(records) * samples,
            "rates_per_second": rates, "reserved_tokens_per_sample": sum(reservations),
            "per_sample_pacing_seconds": per_sample, "pacing_seconds": pacing,
            "latency_margin_seconds": margin, "required_seconds": required,
            "available_seconds": available_seconds,
            "fits_remaining_window": None if available_seconds is None else required <= available_seconds,
            "basis": "QuotaPacer UTF-8 message JSON bytes + 1024 + max_completion_tokens, final reservation included; "
                     "latency and check margin is max(600 seconds, 20% of pacing); estimate, not a runtime guarantee"}


def timing(intent, state):
    now = time.time()
    first_ready = state.get("first_ready_epoch")
    return {"lifetime_seconds": intent["delete_by_epoch"] - intent["requested_epoch"],
            "elapsed_seconds": max(0., now - intent["requested_epoch"]),
            "provisioning_seconds": None if first_ready is None else first_ready - intent["requested_epoch"],
            "ready_elapsed_seconds": None if first_ready is None else max(0., now - first_ready),
            "capture_remaining_seconds": max(0., intent["delete_by_epoch"] - CLEANUP_MARGIN - now),
            "cleanup_margin_seconds": CLEANUP_MARGIN}


@contextmanager
def lock(cid):
    """One lifecycle owner; the operating system releases the lock on exit."""
    local, _ = paths(cid)
    local.mkdir(parents=True, exist_ok=True)
    with (local / "host.lock").open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def checked_model(settings, cid):
    """Admit only a successful artifact bound to this candidate's exact POST."""
    pack, epochs = candidate(cid)
    if candidate_lineage.parse(cid)["recovery"]:
        return candidate_lineage.checked_training(cid, root=ROOT, settings=settings)["lineage"]
    admission = train.checked_admission(settings, cid)
    folder = train.PUBLIC / "training" / cid
    status, summary = read(folder / "status.json"), read(folder / "summary.json")
    original = admission["response"]
    model = status.get("fine_tuned_model")
    expected_model = (r"gpt-oss-20b-\d+\.ft-" + re.escape(original["id"].removeprefix("ftjob-"))
                      + "-" + re.escape(admission["suffix"]))
    if (admission.get("pack") != pack
            or admission.get("hyperparameters") != {"n_epochs": epochs, "learning_rate_multiplier": .3}
            or status.get("status") != "succeeded"
            or any(status.get(k) != original.get(k) for k in
                   ("id", "training_file", "validation_file", "created_at", "suffix"))
            or not training_model_matches("gpt-oss-20b", original.get("model"), status.get("model"))
            or not isinstance(model, str) or re.fullmatch(expected_model, model) is None
            or summary.get("task") != "T83" or summary.get("candidate_id") != cid
            or summary.get("status") != "succeeded" or summary.get("job_id") != original["id"]
            or summary.get("fine_tuned_model") != model
            or summary.get("model") != status.get("model")
            or summary.get("requested_hyperparameters") != admission["hyperparameters"]
            or summary.get("preregistration_sha256") != admission.get("preregistration_sha256")):
        raise ValueError("Hosting requires this candidate's checked successful training artifact")
    return {"model": model, "job_id": original["id"],
            "preregistration_sha256": admission["preregistration_sha256"],
            "training_bindings": {name: hash_file(folder / name)
                                  for name in ("intent.json", "submit.json", "status.json", "summary.json")}}


def owner_alive(cid):
    """A stale ready file cannot authorize requests after its owner exits."""
    local, _ = paths(cid)
    try:
        handle = (local / "host.lock").open("r+b")
    except FileNotFoundError:
        return False
    # An open/read permission error is not evidence that a live worker owns
    # the lock. Only an explicit nonblocking-lock contention counts.
    with handle:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            acquire = lambda: msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            release = lambda: msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            acquire = lambda: fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            release = lambda: fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        try:
            acquire()
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                return True
            raise
        release()
        return False


def public_once(path, value):
    if path.exists():
        if read(path) != value:
            raise ValueError("Immutable round-3 hosting intent changed")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")


def persist(settings, cid, state):
    local, public = paths(cid)
    state["timing"] = timing(state, state)
    save(local / "state.json", state)
    if state.get("status") in CLOSED | {"needs_reconciliation", "cleanup_unconfirmed"}:
        save(public / "state.json", state, settings)


def account_start(intent):
    """One estimate and one owner/deadline row, before the possible paid PUT."""
    registry, spend = ROOT / "evidence/RESOURCES.md", ROOT / "evidence/SPEND.md"
    options = intent_options(intent)
    owner_task = options["execution_owner"]
    with resource_lock():
        rows = [r for r in read_registry(registry) if r.name == intent["name"]]
        if any(r.owner_task != owner_task or r.type != "deployment" or r.delete_by != intent["delete_by"]
               or r.status in CLOSED for r in rows) or len(rows) > 1:
            raise ValueError("Hosting registry ownership or immutable deadline differs")
        if not rows:
            record_resource(intent["name"], "deployment", owner_task=owner_task,
                            delete_by=intent["delete_by"], registry=registry)
    # Match the training/capture ledger lock. Never hold the registry lock
    # while acquiring the spend lock, so accounting cannot invert lock order.
    with resource_lock("spend.lock"):
        raw = spend.read_bytes() if spend.exists() else b"# Workshop spend\n"
        marker = f"<!-- {owner_task} validation hosting {intent['candidate_id']} -->"
        if marker.encode() not in raw:
            amount = (intent["delete_by_epoch"] - intent["requested_epoch"]) / 3600 * HOSTING_USD_PER_HOUR
            addition = (f"\n\n{marker}\nValidation host `{intent['name']}`: estimate up to USD {amount:.2f} "
                        f"at USD {HOSTING_USD_PER_HOUR:.2f}/hour, owner {owner_task}, delete by {intent['delete_by']}. "
                        "Inference is logged separately. Estimate, not an invoice. "
                        "[Dated rate](lab00/prices.json).\n")
            if options["sku"]["name"] == "DeveloperTier":
                addition += ("DeveloperTier hosting uses the dated GlobalStandard rate as a conservative "
                             "planning proxy; the DeveloperTier hourly rate is UNVERIFIED.\n")
            spend.parent.mkdir(parents=True, exist_ok=True)
            spend.write_bytes(raw + addition.encode())


def account_end(intent, state):
    """Reconcile only a terminal receipt with confirmed exact absence."""
    if state.get("status") not in CLOSED or not state.get("absent_at"):
        raise ValueError("Cannot close hosting accounting without confirmed absence")
    registry, spend = ROOT / "evidence/RESOURCES.md", ROOT / "evidence/SPEND.md"
    owner_task = intent_options(intent)["execution_owner"]
    with resource_lock():
        rows = [r for r in read_registry(registry) if r.name == intent["name"]]
        if any(r.owner_task != owner_task or r.type != "deployment" or r.delete_by != intent["delete_by"]
               for r in rows) or len(rows) > 1:
            raise ValueError("Cannot close another resource owner or deadline")
        for row in rows:
            desired = "deleted" if state["status"] == "deleted" else "already_absent"
            if row.status != desired:
                _mark(registry, row, desired)
    with resource_lock("spend.lock"):
        raw = spend.read_bytes() if spend.exists() else b"# Workshop spend\n"
        marker = f"<!-- {owner_task} validation hosting settled {intent['candidate_id']} -->"
        if marker.encode() not in raw:
            started = (datetime.fromisoformat(state["created_at"].replace("Z", "+00:00")).timestamp()
                       if state.get("created_at") else None)
            finished = datetime.fromisoformat(state["absent_at"]).timestamp()
            hours = max(0., finished - started) / 3600 if started is not None else 0.
            amount = hours * HOSTING_USD_PER_HOUR
            text = (f"\n\n{marker}\n`{intent['name']}` {state['status']} at {state['absent_at']}; "
                    f"observed hosting window {hours:.4f} hours, USD {amount:.4f} estimated. "
                    "The unused estimate is released; this is not an invoice. "
                    f"[Cleanup receipt]({(paths(intent['candidate_id'])[1] / 'state.json').relative_to(ROOT / 'evidence').as_posix()}).\n")
            spend.parent.mkdir(parents=True, exist_ok=True)
            spend.write_bytes(raw + text.encode())


def inherited(settings):
    """Generic ARM must inherit the process profile, never replace its path."""
    return replace(settings, azure_config_dir="")


def get(settings, name, runner=None):
    # A generic child 404 requires a complete parent inventory. Both CLI
    # calls share this budget; the former 30 seconds failed before admission.
    # Identity and readiness still recheck their original deadlines after GET.
    try:
        return deploy.get_deployment(inherited(settings), name, runner=runner, timeout=LOOKUP_TIMEOUT)
    except deploy.ArmError as error:
        if not error.not_found:
            raise
        return None


def verify(settings, intent, state, value):
    options = intent_options(intent)
    expected_id = deploy.account_path(settings) + "/deployments/" + intent["name"]
    created = value.get("systemData", {}).get("createdAt")
    props, sku, tags = value.get("properties", {}), value.get("sku", {}), value.get("tags", {})
    if (intent["account_sha256"] != train.account_hash(settings)
            or value.get("name") != intent["name"]
            or str(value.get("id", "")).casefold() != expected_id.casefold()
            or props.get("model", {}).get("name") != intent["model"]
            or props.get("model", {}).get("format") != "OpenAI-OSS"
            or sku.get("name") != options["sku"]["name"] or sku.get("capacity") != options["sku"]["capacity"]
            or tags.get("workshop") != "fsi-ft" or tags.get("owner-task") != options["execution_owner"]
            or tags.get(TAG) != canonical_hash(intent) or not isinstance(created, str)
            or state.get("created_at") is not None and state["created_at"] != created):
        raise ValueError("Live host is not the exact T83 deployment incarnation")
    at = datetime.fromisoformat(created.replace("Z", "+00:00")).timestamp()
    if not intent["requested_epoch"] - 60 <= at <= intent["delete_by_epoch"]:
        raise ValueError("Host creation time falls outside its immutable intent")
    state["created_at"] = created
    return value


def checked_state(settings, cid):
    local, public = paths(cid)
    intent, state = read(public / "intent.json"), read(local / "state.json")
    options = intent_options(intent)
    if (intent.get("task") != "T83" or intent.get("candidate_id") != cid
            or intent.get("name") != name_for(cid, options["execution_owner"])
            or intent.get("account_sha256") != train.account_hash(settings)
            or state.get("intent_sha256") != canonical_hash(intent)
            or any(state.get(k) != v for k, v in intent.items())
            or type(intent.get("requested_epoch")) not in (int, float)
            or type(intent.get("delete_by_epoch")) not in (int, float)
            or not 0 < intent["delete_by_epoch"] - intent["requested_epoch"] <= LIFETIME
            or intent.get("delete_by") != date(intent["delete_by_epoch"])):
        raise ValueError("Hosting account, intent or immutable lifetime changed")
    return intent, state


def live_identity(settings, intent, state, value):
    verify(settings, intent, state, value)
    props = value["properties"]
    identity = {"deployment": intent["name"],
            "model": {k: props["model"][k] for k in ("name", "format", "version") if k in props["model"]},
            "created_at": state["created_at"], "sku": value["sku"],
            "account_sha256": train.account_hash(settings),
            "endpoint_sha256": canonical_hash(settings.openai_endpoint),
            "tenant_sha256": canonical_hash(settings.tenant_id),
            "rate_limits": [{k: row[k] for k in ("key", "renewalPeriod", "count") if k in row}
                            for row in props.get("rateLimits", [])]}
    if intent_options(intent)["execution_owner"] != "T83":
        identity["execution_owner"] = intent_options(intent)["execution_owner"]
    return identity


def identity(settings, cid, *, runner=None, minimum_remaining=150):
    """Dispatch admission: fresh owning host, live exact incarnation and margin."""
    if (type(minimum_remaining) not in (int, float) or not math.isfinite(minimum_remaining)
            or minimum_remaining < 150):
        raise ValueError("Capture requires at least 150 seconds of hosting margin")
    enabled(ROOT)
    intent, state = checked_state(settings, cid)
    local, _ = paths(cid)
    now = time.time()
    heartbeat = state.get("heartbeat_epoch")
    if (state.get("status") != "ready" or (local / "stop.json").exists() or not owner_alive(cid)
            or type(heartbeat) not in (int, float) or not 0 <= now - heartbeat <= HEARTBEAT_MAX_AGE
            or intent["delete_by_epoch"] - CLEANUP_MARGIN - now <= minimum_remaining):
        raise ValueError("Hosting owner is stopped, stale, unready or lacks capture margin")
    lineage = (candidate_lineage.recheck_training(cid, intent, root=ROOT, settings=settings)
               if candidate_lineage.parse(cid)["recovery"] else checked_model(settings, cid))
    if any(lineage.get(k) != intent.get(k) for k in lineage):
        raise ValueError("Hosting training lineage changed after admission")
    value = get(settings, intent["name"], runner)
    if value is None or value.get("properties", {}).get("provisioningState") != "Succeeded":
        raise ValueError("Hosting deployment is absent or unready")
    result = live_identity(settings, intent, state, value)
    # A GET must not consume the final deadline margin or override a stop.
    latest_intent, latest = checked_state(settings, cid)
    if (latest_intent != intent or latest.get("status") != "ready"
            or latest.get("created_at") != state["created_at"] or (local / "stop.json").exists()
            or not owner_alive(cid)
            or time.time() - latest.get("heartbeat_epoch", 0) > HEARTBEAT_MAX_AGE
            or intent["delete_by_epoch"] - CLEANUP_MARGIN - time.time() <= minimum_remaining):
        raise ValueError("Hosting ownership changed during capture admission")
    return result


def cleanup(settings, cid, *, runner=None, sleep=time.sleep):
    """GET and delete the pinned incarnation; only confirmed absence closes it."""
    intent, state = checked_state(settings, cid)
    try:
        value = get(settings, intent["name"], runner)
        if value is not None:
            verify(settings, intent, state, value)
            state.update(status="deleting", heartbeat_epoch=time.time())
            state.setdefault("delete_requested_at", date(time.time()))
            persist(settings, cid, state)
            try:
                deploy.arm_request(inherited(settings), "DELETE", deploy.account_path(settings)
                                   + "/deployments/" + intent["name"], runner=runner, timeout=30)
            except Exception as error:
                # A failed DELETE response might follow a successful mutation.
                # Confirm by GET before deciding; never declare absence from it.
                state["delete_error_type"] = type(error).__name__
                persist(settings, cid, state)
            until = time.monotonic() + CLEANUP_MARGIN
            while True:
                value = get(settings, intent["name"], runner)
                if value is None:
                    break
                verify(settings, intent, state, value)
                if time.monotonic() >= until:
                    raise TimeoutError("Exact T83 hosting deletion has not been confirmed")
                sleep(5)
        if state.get("created_at"):
            state.update(status="deleted" if state.get("delete_requested_at") else "already_absent",
                         absent_at=date(time.time()))
        elif state.get("put_dispatched"):
            state.update(status="needs_reconciliation", absence_observed_at=date(time.time()),
                         error_type="UncertainPutNeverObserved")
        else:
            state.update(status="never_created", absent_at=date(time.time()))
        persist(settings, cid, state)
        if state["status"] in CLOSED:
            account_end(intent, state)
        return state
    except BaseException as error:
        state.update(status="cleanup_unconfirmed", cleanup_error_type=type(error).__name__,
                     cleanup_checked_at=date(time.time()))
        persist(settings, cid, state)
        raise


def run(settings, cid, *, runner=None, sleep=time.sleep, owner_task="T83", sku="GlobalStandard", capacity=100):
    """Own one immutable serverless lifetime and always attempt exact cleanup."""
    enabled(ROOT)
    options = hosting_options(owner_task, sku, capacity)
    lineage = checked_model(settings, cid)
    local, public = paths(cid)
    with lock(cid):
        path = public / "intent.json"
        if path.exists():
            intent, state = checked_state(settings, cid)
            if intent_options(intent) != options:
                raise ValueError("Existing host cannot change its execution owner or SKU")
            if state.get("status") in CLOSED:
                raise ValueError("A closed T83 host cannot be recreated")
            if any(intent.get(k) != v for k, v in lineage.items()):
                raise ValueError("Existing host cannot change its training lineage")
        else:
            if (local / "stop.json").exists():
                raise ValueError("Stop marker forbids a new T83 host")
            name = name_for(cid, owner_task)
            if get(settings, name, runner) is not None:
                raise ValueError("Hosting name already exists without its creation intent")
            now = time.time()
            intent = {"schema_version": 1, "task": "T83", "candidate_id": cid, "name": name,
                      **lineage, "account_sha256": train.account_hash(settings),
                      "requested_epoch": now, "delete_by_epoch": now + LIFETIME,
                      "delete_by": date(now + LIFETIME)}
            # Leave historical default receipts unchanged. New options are
            # bound in the immutable intent and checked by capture and cleanup.
            if options != hosting_options():
                intent.update(options)
            public_once(path, intent)
            state = {**intent, "intent_sha256": canonical_hash(intent), "status": "planned",
                     "put_dispatched": False, "heartbeat_epoch": now}
            persist(settings, cid, state)
        try:
            if time.time() >= intent["delete_by_epoch"] - CLEANUP_MARGIN:
                raise ValueError("Existing T83 hosting intent has expired; it cannot be renewed")
            if (local / "stop.json").exists():
                raise ValueError("Stop marker forbids hosting admission")
            account_start(intent)
            if not state.get("put_dispatched"):
                enabled(ROOT)
                if get(settings, intent["name"], runner) is not None:
                    raise ValueError("Hosting name appeared before PUT; refusing to replace it")
                if ((local / "stop.json").exists()
                        or time.time() >= intent["delete_by_epoch"] - CLEANUP_MARGIN):
                    raise ValueError("Hosting stopped or expired during pre-PUT lookup")
                state.update(status="put_pending", put_dispatched=True,
                             put_dispatched_at=date(time.time()), heartbeat_epoch=time.time())
                persist(settings, cid, state)
                body = {"sku": options["sku"],
                        "tags": {"workshop": "fsi-ft", "owner-task": owner_task, TAG: canonical_hash(intent)},
                        "properties": {"model": {"format": "OpenAI-OSS", "name": intent["model"]}}}
                try:
                    value = deploy.arm_request(inherited(settings), "PUT", deploy.account_path(settings)
                                               + "/deployments/" + intent["name"],
                                               body=body, runner=runner, timeout=60)
                    if value and value.get("systemData", {}).get("createdAt"):
                        verify(settings, intent, state, value)
                        persist(settings, cid, state)
                except Exception as error:
                    state["put_error_type"] = type(error).__name__
                    persist(settings, cid, state)
            while time.time() < intent["delete_by_epoch"] - CLEANUP_MARGIN and not (local / "stop.json").exists():
                enabled(ROOT)
                if (state.get("first_ready_epoch") is None
                        and time.time() >= intent["requested_epoch"] + READINESS_TIMEOUT):
                    raise TimeoutError("T83 host did not become ready within its fifteen-minute admission window")
                value = get(settings, intent["name"], runner)
                if (state.get("first_ready_epoch") is None
                        and time.time() >= intent["requested_epoch"] + READINESS_TIMEOUT):
                    raise TimeoutError("T83 host did not become ready within its fifteen-minute admission window")
                if value is not None:
                    verify(settings, intent, state, value)
                    status = value.get("properties", {}).get("provisioningState")
                    if status in {"Failed", "Canceled", "Cancelled", "Deleted"}:
                        raise RuntimeError("T83 host entered a failed provisioning state")
                    state["status"] = "ready" if status == "Succeeded" else "provisioning"
                    if state["status"] == "ready" and state.get("first_ready_epoch") is None:
                        state.update(first_ready_epoch=time.time(), first_ready_at=date(time.time()))
                    state["heartbeat_epoch"] = time.time()
                    state["rate_limits"] = live_identity(settings, intent, state, value)["rate_limits"]
                    persist(settings, cid, state)
                    if state["status"] == "ready":
                        save(local / "ready.json", {"task": "T83", "candidate_id": cid,
                             "identity": live_identity(settings, intent, state, value),
                             "intent_sha256": canonical_hash(intent), "delete_by": intent["delete_by"],
                             "delete_by_epoch": intent["delete_by_epoch"], "timing": timing(intent, state)})
                sleep(min(20, max(0, intent["delete_by_epoch"] - CLEANUP_MARGIN - time.time())))
        finally:
            terminal = cleanup(settings, cid, runner=runner, sleep=sleep)
        return terminal


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("run", "request-stop", "delete", "identity"))
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--owner-task", choices=("T83", "T107"), default="T83")
    ap.add_argument("--sku", choices=("GlobalStandard", "DeveloperTier"), default="GlobalStandard")
    ap.add_argument("--capacity", type=int, default=100)
    ap.add_argument("--env-file", default=".env")
    args = ap.parse_args()
    local, _ = paths(args.candidate)
    if args.action == "request-stop":
        save(local / "stop.json", {"task": "T83", "at": date(time.time())})
        print(json.dumps({"status": "stop_requested", "candidate_id": args.candidate}))
        return
    from fsi_ft.config import Settings
    from .capture import env_file_path
    settings = Settings.load(env_file_path(args.env_file, root=ROOT))
    try:
        if args.action == "run":
            result = run(settings, args.candidate, owner_task=args.owner_task, sku=args.sku, capacity=args.capacity)
        elif args.action == "identity":
            result = identity(settings, args.candidate)
        else:
            with lock(args.candidate):
                result = cleanup(settings, args.candidate)
        print(json.dumps({"candidate_id": args.candidate, "status": result.get("status", "ready")}))
    except BaseException as error:
        # Never print request objects, SDK messages, tenant IDs, or endpoints.
        print(json.dumps({"candidate_id": args.candidate, "status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
