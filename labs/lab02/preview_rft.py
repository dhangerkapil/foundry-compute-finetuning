"""Offline Track A preparation for the optional Lab 2 RFT lane.

The Python grader contract follows the pinned countdown example:
https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown
The exact-code grader and data conversion are original workshop code.
This module never authenticates, uploads data, or submits a training job.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from fsi_ft.data import (canonical_record_hash, hash_file, read_jsonl,
                         validate_jsonl, validate_split_isolation)

ROOT = Path(__file__).resolve().parents[2]
SPLITS = ("train", "val", "test", "realistic")
SUBTASKS = ("dispute", "mcc", "settlement_break")
REFERENCE = (
    "https://github.com/microsoft-foundry/fine-tuning/tree/"
    "295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/"
    "03-core-rft/01-rft-countdown"
)

# Kept self-contained so the exact same source can run locally and in the
# service's Python grader. Do not replace it with a substring/string match.
GRADER_SOURCE = '''import json


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("Non-finite JSON value")


def grade(sample, item):
    try:
        expected = item["reference_code"]
        if not isinstance(expected, str) or not expected:
            return 0.0
        text = sample.get("output_text")
        if not isinstance(text, str) or not 0 < len(text) <= 4096:
            return 0.0
        output = json.loads(text, object_pairs_hook=_unique_object,
                            parse_constant=_reject_constant)
        if not isinstance(output, dict) or set(output) != {"code"}:
            return 0.0
        return float(isinstance(output["code"], str) and output["code"] == expected)
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        return 0.0
'''


def grader_config() -> dict[str, str]:
    """Return the deterministic grader payload; acceptance needs a live probe."""
    return {"name": "fsi_exact_code", "type": "python", "source": GRADER_SOURCE}


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def _jsonl_bytes(rows: list[dict[str, Any]]) -> bytes:
    return ("\n".join(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                 allow_nan=False) for row in rows) + "\n").encode("utf-8")


def _decode_target(content: str) -> dict[str, str]:
    # Reject duplicate keys using the same parser as the service grader.
    namespace: dict[str, Any] = {}
    exec(GRADER_SOURCE, namespace)
    value = json.loads(content, object_pairs_hook=namespace["_unique_object"],
                       parse_constant=namespace["_reject_constant"])
    if not isinstance(value, dict) or set(value) != {"code"} or not isinstance(value["code"], str):
        raise ValueError("Every source target must contain exactly one string code")
    return value


def prepare(output_dir: Path, *, pack_dir: Path | None = None,
            message_format: str = "original") -> dict[str, Any]:
    """Validate frozen sources, then write train/val, grader and a hash manifest.

    Existing identical outputs are reusable. Differing outputs are refused so
    a second preparation cannot silently replace an earlier experiment.
    """
    if message_format not in {"original", "single-user"}:
        raise ValueError("message_format must be original or single-user")
    pack = (pack_dir or ROOT / "data/packs/a-code").resolve()
    data_root = pack.parent.parent
    out = output_dir.resolve()
    if out.is_relative_to(data_root) or data_root.is_relative_to(out):
        raise ValueError("Output must be separate from the source data directory")
    source_manifest = json.loads((pack / "manifest.json").read_text(encoding="utf-8"))
    if source_manifest.get("pack") != "a-code" or source_manifest.get("kind") != "code":
        raise ValueError("This preparation requires the Track A a-code pack")

    paths = {f"{split}{suffix}.jsonl": pack / f"{split}{suffix}.jsonl"
             for split in SPLITS for suffix in ("", ".meta")}
    for subtask in SUBTASKS:
        paths[f"../../prompts/a-code.{subtask}.system.txt"] = data_root / f"prompts/a-code.{subtask}.system.txt"
        paths[f"../../schemas/a-code.{subtask}.schema.json"] = data_root / f"schemas/a-code.{subtask}.schema.json"
    source_hashes = {name: hash_file(path) for name, path in paths.items()}
    for name, digest in source_hashes.items():
        if source_manifest.get("sha256", {}).get(name) != digest:
            raise ValueError(f"Frozen source hash mismatch: {name}")

    prompts = {subtask: (data_root / f"prompts/a-code.{subtask}.system.txt").read_text(encoding="utf-8").strip()
               for subtask in SUBTASKS}
    labels = {subtask: set(json.loads((data_root / f"schemas/a-code.{subtask}.schema.json").read_text(encoding="utf-8"))
                           ["properties"]["code"]["enum"]) for subtask in SUBTASKS}
    records: dict[str, list[dict[str, Any]]] = {}
    metadata: dict[str, list[dict[str, Any]]] = {}
    seen_ids: set[str] = set()
    for split in SPLITS:
        validate_jsonl(pack / f"{split}.jsonl").require_valid()
        rows = read_jsonl(pack / f"{split}.jsonl")
        meta = read_jsonl(pack / f"{split}.meta.jsonl")
        expected_count = source_manifest.get("counts", {}).get(split, {}).get("total")
        if len(rows) != len(meta) or len(rows) != expected_count:
            raise ValueError(f"Source/metadata/manifest row counts disagree: {split}")
        for row, item in zip(rows, meta, strict=True):
            messages = row.get("messages")
            if (set(row) != {"messages"} or not isinstance(messages, list) or len(messages) != 3
                    or [message.get("role") for message in messages] != ["system", "user", "assistant"]
                    or any(set(message) != {"role", "content"} for message in messages)):
                raise ValueError(f"Unexpected source conversation structure: {split}")
            subtask = item.get("subtask")
            identifier = item.get("id")
            if (subtask not in SUBTASKS or not isinstance(identifier, str) or not identifier
                    or identifier in seen_ids or item.get("pack") != "a-code" or item.get("split") != split):
                raise ValueError(f"Invalid or duplicated source metadata identity: {split}")
            seen_ids.add(identifier)
            target = _decode_target(messages[-1]["content"])
            if target != item.get("target") or target["code"] not in labels[subtask]:
                raise ValueError(f"Source target, metadata or taxonomy disagree: {split}")
            if messages[0]["content"] != prompts[subtask]:
                raise ValueError(f"Source prompt differs from the frozen prompt: {split}")
        records[split], metadata[split] = rows, meta
    isolation = validate_split_isolation({split: pack / f"{split}.jsonl" for split in SPLITS})

    payloads: dict[str, bytes] = {}
    split_receipts: dict[str, Any] = {}
    for split in ("train", "val"):
        converted = []
        for row, item in zip(records[split], metadata[split], strict=True):
            messages = row["messages"][:-1]
            if message_format == "single-user":
                # Native Managed RFT rejected system messages. Its pinned
                # countdown example requires one user message. Keep both text
                # blocks exactly, but explicitly record the changed role.
                messages = [{"role": "user", "content":
                             messages[0]["content"] + "\n\n" + messages[1]["content"]}]
            converted.append({"messages": messages, "reference_code": item["target"]["code"]})
        payloads[f"{split}.rft.jsonl"] = _jsonl_bytes(converted)
        split_receipts[split] = {
            "rows": len(converted),
            "source_ids_sha256": canonical_record_hash([item["id"] for item in metadata[split]]),
            "prompt_messages_sha256": canonical_record_hash([row["messages"] for row in converted]),
        }
        if message_format == "single-user":
            split_receipts[split]["source_prompt_messages_sha256"] = canonical_record_hash(
                [row["messages"][:-1] for row in records[split]])
    payloads["grader.json"] = _json_bytes(grader_config())
    manifest = {
        "schema_version": 1,
        "status": "offline_prepared_not_submitted",
        "pack": "a-code",
        "model_intent": "gpt-oss-120b",
        "technique": "reinforcement",
        "reference": REFERENCE,
        "source_pack_manifest_sha256": hash_file(pack / "manifest.json"),
        "source_sha256": source_hashes,
        "prepared_splits": split_receipts,
        "evaluation": {split: {"source": f"data/packs/a-code/{split}.jsonl",
                                "rows": len(records[split]), "sha256": source_hashes[f"{split}.jsonl"],
                                "prompt_messages_sha256": canonical_record_hash([row["messages"][:-1] for row in records[split]])}
                       for split in ("test", "realistic")},
        "split_isolation": {"overlaps": isolation["overlaps"], "record_counts": isolation["record_counts"]},
        "grader": {"name": "fsi_exact_code", "type": "python", "source_sha256": hashlib.sha256(GRADER_SOURCE.encode()).hexdigest()},
        "output_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in payloads.items()},
        "limitations": ["Offline preparation does not prove service support, access, quota or model quality.",
                        "Synthetic and realistic rows are agent-authored; neither is human gold.",
                        "No evaluation rows or model-generated labels are used for training."],
    }
    if message_format == "single-user":
        manifest["training_message_transform"] = {
            "name": "single-user",
            "input_roles": ["system", "user"],
            "output_roles": ["user"],
            "content_rule": "system.content + separator + user.content",
            "separator": "\n\n",
            "applies_to": ["train", "val"],
            "text_preserved": True,
            "evaluation_messages_unchanged": True,
            "reason": "Native Managed RFT rejected system messages; pinned countdown uses one user message.",
            "reference": REFERENCE,
        }
        manifest["limitations"].append(
            "Training instruction roles differ from the original frozen inference prompts; "
            "all text is retained, but behavior may differ. Service acceptance requires a live receipt.")
    payloads["manifest.json"] = _json_bytes(manifest)
    for name, content in payloads.items():
        destination = out / name
        if destination.is_symlink() or (destination.exists() and destination.read_bytes() != content):
            raise ValueError(f"Refusing to replace a different existing artifact: {name}")
    out.mkdir(parents=True, exist_ok=True)
    for name, content in payloads.items():
        destination = out / name
        if not destination.exists():
            with destination.open("xb") as stream:
                stream.write(content)
    return manifest


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/lab02-preview/trackA")
    parser.add_argument("--message-format", choices=("original", "single-user"), default="original",
                        help="Opt-in training-only role conversion; use a new output directory.")
    args = parser.parse_args(argv)
    manifest = prepare(args.output_dir, message_format=args.message_format)
    print(json.dumps({"status": manifest["status"], "prepared_splits": manifest["prepared_splits"],
                      "evaluation": manifest["evaluation"]}, indent=2))


if __name__ == "__main__":
    main()
