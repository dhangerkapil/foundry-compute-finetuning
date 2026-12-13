"""Freeze validation-only gates before a separate held-out capture integration.

CLI: ``schema`` prints the explicit JSON input schema. ``build --spec PATH``
audits without writing. ``write --spec PATH --output PATH`` publishes once.
``check --freeze PATH`` replays the full audit and rejects any changed source.

Every role supplies a completed two-sample validation capture, an offline
response archive, expected identity/options, and immutable deployment/model
receipts. An archive is {schema_version: 1, capture_contract_sha256: HASH,
envelopes: [the exact cached envelope objects]}; no requests are made here.

Serverless deployment receipts use the existing public shape
{account_sha256, name, deployment: <ARM resource>}. Comparator model receipts
use that same ARM shape; tuned model receipts are successful training-status
objects, with a separate training-admission reference. Managed receipts use
the existing bounded lifecycle shape, snapshotted while ready. All calibration
receipts must be immutable copies, never a live watcher's updating state.

This module never loads test, realistic or sealed items. Version1 pins one
Managed Compute calibration incarnation across packs. Version2 admits separate
per-pack calibration incarnations only through the reviewed Q38 slot plan,
which pins the same weights/template and separate original bounded lifetimes.
Neither version creates resources or authorizes inference by itself.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re

from jsonschema import Draft202012Validator

from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, infer, model_identity, select

ROOT = Path(__file__).resolve().parents[2]
ROLES = ("base20b", "round1", "round2", "oss120b", "frontier")
TWENTY_B = ("base20b", "round1", "round2")
HEX = {"type": "string", "pattern": "^[0-9a-f]{64}$"}
REF = {"type": "object", "required": ["path", "sha256"], "additionalProperties": False,
       "properties": {"path": {"type": "string", "minLength": 1}, "sha256": HEX}}
MODEL = {"type": "object", "required": ["name"], "additionalProperties": False,
         "properties": {key: {"type": "string", "minLength": 1} for key in ("name", "format", "version", "asset_id")}}
IDENTITY = {"type": "object", "required": ["deployment", "model", "created_at", "sku", "account_sha256", "endpoint_sha256", "tenant_sha256"],
    "additionalProperties": False, "properties": {
        "deployment": {"type": "string", "pattern": "^[A-Za-z0-9_.()-]+$"}, "model": MODEL,
        "created_at": {"type": "string"}, "account_sha256": HEX, "endpoint_sha256": HEX, "tenant_sha256": HEX,
        "sku": {"type": "object", "required": ["name", "capacity"], "additionalProperties": False,
                "properties": {"name": {"type": "string"}, "capacity": {"type": "integer", "minimum": 1}}},
        "rate_limits": {"type": "array", "items": {"type": "object", "required": ["key", "count", "renewalPeriod"],
            "additionalProperties": False, "properties": {"key": {"enum": ["request", "token"]},
                "count": {"type": "number", "exclusiveMinimum": 0}, "renewalPeriod": {"type": "number", "exclusiveMinimum": 0}}}},
        "managed_compute": {"type": "object", "required": ["create_requested_at", "accepted_at", "delete_by", "deployment_created_at", "request_sha256"],
            "additionalProperties": False, "properties": {"request_sha256": HEX,
                **{k: {"type": "string"} for k in ("create_requested_at", "accepted_at", "delete_by", "deployment_created_at")}}}}}
OPTIONS = {"type": "object", "required": ["temperature", "max_completion_tokens"], "additionalProperties": False,
           "properties": {"temperature": {"const": 1}, "max_completion_tokens": {"type": "integer", "minimum": 1, "maximum": 32768},
                          "reasoning_effort": {"enum": ["low", "medium", "high"]}}}
ROLE = {"type": "object", "additionalProperties": False,
        "required": ["capture", "response_archive", "identity", "request_options", "deployment_receipt", "model_receipt"],
        "properties": {"capture": REF, "response_archive": REF, "identity": IDENTITY, "request_options": OPTIONS,
                       "deployment_receipt": REF, "model_receipt": REF, "training_admission": REF}}
SPEC_SCHEMA = {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object",
    "required": ["schema_version", "task", "recipe", "selection", "environment", "packs"], "additionalProperties": False,
    "properties": {"schema_version": {"const": 1}, "task": {"const": "T78"}, "recipe": REF, "selection": REF,
        "environment": {"type": "object", "required": ["account_sha256", "endpoint_sha256", "tenant_sha256"],
                        "additionalProperties": False, "properties": {k: HEX for k in ("account_sha256", "endpoint_sha256", "tenant_sha256")}},
        "packs": {"type": "object", "required": sorted(evaluate.PACKS), "additionalProperties": False,
            "properties": {pack: {"type": "object", "required": list(ROLES), "additionalProperties": False,
                "properties": {role: ROLE for role in ROLES}} for pack in sorted(evaluate.PACKS)}}}}

SPEC_SCHEMA_V2 = deepcopy(SPEC_SCHEMA)
SPEC_SCHEMA_V2["required"].append("managed_slots")
SPEC_SCHEMA_V2["properties"]["schema_version"] = {"const": 2}
SPEC_SCHEMA_V2["properties"]["managed_slots"] = REF


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timestamp(value):
    require(isinstance(value, str), "Timestamp must be a timezone-aware string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "Timestamp is missing its timezone")
    return parsed


def read_json(content):
    def invalid_constant(value):
        raise ValueError("Nonfinite JSON numbers are not valid frozen evidence: " + value)
    return json.loads(content, parse_constant=invalid_constant)


def source_hashes():
    return {name: infer.source_hash(Path(module.__file__)) for name, module in
            (("infer", infer), ("evaluate", evaluate), ("select", select), ("model_identity", model_identity))} | {"freeze_eval": infer.source_hash(Path(__file__))}


class Sources:
    """Read only pinned repository evidence. No network, path escape or held-out input."""
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.files, self.cache = {}, {}

    def path(self, relative):
        require(isinstance(relative, str) and "\\" not in relative and ":" not in relative,
                "Use a repository-relative POSIX evidence path")
        parts = PurePosixPath(relative).parts
        require(parts and not PurePosixPath(relative).is_absolute() and not any(p in (".", "..") for p in parts), "Unsafe evidence path")
        require(parts[0] in ("evidence", "outputs") and relative.endswith(".json")
                and not any("sealed" in p.lower() or "realistic" in p.lower() or p.lower() in ("test", "tests") for p in parts),
                "Freeze accepts JSON validation/receipt evidence only; no held-out paths")
        result = (self.root / relative).resolve()
        require(result.is_relative_to(self.root), "Evidence path escapes the repository")
        return result

    def read(self, reference):
        Draft202012Validator(REF).validate(reference)
        relative, expected = reference["path"], reference["sha256"]
        if relative in self.cache:
            require(self.files[relative] == expected, "One source path has conflicting hashes")
            return self.cache[relative]
        content = self.path(relative).read_bytes()
        require(hashlib.sha256(content).hexdigest() == expected, "Pinned source changed: " + relative)
        result = read_json(content)
        self.files[relative], self.cache[relative] = expected, result
        return result


def _projection(arm):
    model = arm.get("properties", {}).get("model", {})
    require(isinstance(model, dict), "Serverless receipt omits its exact model")
    return {"deployment": arm.get("name"), "model": {k: model[k] for k in ("name", "format", "version") if k in model},
            "created_at": arm.get("systemData", {}).get("createdAt"),
            "sku": {k: arm.get("sku", {}).get(k) for k in ("name", "capacity")},
            "rate_limits": [{k: row[k] for k in ("key", "renewalPeriod", "count") if k in row}
                            for row in arm.get("properties", {}).get("rateLimits", [])]}


def serverless(receipt, identity):
    arm = receipt.get("deployment", {})
    require(receipt.get("account_sha256") == identity["account_sha256"]
            and receipt.get("name") == identity["deployment"]
            and arm.get("properties", {}).get("provisioningState") == "Succeeded",
            "Serverless receipt account, deployment or ready state differs")
    require(identity.get("sku", {}).get("name") in {"GlobalStandard", "DataZoneStandard", "Developer"}
            and "managed_compute" not in identity, "Serverless role has a different serving route")
    projected = _projection(arm)
    require(all(identity.get(k) == v for k, v in projected.items()), "Serverless model, SKU, quota or incarnation differs")
    timestamp(identity["created_at"])
    return arm


def managed(receipt, identity):
    require(receipt.get("name") == identity["deployment"] and receipt.get("account_sha256") == identity["account_sha256"]
            and receipt.get("status") == "ready", "Managed calibration receipt is not the exact ready deployment")
    request, arm = receipt.get("request", {}), receipt.get("deployment", {})
    props = request.get("properties", {})
    asset = props.get("model")
    require(isinstance(asset, str) and re.fullmatch(r"azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/[A-Za-z0-9_.-]+", asset),
            "Managed baseline is not the pinned untuned gpt-oss-20b asset")
    model = {"name": "gpt-oss-20b", "version": asset.rsplit("/", 1)[1], "asset_id": asset}
    require(identity["model"] == model and receipt.get("model_asset_version") == model["version"]
            and arm.get("name") == identity["deployment"] and arm.get("sku") == request.get("sku") == identity["sku"]
            and identity["sku"]["name"] == "GlobalManagedCompute"
            and arm.get("properties", {}).get("provisioningState") == "Succeeded"
            and all(arm.get("properties", {}).get(k) == props.get(k) for k in ("model", "deploymentTemplate", "acceleratorType")),
            "Managed asset, template, SKU or ready state differs")
    lifecycle = {k: receipt[k] for k in ("create_requested_at", "accepted_at", "delete_by")}
    lifecycle["request_sha256"] = canonical_hash(request)
    lifecycle["deployment_created_at"] = arm.get("systemData", {}).get("createdAt")
    actual_created = timestamp(lifecycle["deployment_created_at"])
    require(identity.get("managed_compute") == lifecycle and identity["created_at"] == receipt.get("created_at"),
            "Managed calibration incarnation or original deadline differs")
    created, requested, accepted, expires = [timestamp(v) for v in
        (receipt["created_at"], receipt["create_requested_at"], receipt["accepted_at"], receipt["delete_by"])]
    lifetime = receipt.get("lifetime_seconds")
    require(type(lifetime) in (int, float) and math.isfinite(lifetime) and 0 < lifetime <= 7200
            and created <= requested <= accepted < expires and requested <= actual_created < expires
            and (expires - created).total_seconds() == lifetime,
            "Managed receipt exceeds the current separately bounded two-hour lifecycle")
    require(isinstance(props.get("deploymentTemplate"), str) and props["deploymentTemplate"].startswith(
        "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/"),
        "Managed baseline template differs")
    return {"asset_id": asset, "lifecycle": lifecycle, "lifetime_seconds": lifetime,
            "weight_lineage_equivalence": receipt.get("weight_lineage_equivalence", "UNVERIFIED"),
            "capture_requirement": "Same pinned incarnation, within this original deadline, under an independently verified live lifecycle and allowance. No implicit renewal or substitute model."}


def training(sources, role, pack, item, recipe_ref, selection, environment):
    require("training_admission" in item, "Tuned role needs an exact training admission")
    admission, status = sources.read(item["training_admission"]), sources.read(item["model_receipt"])
    require(admission.get("pack") == pack and admission.get("account_sha256") == environment["account_sha256"]
            and status.get("status") == "succeeded" and status.get("id") == admission.get("response", {}).get("id")
            and status.get("training_file") == admission.get("training_file")
            and status.get("validation_file") == admission.get("validation_file")
            and status.get("fine_tuned_model") == item["identity"]["model"]["name"],
            "Tuned model does not match its successful exact admission and files")
    require(re.fullmatch(r"gpt-oss-20b-\d+\.ft-[A-Za-z0-9_.-]+", status["fine_tuned_model"])
            and model_identity.training_model_matches("gpt-oss-20b", admission.get("response", {}).get("model"), status.get("model")),
            "Tuned artifact base model differs from the exact admitted service resolution")
    if role == "round2":
        chosen = selection["tracks"][pack[0]]
        wanted = {"n_epochs": chosen["epochs"], "learning_rate_multiplier": chosen["learning_rate_multiplier"]}
        require(admission.get("recipe_sha256") == recipe_ref["sha256"] and admission.get("hyperparameters") == wanted
                and admission.get("candidate_id") == f"{pack}-e{chosen['epochs']}-lr03"
                and all(status.get("hyperparameters", {}).get(k) == v for k, v in wanted.items()),
                "Round2 artifact differs from the reproducible selected recipe")
        if pack in ("a-extract", "b-code"):
            require(status["id"] == chosen["job_id"], "Pilot artifact is not the selected job")
    else:
        folder = f"evidence/{'lab01' if pack.endswith('extract') else 'lab02'}/track{pack[0].upper()}"
        require(item["training_admission"]["path"] == folder + "/training-submit.json"
                and item["model_receipt"]["path"] == folder + "/training-status.json"
                and admission.get("requested_hyperparameters") == {"n_epochs": 1}
                and status.get("hyperparameters", {}).get("n_epochs") == 1,
                "Round1 role must retain the original one-epoch artifact receipts")
    return {"job_id": status["id"], "model": status["fine_tuned_model"],
            "training_file": status["training_file"], "validation_file": status["validation_file"]}


def capture(sources, pack, role, item, records, implementations):
    prefix = f"evidence/round2/{pack}/validation/"
    require(item["capture"]["path"].startswith(prefix), "Capture must be this pack's validation evidence")
    require(item["response_archive"]["path"].startswith(f"outputs/round2/{pack}/validation/"),
            "Response archive must be this pack's validation cache")
    value, archive = sources.read(item["capture"]), sources.read(item["response_archive"])
    contract = value.get("contract", {})
    require(value.get("complete") is True and value.get("selection_eligible") is True
            and contract.get("pack") == pack and contract.get("split") == "val" and contract.get("variant") == "round2"
            and contract.get("n") == 200 and contract.get("limit") is None and contract.get("samples_per_item") == 2
            and contract.get("sdk_max_retries") == 0 and contract.get("identity") == item["identity"]
            and contract.get("options") == item["request_options"]
            and contract.get("records_sha256") == canonical_hash(records)
            and contract.get("source_sha256") == records[0]["source_sha256"]
            and value.get("contract_sha256") == canonical_hash(contract)
            and value.get("rows_sha256") == canonical_hash(value.get("rows")),
            "Calibration capture is incomplete or differs from the frozen record/request/model contract")
    require(all(contract.get("implementation_sha256", {}).get(k) == implementations[k] for k in ("infer", "evaluate")),
            "Calibration must use the reviewed current capture and scorer sources")
    original = {row["id"]: row for row in value["rows"]}
    require(len(value["rows"]) == len(original) == 200 and set(original) == {r["id"] for r in records},
            "Calibration coverage is not exactly 200 unique validation identities")
    require(archive.get("schema_version") == 1 and archive.get("capture_contract_sha256") == canonical_hash(contract)
            and isinstance(archive.get("envelopes"), list) and len(archive["envelopes"]) == 400,
            "Response archive must contain the 400 original calibration envelopes")
    envelopes = {entry["request_sha256"]: entry for entry in archive["envelopes"]}
    require(len(envelopes) == 400, "Response archive repeats an independent sample")
    rows, response_digests, used = [], {}, set()
    for record in records:
        samples = []
        for index in (0, 1):
            request = infer.request_contract(record, item["identity"], item["request_options"], index)
            request_sha = canonical_hash(request)
            require(request_sha in envelopes, "Missing the exact independently indexed request")
            envelope = envelopes[request_sha]
            response = envelope.get("response", {})
            require(envelope.get("contract") == request and envelope.get("request_sha256") == canonical_hash(request)
                    and envelope.get("response_sha256") == canonical_hash(response)
                    and isinstance(response.get("output"), str) and type(response.get("attempts")) is int
                    and response["attempts"] == 1 and type(response.get("sdk_max_retries")) is int
                    and response["sdk_max_retries"] == 0, "Response/sample hash or one-dispatch policy differs")
            at = timestamp(envelope["captured_at"])
            require(at >= timestamp(item["identity"]["created_at"]), "Response predates deployment incarnation")
            if role == "base20b":
                window = item["identity"]["managed_compute"]
                require(timestamp(window["accepted_at"]) <= at < timestamp(window["delete_by"]),
                        "Managed response is outside its pinned accepted lifetime")
            samples.append({**response, "sample_id": request_sha, "sample_index": index,
                            "request_sha256": request_sha, "captured_at": envelope["captured_at"]})
            used.add(request_sha)
            response_digests[request_sha] = {"response_sha256": envelope["response_sha256"],
                                             "envelope_sha256": canonical_hash(envelope)}
        require(samples[0]["sample_id"] != samples[1]["sample_id"], "Samples are not independent requests")
        row = evaluate.score_samples(record, samples, pack.split("-", 1)[1])
        require(row == original[record["id"]], "Captured record, schema, sample or score differs from independent re-score")
        rows.append(row)
    require(used == set(envelopes), "Response archive contains unexpected request contracts")
    summary = evaluate.summarize(rows, pack.split("-", 1)[1])
    if role == "round2":
        require(summary["invalid_n"] < 2, "Round2 first-sample invalid rate is not below 1% on all 200 items")
    gate = evaluate.calibrate_gate(rows, expected_validation_ids=[r["id"] for r in records])
    return {"capture": item["capture"], "response_archive": item["response_archive"],
            "capture_contract_sha256": canonical_hash(contract), "rows_sha256": canonical_hash(rows),
            "responses_sha256": canonical_hash(response_digests), "summary": summary, "gate": gate}


def build(spec_path, *, root=ROOT):
    sources = Sources(root)
    path = sources.path(str(spec_path))
    spec_bytes = path.read_bytes()
    spec = read_json(spec_bytes)
    version = spec.get("schema_version")
    Draft202012Validator(SPEC_SCHEMA_V2 if version == 2 else SPEC_SCHEMA).validate(spec)
    require(spec["recipe"]["path"] == "evidence/round2/recipe.json"
            and spec["selection"]["path"] == "evidence/round2/selection.json", "Use this experiment's original recipe and selection")
    recipe, selection = sources.read(spec["recipe"]), sources.read(spec["selection"])
    require(recipe.get("task") == "T78" and recipe.get("variant") == "round2" and recipe.get("held_out_unlock") is False,
            "Recipe must remain unchanged with held_out_unlock=false")
    require(selection.get("status") == "selected" and selection.get("recipe_sha256") == spec["recipe"]["sha256"],
            "A complete reproducible two-track selection is required")
    select.check(selection, root=Path(root))
    implementations = source_hashes()
    result = {"schema_version": version, "task": "T78", "status": "validation_frozen",
              "spec": {"path": str(spec_path), "sha256": hashlib.sha256(spec_bytes).hexdigest()},
              "recipe": spec["recipe"], "selection": spec["selection"], "implementation_sha256": implementations,
              "environment": spec["environment"], "packs": {}, "expected_heldout_counts": {"test": 300, "realistic": 20, "sealed-v2": 100},
              "capture_integration": "Not implemented here. Must check this freeze before any held-out load and independently verify live ownership, the same pinned incarnation, original deadline and allowance before each dispatch.",
              "heldout_items_read": 0, "network_calls": 0}
    capture_paths, common_identities, managed_calibrations = set(), {}, {}
    for pack in sorted(evaluate.PACKS):
        records = evaluate.load_records(pack, "val", "round2", root=Path(root))
        require(len(records) == 200, "Expected full 200-record validation split")
        chosen_options = selection["tracks"][pack[0]]["request_options"]
        require(chosen_options in recipe["request_candidates"], "Selected options left the original request matrix")
        pack_result = {"validation_source_sha256": records[0]["source_sha256"],
                       "validation_records_sha256": canonical_hash(records), "roles": {}}
        for role in ROLES:
            item = spec["packs"][pack][role]
            identity = item["identity"]
            require(all(identity[k] == spec["environment"][k] for k in spec["environment"]), "Role identity belongs to another mapped environment")
            require(item["capture"]["path"] not in capture_paths, "Two roles reuse one capture file")
            capture_paths.add(item["capture"]["path"])
            if role in TWENTY_B:
                require(item["request_options"] == chosen_options, "All three20B roles must use the selected per-track request options")
            require(item["deployment_receipt"]["path"].startswith("evidence/"), "Deployment receipts must be public sanitized evidence")
            receipt = sources.read(item["deployment_receipt"])
            if role == "base20b":
                proof = managed(receipt, identity)
                require(item["model_receipt"] == item["deployment_receipt"], "Managed model binding uses the exact lifecycle asset receipt")
                require("training_admission" not in item, "Untuned baseline cannot have a training admission")
            else:
                arm = serverless(receipt, identity)
                if role in ("round1", "round2"):
                    require(arm.get("tags", {}).get("workshop") == "fsi-ft", "Tuned deployment lacks workshop=fsi-ft")
                    proof = training(sources, role, pack, item, spec["recipe"], selection, spec["environment"])
                else:
                    expected = "gpt-oss-120b" if role == "oss120b" else "gpt-6-astra"
                    require(identity["model"]["name"] == expected and "training_admission" not in item, "Comparator is not the required untuned model")
                    serverless(sources.read(item["model_receipt"]), identity)
                    proof = {"model": identity["model"], "source": "exact ARM deployment model receipt"}
            if role in ("oss120b", "frontier") or (role == "base20b" and version == 1):
                previous = common_identities.setdefault(role, identity)
                require(previous == identity, "Shared comparator changed incarnation across packs")
            scored = capture(sources, pack, role, item, records, implementations)
            pack_result["roles"][role] = {**scored, "identity": identity, "request_options": item["request_options"],
                "deployment_receipt": item["deployment_receipt"], "model_receipt": item["model_receipt"], "model_proof": proof}
            if role == "base20b" and version == 2:
                managed_calibrations[pack] = {"receipt": receipt, "identity": identity, "records": records,
                    "deployment_receipt": item["deployment_receipt"], "capture": item["capture"],
                    "response_archive": item["response_archive"], "request_options": item["request_options"],
                    "gate": scored["gate"]}
        require(pack_result["roles"]["round1"]["identity"]["model"]["name"]
                != pack_result["roles"]["round2"]["identity"]["model"]["name"], "Round1 and round2 must be distinct trained artifacts")
        result["packs"][pack] = pack_result
    if version == 2:
        from labs.round2 import managed_slots
        slot_spec = sources.read(spec["managed_slots"])
        plan = managed_slots.build_plan(slot_spec, managed_calibrations, sources=sources,
            recipe_sha256=spec["recipe"]["sha256"], selection_sha256=spec["selection"]["sha256"])
        result["managed_slots"] = {"spec": spec["managed_slots"], "plan": plan,
            "implementation_sha256": infer.source_hash(Path(managed_slots.__file__)),
            "capture_status": "Offline checks only; live authoritative lease, hosting, cleanup and probe integration still required"}
        result["capture_integration"] = ("Q38 Managed slots are declared, costed and bound before held-out load. "
            "New incarnations must independently pass exact ownership/lifetime, allowance and20 validation-only abort probes. "
            "No cloud creation, inference or held-out load is performed or authorized by this freeze alone.")
    result["source_files_sha256"] = dict(sorted(sources.files.items()))
    # A changed spec/recipe during this audit cannot be published.
    require(path.read_bytes() == spec_bytes, "Spec changed during validation")
    require(hashlib.sha256(sources.path(spec["recipe"]["path"]).read_bytes()).hexdigest() == spec["recipe"]["sha256"], "Recipe changed during validation")
    return result


def check(freeze_path, *, root=ROOT):
    path = Sources(root).path(str(freeze_path))
    value = read_json(path.read_bytes())
    payload = {k: v for k, v in value.items() if k != "freeze_sha256"}
    require(value.get("freeze_sha256") == canonical_hash(payload), "Freeze receipt hash changed")
    timestamp(value["frozen_at"])
    reconstructed = build(value["spec"]["path"], root=root)
    require({k: v for k, v in payload.items() if k != "frozen_at"} == reconstructed,
            "Freeze differs from current pinned selection, model, sample or gate evidence")
    return value


def write(spec_path, output="evidence/round2/evaluation-freeze.json", *, root=ROOT):
    require(str(output).startswith("evidence/round2/") and str(output) != str(spec_path)
            and str(output) not in ("evidence/round2/recipe.json", "evidence/round2/selection.json"), "Use a separate round2 freeze output path")
    path = Sources(root).path(str(output))
    if path.exists():
        value = check(output, root=root)
        require(value["spec"]["path"] == str(spec_path), "Existing freeze belongs to another spec")
        return value
    value = {**build(spec_path, root=root), "frozen_at": datetime.now(timezone.utc).isoformat()}
    value["freeze_sha256"] = canonical_hash(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n"); handle.flush(); os.fsync(handle.fileno())
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("schema", "build", "write", "check"))
    parser.add_argument("--spec")
    parser.add_argument("--freeze")
    parser.add_argument("--output", default="evidence/round2/evaluation-freeze.json")
    args = parser.parse_args(argv)
    if args.action == "schema":
        value = {"oneOf": [SPEC_SCHEMA, SPEC_SCHEMA_V2]}
    elif args.action == "check":
        require(bool(args.freeze), "--freeze is required")
        value = check(args.freeze)
    else:
        require(bool(args.spec), "--spec is required")
        value = build(args.spec) if args.action == "build" else write(args.spec, args.output)
    print(json.dumps(value, indent=2), flush=True)


if __name__ == "__main__":
    main()
