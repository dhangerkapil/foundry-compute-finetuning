"""Hosted agent entry point for the MAI-3 code-repair agent (Responses protocol, optimizer-ready).

Structure adapted from the Microsoft Foundry sample
``samples/python/hosted-agents/bring-your-own/responses/optimization-customer-support``
(microsoft-foundry/foundry-samples at 07b287f, MIT licence; see NOTICE), as in
the Lab 3 hosted agents (labs/lab03_agents/hosted/main.py).

Why a hosted agent: a fine-tuned MAI-Code-1.1-Flash deployment refuses the
Responses API that prompt agents use, and accepts Chat Completions
(evidence/v2/hc6/optimizer-probe.md). This agent speaks the Responses protocol
to Microsoft Foundry and calls the model through Chat Completions, with the
same agent loop and ``run_tests`` tool as the harness (labs/mai03/agent_loop.py).

Configuration (environment, set in azure.yaml):
- ``AZURE_AI_MODEL_DEPLOYMENT_NAME``: the MAI deployment. An optimizer
  candidate's model replaces it through ``load_config()``.
- ``REASONING_EFFORT``: the frozen reasoning effort (``low``, as in serving.py).
- ``FOUNDRY_PROJECT_ENDPOINT`` or ``AZURE_AI_PROJECT_ENDPOINT``.

Each request is one task: its input text is the task's user message (or its
case id), looked up in the bundled optimizer split. The reply is the agent's
final answer, the changed files, exactly what the grader scores. Gate scores
come from the harness's unit-test scorer, never from this reply's judgement.

Every call uses ``DefaultAzureCredential``: the hosted agent's managed
identity in Foundry, a developer sign-in locally. No key is read.
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for path in (HERE, HERE / "labs" / "mai03", HERE / "labs" / "lab04" / "r2"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from azure.ai.agentserver.optimization import OptimizationConfig, load_config  # noqa: E402
from azure.ai.agentserver.responses import (  # noqa: E402
    CreateResponse, ResponseContext, ResponseEventStream, ResponsesAgentServerHost, ResponsesServerOptions)
from azure.ai.agentserver.responses.models import (  # noqa: E402
    ResponseUsage, ResponseUsageInputTokensDetails, ResponseUsageOutputTokensDetails)
from azure.ai.projects import AIProjectClient  # noqa: E402
from azure.identity import DefaultAzureCredential  # noqa: E402

import agent_loop as al  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mai03-repair-agent")

config = load_config() or OptimizationConfig(
    instructions=(HERE / ".agent_configs/baseline/instructions.md").read_text(encoding="utf-8"),
    model=os.environ.get("AZURE_AI_MODEL_DEPLOYMENT_NAME"), source="defaults")
MODEL = config.model or os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"]
INSTRUCTIONS = config.compose_instructions()
TOOL_DEFINITIONS = config.tool_definitions or json.loads(
    (HERE / ".agent_configs/baseline/tools.json").read_text(encoding="utf-8"))
EFFORT = os.environ.get("REASONING_EFFORT", "low")
ROWS = [json.loads(line) for line in (HERE / "data/optimizer.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()]
BY_TEXT = {row["messages"][-1]["content"].strip(): row for row in ROWS}
BY_ID = {row["id"]: row for row in ROWS}
logger.info("Config loaded (source=%s, model=%s, rows=%d)", config.source, MODEL, len(ROWS))

endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT") or os.environ.get("AZURE_AI_PROJECT_ENDPOINT")
if not endpoint:
    raise EnvironmentError("FOUNDRY_PROJECT_ENDPOINT or AZURE_AI_PROJECT_ENDPOINT must be set.")
openai_client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential()).get_openai_client()
chat = al.chat_caller(openai_client, MODEL, effort=EFFORT)


def call_model(messages, _tools):
    """Chat Completions on the MAI deployment, with the configuration's tool definitions."""
    return chat(messages, TOOL_DEFINITIONS)


def solve(text):
    """One episode on the task this text names. The instructions replace the frozen system prompt; the agent
    loop appends its fixed tool note, as in the harness."""
    row = BY_TEXT.get(text.strip()) or BY_ID.get(text.strip())
    if row is None:
        return "No task matches this input. Send a task's full user message or its case id.", {}
    task = dict(row, messages=[{"role": "system", "content": INSTRUCTIONS}] + row["messages"][1:])
    try:
        result = al.rollout(task, call_model)
    except al.RolloutError as exc:
        return "The agent could not finish this task: " + str(exc)[:300], exc.partial["usage"]
    logger.info("case=%s turns=%s tool_calls=%s finish=%s", row["id"], result["turns"], result["tool_calls"],
                result["finish_reason"])
    return result["final"], result["usage"]


# Each request is one whole task and the handler reads only its input text, so history is never used. The
# option must be at least 1: 0 stops the container at import ("must be > 0").
app = ResponsesAgentServerHost(options=ResponsesServerOptions(default_fetch_history_count=1))


@app.response_handler
async def handler(request: CreateResponse, context: ResponseContext, _cancellation_signal: asyncio.Event):
    text_in = await context.get_input_text() or ""
    text, used = await asyncio.get_running_loop().run_in_executor(None, lambda: solve(text_in))
    prompt, completion = int(used.get("prompt_tokens") or 0), int(used.get("completion_tokens") or 0)
    usage = ResponseUsage(input_tokens=prompt, output_tokens=completion, total_tokens=prompt + completion,
                          input_tokens_details=ResponseUsageInputTokensDetails(cached_tokens=0),
                          output_tokens_details=ResponseUsageOutputTokensDetails(reasoning_tokens=0))
    stream = ResponseEventStream(response_id=context.response_id, request=request)

    async def events():
        yield stream.emit_created()
        yield stream.emit_in_progress()
        message = stream.add_output_item_message()
        yield message.emit_added()
        content = message.add_text_content()
        yield content.emit_added()
        yield content.emit_delta(text)
        yield content.emit_text_done(text)
        yield content.emit_done()
        yield message.emit_done()
        yield stream.emit_completed(usage=usage)

    return events()


app.run()
