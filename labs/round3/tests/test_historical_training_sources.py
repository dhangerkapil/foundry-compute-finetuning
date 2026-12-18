"""Completed-training provenance survives later helpers; live admission stays strict."""
import hashlib
import json
import subprocess

import pytest

from labs.round3 import candidate_lineage as lineage
from labs.round3 import resource_recovery as recovery


def git(root, *args):
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=root,
                          capture_output=True, check=True).stdout.strip().decode()


@pytest.fixture
def history(tmp_path):
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "config", "user.name", "Fixture")
    git(tmp_path, "config", "user.email", "fixture@example.invalid")
    hashes = {}
    for relative in recovery.ADMISSION_SOURCES:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(("original fixture " + relative).encode())
        hashes[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    for relative in (recovery.q79.AMENDMENT, recovery.q79.REGISTRATION):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"{}\n")
    git(tmp_path, "add", "--", *recovery.ADMISSION_SOURCES,
        recovery.q79.AMENDMENT, recovery.q79.REGISTRATION)
    git(tmp_path, "commit", "--quiet", "-m", "Original training sources")
    original = git(tmp_path, "rev-parse", "HEAD")
    amendment = {
        "source_hashes": hashes,
        "source_commits": {name: original for name in recovery.ADMISSION_SOURCES},
        "q79_amendment_sha256": hashlib.sha256(b"{}\n").hexdigest(),
        "original_preregistration_sha256": hashlib.sha256(b"{}\n").hexdigest(),
    }
    path = recovery.amendment_path(root=tmp_path)
    path.write_text(json.dumps(amendment), encoding="utf-8")
    (tmp_path / "harness/fsi_ft/jobs.py").write_bytes(b"later training helper\n")
    git(tmp_path, "add", "--", "harness/fsi_ft/jobs.py", path.relative_to(tmp_path).as_posix())
    git(tmp_path, "commit", "--quiet", "-m", "Later unrelated training helper")
    return tmp_path, amendment, original, git(tmp_path, "rev-parse", "HEAD")


def test_exact_historical_source_survives_later_working_source(history):
    root, amendment, original, _ = history
    name = "harness/fsi_ft/jobs.py"
    raw = lineage.historical_training_source(root, name, amendment["source_hashes"][name], original)
    assert raw == b"original fixture harness/fsi_ft/jobs.py"
    assert raw != (root / name).read_bytes()


@pytest.mark.parametrize("change", ["digest", "wrong_commit", "missing_commit", "blob_id", "revision_expression", "path"])
def test_historical_source_rejects_wrong_bytes_commit_or_path(history, change):
    root, amendment, original, latest = history
    name = "harness/fsi_ft/jobs.py"
    digest, commit = amendment["source_hashes"][name], original
    if change == "digest":
        digest = "0" * 64
    elif change == "wrong_commit":
        commit = latest
    elif change == "missing_commit":
        commit = "0" * 40
    elif change == "blob_id":
        commit = git(root, "rev-parse", original + ":" + name)
    elif change == "revision_expression":
        commit = "HEAD~1"
    else:
        name = "harness/fsi_ft/../fsi_ft/jobs.py"
    with pytest.raises(ValueError, match="Historical training source"):
        lineage.historical_training_source(root, name, digest, commit)


def test_evaluation_amendment_uses_history_but_default_training_stays_strict(history, monkeypatch):
    root, amendment, _, _ = history
    # This test isolates source policy; full amendment validation is exercised
    # by test_resource_recovery. Neither path invokes training or inference.
    monkeypatch.setattr(recovery, "_check_amendment", lambda value: value)
    with pytest.raises(ValueError, match="source changed"):
        recovery.load_amendment(root=root)
    assert recovery.load_amendment(root=root, historical_sources=True) == amendment
    with pytest.raises(ValueError, match="source changed"):
        recovery.load_amendment(root=root, historical_sources=False)


def test_evaluation_amendment_still_rejects_forged_historical_commit(history, monkeypatch):
    root, amendment, _, latest = history
    monkeypatch.setattr(recovery, "_check_amendment", lambda value: value)
    amendment["source_commits"]["harness/fsi_ft/jobs.py"] = latest
    path = recovery.amendment_path(root=root)
    path.write_text(json.dumps(amendment), encoding="utf-8")
    git(root, "add", "--", path.relative_to(root).as_posix())
    git(root, "commit", "--quiet", "-m", "Forged fixture provenance")
    with pytest.raises(ValueError, match="bytes differ"):
        recovery.load_amendment(root=root, historical_sources=True)
