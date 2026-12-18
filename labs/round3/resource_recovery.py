"""Q80: exact batch-one recovery on an explicitly bound second resource.

Prepare and commit the additive amendment before starting its guard. A live
guard is required before uploads or training POSTs. Separate durable actions
are prepare, guard, upload, submit and collect. Guard slices last at most 23
hours; relaunches retain the one fixed final horizon. This module never changes
the fifteen prior jobs, their sources, or any held-out input.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime
import errno
import hashlib
import json
from pathlib import Path
import re
import time

from fsi_ft import jobs
from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2.model_identity import training_model_matches
from . import ledger, recovery_guard, recovery_validation as q79, terminal_collection, train

ROOT = Path(__file__).resolve().parents[2]
PACKS = ("a-code", "b-extract", "b-code")
FINAL_HORIZON = "2026-12-20T19:30:00+00:00"
KIND = "round3-recovery-resource-q80"
ADMISSION_SOURCES = ("labs/round3/resource_recovery.py", "labs/round3/recovery_validation.py",
    "labs/round3/recovery_guard.py", "labs/round3/train.py", "labs/round3/ledger.py",
    "labs/round3/terminal_collection.py", "harness/fsi_ft/jobs.py",
    "labs/round2/model_identity.py", "labs/round2/scoped_host.py")
MAX_SLICE_SECONDS = 23 * 3600
# Nine sequential GET/cancel pairs, up to 120s token acquisition, source
# checks and a safety allowance. This is operational headroom, not a claim
# that an unavailable service will acknowledge every cancellation on time.
CANCEL_MARGIN = 1800
MARGIN = CANCEL_MARGIN + 60
RECEIPT_DRAIN_SECONDS = 900
TERMINAL = {"succeeded", "failed", "cancelled", "canceled"}


def amendment_path(pack=None, *, root=ROOT):
    if pack is not None and pack not in PACKS:
        raise ValueError("Q80 permits additional packs only, never a duplicate A-extract grid")
    return Path(root) / "evidence/round3/recovery/bs1-r1/resource-amendment-q80.json"


def _date(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("Q80 lifecycle requires explicit UTC dates")
    return parsed.timestamp()


def _cid(pack, epoch):
    if pack not in PACKS:
        raise ValueError("This resource route excludes A-extract")
    return train.candidate_id(pack, epoch) + "-bs1-r1"


def _parse(cid):
    found = re.fullmatch(r"(a-code|b-extract|b-code)-e([123])-lr03-bs1-r1", str(cid))
    if found is None:
        raise ValueError("Unknown resource recovery candidate")
    return found[1], int(found[2])


def _base(root=ROOT, public=True):
    return Path(root) / ("evidence" if public else "outputs") / "round3/recovery/bs1-r1"


def _committed(root, relative):
    return q79._committed(Path(root), relative)


def _binding(settings):
    return {"account_sha256": train.account_hash(settings),
            "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
            "serving_endpoint_sha256": canonical_hash(settings.openai_endpoint)}


def _check_amendment(value):
    if (value.get("kind") != KIND or value.get("task") != "T83"
            or value.get("authority_question") != "Q80" or value.get("delete_by") != FINAL_HORIZON
            or value.get("cancel_margin_seconds") != CANCEL_MARGIN
            or value.get("terminal_receipt_drain_seconds") != RECEIPT_DRAIN_SECONDS
            or value.get("packs") != list(PACKS) or value.get("epochs") != [1, 2, 3]
            or value.get("hyperparameters") != {"batch_size": 1, "learning_rate_multiplier": .3}
            or value.get("expected_candidate_ids") != [_cid(p, e) for e in (1, 2, 3) for p in PACKS]
            or set(value.get("source_hashes", {})) != set(ADMISSION_SOURCES)
            or set(value.get("source_commits", {})) != set(ADMISSION_SOURCES)
            or any(re.fullmatch(r"[a-f0-9]{64}", str(v)) is None for v in value.get("source_hashes", {}).values())
            or any(re.fullmatch(r"[a-f0-9]{40}", str(v)) is None for v in value.get("source_commits", {}).values())
            or set(value.get("input_hashes", {})) != set(PACKS)
            or not 0 < _date(value["delete_by"]) - _date(value["created_at"]) <= 7 * 86400
            or value.get("primary", {}).get("account_sha256") == value.get("target", {}).get("account_sha256")):
        raise ValueError("Q80 resource amendment differs from its fixed scope/window")
    for route in ("primary", "target"):
        if set(value.get(route, {})) != {"account_sha256", "endpoint_sha256", "serving_endpoint_sha256"} or any(
                re.fullmatch(r"[a-f0-9]{64}", str(v)) is None for v in value[route].values()):
            raise ValueError("Q80 requires exact source and target account/endpoint bindings")
    return value


def prepare(primary, target, *, root=ROOT):
    """Offline only. The resulting amendment still needs its explicit commit."""
    root = Path(root)
    train.enabled(root)
    if _binding(primary)["account_sha256"] == _binding(target)["account_sha256"]:
        raise ValueError("Q80 requires a separately bound second resource")
    path = amendment_path(root=root)
    existing = train.read(path) if path.exists() else None
    spec, registration = train.preregistration()
    original_amendment = root / q79.AMENDMENT
    old = json.loads(_committed(root, q79.AMENDMENT))
    if old["original_preregistration_sha256"] != registration["preregistration_sha256"]:
        raise ValueError("Q79 and original registration differ")
    value = {"schema_version": 1, "task": "T83", "kind": KIND, "authority_question": "Q80",
        "created_at": existing["created_at"] if existing is not None else train.stamp(), "delete_by": FINAL_HORIZON,
        "cancel_margin_seconds": CANCEL_MARGIN, "terminal_receipt_drain_seconds": RECEIPT_DRAIN_SECONDS,
        "primary": _binding(primary), "target": _binding(target), "packs": list(PACKS),
        "epochs": [1, 2, 3], "hyperparameters": {"batch_size": 1, "learning_rate_multiplier": .3},
        "expected_candidate_ids": [_cid(p, e) for e in (1, 2, 3) for p in PACKS],
        "original_preregistration_sha256": registration["preregistration_sha256"],
        "q79_amendment_sha256": hash_file(original_amendment),
        "input_hashes": {p: spec["inputs"][p]["hashes"] for p in PACKS},
        "source_hashes": {name: hash_file(root / name) for name in ADMISSION_SOURCES},
        "source_commits": {name: train.committed_bytes(root / name) for name in ADMISSION_SOURCES},
        "policy": "Original terminal OOM only; full e1/e2/e3 per recovered pack; e1 across eligible packs before e2, then e3. Original jobs stay untouched. Validation-only epoch choice.",
        "lifecycle": "At most 23h guard slices with unchanged final horizon; cancellation starts 30min before it with token/source-check headroom. After it, at most15min of GET-only terminal receipts; no POST, new training or deadline renewal. Owner relaunch tracked by AgentBus."}
    _check_amendment(value)
    if existing is not None:
        if {k: v for k, v in existing.items() if k != "created_at"} != {k: v for k, v in value.items() if k != "created_at"}:
            raise ValueError("Resource amendment already exists with another immutable scope")
        return _check_amendment(existing)
    train.write_once(path, value)
    return value


def load_amendment(*, root=ROOT, historical_sources=False):
    if type(historical_sources) is not bool:
        raise ValueError("Historical source verification must be explicitly enabled for evaluation")
    root = Path(root)
    path = amendment_path(root=root)
    value = _check_amendment(json.loads(_committed(root, path.relative_to(root).as_posix())))
    for name, digest in value["source_hashes"].items():
        if historical_sources:
            # Evaluation of completed jobs verifies the recorded training Git
            # blobs. Training callers retain the current-source check below.
            from . import candidate_lineage
            candidate_lineage.historical_training_source(root, name, digest, value["source_commits"][name])
        elif hashlib.sha256(_committed(root, name)).hexdigest() != digest:
            raise ValueError("Q80 source changed after its prospective amendment")
    if (hash_file(root / q79.AMENDMENT) != value["q79_amendment_sha256"]
            or hash_file(root / q79.REGISTRATION) != value["original_preregistration_sha256"]):
        raise ValueError("Q80 original recipe or preregistration changed")
    return value


def _trigger(pack, amendment, *, root=ROOT, before=None):
    values = []
    for epoch in (1, 2, 3):
        cid = train.candidate_id(pack, epoch)
        path = Path(root) / "evidence/round3/training" / cid / "status.json"
        if not path.is_file():
            continue
        status = json.loads(_committed(root, path.relative_to(root).as_posix()))
        message = str((status.get("error") or {}).get("message", ""))
        if status.get("status") != "failed" or "out of memory" not in message.casefold():
            continue
        admission_path = path.with_name("submit.json")
        admission = json.loads(_committed(root, admission_path.relative_to(root).as_posix()))
        intent = json.loads(_committed(root, path.with_name("intent.json").relative_to(root).as_posix()))
        initial = admission.get("response", {})
        if (admission.get("account_sha256") != amendment["primary"]["account_sha256"]
                or admission != {**intent, "response": initial}
                or admission.get("task") != "T83" or admission.get("pack") != pack
                or admission.get("candidate_id") != cid
                or admission.get("preregistration_sha256") != amendment["original_preregistration_sha256"]
                or admission.get("input_hashes") != amendment["input_hashes"][pack]
                or admission.get("hyperparameters") != {"n_epochs": epoch, "learning_rate_multiplier": .3}
                or type(initial.get("created_at")) is not int
                or re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(initial.get("id", ""))) is None
                or any(initial.get(k) != admission.get(k) for k in ("training_file", "validation_file", "suffix"))
                or any(status.get(k) != initial.get(k) for k in terminal_collection.IDENTITY)
                or type(status.get("finished_at")) is not int
                or status["finished_at"] < initial["created_at"] or status.get("fine_tuned_model")
                or status.get("hyperparameters", {}).get("n_epochs") != epoch
                or status.get("hyperparameters", {}).get("learning_rate_multiplier") != .3
                or not training_model_matches("gpt-oss-20b", initial.get("model"), status.get("model"))):
            raise ValueError("Conditional secondary recovery has no exact primary OOM")
        if before is None or status["finished_at"] <= before:
            values.append((status["finished_at"], cid, {"candidate_id": cid, "job_id": status["id"],
                "status": "failed", "error_message": message, "status_sha256": hash_file(path)}))
    if not values:
        raise ValueError("This pack has no committed original terminal OOM")
    return min(values, key=lambda item: (item[0], item[1]))[2]


def load_contract(pack, *, root=ROOT, oom_trigger=None, historical_sources=False):
    amendment_path(pack, root=root)
    value = load_amendment(root=root, historical_sources=historical_sources)
    # Later OOMs cannot change an admitted grid's trigger. Every supplied
    # offline trigger is independently checked against primary-resource data.
    before = time.time()
    for epoch in (1, 2, 3):
        path = _base(root) / "training" / _cid(pack, epoch) / "submit.json"
        if path.is_file():
            admission = train.read(path)
            created = admission.get("response", {}).get("created_at")
            if (type(created) is not int or admission.get("account_sha256") != value["target"]["account_sha256"]
                    or admission.get("resource_amendment_sha256") != hash_file(amendment_path(root=root))):
                raise ValueError("Q80 trigger cutoff has a foreign recovery admission")
            before = min(before, created)
    trigger = _trigger(pack, value, root=root, before=before)
    if oom_trigger is not None and oom_trigger != trigger:
        raise ValueError("Supplied Q80 trigger differs from the exact primary pre-admission OOM")
    base = q79.load_contract(pack, root=root, oom_trigger=trigger)
    if base["input_hashes"] != value["input_hashes"][pack]:
        raise ValueError("Q80 pack bytes differ from the Q79 experiment")
    body = {**deepcopy(base), "kind": KIND, "schema_version": 2,
        "q79_contract": deepcopy(base), "q79_contract_sha256": base["contract_sha256"],
        "primary_account_sha256": value["primary"]["account_sha256"],
        "target_account_sha256": value["target"]["account_sha256"],
        "target_endpoint_sha256": value["target"]["endpoint_sha256"],
        "target_serving_endpoint_sha256": value["target"]["serving_endpoint_sha256"],
        "resource_amendment_sha256": hash_file(amendment_path(root=root)),
        "created_epoch": _date(value["created_at"]), "delete_by_epoch": _date(value["delete_by"])}
    body.pop("contract_sha256", None)
    result = {**body, "contract_sha256": canonical_hash(body)}
    validate_contract(result)
    return result


def validate_contract(contract):
    if (contract.get("kind") != KIND or contract.get("schema_version") != 2
            or contract.get("contract_sha256") != canonical_hash({k: v for k, v in contract.items() if k != "contract_sha256"})):
        raise ValueError("Q80 derived resource contract changed")
    base = contract.get("q79_contract", {})
    q79._contract(base)
    if (contract.get("q79_contract_sha256") != base["contract_sha256"]
            or contract.get("pack") not in PACKS
            or any(contract.get(k) != v for k, v in base.items()
                   if k not in {"schema_version", "kind", "contract_sha256", "created_epoch", "delete_by_epoch"})
            or contract.get("delete_by_epoch") != _date(FINAL_HORIZON)
            or not 0 < contract["delete_by_epoch"] - contract["created_epoch"] <= 7 * 86400
            or contract.get("primary_account_sha256") == contract.get("target_account_sha256")
            or any(re.fullmatch(r"[a-f0-9]{64}", str(contract.get(k, ""))) is None for k in
                   ("primary_account_sha256", "target_account_sha256", "target_endpoint_sha256",
                    "target_serving_endpoint_sha256", "resource_amendment_sha256"))):
        raise ValueError("Q80 resource contract changes the recipe or fixed lifecycle")
    return contract


def _recipe_view(contract):
    """Internal normalized view only; the public contract stays explicit v2."""
    validate_contract(contract)
    value = deepcopy(contract["q79_contract"])
    value.update(created_epoch=contract["created_epoch"], delete_by_epoch=contract["delete_by_epoch"])
    value.pop("contract_sha256", None)
    return {**value, "contract_sha256": canonical_hash(value)}


def validate_original_schemas(original, contract):
    validate_contract(contract)
    if original.get("account_sha256") != contract["primary_account_sha256"]:
        raise ValueError("Q80 original must come from the primary resource")
    return q79.validate_original_schemas(original, contract["q79_contract"])


def validate_admission(admission, contract):
    validate_contract(contract)
    if (admission.get("account_sha256") != contract["target_account_sha256"]
            or admission.get("target_endpoint_sha256") != contract["target_endpoint_sha256"]
            or admission.get("resource_amendment_sha256") != contract["resource_amendment_sha256"]):
        raise ValueError("Q80 recovery admission names another resource or amendment")
    q79.validate_admission(admission, _recipe_view(contract))
    return True


def checked_terminal(admission, terminal, contract):
    validate_admission(admission, contract)
    from . import evaluate
    evaluate.require_completed_training(terminal, candidate_id=admission["attempt_id"])
    result = q79.checked_terminal(admission, terminal, _recipe_view(contract))
    return {**result, "contract_sha256": contract["contract_sha256"],
            "resource_amendment_sha256": contract["resource_amendment_sha256"],
            "training_account_sha256": contract["target_account_sha256"]}


def validate_selection_pool(candidates, contract):
    validate_contract(contract)
    normalized = deepcopy(candidates)
    view = _recipe_view(contract)
    for candidate in normalized:
        if candidate.get("contract_sha256") != contract["contract_sha256"]:
            raise ValueError("Q80 candidate uses another resource contract")
        candidate["contract_sha256"] = view["contract_sha256"]
    return q79.validate_selection_pool(normalized, view)


def _settings(primary, target, amendment):
    if _binding(primary) != amendment["primary"] or _binding(target) != amendment["target"]:
        raise ValueError("Q80 primary/target settings differ from the committed account bindings")


def _guard_paths(root=ROOT):
    return _base(root, False) / "resource-guard-q80", _base(root) / "resource-guard-q80"


@contextmanager
def _lock(name, *, root=ROOT):
    local, _ = _guard_paths(root)
    local.mkdir(parents=True, exist_ok=True)
    with (local / (name + ".lock")).open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1): handle.write(b"0"); handle.flush()
        recovery_guard.locking(handle)
        try: yield
        finally: recovery_guard.locking(handle, release=True)


def _alive(root=ROOT):
    local, _ = _guard_paths(root)
    try: handle = (local / "owner.lock").open("r+b")
    except FileNotFoundError: return False
    with handle:
        try: recovery_guard.locking(handle)
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}: return True
            raise
        recovery_guard.locking(handle, release=True)
    return False


def _unchanged(amendment, amendment_sha, *, root=ROOT):
    train.enabled(root)
    if (hash_file(amendment_path(root=root)) != amendment_sha
            or any(hash_file(Path(root) / name) != sha for name, sha in amendment["source_hashes"].items())):
        raise ValueError("Q80 guard/amendment source changed")


def guard_ready(amendment, *, root=ROOT):
    local, _ = _guard_paths(root)
    sha = hash_file(amendment_path(root=root))
    _unchanged(amendment, sha, root=root)
    state = train.read(local / "state.json")
    now = time.time()
    if (not _alive(root) or state.get("status") != "guarding" or state.get("amendment_sha256") != sha
            or not 0 <= now - state.get("heartbeat_epoch", 0) <= 120
            or _date(amendment["delete_by"]) - now <= MARGIN):
        raise ValueError("Q80 guard is absent, stale or outside its fixed admission window")


def upload(primary, target, pack, *, root=ROOT, deadline_epoch=None):
    value = load_amendment(root=root); _settings(primary, target, value)
    contract = load_contract(pack, root=root)
    spec, _ = train.preregistration()
    checked = train.validate_inputs(pack, spec)
    if checked["hashes"] != contract["input_hashes"]:
        raise ValueError("Q80 upload bytes differ from registered training inputs")
    public, local = _base(root) / "uploads" / pack, _base(root, False) / "uploads" / pack
    intent = {"task": "T83", "pack": pack, "account_sha256": train.account_hash(target),
        "resource_amendment_sha256": contract["resource_amendment_sha256"],
        "amendment_sha256": contract["amendment_sha256"], "input_hashes": checked["hashes"],
        "delete_by": value["delete_by"]}
    files = {}
    stop = min(_date(value["delete_by"]) - MARGIN, deadline_epoch) if deadline_epoch is not None else _date(value["delete_by"]) - MARGIN
    with _lock("admission", root=root), train.client_for(target) as raw_client:
        guard_ready(value, root=root)
        train.write_once(public / "intent.json", intent)
        for split in ("train", "val"):
            guard_ready(value, root=root)
            client = _bounded(raw_client, stop)
            path = Path(root) / "data/packs" / pack / "round3" / (split + ".jsonl")
            if hash_file(path) != checked["hashes"][split + ".jsonl"]:
                raise ValueError("Q80 upload changed before dispatch")
            def admitted(response, split=split):
                train.write_once(public / (split + ".json"), {**intent, "split": split, "response": response}, target)
                train.register(response["id"], "file", value["delete_by"])
            files[split] = jobs.upload_file(target, path, client=client,
                timeout=min(300., stop - time.time()),
                journal_path=local / (split + ".json"), on_created=admitted)
    return files


def checked_admission(primary, target, cid, *, root=ROOT, amendment=None):
    pack, epoch = _parse(cid)
    value = amendment or load_amendment(root=root); _settings(primary, target, value)
    public, local = _base(root) / "training" / cid, _base(root, False) / "training" / cid
    intent, admission, journal = train.read(public / "intent.json"), train.read(public / "submit.json"), train.read(local / "job.json")
    response = admission.get("response", {})
    expected = {"api_version": jobs.API_VERSION, "endpoint_sha256": value["target"]["endpoint_sha256"],
        "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b", "suffix": intent["suffix"],
        "training_file": intent["training_file"], "validation_file": intent["validation_file"],
        "method": {"type": "supervised", "supervised": {"hyperparameters": intent["hyperparameters"]}}}
    if (admission != {**intent, "response": response} or journal.get("status") != "recorded"
            or journal.get("response") != response or journal.get("contract") != expected
            or intent.get("task") != "T83"
            or intent.get("attempt_id") != cid or intent.get("candidate_id") != cid or intent.get("pack") != pack
            or intent.get("account_sha256") != value["target"]["account_sha256"]
            or intent.get("target_endpoint_sha256") != value["target"]["endpoint_sha256"]
            or intent.get("original_preregistration_sha256") != value["original_preregistration_sha256"]
            or intent.get("amendment_sha256") != value["q79_amendment_sha256"]
            or intent.get("input_hashes") != value["input_hashes"][pack]
            or intent.get("source_hashes") != value["source_hashes"]
            or intent.get("source_commits") != value["source_commits"]
            or intent.get("model") != "gpt-oss-20b" or intent.get("training_type") != "global"
            or intent.get("original_candidate_id") != train.candidate_id(pack, epoch)
            or intent.get("created_at") != value["created_at"]
            or intent.get("created_epoch") != _date(value["created_at"])
            or intent.get("delete_by_epoch") != _date(value["delete_by"])
            or intent.get("resource_amendment_sha256") != hash_file(amendment_path(root=root))
            or intent.get("hyperparameters") != {"batch_size": 1, "n_epochs": epoch, "learning_rate_multiplier": .3}
            or any(type(intent.get("hyperparameters", {}).get(k)) is not int for k in ("batch_size", "n_epochs"))
            or intent.get("delete_by") != FINAL_HORIZON
            or re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(response.get("id", ""))) is None
            or type(response.get("created_at")) is not int
            or not intent["created_epoch"] - 5 <= response["created_at"] <= intent["delete_by_epoch"]
            or any(response.get(k) != intent.get(k) for k in ("training_file", "validation_file", "suffix"))
            or not training_model_matches("gpt-oss-20b", response.get("model"), response.get("model"))):
        raise ValueError("Q80 admission differs from its exact target-resource POST journal")
    return admission


def _checked_upload(target, pack, split, value, *, root=ROOT):
    public, local = _base(root) / "uploads" / pack, _base(root, False) / "uploads" / pack
    intent, receipt = train.read(public / "intent.json"), train.read(public / (split + ".json"))
    journal = train.read(local / (split + ".json"))
    response = receipt.get("response", {})
    expected = {"sha256": value["input_hashes"][pack][split + ".jsonl"], "filename": split + ".jsonl",
        "purpose": "fine-tune", "api_version": jobs.API_VERSION,
        "endpoint_sha256": value["target"]["endpoint_sha256"]}
    if (receipt != {**intent, "split": split, "response": response}
            or receipt.get("account_sha256") != train.account_hash(target)
            or receipt.get("resource_amendment_sha256") != hash_file(amendment_path(root=root))
            or receipt.get("amendment_sha256") != value["q79_amendment_sha256"]
            or receipt.get("input_hashes") != value["input_hashes"][pack]
            or receipt.get("pack") != pack or receipt.get("task") != "T83"
            or receipt.get("delete_by") != value["delete_by"]
            or journal.get("status") != "recorded" or journal.get("contract") != expected
            or journal.get("response") != response
            or re.fullmatch(r"file-[A-Za-z0-9_-]+", str(response.get("id", ""))) is None):
        raise ValueError("Q80 upload differs from its exact target-resource journal")
    return receipt


def _epoch_order(primary, target, epoch, value, *, root=ROOT):
    if epoch == 1: return
    for pack in PACKS:
        try: _trigger(pack, value, root=root)
        except ValueError as error:
            if str(error) == "This pack has no committed original terminal OOM": continue
            raise
        for previous in range(1, epoch):
            if not (_base(root) / "training" / _cid(pack, previous) / "submit.json").is_file():
                raise ValueError("Submit lower epochs across all currently eligible packs first")
            checked_admission(primary, target, _cid(pack, previous), root=root, amendment=value)


def submit(primary, target, pack, epoch, *, root=ROOT, deadline_epoch=None):
    cid = _cid(pack, epoch)
    value = load_amendment(root=root); _settings(primary, target, value)
    public, local = _base(root) / "training" / cid, _base(root, False) / "training" / cid
    if (public / "submit.json").exists():
        admission = checked_admission(primary, target, cid, root=root, amendment=value)
        # Reconcile a crash after the public receipt but before its local
        # resource/ledger callback completed, without another cloud POST.
        original = train.checked_admission(primary, train.candidate_id(pack, epoch))
        train.register(admission["response"]["id"], "job", value["delete_by"])
        ledger.spend(cid, original["estimated_training_usd"], admission)
        return admission["response"]
    contract = load_contract(pack, root=root)
    original = train.checked_admission(primary, train.candidate_id(pack, epoch))
    validate_original_schemas(original, contract)
    _epoch_order(primary, target, epoch, value, root=root)
    files = {split: _checked_upload(target, pack, split, value, root=root) for split in ("train", "val")}
    intent = {"task": "T83", "attempt_id": cid, "candidate_id": cid,
        "original_candidate_id": train.candidate_id(pack, epoch), "pack": pack,
        "account_sha256": value["target"]["account_sha256"], "target_endpoint_sha256": value["target"]["endpoint_sha256"],
        "original_preregistration_sha256": contract["original_preregistration_sha256"],
        "original_guard_plan_sha256": contract["q79_contract"]["original_guard_plan_sha256"],
        "amendment_sha256": contract["amendment_sha256"], "amendment_commit": train.committed_bytes(Path(root) / q79.AMENDMENT),
        "resource_amendment_sha256": contract["resource_amendment_sha256"],
        "resource_amendment_commit": train.committed_bytes(amendment_path(root=root)),
        "source_hashes": value["source_hashes"], "source_commits": value["source_commits"],
        "model": "gpt-oss-20b", "training_type": "global",
        "hyperparameters": {"batch_size": 1, "n_epochs": epoch, "learning_rate_multiplier": .3},
        "input_hashes": contract["input_hashes"], "schema_hashes": contract["schema_hashes"],
        "training_file": files["train"]["response"]["id"], "validation_file": files["val"]["response"]["id"],
        "suffix": "fsi-r3-" + train.candidate_id(pack, epoch) + "-bs1-83q80",
        "created_epoch": contract["created_epoch"], "delete_by_epoch": contract["delete_by_epoch"],
        "delete_by": value["delete_by"], "created_at": value["created_at"]}
    validate_admission(intent, contract)
    with _lock("admission", root=root), train.client_for(target) as raw_client:
        guard_ready(value, root=root)
        _epoch_order(primary, target, epoch, value, root=root)
        for name, sha in contract["input_hashes"].items():
            if hash_file(Path(root) / "data/packs" / pack / "round3" / name) != sha:
                raise ValueError("Registered Q80 data changed before POST")
        train.write_once(public / "intent.json", intent)
        ledger.spend(cid, original["estimated_training_usd"], intent)
        guard_ready(value, root=root)
        def admitted(response):
            train.write_once(public / "submit.json", {**intent, "response": response}, target)
            train.register(response["id"], "job", value["delete_by"])
            ledger.spend(cid, original["estimated_training_usd"], {**intent, "response": response})
        stop = min(_date(value["delete_by"]) - MARGIN, deadline_epoch) if deadline_epoch is not None else _date(value["delete_by"]) - MARGIN
        return jobs.submit_sft(target, intent["training_file"], model="gpt-oss-20b",
            validation_file=intent["validation_file"], training_type="global", hyperparameters=intent["hyperparameters"],
            suffix=intent["suffix"], client=_bounded(raw_client, stop),
            journal_path=local / "job.json", on_created=admitted)


def _observed(admission, observed):
    initial = admission["response"]
    if (any(observed.get(k) != initial.get(k) for k in terminal_collection.IDENTITY)
            or not training_model_matches("gpt-oss-20b", initial.get("model"), observed.get("model"))):
        raise ValueError("Q80 GET returned another resource training identity")
    return observed


class _PulseClient:
    """Refresh guard liveness before each bounded telemetry request."""
    def __init__(self, client, pulse):
        self.client, self.pulse = client, pulse

    def with_options(self, **options):
        self.pulse()
        return _PulseClient(self.client.with_options(**options), self.pulse)

    def __getattr__(self, name):
        return getattr(self.client, name)


def _bounded(client, deadline_epoch=None):
    seconds = min(30., deadline_epoch - time.time()) if deadline_epoch is not None else 30.
    if seconds <= 0:
        raise TimeoutError("Q80 collection reached its absolute deadline")
    return client.with_options(timeout=seconds, max_retries=0)


def collect(primary, target, *, root=ROOT, amendment=None, cancel_due=False, deadline_epoch=None, pulse=None):
    value = amendment or load_amendment(root=root); _settings(primary, target, value)
    sha = hash_file(amendment_path(root=root)); observations = {}
    public = _guard_paths(root)[1]
    pulse = pulse or (lambda: None)
    terminals = []
    with train.client_for(target) as raw_client:
        client = _PulseClient(raw_client, pulse)
        # Poll and expire every admitted job before downloading any telemetry.
        # A bad first GET must never starve a later job's cancellation.
        for cid in value["expected_candidate_ids"]:
            if not (_base(root) / "training" / cid / "submit.json").is_file(): continue
            _unchanged(value, sha, root=root)
            if deadline_epoch is not None and time.time() >= deadline_epoch: break
            pulse()
            try:
                admission = checked_admission(primary, target, cid, root=root, amendment=value)
                saved = terminal_collection.collect_existing(target, admission, "recovery", delete_by=value["delete_by"])
                if saved is not None:
                    observations[cid] = saved["status"]; continue
                observed = _observed(admission, jobs.get_job(target, admission["response"]["id"],
                                                            client=_bounded(client, deadline_epoch)))
                observations[cid] = observed["status"]
                if observed["status"] in TERMINAL:
                    observations[cid] = "collecting_terminal"
                    terminals.append((cid, admission, observed))
                    continue
                cancel = public / "cancel" / (cid + ".json")
                if (cancel_due and _date(value["delete_by"]) - CANCEL_MARGIN <= time.time() < _date(value["delete_by"])
                        and not cancel.exists() and observed["status"] not in {"cancelling", "canceling"}):
                    _unchanged(value, sha, root=root)
                    # Reserve the intent first, then obtain a fresh transport
                    # budget. An unknown dispatch outcome can never be replayed.
                    train.write_once(cancel, {"task": "T83", "candidate_id": cid, "job_id": observed["id"],
                        "account_sha256": value["target"]["account_sha256"], "resource_amendment_sha256": sha,
                        "at": train.stamp(), "status": "dispatch_may_have_been_sent", "reason": "operational deadline"})
                    cancel_stop = min(deadline_epoch, _date(value["delete_by"])) if deadline_epoch is not None else _date(value["delete_by"])
                    response = _observed(admission, jobs.cancel_job(target, observed["id"],
                                                                    client=_bounded(client, cancel_stop)))
                    train.write_once(cancel.with_name(cid + "-response.json"), response, target)
            except Exception as error:
                observations[cid] = "error:" + type(error).__name__
            finally:
                pulse()
        for cid, admission, observed in terminals:
            if deadline_epoch is not None and time.time() >= deadline_epoch: break
            try:
                # Bound one candidate so malformed/unending telemetry cannot
                # consume the next polling and cancellation pass.
                stop = min(time.time() + 60., deadline_epoch) if deadline_epoch is not None else time.time() + 60.
                terminal_collection.collect_terminal(target, admission, observed, "recovery", client=client,
                    delete_by=value["delete_by"], deadline_epoch=stop)
                observations[cid] = observed["status"]
            except Exception as error:
                observations[cid] = "terminal_collection_error:" + type(error).__name__
            finally:
                pulse()
    return observations


def guard(primary, target, *, root=ROOT, seconds=MAX_SLICE_SECONDS):
    if type(seconds) not in (int, float) or not 0 < seconds <= MAX_SLICE_SECONDS:
        raise ValueError("Q80 guard slices last at most 23h, never a new final window")
    value = load_amendment(root=root); _settings(primary, target, value)
    sha = hash_file(amendment_path(root=root))
    local, _ = _guard_paths(root)
    final = _date(value["delete_by"])
    end = min(time.time() + seconds, final + RECEIPT_DRAIN_SECONDS)
    with _lock("owner", root=root):
        observations = {}
        def state(status, error=None):
            result = {"task": "T83", "status": status, "amendment_sha256": sha,
                "heartbeat_epoch": time.time(), "delete_by": value["delete_by"], "slice_until_epoch": end,
                "candidates": observations, "error_type": error}
            train.save(local / "state.json", result)
            return result
        def phase():
            return "guarding" if time.time() < final - MARGIN else "expiring" if time.time() < final else "receipt_drain"
        state(phase())
        try:
            while time.time() < end:
                _unchanged(value, sha, root=root)
                try:
                    observations = collect(primary, target, root=root, amendment=value, cancel_due=True, deadline_epoch=end,
                        pulse=lambda: state(phase()))
                except Exception as error:
                    state(phase(), type(error).__name__)
                else:
                    if len(observations) == len(value["expected_candidate_ids"]) and all(v in TERMINAL for v in observations.values()):
                        return state("all_terminal")
                    state(phase())
                time.sleep(min(30, max(0, end - time.time())))
            return state("deadline_reached" if time.time() >= final else "slice_complete")
        finally:
            if (local / "state.json").is_file() and train.read(local / "state.json").get("status") in {"guarding", "expiring", "receipt_drain"}:
                state("stopped")


def run(primary, target, *, root=ROOT, seconds=MAX_SLICE_SECONDS):
    """Admit newly eligible packs in epoch order; relaunches keep all journals."""
    if type(seconds) not in (int, float) or not 0 < seconds <= MAX_SLICE_SECONDS:
        raise ValueError("Q80 runner slices last at most 23h")
    value = load_amendment(root=root); _settings(primary, target, value)
    sha = hash_file(amendment_path(root=root))
    final = _date(value["delete_by"]) - MARGIN
    end = min(time.time() + seconds, final)
    local = _base(root, False) / "resource-runner-q80"
    states = {}
    def state(status):
        receipt = {"task": "T83", "status": status, "amendment_sha256": sha,
            "heartbeat_epoch": time.time(), "delete_by": value["delete_by"], "slice_until_epoch": end,
            "candidates": dict(states)}
        train.save(local / "state.json", receipt)
        return receipt
    with _lock("runner", root=root):
        while time.time() < end:
            _unchanged(value, sha, root=root)
            eligible = []
            for pack in PACKS:
                try:
                    _trigger(pack, value, root=root)
                    eligible.append(pack)
                except ValueError as error:
                    states[pack] = "not_eligible" if str(error) == "This pack has no committed original terminal OOM" else "error:ValueError"
                except Exception as error:
                    states[pack] = "error:" + type(error).__name__
            for epoch in (1, 2, 3):
                for pack in eligible:
                    if time.time() >= end: break
                    cid = _cid(pack, epoch)
                    try:
                        if not (_base(root) / "training" / cid / "submit.json").is_file():
                            guard_ready(value, root=root)
                            uploaded = all((_base(root) / "uploads" / pack / (split + ".json")).is_file()
                                           for split in ("train", "val"))
                            if not uploaded:
                                upload(primary, target, pack, root=root, deadline_epoch=end)
                            else:
                                for split in ("train", "val"):
                                    _checked_upload(target, pack, split, value, root=root)
                        submit(primary, target, pack, epoch, root=root, deadline_epoch=end)
                        states[cid] = "admitted"
                    except Exception as error:
                        states[cid] = "error:" + type(error).__name__
                    state("running")
            if all(states.get(cid) == "admitted" for cid in value["expected_candidate_ids"]):
                return state("all_admitted")
            state("running")
            time.sleep(min(30., max(0., end - time.time())))
        return state("admission_deadline_reached" if time.time() >= final else "slice_complete")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "guard", "run", "upload", "submit", "collect"))
    parser.add_argument("--primary-env", default=".env")
    parser.add_argument("--target-env", required=True)
    parser.add_argument("--pack", choices=PACKS)
    parser.add_argument("--epochs", type=int, choices=(1, 2, 3))
    parser.add_argument("--seconds", type=float, default=MAX_SLICE_SECONDS)
    args = parser.parse_args()
    train.enabled(ROOT)
    primary, target = Settings.load(ROOT / args.primary_env), Settings.load(ROOT / args.target_env)
    try:
        if args.action == "prepare": result = prepare(primary, target)
        elif args.action == "guard": result = guard(primary, target, seconds=args.seconds)
        elif args.action == "run": result = run(primary, target, seconds=args.seconds)
        elif args.action == "collect": result = collect(primary, target)
        elif args.action == "upload": result = upload(primary, target, args.pack)
        else: result = submit(primary, target, args.pack, args.epochs)
        print(json.dumps({"task": "T83", "action": args.action, "status": result.get("status", "completed")}))
    except BaseException as error:
        print(json.dumps({"task": "T83", "action": args.action, "status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
