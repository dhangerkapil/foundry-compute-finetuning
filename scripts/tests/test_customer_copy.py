"""Delivery boundary, exact restoration and non-destructive failure checks."""
import hashlib
import gzip
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile

import pytest


SPEC = importlib.util.spec_from_file_location("customer_copy", Path(__file__).parents[1] / "customer_copy.py")
copy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(copy)


@pytest.fixture
def source(tmp_path, monkeypatch):
    # Tiny fixture corpora do not need the delivery archive's 256MB dictionary.
    # The real captured workshop archive is separately measured and verified.
    monkeypatch.setattr(copy, "XZ_DICTIONARY_BYTES", 8 * 1024 * 1024)
    root = tmp_path / "source"
    root.mkdir()
    subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    files = {
        "README.md": b"Customer workshop\n",
        ".env.template": b"PROJECT_ENDPOINT=\n",
        "docs/HARNESS_API.md": b"Participant API reference\n",
        "docs/T74-IMPLEMENTATION.md": b"internal plan\n",
        "docs/T3_IMPLEMENTATION.md": b"internal plan\n",
        "docs/T78-EVALUATION-PLAN.md": b"internal plan\n",
        "docs/facilitator/T11-PREVIEW.md": b"Participant preview facilitation\n",
        "docs/WORKFLOW_AUTH_PLAN.md": b"internal plan\n",
        "data/packs/a-code/train.jsonl": b'{"text":"unchanged"}\r\n',
        "evidence/lab03a/base/cases.jsonl": b'{"prediction":"UNKNOWN"}\n',
        "evidence/round2/test/validation.json": b'{"response":"' + b"x" * 1_000_001 + b'"}\n',
        "evidence/lab01/trackA/runs/base.json.gz": copy.canonical_gzip(b'{"raw":"unchanged"}\n'),
        "data/private/.env": b"secret\n",
        ".env": b"secret\n",
        ".agents/private.txt": b"coordination state\n",
        "AGENTS.md": b"agent instructions\n",
        "outputs/cache.json": b"private cache\n",
        "scripts/tool.py": b"print('hello')\n",
        "scripts/customer_copy.py": b"# Standalone restore bootstrap\n",
        "scripts/export-customer-copy.ps1": b"# Export wrapper\n",
        "setup/README.md": b"Restore archived assets before installing the environment.\n",
        "setup/restore-requirements.txt": b"zlib-ng==1.1.0\n",
    }
    for relative, value in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value)
    subprocess.run(["git", "-C", str(root), "add", "--all"], check=True)
    (root / "data/untracked-secret.txt").write_text("untracked must never ship")
    return root


def export(source, tmp_path):
    destination = tmp_path / "customer"
    return destination, copy.export_copy(source, destination)


def commit_fixture(source):
    subprocess.run(["git", "-C", str(source), "-c", "user.name=Fixture Author",
                    "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                    "commit", "--quiet", "-m", "Fixture snapshot"], check=True)
    return subprocess.run(["git", "-C", str(source), "rev-parse", "HEAD"],
                          check=True, capture_output=True, text=True).stdout.strip()


def test_revision_export_reads_only_pinned_blobs_despite_worktree_and_index_changes(source, tmp_path, monkeypatch):
    revision = commit_fixture(source)
    expected = {relative: subprocess.run(["git", "-C", str(source), "show", revision + ":" + relative],
                                        check=True, capture_output=True).stdout
                for relative in ("README.md", "scripts/tool.py", "data/packs/a-code/train.jsonl")}
    (source / "README.md").write_bytes(b"later tracked edit\r\n")
    added = source / "docs/later.md"
    added.write_bytes(b"new staged addition\n")
    subprocess.run(["git", "-C", str(source), "add", "docs/later.md"], check=True)
    (source / "scripts/tool.py").unlink()
    read_bytes = Path.read_bytes

    def forbid_working_content(path):
        if path.is_relative_to(source):
            pytest.fail("Revision export read a working-tree file: " + str(path))
        return read_bytes(path)

    monkeypatch.setattr(Path, "read_bytes", forbid_working_content)
    destination = tmp_path / "pinned"
    report = copy.export_copy(source, destination, revision=revision[:12])
    assert report["source_revision"] == revision
    assert report["exporter_source_sha256"] == copy.sha256(Path(copy.__file__).read_bytes())
    assert report["cross_file_atomicity_claimed"] is True
    assert report["snapshot_kind"].startswith("Immutable committed Git tree")
    assert "docs/later.md" not in report["files"]
    copy.restore_copy(destination)
    for relative, raw in expected.items():
        actual = (destination / relative).read_bytes()
        assert actual.endswith(raw) if relative == "README.md" else actual == raw
        assert report["files"][relative]["source_sha256"] == copy.sha256(raw)
    assert not (destination / "docs/later.md").exists()


@pytest.mark.parametrize("revision", ["does-not-exist", "--all", "", "HEAD:README.md"])
def test_revision_export_rejects_invalid_or_noncommit_refs_before_writing(source, tmp_path, revision):
    commit_fixture(source)
    destination = tmp_path / "invalid-revision"
    with pytest.raises((ValueError, subprocess.CalledProcessError)):
        copy.export_copy(source, destination, revision=revision)
    assert not destination.exists()


@pytest.mark.parametrize("mode", ["120000", "160000"])
def test_revision_export_rejects_committed_symlinks_and_gitlinks_without_checkout(source, tmp_path, mode):
    object_id = commit_fixture(source)
    if mode == "120000":
        object_id = subprocess.run(["git", "-C", str(source), "hash-object", "-w", "--stdin"],
                                   input=b"../../outside", check=True, capture_output=True).stdout.decode().strip()
    subprocess.run(["git", "-C", str(source), "update-index", "--add", "--cacheinfo",
                    mode + "," + object_id + ",data/nonregular"], check=True)
    revision = commit_fixture(source)
    destination = tmp_path / "nonregular"
    with pytest.raises(ValueError, match="not a regular file"):
        copy.export_copy(source, destination, revision=revision)
    assert not destination.exists()


def test_revision_export_checks_current_local_private_identifiers(source, tmp_path):
    secret = "fixture-private-account-for-committed-scan"
    (source / "README.md").write_text("Account: " + secret)
    subprocess.run(["git", "-C", str(source), "add", "README.md"], check=True)
    revision = commit_fixture(source)
    (source / "README.md").write_text("working tree no longer contains the private value")
    (source / ".env").write_text("FOUNDRY_ACCOUNT_NAME=" + secret)
    with pytest.raises(ValueError, match="Private FOUNDRY_ACCOUNT_NAME") as error:
        copy.export_copy(source, tmp_path / "private-revision", revision=revision)
    assert secret not in str(error.value)


def test_clean_export_and_exact_idempotent_restore(source, tmp_path):
    destination, report = export(source, tmp_path)
    assert report["status"] == "complete"
    assert report["source_revision"] is None
    assert report["cross_file_atomicity_claimed"] is False
    assert report["delivered_bytes"] == copy.directory_size(destination) < 40_000_000
    assert report["headroom_bytes"] == 40_000_000 - report["delivered_bytes"]
    assert report["expanded_bytes"] == report["delivered_bytes"] + report["archive"]["expanded_bytes"]
    assert not (destination / ".git").exists()
    assert not (destination / ".agents").exists()
    assert not (destination / ".env").exists()
    assert (destination / ".env.template").is_file()
    assert (destination / "docs/HARNESS_API.md").is_file()
    assert (destination / "docs/facilitator/T11-PREVIEW.md").is_file()
    assert not (destination / "docs/T74-IMPLEMENTATION.md").exists()
    assert not (destination / "docs/T3_IMPLEMENTATION.md").exists()
    assert not (destination / "docs/T78-EVALUATION-PLAN.md").exists()
    assert not (destination / "docs/WORKFLOW_AUTH_PLAN.md").exists()
    assert not (destination / "data/untracked-secret.txt").exists()
    assert not (destination / "data/packs/a-code/train.jsonl").exists()
    assert (destination / "scripts/customer_copy.py").is_file()
    assert (destination / "scripts/export-customer-copy.ps1").is_file()
    assert (destination / "setup/restore-requirements.txt").read_bytes() == b"zlib-ng==1.1.0\n"
    assert (destination / "README.md").is_file() and (destination / "setup/README.md").is_file()
    assert not (destination / "scripts/tool.py").exists()
    assert report["archive"]["members"] == 6
    first = copy.restore_copy(destination)
    assert first["restored_files"] == 6
    assert copy.directory_size(destination) == report["expanded_bytes"]
    for relative, metadata in report["files"].items():
        actual = (destination / relative).read_bytes()
        if not metadata.get("generated"):
            original = (source / metadata.get("provenance_for", relative)).read_bytes()
            if relative == "scripts/customer_copy.py":
                assert actual == copy.EXPORTER_SOURCE_BYTES
            else:
                assert actual.endswith(original) if relative == "README.md" else actual == original
        assert copy.sha256((destination / relative).read_bytes()) == metadata["sha256"]
    second = copy.restore_copy(destination)
    assert second["restored_files"] == 0 and second["already_verified_files"] == 6


def test_archive_is_deterministic(source, tmp_path):
    a = tmp_path / "a"
    b = tmp_path / "b"
    copy.export_copy(source, a)
    copy.export_copy(source, b)
    assert (a / copy.ARCHIVE).read_bytes() == (b / copy.ARCHIVE).read_bytes()
    first, second = [json.loads((path / copy.REPORT).read_text()) for path in (a, b)]
    first.pop("snapshot_captured_at")
    second.pop("snapshot_captured_at")
    first.pop("snapshot_started_at")
    second.pop("snapshot_started_at")
    assert first == second


def staged_assets(source):
    assets = {
        "labs/example.ipynb": json.dumps({"cells": [{"cell_type": "markdown", "source": ["# Example lab\n"]}],
                                         "nbformat": 4, "nbformat_minor": 5, "metadata": {}}).encode(),
        "evidence/example/report.md": b"# Recorded comparison\n\nMeasured results.\n",
        "evidence/example/report.html": b"<html><title>Recorded comparison</title></html>",
        "docs/labs/example.md": b"# Participant guide\n\nFollow this guide.\n",
        "docs/images/example.png": b"unaltered PNG fixture bytes",
        "NOTICE": b"Attribution remains readable\n",
    }
    for relative, raw in assets.items():
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    subprocess.run(["git", "-C", str(source), "add", *assets], check=True)
    return assets


@pytest.mark.parametrize("stage", [0, 1, 2])
def test_staged_boundaries_preserve_readable_bootstrap_and_exact_payloads(source, tmp_path, stage):
    assets = staged_assets(source)
    destination = tmp_path / f"stage-{stage}"
    report = copy.export_copy(source, destination, archive_stage=stage)
    assert report["archive_stage"] == stage and report["archive_attempts"] == []
    for relative in ["README.md", "NOTICE", "setup/README.md", *copy.BOOTSTRAP_FILES, copy.CONTENTS]:
        assert (destination / relative).is_file()
        assert report["files"][relative]["storage"] == "file"
    for relative in ["labs/example.ipynb", "evidence/example/report.md", "evidence/example/report.html"]:
        assert report["files"][relative]["storage"] == ("archive" if stage >= 1 else "file")
    for relative in ["docs/labs/example.md", "docs/images/example.png"]:
        assert report["files"][relative]["storage"] == ("archive" if stage == 2 else "file")
    index = (destination / copy.CONTENTS).read_text()
    for relative, item in report["files"].items():
        if item["storage"] == "archive":
            assert relative in index and item["sha256"] in index
            assert f"| {item['bytes']} |" in index
    if stage >= 1:
        assert "Example lab" in index and "Recorded comparison" in index
    assert "restore --root ." in (destination / "README.md").read_text()
    copy.restore_copy(destination)
    for relative, raw in assets.items():
        assert (destination / relative).read_bytes() == raw


def test_automatic_stages_stop_at_first_pass_and_keep_failed_snapshot(source, tmp_path, monkeypatch):
    staged_assets(source)
    real_finish = copy.finish_report
    attempted = []

    def stage_size_gate(destination, report):
        # Exercise the actual packaging and preservation flow with a stage-specific
        # budget; archive bytes and every manifest field still use the real writer.
        attempted.append(report["archive_stage"])
        monkeypatch.setattr(copy, "MAX_DELIVERY_BYTES", 1 if report["archive_stage"] == 0 else 40_000_000)
        report["delivery_limit_bytes"] = copy.MAX_DELIVERY_BYTES
        real_finish(destination, report)

    monkeypatch.setattr(copy, "finish_report", stage_size_gate)
    destination = tmp_path / "automatic"
    report = copy.export_copy(source, destination)
    assert attempted == [0, 1]
    assert report["archive_stage"] == 1
    assert len(report["archive_attempts"]) == 1
    attempt = report["archive_attempts"][0]
    failed = destination.parent / attempt["preserved_folder"]
    assert failed.is_dir()
    assert copy.sha256((failed / copy.REPORT).read_bytes()) == attempt["manifest_sha256"]
    failed_report = json.loads((failed / copy.REPORT).read_text())
    assert failed_report["status"] == "too_large" and failed_report["archive_stage"] == 0
    assert copy.directory_size(destination) == report["delivered_bytes"] < copy.MAX_DELIVERY_BYTES
    assert report["delivery_limit_bytes"] == copy.MAX_DELIVERY_BYTES
    assert copy.restore_copy(destination)["delivery_size_accepted"] is True


@pytest.mark.parametrize("stage", [-1, 3, True, "1"])
def test_invalid_archive_stages_fail_before_creating_destination(source, tmp_path, stage):
    destination = tmp_path / "invalid-stage"
    with pytest.raises(ValueError, match="Unknown archive stage"):
        copy.export_copy(source, destination, archive_stage=stage)
    assert not destination.exists()


def test_contents_titles_do_not_read_dataset_values():
    assert copy.content_title("data/sealed.jsonl", b'{"private":"secret title"}') == "data/sealed.jsonl"
    index = copy.contents_index({"data/sealed.jsonl": b'{"private":"secret title"}'}, 2)
    assert b"secret title" not in index


def test_restore_rejects_unrecognized_archive_stage(source, tmp_path):
    destination, report = export(source, tmp_path)
    report["archive_stage"] = 4
    copy.write_json(destination / copy.REPORT, report)
    with pytest.raises(ValueError, match="Unknown archive stage"):
        copy.restore_copy(destination)


def test_gzip_containers_are_restored_byte_identically(source, tmp_path):
    other = source / "evidence/old.json.gz"
    original = gzip.compress(b'{"historic":"response"}\n', mtime=12345)
    other.write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", "evidence/old.json.gz"], check=True)
    destination, report = export(source, tmp_path)
    canonical = report["files"]["evidence/lab01/trackA/runs/base.json.gz"]
    assert canonical["archive_encoding"] == "gzip-mtime0-level9"
    assert canonical["archive_path"].endswith(".gz.payload")
    assert report["files"]["evidence/old.json.gz"]["archive_encoding"] == "identity"
    copy.restore_copy(destination)
    assert (destination / "evidence/old.json.gz").read_bytes() == original
    assert (destination / "evidence/lab01/trackA/runs/base.json.gz").read_bytes() == (source / "evidence/lab01/trackA/runs/base.json.gz").read_bytes()


def test_large_raw_json_in_later_round_is_archived_without_folder_special_cases(source, tmp_path):
    relative = "evidence/round3/new-pattern/raw.json"
    path = source / relative
    path.parent.mkdir(parents=True)
    original = json.dumps({"fixture": True, "raw": "x" * 1_000_001}).encode()
    path.write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", relative], check=True)
    destination, report = export(source, tmp_path)
    assert report["files"][relative]["storage"] == "archive"
    assert not (destination / relative).exists()
    assert report["confidentiality_scan"]["archive_payloads_scanned"] is True
    assert report["confidentiality_scan"]["tenant_subscription_patterns_checked"] is True
    assert report["confidentiality_scan"]["job_and_deployment_ids_permitted"] is True
    copy.restore_copy(destination)
    assert (destination / relative).read_bytes() == original


def test_canonical_gzip_header_does_not_depend_on_gzip_compress_os_byte(monkeypatch):
    monkeypatch.setattr(gzip, "compress", lambda *args, **kwargs: pytest.fail("Platform-sensitive shortcut must not be used"))
    raw = copy.canonical_gzip(b"exact payload")
    assert raw[3] == 0 and raw[4:8] == b"\0\0\0\0" and raw[9] == 255
    assert gzip.decompress(raw) == b"exact payload"
    assert copy.archive_payload("evidence/run.json.gz", raw) == (b"exact payload", "gzip-mtime0-level9")


def test_internal_links_have_explicit_transformation_receipts(source, tmp_path):
    original = b"Read [build trace](docs/T74-IMPLEMENTATION.md#proof), [API](docs/HARNESS_API.md), and [public](https://example.org/T74-IMPLEMENTATION.md).\r\n"
    (source / "README.md").write_bytes(original)
    notebook_path = source / "labs/example.ipynb"
    notebook_path.parent.mkdir()
    code = {"cell_type": "code", "source": ["print('source preserved')\n"], "metadata": {}, "outputs": [], "execution_count": None}
    notebook = {"nbformat": 4, "nbformat_minor": 5, "metadata": {}, "cells": [code,
                {"cell_type": "markdown", "metadata": {}, "source": ["Read [plan](../docs/T74-IMPLEMENTATION.md).\n"]}]}
    notebook_path.write_text(json.dumps(notebook), encoding="utf-8")
    subprocess.run(["git", "-C", str(source), "add", "labs/example.ipynb"], check=True)
    destination, report = export(source, tmp_path)
    delivered = (destination / "README.md").read_bytes()
    assert b"build trace (internal build note omitted)" in delivered
    assert b"[API](docs/HARNESS_API.md)" in delivered
    assert b"[public](https://example.org/T74-IMPLEMENTATION.md)" in delivered
    assert (source / "README.md").read_bytes() == original
    receipt = report["transformations"]["README.md"]
    assert receipt["source_sha256"] == copy.sha256(original)
    assert receipt["delivered_sha256"] == copy.sha256(delivered)
    assert receipt["removed_targets"] == [{"target": "docs/T74-IMPLEMENTATION.md#proof",
                                           "resolved_path": "docs/T74-IMPLEMENTATION.md", "count": 1}]
    delivered_notebook = json.loads((destination / "labs/example.ipynb").read_text())
    assert delivered_notebook["cells"][0] == code
    assert delivered_notebook["cells"][1]["source"] == ["Read plan (internal build note omitted).\n"]
    assert report["files"]["README.md"]["source_bytes"] == len(original)
    assert report["files"]["README.md"]["bytes"] == len(delivered)


def test_split_delivery_omits_flagged_duplicate_but_never_a_cited_original(tmp_path, monkeypatch):
    import shutil

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1]))
    import customer_delivery as delivery

    (tmp_path / "scripts").mkdir()
    (tmp_path / "outputs").mkdir()
    shutil.copyfile(Path(__file__).parents[1] / "scan_publish.mjs", tmp_path / "scripts/scan_publish.mjs")
    (tmp_path / "outputs/publish-terms.txt").write_text("private_test_word\n", encoding="utf-8")
    name, target = "evidence/report.md", "docs/T74-IMPLEMENTATION.md"
    raw = b"Metric 0.51. [Note](../docs/T74-IMPLEMENTATION.md)\n"
    files, changes, originals = copy.prepare_delivery({name: raw}, {target: "internal task documentation"})
    member, = originals
    flagged = delivery.scan_duplicates(tmp_path, files, originals)
    assert flagged == {member: {"internal-file": 1}}
    monkeypatch.setattr(delivery, "OMITTED_PATHS_SHA256", copy.sha256((name + "\n").encode()))
    with pytest.raises(ValueError, match="external citation"):
        delivery.omit_duplicates(files, changes, originals, {member}, flagged)
    # A new citation that suppresses a previous finding also stops the export.
    with pytest.raises(ValueError, match="new citations"):
        delivery.omit_duplicates(files, changes, originals, {member}, {})
    assert files[member] == raw
    summary = delivery.omit_duplicates(files, changes, originals, set(), flagged)
    assert summary == {"before": 1, "kept": 0, "omitted": 1, "cited_verbatim": 0}
    assert member not in files and not originals and b"Metric 0.51." in files[name]
    receipt = delivery.public_changes(files, changes)[name]
    assert receipt["original_copy_omitted_reason"] and "original_copy" not in receipt
    assert receipt["source_sha256"] == copy.sha256(raw)
    assert receipt["delivered_sha256"] == copy.sha256(files[name])
    assert receipt["removed_targets"][0]["count"] == 1
    assert target not in json.dumps(receipt)
    assert b"omitted 1 uncited" in delivery.index_text(files, set(), summary["omitted"])
    with pytest.raises(ValueError, match="Unexpected confidentiality"):
        delivery.scan_duplicates(tmp_path, {member: raw + b"private_test_word"}, {member})


def test_transformed_evidence_rebinds_only_artifact_maps_and_retains_originals(source, tmp_path):
    report_path = source / "evidence/lab04/README.md"
    report_path.parent.mkdir(parents=True)
    original_report = b"See [build evidence](../../docs/T74-IMPLEMENTATION.md).\n"
    report_path.write_bytes(original_report)
    original_hash = copy.sha256(original_report)
    original_manifest = json.dumps({"artifacts_sha256": {"README.md": original_hash},
                                    "historical_digest": original_hash}).encode()
    (report_path.parent / "manifest.json").write_bytes(original_manifest)
    subprocess.run(["git", "-C", str(source), "add", "evidence/lab04"], check=True)
    destination, metadata = export(source, tmp_path)
    copy.restore_copy(destination)
    delivered_report = (destination / "evidence/lab04/README.md").read_bytes()
    delivered_manifest = json.loads((destination / "evidence/lab04/manifest.json").read_text())
    assert delivered_manifest["artifacts_sha256"]["README.md"] == copy.sha256(delivered_report)
    assert delivered_manifest["historical_digest"] == original_hash
    for path, original in [("evidence/lab04/README.md", original_report),
                            ("evidence/lab04/manifest.json", original_manifest)]:
        proof = metadata["transformations"][path]["original_copy"]
        assert (destination / proof).read_bytes() == original
        assert (source / path).read_bytes() == original


# Synthetic stand-ins for the private-preview names. The real list is only in internal/publish-private.json,
# which is never exported, so these tests exercise the same checks without it.
SYNTHETIC_PREVIEW_MARKERS = re.compile(
    r"\bpreview\.cfg\b|\bquokka-recipes\b|\bzzcli\s+lab\s+(?:alpha|beta|gamma)\b|\bQuokka\b", re.IGNORECASE)
SYNTHETIC_PREVIEW_PATH = re.compile(r"(^|/)preview\.cfg$|quokka-recipes|(^|[/._-])quokka([/._-]|$)", re.IGNORECASE)
SYNTHETIC_METADATA_REWRITES = {"evidence/synthetic/registry.json": {"quokka": "service-internal"},
                               "evidence/synthetic/models.json": {"Quokka": "service-internal"}}


def use_synthetic_private_names(monkeypatch):
    monkeypatch.setattr(copy, "PRIVATE_PREVIEW_MARKERS", SYNTHETIC_PREVIEW_MARKERS)
    monkeypatch.setattr(copy, "PRIVATE_PREVIEW_PATH", SYNTHETIC_PREVIEW_PATH)
    monkeypatch.setattr(copy, "CODE_IDENTIFIER_REWRITES",
                        {**copy.CODE_IDENTIFIER_REWRITES, **SYNTHETIC_METADATA_REWRITES})
    monkeypatch.setattr(copy, "PRIVATE_METADATA_REWRITES", frozenset(SYNTHETIC_METADATA_REWRITES))


def test_excluded_private_preview_paths_are_counted_not_named(source, tmp_path, monkeypatch):
    use_synthetic_private_names(monkeypatch)
    marker = "internal/preview/env/preview.cfg"
    path = source / marker
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("name = 'x'\n")
    subprocess.run(["git", "-C", str(source), "add", marker], check=True)
    destination, report = export(source, tmp_path)
    assert marker not in report["excluded"]
    assert report["excluded_private_preview_paths"] == 1
    assert marker not in (destination / copy.REPORT).read_text(encoding="utf-8")


def test_sealed_items_are_excluded_but_readme_and_hash_lists_ship(source, tmp_path):
    files = {
        "data/packs/a-code/sealed-v3/items.jsonl": b'{"input":"sealed"}\n',
        "data/packs/a-code/sealed-v3/author.py": b"print('author')\n",
        "data/packs/a-code/sealed-v3/README.md": b"Sealed set, cited by hash.\n",
        "data/packs/a-code/sealed-v3/items.sha256": b"0" * 64 + b"  items.jsonl\n",
        "evidence/round2/scoped/a-extract/base/sealed-v2/result.json": b'{"rows":[]}\n',
        "data/packs/SEALED-V3.sha256": b"0" * 64 + b"  a-code/sealed-v3/items.jsonl\n",
    }
    for relative, value in files.items():
        (source / relative).parent.mkdir(parents=True, exist_ok=True)
        (source / relative).write_bytes(value)
    subprocess.run(["git", "-C", str(source), "add", *files], check=True)
    destination, report = export(source, tmp_path)
    for relative in ("data/packs/a-code/sealed-v3/items.jsonl", "data/packs/a-code/sealed-v3/author.py",
                     "evidence/round2/scoped/a-extract/base/sealed-v2/result.json"):
        assert report["excluded"][relative] == "sealed evaluation item"
    for relative in ("data/packs/a-code/sealed-v3/README.md", "data/packs/a-code/sealed-v3/items.sha256",
                     "data/packs/SEALED-V3.sha256"):
        assert copy.exclusion_reason(relative) is None


def test_customer_plan_omits_process_sections_and_rewrites_removed_anchors(source, tmp_path):
    parts = ["# Plan\n\nInternal intro: AgentBus and local path.\n\n"]
    for number in range(15):
        text = "Public workshop material.\n\n"
        if number in {0, 9, 11, 12, 13}:
            text = "AgentBus and Codex internal process.\n\n"
        elif number == 4:
            text = "This comes from the internal Managed Compute FAQ, with each node re-cited to public pages:\n\n"
        elif number == 10:
            text = "- **Diagrams:**\n  - Delegate them to the FAF-Architect agent.\n  - Keep sources.\n\n"
        parts.append(f"## {number}. Section\n\n{text}")
    original = "".join(parts).encode()
    (source / "docs/PLAN.md").write_bytes(original)
    (source / "README.md").write_text("[build environment](docs/PLAN.md#9-section), [lab standard](docs/PLAN.md#7-section)")
    subprocess.run(["git", "-C", str(source), "add", "docs/PLAN.md"], check=True)
    destination, report = export(source, tmp_path)
    # The build plan is excluded from the customer copy; every link to it becomes visible text.
    assert not (destination / "docs/PLAN.md").exists()
    assert report["excluded"]["docs/PLAN.md"] == "internal implementation plan"
    readme = (destination / "README.md").read_text()
    assert "build environment (internal build note omitted)" in readme
    assert "lab standard (internal build note omitted)" in readme and "docs/PLAN.md" not in readme
    assert (source / "docs/PLAN.md").read_bytes() == original


def test_customer_data_readme_keeps_sealing_and_rewrites_only_internal_named_roles(source, tmp_path):
    original = ("They are sealed: only their author (copilot), their reviewer (codex) and the evaluation code read them. "
                "Round 3 was written by the copilot author before generator 1.0 existed and blind to it. "
                "The generator 1.0 author (claude) must not open them. Nobody tunes or selects anything on them. "
                "They are agent-written, not human gold. GitHub Copilot is a product name.\n").encode()
    (source / "data/README.md").write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", "data/README.md"], check=True)
    destination, report = export(source, tmp_path)
    delivered = (destination / "data/README.md").read_bytes()
    assert b"the set's author, an independent reviewer and the evaluation code" in delivered
    assert b"written by the set's author before generator 1.0 existed and blind to it" in delivered
    assert b"The training-data author must not open them" in delivered
    assert b"Nobody tunes or selects anything on them" in delivered
    assert b"agent-written, not human gold" in delivered
    assert b"GitHub Copilot is a product name" in delivered
    assert b"(copilot)" not in delivered and b"(codex)" not in delivered and b"(claude)" not in delivered
    receipt = report["transformations"]["data/README.md"]
    assert receipt["kind"] == "customer_data_readme"
    assert receipt["source_sha256"] == copy.sha256(original)
    assert receipt["delivered_sha256"] == copy.sha256(delivered)
    assert (source / "data/README.md").read_bytes() == original


def test_gzip_runtime_mismatch_fails_before_staging_any_files(source, tmp_path, monkeypatch):
    destination, report = export(source, tmp_path)
    recorded = report["archive"]["gzip_encoder_runtime"]
    assert recorded["package"] == "zlib-ng" and recorded["package_version"] == "1.1.0"
    assert recorded["zlib_ng_runtime"] == copy.pinned_encoder().ZLIBNG_RUNTIME_VERSION
    assert recorded["python"] and recorded["system"] and recorded["machine"]
    report["archive"]["gzip_encoder_runtime"]["zlib_ng_runtime"] = "different-deflater"
    copy.write_json(destination / copy.REPORT, report)
    with pytest.raises(ValueError, match="Pinned gzip encoder"):
        copy.restore_copy(destination)
    assert not (destination / "data/packs/a-code/train.jsonl").exists()
    assert not list(destination.glob("customer-restore-*"))


def test_missing_or_unpinned_encoder_has_actionable_install_error(monkeypatch):
    def missing(_):
        raise copy.package_metadata.PackageNotFoundError("zlib-ng")
    monkeypatch.setattr(copy.package_metadata, "version", missing)
    with pytest.raises(RuntimeError, match="pip install -r setup/restore-requirements.txt"):
        copy.canonical_gzip(b"data")
    monkeypatch.setattr(copy.package_metadata, "version", lambda _: "0.0.0")
    with pytest.raises(RuntimeError, match="zlib-ng==1.1.0 is required; found 0.0.0"):
        copy.canonical_gzip(b"data")


@pytest.mark.parametrize("relative", ["data/REVIEW.md", "data/packs/a-code/sealed-v2/README.md"])
def test_all_data_documents_rewrite_named_roles_and_refuse_drift(relative):
    original = ("Only the author (copilot), the reviewer (codex) and evaluation code may read items. "
                "The training-data author (claude) must not open them. Do not tune on them. "
                "A separate review (a separate Claude agent) checked the codex gold findings and Copilot's F18. "
                "The code-pack contracts will change to copilot's published shapes (Q44). "
                "When copilot's clarified a-extract settlement prompt line lands (Q57), a-extract must be rebuilt. "
                "The round-3 splits in commit 5d37607 must not be used for training. "
                "Agent-written, not human gold.").encode()
    delivered, rules = copy.customer_coordination(relative, original)
    assert rules and b"independent reviewer" in delivered
    assert b"must not open them" in delivered and b"Do not tune on them" in delivered
    assert b"the specification author's published shapes (Q44)" in delivered
    assert b"the specification author's clarified a-extract settlement prompt line lands (Q57), a-extract must be rebuilt" in delivered
    assert b"commit 5d37607 must not be used for training" in delivered
    assert b"Agent-written, not human gold" in delivered
    with pytest.raises(ValueError, match="internal coordination roles"):
        copy.customer_coordination(relative, original + b" New process: codex approves exports.")


@pytest.mark.parametrize("pack, role_text, expected_roles", [
    ("a-code", "Only the author (copilot), the reviewer (codex) and evaluation code read these items. "
     "Claude must not open them.", ("the set's author", "The training-data author must not open them.")),
    ("a-extract", "These items and their labels were written by an AI agent (the Copilot lead), "
     "not by human subject-matter experts. Treat the gold as agent-written. "
     "The reviewer (Codex) spot-checks at least 10% of the gold labels before the set counts as accepted. "
     "The lead authorised the reissue after the reviewer (Codex) found more problems in the dispute items. "
     "Only the author (Copilot), the reviewer (Codex) and evaluation code read these items. "
     "Claude, as generator 1.0 author, must not open them.",
     ("an AI agent acting as the set's author", "An independent reviewer spot-checks at least 10%",
      "The generator 1.0 author must not open them.")),
    ("b-code", "F456: complaint filler raised real service failures that the gold did not code. "
     "The reviewer (codex) found this and related defects. "
     "Only the author (copilot), the reviewer (codex) and evaluation code read the items. "
     "Claude must not open them.", ("An independent reviewer found this and related defects.",
      "The training-data author must not open them.")),
    ("b-extract", "Codex reviewed it before any model was scored and found four problems. "
     "Codex reviewed it in round 2, before any model was scored, and found two problems. "
     "Codex reviewed it in round 3, before any model was scored, and found more cross-document defects.",
     ("An independent reviewer reviewed it before any model was scored and found four problems.",
      "An independent reviewer reviewed it in round 2", "An independent reviewer reviewed it in round 3")),
])
def test_sealed_v3_role_derivatives_preserve_reissue_limits_and_hashes(
        source, tmp_path, pack, role_text, expected_roles):
    relative = f"data/packs/{pack}/sealed-v3/README.md"
    retained = ("\nVersion 3.2 is kept in git at commit 92dfd37, with its hashes in "
                "`data/packs/SEALED-V3.2.sha256`. No model has been scored on any version.\n"
                "The author still never read the round-3 generator code or its outputs.\n"
                "The p90 targets are still missed. Gold is agent-written. "
                "A confirmed gold error is the only reason to change an item.\n").encode()
    original = (f"# {pack} sealed-v3\n\n" + role_text).encode() + retained
    path = source / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", relative], check=True)
    destination, report = export(source, tmp_path)
    delivered = (destination / relative).read_bytes()
    assert delivered.endswith(retained)
    assert all(role.encode() in delivered for role in expected_roles)
    assert all(name not in delivered.lower() for name in (b"copilot", b"codex", b"claude"))
    receipt = report["transformations"][relative]
    assert receipt["source_sha256"] == copy.sha256(original)
    assert receipt["delivered_sha256"] == copy.sha256(delivered)
    assert {"rule": "generic_sealing_and_review_roles", "count": 1} in receipt["coordination_changes"]
    assert path.read_bytes() == original
    with pytest.raises(ValueError, match="internal coordination roles"):
        copy.customer_coordination(relative, original + b" New process: Codex approves exports.")


def test_customer_directives_change_only_prose_and_have_hash_receipts(source, tmp_path):
    guide = source / "docs/HARNESS_API.md"
    original = b"Long monitoring commands belong in an AgentBus durable job. Keep timeout=3600 and inspect the terminal status.\n"
    guide.write_bytes(original)
    notebook_path = source / "labs/example.ipynb"
    notebook_path.parent.mkdir()
    code = {"cell_type": "code", "source": ["print('AgentBus source is preserved')\n"], "metadata": {}, "outputs": [], "execution_count": None}
    notebook = {"nbformat": 4, "nbformat_minor": 5, "metadata": {}, "cells": [code,
                {"cell_type": "markdown", "metadata": {}, "source": ["Run through an AgentBus durable job after recording USD 1 and a 15-minute deadline.\n"]}]}
    notebook_path.write_text(json.dumps(notebook))
    subprocess.run(["git", "-C", str(source), "add", "labs/example.ipynb"], check=True)
    destination, report = export(source, tmp_path)
    delivered = (destination / "docs/HARNESS_API.md").read_bytes()
    assert b"AgentBus" not in delivered and b"timeout=3600" in delivered
    assert b"save the job ID and returned status" in delivered
    result = json.loads((destination / "labs/example.ipynb").read_text())
    assert result["cells"][0] == code
    assert "USD 1 and a 15-minute deadline" in "".join(result["cells"][1]["source"])
    assert "AgentBus" not in "".join(result["cells"][1]["source"])
    receipt = report["transformations"]["docs/HARNESS_API.md"]
    assert receipt["source_sha256"] == copy.sha256(original)
    assert receipt["delivered_sha256"] == copy.sha256(delivered)
    assert receipt["coordination_changes"]
    assert guide.read_bytes() == original


def test_build_tool_identifier_rewrite_records_hashes_and_fails_when_stale(source, tmp_path):
    relative = "labs/lab04/r2/chain_r2.py"
    original = (b'AGENTBUS = Path("x") / "agentbus.cmd"\n'
                b'def bus():\n    return [str(AGENTBUS), "tool"]\nMY_AGENTBUS_X = 1\n')
    path = source / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", relative], check=True)
    destination, report = export(source, tmp_path)
    copy.restore_copy(destination, allow_over_budget=True)
    delivered = (destination / relative).read_bytes()
    assert b"AGENTBUS =" not in delivered and b"str(AGENTBUS)" not in delivered
    assert b"COORDINATOR_CLI = " in delivered and b"str(COORDINATOR_CLI)" in delivered
    assert b"MY_AGENTBUS_X" in delivered
    receipt = report["transformations"][relative]
    assert receipt["kind"] == "customer_code_identifiers"
    assert receipt["source_sha256"] == copy.sha256(original)
    assert receipt["delivered_sha256"] == copy.sha256(delivered)
    assert receipt["code_changes"] == [{"rule": "build_tool_identifier", "before": "AGENTBUS",
                                        "after": "COORDINATOR_CLI", "count": 2}]
    assert copy.customer_code("labs/other.py", original) == (original, [])
    test_file = b'monkeypatch.setattr(chain_r2, "AGENTBUS", wrapper)\n'
    rewritten, changes = copy.customer_code("labs/lab04/r2/tests/test_chain_recovery.py", test_file)
    assert rewritten == b'monkeypatch.setattr(chain_r2, "COORDINATOR_CLI", wrapper)\n' and changes[0]["count"] == 1
    with pytest.raises(ValueError, match="Stale customer code rewrite"):
        copy.customer_code(relative, b"print('no constant')\n")


def test_private_service_metadata_rewrite_keeps_no_private_original_or_receipt_value(monkeypatch):
    use_synthetic_private_names(monkeypatch)
    originals = {path: json.dumps({"tags": {"platform": next(iter(copy.CODE_IDENTIFIER_REWRITES[path]))},
                                   "id": path}).encode()
                 for path in sorted(copy.PRIVATE_METADATA_REWRITES)}
    name = "quokka"
    delivered, transformations, provenance = copy.prepare_delivery(originals, {})
    assert not provenance
    for path, original in originals.items():
        assert name not in delivered[path].decode().lower()
        receipt = transformations[path]
        assert receipt["source_sha256"] == copy.sha256(original)
        assert receipt["original_copy_omitted_reason"] and "original_copy" not in receipt
        assert receipt["code_changes"][0]["rule"] == "private_service_metadata"
    assert name not in json.dumps(transformations).lower()
    for path, raw in delivered.items():
        copy.confidentiality_check(path, raw, {})
    with pytest.raises(ValueError, match="Private preview marker"):
        copy.confidentiality_check("customer-copy-provenance/x.json.original", originals[path], {})
    with pytest.raises(ValueError, match="Private preview marker"):
        copy.confidentiality_check("evidence/x.json", json.dumps({"c": "zzcli lab" + "\n" + "alpha"}).encode(), {})
    split_source = json.dumps({"cells": [{"source": ["zzcli lab\n", "alpha --x"]}]}, indent=1).encode()
    with pytest.raises(ValueError, match="Private preview marker"):
        copy.confidentiality_check("labs/demo/demo.ipynb", split_source, {})
    with pytest.raises(ValueError, match="Private preview marker"):
        copy.confidentiality_check("labs/demo/demo.ipynb.gz", gzip.compress(split_source), {})
    with pytest.raises(ValueError, match="Private preview marker"):
        copy.confidentiality_check("labs/demo/demo.ipynb.GZ", gzip.compress(split_source), {})
    separator_jsonl = "\n".join(json.dumps(r, ensure_ascii=False) for r in (
        {"s": ["zzcli lab\n", "alpha"], "n": "a\u2028b"}, {"s": "ok"})).encode()
    with pytest.raises(ValueError, match="Private preview marker"):
        copy.confidentiality_check("labs/demo/x.jsonl", separator_jsonl, {})
    for name in ("labs/rle01/preview.cfg", "labs/rle01/preview.cfg.gz", "vendor/quokka-recipes/a.md",
                 "tools/quokka/run.py"):
        with pytest.raises(ValueError, match="Private preview file name"):
            copy.confidentiality_check(name, b"port = 8000", {})
    copy.confidentiality_check("labs/rle01/fsi_desk/env.py", b"port = 8000", {})


def test_unrecognized_coordination_directives_fail_and_attributions_cannot_expand(monkeypatch):
    with pytest.raises(ValueError, match="Unresolved customer coordination directive"):
        copy.customer_coordination("docs/labs/new.md", b"Run AgentBus to proceed.")
    for name in ("Kapil", "codex", "claude", "Copilot lead"):
        with pytest.raises(ValueError, match="Unresolved internal role"):
            copy.customer_coordination("docs/labs/new.md", f"Ask {name} before running this command.".encode())
    notebook = {"cells": [{"cell_type": "markdown", "source": ["The codex reviewer approves this step."]}]}
    with pytest.raises(ValueError, match="Unresolved internal role"):
        copy.customer_coordination("labs/new.ipynb", json.dumps(notebook).encode())
    original_approval = b"Do not submit preview access forms without Kapil's explicit approval."
    delivered_approval, _ = copy.customer_coordination("docs/labs/day03-preview.md", original_approval)
    assert b"without the delivery owner's explicit approval" in delivered_approval
    path = "docs/images/lab00/README.md"
    original = b"The historical capture was coordinated through AgentBus.\n"
    monkeypatch.setitem(copy.ATTRIBUTION_LINE_HASHES, path, {copy.sha256(original.rstrip(b"\n"))})
    assert copy.customer_coordination(path, original) == (original, [])
    with pytest.raises(ValueError, match="Unreviewed coordination text"):
        copy.customer_coordination(path, original + b"Customers must install AgentBus.\n")
    evidence = b"Historical operation ran through AgentBus.\n"
    assert copy.customer_coordination("evidence/receipt.md", evidence) == (evidence, [])


def test_fresh_eyes_delivery_update_keeps_historical_source_and_hash_receipt(source, tmp_path, monkeypatch):
    relative = "docs/facilitator/FRESH-EYES.md"
    path = source / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    historical_line = b"Historical finding: the Managed Compute helper requires AgentBus."
    original = b"# Historical review\r\n\r\n" + historical_line + b"\r\n"
    path.write_bytes(original)
    monkeypatch.setitem(copy.ATTRIBUTION_LINE_HASHES, relative, {copy.sha256(historical_line)})
    subprocess.run(["git", "-C", str(source), "add", relative], check=True)
    destination, report = export(source, tmp_path)
    # The historical QA log is excluded from the customer copy; its source bytes stay unchanged.
    assert not (destination / relative).exists()
    assert report["excluded"][relative] == "internal implementation plan"
    assert path.read_bytes() == original
    delivered, changes = copy.customer_coordination(relative, original)
    note = copy.FRESH_EYES_DELIVERY_NOTE.encode()
    assert delivered.replace(note, b"", 1) == original
    assert b"Customer-copy update, 12 December 2026" in delivered
    assert changes == [{"rule": "dated_fresh_eyes_customer_update", "count": 1}]
    assert copy.customer_coordination(relative, delivered) == (delivered, [])
    with pytest.raises(ValueError, match="Unreviewed coordination text"):
        copy.customer_coordination(relative, original + b"Customers must install AgentBus.\n")


def test_archived_document_links_resolve_from_original_location_and_keep_source(source, tmp_path):
    relative = "evidence/round2/preparation/forecast-before-F410/evaluation-forecast.md"
    path = source / relative
    path.parent.mkdir(parents=True)
    original = b"Read [build plan](../../docs/T74-IMPLEMENTATION.md) and [API](../../docs/HARNESS_API.md).\n"
    path.write_bytes(original)
    original_readme = b"Their bytes have not been edited to relocate links.\n"
    (path.parent / "README.md").write_bytes(original_readme)
    (path.parent / "evaluation-forecast.json").write_bytes(b'{"unchanged":true}\n')
    subprocess.run(["git", "-C", str(source), "add", str(path.parent)], check=True)
    destination, report = export(source, tmp_path)
    delivered = (destination / relative).read_bytes()
    assert b"build plan (internal build note omitted)" in delivered
    # Links written for the original folder are rebased so they resolve from the archive folder.
    assert b"[API](../../../../docs/HARNESS_API.md)" in delivered
    assert (destination / path.parent.relative_to(source) / "../../../../docs/HARNESS_API.md").resolve() == \
        (destination / "docs/HARNESS_API.md").resolve()
    receipt = report["transformations"][relative]
    assert receipt["removed_targets"][0]["resolved_path"] == "docs/T74-IMPLEMENTATION.md"
    assert receipt["links_rebased_from"] == "evidence/round2/evaluation-forecast.md"
    archive_readme = (destination / path.parent.relative_to(source) / "README.md").read_text()
    assert "displayed Markdown is a customer derivative" in archive_readme
    assert copy.sha256(original) in archive_readme and copy.sha256(delivered) in archive_readme
    assert "bytes have not been edited" not in archive_readme
    copy.restore_copy(destination)
    assert (destination / receipt["original_copy"]).read_bytes() == original
    assert path.read_bytes() == original


def test_private_machine_metadata_is_narrowly_redacted_and_original_is_not_delivered(source, tmp_path):
    relative = "evidence/lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/handoff.json"
    path = source / relative
    path.parent.mkdir(parents=True)
    observations = {"job_id": "unchanged-id", "model_response": "raw model observation", "cost_usd": 12.50}
    original = json.dumps({"old_jobs": [{"cwd": str(copy.ROOT), "command": str(copy.ROOT / '.venv/python'),
                         "log_tail": [str(copy.ROOT / 'module.py') + ': warning'], "seconds": 1146}],
                         "observations": observations}).encode()
    path.write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", relative], check=True)
    destination, report = export(source, tmp_path)
    receipt = report["transformations"][relative]
    assert receipt["kind"] == "private_machine_metadata_redaction" and receipt["redacted_fields"]
    assert "original_copy" not in receipt and receipt["original_copy_omitted_reason"]
    assert not any(metadata.get("provenance_for") == relative for metadata in report["files"].values())
    copy.restore_copy(destination)
    value = json.loads((destination / relative).read_text())
    assert value["old_jobs"][0]["cwd"] == "<workshop-root>"
    assert value["old_jobs"][0]["seconds"] == 1146 and value["observations"] == observations
    assert path.read_bytes() == original


def test_escaped_user_profile_paths_are_scanned_without_echoing_private_values():
    profile = "C:\\Users\\" + "imaginary-" + "profile"
    with pytest.raises(ValueError, match="Private LOCAL_USER_PROFILE") as error:
        copy.confidentiality_check("evidence/metadata.json", json.dumps({"cwd": profile}).encode(),
                                   {"LOCAL_USER_PROFILE": profile})
    assert profile not in str(error.value)


def test_historical_budget_labels_keep_numbers_without_reintroducing_internal_original(source, tmp_path):
    path = source / "evidence/SPEND.md"
    original = b"Kapil's O6 raises the cap to USD 1,500. USD 539.03 is below O6's USD 300 threshold.\n"
    path.write_bytes(original)
    subprocess.run(["git", "-C", str(source), "add", "evidence/SPEND.md"], check=True)
    destination, report = export(source, tmp_path)
    result = (destination / "evidence/SPEND.md").read_bytes()
    assert b"Kapil" not in result and b"O6" not in result
    assert all(value in result for value in (b"1,500", b"539.03", b"300"))
    receipt = report["transformations"]["evidence/SPEND.md"]
    assert "original_copy" not in receipt and receipt["original_copy_omitted_reason"]
    assert not any(metadata.get("provenance_for") == "evidence/SPEND.md" for metadata in report["files"].values())
    assert path.read_bytes() == original


def test_destinations_are_never_deleted_or_overwritten(source, tmp_path):
    for target in (source, source.parent, tmp_path):
        with pytest.raises((ValueError, FileExistsError)):
            copy.export_copy(source, target)
    existing = tmp_path / "existing"
    existing.mkdir()
    marker = existing / "keep.txt"
    marker.write_text("keep")
    with pytest.raises(FileExistsError):
        copy.export_copy(source, existing)
    assert marker.read_text() == "keep"


def test_changed_restored_file_blocks_all_writes(source, tmp_path):
    destination, _ = export(source, tmp_path)
    changed = destination / "data/packs/a-code/train.jsonl"
    changed.parent.mkdir(parents=True)
    changed.write_bytes(b"customer changes\n")
    with pytest.raises(FileExistsError, match="changed customer file"):
        copy.restore_copy(destination)
    assert changed.read_bytes() == b"customer changes\n"
    assert not (destination / "evidence/lab03a/base/cases.jsonl").exists()


def test_corrupt_archive_is_rejected_before_restoration(source, tmp_path):
    destination, _ = export(source, tmp_path)
    path = destination / copy.ARCHIVE
    path.write_bytes(path.read_bytes() + b"corrupted")
    with pytest.raises(ValueError, match="SHA-256"):
        copy.restore_copy(destination)
    assert not (destination / "data/packs/a-code/train.jsonl").exists()


@pytest.mark.parametrize("relative", ["../escape.jsonl", "/root.jsonl", "data/../../escape.jsonl",
                                      "data\\escape.jsonl", "data/test.jsonl:stream", "data//x.jsonl",
                                      "data/name. /x.jsonl", "data/NUL.jsonl"])
def test_archive_paths_cannot_escape_or_target_windows_streams(relative):
    with pytest.raises(ValueError, match="Unsafe"):
        copy.safe_relative(relative)


def test_size_limit_is_decimal_and_checked_after_complete_report(source, tmp_path, monkeypatch):
    monkeypatch.setattr(copy, "MAX_DELIVERY_BYTES", 1)
    destination = tmp_path / "too-large"
    with pytest.raises(ValueError, match="must be under"):
        copy.export_copy(source, destination)
    report = json.loads((destination / copy.REPORT).read_text())
    assert report["status"] == "too_large"
    assert report["delivered_bytes"] == copy.directory_size(destination)
    with pytest.raises(ValueError, match="complete"):
        copy.restore_copy(destination)
    original_report = (destination / copy.REPORT).read_bytes()
    diagnostic = copy.restore_copy(destination, allow_over_budget=True)
    assert diagnostic["status"] == "diagnostic_restored" and diagnostic["delivery_size_accepted"] is False
    assert (destination / copy.REPORT).read_bytes() == original_report


def test_unexpected_archive_member_is_rejected_even_with_updated_archive_hash(source, tmp_path):
    destination, report = export(source, tmp_path)
    path = destination / copy.ARCHIVE
    with tarfile.open(path, "r:xz") as archive:
        contents = [(entry, archive.extractfile(entry).read()) for entry in archive.getmembers()]
    with tarfile.open(path, "w:xz") as archive:
        for entry, raw in contents:
            archive.addfile(entry, io.BytesIO(raw))
        extra = tarfile.TarInfo("../escape.jsonl")
        extra.size = 3
        archive.addfile(extra, io.BytesIO(b"bad"))
    raw = path.read_bytes()
    report["archive"].update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    copy.write_json(destination / copy.REPORT, report)
    with pytest.raises(ValueError, match="unexpected"):
        copy.restore_copy(destination)


def test_confidentiality_scan_rejects_mapped_values_without_echoing_them(source, tmp_path):
    secret = "mapped-account-private-example"
    (source / ".env").write_text("FOUNDRY_ACCOUNT_NAME=" + secret)
    (source / "README.md").write_text("Account: " + secret)
    with pytest.raises(ValueError, match="Private FOUNDRY_ACCOUNT_NAME") as error:
        copy.export_copy(source, tmp_path / "private")
    assert secret not in str(error.value)


def test_subscription_identifier_detection_keeps_job_ids_allowed():
    identifier = "11111111-2222-3333-4444-555555555555"
    copy.confidentiality_check("evidence/job.json", json.dumps({"job_id": identifier}).encode(), {})
    with pytest.raises(ValueError, match="Tenant or subscription"):
        copy.confidentiality_check("evidence/resource.json", json.dumps({"subscription_id": identifier}).encode(), {})


def test_only_documented_fixture_sentinel_is_allowed_and_mapped_values_still_fail():
    sentinel = "00000000-0000-0000-0000-000000000000"
    raw = f"/subscriptions/{sentinel}/fake".encode()
    assert copy.confidentiality_check("labs/lab05/tests/test_serving_costs.py", raw, {}) == [
        {"path": "labs/lab05/tests/test_serving_costs.py", "category": "all-zero GUID test sentinel"}]
    with pytest.raises(ValueError, match="Tenant or subscription"):
        copy.confidentiality_check("evidence/receipt.json", raw, {})
    with pytest.raises(ValueError, match="Private AZURE_SUBSCRIPTION_ID"):
        copy.confidentiality_check("labs/lab05/tests/test_serving_costs.py", raw,
                                   {"AZURE_SUBSCRIPTION_ID": sentinel})


def test_exact_scan_covers_secondary_ids_in_this_repositorys_environment_map(source):
    mapping = source / ".agents/coord/environment.json"
    mapping.parent.mkdir()
    identifiers = ["-".join(digit * width for width in (8, 4, 4, 4, 12)) for digit in "1234"]
    mapping.write_text(json.dumps({"environments": [
        {"tenant_id": identifiers[0], "subscription_id": identifiers[1]},
        {"tenant_id": identifiers[2], "subscription_id": identifiers[3]}]}))
    values = copy.private_identifiers(source)
    assert values["MAPPED_TENANT_ID_2"] == identifiers[2]
    with pytest.raises(ValueError, match="MAPPED_SUBSCRIPTION_ID_2"):
        copy.confidentiality_check("docs/note.md", ("Bare value: " + identifiers[3]).encode(), values)


def test_pax_metadata_and_archived_target_report(source, tmp_path):
    (source / "README.md").write_text("Read [data](data/packs/a-code/train.jsonl) and [public](https://example.org).")
    destination, report = export(source, tmp_path)
    assert report["guide_links_requiring_restore"] == [{"guide": "README.md", "target": "data/packs/a-code/train.jsonl",
                                                        "restored_path": "data/packs/a-code/train.jsonl"}]
    with tarfile.open(destination / copy.ARCHIVE, "r:xz") as archive:
        members = archive.getmembers()
        assert [member.name for member in members] == sorted(member.name for member in members)
        assert all(member.isfile() and member.mtime == member.uid == member.gid == 0
                   and member.uname == member.gname == "" and member.mode == 0o644 for member in members)


def test_bad_later_payload_leaves_no_restored_workshop_files(source, tmp_path):
    destination, report = export(source, tmp_path)
    path = destination / copy.ARCHIVE
    with tarfile.open(path, "r:xz") as archive:
        contents = [(entry, archive.extractfile(entry).read()) for entry in archive.getmembers()]
    entry, raw = contents[-1]
    contents[-1] = (entry, bytes([raw[0] ^ 1]) + raw[1:])
    with tarfile.open(path, "w:xz", format=tarfile.PAX_FORMAT) as archive:
        for entry, raw in contents:
            archive.addfile(entry, io.BytesIO(raw))
    raw = path.read_bytes()
    report["archive"].update(bytes=len(raw), sha256=copy.sha256(raw))
    copy.write_json(destination / copy.REPORT, report)
    with pytest.raises(ValueError, match="payload SHA-256 mismatch"):
        copy.restore_copy(destination)
    assert not (destination / "data/packs/a-code/train.jsonl").exists()
    assert not list(destination.glob("customer-restore-*"))


@pytest.mark.parametrize("revision", [None, "HEAD"])
def test_disabled_build_repository_stops_before_copying(source, tmp_path, monkeypatch, revision):
    (source / ".agents/coord").mkdir()
    calls = []
    class Result:
        returncode = 1
    def stopped(command, **kwargs):
        calls.append(command)
        return Result()
    monkeypatch.setattr(copy.subprocess, "run", stopped)
    monkeypatch.setattr(copy.shutil, "which", lambda name: "agentbus")
    with pytest.raises(RuntimeError, match="disabled"):
        copy.export_copy(source, tmp_path / "disabled", revision=revision)
    assert calls[0][-2:] == ["is-enabled", str(source)]
    assert not (tmp_path / "disabled").exists()


def test_tracked_symlink_is_refused(source, tmp_path):
    target = source / "data/real.jsonl"
    target.write_text("{}\n")
    link = source / "data/link.jsonl"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("Operating system does not permit symlink creation")
    subprocess.run(["git", "-C", str(source), "add", "data/link.jsonl"], check=True)
    with pytest.raises(ValueError, match="Links and reparse"):
        copy.export_copy(source, tmp_path / "linked")


def test_restore_refuses_linked_parent(source, tmp_path):
    destination, _ = export(source, tmp_path)
    real = tmp_path / "outside"
    real.mkdir()
    target = destination / "data/packs"
    target.parent.mkdir(exist_ok=True)
    try:
        target.symlink_to(real, target_is_directory=True)
    except OSError:
        pytest.skip("Operating system does not permit symlink creation")
    with pytest.raises(ValueError, match="Links and reparse"):
        copy.restore_copy(destination)
    assert not list(real.iterdir())


def test_pinned_old_bootstrap_is_preserved_and_delivered_bootstrap_restores_new_stage(source, tmp_path):
    assets = staged_assets(source)
    old_bootstrap = (source / "scripts/customer_copy.py").read_bytes()
    revision = commit_fixture(source)
    destination = tmp_path / "old-bootstrap"
    report = copy.export_copy(source, destination, revision=revision, archive_stage=1)
    assert report["source_revision"] == revision
    entry = report["transformations"]["scripts/customer_copy.py"]
    assert entry["source_sha256"] == copy.sha256(old_bootstrap)
    assert entry["delivered_sha256"] == copy.EXPORTER_SOURCE_SHA256
    assert (destination / "scripts/customer_copy.py").read_bytes() == copy.EXPORTER_SOURCE_BYTES
    spec = importlib.util.spec_from_file_location("delivered_customer_copy", destination / "scripts/customer_copy.py")
    delivered_copy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(delivered_copy)
    assert delivered_copy.restore_copy(destination)["delivery_size_accepted"] is True
    assert (destination / entry["original_copy"]).read_bytes() == old_bootstrap
    assert (destination / "evidence/example/report.md").read_bytes() == assets["evidence/example/report.md"]


def png_fixture(seed=0):
    from PIL import Image
    pixels = bytes((x * 17 + y * 31 + c * 73 + seed) % 256
                   for y in range(32) for x in range(48) for c in range(3))
    with Image.frombytes("RGB", (48, 32), pixels) as image:
        sink = io.BytesIO()
        image.save(sink, format="PNG", compress_level=6, optimize=False)
    return sink.getvalue()


def png_proof_fixture(source, hashes):
    # These are unit-test attestations, not customer-runtime evidence.
    runtimes = copy.PNG_MINIMUM_RUNTIMES | {"windows-x64-py314"}
    value = {"schema_version": 1, "encoding": copy.PNG_ENCODING,
        "proof_kind": "whole-original-png-byte-exact",
        "supported_runtimes": sorted(runtimes),
        "runtimes": {runtime: {"status": "passed", "receipt_sha256": "a" * 64,
            "helper_sha256": "b" * 64, "encoder": copy.png_encoder_identity(),
            "verified_original_sha256": list(hashes)} for runtime in runtimes},
        "common_original_sha256": list(hashes)}
    path = source / "outputs/png-proof.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")
    return path, copy.sha256(path.read_bytes()), value


def force_png_stage(monkeypatch):
    original = copy.finish_report
    attempted = []
    def finish(destination, report):
        attempted.append(report["archive_stage"])
        budget = 40_000_000 if report["archive_stage"] == 3 else 1
        monkeypatch.setattr(copy, "MAX_DELIVERY_BYTES", budget)
        report["delivery_limit_bytes"] = budget
        original(destination, report)
    monkeypatch.setattr(copy, "finish_report", finish)
    return attempted


def test_png_stage_follows_all_ordinary_failures_and_preserves_old_bootstrap(source, tmp_path, monkeypatch):
    proved, unproved = png_fixture(), png_fixture(3)
    for name, raw in (("proved.png", proved), ("unproved.png", unproved)):
        path = source / "docs/images" / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)
        subprocess.run(["git", "-C", str(source), "add", path.relative_to(source).as_posix()], check=True)
    old_requirements = (source / "setup/restore-requirements.txt").read_bytes()
    revision = commit_fixture(source)
    proof_path, _, proof_value = png_proof_fixture(source, [copy.sha256(proved)])
    proof_value["supported_runtimes"].remove("windows-x64-py314")
    proof_value["runtimes"].pop("windows-x64-py314")
    proof_path.write_text(json.dumps(proof_value), encoding="utf-8")
    proof_hash = copy.sha256(proof_path.read_bytes())
    attempted = force_png_stage(monkeypatch)
    monkeypatch.setattr(copy, "png_restore_runtime_id", lambda: "windows-arm64-py314")
    destination = tmp_path / "png-stage"
    report = copy.export_copy(source, destination, revision=revision,
                             png_proof_matrix=proof_path, png_proof_sha256=proof_hash)
    assert attempted == [0, 1, 2, 3]
    assert report["archive_stage"] == 3 and len(report["archive_attempts"]) == 3
    assert report["files"]["docs/images/proved.png"]["archive_encoding"] == copy.PNG_ENCODING
    assert report["files"]["docs/images/unproved.png"]["archive_encoding"] == "identity"
    assert report["archive"]["png_encoded_files"] == 1
    assert report["archive"]["png_proof"]["matrix_sha256"] == proof_hash
    assert report["delivered_bytes"] == copy.directory_size(destination) < 40_000_000
    for path in ("README.md", "CONTENTS.md"):
        text = (destination / path).read_text()
        assert "Pillow==13.0.0" in text and "windows-x64-py312" in text
        assert "UNVERIFIED and not supported in this packet" in text
        assert "python3 -m venv" not in text
    assert report["archive"]["unproved_restore_platforms"] == {"linux-x64": "untested", "macos-arm64": "untested"}
    assert (destination / "setup/restore-requirements.txt").read_bytes() == copy.PNG_RESTORE_REQUIREMENTS
    origin = report["transformations"]["setup/restore-requirements.txt"]["original_copy"]
    for unsupported in ("linux-x64-py314", "windows-x64-py314"):
        monkeypatch.setattr(copy, "png_restore_runtime_id", lambda: unsupported)
        with pytest.raises(ValueError, match="runtime has not been proved"):
            copy.restore_copy(destination)
        assert not (destination / "docs/images/proved.png").exists()
        assert not (destination / "data/packs/a-code/train.jsonl").exists()
    # Exercise the standalone delivered bootstrap, not only the author module.
    spec = importlib.util.spec_from_file_location("delivered_png_bootstrap", destination / "scripts/customer_copy.py")
    standalone = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(standalone)
    monkeypatch.setattr(standalone, "png_restore_runtime_id", lambda: "windows-arm64-py314")
    assert standalone.restore_copy(destination)["delivery_size_accepted"] is True
    assert (destination / origin).read_bytes() == old_requirements
    assert (destination / "docs/images/proved.png").read_bytes() == proved
    assert (destination / "docs/images/unproved.png").read_bytes() == unproved
    assert (source / "setup/restore-requirements.txt").read_bytes() == old_requirements
    assert standalone.restore_copy(destination)["restored_files"] == 0


def test_png_proof_allows_only_three_required_windows_runtimes_when_fourth_unproved(source):
    path, _, value = png_proof_fixture(source, ["c" * 64])
    value["supported_runtimes"].remove("windows-x64-py314")
    value["runtimes"].pop("windows-x64-py314")
    raw = json.dumps(value).encode()
    proof = copy.validate_png_proof(raw, copy.sha256(raw))
    assert set(proof["supported_runtimes"]) == copy.PNG_MINIMUM_RUNTIMES


@pytest.mark.parametrize("build,expected", [("win-amd64", "x64"), ("win-arm64", "arm64"), ("win32", "unknown")])
def test_png_runtime_uses_process_build_instead_of_arm64_host(monkeypatch, build, expected):
    monkeypatch.setattr(copy.platform, "system", lambda: "Windows")
    monkeypatch.setattr(copy.platform, "machine", lambda: "ARM64")
    monkeypatch.setattr(copy.sysconfig, "get_platform", lambda: build)
    version = copy.sys.version_info
    assert copy.png_restore_runtime_id() == f"windows-{expected}-py{version.major}{version.minor}"


@pytest.mark.parametrize("fault", ["missing", "hash", "runtime", "intersection", "encoder"])
def test_absent_or_incomplete_png_proof_skips_stage_without_recompression(source, tmp_path, monkeypatch, fault):
    proof_path, digest, value = png_proof_fixture(source, ["c" * 64])
    if fault == "runtime":
        value["runtimes"].pop("windows-x64-py314")
    elif fault == "intersection":
        value["runtimes"]["windows-x64-py314"]["verified_original_sha256"] = ["d" * 64]
    elif fault == "encoder":
        value["runtimes"]["windows-x64-py314"]["encoder"]["zlib"] = "unproved"
    if fault in {"runtime", "intersection", "encoder"}:
        proof_path.write_text(json.dumps(value), encoding="utf-8")
        digest = copy.sha256(proof_path.read_bytes())
    if fault == "hash":
        digest = "0" * 64
    attempted = force_png_stage(monkeypatch)
    destination = tmp_path / "unproved-png"
    kwargs = {} if fault == "missing" else {"png_proof_matrix": proof_path, "png_proof_sha256": digest}
    with pytest.raises(ValueError, match="Stage 3"):
        copy.export_copy(source, destination, **kwargs)
    assert attempted == [0, 1, 2, 2]  # Last call only self-counts the actionable skip receipt.
    report = json.loads((destination / copy.REPORT).read_bytes())
    assert report["archive_stage"] == 2 and report["png_stage3"]["status"] == "skipped"


def test_png_decoder_rejects_bad_dimension_crc_and_schema_before_allocation(monkeypatch):
    import base64
    import struct
    raw = png_fixture()
    payload, encoding = copy.encode_png(raw)
    assert encoding == copy.PNG_ENCODING and copy.decode_png(payload) == raw
    length = struct.unpack_from(">I", payload, 4)[0]
    original = json.loads(payload[8:8 + length])
    pixels = payload[8 + length:]
    for fault in ("dimensions", "crc", "extra"):
        value = json.loads(json.dumps(original))
        if fault == "dimensions":
            value["size"] = [16_384, 16_384]
        elif fault == "crc":
            chunk = base64.b64decode(value["chunks"][0]["verbatim"])
            value["chunks"][0]["verbatim"] = base64.b64encode(chunk[:-1] + bytes([chunk[-1] ^ 1])).decode()
        else:
            value["unexpected"] = True
        metadata = json.dumps(value).encode()
        monkeypatch.setattr(copy, "_png_pixel_png", lambda *a, **k: pytest.fail("Malformed recipe allocated pixels"))
        with pytest.raises(ValueError):
            copy.decode_png(copy.PNG_MAGIC + struct.pack(">I", len(metadata)) + metadata + pixels)
