"""Validate the Track B participant path in a fresh, isolated repository venv.

Run through an BuildCoordinator durable job. This copies only workshop source, round-1
data and saved evidence into outputs/t73-clean/<timestamp>/workspace. It never
copies credentials, modifies the shared .venv or calls a model. Dependency
installation can use the network. Every notebook kernel uses the fresh venv.
"""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOKS = {
    "3c": "labs/lab03c_complaints/lab03c.ipynb",
    "3d": "labs/lab03d_claims/lab03d.ipynb",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def protected_files(workspace: Path) -> dict[str, str]:
    """Bind sources and published evidence, excluding newly generated oracle runs."""
    result = {}
    for relative in ("setup", "harness", "labs", "docs", "data", "evidence/lab03c", "evidence/lab03d"):
        for path in sorted((workspace / relative).rglob("*")):
            parts = path.relative_to(workspace).parts
            if (not path.is_file() or path.suffix == ".pyc"
                    or any(part in {"__pycache__", ".pytest_cache", ".ipynb_checkpoints"}
                           or part.endswith(".egg-info") for part in parts)):
                continue
            if parts[:2] in {("evidence", "lab03c"), ("evidence", "lab03d")} and len(parts) > 2:
                if parts[2] in {"oracle", "notebook-oracle"}:
                    continue
            result[path.relative_to(workspace).as_posix()] = digest(path)
    return result


def copy_snapshot(workspace: Path) -> dict[str, str]:
    """Copy the current reviewable tree, including uncommitted T73 work."""
    ignored = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "*.egg-info",
                                     "round2", "sealed-v2", ".ipynb_checkpoints")
    trees = ["setup", "harness", "labs", "docs", "data/generators", "data/prompts", "data/schemas",
             "data/taxonomies", "data/workflow",
             *(f"data/packs/{name}" for name in ("a-extract", "a-code", "b-extract", "b-code")),
             *(f"evidence/lab03{letter}" for letter in "abcd"),
             "evidence/lab01/trackA", "evidence/lab01/trackB",
             "evidence/lab02/trackA", "evidence/lab02/trackB"]
    for relative in trees:
        source = ROOT / relative
        if source.is_dir():
            shutil.copytree(source, workspace / relative, ignore=ignored)
    for relative in ("evidence/lab00/prices.json", "evidence/CHECKS.md", "evidence/RESOURCES.md"):
        target = workspace / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
    paths = ["setup/requirements.txt", *NOTEBOOKS.values(),
             "docs/labs/lab03c.md", "docs/labs/lab03d.md", "docs/facilitator/lab03cd-notes.md",
             *(f"labs/lab03_trackb/{name}.py" for name in ("run", "report", "compose", "validate_t73")),
             *(f"evidence/lab03{lab}/{variant}/{name}.json"
               for lab in "cd" for variant in ("base", "tuned", "tuned-extract-only", "tuned-code-only")
               for name in ("manifest", "summary")),
             *(f"evidence/lab03{lab}/{variant}/call-receipts.json.gz"
               for lab in "cd" for variant in ("base", "tuned"))]
    hashes = {relative: digest(ROOT / relative) for relative in paths}
    if any(digest(workspace / relative) != expected for relative, expected in hashes.items()):
        raise RuntimeError("A source changed while the validation snapshot was copied")
    return hashes


def main() -> None:
    from labs.lab00.run_cloud import enabled
    enabled()
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    folder = ROOT / "outputs/t73-clean" / stamp
    workspace = folder / "workspace"
    workspace.mkdir(parents=True, exist_ok=False)
    source_hashes = copy_snapshot(workspace)
    # The participant path must work from the packaged evidence. Ignored raw
    # caches are deliberately absent; compose must use its validated archives.
    source_cache_present = (workspace / "outputs").exists()
    if source_cache_present or (workspace / ".env").exists():
        raise RuntimeError("Clean snapshot unexpectedly contains raw output caches or credentials")
    protected_before = protected_files(workspace)
    venv = workspace / ".venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    steps = []
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment["PYTHONNOUSERSITE"] = "1"
    environment["JUPYTER_PATH"] = str(venv / "share/jupyter")

    def run(name: str, command: list[str], *, timeout: int = 1800) -> None:
        enabled()
        result = subprocess.run(command, cwd=workspace, env=environment, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", timeout=timeout)
        log = folder / (name + ".txt")
        log.write_text(result.stdout + result.stderr, encoding="utf-8")
        tail = (result.stdout + result.stderr).strip().splitlines()[-3:]
        step = {"step": name, "exit_code": result.returncode,
                "log": log.relative_to(ROOT).as_posix(), "log_sha256": digest(log),
                "tail": [line.replace(str(workspace), "<clean-workspace>")
                              .replace(str(ROOT), "<repo>") for line in tail]}
        steps.append(step)
        print(json.dumps(step), flush=True)
        if result.returncode:
            raise RuntimeError(f"{name} failed; see {log.relative_to(ROOT)}")

    receipt = {"started_at": datetime.now(UTC).isoformat(), "status": "running",
               "workspace": workspace.relative_to(ROOT).as_posix(),
               "source_hashes": source_hashes, "steps": steps,
               "credentials_copied": False, "raw_output_caches_copied": False,
               "source_cache_present_at_start": source_cache_present, "model_calls": 0,
               "protected_source_and_evidence_files": len(protected_before),
               "protected_files_sha256": hashlib.sha256(json.dumps(protected_before, sort_keys=True).encode()).hexdigest(),
               "receipt_source": "Packaged evidence/*/{base,tuned}/call-receipts.json.gz; ignored outputs caches are absent at start",
               "scope": "Pinned fresh venv, both notebooks and the offline participant commands using packaged source/evidence; live facilitator recipe is not executed."}

    def assert_preserved(step: str) -> None:
        current = protected_files(workspace)
        changed = [path for path in sorted(protected_before.keys() | current.keys())
                   if protected_before.get(path) != current.get(path)]
        receipt.setdefault("preservation_checks", []).append({"after": step, "changed": changed,
                                                                "unchanged_files": len(protected_before) - len(changed)})
        if changed:
            raise RuntimeError(f"{step} changed packaged sources or published evidence: {', '.join(changed[:10])}")

    try:
        run("create-venv", [sys.executable, "-m", "venv", str(venv)])
        run("install-requirements", [str(python), "-m", "pip", "install", "-r", "setup/requirements.txt"])
        run("install-harness", [str(python), "-m", "pip", "install", "-e", "harness", "--no-deps"])
        run("install-kernel", [str(python), "-m", "ipykernel", "install", "--prefix", str(venv),
                               "--name", "t73-clean", "--display-name", "T73 clean venv"])
        run("runtime", [str(python), "-c", "import sys; print(sys.version); print(sys.prefix)"])
        run("tests", [str(python), "-m", "pytest", "labs/lab03c_complaints/tests",
                      "labs/lab03d_claims/tests", "labs/lab03_common/tests", "labs/lab03_trackb/tests",
                      "-q", "-p", "no:cacheprovider"])
        for lab, notebook in NOTEBOOKS.items():
            run(f"{lab}-oracle", [str(python), "-m", "labs.lab03_trackb.run", "score",
                                 "--lab", lab, "--run", "oracle", "--oracle"])
            run(f"{lab}-compose", [str(python), "-m", "labs.lab03_trackb.compose", "--lab", lab,
                                  "--base", "base", "--tuned", "tuned"])
            for variant in ("tuned", "tuned-extract-only", "tuned-code-only"):
                run(f"{lab}-compare-{variant}", [str(python), "-m", "labs.lab03_trackb.run", "compare",
                                                 "--lab", lab, "--before", "base", "--after", variant])
            # Participants read the curated published examples. Regenerating
            # them here would replace the report's examples and break its hash.
            (workspace / f"evidence/lab0{lab}/examples.md").read_text(encoding="utf-8")
            assert_preserved(f"{lab}-participant-compose-and-compare")
            if lab == "3d":
                run("3d-restore-base", [str(python), "-m", "labs.lab03_trackb.compose",
                                        "--lab", "3d", "--restore-run", "base"])
                restored = workspace / "outputs/lab03d/base"
                if not (restored / "provenance.json").is_file() or len(list(restored.glob("*/calls.jsonl"))) != 2:
                    raise RuntimeError("Offline restoration did not recreate the expected base receipt cache")
                receipt["offline_base_restore"] = {"run": "base", "lab": "3d", "call_cache_files": 2,
                                                   "live_score_invoked": False, "credentials_present": False}
                assert_preserved("3d-offline-base-restore")
            executed = folder / f"lab0{lab}-executed.ipynb"
            run(f"{lab}-notebook", [str(python), "-m", "jupyter", "nbconvert", "--to", "notebook",
                                   "--execute", notebook, "--ExecutePreprocessor.kernel_name=t73-clean",
                                   "--ExecutePreprocessor.timeout=600", "--output", str(executed)])
            value = json.loads(executed.read_text(encoding="utf-8"))
            code = [cell for cell in value["cells"] if cell["cell_type"] == "code"]
            if any(cell.get("execution_count") is None for cell in code):
                raise RuntimeError("A notebook code cell did not execute")
            if any(output.get("output_type") == "error" for cell in code for output in cell.get("outputs", [])):
                raise RuntimeError("A notebook contains an execution error")
            receipt.setdefault("notebooks", []).append({"path": notebook,
                "source_sha256": source_hashes[notebook], "executed_sha256": digest(executed),
                "cells": len(value["cells"]), "executed_code_cells": len(code), "errors": 0})
            assert_preserved(f"{lab}-notebook")
        receipt["packaged_sources_and_published_evidence_unchanged"] = True
        receipt["status"] = "passed"
    except Exception as exc:
        receipt["status"] = "failed"
        receipt["error"] = f"{type(exc).__name__}: {exc}".replace(str(ROOT), "<repo>")
        raise
    finally:
        receipt["completed_at"] = datetime.now(UTC).isoformat()
        receipt["source_changed_during_validation"] = [relative for relative, expected in source_hashes.items()
                                                     if not (ROOT / relative).is_file()
                                                     or digest(ROOT / relative) != expected]
        output = json.dumps(receipt, indent=2) + "\n"
        (folder / "receipt.json").write_text(output, encoding="utf-8")
        for lab in ("lab03c", "lab03d"):
            (ROOT / "evidence" / lab / "t73-clean-venv.json").write_text(output, encoding="utf-8")
        print(json.dumps({"status": receipt["status"], "receipt": (folder / "receipt.json").relative_to(ROOT).as_posix()}), flush=True)


if __name__ == "__main__":
    main()
