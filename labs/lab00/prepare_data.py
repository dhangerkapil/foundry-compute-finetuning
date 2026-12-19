"""Prepare the frozen Lab 0 Banking77 benchmark without model-generated data.

Source and licence: https://github.com/PolyAI-LDN/task-specific-datasets
Run from the repository root: python labs/lab00/prepare_data.py
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata
import urllib.request

from fsi_ft.data import (
    hash_file,
    read_jsonl,
    sft_record,
    validate_jsonl,
    validate_split_isolation,
    write_jsonl,
)

ROOT = Path(__file__).resolve().parents[2]
REVISION = "57ec275d8078af65b7731c2a98be812d844a6d6b"
SEED = 20261210
SOURCE_BASE = f"https://raw.githubusercontent.com/PolyAI-LDN/task-specific-datasets/{REVISION}"
SOURCE_HASHES = {
    "categories.json": "53261da888122daf2d120d925458631d9619e15d82e56052e7a42e535ce32b63",
    "LICENSE": "7e7170e3cebf88a9f60c7b8421418323c09304da1af4d5e90f4da1dc1c8a2661",
    "test.csv": "d12d6e3bc4c3103966ae786dc435913c0c563dfa328f5a3646d0e62cfeeb474d",
    "train.csv": "b06e26ac675513959a63135f11b94ea7786ed02da65db93a5650d8838cbc664b",
}
CONTACT_PATTERNS = (
    re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"),
    re.compile(r"https?://", re.I),
    re.compile(r"(?<!\d)\d(?:[ -]?\d){7,}(?!\d)"),
)


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalized(text: str) -> str:
    """Ignore case, Unicode punctuation and repeated whitespace for deduplication."""
    without_punctuation = "".join(character for character in text.casefold()
                                  if not unicodedata.category(character).startswith("P"))
    return " ".join(without_punctuation.split())


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8", newline="\n")


def source_url(name: str) -> str:
    return f"{SOURCE_BASE}/{'banking_data/' if name != 'LICENSE' else ''}{name}"


def verify_sources(source_dir: Path, *, download: bool = False) -> dict:
    """Fail closed on unexpected source bytes, including cached files."""
    source_dir.mkdir(parents=True, exist_ok=True)
    sources = {}
    for name, expected in SOURCE_HASHES.items():
        path = source_dir / name
        if not path.exists() and download:
            request = urllib.request.Request(source_url(name), headers={"User-Agent": "fsi-ft-lab00"})
            with urllib.request.urlopen(request, timeout=60) as response:
                content = response.read()
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f"Downloaded source hash mismatch: {name}")
            path.write_bytes(content)
        if not path.exists():
            raise FileNotFoundError(f"Missing pinned source {name}; pass --download to fetch it")
        actual = hash_file(path)
        if actual != expected:
            raise ValueError(f"Source hash mismatch: {name}; expected {expected}, got {actual}")
        sources[name] = {"url": source_url(name), "sha256": actual, "bytes": path.stat().st_size}
    return sources


def load_rows(source_dir: Path, split: str, labels: list[str]) -> list[dict]:
    rows = []
    with (source_dir / f"{split}.csv").open(encoding="utf-8", newline="") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            if row["category"] not in labels or not row["text"].strip():
                raise ValueError("Unexpected source label or empty source text")
            rows.append({"input": row["text"], "gold": row["category"],
                         "source_id": f"banking77:{split}:{index:05d}"})
    return rows


def quotas(labels: list[str], total: int, split: str) -> dict[str, int]:
    quotient, remainder = divmod(total, len(labels))
    ordered = sorted(labels, key=lambda label: digest(f"{SEED}:{split}:{label}"))
    return {label: quotient + (position < remainder) for position, label in enumerate(ordered)}


def select(rows: list[dict], labels: list[str], total: int, split: str,
           seen: set[str]) -> tuple[list[dict], dict]:
    selected = []
    excluded = Counter()
    wanted = quotas(labels, total, split)
    for label in labels:
        candidates = sorted((row for row in rows if row["gold"] == label),
                            key=lambda row: digest(f"{SEED}:{split}:{row['source_id']}"))
        count = 0
        for row in candidates:
            identity = normalized(row["input"])
            if identity in seen:
                excluded["duplicate_or_already_selected"] += 1
                continue
            if any(pattern.search(row["input"]) for pattern in CONTACT_PATTERNS):
                excluded["contact_or_long_number_heuristic"] += 1
                continue
            selected.append(row)
            seen.add(identity)
            count += 1
            if count == wanted[label]:
                break
        if count != wanted[label]:
            raise ValueError(f"Insufficient unique eligible rows for {split}/{label}")
    # Stable interleaving avoids a class-block order in uploaded training files.
    selected.sort(key=lambda row: digest(f"{SEED}:order:{split}:{row['source_id']}"))
    return selected, {"count": len(selected), "per_label": dict(sorted(Counter(
        row["gold"] for row in selected).items())), "skipped_candidates": dict(excluded)}


def input_text(row: dict) -> str:
    if "input" in row:
        return row["input"]
    return next(message["content"] for message in row["messages"] if message["role"] == "user")


def build(source_dir: Path, output_dir: Path, *, download: bool = False) -> dict:
    sources = verify_sources(source_dir, download=download)
    labels = sorted(json.loads((source_dir / "categories.json").read_text(encoding="utf-8")))
    if len(labels) != 77 or len(set(labels)) != 77:
        raise ValueError("Expected exactly 77 unique labels")
    source_train = load_rows(source_dir, "train", labels)
    source_test = load_rows(source_dir, "test", labels)
    if len(source_train) != 10003 or len(source_test) != 3080:
        raise ValueError("Unexpected upstream split sizes")
    prompt = ("Classify the banking customer query into exactly one label from the list below.\n"
              "Return only the label exactly as written. Do not explain your answer.\n"
              "Allowed labels:\n" + "\n".join(labels) + "\n")
    seen: set[str] = set()
    train, train_summary = select(source_train, labels, 1001, "train", seen)
    validation, val_summary = select(source_train, labels, 200, "validation", seen)
    test, test_summary = select(source_test, labels, 300, "test", seen)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "prompt.txt").write_text(prompt, encoding="utf-8", newline="\n")
    write_json(output_dir / "labels.json", labels)
    for split, rows in (("train", train), ("validation", validation)):
        write_jsonl(output_dir / f"{split}.jsonl", [
            sft_record(row["input"], row["gold"], system=prompt) for row in rows])
    write_jsonl(output_dir / "test.jsonl", [{"id": f"lab00-test-{index:03d}",
                "input": row["input"], "gold": row["gold"], "source_id": row["source_id"]}
               for index, row in enumerate(test, 1)])
    # The access probe is explicitly a training subset, never another split.
    write_jsonl(output_dir / "v2_probe.jsonl", read_jsonl(output_dir / "train.jsonl")[:10])
    membership = [{"split": split, "row": index, "source_id": row["source_id"],
                   "input_sha256": digest(row["input"]), "gold": row["gold"]}
                  for split, rows in (("train", train), ("validation", validation), ("test", test))
                  for index, row in enumerate(rows, 1)]
    write_jsonl(output_dir / "split-membership.jsonl", membership)
    reports = {}
    for name in ("train", "validation", "v2_probe"):
        report = validate_jsonl(output_dir / f"{name}.jsonl").require_valid().to_dict()
        report["path"] = f"{name}.jsonl"
        reports[name] = report
    test_schema = {"type": "object", "required": ["id", "input", "gold", "source_id"],
                   "properties": {"id": {"type": "string", "minLength": 1},
                                  "input": {"type": "string", "minLength": 1},
                                  "gold": {"enum": labels}, "source_id": {"type": "string"}},
                   "additionalProperties": False}
    report = validate_jsonl(output_dir / "test.jsonl", validate_messages=False,
                            schema=test_schema).require_valid().to_dict()
    report["path"] = "test.jsonl"
    reports["test"] = report
    paths = {name: output_dir / f"{name}.jsonl" for name in ("train", "validation", "test")}
    # The callable deliberately gives SFT and evaluation records one input shape.
    for check, key in (("exact_inputs", input_text),
                       ("normalized_inputs", lambda row: normalized(input_text(row)))):
        isolation = validate_split_isolation(paths, key=key)
        isolation["splits"] = {name: f"{name}.jsonl" for name in paths}
        reports[check] = isolation
    source_ids = [row["source_id"] for row in membership]
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("A source row was assigned more than once")
    reports["source_id_isolation"] = {"unique": len(set(source_ids)), "rows": len(source_ids),
                                       "overlaps": []}
    reports["limitations"] = ["Credential and contact-pattern scans are heuristics, not a PII certification.",
                              "Exact and normalized input checks do not detect every semantic paraphrase."]
    write_json(output_dir / "validation.json", reports)
    artifacts = ("train.jsonl", "validation.jsonl", "test.jsonl", "v2_probe.jsonl", "labels.json",
                 "prompt.txt", "split-membership.jsonl", "validation.json")
    manifest = {"dataset": "Banking77", "dataset_type": "benchmark", "licence": "CC-BY-4.0",
                "source_revision": REVISION, "source_files": sources, "source_retrieved_utc_date": "2026-12-10", "seed": SEED,
                "generator": "labs/lab00/prepare_data.py", "generator_version": 2,
                "generator_sha256": hash_file(__file__),
                "source_rows": {"train": len(source_train), "test": len(source_test)},
                "splits": {"train": train_summary, "validation": val_summary, "test": test_summary},
                "selection": "SHA-256 rank by seed/split/source_id; balanced quotas; train then validation then test; Unicode punctuation removal, casefold and whitespace normalization for global deduplication; contact/long-number exclusion",
                "probe": {"path": "v2_probe.jsonl", "rows": 10, "relationship": "first 10 training rows"},
                "training_data_origin": "Published dataset labels and text only; no model outputs",
                "artifacts": {name: {"sha256": hash_file(output_dir / name),
                                       "bytes": (output_dir / name).stat().st_size} for name in artifacts}}
    write_json(output_dir / "manifest.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=ROOT / "data/lab00/source")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/lab00")
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned source files")
    args = parser.parse_args()
    manifest = build(args.source_dir, args.output_dir, download=args.download)
    print(json.dumps({"counts": {key: value["count"] for key, value in manifest["splits"].items()},
                      "test_sha256": manifest["artifacts"]["test.jsonl"]["sha256"],
                      "prompt_sha256": manifest["artifacts"]["prompt.txt"]["sha256"]}, indent=2))


if __name__ == "__main__":
    main()
