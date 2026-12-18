"""Assemble the deployable folder for one Lab 3 hosted agent.

Run from the repository root:
    python -m labs.lab03_agents.package --lab 3A --out outputs/t91/hosted-build

The agent imports repository code (the round-3 workflow adapters, the Lab 3
rules and the harness hashing helpers) and reads frozen data (schemas,
prompts, taxonomies, the appetite guideline). The exact file closure is
measured, not listed by hand: a child process with an audit hook imports the
agent and runs every family of the lab once with gold answers from the HC-3
optimizer split, and records every repository file it imports or opens.
The folder then holds those files at the same relative paths, ``main.py``,
``.agent_configs/baseline`` for the lab, ``requirements.txt`` and a
``manifest.json`` with the SHA-256 of every file. Gold rows are read only in
the child process to exercise the code; no row is copied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
HOSTED = Path(__file__).resolve().parent / "hosted"
# 3B exercises its joint rows (D2): packet, extraction target and linked code from one draw.
# 3C runs once per jurisdiction, because each jurisdiction has its own coder schema and prompt.
EXERCISE = {"3A": [("a-extract", "dispute")], "3B": [("a-extract", "settlement")],
            "3C": [("b-extract", "complaint", "US"), ("b-extract", "complaint", "UK")],
            "3D": [("b-extract", "fnol"), ("b-extract", "submission")]}
# Exact pins, so every rung's remote build installs the same set (F932). They are the newest releases that the
# R0 build's earlier ranges allowed when it ran on 15 December 2026 (PyPI upload times checked; inferred, since
# the remote build log was not kept), so a rung comparison carries no dependency change.
DEPENDENCIES = [
    "azure-ai-agentserver-optimization==1.0.0b1",
    "azure-ai-agentserver-responses==2.1.0",
    "azure-ai-projects==2.0.1",
    "azure-identity==1.27.1",
    "httpx==0.29.0",
    "openai==2.54.0",
    "jsonschema==4.26.0",
    "PyYAML==6.0.5",
]
# Runs in a child process so the audit hook sees a fresh interpreter.
PROBE = r'''
import json, os, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); lab = sys.argv[2]; exercise = json.loads(sys.argv[3])
seen = set()
def hook(event, args):
    if event == "open" and args and isinstance(args[0], (str, os.PathLike)):
        seen.add(os.fspath(args[0]))
sys.addaudithook(hook)
sys.path[:0] = [str(root), str(root / "harness")]
from labs.lab03_agents import agent, tools
from labs.lab03_agents.hosted import caseio
for pack, subtask, *where in exercise:
    jurisdiction = where[0] if where else None
    fam = tools.family(lab, subtask, jurisdiction)
    base = root / "data/packs" / pack / ("joint-3b/optimizer" if lab == "3B" else "hillclimb/optimizer")
    rows = base.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()
    metas = Path(str(base) + ".meta.jsonl").read_text(encoding="utf-8").splitlines()
    row, meta = next((json.loads(r), json.loads(m)) for r, m in zip(rows, metas) if json.loads(m)["subtask"] == subtask
                     and (jurisdiction is None or json.loads(m)["meta"]["locale"] == jurisdiction))
    raw = row["messages"][1]["content"]
    linked = meta["meta"].get("linked_codes") or {}
    coding = ({"code": [linked["peril"]]} if subtask == "fnol" else {"code": linked["lob"]} if subtask == "submission"
              else meta["code_target"] if subtask == "settlement"
              else {"code": [{"US": "CFPB-CC-001", "UK": "FCA-ATM-01"}[jurisdiction]]} if subtask == "complaint"
              else {"code": sorted(set(meta["meta"]["transaction_codes"])), "transaction_codes": meta["meta"]["transaction_codes"]})
    context = {"raw_text": raw}
    if subtask == "settlement":
        # Any well-formed booking record exercises the code path; the probe only records which files open.
        value = lambda name: meta["target"][name]["value"]
        context.update(expected_pset=value("place_of_settlement"), expected_counterparty_bic=value("counterparty_bic"),
                       expected_quantity=value("quantity"), market=meta["meta"]["market"])
    if subtask == "dispute":
        context.update(locale=meta["meta"]["locale"],
                       transaction_notice_dates=[meta["meta"]["notice"]["date"]] * len(meta["meta"]["transaction_codes"]))
    if subtask == "submission":
        context["loss_years_reported"] = 5
    if subtask == "complaint":
        context.update(jurisdiction=jurisdiction, received_date=meta["target"]["contacts"][0]["date"], prior_flags=[])
    call = lambda messages, options: json.dumps(meta["target"] if messages[0]["content"] == fam["extract_prompt"] else coding)
    turns = iter([[("extract_fields", {})], [("assign_code", {})], [("apply_rules", {})]])
    def respond(instructions, items, tool_list):
        calls = next(turns, [])
        return {"output": [{"type": "function_call", "name": n, "arguments": json.dumps(a), "call_id": n} for n, a in calls]
                or [{"type": "message"}], "usage": {}}
    case = {"case_id": meta["id"], "lab": lab, "subtask": subtask, "context": context}
    caseio.render(agent.run_case(case, instructions="", tool_definitions=None, respond=respond, call=call,
                                 extract_options={"max_completion_tokens": 1}, code_options={"max_completion_tokens": 1}))
modules = {Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, "__file__", None)}
opened = {Path(p).resolve() for p in seen}
local = sorted(str(p.relative_to(root)).replace("\\", "/") for p in (opened | modules)
               if p.is_relative_to(root) and p.is_file() and "data/packs" not in str(p.relative_to(root)).replace("\\", "/")
               and "__pycache__" not in p.parts and "site-packages" not in p.parts
               and not p.relative_to(root).parts[0].startswith(".venv"))
third = sorted({m.split(".")[0] for m, mod in sys.modules.items() if getattr(mod, "__file__", None)
                and "site-packages" in mod.__file__})
print(json.dumps({"files": local, "third_party": third}))
'''


def closure(lab: str) -> dict:
    """The repository files and third-party packages the agent actually uses."""
    if not EXERCISE.get(lab):
        raise ValueError(f"Lab {lab} has no non-sealed rows with linked codes to exercise yet")
    done = subprocess.run([sys.executable, "-I", "-c", PROBE, str(ROOT), lab, json.dumps(EXERCISE[lab])],
                          capture_output=True, text=True, encoding="utf-8", check=True, cwd=ROOT)
    return json.loads(done.stdout.strip().splitlines()[-1])


def set_baseline_model(configs: Path, deployment: str) -> Path:
    """Name the orchestrator deployment in the baseline ``metadata.yaml`` (``model: <deployment>``).

    Agent Optimizer model search (``--target-model``) failed at preparation until the baseline named its current
    model (R1-optimizer-route.json, F1048). The deployed agent still reads its model from
    AZURE_AI_MODEL_DEPLOYMENT_NAME, so this line only tells the optimizer what the baseline runs on."""
    path = configs / "baseline" / "metadata.yaml"
    kept = [line for line in path.read_text(encoding="utf-8").splitlines() if not line.startswith("model:")]
    path.write_text("".join(line + "\n" for line in [*kept, f"model: {deployment}"]), encoding="utf-8", newline="\n")
    return path


def build(lab: str, out: Path, *, baseline_model: str | None = None) -> dict:
    """Write the deployable folder for one lab and return its manifest. ``baseline_model`` names the
    orchestrator deployment in the baseline metadata, which the optimizer's model search needs."""
    target = out / f"lab{lab.lower()}"
    if target.exists():
        shutil.rmtree(target)
    found = closure(lab)
    for rel in found["files"]:
        if rel.startswith("labs/lab03_agents/hosted/main.py"):
            continue
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, destination)
    shutil.copyfile(HOSTED / "main.py", target / "main.py")
    shutil.copytree(HOSTED / "configs" / lab / "baseline", target / ".agent_configs" / "baseline")
    if baseline_model:
        set_baseline_model(target / ".agent_configs", baseline_model)
    for package in ("labs", "labs/lab03_agents", "labs/lab03_agents/hosted"):
        init = target / package / "__init__.py"
        init.parent.mkdir(parents=True, exist_ok=True)
        init.touch()
    # requirements.txt, not pyproject.toml: the code-deploy remote build (Oryx) reads a pyproject.toml without a
    # uv.lock as a Poetry project, and the first 3A deploy failed with "[tool.poetry] section not found".
    (target / "requirements.txt").write_text("".join(d + "\n" for d in DEPENDENCIES),
                                             encoding="utf-8", newline="\n")
    # Hash every runtime file after assembly: copied code and data, main.py, the agent
    # configuration, requirements.txt and the package initializers. Only the manifest is left out.
    files = {path.relative_to(target).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
             for path in sorted(target.rglob("*")) if path.is_file() and path.name != "manifest.json"}
    manifest = {"lab": lab, "files": files, "closure": found["files"], "third_party_imported": found["third_party"],
                "note": "Closure measured by importing the agent and running each family once offline; "
                        "files hashes every runtime file of the assembled folder"}
    (target / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
    return manifest


AZURE_YAML_HEAD = """# Generated by labs/lab03_agents/package.py. Layout follows the Microsoft Foundry
# sample optimization-customer-support (foundry-samples 07b287f). Model
# deployments are created by the workshop harness (tags, delete-by guards and
# ledger rows), not by azd, so this file declares no model deployments.
# UNVERIFIED until the first deployment: azd accepting the project service
# without a deployments list.
requiredVersions:
  azd: '>=1.27.1'
  extensions:
    azure.ai.agents: '>=1.0.0-beta.9'
name: fsi-lab03-agents
services:
  ai-project:
    host: azure.ai.project
"""
AZURE_YAML_AGENT = """  fsi-lab0{lab}-agent-91a:
    host: azure.ai.agent
    project: lab{lab}
    language: python
    codeConfiguration:
      runtime: python_3_13
      entryPoint: main.py
    uses:
      - ai-project
    kind: hosted
    name: fsi-lab0{lab}-agent-91a
    displayName: Lab {LAB} workflow agent
    protocols:
      - protocol: responses
        version: 2.0.0
    env:
      PYTHONNOUSERSITE: "1"
      LAB: {LAB}
      OPTIMIZATION_LOCAL_DIR: .agent_configs
      AZURE_AI_MODEL_DEPLOYMENT_NAME: ${{T91_ORCHESTRATOR_DEPLOYMENT}}
      SPECIALIST_EXTRACT_DEPLOYMENT: ${{T91_EXTRACT_DEPLOYMENT}}
      SPECIALIST_CODE_DEPLOYMENT: ${{T91_CODE_DEPLOYMENT}}
      SPECIALIST_EXTRACT_OPTIONS: ${{T91_EXTRACT_OPTIONS}}
      SPECIALIST_CODE_OPTIONS: ${{T91_CODE_OPTIONS}}
    container:
      resources:
        cpu: '1'
        memory: 2Gi
"""


def write_azure_yaml(out: Path) -> Path:
    """azure.yaml for every lab folder already built under ``out``."""
    labs = sorted(p.name[3:].upper() for p in out.glob("lab3?") if (p / "manifest.json").is_file())
    text = AZURE_YAML_HEAD + "".join(AZURE_YAML_AGENT.format(lab=lab.lower(), LAB=lab) for lab in labs)
    text += "infra:\n  provider: microsoft.foundry\n"
    path = out / "azure.yaml"
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lab", required=True, choices=sorted(EXERCISE))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline-model", metavar="ORCHESTRATOR_DEPLOYMENT",
                        help="name this deployment as the baseline model (model: line), which Agent Optimizer model "
                             "search needs")
    args = parser.parse_args()
    manifest = build(args.lab, args.out, baseline_model=args.baseline_model)
    write_azure_yaml(args.out)
    print(json.dumps({"lab": manifest["lab"], "files": len(manifest["files"]),
                      "third_party_imported": manifest["third_party_imported"]}, indent=1))


if __name__ == "__main__":
    main()
