"""Offline checks of the MAI-3 hosted agent (hosted/main.py) and its package (hosted_package.py).

The hosted-agent SDKs are stubbed, so nothing reaches Azure and they need not be installed.
"""
import json
import runpy
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_loop as al  # noqa: E402
import hosted_package as hp  # noqa: E402
import serving as s  # noqa: E402


@pytest.fixture()
def built(tmp_path):
    hp.build(tmp_path)
    return tmp_path


def _stub_sdks(monkeypatch):
    class Config:
        def __init__(self, instructions, model, source):
            self.instructions, self.model, self.source, self.tool_definitions = instructions, model, source, None

        def compose_instructions(self):
            return self.instructions

    class Host:
        def __init__(self, options):
            pass

        def response_handler(self, handler):
            return handler

        def run(self):
            pass

    class Project:
        def __init__(self, **kwargs):
            pass

        def get_openai_client(self):
            return None

    stubs = {
        "azure.ai.agentserver": {},
        "azure.ai.agentserver.optimization": {"OptimizationConfig": Config, "load_config": lambda: None},
        "azure.ai.agentserver.responses": {"CreateResponse": object, "ResponseContext": object,
                                           "ResponseEventStream": object, "ResponsesAgentServerHost": Host,
                                           "ResponsesServerOptions": lambda **kwargs: None},
        "azure.ai.agentserver.responses.models": {"ResponseUsage": object, "ResponseUsageInputTokensDetails": object,
                                                  "ResponseUsageOutputTokensDetails": object},
        "azure.ai.projects": {"AIProjectClient": Project},
        "azure.identity": {"DefaultAzureCredential": lambda: None},
    }
    for name, attrs in stubs.items():
        module = types.ModuleType(name)
        module.__dict__.update(attrs)
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.setenv("FOUNDRY_PROJECT_ENDPOINT", "https://example.invalid")
    monkeypatch.setenv("AZURE_AI_MODEL_DEPLOYMENT_NAME", s.NAME)


def test_the_package_holds_only_the_optimizer_split_and_the_frozen_prompt(built):
    agent = built / "agent"
    assert (agent / "data" / "optimizer.jsonl").read_bytes() == hp.OPTIMIZER.read_bytes()
    assert sorted(p.name for p in (agent / "data").iterdir()) == ["optimizer.jsonl"]
    row = json.loads(hp.OPTIMIZER.read_text(encoding="utf-8").splitlines()[0])
    baseline = agent / ".agent_configs" / "baseline"
    assert (baseline / "instructions.md").read_text(encoding="utf-8") == row["messages"][0]["content"]
    assert json.loads((baseline / "tools.json").read_text(encoding="utf-8")) == al.TOOLS
    assert "model: " + s.NAME in (baseline / "metadata.yaml").read_text(encoding="utf-8")
    manifest = json.loads((agent / "manifest.json").read_text(encoding="utf-8"))
    assert set(manifest["files"]) == {p.relative_to(agent).as_posix() for p in agent.rglob("*")
                                      if p.is_file() and p.name != "manifest.json"}
    yaml = (built / "azure.yaml").read_text(encoding="utf-8")
    assert hp.NAME in yaml and "${T92_MAI_DEPLOYMENT}" in yaml and "REASONING_EFFORT: low" in yaml
    dataset = [json.loads(line) for line in (built / "optimizer-dataset.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [json.loads(line) for line in hp.OPTIMIZER.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert dataset == [{"query": r["messages"][-1]["content"], "case_id": r["id"]} for r in rows]


def test_the_package_refuses_a_folder_inside_the_repository():
    with pytest.raises(SystemExit):
        hp.main(["--out", str(hp.ROOT / "outputs" / "t92-hosted-build")])


def test_the_agent_runs_the_harness_loop_with_the_configured_instructions(built, monkeypatch):
    _stub_sdks(monkeypatch)
    agent = built / "agent"
    monkeypatch.syspath_prepend(str(agent))
    for name in ("agent_loop", "run_tests", "repo_grader"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    main = runpy.run_path(str(agent / "main.py"), run_name="hosted")
    seen = []

    def fake(messages, tools):
        seen.append((messages, tools))
        return {"content": "", "finish_reason": "stop", "tool_calls": [], "usage": {"prompt_tokens": 7,
                                                                                    "completion_tokens": 3}}
    main["solve"].__globals__["chat"] = fake
    row = main["ROWS"][0]
    text, usage = main["solve"](row["messages"][-1]["content"])
    assert usage == {"prompt_tokens": 7, "completion_tokens": 3}
    messages, tools = seen[0]
    assert messages[0]["role"] == "developer"
    assert messages[0]["content"] == row["messages"][0]["content"].rstrip() + "\n\n" + al.TOOL_NOTE
    assert messages[1:] == row["messages"][1:]
    assert [t["function"]["name"] for t in tools] == ["run_tests"]
    assert main["solve"](row["id"])[1] == usage
    assert main["solve"]("not a task")[0].startswith("No task matches")
