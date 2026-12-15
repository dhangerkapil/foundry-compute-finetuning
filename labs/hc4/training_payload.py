"""Prepare and verify HC4 training bytes after fresh R1 admission, offline only.

No upload, submission, environment loading or cloud client is exposed. The
admission verifier checks original R1 evidence and confirmed cleanup. Its large
receipt is referenced by path and digest rather than copied into this manifest.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import math
import os
from pathlib import Path
import re

from fsi_ft.splits import input_identity
from labs.hc4 import r0, r1, rft_grader, training, training_admission

ROOT = training.ROOT
SLOTS = {("banking77", "sft"): (1, "secondary"),
         ("b-code", "sft"): (5, "primary"),
         ("b-code", "rft"): (7, "primary")}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _jsonl(rows):
    return "".join(json.dumps(row, sort_keys=True, ensure_ascii=False,
                              allow_nan=False) + "\n" for row in rows).encode("utf-8")


def _recipe(rung, rft_hyperparameters):
    if rung == "sft":
        _require(rft_hyperparameters is None, "RFT settings cannot change the first SFT recipe")
        return dict(training.SFT_RECIPE)
    values = rft_hyperparameters
    allowed = {"batch_size", "n_epochs", "learning_rate_multiplier", "compute_multiplier",
               "eval_interval", "eval_samples"}
    integer = {"batch_size", "n_epochs", "eval_interval", "eval_samples"}
    _require(isinstance(values, dict) and {"batch_size", "n_epochs"}.issubset(values)
             and not set(values) - allowed
             and all(type(v) in (int, float) and math.isfinite(v) and v > 0 for v in values.values())
             and all(type(v) is int for k, v in values.items() if k in integer),
             "RFT requires caller-supplied positive finite hyperparameters, including batch_size and n_epochs")
    return dict(values)


def _resource_hashes(values):
    _require(isinstance(values, dict) and set(values) == {"primary", "secondary"}
             and all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
                     for value in values.values())
             and len(set(values.values())) == 2,
             "Bind two distinct training resource fingerprints")
    return dict(values)


def _sources():
    modules = (training, training_admission, r0, r1, rft_grader)
    return {"labs/hc4/training_payload.py": r0.sha(__file__),
            **{module.__name__.replace(".", "/") + ".py": r0.sha(module.__file__)
               for module in modules}}


def _rows(pack, rung, suffix, data, split):
    """Transform verified native rows, preserving raw SFT labels/RFT references."""
    payload, mapping = [], []
    for index, original in enumerate(data["payloads"][split]):
        messages = original["messages"]
        if pack == "banking77":
            native = {"case_id": input_identity(original), "messages": deepcopy(messages[:-1]),
                      "gold": messages[-1]["content"]}
            native["binding_sha256"] = r0.canonical_hash(native)
        else:
            native = data["records"][split][index]
            _require(native["messages"] == messages[:-1]
                     and native["gold"] == json.loads(messages[-1]["content"])
                     and native["case_id"] == input_identity(original),
                     "Native record differs from its verified training row")
        effective = r1.with_suffix([native], suffix)[0]
        if rung == "sft":
            row = deepcopy(original)
            row["messages"] = deepcopy(effective["messages"]) + [deepcopy(messages[-1])]
        else:
            row = {"messages": [{"role": "user", "content":
                    effective["messages"][0]["content"] + "\n\n" + effective["messages"][1]["content"]}],
                   "reference_coding": rft_grader.reference_for_record(native)}
        entry = {"row": index + 1, "case_id": native["case_id"],
                 "native_row_sha256": r0.canonical_hash(original),
                 "native_record_sha256": native["binding_sha256"],
                 "effective_native_record_sha256": effective["binding_sha256"],
                 "effective_native_input_id": input_identity(effective),
                 "prepared_row_sha256": r0.canonical_hash(row),
                 "prepared_input_id": input_identity(row),
                 "gold_sha256": r0.canonical_hash(native["gold"]),
                 "assistant_text_sha256": _sha_bytes(messages[-1]["content"].encode("utf-8"))}
        if rung == "rft":
            entry["reference_coding_sha256"] = r0.canonical_hash(row["reference_coding"])
        payload.append(row)
        mapping.append(entry)
    _require(payload and len(mapping) == len(payload), "A complete nonempty split is required")
    return payload, mapping


def _build(admission_path, out, *, resource_hashes, rft_hyperparameters=None, root=ROOT):
    """Reconstruct the manifest and bytes from independently verified inputs."""
    root = Path(root).resolve()
    evidence = training_admission.Evidence(root)
    admission_path, out = evidence.path(admission_path), evidence.path(out)
    _require(admission_path.is_relative_to(root / "outputs")
             and out.is_relative_to(root / "outputs") and out != root / "outputs",
             "Admission and prepared payloads must be under this repository's outputs")
    sources = _sources()
    receipt = evidence.read(admission_path)
    training_admission.verify_receipt(receipt, root=root)
    admission_bindings = receipt.get("evidence_sha256")
    _require(isinstance(admission_bindings, dict) and admission_bindings
             and all(isinstance(path, str) and isinstance(digest, str)
                     and re.fullmatch(r"[0-9a-f]{64}", digest)
                     for path, digest in admission_bindings.items()),
             "Verified admission must bind its original R1 evidence")
    for relative, digest in admission_bindings.items():
        evidence.bind(relative, digest)
    _require(receipt.get("status") == "offline_admissible" and receipt.get("execution_enabled") is False
             and receipt.get("base_model_pin") == r0.BASE and receipt.get("G1", {}).get("passed") is True,
             "Fresh verified offline R1 admission is required")
    key = receipt["pack"], receipt["rung"]
    _require(key in SLOTS, "Only eligible slots 1, 5 and 7 may prepare training payloads")
    slot, resource = SLOTS[key]
    _require(receipt.get("adapter_slot") == slot, "Admission names a different adapter slot")
    suffix = receipt.get("prompt_suffix")
    _require(isinstance(suffix, str), "Admission must state its exact prompt suffix")
    resource_hashes = _resource_hashes(resource_hashes)
    recipe = _recipe(key[1], rft_hyperparameters)
    data = training.load_inputs(key[0], root=root)
    _require(data["contract_sha256"] == receipt["contract_sha256"], "Training and admission contracts differ")
    artifacts, files = {}, {}
    for split in ("train", "validation"):
        rows, mapping = _rows(*key, suffix, data, split)
        filename, map_name = f"{split}.{key[1]}.jsonl", f"{split}.row-map.jsonl"
        artifacts[filename], artifacts[map_name] = _jsonl(rows), _jsonl(mapping)
        files[split] = {"path": (out / filename).relative_to(root).as_posix(),
                        "sha256": _sha_bytes(artifacts[filename]), "rows": len(rows),
                        "row_map": {"path": (out / map_name).relative_to(root).as_posix(),
                                    "sha256": _sha_bytes(artifacts[map_name]), "rows": len(mapping)}}
    for relative, digest in data["bindings"].items():
        evidence.bind(relative, digest)
    evidence.recheck()
    _require(_sources() == sources, "Payload preparation source changed during verification")
    manifest = {"schema_version": 1, "task": "T90", "status": "offline_payload_prepared",
                "execution_enabled": False, "pack": key[0], "rung": key[1], "adapter_slot": slot,
                "model": "gpt-oss-120b", "base_model_pin": r0.BASE, "training_type": "global",
                "hyperparameters": recipe, "prompt_suffix": suffix,
                "resource_alias": resource, "resource_env_file": training.RESOURCE_ENV_FILES[resource],
                "resource_sha256": resource_hashes[resource], "resource_hashes": resource_hashes,
                "admission": {"path": admission_path.relative_to(root).as_posix(),
                              "file_sha256": evidence.bindings[admission_path.relative_to(root).as_posix()],
                              "receipt_sha256": receipt["receipt_sha256"],
                              "headroom_event_id": receipt["headroom_event_id"]},
                "contract_sha256": data["contract_sha256"], "data_bindings": data["bindings"],
                "files": files, "source_sha256": sources,
                "grader_source_sha256": rft_grader.source_sha256() if key[1] == "rft" else None,
                "transformation": ("native system/user plus unchanged assistant" if key[1] == "sft" else
                                   "single user: effective system + two newlines + native user; original native reference_coding"),
                "missing_live_requirements": ["adopted finite training horizon and recipe", "actual route and both resource queues",
                    "route-specific RFT grader proof when applicable", "independent job guard", "G7 and journalled submission",
                    "spend and resource records"]}
    manifest["manifest_sha256"] = r0.canonical_hash(manifest)
    return manifest, artifacts, evidence


def prepare(admission_path, out, *, resource_hashes, rft_hyperparameters=None, root=ROOT):
    """Verify fresh admission and freeze new upload bytes; never authorize a POST.

    The output directory must be new. A partial preparation is retained after
    interruption and gets a new directory on any later attempt. RFT parameters
    are retained exactly as supplied, with no default recipe or horizon adopted.
    """
    root = Path(root).resolve()
    out = training_admission.Evidence(root).path(out)
    _require(not out.exists(), "Preparation requires a new output directory")
    manifest, artifacts, _ = _build(admission_path, out, resource_hashes=resource_hashes,
        rft_hyperparameters=rft_hyperparameters, root=root)
    out.mkdir(parents=True, exist_ok=False)
    for name, raw in artifacts.items():
        with (out / name).open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    r0.freeze(out / "payload-manifest.json", manifest)
    return manifest


def verify(manifest_path, *, root=ROOT):
    """Read and reconstruct a prepared payload without changing any file.

    Rehashed payloads or row maps cannot substitute different inputs or labels:
    every byte is reproduced from the verified admission and frozen native data.
    The RFT recipe and two resource fingerprints are preparation inputs, not
    live authority. A live registration must independently bind those values to
    its approved recipe and actual resource identities before any mutation.
    """
    root = Path(root).resolve()
    retained = training_admission.Evidence(root)
    manifest_path = retained.path(manifest_path)
    out = manifest_path.parent
    _require(manifest_path.name == "payload-manifest.json"
             and out.is_relative_to(root / "outputs") and out != root / "outputs",
             "Prepared manifest must name payload-manifest.json beneath this repository's outputs")
    manifest = retained.read(manifest_path)
    _require(isinstance(manifest, dict)
             and manifest.get("manifest_sha256") == r0.canonical_hash(
                 {key: value for key, value in manifest.items() if key != "manifest_sha256"}),
             "Prepared manifest hash changed")
    _require(manifest.get("source_sha256") == _sources(), "Prepared payload source changed")
    admission = manifest.get("admission")
    _require(isinstance(admission, dict) and isinstance(admission.get("path"), str),
             "Prepared manifest requires an admission path")
    expected, artifacts, inputs = _build(admission["path"], out,
        resource_hashes=manifest.get("resource_hashes"),
        rft_hyperparameters=manifest.get("hyperparameters") if manifest.get("rung") == "rft" else None,
        root=root)
    _require(manifest == expected, "Prepared manifest does not reproduce from verified native inputs")
    for name, expected_bytes in artifacts.items():
        path = retained.path(out / name)
        _require(path.parent == out, "Prepared artifact left its payload directory")
        retained.bind(path, _sha_bytes(expected_bytes))
        _require(path.read_bytes() == expected_bytes,
                 "Prepared artifact bytes differ from verified native inputs: " + name)
    inputs.recheck()
    retained.recheck()
    _require(_sources() == expected["source_sha256"], "Payload verification source changed during verification")
    return manifest
