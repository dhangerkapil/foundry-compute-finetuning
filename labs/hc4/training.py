"""Offline HC-4 training preparation. This module has no upload or job API.

The first recipe is deliberately execution-disabled. A live caller must also
check both training queues, record spend/resources and start a finite job guard,
then use fsi_ft.hillclimb.run_training before its first upload. RFT additionally
needs service grader validation. None of those live facts is inferred here.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re

from jsonschema import Draft202012Validator

from fsi_ft.evaluate import canonical_hash
from fsi_ft.gates import gate1
from fsi_ft.hillclimb import _current_incumbent, _measurement
from fsi_ft.ledger import ExperimentLedger, package_hash
from fsi_ft.splits import input_identity
from labs.hc4 import r0, rft_grader

ROOT = Path(__file__).resolve().parents[2]
SLOTS = {("banking77", "sft"): 1, ("a-extract", "sft"): 2,
         ("b-extract", "sft"): 3, ("a-code", "sft"): 4,
         ("b-code", "sft"): 5, ("a-code", "rft"): 6, ("b-code", "rft"): 7}
SFT_RECIPE = {"batch_size": 1, "learning_rate_multiplier": 0.3, "n_epochs": 1}
RESOURCE_ENV_FILES = {"primary": ".env", "secondary": ".env.round3-secondary"}


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _path(root, relative):
    path = (Path(root) / relative).resolve()
    if not path.is_relative_to(Path(root).resolve()):
        raise ValueError("Path left the repository")
    return path


def _contract(pack, root):
    if pack not in r0.PACKS:
        raise ValueError("Unknown training pack")
    path = _path(root, r0.contract_path(pack))
    contract = _read(path)
    unsigned = {k: v for k, v in contract.items() if k != "contract_sha256"}
    digest = canonical_hash(unsigned)
    if contract.get("contract_sha256", digest) != digest:
        raise ValueError("Contract hash mismatch")
    if pack == "banking77":
        if contract.get("pack") != pack or contract.get("licence") != "CC-BY-4.0":
            raise ValueError("Banking77 requires the Q105 public-data exception")
    elif (contract.get("provenance", {}).get("pack") != pack or
          contract.get("provenance", {}).get("train_validation_generator_version") != "1.7.8"):
        raise ValueError("Training requires frozen synthetic generator 1.7.8 data")
    return contract, digest


def load_inputs(pack, *, root=ROOT):
    """Read only train/validation rows and their native metadata and schemas.

    The contract is read as a manifest; sealed files are never opened. Its
    prospective cross-split isolation remains the separately reviewed evidence.
    This function independently checks train/validation equality isolation.
    """
    root = Path(root)
    contract, digest = _contract(pack, root)
    payloads, records, bindings, identities = {}, {}, {r0.contract_path(pack):r0.sha(root / r0.contract_path(pack))}, set()
    schemas = {}
    for split, filename in (("train", "train"), ("validation", "validation" if pack == "banking77" else "val")):
        relative = (f"data/lab00/{filename}.jsonl" if pack == "banking77"
                    else f"data/packs/{pack}/round3/{filename}.jsonl")
        entry = contract["splits"][split]
        if entry["path"] != relative:
            raise ValueError("Training input does not name the frozen train/validation path")
        path = _path(root, relative)
        if r0.sha(path) != entry["sha256"]:
            raise ValueError("Training input bytes changed")
        data = r0.read_lines(path)
        if len(data) != entry["rows"] or not data:
            raise ValueError("Training split is incomplete")
        bindings[relative] = entry["sha256"]
        if pack == "banking77":
            metadata = [None] * len(data)
            label_path = _path(root, "data/lab00/labels.json")
            labels = _read(label_path)
            bindings["data/lab00/labels.json"] = r0.sha(label_path)
        else:
            meta_relative = relative.replace(".jsonl", ".meta.jsonl")
            meta_path = _path(root, meta_relative)
            if r0.sha(meta_path) != contract["source_sha256"].get(meta_relative):
                raise ValueError("Training metadata bytes changed")
            metadata = r0.read_lines(meta_path)
            bindings[meta_relative] = r0.sha(meta_path)
            if len(metadata) != len(data):
                raise ValueError("Training metadata is incomplete")
        records[split] = []
        for row, meta in zip(data, metadata, strict=True):
            messages = row.get("messages", [])
            if ([m.get("role") for m in messages] != ["system", "user", "assistant"] or
                    any(type(m.get("content")) is not str for m in messages)):
                raise ValueError("Training requires three plain-text native messages")
            identity = input_identity(row)
            if identity in identities:
                raise ValueError("Duplicate or overlapping train/validation input")
            identities.add(identity)
            if pack == "banking77":
                if messages[-1]["content"] not in labels:
                    raise ValueError("Banking77 gold is outside its closed label set")
                continue
            subtask = meta.get("subtask")
            if meta.get("pack") != pack or not re.fullmatch(r"[a-z_]+", str(subtask)):
                raise ValueError("Training metadata identifies another pack or family")
            schema_relative = f"data/schemas/round3/{pack}.{subtask}.schema.json"
            if schema_relative not in schemas:
                schema_path = _path(root, schema_relative)
                schema_digest = r0.sha(schema_path)
                if schema_digest != contract["source_sha256"].get(schema_relative):
                    raise ValueError("Native training schema changed")
                schema = _read(schema_path)
                Draft202012Validator.check_schema(schema)
                schemas[schema_relative] = schema, schema_digest, Draft202012Validator(schema)
            schema, schema_digest, validator = schemas[schema_relative]
            gold = json.loads(messages[-1]["content"])
            if gold != meta.get("target"):
                raise ValueError("Gold differs from frozen metadata")
            validator.validate(gold)
            bindings[schema_relative] = schema_digest
            record = {"case_id": identity, "messages": messages[:-1], "gold": gold,
                      "schema": schema, "schema_sha256": schema_digest}
            record["binding_sha256"] = canonical_hash(record)
            records[split].append(record)
        payloads[split] = data
    return {"contract_sha256": digest, "bindings": bindings,
            "payloads": payloads, "records": records}


def validate_r0_headroom(calibration, pack, rung, *, root=ROOT):
    """Regrade every retained calibration row and reproduce recorded G1.

    R0-only by design: if a prompt was promoted, this refuses stale calibration
    headroom. A later training runner must bind fresh current-incumbent evidence.
    """
    if (pack, rung) not in SLOTS:
        raise ValueError("Unsupported pack/rung")
    calibration, root = Path(calibration), Path(root)
    reg = _read(calibration / "registration.json")
    if (reg.get("task") != "T90" or reg.get("stage") != "calibration-R0-development-only"
            or reg.get("request_settings") != r0.SETTINGS or set(reg.get("source_sha256", {})) != set(r0.SOURCES)):
        raise ValueError("Expected frozen HC4 R0 registration")
    for relative, digest in reg["source_sha256"].items():
        if r0.sha(_path(root, relative)) != digest:
            raise ValueError("Registered evaluation source changed")
    plan_path = calibration / "serving-plan.json"
    plan = _read(plan_path)
    if (r0.sha(plan_path) != reg["plan_sha256"] or plan["base_model"] != r0.BASE
            or plan["template"] != r0.TEMPLATE or plan["adapters"]):
        raise ValueError("Calibration serving pins changed")
    contract, digest = _contract(pack, root)
    spec = reg["packs"][pack]
    repeats = 3 if pack.endswith("code") else 2
    if (spec["contract"] != r0.contract_path(pack) or spec["contract_sha256"] != digest
            or spec["contract_file_sha256"] != r0.sha(root / spec["contract"])
            or spec["n"] != 300 or spec["repeats"] != repeats):
        raise ValueError("Headroom contract or coverage changed")
    records = r0.load_records(pack, root=root)
    prompt_hash = canonical_hash(sorted({m["content"] for record in records for m in record["messages"] if m["role"] == "system"}))
    if len(records) != 300 or canonical_hash(records) != spec["records_sha256"] or prompt_hash != spec["prompt_hash"]:
        raise ValueError("Development records changed")
    directory = calibration / pack
    events = ExperimentLedger(directory).read()
    attempts = [e for e in events if e["event"] == "attempt"]
    if any(e["event"].startswith("final_test_") for e in events) or (directory / "ledger-snapshot.json").exists():
        raise ValueError("Sealed or exported evidence cannot admit training")
    if any(e.get("decision") == "promote" for e in attempts):
        raise ValueError("R1 promotion requires fresh current-incumbent headroom")
    current = _current_incumbent(attempts)
    expected_package = {"model":"gpt-oss-120b", "version":"7", "prompt_hash":spec["prompt_hash"],
                        "reasoning_setting":"low", "adapter_id":None, "job_id":None,
                        "hyperparameters":r0.SETTINGS, "grader_version":reg["source_sha256"]["labs/hc4/r0.py"]}
    if current != expected_package:
        raise ValueError("R0 headroom names another model, prompt or inference setting")
    heads = [e for e in attempts if e.get("kind") == "baseline" and
             package_hash(e["package"]) == package_hash(current) and e["configuration"].get("rft", False) == (rung == "rft")]
    if not heads or heads[-1]["gates"]["G1"].get("passed") is not True:
        raise ValueError("A passing recorded G1 is required")
    head = heads[-1]
    snapshot = _measurement(head, directory)
    if (snapshot["incumbent"]["package"] != current or snapshot.get("configuration") != head["configuration"]
            or snapshot["incumbent"].get("metric") != r0.metric(pack)
            or snapshot["incumbent"].get("split") != "development"
            or snapshot["incumbent"].get("split_sha256") != contract["splits"]["development"]["sha256"]):
        raise ValueError("Measurement package differs from the incumbent")
    policy = _read(directory / "evaluation-policy.json")
    if (policy != head["configuration"]["policy"] or policy["policy_sha256"] != spec["policy_sha256"]
            or canonical_hash({k:v for k,v in policy.items() if k != "policy_sha256"}) != policy["policy_sha256"]
            or head["configuration"]["split_contract_sha256"] != digest or snapshot["split_contract"] != contract):
        raise ValueError("Headroom policy or contract changed")
    rows = []
    for record in records:
        for repeat in range(1, repeats + 1):
            key = f"{record['case_id']}-{repeat}"
            row = _read(directory / "captures" / (key + ".json"))
            intent = _read(directory / "captures" / (key + ".intent.json"))
            binding = {"case_id": record["case_id"], "repeat_id": str(repeat),
                       "record_sha256": record["binding_sha256"], "model_requested": plan["target"], "settings": r0.SETTINGS}
            if (intent.get("binding") != binding or any(row.get(k) != v for k,v in binding.items())
                    or row.get("row_sha256") != canonical_hash({k:v for k,v in row.items() if k != "row_sha256"})):
                raise ValueError("Capture identity or integrity changed")
            if (row.get("error") is not None or not (row.get("output") or "").strip()
                    or (row.get("response_diagnostics") or {}).get("finish_reason") != "stop"):
                raise ValueError("Operationally invalid capture cannot establish headroom")
            if any(row.get(k) != v for k,v in r0.grade(row["output"], record, pack).items()):
                raise ValueError("Capture regrading disagrees with recorded score")
            rows.append({k:row[k] for k in ("case_id", "repeat_id", "score")})
    ordered = lambda observations: sorted(observations, key=lambda x:(x["case_id"], x["repeat_id"]))
    if ordered(rows) != ordered(snapshot["incumbent"]["observations"]):
        raise ValueError("Ledger measurement differs from complete captures")
    reproduced = gate1(rows, rft=rung == "rft", **{k:policy[k] for k in ("quality_target","pass_threshold","seed","n_resamples")})
    if reproduced != head["gates"]["G1"] or reproduced["passed"] is not True:
        raise ValueError("Recorded G1 cannot be reproduced")
    return {"headroom_event_id":head["event_id"], "event_hash":head["event_hash"],
            "registration_sha256":r0.sha(calibration / "registration.json"),
            "measurement_source":head["measurement_source"], "G1":reproduced,
            "incumbent_package":current, "contract_sha256":digest}


def prepare_registration(calibration, out, pack, rung, *, resource_hashes,
                         cancel_after_seconds, rft_hyperparameters=None, root=ROOT):
    """Freeze prepared upload bytes after offline G1 validation; never uploads."""
    if (pack, rung) not in SLOTS:
        raise ValueError("Unsupported pack/rung")
    if type(cancel_after_seconds) is not int or cancel_after_seconds <= 0:
        raise ValueError("Register a positive finite training cancellation horizon")
    if (set(resource_hashes) != set(RESOURCE_ENV_FILES) or len(set(resource_hashes.values())) != 2
            or any(not re.fullmatch(r"[0-9a-f]{64}", str(v)) for v in resource_hashes.values())):
        raise ValueError("Bind two distinct known training resource fingerprints")
    headroom = validate_r0_headroom(calibration, pack, rung, root=root)
    data = load_inputs(pack, root=root)
    slot = SLOTS[pack, rung]
    resource = "primary" if slot % 2 else "secondary"
    hp = dict(SFT_RECIPE)
    grader = None
    if rung == "rft":
        allowed = {"batch_size", "n_epochs", "learning_rate_multiplier", "compute_multiplier", "eval_interval", "eval_samples"}
        if (not isinstance(rft_hyperparameters, dict) or not {"batch_size","n_epochs"}.issubset(rft_hyperparameters)
                or set(rft_hyperparameters) - allowed or any(type(v) not in (int,float) or not math.isfinite(v) or v <= 0 for v in rft_hyperparameters.values())
                or any(type(v) is not int for k,v in rft_hyperparameters.items() if k in {"batch_size","n_epochs","eval_interval","eval_samples"})):
            raise ValueError("RFT needs explicit positive finite hyperparameters before preparation")
        hp, grader = dict(rft_hyperparameters), rft_grader.grader_config()
    elif rft_hyperparameters is not None:
        raise ValueError("RFT settings cannot change the first SFT recipe")
    out = _path(root, out)
    if not out.is_relative_to(_path(root, "outputs")):
        raise ValueError("Prepared training payloads belong under ignored outputs")
    files = {}
    for split in ("train", "validation"):
        payload = (data["payloads"][split] if rung == "sft" else
                   [{"messages":r["messages"], "reference_coding":rft_grader.reference_for_record(r)} for r in data["records"][split]])
        raw = "".join(json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False) + "\n" for r in payload).encode()
        path = out / f"{split}.{rung}.jsonl"
        path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists() and path.read_bytes() != raw:
            raise ValueError("Prepared upload bytes changed")
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(raw)
        files[split] = {"path":path.relative_to(Path(root).resolve()).as_posix(), "sha256":hashlib.sha256(raw).hexdigest(), "rows":len(payload)}
    result = {"schema_version":1, "task":"T90", "status":"offline_prepared", "execution_enabled":False,
              "pack":pack, "rung":rung, "adapter_slot":slot, "model":"gpt-oss-120b", "base_model_pin":r0.BASE,
              "training_type":"global", "hyperparameters":hp, "cancel_after_seconds":cancel_after_seconds,
              "resource_alias":resource, "resource_env_file":RESOURCE_ENV_FILES[resource],
              "resource_sha256":resource_hashes[resource], "data_bindings":data["bindings"], "files":files,
              "source_sha256":{p:r0.sha(Path(root) / p) for p in ("labs/hc4/training.py","labs/hc4/rft_grader.py")},
              "headroom":headroom, "selection_split":"validation", "grader":grader,
              "grader_source_sha256":rft_grader.source_sha256() if grader else None,
              "missing_live_requirements":["current R1 disposition and fresh headroom if promoted", "both live queues and resource identity", "spend and resource entries", "independent finite job guard", "G7 and journalled upload/submission"] + (["service grader validation"] if grader else [])}
    result["registration_sha256"] = canonical_hash(result)
    r0.freeze(out / "training-registration.json", result)
    return result


def select_checkpoint(candidates, *, expected_validation_sha256, expected_case_ids):
    """Choose a checkpoint solely from complete frozen-validation measurements."""
    if not candidates or not expected_case_ids or len(set(expected_case_ids)) != len(expected_case_ids):
        raise ValueError("No validation candidates")
    eligible = []
    coverage = None
    for candidate in candidates:
        if (candidate.get("split") != "validation" or candidate.get("split_sha256") != expected_validation_sha256
                or candidate.get("complete") is not True):
            raise ValueError("Checkpoint selection requires complete frozen validation")
        ids = candidate.get("case_ids")
        score = candidate.get("score")
        if (not isinstance(ids,list) or not ids or len(set(ids)) != len(ids)
                or set(ids) != set(expected_case_ids)
                or type(score) not in (int,float) or not math.isfinite(score) or not 0 <= score <= 1
                or type(candidate.get("epochs")) is not int or candidate["epochs"] <= 0
                or not isinstance(candidate.get("candidate_id"),str) or not candidate["candidate_id"]):
            raise ValueError("Malformed validation candidate")
        if coverage is not None and set(ids) != coverage:
            raise ValueError("Validation candidates must cover identical cases")
        coverage = set(ids)
        eligible.append(candidate)
    return min(eligible, key=lambda c:(-c["score"], c["epochs"], c["candidate_id"]))
