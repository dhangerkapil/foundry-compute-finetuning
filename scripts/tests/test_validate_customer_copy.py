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


def test_historical_link_requires_exact_external_binding_and_excluded_target(tmp_path):
    from types import SimpleNamespace

    name = "evidence/report.md"
    path = tmp_path / name
    path.parent.mkdir()
    path.write_bytes(b"[History](../docs/T11-PLAN.md)\n")
    digest = validation.sha(path)
    citation = "evidence/external.json"
    receipt = tmp_path / citation
    receipt.write_text(json.dumps({name: digest}), encoding="utf-8")
    link = SimpleNamespace(source=name, target="../docs/T11-PLAN.md")
    missing = tmp_path / "docs/T11-PLAN.md"
    proof = {"restored": [{"path": name, "sha256": digest, "cited_by": [citation]}]}
    assert validation.historical_link(tmp_path, link, missing, proof)["cited_by"] == citation
    assert not validation.historical_link(tmp_path, link, missing, {})
    assert not validation.historical_link(tmp_path, link, tmp_path / "docs/missing.md", proof)
    assert not validation.historical_link(tmp_path, link, tmp_path.parent / "docs/T11-PLAN.md", proof)
    receipt.write_text("{}", encoding="utf-8")
    assert not validation.historical_link(tmp_path, link, missing, proof)
    receipt.write_text(json.dumps({name: digest}), encoding="utf-8")
    path.write_bytes(path.read_bytes() + b" ")
    assert not validation.historical_link(tmp_path, link, missing, proof)


def test_site_links_need_a_bound_build_and_unchanged_authored_pages(tmp_path):
    workspace = tmp_path / "workshop"
    (workspace / "setup").mkdir(parents=True)
    shutil.copy2(validation.ROOT / "setup/check_links.py", workspace / "setup/check_links.py")
    name = "site/content/intro.md"
    authored = workspace / name
    authored.parent.mkdir(parents=True)
    authored.write_bytes(b"[Assembled guide](guides/page.md)\n")
    output = tmp_path / "links.json"
    assert validation.relative_links_worker(workspace, output)["status"] == "failed"
    manifest = tmp_path / "core/WORKSHOP.json"
    manifest.parent.mkdir()
    manifest.write_bytes(b"{}")
    index = {name: {"sha256": validation.sha(authored)}, "labs/lab/example.ipynb": {}}
    report = {"status": "passed", "warnings": 0, "changed_inputs": 0, "files": 2,
              "manifest_sha256": validation.sha(manifest), "checks": {},
              "notebooks": 1, "guides": 1, "results": 1, "links": 12, "pages": 4}
    for label in validation.SITE_CHECKS:
        log = tmp_path / (label + ".log")
        log.write_bytes(b"check completed\n")
        report["checks"][label] = {"exit_code": 0, "log_sha256": validation.sha(log)}
    site = tmp_path / "site.json"
    validation.dump(site, report)
    with pytest.raises(ValueError, match="Page missing"):
        validation.rendered_inputs(site, tmp_path, index)
    page = tmp_path / "tree/site/docs/intro.md"
    page.parent.mkdir(parents=True)
    page.write_bytes(b"Generated page")
    _, covered = validation.rendered_inputs(site, tmp_path, index)
    verified = validation.relative_links_worker(workspace, output, covered)
    assert verified["status"] == "passed" and verified["pages_checked_in_build"] == 1
    authored.write_bytes(b"An edited source file")
    assert validation.relative_links_worker(workspace, output, covered)["status"] == "failed"
    (tmp_path / "build.log").write_bytes(b"edited")
    with pytest.raises(ValueError, match="Unverified site step"):
        validation.rendered_inputs(site, tmp_path, index)
    manifest.write_bytes(b"changed")
    with pytest.raises(ValueError, match="mismatched site"):
        validation.rendered_inputs(site, tmp_path, index)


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


def test_notebook_outputs_do_not_exempt_published_oracles(tmp_path):
    lab = tmp_path / "evidence/lab03a"
    old = lab / "oracle/scorecard.md"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"published")
    protected = validation.files_under(tmp_path)
    assert set(protected) == {"evidence/lab03a/oracle/scorecard.md"}
    new = lab / "notebook-oracle/scorecard.md"
    new.parent.mkdir()
    new.write_bytes(b"learner")
    assert validation.preservation(tmp_path, protected) == {"protected_files": 1, "changed": []}
    old.write_bytes(b"learner")
    assert validation.preservation(tmp_path, protected)["changed"] == list(protected)
    old.unlink()
    assert validation.preservation(tmp_path, protected)["changed"] == list(protected)
    assert lab / "examples.md" in validation.generated_output_inventory(tmp_path, "3a")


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


def test_v2_discovery_enumerates_every_book_track_and_test_folder():
    names = (set(validation.TRACK_BOOKS) | {validation.PROGRAMMED_BOOK}
             | {f"labs/ex{i}/demo.ipynb" for i in range(16)}
             | {folder + "/test_offline.py" for folder in validation.PROGRAMMED_TESTS}
             | {"scripts/tests/test_one.py", "scripts/tests/test_two.py", "docs/setup.md"})
    folders, tasks = validation.execution_inventory(names, names)
    assert folders == sorted(validation.PROGRAMMED_TESTS | {"scripts/tests"})
    assert len(tasks) == 21
    for book in validation.TRACK_BOOKS:
        assert [track for path, track in tasks if path == book] == ["A", "B"]
    assert (validation.PROGRAMMED_BOOK, None) in tasks
    for change in [names - {"labs/ex0/demo.ipynb"}, names - {"scripts/tests/test_one.py"},
                   names | {"labs/new/book.ipynb"}]:
        with pytest.raises(ValueError, match="differs"):
            validation.execution_inventory(names, change)
    with pytest.raises(ValueError, match="incomplete"):
        validation.execution_inventory([], [])
    extended = names | {"labs/new/book.ipynb"}
    assert len(validation.execution_inventory(extended, extended)[1]) == 22


def test_split_gate_rejects_skipped_suites_and_missing_executions(tmp_path):
    from scripts import customer_reports as reports

    xml = tmp_path / "cases.xml"
    assert validation.test_counts(xml)["collected"] == 0
    xml.write_text("<testsuites><testsuite><testcase/><testcase><skipped/></testcase>"
                   "</testsuite></testsuites>", encoding="utf-8")
    row = {"path": "suite", "exit_code": 0, **validation.test_counts(xml)}
    assert row["collected"] == 2 and row["skipped"] == 1
    exact = reports.compare(b"report", b"report")
    checks = {k: {"status": "passed", "kernel": k, "checks": {
        name: {"status": "passed", "files": {name: exact}} for name in reports.expected_checks(k)}}
        for k in ("main", "programmed")}
    receipt = {"execution_inventory": {"folders": ["suite"], "executions": [["book", "B"]]},
               "site": {"status": "passed"},
               "rebuilt_relative_links": {"reading_reports": {"report.md": {}}},
               "report_replays": checks,
               "notebooks": [{"path": "book", "track": "B"}], "test_folders": [row],
               "build_comparisons": dict.fromkeys(validation.PACKS)}
    assert not validation.split_incomplete(receipt)
    assert validation.split_incomplete({**receipt, "rebuilt_relative_links": {}})
    assert validation.split_incomplete({**receipt, "site": {"status": "failed"}})
    for key, value in [("exit_code", 1), ("failed", 1), ("skipped", 2), ("collected", 0)]:
        assert validation.split_incomplete({**receipt, "test_folders": [{**row, key: value}]})
    for key in ["notebooks", "test_folders", "build_comparisons", "report_replays"]:
        assert validation.split_incomplete({**receipt, key: []})
    checks["main"]["checks"].pop("hc5/3A")
    assert validation.split_incomplete(receipt)


def test_raw_comparison_reproduces_the_exact_publication_edit_and_binds_sources(tmp_path):
    name = validation.PREVIEW + "README.md"
    source = "labs/lab02/preview_index.py"
    label = b"Required evidence standard"
    link = b"[" + label + b"](../../../../" + validation.SECTION_SEVEN + b")"
    left, right = b"Score 0.50\n" + link, b"Score 0.50\n" + label
    before, after, old, new = pair(tmp_path, left, right, name)
    for root, value in ((before, link), (after, label)):
        (root / source).parent.mkdir(parents=True)
        (root / source).write_bytes(b"citation = '" + value + b"'\n")
    entry = {"path": source, "source_sha256": validation.sha(before / source),
             "published_sha256": validation.sha(after / source)}
    proof = {"kind": "published_copy_neutral_relabel", "files": [entry]}

    def compare():
        return validation.compare_artifacts(before, after, old, new, [], publication=proof)

    result = compare()
    assert result["status"] == "passed" and result["exact_files"] == 0
    assert result["presentation_only_files"][0]["path"] == name
    (after / name).write_bytes(right.replace(b"0.50", b"0.51"))
    with pytest.raises(ValueError, match="worker receipt"):
        compare()
    new["artifacts"][name] = validation.sha(after / name)
    assert compare()["status"] == "failed"
    (after / name).write_bytes(right)
    new["artifacts"][name] = validation.sha(after / name)
    entry["source_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="publication edit"):
        compare()
    entry["source_sha256"] = validation.sha(before / source)
    (after / source).write_bytes(label + b"\nmetric = 0.51\n")
    entry["published_sha256"] = validation.sha(after / source)
    with pytest.raises(ValueError, match="publication edit"):
        compare()


def test_raw_hash_change_requires_both_bound_inputs_and_all_other_bytes(tmp_path):
    name, source = "evidence/lab00/run2/independent-audit.json", "labs/lab00/evaluate_run2.py"
    before, after, old, new = pair(tmp_path, {}, {}, name)
    for root, suffix, receipt in [(before, b"AgentBus", old), (after, b"BuildCoordinator", new)]:
        (root / source).parent.mkdir(parents=True)
        (root / source).write_bytes(b"Run paid scoring through " + suffix)
        validation.dump(root / name, {"score": 0.5, "source_sha256": {source: validation.sha(root / source)}})
        receipt["artifacts"][name] = validation.sha(root / name)
    proof = {"kind": "published_copy_neutral_relabel", "files": [
        {"path": source, "source_sha256": validation.sha(before / source),
         "published_sha256": validation.sha(after / source)}]}

    def compare():
        new["artifacts"][name] = validation.sha(after / name)
        return validation.compare_artifacts(before, after, old, new, [], publication=proof)

    assert compare()["provenance_only_files"][0]["path"] == name
    raw = (after / name).read_bytes()
    (after / name).write_bytes(raw + b"\n")
    assert compare()["status"] == "failed"
    (after / name).write_bytes(raw.replace(validation.sha(after / source).encode(), b"0" * 64))
    with pytest.raises(ValueError, match="actual file"):
        compare()


def test_reading_view_is_sparse_preserves_raw_bytes_and_checks_every_link(tmp_path):
    root = tmp_path / "workspace"
    (root / "setup").mkdir(parents=True)
    shutil.copyfile(validation.ROOT / "setup/check_links.py", root / "setup/check_links.py")
    md = "evidence/fixture/scorecard.md"
    html = "evidence/lab03c/notebook-oracle/scorecard.html"
    unchanged = "evidence/fixture/decision.md"
    target = b"../../" + validation.SECTION_SEVEN
    title = b"Workshop evidence contract"
    source = {
        md: b"# Score\r\n[" + title + b"](" + target + b")\r\n[Decision](decision.md)\r\n",
        html: b'<a href="../' + target + b'">' + title + b'</a>\n'
              b'[Workshop evidence standard](../' + target + b')\n<img src="absent.png">',
        unchanged: b"[Score](scorecard.md#score)\n",
    }
    for name, raw in source.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(raw)
    reports = {name: validation.sha(root / name) for name in source}
    report = validation.relative_links_worker(root, tmp_path / "links.json", raw_reports=reports)
    assert report["status"] == "failed" and [r["target"] for r in report["failures"]] == ["absent.png"]
    view = tmp_path / "rebuilt-reading"
    assert (view / md).read_bytes() == (b"# Score\r\nWorkshop evidence contract (internal build note omitted)"
                                         b"\r\n[Decision](decision.md)\r\n")
    assert not (view / unchanged).exists()
    assert {name: row["substitutions"] for name, row in report["reading_reports"].items()} == {
        md: 1, html: 2, unchanged: 0}
    for name, row in report["reading_reports"].items():
        assert (root / name).read_bytes() == source[name]
        assert row["raw_sha256"] == reports[name]
        assert row["reading_sha256"] == validation.sha((view if name != unchanged else root) / name)
    (root / md).write_bytes(source[md] + b"unverified")
    with pytest.raises(ValueError, match="Raw report changed"):
        validation.reading_reports(root, tmp_path / "other", reports)


def test_reading_label_cannot_hide_other_omitted_links_or_edit_extra_bytes(monkeypatch):
    from scripts import customer_copy

    name = "evidence/fixture/scorecard.md"
    other = b"[Unrelated](../../docs/PLAN.md#3-other)"
    assert validation.reading_document(name, other) == (other, 0)
    with pytest.raises(ValueError, match="section 7"):
        validation.reading_document(name, b"[Workshop evidence standard](../" + validation.SECTION_SEVEN + b")")
    original = customer_copy.omit_internal_links

    def altered(*args):
        text, edits = original(*args)
        return text + b" ", edits

    monkeypatch.setattr(customer_copy, "omit_internal_links", altered)
    with pytest.raises(ValueError, match="substitution"):
        validation.reading_document(name, b"[Workshop evidence standard](../../" + validation.SECTION_SEVEN + b")")
