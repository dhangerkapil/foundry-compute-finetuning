"""Prove that no sealed-v2 or sealed-v3 item reaches a public export tree (task T97, F1066).

    python scripts/check_sealed_absent.py --source <source clone> --export <export tree>
    python scripts/check_sealed_absent.py --source <source clone> --export <export tree> --self-test

1. Verifies each source sealed file against the pinned current manifests only,
   data/packs/SEALED-V2.sha256 and data/packs/SEALED-V3.sha256. The historical lists
   (SEALED-V3.0/3.1/3.2) describe earlier revisions and are never accepted here.
2. From those verified bytes, in memory, derives the canonical-JSON hash of every row and the
   set of every row's input text (the last user message, or an "input" field).
3. Walks every .json, .jsonl and .jsonl.gz / .json.gz file in the export tree, hashes each row
   and each nested object, and fails on any row-hash match or exact input match. It also fails
   if any file other than README.md or *.sha256 sits under a sealed-v2 or sealed-v3 segment.
4. --self-test copies one sealed row into a temporary copy of one exported JSONL file and
   requires the check to fail on it.

Prints counts only, never item content. Exit 0 = absent, 1 = found or a manifest mismatch.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

PINNED = ["data/packs/SEALED-V2.sha256", "data/packs/SEALED-V3.sha256"]
SEALED_SEGMENTS = {"sealed-v2", "sealed-v3"}
ALLOWED_NAMES = {"README.md"}


def canonical(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def row_inputs(row) -> list[str]:
    out = []
    if isinstance(row, dict):
        if isinstance(row.get("input"), str):
            out.append(row["input"])
        msgs = row.get("messages")
        if isinstance(msgs, list):
            for m in msgs:
                if isinstance(m, dict) and m.get("role") == "user" and isinstance(m.get("content"), str):
                    out.append(m["content"])
    return [s for s in out if s.strip()]


def load_sealed(source: Path) -> tuple[set[str], set[str], int, int]:
    hashes: set[str] = set()
    inputs: set[str] = set()
    files = rows = 0
    for manifest in PINNED:
        for line in (source / manifest).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, rel = line.split(None, 1)
            data = (source / rel.strip()).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise SystemExit(f"FAIL manifest mismatch: {rel.strip()} vs {manifest}")
            files += 1
            for raw in data.decode("utf-8").splitlines():
                if not raw.strip():
                    continue
                row = json.loads(raw)
                rows += 1
                hashes.add(canonical(row))
                inputs.update(row_inputs(row))
    return hashes, inputs, files, rows


def iter_objects(obj):
    yield obj
    if isinstance(obj, dict):
        for v in obj.values():
            if isinstance(v, (dict, list)):
                yield from iter_objects(v)
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, (dict, list)):
                yield from iter_objects(v)


def read_text(path: Path) -> str | None:
    name = path.name.lower()
    try:
        if name.endswith(".gz"):
            return gzip.decompress(path.read_bytes()).decode("utf-8", errors="replace")
        return path.read_text(encoding="utf-8", errors="replace")
    except (OSError, EOFError, gzip.BadGzipFile):
        return None


def parse_docs(text: str, jsonl: bool):
    if not jsonl:
        try:
            yield json.loads(text)
            return
        except json.JSONDecodeError:
            pass
    for line in text.splitlines():
        line = line.strip()
        if line:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def eligible(path: Path) -> bool:
    n = path.name.lower()
    return n.endswith((".json", ".jsonl", ".json.gz", ".jsonl.gz"))


def scan(export: Path, hashes: set[str], inputs: set[str]) -> dict:
    report = {"files": 0, "objects": 0, "path_hits": [], "row_hits": [], "input_hits": []}
    for path in export.rglob("*"):
        if not path.is_file() or ".git" in path.relative_to(export).parts or "node_modules" in path.parts:
            continue
        rel = path.relative_to(export).as_posix()
        parts = set(path.relative_to(export).parts[:-1])
        if parts & SEALED_SEGMENTS and path.name not in ALLOWED_NAMES and not path.name.endswith(".sha256"):
            report["path_hits"].append(rel)
        if not eligible(path):
            continue
        text = read_text(path)
        if text is None:
            continue
        report["files"] += 1
        jsonl = ".jsonl" in path.name.lower()
        for doc in parse_docs(text, jsonl):
            for obj in iter_objects(doc):
                report["objects"] += 1
                if canonical(obj) in hashes:
                    report["row_hits"].append(rel)
                    break
                hit = next((s for s in row_inputs(obj) if s in inputs), None)
                if hit is not None:
                    report["input_hits"].append(rel)
                    break
    for key in ("path_hits", "row_hits", "input_hits"):
        report[key] = sorted(set(report[key]))
    return report


def self_test(source: Path, export: Path, hashes: set[str], inputs: set[str]) -> bool:
    target = next((p for p in sorted(export.rglob("*.jsonl")) if ".git" not in p.parts and not (set(p.parts) & SEALED_SEGMENTS)), None)
    if target is None:
        print("self-test: no exported jsonl to plant into")
        return False
    line = (source / "data/packs/a-code/sealed-v3/sealed.jsonl").read_text(encoding="utf-8").splitlines()[0]
    with tempfile.TemporaryDirectory() as tmp:
        planted = Path(tmp) / "export"
        dest = planted / target.relative_to(export)
        dest.parent.mkdir(parents=True)
        shutil.copyfile(target, dest)
        with dest.open("a", encoding="utf-8") as fh:
            fh.write("\n" + line + "\n")
        rep = scan(planted, hashes, inputs)
    caught = bool(rep["row_hits"])
    print(f"self-test: planted one sealed row into a copy of {target.relative_to(export).as_posix()}: {'detected' if caught else 'MISSED'}")
    shortest = min(inputs, key=len)
    with tempfile.TemporaryDirectory() as tmp:
        planted = Path(tmp) / "export"
        dest = planted / "capture" / "nested.json"
        dest.parent.mkdir(parents=True)
        doc = {"run": "self-test", "items": [{"messages": [{"role": "user", "content": shortest}, {"role": "assistant", "content": "self-test reply"}]}]}
        dest.write_text(json.dumps(doc), encoding="utf-8")
        rep = scan(planted, hashes, inputs)
    short_caught = bool(rep["input_hits"]) and not rep["row_hits"]
    print(f"self-test: planted the shortest sealed input ({len(shortest)} chars) in a new nested row: {'detected' if short_caught else 'MISSED'}")
    return caught and short_caught


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--export", type=Path, required=True)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    hashes, inputs, files, rows = load_sealed(a.source.resolve())
    print(f"sealed source: {files} files verified against {', '.join(PINNED)}; {rows} rows, {len(hashes)} row hashes, {len(inputs)} input texts")
    rep = scan(a.export.resolve(), hashes, inputs)
    print(f"export: {rep['files']} files, {rep['objects']} objects scanned; path hits {len(rep['path_hits'])}, row hits {len(rep['row_hits'])}, input hits {len(rep['input_hits'])}")
    for key in ("path_hits", "row_hits", "input_hits"):
        for rel in rep[key][:50]:
            print(f"  {key}: {rel}")
    ok = not (rep["path_hits"] or rep["row_hits"] or rep["input_hits"])
    if a.self_test:
        ok = self_test(a.source.resolve(), a.export.resolve(), hashes, inputs) and ok
    if a.json:
        a.json.write_text(json.dumps({"sealed_files": files, "sealed_rows": rows, **rep, "pass": ok}, indent=2), encoding="utf-8")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
