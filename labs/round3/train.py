"""Journalled round-3 SFT admission and GET-only collection (T83).

Run live commands as AgentBus durable jobs. This module opens only round-3
training and validation inputs. It never reads a held-out split. Admission
requires the exact preregistration bytes to exist in Git HEAD before upload.

    python -m labs.round3.train check
    python -m labs.round3.train submit --pack a-extract --epochs 1
    python -m labs.round3.train run
    python -m labs.round3.train collect --watch

The twelve initial candidates are independent one-, two- and three-epoch
jobs. Selection belongs to the validation runner, never to this module.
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
import subprocess
import time

from fsi_ft import jobs
from fsi_ft.cleanup import DONE, _mark, read_registry, record_resource
from fsi_ft.data import hash_file, read_jsonl, validate_jsonl, validate_split_isolation
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab04.run_cloud import resource_lock
from labs.round2.model_identity import training_model_matches

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "evidence/round3"
LOCAL = ROOT / "outputs/round3"
PACKS = ("a-extract", "a-code", "b-extract", "b-code")
INPUT_NAMES = ("train.jsonl", "val.jsonl", "train.meta.jsonl", "val.meta.jsonl", "manifest.json")
RATE_USD_PER_MILLION = 3.60
RATE_SOURCE = "https://azure.microsoft.com/en-us/pricing/details/azure-openai/"
MAX_COLLECTION_SECONDS = 4 * 3600
RESOURCE_HOURS = 24
SOURCE_PATHS = {"labs/round3/score.py", "evidence/round2/recipe.json",
                "evidence/round2/o20-a-extract-selection.json",
                "evidence/round2/o20-b-code-selection.json"}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def account_hash(settings):
    return hashlib.sha256(settings.account_resource_id.encode()).hexdigest()


def client_for(settings):
    """Use the process's mapped CLI profile without changing shared settings."""
    from fsi_ft.clients import make_client
    from labs.round2.scoped_host import ScopedCliCredential
    return make_client(settings, credential=ScopedCliCredential(settings), timeout=120, max_retries=0)


@contextmanager
def lock(name="training"):
    """One admission/collection worker per repository; the OS releases on exit."""
    if name not in {"training", "expiry"}:
        raise ValueError("Unknown round-3 worker lock")
    path = LOCAL / (name + ".lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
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


def committed_bytes(path):
    relative = Path(path).relative_to(ROOT).as_posix()
    result = subprocess.run(["git", "show", "HEAD:" + relative], cwd=ROOT,
                            capture_output=True, check=False)
    if result.returncode or result.stdout != Path(path).read_bytes():
        raise ValueError("Pre-registration must be committed with its exact current bytes before admission")
    return subprocess.run(["git", "log", "-1", "--format=%H", "--", relative], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def preregistration():
    path = PUBLIC / "preregistration.json"
    spec = read(path)
    if (spec.get("schema_version") != 1 or spec.get("task") != "T83"
            or spec.get("model") != "gpt-oss-20b" or spec.get("training_type") != "global"
            or spec.get("learning_rate_multiplier") != 0.3 or spec.get("epochs") != [1, 2, 3]
            or set(spec.get("inputs", {})) != set(PACKS)):
        raise ValueError("Pre-registration differs from the declared initial round-3 experiment")
    commit = committed_bytes(path)
    verify_sources(spec)
    return spec, {"preregistration_sha256": hash_file(path), "preregistration_commit": commit}


def verify_sources(spec):
    bindings = spec.get("source_bindings", {})
    if set(bindings) != SOURCE_PATHS:
        raise ValueError("Pre-registration must pin the scorer and the three round-2 recipe/selection sources")
    for name, expected in bindings.items():
        if hash_file(ROOT / name) != expected:
            raise ValueError("A pre-registered source changed before training admission")


def candidate_id(pack, epochs):
    if pack not in PACKS or type(epochs) is not int or epochs not in (1, 2, 3):
        raise ValueError("Candidate requires one of the four packs and 1, 2 or 3 epochs")
    return f"{pack}-e{epochs}-lr03"


def validate_inputs(pack, spec):
    """Pin bytes, schema, gold and split isolation using train/val only."""
    if pack not in PACKS:
        raise ValueError("Only round-3 training/validation packs are allowed")
    from jsonschema import Draft202012Validator
    folder = ROOT / "data/packs" / pack / "round3"
    expected = spec["inputs"][pack]
    manifest = read(folder / "manifest.json")
    if expected.get("generator_version") != "1.7.8" or manifest.get("generator_version") != "1.7.8":
        raise ValueError("Training requires the approved generator 1.7.8 split")
    hashes = {name: hash_file(folder / name) for name in INPUT_NAMES}
    if hashes != expected.get("hashes"):
        raise ValueError("Round-3 input bytes differ from the pre-registration")
    for name in INPUT_NAMES[:-1]:
        if manifest["sha256"][name] != hashes[name]:
            raise ValueError("Round-3 manifest does not bind the written split")
    paths = {split: folder / (split + ".jsonl") for split in ("train", "val")}
    schema_hashes, counts = {}, {}
    all_ids = set()
    for split, path in paths.items():
        validate_jsonl(path).require_valid()
        rows = read_jsonl(path)
        metadata = read_jsonl(folder / (split + ".meta.jsonl"))
        size = 2400 if split == "train" else 300
        if len(rows) != size or len(metadata) != size:
            raise ValueError("Round-3 training/validation split is incomplete")
        counts[split] = size
        validators = {}
        for row, meta in zip(rows, metadata, strict=True):
            identity = meta.get("id")
            if not isinstance(identity, str) or identity in all_ids:
                raise ValueError("Missing or duplicate train/validation identity")
            all_ids.add(identity)
            messages = row["messages"]
            if [m["role"] for m in messages] != ["system", "user", "assistant"]:
                raise ValueError("Training requires system/user/assistant messages")
            target = json.loads(messages[-1]["content"])
            if target != meta["target"]:
                raise ValueError("Assistant gold differs from approved metadata")
            subtask = meta["subtask"]
            if not isinstance(subtask, str) or not re.fullmatch(r"[a-z_]+", subtask):
                raise ValueError("Invalid training subtask")
            path = ROOT / "data/schemas/round3" / f"{pack}.{subtask}.schema.json"
            if subtask not in validators:
                validators[subtask] = Draft202012Validator(read(path))
                schema_hashes[path.relative_to(ROOT).as_posix()] = hash_file(path)
            validators[subtask].validate(target)
    isolation = validate_split_isolation(paths, key=lambda row: row["messages"][1]["content"])
    if isolation.get("overlap_count", 0) or isolation.get("overlaps"):
        raise ValueError("Training and validation inputs overlap")
    # This planning estimate is deliberately labelled, not a tokenizer or an
    # invoice. UTF-8 bytes / 3 with a 50% margin errs above normal English text.
    estimated_tokens = math.ceil((folder / "train.jsonl").stat().st_size / 3 * 1.5)
    return {"hashes": hashes, "counts": counts, "schemas": schema_hashes,
            "estimated_tokens_per_epoch": estimated_tokens,
            "estimate_basis": "UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens",
            "estimated_usd_per_epoch": estimated_tokens / 1e6 * RATE_USD_PER_MILLION}


def write_once(path, value, settings=None):
    """An immutable public intent cannot silently become another operation."""
    from labs.lab00.run_cloud import safe
    value = safe(value, settings) if settings else value
    if path.exists():
        if read(path) != value:
            raise ValueError("Existing operation receipt differs from its frozen intent")
    else:
        save(path, value)


def register(name, kind, delete_by):
    registry = ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        matches = [r for r in read_registry(registry) if r.name == name and r.type == kind]
        if any(r.owner_task != "T83" for r in matches) or len(matches) > 1:
            raise ValueError("Exact resource already belongs to another owner or has duplicate rows")
        if not matches:
            record_resource(name, kind, owner_task="T83", delete_by=delete_by, registry=registry)


def record_spend(cid, intent):
    """One pre-operation estimate row per candidate; no second ledger."""
    path = ROOT / "evidence/SPEND.md"
    marker = f"<!-- T83 training {cid} -->"
    with resource_lock("spend.lock"):
        old = path.read_text(encoding="utf-8") if path.exists() else "# Workshop spend\n"
        if marker in old:
            return
        text = (f"\n{marker}\n"
                f"- {intent['created_at']}: T83 `{cid}` SFT, estimated USD "
                f"{intent['estimated_training_usd']:.6f}. "
                f"{intent['estimate_basis']}. {intent['hyperparameters']['n_epochs']} epochs, "
                f"USD {RATE_USD_PER_MILLION:.2f}/million training tokens "
                f"([dated pricing basis]({RATE_SOURCE})). "
                f"[Operation intent](round3/training/{cid}/intent.json). "
                "Reconcile against terminal telemetry; this is not an invoice.\n")
        path.write_text(old.rstrip() + "\n" + text, encoding="utf-8")


def settle_spend(cid, summary):
    """Amend the same estimate entry once terminal token telemetry is known."""
    path = ROOT / "evidence/SPEND.md"
    marker = f"<!-- T83 training {cid} -->"
    with resource_lock("spend.lock"):
        text = path.read_text(encoding="utf-8")
        if text.count(marker) != 1:
            raise ValueError("Cannot reconcile a missing or duplicate training estimate")
        start = text.index(marker)
        end = text.find("\n", text.index("\n", start) + 1)
        if end < 0:
            end = len(text)
        line_start = text.index("\n", start) + 1
        original = text[line_start:end].split(" Terminal receipt: ", 1)[0]
        cost = summary["cost_estimate_usd"]
        outcome = (f"{summary['billed_training_tokens']} reported training tokens; "
                   f"settled estimate USD {cost:.6f}, replacing the earlier estimate" if cost is not None else
                   "training token usage remains unknown; the earlier estimate remains unreconciled")
        line = (original + f" Terminal receipt: `{summary['status']}`, {outcome}. "
                f"[Terminal summary](round3/training/{cid}/summary.json).")
        updated = text[:line_start] + line + text[end:]
        if updated != text:
            path.write_text(updated, encoding="utf-8")


def _deadline(created):
    return (datetime.fromisoformat(created.replace("Z", "+00:00")) +
            timedelta(hours=RESOURCE_HOURS)).isoformat(timespec="seconds")


def uploads(settings, pack, spec, binding, validated, client):
    folder = ROOT / "data/packs" / pack / "round3"
    public, local = PUBLIC / "uploads" / pack, LOCAL / "uploads" / pack
    intent_path = public / "intent.json"
    expected = {"task": "T83", "pack": pack, **binding,
                "account_sha256": account_hash(settings), "hashes": validated["hashes"]}
    if intent_path.exists():
        intent = read(intent_path)
        if any(intent.get(key) != value for key, value in expected.items()):
            raise ValueError("Upload intent changed its account, preregistration or data")
    else:
        intent = {**expected, "created_at": stamp()}
        write_once(intent_path, intent)
    uploaded = {}
    for split in ("train", "val"):
        enabled(ROOT)
        def admitted(response, split=split):
            payload = {**intent, "split": split, "response": response}
            write_once(public / (split + ".json"), payload, settings)
            register(response["id"], "file", _deadline(intent["created_at"]))
        uploaded[split] = jobs.upload_file(settings, folder / (split + ".jsonl"), client=client,
            journal_path=local / (split + ".json"), on_created=admitted)
    return uploaded


def submit(settings, pack, epochs):
    cid = candidate_id(pack, epochs)
    enabled(ROOT)
    spec, binding = preregistration()
    validated = validate_inputs(pack, spec)
    public, local = PUBLIC / "training" / cid, LOCAL / "training" / cid
    # A recorded admission takes the GET-only route when resumed. In
    # particular it does not need still-retained input files on the service.
    if (public / "submit.json").exists():
        return checked_admission(settings, cid)["response"]
    with client_for(settings) as client:
        files = uploads(settings, pack, spec, binding, validated, client)
        expected = {"task": "T83", "candidate_id": cid, "pack": pack, **binding,
                    "account_sha256": account_hash(settings), "model": spec["model"],
                    "training_type": spec["training_type"], "input_hashes": validated["hashes"],
                    "schema_hashes": validated["schemas"],
                    "hyperparameters": {"n_epochs": epochs, "learning_rate_multiplier": 0.3},
                    "training_file": files["train"]["id"], "validation_file": files["val"]["id"],
                    "suffix": "fsi-r3-" + cid + "-83a1",
                    "estimated_training_usd": validated["estimated_usd_per_epoch"] * epochs,
                    "estimate_basis": validated["estimate_basis"]}
        intent_path = public / "intent.json"
        if intent_path.exists():
            intent = read(intent_path)
            if any(intent.get(key) != value for key, value in expected.items()):
                raise ValueError("Candidate intent changed")
        else:
            intent = {**expected, "created_at": stamp()}
            write_once(intent_path, intent)
        record_spend(cid, intent)
        enabled(ROOT)
        # Close the local validation-to-POST gap. Upload uses the same bytes,
        # and the service contract is journalled before the one allowed POST.
        if hash_file(PUBLIC / "preregistration.json") != binding["preregistration_sha256"]:
            raise ValueError("Pre-registration changed during upload")
        verify_sources(spec)
        for filename, digest in validated["hashes"].items():
            if hash_file(ROOT / "data/packs" / pack / "round3" / filename) != digest:
                raise ValueError("Training input changed during upload")
        def admitted(response):
            write_once(public / "submit.json", {**intent, "response": response}, settings)
            register(response["id"], "job", _deadline(intent["created_at"]))
        return jobs.submit_sft(settings, files["train"]["id"], model=spec["model"],
            validation_file=files["val"]["id"], training_type="global",
            hyperparameters=intent["hyperparameters"], suffix=intent["suffix"], client=client,
            journal_path=local / "job.json", on_created=admitted)


def checked_admission(settings, cid):
    """Validate local immutable receipts without uploading or starting a job."""
    if cid not in {candidate_id(p, e) for p in PACKS for e in (1, 2, 3)}:
        raise ValueError("Unknown round-3 candidate")
    public, local = PUBLIC / "training" / cid, LOCAL / "training" / cid
    intent, admission, journal = (read(public / "intent.json"), read(public / "submit.json"),
                                  read(local / "job.json"))
    response = admission.get("response", {})
    if (intent.get("task") != "T83" or intent.get("candidate_id") != cid
            or intent.get("account_sha256") != account_hash(settings)
            or admission != {**intent, "response": response}
            or journal.get("status") != "recorded" or journal.get("response") != response):
        raise ValueError("Recorded admission differs from its exact account, intent or POST journal")
    if not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(response.get("id", ""))):
        raise ValueError("Recorded admission has no safe exact job ID")
    for key in ("training_file", "validation_file", "suffix"):
        if response.get(key) != intent[key]:
            raise ValueError("Admitted training identity differs from the requested intent")
    contract = {"api_version": jobs.API_VERSION,
                "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
                "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b",
                "suffix": intent["suffix"], "training_file": intent["training_file"],
                "validation_file": intent["validation_file"],
                "method": {"type": "supervised", "supervised": {"hyperparameters": intent["hyperparameters"]}}}
    if (journal.get("contract") != contract
            or not training_model_matches("gpt-oss-20b", response.get("model"), response.get("model"))):
        raise ValueError("Recorded admission differs from its frozen service request")
    return admission


def collect_one(settings, cid, client):
    enabled(ROOT)
    admission = checked_admission(settings, cid)
    original = admission["response"]
    observed = jobs.get_job(settings, original["id"], client=client)
    if (any(observed.get(key) != original.get(key) for key in
            ("id", "training_file", "validation_file", "created_at", "suffix"))
            or not training_model_matches("gpt-oss-20b", original.get("model"), observed.get("model"))):
        raise ValueError("Observed job identity differs from its pinned admission")
    public = PUBLIC / "training" / cid
    # Routine polling writes only ignored state; terminal evidence is public.
    save(LOCAL / "training" / cid / "status.json", observed, settings)
    if observed.get("status") not in jobs.TERMINAL_STATES:
        return observed
    save(public / "status.json", observed, settings)
    events = jobs.list_events(settings, original["id"], client=client)
    checkpoints = jobs.list_checkpoints(settings, original["id"], client=client)
    save(public / "events.json", events, settings)
    save(public / "checkpoints.json", checkpoints, settings)
    # Download into ignored storage first. Only text telemetry, sanitized with
    # the project's known connection identifiers, enters committed evidence.
    paths = jobs.download_results(settings, original["id"], LOCAL / "training" / cid / "results", client=client)
    from labs.lab00.run_cloud import safe
    results = []
    for path in paths:
        content = safe(Path(path).read_text(encoding="utf-8-sig"), settings)
        destination = public / "results" / Path(path).name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        results.append({"path": destination.relative_to(ROOT).as_posix(), "sha256": hash_file(destination)})
    for file_id in observed.get("result_files") or []:
        register(file_id, "file", _deadline(admission["created_at"]))
    if observed.get("fine_tuned_model"):
        register(observed["fine_tuned_model"], "fine-tuned model", _deadline(admission["created_at"]))
    billed = [int(m.group(1)) for e in events
              if (m := re.search(r"Training tokens billed:\s*(\d+)", str(e.get("message", ""))))]
    tokens = billed[-1] if billed else observed.get("trained_tokens")
    summary = {"task": "T83", "candidate_id": cid, "collected_at": stamp(),
               "job_id": original["id"], "status": observed["status"],
               "fine_tuned_model": observed.get("fine_tuned_model"), "model": observed.get("model"),
               "requested_hyperparameters": admission["hyperparameters"],
               "preregistration_sha256": admission["preregistration_sha256"],
               "trained_tokens": observed.get("trained_tokens"), "billed_training_tokens": tokens,
               "cost_estimate_usd": tokens / 1e6 * RATE_USD_PER_MILLION if type(tokens) is int else None,
               "cost_basis": "Dated token rate; service telemetry, not an invoice", "results": results,
               "selection": "All terminal candidates retained. Epochs are selected later on round-3 validation only."}
    save(public / "summary.json", summary)
    settle_spend(cid, summary)
    registry = ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        for item in read_registry(registry):
            if item.name == original["id"] and item.owner_task == "T83" and item.status not in DONE:
                _mark(registry, item, "terminal")
    return observed


def expire(settings):
    """One exact-ID expiry check for an AgentBus monitor, never an admission.

    A live owner schedules this independently of the four-hour collector.
    Ordinary checks write ignored state only. A due cancellation is public
    evidence. No journal or receipt ever moves an existing expiry forwards.
    """
    enabled(ROOT)
    outcomes = []
    with client_for(settings) as client:
        for path in sorted((PUBLIC / "training").glob("*/submit.json")):
            cid = path.parent.name
            admission = checked_admission(settings, cid)
            deadline = datetime.fromisoformat(_deadline(admission["created_at"]))
            if datetime.now(UTC) < deadline:
                outcomes.append({"candidate_id": cid, "status": "not_due", "delete_by": deadline.isoformat()})
                continue
            original = admission["response"]
            observed = jobs.get_job(settings, original["id"], client=client)
            if (any(observed.get(key) != original.get(key) for key in
                    ("id", "training_file", "validation_file", "created_at", "suffix"))
                    or not training_model_matches("gpt-oss-20b", original.get("model"), observed.get("model"))):
                raise ValueError("Expired job differs from its pinned admission; no cancellation sent")
            if observed["status"] in jobs.TERMINAL_STATES:
                outcomes.append({"candidate_id": cid, "job_id": original["id"], "status": observed["status"]})
                continue
            enabled(ROOT)
            receipt = {"task": "T83", "candidate_id": cid, "job_id": original["id"],
                       "at": stamp(), "deadline": deadline.isoformat(), "status": "cancel_pending"}
            cancel_path = PUBLIC / "training" / cid / ("expiry-" + str(time.time_ns()) + ".json")
            save(cancel_path, receipt)
            try:
                cancelled = jobs.cancel_job(settings, original["id"], client=client)
            except Exception as error:
                failure("expire", error, cid)
                raise
            save(cancel_path, {**receipt, "status": "cancel_requested", "response": cancelled}, settings)
            outcomes.append({"candidate_id": cid, "job_id": original["id"],
                             "status": "cancel_requested", "observed_status": cancelled.get("status")})
    result = {"task": "T83", "at": stamp(), "action": "expire", "admission_authority": False,
              "outcomes": outcomes}
    save(LOCAL / "expiry-status.json", result)
    return result


def failure(action, error, cid=None):
    """Never emit exception strings, request objects, response bodies or URLs."""
    status = getattr(error, "status_code", None)
    value = {"task": "T83", "at": stamp(), "action": action, "candidate_id": cid,
             "error_type": type(error).__name__, "http_status": status if type(status) is int else None,
             "note": "Inspect the local POST journal before retrying. Unknown outcomes are never replayed."}
    code = getattr(error, "code", None)
    if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", code):
        value["error_code"] = code
    save(PUBLIC / "errors" / (str(time.time_ns()) + ".json"), value)
    return value


def collect(settings, *, watch=False, seconds=MAX_COLLECTION_SECONDS, poll_seconds=60):
    if (type(seconds) not in (int, float) or not 0 < seconds <= MAX_COLLECTION_SECONDS
            or type(poll_seconds) not in (int, float) or not 0 < poll_seconds <= 60):
        raise ValueError("Collection needs a positive window <=4 hours and poll interval <=60 seconds")
    deadline = time.monotonic() + seconds
    terminal, last = set(), {}
    while True:
        enabled(ROOT)
        paths = sorted((PUBLIC / "training").glob("*/submit.json"))
        if not paths:
            raise ValueError("No recorded round-3 admissions to collect")
        errors = []
        with client_for(settings) as client:
            for path in paths:
                cid = path.parent.name
                if time.monotonic() >= deadline:
                    break
                if cid in terminal:
                    continue
                try:
                    observed = collect_one(settings, cid, client)
                    last[cid] = {"job_id": observed["id"], "status": observed["status"]}
                    if observed["status"] in jobs.TERMINAL_STATES:
                        terminal.add(cid)
                except Exception as error:
                    errors.append(failure("collect", error, cid))
        state = {"task": "T83", "at": stamp(), "candidates": last,
                 "errors": errors, "all_terminal": len(terminal) == len(paths),
                 "recorded_admission_count": len(paths),
                 "missing_initial_candidates": sorted({candidate_id(p, e) for p in PACKS for e in (1, 2, 3)} -
                                                      {path.parent.name for path in paths})}
        save(LOCAL / "training-status.json", state)
        print(json.dumps(state), flush=True)
        if state["all_terminal"] or not watch or time.monotonic() >= deadline:
            return state
        time.sleep(min(poll_seconds, max(0, deadline - time.monotonic())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "submit", "run", "collect", "expire"))
    parser.add_argument("--pack", choices=PACKS)
    parser.add_argument("--epochs", type=int, choices=(1, 2, 3))
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--seconds", type=float, default=MAX_COLLECTION_SECONDS)
    args = parser.parse_args()
    os.chdir(ROOT)
    enabled(ROOT)
    if args.action == "check":
        spec, binding = preregistration()
        value = {"task": "T83", **binding, "inputs": {p: validate_inputs(p, spec) for p in PACKS}}
        save(LOCAL / "training-check.json", value)
        print(json.dumps({"status": "checked", "packs": list(PACKS), **binding}), flush=True)
        return
    from fsi_ft.config import Settings
    settings = Settings.load(ROOT / ".env")
    try:
        with lock("expiry" if args.action == "expire" else "training"):
            if args.action == "submit":
                result = submit(settings, args.pack, args.epochs)
                print(json.dumps({"id": result["id"], "status": result["status"]}), flush=True)
            elif args.action == "collect":
                collect(settings, watch=args.watch, seconds=args.seconds)
            elif args.action == "expire":
                print(json.dumps(expire(settings)), flush=True)
            else:
                if not 0 < args.seconds <= MAX_COLLECTION_SECONDS:
                    raise ValueError("Run window must be positive and at most four hours")
                deadline = time.monotonic() + args.seconds
                for pack in (args.pack,) if args.pack else PACKS:
                    for epoch in (args.epochs,) if args.epochs else (1, 2, 3):
                        if time.monotonic() >= deadline:
                            raise TimeoutError("Bounded admission window ended; resume exact recorded journals")
                        cid = candidate_id(pack, epoch)
                        try:
                            result = submit(settings, pack, epoch)
                            print(json.dumps({"candidate_id": cid, "job_id": result["id"],
                                              "status": result["status"]}), flush=True)
                        except Exception as error:
                            print(json.dumps(failure("submit", error, cid)), flush=True)
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Bounded admission window ended; resume with GET-only collection")
                collect(settings, watch=True, seconds=remaining)
    except Exception as error:
        print(json.dumps(failure(args.action, error)), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
