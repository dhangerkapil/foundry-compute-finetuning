"""The packaged folder runs on its own copies, and the committed baseline configuration is current."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from labs.lab03_agents import agent, package

ROOT = Path(__file__).resolve().parents[3]
# Runs the tool path from the packaged folder only and reports which files it used.
CHECK = r'''
import json, sys
from pathlib import Path
build = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(build), str(build / "harness")]
import fsi_ft
from labs.lab03_agents import tools
from labs.round3 import workflows
fam = tools.family(sys.argv[2], sys.argv[3])
case = json.loads(sys.argv[4])
result = tools.apply_rules(fam, {"raw": json.dumps(case["target"])}, {"raw": json.dumps(case["coding"])}, case["context"])
print(json.dumps({"ticket": result["ticket"], "paths": [tools.__file__, workflows.__file__, fsi_ft.__file__]}))
'''


def first(pack, subtask):
    base = ROOT / "data/packs" / pack / ("joint-3b/optimizer" if subtask == "settlement" else "hillclimb/optimizer")
    for line, mline in zip(base.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines(),
                           Path(str(base) + ".meta.jsonl").read_text(encoding="utf-8").splitlines()):
        record, meta = json.loads(line), json.loads(mline)
        if meta["subtask"] == subtask:
            return record["messages"][1]["content"], meta


@pytest.mark.parametrize("lab,pack,subtask", [("3A", "a-extract", "dispute"), ("3B", "a-extract", "settlement"),
                                              ("3D", "b-extract", "fnol"), ("3D", "b-extract", "submission")])
def test_packaged_folder_runs_from_its_own_copies(tmp_path, lab, pack, subtask):
    manifest = package.build(lab, tmp_path)
    folder = tmp_path / f"lab{lab.lower()}"
    assert not any(rel.startswith(".venv") or "site-packages" in rel for rel in manifest["files"])
    assert (folder / "main.py").is_file() and (folder / ".agent_configs/baseline/tools.json").is_file()
    # F907: every runtime file of the assembled folder is hashed, the manifest itself excepted.
    for rel in (".agent_configs/baseline/instructions.md", ".agent_configs/baseline/tools.json",
                ".agent_configs/baseline/metadata.yaml", "requirements.txt", "labs/__init__.py", "main.py"):
        assert rel in manifest["files"], rel
    assert "manifest.json" not in manifest["files"]
    assert set(manifest["files"]) == {p.relative_to(folder).as_posix() for p in folder.rglob("*")
                                      if p.is_file() and p.name != "manifest.json"}
    raw, meta = first(pack, subtask)
    linked = meta["meta"].get("linked_codes") or {}
    coding = ({"code": [linked["peril"]]} if subtask == "fnol" else {"code": linked["lob"]} if subtask == "submission"
              else meta["code_target"] if subtask == "settlement"
              else {"code": sorted(set(meta["meta"]["transaction_codes"])),
                    "transaction_codes": meta["meta"]["transaction_codes"]})
    context = {"raw_text": raw, **({"loss_years_reported": 5} if subtask == "submission" else {})}
    if subtask == "settlement":
        value = lambda name: meta["target"][name]["value"]  # noqa: E731
        context.update(expected_pset=value("place_of_settlement"), expected_counterparty_bic=value("counterparty_bic"),
                       expected_quantity=value("quantity"), market=meta["meta"]["market"])
    if subtask == "dispute":
        context.update(locale=meta["meta"]["locale"],
                       transaction_notice_dates=[meta["meta"]["notice"]["date"]] * len(coding["transaction_codes"]))
    case = json.dumps({"target": meta["target"], "coding": coding, "context": context})
    done = subprocess.run([sys.executable, "-I", "-c", CHECK, str(folder), lab, subtask, case], cwd=tmp_path,
                          capture_output=True, text=True, encoding="utf-8", check=True)
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert all(Path(p).resolve().is_relative_to(folder.resolve()) for p in out["paths"])
    from labs.lab03_agents import tools
    expected = tools.apply_rules(tools.family(lab, subtask), {"raw": json.dumps(meta["target"])},
                                 {"raw": json.dumps(coding)}, context)
    assert out["ticket"] == expected["ticket"]


@pytest.mark.parametrize("lab", ["3A", "3B", "3D"])
def test_committed_baseline_tools_json_matches_the_code(lab):
    committed = json.loads((ROOT / f"labs/lab03_agents/hosted/configs/{lab}/baseline/tools.json").read_text(encoding="utf-8"))
    assert committed == agent.baseline_tools_json()


def test_azure_yaml_names_one_hosted_agent_per_built_lab(tmp_path):
    import yaml
    for lab in ("3A", "3D"):
        package.build(lab, tmp_path)
    spec = yaml.safe_load(package.write_azure_yaml(tmp_path).read_text(encoding="utf-8"))
    assert set(spec["services"]) == {"ai-project", "fsi-lab03a-agent-91a", "fsi-lab03d-agent-91a"}
    for lab in ("3a", "3d"):
        service = spec["services"][f"fsi-lab0{lab}-agent-91a"]
        assert service["project"] == f"lab{lab}" and service["env"]["LAB"] == lab.upper()
        assert service["protocols"] == [{"protocol": "responses", "version": "2.0.0"}]
        assert "deployments" not in spec["services"]["ai-project"]


def test_every_hosted_dependency_is_pinned_exactly():
    assert all(line.count("==") == 1 and not set("<>~*,") & set(line) for line in package.DEPENDENCIES)
    assert any(line.startswith("jsonschema==") for line in package.DEPENDENCIES)
    assert any(line.startswith("PyYAML==") for line in package.DEPENDENCIES)


def test_agent_settings_file_matches_the_measured_request_options():
    # F1027: the guide loads these with azd env set --file; the agent parses both options as JSON at start.
    from labs.lab03_agents import serving
    text = (Path(package.__file__).parent / "hosted" / "agent-settings.env.example").read_text(encoding="utf-8")
    values = dict(line.split("=", 1) for line in text.splitlines() if line and not line.startswith("#"))
    assert json.loads(values["T91_EXTRACT_OPTIONS"].strip("'")) == serving.EXTRACT_OPTIONS
    assert json.loads(values["T91_CODE_OPTIONS"].strip("'")) == serving.CODE_OPTIONS
    assert values["USE_EXISTING_AI_PROJECT"] == values["ENABLE_HOSTED_AGENTS"] == "true"
    assert "${T91_EXTRACT_OPTIONS}" in package.AZURE_YAML_AGENT.format(lab="3a", LAB="3A")


def test_baseline_model_names_the_orchestrator_for_model_search(tmp_path):
    # F1048: model search failed at preparation until the baseline metadata named its model; replace, never add twice.
    import shutil
    shutil.copytree(Path(package.__file__).parent / "hosted" / "configs" / "3A" / "baseline", tmp_path / "baseline")
    for name in ("team-mini", "team-mini-2"):
        path = package.set_baseline_model(tmp_path, name)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines == ["instruction_file: instructions.md", "tool_file: tools.json", "model: team-mini-2"]
    committed = Path(package.__file__).parent / "hosted" / "configs" / "3A" / "baseline" / "metadata.yaml"
    assert "model:" not in committed.read_text(encoding="utf-8")
