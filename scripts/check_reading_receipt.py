"""Verify the 17 December 2026 reading record from the public workshop files.

Use the verification checkout, the matching delivery and its full restore.
The verifier is offline. It reads only fixed filenames, never a path supplied
by a report row. No original copies or build environment are required.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re


MANIFEST = "34930ed9db6d45d5701dff8c01916898124a5544eac05e665d2c043c77dcc95d"
TABLE = "f73cfb92a3752d53ccd1f54c72fabd30abb2f86cadb8a0aa8b06503b61e50fb1"
INDEX = "core/files.json.gz"
PUBLICATION = "PUBLISHED-COPY.json"
COUNTS = {"direct": 50, INDEX: 17, PUBLICATION: 4}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate key or publication path")
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=unique)


def checked(raw, metadata):
    require(len(raw) == metadata["bytes"] and sha(raw) == metadata["sha256"], "File differs from its index")
    return raw


def resolve_row(path, item, index, published):
    """Resolve a digest only from the same path in a verified public record."""
    row = dict(item)
    pair = row.pop("pair_sha256")
    source = "direct"
    if "raw_sha256_from" in row:
        ref = row.pop("raw_sha256_from")
        require("raw_sha256" not in row and isinstance(ref, dict), "Missing or ambiguous reference")
        source = ref.get("file")
        require(source in (INDEX, PUBLICATION), "Unknown record")
        collection = "provenance.changed" if source == INDEX else "files"
        require(ref == {"file": source, "collection": collection, "path": path, "field": "source_sha256"},
                "Reference must select the same report and source digest")
        delivered = index["files"][path]["sha256"]
        if source == INDEX:
            origin = index["provenance"]["changed"][path]
            require(origin.get("original_copy_omitted_reason") and "original_copy" not in origin
                    and origin["delivered_sha256"] == row["reading_sha256"] == delivered,
                    "Unverified report transformation")
        else:
            origin = published[path]
            require(origin["replacements"] == {"build-plan-path": 1}
                    and origin["published_sha256"] == delivered, "Unverified HTML transformation")
        row["raw_sha256"] = origin["source_sha256"]
    require(set(row) == {"raw_sha256", "reading_sha256", "substitutions", "origin"}
            and row["origin"] in ("notebook", "fixed-clock rebuild"), "Unexpected report fields")
    raw, reading = row["raw_sha256"], row["reading_sha256"]
    require(all(re.fullmatch("[a-f0-9]{64}", h) for h in (raw, reading))
            and sha(bytes.fromhex(raw + reading)) == pair, "Report digest pair differs")
    require(type(row["substitutions"]) is int and row["substitutions"] == int(raw != reading),
            "Incorrect substitution count")
    return row, source


def verify(packet: Path, workshop: Path, receipts: Path):
    """Return the complete literal table after checking both proof records."""
    manifest_bytes = (packet / "core/WORKSHOP.json").read_bytes()
    require(sha(manifest_bytes) == MANIFEST, "Wrong workshop manifest")
    manifest = parse(manifest_bytes)
    packed = checked((packet / INDEX).read_bytes(), manifest["bootstrap"]["files.json.gz"])
    index = parse(gzip.decompress(packed))
    publication = checked((workshop / PUBLICATION).read_bytes(), index["files"][PUBLICATION])
    published = unique([(item["path"], item) for item in parse(publication)["files"]])

    summary = parse((receipts / "validation-split.json").read_bytes())
    record = (receipts / "rebuild-reading.json").read_bytes()
    require(sha(record) == summary["separate_receipts_sha256"]["rebuild-reading.json"]
            == summary["validation"]["reading_proof_sha256"], "Reading record has changed")
    proof = parse(record)
    binding = proof["raw_hashes"]
    require(proof["status"] == summary["status"] == "passed"
            and proof["source_revision"] == summary["source_revision"] == manifest["source_revision"]
            == index["provenance"]["source_revision"]
            and proof["manifest_sha256"] == summary["manifest_sha256"] == MANIFEST
            and binding["index_sha256"] == sha(packed) and binding["publication_sha256"] == sha(publication),
            "Unpinned reading record")

    counts = Counter()
    rows = {}
    for path, item in proof["files"].items():
        rows[path], source = resolve_row(path, item, index, published)
        counts[source] += 1
    require(dict(counts) == binding["counts"] == COUNTS, "Unexpected digest sources")
    encoded = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    require(len(rows) == 71 and sum(row["substitutions"] for row in rows.values())
            == proof["substitutions"] == proof["changed_files"] == 44 and proof["unchanged_files"] == 27
            and sha(encoded.encode("utf-8")) == binding["literal_rows_sha256"] == TABLE, "Wrong reconstructed table")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, required=True, help="Folder containing core and the supplement")
    parser.add_argument("--workshop", type=Path, required=True, help="Restored workshop folder")
    parser.add_argument("--receipts", type=Path, default=Path(__file__).resolve().parents[1] / "evidence/packaging")
    args = parser.parse_args()
    try:
        rows = verify(args.packet, args.workshop, args.receipts)
    except (OSError, ValueError, KeyError, TypeError, EOFError) as error:
        parser.error(str(error))
    print(f"Verified {len(rows)} raw and reading digest pairs. Table SHA-256 {TABLE}.")


if __name__ == "__main__":
    main()
