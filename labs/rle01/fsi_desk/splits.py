"""Five HC-3 splits for the FSI Intake Desk, with equal counts per bucket.

Each split maps to the workshop's five-split contract (docs/HILLCLIMB_API.md):
optimizer, train, validation, development (the HC-4 prospective packets) and
sealed (sealed-v3, read only by evaluation code). Cases are chosen by a seeded
hash of their id, so the selection never depends on model results. Sealed-v3
meta carries no linked code gold, so the sealed split is empty and reported as
a gap; the paired evaluation uses development.

Banking (3C complaints) has no linked code gold in the extraction packs, and
3B settlement rows have none either (see the grader-validation evidence), so
those rows raise GoldGap and the bucket is reported empty rather than guessed.

    python -m labs.rle01.fsi_desk.splits --out evidence/v2/rle/splits.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from . import cases, desk

SEED = 20261214
SOURCES = {"optimizer": "hillclimb/optimizer", "train": "round3/train", "validation": "round3/val",
           "development": "hc4/development", "sealed": "sealed-v3/sealed"}
# Cases per bucket. Insurance splits its share equally between FNOL and submissions.
PER_BUCKET = {"optimizer": 24, "train": 128, "validation": 32, "development": 32, "sealed": 24}
SUBTASKS = {"payments_capital_markets": {"a-extract": ("dispute", "settlement")},
            "banking": {"b-extract": ("complaint",)},
            "insurance": {"b-extract": ("fnol", "submission")}}


def _rank(case_id, split):
    return hashlib.sha256(f"{SEED}|{split}|{case_id}".encode()).hexdigest()


def _rows(pack, stem):
    base = cases.ROOT / "data" / "packs" / pack
    rows = (base / f"{stem}.jsonl").read_text(encoding="utf-8").splitlines()
    metas = (base / f"{stem}.meta.jsonl").read_text(encoding="utf-8").splitlines()
    rows, metas = [r for r in rows if r.strip()], [m for m in metas if m.strip()]
    if len(rows) != len(metas):
        raise ValueError(f"{pack}/{stem}: rows and meta lines differ in count")
    return rows, [json.loads(m) for m in metas]


def _sha(pack, stem):
    base = cases.ROOT / "data" / "packs" / pack
    return {f"data/packs/{pack}/{stem}{suffix}": hashlib.sha256((base / f"{stem}{suffix}").read_bytes()).hexdigest()
            for suffix in (".jsonl", ".meta.jsonl")}


def _draw(split, pack, subtask, n, gaps):
    """The first n buildable cases of one subtask, in seeded-hash order."""
    rows, metas = _rows(pack, SOURCES[split])
    order = sorted((i for i, m in enumerate(metas) if m["subtask"] == subtask),
                   key=lambda i: _rank(metas[i]["id"], split))
    out = []
    for i in order:
        if len(out) == n:
            break
        try:
            out.append(cases.build_task(json.loads(rows[i]), metas[i]))
        except cases.GoldGap:
            gaps[subtask] = gaps.get(subtask, 0) + 1
    return out


def build_split(split):
    """Task records for one split, plus its per-bucket counts and gold gaps."""
    tasks, counts, gaps = [], {}, {}
    if split == "sealed":
        return tasks, {bucket: 0 for bucket in SUBTASKS}, {"all": "sealed-v3 meta has no linked code gold"}
    for bucket, packs in SUBTASKS.items():
        got = []
        for pack, subtasks in packs.items():
            buildable = [s for s in subtasks if s not in ("settlement", "complaint")]
            for s in subtasks:
                if s not in buildable:
                    gaps[s] = "no linked code gold"
            for k, s in enumerate(buildable):
                share = PER_BUCKET[split] // len(buildable) + (1 if k < PER_BUCKET[split] % len(buildable) else 0)
                got += _draw(split, pack, s, share, gaps)
        counts[bucket] = len(got)
        tasks += got
    filled = [n for n in counts.values() if n]
    if len(set(filled)) > 1:
        raise ValueError(f"{split}: unequal bucket counts {counts}")
    return tasks, counts, gaps


def manifest():
    out = {"what": "FSI Intake Desk five-split manifest (T102)", "seed": SEED,
           "grader_version": desk.GRADER_VERSION, "grader_fingerprint_sha256": desk.grader_fingerprint(),
           "per_bucket_target": PER_BUCKET, "splits": {},
           "freeze": "Grader version and these ids are frozen before R0. Sealed is never used for selection or tuning.",
           "banking_gap": ("3C complaints carry no linked code gold in the round-3 extraction packs, so banking "
                           "is empty in every split. The pilot runs on two buckets until a joint generator exists.")}
    for split in SOURCES:
        tasks, counts, gaps = build_split(split)
        files = {}
        for pack in ("a-extract", "b-extract"):
            files.update(_sha(pack, SOURCES[split]))
        out["splits"][split] = {"source": SOURCES[split], "files_sha256": files, "counts_by_bucket": counts,
                                "gold_gaps": gaps, "case_ids": [t["case_id"] for t in tasks]}
    return out


def load(split, manifest_path=None, *, check_grader=True):
    """Rebuild a frozen split from its manifest ids (checks file hashes first).

    check_grader (default on) refuses to load when the imported grader's
    version or source fingerprint differs from the frozen manifest, because the
    hidden gold is rebuilt with the current rules.
    """
    path = Path(manifest_path or cases.ROOT / "evidence" / "v2" / "rle" / "splits.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    if check_grader:
        current = (desk.GRADER_VERSION, desk.grader_fingerprint())
        frozen_id = (data.get("grader_version"), data.get("grader_fingerprint_sha256"))
        if current != frozen_id:
            raise ValueError(f"grader {current[0]} ({current[1][:12]}) differs from the frozen "
                             f"{frozen_id[0]} ({str(frozen_id[1])[:12]}); refreeze before a live run")
    frozen = data["splits"][split]
    for rel, digest in frozen["files_sha256"].items():
        if hashlib.sha256((cases.ROOT / rel).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{rel} changed since the split was frozen")
    wanted = set(frozen["case_ids"])
    by_id = {}
    for pack in ("a-extract", "b-extract"):
        rows, metas = _rows(pack, SOURCES[split])
        for row, meta in zip(rows, metas):
            if meta["id"] in wanted:
                by_id[meta["id"]] = cases.build_task(json.loads(row), meta)
    return [by_id[i] for i in frozen["case_ids"]]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    data = manifest()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v["counts_by_bucket"] for k, v in data["splits"].items()}))


if __name__ == "__main__":
    main()
