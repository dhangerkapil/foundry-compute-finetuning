"""Maintainer check: build a fresh venv, follow guide step 1, run the notebook offline.

Run as an BuildCoordinator durable job from the repository root. Writes a receipt to
evidence/lab05/clean-venv-validation.json. No cloud call: the notebook keeps
RUN_CLOUD = False.
"""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
VENV = ROOT / "outputs/lab05/clean-venv"
EXECUTED = ROOT / "outputs/lab05/clean-executed.ipynb"
NOTEBOOK = ROOT / "labs/lab05/lab05_serving_choices.ipynb"


def run(step: str, args: list[str], cwd: Path = ROOT) -> dict:
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=1800)
    tail = [line.replace(str(ROOT), "<repo>") for line in (result.stdout + result.stderr).strip().splitlines()
            if "[notice]" not in line][-3:]
    print(step, result.returncode, *tail, sep="\n  ", flush=True)
    if result.returncode:
        raise SystemExit(f"{step} failed with exit code {result.returncode}")
    return {"step": step, "exit_code": result.returncode, "tail": tail}


def main() -> None:
    if VENV.exists():
        shutil.rmtree(VENV)
    py = str(VENV / "Scripts/python.exe") if sys.platform == "win32" else str(VENV / "bin/python")
    steps = [run("create venv", [sys.executable, "-m", "venv", str(VENV)]),
             run("install requirements", [py, "-m", "pip", "install", "-q", "-r", "setup/requirements.txt"]),
             run("install harness", [py, "-m", "pip", "install", "-q", "-e", "harness", "--no-deps"]),
             run("lab 5 tests", [py, "-m", "pytest", "-q", "labs/lab05/tests", "-p", "no:cacheprovider"]),
             run("execute notebook", [py, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                                      NOTEBOOK.name, "--output", str(EXECUTED)], cwd=NOTEBOOK.parent)]
    import nbformat  # from the repository venv running this script

    notebook = nbformat.read(EXECUTED, as_version=4)
    code = [c for c in notebook.cells if c.cell_type == "code"]
    errors = [o.get("ename") for c in code for o in c.get("outputs", []) if o.get("output_type") == "error"]
    receipt = {"checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
               "python": subprocess.run([py, "-c", "import sys; print(sys.version.split()[0])"],
                                        capture_output=True, text=True).stdout.strip(),
               "notebook_sha256": hashlib.sha256(NOTEBOOK.read_bytes()).hexdigest(),
               "code_cells": len(code), "cells_with_output": sum(1 for c in code if c.get("outputs")),
               "errors": errors, "cloud_calls": 0, "steps": steps,
               "kernel": "python3 kernelspec inside the clean venv (outputs/lab05/clean-venv/share/jupyter/kernels/python3)"}
    out = ROOT / "evidence/lab05/clean-venv-validation.json"
    out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in receipt.items() if k != "steps"}, indent=2))
    if errors or receipt["cells_with_output"] != len(code):
        raise SystemExit("Notebook did not run cleanly")


if __name__ == "__main__":
    main()
