"""Verify the UC2-B workshop inputs for a local development rehearsal."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from . import splits


CONTRACT = "data/packs/b-code/hillclimb/contract.json"
SEALED = "data/packs/b-code/sealed-v3/"
MANIFEST = "data/packs/SEALED-V3.sha256"
PUBLIC_SPLITS = ("optimizer", "train", "validation", "development")


def _public_inventory(root: Path, frozen: dict) -> dict:
    """Derive an explicitly incomplete inventory. Never create or read a sealed row."""
    body = dict(frozen)
    claimed = body.pop("contract_sha256")
    canonical = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    if (hashlib.sha256(canonical.encode()).hexdigest() != claimed
            or claimed != "ad03b6900be38373507bfd834dff6fccbdbc0554d1d074ea0a59061a23c2f4b2"):
        raise ValueError("The frozen UC2-B contract changed")

    readme = SEALED + "README.md"
    if (not (root / readme).read_text(encoding="utf-8").strip()
            or any(p.name != "README.md" and p.suffix != ".sha256" for p in (root / SEALED).iterdir())):
        raise ValueError("Expected only the public description and hashes for the sealed final")
    manifest = (root / MANIFEST).read_bytes()
    if hashlib.sha256(manifest).hexdigest() != "042592694899c1238a6495aeef45f8b0b04437cef90d139a7150b52371e158ed":
        raise ValueError("The current sealed-v3 hash list changed")
    hashes = {name: digest for digest, name in (line.split() for line in manifest.decode().splitlines())}
    final = body["splits"]["sealed_final"]
    metadata = SEALED + "sealed.meta.jsonl"
    if (hashes[final["path"]] != final["sha256"]
            or hashes[metadata] != body["source_sha256"][metadata]):
        raise ValueError("Sealed-final hashes differ from the UC2-B contract")

    sources = {k: v for k, v in body["source_sha256"].items() if not k.startswith(SEALED)}
    for name in (CONTRACT, MANIFEST, readme):
        sources[name] = hashlib.sha256((root / name).read_bytes()).hexdigest()
    # No five-way isolation claim for a rehearsal that can read only four inputs.
    return {
        "schema_version": 1, "status": "incomplete", "missing_splits": ["sealed_final"],
        "splits": {k: body["splits"][k] for k in PUBLIC_SPLITS}, "source_sha256": sources,
        "provenance": {"pack": "b-code", "development_dataset_type": "synthetic",
                       "schema_limitation": body["provenance"]["schema_limitation"],
                       "original_contract_sha256": claimed, "sealed_final_reference_sha256": final["sha256"]},
    }


def rehearsal_contract(root: Path, relative: str = CONTRACT) -> tuple[dict, dict]:
    """Require the complete contract except for the published UC2-B rehearsal."""
    root = Path(root).resolve()
    contract = json.loads((root / relative).read_bytes())
    record = root / "PUBLISHED-COPY.json"
    if relative != CONTRACT or not record.is_file():
        return contract, splits.verify_contract(contract, root=root)
    if json.loads(record.read_bytes()).get("kind") != "published_copy_neutral_relabel":
        raise ValueError("Unrecognized published workshop")
    inventory = _public_inventory(root, contract)
    checked = splits.verify_contract(inventory, root=root, required_splits=PUBLIC_SPLITS)
    inventory["contract_sha256"] = checked["contract_sha256"]
    return inventory, {**checked, "sealed_final": "hash reference only, rows unavailable"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    contract, checked = rehearsal_contract(Path.cwd())
    splits.write_contract(args.output, contract)
    print(json.dumps(checked, indent=2))


if __name__ == "__main__":
    main()
