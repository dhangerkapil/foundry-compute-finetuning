"""HC4 project-route reads, restricted cleanup transport and offline proofs.

No upload or training submission is exposed. Queue snapshots are observations,
not a service-side lock; the future owner must also hold its submission lease.
Accepted-job contracts passed to admission must already be independently bound
to the owner's immutable training registration and accepted operation receipt.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
import hashlib
import math
from pathlib import Path
import re
import time

from fsi_ft.config import Settings
from labs.hc4 import grader_probe, grader_project_probe as probe, r0, training, training_payload

ROOT = r0.ROOT
TERMINAL = {"succeeded", "failed", "cancelled"}
ACTIVE = {"validating_files", "queued", "running", "cancelling"}
SLOT_RESOURCES = {slot: alias for slot, alias in training_payload.SLOTS.values()}
TIMEOUT_SECONDS = 90
HYPERPARAMETERS = {"batch_size", "n_epochs", "learning_rate_multiplier", "compute_multiplier",
                   "eval_interval", "eval_samples", "beta"}
# The installed OpenAI ReinforcementHyperparameters response schema also emits
# this nullable enum. It is a service observation, not an adopted HC4 recipe.
REASONING_EFFORT = {"default", "low", "medium", "high"}
# Observed project-queue methods only. These remain unownable by HC4 SFT/RFT.
OPAQUE_QUEUE_METHODS = {"other", "rl_environment"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def utc_now():
    return datetime.now(UTC)


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    _require(isinstance(parsed, datetime) and parsed.tzinfo is not None, "A timezone-aware timestamp is required")
    return parsed


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _job_id(value):
    _require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,200}", value), "Invalid job identifier")
    return value


def _seal(value, key):
    value[key] = r0.canonical_hash(value)
    return value


def _unseal(value, key):
    _require(value.get(key) == r0.canonical_hash({k: v for k, v in value.items() if k != key}),
             "Receipt hash changed")


def bind_resource(alias, settings):
    _require(alias in training.RESOURCE_ENV_FILES, "Unknown training resource")
    return {**probe.resource_binding(settings), "alias": alias, "env_file": training.RESOURCE_ENV_FILES[alias]}


def expected_resource(alias, coordination_root):
    _require(alias in training.RESOURCE_ENV_FILES, "Unknown training resource")
    return bind_resource(alias, Settings.load(Path(coordination_root) / training.RESOURCE_ENV_FILES[alias]))


@dataclass
class BoundTransport:
    alias: str
    settings: object = field(repr=False)
    resource: dict
    coordination_root: Path = field(repr=False)
    admission_deadline: datetime | None
    cleanup: bool = False
    cleanup_job_id: str | None = None
    client: object = field(default=None, repr=False)
    now: object = field(default=utc_now, repr=False)
    monotonic_deadline: float | None = field(default=None, repr=False)
    cleanup_reads: bool = False

    def request_timeout(self):
        if self.cleanup:
            return TIMEOUT_SECONDS
        if not self.cleanup_reads:
            _require(r0.enabled(root=self.coordination_root), "Coordinator disabled for new reads")
        remaining = min((self.admission_deadline - self.now()).total_seconds(),
                        self.monotonic_deadline - time.monotonic())
        if remaining <= 0:
            raise TimeoutError("Read admission deadline expired")
        return min(TIMEOUT_SECONDS, remaining)

    def check(self):
        _require(bind_resource(self.alias, self.settings) == self.resource
                 and str(self.client.base_url) == probe.project_url(self.settings),
                 "Transport resource or actual project route changed")
        return self.request_timeout()


def make_transport(alias, *, coordination_root, admission_deadline=None, cleanup=False,
                   cleanup_job_id=None, cleanup_reads=False, settings=None, client=None, now=utc_now):
    """Create a GET client, or GET plus cancellation of one exact known job.

    Cleanup may operate after coordinator disable or the admission deadline;
    each request remains bounded. It never admits an upload or new training job.
    ``cleanup_reads`` permits only GET requests through a finite original
    cleanup deadline after coordinator disable. It cannot cancel any job.
    A client/settings pair can be supplied for offline transport tests.
    """
    coordination = Path(coordination_root).resolve()
    _require(ROOT.resolve().is_relative_to(coordination), "Coordination root must contain this source snapshot")
    _require(alias in training.RESOURCE_ENV_FILES and type(cleanup) is bool
             and type(cleanup_reads) is bool and not (cleanup and cleanup_reads), "Unknown resource or transport mode")
    if cleanup:
        _job_id(cleanup_job_id)
    else:
        _require(cleanup_job_id is None, "A read transport cannot name a cancellation job")
        admission_deadline = timestamp(admission_deadline)
        _require(admission_deadline > now(), "A finite future read deadline is required")
    settings = settings or Settings.load(coordination / training.RESOURCE_ENV_FILES[alias])
    transport = BoundTransport(alias, settings, bind_resource(alias, settings), coordination,
        timestamp(admission_deadline) if admission_deadline is not None else None,
        cleanup, cleanup_job_id, now=now, cleanup_reads=cleanup_reads)
    if not cleanup:
        transport.monotonic_deadline = time.monotonic() + (admission_deadline - now()).total_seconds()
    if client is None:
        import httpx
        from azure.identity import get_bearer_token_provider
        from openai import OpenAI
        from fsi_ft.clients import RequestNotSentError, _TenantBoundCredential
        from labs.round2.scoped_host import ScopedCliCredential
        provider = get_bearer_token_provider(_TenantBoundCredential(ScopedCliCredential(settings), settings.tenant_id), probe.SCOPE)

        def token():
            transport.check()
            try:
                value = provider()
            except Exception as error:
                raise RequestNotSentError("Training read credential failed before request (" + type(error).__name__ + ")") from None
            transport.check()
            _require(isinstance(value, str) and bool(value), "Invalid bearer token")
            return value

        def before_send(request):
            base = probe.project_url(settings)
            allowed_cancel = cleanup and request.method == "POST" and str(request.url) == base + "fine_tuning/jobs/" + cleanup_job_id + "/cancel"
            _require(str(request.url).startswith(base) and (request.method == "GET" or allowed_cancel),
                     "Read/cleanup transport refuses this method or route")
            timeout = transport.check()
            request.extensions["timeout"] = {part: timeout for part in ("connect", "read", "write", "pool")}

        client = OpenAI(base_url=probe.project_url(settings), api_key=token, timeout=TIMEOUT_SECONDS, max_retries=0,
            http_client=httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=False, event_hooks={"request": [before_send]}))
    transport.client = client
    transport.check()
    return transport


def _dict(value):
    if not isinstance(value, dict):
        _require(callable(getattr(value, "model_dump", None)), "Expected a service object")
        value = value.model_dump(mode="json")
    _require(isinstance(value, dict), "Expected a service object")
    return value


def _digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _optional_name(value):
    _require(value is None or isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.:/-]{1,512}", value),
             "Malformed service identity field")
    return value


def _opaque_queue_method(method):
    """Retain the exact canonical method digest without exporting its body.

    Only the two observed raw union shapes and their idempotent projection are
    accepted. A queue digest is not an accepted SFT/RFT identity or ownership.
    """
    kind = method.get("type")
    _require(kind in OPAQUE_QUEUE_METHODS, "Unknown opaque queue method")
    if set(method) == {"type", "opaque_method_sha256"}:
        _require(_digest(method["opaque_method_sha256"]), "Malformed opaque queue method digest")
        if kind == "other":
            _require(method["opaque_method_sha256"] == r0.canonical_hash({"type": "other"}),
                     "Other-method projection differs from its observed empty union")
        return deepcopy(method)
    if kind == "other":
        _require(set(method) == {"type"}, "Unobserved other-method union shape")
    else:
        _require(set(method) == {"type", "rl_environment"}, "Unobserved RL-environment union shape")
        body = method["rl_environment"]
        types = {"harness": dict, "model": dict, "name": str, "rollout": dict,
                 "schema_version": str, "train": dict, "version": str}
        _require(isinstance(body, dict) and set(body) == set(types)
                 and all(type(body[key]) is expected for key, expected in types.items()),
                 "Unobserved RL-environment method schema")
    return {"type": kind, "opaque_method_sha256": r0.canonical_hash(method)}


def job_view(value):
    """Keep queue/job identity without arbitrary service metadata or grader text."""
    value = _dict(value)
    _job_id(value.get("id"))
    _require(value.get("status") in TERMINAL | ACTIVE, "Unknown training job status")
    created = value.get("created_at")
    _require(type(created) in (int, float) and math.isfinite(created) and created >= 0, "Missing job creation time")
    method = value.get("method") or {}
    _require(isinstance(method, dict), "Malformed training method")
    kind = method.get("type")
    _require(kind is None or kind in {"supervised", "reinforcement", "dpo"} | OPAQUE_QUEUE_METHODS,
             "Unknown training method")
    opaque = _opaque_queue_method(method) if kind in OPAQUE_QUEUE_METHODS else None
    body = {} if opaque is not None else (method.get(kind) or {}) if isinstance(kind, str) else {}
    _require(isinstance(body, dict), "Malformed training method body")
    hp = body.get("hyperparameters") or {}
    allowed = HYPERPARAMETERS | ({"reasoning_effort"} if kind == "reinforcement" else set())
    _require(isinstance(hp, dict) and set(hp).issubset(allowed), "Malformed job hyperparameters")
    for key, setting in hp.items():
        if key == "reasoning_effort":
            valid = setting is None or isinstance(setting, str) and setting in REASONING_EFFORT
        else:
            valid = setting is None or setting == "auto" or type(setting) in (int, float) and math.isfinite(setting)
        _require(valid, "Malformed job hyperparameters")
    safe_body = {"hyperparameters": deepcopy(hp)}
    if kind == "reinforcement":
        grader = body.get("grader") or {}
        _require(isinstance(grader, dict), "Malformed job grader")
        digest = _sha(grader["source"]) if isinstance(grader.get("source"), str) else grader.get("source_sha256")
        _require(digest is None or _digest(digest), "Malformed grader digest")
        safe_body["grader"] = {"type": _optional_name(grader.get("type")), "source_sha256": digest}
    if body.get("response_format") is not None:
        safe_body["response_format_sha256"] = r0.canonical_hash(body["response_format"])
    elif body.get("response_format_sha256") is not None:
        _require(_digest(body["response_format_sha256"]), "Malformed response format digest")
        safe_body["response_format_sha256"] = body["response_format_sha256"]
    projected = {key: value.get(key) for key in ("id", "status", "created_at")}
    for key in ("model", "training_file", "validation_file", "suffix"):
        projected[key] = _optional_name(value.get(key))
    finished, seed, estimated = value.get("finished_at"), value.get("seed"), value.get("estimated_finish")
    _require(finished is None or type(finished) in (int, float) and math.isfinite(finished) and finished >= created,
             "Malformed job finish time")
    _require(seed is None or type(seed) is int, "Malformed job seed")
    _require(estimated is None or type(estimated) in (int, float) and math.isfinite(estimated) and estimated >= created,
             "Malformed service finish estimate")
    projected.update(finished_at=finished, seed=seed, estimated_finish=estimated)
    projected["trainingType"] = _optional_name(value.get("trainingType", value.get("training_type")))
    projected["method"] = opaque if opaque is not None else {"type": kind, **({kind: safe_body} if isinstance(kind, str) else {})}
    return projected


def accepted_job_identity(observed):
    """Freeze stable service fields for cleanup, including accepted null values.

    This is not proof that the submitted recipe was honoured. The caller must
    bind this first accepted response to its create journal and transport.
    """
    job = job_view(observed)
    _require(job["model"] == "gpt-oss-120b" and all(job[key] for key in ("training_file", "validation_file", "suffix"))
             and job["training_file"] != job["validation_file"]
             and isinstance(job["trainingType"], str) and job["trainingType"].casefold() == "globalstandard",
             "Incomplete accepted HC4 job identity")
    kind = job["method"]["type"]
    _require(kind in {"supervised", "reinforcement"}, "Incomplete accepted HC4 method")
    _require({"batch_size", "n_epochs"}.issubset(job["method"][kind]["hyperparameters"]),
             "Incomplete accepted hyperparameter identity")
    if kind == "reinforcement":
        grader = job["method"][kind]["grader"]
        _require(grader["type"] == "python" and _digest(grader["source_sha256"]), "Incomplete accepted native grader identity")
    stable = {key: value for key, value in job.items() if key not in {"status", "finished_at", "estimated_finish"}}
    # The service has used both case spellings for this enum.
    stable["trainingType"] = stable["trainingType"].casefold()
    return _seal({"schema_version": 1, "task": "T90", "job": stable}, "accepted_identity_sha256")


def assert_owned_job(observed, accepted_projection):
    """Match cleanup to the first accepted service identity, never a suffix alone."""
    _unseal(accepted_projection, "accepted_identity_sha256")
    actual = accepted_job_identity(observed)
    _require(actual == accepted_projection, "Current job differs from the accepted owned identity")
    return actual


def verify_job_identity(observed, request, *, job_id, expected_created_at=None):
    """Require every explicit request setting; service null is never numeric one."""
    allowed = {"model", "training_file", "validation_file", "suffix", "method", "extra_body", "seed"}
    _require(isinstance(request, dict) and set(request).issubset(allowed)
             and allowed - {"seed"} <= set(request), "Unsupported or missing job request fields")
    extra = request["extra_body"]
    _require(isinstance(extra, dict) and set(extra) == {"trainingType"}, "Unsupported training extra-body fields")
    method = request["method"]
    _require(isinstance(method, dict) and method.get("type") in {"supervised", "reinforcement"},
             "Unsupported job request method")
    kind = method["type"]
    _require(set(method) == {"type", kind} and isinstance(method[kind], dict), "Unsupported method union fields")
    body = method[kind]
    body_keys = {"hyperparameters", "response_format"} | ({"grader"} if kind == "reinforcement" else set())
    _require(set(body).issubset(body_keys) and isinstance(body.get("hyperparameters"), dict)
             and set(body["hyperparameters"]).issubset(HYPERPARAMETERS), "Unsupported method settings")
    if kind == "reinforcement":
        grader = body.get("grader")
        _require(isinstance(grader, dict) and {"type", "source"} <= set(grader)
                 and set(grader).issubset({"type", "source", "name"})
                 and ("name" not in grader or isinstance(grader["name"], str)),
                 "Unsupported native grader settings")
    actual = job_view(observed)
    _require(actual["id"] == _job_id(job_id) and request.get("model") == "gpt-oss-120b",
             "Job id or requested HC4 model differs")
    for key in ("model", "training_file", "validation_file", "suffix"):
        _require(isinstance(request.get(key), str) and bool(request[key]) and actual[key] == request[key],
                 "Job identity differs: " + key)
    _require(request["training_file"] != request["validation_file"], "Train and validation files must differ")
    wanted_type = request.get("extra_body", {}).get("trainingType", request.get("trainingType"))
    _require(isinstance(wanted_type, str) and wanted_type.casefold() == "globalstandard"
             and isinstance(actual["trainingType"], str) and actual["trainingType"].casefold() == wanted_type.casefold(),
             "Job training type differs")
    method = request.get("method") or {}
    kind = method.get("type")
    _require(kind in {"supervised", "reinforcement"} and actual["method"]["type"] == kind, "Job training method differs")
    expected_body, observed_body = method.get(kind), actual["method"][kind]
    _require(isinstance(expected_body, dict), "Explicit method settings are required")
    hp = expected_body.get("hyperparameters")
    _require(isinstance(hp, dict) and {"batch_size", "n_epochs"}.issubset(hp), "Explicit training hyperparameters are required")
    for key, value in hp.items():
        got = observed_body["hyperparameters"].get(key)
        _require(type(value) in (int, float) and math.isfinite(value) and value > 0
                 and type(got) in (int, float) and math.isfinite(got) and got == value,
                 "Job explicit hyperparameter differs: " + key)
    if kind == "reinforcement":
        grader = expected_body.get("grader") or {}
        _require(grader.get("type") == "python" and isinstance(grader.get("source"), str)
                 and observed_body.get("grader") == {"type": "python", "source_sha256": _sha(grader["source"])},
                 "Job native grader source differs")
    if "seed" in request:
        _require(type(request["seed"]) is int and type(actual["seed"]) is int
                 and actual["seed"] == request["seed"], "Job seed differs")
    if "response_format" in expected_body:
        _require(observed_body.get("response_format_sha256") == r0.canonical_hash(expected_body["response_format"]),
                 "Job response format differs")
    if expected_created_at is not None:
        _require(actual["created_at"] == expected_created_at, "Job creation identity differs")
    return _seal({"job": actual, "request_sha256": r0.canonical_hash(request)}, "identity_sha256")


def _page(page):
    value = _dict(page)
    _require(isinstance(value.get("data"), list) and type(value.get("has_more")) is bool,
             "Queue page must explicitly report data and has_more")
    # The SDK Method model injects unset union branches as null. Preserve the
    # original default-inclusive projection for existing SFT/RFT fields, but
    # recover exactly supplied opaque unions before their strict shape checks.
    # Explicit service nulls remain set and are never silently discarded.
    opaque = [index for index, row in enumerate(value["data"])
              if isinstance(row, dict) and isinstance(row.get("method"), dict)
              and row["method"].get("type") in OPAQUE_QUEUE_METHODS]
    if not isinstance(page, dict) and opaque:
        supplied = _dict(page.model_dump(mode="json", exclude_unset=True))
        _require(isinstance(supplied.get("data"), list) and len(supplied["data"]) == len(value["data"]),
                 "SDK supplied-field page differs from original rows")
        for original, exact in zip(value["data"], supplied["data"], strict=True):
            _require(isinstance(original, dict) and isinstance(exact, dict)
                     and original.get("id") == exact.get("id"), "SDK supplied-field row order or identity changed")
        for index in opaque:
            method = supplied["data"][index].get("method")
            _require(isinstance(method, dict) and method.get("type") == value["data"][index]["method"]["type"],
                     "SDK supplied-field opaque method type changed")
            value["data"][index]["method"] = deepcopy(method)
    return value


def capture_queues(transports, *, now=utc_now, max_pages=100):
    """Read every page on both resources; any incomplete/unknown state raises."""
    _require(set(transports) == {"primary", "secondary"} and type(max_pages) is int and max_pages > 0,
             "Both resource transports and a finite page bound are required")
    started, queues = now(), {}
    for alias in ("primary", "secondary"):
        transport = transports[alias]
        _require(transport.alias == alias and not transport.cleanup, "Queue capture needs the corresponding admission read transport")
        collected, counts, ids = [], [], set()
        checked_at = now()
        try:
            timeout = transport.check()
            sdk = transport.client.with_options(timeout=timeout, max_retries=0)
            _require(str(sdk.base_url) == probe.project_url(transport.settings), "Queue client route changed")
            page = sdk.fine_tuning.jobs.list(limit=100)
            for number in range(max_pages):
                transport.check()
                raw = _page(page)
                counts.append(len(raw["data"]))
                for row in raw["data"]:
                    job = job_view(row)
                    _require(job["id"] not in ids, "Duplicate job across queue pages")
                    ids.add(job["id"])
                    collected.append(job)
                if not raw["has_more"]:
                    break
                _require(not isinstance(page, dict) and callable(getattr(page, "get_next_page", None)),
                         "Partial queue page has no verified continuation")
                _require(number + 1 < max_pages, "Queue pagination exceeded its bound")
                transport.check()
                page = page.get_next_page()
            queues[alias] = {"resource": deepcopy(transport.resource), "started_at": checked_at.isoformat(),
                "finished_at": now().isoformat(), "complete": True, "page_counts": counts, "jobs": collected}
        except Exception as error:
            raise ValueError("Complete queue capture failed (" + type(error).__name__ + ")") from None
    snapshot = {"schema_version": 1, "task": "T90", "started_at": started.isoformat(), "finished_at": now().isoformat(),
                "queues": queues, "source_sha256": r0.sha(__file__)}
    return _seal(snapshot, "snapshot_sha256")


def verify_queue_snapshot(snapshot, expected_resources, *, now, max_age_seconds):
    _unseal(snapshot, "snapshot_sha256")
    now = timestamp(now)
    _require(type(max_age_seconds) in (int, float) and math.isfinite(max_age_seconds) and max_age_seconds > 0,
             "A positive finite queue freshness bound is required")
    _require(snapshot.get("schema_version") == 1 and snapshot.get("task") == "T90"
             and snapshot.get("source_sha256") == r0.sha(__file__)
             and set(snapshot.get("queues", {})) == set(expected_resources) == {"primary", "secondary"},
             "Queue resource set or capture source changed")
    _require(len({r["account_sha256"] for r in expected_resources.values()}) == 2
             and len({r["actual_base_url_sha256"] for r in expected_resources.values()}) == 2,
             "Expected two distinct training resources")
    started, finished = timestamp(snapshot["started_at"]), timestamp(snapshot["finished_at"])
    _require(started <= finished <= now and (now - started).total_seconds() <= max_age_seconds, "Queue snapshot is stale or has future timestamps")
    for alias, queue in snapshot["queues"].items():
        counts = queue.get("page_counts")
        _require(queue.get("complete") is True and queue.get("resource") == expected_resources[alias]
                 and isinstance(counts, list) and counts and all(type(n) is int and n >= 0 for n in counts)
                 and sum(counts) == len(queue.get("jobs", []))
                 and started <= timestamp(queue["started_at"]) <= timestamp(queue["finished_at"]) <= finished,
                 "Queue completeness, resource or chronology changed")
        jobs = [job_view(value) for value in queue["jobs"]]
        _require(jobs == queue["jobs"] and len({j["id"] for j in jobs}) == len(jobs), "Queue identities changed")
    return snapshot


def _owned(contract, expected_resource, observed):
    """Verify a caller's already-proven accepted operation against live identity."""
    _require(isinstance(contract, dict) and contract.get("task") == "T90"
             and type(contract.get("adapter_slot")) is int
             and contract.get("adapter_slot") in SLOT_RESOURCES
             and SLOT_RESOURCES[contract["adapter_slot"]] == expected_resource["alias"]
             and contract.get("resource") == expected_resource
             and re.fullmatch(r"[0-9a-f]{64}", str(contract.get("registration_sha256", "")))
             and contract.get("request_sha256") == r0.canonical_hash(contract.get("request")),
             "Owned-job contract is missing its registered task, resource or request")
    return verify_job_identity(observed, contract["request"], job_id=contract["job_id"],
                               expected_created_at=contract["created_at"])


def admit_slot(slot, snapshot, expected_resources, *, now, max_age_seconds, owned_jobs=None, slot5_terminal=None):
    """Selected resource must be empty; the other may hold one exact owned job."""
    _require(type(slot) is int and slot in SLOT_RESOURCES, "Only slots 1, 5 and 7 may request training admission")
    verify_queue_snapshot(snapshot, expected_resources, now=now, max_age_seconds=max_age_seconds)
    selected, owned_jobs = SLOT_RESOURCES[slot], owned_jobs or {}
    _require(set(owned_jobs).issubset(expected_resources), "Unknown owned-job resource")
    for alias, queue in snapshot["queues"].items():
        active = [job for job in queue["jobs"] if job["status"] in ACTIVE]
        if alias == selected:
            _require(not active, "Selected training resource has active work")
        elif active:
            _require(len(active) == 1 and alias in owned_jobs, "Other resource has unowned or multiple active work")
            _owned(owned_jobs[alias], expected_resources[alias], active[0])
    if slot == 7:
        _require(isinstance(slot5_terminal, dict) and slot5_terminal.get("adapter_slot") == 5,
                 "Slot 7 needs the independently verified terminal slot 5 receipt")
        matches = [job for job in snapshot["queues"]["primary"]["jobs"] if job["id"] == slot5_terminal.get("job_id")]
        _require(len(matches) == 1 and matches[0]["status"] in TERMINAL, "Slot 5 is not confirmed terminal in the fresh primary queue")
        _owned(slot5_terminal, expected_resources["primary"], matches[0])
    return {"task": "T90", "adapter_slot": slot, "resource_alias": selected,
            "snapshot_sha256": snapshot["snapshot_sha256"], "queue_admissible": True, "execution_enabled": False}


def verify_primary_grader_proof(folder, expected_resource):
    """Recheck the original project registration and all fifteen raw rewards."""
    folder = (ROOT / folder).resolve()
    _require(folder.is_relative_to(ROOT / "outputs"), "Grader proof must use original local evidence")
    original_registration_sha256 = r0.sha(folder / "registration.json")
    reg = probe.verify(folder)
    request_timeout, duration = probe.registered_limits(reg)
    _require(expected_resource.get("alias") == "primary" and reg["resource"] == expected_resource,
             "RFT needs this primary project-route grader proof")
    bindings = {}
    def read(name):
        path = folder / name
        bindings[path.relative_to(ROOT).as_posix()] = r0.sha(path)
        return probe._read(path)
    _require(read("registration.json") == reg and bindings[(folder / "registration.json").relative_to(ROOT).as_posix()]
             == original_registration_sha256, "Grader registration changed during verification")
    claim, summary = read("capture-claim.json"), read("summary.json")
    start, deadline = timestamp(claim["started_at"]), timestamp(claim["deadline"])
    finished = timestamp(summary["finished_at"])
    _require(claim.get("registration_sha256") == reg["registration_sha256"]
             and deadline - start == timedelta(seconds=duration)
             and start <= finished <= deadline + timedelta(seconds=request_timeout)
             and summary.get("status") == "passed" and summary.get("registration_sha256") == reg["registration_sha256"]
             and summary.get("stage") == reg["stage"] and summary.get("stop_error_type") is None
             and summary.get("resource") == expected_resource and summary.get("training_authorized") is False
             and summary.get("model_inference_calls") == summary.get("resource_mutations") == 0
             and summary.get("expected_requests") == summary.get("attempted_requests") == probe.EXPECTED_REQUESTS
             and summary.get("grader_source_sha256") == reg["grader_source_sha256"]
             and summary.get("started_at") == claim["started_at"] and summary.get("deadline") == claim["deadline"],
             "Complete project grader claim and summary are required")
    checks = []
    previous_finished = start
    for op in [{"id": "validate"}] + reg["samples"]:
        key = "primary-" + op["id"]
        intent, result = read(key + ".intent.json"), read(key + ".result.json")
        _require(intent.get("registration_sha256") == reg["registration_sha256"]
                 and intent.get("operation_sha256") == r0.canonical_hash(op) and intent.get("resource") == expected_resource
                 and result.get("id") == key and result.get("passed") is True
                 and grader_probe.response_ok(op, result.get("response") or {}, reg["grader"])
                 and previous_finished <= timestamp(intent["at"]) < deadline
                 and timestamp(intent["at"]) <= timestamp(result["finished_at"]) <= finished,
                 "Project grader operation, chronology or native reward cannot be reproduced")
        checks.append({key: value for key, value in result.items() if key != "response"})
        previous_finished = timestamp(result["finished_at"])
    _require(summary.get("checks") == checks and len(checks) == 15, "Project grader summary differs from operation evidence")
    for relative, digest in {**reg["source_sha256"], **reg["inputs_sha256"]}.items():
        path = (ROOT / relative).resolve()
        _require(path.is_relative_to(ROOT) and r0.sha(path) == digest, "Grader proof source or data changed")
        bindings[relative] = digest
    _require(all(r0.sha(ROOT / path) == digest for path, digest in bindings.items()), "Grader proof changed during verification")
    return _seal({"task": "T90", "status": "verified_primary_project_grader", "training_authorized": False,
        "folder": folder.relative_to(ROOT).as_posix(), "resource": expected_resource,
        "registration_sha256": reg["registration_sha256"], "grader_source_sha256": reg["grader_source_sha256"],
        "operations": 15, "evidence_sha256": bindings, "verifier_sha256": r0.sha(__file__)}, "proof_sha256")
