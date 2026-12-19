"""Freeze and capture full development R0 headroom, with no training or sealed scoring.

Run from the repository root with the local venv. Capture is a durable AgentBus
job and requires --execute --approve-billable. Existing request intents are
never redispatched. A separate HC-2 guard enforces the fixed target deadline.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT))

from jsonschema import Draft202012Validator
from fsi_ft.evaluate import canonical_hash, parse_json_object
from fsi_ft import hillclimb, managed, splits
from fsi_ft.content_safety import summarize as safety_summary
from fsi_ft.gates import require_billable
from fsi_ft.hillclimb_reports import render_hillclimb
from fsi_ft.ledger import ExperimentLedger
from labs.hc4 import template_identity
from labs.round3.score import canon, score_item

PACKS = ("banking77", "a-extract", "b-extract", "a-code", "b-code")
SETTINGS = {"reasoning_effort": "low", "max_tokens": 8192}
FORECAST_MARGIN = 1.25
BASE = "azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7"
TEMPLATE = "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest"
EXPECTED_TEMPLATE_VERSION = "5"
SOURCES = ("labs/hc4/r0.py", "labs/hc4/template_identity.py", "labs/round3/score.py", "labs/lab05/hc2_dry_run.py", "harness/fsi_ft/managed.py",
           "harness/fsi_ft/clients.py", "harness/fsi_ft/content_safety.py", "harness/fsi_ft/evaluate.py",
           "harness/fsi_ft/config.py", "harness/fsi_ft/cleanup.py",
           "harness/fsi_ft/gates.py", "harness/fsi_ft/splits.py", "harness/fsi_ft/hillclimb.py",
           "harness/fsi_ft/ledger.py", "harness/fsi_ft/hillclimb_reports.py")


def enabled(root=ROOT):
    command = Path(os.environ["LOCALAPPDATA"]) / "AgentBus/bin/agentbus.cmd"
    return subprocess.run([str(command), "is-enabled", str(root)], capture_output=True, timeout=30).returncode == 0


def stamp():
    return datetime.now(UTC).isoformat()


def sha(path):
    path = Path(path)
    content = path.read_bytes()
    # Python reads universal newlines; source identity follows HC-3's policy
    # so Git's Windows checkout conversion cannot invalidate a frozen run.
    if path.suffix == ".py":
        content = content.replace(b"\r\n", b"\n")
    return hashlib.sha256(content).hexdigest()


def freeze(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    try:
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        if path.read_bytes() != raw:
            raise ValueError("Frozen file changed: " + path.name) from None


def read_lines(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def contract_path(pack):
    if pack not in PACKS:
        raise ValueError("Unknown pack")
    return ("data/lab00/hillclimb/contract-status.json" if pack == "banking77"
            else f"data/packs/{pack}/hc4/contract.json")


def load_records(pack, *, split="development", root=ROOT):
    """Only optimizer/development; neither this loader nor capture can open final items."""
    if split not in {"development", "optimizer"}:
        raise ValueError("R0 loader accepts development or optimizer only")
    contract = json.loads((root / contract_path(pack)).read_text(encoding="utf-8"))
    entry = contract["splits"][split]
    path = root / entry["path"]
    if sha(path) != entry["sha256"]:
        raise ValueError("Dataset bytes changed")
    data = read_lines(path)
    if len(data) != entry["rows"]:
        raise ValueError("Dataset count changed")
    metadata = read_lines(path.with_name(path.stem + ".meta.jsonl")) if pack != "banking77" else data
    if len(metadata) != len(data):
        raise ValueError("Metadata row count mismatch")
    records = []
    for row, meta in zip(data, metadata, strict=True):
        if pack == "banking77":
            prompt = (root / "data/lab00/prompt.txt").read_text(encoding="utf-8")
            messages = [{"role": "system", "content": prompt}, {"role": "user", "content": row["input"]}]
            gold, subtask = row["gold"], row["gold"]
            schema = {"type": "string", "enum": json.loads((root / "data/lab00/labels.json").read_text(encoding="utf-8"))}
            schema_path = "data/lab00/labels.json"
        else:
            if [m.get("role") for m in row["messages"]] != ["system", "user", "assistant"]:
                raise ValueError("Expected one system, user and gold assistant turn")
            messages = row["messages"][:-1]
            gold = json.loads(row["messages"][-1]["content"])
            if gold != meta["target"] or meta["pack"] != pack:
                raise ValueError("Gold/metadata mismatch")
            subtask = meta["subtask"]
            generation = "round3/"
            schema_path = f"data/schemas/{generation}{pack}.{subtask}.schema.json"
            schema = json.loads((root / schema_path).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        errors = list(Draft202012Validator(schema).iter_errors(gold))
        if errors:
            raise ValueError(f"Gold fails native schema: {pack}/{split}/{len(records)}: {errors[0].message}")
        record = {"case_id": splits.input_identity(row), "source_id": meta.get("id"),
                  "messages": messages, "gold": gold, "subtask": subtask,
                  "schema": schema, "schema_path": schema_path, "schema_sha256": sha(root / schema_path)}
        record["binding_sha256"] = canonical_hash(record)
        records.append(record)
    if len({r["case_id"] for r in records}) != len(records):
        raise ValueError("Duplicate normalized inputs")
    return records


def grade(output, record, pack):
    """Native-schema metrics, retaining every code and transaction assignment."""
    if pack == "banking77":
        pred = output.strip()
        valid = pred in record["schema"]["enum"]
        return {"score": float(pred == record["gold"]), "schema_valid": valid,
                "parsed": bool(pred), "predicted": pred}
    pred = parse_json_object(output)
    valid = pred is not None and not list(Draft202012Validator(record["schema"]).iter_errors(pred))
    detail = score_item(pred, record["gold"])
    if pack.endswith("code"):
        gold_codes = record["gold"]["code"]
        primary_matches = gold_codes == [] or detail["primary_accuracy"] == 1
        correct = detail["code_exact"] == 1 and primary_matches
        if "transaction_codes" in record["gold"]:
            correct = correct and isinstance(pred, dict) and pred.get("transaction_codes") == record["gold"]["transaction_codes"]
        score = float(valid and correct)
    else:
        score = structured_field_f1(pred, record["gold"])
    return {"score": score, "schema_valid": valid, "parsed": pred is not None, "details": detail}


def metric(pack):
    return "structured_field_f1" if pack.endswith("extract") else "exact_code_accuracy" if pack.endswith("code") else "accuracy"


def structured_field_f1(pred, gold):
    """Field F1 with whole repeated rows as atoms; associations cannot migrate between rows."""
    if not isinstance(pred, dict):
        return 0.0

    def atoms(value, path="$"):
        if isinstance(value, dict):
            if not value:
                yield path, "object:{}"
            for key, child in sorted(value.items()):
                yield from atoms(child, path + "." + key)
        elif isinstance(value, list):
            if not value:
                yield path, "list:[]"
            for item in value:
                yield path + "[]", json.dumps(canon(item), sort_keys=True, ensure_ascii=False)
        else:
            yield path, json.dumps(canon(value), ensure_ascii=False)

    predicted, expected = Counter(atoms(pred)), Counter(atoms(gold))
    hits = sum((predicted & expected).values())
    denominator = sum(predicted.values()) + sum(expected.values())
    return 2 * hits / denominator if denominator else 1.0


def profile_groups(records):
    """Prospectively sample up to five cases from every metadata family, independent of answers."""
    groups = {}
    for record in records:
        groups.setdefault(record["subtask"], []).append(record)
    return {name: sorted(items, key=lambda r: canonical_hash(["hc4-profile-v1", r["case_id"]]))[:5]
            for name, items in sorted(groups.items())}


def forecast_profile(observations, capture_seconds, *, workers, pending):
    """Project worker occupancy, without extrapolating a small sample's partial waves."""
    if not observations or len(observations) != len(capture_seconds):
        raise ValueError("A throughput profile needs one capture duration per observation")
    if type(workers) is not int or workers < 1 or type(pending) is not int or pending < 0:
        raise ValueError("Throughput workers and pending observations must be valid counts")
    latencies = [row.get("latency_seconds") for row in observations]
    if any(type(value) not in (int, float) or not math.isfinite(value) or value < 0
           for value in [*latencies, *capture_seconds]):
        raise ValueError("Throughput profiling requires finite, nonnegative measured timings")
    model_seconds = math.fsum(latencies)
    # Model latency excludes Content Safety, grading and file persistence. Time
    # the whole capture to retain that work, without counting idle worker slots.
    overhead_seconds = math.fsum(max(0.0, total - latency)
                                for total, latency in zip(capture_seconds, latencies, strict=True))
    scale = pending / len(observations) / workers
    model_forecast, overhead_forecast = model_seconds * scale, overhead_seconds * scale
    return {"sample_count": len(observations), "pending_observations": pending,
            "observed_model_seconds": model_seconds, "observed_overhead_seconds": overhead_seconds,
            "model_forecast_seconds": model_forecast, "overhead_forecast_seconds": overhead_forecast,
            "forecast_seconds": model_forecast + overhead_forecast}


def validate_template_observation(observation):
    template_identity.validate_observation(observation)
    if (observation["template_uri"] != TEMPLATE
            or observation["resolved_version"] != EXPECTED_TEMPLATE_VERSION):
        raise ValueError("Template observation does not match the prospective HC-4 identity")
    return observation


def bound_template_observation(out, reg, *, required=False):
    spec = reg.get("template_identity")
    if (not isinstance(spec, dict) or spec.get("template_uri") != TEMPLATE
            or spec.get("expected_version") != EXPECTED_TEMPLATE_VERSION
            or spec.get("server_enforced_pin") is not False
            or spec.get("limitation") != template_identity.LIMITATION):
        raise ValueError("Registration lacks the expected template identity contract")
    if spec.get("observation_file") is None:
        if spec.get("observation_sha256") is not None or spec.get("properties_sha256") is not None:
            raise ValueError("Template identity registration is incomplete")
        if required:
            raise ValueError("Capture requires a frozen successful template observation before cloud configuration")
        return None
    if spec["observation_file"] != "template-observation.json":
        raise ValueError("Unexpected template observation path")
    path = Path(out) / spec["observation_file"]
    if sha(path) != spec.get("observation_sha256"):
        raise ValueError("Frozen template observation changed")
    observation = validate_template_observation(json.loads(path.read_text(encoding="utf-8")))
    if observation["properties_sha256"] != spec.get("properties_sha256"):
        raise ValueError("Registered template properties hash changed")
    return observation


def bound_create_request(out, reg, plan):
    spec = reg.get("create_request")
    if not isinstance(spec, dict) or spec.get("file") != "target-create-request.json":
        raise ValueError("Registration lacks the exact prospective create request")
    path = Path(out) / spec["file"]
    if sha(path) != spec.get("file_sha256"):
        raise ValueError("Frozen create request bytes changed")
    body = json.loads(path.read_text(encoding="utf-8"))
    if body != plan.target_body() or canonical_hash(body) != spec.get("body_sha256"):
        raise ValueError("Actual create request differs from its prospective registration")
    return body


def prepare(out, *, root=ROOT, target="fsi-hc4-r0-90b", template_observation=None):
    out = Path(out).resolve()
    if not out.is_relative_to(root.resolve()):
        raise ValueError("Evidence must stay in the repository")
    if target == "fsi-hc4-r0-90a":
        raise ValueError("The numeric-template attempt name cannot be reused; select a unique successor")
    plan = managed.ServingPlan.from_dict({"target": target, "base_model": BASE, "template": TEMPLATE,
        "adapters": [], "owner_task": "T90", "lifetime_minutes": 240, "max_usd": 64,
        "usd_per_gpu_hour": 7.91, "reasoning": {target: "low"}})
    observation = None
    if template_observation is not None:
        observation = (json.loads(Path(template_observation).read_text(encoding="utf-8"))
                       if isinstance(template_observation, (str, Path)) else template_observation)
        validate_template_observation(observation)
    allpacks = {}
    for pack in PACKS:
        path = contract_path(pack)
        contract = json.loads((root / path).read_text(encoding="utf-8"))
        checked = splits.verify_contract(contract, root=root, required_splits=("development", "optimizer"))
        records = load_records(pack, root=root)
        # Check optimizer native schemas before any paid operation too.
        optimizer = load_records(pack, split="optimizer", root=root)
        flags = splits._metadata_declares_flags(contract, root)
        policy = {"metric": metric(pack), "minimum_gain": 0, "pass_threshold": 1, "agent": False,
                  "quality_target": 1, "seed": 42, "n_resamples": 10000,
                  "sla": {"max_cost_per_accepted_usd": 1.0, "max_latency_p95_seconds": 60},
                  "escalation_flags": {"applicable": flags, "reason": "Bound native metadata declares flags" if flags else "No escalation flag labels in bound development metadata"}}
        frozen = splits.freeze_evaluation_policy(contract, root=root, output=out / pack, policy=policy)
        allpacks[pack] = {"contract": path, "contract_file_sha256": sha(root / path),
                          "contract_sha256": checked["contract_sha256"], "policy_sha256": frozen["policy_sha256"],
                          "records_sha256": canonical_hash(records), "optimizer_records_sha256": canonical_hash(optimizer),
                          "prompt_hash": canonical_hash(sorted({m["content"] for r in records for m in r["messages"] if m["role"] == "system"})),
                          "n": len(records), "repeats": 3 if pack.endswith("code") else 2,
                          "schemas": {r["schema_path"]: r["schema_sha256"] for r in records + optimizer}}
    freeze(out / "serving-plan.json", plan.to_dict())
    freeze(out / "target-create-request.json", plan.target_body())
    if observation is not None:
        freeze(out / "template-observation.json", observation)
    registration = {"task": "T90", "stage": "calibration-R0-development-only", "schema_version": 1,
                    "plan_sha256": sha(out / "serving-plan.json"), "packs": allpacks,
                    "create_request": {"file": "target-create-request.json",
                        "file_sha256": sha(out / "target-create-request.json"),
                        "body_sha256": canonical_hash(plan.target_body()),
                        "hash_policy": "canonical JSON request body; file SHA binds retained exact bytes"},
                    "template_identity": {"template_uri": TEMPLATE, "expected_version": EXPECTED_TEMPLATE_VERSION,
                        "observation_file": "template-observation.json" if observation is not None else None,
                        "observation_sha256": sha(out / "template-observation.json") if observation is not None else None,
                        "properties_sha256": observation["properties_sha256"] if observation is not None else None,
                        "server_enforced_pin": False, "limitation": template_identity.LIMITATION},
                    "request_settings": SETTINGS, "workers": 4, "sdk_retries": 0,
                    "timeout_seconds": 120, "source_sha256": {p: sha(root / p) for p in SOURCES},
                    "source_hash_policy": "Python source normalizes CRLF to LF; every other artifact hashes exact bytes",
                    "final": "not accessed for scoring; Banking77 has no sealed split",
                    "comparators": "not part of this base-only capture; pending separately"}
    freeze(out / "registration.json", registration)
    return registration


def verify(out, *, root=ROOT):
    reg = json.loads((out / "registration.json").read_text(encoding="utf-8"))
    if reg["task"] != "T90" or reg["request_settings"] != SETTINGS or set(reg["packs"]) != set(PACKS):
        raise ValueError("Unexpected registration")
    if set(reg["source_sha256"]) != set(SOURCES):
        raise ValueError("Registered source coverage changed")
    for relative, digest in reg["source_sha256"].items():
        if sha(root / relative) != digest:
            raise ValueError("Registered source changed: " + relative)
    if sha(out / "serving-plan.json") != reg["plan_sha256"]:
        raise ValueError("Serving plan changed")
    plan = managed.ServingPlan.load(out / "serving-plan.json")
    if plan.template != TEMPLATE or plan.base_model != BASE or plan.target == "fsi-hc4-r0-90a":
        raise ValueError("Serving plan does not use the supported-label successor identity")
    bound_create_request(out, reg, plan)
    bound_template_observation(out, reg)
    for pack, spec in reg["packs"].items():
        if sha(root / spec["contract"]) != spec["contract_file_sha256"]:
            raise ValueError("Contract changed")
        splits.verify_evaluation_policy(out / pack / "evaluation-policy.json", root / spec["contract"], root=root)
        if canonical_hash(load_records(pack, root=root)) != spec["records_sha256"]:
            raise ValueError("Record binding changed")
        for relative, digest in spec["schemas"].items():
            if sha(root / relative) != digest:
                raise ValueError("Schema changed")
    return reg


def capture_one(record, pack, repeat, folder, call, safety, *, settings=SETTINGS, model, sanitize=lambda x: x):
    """Intent before network. A missing result after intent is an unresolved zero, never a second call."""
    if canonical_hash({k: v for k, v in record.items() if k != "binding_sha256"}) != record.get("binding_sha256"):
        raise ValueError("Record binding changed")
    folder.mkdir(parents=True, exist_ok=True)
    key = f"{record['case_id']}-{repeat}"
    intent_path, result_path = folder / (key + ".intent.json"), folder / (key + ".json")
    binding = {"case_id": record["case_id"], "repeat_id": str(repeat), "record_sha256": record["binding_sha256"],
               "model_requested": model, "settings": settings}
    if result_path.exists():
        row = json.loads(result_path.read_text(encoding="utf-8"))
        if any(row.get(k) != v for k, v in binding.items()):
            raise ValueError("Stored observation identity changed")
        if row.get("row_sha256") != canonical_hash({k: v for k, v in row.items() if k != "row_sha256"}):
            raise ValueError("Stored observation evidence changed")
        if row.get("error") is None and any(row.get(k) != v for k, v in grade(row["output"], record, pack).items()):
            raise ValueError("Stored observation score disagrees with retained output")
        return row
    if intent_path.exists():
        old = json.loads(intent_path.read_text(encoding="utf-8"))
        if old.get("binding") != binding:
            raise ValueError("Existing intent identity changed")
        row = {**binding, "score": 0.0, "schema_valid": False, "parsed": False,
               "error": "interrupted_after_intent; response unknown; never redispatched", "output": None,
               "latency_seconds": None, "prompt_tokens": None, "completion_tokens": None, "total_tokens": None}
        row["row_sha256"] = canonical_hash(row)
        freeze(result_path, row)
        return row
    freeze(intent_path, {"binding": binding, "at": stamp()})
    row = {**binding, "started_at": stamp(), "input_safety": safety.check_input(record["messages"])}
    start = time.perf_counter()
    try:
        answer = call(model, record["messages"], **settings)
        row.update(output=answer.output, **grade(answer.output, record, pack), error=None,
                   latency_seconds=answer.latency_seconds, prompt_tokens=answer.prompt_tokens,
                   completion_tokens=answer.completion_tokens, total_tokens=answer.total_tokens,
                   response_diagnostics=answer.response_diagnostics, request_id=answer.request_id,
                   output_safety=safety.check_output(answer.output))
    except Exception as exc:
        # Never store arbitrary exception text which might include tokens or routing details.
        row.update(output=None, score=0.0, schema_valid=False, parsed=False, error=type(exc).__name__,
                   latency_seconds=time.perf_counter() - start, prompt_tokens=None,
                   completion_tokens=None, total_tokens=None)
    row["finished_at"] = stamp()
    row = sanitize(row)
    row["row_sha256"] = canonical_hash(row)
    freeze(result_path, row)
    return row


def record_baseline(out, pack, rows, reg, *, root=ROOT):
    spec = reg["packs"][pack]
    if len(rows) != spec["n"] * spec["repeats"] or len({(r["case_id"], r["repeat_id"]) for r in rows}) != len(rows):
        raise ValueError("Incomplete or duplicate baseline observations")
    contract = json.loads((root / spec["contract"]).read_text(encoding="utf-8"))
    package = {"model": "gpt-oss-120b", "version": "7", "prompt_hash": spec["prompt_hash"],
               "reasoning_setting": "low", "adapter_id": None, "job_id": None,
               "hyperparameters": SETTINGS, "grader_version": reg["source_sha256"]["labs/hc4/r0.py"]}
    arm = {"package": package, "metric": metric(pack), "split": "development",
           "split_sha256": contract["splits"]["development"]["sha256"],
           "observations": [{k: r[k] for k in ("case_id", "repeat_id", "score")} for r in rows]}
    report = {"n_cases": spec["n"], "observations": len(rows), "repeats": spec["repeats"],
              "metric": metric(pack), "mean": sum(r["score"] for r in rows) / len(rows),
              "errors": sum(r["error"] is not None for r in rows),
              "truncated": sum((r.get("response_diagnostics") or {}).get("finish_reason") == "length" for r in rows),
              "non_stop_answers": sum((r.get("response_diagnostics") or {}).get("finish_reason") != "stop" for r in rows),
              "empty_answers": sum(r.get("error") is None and not (r.get("output") or "").strip() for r in rows),
              "schema_validity": sum(r["schema_valid"] for r in rows) / len(rows),
              "content_safety": safety_summary(rows), "scope": "development headroom only; G2-G6 unmeasured"}
    if report["errors"] or report["non_stop_answers"] or report["empty_answers"]:
        report["admission"] = "blocked: request errors, incomplete finish reasons or empty answers cannot establish model headroom"
        freeze(out / pack / "r0-summary.json", report)
        return report
    ledger = ExperimentLedger(out / pack)
    for rft in ([False, True] if pack.endswith("code") else [False]):
        attempt_id = "calibration-R0-rft-headroom" if rft else "calibration-R0-sft-headroom"
        if not any(e.get("attempt_id") == attempt_id for e in ledger.read()):
            hillclimb.evaluate_baseline({"attempt_id": attempt_id, "split_contract": contract,
                "evaluation_policy": str(out / pack / "evaluation-policy.json"), "incumbent": arm, "rft": rft},
                out / pack, root=root)
    freeze(out / pack / "r0-summary.json", report)
    render_hillclimb(ledger.attempts(), out / pack)
    return report


def observe_template(settings, credential, *, expected_sha256, on_registry_response=None):
    """Read the exact registry label with the same scoped ARM credential as serving."""
    import httpx
    token = None

    def get(url):
        nonlocal token
        if token is None:
            token = credential.get_token("https://management.azure.com/.default").token
        response = httpx.get(url, headers={"Authorization": "Bearer " + token}, timeout=60, follow_redirects=False)
        try:
            body = response.json()
        except ValueError:
            body = response.text
        if "/deploymenttemplates/" in url and on_registry_response is not None:
            # Keep complete registry data only in the caller's ignored output.
            # Never persist authorization headers, tokens or the discovery URL.
            on_registry_response({"checked_at": stamp(), "status": response.status_code, "body": body})
        return response.status_code, body

    return template_identity.resolve_label(get, location=settings.location, template_uri=TEMPLATE,
        expected_version=EXPECTED_TEMPLATE_VERSION, expected_sha256=expected_sha256)


def capture_template_observation(out, stage, observer, settings, credential, frozen):
    """Persist safe evidence on success and failure; retain no transport error text."""
    path = out / f"template-{stage}.json"
    raw_path = out / f"template-{stage}-raw.json"
    try:
        current = observer(settings, credential, expected_sha256=frozen["properties_sha256"],
                           on_registry_response=lambda raw: freeze(raw_path, raw))
        validate_template_observation(current)
        if not raw_path.exists():
            raise ValueError("A successful template observation must retain its raw registry response")
        # This validates freshness and stable identity against the prospective
        # registry observation. It does not claim an observed target here.
        template_identity.compare(frozen, current, served_template=TEMPLATE)
    except template_identity.TemplateIdentityError as exc:
        freeze(path, exc.receipt)
        raise
    except Exception:
        freeze(path, {"status": "unverified", "error_code": "template_observation_invalid",
                      "stage": stage, "server_enforced_pin": False})
        raise RuntimeError("Template identity observation failed; see safe receipt") from None
    freeze(path, current)
    freeze(out / f"template-{stage}-evidence.json", {"observation_sha256": sha(path),
        "raw_registry_sha256": sha(raw_path), "properties_sha256": current["properties_sha256"]})
    return current


def capture(out, *, root=ROOT, execute=False, approve_billable=False, template_observer=None):
    require_billable(execute=execute, approve_billable=approve_billable)
    if not out.resolve().is_relative_to((root / "outputs").resolve()):
        raise ValueError("Capture raw answers under git-ignored outputs; export only after confidentiality review")
    reg = verify(out, root=root)
    # One process owns a live capture. This milestone intentionally has no
    # process-resume route; capture_one replay is for offline reconciliation.
    # An interrupted run keeps its claims and rows and needs an explicit new
    # prospective operation after cleanup, never automatic redispatch.
    with (out / "capture-claim.json").open("x", encoding="utf-8") as stream:
        json.dump({"at": stamp(), "registration_sha256": sha(out / "registration.json")}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    if (out / "lifecycle.json").exists() or any(out.glob("*/captures/*.intent.json")):
        raise ValueError("Capture is fresh-run-only; reconcile the existing operation before any successor")
    frozen_template = bound_template_observation(out, reg, required=True)
    from azure.identity import get_bearer_token_provider
    from fsi_ft.clients import chat, make_client
    from fsi_ft.config import Settings
    from fsi_ft.content_safety import ContentSafety
    settings = Settings.load(root / ".env")
    credential = managed._credential(settings)
    plan = managed.ServingPlan.load(out / "serving-plan.json")
    serving = managed.ManagedServing(managed.make_backend(settings, credential, "sdk"), plan, settings,
        out / "lifecycle.json", registry=root / "evidence/RESOURCES.md", execute=execute, approve_billable=approve_billable)
    client = make_client(settings, timeout=reg["timeout_seconds"], max_retries=0, credential=credential)
    safety = ContentSafety(settings.openai_endpoint,
        get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default"))
    call = lambda model, messages, **kw: chat(settings, model, messages, client=client, **kw)
    try:
        observer = template_observer or observe_template
        before = capture_template_observation(out, "preflight", observer, settings, credential, frozen_template)
        bound_create_request(out, reg, plan)
        serving.create_target()
        target = serving.wait_target()
        freeze(out / "target-ready-raw.json", target)
        after = capture_template_observation(out, "postflight", observer, settings, credential, frozen_template)
        try:
            comparison = template_identity.compare(before, after,
                served_template=(target.get("properties") or {}).get("deploymentTemplate"))
        except (ValueError, TypeError, AttributeError):
            freeze(out / "template-postflight-comparison.json", {"status": "unverified",
                "error_code": "target_template_or_observation_mismatch", "server_enforced_pin": False})
            raise RuntimeError("Target template identity check failed; see safe receipt") from None
        freeze(out / "template-postflight-comparison.json", comparison)
        score_deadline = datetime.fromisoformat(serving.receipt["delete_by"]) - timedelta(minutes=20)

        def one(record, pack, repeat):
            serving.check_deadline()
            if datetime.now(UTC) >= score_deadline:
                raise RuntimeError("Fixed scoring window ended; reserving time for cleanup")
            return capture_one(record, pack, repeat, out / pack / "captures", call, safety, model=plan.target)

        # Stratified repeat-1 observations are retained in the full run. Each
        # family's own measured time weights only that family's remaining work.
        profiles = {}
        for pack in PACKS:
            records = load_records(pack, root=root)
            family_counts = Counter(r["subtask"] for r in records)
            families = {}
            for subtask, cases in profile_groups(records).items():
                def profile_one(record):
                    case_started = time.perf_counter()
                    row = one(record, pack, 1)
                    return row, time.perf_counter() - case_started

                started = time.perf_counter()
                with ThreadPoolExecutor(max_workers=reg["workers"]) as pool:
                    measured = list(pool.map(profile_one, cases))
                elapsed = time.perf_counter() - started
                pending = family_counts[subtask] * reg["packs"][pack]["repeats"] - len(cases)
                families[subtask] = {"case_ids": [r["case_id"] for r in cases], "elapsed_seconds": elapsed,
                    **forecast_profile([row for row, _ in measured], [duration for _, duration in measured],
                                       workers=reg["workers"], pending=pending)}
            profiles[pack] = {"families": families,
                              "forecast_seconds": sum(p["forecast_seconds"] for p in families.values())}
        remaining_seconds = (score_deadline - datetime.now(UTC)).total_seconds()
        forecast_seconds = sum(p["forecast_seconds"] for p in profiles.values())
        required_seconds = forecast_seconds * FORECAST_MARGIN
        freeze(out / "throughput-plan.json", {"profiles": profiles, "workers": reg["workers"],
            "forecast_seconds": forecast_seconds, "remaining_seconds": remaining_seconds,
            "forecast_with_margin_seconds": required_seconds, "margin_multiplier": FORECAST_MARGIN,
            "fits_with_25_percent_margin": required_seconds <= remaining_seconds,
            "forecast_method": "Mean model latency plus measured capture overhead, divided by workers, times pending observations",
            "margin_purpose": "25% reserve for scheduling, partial final waves and timing variation; cleanup has a separate 20-minute reserve",
            "limitation": "Up to 5 deterministic cases per metadata family; timing varies with output length and cache state"})
        if required_seconds > remaining_seconds:
            raise RuntimeError("Measured throughput does not fit fixed lifetime; preserve profiles and re-scope")
        for pack in PACKS:
            records = load_records(pack, root=root)
            rows = []
            for repeat in range(1, reg["packs"][pack]["repeats"] + 1):
                if not enabled(root):
                    raise RuntimeError("AgentBus disabled")
                with ThreadPoolExecutor(max_workers=reg["workers"]) as pool:
                    rows.extend(pool.map(lambda r: one(r, pack, repeat), records))
                print(json.dumps({"pack": pack, "repeat": repeat, "rows": len(rows)}), flush=True)
            print(json.dumps({"pack": pack, "summary": record_baseline(out, pack, rows, reg, root=root)}), flush=True)
        verify(out, root=root)
    finally:
        client.close()
        from labs.lab05.hc2_dry_run import teardown
        clean = teardown(serving)
        managed.write_serving_md(out / "serving.md", plan, serving.receipt)
        if not clean:
            raise RuntimeError("Target cleanup requires reconciliation; see lifecycle receipt")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("prepare", "verify", "capture"))
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/hc4/calibration-90b")
    parser.add_argument("--target", default="fsi-hc4-r0-90b")
    parser.add_argument("--template-observation", type=Path,
                        help="Sanitized successful exact-label observation; required before a live capture")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args()
    if not enabled():
        raise SystemExit("AgentBus disabled; no operation started")
    out = args.out.resolve()
    if args.action == "capture":
        capture(out, execute=args.execute, approve_billable=args.approve_billable)
    else:
        result = (prepare(out, target=args.target, template_observation=args.template_observation)
                  if args.action == "prepare" else verify(out))
        print(json.dumps({"status": "verified", "packs": {p: {"n": s["n"], "repeats": s["repeats"]}
            for p, s in result["packs"].items()}}, indent=2))


if __name__ == "__main__":
    main()
