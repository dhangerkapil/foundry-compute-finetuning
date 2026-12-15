"""Prepare prospective, schema-matched HC-4 development packets for F740.

This creates draft data only. It never changes an evaluation policy, scores a
model, trains one, or rewrites an existing split. The original five splits,
including legacy development, are read by isolation code to exclude duplicate
inputs. Sealed items are never displayed or used to choose labels or difficulty.

    .venv/Scripts/python.exe labs/hc4/prepare_data.py --all --check
    .venv/Scripts/python.exe labs/hc4/prepare_data.py --all

Run full preparation as an AgentBus durable job. The lead must accept the
prospective amendment before the new contract is used for HC-4 gates.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

from fsi_ft import splits

SEED = 20261214
COUNT = 300
SCRIPT = "labs/hc4/prepare_data.py"
PACKS = splits.PATTERN_PACKS


def enabled(root: Path) -> bool:
    cli = Path(os.environ.get("LOCALAPPDATA", "")) / "AgentBus/bin/agentbus.cmd"
    command = str(cli) if cli.is_file() else shutil.which("agentbus")
    if command is None:
        return False
    return subprocess.run([command, "is-enabled", str(root)], capture_output=True,
                          timeout=30).returncode == 0


def _jsonl(rows: list[dict]) -> bytes:
    return ("".join(json.dumps(row, sort_keys=True, ensure_ascii=False,
                               separators=(",", ":"), allow_nan=False) + "\n"
                    for row in rows)).encode("utf-8")


def _readme(pack: str, counts: dict[str, int], original: dict) -> bytes:
    families = "\n".join(f"| {name} | {count} |" for name, count in sorted(counts.items()))
    text = f"""# {pack}: prospective packet development split

Status: **draft amendment for F740**. Lead authorization is required before this
contract replaces the HC-3 development mapping in a gate. This preparation does
not score a model or change an existing gate result.

## Learn

The [HC-3 contract](../hillclimb/contract.json) mapped development to legacy
single-document examples while optimizer, training, validation and final data
used round-3 packets. This prospective amendment supplies {COUNT} new development
packets using the same schemas and family proportions as round-3 training. It is
prepared before HC-4 model results are used to select any package, following the
[five-split contract](../../../../docs/HILLCLIMB_API.md#data-and-measurement-contract).

Labels are computed by the existing seeded generators. No model supplies labels
or paraphrases. These are synthetic examples, not human gold. No existing label,
dataset, contract, prompt or schema is changed. Sealed input identities are read
only by isolation code; sealed content does not determine new examples.

The seed is `{SEED}`. Each RNG stream uses
`hc4|development|pack|subtask|index|attempt`. Only an exact normalized input
collision causes a retry. The check excludes every original split, including
the legacy development file, and also excludes duplicates within this new set.
Lexical disjointness does not prove semantic independence or eliminate shared
generator structure. A realistic sealed comparison remains required.

| Family | Development rows |
|---|---|
{families}

The new [contract](contract.json) keeps the original optimizer, train, validation
and sealed-final paths, seeds and hashes. It also keeps all original provenance
source bindings and adds the preparation script and development metadata. The
original contract identity is `{original['contract_sha256']}`.

## Do

1. **Do this.** From the repository root, run
   `python labs/hc4/prepare_data.py --pack {pack} --check`.
   [The preparation function](../../../../labs/hc4/prepare_data.py) generates in
   memory and runs the existing generator validators.
   **You should see.** A draft summary with {COUNT} rows, zero validation problems
   and the expected family counts. **What just happened.** Data was regenerated
   without writing files or calling a model. **If it goes wrong.** Investigate
   the validation error; do not change gold labels to obtain a passing score.
2. **Do this.** Run `python labs/hc4/prepare_data.py --pack {pack}` to create the
   draft files. **You should see.** `development.jsonl`,
   `development.meta.jsonl`, `contract.json` and this README.
   **What just happened.** The writer created new artifacts and verified the
   five splits. Identical files are reusable; different existing bytes are
   refused. **If it goes wrong.** Preserve existing files and inspect the mismatch.
3. **Do this.** After the lead accepts the prospective amendment, verify with
   `python -m fsi_ft.splits --verify data/packs/{pack}/hc4/contract.json --root .`.
   **You should see.** Five verified splits. **What just happened.** Hashes,
   normalized membership and bound sources were rechecked. **If it goes wrong.**
   Stop gate admission and resolve the changed input or source.

## Sources

- [Workshop data contract](../../../../docs/PLAN.md#v25-gates-and-data-contract).
- [HC-3 original contract](../hillclimb/contract.json).
- [Round-3 generator](../../../generators/fsi_data/round3/build.py).
- [HC-4 preparation](../../../../labs/hc4/prepare_data.py).
"""
    return text.encode("utf-8")


def prepare_pack(pack: str, *, root: Path = ROOT, check: bool = False) -> dict:
    """Generate fixed draft data, preserving every existing artifact's bytes."""
    root = Path(root).resolve()
    if pack not in PACKS:
        raise ValueError("Unknown pattern pack")
    folder = root / "data/packs" / pack
    original_path = folder / "hillclimb/contract.json"
    original = json.loads(original_path.read_text(encoding="utf-8"))
    verified = splits.verify_contract(original, root=root)
    old_paths = {name: root / original["splits"][name]["path"] for name in splits.SPLIT_NAMES}
    # Evaluation code extracts normalized user-input hashes, never sealed answers.
    identities = splits._isolate(old_paths)
    seen = {key for values in identities.values() for key in values}
    original_count = len(seen)
    build, derive_rng = splits._load_generators(root)
    generators, validators = build.registry(only={pack})
    counts = build.allocate(COUNT, build.PACKS[pack])
    train_manifest = json.loads(old_paths["train"].with_name("manifest.json").read_text(encoding="utf-8"))
    expected_train = build.allocate(original["splits"]["train"]["rows"], build.PACKS[pack])
    if train_manifest["subtask_counts"]["train"] != expected_train:
        raise ValueError("Generator family proportions differ from the frozen training pack")

    records, metadata = [], []
    collisions = 0
    for subtask, count in sorted(counts.items()):
        generator = generators[pack, subtask]
        prompt = build.system_prompt(pack, subtask)
        for index in range(count):
            for attempt in range(build.MAX_ATTEMPTS):
                rng = derive_rng(SEED, "hc4", "development", pack, subtask, str(index), str(attempt))
                item = generator(rng)
                row = build.chat_record(prompt, item["text"], item["target"])
                identity = splits.input_identity(row)
                if identity not in seen:
                    seen.add(identity)
                    break
                collisions += 1
            else:
                raise ValueError(f"No independent input after {build.MAX_ATTEMPTS} draws: {pack}/{subtask}/{index}")
            metadata.append({"id": f"{pack}-hc4-development-{len(metadata):04d}", "pack": pack,
                             "split": "hc4-development", "subtask": subtask,
                             "renderer": item["renderer"], "target": item["target"],
                             "meta": item["meta"], "_text": item["text"]})
            records.append(row)
    problems = build.validate_rows(pack, metadata, validators)
    if problems:
        # Report validator descriptions only, never input packets or sealed items.
        raise ValueError("Generated development validation failed: " + "; ".join(problems[:10]))
    actual_counts = dict(Counter(row["subtask"] for row in metadata))
    if len(records) != COUNT or actual_counts != counts or len(seen) != original_count + COUNT:
        raise ValueError("Generated row count, family proportions or input isolation changed")
    visible_metadata = [{key: value for key, value in row.items() if key != "_text"} for row in metadata]
    outputs = {
        "development.jsonl": _jsonl(records),
        "development.meta.jsonl": _jsonl(visible_metadata),
        "README.md": _readme(pack, counts, original),
    }
    summary = {"pack": pack, "status": "draft_validated_in_memory" if check else "draft_created",
               "rows": COUNT, "seed": SEED, "subtask_counts": counts,
               "validation_problems": 0, "normalized_collisions_retried": collisions,
               "excluded_existing_inputs": original_count,
               "original_contract_sha256": verified["contract_sha256"],
               "sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in outputs.items()},
               "gate_authorization": "pending lead acceptance of the prospective F740 amendment"}
    if check:
        return summary

    output = folder / "hc4"
    # Refuse differing existing draft files before any write in this pack.
    for name, raw in outputs.items():
        path = output / name
        if path.exists() and path.read_bytes() != raw:
            raise ValueError("Refusing to rewrite existing draft: " + path.relative_to(root).as_posix())
    for name, raw in outputs.items():
        splits._freeze(output / name, raw)
    paths = dict(old_paths, development=output / "development.jsonl")
    seeds = {name: original["splits"][name]["seed"] for name in splits.SPLIT_NAMES}
    seeds["development"] = SEED
    source_paths = set(original.get("source_sha256", {}))
    source_paths.update((original_path.relative_to(root).as_posix(), SCRIPT,
                         (output / "development.meta.jsonl").relative_to(root).as_posix()))
    provenance = dict(original.get("provenance", {}))
    provenance.update({
        "schema_generation": "round3",
        "development_mapping": "Prospective HC-4 packet development for F740; original legacy development preserved and excluded from generation.",
        "development_dataset_type": "synthetic",
        "development_generator": "fsi_data.round3.build.registry",
        "development_generator_version": build.GENERATOR_VERSION,
        "development_rng_namespace": "hc4|development|pack|subtask|index|attempt",
        "development_validation_problems": 0,
        "development_subtask_counts": counts,
        "development_source_contract_sha256": verified["contract_sha256"],
        "development_original_path": original["splits"]["development"]["path"],
        "development_original_sha256": original["splits"]["development"]["sha256"],
        "development_amendment": "Draft F740 schema/task-distribution correction prepared prospectively, before selecting from HC-4 model results; no original gold edits.",
        "schema_limitation": "All five splits use native round-3 schemas. Shared generator structure still limits synthetic-to-realistic generalization.",
        "gate_authorization": "pending lead acceptance of the prospective F740 amendment",
    })
    contract = splits.build_contract(paths, seeds, root=root, sources=sorted(source_paths), provenance=provenance)
    for path, digest in original.get("source_sha256", {}).items():
        if contract["source_sha256"][path] != digest:
            raise ValueError("Original provenance source changed during generation: " + path)
    for name in splits.SPLIT_NAMES:
        if name != "development" and contract["splits"][name] != original["splits"][name]:
            raise ValueError("An unchanged split differs from the original contract: " + name)
    splits.write_contract(output / "contract.json", contract)
    new_verified = splits.verify_contract(contract, root=root)
    summary["contract_sha256"] = new_verified["contract_sha256"]
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--pack", choices=PACKS)
    selection.add_argument("--all", action="store_true")
    parser.add_argument("--check", action="store_true", help="Generate and validate in memory without writing draft files")
    args = parser.parse_args()
    if not enabled(ROOT):
        raise SystemExit("AgentBus disabled or unavailable; no generation started")
    for pack in PACKS if args.all else (args.pack,):
        print(json.dumps(prepare_pack(pack, check=args.check), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
