"""Write or check the SHA-256 manifest of the sealed-v3 sets (task T81).

    python scripts/sealed_v3_hashes.py          # check data/packs/SEALED-V3.sha256, exit 1 on any mismatch
    python scripts/sealed_v3_hashes.py --write  # author only, at the freeze or after a logged gold fix

Reads only file bytes, never item content, so it is safe for anyone to run.

Version history: data/packs/SEALED-V3.0.sha256 keeps the hashes of the first freeze
(commit 4704025). SEALED-V3.1.sha256 keeps version 3.1 (commit 99cd587), and SEALED-V3.2.sha256
keeps version 3.2 (commit 92dfd37). SEALED-V3.sha256 holds the current version (3.3, a third
pre-scoring reissue for review-round-3 findings).
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "packs" / "SEALED-V3.sha256"
PACKS = ["a-extract", "a-code", "b-extract", "b-code"]
FILES = ["src.jsonl", "sealed.jsonl", "sealed.meta.jsonl"]


def entries() -> list[tuple[str, str]]:
    out = []
    for pack in PACKS:
        for name in FILES:
            rel = f"data/packs/{pack}/sealed-v3/{name}"
            out.append((hashlib.sha256((ROOT / rel).read_bytes()).hexdigest(), rel))
    return out


def main() -> int:
    current = entries()
    if "--write" in sys.argv:
        MANIFEST.write_text("".join(f"{h}  {p}\n" for h, p in current), encoding="utf-8", newline="\n")
        print(f"wrote {MANIFEST.relative_to(ROOT)} ({len(current)} files)")
        return 0
    expected = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, p = line.split(maxsplit=1)
            expected[p.strip()] = h
    bad = [p for h, p in current if expected.get(p) != h]
    for p in bad:
        print(f"MISMATCH {p}")
    print("PASS" if not bad else f"FAIL ({len(bad)} files)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
