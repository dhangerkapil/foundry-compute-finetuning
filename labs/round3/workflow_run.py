"""Live CLI for existing committed workflow plans, without creating hosts or gold.

First commit this driver and its dependencies. Prepare an operation specification
for a committed validation or sealed workflow plan, review and commit that
specification, then run ``capture`` as a durable job. Environment file names are
local selectors; only their settings hashes enter public evidence. Every step
keeps its own settings and exact owned deployment. No Azure CLI profile changes.

The request count is per step, including both samples. The declared input-byte
ceiling includes the coder's extractor proposal and is enforced before dispatch.
Planning latency is an explicit scenario, not the hard 120-second client timeout
or a completion guarantee. The full-cell forecast is repeated on partial resume; this driver cannot
extend a host's window. Submission appetite, review time and allocated hosting
cost per accepted case remain outside this extract/code driver.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import time

from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled
from labs.lab04.run_cloud import resource_lock
from labs.round2 import infer
from labs.round2.scoped_eval import public_safe
from . import capture as pattern_capture
from . import evaluate, heldout, heldout_capture, ledger, managed_owner, managed_transport
from . import measurement_host, workflow_capture as sequential, workflow_gold
from . import workflow_heldout as sealed, workflows

ROOT = Path(__file__).resolve().parents[2]
KIND = "round3-live-workflow-operation-v1"
PRICE_PATH = "evidence/lab00/prices.json"
SOURCES = tuple(dict.fromkeys((*sealed.SOURCES, *managed_owner.SOURCES, *measurement_host.SOURCES,
    "labs/round3/workflow_run.py", "labs/lab00/evaluate_managed.py", "labs/round3/recovery_guard.py",
    "labs/round3/ledger.py", "labs/round2/scoped_eval.py", "labs/round2/scoped_host.py",
    "labs/lab01/evaluate.py", "labs/lab04/run_cloud.py", "labs/lab00/run_cloud.py",
    "harness/fsi_ft/config.py", "harness/fsi_ft/cleanup.py", "harness/fsi_ft/deploy.py")))
LOADED_SOURCES = {name: hash_file(ROOT / name) for name in SOURCES}


def _seal(value):
    return {**value, "operation_sha256": canonical_hash({k: v for k, v in value.items() if k != "operation_sha256"})}


def _sources(root):
    hashes = {name: hashlib.sha256(workflow_gold._bytes(root, name, committed=True)).hexdigest() for name in SOURCES}
    if hashes != LOADED_SOURCES:
        raise ValueError("Loaded driver dependencies differ from the committed source bytes")
    return hashes


def _settings(name, root):
    return Settings.load(pattern_capture.env_file_path(name, root=root))


def _settings_binding(settings, model):
    identity = model["identity"]
    actual = {"account_sha256": hashlib.sha256(settings.account_resource_id.encode()).hexdigest(),
        "endpoint_sha256": canonical_hash(settings.openai_endpoint), "tenant_sha256": canonical_hash(settings.tenant_id)}
    if any(identity.get(key) != value for key, value in actual.items()):
        raise ValueError("Step settings differ from its frozen account, endpoint or tenant")
    return canonical_hash(asdict(settings))


def _plan(reference, phase, root):
    if phase == "validation":
        plan, _ = sequential._admitted(reference, root)
    elif phase == "sealed":
        plan, _, _, _, _ = sealed._admit(reference, root=root)
    else:
        raise ValueError("Choose validation or sealed workflow capture")
    if plan["role"] not in heldout.ROLES:
        raise ValueError("Use an explicit registered comparison role")
    return plan


def _model(model):
    sequential._model(model)
    kind = model["lifecycle"].get("kind")
    if kind not in {"round3.host", "round3.measurement_host", "round3.managed"}:
        raise ValueError("A supported durable lifecycle is required")
    return {**deepcopy(model), "serving": "managed" if kind == "round3.managed" else "serverless"}


def _cleanup_contract(model, root):
    if _model(model)["serving"] != "managed":
        return measurement_host.CLEANUP_MARGIN, []
    name = model["identity"]["deployment"]
    ready_ref = model["lifecycle"].get("receipt_reference", {})
    if ready_ref.get("path") != f"evidence/round3/managed/{name}/ready.json":
        raise ValueError("Managed lifecycle requires its exact ready receipt")
    receipt = managed_transport.load_reference(root, ready_ref)
    intent_ref = receipt.get("t83_intent_reference", {})
    if intent_ref.get("path") != f"evidence/round3/managed/{name}/intent.json":
        raise ValueError("Managed lifecycle requires its exact owner intent")
    intent = managed_transport.load_reference(root, intent_ref)
    workload_ref = intent.get("workload_reference", {})
    workload = managed_owner.load_workload(workload_ref, root=root)
    if (receipt.get("delete_by") != model["delete_by"] or intent.get("delete_by") != model["delete_by"]
            or intent.get("name") != name or workload.get("name") != name
            or type(workload.get("cleanup_seconds")) is not int or workload["cleanup_seconds"] < 300):
        raise ValueError("Managed cleanup window differs from its bound owner workload")
    refs = [ready_ref, intent_ref, workload_ref]
    for ref in refs:
        workflow_gold._bytes(root, ref["path"], ref["sha256"], committed=True)
    return workload["cleanup_seconds"], deepcopy(refs)


def _workload(requests, message_bytes, latency):
    if (type(requests) is not int or requests < 2 or requests % 2
            or type(message_bytes) is not int or not 1 <= message_bytes <= 4_000_000
            or type(latency) not in (int, float) or not math.isfinite(latency) or latency < 1):
        raise ValueError("Declare both samples, a bounded message-byte ceiling and a positive planning latency scenario")
    return {"requests_per_step": requests, "message_bytes_ceiling": message_bytes, "latency_seconds": latency}


def prepare(reference, phase, environments, *, requests_per_step, message_bytes_ceiling,
            latency_seconds=120, root=ROOT):
    """Prepare metadata only. This function creates no client and reads no packet."""
    root = Path(root)
    plan = _plan(reference, phase, root)
    if set(environments) != set(sequential.STEPS):
        raise ValueError("Bind one mapped environment file for each step")
    bindings, cleanup, lifecycle_references = {}, {}, {}
    for step in sequential.STEPS:
        _model(plan["models"][step])
        cleanup[step], lifecycle_references[step] = _cleanup_contract(plan["models"][step], root)
        bindings[step] = _settings_binding(_settings(environments[step], root), plan["models"][step])
        if plan["models"][step]["lifecycle"]["kind"] != "round3.managed":
            infer.QuotaPacer(plan["models"][step]["identity"].get("rate_limits", []), Path("unused-pacing.json"))
    price = workflow_gold._bytes(root, PRICE_PATH, committed=True)
    value = {"schema_version": 1, "task": "T83", "kind": KIND, "id": plan["id"], "phase": phase,
        "plan_reference": deepcopy(reference), "environments": deepcopy(environments), "settings_sha256": bindings,
        "cleanup_seconds": cleanup, "lifecycle_references": lifecycle_references,
        "source_hashes": _sources(root), "price_reference": {"path": PRICE_PATH, "sha256": hashlib.sha256(price).hexdigest()},
        "workload": _workload(requests_per_step, message_bytes_ceiling, latency_seconds),
        "note": "Latency is a planning scenario, not a completion guarantee; client timeout is 120 seconds. Extract/code only; no appetite, review-time or allocated hosting-cost completion claim"}
    return _seal(value)


def publish(value, *, root=ROOT):
    _, public = sequential.locations(value["id"], root=Path(root))
    target = public / "operation.json"
    evaluate.write_candidate(target, value)
    return {"path": target.relative_to(root).as_posix(), "sha256": hash_file(target)}


def admit(reference, *, root=ROOT):
    root = Path(root)
    value = sealed._metadata(reference, prefix="evidence/round3/workflows/", root=root)
    if (value.get("schema_version") != 1 or value.get("task") != "T83" or value.get("kind") != KIND
            or value != _seal(value)
            or reference["path"] != f"evidence/round3/workflows/{value.get('id')}/operation.json"):
        raise ValueError("An exact committed workflow operation specification is required")
    plan = _plan(value["plan_reference"], value["phase"], root)
    expected = prepare(value["plan_reference"], value["phase"], value["environments"],
        **value["workload"], root=root)
    if value != expected or value["id"] != plan["id"]:
        raise ValueError("Workflow operation no longer reproduces from its committed bindings")
    return value, plan


def _unchanged(reference, operation, plan, root):
    refs = [reference, operation["plan_reference"], operation["price_reference"]]
    refs.extend(ref for references in operation["lifecycle_references"].values() for ref in references)
    if (any(hash_file(heldout._path(root, ref["path"])) != ref["sha256"] for ref in refs)
            or any(hash_file(heldout._path(root, name)) != sha for name, sha in operation["source_hashes"].items())):
        raise ValueError("Workflow operation, plan, price or loaded source changed before dispatch")
    for step in sequential.STEPS:
        if _settings_binding(_settings(operation["environments"][step], root), plan["models"][step]) != operation["settings_sha256"][step]:
            raise ValueError("Mapped settings changed before dispatch")


def _cases(operation, plan, root):
    if operation["phase"] == "sealed":
        return sealed.load_cases(operation["plan_reference"], root=root)
    loaded = workflow_gold.load_validation(plan["lab"], contexts=plan["contexts"], root=root)
    if sequential._corpus(loaded, plan["lab"], plan["code_prompts"], plan["models"]) != plan["corpus"]:
        raise ValueError("Reviewed validation gold differs from the committed plan")
    return loaded


def _account(operation, plan, *, root, public_check):
    """One workflow inference estimate; hosting stays with its existing owner."""
    estimates, shared = {}, {}
    work = operation["workload"]
    for step, model in plan["models"].items():
        if _model(model)["serving"] == "managed":
            key = canonical_hash(model["identity"])
            if key not in shared:
                shared[key] = managed_transport.record_hosting_estimate(_model(model), root=root)
            estimates[step] = {"inference_estimate_usd": None, "basis": "Shared dedicated hosting; no token price"}
        else:
            key, rate = infer.price_for(model["identity"], price_file=root / PRICE_PATH)
            if any(type(rate.get(key)) not in (int, float) or not math.isfinite(rate[key]) or rate[key] < 0
                   for key in ("input_per_million", "output_per_million")):
                raise ValueError("Dated inference prices must be finite and nonnegative")
            estimate = work["requests_per_step"] * (work["message_bytes_ceiling"] / 2 * rate["input_per_million"]
                + model["options"]["max_completion_tokens"] * rate["output_per_million"]) / 1e6
            estimates[step] = {"price_key": key, "rate": rate, "inference_estimate_usd": estimate}
    value = {"operation_sha256": operation["operation_sha256"], "steps": estimates,
        "shared_hosting": shared, "price_reference": operation["price_reference"],
        "basis": "Declared message bytes/2 plus maximum output; planning estimate, not an invoice"}
    public_check(deepcopy(value))
    _, public = sequential.locations(plan["id"], root=root)
    evaluate.write_candidate(public / "operation-cost.json", value)
    total = sum(item["inference_estimate_usd"] or 0 for item in estimates.values())
    marker = f"<!-- T83 workflow inference {plan['id']} -->"
    line = (f"- T83 `{plan['id']}`: {work['requests_per_step']} first requests per extract/code step; "
        f"serverless inference estimate USD {total:.6f}. Dedicated hosting stays with its owner. "
        f"[Estimate](round3/workflows/{plan['id']}/operation-cost.json). [Dated rates](lab00/prices.json).")
    with resource_lock("spend.lock"):
        path = root / "evidence/SPEND.md"
        raw = path.read_bytes() if path.exists() else b"# Workshop spend\n"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(ledger._replace(raw, marker, line))
    return value


def capture(reference, *, root=ROOT):
    """Run live adapters only after local admission, settings, gold and quota checks."""
    root = Path(root)
    enabled(root)
    operation, plan = admit(reference, root=root)
    local, public = sequential.locations(plan["id"], root=root)
    with infer.file_lock(local / "runner.lock"), ExitStack() as stack:
        _unchanged(reference, operation, plan, root)
        loaded = _cases(operation, plan, root)
        if 2 * len(loaded["rows"]) != operation["workload"]["requests_per_step"]:
            raise ValueError("Declared request count differs from the complete reviewed corpus")
        for intent in local.rglob("*.intent.json"):
            if not intent.with_name(intent.name.removesuffix(".intent.json") + ".json").is_file():
                raise infer.PendingInferenceError("Unresolved workflow dispatch blocks live resume")
        admission = local / "driver-admission.json"
        if not admission.exists() and (any(local.glob("case-*/sample*/*/*.json"))
                                       or any(public.glob("case-*/sample*/*/*.json"))):
            raise ValueError("Existing answers have no prior admission under this operation specification")
        evaluate.write_candidate(admission, {"operation_reference": reference,
            "plan_reference": operation["plan_reference"], "operation_sha256": operation["operation_sha256"]})
        settings = {step: _settings(operation["environments"][step], root) for step in sequential.STEPS}
        packs = dict(zip(sequential.STEPS, workflows.WORKFLOW_PACKS[plan["lab"]], strict=True))
        models = {step: _model(plan["models"][step]) for step in sequential.STEPS}
        work, pacers = operation["workload"], {}
        for step, model in models.items():
            if model["serving"] == "serverless":
                key = canonical_hash({k: model["identity"][k] for k in
                                      ("account_sha256", "endpoint_sha256", "deployment", "created_at")})
                pacers[step] = infer.QuotaPacer(model["identity"].get("rate_limits", []),
                    root / "outputs/round3/workflow-pacing" / (key + ".json"))

        def ready(step, model):
            _unchanged(reference, operation, plan, root)
            identity = heldout_capture.lifecycle_identity(settings[step], _model(model), packs[step], plan["role"], root=root)
            _unchanged(reference, operation, plan, root)
            if identity != plan["models"][step]["identity"]:
                raise ValueError("Owned workflow deployment incarnation changed")
            if sequential._model(model) - time.time() <= operation["cleanup_seconds"][step] + 150:
                raise ValueError("Live identity lookup consumed the immutable request headroom")
            return identity

        def check(value):
            for setting in settings.values():
                public_safe(value, setting)

        check(operation)
        clients, serverless = {}, None

        def ensure_live():
            nonlocal serverless
            if serverless is not None:
                return
            for step, model in models.items():
                ready(step, plan["models"][step])
                count = sum(work["requests_per_step"] for other in models.values() if other["identity"] == model["identity"])
                if model["serving"] == "managed":
                    managed_owner.capture_preflight(model, count, root=root, dispatcher_concurrency=1)
                else:
                    lifetime = int(datetime.fromisoformat(model["delete_by"].replace("Z", "+00:00")).timestamp() - time.time())
                    measurement_host.forecast({"requests": count, "message_bytes_ceiling": work["message_bytes_ceiling"],
                        "latency_seconds": work["latency_seconds"], "rate_limits": model["identity"]["rate_limits"]}, model["options"], lifetime)
            costs = _account(operation, plan, root=root, public_check=check)
            check(costs)
            clients.update({step: stack.enter_context(managed_transport.client_context(settings[step])) for step in sequential.STEPS})
            serverless = sequential.serverless_call(clients)

        def before_request(step, request, model):
            _unchanged(reference, operation, plan, root)
            if (model != plan["models"][step] or request["options"] != model["options"]
                    or len(json.dumps(request["messages"], ensure_ascii=False).encode()) > work["message_bytes_ceiling"]):
                raise ValueError("Request differs from the operation options or input-byte ceiling")
            ensure_live()
            if step in pacers:
                pacers[step].acquire(request)
            _unchanged(reference, operation, plan, root)

        def call(step, request):
            if models[step]["serving"] == "managed":
                return managed_transport.capture_once(clients[step], request)
            return serverless(step, request)

        engine = sequential.capture_validation if operation["phase"] == "validation" else sealed.capture
        result = engine(operation["plan_reference"], root=root, ready=ready,
            before_request=before_request, call=call, public_check=check)
        appetite_missing = any(item["record"]["subtask"] == "submission" for item in loaded["rows"])
        value = {"schema_version": 1, "task": "T83", "operation_reference": reference,
            "result_reference": {"path": (public / "result.json").relative_to(root).as_posix(),
                                 "sha256": hash_file(public / "result.json")},
            "complete": bool(result["complete"] and not appetite_missing),
            "remaining": ["Two genuine appetite responses and independent appetite target"] if appetite_missing else [],
            "review_minutes": None, "cost_per_accepted_correct_case": None,
            "actual_token_cost_estimate_usd": None,
            "note": "Capture completion only; saved token telemetry still needs accounting. Workflow evidence also needs every role, paired reporting and measured business costs"}
        check(value)
        evaluate.write_candidate(public / "operation-result.json", value)
        return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prepare_cli = commands.add_parser("prepare")
    prepare_cli.add_argument("--phase", choices=("validation", "sealed"), required=True)
    prepare_cli.add_argument("--plan", required=True)
    prepare_cli.add_argument("--plan-sha256", required=True)
    prepare_cli.add_argument("--extract-env", choices=(".env", ".env.round3-secondary"), required=True)
    prepare_cli.add_argument("--code-env", choices=(".env", ".env.round3-secondary"), required=True)
    prepare_cli.add_argument("--requests-per-step", type=int, required=True)
    prepare_cli.add_argument("--message-bytes-ceiling", type=int, required=True)
    prepare_cli.add_argument("--latency-seconds", type=float, required=True,
                             help="Explicit planning scenario, not the fixed 120-second request timeout or a completion guarantee")
    run_cli = commands.add_parser("capture")
    run_cli.add_argument("--operation", required=True)
    run_cli.add_argument("--operation-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        enabled(ROOT)
        if args.action == "prepare":
            result = publish(prepare({"path": args.plan, "sha256": args.plan_sha256}, args.phase,
                {"extract": args.extract_env, "code": args.code_env}, requests_per_step=args.requests_per_step,
                message_bytes_ceiling=args.message_bytes_ceiling, latency_seconds=args.latency_seconds))
        else:
            sequential.locations(args.operation)
            result = capture({"path": f"evidence/round3/workflows/{args.operation}/operation.json",
                              "sha256": args.operation_sha256})
        print(json.dumps(result, sort_keys=True), flush=True)
        return 0 if result.get("complete", True) else 5
    except Exception as error:
        print(json.dumps({"status": "failed", "error_type": type(error).__name__}), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
