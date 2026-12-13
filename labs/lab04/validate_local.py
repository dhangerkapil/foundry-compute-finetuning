"""Offline final lab validation and evidence rendering, run as a durable job."""
from pathlib import Path
from datetime import UTC, datetime
import hashlib
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from labs.lab00.run_cloud import enabled, save


def main():
    os.chdir(ROOT)
    enabled()
    import nbformat
    from nbclient import NotebookClient
    from fsi_ft.config import Settings
    from labs.lab04.evidence_pack import build_pack
    from labs.lab04.grader import evaluate, python_grader
    data = ROOT / "data/packs/mai-code-repair"
    evidence = ROOT / "evidence/lab04"
    local = ROOT / "outputs/lab04"
    local.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((data / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["sha256"].items():
        assert hashlib.sha256((data / name).read_bytes()).hexdigest() == expected, name
    records = [json.loads(line) for split in ("train", "validation", "test")
               for line in (data / (split + ".jsonl")).read_text(encoding="utf-8").splitlines()]
    assert len(records) == len({r["id"] for r in records}) == 70
    for row in records:
        assert evaluate(row["reference_code"], row)["pass_at_1"], row["id"]
        assert evaluate(row["buggy_code"], row)["reward"] == 0, row["id"]
    pack = build_pack(evidence, data / "test.jsonl")
    notebook_path = ROOT / "labs/lab04/lab04_mai_code_repair.ipynb"
    notebook = nbformat.read(notebook_path, as_version=4)
    assert any("CLOUD_ACTION = None" in c.source for c in notebook.cells)
    NotebookClient(notebook, timeout=180, kernel_name="python3",
                   resources={"metadata": {"path": str(ROOT)}}).execute()
    nbformat.write(notebook, local / "notebook-executed-final.ipynb")
    settings = Settings.load()
    forbidden = [settings.tenant_id, settings.subscription_id, settings.resource_group, settings.account_name,
                 settings.project_name, settings.project_endpoint, settings.openai_endpoint]
    paths = [*evidence.rglob("*"), *data.rglob("*"), * (ROOT / "labs/lab04").rglob("*"),
             ROOT / "an internal build note (not published)", ROOT / "docs/labs/lab04.md",
             ROOT / "docs/facilitator/lab04-notes.md"]
    scanned = 0
    for path in paths:
        if not path.is_file() or path.suffix not in {".md", ".json", ".jsonl", ".ipynb", ".py", ".html"}:
            continue
        text = path.read_text(encoding="utf-8")
        assert not any(value and value in text for value in forbidden), f"Private identifier in {path.relative_to(ROOT)}"
        if path.suffix == ".md":
            assert "\u2014" not in text, f"Style check: {path.relative_to(ROOT)}"
        scanned += 1
    result = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "status": "passed",
              "functions": 70, "reference_passed": 70, "zero_reward_bugs": 70,
              "notebook_cells": len(notebook.cells),
              "notebook_code_cells": sum(c.cell_type == "code" for c in notebook.cells),
              "notebook_sha256": hashlib.sha256(notebook_path.read_bytes()).hexdigest(),
              "data_manifest_sha256": hashlib.sha256((data / "manifest.json").read_bytes()).hexdigest(),
              "data_revision": manifest["version"],
              "expected_evaluation_contract": pack["expected_evaluation_contract"],
              "python_grader_source_sha256": hashlib.sha256(python_grader()["source"].encode()).hexdigest(),
              "privacy_files_scanned": scanned, "pack_status": pack["status"],
              "cloud_calls_from_notebook": 0}
    save(evidence / "local-validation.json", result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
