"""The package acceptance check must not waive changed model results."""
from __future__ import annotations

import json
import gzip
from pathlib import Path
import subprocess
import shutil
import sys

import pytest

from scripts import validate_customer_copy as validation
from scripts.customer_copy import canonical_gzip


def pair(tmp_path: Path, left, right, name="evidence/example/manifest.json"):
    before, after = tmp_path / "before", tmp_path / "after"
    for directory, value in ((before, left), (after, right)):
        path = directory / name
        path.parent.mkdir(parents=True)
        path.write_bytes(value if isinstance(value, bytes) else json.dumps(value).encode())
    receipts = [{"artifacts": {name: validation.sha(folder / name)}} for folder in (before, after)]
    return before, after, *receipts


def test_changed_metrics_fail_even_when_scorer_migration_is_declared(tmp_path):
    old, new = "a" * 64, "b" * 64
    args = pair(tmp_path, {"scoring_code_sha256": old, "accuracy": .5},
                {"scoring_code_sha256": new, "accuracy": .6})
    result = validation.compare_artifacts(*args, [{"before": old, "after": new,
        "kind": "scoring_source", "reason": "Storage loader changed; scoring must remain equal"}])
    assert result["status"] == "failed"
    assert result["differences"][0]["kind"] == "content"


def test_exact_scorer_provenance_only_migration_passes(tmp_path):
    old, new = "a" * 64, "b" * 64
    args = pair(tmp_path, {"scoring_code_sha256": old, "accuracy": .5},
                {"scoring_code_sha256": new, "accuracy": .5})
    result = validation.compare_artifacts(*args, [{"before": old, "after": new,
        "kind": "scoring_source", "reason": "Storage loader source only"}])
    assert result["status"] == "passed"
    assert len(result["provenance_only_files"]) == 1


def test_binary_chart_bytes_cannot_be_waived(tmp_path):
    args = pair(tmp_path, b"before-chart", b"after-chart", name="evidence/example/charts/quality.png")
    result = validation.compare_artifacts(*args, [])
    assert result["status"] == "failed"
    assert result["differences"] == [{"path": "evidence/example/charts/quality.png", "kind": "binary_bytes"}]


def test_metric_cannot_masquerade_as_a_source_hash_pointer(tmp_path):
    old, new = "a" * 64, "b" * 64
    args = pair(tmp_path, {"accuracy": old}, {"accuracy": new})
    with pytest.raises(ValueError, match="provenance map"):
        validation.compare_artifacts(*args, [{"before": old, "after": new,
            "kind": "source_file_hash", "reason": "Invalid attempt", "file": "evidence/example/manifest.json",
            "pointer": "/accuracy"}])


def test_non_path_storage_equivalence_is_refused(tmp_path):
    args = pair(tmp_path, {"accuracy": "0.5"}, {"accuracy": "0.6"})
    with pytest.raises(ValueError, match="same JSON path"):
        validation.compare_artifacts(*args, [{"before": "0.5", "after": "0.6", "kind": "storage_path",
                                            "reason": "Invalid attempt"}])


def test_added_helper_provenance_is_exact_and_scoped(tmp_path):
    digest = "a" * 64
    args = pair(tmp_path, {"source_sha256": {}}, {"source_sha256": {"helper.py": digest}})
    result = validation.compare_artifacts(*args, [{"kind": "source_file_added", "after": digest,
        "reason": "New gzip reader is separately bound", "file": "evidence/example/manifest.json",
        "pointer": "/source_sha256/helper.py"}])
    assert result["status"] == "passed"


def test_relative_links_check_files_anchors_and_notebook_markdown(tmp_path):
    (tmp_path / "setup").mkdir()
    shutil.copy2(validation.ROOT / "setup/check_links.py", tmp_path / "setup/check_links.py")
    (tmp_path / "README.md").write_text("[Good](guide.md#known)\n[Bad file](missing.md)\n", encoding="utf-8")
    (tmp_path / "guide.md").write_text("# Known\n", encoding="utf-8")
    (tmp_path / "example.ipynb").write_text(json.dumps({"cells": [{"cell_type": "markdown",
        "source": ["[Bad heading](guide.md#absent)\n"]}]}), encoding="utf-8")
    report = validation.relative_links_worker(tmp_path, tmp_path / "receipt.json")
    assert report["status"] == "failed"
    assert report["relative_links_checked"] == 3
    assert {item["target"] for item in report["failures"]} == {"missing.md", "guide.md#absent"}
    assert report["network_requests"] == 0


def test_delivery_manifest_must_bind_transformed_artifact_bytes(tmp_path):
    directory = tmp_path / "evidence/example"
    directory.mkdir(parents=True)
    artifact = directory / "README.md"
    artifact.write_text("original", encoding="utf-8")
    validation.dump(directory / "manifest.json", {"artifacts_sha256": {"README.md": validation.sha(artifact)}})
    artifact.write_text("rewritten delivery links", encoding="utf-8")
    report = validation.artifact_integrity_worker(tmp_path, tmp_path / "receipt.json")
    assert report["status"] == "failed"
    assert report["artifact_hashes_checked"] == 1
    assert report["failures"][0]["artifact"] == "README.md"


def test_gzip_recompression_checks_original_and_current_containers(tmp_path):
    entries = []
    for name, mtime in (("current", 0), ("history", 42)):
        path = tmp_path / f"evidence/{name}.json.gz"
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = b'{"unchanged": true}\n'
        path.write_bytes(canonical_gzip(payload) if mtime == 0 else gzip.compress(payload, compresslevel=9, mtime=mtime))
        entry = {"stored_path": path.relative_to(tmp_path).as_posix(), "stored_sha256": validation.sha(path),
                 "content_sha256": validation.hashlib.sha256(payload).hexdigest()}
        entries.append(entry)
    current, historical = entries
    current.update(original_path=historical["stored_path"], original_stored_sha256=historical["stored_sha256"],
                   original_content_sha256=historical["content_sha256"])
    validation.dump(tmp_path / "evidence/packaging/compression.json", {"files": [current]})
    report = validation.gzip_integrity_worker(tmp_path, tmp_path / "receipt.json")
    assert report["status"] == "failed"
    assert report["containers"] == 2
    assert report["failures"] == ["evidence/history.json.gz"]
    assert report["files"][0]["recompressed_byte_identical"] is True


def test_archived_storage_path_is_normalized_before_its_suffix(tmp_path):
    before = "evidence/lab01/runs/base.json"
    stored = before + ".gz"
    archived = "evidence/packaging/originals/" + stored
    args = pair(tmp_path, {"source": before}, {"source": archived})
    result = validation.compare_artifacts(*args, [
        {"kind": "storage_path", "before": before, "after": stored, "reason": "Current gzip"},
        {"kind": "archive_path", "before": before, "after": archived, "reason": "Exact historical payload"}])
    assert result["status"] == "passed"


def test_offline_guard_blocks_external_and_allows_loopback():
    code = ("import os; os.environ['FSI_CUSTOMER_OFFLINE']='1'\n" + validation.NETWORK_GUARD +
        "\ntry:socket.socket().connect(('example.com',443))\n"
        "except RuntimeError:pass\nelse:raise AssertionError('External connection allowed')\n"
        "try:socket.socket().connect(('127.0.0.1',1))\n"
        "except RuntimeError:raise AssertionError('Loopback incorrectly blocked')\n"
        "except OSError:pass\n")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stdout + result.stderr


def test_existing_export_requires_exact_unrestored_bytes(tmp_path):
    (tmp_path / "README.md").write_text("Customer guide", encoding="utf-8")
    (tmp_path / "customer-data.tar.xz").write_bytes(b"archive payload")
    report = {"status": "complete", "files": {"README.md": {
        "storage": "file", "sha256": validation.sha(tmp_path / "README.md")}},
        "archive": {"path": "customer-data.tar.xz",
                    "sha256": validation.sha(tmp_path / "customer-data.tar.xz")},
        "delivered_bytes": 0}
    for _ in range(10):
        validation.dump(tmp_path / "CUSTOMER-COPY.json", report)
        measured = sum(p.stat().st_size for p in tmp_path.rglob("*") if p.is_file())
        if report["delivered_bytes"] == measured:
            break
        report["delivered_bytes"] = measured
    assert validation.delivery_snapshot(tmp_path)["status"] == "passed"
    (tmp_path / "restored-data.json").write_text("{}", encoding="utf-8")
    with pytest.raises(RuntimeError, match="exact, unrestored"):
        validation.delivery_snapshot(tmp_path)
    (tmp_path / "restored-data.json").unlink()
    (tmp_path / "README.md").write_text("Changed guide!", encoding="utf-8")
    with pytest.raises(RuntimeError, match="bytes differ"):
        validation.delivery_snapshot(tmp_path)


def test_diagnostic_never_passes_acceptance_and_collected_test_failures_count():
    receipt = {key: {"status": "passed"} for key in
               ("delivery", "relative_links", "rebuilt_relative_links", "artifact_integrity", "gzip_integrity")}
    receipt.update(published_file_preservation={"changed": []}, steps=[{"exit_code": 0}],
                   notebooks=[{"passed": True}], build_comparisons={"fixture": {"status": "passed"}},
                   supplemental_builds={pack: {"status": "passed"} for pack in
                                        (*validation.TELEMETRY_PACKS, validation.AMENDMENT_KEY)})
    assert validation.acceptance_failed(receipt) is False
    receipt["diagnostic_oversize"] = True
    assert validation.acceptance_failed(receipt) is True
    receipt["diagnostic_oversize"] = False
    receipt["steps"][0]["exit_code"] = 1
    assert validation.acceptance_failed(receipt) is True
    receipt["steps"][0]["exit_code"] = 0
    receipt["rebuilt_relative_links"]["status"] = "failed"
    assert validation.acceptance_failed(receipt) is True
    receipt["rebuilt_relative_links"]["status"] = "passed"
    receipt["supplemental_builds"].pop("b-code")
    assert validation.acceptance_failed(receipt) is True
    receipt["supplemental_builds"]["b-code"] = {"status": "failed"}
    assert validation.acceptance_failed(receipt) is True
    receipt["supplemental_builds"]["b-code"] = {"status": "passed"}
    receipt["supplemental_builds"].pop(validation.AMENDMENT_KEY)
    assert validation.acceptance_failed(receipt) is True


def test_preexisting_artifacts_cannot_masquerade_as_a_successful_rebuild(tmp_path):
    output = tmp_path / "manifest.json"
    original = b'{"historical_input":true}\n'
    output.write_bytes(original)
    validation.mark_generated_outputs(tmp_path, {output})
    assert output.read_bytes() == original  # Historical self-read inputs survive.
    with pytest.raises(RuntimeError, match="did not regenerate"):
        validation.verify_generated_outputs({output})
    output.write_bytes(original)
    validation.verify_generated_outputs({output})
    with pytest.raises(RuntimeError, match="did not regenerate"):
        validation.verify_generated_outputs({output, tmp_path / "missing.png"})


def test_generated_inventory_includes_metrics_and_composed_variant_reports(tmp_path):
    pattern = {p.relative_to(tmp_path).as_posix() for p in validation.generated_output_inventory(tmp_path, "a-code")}
    assert {"evidence/lab02/trackA/field-class-details.md", "evidence/lab02/trackA/training-telemetry.json",
            "evidence/lab02/trackA/label-space-sweep.json"} <= pattern
    composed = {p.relative_to(tmp_path).as_posix() for p in validation.generated_output_inventory(tmp_path, "3d")}
    assert "evidence/lab03d/tuned-extract-only/cases.jsonl" in composed
    assert "evidence/lab03d/tuned-code-only/summary.json" in composed
    lab4 = validation.generated_output_inventory(tmp_path, "lab04")
    assert tmp_path / "evidence/lab04/t75-retry1/report-status.json" in lab4
    assert tmp_path / "evidence/lab04/training.png" not in lab4  # Preserved service telemetry.


def test_document_link_equivalence_does_not_waive_changed_metrics(tmp_path):
    old = "[Internal execution notes](../../docs/T75-IMPLEMENTATION.md)"
    new = "[Execution guide](../../docs/labs/lab04.md)"
    name = "evidence/lab04/README.md"
    args = pair(tmp_path, (old + "\nAccuracy: 0.5\n").encode(),
                (new + "\nAccuracy: 0.6\n").encode(), name=name)
    guide = args[1] / "docs/labs/lab04.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("# Guide\n", encoding="utf-8")
    equivalence = {"kind": "document_link", "file": name, "before": old, "after": new,
                   "occurrences": 1, "reason": "Retarget an omitted internal note to its public guide"}
    result = validation.compare_artifacts(*args, [equivalence])
    assert result["status"] == "failed"
    (args[1] / name).write_bytes((new + "\nAccuracy: 0.5\n").encode())
    result = validation.compare_artifacts(*args, [equivalence])
    assert result["status"] == "passed"
    assert len(result["presentation_only_files"]) == 1
    assert result["provenance_only_files"] == []


def test_document_equivalence_refuses_general_text_substitutions(tmp_path):
    args = pair(tmp_path, b"Accuracy: 0.5", b"Accuracy: 0.6", name="evidence/example/README.md")
    with pytest.raises(ValueError, match="complete links"):
        validation.compare_artifacts(*args, [{"kind": "document_link", "file": "evidence/example/README.md",
            "before": "Accuracy: 0.5", "after": "Accuracy: 0.6", "occurrences": 1, "reason": "Invalid"}])


def telemetry_fixture(tmp_path, monkeypatch, mode="ok"):
    """A tiny real renderer exercises isolation and byte comparison, without plots."""
    root = tmp_path / "customer"
    root.mkdir()
    report_hash = "a" * 64
    relative = "evidence/round2/training-telemetry/b-pilots-" + report_hash[:16]
    source = root / "labs/round2/training_report.py"
    source.parent.mkdir(parents=True)
    code = ("from pathlib import Path\nimport hashlib, json\nMODE = " + repr(mode) + "\n" +
        "def render(*, root, pack):\n"
        "    root = Path(root)\n"
        "    inputs = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file()}\n"
        "    assert len(inputs) == 9 and not (root / 'data').exists()\n"
        "    folder = 'evidence/round2/training-telemetry/b-pilots-' + 'a' * 16\n"
        "    artifacts = {'training.json': b'{\"fixture\":true}\\n', 'training.md': b'Fixture report\\n', 'training.html': b'<p>Fixture</p>\\n', 'charts/training-loss.png': b'invented-chart-bytes'}\n"
        "    manifest = {'report_sha256': 'a' * 64, 'implementation_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'source_files_sha256': inputs, 'artifacts_sha256': {n: hashlib.sha256(v).hexdigest() for n, v in artifacts.items()}}\n"
        "    artifacts['manifest.json'] = (json.dumps(manifest, indent=2) + '\\n').encode()\n"
        "    if MODE == 'missing': del artifacts['training.md']\n"
        "    if MODE == 'extra': artifacts['extra.json'] = b'{}'\n"
        "    if MODE == 'changed': artifacts['charts/training-loss.png'] = b'changed-chart'\n"
        "    if MODE != 'noop':\n"
        "        for name, value in artifacts.items():\n"
        "            path = root / folder / name\n"
        "            path.parent.mkdir(parents=True, exist_ok=True)\n"
        "            path.write_bytes(value)\n"
        "    return {'output': folder, 'report_sha256': 'b' * 64 if MODE == 'identity' else 'a' * 64}\n")
    source.write_bytes(code.encode())
    inputs = {}
    for epoch in (1, 2, 3):
        for name in ("status.json", "submit.json", f"results/file-fixture{epoch}.csv"):
            path = root / f"evidence/round2/training/b-code-e{epoch}-lr03" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture-input\n")
            inputs[path.relative_to(root).as_posix()] = validation.sha(path)
    artifacts = {"training.json": b'{"fixture":true}\n', "training.md": b"Fixture report\n",
                 "training.html": b"<p>Fixture</p>\n", "charts/training-loss.png": b"invented-chart-bytes"}
    folder = root / relative
    for name, raw in artifacts.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    manifest = {"report_sha256": report_hash, "implementation_sha256": validation.sha(source),
                "source_files_sha256": dict(sorted(inputs.items())),
                "artifacts_sha256": {name: validation.hashlib.sha256(raw).hexdigest() for name, raw in artifacts.items()}}
    (folder / "manifest.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
    monkeypatch.setitem(validation.TELEMETRY_PACKS, "b-code", {
        "folder": relative, "renderer": "labs/round2/training_report.py", "inputs": 9, "historical": False})
    return root, folder, source, tmp_path / "receipts/telemetry.json"


def test_telemetry_rebuild_uses_only_hashed_inputs_and_preserves_published_bytes(tmp_path, monkeypatch):
    root, _, _, receipt = telemetry_fixture(tmp_path, monkeypatch)
    before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    result = validation.telemetry_worker(root, "b-code", receipt)
    assert result["status"] == "passed" and result["exact_files"] == 5
    assert len(result["input_sha256"]) == 9 and result["fresh_empty_destination"]
    assert before == {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    with pytest.raises(FileExistsError):
        validation.telemetry_worker(root, "b-code", receipt)


@pytest.mark.parametrize("mutation, message", [
    ("input", "input bytes"), ("source", "renderer source"), ("path", "input path"),
    ("published", "published artifact bytes"), ("extra", "artifact inventory"),
])
def test_telemetry_rebuild_refuses_input_source_and_inventory_drift(tmp_path, monkeypatch, mutation, message):
    root, folder, source, receipt = telemetry_fixture(tmp_path, monkeypatch)
    if mutation == "input":
        (root / "evidence/round2/training/b-code-e1-lr03/status.json").write_bytes(b"changed")
    elif mutation == "source":
        source.write_bytes(source.read_bytes() + b"# changed\n")
    elif mutation == "published":
        (folder / "training.md").write_bytes(b"changed")
    elif mutation == "extra":
        (folder / "extra.json").write_bytes(b"{}")
    else:
        manifest = json.loads((folder / "manifest.json").read_bytes())
        key = next(iter(manifest["source_files_sha256"]))
        manifest["source_files_sha256"]["../outside.json"] = manifest["source_files_sha256"].pop(key)
        validation.dump(folder / "manifest.json", manifest)
    with pytest.raises(ValueError, match=message):
        validation.telemetry_worker(root, "b-code", receipt)
    assert not receipt.parent.exists()


@pytest.mark.parametrize("mode", ["missing", "extra", "noop", "identity"])
def test_telemetry_rebuild_requires_complete_fresh_outputs_and_same_identity(tmp_path, monkeypatch, mode):
    root, _, _, receipt = telemetry_fixture(tmp_path, monkeypatch, mode)
    with pytest.raises(ValueError, match="declared artifacts|report identity"):
        validation.telemetry_worker(root, "b-code", receipt)


def test_telemetry_rebuild_never_waives_changed_chart_bytes(tmp_path, monkeypatch):
    root, _, _, receipt = telemetry_fixture(tmp_path, monkeypatch, "changed")
    result = validation.telemetry_worker(root, "b-code", receipt)
    assert result["status"] == "failed"
    assert result["differences"] == ["charts/training-loss.png"]


def test_telemetry_worker_refuses_scratch_inside_published_workspace(tmp_path, monkeypatch):
    root, _, _, _ = telemetry_fixture(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="outside the customer"):
        validation.telemetry_worker(root, "b-code", root / "receipt.json")


def test_historical_telemetry_source_is_exact_and_pin_cannot_follow_a_changed_manifest(tmp_path, monkeypatch):
    spec = validation.TELEMETRY_PACKS["a-extract"]
    assert validation.sha(validation.ROOT / spec["renderer"]) == spec["renderer_sha256"]
    root, _, _, receipt = telemetry_fixture(tmp_path, monkeypatch)
    monkeypatch.setitem(validation.TELEMETRY_PACKS["b-code"], "renderer_sha256", "0" * 64)
    with pytest.raises(ValueError, match="renderer source"):
        validation.telemetry_worker(root, "b-code", receipt)


def amendment_fixture(tmp_path, monkeypatch):
    root = tmp_path / "amendment-customer"
    root.mkdir()
    files = {}
    for area in ("responses", "pending"):
        for number in range(200):
            relative = validation.AMENDMENT_JOURNAL + f"/{area}/{number:064x}.json"
            raw = json.dumps({"fixture": number, "kind": area}).encode()
            files[relative] = {"sha256": validation.hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "utf8": raw.decode()}
    report = {"capture_files_sha256": {p: entry["sha256"] for p, entry in files.items()}}
    payload = {"schema": 1, "amendment_sha256": "", "files": files}
    manifest = {"schema": 1, "scope": "Invented capture bundle fixture", "amendment": {}, "bundle": {},
                "files": {p: {k: entry[k] for k in ("sha256", "bytes")} for p, entry in files.items()},
                "original_captures_unchanged": True,
                "confidentiality": {"captured_files_scanned": 400, "redactions": 0,
                    "existing_mapped_identifier_checks": "passed", "named_agent_and_operator_check": "passed",
                    "endpoint_and_url_check": "passed", "env_value_check": "passed"}}

    def publish(*, payload_bytes=None):
        report_path = root / validation.AMENDMENT_FOLDER / "report.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_bytes(json.dumps(report).encode())
        digest = validation.sha(report_path)
        monkeypatch.setattr(validation, "AMENDMENT_SHA256", digest)
        manifest["amendment"] = {"path": validation.AMENDMENT_FOLDER + "/report.json", "sha256": digest}
        payload["amendment_sha256"] = digest
        raw = payload_bytes if payload_bytes is not None else json.dumps(payload).encode()
        packed = canonical_gzip(raw)
        path = root / validation.AMENDMENT_BUNDLE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(packed)
        manifest["bundle"] = {"path": validation.AMENDMENT_BUNDLE, "sha256": validation.hashlib.sha256(packed).hexdigest(),
            "bytes": len(packed), "payload_sha256": validation.hashlib.sha256(raw).hexdigest(),
            "payload_bytes": len(raw), "encoding": "UTF-8 JSON in deterministic gzip"}
        validation.dump(root / validation.AMENDMENT_MANIFEST, manifest)
    publish()
    return root, report, payload, manifest, publish


def test_amendment_bundle_recovers_400_exact_bytes_without_writing(tmp_path, monkeypatch):
    root, report, payload, _, _ = amendment_fixture(tmp_path, monkeypatch)
    before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    received, captures, _ = validation.amendment_inputs(root)
    assert received == report and len(captures) == 400
    assert captures == {p: entry["utf8"].encode() for p, entry in payload["files"].items()}
    assert before == {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert not (root / "outputs").exists()


@pytest.mark.parametrize("mutation, error", [
    ("stored", "stored bytes"), ("missing", "400 exact captures"), ("extra", "400 exact captures"),
    ("value", "original hash"), ("metadata", "capture metadata"),
    ("path", "outside the allowlisted"), ("scan", "confidentiality checks"),
])
def test_amendment_bundle_rejects_tampering_missing_extra_and_escaping_captures(tmp_path, monkeypatch, mutation, error):
    root, report, payload, manifest, publish = amendment_fixture(tmp_path, monkeypatch)
    first = next(iter(payload["files"]))
    if mutation == "stored":
        path = root / validation.AMENDMENT_BUNDLE
        path.write_bytes(path.read_bytes() + b"extra")
    else:
        if mutation == "missing":
            del payload["files"][first]
        elif mutation == "extra":
            payload["files"][validation.AMENDMENT_JOURNAL + "/responses/" + "f" * 64 + ".json"] = payload["files"][first]
        elif mutation == "value":
            payload["files"][first]["utf8"] = "changed capture"
        elif mutation == "metadata":
            payload["files"][first]["unexpected"] = True
        elif mutation == "scan":
            manifest["confidentiality"]["redactions"] = 1
        else:
            escape = validation.AMENDMENT_JOURNAL + "/responses/../../outside.json"
            payload["files"][escape] = payload["files"].pop(first)
            manifest["files"][escape] = manifest["files"].pop(first)
            report["capture_files_sha256"][escape] = report["capture_files_sha256"].pop(first)
        publish()
    with pytest.raises(ValueError, match=error):
        validation.amendment_inputs(root)
    assert not (root / "outputs").exists()


def test_amendment_bundle_rejects_duplicate_json_keys_and_source_report_drift(tmp_path, monkeypatch):
    root, _, _, _, publish = amendment_fixture(tmp_path, monkeypatch)
    publish(payload_bytes=b'{"schema":1,"schema":1}')
    with pytest.raises(ValueError, match="Duplicate JSON key"):
        validation.amendment_inputs(root)
    publish()
    path = root / validation.AMENDMENT_FOLDER / "report.json"
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="historical amendment bytes changed"):
        validation.amendment_inputs(root)


def test_amendment_worker_rejects_incomplete_historical_artifact_inventory_before_restore(tmp_path, monkeypatch):
    root, _, _, _, _ = amendment_fixture(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="artifact inventory"):
        validation.amendment_worker(root, tmp_path / "receipts/amendment.json")
    assert not (tmp_path / "receipts").exists()
    with pytest.raises(ValueError, match="outside the customer"):
        validation.amendment_worker(root, root / "receipt.json")
