"""The five-split contract for the MAI-3 hill-climb (T92), frozen once the sealed split exists.

| Split | File | Source |
|---|---|---|
| optimizer | hillclimb/optimizer.jsonl | build_optimizer.py (fxfwd, feeeng) |
| train | hillclimb/train.jsonl | T79 train (83) followed by the reserve train tasks (30) |
| validation | validation.jsonl | T79 calibration split (20) |
| development | test.jsonl | T79 frozen test split (40), decision D5 |
| sealed_final | path from the sealed author's manifest | written blind to the optimizer author (D3) |

Every RFT rung trains on the contract's one train split, so the D4 fallback
needs no second contract. The development slices come from a metadata sidecar,
test.meta.jsonl, whose `subtask` is the codebase; it is written next to the
frozen file without changing it. Splits are generated in SHA-256 order, not
from a random generator, so every split seed is 0.

    .venv/Scripts/python.exe labs/mai03/contract.py                    # sidecar and train file only
    .venv/Scripts/python.exe labs/mai03/contract.py --sealed <path>    # also freeze the contract and the policy

The evaluation policy is frozen with the contract, before any development
measurement (P0). Its limits come from the RFT rules and the descriptive
validation calibration only, never from a development score.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT / "harness") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness"))

from fsi_ft import splits  # noqa: E402

PACK = ROOT / "data" / "packs" / "mai-code-repair-r2"
HILL = PACK / "hillclimb"
META = PACK / "test.meta.jsonl"
TRAIN = HILL / "train.jsonl"
CONTRACT = HILL / "contract.json"
POLICY_DIR = ROOT / "evidence" / "v2" / "hc6" / "policy"
# Calibration on validation (evidence/v2/hc6/calibration.json): p95 episode 184.3 s; about USD 2.98 for 33
# accepted repairs (hosting plus tokens, SPEND.md), USD 0.09 each. The limits leave room for a slower or wordier
# candidate without letting one through that costs several times more per accepted repair.
POLICY = {"metric": "repair_reward", "quality_target": 1, "minimum_gain": 0,
          "pass_threshold": 0.5,  # the T79 RFT pass threshold (agent_loop.PASS_THRESHOLD)
          "agent": True, "sla": {"max_cost_per_accepted_usd": 0.5, "max_latency_p95_seconds": 300},
          "escalation_flags": {"applicable": False,
                               "reason": "Code repair has no escalation flag labels in the bound development metadata"},
          "seed": 42, "n_resamples": 10000}
SOURCES = ("labs/lab04/r2/build_pack.py", "labs/lab04/r2/repo_grader.py", "labs/mai03/build_optimizer.py",
           "data/packs/mai-code-repair-r2/manifest.json", "data/packs/mai-code-repair-r2/test.meta.jsonl",
           "data/packs/mai-code-repair-r2/hillclimb/optimizer-manifest.json")
PROVENANCE = {
    "pack": "mai-code-repair-r2",
    "development_dataset_type": "synthetic",
    "sealed_final_dataset_type": "synthetic",
    "development_mapping": "T79's frozen test.jsonl, the RFT validation file of T79 main2 (decision D5).",
    "labels": "Workshop codebases with seeded defects; hidden unit tests written from each SPEC.md by AI agents; none is human gold.",
    "seed_note": "Splits are assigned and composed in SHA-256 order (build_pack.py, build_optimizer.py), with no random generator; seeds are 0.",
    "train_note": "T79 train followed by the optimizer codebases' reserve train tasks; no bug site is shared with any other split.",
    "sealed_note": "sealed_final is written by a second author, blind to the optimizer and training-data author, and checked by a third reviewer; the optimizer author never opens it (D3).",
}


def _write_once(path, content):
    if path.exists():
        if path.read_bytes() != content:
            raise SystemExit(path.name + " exists with different bytes; it is never replaced")
        return False
    path.write_bytes(content)
    return True


def _rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_inputs():
    """Write the development metadata sidecar and the combined train file (idempotent)."""
    meta = [{"id": r["id"], "subtask": r["codebase"], "n_bugs": r["n_bugs"], "multi_file": r["multi_file"]}
            for r in _rows(PACK / "test.jsonl")]
    wrote_meta = _write_once(META, "".join(json.dumps(m, sort_keys=True) + "\n" for m in meta).encode("utf-8"))
    train = (PACK / "train.jsonl").read_bytes() + (HILL / "train_reserve.jsonl").read_bytes()
    wrote_train = _write_once(TRAIN, train)
    return {"meta_rows": len(meta), "train_rows": len(_rows(TRAIN)), "wrote": [p.name for p, w in
            ((META, wrote_meta), (TRAIN, wrote_train)) if w]}


def paths(sealed):
    return {"optimizer": HILL / "optimizer.jsonl", "train": TRAIN, "validation": PACK / "validation.jsonl",
            "development": PACK / "test.jsonl", "sealed_final": Path(sealed)}


def build(sealed, extra_sources=()):
    """The contract object, in memory. Never prints or returns any sealed row."""
    return splits.build_contract({k: v for k, v in paths(sealed).items()}, {k: 0 for k in splits.SPLIT_NAMES},
                                 root=ROOT, provenance=PROVENANCE, sources=SOURCES + tuple(extra_sources))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sealed", help="the sealed_final JSONL inside the repository (git-ignored until G6)")
    parser.add_argument("--sealed-manifest", help="the sealed author's committed SHA-256 manifest, bound as a source")
    args = parser.parse_args(argv)
    print(json.dumps(write_inputs()))
    if not args.sealed:
        print(json.dumps({"contract": "waiting for the sealed split (D3)"}))
        return
    contract = build(args.sealed, [args.sealed_manifest] if args.sealed_manifest else [])
    splits.write_contract(CONTRACT, contract)
    policy = splits.freeze_evaluation_policy(contract, root=ROOT, output=POLICY_DIR, policy=POLICY)
    print(json.dumps({"contract_sha256": contract["contract_sha256"], "policy_sha256": policy["policy_sha256"],
                      "slices": sorted(policy["slice_cases"]),
                      "rows": {k: v["rows"] for k, v in contract["splits"].items()}}))


if __name__ == "__main__":
    main()
