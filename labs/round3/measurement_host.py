"""Fresh, bounded serverless hosts for selected T83 models and comparators.

Prepare and commit a specification before running its durable owner. This
module reads artifact metadata and validation proof only. It never captures, opens held-out items, changes
a validation choice, renews a deadline, or adopts a pre-existing deployment.
The base gpt-oss-20b Managed Compute lifecycle is a separate adapter.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime
import errno
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time

from fsi_ft import deploy
from fsi_ft.cleanup import _mark, read_registry, record_resource
from fsi_ft.config import Settings
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save
from labs.lab04.run_cloud import resource_lock
from labs.round2 import infer
from . import candidate_lineage, evaluate, heldout, heldout_recovery, host, recovery_validation, train

ROOT = Path(__file__).resolve().parents[2]
KIND = "round3-measurement-serverless"
ROLES = ("round1", "round2", "round3", "oss120b", "frontier", "validation")
TAG = "fsi-ft-t83-measurement"
CLOSED = {"deleted", "already_absent", "never_created"}
LIFETIME = 4 * 3600
VALIDATION_LIFETIME = 18 * 3600
CLEANUP_MARGIN = 300
READINESS_TIMEOUT = 900
POLL_SECONDS = 20
# A successful bounded lookup can use its whole budget. Include the normal
# owner sleep and scheduler headroom before treating that owner as stale.
# This freshness allowance never changes the immutable deletion deadline.
HEARTBEAT_MARGIN = 10
HEARTBEAT_MAX_AGE = host.LOOKUP_TIMEOUT + POLL_SECONDS + HEARTBEAT_MARGIN
START_GRACE = 300
Q93_START_GRACE = 900
Q93_OPERATIONS = frozenset({"a-code-e1-resume2", "a-extract-e1-resume2"})
Q94_OPERATIONS = frozenset({"a-extract-e2-cont1", "a-extract-e3-cont1",
    "b-code-e1-cont1", "b-extract-e1-cont1"})
Q168_OPERATION = "a-code-e3-t107"
Q168_CANDIDATE = "a-code-e3-lr03-bs1-r1"
Q168_MAX_LIFETIME = 15000
Q168_ADMIT_BY = "2026-12-16T13:00:00+00:00"
T107_OPERATIONS = frozenset({"a-extract-e3-t107", "b-code-e1-t107",
    "b-extract-e1-t107", "b-extract-e2-t107", Q168_OPERATION})
INVENTORY = "evidence/round3/comparator-artifacts.json"
PRICE_FILE = "evidence/lab00/prices.json"
SOURCES = ("labs/round3/measurement_host.py", "labs/round3/host.py",
    "labs/round3/candidate_lineage.py", "labs/round3/heldout_recovery.py",
    "labs/round2/infer.py", "harness/fsi_ft/deploy.py", "harness/fsi_ft/cleanup.py")
VALIDATION_SOURCES = ("labs/round3/validation_resume.py",)
LOADED_SOURCES = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                  for path in (*SOURCES, *VALIDATION_SOURCES) if (ROOT / path).is_file()}


def date(epoch):
    return datetime.fromtimestamp(epoch, UTC).isoformat()


def paths(operation_id, *, root=ROOT):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,38}", str(operation_id)):
        raise ValueError("Use a safe unique measurement operation ID")
    return (Path(root) / "outputs/round3/measurement-hosts" / operation_id,
            Path(root) / "evidence/round3/measurement-hosts" / operation_id)


def read(path):
    return json.loads(Path(path).read_bytes())


def binding(settings):
    return {"account_sha256": train.account_hash(settings),
        "endpoint_sha256": canonical_hash(settings.openai_endpoint),
        "tenant_sha256": canonical_hash(settings.tenant_id)}


def committed(root, relative, dependencies):
    raw = recovery_validation._committed(Path(root), relative)
    dependencies[relative] = hashlib.sha256(raw).hexdigest()
    return raw


def lifetime_limit(role):
    """Q87: only explicit validation specs may request the larger fixed window."""
    return VALIDATION_LIFETIME if role == "validation" else LIFETIME


def startup_grace(spec):
    """Q93, Q94 and T107 allow opt-in grace for their named new operations.

    The omitted field keeps existing specifications byte-compatible. A
    larger grace cannot renew an old guard or lengthen hosting after the
    owner's immutable admission time.
    """
    seconds = spec.get("startup_grace_seconds", START_GRACE)
    approved = (spec.get("operation_id") in Q93_OPERATIONS | Q94_OPERATIONS
        or spec.get("operation_id") in T107_OPERATIONS and spec.get("execution_owner") == "T107")
    if (type(seconds) is not int or seconds not in {START_GRACE, Q93_START_GRACE}
            or seconds != START_GRACE and (spec.get("role") != "validation"
                or not approved)):
        raise ValueError("Startup grace is limited to the approved new Q93/Q94/T107 validation operations")
    return seconds


def hosting_options(spec):
    """Measurement specs already bind SKU; legacy specs retain owner T83."""
    sku = spec.get("sku")
    if not isinstance(sku, dict) or set(sku) != {"name", "capacity"}:
        raise ValueError("Measurement hosting needs its exact deployment SKU and capacity")
    return host.hosting_options(spec.get("execution_owner", "T83"), sku["name"], sku["capacity"])


def validation_deadline(spec, *, now=None, delete_by=None):
    """Fence new validation hosting inside its committed Q80 boundary.

    Other roles retain their existing lifecycle. Cleanup does not use this
    admission check, so an owned resource can still be deleted after expiry.
    """
    if spec.get("operation_id") == Q168_OPERATION:
        lifetime = spec.get("lifetime_seconds")
        admission = datetime.fromisoformat(Q168_ADMIT_BY).timestamp()
        if (spec.get("role") != "validation" or spec.get("pack") != "a-code"
                or spec.get("candidate_id") != Q168_CANDIDATE or spec.get("execution_owner") != "T107"
                or spec.get("sku", {}).get("name") != "DeveloperTier"
                or type(lifetime) is not int or not 1800 <= lifetime <= Q168_MAX_LIFETIME
                or spec.get("maximum_lifetime_seconds") != Q168_MAX_LIFETIME
                or spec.get("latest_admission_by") != Q168_ADMIT_BY
                or spec.get("latest_admission_by_epoch") != admission):
            raise ValueError("Q168 requires its exact Developer validation host and 250-minute lifecycle")
        if now is not None and now > admission:
            raise ValueError("Q168 single admission expired at 13:00 UTC")
    if spec.get("role") != "validation":
        return
    latest = spec.get("latest_delete_by_epoch")
    if type(latest) not in (int, float) or not math.isfinite(latest) or latest <= 0:
        raise ValueError("Validation hosting needs its finite committed Q80 deletion boundary")
    if (now is not None and now + spec["lifetime_seconds"] > latest
            or delete_by is not None and delete_by > latest):
        raise ValueError("Validation host exceeds its fixed Q80 deletion boundary")


def artifact(settings, pack, role, selection_reference, *, validation_reference=None,
             root=ROOT, rebuild=True):
    """Resolve only committed artifact metadata and exact training lineage."""
    if pack not in evaluate.PACKS or role not in ROLES:
        raise ValueError("Unknown measurement pack or serverless role")
    if validation_reference is not None and role != "validation":
        raise ValueError("Only a validation host accepts a continuation registration")
    root, files = Path(root), {}
    spec = json.loads(committed(root, recovery_validation.REGISTRATION, files))
    evaluate.registration(spec)
    candidate_id = None
    if role == "validation":
        if selection_reference is not None or not isinstance(validation_reference, dict):
            raise ValueError("Validation hosting needs a continuation registration, never a model selection")
        from . import validation_resume
        resumed = validation_resume.validation_artifact(settings, pack, validation_reference, root=root)
        candidate_id = resumed.get("candidate_id")
        candidate = candidate_lineage.parse(candidate_id)
        if (not candidate["recovery"] or candidate["pack"] != pack
                or resumed.get("request_options") != spec["request_options"][pack]):
            raise ValueError("Validation continuation differs from its registered candidate or request options")
        lineage = candidate_lineage.checked_training(candidate_id, root=root, settings=settings)
        model_name, job_id = lineage["status"].get("fine_tuned_model"), lineage["status"].get("id")
        model = {"format": "OpenAI-OSS", "name": model_name}
        if (resumed.get("model") != model or lineage["status"].get("status") != "succeeded"
                or lineage["lineage"].get("candidate_id") != candidate_id
                or lineage["lineage"].get("job_id") != job_id
                or lineage["lineage"].get("model") != model_name):
            raise ValueError("Validation continuation differs from its exact successful training artifact")
        references = dict(resumed.get("artifact_files", {}))
        if references.get(validation_reference.get("path")) != validation_reference.get("sha256"):
            raise ValueError("Validation continuation must bind its committed registration")
        for reference in lineage["training_references"].values():
            if references.get(reference["path"]) != reference["sha256"]:
                raise ValueError("Validation continuation is missing an exact training dependency")
        files.update(validation_resume.committed_dependencies(root, references))
    elif role == "round3":
        if not isinstance(selection_reference, dict):
            raise ValueError("Round 3 needs its committed validation choice")
        selection, _, dependencies = heldout._selection(selection_reference, [pack], root=root, rebuild=rebuild)
        files.update(dependencies)
        committed(root, selection_reference["path"], files)
        chosen = selection["selections"][pack]["selected"]
        candidate_id = chosen["candidate_id"]
        candidate = candidate_lineage.parse(candidate_id)
        if candidate["pack"] != pack:
            raise ValueError("Selected candidate belongs to another pack")
        if candidate["recovery"]:
            lineage = candidate_lineage.checked_training(candidate_id, root=root, settings=settings)
            model_name, job_id = lineage["status"].get("fine_tuned_model"), lineage["status"].get("id")
            references = lineage["training_references"].values()
        else:
            lineage = host.checked_model(settings, candidate_id)
            model_name, job_id = lineage["model"], lineage["job_id"]
            if set(lineage["training_bindings"]) != {"intent.json", "submit.json", "status.json", "summary.json"}:
                raise ValueError("Original model requires all four exact training receipts")
            references = [{"path": f"evidence/round3/training/{candidate_id}/{name}", "sha256": sha}
                          for name, sha in lineage["training_bindings"].items()]
        if model_name != chosen["model"] or job_id != chosen["job_id"]:
            raise ValueError("Selected model and exact successful training lineage differ")
        for reference in references:
            raw = committed(root, reference["path"], files)
            if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
                raise ValueError("Selected training receipt changed")
        model = {"format": "OpenAI-OSS", "name": chosen["model"]}
    else:
        if selection_reference is not None:
            raise ValueError("Only the round-3 role accepts a round-3 selection")
        if binding(settings) != binding(Settings.load(root / ".env")):
            raise ValueError("Historical and comparator hosts belong to the project's primary account")
        inventory = json.loads(committed(root, INVENTORY, files))
        if inventory.get("task") != "T83":
            raise ValueError("Comparator inventory belongs to another task")
        if role in {"round1", "round2"}:
            item = inventory["packs"][pack][role]
            expected_status = "historical" if role == "round1" else "artifact_available"
            if item.get("status") != expected_status:
                raise ValueError("This historical artifact was not trained and cannot use a surrogate")
            reference = item["reference"]
            if (not isinstance(reference.get("path"), str) or not reference["path"].startswith("evidence/")
                    or ".." in Path(reference["path"]).parts or "\\" in reference["path"]
                    or not reference["path"].endswith(".json")):
                raise ValueError("Historical artifact reference is outside evidence metadata")
            raw = committed(root, reference["path"], files)
            if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
                raise ValueError("Historical artifact differs from the committed inventory")
            receipt = json.loads(raw)
            recorded = receipt if role == "round1" else receipt.get("tracks", {}).get(pack[0], {})
            actual_model = recorded.get("fine_tuned_model") if role == "round1" else recorded.get("model")
            actual_job = recorded.get("id") if role == "round1" else recorded.get("job_id")
            if (actual_model != item.get("model") or actual_job != item.get("job_id")
                    or role == "round1" and recorded.get("status") != "succeeded"):
                raise ValueError("Historical model/job metadata differs from its artifact")
            model = {"format": "OpenAI-OSS", "name": item["model"]}
        else:
            item = inventory["comparators"][role]
            expected = "gpt-oss-120b" if role == "oss120b" else "gpt-6-astra"
            if item.get("model") != expected:
                raise ValueError("Comparator model differs from its fixed role")
            model = {"format": "OpenAI-OSS" if role == "oss120b" else "OpenAI", "name": expected}
            if item.get("model_version"):
                model["version"] = item["model_version"]
    if role in {"round1", "round2", "round3", "validation"} and not re.fullmatch(
            r"gpt-oss-20b-\d+\.ft-[A-Za-z0-9_.-]+", model["name"]):
        raise ValueError("A tuned role requires an exact gpt-oss-20b artifact")
    result = {"model": model, "candidate_id": candidate_id, "request_options": spec["request_options"][pack],
        "selection_reference": deepcopy(selection_reference), "artifact_files": files}
    if role == "validation":
        result["validation_reference"] = deepcopy(validation_reference)
        result["latest_delete_by_epoch"] = resumed.get("latest_delete_by_epoch")
        if "execution_owner" in resumed:
            result["execution_owner"] = resumed["execution_owner"]
        if "startup_grace_seconds" in resumed:
            result["startup_grace_seconds"] = resumed["startup_grace_seconds"]
        for key in ("latest_admission_by", "latest_admission_by_epoch", "maximum_lifetime_seconds"):
            if key in resumed:
                result[key] = resumed[key]
        validation_deadline({"role": role, "latest_delete_by_epoch": result["latest_delete_by_epoch"]})
    return result


def forecast(workload, options, lifetime):
    """Conservative whole-dispatch scenario sized without any held-out item."""
    keys = {"requests", "message_bytes_ceiling", "latency_seconds", "rate_limits"}
    if not isinstance(workload, dict) or set(workload) != keys:
        raise ValueError("Provide the explicit request, input-size, latency and quota scenario")
    if (type(workload["requests"]) is not int or workload["requests"] < 1
            or type(workload["message_bytes_ceiling"]) is not int or workload["message_bytes_ceiling"] < 1
            or type(workload["latency_seconds"]) not in (int, float)
            or not math.isfinite(workload["latency_seconds"]) or workload["latency_seconds"] < 1):
        raise ValueError("Workload counts and latency must be positive and finite")
    rates = {}
    for key in ("request", "token"):
        rows = [row for row in workload["rate_limits"] if row.get("key") == key]
        if not rows or any(type(row.get(k)) not in (int, float) or not math.isfinite(row[k]) or row[k] <= 0
                           for row in rows for k in ("count", "renewalPeriod")):
            raise ValueError("Workload needs positive request and token quota")
        rates[key] = min(row["count"] / row["renewalPeriod"] for row in rows)
    spacing = max(1., 1. / rates["request"],
        (workload["message_bytes_ceiling"] + 1024 + options["max_completion_tokens"]) / rates["token"])
    seconds = READINESS_TIMEOUT + CLEANUP_MARGIN + workload["requests"] * (spacing + workload["latency_seconds"])
    if seconds > lifetime:
        raise ValueError("Planned requests do not fit the fixed hosting lifetime")
    return {**deepcopy(workload), "required_seconds": seconds, "dispatch_spacing_seconds": spacing,
        "basis": "Input JSON byte ceiling + 1024 + output cap; quota spacing plus complete dispatch latency. Scenario, not a completion guarantee."}


def prepare(settings, pack, role, *, operation_id, workload, selection_reference=None,
            validation_reference=None, capacity=100, lifetime=LIFETIME,
            startup_grace_seconds=START_GRACE, owner_task="T83", sku="GlobalStandard", root=ROOT):
    """Offline specification; publish and commit it before any hosting action."""
    paths(operation_id, root=root)
    startup_grace({"role": role, "operation_id": operation_id,
        "startup_grace_seconds": startup_grace_seconds, "execution_owner": owner_task})
    if (type(capacity) is not int or not 1 <= capacity <= 1000
            or type(lifetime) is not int or not 1800 <= lifetime <= lifetime_limit(role)):
        raise ValueError("Hosting capacity or lifetime exceeds the bounded specification")
    if operation_id == Q168_OPERATION and (role != "validation" or pack != "a-code"
            or owner_task != "T107" or sku != "DeveloperTier" or lifetime > Q168_MAX_LIFETIME):
        raise ValueError("Q168 requires its exact Developer validation host and 250-minute lifecycle")
    options = host.hosting_options(owner_task, sku, capacity)
    selected = artifact(settings, pack, role, selection_reference,
        validation_reference=validation_reference, root=root)
    if role == "validation" and Path(validation_reference["path"]).parent.name != operation_id:
        raise ValueError("Validation hosting must use its continuation's unique operation ID")
    if role == "validation" and selected.get("execution_owner", "T83") != owner_task:
        raise ValueError("Validation hosting owner differs from its continuation registration")
    if (role == "validation" and "startup_grace_seconds" in selected
            and selected["startup_grace_seconds"] != startup_grace_seconds):
        raise ValueError("Validation hosting startup grace differs from its continuation registration")
    files = selected["artifact_files"]
    price_raw = committed(root, PRICE_FILE, files)
    key, rate = infer.price_for({"model": selected["model"]}, price_file=Path(root) / PRICE_FILE)
    if (type(rate.get("hosting_per_hour")) not in (int, float)
            or not math.isfinite(rate["hosting_per_hour"]) or rate["hosting_per_hour"] < 0):
        raise ValueError("Dated price card has no finite hosting rate")
    source_paths = (*SOURCES, *VALIDATION_SOURCES) if role == "validation" else SOURCES
    sources = {name: hashlib.sha256(committed(Path(root), name, {})).hexdigest() for name in source_paths}
    value = {"schema_version": 1, "kind": KIND, "task": "T83", "operation_id": operation_id,
        "name": "fsi-r3-measure-" + operation_id, "pack": pack, "role": role, **selected, **binding(settings),
        "sku": options["sku"], "lifetime_seconds": lifetime,
        "workload": forecast(workload, selected["request_options"], lifetime), "source_hashes": sources,
        "price_key": key, "hosting_per_hour": rate["hosting_per_hour"],
        "price_reference": {"path": PRICE_FILE, "sha256": hashlib.sha256(price_raw).hexdigest()}}
    if owner_task != "T83":
        value["execution_owner"] = owner_task
    if startup_grace_seconds != START_GRACE:
        value["startup_grace_seconds"] = startup_grace_seconds
    if operation_id == Q168_OPERATION:
        validation_deadline(value)
    value["spec_sha256"] = canonical_hash(value)
    return value


def publish(spec, *, root=ROOT):
    _, public = paths(spec["operation_id"], root=root)
    evaluate.write_candidate(public / "spec.json", spec)
    return {"path": (public / "spec.json").relative_to(root).as_posix(),
        "sha256": hashlib.sha256((public / "spec.json").read_bytes()).hexdigest()}


def load_spec(settings, reference, *, root=ROOT):
    relative = reference.get("path", "")
    match = re.fullmatch(r"evidence/round3/measurement-hosts/([a-z0-9][a-z0-9-]{2,38})/spec\.json", relative)
    if not match:
        raise ValueError("Use the exact committed measurement specification")
    raw = committed(Path(root), relative, {})
    if hashlib.sha256(raw).hexdigest() != reference.get("sha256"):
        raise ValueError("Measurement specification bytes changed")
    spec = json.loads(raw)
    if (spec.get("schema_version") != 1 or spec.get("kind") != KIND or spec.get("task") != "T83"
            or spec.get("operation_id") != match[1] or spec.get("name") != "fsi-r3-measure-" + match[1]
            or spec.get("spec_sha256") != canonical_hash({k: v for k, v in spec.items() if k != "spec_sha256"})
            or any(spec.get(k) != v for k, v in binding(settings).items())):
        raise ValueError("Measurement specification identity changed")
    workload = {key: spec["workload"][key] for key in ("requests", "message_bytes_ceiling", "latency_seconds", "rate_limits")}
    expected = prepare(settings, spec["pack"], spec["role"], operation_id=spec["operation_id"],
        workload=workload, selection_reference=spec["selection_reference"], capacity=spec["sku"]["capacity"],
        validation_reference=spec.get("validation_reference"), lifetime=spec["lifetime_seconds"],
        owner_task=hosting_options(spec)["execution_owner"], sku=spec["sku"]["name"],
        startup_grace_seconds=startup_grace(spec), root=root)
    if expected != spec:
        raise ValueError("Measurement specification no longer reproduces from its bound metadata")
    return spec


def unchanged(spec, *, root=ROOT):
    if (spec.get("role") == "validation" and Path(root).resolve() == ROOT.resolve()
            and any(relative not in LOADED_SOURCES for relative in VALIDATION_SOURCES)):
        raise ValueError("Reload the measurement owner after installing its validation implementation")
    for relative, expected in {**spec["artifact_files"], **spec["source_hashes"]}.items():
        if hashlib.sha256((Path(root) / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Measurement artifact or source changed during the fixed lifetime")
        if Path(root).resolve() == ROOT.resolve() and relative in LOADED_SOURCES and LOADED_SOURCES[relative] != expected:
            raise ValueError("Loaded measurement implementation differs from its frozen source")


class ProcessLockBusy(OSError):
    """Only actual OS-lock contention, never file-open or other I/O errors."""


@contextmanager
def process_lock(operation_id, lock_name, *, root=ROOT):
    if lock_name not in {"host", "guard", "state", "admission", "cleanup"}:
        raise ValueError("Unknown measurement process lock")
    local, _ = paths(operation_id, root=root)
    local.mkdir(parents=True, exist_ok=True)
    with (local / (lock_name + ".lock")).open("a+b") as handle:
        # Locks may cover bytes beyond EOF, so no sentinel read is needed.
        # Windows rejects reads of a byte another owner has already locked,
        # before contention can be classified at the acquisition below.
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
                raise ProcessLockBusy(error.errno, "Measurement process lock is held") from error
            raise
        try:
            yield
        finally:
            handle.seek(0)
            release()


def owner_lock(operation_id, *, root=ROOT):
    return process_lock(operation_id, "host", root=root)


def process_alive(operation_id, lock_name, *, root=ROOT):
    if lock_name not in {"host", "guard", "state", "admission", "cleanup"}:
        raise ValueError("Unknown measurement process lock")
    path = paths(operation_id, root=root)[0] / (lock_name + ".lock")
    try:
        handle = path.open("r+b")
    except FileNotFoundError:
        return False
    # A failed file open is not a live process. Only explicit nonblocking
    # lock contention counts as ownership; let all other I/O errors surface.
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


def owner_alive(operation_id, *, root=ROOT):
    return process_alive(operation_id, "host", root=root)


def request_stop(operation_id, reason, *, root=ROOT):
    """Fence every subsequent admission/publication under the short state lock."""
    local, _ = paths(operation_id, root=root)
    with process_lock(operation_id, "state", root=root):
        if not (local / "stop.json").exists():
            save(local / "stop.json", {"task": "T83", "reason": reason, "at": date(time.time())})


def owner_update(settings, operation_id, observed, *, root=ROOT, ready=None):
    """A delayed cloud response cannot overwrite independent cleanup state."""
    local, _ = paths(operation_id, root=root)
    with process_lock(operation_id, "state", root=root):
        intent, current = checked_state(settings, operation_id, root=root)
        if current["intent_sha256"] != observed.get("intent_sha256"):
            raise ValueError("Measurement owner response belongs to another intent")
        if ((local / "stop.json").exists() or current.get("status") in CLOSED
                or time.time() >= intent["delete_by_epoch"] - CLEANUP_MARGIN):
            return False
        if current.get("created_at") is not None and observed.get("created_at") != current["created_at"]:
            raise ValueError("Measurement owner response changed its deployment incarnation")
        persist(operation_id, observed, root=root)
        if ready is not None:
            save(local / "ready.json", ready)
        return True


def guard_ready(spec, reference, *, root=ROOT, admission=False):
    local, public = paths(spec["operation_id"], root=root)
    plan, state = read(public / "guard-intent.json"), read(local / "guard-state.json")
    now, heartbeat = time.time(), state.get("heartbeat_epoch")
    if (plan.get("task") != "T83" or plan.get("operation_id") != spec["operation_id"]
            or plan.get("spec_reference") != reference or plan.get("spec_sha256") != spec["spec_sha256"]
            or plan.get("launch_until_epoch") != plan.get("created_epoch", 0) + startup_grace(spec)
            or plan.get("final_until_epoch") != plan["launch_until_epoch"] + spec["lifetime_seconds"] + 2 * CLEANUP_MARGIN
            or state.get("guard_intent_sha256") != canonical_hash(plan) or state.get("status") != "guarding"
            or type(heartbeat) not in (int, float) or not 0 <= now - heartbeat <= HEARTBEAT_MAX_AGE
            or not process_alive(spec["operation_id"], "guard", root=root)
            or now >= plan["final_until_epoch"] - 2 * CLEANUP_MARGIN
            or admission and now >= plan["launch_until_epoch"]):
        raise ValueError("Independent measurement guard is stale, absent or outside its fixed admission window")
    if admission:
        validation_deadline(spec, now=now)
    return plan


def guard(settings, reference, *, root=ROOT, runner=None, sleep=time.sleep):
    """Independent cleanup on expiry, stale heartbeat or death; never creates."""
    enabled(root)
    spec = load_spec(settings, reference, root=root)
    operation_id = spec["operation_id"]
    grace = startup_grace(spec)
    local, public = paths(operation_id, root=root)
    with process_lock(operation_id, "guard", root=root):
        path = public / "guard-intent.json"
        if path.exists():
            plan = read(path)
            if (plan.get("spec_reference") != reference or plan.get("spec_sha256") != spec["spec_sha256"]
                    or plan.get("operation_id") != operation_id or plan.get("task") != "T83"
                    or plan.get("launch_until_epoch") != plan.get("created_epoch", 0) + grace
                    or plan.get("final_until_epoch") != plan["launch_until_epoch"] + spec["lifetime_seconds"] + 2 * CLEANUP_MARGIN):
                raise ValueError("Independent guard cannot change its original specification or horizon")
        else:
            now = time.time()
            validation_deadline(spec, now=now)
            plan = {"task": "T83", "operation_id": operation_id, "spec_reference": reference,
                "spec_sha256": spec["spec_sha256"], "created_epoch": now,
                "launch_until_epoch": now + grace,
                "final_until_epoch": now + grace + spec["lifetime_seconds"] + 2 * CLEANUP_MARGIN}
            evaluate.write_candidate(path, plan)
        def state(status, **extra):
            value = {"task": "T83", "operation_id": operation_id, "status": status,
                "guard_intent_sha256": canonical_hash(plan), "heartbeat_epoch": time.time(), **extra}
            save(local / "guard-state.json", value)
            if status != "guarding":
                save(public / "guard-state.json", value)
            return value
        while time.time() < plan["final_until_epoch"]:
            try:
                enabled(root)
            except BaseException:
                request_stop(operation_id, "project_disabled", root=root)
                if not (public / "intent.json").exists():
                    return state("no_owner_started", reason="project_disabled")
            state("guarding")
            try:
                with process_lock(operation_id, "state", root=root):
                    started = (public / "intent.json").exists() and (local / "state.json").exists()
                    if started:
                        intent, owned = checked_state(settings, operation_id, root=root)
                if started:
                    if (intent.get("guard_intent_sha256") != canonical_hash(plan)
                            or intent["requested_epoch"] >= plan["launch_until_epoch"]
                            or intent["delete_by_epoch"] > plan["final_until_epoch"] - 2 * CLEANUP_MARGIN):
                        raise ValueError("Owner lifetime is outside its independent guard")
                    if owned.get("status") in CLOSED and not process_alive(operation_id, "admission", root=root):
                        return state("closed", owner_status=owned["status"])
                    heartbeat = owned.get("heartbeat_epoch")
                    stale = (type(heartbeat) not in (int, float) or not math.isfinite(heartbeat)
                             or not 0 <= time.time() - heartbeat <= HEARTBEAT_MAX_AGE)
                    expired = time.time() >= intent["delete_by_epoch"] - CLEANUP_MARGIN
                    if expired or stale or not owner_alive(operation_id, root=root) or (local / "stop.json").exists():
                        reason = "guard_expiry" if expired else "owner_stale" if stale else "owner_stopped"
                        request_stop(operation_id, reason, root=root)
                        result = cleanup(settings, operation_id, root=root, runner=runner, sleep=sleep)
                        if result["status"] in CLOSED:
                            return state("closed", owner_status=result["status"])
                        # A pending admission or unobserved PUT can create
                        # later. Keep the original bounded GET-only guard.
                elif time.time() >= plan["launch_until_epoch"]:
                    return state("no_owner_started")
            except ProcessLockBusy:
                # State publication is brief; an existing cleanup worker may
                # already be reconciling the exact host. Never wait on host.lock.
                pass
            sleep(min(POLL_SECONDS, max(0., plan["final_until_epoch"] - time.time())))
        return state("cleanup_unconfirmed", reason="Guard horizon ended without a confirmed terminal owner receipt")


def persist(operation_id, state, *, root=ROOT):
    local, public = paths(operation_id, root=root)
    save(local / "state.json", state)
    if state.get("status") in CLOSED | {"needs_reconciliation", "cleanup_unconfirmed"}:
        target = public / "state.json"
        if not target.exists() or read(target) != state:
            save(target, state)


def checked_state(settings, operation_id, *, root=ROOT):
    local, public = paths(operation_id, root=root)
    intent, state = read(public / "intent.json"), read(local / "state.json")
    hosting_options(intent)
    if (intent.get("task") != "T83" or intent.get("operation_id") != operation_id
            or intent.get("name") != "fsi-r3-measure-" + operation_id
            or any(intent.get(k) != v for k, v in binding(settings).items())
            or state.get("intent_sha256") != canonical_hash(intent)
            or any(state.get(k) != value for k, value in intent.items())
            or type(intent.get("requested_epoch")) not in (int, float)
            or type(intent.get("delete_by_epoch")) not in (int, float)
            or not 1800 <= intent["delete_by_epoch"] - intent["requested_epoch"] <= lifetime_limit(intent.get("role"))
            or intent["delete_by_epoch"] - intent["requested_epoch"] != intent["lifetime_seconds"]
            or intent.get("delete_by") != date(intent["delete_by_epoch"])):
        raise ValueError("Measurement hosting ownership or immutable lifetime changed")
    return intent, state


def get(settings, name, runner=None):
    return host.get(settings, name, runner)


def verify(settings, intent, state, value):
    options = hosting_options(intent)
    expected = deploy.account_path(settings) + "/deployments/" + intent["name"]
    props, tags = value.get("properties", {}), value.get("tags", {})
    created = value.get("systemData", {}).get("createdAt")
    if (value.get("name") != intent["name"] or str(value.get("id", "")).casefold() != expected.casefold()
            or any(props.get("model", {}).get(k) != v for k, v in intent["model"].items())
            or value.get("sku") != intent["sku"] or tags.get("workshop") != "fsi-ft"
            or tags.get("owner-task") != options["execution_owner"] or tags.get(TAG) != canonical_hash(intent)
            or not isinstance(created, str) or state.get("created_at") is not None and state["created_at"] != created):
        raise ValueError("Live measurement host is not its exact owned incarnation")
    at = datetime.fromisoformat(created.replace("Z", "+00:00"))
    if at.tzinfo is None or not intent["requested_epoch"] - 60 <= at.timestamp() <= intent["delete_by_epoch"]:
        raise ValueError("Measurement creation time falls outside its original intent")
    state["created_at"] = created
    return value


def live_identity(settings, intent, state, value):
    verify(settings, intent, state, value)
    props = value["properties"]
    result = {"deployment": intent["name"], "model": {k: props["model"][k]
        for k in ("name", "format", "version") if k in props["model"]},
        "created_at": state["created_at"], "sku": value["sku"], **binding(settings),
        "rate_limits": [{k: row[k] for k in ("key", "renewalPeriod", "count") if k in row}
                        for row in props.get("rateLimits", [])]}
    if hosting_options(intent)["execution_owner"] != "T83":
        result["execution_owner"] = hosting_options(intent)["execution_owner"]
    return result


def quota(intent, value):
    planned = intent["workload"]["rate_limits"]
    actual = value.get("properties", {}).get("rateLimits", [])
    for key in ("request", "token"):
        rows = [row for row in actual if row.get("key") == key]
        if not rows or any(type(row.get(k)) not in (int, float) or not math.isfinite(row[k]) or row[k] <= 0
                           for row in rows for k in ("count", "renewalPeriod")):
            raise ValueError("Live measurement quota is missing or invalid")
        if min(row["count"] / row["renewalPeriod"] for row in rows) < min(
                row["count"] / row["renewalPeriod"] for row in planned if row.get("key") == key):
            raise ValueError("Live quota cannot sustain the frozen workload scenario")


def accounting(intent, state=None, *, root=ROOT):
    """One in-place estimate/settlement; preserve unrelated ledger bytes."""
    registry, spend = Path(root) / "evidence/RESOURCES.md", Path(root) / "evidence/SPEND.md"
    options = hosting_options(intent)
    owner_task = options["execution_owner"]
    ended = state is not None
    if ended and (state.get("status") not in CLOSED or not state.get("absent_at")):
        raise ValueError("Hosting settlement needs confirmed absence")
    with resource_lock():
        rows = [row for row in read_registry(registry) if row.name == intent["name"]]
        if len(rows) > 1 or any(row.owner_task != owner_task or row.type != "deployment"
                or row.delete_by != intent["delete_by"] for row in rows):
            raise ValueError("Measurement resource ledger has another owner or deadline")
        if not ended and any(row.status != "active" for row in rows):
            raise ValueError("Closed measurement registry row cannot be reused")
        if not rows:
            record_resource(intent["name"], "deployment", owner_task=owner_task, delete_by=intent["delete_by"], registry=registry)
            rows = [row for row in read_registry(registry) if row.name == intent["name"]]
        if ended:
            for row in rows:
                _mark(registry, row, "deleted" if state["status"] == "deleted" else "already_absent")
    from .ledger import _replace
    marker = f"<!-- {owner_task} measurement hosting {intent['operation_id']} -->"
    estimate = intent["lifetime_seconds"] / 3600 * intent["hosting_per_hour"]
    line = (f"- {owner_task} `{intent['name']}` ({intent['role']}, {intent['pack']}): hosting estimate USD {estimate:.6f}; "
        f"delete by {intent['delete_by']}. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice.")
    if options["sku"]["name"] == "DeveloperTier":
        line += (" DeveloperTier hosting uses the dated GlobalStandard rate as a conservative "
                 "planning proxy; the DeveloperTier hourly rate is UNVERIFIED.")
    if ended:
        start = datetime.fromisoformat(state["created_at"].replace("Z", "+00:00")).timestamp() if state.get("created_at") else None
        finish = datetime.fromisoformat(state["absent_at"]).timestamp()
        hours = max(0., finish - start) / 3600 if start is not None else 0.
        line += (f" Terminal receipt: `{state['status']}`; observed {hours:.6f} hours, settled estimate "
            f"USD {hours * intent['hosting_per_hour']:.6f}, replacing the earlier estimate. "
            f"[Cleanup receipt](round3/measurement-hosts/{intent['operation_id']}/state.json).")
    with resource_lock("spend.lock"):
        raw = spend.read_bytes() if spend.exists() else b"# Workshop spend\n"
        spend.parent.mkdir(parents=True, exist_ok=True)
        spend.write_bytes(_replace(raw, marker, line))


def cleanup(settings, operation_id, *, root=ROOT, runner=None, sleep=time.sleep):
    """Exact GET/DELETE reconciliation is available even after source changes."""
    with process_lock(operation_id, "cleanup", root=root):
        request_stop(operation_id, "cleanup", root=root)
        with process_lock(operation_id, "state", root=root):
            intent, state = checked_state(settings, operation_id, root=root)
        return _cleanup(settings, operation_id, intent, state, root=root, runner=runner, sleep=sleep)


def _cleanup(settings, operation_id, intent, state, *, root, runner, sleep):
    def store():
        with process_lock(operation_id, "state", root=root):
            persist(operation_id, state, root=root)
    try:
        value = get(settings, intent["name"], runner)
        if value is not None:
            verify(settings, intent, state, value)
            state["status"] = "deleting"
            state.setdefault("delete_requested_at", date(time.time()))
            store()
            try:
                deploy.arm_request(host.inherited(settings), "DELETE", deploy.account_path(settings)
                    + "/deployments/" + intent["name"], runner=runner, timeout=30)
            except Exception as error:
                state["delete_error_type"] = type(error).__name__
                store()
            until = time.monotonic() + CLEANUP_MARGIN
            while True:
                value = get(settings, intent["name"], runner)
                if value is None:
                    break
                verify(settings, intent, state, value)
                if time.monotonic() >= until:
                    raise TimeoutError("Exact measurement deployment deletion is unconfirmed")
                sleep(5)
        if process_alive(operation_id, "admission", root=root):
            # The one admitted PUT may still be in flight or paused just before
            # dispatch. Absence cannot close its cleanup guard while that call
            # may return or create later. It is never replayed.
            state.update(status="needs_reconciliation", error_type="AdmissionInFlight")
            state.setdefault("absence_observed_at", date(time.time()))
        elif state.get("created_at"):
            state["status"] = "deleted" if state.get("delete_requested_at") else "already_absent"
            state.setdefault("absent_at", date(time.time()))
        elif state.get("put_dispatched"):
            state.update(status="needs_reconciliation", error_type="UncertainPutNeverObserved")
            state.setdefault("absence_observed_at", date(time.time()))
        else:
            state.update(status="never_created", absent_at=date(time.time()))
        store()
        if state["status"] in CLOSED:
            accounting(intent, state, root=root)
        return state
    except BaseException as error:
        state.update(status="cleanup_unconfirmed", cleanup_error_type=type(error).__name__, cleanup_checked_at=date(time.time()))
        store()
        raise


def run(settings, reference, *, root=ROOT, runner=None, sleep=time.sleep):
    """Durable ownership, one PUT at most, finite readiness and exact cleanup."""
    enabled(root)
    spec = load_spec(settings, reference, root=root)
    operation_id = spec["operation_id"]
    local, public = paths(operation_id, root=root)
    with owner_lock(operation_id, root=root):
        with process_lock(operation_id, "state", root=root):
            existing = (public / "intent.json").exists()
            if existing:
                intent, state = checked_state(settings, operation_id, root=root)
                if state.get("status") in CLOSED or intent.get("spec_reference") != reference:
                    raise ValueError("Closed hosting names cannot be reused or re-bound")
        if not existing:
            validation_deadline(spec, now=time.time())
            guard_plan = guard_ready(spec, reference, root=root, admission=True)
            if (local / "stop.json").exists() or get(settings, spec["name"], runner) is not None:
                raise ValueError("A stop marker or existing deployment forbids measurement creation")
            now = time.time()
            validation_deadline(spec, now=now)
            intent = {**spec, "spec_reference": reference, "requested_epoch": now,
                "guard_intent_sha256": canonical_hash(guard_plan),
                "delete_by_epoch": now + spec["lifetime_seconds"], "delete_by": date(now + spec["lifetime_seconds"])}
            state = {**intent, "intent_sha256": canonical_hash(intent), "status": "planned",
                "put_dispatched": False, "heartbeat_epoch": now}
            with process_lock(operation_id, "state", root=root):
                if (local / "stop.json").exists():
                    raise ValueError("A stop marker forbids measurement creation")
                evaluate.write_candidate(public / "intent.json", intent)
                persist(operation_id, state, root=root)
        try:
            unchanged(spec, root=root)
            validation_deadline(intent, delete_by=intent["delete_by_epoch"])
            if time.time() >= intent["delete_by_epoch"] - CLEANUP_MARGIN or (local / "stop.json").exists():
                raise ValueError("Measurement window ended; its deadline cannot be renewed")
            accounting(intent, root=root)
            if not state.get("put_dispatched"):
                # This lock identifies the one admitted call. Cleanup never
                # waits on it, but keeps observing while it remains in flight.
                with process_lock(operation_id, "admission", root=root):
                    enabled(root)
                    unchanged(spec, root=root)
                    guard_plan = guard_ready(spec, reference, root=root, admission=True)
                    if canonical_hash(guard_plan) != intent["guard_intent_sha256"]:
                        raise ValueError("Independent guard changed before the single PUT")
                    if get(settings, intent["name"], runner) is not None:
                        raise ValueError("Deployment appeared before PUT; refusing to replace it")
                    with process_lock(operation_id, "state", root=root):
                        latest_intent, state = checked_state(settings, operation_id, root=root)
                        if (latest_intent != intent or state.get("put_dispatched") or state.get("status") in CLOSED
                                or (local / "stop.json").exists()
                                or time.time() >= intent["delete_by_epoch"] - CLEANUP_MARGIN):
                            raise ValueError("Measurement admission stopped before its single PUT")
                        validation_deadline(intent, now=time.time(), delete_by=intent["delete_by_epoch"])
                        state.update(status="put_pending", put_dispatched=True, put_dispatched_at=date(time.time()),
                                     heartbeat_epoch=time.time())
                        persist(operation_id, state, root=root)
                    body = {"sku": intent["sku"], "properties": {"model": intent["model"]},
                        "tags": {"workshop": "fsi-ft", "owner-task": hosting_options(intent)["execution_owner"],
                            TAG: canonical_hash(intent)}}
                    try:
                        value = deploy.arm_request(host.inherited(settings), "PUT", deploy.account_path(settings)
                            + "/deployments/" + intent["name"], body=body, runner=runner, timeout=60)
                        if value and value.get("systemData", {}).get("createdAt"):
                            verify(settings, intent, state, value)
                            owner_update(settings, operation_id, state, root=root)
                    except Exception as error:
                        state["put_error_type"] = type(error).__name__
                        owner_update(settings, operation_id, state, root=root)
            while time.time() < intent["delete_by_epoch"] - CLEANUP_MARGIN and not (local / "stop.json").exists():
                enabled(root)
                unchanged(spec, root=root)
                guard_ready(spec, reference, root=root)
                if state.get("first_ready_epoch") is None and time.time() >= intent["requested_epoch"] + READINESS_TIMEOUT:
                    raise TimeoutError("Measurement host exceeded its fixed readiness window")
                value = get(settings, intent["name"], runner)
                if state.get("first_ready_epoch") is None and time.time() >= intent["requested_epoch"] + READINESS_TIMEOUT:
                    raise TimeoutError("Measurement host exceeded its fixed readiness window")
                ready = None
                if value is not None:
                    verify(settings, intent, state, value)
                    status = value.get("properties", {}).get("provisioningState")
                    if status in {"Failed", "Canceled", "Cancelled", "Deleted"}:
                        raise RuntimeError("Measurement host provisioning failed")
                    state["status"] = "ready" if status == "Succeeded" else "provisioning"
                    if state["status"] == "ready":
                        quota(intent, value)
                        state.setdefault("first_ready_epoch", time.time())
                        ready = {"task": "T83", "operation_id": operation_id,
                            "identity": live_identity(settings, intent, state, value),
                            "intent_sha256": canonical_hash(intent), "delete_by": intent["delete_by"]}
                # Successful absent GETs also prove the owner is working.
                state["heartbeat_epoch"] = time.time()
                if not owner_update(settings, operation_id, state, root=root, ready=ready):
                    break
                sleep(min(POLL_SECONDS, max(0., intent["delete_by_epoch"] - CLEANUP_MARGIN - time.time())))
        finally:
            terminal = cleanup(settings, operation_id, root=root, runner=runner, sleep=sleep)
        return terminal


def identity(settings, operation_id, *, root=ROOT, runner=None, minimum_remaining=150):
    enabled(root)
    if type(minimum_remaining) not in (int, float) or not math.isfinite(minimum_remaining) or minimum_remaining < 150:
        raise ValueError("Capture needs at least 150 seconds of remaining time")
    intent, state = checked_state(settings, operation_id, root=root)
    local, _ = paths(operation_id, root=root)
    def ready(current):
        now = time.time()
        heartbeat = current.get("heartbeat_epoch")
        return (current.get("status") == "ready" and not (local / "stop.json").exists()
            and owner_alive(operation_id, root=root) and type(heartbeat) in (int, float)
            and 0 <= now - heartbeat <= HEARTBEAT_MAX_AGE
            and intent["delete_by_epoch"] - CLEANUP_MARGIN - now > minimum_remaining)
    if not ready(state):
        raise ValueError("Measurement owner is stale, stopped, unready or expired")
    unchanged(intent, root=root)
    guard_ready(intent, intent["spec_reference"], root=root)
    value = get(settings, intent["name"], runner)
    if value is None or value.get("properties", {}).get("provisioningState") != "Succeeded":
        raise ValueError("Measurement deployment is absent or unready")
    quota(intent, value)
    result = live_identity(settings, intent, state, value)
    latest_intent, latest = checked_state(settings, operation_id, root=root)
    if latest_intent != intent or latest.get("created_at") != state.get("created_at") or not ready(latest):
        raise ValueError("Measurement ownership changed during dispatch admission")
    return result


def descriptor(operation_id, *, root=ROOT):
    """Reference for heldout model.lifecycle after its immutable intent commits."""
    _, public = paths(operation_id, root=root)
    relative = (public / "intent.json").relative_to(root).as_posix()
    raw = committed(Path(root), relative, {})
    return {"kind": "round3.measurement_host", "operation_id": operation_id,
        "intent_reference": {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("guard", "run", "request-stop", "delete", "identity"))
    parser.add_argument("--operation", required=True)
    parser.add_argument("--env", default=".env", choices=(".env", ".env.round3-secondary"))
    parser.add_argument("--spec-sha256")
    args = parser.parse_args()
    try:
        enabled(ROOT)
        local, public = paths(args.operation)
        if args.action == "request-stop":
            request_stop(args.operation, "requested")
            result = {"status": "stop_requested"}
        else:
            settings = Settings.load(ROOT / args.env)
            if args.action in {"run", "guard"}:
                reference = {"path": (public / "spec.json").relative_to(ROOT).as_posix(), "sha256": args.spec_sha256}
                result = (run if args.action == "run" else guard)(settings, reference)
            elif args.action == "identity":
                result = identity(settings, args.operation)
            else:
                result = cleanup(settings, args.operation)
        print(json.dumps({"operation_id": args.operation, "status": result.get("status", "ready")}))
    except BaseException as error:
        print(json.dumps({"operation_id": args.operation, "status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
