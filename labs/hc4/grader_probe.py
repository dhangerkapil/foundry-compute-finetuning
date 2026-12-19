"""Validate and run the native Python grader on frozen synthetic training examples.

This performs no model inference, upload, deployment or training submission.
The two configured training resources are probed independently with no retries.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path

from labs.hc4 import r0, rft_grader, training
from fsi_ft.config import Settings
from fsi_ft.gates import require_billable

SOURCES = tuple(sorted(set(r0.SOURCES) | {
    "labs/hc4/grader_probe.py", "labs/hc4/rft_grader.py", "labs/hc4/training.py", "setup/requirements.txt"}))


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def folder(out):
    out = Path(out).resolve()
    if not out.is_relative_to(r0.ROOT / "outputs"):
        raise ValueError("Service probe evidence belongs under ignored outputs")
    return out


def account_hash(settings):
    return hashlib.sha256(settings.account_resource_id.casefold().encode()).hexdigest()


def samples():
    selected, bindings = [], {}
    for pack in ("a-code", "b-code"):
        inputs = training.load_inputs(pack)
        bindings.update(inputs["bindings"])
        by_schema = {}
        for record in inputs["records"]["train"]:
            by_schema.setdefault(record["schema_sha256"], record)
        for schema, record in sorted(by_schema.items()):
            item = {"reference_coding": rft_grader.reference_for_record(record)}
            for label, output, expected in (
                ("gold", json.dumps(record["gold"], ensure_ascii=False), 1.0),
                ("invalid_empty_object", "{}", 0.0),
            ):
                if rft_grader.grade({"output_text": output}, item) != expected:
                    raise ValueError("Local grader parity failed before service use")
                selected.append({"id": pack + "-" + schema[:12] + "-" + label,
                    "pack": pack, "schema_sha256": schema, "record_sha256": record["binding_sha256"],
                    "item": item, "model_sample": output, "expected_reward": expected})
    if not selected:
        raise ValueError("No native coding examples")
    return selected, bindings


def resource_binding(env_file, settings):
    return {"env_file": env_file, "account_sha256": account_hash(settings),
        "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.strip().rstrip("/").casefold().encode()).hexdigest(),
        "tenant_sha256": hashlib.sha256(settings.tenant_id.casefold().encode()).hexdigest()}


def resources():
    resources = {}
    for name, env_file in training.RESOURCE_ENV_FILES.items():
        settings = Settings.load(r0.ROOT / env_file)
        resources[name] = resource_binding(env_file, settings)
    if len({s["account_sha256"] for s in resources.values()}) != len(resources):
        raise ValueError("Expected two distinct configured training resources")
    if len({s["endpoint_sha256"] for s in resources.values()}) != len(resources):
        raise ValueError("The two training resources cannot share a data-plane endpoint")
    return resources


def prepare(out):
    out = folder(out)
    cases, inputs = samples()
    configured = resources()
    reg = {"task": "T90", "stage": "native-grader-service-probe", "schema_version": 1,
        "grader": rft_grader.grader_config(), "grader_source_sha256": rft_grader.source_sha256(),
        "samples": cases, "inputs_sha256": inputs, "resources": configured,
        "source_sha256": {p:r0.sha(r0.ROOT / p) for p in SOURCES},
        "timeout_seconds": 90, "sdk_retries": 0, "max_duration_seconds": 1200,
        "maximum_requests": len(configured) * (1 + len(cases)),
        "scope": "Service grader acceptance and deterministic reward parity only; no model inference or training admission"}
    reg["registration_sha256"] = r0.canonical_hash(reg)
    r0.freeze(out / "registration.json", reg)
    return reg


def verify(out):
    reg = read(folder(out) / "registration.json")
    if (reg.get("registration_sha256") != r0.canonical_hash({k:v for k,v in reg.items() if k != "registration_sha256"})
            or reg.get("stage") != "native-grader-service-probe" or reg.get("task") != "T90"
            or reg.get("grader") != rft_grader.grader_config()
            or reg.get("source_sha256") != {p:r0.sha(r0.ROOT / p) for p in SOURCES}
            or reg.get("timeout_seconds") != 90 or reg.get("sdk_retries") != 0
            or reg.get("max_duration_seconds") != 1200):
        raise ValueError("Frozen grader probe registration changed")
    for p, digest in reg["inputs_sha256"].items():
        if r0.sha(r0.ROOT / p) != digest:
            raise ValueError("Frozen native training input changed")
    cases, bindings = samples()
    if (reg["samples"] != cases or reg["inputs_sha256"] != bindings
            or reg["resources"] != resources()
            or reg["maximum_requests"] != len(resources()) * (1 + len(cases))
            or reg["grader_source_sha256"] != rft_grader.source_sha256()):
        raise ValueError("Frozen grader samples changed")
    return reg


def response_ok(operation, response, grader):
    if operation["id"] == "validate":
        returned = response.get("grader") or {}
        return all(returned.get(k) == v for k, v in grader.items())
    errors = (response.get("metadata") or {}).get("errors")
    return (isinstance(errors, dict) and not any(v for v in errors.values())
            and type(response.get("reward")) in (int, float)
            and response["reward"] == operation["expected_reward"])


def capture(out, *, execute=False, approve_billable=False):
    require_billable(execute=execute, approve_billable=approve_billable)
    out = folder(out)
    reg = verify(out)
    started = datetime.now(UTC)
    deadline = started + timedelta(seconds=reg["max_duration_seconds"])
    with (out / "capture-claim.json").open("x", encoding="utf-8") as f:
        json.dump({"registration_file_sha256":r0.sha(out / "registration.json"),
                   "started_at":started.isoformat(), "deadline":deadline.isoformat()},f)
        f.flush()
        os.fsync(f.fileno())
    from azure.identity import AzureCliCredential
    from fsi_ft.clients import make_client
    checks = []
    for name, resource in reg["resources"].items():
        settings = Settings.load(r0.ROOT / resource["env_file"])
        if resource_binding(resource["env_file"], settings) != resource:
            raise ValueError("Configured resource identity changed")
        credential = AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=90)
        class DeadlineCredential:
            def get_token(self, *args, **kwargs):
                if datetime.now(UTC) >= deadline:
                    raise TimeoutError("No grader request may start after its deadline")
                token = credential.get_token(*args, **kwargs)
                if datetime.now(UTC) >= deadline:
                    raise TimeoutError("Authentication exceeded the grader request deadline")
                return token
        with make_client(settings, credential=DeadlineCredential(), timeout=90, max_retries=0) as client:
            for op in [{"id":"validate"}] + reg["samples"]:
                if not r0.enabled():
                    break
                remaining = (deadline - datetime.now(UTC)).total_seconds()
                if remaining <= 0:
                    break
                key = name + "-" + op["id"]
                r0.freeze(out / (key + ".intent.json"), {"at":r0.stamp(),
                    "operation_sha256":r0.canonical_hash(op), "registration_sha256":reg["registration_sha256"]})
                try:
                    remaining = (deadline - datetime.now(UTC)).total_seconds()
                    if remaining <= 0:
                        raise TimeoutError("Grader admission deadline expired before SDK dispatch")
                    api = client.with_options(timeout=min(90,remaining),max_retries=0).fine_tuning.alpha.graders
                    result = (api.validate(grader=reg["grader"]) if op["id"] == "validate" else
                              api.run(grader=reg["grader"],item=op["item"],model_sample=op["model_sample"]))
                    response = result.model_dump(mode="json")
                    row = {"id":key,"response":response,"passed":response_ok(op,response,reg["grader"])}
                except Exception as exc:
                    row = {"id":key,"passed":False,"error_type":type(exc).__name__,
                        "status_code":getattr(exc,"status_code",None)}
                    # Raw service errors remain local, never printed or exported.
                    r0.freeze(out / (key + "-error-raw.json"), {"body":getattr(exc,"body",None),"message":str(exc)})
                row["finished_at"] = r0.stamp()
                r0.freeze(out / (key + ".result.json"),row)
                checks.append({k:v for k,v in row.items() if k != "response"})
                if op["id"] == "validate" and not row["passed"]:
                    break
    verify(out)
    value = {"stage":reg["stage"],"status":"passed" if len(checks) == reg["maximum_requests"] and all(c["passed"] for c in checks) else "incomplete_or_failed",
        "started_at":started.isoformat(),"finished_at":r0.stamp(),"deadline":deadline.isoformat(),
        "registration_sha256":reg["registration_sha256"],"grader_source_sha256":reg["grader_source_sha256"],
        "expected_requests":reg["maximum_requests"],"attempted_requests":len(checks),"checks":checks,
        "request_count_limitation":"Attempted operations include authentication failures; HTTP delivery is not assumed from an intent",
        "training_authorized":False,"model_inference_calls":0,"resource_mutations":0}
    r0.freeze(out / "summary.json",value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("prepare","verify","capture"))
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--execute",action="store_true")
    parser.add_argument("--approve-billable",action="store_true")
    args=parser.parse_args()
    if not r0.enabled():
        raise SystemExit("Coordinator disabled")
    value = capture(args.out,execute=args.execute,approve_billable=args.approve_billable) if args.action == "capture" else globals()[args.action](args.out)
    print(json.dumps({k:value[k] for k in ("stage","status","maximum_requests","attempted_requests") if k in value}))
    if value.get("status") == "incomplete_or_failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
