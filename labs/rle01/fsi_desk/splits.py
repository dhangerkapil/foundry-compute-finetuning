"""Five HC-3 splits for the FSI Intake Desk, with equal counts per bucket.

Each split maps to the workshop's five-split contract (docs/HILLCLIMB_API.md):
optimizer, train, validation, development (the HC-4 prospective packets) and
sealed (sealed-v3, read only by evaluation code). Cases are chosen by a seeded
hash of their id, so the selection never depends on model results. Sealed-v3
meta carries no linked code gold, so the sealed split is empty and reported as
a gap; the paired evaluation uses development.

3B settlement draws from the joint rows (T104 route (a), O61): T91's
joint-3b optimizer and development rows and T104's joint-3b-t104 train and
validation rows (labs/rle01/fsi_desk/joint3b.py). Each row's ingress is its
regenerated booking and SSI record. Payments and capital markets splits its
share equally between 3A disputes and 3B settlement.

Banking (3C complaints) takes fallback B, the same rule as T91 (lead decision
Q176): complaint rows carry no linked gold code, so each row's ingress is
regenerated (labs/rle01/fsi_desk/complaint3c.py) and the hidden gold ticket is
code-independent. Code accuracy is not measured for banking.

    python -m labs.rle01.fsi_desk.splits --out evidence/v2/rle/splits.json
"""
from __future__ import annotations

import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path

from . import cases, desk

SEED = 20261214
SOURCES = {"optimizer": "hillclimb/optimizer", "train": "round3/train", "validation": "round3/val",
           "development": "hc4/development", "sealed": "sealed-v3/sealed"}
# 3B joint rows per split (sealed has none).
JOINT = {"optimizer": "joint-3b/optimizer", "train": "joint-3b-t104/train", "validation": "joint-3b-t104/validation",
         "development": "joint-3b/development"}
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


# Code that regenerates ingress state (3B booking and SSI, 3C receipt dates)
# before the hidden ticket is rebuilt. Recorded for audit; the per-case digests
# below are what load() enforces.
REGEN_SOURCES = ("labs/rle01/fsi_desk/complaint3c.py", "labs/rle01/fsi_desk/joint3b.py",
                 "labs/rle01/fsi_desk/cases.py", "labs/lab03_agents/scenario.py")


def _regen_sha():
    return {rel: hashlib.sha256((cases.ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for rel in REGEN_SOURCES}


def task_digest(task):
    """SHA-256 of one built task: public packet and context, and hidden gold."""
    canon = json.dumps({"case_id": task["case_id"], "public": task["public"], "hidden": task["hidden"]},
                       sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


@lru_cache(maxsize=None)
def _joint_states(split):
    """Case id -> booking and SSI state for the split's 3B joint rows (byte-checked regeneration)."""
    if JOINT[split].startswith("joint-3b/"):
        from labs.lab03_agents import scenario
        return {k: v["state"] for k, v in scenario.settlement_joint_states(split).items()}
    from . import joint3b
    return joint3b.states(split)


def _source(split, subtask):
    return JOINT[split] if subtask == "settlement" else SOURCES[split]


def _build(row, meta, split):
    state = None
    if meta["subtask"] == "settlement" and split in JOINT:
        state = _joint_states(split).get(meta["id"])
    elif meta["subtask"] == "complaint":
        from . import complaint3c
        state = complaint3c.states(split).get(meta["id"])
    return cases.build_task(row, meta, state)


def _draw(split, pack, subtask, n, gaps):
    """The first n buildable cases of one subtask, in seeded-hash order."""
    rows, metas = _rows(pack, _source(split, subtask))
    order = sorted((i for i, m in enumerate(metas) if m["subtask"] == subtask),
                   key=lambda i: _rank(metas[i]["id"], split))
    out = []
    for i in order:
        if len(out) == n:
            break
        try:
            out.append(_build(json.loads(rows[i]), metas[i], split))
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
            buildable = [s for s in subtasks if s != "settlement" or split in JOINT]
            for s in subtasks:
                if s not in buildable:
                    gaps[s] = "no linked code gold"
            for k, s in enumerate(buildable):
                share = PER_BUCKET[split] // len(buildable) + (1 if k < PER_BUCKET[split] % len(buildable) else 0)
                got += _draw(split, pack, s, share, gaps)
        counts[bucket] = len(got)
        tasks += got
    filled = [n for n in counts.values() if n]
    if len(set(filled)) > 1 or len(filled) != len(counts):
        raise ValueError(f"{split}: unequal bucket counts {counts}")
    return tasks, counts, gaps


def manifest():
    out = {"what": "FSI Intake Desk five-split manifest (T102; 3B and 3C added by T104)", "seed": SEED,
           "grader_version": desk.GRADER_VERSION, "grader_fingerprint_sha256": desk.grader_fingerprint(),
           "per_bucket_target": PER_BUCKET, "splits": {},
           "freeze": "Grader version and these ids are frozen before R0. Sealed is never used for selection or tuning.",
           "joint_sources": {"settlement": JOINT},
           "banking_scoring": cases.FALLBACK_B_RULE,
           "banking_note": ("3C complaints take fallback B (Q176, as T91): ingress regenerated from scenario "
                            "state, gold ticket without its code-dependent fields, no coding component. "
                            "Code accuracy is not measured for banking.")}
    for split in SOURCES:
        tasks, counts, gaps = build_split(split)
        files = {}
        for pack in ("a-extract", "b-extract"):
            files.update(_sha(pack, SOURCES[split]))
        if split in JOINT:
            files.update(_sha("a-extract", JOINT[split]))
        out["splits"][split] = {"source": SOURCES[split], "files_sha256": files, "counts_by_bucket": counts,
                                "gold_gaps": gaps, "case_ids": [t["case_id"] for t in tasks],
                                "case_digests_sha256": {t["case_id"]: task_digest(t) for t in tasks}}
    out["regeneration_sources_sha256"] = _regen_sha()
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
    sources = [("a-extract", SOURCES[split]), ("b-extract", SOURCES[split])]
    if split in JOINT and data.get("joint_sources"):
        sources.append(("a-extract", JOINT[split]))
    for pack, rel in sources:
        rows, metas = _rows(pack, rel)
        for row, meta in zip(rows, metas):
            if meta["id"] in wanted:
                by_id[meta["id"]] = _build(json.loads(row), meta, split)
    digests = frozen.get("case_digests_sha256")
    if digests is None:
        raise ValueError(f"{split}: manifest has no case digests; refreeze before a live run")
    changed = [i for i in frozen["case_ids"] if task_digest(by_id[i]) != digests.get(i)]
    if changed:
        raise ValueError(f"{split}: {len(changed)} rebuilt cases differ from the frozen context or gold "
                         f"(first {changed[0]}); refreeze before a live run")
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
