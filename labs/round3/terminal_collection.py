"""GET-only terminal receipts for the prospective T83 training supervisor.

Original and recovery collectors are hash-pinned by active guards. This module
does not change them. Its caller supplies an already checked admission and an
explicit resource deadline from a prospective successor window. No admission,
training cancellation, held-out input or inference is performed here.
"""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import re
import time

from fsi_ft import jobs
from fsi_ft.cleanup import HEADER, SEPARATOR, _cells, _key, read_registry
from fsi_ft.data import hash_file
from labs.lab00.run_cloud import enabled, safe, save, stamp
from labs.lab04.run_cloud import resource_lock
from labs.round2.model_identity import training_model_matches
from . import ledger, train

ROOT = Path(__file__).resolve().parents[2]
TERMINAL = {"succeeded", "failed", "cancelled", "canceled"}
IDENTITY = ("id", "training_file", "validation_file", "suffix", "created_at")
ORIGINAL = re.compile(r"(a-extract|a-code|b-extract|b-code)-e([123])-lr03")


def _read(path):
    return json.loads(path.read_bytes())


def _date(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Resource deadline requires an explicit timezone")
    return parsed


def identity(settings, admission, observed, kind):
    """Require the exact candidate, job, request and terminal model lineage."""
    if kind not in {"original", "recovery"}:
        raise ValueError("Terminal collection kind must be original or recovery")
    cid = admission.get("candidate_id") if kind == "original" else admission.get("attempt_id")
    parent = cid.removesuffix("-bs1-r1") if isinstance(cid, str) and kind == "recovery" else cid
    match = ORIGINAL.fullmatch(str(parent))
    expected = {"n_epochs": int(match[2]), "learning_rate_multiplier": .3} if match else {}
    if kind == "recovery":
        expected["batch_size"] = 1
    initial = admission.get("response", {})
    if (match is None or (kind == "recovery" and cid != parent + "-bs1-r1")
            or admission.get("task") != "T83" or admission.get("pack") != match[1]
            or admission.get("model") != "gpt-oss-20b" or admission.get("training_type") != "global"
            or admission.get("account_sha256") != hashlib.sha256(settings.account_resource_id.encode()).hexdigest()
            or admission.get("hyperparameters") != expected
            or type(admission.get("hyperparameters", {}).get("n_epochs")) is not int
            or (kind == "recovery" and type(admission.get("hyperparameters", {}).get("batch_size")) is not int)
            or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(initial.get("id", "")))
            or any(not re.fullmatch(r"file-[A-Za-z0-9_-]+", str(initial.get(k, ""))) for k in ("training_file", "validation_file"))
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(initial.get("suffix", "")))
            or any(initial.get(k) != admission.get(k) for k in ("training_file", "validation_file", "suffix"))
            or any(observed.get(k) != initial.get(k) for k in IDENTITY)
            or type(initial.get("created_at")) is not int
            or not training_model_matches("gpt-oss-20b", initial.get("model"), observed.get("model"))):
        raise ValueError("Terminal identity differs from its exact admitted job or request")
    if kind == "recovery" and admission.get("original_candidate_id") != parent:
        raise ValueError("Recovery original candidate differs")
    state = observed.get("status")
    parameters = observed.get("hyperparameters")
    if (state not in TERMINAL or not isinstance(parameters, dict)
            or any(parameters.get(k) != v for k, v in expected.items())
            or type(parameters.get("n_epochs")) is not int
            or type(parameters.get("batch_size")) is not int or parameters["batch_size"] < 1):
        raise ValueError("Terminal status or observed training hyperparameters differ")
    if kind == "recovery" and parameters != expected:
        raise ValueError("Recovery parameters must match the explicit batch-one recipe")
    nested = (observed.get("method") or {}).get("supervised", {})
    nested = (nested or {}).get("hyperparameters")
    if nested is not None and nested != parameters:
        raise ValueError("Terminal hyperparameter representations disagree")
    model = observed.get("fine_tuned_model")
    expected_model = (r"gpt-oss-20b-\d+\.ft-" + re.escape(initial["id"].removeprefix("ftjob-"))
                      + "-" + re.escape(admission["suffix"]))
    if state == "succeeded" and (not isinstance(model, str) or re.fullmatch(expected_model, model) is None):
        raise ValueError("Successful terminal needs its exact job and suffix model")
    if state != "succeeded" and model:
        raise ValueError("Failed or cancelled terminal cannot create a tuned model")
    file_ids = observed.get("result_files") or []
    if (not isinstance(file_ids, list) or len(set(file_ids)) != len(file_ids)
            or any(not isinstance(fid, str) or not re.fullmatch(r"file-[A-Za-z0-9_-]+", fid) for fid in file_ids)):
        raise ValueError("Terminal result-file identities are unsafe or duplicated")
    return cid


def _folder(cid, kind):
    relative = "evidence/round3/" + ("recovery/bs1-r1/" if kind == "recovery" else "") + "training/" + cid
    return ROOT / relative


def _put_json(path, value, settings):
    value = safe(value, settings)
    if path.exists():
        if _read(path) != value:
            raise ValueError("Existing immutable terminal receipt differs: " + path.name)
    else:
        save(path, value)
    return value


def _bounded(client, deadline_epoch):
    """Fresh transport budget immediately before every service request."""
    enabled(ROOT)
    if deadline_epoch is None:
        seconds = 30.
    else:
        if type(deadline_epoch) not in (int, float) or not math.isfinite(deadline_epoch):
            raise ValueError("Terminal collection deadline must be a finite UTC epoch")
        seconds = min(30., deadline_epoch - time.time())
        if seconds <= 0:
            raise TimeoutError("Terminal collection reached its absolute deadline")
    return client.with_options(timeout=seconds, max_retries=0)


def _pages(client, job_id, kind, deadline_epoch):
    """Paginate explicitly so the SDK cannot issue an unchecked next-page GET."""
    result, after, seen = [], None, set()
    while True:
        sdk = _bounded(client, deadline_epoch)
        method = sdk.fine_tuning.jobs.list_events if kind == "events" else sdk.fine_tuning.jobs.checkpoints.list
        page = method(job_id, **({"after": after} if after is not None else {}))
        rows = page.get("data") if isinstance(page, dict) else page.data
        if not isinstance(rows, list):
            raise ValueError("Terminal telemetry page requires a data list")
        result.extend(jobs.as_dict(row) for row in rows)
        if isinstance(page, dict):
            if page.get("has_more") is not True:
                return result
            after = page.get("last_id") or (rows[-1].get("id") if rows else None)
        else:
            if not page.has_next_page():
                return result
            info = page.next_page_info()
            parameters = getattr(info, "params", None)
            if not isinstance(parameters, dict) or set(parameters) != {"after"}:
                raise ValueError("Terminal telemetry pagination has an unsupported cursor")
            after = parameters["after"]
        if not isinstance(after, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", after) or after in seen:
            raise ValueError("Terminal telemetry pagination repeated or omitted its cursor")
        seen.add(after)


def _billed(observed, events):
    billed = [int(match[1]) for event in events if isinstance(event, dict)
              and (match := re.search(r"Training tokens billed:\s*(\d+)", str(event.get("message", ""))))]
    value = billed[-1] if billed else observed.get("trained_tokens")
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError("Training-token telemetry must be a nonnegative integer or unknown")
    return value


def _summary(admission, observed, kind, events, results):
    tokens = _billed(observed, events)
    common = {"task": "T83", "job_id": observed["id"], "status": observed["status"],
        "model": observed["model"], "fine_tuned_model": observed.get("fine_tuned_model"),
        "requested_hyperparameters": admission["hyperparameters"], "billed_training_tokens": tokens,
        "cost_estimate_usd": tokens / 1e6 * train.RATE_USD_PER_MILLION if tokens is not None else None,
        "results": results}
    if kind == "original":
        return {**common, "candidate_id": admission["candidate_id"],
            "preregistration_sha256": admission["preregistration_sha256"],
            "trained_tokens": observed.get("trained_tokens"),
            "cost_basis": "Dated token rate; service telemetry, not an invoice"}
    return {**common, "attempt_id": admission["attempt_id"],
        "original_candidate_id": admission["original_candidate_id"],
        "observed_hyperparameters": observed["hyperparameters"],
        "original_preregistration_sha256": admission["original_preregistration_sha256"],
        "amendment_sha256": admission["amendment_sha256"]}


def _validate_saved(settings, admission, observed, kind, folder):
    """Check all historical receipt dependencies without altering their bytes."""
    saved = _read(folder / "status.json")
    identity(settings, admission, saved, kind)
    for key in (*IDENTITY, "status", "model", "fine_tuned_model", "hyperparameters", "trained_tokens", "result_files"):
        if saved.get(key) != safe(observed.get(key), settings):
            raise ValueError("Saved terminal evidence disagrees with the observed outcome")
    summary = _read(folder / "summary.json")
    events, checkpoints = _read(folder / "events.json"), _read(folder / "checkpoints.json")
    if not isinstance(events, list) or not isinstance(checkpoints, list):
        raise ValueError("Terminal events and checkpoints must be lists")
    results = summary.get("results")
    if not isinstance(results, list):
        raise ValueError("Terminal summary has no result-file manifest")
    expected = {(folder / "results" / (fid + ".csv")).relative_to(ROOT).as_posix()
                for fid in saved.get("result_files") or []}
    names = []
    for item in results:
        if not isinstance(item, dict) or set(item) != {"path", "sha256"} or item["path"] not in expected:
            raise ValueError("Terminal summary references an unexpected result file")
        names.append(item["path"])
        path = ROOT / item["path"]
        if not path.is_file() or hash_file(path) != item["sha256"]:
            raise ValueError("Terminal result-file bytes no longer match their summary")
    if len(names) != len(set(names)) or set(names) != expected:
        raise ValueError("Terminal result-file coverage is incomplete or duplicated")
    wanted = _summary(admission, saved, kind, events, results)
    if any(summary.get(key) != value for key, value in wanted.items()):
        raise ValueError("Cached terminal summary differs from its lineage or token telemetry")
    if "sources" in summary:
        refs = {name: hash_file(folder / name) for name in ("status.json", "events.json", "checkpoints.json")}
        if summary["sources"] != refs:
            raise ValueError("Terminal summary source receipt hashes differ")
    return summary, saved


def _old_deadline(admission, kind):
    return admission["delete_by"] if kind == "recovery" else train._deadline(admission["created_at"])


def _rewrite_row(raw_lines, item, *, delete_by, status=None):
    index = item.line_number - 1
    if index < 0 or index >= len(raw_lines):
        raise ValueError("Resource row moved during collection")
    body = raw_lines[index].rstrip(b"\r\n").decode("utf-8")
    cells = _cells(body)
    if cells[0] != item.name:
        raise ValueError("Resource row identity changed")
    for before in range(index - 1, -1, -1):
        keys = [_key(cell) for cell in _cells(raw_lines[before].decode("utf-8"))]
        if "name" in keys and "type" in keys:
            deadline_key = "delete by" if "delete by" in keys else "deleteby"
            if deadline_key not in keys or "status" not in keys:
                raise ValueError("Resource registry lacks explicit deadline/status columns")
            cells[keys.index(deadline_key)] = delete_by
            if status is not None:
                cells[keys.index("status")] = status
            ending = b"\r\n" if raw_lines[index].endswith(b"\r\n") else b"\n" if raw_lines[index].endswith(b"\n") else b""
            raw_lines[index] = ("| " + " | ".join(cells) + " |").encode("utf-8") + ending
            return
    raise ValueError("Resource registry header missing")


def update_resource_deadline(name, resource_type, *, previous_delete_by, delete_by):
    """Prospectively update one exact T83 row, keeping every other byte.

    The caller must have recorded authorization for the successor deadline.
    This helper cannot choose or silently renew a window.
    """
    _date(delete_by)
    path = ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        matches = [row for row in read_registry(path) if row.name == name and row.type == resource_type]
        if (len(matches) != 1 or matches[0].owner_task != "T83"
                or matches[0].delete_by not in {previous_delete_by, delete_by}):
            raise ValueError("Exact T83 resource owner or old deadline differs")
        raw = path.read_bytes()
        lines = raw.splitlines(keepends=True)
        _rewrite_row(lines, matches[0], delete_by=delete_by)
        result = b"".join(lines)
        if result != raw:
            path.write_bytes(result)


def register_terminal_resources(admission, observed, kind, *, delete_by):
    """Reconcile exact terminal job, result files and a successful tuned model."""
    _date(delete_by)
    if observed.get("status") not in TERMINAL or (observed.get("status") != "succeeded" and observed.get("fine_tuned_model")):
        raise ValueError("Only successful terminal jobs can register a tuned model")
    previous = _old_deadline(admission, kind)
    resources = [(observed["id"], "job")]
    resources += [(fid, "file") for fid in observed.get("result_files") or []]
    if observed.get("fine_tuned_model"):
        resources.append((observed["fine_tuned_model"], "fine-tuned model"))
    path = ROOT / "evidence/RESOURCES.md"
    with resource_lock():
        rows = read_registry(path)
        raw = path.read_bytes() if path.exists() else b"# Workshop resources\n"
        lines, additions = raw.splitlines(keepends=True), []
        for name, resource_type in resources:
            matching = [row for row in rows if row.name == name and row.type == resource_type]
            if (len(matching) > 1 or any(row.owner_task != "T83" or row.delete_by not in {previous, delete_by} for row in matching)):
                raise ValueError("Terminal resource belongs to another owner or deadline")
            if not matching:
                if resource_type == "job":
                    raise ValueError("Terminal job has no registered T83 owner")
                additions.append(f"| {name} | {resource_type} | {stamp()} | T83 | {delete_by} | active |\n")
            else:
                _rewrite_row(lines, matching[0], delete_by=delete_by,
                             status="terminal" if resource_type == "job" else None)
        result = b"".join(lines)
        if additions:
            separator = b"\n" if result.endswith(b"\n") else b"\n\n"
            result += separator + (HEADER + "\n" + SEPARATOR + "\n" + "".join(additions)).encode("utf-8")
        if result != raw:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(result)
    return resources


def _settle(cid, admission, summary, kind):
    if kind == "original":
        ledger.settle_spend(cid, summary)
    else:
        ledger.spend(cid, summary["cost_estimate_usd"], admission, summary=summary)


def collect_terminal(settings, admission, observed, kind, *, client, delete_by, deadline_epoch=None):
    """Collect terminal GET evidence once; verify and settle cached receipts."""
    enabled(ROOT)
    _date(delete_by)
    cid = identity(settings, admission, observed, kind)
    folder = _folder(cid, kind)
    if (folder / "summary.json").exists():
        summary, saved = _validate_saved(settings, admission, observed, kind, folder)
        register_terminal_resources(admission, saved, kind, delete_by=delete_by)
        _settle(cid, admission, summary, kind)
        return summary
    if client is None:
        raise ValueError("Missing terminal evidence needs a read-only service client")
    if (folder / "status.json").exists():
        saved = _read(folder / "status.json")
        identity(settings, admission, saved, kind)
        if saved != safe(observed, settings):
            raise ValueError("An incomplete saved terminal status differs from the service")
    else:
        _put_json(folder / "status.json", observed, settings)
    enabled(ROOT)
    events = _put_json(folder / "events.json", _pages(client, observed["id"], "events", deadline_epoch), settings)
    enabled(ROOT)
    checkpoints = _put_json(folder / "checkpoints.json", _pages(client, observed["id"], "checkpoints", deadline_epoch), settings)
    if not isinstance(events, list) or not isinstance(checkpoints, list):
        raise ValueError("Service terminal events and checkpoints must be lists")
    results = []
    for fid in observed.get("result_files") or []:
        enabled(ROOT)
        response = _bounded(client, deadline_epoch).files.content(fid)
        payload = response if isinstance(response, bytes) else response.read()
        content = safe(payload.decode("utf-8-sig"), settings).encode("utf-8")
        target = folder / "results" / (fid + ".csv")
        if target.exists() and target.read_bytes() != content:
            raise ValueError("Immutable terminal result file changed")
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        results.append({"path": target.relative_to(ROOT).as_posix(), "sha256": hash_file(target)})
    summary = _summary(admission, observed, kind, events, results)
    summary["collected_at"] = stamp()
    summary["sources"] = {name: hash_file(folder / name) for name in ("status.json", "events.json", "checkpoints.json")}
    if kind == "original":
        summary["selection"] = "All terminal candidates retained. Epochs are selected later on round-3 validation only."
    _put_json(folder / "summary.json", summary, settings)
    summary, saved = _validate_saved(settings, admission, observed, kind, folder)
    register_terminal_resources(admission, saved, kind, delete_by=delete_by)
    _settle(cid, admission, summary, kind)
    return summary


def check_existing(settings, admission, kind):
    """Validate cached evidence without cloud requests or any filesystem writes."""
    if kind not in {"original", "recovery"}:
        raise ValueError("Terminal collection kind must be original or recovery")
    cid = admission.get("candidate_id") if kind == "original" else admission.get("attempt_id")
    if not isinstance(cid, str) or not re.fullmatch(ORIGINAL.pattern + (r"-bs1-r1" if kind == "recovery" else ""), cid):
        raise ValueError("Unknown terminal candidate")
    folder = _folder(cid, kind)
    if not (folder / "summary.json").exists():
        return None
    saved = _read(folder / "status.json")
    identity(settings, admission, saved, kind)
    summary, _ = _validate_saved(settings, admission, saved, kind, folder)
    return summary


def collect_existing(settings, admission, kind, *, delete_by):
    """Return None for missing summaries; otherwise reconcile without cloud GETs."""
    summary = check_existing(settings, admission, kind)
    if summary is None:
        return None
    cid = admission.get("candidate_id") if kind == "original" else admission["attempt_id"]
    return collect_terminal(settings, admission, _read(_folder(cid, kind) / "status.json"), kind,
                            client=None, delete_by=delete_by)
