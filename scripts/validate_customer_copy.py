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
from contextlib import ExitStack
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
import sysconfig
import time
import xml.etree.ElementTree as ET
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
            "interpreter_platform": sysconfig.get_platform(),
            "executable_name": Path(sys.executable).name, "executable_sha256": sha(Path(sys.executable)),
            "validator_sha256": VALIDATOR_SHA256}


def enabled(root: Path) -> None:
    """Honor the source project's stop switch before starting each long step."""
    if not (root / ".agents/coord").is_dir():
        return
    if os.environ.get("AGENTBUS_PYTHON") and os.environ.get("AGENTBUS_CLI"):
        subprocess.run([os.environ["AGENTBUS_PYTHON"], os.environ["AGENTBUS_CLI"],
                        "is-enabled", str(root)], check=True, capture_output=True)
        return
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
        result[relative.as_posix()] = sha(path)
    return result


def preservation(root, protected):
    """Recheck every original file, including outputs used as teaching examples."""
    changed = sorted(name for name, digest in protected.items()
                     if not (root / name).is_file() or (root / name).is_symlink()
                     or sha(root / name) != digest)
    return {"protected_files": len(protected), "changed": changed}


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


TRACK_BOOKS = {"labs/lab01/lab01_extraction.ipynb", "labs/lab02/lab02_coding.ipynb"}
PROGRAMMED_BOOK = "labs/rle01/rle01_fsi_desk.ipynb"
PROGRAMMED_TESTS = {"labs/rle01/tests", "labs/rle01/fsi_desk/tests"}


def execution_inventory(source_names, delivered_names):
    """Discover from the pinned source and reject incomplete or extra suites."""
    def selected(names):
        return {name for name in names if name.endswith(".ipynb")
                or (Path(name).name.startswith("test_") and name.endswith(".py"))}
    source = selected(source_names)
    actual = selected(delivered_names)
    if actual != source:
        raise ValueError(f"Test or notebook inventory differs from source: {sorted(source ^ actual)}")
    books = sorted(name for name in actual if name.endswith(".ipynb"))
    folders = sorted({Path(name).parent.as_posix() for name in actual if name.endswith(".py")})
    if (len(books) < 19 or not (TRACK_BOOKS | {PROGRAMMED_BOOK}) <= set(books)
            or not PROGRAMMED_TESTS <= set(folders)):
        raise ValueError("The V2 notebook or Programmed Training test inventory is incomplete")
    tasks = [(book, track) for book in books for track in
             (("A", "B") if book in TRACK_BOOKS else (None,))]
    return folders, tasks


def split_inventory(source: Path, revision: str, delivered_names, relabel=None):
    if __package__:
        from . import customer_copy
    else:
        import customer_copy
    raw = subprocess.check_output(["git", "--no-replace-objects", "-C", source,
                                   "ls-tree", "-rz", "--name-only", revision])
    names = (name.decode("utf-8") for name in raw.split(b"\0") if name)
    expected = {n for n in names if not customer_copy.exclusion_reason(n)}
    if relabel:
        changes = {row["path"]: row for row in relabel["files"]}
        for renamed in relabel["renamed"]:
            old, new = renamed["from"], renamed["to"]
            if (old not in expected or new in expected or new not in delivered_names
                    or Path(old).parent != Path(new).parent or old not in changes
                    or Path(old).suffix != Path(new).suffix
                    or Path(old).name.startswith("test_") != Path(new).name.startswith("test_")):
                raise ValueError("Unexpected relabel of a published member")
            before = subprocess.check_output(["git", "--no-replace-objects", "-C", source,
                                              "cat-file", "blob", revision + ":" + old])
            row = changes[old]
            if (hashlib.sha256(before).hexdigest() != row.get("committed_sha256", row["source_sha256"])
                    or row["published_sha256"] != delivered_names[new]["sha256"]):
                raise ValueError("Renamed file is not bound to both source and published bytes")
            expected.remove(old)
            expected.add(new)
    return execution_inventory(expected, delivered_names)


def test_counts(xml: Path):
    """Keep skipped cases separate from executed passing cases."""
    if not xml.is_file():
        return {"collected": 0, "skipped": 0, "failed": 0}
    cases = list(ET.parse(xml).iter("testcase"))
    return {"collected": len(cases),
            "skipped": sum(case.find("skipped") is not None for case in cases),
            "failed": sum(case.find("failure") is not None or case.find("error") is not None for case in cases)}


def split_incomplete(receipt):
    if "execution_inventory" not in receipt:
        return False
    if __package__:
        from . import customer_reports
    else:
        import customer_reports
    inventory = receipt["execution_inventory"]
    folders = receipt.get("test_folders", [])
    replays = receipt.get("report_replays", {})
    return (receipt.get("site", {}).get("status") != "passed"
            or not receipt.get("rebuilt_relative_links", {}).get("reading_reports")
            or inventory["folders"] != [row["path"] for row in folders]
            or any(row["collected"] <= row["skipped"] or row["failed"] or row["exit_code"] for row in folders)
            or inventory["executions"] != [[row["path"], row["track"]] for row in receipt["notebooks"]]
            or set(replays) != {"main", "programmed"}
            or any(not customer_reports.complete(row, kernel) for kernel, row in replays.items())
            or set(receipt["build_comparisons"]) != set(PACKS))


def acceptance_failed(receipt: dict) -> bool:
    """A diagnostic run remains failed even when its independent checks pass."""
    return (receipt.get("diagnostic_oversize", False) or split_incomplete(receipt)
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
    if __package__:
        from . import customer_delivery
    else:
        import customer_delivery
    raw_report = customer_delivery.read_logical(workspace, AMENDMENT_FOLDER + "/report.json")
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
        names = {"manifest.json", "cost_latency.md", "examples.md"}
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
        runner = importlib.import_module("labs.lab03_common.run")
        freeze_modules(workspace)
        module.main(["--lab", pack])
        runner.main(["examples", "--lab", pack, "--before", "base", "--after", "tuned"])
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
    programmed = notebook == PROGRAMMED_BOOK
    kernel = "customer-programmed" if programmed else "customer-copy"
    expected_env = workspace / ".venv"
    if programmed:
        expected_env = expected_env / "programmed-x64"
    expected_python = expected_env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    probe = f"""import sys, pathlib, fsi_ft
assert pathlib.Path(sys.executable).absolute() == pathlib.Path({str(expected_python)!r})
assert pathlib.Path(sys.prefix).resolve() == pathlib.Path({str(expected_env)!r}).resolve()
assert pathlib.Path(fsi_ft.__file__).resolve().is_relative_to(pathlib.Path({str(workspace / 'harness')!r}).resolve())
print(sys.executable, fsi_ft.__file__)
print("Verified workshop interpreter and harness")
"""
    if programmed:
        probe += ("import programmed_training, sysconfig\n"
                  "assert sysconfig.get_platform() == 'win-amd64'\n"
                  "assert pathlib.Path(programmed_training.__file__).resolve().is_relative_to(pathlib.Path(sys.prefix).resolve())\n")
    if track is not None:
        replaced = 0
        for cell in value.cells:
            if cell.cell_type == "code" and 'TRACK = "A"' in cell.source:
                cell.source = cell.source.replace('TRACK = "A"', f'TRACK = "{track}"', 1)
                replaced += 1
        if replaced != 1:
            raise ValueError("Track variant must change exactly one declared notebook setting")
    value.cells.insert(0, nbformat.v4.new_code_cell(probe))
    NotebookClient(value, timeout=900, kernel_name=kernel, allow_errors=False,
                   resources={"metadata": {"path": str((workspace / notebook).parent)}}).execute()
    proof = value.cells.pop(0)
    if proof.execution_count is None or not any("Verified workshop interpreter and harness" in o.get("text", "")
                                                for o in proof.outputs) or any(
            o.output_type == "error" for o in proof.outputs):
        raise RuntimeError("The notebook kernel origin check did not pass")
    value.metadata["customer_copy_validation"].update(
        kernel=kernel, verified_local_harness=True, interpreter=expected_python.relative_to(workspace).as_posix())
    code = [cell for cell in value.cells if cell.cell_type == "code"]
    if not code or any(cell.execution_count is None for cell in code):
        raise RuntimeError("A notebook code cell did not execute")
    errors = [output for cell in code for output in cell.get("outputs", [])
              if output.output_type == "error"]
    if errors:
        raise RuntimeError("Executed notebook contains an error output")
    output.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(value, output)
    print(json.dumps({"notebook": notebook, "track": track, "executed_code_cells": len(code),
                      "errors": 0, "executed_sha256": sha(output)}))


# Keep this narrow pair in sync with FROZEN_LINKS in check-repo-links.mjs.
# Both files are also pinned by the historical HC-4 byte manifest.
GATE_LINKS = {
    "b-code": "fa7d3df3a5fc26a5b0f8bae25ad54837865a051b301539c5fc72fbee4d182274",
    "banking77": "7738d98df541aa1a4e4171f23f81e8a914e482ac77f95074eea29ad42d2fda8f",
}
SITE_CHECKS = {"offline", "node", "install", "build", "rendered-links", "rendered-scan", "repo-links"}


def checked_install(receipt, report):
    """Reject a diagnostic cache run or a changed lock, proof or npm listing."""
    cache = report["cache"]
    comparison = cache.get("comparison", {})
    if (cache.get("reference_job") != "J2027" or cache.get("shared_lock_offline_failure") != "J2033"
            or cache.get("shared_lock_sha256") != report["lock_sha256"]
            or (cache.get("rows"), cache.get("archives")) != (1293, 1168)
            or cache.get("methods") != {"dist_integrity": 246, "dist_shasum": 922}
            or cache.get("config") != {"registry": "http://127.0.0.1:1/", "offline": True, "node_network": "denied"}
            or cache.get("command") != "npm ci --offline --no-audit --no-fund --ignore-scripts --no-bin-links"
            or comparison.get("command") != "npm ls --all --json"
            or comparison.get("identities") != 1285 or comparison.get("differences") != 0):
        raise ValueError("Incomplete offline install proof")
    for name, expected in (
        ("tree/site/package-lock.json", report["lock_sha256"]),
        ("npm/package-lock.json", cache["install_lock_sha256"]),
        ("npm/checked.json", cache["cache_checks_sha256"]),
        ("reference-ls.json", comparison["tree_sha256"]["reference"]),
        ("installed-ls.json", comparison["tree_sha256"]["installed"]),
    ):
        if sha(receipt.parent / name) != expected:
            raise ValueError(f"Offline install file changed: {name}")


def rendered_inputs(receipt, packet, index):
    """Only hand site/content links to a successful build of this exact packet."""
    report = strict_json(receipt.read_bytes())
    if (report.get("status") != "passed" or report.get("changed_inputs") != 0
            or report.get("warnings") not in (0, 2) or report["warnings"] != report.get("historical_labels", 0)
            or report.get("manifest_sha256") != sha(packet / "core/WORKSHOP.json")
            or report.get("files") != len(index) or set(report.get("checks", {})) != SITE_CHECKS
            or not all(report.get(key, 0) > 0 for key in ("guides", "notebooks", "results", "pages", "links"))):
        raise ValueError("Missing or mismatched site validation")
    for label, check in report["checks"].items():
        if check["exit_code"] or check["log_sha256"] != sha(receipt.parent / (label + ".log")):
            raise ValueError(f"Unverified site step {label}")
    if "cache" in report:
        checked_install(receipt, report)
    authored = {name: row["sha256"] for name, row in index.items()
                if name.startswith("site/content/") and name.endswith(".md")}
    if not authored or report["notebooks"] != sum(name.endswith(".ipynb") for name in index):
        raise ValueError("Site did not cover the delivered workshop")
    for name in authored:
        generated = receipt.parent / "tree/site/docs" / name.removeprefix("site/content/")
        if not generated.is_file() or not generated.stat().st_size:
            raise ValueError(f"Page missing from the assembled site at {name}")
    return report, authored


def historical_link(workspace, link, destination, record):
    """Recognize only hash-bound, reported, unavailable historical references."""
    if __package__:
        from . import customer_delivery as delivery
    else:
        import customer_delivery as delivery

    if not destination.is_relative_to(workspace) or destination.exists():
        return None
    path = workspace / link.source
    if not path.is_file():
        return None
    folder = "evidence/v2/hc4/r1-90f"
    producer = "harness/fsi_ft/hillclimb_reports.py"
    for pack, digest in GATE_LINKS.items():
        if link.source != f"{folder}/{pack}/gates.md" or link.target != "../../../../" + producer:
            continue
        manifest = strict_json((workspace / folder / "byte-manifest.json").read_bytes())
        if (sha(path) == digest and (workspace / producer).is_file()
                and manifest["reports"][f"{pack}/gates.md"] == {"sha256": digest, "bytes": path.stat().st_size}):
            return {"kind": "historical relative path", "sha256": digest, "resolved_at": producer}
        return None
    if not link.source.startswith("evidence/") and link.source != "labs/lab03d_claims/appetite-guideline.md":
        return None
    rel = destination.relative_to(workspace).as_posix()
    if not rel.startswith("docs/") or delivery.cc.exclusion_reason(rel) not in {
            "internal task documentation", "internal implementation plan"}:
        return None
    raw = path.read_bytes()
    digest = delivery.cc.sha256(raw)
    identities = (digest.encode(), delivery.blob_id(raw, "0" * 40).encode())
    for key in ("restored", "kept"):
        for row in record.get(key, []):
            if (row["path"] != link.source or row.get("sha256") != digest
                    or key == "kept" and row.get("reason") != "cited by evidence"):
                continue
            for ref in row.get("cited_by", []):
                if (ref in (link.source, "PUBLISHED-COPY.json") or delivery.cc.exclusion_reason(ref)
                        or not (workspace / ref).is_file() and not (workspace / (ref + ".gz")).is_file()):
                    continue
                body = delivery.read_logical(workspace, ref)
                if ref.endswith(".gz"):
                    body = gzip.decompress(body)
                if any(value in body for value in identities):
                    return {"kind": "excluded build note", "sha256": digest, "cited_by": ref}
    return None


def relative_links_worker(workspace: Path, output: Path, rendered=None, raw_reports=None) -> dict:
    """Check delivered Markdown and notebooks without depending on Git or the web."""
    workspace = workspace.resolve()
    spec = importlib.util.spec_from_file_location("customer_local_link_checker", workspace / "setup/check_links.py")
    checker = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = checker
    spec.loader.exec_module(checker)
    failures, cache, checked, documents = [], {}, 0, 0
    unavailable, site_pages = [], set()
    # A sparse view. Read all unchanged targets at their original paths.
    # The overlay is outside the logical rebuild and contains changed text only.
    overlay = output.parent / "rebuilt-reading"
    reading = reading_reports(workspace, overlay, raw_reports) if raw_reports else {}
    changed = {name for name, row in reading.items() if row["substitutions"]}
    seen = set()
    for name in changed:
        if name.endswith(".md"):
            cache[workspace / name] = checker.anchors_of(overlay / name)
    record = workspace / "PUBLISHED-COPY.json"
    published = strict_json(record.read_bytes()) if record.is_file() else {}
    html_link = re.compile(r'''\b(?:href|src)\s*=\s*["']([^"']+)["']''', re.I)
    reference = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?")
    for path in sorted(workspace.rglob("*")):
        relative = path.relative_to(workspace)
        if (not path.is_file() or (path.suffix not in {".md", ".ipynb"} and relative.as_posix() not in reading)
                or any(part in {".venv", "outputs", "__pycache__", ".ipynb_checkpoints"}
                       for part in relative.parts)):
            continue
        documents += 1
        name = relative.as_posix()
        if (rendered and name.startswith("site/content/") and name.endswith(".md")
                and name in rendered and sha(path) == rendered[name]):
            site_pages.add(name)
            continue
        if name in reading:
            seen.add(name)
        if name in changed:
            path = overlay / name
        links = checker.extract(path, overlay if name in changed else workspace)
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
                if destination.is_relative_to(workspace) and destination.relative_to(workspace).as_posix() in changed:
                    destination = overlay / destination.relative_to(workspace)
                anchors = set(checker.HTML_ID.findall(destination.read_text(encoding="utf-8")))
                if unquote(fragment) not in anchors:
                    result.status, result.detail = "fail", f"no explicit anchor #{fragment}"
            if (name not in changed and result.status != "ok" and result.kind == "local"
                    and result.detail == "file not found"):
                history = historical_link(workspace, link, destination, published)
                if history:
                    unavailable.append({"source": link.source, "line": link.line,
                                        "target_sha256": hashlib.sha256(link.target.encode()).hexdigest(),
                                        **history})
                    continue
            if result.status != "ok":
                failures.append({"source": link.source, "line": link.line, "target": link.target,
                                 "kind": result.kind, "detail": result.detail})
    if rendered and site_pages != set(rendered):
        failures.append({"kind": "site", "detail": "Authored pages differ from the verified site build"})
    if seen != set(reading):
        raise ValueError("A reading report was not checked")
    for name, row in reading.items():
        if (sha(workspace / name) != row["raw_sha256"]
                or sha((overlay if name in changed else workspace) / name) != row["reading_sha256"]):
            raise ValueError(f"Reading or raw bytes changed during link checks at {name}")
    report = {"status": "failed" if failures else "passed", "documents": documents,
              "runtime": runtime_identity(),
              "reading_reports": reading,
              "unavailable_historical_links": unavailable, "pages_checked_in_build": len(site_pages),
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
    migration = workspace / "evidence/packaging/delivery-runs.json"
    if migration.is_file():
        if __package__:
            from . import customer_delivery as delivery
        else:
            import customer_delivery as delivery
        info = strict_json(migration.read_bytes())
        runs = delivery.verify_runs(workspace, info["source_revision"])
        entries.extend({"stored_path": row["stored_path"], "stored_sha256": row["container"]["sha256"],
                        "content_sha256": row["payload"]["sha256"]} for row in runs.values())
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


SECTION_SEVEN = b"docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab"
PREVIEW = "evidence/lab02/preview/trackA/"
HANDOFF = "evidence/lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/handoff.json"
TOOL_LABEL = (b"The six-hour, GET-only AgentBus monitor", b"The six-hour, GET-only BuildCoordinator monitor")
EXAMPLES_LABEL = b"Workshop plan, section 7: the evidence pack and examples.md"
LEARNER_REPORTS = {
    f"evidence/lab03{lab}/{report}"
    for lab in "abcd"
    for report in ("notebook-oracle/scorecard.md",
                   "notebook-examples.md" if lab in "ab" else "notebook-oracle/scorecard.html")
}


def reading_document(name, raw):
    """Remove only the exact section 7 link, using the exporter's label rule."""
    if __package__:
        from . import customer_copy as cc
    else:
        import customer_copy as cc

    path = Path(name)
    target = b"../" * len(path.parent.parts) + SECTION_SEVEN
    label = rb"Workshop evidence (?:contract|standard)"
    pattern = rb"(?<!!)\[(" + label + rb")\]\(" + re.escape(target) + rb"\)"
    # Some scorecards embed Markdown verbatim. Others use HTML anchors.
    if path.suffix == ".html":
        pattern += rb"""|<a href=(["'])""" + re.escape(target) + rb"""\2>(""" + label + rb")</a>"

    def omitted(match):
        title = match[1] or match[3]
        markdown = b"[" + title + b"](" + target + b")"
        text, edits = cc.omit_internal_links(path.with_suffix(".md").as_posix(), markdown,
                                             {"docs/PLAN.md": "internal implementation plan"})
        if (text != title + b" (internal build note omitted)" or edits != [
                {"target": target.decode(), "resolved_path": "docs/PLAN.md", "count": 1}]):
            raise ValueError("Unverified build note substitution")
        return text

    result, count = re.subn(pattern, omitted, raw)
    if count != raw.count(SECTION_SEVEN):
        raise ValueError(f"Unexpected section 7 reference in {name}")
    return result, count


def reading_reports(workspace, overlay, reports):
    """Bind each reading document to an already compared build or a new learner file."""
    if __package__:
        from . import customer_copy as cc
    else:
        import customer_copy as cc

    if overlay.resolve().is_relative_to(workspace.resolve()):
        raise ValueError("The reading view must be separate from the rebuild")
    overlay.mkdir(parents=True)
    rows = {}
    for name, digest in sorted(reports.items()):
        relative = cc.safe_relative(name)
        if relative.parts[0] != "evidence" or relative.suffix not in {".md", ".html"}:
            raise ValueError("Reading copies are limited to evidence reports")
        cc.no_links(workspace / relative, workspace)
        raw = (workspace / relative).read_bytes()
        if cc.sha256(raw) != digest:
            raise ValueError(f"Raw report changed before link checks at {name}")
        text, count = reading_document(name, raw)
        if count:
            copy = overlay / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            with copy.open("xb") as stream:
                stream.write(text)
        rows[name] = {"raw_sha256": digest, "reading_sha256": cc.sha256(text), "substitutions": count,
                      "origin": "notebook" if name in LEARNER_REPORTS else "fixed-clock rebuild"}
    return rows


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("Expected precisely one occurrence of the reviewed publication change")
    return raw.replace(old, new)


def verify_relabel(before, after, publication, source, edit):
    """Check the producer's exact byte change against its actual published binding."""
    records = [row for row in publication["files"] if row["path"] == source]
    if publication["kind"] != "published_copy_neutral_relabel" or len(records) != 1:
        raise ValueError(f"Missing or ambiguous publication proof for {source}")
    row = records[0]
    old = (before / source).read_bytes()
    new = (after / source).read_bytes()
    digest = hashlib.sha256(old).hexdigest()
    if source == HANDOFF:
        if __package__:
            from . import customer_copy
        else:
            import customer_copy
        # A clean export checkout can be a different folder from the original
        # job. Reproduce the recorded redaction without ever logging the paths.
        root = Path(strict_json(old)["old_jobs"][0]["cwd"]) if b"<workshop-root>" in new else before
        clean, fields = customer_copy.redact_machine_metadata(source, old, source_root=root)
        if (fields != ["old_jobs[0].cwd", "old_jobs[0].log_tail[0]", "old_jobs[1].command",
                       "old_jobs[1].cwd", "old_jobs[1].log_tail[0]"]
                or row["committed_sha256"] != digest or row["replacements"] != {"build-owner": 1, "review-agent": 5}):
            raise ValueError("Unreviewed preview handoff redactions")
        expected = re.sub(rb"\bkapil\b", b"owner", re.sub(rb"\bcodex\b", b"agent_b", clean))
    else:
        clean = old
        expected = once(clean, *edit)
    if (new != expected or row["source_sha256"] != hashlib.sha256(clean).hexdigest()
            or row["published_sha256"] != hashlib.sha256(new).hexdigest()):
        raise ValueError(f"Unverified publication edit to {source}")
    return {"source": source, "before_sha256": digest, "after_sha256": row["published_sha256"]}


def publication_change(before, after, publication, relative, left, right):
    """Reproduce a known presentation edit or the *one* hash of its affected input.

    No input from the receipt can specify arbitrary replacement text or JSON keys.
    All remaining bytes, including formatting, must be identical.
    """
    pointer = None
    if relative in {"evidence/lab03a/examples.md", "evidence/lab03b/examples.md"}:
        link = b"[" + EXAMPLES_LABEL + b"](../../" + SECTION_SEVEN + b")"
        split = b'"\n              "'
        code = (link.replace(b"](", b"]" + split + b"("), EXAMPLES_LABEL + split)
        proof = verify_relabel(before, after, publication, "labs/lab03_common/run.py", code)
        expected = once(left, link, EXAMPLES_LABEL)
        kind = "omitted_plan_link"
    elif relative == PREVIEW + "README.md":
        label = b"Required evidence standard"
        edit = (b"[" + label + b"](../../../../" + SECTION_SEVEN + b")", label)
        proof = verify_relabel(before, after, publication, "labs/lab02/preview_index.py", edit)
        expected = once(left, *edit)
        kind = "omitted_plan_link"
    elif relative in {"evidence/lab04/README.md", "evidence/lab04/manifest.json"}:
        proof = verify_relabel(before, after, publication, "labs/lab04/report_t75.py", TOOL_LABEL)
        if relative.endswith(".md"):
            expected = once(left, *TOOL_LABEL)
            kind = "tool_label"
        else:
            name = "evidence/lab04/README.md"
            if once((before / name).read_bytes(), *TOOL_LABEL) != (after / name).read_bytes():
                raise ValueError("The rebuilt README changed beyond the reviewed label")
            pointer = ("artifacts_sha256", "README.md")
    elif relative == "evidence/lab00/run2/independent-audit.json":
        name = "labs/lab00/evaluate_run2.py"
        edit = (b"Run paid scoring through AgentBus", b"Run paid scoring through BuildCoordinator")
        proof = verify_relabel(before, after, publication, name, edit)
        pointer = ("source_sha256", name)
    elif relative == PREVIEW + "manifest.json":
        name = HANDOFF
        proof = verify_relabel(before, after, publication, name, None)
        pointer = ("receipts", "extension_handoff", "sha256")
        for raw in (left, right):
            if strict_json(raw)["receipts"]["extension_handoff"]["path"] != name:
                raise ValueError("Unrecognized handoff receipt")
    else:
        return None

    if pointer:
        values = []
        for raw, tree in ((left, before), (right, after)):
            value = strict_json(raw)
            for part in pointer:
                value = value[part]
            if value != sha(tree / name):
                raise ValueError("Provenance digest does not bind the actual file")
            values.append(value)
        expected = once(left, values[0].encode(), values[1].encode())
        proof.update(field=list(pointer), input=name, input_before=values[0], input_after=values[1])
        kind = "bound_input_hash"
    if right != expected:
        return None
    return {"kind": kind, "file": relative, **proof}


def compare_artifacts(before: Path, after: Path, old_receipt: dict, new_receipt: dict,
                      equivalences: list[dict], *, publication=None) -> dict:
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
        if publication is not None:
            if (hashlib.sha256(left).hexdigest() != old_receipt["artifacts"][relative]
                    or hashlib.sha256(right).hexdigest() != new_receipt["artifacts"][relative]):
                raise ValueError(f"Rebuilt bytes disagree with the worker receipt at {relative}")
            if left != right:
                proof = publication_change(before, after, publication, relative, left, right)
                row = {"path": relative, "before_sha256": old_receipt["artifacts"][relative],
                       "after_sha256": new_receipt["artifacts"][relative]}
                if not proof:
                    differences.append({**row, "kind": "content"})
                else:
                    group = accepted if proof["kind"] == "bound_input_hash" else presentation
                    group.append({**row, "equivalences": [proof]})
                continue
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
    parser.add_argument("--wheels", type=Path, help="Local wheel folder for the offline split validation")
    parser.add_argument("--programmed-wheels", type=Path, help="Optional separate folder of Windows x64 wheels")
    parser.add_argument("--programmed-python", type=Path, help="Windows x64 Python for the separate RL environment")
    parser.add_argument("--diagnostic-oversize", action="store_true",
                        help="Collect notebook/build failures from an oversized existing export; never passes acceptance")
    parser.add_argument("--test-path", action="append", default=[])
    parser.add_argument("--worker-build", choices=PACKS)
    parser.add_argument("--worker-telemetry", choices=tuple(TELEMETRY_PACKS))
    parser.add_argument("--worker-amendment", action="store_true")
    parser.add_argument("--worker-notebook")
    parser.add_argument("--worker-links", action="store_true")
    parser.add_argument("--site-receipt", type=Path,
                        help="Reuse the offline site build receipt and logs for this exact delivery")
    parser.add_argument("--rendered-inputs", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--raw-reports", type=Path, help=argparse.SUPPRESS)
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
        rendered = strict_json(args.rendered_inputs.read_bytes()) if args.rendered_inputs else None
        raw_reports = strict_json(args.raw_reports.read_bytes()) if args.raw_reports else None
        report = relative_links_worker(args.workspace, args.worker_output, rendered, raw_reports)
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
    split = not args.existing_export or (args.existing_export / "core/WORKSHOP.json").is_file()
    if split and (args.diagnostic_oversize or args.test_path):
        parser.error("Split validation requires every delivered test folder and the normal size gates")
    if split and args.equivalences:
        parser.error("Split builds use only the verified publication transformations")
    if split and not (args.wheels and args.wheels.is_dir() and args.programmed_python
                      and args.programmed_python.is_file()):
        parser.error("Supply --wheels and --programmed-python for offline V2 validation")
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
    scratch = ExitStack()
    programmed_env = venv / "programmed-x64"
    programmed_python = programmed_env / "Scripts/python.exe"

    def run(name, command, *, cwd=customer, offline=True, timeout=1800, tolerate=False):
        enabled(ROOT)
        began = time.monotonic()
        environment = clean_environment(venv, folder / "isolated-home", offline=offline)
        if split:
            environment.update(PIP_NO_INDEX="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
                               PIP_CONFIG_FILE=os.devnull, PIP_NO_CACHE_DIR="1",
                               PIP_FIND_LINKS=args.wheels.resolve().as_uri())
            if Path(command[0]) == programmed_python:
                environment["PIP_FIND_LINKS"] = (args.programmed_wheels or args.wheels).resolve().as_uri()
                # The main environment's editable install writes egg-info under
                # harness. Only add that source tree when executing the lab.
                # pip must inspect the x64 environment's own installed packages.
                if command[1:3] != ["-m", "pip"]:
                    environment["PYTHONPATH"] = str(customer / "harness")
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
        if split:
            import customer_delivery as delivery
            packet = args.existing_export.resolve() if args.existing_export else folder / "packet"
            if not args.existing_export:
                run("export", [sys.executable, "-B", ROOT / "scripts/customer_delivery.py", "export",
                               "--destination", packet, "--source", ROOT], cwd=ROOT, timeout=5400)
            report, index, archives = delivery.check_packet(packet, False)
            del archives
            revision = report["source_revision"]
            receipt.update(schema_version=2,
                           scope="Offline V2 split delivery and legacy pack rebuild comparison",
                           final_delivery="Separate repeat-export and source-only evidence receipts are also required",
                           delivery={"status": "passed", "manifest_sha256": sha(packet / "core/WORKSHOP.json"),
                                     **{key: report[key] for key in ("source_revision", "core_bytes", "volumes",
                                                                   "combined_bytes", "restored_bytes")}},
                           test_folders=[])
            bootstrap = folder / "bootstrap"
            bootstrap_python = bootstrap / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            run("bootstrap", [sys.executable, "-m", "venv", bootstrap], cwd=folder)
            run("install-restore-requirements", [bootstrap_python, "-m", "pip", "install", "--no-index", "-r",
                packet / "core/setup/restore-requirements.txt"], cwd=folder)
            for step in ("restore-data", "repeat-restore"):
                run(step, [bootstrap_python, "-B", packet / "core/scripts/customer_delivery.py", "restore",
                           "--packet", packet, "--workspace", customer], cwd=folder)
                info = json.loads((folder / "logs" / (step + ".txt")).read_text(encoding="utf-8"))
                if (info["files_verified"] != len(index) or info["core_only"]
                        or info["unchanged"] != (step == "repeat-restore")):
                    raise RuntimeError("Unexpected restore result")
            delivery.verify_runs(customer, revision)
            actual = {p.relative_to(customer).as_posix(): sha(p) for p in customer.rglob("*") if p.is_file()}
            if actual != {name: row["sha256"] for name, row in index.items()}:
                raise RuntimeError("Restored files differ from the pinned packet inventory")
            relabel = strict_json((customer / "PUBLISHED-COPY.json").read_bytes())
            folders, tasks = split_inventory(ROOT, revision, index, relabel)
            receipt["execution_inventory"] = {"folders": folders,
                                              "executions": [[n, t or "default"] for n, t in tasks]}
            worker = customer / "scripts/validate_customer_copy.py"
            receipt["worker_source"] = "Restored validator checked against the delivery inventory"
        else:
            original = delivery_snapshot(args.existing_export)
            copy_tree(args.existing_export.resolve(), customer)
            receipt["reused_export"] = {"source_manifest_sha256": original["manifest_sha256"],
                                      "copied_to_disposable_workspace": True}
            receipt["delivery"] = delivery_snapshot(customer)
        dump(output_receipt, receipt)
        if receipt["delivery"]["status"] != "passed" and not args.diagnostic_oversize:
            raise RuntimeError("Export must report its exact delivered size below 40,000,000 bytes")
        run("create-venv", [sys.executable, "-m", "venv", venv], offline=False)
        bootstrap_requirements = customer / "setup/restore-requirements.txt"
        if not split and bootstrap_requirements.is_file():
            receipt["restore_bootstrap"] = {"path": "setup/restore-requirements.txt",
                                            "sha256": sha(bootstrap_requirements)}
            run("install-restore-requirements", [python, "-m", "pip", "install", "-r",
                bootstrap_requirements, "--use-deprecated=legacy-resolver", "--no-deps"], offline=False)
        if args.diagnostic_oversize:
            run("restore-data-diagnostic", [sys.executable, worker, "--worker-restore-oversize",
                "--workspace", customer, "--worker-output", folder / "diagnostic-restore.json"], offline=False)
        elif not split:
            run("restore-data", [python, customer / "scripts/customer_copy.py", "restore",
                                 "--root", customer], offline=False)
        receipt["expanded_data_bytes"] = sum(p.stat().st_size for p in customer.rglob("*")
            if p.is_file() and ".venv" not in p.relative_to(customer).parts)
        if split and receipt["expanded_data_bytes"] != report["restored_bytes"]:
            raise RuntimeError("Measured restored size differs from the split manifest")
        # The entire verified inventory is protected, including every shipped
        # oracle. Only new files created by a learner can be outside this set.
        protected = actual if split else files_under(customer)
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
        if split:
            run("programmed-venv", [args.programmed_python.resolve(), "-m", "venv", programmed_env])
            run("programmed-install", [programmed_python, "-m", "pip", "install", "--no-index", "-r",
                "setup/requirements-programmed-x64.txt", "programmed-training==0.2.1", "ipykernel==7.4.0",
                "pytest==9.2.0", "jsonschema==4.26.0"])
            run("programmed-check", [programmed_python, "-m", "pip", "check"])
            (programmed_env / "Lib/site-packages/sitecustomize.py").write_text(NETWORK_GUARD, encoding="utf-8")
            dump(venv / "share/jupyter/kernels/customer-programmed/kernel.json",
                 {"argv": [str(programmed_python), "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                  "language": "python", "display_name": "Workshop Programmed Training",
                  "env": {"PYTHONPATH": str(customer / "harness")}})
            # Under Windows x64 emulation platform.machine() reports the ARM64
            # host. Check the interpreter's own extension platform instead.
            run("programmed-origin", [programmed_python, "-c",
                "import sysconfig,sys,pathlib,programmed_training,fsi_ft\n"
                "print(sysconfig.get_platform())\n"
                "assert sysconfig.get_platform() == 'win-amd64'\n"
                "assert pathlib.Path(programmed_training.__file__).resolve().is_relative_to(pathlib.Path(sys.prefix))\n"
                "assert pathlib.Path(fsi_ft.__file__).resolve().is_relative_to(pathlib.Path.cwd()/'harness')"])
            for number, test_folder in enumerate(folders):
                executable = programmed_python if test_folder in PROGRAMMED_TESTS else python
                xml = folder / "tests" / f"{number:02d}.xml"
                xml.parent.mkdir(exist_ok=True)
                run(f"pytest-{number:02d}", [executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                    "--junitxml", xml, test_folder], timeout=3600, tolerate=True)
                receipt["test_folders"].append({"path": test_folder, **test_counts(xml),
                    "interpreter": executable.relative_to(customer).as_posix(),
                    "exit_code": receipt["steps"][-1]["exit_code"]})
                dump(output_receipt, receipt)
        else:
            tests = args.test_path or ["harness/tests", "scripts/tests"]
            run("offline-tests", [python, "-m", "pytest", *tests, "-q", "-p", "no:cacheprovider"],
                timeout=3600, tolerate=True)
        site_args = []
        if split:
            # Authored site links are relative to generated pages. Require the
            # real build, its rendered scan and both link checks before using it.
            site_receipt = args.site_receipt.resolve() if args.site_receipt else folder / "site/site.json"
            site_checker = ROOT / "internal/packaging/check_site.py"
            if not args.site_receipt:
                run("site", [sys.executable, "-B", site_checker,
                    "--packet", packet, "--workspace", customer, "--output", site_receipt.parent],
                    cwd=ROOT, timeout=5400, tolerate=True)
            try:
                receipt["site"], rendered = rendered_inputs(site_receipt, packet, index)
                if (receipt["site"]["script_sha256"] != sha(site_checker)
                        or receipt["site"]["source_revision"] != revision
                        or receipt["site"]["lock_sha256"] != index["site/package-lock.json"]["sha256"]):
                    raise ValueError("Site script, source revision or dependency lock mismatch")
                if "cache" in receipt["site"] and (
                        receipt["site"]["cache"]["helper_sha256"] != sha(site_checker.with_name("offline_npm.cjs"))):
                    raise ValueError("Offline cache helper differs from the verified site build")
                dump(folder / "rendered-inputs.json", rendered)
                site_args = ["--rendered-inputs", folder / "rendered-inputs.json"]
            except (ValueError, OSError, KeyError, TypeError) as error:
                # Continue the other checks. No site or link credit on a failed build.
                receipt["site"] = {"status": "failed", "reason": str(error) if isinstance(error, ValueError)
                                   else type(error).__name__}
            dump(output_receipt, receipt)
        links_output = folder / "relative-links.json"
        run("relative-links", [python, worker, "--worker-links", "--workspace", customer,
                               "--worker-output", links_output, *site_args], tolerate=True)
        receipt["relative_links"] = json.loads(links_output.read_text(encoding="utf-8"))
        integrity_output = folder / "artifact-integrity.json"
        run("artifact-integrity", [python, worker, "--worker-integrity", "--workspace", customer,
                                   "--worker-output", integrity_output], tolerate=True)
        receipt["artifact_integrity"] = json.loads(integrity_output.read_text(encoding="utf-8"))
        gzip_output = folder / "gzip-integrity.json"
        run("gzip-integrity", [python, worker, "--worker-gzip", "--workspace", customer,
                              "--worker-output", gzip_output], tolerate=True)
        receipt["gzip_integrity"] = json.loads(gzip_output.read_text(encoding="utf-8"))
        if not split:
            books = sorted(p for p in protected if p.startswith("labs/") and p.endswith(".ipynb"))
            if len(books) < 11:
                raise RuntimeError("Legacy delivery has an incomplete notebook set")
            tasks = [(n, t) for n in books for t in (("A", "B") if n in TRACK_BOOKS else (None,))]
        for number, (notebook, track) in enumerate(tasks):
            name = f"notebook-{number:02d}" + (f"-track{track}" if track else "")
            out = folder / "executed" / (name + ".ipynb")
            ok = run(name, [python, worker, "--worker-notebook", notebook, "--workspace", customer,
                           "--worker-output", out, *(["--track", track] if track else [])], tolerate=True)
            entry = {"path": notebook, "track": track or "default", "passed": ok}
            if ok:
                value = json.loads(out.read_text(encoding="utf-8"))
                proof = value["metadata"]["customer_copy_validation"]
                entry.update(executed_code_cells=sum(c["cell_type"] == "code" for c in value["cells"]),
                             executed_sha256=sha(out), kernel=proof["kernel"], interpreter=proof["interpreter"],
                             verified_local_harness=proof["verified_local_harness"])
            receipt["notebooks"].append(entry)
            dump(output_receipt, receipt)
        raw_reports = {}
        if split:
            if LEARNER_REPORTS.intersection(protected):
                raise ValueError("Learner outputs collide with the published inventory")
            raw_reports = {name: sha(customer / name) for name in sorted(LEARNER_REPORTS)
                           if (customer / name).is_file() and not (customer / name).is_symlink()}
        for pack in TELEMETRY_PACKS:
            out = folder / "supplemental-rebuilds" / (pack + ".json")
            ok = run("rebuild-training-" + pack, [python, worker, "--worker-telemetry", pack,
                "--workspace", customer, "--worker-output", out], tolerate=True)
            receipt["supplemental_builds"][pack] = (json.loads(out.read_text(encoding="utf-8"))
                if out.is_file() else {"status": "failed", "worker_succeeded": ok})
            dump(output_receipt, receipt)
        # A historical renderer reads literal paths and emits the original
        # Markdown links. Give it a hash-verified private working copy.
        if split:
            provenance = strict_json(gzip.decompress((packet / "core" / delivery.INVENTORY).read_bytes()))["provenance"]
            after = scratch.enter_context(delivery.logical_inputs(customer, revision, folder,
                                                                  links=provenance["links"]))
        amendment_out = folder / "supplemental-rebuilds" / (AMENDMENT_KEY + ".json")
        ok = run("rebuild-validation-amendment", [python, worker, "--worker-amendment",
            "--workspace", after if split else customer, "--worker-output", amendment_out], tolerate=True)
        receipt["supplemental_builds"][AMENDMENT_KEY] = (json.loads(amendment_out.read_text(encoding="utf-8"))
            if amendment_out.is_file() else {"status": "failed", "worker_succeeded": ok})
        dump(output_receipt, receipt)
        if split:
            receipt["report_replays"] = {}
            for kernel, interpreter in (("main", python), ("programmed", programmed_python)):
                out = folder / "supplemental-rebuilds" / f"v2-{kernel}.json"
                ok = run(f"rebuild-v2-{kernel}", [interpreter, "-B", customer / "scripts/customer_reports.py",
                         "--workspace", after, "--output", out, "--kernel", kernel],
                         cwd=after, timeout=3600, tolerate=True)
                receipt["report_replays"][kernel] = (strict_json(out.read_bytes()) if out.is_file()
                    else {"status": "failed", "worker_succeeded": ok})
                dump(output_receipt, receipt)
        receipt["published_file_preservation"] = preservation(customer, protected)
        before = folder / "rebuild-before"
        copy_tree(args.baseline.resolve(), before)
        if not split:
            after = folder / "rebuild-after"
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
                    receipts["before"], receipts["after"], equivalences, publication=relabel if split else None)
                if split:
                    for name, digest in receipts["after"]["artifacts"].items():
                        if name.endswith((".md", ".html")) and raw_reports.setdefault(name, digest) != digest:
                            raise ValueError(f"Conflicting raw report bindings at {name}")
            else:
                receipt["build_comparisons"][pack] = {"status": "failed", "built_sides": list(receipts)}
            dump(output_receipt, receipt)
        # Require a complete byte comparison first. The reading view can never
        # influence the raw comparison or repair the published workshop.
        if split:
            if any(row["status"] != "passed" for row in receipt["build_comparisons"].values()):
                raise ValueError("Raw comparison failed before reading copies could be made")
            if not LEARNER_REPORTS.issubset(raw_reports):
                raise ValueError("Missing Lab 3 notebook reports")
            dump(folder / "raw-reports.json", raw_reports)
            site_args += ["--raw-reports", folder / "raw-reports.json"]
        rebuilt_links_output = folder / "rebuilt-relative-links.json"
        run("rebuilt-relative-links", [python, worker, "--worker-links", "--workspace", after,
                                      "--worker-output", rebuilt_links_output, *site_args], tolerate=True)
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
        scratch.close()
        receipt["completed_at"] = datetime.now(UTC).isoformat()
        dump(output_receipt, receipt)
        print(json.dumps({"status": receipt["status"], "receipt": str(output_receipt)}), flush=True)


if __name__ == "__main__":
    main()
