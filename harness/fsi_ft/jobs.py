"""Microsoft Foundry v1 file and fine-tuning operations.

Mutations are sent once with SDK retries disabled. A small local journal records
intent before each POST, so an interrupted response cannot silently create a
second paid job. See docs/HARNESS_API.md for the verified API contracts.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time
from typing import Any

from openai import APIStatusError

from .clients import RequestNotSentError

API_VERSION = "v1"
TRAINING_TYPES = {
    "global": "GlobalStandard", "globalstandard": "GlobalStandard",
    "datazone": "DataZoneStandard", "datazonestandard": "DataZoneStandard",
    "developer": "developerTier", "developertier": "developerTier", "standard": "Standard",
}
TERMINAL_STATES = {"succeeded", "failed", "cancelled"}


def as_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return value.model_dump(mode="json")


def _client(settings: Any, client: Any = None) -> Any:
    if client is None:
        from .clients import make_client
        client = make_client(settings)
    return client


def _id(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{label} must be a nonempty identifier")
    return value


def _training_type(value: str) -> str:
    try:
        return TRAINING_TYPES[value.replace("-", "").replace("_", "").lower()]
    except (KeyError, AttributeError):
        raise ValueError("training_type must be global, datazone, developer or standard") from None


def _hyperparameters(values: dict[str, Any] | None, *, rft: bool = False) -> dict[str, Any]:
    values = dict(values or {})
    allowed = ({"batch_size", "learning_rate_multiplier", "n_epochs", "compute_multiplier",
                "eval_interval", "eval_samples"} if rft else
               {"batch_size", "learning_rate_multiplier", "n_epochs"})
    for key, value in values.items():
        if key not in allowed:
            raise ValueError(f"Unsupported hyperparameter: {key}")
        if value == "auto":
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{key} must be positive and finite, or 'auto'")
        if key in {"batch_size", "n_epochs", "eval_interval", "eval_samples"} and not isinstance(value, int):
            raise ValueError(f"{key} must be an integer or 'auto'")
    return values


def _write_json(path: Path, value: Any) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


@contextmanager
def _journal(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_suffix(path.suffix + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise RuntimeError("Submission journal is locked; reconcile its owner before resuming") from None
    os.close(fd)
    try:
        yield
    finally:
        lock.unlink()


def _one_post(settings: Any, contract: dict[str, Any], operation: Any,
              journal_path: str | Path | None, kind: str) -> dict[str, Any]:
    # Only an endpoint hash is persisted. Connection details stay in .env.
    contract = {**contract, "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest()}
    # Validate JSON serialization before creating a pending intent. In
    # particular, nonfinite grader values must fail before the SDK can POST.
    fingerprint = hashlib.sha256(json.dumps(contract, sort_keys=True, allow_nan=False).encode()).hexdigest()
    path = Path(journal_path) if journal_path else Path("outputs/submissions") / f"{kind}-{fingerprint}.json"
    with _journal(path):
        state = {"contract": contract, "created_at": datetime.now(UTC).isoformat(), "attempt": 0}
        if path.exists():
            state = json.loads(path.read_text(encoding="utf-8"))
            if state.get("contract") != contract:
                raise ValueError("Journal belongs to a different operation; retain it and choose a new journal")
            if state.get("status") == "recorded":
                return state["response"]
            if state.get("status") not in {"rejected", "not_sent"}:
                raise RuntimeError("Previous POST has an unknown outcome. Reconcile in Microsoft Foundry; do not repeat it")
        state = {**state, "status": "pending", "attempt": state.get("attempt", 0) + 1}
        _write_json(path, state)
        try:
            response = operation()
        except (APIStatusError, RequestNotSentError) as exc:
            # A confirmed rejection or failure in our authentication callback
            # created nothing. Transport errors, HTTP 408 and server errors
            # remain pending because their side effects are not known.
            status_code = getattr(exc, "status_code", None)
            if isinstance(exc, RequestNotSentError) or (status_code is not None and
                                                       400 <= status_code < 500 and status_code != 408):
                error = {"type": type(exc).__name__, "status_code": status_code}
                code = getattr(exc, "code", None)
                if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", code):
                    error["code"] = code
                _write_json(path, {**state, "status": "rejected",
                                   "rejections": [*state.get("rejections", []),
                                                  {"attempt": state["attempt"], **error}]})
            raise
        # Response decoding/validation can fail after creation. Keep pending in
        # that case too; a local ValueError is not proof the POST was never sent.
        result = as_dict(response)
        _id(result.get("id"), "response id")
        _write_json(path, {**state, "status": "recorded", "response": result})
        return result


def upload_file(settings: Any, path: str | Path, *, client: Any = None,
                wait: bool = True, timeout: float = 600, poll_interval: float = 5,
                journal_path: str | Path | None = None, on_created: Any = None) -> dict[str, Any]:
    source = Path(path)
    content = source.read_bytes()
    if not content:
        raise ValueError("Cannot upload an empty file")
    _timing(timeout, poll_interval)
    sdk = _client(settings, client)
    contract = {"sha256": hashlib.sha256(content).hexdigest(), "filename": source.name,
                "purpose": "fine-tune", "api_version": API_VERSION}
    result = _one_post(settings, contract, lambda: sdk.with_options(max_retries=0).files.create(
        file=(source.name, content, "application/jsonl"), purpose="fine-tune"), journal_path, "upload")
    if on_created:
        on_created(result)
    if not wait:
        return result
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"File {result['id']} is not processed; retain the ID and resume later")
        result = as_dict(sdk.with_options(timeout=min(60, remaining), max_retries=0).files.retrieve(result["id"]))
        status = result.get("status", "")
        if status == "processed":
            return result
        if status in {"error", "failed", "expired", "cancelled"}:
            raise RuntimeError(f"File {result['id']} processing ended with {status}")
        time.sleep(min(poll_interval, max(0, deadline - time.monotonic())))


def _submit(settings: Any, *, model: str, training_file: str, validation_file: str | None,
            training_type: str, method: dict[str, Any], suffix: str | None,
            client: Any, journal_path: str | Path | None, on_created: Any = None,
            seed: int | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "model": _id(model, "model"), "training_file": _id(training_file, "training_file"),
        "method": method, "extra_body": {"trainingType": _training_type(training_type)},
    }
    if validation_file:
        payload["validation_file"] = _id(validation_file, "validation_file")
        if validation_file == training_file:
            raise ValueError("Training and validation file IDs must differ")
    if suffix is not None:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", suffix):
            raise ValueError("suffix must contain 1 to 64 letters, digits, underscores or hyphens")
        payload["suffix"] = suffix
    if seed is not None:
        # The service's reproducibility seed; a resubmitted recipe passes the earlier job's seed.
        if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= 2**31 - 1:
            raise ValueError("seed must be an integer from 0 to 2147483647")
        payload["seed"] = seed
    sdk = _client(settings, client).with_options(max_retries=0)
    result = _one_post(settings, {**payload, "api_version": API_VERSION},
                       lambda: sdk.fine_tuning.jobs.create(**payload), journal_path, "job")
    if on_created:
        on_created(result)
    return result


def submit_sft(settings: Any, training_file: str, *, model: str = "gpt-oss-20b",
               validation_file: str | None = None, training_type: str = "global",
               hyperparameters: dict[str, Any] | None = None, suffix: str | None = None,
               client: Any = None, journal_path: str | Path | None = None,
               on_created: Any = None) -> dict[str, Any]:
    method = {"type": "supervised", "supervised": {"hyperparameters": _hyperparameters(hyperparameters)}}
    return _submit(settings, model=model, training_file=training_file, validation_file=validation_file,
                   training_type=training_type, method=method, suffix=suffix,
                   client=client, journal_path=journal_path, on_created=on_created)


def submit_rft(settings: Any, training_file: str, *, model: str, grader: dict[str, Any],
               validation_file: str | None = None, training_type: str = "developer",
               hyperparameters: dict[str, Any] | None = None, suffix: str | None = None,
               response_format: dict[str, Any] | None = None,
               client: Any = None, journal_path: str | Path | None = None,
               on_created: Any = None, seed: int | None = None) -> dict[str, Any]:
    if not isinstance(grader, dict) or not grader.get("type"):
        raise ValueError("grader must be a JSON object with a type; verify model compatibility first")
    reinforcement: dict[str, Any] = {"grader": grader}
    if hyperparameters:
        reinforcement["hyperparameters"] = _hyperparameters(hyperparameters, rft=True)
    if response_format:
        reinforcement["response_format"] = response_format
    return _submit(settings, model=model, training_file=training_file, validation_file=validation_file,
                   training_type=training_type, method={"type": "reinforcement", "reinforcement": reinforcement},
                   suffix=suffix, client=client, journal_path=journal_path, on_created=on_created, seed=seed)


def get_job(settings: Any, job_id: str, *, client: Any = None) -> dict[str, Any]:
    return as_dict(_client(settings, client).fine_tuning.jobs.retrieve(_id(job_id, "job_id")))


def _timing(timeout: float, poll_interval: float) -> None:
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0
           for v in (timeout, poll_interval)):
        raise ValueError("timeout and poll_interval must be positive and finite")


def monitor_job(settings: Any, job_id: str, *, client: Any = None, timeout: float = 3600,
                poll_interval: float = 15) -> dict[str, Any]:
    """Return any terminal state, including failure; timeout never cancels a job."""
    _timing(timeout, poll_interval)
    sdk = _client(settings, client)
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Job {job_id} is still running; use its ID to resume or cancel")
        result = get_job(settings, job_id, client=sdk.with_options(timeout=min(60, remaining), max_retries=0))
        if result.get("status") in TERMINAL_STATES:
            return result
        time.sleep(min(poll_interval, max(0, deadline - time.monotonic())))


def _all_pages(page: Any) -> list[dict[str, Any]]:
    # SDK page iteration follows the cursor. Plain dictionaries serve test doubles.
    if isinstance(page, dict):
        return [as_dict(row) for row in page.get("data", [])]
    return [as_dict(row) for row in page]


def list_events(settings: Any, job_id: str, *, client: Any = None) -> list[dict[str, Any]]:
    return _all_pages(_client(settings, client).fine_tuning.jobs.list_events(_id(job_id, "job_id")))


def list_checkpoints(settings: Any, job_id: str, *, client: Any = None) -> list[dict[str, Any]]:
    return _all_pages(_client(settings, client).fine_tuning.jobs.checkpoints.list(_id(job_id, "job_id")))


def download_results(settings: Any, job_id: str, output_dir: str | Path, *, client: Any = None) -> list[Path]:
    sdk = _client(settings, client)
    job = get_job(settings, job_id, client=sdk)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for file_id in job.get("result_files", []):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", file_id):
            raise ValueError("Unsafe result file identifier")
        response = sdk.files.content(file_id)
        content = response if isinstance(response, bytes) else response.read()
        destination = directory / f"{file_id}.csv"
        destination.write_bytes(content)
        paths.append(destination)
    return paths


def cancel_job(settings: Any, job_id: str, *, client: Any = None) -> dict[str, Any]:
    return as_dict(_client(settings, client).with_options(max_retries=0).fine_tuning.jobs.cancel(_id(job_id, "job_id")))
