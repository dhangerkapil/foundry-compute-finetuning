"""Prompt-token sensitivity check for the T106 serving eval.

On the managed chat route the server re-renders the split messages, so a turn's
server prompt tokens can differ from the environment's observation tokens
(``prompt_ids_exact`` false). This drops every episode with such a turn and
recomputes the paired comparisons with the eval's own bootstrap
(``run_route_a.paired``: 10,000 resamples, seed 20261215).

    python labs/rle01/mc2_sensitivity.py [--out evidence/v2/rle/mc2-serving]

Pure Python on the committed ledger: no network, no tokenizer.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "harness"))

DEFAULT_OUT = ROOT / "evidence/v2/rle/mc2-serving"


def mismatched(row: dict) -> bool:
    return any(t.get("prompt_ids_exact") is not True for t in row.get("turns") or [])


def analyse(rows: list[dict], paired) -> dict:
    by_arm: dict[str, list[dict]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)
    counts = {}
    for arm, items in by_arm.items():
        turns = [t for r in items if r.get("status") == "ok" for t in r.get("turns") or []]
        counts[arm] = {"episodes": len(items), "turns": len(turns),
                       "turns_mismatched": sum(t.get("prompt_ids_exact") is not True for t in turns),
                       "episodes_with_mismatch": sum(1 for r in items if r.get("status") == "ok" and mismatched(r))}
    kept = {arm: [r for r in items if r.get("status") == "ok" and not mismatched(r)] for arm, items in by_arm.items()}
    out = {"what": "Sensitivity check for paired-eval.json: episodes with any turn where the server's prompt_token_ids "
                   "differed from the environment's observation tokens (prompt_ids_exact not true) are excluded, then "
                   "case means and the case bootstrap are recomputed",
           "source": "episodes.jsonl", "script": "labs/rle01/mc2_sensitivity.py", "mismatch_counts": counts}
    for arm in sorted(a for a in kept if a != "base"):
        out[f"{arm}_vs_base_excluding_mismatched"] = paired(kept["base"], kept[arm])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    from labs.rle01.run_route_a import paired
    rows = [json.loads(line) for line in (args.out / "episodes.jsonl").read_text(encoding="utf-8").splitlines() if line]
    result = analyse(rows, paired)
    full = json.loads((args.out / "paired-eval.json").read_text(encoding="utf-8"))["paired"]
    same = {"step20": full["step20_vs_base"]["verdict"], "rlesmoke": full["rlesmoke_vs_base_descriptive"]["verdict"]}
    result["conclusion"] = ("Excluding the mismatched episodes does not change either verdict."
                            if all(result[f"{a}_vs_base_excluding_mismatched"]["verdict"] == v for a, v in same.items())
                            else "Excluding the mismatched episodes changes a verdict; see the rows above.")
    (args.out / "sensitivity.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
