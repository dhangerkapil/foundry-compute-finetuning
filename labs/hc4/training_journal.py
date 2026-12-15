"""Fresh-only mutation receipts for one prospective HC4 training attempt.

This module has no cloud client, recipe, gate, or retry implementation. The
caller owns admission and supplies the actual client's transport identity.
Reconciliation records already-collected GET evidence; it never accepts a
mutation callback. An existing intent always forbids another dispatch.
An incomplete or corrupt accepted receipt stays unresolved, even when later
GET evidence exists. This helper preserves it and refuses automatic recovery.
Unknown creates also stay unresolved if GET omits or normalizes any explicit
job setting. Upload recovery requires downloaded bytes, not metadata alone.
"""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import re
from urllib.parse import urlsplit


KINDS = {"upload_train", "upload_validation", "create_job", "cancel_job"}
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
HYPERPARAMETERS = {"batch_size", "n_epochs", "learning_rate_multiplier", "compute_multiplier",
                   "eval_interval", "eval_samples", "beta"}


class AlreadyAttempted(RuntimeError):
    """Keep the original intent and use GET-only reconciliation."""


class JournalBusy(RuntimeError):
    """Another process still owns this journal's OS lock."""


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _id(value):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError("Expected a safe operation or object identifier")
    return value


def _hash(value):
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise ValueError("Expected an explicit SHA-256 binding")
    return value


def _time(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Journal timestamps must include a timezone")
    return result


def _created(response):
    value = response.get("created_at")
    if type(value) in (int, float) and math.isfinite(value):
        return datetime.fromtimestamp(value, UTC)
    if isinstance(value, str):
        return _time(value)
    raise ValueError("GET response must establish the object's creation time")


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate receipt key")
        result[key] = value
    return result


def reject_rehearsal(value):
    """Timing-only scratch records are never live admission or ledger evidence."""
    if isinstance(value, dict) and {"rehearsal", "authority", "rehearsal_run_id", "rehearsal_receipt_id"} & value.keys():
        raise ValueError("Rehearsal record has no live authority")
    return value


def _read(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_unique)
    reject_rehearsal(value)
    if value.get("receipt_sha256") != digest({k: v for k, v in value.items() if k != "receipt_sha256"}):
        raise ValueError("Journal receipt changed or is incomplete")
    return value


def _write(path, value):
    """Exclusive, immutable and flushed before the caller may send a request."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    value = {**value, "receipt_sha256": digest(value)}
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    return value


@contextmanager
def _lock(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    stream = (root / "mutation.lock").open("a+b")
    acquired = False
    try:
        if stream.seek(0, os.SEEK_END) == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired = True
        except OSError:
            raise JournalBusy("Another owner holds the training journal") from None
        yield
    finally:
        if acquired:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()


def transport(resource_id, actual_base_url, *, route, scope, api_version="v1"):
    """Fingerprint the actual SDK base URL, never a settings endpoint substitute."""
    if not isinstance(resource_id, str) or not resource_id.strip() or resource_id != resource_id.strip():
        raise ValueError("An exact resource identity is required")
    if not isinstance(actual_base_url, str) or actual_base_url != actual_base_url.strip():
        raise ValueError("An exact actual client base URL is required")
    parsed = urlsplit(actual_base_url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or route not in {"account", "project"}
            or scope not in {"https://ai.azure.com/.default", "https://cognitiveservices.azure.com/.default"}
            or api_version != "v1"):
        raise ValueError("Unsupported or credential-bearing transport identity")
    return {"resource_sha256": hashlib.sha256(resource_id.encode()).hexdigest(),
            "actual_base_url_sha256": hashlib.sha256(actual_base_url.encode()).hexdigest(),
            "route": route, "scope": scope, "api_version": api_version}


def _transport(value):
    keys = {"resource_sha256", "actual_base_url_sha256", "route", "scope", "api_version"}
    if (not isinstance(value, dict) or set(value) != keys or value["route"] not in {"account", "project"}
            or value["scope"] not in {"https://ai.azure.com/.default", "https://cognitiveservices.azure.com/.default"}
            or value["api_version"] != "v1"):
        raise ValueError("Incomplete transport binding")
    _hash(value["resource_sha256"])
    _hash(value["actual_base_url_sha256"])


def bind(*, attempt_id, operation_id, kind, registration_sha256, actual_transport, request):
    if kind not in KINDS or not isinstance(request, dict) or not request:
        raise ValueError("An explicit HC4 mutation kind and nonempty request are required")
    _transport(actual_transport)
    value = {"schema_version": 1, "task": "T90", "attempt_id": _id(attempt_id),
             "operation_id": _id(operation_id), "kind": kind,
             "registration_sha256": _hash(registration_sha256),
             "transport": deepcopy(actual_transport), "request_sha256": digest(request)}
    value["binding_sha256"] = digest(value)
    return value


def _validate(binding, request, actual_transport):
    expected = bind(attempt_id=binding["attempt_id"], operation_id=binding["operation_id"],
        kind=binding["kind"], registration_sha256=binding["registration_sha256"],
        actual_transport=actual_transport, request=request)
    if binding != expected:
        raise ValueError("Operation, resource, actual route or request drifted")


def _reconciliation_schema(kind, request):
    """Allow only request fields whose raw GET identity this helper verifies."""
    if kind in {"upload_train", "upload_validation"}:
        if (set(request) != {"filename", "purpose", "content_sha256", "bytes"}
                or request["purpose"] != "fine-tune" or type(request["bytes"]) is not int
                or request["bytes"] <= 0):
            raise ValueError("Upload reconciliation needs explicit filename, purpose, content hash and bytes")
        _id(request["filename"])
        _hash(request["content_sha256"])
    elif kind == "cancel_job":
        if set(request) != {"job_id"}:
            raise ValueError("Cancellation reconciliation requires only the accepted job ID")
        _id(request["job_id"])
    else:
        required = {"model", "training_file", "validation_file", "suffix", "method"}
        allowed = required | {"extra_body", "trainingType", "seed"}
        if (not required.issubset(request) or set(request) - allowed
                or ("extra_body" in request) == ("trainingType" in request)):
            raise ValueError("Unsupported or incomplete job request identity")
        for key in ("model", "training_file", "validation_file", "suffix"):
            _id(request[key])
        if request["training_file"] == request["validation_file"]:
            raise ValueError("Training and validation files must differ")
        extra = request.get("extra_body")
        if "extra_body" in request and (not isinstance(extra, dict) or set(extra) != {"trainingType"}):
            raise ValueError("Unknown job extra-body identity")
        training_type = extra["trainingType"] if "extra_body" in request else request["trainingType"]
        _id(training_type)
        if "seed" in request and type(request["seed"]) is not int:
            raise ValueError("Explicit job seed must be an integer")
        method = request["method"]
        method_type = method.get("type") if isinstance(method, dict) else None
        if method_type not in {"supervised", "reinforcement"} or set(method) != {"type", method_type}:
            raise ValueError("Incomplete job method identity")
        body = method[method_type]
        required_body = {"hyperparameters"} | ({"grader"} if method_type == "reinforcement" else set())
        if (not isinstance(body, dict) or not required_body.issubset(body)
                or set(body) - (required_body | {"response_format"})):
            raise ValueError("Unsupported or incomplete job method body")
        hp = body["hyperparameters"]
        if (not isinstance(hp, dict) or not {"batch_size", "n_epochs"}.issubset(hp)
                or set(hp) - HYPERPARAMETERS or any(type(v) not in (int, float)
                    or not math.isfinite(v) or v <= 0 for v in hp.values())):
            raise ValueError("Explicit positive finite job hyperparameters are required")
        if method_type == "reinforcement":
            grader = body["grader"]
            if (not isinstance(grader, dict) or not {"type", "source"}.issubset(grader)
                    or set(grader) - {"type", "source", "name"} or grader["type"] != "python"
                    or not isinstance(grader["source"], str) or not grader["source"]
                    or "name" in grader and not isinstance(grader["name"], str)):
                raise ValueError("An exact native Python grader is required")


def _verified_observation(kind, request, actual_transport, original_intent, observed, now, *, retained=False):
    """Derive identity from raw response/content. Adjacent assertions cannot supply it."""
    allowed = {"method", "transport", "request", "response", "response_sha256", "object_id", "observed_at"}
    if kind in {"upload_train", "upload_validation"}:
        allowed.add("download")
    if (not isinstance(observed, dict) or set(observed) - allowed or observed.get("method") != "GET"
            or observed.get("transport") != actual_transport):
        raise ValueError("GET evidence has missing or mismatched request/route identity")
    _id(observed.get("object_id"))
    _hash(observed.get("response_sha256"))
    response = observed.get("response")
    if (not isinstance(response, dict) or response.get("id") != observed["object_id"]
            or digest(response) != observed["response_sha256"]):
        raise ValueError("GET raw response identity or hash differs")
    if not _time(original_intent["at"]) - timedelta(seconds=30) <= _created(response) <= _time(observed["observed_at"]) <= now:
        raise ValueError("GET evidence does not establish this operation's time window")
    result = deepcopy(observed)
    if kind == "create_job":
        names = {"model", "training_file", "validation_file", "suffix", "method", "trainingType"}
        if "seed" in request:
            names.add("seed")
        if not names.issubset(response):
            raise ValueError("GET response omits explicit job identity")
        derived = {key: deepcopy(response[key]) for key in names}
        if "extra_body" in request:
            derived["extra_body"] = {"trainingType": derived.pop("trainingType")}
    elif kind == "cancel_job":
        if not isinstance(response.get("status"), str) or not response["status"]:
            raise ValueError("Cancellation GET lacks a service status")
        derived = {"job_id": response["id"]}
    else:
        download = observed.get("download")
        keys = {"method", "transport", "object_id", "observed_at"}
        payload_keys = {"content_base64", "content_sha256", "bytes", "metadata_response_sha256"} if retained else {"content"}
        if (not isinstance(download, dict) or set(download) != keys | payload_keys
                or download["method"] != "GET" or download["transport"] != actual_transport
                or download["object_id"] != response["id"]
                or not _created(response) <= _time(download["observed_at"]) <= now):
            raise ValueError("Downloaded bytes lack the same file, transport or GET time identity")
        if retained:
            encoded = download["content_base64"]
            if not isinstance(encoded, str):
                raise ValueError("Retained content encoding is invalid")
            content = base64.b64decode(encoded, validate=True)
            if base64.b64encode(content).decode("ascii") != encoded:
                raise ValueError("Retained content encoding is noncanonical")
        else:
            content = download["content"]
            if type(content) is not bytes:
                raise ValueError("Upload reconciliation needs actual downloaded bytes")
        content_hash, size = hashlib.sha256(content).hexdigest(), len(content)
        if (type(response.get("bytes")) is not int or response["bytes"] != size
                or "filename" not in response or "purpose" not in response):
            raise ValueError("File metadata differs from actual downloaded bytes or omits identity")
        derived = {"filename": response["filename"], "purpose": response["purpose"],
                   "content_sha256": content_hash, "bytes": size}
        evidence = {"content_base64": base64.b64encode(content).decode("ascii"),
                    "content_sha256": content_hash, "bytes": size,
                    "metadata_response_sha256": observed["response_sha256"]}
        if retained and any(download[key] != value for key, value in evidence.items()):
            raise ValueError("Retained downloaded content or metadata binding changed")
        result["download"] = {**{key: deepcopy(download[key]) for key in keys}, **evidence}
    if digest(derived) != digest(request):
        raise ValueError("Raw GET identity differs from the bound request")
    if "request" in observed and digest(observed["request"]) != digest(derived):
        raise ValueError("Asserted GET request differs from the raw identity")
    result["request"] = derived
    return result


def _attempt(root, binding):
    value = {"task": "T90", "attempt_id": binding["attempt_id"],
             "registration_sha256": binding["registration_sha256"]}
    path = root / "attempt.json"
    if not path.exists():
        _write(path, value)
    elif {k: v for k, v in _read(path).items() if k != "receipt_sha256"} != value:
        raise ValueError("Journal belongs to another registered attempt")


def _stored_intent(root, kind):
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("Expected a fixed HC4 mutation kind")
    root = Path(root)
    value = _read(root / kind / "intent.json")
    binding = value.get("binding")
    keys = {"schema_version", "task", "attempt_id", "operation_id", "kind",
            "registration_sha256", "transport", "request_sha256", "binding_sha256"}
    if (not isinstance(binding, dict) or set(binding) != keys
            or type(binding["schema_version"]) is not int or binding["schema_version"] != 1
            or binding["task"] != "T90" or binding["kind"] != kind
            or binding["binding_sha256"] != digest({k: v for k, v in binding.items() if k != "binding_sha256"})):
        raise ValueError("Stored operation binding is invalid")
    _id(binding["attempt_id"])
    _id(binding["operation_id"])
    _hash(binding["registration_sha256"])
    _hash(binding["request_sha256"])
    _transport(binding["transport"])
    expected = {"task": "T90", "attempt_id": binding["attempt_id"],
                "registration_sha256": binding["registration_sha256"]}
    attempt = _read(root / "attempt.json")
    if {k: v for k, v in attempt.items() if k != "receipt_sha256"} != expected:
        raise ValueError("Journal belongs to another registered attempt")
    return value


def read_binding(root, kind):
    """Read an existing, attempt-bound operation identity without changing files."""
    return deepcopy(_stored_intent(root, kind)["binding"])


def _intent(root, binding):
    value = _stored_intent(root, binding["kind"])
    if value.get("binding") != binding:
        raise ValueError("Existing intent belongs to another operation")
    return value


def accepted(root, binding):
    """Read an acknowledgment or one exact GET resolution; never dispatch."""
    root = Path(root)
    intent = _intent(root, binding)
    values = []
    for name in ("accepted.json", "resolution.json"):
        path = root / binding["kind"] / name
        if path.exists():
            value = _read(path)
            if value.get("intent_sha256") != intent["receipt_sha256"] or value.get("binding_sha256") != binding["binding_sha256"]:
                raise ValueError("Accepted result belongs to another intent")
            _id(value.get("object_id"))
            if name == "accepted.json":
                response = value.get("response")
                if (not isinstance(response, dict) or response.get("id") != value["object_id"]
                        or digest(response) != value.get("response_sha256") or value.get("status") != "accepted"):
                    raise ValueError("Accepted response identity changed")
            else:
                relative = value.get("reconciliation_file", "")
                if not re.fullmatch(r"reconciliations/[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\.json", relative):
                    raise ValueError("Unsafe reconciliation proof path")
                proof = _read(root / binding["kind"] / relative)
                observations = proof.get("observations") or []
                if (proof["receipt_sha256"] != value.get("reconciliation_sha256")
                        or proof.get("intent_sha256") != intent["receipt_sha256"]
                        or proof.get("binding_sha256") != binding["binding_sha256"]
                        or proof.get("status") != "resolved" or proof.get("method") != "GET"
                        or proof.get("mutation_dispatched") is not False
                        or proof.get("enumeration_complete") is not True or len(observations) != 1
                        or observations[0].get("object_id") != value["object_id"]):
                    raise ValueError("Reconciliation resolution lacks its exact proof")
                request = observations[0].get("request")
                if not isinstance(request, dict) or digest(request) != binding["request_sha256"]:
                    raise ValueError("Resolved raw identity differs from the operation request")
                _reconciliation_schema(binding["kind"], request)
                _verified_observation(binding["kind"], request, binding["transport"], intent,
                                      observations[0], _time(proof["at"]), retained=True)
            values.append(value)
    if not values:
        raise AlreadyAttempted("No accepted object is known; use GET-only reconciliation")
    if len({row["object_id"] for row in values}) != 1:
        raise ValueError("Conflicting accepted object identities")
    return values[0]


def _cancel_identity(root, binding, request):
    original = read_binding(root, "create_job")
    if any(original.get(key) != binding.get(key) for key in ("attempt_id", "registration_sha256", "transport")):
        raise ValueError("Cancellation does not belong to this admitted job")
    job = accepted(root, original)
    if request != {"job_id": job["object_id"]}:
        raise ValueError("Cancellation job ID differs from the accepted job")
    return job


def dispatch(root, binding, request, actual_transport, mutation, *, clock=lambda: datetime.now(UTC)):
    """Call mutation(request_copy) once. Existing intent always raises, never replays."""
    _validate(binding, request, actual_transport)
    root = Path(root)
    with _lock(root):
        _attempt(root, binding)
        directory = root / binding["kind"]
        if directory.exists() and any(directory.iterdir()):
            if (directory / "intent.json").exists():
                _intent(root, binding)  # Report identity drift before the replay refusal.
            raise AlreadyAttempted("This operation was already attempted; never redispatch")
        cancellation = _cancel_identity(root, binding, request) if binding["kind"] == "cancel_job" else None
        intent = _write(directory / "intent.json", {"binding": deepcopy(binding), "at": clock().isoformat(),
            "pid": os.getpid(), "cancelled_job_acceptance_sha256": cancellation["receipt_sha256"] if cancellation else None})
        response, phase = None, "dispatch"
        try:
            response = mutation(deepcopy(request))
            if not isinstance(response, dict):
                raise ValueError("Mutation must return a JSON object")
            response = json.loads(json.dumps(response, allow_nan=False))
            object_id = _id(response.get("id"))
            if cancellation and object_id != cancellation["object_id"]:
                raise ValueError("Cancellation returned another job")
            phase = "persist_response"
            return _write(directory / "accepted.json", {"status": "accepted", "at": clock().isoformat(),
                "intent_sha256": intent["receipt_sha256"], "binding_sha256": binding["binding_sha256"],
                "object_id": object_id, "response_sha256": digest(response), "response": response,
                "meaning": "Mutation acknowledged; job success or cancellation still needs GET confirmation"})
        except BaseException as exc:
            code = getattr(exc, "status_code", None)
            definite = phase == "dispatch" and type(code) is int and 400 <= code < 500 and code not in {408, 429}
            error = {"status": "rejected" if definite else "unknown", "at": clock().isoformat(),
                "intent_sha256": intent["receipt_sha256"], "binding_sha256": binding["binding_sha256"],
                "phase": phase, "error_type": type(exc).__name__, "status_code": code if type(code) is int else None}
            if isinstance(response, dict) and isinstance(response.get("id"), str) and IDENTIFIER.fullmatch(response["id"]):
                error["returned_object_id"] = response["id"]
            _write(directory / "error.json", error)
            raise


def reconcile(root, binding, request, actual_transport, *, reconciliation_id, observations,
              enumeration_complete, clock=lambda: datetime.now(UTC)):
    """Record GET evidence, requiring one exact match before resolving an object.

    Job identity comes from raw GET fields, including every explicit method and
    setting. Missing or normalized settings cannot resolve an unknown create.
    Uploads also require download={method, transport, object_id, observed_at,
    content: bytes}; content is hashed/counted here and retained as strict base64.
    An optional observation.request is checked but never establishes identity.
    """
    _validate(binding, request, actual_transport)
    _reconciliation_schema(binding["kind"], request)
    if type(enumeration_complete) is not bool or not isinstance(observations, list):
        raise ValueError("Explicit enumeration completeness and GET observations are required")
    root = Path(root)
    with _lock(root):
        _attempt(root, binding)
        intent = _intent(root, binding)
        original_intent = _stored_intent(root, "create_job") if binding["kind"] == "cancel_job" else intent
        if binding["kind"] == "cancel_job":
            cancellation = _cancel_identity(root, binding, request)
            if intent.get("cancelled_job_acceptance_sha256") != cancellation["receipt_sha256"]:
                raise ValueError("Cancellation intent changed its accepted-job binding")
        observations = [_verified_observation(binding["kind"], request, actual_transport, original_intent,
                                             observed, clock()) for observed in observations]
        known = None
        try:
            known = accepted(root, binding)["object_id"]
        except AlreadyAttempted:
            pass
        error_path = root / binding["kind"] / "error.json"
        error = _read(error_path) if error_path.exists() else None
        if error is not None:
            if (error.get("intent_sha256") != intent["receipt_sha256"]
                    or error.get("binding_sha256") != binding["binding_sha256"]):
                raise ValueError("Error receipt belongs to another intent")
            if error.get("returned_object_id") is not None:
                _id(error["returned_object_id"])
            if known is None:
                known = error.get("returned_object_id")
        if known is not None and any(row["object_id"] != known for row in observations):
            raise ValueError("GET evidence contradicts the already accepted object")
        status = ("unresolved_incomplete_enumeration" if not enumeration_complete else
                  "unresolved_no_match" if not observations else
                  "unresolved_ambiguous" if len(observations) != 1 else "resolved")
        directory = root / binding["kind"]
        previous = directory / "reconciliations"
        if status == "resolved" and previous.exists() and any(
                _read(path).get("status") in {"unresolved_ambiguous", "unresolved_prior_ambiguity"}
                for path in previous.glob("*.json")):
            status = "unresolved_prior_ambiguity"
        if status == "resolved" and error is not None and error.get("status") == "rejected":
            status = "unresolved_contradicts_rejection"
        if status == "resolved" and binding["kind"] == "cancel_job":
            # Seeing the same job is not proof that the cancel POST took effect.
            status = ("observed_cancelled" if observations[0]["response"].get("status") == "cancelled"
                      else "unresolved_cancellation_not_confirmed")
        receipt = _write(directory / "reconciliations" / (_id(reconciliation_id) + ".json"), {
            "at": clock().isoformat(), "status": status, "method": "GET", "mutation_dispatched": False,
            "intent_sha256": intent["receipt_sha256"], "binding_sha256": binding["binding_sha256"],
            "enumeration_complete": enumeration_complete, "observations": deepcopy(observations)})
        if status == "resolved" and not (directory / "resolution.json").exists():
            _write(directory / "resolution.json", {"status": "resolved_by_get", "at": clock().isoformat(),
                "intent_sha256": intent["receipt_sha256"], "binding_sha256": binding["binding_sha256"],
                "object_id": observations[0]["object_id"], "reconciliation_sha256": receipt["receipt_sha256"],
                "reconciliation_file": "reconciliations/" + reconciliation_id + ".json"})
        return receipt
