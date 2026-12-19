"""Freeze fictional mailroom receipt dates from case IDs, never gold labels.

This envelope is a separate workshop simulation. It does not infer when any
letter actually arrived. Rebuilding produces the same mapping for the frozen
pack; the runner hashes it and compares its IDs to the source cases.
"""
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "data/workflow/complaint-ingress.json"


def generate():
    records = {}
    for split in ("val", "test", "realistic"):
        path = ROOT / "data/packs/b-extract" / f"{split}.meta.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["subtask"] != "complaint":
                continue
            offset = int(hashlib.sha256(row["id"].encode()).hexdigest()[:8], 16) % 20
            records[row["id"]] = {"received_date": (date(2027, 1, 4) + timedelta(days=offset)).isoformat(),
                                  "source": "fictional mailroom receipt; code-generated from case ID", "simulated": True}
    return {"version": 1, "purpose": "Exercise receipt-driven clocks; not an observed receipt or legal applicability decision",
            "method": "2027-01-04 plus first eight SHA256(id) hex digits modulo 20 calendar days; no gold fields or flags read",
            "records": records}


def main():
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(generate(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Frozen {len(generate()['records'])} simulated receipt envelopes")


if __name__ == "__main__":
    main()
