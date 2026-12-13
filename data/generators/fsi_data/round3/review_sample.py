"""Draw 10 items per pack (seeded) from the round-3 train and validation splits
for the 40-item realism review in data/REVIEW.md.

Usage (from data/generators): python -m fsi_data.round3.review_sample [--draw N] [--pack P ...] [--out FILE]
Each pack's draw is seeded on its own, so --pack gives the same items as the full draw.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .. import DEFAULT_SEED
from ..common import PACK_DIR, derive_rng, read_jsonl, write_text
from .build import GENERATOR_VERSION, PACKS

PER_PACK = 10


def sample(seed: int = DEFAULT_SEED, draw: int = 1, packs: list[str] | None = None) -> list[dict]:
    picked = []
    for pack in sorted(packs or PACKS):
        folder = PACK_DIR / pack / "round3"
        rows = []
        for split in ("train", "val"):
            chat = read_jsonl(folder / f"{split}.jsonl")
            meta = read_jsonl(folder / f"{split}.meta.jsonl")
            rows += [{"input": c["messages"][1]["content"], **m} for c, m in zip(chat, meta)]
        rng = derive_rng(seed, pack, "review", "round3", str(draw))
        picked += rng.sample(rows, PER_PACK)
    return picked


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draw", type=int, default=1)
    ap.add_argument("--pack", action="append", choices=sorted(PACKS))
    ap.add_argument("--out", type=Path, default=PACK_DIR / "review_sample_round3.md")
    args = ap.parse_args(argv)
    lines = [f"# Review sample, round 3 (generator {GENERATOR_VERSION})", "",
             f"10 items per pack from the round-3 train and validation splits, seed {DEFAULT_SEED}, draw {args.draw}. "
             "Verdicts are in data/REVIEW.md.", ""]
    for item in sample(draw=args.draw, packs=args.pack):
        m = item["meta"]
        lines += [f"## {item['id']} ({item['subtask']}, layout {m.get('layout')}, noise {', '.join(m.get('noise_ops', [])) or 'none'})",
                  "", "```text", item["input"], "```", "",
                  "Gold: `" + json.dumps(item["target"], ensure_ascii=False) + "`", ""]
        if m.get("rules"):
            lines += ["Rules outputs (code, not trained): `" + json.dumps(m["rules"], ensure_ascii=False) + "`", ""]
    write_text(args.out, "\n".join(lines))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
