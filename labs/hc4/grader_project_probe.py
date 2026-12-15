"""Fresh native-grader probe on the primary project route, with no training.

This additive operation preserves all earlier account-route probe receipts.
It validates the same Python grader and fourteen native gold/invalid samples.
It performs no model inference, tools, upload, deployment or training request.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import quote, urlsplit

from fsi_ft.config import Settings
from fsi_ft.gates import require_billable
from labs.hc4 import grader_probe, r0, rft_grader, training

ROOT = r0.ROOT
SCOPE = "https://ai.azure.com/.default"
EXPECTED_REQUESTS, TIMEOUT_SECONDS, MAX_DURATION_SECONDS = 15, 90, 1200
Q115_TIMEOUT_POLICY = "q115-180s"
SOURCES = tuple(sorted(set(grader_probe.SOURCES) | {
    "labs/hc4/grader_project_probe.py", "labs/round2/scoped_host.py"}))


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def timeout_limits(timeout_policy=None):
    """Keep the original defaults; Q115 permits one named successor policy."""
    _require(timeout_policy is None or timeout_policy == Q115_TIMEOUT_POLICY,
             "Unknown named project-grader timeout policy")
    return ((TIMEOUT_SECONDS, MAX_DURATION_SECONDS) if timeout_policy is None else (180, 1800))


def registered_limits(reg):
    """Validate both frozen numeric limits against their named policy."""
    _require("timeout_policy" not in reg or reg["timeout_policy"] == Q115_TIMEOUT_POLICY,
             "Frozen project probe timeout policy changed")
    timeout, duration = timeout_limits(reg.get("timeout_policy"))
    _require(type(reg.get("timeout_seconds")) is int and reg["timeout_seconds"] == timeout
             and type(reg.get("max_duration_seconds")) is int and reg["max_duration_seconds"] == duration,
             "Frozen project probe timeout limits changed")
    return timeout, duration


def _folder(out):
    out = (ROOT / out).resolve()
    _require(out.is_relative_to(ROOT / "outputs") and out != ROOT / "outputs",
             "Project probe evidence belongs under ignored outputs")
    return out


def _coordination(value):
    coordination = Path(value or ROOT).resolve()
    _require(ROOT.resolve().is_relative_to(coordination), "Coordination root must contain this source snapshot")
    return coordination


def _enabled(coordination):
    return r0.enabled(root=coordination)


def _read(path):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            _require(key not in value, "Duplicate JSON key in probe evidence")
            value[key] = item
        return value
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def project_url(settings):
    endpoint = settings.project_endpoint.strip().rstrip("/")
    parsed = urlsplit(endpoint)
    account, project = settings.account_name, settings.project_name
    _require(isinstance(account, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,62}", account)
             and isinstance(project, str) and bool(project) and project == project.strip()
             and project not in {".", ".."} and "/" not in project and "\\" not in project,
             "Explicit configured account and project names are required")
    host = account.lower() + ".services.ai.azure.com"
    expected_path = "/api/projects/" + quote(project, safe="")
    _require(parsed.scheme == "https" and parsed.netloc.lower() == host
             and parsed.username is None and parsed.password is None and not parsed.query and not parsed.fragment
             and parsed.path == expected_path,
             "Project endpoint must name the configured account and exact project route")
    return "https://" + host + expected_path + "/openai/v1/"


def resource_binding(settings):
    account = settings.account_resource_id.rstrip("/")
    project = account + "/projects/" + settings.project_name
    return {"alias": "primary", "env_file": training.RESOURCE_ENV_FILES["primary"],
            "account_sha256": _hash(account.casefold()), "project_sha256": _hash(project.casefold()),
            "project_endpoint_sha256": _hash(settings.project_endpoint.strip().rstrip("/")),
            "actual_base_url_sha256": _hash(project_url(settings)),
            "tenant_sha256": _hash(settings.tenant_id.casefold()),
            "route": "project", "api_version": "v1", "token_scope": SCOPE}


def _settings(coordination):
    return Settings.load(coordination / training.RESOURCE_ENV_FILES["primary"])


def samples():
    # Keep source selection, native references, output bytes and reward semantics
    # exactly the same as the original two-resource probe.
    cases, inputs = grader_probe.samples()
    _require(len(cases) == EXPECTED_REQUESTS - 1 and len({case["id"] for case in cases}) == len(cases),
             "The frozen native probe requires fourteen distinct examples")
    return cases, inputs


def prepare(out, *, coordination_root=None, timeout_policy=None, execute=False, approve_billable=False):
    """Freeze an offline primary-only registration; no credential or API client."""
    require_billable(execute=execute, approve_billable=approve_billable)
    out, coordination = _folder(out), _coordination(coordination_root)
    _require(_enabled(coordination), "Coordinator disabled")
    _require(not out.exists(), "A fresh output directory is required")
    timeout, duration = timeout_limits(timeout_policy)
    cases, inputs = samples()
    registration = {"schema_version": 1, "task": "T90", "stage": "native-grader-project-probe",
        "coordination_root": str(coordination), "resource": resource_binding(_settings(coordination)),
        "grader": rft_grader.grader_config(), "grader_source_sha256": rft_grader.source_sha256(),
        "samples": cases, "inputs_sha256": inputs,
        "source_sha256": {path: r0.sha(ROOT / path) for path in SOURCES},
        "timeout_seconds": timeout, "sdk_retries": 0,
        "max_duration_seconds": duration, "maximum_requests": EXPECTED_REQUESTS,
        "training_authorized": False,
        "scope": "Primary project-route native-grader validation and reward parity only"}
    if timeout_policy is not None:
        registration["timeout_policy"] = timeout_policy
    registration["registration_sha256"] = r0.canonical_hash(registration)
    out.mkdir(parents=True, exist_ok=False)
    r0.freeze(out / "registration.json", registration)
    return registration


def verify(out):
    out = _folder(out)
    reg = _read(out / "registration.json")
    registered_limits(reg)
    _require(reg.get("registration_sha256") == r0.canonical_hash({k: v for k, v in reg.items() if k != "registration_sha256"})
             and reg.get("schema_version") == 1 and reg.get("task") == "T90"
             and reg.get("stage") == "native-grader-project-probe" and reg.get("training_authorized") is False
             and reg.get("grader") == rft_grader.grader_config()
             and reg.get("grader_source_sha256") == rft_grader.source_sha256()
             and reg.get("source_sha256") == {path: r0.sha(ROOT / path) for path in SOURCES}
             and reg.get("sdk_retries") == 0
             and reg.get("maximum_requests") == EXPECTED_REQUESTS,
             "Frozen project probe registration changed")
    coordination = _coordination(reg["coordination_root"])
    _require(reg["resource"] == resource_binding(_settings(coordination)), "Primary resource or project route changed")
    cases, inputs = samples()
    _require(reg["samples"] == cases and reg["inputs_sha256"] == inputs, "Frozen native grader samples changed")
    # Validate the manifest against the known train/validation/schema set before
    # opening any referenced file. A rehashed registration cannot name a sealed
    # input or a path from another project.
    for relative, digest in inputs.items():
        path = (ROOT / relative).resolve()
        _require(path.is_relative_to(ROOT) and r0.sha(path) == digest, "Frozen native training input changed")
    return reg


class Budget:
    def __init__(self, timeout_policy=None):
        self.timeout_seconds, duration = timeout_limits(timeout_policy)
        self.started = datetime.now(UTC)
        self.deadline = self.started + timedelta(seconds=duration)
        self.monotonic_deadline = time.monotonic() + duration

    def remaining(self):
        return min((self.deadline - datetime.now(UTC)).total_seconds(), self.monotonic_deadline - time.monotonic())


def _admit(budget, coordination):
    _require(_enabled(coordination), "Coordinator disabled")
    remaining = budget.remaining()
    if remaining <= 0:
        raise TimeoutError("Project grader admission deadline expired")
    return min(budget.timeout_seconds, remaining)


def make_client(settings, budget, coordination):
    """Project transport with inherited CLI profile and per-request token guard."""
    import httpx
    from azure.identity import get_bearer_token_provider
    from openai import OpenAI
    from fsi_ft.clients import _TenantBoundCredential, RequestNotSentError
    from labs.round2.scoped_host import ScopedCliCredential
    provider = get_bearer_token_provider(_TenantBoundCredential(ScopedCliCredential(settings), settings.tenant_id), SCOPE)

    def token():
        _admit(budget, coordination)
        try:
            value = provider()
        except Exception as error:
            # CLI/provider exceptions can include credential payloads. Preserve
            # only the failure category, never arbitrary provider text or body.
            raise RequestNotSentError("Project credential failed before request (" + type(error).__name__ + ")") from None
        _admit(budget, coordination)
        _require(isinstance(value, str) and bool(value), "Invalid project-route bearer token")
        return value

    def before_send(request):
        # HTTPX invokes this after the token callback and before transport. Rebind
        # the timeout to the remaining admission window even after slow auth.
        _require(str(request.url).startswith(project_url(settings)), "Request left the registered project route")
        remaining = _admit(budget, coordination)
        request.extensions["timeout"] = {part: remaining for part in ("connect", "read", "write", "pool")}

    return OpenAI(base_url=project_url(settings), api_key=token, timeout=budget.timeout_seconds, max_retries=0,
                  http_client=httpx.Client(timeout=budget.timeout_seconds, follow_redirects=False,
                                           event_hooks={"request": [before_send]}))


def _client_identity(client, settings, registered):
    _require(resource_binding(settings) == registered and str(client.base_url) == project_url(settings)
             and _hash(str(client.base_url)) == registered["actual_base_url_sha256"],
             "Actual client does not use the registered primary project route")


def capture(out, *, execute=False, approve_billable=False):
    require_billable(execute=execute, approve_billable=approve_billable)
    out = _folder(out)
    reg = verify(out)
    coordination = _coordination(reg["coordination_root"])
    _require(_enabled(coordination), "Coordinator disabled")
    settings = _settings(coordination)
    _require(resource_binding(settings) == reg["resource"], "Actual configured resource changed")
    _require(not (out / "summary.json").exists() and not any(out.glob("*.intent.json")),
             "Previous probe evidence must never be replayed")
    budget = Budget(timeout_policy=reg.get("timeout_policy"))
    with (out / "capture-claim.json").open("x", encoding="utf-8") as stream:
        json.dump({"registration_sha256": reg["registration_sha256"], "pid": os.getpid(),
                   "started_at": budget.started.isoformat(), "deadline": budget.deadline.isoformat()}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    checks, stopped = [], None
    with make_client(settings, budget, coordination) as client:
        _client_identity(client, settings, reg["resource"])
        for op in [{"id": "validate"}] + reg["samples"]:
            try:
                _admit(budget, coordination)
                _client_identity(client, settings, reg["resource"])
            except (ValueError, TimeoutError) as error:
                stopped = type(error).__name__
                break
            key = "primary-" + op["id"]
            r0.freeze(out / (key + ".intent.json"), {"at": datetime.now(UTC).isoformat(),
                "operation_sha256": r0.canonical_hash(op), "registration_sha256": reg["registration_sha256"],
                "resource": reg["resource"]})
            try:
                timeout = _admit(budget, coordination)
                _client_identity(client, settings, reg["resource"])
                actual = client.with_options(timeout=timeout, max_retries=0)
                _client_identity(actual, settings, reg["resource"])
                api = actual.fine_tuning.alpha.graders
                response = (api.validate(grader=reg["grader"]) if op["id"] == "validate" else
                            api.run(grader=reg["grader"], item=op["item"], model_sample=op["model_sample"]))
                response = response.model_dump(mode="json")
                row = {"id": key, "response": response, "passed": grader_probe.response_ok(op, response, reg["grader"])}
            except Exception as error:
                status = getattr(error, "status_code", None)
                status = status if type(status) is int and 100 <= status <= 599 else None
                row = {"id": key, "passed": False, "error_type": type(error).__name__,
                       "status_code": status}
                # Service and authentication failures are diagnostic categories
                # only. Raw error bodies and text are never persisted.
                r0.freeze(out / (key + "-error.json"), {"error_type": row["error_type"], "status_code": status})
            row["finished_at"] = datetime.now(UTC).isoformat()
            r0.freeze(out / (key + ".result.json"), row)
            checks.append({k: value for k, value in row.items() if k != "response"})
            if op["id"] == "validate" and not row["passed"]:
                break
    verify(out)
    summary = {"stage": reg["stage"], "status": "passed" if len(checks) == EXPECTED_REQUESTS and all(c["passed"] for c in checks) else "incomplete_or_failed",
        "registration_sha256": reg["registration_sha256"], "grader_source_sha256": reg["grader_source_sha256"],
        "resource": reg["resource"], "started_at": budget.started.isoformat(), "deadline": budget.deadline.isoformat(),
        "finished_at": datetime.now(UTC).isoformat(), "expected_requests": EXPECTED_REQUESTS,
        "attempted_requests": len(checks), "checks": checks, "stop_error_type": stopped,
        "request_count_limitation": "An intent or authentication failure does not prove HTTP delivery",
        "training_authorized": False, "model_inference_calls": 0, "resource_mutations": 0}
    r0.freeze(out / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("prepare", "verify", "capture"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--coordination-root", type=Path)
    parser.add_argument("--timeout-policy", choices=(Q115_TIMEOUT_POLICY,))
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args()
    if args.action == "prepare":
        value = prepare(args.out, coordination_root=args.coordination_root,
                        timeout_policy=args.timeout_policy,
                        execute=args.execute, approve_billable=args.approve_billable)
    else:
        _require(args.coordination_root is None, "Capture and verify use the frozen coordination root")
        _require(args.timeout_policy is None, "Capture and verify use the frozen timeout policy")
        value = (capture(args.out, execute=args.execute, approve_billable=args.approve_billable)
                 if args.action == "capture" else verify(args.out))
    print(json.dumps({k: value[k] for k in ("stage", "status", "maximum_requests", "attempted_requests") if k in value}))
    if value.get("status") == "incomplete_or_failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
