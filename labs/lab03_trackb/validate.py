"""Offline regression and notebook execution receipt for Track B."""
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[2]


def main():
    from labs.lab00.run_cloud import enabled
    enabled()
    command = [sys.executable, "-m", "pytest", "labs/lab03c_complaints/tests", "labs/lab03d_claims/tests",
               "labs/lab03_common/tests", "labs/lab03_trackb/tests", "-q"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=180)
    logs = ROOT / "outputs/lab03-validation"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / "pytest.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    print(result.stdout, flush=True)
    if result.returncode:
        raise RuntimeError("Track B regression tests failed; see outputs/lab03-validation/pytest.txt")
    notebooks = []
    for lab, folder in (("3c", "lab03c_complaints"), ("3d", "lab03d_claims")):
        path = ROOT / "labs" / folder / f"lab0{lab}.ipynb"
        notebook = nbformat.read(path, as_version=4)
        NotebookClient(notebook, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
        nbformat.write(notebook, logs / path.name)
        notebooks.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                          "cells": len(notebook.cells), "executed_code_cells": sum(c.cell_type == "code" for c in notebook.cells),
                          "errors": sum(o.output_type == "error" for c in notebook.cells if c.cell_type == "code" for o in c.outputs),
                          "paid_cells_enabled": False})
    receipt = {"at": datetime.now(UTC).isoformat(), "python": sys.version.split()[0],
               "pytest_summary": result.stdout.strip().splitlines()[-1], "pytest_exit_code": result.returncode,
               "pytest_stdout_sha256": hashlib.sha256(result.stdout.encode()).hexdigest(), "notebooks": notebooks,
               "source_hashes": {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
                                 for directory in ("lab03_trackb", "lab03c_complaints", "lab03d_claims")
                                 for p in sorted((ROOT / "labs" / directory).rglob("*.py"))}}
    for lab in ("lab03c", "lab03d"):
        (ROOT / "evidence" / lab / "validation.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"validated": notebooks, "tests": receipt["pytest_summary"]}), flush=True)


if __name__ == "__main__":
    main()
