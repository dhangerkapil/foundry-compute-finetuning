"""A bounded open-model teacher-to-student data preparation demonstration.

Only train.jsonl is admitted. Gold assistant turns are removed before calls.
The teacher must be a registered gpt-oss-120b LoRA adapter with a checked base
pin. This module does not train a student or claim student quality.
Sources: https://huggingface.co/openai/gpt-oss-120b (Apache-2.0 model card)
https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
BASE = "azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7"
TRAIN_PATH = "data/packs/a-code/train.jsonl"


def digest(value) -> str:
    data = value if isinstance(value, bytes) else json.dumps(value, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def prepare_prompts(train_path: Path, count: int = 12) -> list[dict]:
    """Select deterministic train-only examples and discard every gold answer."""
    path = Path(train_path).resolve()
    if path.name != "train.jsonl" or any("sealed" in p.lower() for p in path.parts):
        raise ValueError("Only a declared train.jsonl source is permitted")
    if type(count) is not int or not 1 <= count <= 12:
        raise ValueError("This small demo admits 1 to 12 training rows")
    relative = path.relative_to(ROOT).as_posix()
    if relative != TRAIN_PATH:
        raise ValueError("This demo uses the workshop a-code training pack only")
    meta_path = path.with_name("train.meta.jsonl")
    raw = path.read_bytes()
    rows = [json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
    meta = [json.loads(x) for x in meta_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    if len(rows) != len(meta):
        raise ValueError("Training rows and metadata must align")
    chosen = sorted(range(len(rows)), key=lambda i: digest(f"mc3-distillation-20261215:{meta[i]['id']}"))[:count]
    result = []
    for i in chosen:
        if meta[i].get("split") != "train":
            raise ValueError("Metadata must explicitly identify the train split")
        messages = rows[i]["messages"]
        if not messages or messages[-1].get("role") != "assistant":
            raise ValueError("Expected one final training gold turn")
        prompt = messages[:-1]
        if not prompt or any(m.get("role") not in {"system", "user"} for m in prompt):
            raise ValueError("Teacher prompts must contain only system and user turns")
        schema_path = ROOT / f"data/schemas/a-code.{meta[i]['subtask']}.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        result.append({"case_id": meta[i]["id"], "messages": prompt, "source_split": "train",
                       "source_path": relative, "source_sha256": digest(raw),
                       "metadata_sha256": digest(meta_path.read_bytes()),
                       "prompt_sha256": digest(prompt), "schema": schema, "schema_sha256": digest(schema)})
    return result


def validate_teacher(provenance: dict) -> None:
    if (provenance.get("base_model") != BASE or provenance.get("weight_type") != "LoRA"
            or provenance.get("base_model_verified") is not True
            or provenance.get("response_source") != "managed_compute"
            or not str(provenance.get("registered_model", "")).startswith("model_")
            or not provenance.get("adapter_deployment")
            or provenance.get("model_license") != "Apache-2.0"):
        raise ValueError("Teacher must be a verified registered gpt-oss-120b LoRA adapter")
    registry = provenance.get("registry_record", {})
    if (registry.get("name") != provenance["registered_model"] or registry.get("version") != "1"
            or registry.get("weightType") != "LoRA"
            or registry.get("derivedModelInformation", {}).get("baseModel") != BASE
            or digest(registry) != provenance.get("registry_record_sha256")):
        raise ValueError("Teacher registry evidence does not bind the selected LoRA model and base")


def bind_sources(rows: list[dict]) -> None:
    """Recheck capture rows against the actual permitted training file, not labels in JSON."""
    originals = {r["case_id"]: r for r in prepare_prompts(ROOT / TRAIN_PATH, 12)}
    keys = ("source_split", "source_path", "source_sha256", "metadata_sha256", "messages",
            "prompt_sha256", "schema", "schema_sha256")
    for row in rows:
        original = originals.get(row.get("case_id"))
        if original is None or any(row.get(k) != original[k] for k in keys):
            raise ValueError("Capture is not bound to the selected source training row")


def capture_teacher(call, records: list[dict], provenance: dict, safety, *,
                    duration_seconds: float = 180, progress=None) -> dict:
    """No retries. Retain blocked inputs, errors and truncated/invalid outputs."""
    validate_teacher(provenance)
    if not records or len(records) > 12 or not 0 < duration_seconds <= 600:
        raise ValueError("Teacher capture requires 1-12 rows and a bounded duration")
    if any(r.get("source_split") != "train" for r in records):
        raise ValueError("Only training prompts can become labels")
    bind_sources(records)
    rows = []
    deadline = time.monotonic() + duration_seconds
    for record in records:
        if time.monotonic() >= deadline:
            break
        row = dict(record, error=None)
        check_started = time.monotonic()
        row["input_safety"] = safety.check_input(record["messages"])
        row["input_safety_seconds"] = time.monotonic() - check_started
        if row["input_safety"].get("passed") is not True:
            row["error"] = "input_safety_not_passed"
        else:
            try:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Teacher capture deadline reached")
                result = call(provenance["adapter_deployment"], record["messages"],
                              reasoning_effort="low", max_tokens=512, timeout=min(30, remaining))
                check_started = time.monotonic()
                output_safety = safety.check_output(result.output)
                row.update(output=result.output, output_sha256=digest(result.output.encode()),
                           prompt_tokens=result.prompt_tokens, completion_tokens=result.completion_tokens,
                           latency_seconds=result.latency_seconds,
                           finish_reason=(result.response_diagnostics or {}).get("finish_reason"),
                           output_safety=output_safety,
                           output_safety_seconds=time.monotonic() - check_started)
            except Exception as exc:
                # Do not persist exception messages that may contain connection details.
                row["error"] = type(exc).__name__
        rows.append(row)
        if progress:
            progress(row)
    successful = sum(r.get("error") is None and r.get("finish_reason") == "stop"
                     and r.get("input_safety", {}).get("passed") is True
                     and r.get("output_safety", {}).get("passed") is True for r in rows)
    return {"teacher": provenance, "requested": len(records), "captured": len(rows),
            "successful": successful, "attempts_complete": len(rows) == len(records),
            "status": "complete" if successful == len(records) else "incomplete",
            "claim": "training-label preparation only; student training and evaluation not run", "rows": rows}


def write_student(captures: dict, out: Path) -> dict:
    """Export only safe schema-valid live teacher labels with provenance receipts."""
    import jsonschema
    validate_teacher(captures["teacher"])
    bind_sources(captures["rows"])
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "student.train.jsonl"
    receipt_path = out / "student-manifest.json"
    if target.exists() or receipt_path.exists():
        raise FileExistsError("Student artifacts already exist; use a new output directory")
    accepted, decisions, seen = [], [], set()
    for row in captures["rows"]:
        reasons = []
        case = row.get("case_id")
        if not case or case in seen:
            raise ValueError("Missing or duplicate teacher case ID")
        seen.add(case)
        if row.get("source_split") != "train":
            raise ValueError("Held-out rows cannot become student labels")
        if digest(row["messages"]) != row["prompt_sha256"] or digest(row["schema"]) != row["schema_sha256"]:
            raise ValueError("Teacher prompt/schema hash mismatch")
        if any(m.get("role") not in {"system", "user"} for m in row["messages"]):
            raise ValueError("An assistant answer leaked into a teacher prompt")
        if row.get("error"):
            reasons.append("call_or_input_error")
        if row.get("input_safety", {}).get("passed") is not True or row.get("output_safety", {}).get("passed") is not True:
            reasons.append("safety_not_passed")
        if row.get("finish_reason") != "stop":
            reasons.append("incomplete_answer")
        output = row.get("output", "")
        if not output or digest(output.encode()) != row.get("output_sha256"):
            reasons.append("missing_or_changed_answer")
        try:
            jsonschema.validate(json.loads(output), row["schema"])
        except (ValueError, jsonschema.ValidationError, jsonschema.SchemaError):
            reasons.append("schema_invalid")
        if not reasons:
            accepted.append({"messages": [*row["messages"], {"role": "assistant", "content": output}]})
        decisions.append({"case_id": case, "accepted": not reasons, "reasons": reasons,
                          "source_path": row.get("source_path"), "source_sha256": row.get("source_sha256"),
                          "prompt_sha256": row["prompt_sha256"], "output_sha256": row.get("output_sha256")})
    payload = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in accepted).encode("utf-8")
    receipt = {"student_model": "gpt-oss-20b", "teacher": captures["teacher"], "source_split": "train",
               "teacher_capture_sha256": digest(captures), "captured": len(decisions),
               "accepted": len(accepted), "rejected": len(decisions) - len(accepted),
               "student_train_sha256": digest(payload), "decisions": decisions,
               "training_status": "not_submitted", "evaluation_status": "not_run",
               "quality_warning": "Safety and schema checks are not correctness checks. Review teacher labels before SFT."}
    target.write_bytes(payload)
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--captures", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    print(json.dumps(write_student(json.loads(args.captures.read_text(encoding="utf-8")), args.out), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
