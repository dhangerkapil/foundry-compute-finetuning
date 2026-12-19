"""Offline, immutable preparation of the all-label Track A RFT pilot.

Select one existing training row per (subtask, code), using seed 20261211.
No feasibility-report input, model-generated labels, Azure calls or uploads.
The complete original validation and frozen evaluation sets are retained.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile

from fsi_ft.data import canonical_record_hash, hash_file, read_jsonl
from labs.lab02 import preview_rft

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261211
EXPECTED_IDS_SHA256 = "0ecf8a8b72255b04da20c5c249f1c34fcabe79a5fb3660ff765a13e224fd1da8"


def ids_sha(ids: list[str]) -> str:
    return hashlib.sha256(("\n".join(ids) + "\n").encode("utf-8")).hexdigest()


def write_immutable(directory: Path, payloads: dict[str, bytes]) -> None:
    for name, content in payloads.items():
        path = directory / name
        if path.is_symlink() or (path.exists() and path.read_bytes() != content):
            raise ValueError(f"Refusing to replace a different existing artifact: {name}")
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in payloads.items():
        path = directory / name
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(content)


def prepare(output_dir: Path, *, pack_dir: Path | None = None) -> dict:
    """Revalidate frozen sources and independently reconstruct the exact pilot."""
    pack = (pack_dir or ROOT / "data/packs/a-code").resolve()
    data_root, out = pack.parent.parent, Path(output_dir).resolve()
    if out.is_relative_to(data_root) or data_root.is_relative_to(out):
        raise ValueError("Output must be separate from the source data directory")
    with tempfile.TemporaryDirectory(prefix="fsi-rft-pilot-") as temporary:
        full_dir = Path(temporary) / "full"
        full = preview_rft.prepare(full_dir, pack_dir=pack, message_format="single-user")
        converted = read_jsonl(full_dir / "train.rft.jsonl")
        source = read_jsonl(pack / "train.jsonl")
        metadata = read_jsonl(pack / "train.meta.jsonl")
        groups = defaultdict(list)
        for i, item in enumerate(metadata):
            groups[(item["subtask"], item["target"]["code"])].append(i)
        expected = set()
        for subtask in preview_rft.SUBTASKS:
            schema = json.loads((data_root / f"schemas/a-code.{subtask}.schema.json").read_text(encoding="utf-8"))
            expected.update((subtask, code) for code in schema["properties"]["code"]["enum"])
        if set(groups) != expected:
            raise ValueError("Frozen training data does not cover every schema label")
        selected = []
        counts = []
        for (subtask, code), indices in sorted(groups.items()):
            chosen = min(indices, key=lambda i: (
                hashlib.sha256(f"{SEED}|{subtask}|{code}|{metadata[i]['id']}".encode("utf-8")).hexdigest(),
                metadata[i]["id"]))
            selected.append(chosen)
            counts.append({"subtask": subtask, "code": code, "source_rows": len(indices), "selected_rows": 1})
        original_ids = [item["id"] for item in metadata]
        selected_ids = [metadata[i]["id"] for i in selected]
        if pack_dir is None:
            if (len(original_ids) != 1000 or len(selected_ids) != 364
                    or full["prepared_splits"]["val"]["rows"] != 100
                    or {s: v["rows"] for s, v in full["evaluation"].items()} != {"test": 300, "realistic": 20}
                    or ids_sha(selected_ids) != EXPECTED_IDS_SHA256):
                raise ValueError("Pilot differs from the reviewed 1000-to-364 frozen selection")
        selected_rows = [converted[i] for i in selected]
        payloads = {
            "train.rft.jsonl": preview_rft._jsonl_bytes(selected_rows),
            "val.rft.jsonl": (full_dir / "val.rft.jsonl").read_bytes(),
            "grader.json": (full_dir / "grader.json").read_bytes(),
            "selected-train-ids.json": preview_rft._json_bytes({"original_source_ids": original_ids,
                                                                "selected_ids": selected_ids}),
            "label-counts.json": preview_rft._json_bytes(counts),
        }
        manifest = deepcopy(full)
        manifest["experiment"] = "all_label_feasibility_pilot"
        manifest["original_preparation_manifest_sha256"] = hash_file(full_dir / "manifest.json")
        manifest["original_prepared_splits"] = deepcopy(full["prepared_splits"])
        manifest["original_output_sha256"] = deepcopy(full["output_sha256"])
        manifest["subset_selection"] = {
            "seed": SEED, "stratum": ["subtask", "target.code"], "rows_per_stratum": 1,
            "algorithm": "Sorted (subtask,code); select minimum (SHA256(UTF8(seed|subtask|code|id)).hexdigest(),id) in each stratum.",
            "source_training_rows": len(original_ids), "selected_training_rows": len(selected_ids),
            "source_ids_sha256": ids_sha(original_ids), "selected_ids_sha256": ids_sha(selected_ids),
            "ids_digest_encoding": "UTF8(newline-joined IDs plus final newline)",
            "ids_file": "selected-train-ids.json", "per_label_counts_file": "label-counts.json",
            "all_schema_labels_covered": True, "duplicated_source_rows": False,
            "source_taxonomy_rows": dict(sorted(Counter(item["subtask"] for item in metadata).items())),
            "selected_taxonomy_rows": dict(sorted(Counter(metadata[i]["subtask"] for i in selected).items())),
            "source_unknown_rows": sum(item["target"]["code"] == "UNKNOWN" for item in metadata),
            "selected_unknown_rows": sum(metadata[i]["target"]["code"] == "UNKNOWN" for i in selected),
            "runtime_estimate": None,
        }
        manifest["prepared_splits"]["train"] = {
            "rows": len(selected_rows), "source_ids_sha256": canonical_record_hash(selected_ids),
            "prompt_messages_sha256": canonical_record_hash([row["messages"] for row in selected_rows]),
            "source_prompt_messages_sha256": canonical_record_hash([source[i]["messages"][:-1] for i in selected]),
        }
        manifest["original_split_isolation"] = deepcopy(full["split_isolation"])
        manifest["split_isolation"]["record_counts"]["train"] = len(selected_rows)
        manifest["output_sha256"] = {name: hashlib.sha256(content).hexdigest() for name, content in payloads.items()}
        manifest["limitations"].extend([
            "This is a feasibility pilot, not a representative training sample or a completed quality comparison.",
            "Label coverage sampling changes the original taxonomy mix and UNKNOWN frequency.",
            "No observed service step time supports a runtime estimate for this subset.",
            "Validation retains all original 100 rows; test and realistic retain the frozen 300 and 20 rows with original inference prompts.",
        ])
        payloads["manifest.json"] = preview_rft._json_bytes(manifest)
        write_immutable(out, payloads)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/lab02-preview/trackA-pilot-v3")
    parser.add_argument("--evidence-dir", type=Path)
    args = parser.parse_args()
    manifest = prepare(args.output_dir)
    if args.evidence_dir:
        names = ("manifest.json", "grader.json", "selected-train-ids.json", "label-counts.json")
        write_immutable(args.evidence_dir.resolve(), {name: (args.output_dir / name).read_bytes() for name in names})
    print(json.dumps({"status": manifest["status"], "prepared_splits": manifest["prepared_splits"],
                      "subset_selection": manifest["subset_selection"]}, indent=2))


if __name__ == "__main__":
    main()
