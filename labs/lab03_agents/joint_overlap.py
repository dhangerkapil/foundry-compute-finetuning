"""Scores-only overlap check of the Lab 3B joint rows against the realistic and sealed files (for their reviewer).

Run from the repository root by the sealed sets' reviewer (agent_b) or the lead, never by the joint rows'
author (O8, O14):
    python -m labs.lab03_agents.joint_overlap

It prints, for each file, only its row count and how many joint-row inputs it shares
(``fsi_ft.splits.input_identity``). It prints no text, id or label from any file.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "harness") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness"))

from fsi_ft.splits import input_identity  # noqa: E402

JOINT = [ROOT / "data/packs/a-extract/joint-3b" / f"{split}.jsonl" for split in ("optimizer", "development")]
GUARDED = [f"data/packs/{pack}/{rel}" for pack in ("a-extract", "a-code")
           for rel in ("realistic.jsonl", "sealed-v2/sealed.jsonl", "sealed-v3/sealed.jsonl")]


def identities(path: Path) -> list[str]:
    return [input_identity(json.loads(line)) for line in path.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()]


def main():
    joint = {key for path in JOINT for key in identities(path)}
    out = {"joint_rows": len(joint), "files": {}}
    for rel in GUARDED:
        path = ROOT / rel
        if not path.exists():
            out["files"][rel] = "absent"
            continue
        keys = identities(path)
        out["files"][rel] = {"rows": len(keys), "overlap_with_joint_rows": len(joint & set(keys))}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
