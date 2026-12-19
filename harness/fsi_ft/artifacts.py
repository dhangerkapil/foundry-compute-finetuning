"""Read losslessly compressed JSON evidence without changing payload hashes.

Logical ``name.json`` paths remain accepted for historical receipts. New
storage manifests bind both the gzip bytes and the original JSON bytes.
"""
from __future__ import annotations

import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile
from typing import Any


def resolve_json(path: str | Path) -> Path:
    """Resolve a logical JSON path, preferring an explicitly present file."""
    path = Path(path)
    if path.is_file() or path.suffix == ".gz":
        return path
    compressed = path.with_name(path.name + ".gz")
    return compressed if compressed.is_file() else path


def json_exists(path: str | Path) -> bool:
    return resolve_json(path).is_file()


def read_bytes(path: str | Path) -> bytes:
    """Return original payload bytes, never the gzip container bytes."""
    actual = resolve_json(path)
    content = actual.read_bytes()
    return gzip.decompress(content) if actual.suffix == ".gz" else content


def read_json(path: str | Path) -> Any:
    return json.loads(read_bytes(path).decode("utf-8"))


def content_sha256(path: str | Path) -> str:
    """Hash original bytes so archived provenance remains verifiable."""
    return hashlib.sha256(read_bytes(path)).hexdigest()


def resolve_historical(path: str | Path, expected_sha256: str, root: str | Path) -> Path:
    """Resolve one hash-bound input without treating an old hash as current.

    Prefer matching current payload bytes. A differing payload may resolve only
    through an exact logical-path and original-hash entry in the packaging
    receipt. The returned archive must remain inside ``evidence/packaging/originals``.
    """
    root = Path(root).resolve()
    logical = Path(path)
    logical = (logical if logical.is_absolute() else root / logical).resolve()
    if not logical.is_relative_to(root):
        raise ValueError("Historical input must be inside the repository root")
    if (not isinstance(expected_sha256, str) or len(expected_sha256) != 64
            or any(c not in "0123456789abcdef" for c in expected_sha256)):
        raise ValueError("Expected a complete SHA-256 content hash")
    current = resolve_json(logical).resolve()
    if not current.is_relative_to(root):
        raise ValueError("Current artifact resolves outside the repository root")
    if current.is_file() and content_sha256(current) == expected_sha256:
        return current
    receipt_path = root / "evidence/packaging/compression.json"
    if not receipt_path.resolve().is_relative_to(root) or not receipt_path.is_file():
        raise ValueError("No verified historical artifact matches the expected hash")
    receipt = read_json(receipt_path)
    if not isinstance(receipt, dict):
        raise ValueError("Invalid historical artifact receipt")
    entries = []
    for key in ("files", "historical_manifests", "historical_documents"):
        values = receipt.get(key, [])
        if not isinstance(values, list) or any(not isinstance(v, dict) for v in values):
            raise ValueError("Invalid historical artifact receipt")
        entries.extend(values)
    relative = logical.relative_to(root).as_posix()
    matches = [entry for entry in entries if entry.get("logical_path") == relative
               and entry.get("original_content_sha256") == expected_sha256]
    if len(matches) != 1:
        raise ValueError("No unique verified historical artifact matches the expected hash")
    entry = matches[0]
    original = entry.get("original_path")
    if not isinstance(original, str) or Path(original).is_absolute():
        raise ValueError("Historical archive path must be repository-relative")
    archive = (root / original).resolve()
    originals = root / "evidence/packaging/originals"
    if not archive.is_relative_to(originals) or archive.suffix != ".gz":
        raise ValueError("Historical archive must stay inside evidence/packaging/originals")
    if not archive.is_file() or content_sha256(archive) != expected_sha256:
        raise ValueError("Historical archive content hash mismatch")
    stored_sha = entry.get("original_stored_sha256")
    if stored_sha is not None and hashlib.sha256(archive.read_bytes()).hexdigest() != stored_sha:
        raise ValueError("Historical archive stored hash mismatch")
    return archive


def compress_json(path: str | Path, *, threshold: int = 1_000_000,
                  replace_existing: bool = False) -> Path:
    """Replace a large JSON file with deterministic, byte-exact gzip storage.

    Call only after its writer has finished. A changed source is refused. An
    existing differing archive is refused unless its writer explicitly requests
    replacement. The source is removed only after verification and publication.
    """
    path = Path(path)
    if path.suffix != ".json":
        raise ValueError("Only .json files may be archived")
    if path.stat().st_size <= threshold:
        return path
    payload = path.read_bytes()
    json.loads(payload)
    target = path.with_name(path.name + ".gz")
    buffer = BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buffer, compresslevel=9, mtime=0) as archive:
        archive.write(payload)
    encoded = buffer.getvalue()
    if target.exists() and target.read_bytes() != encoded and not replace_existing:
        raise FileExistsError(f"Conflicting archive: {target}")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", prefix="." + target.name + ".",
                                         suffix=".tmp", dir=target.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(encoded)
        if gzip.decompress(temporary.read_bytes()) != payload or path.read_bytes() != payload:
            raise RuntimeError(f"Source changed while archiving: {path}")
        if target.exists() and target.read_bytes() != encoded and not replace_existing:
            raise FileExistsError(f"Conflicting archive: {target}")
        temporary.replace(target)
        path.unlink()
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return target
