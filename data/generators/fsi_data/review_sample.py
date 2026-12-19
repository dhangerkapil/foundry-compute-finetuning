"""Draw 10 random items per pack (seeded) for the realism review in data/REVIEW.md.

Usage (from data/generators): python -m fsi_data.review_sample [--round N] [--out FILE]
Rounds 1 and 2 used the same draw; --round 3 or later draws a fresh sample.
--round2-data draws from the round-2 train and validation splits (T77) instead;
add --variant c for the option C build in round2-c.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import DEFAULT_SEED, common
from .build import PACK_MODULES
from .round2 import VARIANTS

PER_PACK = 10


def sample(seed: int = DEFAULT_SEED, round_no: int = 1, round2_data: bool = False, variant: str = "a") -> list[dict]:
    picked = []
    for pack in sorted(PACK_MODULES):
        rows = []
        folder = common.PACK_DIR / pack / (VARIANTS[variant]["out"] if round2_data else "")
        for split in (("train", "val") if round2_data else ("train", "val", "test")):
            chat = common.read_jsonl(folder / f"{split}.jsonl")
            meta = common.read_jsonl(folder / f"{split}.meta.jsonl")
            rows += [{"input": c["messages"][1]["content"], **m} for c, m in zip(chat, meta)]
        if round2_data:
            rng = common.derive_rng(seed, pack, "review", "round2-data", str(round_no))
        elif round_no < 3:
            rng = common.derive_rng(seed, pack, "review")
        else:
            rng = common.derive_rng(seed, pack, "review", str(round_no))
        picked += rng.sample(rows, PER_PACK)
    return picked


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", type=int, default=1, dest="round_no")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--round2-data", action="store_true")
    ap.add_argument("--variant", choices=sorted(VARIANTS), default="a")
    args = ap.parse_args(argv)
    if args.out is None:
        args.out = common.ROOT / "packs" / ("review_sample_round2.md" if args.round2_data else "review_sample.md")
    lines = ["# Review sample", "", f"10 items per pack drawn with seed {DEFAULT_SEED} for review round {args.round_no}. "
             "Verdicts are in data/REVIEW.md.", ""]
    for item in sample(round_no=args.round_no, round2_data=args.round2_data, variant=args.variant):
        lines += [f"## {item['id']} ({item['subtask']}, {item['difficulty']}, {item['renderer']})", "",
                  "```text", item["input"], "```", "",
                  "Gold: `" + json.dumps(item["target"], ensure_ascii=False) + "`", "",
                  "Meta: `" + json.dumps(item["meta"], ensure_ascii=False) + "`", ""]
    common.write_text(args.out, "\n".join(lines))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
