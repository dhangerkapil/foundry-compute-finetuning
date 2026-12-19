"""Lossless evidence storage has explicit payload and container hash contracts."""
import gzip
import hashlib
import json
import zlib

import pytest

from fsi_ft import artifacts
from fsi_ft.data import hash_file


PAYLOAD = '{\r\n  "message": "caf\u00e9", "rows": [1, 2, 3]\r\n}\r\n'.encode("utf-8")


def test_gzip_roundtrip_preserves_exact_bytes_hash_and_has_deterministic_storage(tmp_path):
    first, second = tmp_path / "first.json", tmp_path / "second.json"
    first.write_bytes(PAYLOAD)
    second.write_bytes(PAYLOAD)
    before = hash_file(first)
    archives = [artifacts.compress_json(path, threshold=0) for path in (first, second)]
    assert archives[0].read_bytes() == archives[1].read_bytes()
    assert archives[0].read_bytes()[9] == 255  # Portable gzip OS header, including Python 3.12.
    assert gzip.decompress(archives[0].read_bytes()) == PAYLOAD
    for logical, stored in zip((first, second), archives, strict=True):
        assert not logical.exists()
        assert artifacts.resolve_json(logical) == stored
        assert artifacts.resolve_json(stored) == stored
        assert artifacts.json_exists(logical) and artifacts.json_exists(stored)
        for path in (logical, stored):
            assert artifacts.read_bytes(path) == PAYLOAD
            assert artifacts.read_json(path) == json.loads(PAYLOAD)
            assert artifacts.content_sha256(path) == before


def test_plain_file_precedes_fallback_but_explicit_gzip_uses_its_own_contents(tmp_path):
    logical = tmp_path / "run.json"
    stored = tmp_path / "run.json.gz"
    logical.write_bytes(b'{"source": "plain"}')
    stored.write_bytes(gzip.compress(b'{"source": "gzip"}', mtime=0))
    assert artifacts.resolve_json(logical) == logical
    assert artifacts.read_json(logical) == {"source": "plain"}
    assert artifacts.read_json(stored) == {"source": "gzip"}
    assert not artifacts.json_exists(tmp_path / "missing.json")
    with pytest.raises(FileNotFoundError):
        artifacts.read_json(tmp_path / "missing.json")


@pytest.mark.parametrize("conflict", [b"not a gzip stream", gzip.compress(b'{"other": 1}', mtime=0)])
def test_conflicting_archive_never_removes_or_changes_plain_input(tmp_path, conflict):
    logical = tmp_path / "run.json"
    stored = tmp_path / "run.json.gz"
    logical.write_bytes(PAYLOAD)
    stored.write_bytes(conflict)
    with pytest.raises(FileExistsError, match="Conflicting archive"):
        artifacts.compress_json(logical, threshold=0)
    assert logical.read_bytes() == PAYLOAD
    assert stored.read_bytes() == conflict


@pytest.mark.parametrize("replace_existing", [False, True])
def test_identical_existing_archive_can_finish_a_previously_interrupted_conversion(tmp_path, replace_existing):
    logical = tmp_path / "run.json"
    stored = tmp_path / "run.json.gz"
    logical.write_bytes(PAYLOAD)
    artifacts.compress_json(logical, threshold=0)
    encoded = stored.read_bytes()
    logical.write_bytes(PAYLOAD)
    assert artifacts.compress_json(logical, threshold=0, replace_existing=replace_existing) == stored
    assert stored.read_bytes() == encoded and not logical.exists()


def test_explicit_writer_can_atomically_replace_its_existing_archive(tmp_path):
    logical = tmp_path / "run.json"
    logical.write_bytes(b'{"version": 1}')
    stored = artifacts.compress_json(logical, threshold=0)
    original = stored.read_bytes()
    logical.write_bytes(PAYLOAD)
    assert artifacts.compress_json(logical, threshold=0, replace_existing=True) == stored
    assert stored.read_bytes() != original
    assert artifacts.read_bytes(stored) == PAYLOAD
    assert not logical.exists()
    assert sorted(path.name for path in tmp_path.iterdir()) == ["run.json.gz"]


def test_failed_replacement_preserves_existing_archive_and_changed_plain_source(tmp_path, monkeypatch):
    logical = tmp_path / "run.json"
    logical.write_bytes(b'{"version": 1}')
    stored = artifacts.compress_json(logical, threshold=0)
    previous = stored.read_bytes()
    logical.write_bytes(PAYLOAD)
    original_gzip_file = gzip.GzipFile
    changed = b'{"version": "concurrent writer"}'

    def concurrent_write(*args, **kwargs):
        logical.write_bytes(changed)
        return original_gzip_file(*args, **kwargs)

    monkeypatch.setattr(artifacts.gzip, "GzipFile", concurrent_write)
    with pytest.raises(RuntimeError, match="Source changed"):
        artifacts.compress_json(logical, threshold=0, replace_existing=True)
    assert stored.read_bytes() == previous
    assert logical.read_bytes() == changed
    assert sorted(path.name for path in tmp_path.iterdir()) == ["run.json", "run.json.gz"]


@pytest.mark.parametrize("damaged", [b"broken header", gzip.compress(PAYLOAD, mtime=0)[:-4]])
def test_corrupt_archive_fails_for_explicit_path_and_logical_fallback(tmp_path, damaged):
    logical = tmp_path / "run.json"
    stored = tmp_path / "run.json.gz"
    stored.write_bytes(damaged)
    for path in (logical, stored):
        for reader in (artifacts.read_bytes, artifacts.read_json, artifacts.content_sha256):
            with pytest.raises((gzip.BadGzipFile, EOFError, zlib.error)):
                reader(path)


def test_gzip_with_invalid_json_does_not_silently_return_an_empty_record(tmp_path):
    path = tmp_path / "invalid.json.gz"
    path.write_bytes(gzip.compress(b'{"incomplete":', mtime=0))
    with pytest.raises(json.JSONDecodeError):
        artifacts.read_json(path)


@pytest.mark.parametrize("threshold", [len(PAYLOAD), len(PAYLOAD) + 1])
def test_at_or_below_threshold_stays_plain(tmp_path, threshold):
    path = tmp_path / "small.json"
    path.write_bytes(PAYLOAD)
    assert artifacts.compress_json(path, threshold=threshold) == path
    assert path.read_bytes() == PAYLOAD
    assert not path.with_suffix(".json.gz").exists()


def test_source_change_during_compression_is_detected_without_removing_new_input(tmp_path, monkeypatch):
    path = tmp_path / "run.json"
    path.write_bytes(PAYLOAD)
    original_gzip_file = gzip.GzipFile
    changed = b'{"new": "writer result"}'

    def concurrent_write(*args, **kwargs):
        path.write_bytes(changed)
        return original_gzip_file(*args, **kwargs)

    monkeypatch.setattr(artifacts.gzip, "GzipFile", concurrent_write)
    with pytest.raises(RuntimeError, match="Source changed"):
        artifacts.compress_json(path, threshold=0)
    assert path.read_bytes() == changed


def test_data_hash_file_remains_an_exact_physical_file_hash(tmp_path):
    logical = tmp_path / "run.json"
    logical.write_bytes(PAYLOAD)
    assert hash_file(logical) == hashlib.sha256(PAYLOAD).hexdigest()
    stored = artifacts.compress_json(logical, threshold=0)
    assert hash_file(stored) == hashlib.sha256(stored.read_bytes()).hexdigest()
    assert hash_file(stored) != artifacts.content_sha256(stored)
    with pytest.raises(FileNotFoundError):
        hash_file(logical)


@pytest.fixture
def history(tmp_path):
    logical = tmp_path / "evidence/lab02/trackB/runs/base.json"
    logical.parent.mkdir(parents=True)
    logical.write_bytes(b'{"source": "current"}')
    old = b'{"source": "original"}'
    archive = tmp_path / "evidence/packaging/originals/evidence/lab02/trackB/runs/base.json.gz"
    archive.parent.mkdir(parents=True)
    archive.write_bytes(gzip.compress(old, mtime=0))
    expected = hashlib.sha256(old).hexdigest()
    record = {"logical_path": logical.relative_to(tmp_path).as_posix(),
              "original_path": archive.relative_to(tmp_path).as_posix(),
              "original_content_sha256": expected,
              "original_stored_sha256": hash_file(archive)}
    receipt = tmp_path / "evidence/packaging/compression.json"
    receipt.write_text(json.dumps({"files": [record]}), encoding="utf-8")
    return tmp_path, logical, archive, expected, receipt, record


def test_historical_resolution_is_explicit_and_does_not_change_current_hashes(history):
    root, logical, archive, expected, _, _ = history
    current_hash = artifacts.content_sha256(logical)
    assert artifacts.resolve_historical(logical, current_hash, root) == logical
    assert artifacts.resolve_historical(logical, expected, root) == archive
    assert artifacts.content_sha256(logical) == current_hash != expected
    assert artifacts.read_json(logical) == {"source": "current"}
    stored = artifacts.compress_json(logical, threshold=0)
    assert artifacts.resolve_historical(logical, current_hash, root) == stored
    assert artifacts.resolve_historical(logical, expected, root) == archive
    stored.unlink()
    assert artifacts.resolve_historical(logical, expected, root) == archive


@pytest.mark.parametrize("section", ["historical_manifests", "historical_documents"])
def test_explicit_historical_sections_are_supported(history, section):
    root, logical, archive, expected, receipt, record = history
    receipt.write_text(json.dumps({section: [record]}), encoding="utf-8")
    assert artifacts.resolve_historical(logical.relative_to(root), expected, root) == archive


@pytest.mark.parametrize("mutation", ["logical_path", "expected_hash", "absolute_archive", "escape_archive",
                                      "duplicate", "stored_hash", "content", "missing_archive", "bad_receipt"])
def test_historical_mapping_tampering_and_escapes_fail_closed(history, mutation):
    root, logical, archive, expected, receipt, record = history
    entries = [record]
    if mutation == "logical_path":
        record["logical_path"] = "evidence/another-lab/runs/base.json"
    elif mutation == "expected_hash":
        record["original_content_sha256"] = "0" * 64
    elif mutation == "absolute_archive":
        record["original_path"] = str(archive)
    elif mutation == "escape_archive":
        outside = root / "evidence/outside.json.gz"
        outside.write_bytes(archive.read_bytes())
        record["original_path"] = "evidence/packaging/originals/../../outside.json.gz"
    elif mutation == "duplicate":
        entries.append(dict(record))
    elif mutation == "stored_hash":
        record["original_stored_sha256"] = "0" * 64
    elif mutation == "content":
        archive.write_bytes(gzip.compress(b'{"changed": true}', mtime=0))
    elif mutation == "missing_archive":
        archive.unlink()
    value = [] if mutation == "bad_receipt" else {"files": entries}
    receipt.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(ValueError):
        artifacts.resolve_historical(logical, expected, root)


def test_historical_input_cannot_escape_root_even_with_a_matching_hash(history):
    root, _, _, _, _, _ = history
    outside = root.parent / (root.name + "-outside.json")
    outside.write_bytes(PAYLOAD)
    try:
        with pytest.raises(ValueError, match="inside the repository root"):
            artifacts.resolve_historical(outside, hashlib.sha256(PAYLOAD).hexdigest(), root)
    finally:
        outside.unlink()
