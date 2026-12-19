"""Read-only verification of a preserved grader in its original source domain.

The fixed child imports historical helpers exclusively from their preserved
manifest. Supplemental verifier and stats sources are prospectively bound to
the current training registration. This module never submits service calls.
"""
from __future__ import annotations

import hashlib
import importlib.abc
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
SOURCE = "labs/hc4/training_grader_proof.py"
REPLAY = "labs/hc4/training_grader_replay.py"
STATS = "harness/fsi_ft/stats.py"
SOURCES = (SOURCE, REPLAY, STATS)
CHILD_TIMEOUT_SECONDS = 45
MAX_OUTPUT_BYTES = 1_000_000
SOURCE_PATHS = frozenset((
    "harness/fsi_ft/cleanup.py", "harness/fsi_ft/clients.py", "harness/fsi_ft/config.py",
    "harness/fsi_ft/content_safety.py", "harness/fsi_ft/evaluate.py", "harness/fsi_ft/gates.py",
    "harness/fsi_ft/hillclimb.py", "harness/fsi_ft/hillclimb_reports.py", "harness/fsi_ft/ledger.py",
    "harness/fsi_ft/managed.py", "harness/fsi_ft/splits.py", "labs/hc4/grader_probe.py",
    "labs/hc4/grader_project_probe.py", "labs/hc4/r0.py", "labs/hc4/rft_grader.py",
    "labs/hc4/template_identity.py", "labs/hc4/training.py", "labs/lab05/hc2_dry_run.py",
    "labs/round2/scoped_host.py", "labs/round3/score.py", "setup/requirements.txt"))
INPUT_PATHS = frozenset(
    [f"data/packs/{pack}/hc4/contract.json" for pack in ("a-code", "b-code")]
    + [f"data/packs/{pack}/round3/{name}" for pack in ("a-code", "b-code")
       for name in ("train.jsonl", "train.meta.jsonl", "val.jsonl", "val.meta.jsonl")]
    + [f"data/schemas/round3/{name}.schema.json" for name in (
        "a-code.dispute", "a-code.mcc", "a-code.settlement_break", "b-code.complaint_uk",
        "b-code.complaint_us", "b-code.lob", "b-code.peril")])


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _unique(pairs):
    value = {}
    for key, item in pairs:
        _require(key not in value, "Duplicate JSON key in historical proof")
        value[key] = item
    return value


def _loads(raw):
    return json.loads(raw, object_pairs_hook=_unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Nonfinite proof JSON")))


def _read(path):
    return _loads(Path(path).read_text(encoding="utf-8-sig"))


def _sha(path):
    path = Path(path)
    raw = path.read_bytes()
    return hashlib.sha256(raw.replace(b"\r\n", b"\n") if path.suffix == ".py" else raw).hexdigest()


def _canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
        separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _path(root, relative):
    _require(isinstance(relative, str) and relative and "\\" not in relative
             and not PurePosixPath(relative).is_absolute() and ":" not in relative
             and PurePosixPath(relative).as_posix() == relative
             and all(part not in (".", "..") for part in relative.split("/")),
             "Expected a confined relative proof path")
    path = (root / relative).resolve()
    _require(path.is_relative_to(root) and path != root, "Historical proof path escaped its source domain")
    _require(path.relative_to(root).as_posix() == relative,
             "Historical proof paths cannot alias another resolved artifact")
    return path


def _runtime_sources(root):
    root = Path(root).resolve()
    bound = {relative: _sha(_path(root, relative)) for relative in SOURCES}
    _require(all(_sha(_path(ROOT, relative)) == digest for relative, digest in bound.items()),
             "Historical verifier differs from the executing helper bundle")
    return bound


def _preserved(coordination, source_root, folder, preservation_sha256):
    snapshot = _path(coordination, source_root)
    _require(snapshot.is_relative_to(coordination / "outputs"), "Historical sources belong under coordinator outputs")
    proof = _path(snapshot, folder)
    _require(proof.is_relative_to(snapshot / "outputs"), "Historical receipts belong under source outputs")
    manifest_path = snapshot / "preservation.json"
    _require(_digest(preservation_sha256) and _sha(manifest_path) == preservation_sha256,
             "Preserved source manifest changed")
    saved = _read(manifest_path)
    _require(saved.get("status") == "historical_source_and_inputs_preserved"
             and saved.get("source_files") == len(SOURCE_PATHS)
             and saved.get("input_files") == len(INPUT_PATHS)
             and set(saved.get("bindings", {})) == SOURCE_PATHS | INPUT_PATHS
             and all(_digest(value) for value in saved["bindings"].values()),
             "Historical manifest source or input allowlist changed")
    raw = saved.get("raw_capture_sha256", {})
    _require(isinstance(raw, dict) and {"registration.json", "summary.json", "capture-claim.json"} <= set(raw)
             and all(re.fullmatch(r"[a-z0-9][a-z0-9_.-]*\.json", name) and _digest(digest)
                     for name, digest in raw.items()), "Historical raw receipt manifest changed")
    bindings = {source_root + "/preservation.json": preservation_sha256}
    for relative, digest in saved["bindings"].items():
        _require(_sha(_path(snapshot, relative)) == digest, "Preserved historical source or input changed")
        bindings[source_root + "/" + relative] = digest
    for relative, digest in raw.items():
        _require(_sha(_path(proof, relative)) == digest, "Preserved historical raw receipt changed")
        bindings[source_root + "/" + folder + "/" + relative] = digest
    reg = _read(proof / "registration.json")
    _require(reg.get("registration_sha256") == saved.get("registration_sha256")
             == _canonical({key: value for key, value in reg.items() if key != "registration_sha256"})
             and reg.get("source_sha256") == {key: saved["bindings"][key] for key in SOURCE_PATHS}
             and reg.get("inputs_sha256") == {key: saved["bindings"][key] for key in INPUT_PATHS},
             "Historical registration differs from its complete preservation manifest")
    expected_raw = {"registration.json", "summary.json", "capture-claim.json"}
    for operation in [{"id": "validate"}] + reg.get("samples", []):
        identity = operation.get("id")
        _require(isinstance(identity, str) and re.fullmatch(r"[a-z0-9_-]+", identity), "Invalid historical operation identifier")
        expected_raw.update("primary-" + identity + suffix for suffix in (".intent.json", ".result.json"))
    _require(set(raw) == expected_raw and len(reg.get("samples", [])) == 14,
             "Historical preservation must retain exactly the original fifteen operations")
    _require(Path(reg.get("coordination_root", "")).resolve() == coordination,
             "Historical registration names another coordinator")
    return snapshot, proof, saved, reg, bindings


def _run_child(contract, *, snapshot, coordination):
    environment = {key: os.environ[key] for key in ("SystemRoot", "WINDIR", "TEMP", "TMP") if key in os.environ}
    # Windows venv python.exe may be a redirector. Own the actual interpreter
    # so subprocess.run's timeout terminates the verifying child itself. The
    # child explicitly adds only this repository's venv dependencies.
    interpreter = Path(sys._base_executable).resolve()
    _require(interpreter.is_file(), "The current base interpreter is unavailable")
    return subprocess.run([str(interpreter), "-I", "-S", "-B", str(Path(__file__).resolve()), "--child"],
        input=json.dumps(contract, sort_keys=True, allow_nan=False), text=True, capture_output=True,
        timeout=CHILD_TIMEOUT_SECONDS, cwd=snapshot, env=environment, shell=False)


def _result(completed, contract, reg, bindings):
    _require(completed.returncode == 0, "Isolated historical proof did not complete successfully")
    _require(len(completed.stdout.encode("utf-8")) <= MAX_OUTPUT_BYTES and not completed.stderr,
             "Unexpected isolated proof diagnostics or output size")
    value = _loads(completed.stdout)
    _require(isinstance(value, dict) and value.get("status") == "verified_historical_grader_child"
             and value.get("contract_sha256") == _canonical(contract)
             and value.get("refusal_checks") == ["network", "subprocess", "write"]
             and value.get("source_files") == len(SOURCE_PATHS)
             and value.get("input_files") == len(INPUT_PATHS), "Incomplete isolated proof result")
    loaded = value.get("loaded_modules")
    _require(isinstance(loaded, dict) and "labs.hc4.grader_project_probe" in loaded
             and "labs.hc4.rft_grader" in loaded, "Historical verifier did not load required original modules")
    for name, entry in loaded.items():
        _require(name in {"labs", "fsi_ft"} or name.startswith(("labs.", "fsi_ft.")), "Unexpected historical module identity")
        expected_relative = ("harness/" if name == "fsi_ft" or name.startswith("fsi_ft.") else "") + name.replace(".", "/")
        if "namespace_paths" in entry:
            _require(entry == {"namespace_paths": [expected_relative]},
                     "Missing original namespace identity")
        elif name == "fsi_ft.stats":
            _require(entry == {"runtime_path": STATS, "sha256": contract["runtime_sources"][STATS]},
                     "Supplemental stats module identity changed")
        else:
            relative = entry.get("relative_path")
            _require(relative == expected_relative + ".py" and relative in SOURCE_PATHS and entry == {"relative_path": relative,
                     "sha256": reg["source_sha256"][relative]}, "Loaded historical module is not registered")
    proof = value.get("proof", {})
    _require(proof.get("status") == "verified_primary_project_grader" and proof.get("operations") == 15
             and proof.get("training_authorized") is False and proof.get("resource") == contract["expected_resource"]
             and proof.get("registration_sha256") == reg["registration_sha256"]
             and proof.get("grader_source_sha256") == contract["current_grader_source_sha256"]
             and proof.get("verifier_sha256") == contract["runtime_sources"][REPLAY]
             and proof.get("proof_sha256") == _canonical({k: v for k, v in proof.items() if k != "proof_sha256"}),
             "Raw proof does not reproduce the registered current grader contract")
    expected = {contract["source_root"] + "/" + path: digest for path, digest in proof["evidence_sha256"].items()}
    _require(expected == {path: digest for path, digest in bindings.items()
                          if path != contract["source_root"] + "/preservation.json"},
             "Raw proof did not check every preserved artifact")
    return value


def verify(folder, expected_resource, *, proof_source_root, preservation_sha256,
           coordination_root, root=ROOT):
    """Fully replay history and return explicitly namespaced evidence bindings."""
    from labs.hc4 import rft_grader
    root, coordination = Path(root).resolve(), Path(coordination_root).resolve()
    _require(root.is_relative_to(coordination), "Coordinator must contain current verifier source")
    runtime_sources = _runtime_sources(root)
    source_root = str(proof_source_root)
    snapshot, proof_folder, saved, reg, bindings = _preserved(coordination, source_root, str(folder), preservation_sha256)
    current = rft_grader.grader_config()
    current_hash = rft_grader.source_sha256()
    _require(expected_resource.get("alias") == "primary" and reg.get("resource") == expected_resource
             and reg.get("grader") == current and reg.get("grader_source_sha256") == current_hash,
             "Historical service proof differs from the configured primary or current native grader")
    contract = {"coordination_root": str(coordination), "source_root": source_root, "folder": str(folder),
        "preservation_sha256": preservation_sha256, "expected_resource": expected_resource,
        "current_grader": current, "current_grader_source_sha256": current_hash, "runtime_sources": runtime_sources}
    observed = _result(_run_child(contract, snapshot=snapshot, coordination=coordination), contract, reg, bindings)
    _require(_preserved(coordination, source_root, str(folder), preservation_sha256)[2:] == (saved, reg, bindings)
             and _runtime_sources(root) == runtime_sources and rft_grader.grader_config() == current
             and rft_grader.source_sha256() == current_hash, "Historical proof or verifier changed during replay")
    value = {"task": "T90", "status": "verified_primary_project_grader", "training_authorized": False,
        "folder": str(folder), "source_root": source_root, "preservation_sha256": preservation_sha256,
        "binding_domain": "coordination_root", "resource": expected_resource,
        "registration_sha256": reg["registration_sha256"], "grader_source_sha256": current_hash,
        "grader": current, "operations": 15, "evidence_sha256": bindings,
        "runtime_sources": runtime_sources, "loaded_modules": observed["loaded_modules"],
        "verifier_sha256": runtime_sources[SOURCE], "raw_proof_sha256": observed["proof"]["proof_sha256"],
        "child_timeout_seconds": CHILD_TIMEOUT_SECONDS, "refusal_checks": observed["refusal_checks"]}
    value["proof_sha256"] = _canonical(value)
    return value


def _child():
    contract = _loads(sys.stdin.read())
    coordination = Path(contract["coordination_root"]).resolve()
    _require(ROOT.is_relative_to(coordination), "Child verifier left the coordinator")
    _require(_runtime_sources(ROOT) == contract["runtime_sources"], "Child verifier source changed")
    snapshot, proof_folder, saved, reg, _ = _preserved(coordination, contract["source_root"],
        contract["folder"], contract["preservation_sha256"])
    sys.dont_write_bytecode = True
    site = coordination / ".venv/Lib/site-packages"
    _require(site.is_dir(), "The repository-local venv is required for historical replay")
    sys.path.insert(0, str(site))

    class SnapshotLoader(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            source = Path(self.path).resolve()
            if fullname == "fsi_ft.stats":
                _require(source == _path(ROOT, STATS) and _sha(source) == contract["runtime_sources"][STATS],
                         "Supplemental stats source changed")
            else:
                _require(source.is_relative_to(snapshot), "Loaded source escaped historical snapshot")
                relative = source.relative_to(snapshot).as_posix()
                _require(relative in SOURCE_PATHS and _sha(source) == reg["source_sha256"][relative],
                         "Loaded historical source changed")
            return compile(source.read_bytes(), str(source), "exec")

    class SnapshotFinder(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname not in {"labs", "fsi_ft"} and not fullname.startswith(("labs.", "fsi_ft.")):
                return None
            relative = fullname.replace(".", "/")
            if fullname == "fsi_ft" or fullname.startswith("fsi_ft."):
                relative = "harness/" + relative
            source = _path(ROOT, STATS) if fullname == "fsi_ft.stats" else snapshot / (relative + ".py")
            if source.is_file():
                if fullname != "fsi_ft.stats":
                    _require(source.relative_to(snapshot).as_posix() in SOURCE_PATHS, "Unregistered historical dependency")
                return importlib.util.spec_from_file_location(fullname, source, loader=SnapshotLoader(fullname, str(source)))
            directory = snapshot / relative
            if directory.is_dir():
                _require(directory.resolve().is_relative_to(snapshot), "Historical namespace escaped source root")
                spec = importlib.machinery.ModuleSpec(fullname, loader=None, is_package=True)
                spec.submodule_search_locations = [str(directory)]
                return spec
            raise ModuleNotFoundError("Missing registered historical dependency", name=fullname)

    def audit(event, args):
        if event in {"subprocess.Popen", "os.system", "os.startfile"} or event.startswith(("socket.", "os.spawn", "os.exec")):
            raise PermissionError("Historical proof forbids network and child processes")
        if event == "open" and isinstance(args[0], (str, bytes)):
            path = Path(os.fsdecode(args[0])).resolve()
            if (path.name.startswith(".env") and path != (coordination / ".env").resolve()) or any(p.lower().startswith(".azure") for p in path.parts):
                raise PermissionError("Historical proof refuses credential/configuration files")
            if (isinstance(args[1], str) and any(c in args[1] for c in "wax+")) or (
                    isinstance(args[2], int) and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
                raise PermissionError("Historical proof is read-only")
        if event in {"os.remove", "os.rename", "os.mkdir", "os.rmdir", "os.chmod", "os.link", "os.symlink", "os.truncate"}:
            raise PermissionError("Historical proof refuses filesystem mutation")

    sys.addaudithook(audit)
    sys.meta_path.insert(0, SnapshotFinder())
    sys.path[:] = [p for p in sys.path if p and (not Path(p).resolve().is_relative_to(coordination)
                  or Path(p).resolve().is_relative_to(site))]
    from labs.hc4 import grader_project_probe as probe, rft_grader
    original = probe.verify(proof_folder)
    _require(original == reg and original["resource"] == contract["expected_resource"]
             and original["grader"] == contract["current_grader"] == rft_grader.grader_config()
             and original["grader_source_sha256"] == contract["current_grader_source_sha256"] == rft_grader.source_sha256(),
             "Original verifier did not reproduce the caller's configured grader")
    replay_path = _path(ROOT, REPLAY)
    spec = importlib.util.spec_from_file_location("fixed_hc4_historical_replay", replay_path)
    replay = importlib.util.module_from_spec(spec)
    _require(_sha(replay_path) == contract["runtime_sources"][REPLAY], "Fixed raw replay source changed")
    exec(compile(replay_path.read_bytes(), str(replay_path), "exec"), replay.__dict__)
    proof = replay.verify_primary_grader_proof(proof_folder, contract["expected_resource"])
    loaded = {}
    for name, module in sorted(sys.modules.items()):
        if name not in {"labs", "fsi_ft"} and not name.startswith(("labs.", "fsi_ft.")):
            continue
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if name == "fsi_ft.stats":
                _require(path == _path(ROOT, STATS) and _sha(path) == contract["runtime_sources"][STATS], "Stats module mismatch")
                loaded[name] = {"runtime_path": STATS, "sha256": _sha(path)}
            else:
                _require(path.is_relative_to(snapshot), "Historical module loaded from another root")
                relative = path.relative_to(snapshot).as_posix()
                _require(relative in SOURCE_PATHS and _sha(path) == saved["bindings"][relative], "Historical module hash mismatch")
                loaded[name] = {"relative_path": relative, "sha256": _sha(path)}
        else:
            paths = list(getattr(module, "__path__", []))
            _require(paths and all(Path(p).resolve().is_relative_to(snapshot) for p in paths), "Foreign namespace fallback")
            loaded[name] = {"namespace_paths": [Path(p).resolve().relative_to(snapshot).as_posix() for p in paths]}
    import socket
    refused = []
    for label, action in (("network", lambda: socket.socket()),
            ("subprocess", lambda: subprocess.run([sys.executable, "-V"])),
            ("write", lambda: (snapshot / "refused-write").open("wb"))):
        try:
            action()
        except PermissionError:
            refused.append(label)
    _require(refused == ["network", "subprocess", "write"], "Historical isolation refusal checks failed")
    _require(_preserved(coordination, contract["source_root"], contract["folder"], contract["preservation_sha256"])[2] == saved
             and _runtime_sources(ROOT) == contract["runtime_sources"], "Historical evidence changed during child replay")
    print(json.dumps({"status": "verified_historical_grader_child", "contract_sha256": _canonical(contract),
        "proof": proof, "loaded_modules": loaded, "refusal_checks": refused,
        "source_files": len(SOURCE_PATHS), "input_files": len(INPUT_PATHS)}, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    _require(sys.argv[1:] == ["--child"], "Only the fixed offline child entrypoint is supported")
    _child()
