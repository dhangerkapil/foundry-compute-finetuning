"""Journalled T78 training. Run paid actions through BuildCoordinator durable jobs.

This module reads only training and validation. It never reads held-out items.
Prepare binds all input bytes before upload. An uncertain POST is never replayed.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import time

from fsi_ft import jobs
from fsi_ft.data import hash_file, read_jsonl, validate_jsonl, validate_split_isolation
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab01.live import client_for, account_hash
from labs.lab04.run_cloud import resource_lock
from labs.round2 import training_deadline

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "evidence/round2"
LOCAL = ROOT / "outputs/round2"
PACKS = ("a-extract", "a-code", "b-extract", "b-code")
PILOTS = ("a-extract", "b-code")
RATE = 3.60
TRAINING_ALLOWANCE = 400.0
SAFETY_MONITOR = "t78-round2-safety"
SAFETY_CYCLE_SECONDS = 240
SAFETY_INTERVAL_SECONDS = 300
SAFETY_FRESH_SECONDS = SAFETY_INTERVAL_SECONDS + SAFETY_CYCLE_SECONDS + 60
COLLECT_MAX_RETRIES = 4
COLLECT_RETRY_WINDOW_SECONDS = 10 * 60
# BuildCoordinator caps each detached process at 24 hours. Keep a one-hour margin,
# anchored to the existing guard's start rather than renewing it on reads.
MAX_CONTINUOUS_SECONDS = 23 * 3600


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@contextmanager
def lock(name):
    """OS lock releases on process exit; stale filenames do not block recovery."""
    path = LOCAL / (name + ".lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0"); handle.flush()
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


def inputs(pack, variant="round2"):
    if pack not in PACKS or variant not in {"round2", "round2-c"}:
        raise ValueError("Only approved round-2 training/validation inputs are allowed")
    folder = ROOT / "data/packs" / pack / variant
    manifest = read(folder / "manifest.json")
    paths = {split: folder / (split + ".jsonl") for split in ("train", "val")}
    hashes = {}
    for name in ("train.jsonl", "train.meta.jsonl", "val.jsonl", "val.meta.jsonl"):
        actual = hash_file(folder / name)
        if actual != manifest["sha256"][name]:
            raise ValueError(f"Changed approved input: {pack}/{variant}/{name}")
        hashes[name] = actual
    from jsonschema import Draft202012Validator
    schema_hashes, prompt_hashes = {}, {}
    for split, path in paths.items():
        validate_jsonl(path).require_valid()
        rows, metadata = read_jsonl(path), read_jsonl(folder / (split + ".meta.jsonl"))
        expected = 2400 if split == "train" else 200
        if len(rows) != expected or len(metadata) != expected:
            raise ValueError("Round-2 split is incomplete")
        seen = set()
        for row, meta in zip(rows, metadata, strict=True):
            if meta["id"] in seen:
                raise ValueError("Duplicate data identity")
            seen.add(meta["id"])
            messages = row["messages"]
            if [m["role"] for m in messages] != ["system", "user", "assistant"]:
                raise ValueError("Expected documented system/user/assistant chat format")
            gold = json.loads(messages[-1]["content"])
            if gold != meta["target"]:
                raise ValueError("Training gold differs from approved metadata")
            schema_path = ROOT / "data/schemas" / f"{pack}.{meta['subtask']}.schema.json"
            schema_hashes[schema_path.relative_to(ROOT).as_posix()] = hash_file(schema_path)
            Draft202012Validator(read(schema_path)).validate(gold)
            prompt_hashes[meta["subtask"]] = canonical_hash(messages[0]["content"])
    isolation = validate_split_isolation(paths, key=lambda row: row["messages"][1]["content"])
    if isolation.get("overlap_count", 0) or isolation.get("overlaps"):
        raise ValueError("Training/validation inputs overlap")
    # No gpt-oss tokenizer is asserted. Prior service tokens provide a dated
    # planning estimate, scaled by actual UTF-8 data size with a 50% margin.
    lab = "lab01" if pack.endswith("extract") else "lab02"
    old = read(ROOT / "evidence" / lab / ("trackA" if pack[0] == "a" else "trackB") / "training-summary.json")
    prior_tokens = old.get("billed_training_tokens") or old.get("trained_tokens")
    if not isinstance(prior_tokens, int) or prior_tokens <= 0:
        raise ValueError("Missing observed prior training-token basis")
    old_size = (ROOT / "data/packs" / pack / "train.jsonl").stat().st_size
    ratio = paths["train"].stat().st_size / old_size
    estimated = int(prior_tokens * ratio * 1.5)
    return {"pack": pack, "variant": variant, "manifest_sha256": hash_file(folder / "manifest.json"),
            "hashes": hashes, "schemas": schema_hashes, "prompts": prompt_hashes,
            "counts": {"train": 2400, "val": 200}, "estimated_tokens_per_epoch": estimated,
            "estimated_usd_per_epoch": estimated / 1e6 * RATE,
            "estimate_basis": "Prior service training tokens scaled by UTF-8 training-file size, plus 50% margin; not a token count or billing cap"}


def prepare(variant="round2"):
    spec = {"schema_version": 2, "task": "T78", "model": "gpt-oss-20b", "variant": variant,
            "training_type": "global", "learning_rate_multiplier": 0.3,
            "pilot_packs": list(PILOTS), "epochs": [1, 2, 3],
            "inputs": {pack: inputs(pack, variant) for pack in PACKS},
            "selection": "200 validation items only; invalid <1%; point-best extract field F1 / code accuracy; choose fewest epochs among candidates whose paired95% primary delta to best includes0, then metric, exact match, lower LR, request order; exploratory validation intervals",
            "request_candidates": [{"reasoning_effort": effort, "max_completion_tokens": 8192, "temperature": 1}
                                   for effort in ("medium", "high")],
            "agreement": {"samples": 2, "temperature": 1, "seed": "omitted on both independent requests", "signal": "equal canonical full JSON, both schema-valid, no UNKNOWN or null", "calibration": "validation empirical precision >=0.99; otherwise accept none; no population guarantee"},
            "held_out_unlock": False, "training_allowance_usd": TRAINING_ALLOWANCE,
            "second_learning_rate": {"value": 0.1, "trigger": "No epoch/request combination passes invalid-output gate; requires a separately costed amendment before admission"},
            "rate_usd_per_million": RATE,
            "rate_source": "https://azure.microsoft.com/en-us/pricing/details/azure-openai/"}
    # Six pilot jobs and at most three epochs for each of the other two packs.
    spec["training_estimate_usd"] = sum(spec["inputs"][p]["estimated_usd_per_epoch"] *
                                        (6 if p in PILOTS else 3) for p in PACKS)
    save(PUBLIC / "preparation-estimate.json", {"at": stamp(), "inputs": spec["inputs"],
         "training_estimate_usd": spec["training_estimate_usd"], "training_allowance_usd": TRAINING_ALLOWANCE})
    if spec["training_estimate_usd"] > TRAINING_ALLOWANCE:
        raise ValueError("Training estimate exceeds the recorded T78 training allowance")
    path = PUBLIC / "recipe.json"
    if path.exists() and read(path) != spec:
        raise ValueError("Recipe already frozen; create an explicit new experiment, never overwrite")
    save(path, spec)
    return spec


def recipe(*, validate_inputs=True):
    spec = read(PUBLIC / "recipe.json")
    if (spec.get("task") != "T78" or spec.get("model") != "gpt-oss-20b" or
            spec.get("variant") != "round2" or spec.get("learning_rate_multiplier") != 0.3 or
            spec.get("epochs") != [1, 2, 3] or spec.get("pilot_packs") != list(PILOTS)):
        raise ValueError("Frozen initial recipe violates the declared T78 experiment")
    if validate_inputs:
        for pack in PACKS:
            if inputs(pack, spec["variant"]) != spec["inputs"][pack]:
                raise ValueError("Recipe input binding changed")
    return spec


def candidate_id(pack, epochs):
    if pack not in PACKS or type(epochs) is not int or epochs not in (1, 2, 3):
        raise ValueError("Candidate must use a known pack and 1, 2 or 3 epochs")
    return f"{pack}-e{epochs}-lr03"


def register(name, kind, *, hours=24, delete_by_epoch=None):
    """Record or extend this task's exact resource; never move expiry backwards."""
    from fsi_ft.cleanup import record_resource, read_registry, DONE, _cells, _key
    deadline = (datetime.fromtimestamp(delete_by_epoch, UTC) if delete_by_epoch is not None else
                datetime.now(UTC) + timedelta(hours=hours))
    registry = ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        recorded = [r for r in read_registry(registry) if r.name == name and r.type == kind]
        matches = [r for r in recorded if r.status not in DONE]
        if len(matches) > 1 or any(r.owner_task != "T78" for r in recorded):
            raise ValueError("Resource retention belongs to another owner or duplicate row")
        if recorded and not matches:
            # Job and uploaded-file IDs are immutable. A replay cannot recreate
            # a terminal resource or reopen its ownership interval.
            item = recorded[-1]
            return {"name": name, "delete_by": item.delete_by, "status": item.status, "changed": False}
        if matches:
            item = matches[0]
            if delete_by_epoch is None or datetime.fromisoformat(item.delete_by.replace("Z", "+00:00")) >= deadline:
                return {"name": name, "delete_by": item.delete_by, "changed": False}
            lines = registry.read_bytes().decode("utf-8").splitlines(keepends=True)
            index = item.line_number - 1
            for header in range(index - 1, -1, -1):
                keys = [_key(cell) for cell in _cells(lines[header])]
                if "name" in keys and "type" in keys:
                    column = next((keys.index(k) for k in ("delete by", "deleteby") if k in keys), None)
                    if column is None:
                        raise ValueError("Resource registry has no delete-by column")
                    cells = _cells(lines[index]); cells[column] = deadline.isoformat()
                    newline = "\r\n" if lines[index].endswith("\r\n") else "\n"
                    lines[index] = "| " + " | ".join(cells) + " |" + newline
                    registry.write_bytes("".join(lines).encode("utf-8"))
                    return {"name": name, "previous_delete_by": item.delete_by,
                            "delete_by": deadline.isoformat(), "changed": True}
            raise ValueError("Resource registry header is missing")
        record_resource(name, kind, owner_task="T78", delete_by=deadline.isoformat(), registry=registry)
        return {"name": name, "delete_by": deadline.isoformat(), "changed": True}


def register_lifecycle(lifecycle):
    return [register(lifecycle["job_id"], "job", delete_by_epoch=lifecycle["cancel_at_epoch"]),
            *[register(lifecycle[key], "file", delete_by_epoch=lifecycle["file_delete_after_epoch"])
              for key in ("training_file", "validation_file")]]


def reserve_training(cid, estimate, spec):
    with lock("training-reservations"):
        path = PUBLIC / "training-reservations.json"
        state = read(path) if path.exists() else {"recipe_sha256": hash_file(PUBLIC / "recipe.json"), "candidates": {}}
        if state["recipe_sha256"] != hash_file(PUBLIC / "recipe.json"):
            raise ValueError("Training reservations belong to another recipe")
        old = state["candidates"].get(cid)
        if old is not None and old != estimate:
            raise ValueError("Candidate reservation changed")
        state["candidates"][cid] = estimate
        if sum(state["candidates"].values()) > spec["training_allowance_usd"]:
            raise ValueError("Cumulative training allowance exhausted")
        save(path, state)


def _finite_seconds(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def _recent_time(value, now, maximum_age):
    try:
        at = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return at.tzinfo is not None and 0 <= (now - at).total_seconds() <= maximum_age
    except (AttributeError, TypeError, ValueError):
        return False


def check_scheduled_guard(settings, *, required_seconds, now):
    """Read the repository's actual scheduler and last checked safety cycle.

    This grants no authority to the safety monitor. The admission worker uses
    it only to prove an independent fixed window beyond the short live guard.
    Config/state are read-only; changing monitor settings still uses BuildCoordinator.
    """
    coord = ROOT / ".agents/coord"
    if not (coord / "enabled").is_file():
        raise ValueError("Scheduled training coverage requires this enabled repository")
    registration = read(coord / "config.json").get("monitors", {}).get(SAFETY_MONITOR, {})
    watch = read(coord / "state.json").get("watch", {})
    observed = watch.get("monitors", {}).get(SAFETY_MONITOR, {})
    cycle = read(LOCAL / "scheduled-safety.json")
    until = cycle.get("until_epoch")
    interval = registration.get("every_minutes")
    if (registration.get("enabled") is not True or registration.get("precheck") != "always"
            or type(interval) not in (int, float) or interval != SAFETY_INTERVAL_SECONDS / 60
            or not isinstance(registration.get("id"), str) or not registration["id"]
            or not _recent_time(watch.get("last_tick"), now, 90)
            or not _finite_seconds(until)
            or until - now.timestamp() < required_seconds + training_deadline.ADMISSION_BUFFER_SECONDS):
        raise ValueError("Scheduled training coverage is disabled, stale or too short")
    expected_recipe, expected_account = hash_file(PUBLIC / "recipe.json"), account_hash(settings)
    try:
        command = shlex.split(registration.get("command", ""), posix=False)
    except ValueError:
        command = []
    if (len(command) != 11 or command[0] not in {r".venv\Scripts\python.exe", ".venv/Scripts/python.exe"}
            or command[1:7] != ["-m", "labs.round2.scheduled_safety", "--recipe-sha256", expected_recipe,
                                "--account-sha256", expected_account]
            or command[7] != "--until-epoch" or command[9:] != ["--cycle-seconds", str(SAFETY_CYCLE_SECONDS)]):
        raise ValueError("Scheduled training monitor command differs from its exact contract")
    try:
        command_until = float(command[8])
    except ValueError:
        command_until = float("nan")
    if not _finite_seconds(command_until) or command_until != until:
        raise ValueError("Scheduled training monitor command changed its fixed horizon")
    if (cycle.get("task") != "T78" or cycle.get("status") != "checked"
            or cycle.get("admission_authority") is not False
            or cycle.get("recipe_sha256") != expected_recipe or cycle.get("account_sha256") != expected_account
            or cycle.get("alerts") != [] or cycle.get("errors") != []
            or cycle.get("uncovered_training_deadlines") != []
            or not _recent_time(cycle.get("started_at"), now, SAFETY_FRESH_SECONDS)
            or not _recent_time(cycle.get("finished_at"), now, SAFETY_FRESH_SECONDS)
            or not _recent_time(observed.get("last_run"), now, SAFETY_FRESH_SECONDS)
            or type(observed.get("last_result", {}).get("rc")) is not int
            or observed["last_result"]["rc"] != 0):
        raise ValueError("Scheduled training coverage has no fresh successful safety cycle")
    started = datetime.fromisoformat(cycle["started_at"].replace("Z", "+00:00"))
    finished = datetime.fromisoformat(cycle["finished_at"].replace("Z", "+00:00"))
    recorded = datetime.fromisoformat(observed["last_run"].replace("Z", "+00:00"))
    if not (0 <= (finished - started).total_seconds() <= SAFETY_CYCLE_SECONDS + 30
            and 0 <= (recorded - finished).total_seconds() <= 60):
        raise ValueError("Scheduled training cycle does not match the scheduler's completed run")
    try:
        output = json.loads(observed["last_result"].get("output", ""))
    except (TypeError, ValueError):
        output = {}
    if output != {"status": "checked", "until_epoch": until, "errors": 0, "alerts": 0}:
        raise ValueError("Scheduled training scheduler result differs from the safety cycle")
    expected_sources = {name: hashlib.sha256((ROOT / "labs/round2" / (name + ".py"))
                        .read_text(encoding="utf-8").encode()).hexdigest()
                        for name in ("scheduled_safety", "guard", "serving", "training_deadline")}
    if cycle.get("sources_sha256") != expected_sources:
        raise ValueError("Scheduled training cycle is not running the current reviewed sources")
    return {"kind": "scheduled", "monitor": SAFETY_MONITOR, "monitor_id": registration["id"],
            "until_epoch": until, "cycle_finished_at": cycle["finished_at"],
            "recipe_sha256": expected_recipe, "account_sha256": expected_account,
            "sources_sha256": expected_sources}


def check_guard(settings, *, required_seconds=None):
    path = LOCAL / "guard.json"
    if not path.exists():
        raise ValueError("Start independent training guard before admission")
    guard = read(path)
    now = datetime.now(UTC)
    required_seconds = training_deadline.MAX_LIFETIME_HOURS * 3600 if required_seconds is None else required_seconds
    if not _finite_seconds(required_seconds):
        raise ValueError("Training admission requires a finite positive lifetime")
    if (guard.get("task") != "T78" or guard.get("recipe_sha256") != hash_file(PUBLIC / "recipe.json") or
            guard.get("status") != "running" or guard.get("ready_for_admission") is not True or
            guard.get("account_sha256") != account_hash(settings) or
            not _recent_time(guard.get("at"), now, 90) or not _finite_seconds(guard.get("deadline_epoch")) or
            not _finite_seconds(guard.get("started_at_epoch")) or guard["started_at_epoch"] > now.timestamp()):
        raise ValueError("Independent training guard is stale or mismatched")
    continuous_until = min(guard["deadline_epoch"], guard["started_at_epoch"] + MAX_CONTINUOUS_SECONDS)
    if continuous_until - now.timestamp() < training_deadline.ADMISSION_BUFFER_SECONDS:
        raise ValueError("Independent training guard is too close to its effective process expiry")
    expected_source = hashlib.sha256((ROOT / "labs/round2/guard.py").read_text(encoding="utf-8").encode()).hexdigest()
    if guard.get("source_sha256") != expected_source:
        raise ValueError("Guard process is not running the current reviewed source")
    expected_deadline_source = hashlib.sha256((ROOT / "labs/round2/training_deadline.py").read_text(encoding="utf-8").encode()).hexdigest()
    if guard.get("deadline_source_sha256") != expected_deadline_source:
        raise ValueError("Guard process is not running the current deadline policy")
    if continuous_until - now.timestamp() < required_seconds + training_deadline.ADMISSION_BUFFER_SECONDS:
        return check_scheduled_guard(settings, required_seconds=required_seconds, now=now)
    return {"kind": "continuous", "until_epoch": continuous_until, "at": guard["at"]}


def await_guard(settings, *, required_seconds=None):
    # A guard marks itself unready while verifying the previous admission.
    # Wait only for read-only guard refresh, never repeat a mutation here.
    deadline = time.monotonic() + 120
    while True:
        enabled()
        try:
            return check_guard(settings, required_seconds=required_seconds)
        except (ValueError, FileNotFoundError):
            if time.monotonic() >= deadline:
                raise
            time.sleep(5)


def submit(settings, pack, epochs):
    enabled()
    spec = recipe()
    cid = candidate_id(pack, epochs)
    if pack not in PILOTS:
        selection = read(PUBLIC / "selection.json")
        from labs.round2.select import check as check_selection
        check_selection(selection, root=ROOT)
        chosen = selection["tracks"][pack[0]]
        if (selection.get("status") != "selected" or
                selection["recipe_sha256"] != hash_file(PUBLIC / "recipe.json") or chosen["epochs"] != epochs or
                chosen.get("learning_rate_multiplier") != spec["learning_rate_multiplier"] or
                chosen.get("validation_n") != 200 or chosen.get("invalid_n", 200) > 1 or
                chosen.get("eligible") is not True or chosen.get("request_options") not in spec["request_candidates"]):
            raise ValueError("Final job must match frozen validation selection")
        source = ROOT / chosen["validation_path"]
        if not source.resolve().is_relative_to((PUBLIC / chosen["pack"] / "validation").resolve()):
            raise ValueError("Selection validation path escapes its pilot evidence")
        if hash_file(source) != chosen["validation_file_sha256"]:
            raise ValueError("Selected validation evidence changed")
    expected_cost = spec["inputs"][pack]["estimated_usd_per_epoch"] * epochs
    if expected_cost > 300:
        raise ValueError("Single-operation O6 threshold would be exceeded")
    if not (PUBLIC / "allowance.json").is_file():
        raise ValueError("Record spend allowance before any upload")
    allowance = read(PUBLIC / "allowance.json")
    if allowance.get("recipe_sha256") != hash_file(PUBLIC / "recipe.json"):
        raise ValueError("Spend allowance does not bind this recipe")
    reserved = allowance.get("training_usd")
    if (allowance.get("task") != "T78" or type(reserved) not in (float, int) or
            not math.isfinite(reserved) or reserved < spec["training_allowance_usd"] or
            reserved < spec["training_estimate_usd"]):
        raise ValueError("Spend allowance does not cover the finite cumulative training estimate")
    lifetime = training_deadline.policy(spec, pack, epochs)["lifetime_seconds"]
    await_guard(settings, required_seconds=lifetime)
    reserve_training(cid, expected_cost, spec)
    folder = ROOT / "data/packs" / pack / spec["variant"]
    local = LOCAL / "training" / cid
    public = PUBLIC / "training" / cid
    with lock("submit-" + cid), client_for(settings) as client:
        uploaded = {}
        for split in ("train", "val"):
            uploaded[split] = jobs.upload_file(settings, folder / (split + ".jsonl"), client=client,
                journal_path=LOCAL / "uploads" / pack / (split + ".json"),
                on_created=lambda value: register(value["id"], "file", hours=training_deadline.WATCH_HOURS))
            save(PUBLIC / "uploads" / pack / (split + ".json"),
                 {"id": uploaded[split]["id"], "sha256": spec["inputs"][pack]["hashes"][split + ".jsonl"],
                  "at": stamp(), "account_sha256": account_hash(settings)}, settings)
        hp = {"n_epochs": epochs, "learning_rate_multiplier": spec["learning_rate_multiplier"]}
        intent = {"candidate_id": cid, "pack": pack, "recipe_sha256": hash_file(PUBLIC / "recipe.json"),
                  "account_sha256": account_hash(settings), "hyperparameters": hp,
                  "estimated_training_usd": expected_cost, "training_file": uploaded["train"]["id"],
                  "validation_file": uploaded["val"]["id"], "created_at": stamp()}
        intent_path = public / "intent.json"
        if intent_path.exists():
            old = read(intent_path)
            if any(old.get(k) != v for k, v in intent.items() if k != "created_at"):
                raise ValueError("Saved candidate intent changed")
            intent = old
        else:
            save(intent_path, intent)
        legacy_admission = (public / "submit.json").exists() or (local / "job.json").exists()
        def admitted(value):
            payload = {**intent, "response": value}
            if (public / "submit.json").exists():
                if read(public / "submit.json") != payload:
                    raise ValueError("Recorded admission response changed")
            else:
                save(public / "submit.json", payload, settings)
            lifecycle = training_deadline.freeze(ROOT, cid, intent, value, spec,
                origin="recorded_admission_recovery" if legacy_admission else "new_admission")
            changes = register_lifecycle(lifecycle)
            save(public / "lifecycle-resource-registration.json", {"at": stamp(), "changes": changes})
        await_guard(settings, required_seconds=lifetime)
        result = jobs.submit_sft(settings, uploaded["train"]["id"], model=spec["model"],
            validation_file=uploaded["val"]["id"], training_type="global", hyperparameters=hp,
            suffix="fsi-r2-" + cid + "-78a1", client=client,
            journal_path=local / "job.json", on_created=admitted)
    return result


def collect(settings, cid, client, *, admission=None):
    public = PUBLIC / "training" / cid
    receipt = read(public / "submit.json") if admission is None else admission
    if receipt["account_sha256"] != account_hash(settings):
        raise ValueError("Training receipt belongs to another account")
    job_id = receipt["response"]["id"]
    result = jobs.get_job(settings, job_id, client=client)
    if result["id"] != job_id or result.get("training_file") != receipt["training_file"]:
        raise ValueError("Observed training job identity changed")
    if admission is not None:
        from labs.round2.model_identity import training_model_matches
        original = admission["response"]
        if (any(result.get(key) != original.get(key) for key in
                ("validation_file", "created_at", "suffix"))
                or not training_model_matches("gpt-oss-20b", original["model"], result.get("model"))):
            raise ValueError("Observed training job differs from its pinned admission")
    save(public / "status.json", result, settings)
    if result["status"] in jobs.TERMINAL_STATES:
        save(public / "events.json", jobs.list_events(settings, job_id, client=client), settings)
        save(public / "checkpoints.json", jobs.list_checkpoints(settings, job_id, client=client), settings)
        jobs.download_results(settings, job_id, public / "results", client=client)
        from fsi_ft.cleanup import read_registry, _mark
        with resource_lock():
            registry = ROOT / "evidence/RESOURCES.md"
            for item in read_registry(registry):
                if item.name == job_id and item.owner_task == "T78" and item.status != "terminal":
                    _mark(registry, item, "terminal")
    return result


def pilots(settings, *, poll_seconds=45, monitor=True):
    """Submit exactly six frozen candidates, then collect their terminal results."""
    spec = recipe()
    with lock("pilots"):
        for pack in PILOTS:
            for epochs in spec["epochs"]:
                result = submit(settings, pack, epochs)
                print(json.dumps({"candidate": candidate_id(pack, epochs), "job": result["id"],
                                  "status": result["status"]}), flush=True)
        return _collect_pilot_loop(settings, spec, poll_seconds=poll_seconds, monitor=monitor)


def _transient_collection_error(error):
    """Only explicit SDK/HTTP transport failures may retry this GET-only path."""
    from openai import APIConnectionError, APIStatusError
    import httpx
    if isinstance(error, (APIConnectionError, httpx.TimeoutException, httpx.NetworkError)):
        return True
    if isinstance(error, (APIStatusError, httpx.HTTPStatusError)):
        status = (error.status_code if isinstance(error, APIStatusError) else error.response.status_code)
        return status == 429 or 500 <= status <= 599
    return False


def _collect_pilot_loop(settings, spec, *, poll_seconds, monitor, admissions=None, bindings=None):
    # Only a completed terminal collection is cached. A failure downloading
    # its telemetry must retry collection, never skip missing evidence because
    # status.json already says succeeded. Cache lasts only for this invocation.
    terminal = {}
    failures, retry_started = 0, None
    while True:
        enabled()
        if bindings and any(hash_file(path) != digest for path, digest in bindings.items()):
            raise ValueError("Saved pilot admission or recipe changed during collection")
        statuses = {}
        cid = None
        try:
            with client_for(settings) as client:
                for pack in PILOTS:
                    for epochs in spec["epochs"]:
                        cid = candidate_id(pack, epochs)
                        if admissions is not None and cid in terminal:
                            result = terminal[cid]
                        else:
                            if retry_started is not None and time.monotonic() - retry_started >= COLLECT_RETRY_WINDOW_SECONDS:
                                raise RuntimeError("GET-only collector recovery window exhausted before another request")
                            kwargs = {"admission": admissions[cid]} if admissions is not None else {}
                            result = collect(settings, cid, client, **kwargs)
                            if admissions is not None and result["status"] in jobs.TERMINAL_STATES:
                                terminal[cid] = result
                        # The independent guard alone owns deadline cancellation.
                        statuses[cid] = result["status"]
        except Exception as error:
            if admissions is None or not _transient_collection_error(error):
                raise
            failures += 1
            now = time.monotonic()
            retry_started = now if retry_started is None else retry_started
            delay = min(5 * 2 ** (failures - 1), 60)
            permitted = failures <= COLLECT_MAX_RETRIES and now + delay - retry_started < COLLECT_RETRY_WINDOW_SECONDS
            status_code = getattr(error, "status_code", None)
            if status_code is None:
                status_code = getattr(getattr(error, "response", None), "status_code", None)
            # Never serialize an exception message, request, response body or
            # URL. Every failure gets a distinct receipt, preserving history.
            save(PUBLIC / "collection-retries" / (str(time.time_ns()) + ".json"), {
                "task": "T78", "at": stamp(), "status": "retrying" if permitted else "exhausted",
                "scope": "GET-only pinned pilot collection", "candidate_id": cid,
                "job_id": admissions[cid]["response"]["id"] if cid is not None else None,
                "error_type": type(error).__name__, "http_status": status_code if type(status_code) is int else None,
                "consecutive_failures": failures, "max_retries": COLLECT_MAX_RETRIES,
                "retry_window_seconds": COLLECT_RETRY_WINDOW_SECONDS,
                "elapsed_recovery_seconds": now - retry_started, "retry_delay_seconds": delay if permitted else None,
                "admission_authority": False, "model_failure_inferred": False,
            }, settings)
            if not permitted:
                raise
            time.sleep(delay)
            continue
        save(PUBLIC / "pilot-status.json", {"at": stamp(), "statuses": statuses})
        print(json.dumps(statuses), flush=True)
        failures, retry_started = 0, None
        if not monitor or all(s in jobs.TERMINAL_STATES for s in statuses.values()):
            return statuses
        time.sleep(poll_seconds)


def collect_pilots(settings, *, poll_seconds=45, monitor=True):
    """Resume six recorded admissions without revisiting paid admission paths."""
    from labs.round2.model_identity import training_model_matches
    enabled()
    with lock("pilots"):
        spec = recipe(validate_inputs=False)
        recipe_path = PUBLIC / "recipe.json"
        expected_recipe, expected_account = hash_file(recipe_path), account_hash(settings)
        bindings, admissions, job_ids = {recipe_path: expected_recipe}, {}, set()
        for pack in PILOTS:
            for epochs in spec["epochs"]:
                cid = candidate_id(pack, epochs)
                folder = PUBLIC / "training" / cid
                paths = (folder / "submit.json", folder / "intent.json", LOCAL / "training" / cid / "job.json")
                for path in paths:
                    bindings[path] = hash_file(path)  # Every admission must exist before the first GET.
                admission, intent, journal = map(read, paths)
                response = admission.get("response", {})
                hp = {"n_epochs": epochs, "learning_rate_multiplier": spec["learning_rate_multiplier"]}
                expected = {"candidate_id": cid, "pack": pack, "recipe_sha256": expected_recipe,
                            "account_sha256": expected_account, "hyperparameters": hp}
                if (any(admission.get(k) != v for k, v in expected.items())
                        or admission != {**intent, "response": response}
                        or journal.get("status") != "recorded" or journal.get("response") != response):
                    raise ValueError("Saved pilot admission differs from its exact intent or POST journal")
                train, val, job_id = admission.get("training_file"), admission.get("validation_file"), response.get("id")
                if (any(not isinstance(v, str) or not re.fullmatch(r"file-[A-Za-z0-9_-]+", v) for v in (train, val))
                        or train == val or not isinstance(job_id, str)
                        or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", job_id) or job_id in job_ids):
                    raise ValueError("Saved pilot admission needs distinct exact file and job IDs")
                contract = {"api_version": jobs.API_VERSION,
                            "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
                            "extra_body": {"trainingType": "GlobalStandard"}, "model": spec["model"],
                            "suffix": "fsi-r2-" + cid + "-78a1", "training_file": train, "validation_file": val,
                            "method": {"type": "supervised", "supervised": {"hyperparameters": hp}}}
                created = response.get("created_at")
                if (journal.get("contract") != contract
                        or any(response.get(k) != contract[k] for k in ("training_file", "validation_file", "suffix"))
                        or not training_model_matches(spec["model"], response.get("model"), response.get("model"))
                        or type(created) not in (int, float) or not math.isfinite(created) or created <= 0):
                    raise ValueError("Saved pilot admission identity differs from the frozen request")
                admissions[cid] = admission
                job_ids.add(job_id)
        return _collect_pilot_loop(settings, spec, poll_seconds=poll_seconds, monitor=monitor,
                                   admissions=admissions, bindings=bindings)


def reconcile_lifecycles(settings):
    """Offline migration of exact recorded admissions; no upload, POST or GET."""
    from labs.round2 import guard
    expected = hash_file(PUBLIC / "recipe.json")
    found, alerts = guard.discover(settings, expected, root=ROOT)
    if alerts:
        raise ValueError("Lifecycle migration requires reconciled exact admissions: " + json.dumps(alerts))
    changes = []
    for identity in found.values():
        changes.extend(register_lifecycle(identity["lifecycle"]))
    receipt = {"at": stamp(), "task": "T78", "recipe_sha256": expected,
               "policy_source_sha256": training_deadline.SOURCE_SHA256,
               "job_ids": sorted(found), "changes": changes,
               "service_calls": 0, "admission_journals_modified": False}
    save(PUBLIC / ("lifecycle-migration-" + str(time.time_ns()) + ".json"), receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "pilots", "collect-pilots", "submit", "status", "reconcile-lifecycles"])
    parser.add_argument("--variant", choices=["round2", "round2-c"], default="round2")
    parser.add_argument("--pack", choices=PACKS)
    parser.add_argument("--epochs", type=int, choices=[1, 2, 3])
    args = parser.parse_args()
    os.chdir(ROOT)
    if args.action == "prepare":
        result = prepare(args.variant)
    else:
        enabled()
        from fsi_ft.config import Settings
        settings = Settings.load()
        try:
            if args.action == "pilots":
                result = pilots(settings)
            elif args.action == "collect-pilots":
                result = collect_pilots(settings)
            elif args.action == "submit":
                result = submit(settings, args.pack, args.epochs)
            elif args.action == "reconcile-lifecycles":
                result = reconcile_lifecycles(settings)
            else:
                with client_for(settings) as client:
                    result = collect(settings, candidate_id(args.pack, args.epochs), client)
        except Exception as exc:
            save(PUBLIC / (args.action + "-error-" + str(time.time_ns()) + ".json"),
                 {"at": stamp(), "type": type(exc).__name__, "message": str(exc),
                  "body": getattr(exc, "body", None)}, settings)
            raise RuntimeError("T78 action failed; inspect sanitized error receipt before retry") from None
    print(json.dumps({"action": args.action, "result": result}, default=str), flush=True)


if __name__ == "__main__":
    main()
