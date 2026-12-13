"""Validate a customer export with a fresh venv and saved evidence only.

Maintainer command, run through an AgentBus durable job::

    python scripts/validate_customer_copy.py --baseline outputs/t74-before

The delivery size is measured before restoring the data archive or installing
dependencies. Notebook and evidence checks use the exported source and a new
venv. Evidence builders operate on disposable copies, preserving the published
customer evidence. The baseline is an independently captured pre-change tree.
"""
from __future__ import annotations

import argparse
from datetime import UTC, date, datetime
import gzip
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace
from urllib.parse import unquote, urldefrag


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
FIXED_TIME = "2026-12-12T00:00:00+00:00"
# Verify consumers of historical manifests before any independent rebuild
# replaces those manifests in this disposable tree.
PACKS = ("fixture", "lab00-run2", "3a", "3b", "3c", "3d", "lab04", "lab02-preview",
         "lab00", "a-extract", "b-extract", "a-code", "b-code")
# These later supporting reports are rebuilt against their delivered originals,
# not added to the older 13-pack baseline, which predates the B-pilot report.
TELEMETRY_PACKS = {
    "a-extract": {
        "folder": "evidence/round2/training-telemetry/a-pilots-b83d65536ec647b6",
        "renderer": "evidence/packaging/sources/training-report-a-95e768a.py.txt",
        "renderer_sha256": "1228878ee4259db0c0b793e2ddc435632f560a3e21fe1522bd3755f818808fc3",
        "inputs": 6, "historical": True},
    "b-code": {
        "folder": "evidence/round2/training-telemetry/b-pilots-8becc1ab1b775672",
        "renderer": "labs/round2/training_report.py",
        "inputs": 9, "historical": False},
}
TELEMETRY_ARTIFACTS = {"training.json", "training.md", "training.html", "charts/training-loss.png"}
AMENDMENT_KEY = "a-extract-validation-amendment"
AMENDMENT_FOLDER = "evidence/round2/metric-amendments/a-extract/r1-medium-4096/fe46040a19bd6e5f-4e9cdf1c437347e6"
AMENDMENT_SHA256 = "2ab682c1a6feb30b5c500cd381c265e7c45ff6c81b28db9d030ee7e6a36b3224"
AMENDMENT_BUNDLE = "evidence/packaging/amendment-inputs-r1-medium-4096.json.gz"
AMENDMENT_MANIFEST = "evidence/packaging/amendment-inputs-r1-medium-4096.manifest.json"
AMENDMENT_JOURNAL = "outputs/round2/a-extract/validation/r1-medium-4096"
REPORT_NAMES = {"scorecard.md", "scorecard.html", "examples.md", "cost_latency.md",
                "manifest.json", "training.png", "decision.md"}
FRESHNESS_SENTINEL_NS = 946684800_000_000_000  # 2000-01-01, representable on Windows.
NETWORK_GUARD = '''"""Installed only in the disposable validation venv."""
import ipaddress
import os
import socket

if os.environ.get("FSI_CUSTOMER_OFFLINE") == "1":
    def allowed(address):
        if not isinstance(address, tuple):
            return True  # Local Unix-domain socket.
        host = str(address[0]).lower()
        if host == "localhost":
            return True
        try:
            return ipaddress.ip_address(host.split("%", 1)[0]).is_loopback
        except ValueError:
            return False

    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex
    original_sendto = socket.socket.sendto
    def connect(self, address):
        if not allowed(address):
            raise RuntimeError("External network disabled during customer-copy validation")
        return original_connect(self, address)
    def connect_ex(self, address):
        if not allowed(address):
            raise RuntimeError("External network disabled during customer-copy validation")
        return original_connect_ex(self, address)
    def sendto(self, data, *args):
        if args and not allowed(args[-1]):
            raise RuntimeError("External network disabled during customer-copy validation")
        return original_sendto(self, data, *args)
    socket.socket.connect = connect
    socket.socket.connect_ex = connect_ex
    socket.socket.sendto = sendto
'''


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def runtime_identity() -> dict:
    return {"python_version": sys.version, "implementation": sys.implementation.name,
            "platform": platform.platform(), "machine": platform.machine(),
            "executable_name": Path(sys.executable).name, "executable_sha256": sha(Path(sys.executable)),
            "validator_sha256": VALIDATOR_SHA256}


def enabled(root: Path) -> None:
    """Honor the source project's stop switch before starting each long step."""
    cli = Path(os.environ.get("LOCALAPPDATA", "")) / "AgentBus/bin/agentbus.cmd"
    command = str(cli) if cli.is_file() else shutil.which("agentbus")
    if command:
        result = subprocess.run([command, "is-enabled", str(root)], capture_output=True)
        if result.returncode:
            raise SystemExit("AgentBus is disabled; customer validation did not start")


def clean_environment(venv: Path, home: Path, *, offline: bool) -> dict[str, str]:
    result = dict(os.environ)
    prefixes = ("AZURE_", "ARM_", "OPENAI_", "FOUNDRY_", "MSI_", "IDENTITY_", "AGENTBUS_",
                "AWS_", "GOOGLE_", "ANTHROPIC_")
    for key in list(result):
        if key.startswith(prefixes) or key in {"PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV"}:
            del result[key]
    result.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
                  JUPYTER_PATH=str(venv / "share/jupyter"),
                  JUPYTER_CONFIG_DIR=str(home / "jupyter-config"),
                  JUPYTER_DATA_DIR=str(home / "jupyter-data"),
                  IPYTHONDIR=str(home / "ipython"),
                  AZURE_CONFIG_DIR=str(home / "empty-azure-profile"),
                  FSI_CUSTOMER_OFFLINE="1" if offline else "0")
    for name in ("jupyter-config", "jupyter-data", "ipython", "empty-azure-profile"):
        (home / name).mkdir(parents=True, exist_ok=True)
    return result


def files_under(root: Path) -> dict[str, str]:
    """Bind published delivery files, excluding caches and generated checks."""
    result = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if (not path.is_file() or any(part in {".venv", "outputs", "__pycache__", ".pytest_cache",
                ".ipynb_checkpoints"} or part.endswith(".egg-info") for part in relative.parts)):
            continue
        if relative.parts[0] == "evidence" and {"oracle", "notebook-oracle"} & set(relative.parts):
            continue
        result[relative.as_posix()] = sha(path)
    return result


def copy_tree(source: Path, target: Path) -> None:
    """Copy one project snapshot only, without local state or credentials."""
    excluded = {".git", ".agents", ".venv", "outputs", "__pycache__", ".pytest_cache",
                ".ipynb_checkpoints", "node_modules", ".env"}

    def ignore(folder, names):
        return [name for name in names if name in excluded or name.endswith((".pyc", ".egg-info"))]

    if target.exists():
        raise ValueError("Validation snapshot target already exists")
    shutil.copytree(source, target, ignore=ignore)


def delivery_snapshot(root: Path) -> dict:
    """Verify the exact unrestored delivery bytes before installing anything."""
    root = root.resolve()
    manifest = root / "CUSTOMER-COPY.json"
    report = json.loads(manifest.read_text(encoding="utf-8"))
    expected = {name: item["sha256"] for name, item in report["files"].items()
                if item["storage"] == "file"}
    expected[report["archive"]["path"]] = report["archive"]["sha256"]
    actual = {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    if set(actual) != set(expected) | {"CUSTOMER-COPY.json"}:
        raise RuntimeError("Existing export must be an exact, unrestored delivery without extra files")
    for name, digest in expected.items():
        path = actual[name]
        if (not path.resolve().is_relative_to(root)
                or any(part.is_symlink() for part in (path, *path.parents))
                or sha(path) != digest):
            raise RuntimeError(f"Delivered bytes differ from the export manifest: {name}")
    size = sum(path.stat().st_size for path in actual.values())
    if size != report["delivered_bytes"]:
        raise RuntimeError("Export manifest does not report its exact delivered size")
    within_limit = size < 40_000_000
    if report["status"] != ("complete" if within_limit else "too_large"):
        raise RuntimeError("Export manifest status disagrees with its measured size")
    if any(p.name in {".git", ".agents", ".env"} for p in root.rglob("*")):
        raise RuntimeError("Clean export contains history, coordination state, or credentials")
    return {"status": "passed" if within_limit else "failed", "bytes": size,
            "decimal_mb": size / 1_000_000, "limit_bytes": 40_000_000,
            "manifest_status": report["status"], "manifest_sha256": sha(manifest),
            "delivered_hashes_verified": len(expected)}


def acceptance_failed(receipt: dict) -> bool:
    """A diagnostic run remains failed even when its independent checks pass."""
    return (receipt.get("diagnostic_oversize", False)
            or receipt["delivery"]["status"] != "passed"
            or bool(receipt["published_file_preservation"]["changed"])
            or any(receipt[key]["status"] != "passed" for key in
                   ("relative_links", "rebuilt_relative_links", "artifact_integrity", "gzip_integrity"))
            or any(step["exit_code"] != 0 for step in receipt["steps"])
            or any(not notebook["passed"] for notebook in receipt["notebooks"])
            or any(check["status"] != "passed" for check in receipt["build_comparisons"].values())
            or set(receipt.get("supplemental_builds", {})) != set(TELEMETRY_PACKS) | {AMENDMENT_KEY}
            or any(check.get("status") != "passed" for check in receipt.get("supplemental_builds", {}).values()))


def telemetry_worker(workspace: Path, pack: str, output: Path) -> dict:
    """Rebuild one saved telemetry pack in a new root containing only its inputs."""
    workspace, output = workspace.resolve(), output.resolve()
    if output.is_relative_to(workspace):
        raise ValueError("Telemetry receipts and scratch roots must be outside the customer workspace")
    spec = TELEMETRY_PACKS[pack]
    folder = workspace / spec["folder"]
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes())
    report_hash = manifest.get("report_sha256", "")
    if (not re.fullmatch(r"[0-9a-f]{64}", report_hash)
            or not folder.name.endswith("-" + report_hash[:16])):
        raise ValueError("Telemetry report identity differs from its recorded folder")
    expected_names = TELEMETRY_ARTIFACTS | {"manifest.json"}
    actual_names = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    if actual_names != expected_names or set(manifest.get("artifacts_sha256", {})) != TELEMETRY_ARTIFACTS:
        raise ValueError("Telemetry published artifact inventory differs from the five-file contract")
    expected = {name: sha(folder / name) for name in expected_names}
    if any(expected[name] != digest for name, digest in manifest["artifacts_sha256"].items()):
        raise ValueError("Telemetry published artifact bytes differ from their manifest")
    renderer_path = workspace / spec["renderer"]
    renderer_bytes = renderer_path.read_bytes()
    renderer_hash = hashlib.sha256(renderer_bytes).hexdigest()
    if (renderer_hash != manifest.get("implementation_sha256")
            or renderer_hash != spec.get("renderer_sha256", renderer_hash)):
        raise ValueError("Telemetry renderer source differs from the recorded implementation")
    inputs = manifest.get("source_files_sha256", {})
    if not isinstance(inputs, dict) or len(inputs) != spec["inputs"]:
        raise ValueError("Telemetry input inventory differs from its recorded pack")
    input_bytes = {}
    for relative, digest in inputs.items():
        pattern = (r"evidence/round2/training/" + re.escape(pack)
                   + r"-e[123]-lr03/(?:status\.json|submit\.json|results/file-[A-Za-z0-9_-]+\.csv)")
        if (not re.fullmatch(pattern, relative) or not isinstance(digest, str)
                or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError("Telemetry input path or hash is outside the declared training receipts")
        path = workspace / relative
        if not path.resolve().is_relative_to(workspace):
            raise ValueError("Telemetry input escaped the customer workspace")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Telemetry input bytes differ from their recorded hash")
        input_bytes[relative] = raw
    output.parent.mkdir(parents=True, exist_ok=True)
    scratch = output.parent / (output.stem + "-scratch")
    scratch.mkdir(exist_ok=False)
    for relative, raw in input_bytes.items():
        path = scratch / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    sys.path[:0] = [str(workspace), str(workspace / "harness")]
    loader = importlib.machinery.SourceFileLoader("customer_saved_telemetry_" + pack.replace("-", "_"), str(renderer_path))
    module_spec = importlib.util.spec_from_loader(loader.name, loader)
    renderer = importlib.util.module_from_spec(module_spec)
    # Execute the verified bytes, never a timestamp-based cached .pyc.
    exec(compile(renderer_bytes, str(renderer_path), "exec"), renderer.__dict__)
    details = renderer.render(root=scratch) if spec["historical"] else renderer.render(root=scratch, pack=pack)
    if details.get("output") != spec["folder"] or details.get("report_sha256") != report_hash:
        raise ValueError("Rebuilt telemetry report identity differs from the delivered report")
    wanted = set(inputs) | {spec["folder"] + "/" + name for name in expected_names}
    actual = {p.relative_to(scratch).as_posix() for p in scratch.rglob("*") if p.is_file()}
    if actual != wanted:
        raise ValueError("Telemetry renderer did not create exactly the declared artifacts")
    if (sha(renderer_path) != renderer_hash or any(sha(workspace / name) != digest
            or sha(scratch / name) != digest for name, digest in inputs.items())
            or any(sha(folder / name) != digest for name, digest in expected.items())):
        raise ValueError("Telemetry inputs, source or published artifacts changed during rebuilding")
    rebuilt = {name: sha(scratch / spec["folder"] / name) for name in expected_names}
    differences = sorted(name for name in expected_names if rebuilt[name] != expected[name])
    receipt = {"status": "failed" if differences else "passed", "pack": pack,
        "scope": "Exact rebuild of delivered supporting training telemetry; no dataset reads or model calls",
        "runtime": runtime_identity(), "report_sha256": report_hash,
        "renderer": spec["renderer"], "renderer_sha256": renderer_hash,
        "input_sha256": inputs, "published_sha256": expected, "rebuilt_sha256": rebuilt,
        "exact_files": len(expected_names) - len(differences), "differences": differences,
        "scratch_root": scratch.name, "fresh_empty_destination": True}
    dump(output, receipt)
    return receipt


def strict_json(raw: bytes):
    def object_pairs(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError("Duplicate JSON key in reconstruction metadata")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=object_pairs)


def amendment_inputs(workspace: Path) -> tuple[dict, dict[str, bytes], dict]:
    """Verify the public capture bundle against the unchanged historical report."""
    manifest = strict_json((workspace / AMENDMENT_MANIFEST).read_bytes())
    if (set(manifest) != {"schema", "scope", "amendment", "bundle", "files", "confidentiality", "original_captures_unchanged"}
            or manifest["schema"] != 1
            or manifest["amendment"] != {"path": AMENDMENT_FOLDER + "/report.json", "sha256": AMENDMENT_SHA256}):
        raise ValueError("Amendment bundle manifest differs from its declared historical source")
    raw_report = (workspace / AMENDMENT_FOLDER / "report.json").read_bytes()
    if hashlib.sha256(raw_report).hexdigest() != AMENDMENT_SHA256:
        raise ValueError("Published historical amendment bytes changed")
    report = strict_json(raw_report)
    scan = manifest["confidentiality"]
    if (scan.get("captured_files_scanned") != 400 or scan.get("redactions") != 0
            or manifest["original_captures_unchanged"] is not True
            or any(scan.get(key) != "passed" for key in ("existing_mapped_identifier_checks",
                "named_agent_and_operator_check", "endpoint_and_url_check", "env_value_check"))):
        raise ValueError("Amendment publication lacks the required exact-content confidentiality checks")
    bundle = manifest["bundle"]
    if (set(bundle) != {"path", "sha256", "bytes", "payload_sha256", "payload_bytes", "encoding"}
            or bundle["path"] != AMENDMENT_BUNDLE):
        raise ValueError("Amendment bundle path or metadata differs from its allowlist")
    packed = (workspace / AMENDMENT_BUNDLE).read_bytes()
    if packed[:8] != bytes.fromhex("1f8b080000000000"):
        raise ValueError("Amendment gzip must have zero mtime and no filename or extra fields")
    if len(packed) != bundle["bytes"] or hashlib.sha256(packed).hexdigest() != bundle["sha256"]:
        raise ValueError("Amendment gzip stored bytes changed")
    payload = gzip.decompress(packed)
    if len(payload) != bundle["payload_bytes"] or hashlib.sha256(payload).hexdigest() != bundle["payload_sha256"]:
        raise ValueError("Amendment gzip payload bytes changed")
    value = strict_json(payload)
    if (set(value) != {"schema", "amendment_sha256", "files"} or value["schema"] != 1
            or value["amendment_sha256"] != AMENDMENT_SHA256):
        raise ValueError("Amendment payload is not bound to the historical report")
    expected = report["capture_files_sha256"]
    if len(expected) != 400 or set(value["files"]) != set(expected) or set(manifest["files"]) != set(expected):
        raise ValueError("Amendment requires all 400 exact captures, without extras")
    result = {}
    for relative, digest in expected.items():
        if not re.fullmatch(re.escape(AMENDMENT_JOURNAL) + r"/(?:responses|pending)/[0-9a-f]{64}\.json", relative):
            raise ValueError("Amendment capture path is outside the allowlisted validation journal")
        entry = value["files"][relative]
        if (set(entry) != {"sha256", "bytes", "utf8"} or not isinstance(entry["utf8"], str)
                or manifest["files"][relative] != {"sha256": digest, "bytes": entry["bytes"]}):
            raise ValueError("Amendment capture metadata differs from its published hash")
        raw = entry["utf8"].encode("utf-8")
        if entry["sha256"] != digest or len(raw) != entry["bytes"] or hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Amendment capture bytes differ from their original hash")
        result[relative] = raw
    return report, result, manifest


def amendment_worker(workspace: Path, output: Path) -> dict:
    """Rebuild only the historical validation amendment from exact public inputs."""
    workspace, output = workspace.resolve(), output.resolve()
    if output.is_relative_to(workspace):
        raise ValueError("Amendment scratch roots must be outside the customer workspace")
    report, restored, bundle_manifest = amendment_inputs(workspace)
    folder = workspace / AMENDMENT_FOLDER
    names = {"report.json", "report.md", "original-result.json", "original-contract.json", "original-budget.json",
             "original-infer.py.txt", "original-evaluate.py.txt", "scoring-source.py.txt", "report-source.py.txt"}
    if {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} != names:
        raise ValueError("Historical amendment artifact inventory changed")
    expected = {name: sha(folder / name) for name in names}
    original_paths = {
        "result": "evidence/round2/a-extract/validation/r1-medium-4096.json",
        "contract": AMENDMENT_JOURNAL + "/contract.json", "budget": AMENDMENT_JOURNAL + "/budget.json",
        "infer": "evidence/round2/reconciliation/infer-before-pacing-fix.py",
        "evaluate": "evidence/round2/reconciliation/evaluate-before-empty-metric-fix.py"}
    if set(report["original_sources"]) != set(original_paths):
        raise ValueError("Historical amendment original-source inventory changed")
    for kind, relative in original_paths.items():
        raw = (folder / ("original-" + kind + (".py.txt" if kind in {"infer", "evaluate"} else ".json"))).read_bytes()
        if report["original_sources"][kind] != {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}:
            raise ValueError("Historical amendment original-source bytes or path changed")
        restored[relative] = raw
    output.parent.mkdir(parents=True, exist_ok=True)
    scratch = output.parent / (output.stem + "-scratch")
    scratch.mkdir(exist_ok=False)
    for relative, raw in restored.items():
        path = scratch / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    sys.path[:0] = [str(workspace), str(workspace / "harness")]
    module = importlib.import_module("labs.round2.describe_validation")
    for source, artifact in ((Path(module.__file__), "report-source.py.txt"),
                             (Path(module.evaluate.__file__), "scoring-source.py.txt")):
        if not source.resolve().is_relative_to(workspace) or source.read_bytes() != (folder / artifact).read_bytes():
            raise ValueError("Amendment builder source differs from its exact published snapshot")
    # This call is fixed to validation. It cannot select a sealed split.
    records = module.evaluate.load_records("a-extract", "val", "round2", root=workspace)
    rebuilt_folder, result = module.publish("a-extract", "r1-medium-4096", root=scratch, records=records)
    if rebuilt_folder.relative_to(scratch).as_posix() != AMENDMENT_FOLDER:
        raise ValueError("Rebuilt amendment identity differs from its historical path")
    wanted = set(restored) | {AMENDMENT_FOLDER + "/" + name for name in names}
    if {p.relative_to(scratch).as_posix() for p in scratch.rglob("*") if p.is_file()} != wanted:
        raise ValueError("Amendment builder did not create exactly its declared artifacts")
    if any((scratch / relative).read_bytes() != raw for relative, raw in restored.items()):
        raise ValueError("Amendment rebuild changed an original input")
    if any(sha(folder / name) != digest for name, digest in expected.items()):
        raise ValueError("Amendment rebuild changed a published artifact")
    rebuilt = {name: sha(rebuilt_folder / name) for name in names}
    differences = sorted(name for name in names if expected[name] != rebuilt[name])
    receipt = {"status": "failed" if differences else "passed", "scope": "Exact historical validation amendment rebuild; no sealed reads or model calls",
        "runtime": runtime_identity(), "bundle_sha256": bundle_manifest["bundle"]["sha256"],
        "published_amendment_sha256": AMENDMENT_SHA256, "restored_capture_files": 400,
        "validation_records": len(records), "records_sha256": result["capture_contract"]["records_sha256"],
        "published_sha256": expected, "rebuilt_sha256": rebuilt,
        "exact_files": len(names) - len(differences), "differences": differences,
        "scratch_root": scratch.name, "fresh_empty_destination": True, "original_inputs_unchanged": True}
    dump(output, receipt)
    return receipt


def freeze_modules(workspace: Path) -> None:
    """Freeze report generation time only; source and recorded run data stay intact."""
    fixed = datetime.fromisoformat(FIXED_TIME)

    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            value = fixed if tz is None else fixed.astimezone(tz)
            if tz is None:
                value = value.replace(tzinfo=None)
            return cls.fromisoformat(value.isoformat())

        @classmethod
        def utcnow(cls):
            return cls.fromisoformat(fixed.replace(tzinfo=None).isoformat())

    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(fixed.year, fixed.month, fixed.day)

    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if not path or not Path(path).resolve().is_relative_to(workspace):
            continue
        if getattr(module, "datetime", None) is datetime:
            module.datetime = FixedDatetime
        if getattr(module, "date", None) is date:
            module.date = FixedDate
        if callable(getattr(module, "stamp", None)):
            module.stamp = lambda: FIXED_TIME
        dt = getattr(module, "dt", None)
        if getattr(dt, "__name__", None) == "datetime":
            module.dt = SimpleNamespace(**{**vars(dt), "datetime": FixedDatetime, "date": FixedDate})


def report_artifacts(workspace: Path, directory: Path, *, extra=()) -> list[Path]:
    paths = [directory / name for name in REPORT_NAMES | set(extra) if (directory / name).is_file()]
    if (directory / "charts").is_dir():
        paths += [p for p in (directory / "charts").rglob("*") if p.is_file()]
    return sorted(set(paths))


def generated_output_inventory(workspace: Path, pack: str) -> set[Path]:
    """The files each invoked builder actually rewrites, including variant reports."""
    common = {"scorecard.md", "scorecard.html", "examples.md", "cost_latency.md",
              "manifest.json", "training.png"}
    if pack in {"fixture", "lab00", "lab00-run2"}:
        directory = workspace / {"fixture": "evidence/fixture", "lab00": "evidence/lab00",
                                 "lab00-run2": "evidence/lab00/run2"}[pack]
        names = set(common)
        manifest = directory / "manifest.json"
        if manifest.is_file():
            names.update(json.loads(manifest.read_text(encoding="utf-8")).get("artifacts_sha256", {}))
        paths = {directory / name for name in names}
        if pack == "lab00-run2":
            paths.update(directory / name for name in ("base.json", "config.json", "independent-audit.json"))
            paths.update({workspace / "evidence/lab00/run-comparison.json",
                          workspace / "evidence/lab00/diagnosis/summary.json"})
        return paths
    if pack in {"a-extract", "b-extract", "a-code", "b-code"}:
        directory = workspace / ("evidence/lab01" if pack.endswith("extract") else "evidence/lab02") / (
            "trackA" if pack.startswith("a-") else "trackB")
        names = common | {"field-class-details.md", "training-telemetry.json",
                          "charts/test-metrics.png", "charts/realistic-metrics.png"}
        if pack.endswith("-code"):
            names |= {"label-space-sweep.json", "charts/label-space-sweep.png"}
        paths = {directory / name for name in names}
        # The frozen fields/classes determine page and subtask names. Require
        # every existing generated page to be rewritten, and compare new pages too.
        for pattern in ("delta-*.png", "confusion-*.png", "confusion-*.json"):
            paths.update((directory / "charts").glob(pattern))
        return paths
    if pack in {"3a", "3b"}:
        directory = workspace / ("evidence/lab0" + pack)
        names = {"manifest.json", "cost_latency.md"}
        names.update("charts/" + name for name in (
            "before-after-test.png", "before-after-realistic.png", "paired-deltas-test.png",
            "paired-deltas-realistic.png", "field-deltas-test.png", "confusion-base-test.png",
            "confusion-tuned-test.png"))
        return {directory / name for name in names}
    if pack in {"3c", "3d"}:
        directory = workspace / ("evidence/lab0" + pack)
        names = (common - {"training.png"}) | {"README.md", "decision.md"}
        names.update("charts/" + name for name in ("metrics.png", "fields.png", "confusion.png",
            "confusion-counts.csv", "field-deltas.png", "class-deltas.png", "deltas.json"))
        paths = {directory / name for name in names}
        paths.update(directory / variant / name for variant in ("tuned-extract-only", "tuned-code-only")
                     for name in ("cases.jsonl", "manifest.json", "summary.json", "scorecard.md", "scorecard.html"))
        return paths
    if pack == "lab04":
        directory = workspace / "evidence/lab04"
        return {directory / name for name in ("README.md", "scorecard.md", "scorecard.html", "manifest.json",
                "t75-retry1/README.md", "t75-retry1/report-status.json")}
    if pack == "lab02-preview":
        return {workspace / "evidence/lab02/preview/trackA" / name for name in ("manifest.json", "README.md")}
    raise ValueError(f"Unknown evidence pack: {pack}")


def mark_generated_outputs(workspace: Path, paths: set[Path]) -> None:
    """Mark timestamps only, retaining historical bytes that some builders read."""
    for path in paths:
        if not path.resolve().is_relative_to(workspace.resolve()):
            raise ValueError("Generated artifact must stay inside the disposable snapshot")
        if path.is_file():
            os.utime(path, ns=(FRESHNESS_SENTINEL_NS, FRESHNESS_SENTINEL_NS))


def verify_generated_outputs(paths: set[Path]) -> None:
    stale = [str(path) for path in sorted(paths)
             if not path.is_file() or path.stat().st_mtime_ns == FRESHNESS_SENTINEL_NS]
    if stale:
        raise RuntimeError(f"Builder did not regenerate every declared artifact: {stale}")


def build_worker(workspace: Path, pack: str, receipt_path: Path) -> None:
    """Execute one actual evidence builder from the selected snapshot."""
    workspace = workspace.resolve()
    os.chdir(workspace)
    sys.path[:0] = [str(workspace), str(workspace / "harness"), str(workspace / "data/generators")]
    artifacts = []
    details = {}
    generated = generated_output_inventory(workspace, pack)
    mark_generated_outputs(workspace, generated)
    if pack in {"fixture", "lab00"}:
        module = importlib.import_module("fsi_ft.evidence")
        freeze_modules(workspace)
        directory = workspace / ("evidence/fixture" if pack == "fixture" else "evidence/lab00")
        config = (workspace / "harness/tests/fixtures/evidence/config.json" if pack == "fixture"
                  else directory / "config.json")
        details = module.build_evidence(config, directory)
        artifacts = report_artifacts(workspace, directory)
    elif pack == "lab00-run2":
        module = importlib.import_module("labs.lab00.evaluate_run2")
        summary = importlib.import_module("labs.lab00.summarize_run2")
        audit = importlib.import_module("labs.lab00.audit_run2")
        freeze_modules(workspace)
        module.report()
        summary.diagnostics()
        summary.compare()
        result = audit.audit()
        dump(workspace / "evidence/lab00/run2/independent-audit.json", result)
        directory = workspace / "evidence/lab00/run2"
        artifacts = report_artifacts(workspace, directory, extra={"config.json", "independent-audit.json"})
        artifacts += [workspace / "evidence/lab00/run-comparison.json",
                      workspace / "evidence/lab00/diagnosis/summary.json"]
    elif pack in {"a-extract", "b-extract", "a-code", "b-code"}:
        module = importlib.import_module("labs.lab01.evaluate")
        freeze_modules(workspace)
        _, directory = module.locations(pack)
        args = module.parser().parse_args(["render", "--pack", pack,
            "--training-receipt", str(directory / "training-summary.json")])
        details = module.render_pack(args)
        extra = {"field-class-details.md", "training-telemetry.json"}
        if pack.endswith("-code"):
            extra.add("label-space-sweep.json")
        artifacts = report_artifacts(workspace, directory) + [directory / name for name in sorted(extra)]
    elif pack in {"3a", "3b"}:
        module = importlib.import_module("labs.lab03_common.report")
        freeze_modules(workspace)
        module.main(["--lab", pack])
        directory = workspace / ("evidence/lab0" + pack)
        artifacts = report_artifacts(workspace, directory)
    elif pack in {"3c", "3d"}:
        compose = importlib.import_module("labs.lab03_trackb.compose")
        module = importlib.import_module("labs.lab03_trackb.report")
        freeze_modules(workspace)
        composition = compose.compose(pack)
        details = {"composition": composition,
                   "report": module.generate(pack, "tuned", "base", None,
                       ["tuned-extract-only", "tuned-code-only"])}
        directory = workspace / ("evidence/lab0" + pack)
        artifacts = report_artifacts(workspace, directory, extra={"README.md"})
    elif pack == "lab04":
        module = importlib.import_module("labs.lab04.report_t75")
        freeze_modules(workspace)
        details = module.build("t75-retry1")
        directory = workspace / "evidence/lab04"
        artifacts = report_artifacts(workspace, directory, extra={"README.md"})
    elif pack == "lab02-preview":
        module = importlib.import_module("labs.lab02.preview_index")
        freeze_modules(workspace)
        details = module.refresh()
        directory = workspace / "evidence/lab02/preview/trackA"
        artifacts = [directory / "manifest.json", directory / "README.md"]
    else:
        raise ValueError(f"Unknown evidence pack: {pack}")
    verify_generated_outputs(generated)
    artifacts = sorted(set(artifacts) | generated)
    if pack == "3d":
        artifacts += [workspace / "evidence/lab03d" / variant / "appetite-source-manifest.json"
                      for variant in ("tuned-extract-only", "tuned-code-only")]
    missing = [str(p) for p in artifacts if not p.is_file()]
    if missing or not artifacts:
        raise RuntimeError(f"Evidence builder did not produce its artifacts: {missing}")
    dump(receipt_path, {"status": "passed", "pack": pack, "fixed_report_time": FIXED_TIME,
        "runtime": runtime_identity(),
        "artifacts": {p.relative_to(workspace).as_posix(): sha(p) for p in artifacts},
        "freshly_generated": sorted(p.relative_to(workspace).as_posix() for p in generated),
        "preserved_compared": sorted(p.relative_to(workspace).as_posix() for p in set(artifacts) - generated),
        "details": details})


def notebook_worker(workspace: Path, notebook: str, output: Path, track: str | None) -> None:
    import nbformat
    from nbclient import NotebookClient

    workspace = workspace.resolve()
    os.chdir(workspace)
    value = nbformat.read(workspace / notebook, as_version=4)
    value.metadata["customer_copy_validation"] = runtime_identity()
    if track is not None:
        replaced = 0
        for cell in value.cells:
            if cell.cell_type == "code" and 'TRACK = "A"' in cell.source:
                cell.source = cell.source.replace('TRACK = "A"', f'TRACK = "{track}"', 1)
                replaced += 1
        if replaced != 1:
            raise ValueError("Track variant must change exactly one declared notebook setting")
    NotebookClient(value, timeout=900, kernel_name="customer-copy",
                   resources={"metadata": {"path": str((workspace / notebook).parent)}}).execute()
    code = [cell for cell in value.cells if cell.cell_type == "code"]
    if any(cell.execution_count is None for cell in code):
        raise RuntimeError("A notebook code cell did not execute")
    errors = [output for cell in code for output in cell.get("outputs", [])
              if output.output_type == "error"]
    if errors:
        raise RuntimeError("Executed notebook contains an error output")
    output.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(value, output)
    print(json.dumps({"notebook": notebook, "track": track, "executed_code_cells": len(code),
                      "errors": 0, "executed_sha256": sha(output)}))


def relative_links_worker(workspace: Path, output: Path) -> dict:
    """Check delivered Markdown and notebooks without depending on Git or the web."""
    workspace = workspace.resolve()
    spec = importlib.util.spec_from_file_location("customer_local_link_checker", workspace / "setup/check_links.py")
    checker = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = checker
    spec.loader.exec_module(checker)
    failures, cache, checked, documents = [], {}, 0, 0
    html_link = re.compile(r'''\b(?:href|src)\s*=\s*["']([^"']+)["']''', re.I)
    reference = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?")
    for path in sorted(workspace.rglob("*")):
        relative = path.relative_to(workspace)
        if (not path.is_file() or path.suffix not in {".md", ".ipynb"}
                or any(part in {".venv", "outputs", "__pycache__", ".ipynb_checkpoints"}
                       for part in relative.parts)):
            continue
        documents += 1
        links = checker.extract(path, workspace)
        fence = False
        for number, line in checker.text_lines(path):
            if checker.FENCE.match(line):
                fence = not fence
                continue
            if fence:
                continue
            line = re.sub(r"`[^`]*`", "", line)
            links += [checker.Link(relative.as_posix(), number, target) for target in html_link.findall(line)]
            match = reference.match(line)
            if match:
                links.append(checker.Link(relative.as_posix(), number, match.group(1)))
        for link in links:
            if re.match(r"^(?:https?|mailto|data):", link.target, re.I):
                continue
            checked += 1
            result = checker.check_local(link, workspace, cache)
            target, fragment = urldefrag(link.target)
            source = checker.link_base(workspace, link.source)
            destination = source if not target else (source.parent / unquote(target)).resolve()
            if result.status == "ok" and fragment and destination.suffix in {".html", ".htm", ".svg"}:
                anchors = set(checker.HTML_ID.findall(destination.read_text(encoding="utf-8")))
                if unquote(fragment) not in anchors:
                    result.status, result.detail = "fail", f"no explicit anchor #{fragment}"
            if result.status != "ok":
                failures.append({"source": link.source, "line": link.line, "target": link.target,
                                 "kind": result.kind, "detail": result.detail})
    report = {"status": "failed" if failures else "passed", "documents": documents,
              "runtime": runtime_identity(),
              "relative_links_checked": checked, "network_requests": 0, "failures": failures}
    dump(output, report)
    print(json.dumps({key: report[key] for key in ("status", "documents", "relative_links_checked")}), flush=True)
    return report


def artifact_integrity_worker(workspace: Path, output: Path) -> dict:
    """Check published rendered-artifact hashes after export transformations."""
    workspace = workspace.resolve()
    checked, failures = 0, []
    for path in sorted((workspace / "evidence").rglob("manifest.json")):
        manifest = json.loads(path.read_text(encoding="utf-8"))
        for name in ("artifacts_sha256", "files"):
            mapping = manifest.get(name)
            if not isinstance(mapping, dict):
                continue
            for relative, expected in mapping.items():
                if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
                    continue
                checked += 1
                target = (path.parent / relative).resolve()
                reason = None
                if not target.is_relative_to(workspace):
                    reason = "artifact path escapes customer copy"
                elif not target.is_file():
                    reason = "artifact is missing"
                elif sha(target) != expected:
                    reason = "artifact bytes differ from published manifest"
                if reason:
                    failures.append({"manifest": path.relative_to(workspace).as_posix(),
                        "map": name, "artifact": relative, "reason": reason})
    report = {"status": "failed" if failures else "passed", "artifact_hashes_checked": checked,
              "runtime": runtime_identity(),
              "failures": failures, "scope": "Rendered-artifact maps artifacts_sha256 and files in evidence manifests"}
    dump(output, report)
    print(json.dumps({key: report[key] for key in ("status", "artifact_hashes_checked")}), flush=True)
    return report


def gzip_integrity_worker(workspace: Path, output: Path) -> dict:
    """Recreate every new current and historical gzip container byte for byte."""
    workspace = workspace.resolve()
    manifest_path = workspace / "evidence/packaging/compression.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    encoder_path = ROOT / "scripts/customer_copy.py"
    spec = importlib.util.spec_from_file_location("customer_validation_encoder", encoder_path)
    encoder = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = encoder
    spec.loader.exec_module(encoder)
    if not isinstance(manifest.get("files"), list) or not manifest["files"]:
        raise ValueError("Compression manifest must enumerate the migrated files")
    results, failures = [], []
    entries = [*manifest["files"], *manifest.get("historical_manifests", []),
               *manifest.get("historical_documents", [])]
    for entry in entries:
        containers = ([("current", entry["stored_path"], entry["stored_sha256"], entry["content_sha256"])]
                      if "stored_path" in entry else [])
        if "original_path" in entry:
            containers.append(("historical", entry["original_path"], entry["original_stored_sha256"],
                               entry["original_content_sha256"]))
        for kind, relative, stored_hash, content_hash in containers:
            path = (workspace / relative).resolve()
            if Path(relative).is_absolute() or not path.is_relative_to(workspace) or not relative.endswith(".gz"):
                raise ValueError("Unsafe compression manifest path")
            packed = path.read_bytes()
            raw = gzip.decompress(packed)
            actual_stored = hashlib.sha256(packed).hexdigest()
            actual_content = hashlib.sha256(raw).hexdigest()
            same_bytes = encoder.canonical_gzip(raw) == packed
            valid = actual_stored == stored_hash and actual_content == content_hash and same_bytes
            row = {"path": relative, "kind": kind, "stored_sha256": actual_stored,
                   "content_sha256": actual_content, "stored_bytes": len(packed),
                   "payload_bytes": len(raw), "recompressed_byte_identical": same_bytes,
                   "manifest_hashes_match": actual_stored == stored_hash and actual_content == content_hash}
            results.append(row)
            if not valid:
                failures.append(relative)
    report = {"status": "failed" if failures else "passed", "containers": len(results),
              "runtime": runtime_identity(),
              "compression": "Pinned zlib-ng==1.1.0 raw DEFLATE, fixed gzip header/trailer, level9, mtime0",
              "encoder_source_sha256": sha(encoder_path),
              "compression_manifest_sha256": sha(manifest_path), "files": results, "failures": failures}
    dump(output, report)
    print(json.dumps({key: report[key] for key in ("status", "containers")}), flush=True)
    return report


def write_equivalences(before: Path, after: Path, output: Path) -> list[dict]:
    """Declare only observed storage/scorer migration and changed audit source files.

    Report-specific artifact hash differences are deliberately not inferred:
    they require inspection after rebuilding, then an exact scoped addition.
    """
    before, after = before.resolve(), after.resolve()
    manifest = json.loads((after / "evidence/packaging/compression.json").read_text(encoding="utf-8"))
    result = [{"kind": "scoring_source", "before": old,
               "after": manifest["scoring_source_after"],
               "reason": "Compression migration independently rescored frozen outputs and verified all other values unchanged"}
              for old in manifest["scoring_source_before"] if old != manifest["scoring_source_after"]]
    for item in manifest["files"]:
        result.append({"kind": "storage_path", "before": item["logical_path"],
                       "after": item["stored_path"], "reason": "Logical raw JSON moved to deterministic gzip storage"})
        if "original_path" in item:
            result.append({"kind": "archive_path", "before": item["logical_path"],
                           "after": item["original_path"], "reason": "Historical original payload retained byte-exactly"})
    artifact = "evidence/lab00/run2/independent-audit.json"
    for source in ("labs/lab00/audit_run2.py", "labs/lab00/evaluate_run2.py", "harness/fsi_ft/artifacts.py"):
        new = after / source
        if not new.is_file():
            raise ValueError("Expected gzip audit source is missing: " + source)
        item = {"after": sha(new), "file": artifact,
                "pointer": "/source_sha256/" + source.replace("~", "~0").replace("/", "~1"),
                "reason": "Independent audit binds the actual gzip-aware reader source bytes; observations remain compared exactly"}
        old = before / source
        if old.is_file():
            if sha(old) == item["after"]:
                continue
            item.update(kind="source_file_hash", before=sha(old))
        else:
            item.update(kind="source_file_added")
        result.append(item)
    dump(output, result)
    return result


def compare_artifacts(before: Path, after: Path, old_receipt: dict, new_receipt: dict,
                      equivalences: list[dict]) -> dict:
    """Compare actual files. Only exact declared provenance substitutions are permitted."""
    old_names, new_names = set(old_receipt["artifacts"]), set(new_receipt["artifacts"])
    if old_names != new_names:
        return {"status": "failed", "missing": sorted(old_names - new_names),
                "added": sorted(new_names - old_names)}
    allowed_kinds = {"scoring_source", "storage_path", "archive_path", "source_file_hash", "source_file_added", "document_link"}
    for item in equivalences:
        required = ("after", "reason") if item.get("kind") == "source_file_added" else ("before", "after", "reason")
        if item.get("kind") not in allowed_kinds or not all(
                isinstance(item.get(key), str) and item[key] for key in required):
            raise ValueError("Every provenance equivalence needs an exact before/after, allowed kind, and reason")
        if item["kind"] == "storage_path" and (not item["before"].endswith(".json")
                or item["after"] != item["before"] + ".gz"):
            raise ValueError("Storage equivalence must be the same JSON path plus .gz")
        if item["kind"] == "archive_path" and (not item["before"].endswith(".json")
                or not item["after"].endswith("/" + Path(item["before"]).name + ".gz")
                or "packaging/originals/" not in item["after"]):
            raise ValueError("Archive equivalence must relocate the same JSON into packaging/originals")
        digest_sides = ("after",) if item["kind"] == "source_file_added" else ("before", "after")
        if item["kind"] in {"scoring_source", "source_file_hash", "source_file_added"} and not all(
                re.fullmatch(r"[0-9a-f]{64}", item[side]) for side in digest_sides):
            raise ValueError("Source provenance equivalences require SHA-256 values")
        if item["kind"] == "document_link":
            links = [re.fullmatch(r"\[([^\]\r\n]+)\]\(([^\s)]+)\)", item[side]) for side in ("before", "after")]
            if (not str(item.get("file", "")).endswith(".md") or not all(links)
                    or not isinstance(item.get("occurrences"), int) or item["occurrences"] < 1):
                raise ValueError("Documentation equivalence requires a scoped Markdown file, complete links and occurrence count")
            old_target, new_target = (match.group(2) for match in links)
            if (not re.fullmatch(r"(?:\.\./)*docs/T\d+[-_]IMPLEMENTATION\.md(?:#[^\s]+)?", old_target)
                    or not re.fullmatch(r"(?:\.\./)*docs/labs/[^/#]+\.md(?:#[^\s]+)?", new_target)
                    or any(re.search(r"\d+\.\d+|\d+\s*%", match.group(1)) for match in links)):
                raise ValueError("Documentation equivalence only retargets internal implementation links to public lab guides")
            target = (after / Path(item["file"]).parent / urldefrag(new_target)[0]).resolve()
            if not target.is_relative_to(after.resolve()) or not target.is_file():
                raise ValueError("Replacement public guide must exist inside the customer copy")
    differences, accepted, presentation, exact = [], [], [], 0
    for relative in sorted(old_names):
        left, right = (before / relative).read_bytes(), (after / relative).read_bytes()
        if left == right:
            exact += 1
            continue
        if Path(relative).suffix not in {".json", ".md", ".html"}:
            differences.append({"path": relative, "kind": "binary_bytes"})
            continue
        old_text, new_text = left.decode("utf-8"), right.decode("utf-8")
        used = []
        # Absolute workspace locations are report plumbing, never observations.
        old_text = old_text.replace(str(before), "<validation-workspace>")
        new_text = new_text.replace(str(after), "<validation-workspace>")
        ordered = sorted(enumerate(equivalences), key=lambda pair: len(pair[1]["after"]), reverse=True)
        for index, item in ordered:
            if item.get("file") and item["file"] != relative:
                continue
            if item["kind"] in {"storage_path", "archive_path"}:
                if item["before"] in old_text and item["after"] in new_text:
                    old_text = old_text.replace(item["before"], f"<storage-path-{index}>")
                    new_text = new_text.replace(item["after"], f"<storage-path-{index}>")
                    used.append(item)
            elif item["kind"] == "document_link":
                if (old_text.count(item["before"]) != item["occurrences"]
                        or new_text.count(item["after"]) != item["occurrences"]):
                    raise ValueError("Scoped documentation links do not match the declared occurrence count")
                old_text = old_text.replace(item["before"], f"<document-link-{index}>")
                new_text = new_text.replace(item["after"], f"<document-link-{index}>")
                used.append(item)
            elif relative.endswith(".json"):
                key_pattern = (r'("scoring_code_sha256"\s*:\s*")' if item["kind"] == "scoring_source"
                               else None)
                if key_pattern:
                    old_text, n1 = re.subn(key_pattern + re.escape(item["before"]) + r'(")',
                                          rf'\g<1><scoring-source-{index}>\g<2>', old_text)
                    new_text, n2 = re.subn(key_pattern + re.escape(item["after"]) + r'(")',
                                          rf'\g<1><scoring-source-{index}>\g<2>', new_text)
                    if n1 or n2:
                        used.append(item)
                else:
                    # Source hash substitutions require a scoped file and JSON
                    # pointer, so one receipt cannot waive arbitrary payloads.
                    if item.get("file") != relative or not isinstance(item.get("pointer"), str):
                        continue
                    old_value, new_value = json.loads(old_text), json.loads(new_text)
                    old_parent, new_parent = old_value, new_value
                    parts = item["pointer"].lstrip("/").split("/")
                    parts = [p.replace("~1", "/").replace("~0", "~") for p in parts]
                    if parts[0] not in {"source_sha256", "source_hashes", "input_sha256",
                                        "artifacts_sha256", "files", "receipts"}:
                        raise ValueError("Source hash equivalence must point into a provenance map")
                    for part in parts[:-1]:
                        old_parent, new_parent = old_parent[part], new_parent[part]
                    final = parts[-1]
                    if item["kind"] == "source_file_added":
                        if final in old_parent or new_parent[final] != item["after"]:
                            raise ValueError("Added source provenance does not match exact recorded values")
                        del new_parent[final]
                    elif old_parent[final] != item["before"] or new_parent[final] != item["after"]:
                        raise ValueError("Scoped provenance equivalence does not match recorded values")
                    else:
                        old_parent[final] = new_parent[final] = f"<source-file-hash-{index}>"
                    old_text = json.dumps(old_value, sort_keys=True)
                    new_text = json.dumps(new_value, sort_keys=True)
                    used.append(item)
        equal = (json.loads(old_text) == json.loads(new_text) if relative.endswith(".json")
                 else old_text == new_text)
        if equal:
            group = presentation if any(item["kind"] == "document_link" for item in used) else accepted
            group.append({"path": relative, "equivalences": used,
                          "absolute_workspace_paths_normalized": True})
        else:
            differences.append({"path": relative, "kind": "content",
                "before_sha256": sha(before / relative), "after_sha256": sha(after / relative)})
    return {"status": "failed" if differences else "passed", "exact_files": exact,
            "provenance_only_files": accepted, "presentation_only_files": presentation, "differences": differences,
            "total_files": len(old_names)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--equivalences", type=Path)
    parser.add_argument("--existing-export", type=Path,
                        help="Copy and verify an existing unrestored package instead of exporting again")
    parser.add_argument("--diagnostic-oversize", action="store_true",
                        help="Collect notebook/build failures from an oversized existing export; never passes acceptance")
    parser.add_argument("--test-path", action="append", default=[])
    parser.add_argument("--worker-build", choices=PACKS)
    parser.add_argument("--worker-telemetry", choices=tuple(TELEMETRY_PACKS))
    parser.add_argument("--worker-amendment", action="store_true")
    parser.add_argument("--worker-notebook")
    parser.add_argument("--worker-links", action="store_true")
    parser.add_argument("--worker-integrity", action="store_true")
    parser.add_argument("--worker-gzip", action="store_true")
    parser.add_argument("--worker-restore-oversize", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--write-equivalences", type=Path)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--worker-output", type=Path)
    parser.add_argument("--track", choices=("A", "B"))
    args = parser.parse_args()
    enabled(ROOT)
    if args.worker_build:
        build_worker(args.workspace, args.worker_build, args.worker_output)
        return
    if args.worker_telemetry:
        report = telemetry_worker(args.workspace, args.worker_telemetry, args.worker_output)
        if report["status"] != "passed":
            raise SystemExit(1)
        return
    if args.worker_amendment:
        report = amendment_worker(args.workspace, args.worker_output)
        if report["status"] != "passed":
            raise SystemExit(1)
        return
    if args.worker_notebook:
        notebook_worker(args.workspace, args.worker_notebook, args.worker_output, args.track)
        return
    if args.worker_links:
        report = relative_links_worker(args.workspace, args.worker_output)
        if report["status"] != "passed":
            raise SystemExit(1)
        return
    if args.worker_integrity:
        report = artifact_integrity_worker(args.workspace, args.worker_output)
        if report["status"] != "passed":
            raise SystemExit(1)
        return
    if args.worker_gzip:
        report = gzip_integrity_worker(args.workspace, args.worker_output)
        if report["status"] != "passed":
            raise SystemExit(1)
        return
    if args.worker_restore_oversize:
        import customer_copy
        report = customer_copy.restore_copy(args.workspace, allow_over_budget=True)
        dump(args.worker_output, report)
        print(json.dumps(report), flush=True)
        return
    if args.write_equivalences:
        result = write_equivalences(args.baseline, args.workspace or ROOT, args.write_equivalences)
        print(json.dumps({"equivalences": len(result), "path": str(args.write_equivalences)}))
        return
    if not args.baseline or not args.baseline.is_dir():
        parser.error("--baseline must name a preserved pre-change snapshot")
    if args.diagnostic_oversize and not args.existing_export:
        parser.error("--diagnostic-oversize requires --existing-export")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    folder = (args.output_dir or ROOT / "outputs/t74-validation" / stamp).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    customer = folder / "customer"
    receipt = {"schema_version": 1, "status": "running", "started_at": datetime.now(UTC).isoformat(),
               "scope": "Prototype current tracked snapshot: offline customer notebooks and preserved-evidence rebuilds; no live cloud checks",
               "final_delivery": "Pending stable T78 and T83 outputs, followed by a new full export validation (Q39)",
               "steps": [], "notebooks": [], "build_comparisons": {}, "supplemental_builds": {},
               "network_policy": "Python socket connects restricted to loopback for offline subprocesses and kernels",
               "cloud_credentials_copied": False, "new_model_calls": 0}
    if args.diagnostic_oversize:
        receipt.update(acceptance_mode="diagnostic_never_passes",
                       diagnostic_oversize=True,
                       diagnostic_notes="Original package bytes are reused; the current maintainer restore helper permits diagnostics only. The original size failure remains.",
                       diagnostic_restore_source_sha256=sha(ROOT / "scripts/customer_copy.py"))
    output_receipt = folder / "receipt.json"
    receipt["runtime"] = runtime_identity()
    receipt["worker_source"] = "Maintainer scripts/validate_customer_copy.py; each worker receipt or executed notebook binds its actual source hash"
    equivalences = (json.loads(args.equivalences.read_text(encoding="utf-8")) if args.equivalences else [])
    dump(folder / "comparison-equivalences.json", equivalences)
    receipt["equivalences"] = {"count": len(equivalences),
        "source_sha256": sha(args.equivalences) if args.equivalences else None,
        "captured_path": "comparison-equivalences.json", "captured_sha256": sha(folder / "comparison-equivalences.json")}
    dump(output_receipt, receipt)
    venv = customer / ".venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    worker = Path(__file__).resolve()

    def run(name, command, *, cwd=customer, offline=True, timeout=1800, tolerate=False):
        enabled(ROOT)
        began = time.monotonic()
        environment = clean_environment(venv, folder / "isolated-home", offline=offline)
        timed_out = False
        try:
            result = subprocess.run([str(x) for x in command], cwd=cwd, env=environment,
                                    capture_output=True, text=True, encoding="utf-8",
                                    errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            def decoded(value):
                return value.decode("utf-8", errors="replace") if isinstance(value, bytes) else value or ""
            timed_out = True
            result = SimpleNamespace(returncode=124, stdout=decoded(exc.stdout),
                                     stderr=decoded(exc.stderr) + f"\nStep exceeded {timeout} seconds.\n")
        except OSError as exc:
            result = SimpleNamespace(returncode=127, stdout="", stderr=f"{type(exc).__name__}: {exc}\n")
        log = folder / "logs" / (name + ".txt")
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(result.stdout + result.stderr, encoding="utf-8")
        entry = {"name": name, "exit_code": result.returncode,
                 "seconds": round(time.monotonic() - began, 2),
                 "timed_out": timed_out,
                 "log": log.relative_to(folder).as_posix(), "log_sha256": sha(log)}
        receipt["steps"].append(entry)
        dump(output_receipt, receipt)
        print(json.dumps(entry), flush=True)
        if result.returncode and not tolerate:
            raise RuntimeError(f"{name} failed; see {log.relative_to(folder)}")
        return result.returncode == 0

    try:
        if args.existing_export:
            original = delivery_snapshot(args.existing_export)
            copy_tree(args.existing_export.resolve(), customer)
            receipt["reused_export"] = {"source_manifest_sha256": original["manifest_sha256"],
                                      "copied_to_disposable_workspace": True}
        else:
            run("export", [sys.executable, ROOT / "scripts/customer_copy.py", "export",
                           "--destination", customer, "--source", ROOT], cwd=ROOT, offline=False)
        receipt["delivery"] = delivery_snapshot(customer)
        dump(output_receipt, receipt)
        if receipt["delivery"]["status"] != "passed" and not args.diagnostic_oversize:
            raise RuntimeError("Export must report its exact delivered size below 40,000,000 bytes")
        run("create-venv", [sys.executable, "-m", "venv", venv], offline=False)
        bootstrap_requirements = customer / "setup/restore-requirements.txt"
        if bootstrap_requirements.is_file():
            receipt["restore_bootstrap"] = {"path": "setup/restore-requirements.txt",
                                            "sha256": sha(bootstrap_requirements)}
            run("install-restore-requirements", [python, "-m", "pip", "install", "-r",
                bootstrap_requirements, "--use-deprecated=legacy-resolver", "--no-deps"], offline=False)
        if args.diagnostic_oversize:
            run("restore-data-diagnostic", [sys.executable, worker, "--worker-restore-oversize",
                "--workspace", customer, "--worker-output", folder / "diagnostic-restore.json"], offline=False)
        else:
            run("restore-data", [python, customer / "scripts/customer_copy.py", "restore",
                                 "--root", customer], offline=False)
        receipt["expanded_data_bytes"] = sum(p.stat().st_size for p in customer.rglob("*")
            if p.is_file() and ".venv" not in p.relative_to(customer).parts)
        protected = files_under(customer)
        run("install-requirements", [python, "-m", "pip", "install", "-r", "setup/requirements.txt"], offline=False)
        run("install-harness", [python, "-m", "pip", "install", "-e", "harness", "--no-deps"], offline=False)
        run("pip-check", [python, "-m", "pip", "check"], offline=False)
        site = venv / ("Lib/site-packages" if os.name == "nt" else
                       f"lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages")
        (site / "sitecustomize.py").write_text(NETWORK_GUARD, encoding="utf-8")
        kernel = venv / "share/jupyter/kernels/customer-copy/kernel.json"
        dump(kernel, {"argv": [str(python), "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                      "display_name": "Customer copy validation", "language": "python"})
        run("offline-guard", [python, "-c", "import socket; "
            "s=socket.socket();\ntry:s.connect(('example.com',443))\n"
            "except RuntimeError:print('external connections blocked')\n"
            "else:raise AssertionError('Network guard failed')"])
        tests = args.test_path or ["harness/tests", "scripts/tests"]
        run("offline-tests", [python, "-m", "pytest", *tests, "-q", "-p", "no:cacheprovider"],
            timeout=3600, tolerate=True)
        links_output = folder / "relative-links.json"
        run("relative-links", [python, worker, "--worker-links", "--workspace", customer,
                               "--worker-output", links_output], tolerate=True)
        receipt["relative_links"] = json.loads(links_output.read_text(encoding="utf-8"))
        integrity_output = folder / "artifact-integrity.json"
        run("artifact-integrity", [python, worker, "--worker-integrity", "--workspace", customer,
                                   "--worker-output", integrity_output], tolerate=True)
        receipt["artifact_integrity"] = json.loads(integrity_output.read_text(encoding="utf-8"))
        gzip_output = folder / "gzip-integrity.json"
        run("gzip-integrity", [python, worker, "--worker-gzip", "--workspace", customer,
                              "--worker-output", gzip_output], tolerate=True)
        receipt["gzip_integrity"] = json.loads(gzip_output.read_text(encoding="utf-8"))
        notebooks = sorted(p.relative_to(customer).as_posix() for p in (customer / "labs").rglob("*.ipynb")
                           if ".ipynb_checkpoints" not in p.parts)
        if len(notebooks) != 11:
            raise RuntimeError(f"Expected all 11 participant notebooks, found {len(notebooks)}")
        for index, notebook in enumerate(notebooks):
            for track in ([None, "B"] if notebook in {"labs/lab01/lab01_extraction.ipynb",
                                                       "labs/lab02/lab02_coding.ipynb"} else [None]):
                name = f"notebook-{index:02d}" + ("-trackB" if track else "")
                out = folder / "executed" / (name + ".ipynb")
                ok = run(name, [python, worker, "--worker-notebook", notebook, "--workspace", customer,
                               "--worker-output", out, *(["--track", track] if track else [])], tolerate=True)
                entry = {"path": notebook, "track": track or "default", "passed": ok}
                if ok:
                    value = json.loads(out.read_text(encoding="utf-8"))
                    entry.update(executed_code_cells=sum(c["cell_type"] == "code" for c in value["cells"]),
                                 executed_sha256=sha(out))
                receipt["notebooks"].append(entry)
        for pack in TELEMETRY_PACKS:
            out = folder / "supplemental-rebuilds" / (pack + ".json")
            ok = run("rebuild-training-" + pack, [python, worker, "--worker-telemetry", pack,
                "--workspace", customer, "--worker-output", out], tolerate=True)
            receipt["supplemental_builds"][pack] = (json.loads(out.read_text(encoding="utf-8"))
                if out.is_file() else {"status": "failed", "worker_succeeded": ok})
            dump(output_receipt, receipt)
        amendment_out = folder / "supplemental-rebuilds" / (AMENDMENT_KEY + ".json")
        ok = run("rebuild-validation-amendment", [python, worker, "--worker-amendment",
            "--workspace", customer, "--worker-output", amendment_out], tolerate=True)
        receipt["supplemental_builds"][AMENDMENT_KEY] = (json.loads(amendment_out.read_text(encoding="utf-8"))
            if amendment_out.is_file() else {"status": "failed", "worker_succeeded": ok})
        dump(output_receipt, receipt)
        current_files = files_under(customer)
        changed = sorted(path for path, digest in protected.items() if current_files.get(path) != digest)
        receipt["published_file_preservation"] = {"protected_files": len(protected), "changed": changed}
        before, after = folder / "rebuild-before", folder / "rebuild-after"
        copy_tree(args.baseline.resolve(), before)
        copy_tree(customer, after)
        baseline_inventory = {p.relative_to(before).as_posix(): sha(p)
                              for p in sorted(before.rglob("*")) if p.is_file()}
        dump(folder / "baseline-inventory.json", baseline_inventory)
        receipt["baseline"] = {"inventory_path": "baseline-inventory.json",
                               "inventory_sha256": sha(folder / "baseline-inventory.json"),
                               "files": len(baseline_inventory),
                               "scope": "Every file copied into the baseline scratch tree, before any rebuild"}
        dump(output_receipt, receipt)
        for pack in PACKS:
            receipts = {}
            for side, workspace in (("before", before), ("after", after)):
                out = folder / "rebuild-receipts" / f"{side}-{pack}.json"
                if run(f"build-{side}-{pack}", [python, worker, "--worker-build", pack,
                    "--workspace", workspace, "--worker-output", out], cwd=workspace, tolerate=True):
                    receipts[side] = json.loads(out.read_text(encoding="utf-8"))
            if len(receipts) == 2:
                receipt["build_comparisons"][pack] = compare_artifacts(before, after,
                    receipts["before"], receipts["after"], equivalences)
            else:
                receipt["build_comparisons"][pack] = {"status": "failed", "built_sides": list(receipts)}
            dump(output_receipt, receipt)
        # Builders must keep producing usable customer documents, including any
        # pages that the export transformed before the rebuild started.
        rebuilt_links_output = folder / "rebuilt-relative-links.json"
        run("rebuilt-relative-links", [python, worker, "--worker-links", "--workspace", after,
                                      "--worker-output", rebuilt_links_output], tolerate=True)
        receipt["rebuilt_relative_links"] = json.loads(rebuilt_links_output.read_text(encoding="utf-8"))
        failures = acceptance_failed(receipt)
        receipt["status"] = "failed" if failures else "passed"
        if failures:
            raise RuntimeError("At least one delivery check, notebook, or before/after evidence comparison failed")
    except BaseException as exc:
        receipt["status"] = "failed"
        receipt["error"] = f"{type(exc).__name__}: {exc}".replace(str(ROOT), "<repo>")
        raise
    finally:
        receipt["completed_at"] = datetime.now(UTC).isoformat()
        dump(output_receipt, receipt)
        print(json.dumps({"status": receipt["status"], "receipt": str(output_receipt)}), flush=True)


if __name__ == "__main__":
    main()
