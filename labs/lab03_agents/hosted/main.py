"""Hosted agent entry point for one Lab 3 workflow (Responses protocol, optimizer-ready).

Structure adapted from the Microsoft Foundry sample
``samples/python/hosted-agents/bring-your-own/responses/optimization-customer-support``
(microsoft-foundry/foundry-samples at 07b287f, MIT licence; see NOTICE).

Configuration (environment, set in azure.yaml):
- ``LAB``: 3A, 3B, 3C or 3D. One agent per lab.
- ``AZURE_AI_MODEL_DEPLOYMENT_NAME``: the orchestrator's GPT-5-family deployment.
  An optimizer candidate's model replaces it through ``load_config()``.
- ``SPECIALIST_EXTRACT_DEPLOYMENT``, ``SPECIALIST_CODE_DEPLOYMENT``: the
  specialist deployments (base gpt-oss-120b for R0 and R1; adapters for R2).
- ``SPECIALIST_EXTRACT_OPTIONS``, ``SPECIALIST_CODE_OPTIONS``: frozen request
  options as JSON, for example ``{"max_completion_tokens": 4096}``.
- ``FOUNDRY_PROJECT_ENDPOINT`` or ``AZURE_AI_PROJECT_ENDPOINT``.

Every call uses ``DefaultAzureCredential``: the hosted agent's managed
identity in Foundry, a developer sign-in locally. No key is read.

UNVERIFIED until the first deployment smoke test: passing reasoning items
back with ``store=False`` and ``include=["reasoning.encrypted_content"]``.
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for path in (HERE, HERE / "harness"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from azure.ai.agentserver.optimization import OptimizationConfig, load_config  # noqa: E402
from azure.ai.agentserver.responses import (  # noqa: E402
    CreateResponse, ResponseContext, ResponseEventStream, ResponsesAgentServerHost, ResponsesServerOptions)
from azure.ai.agentserver.responses.models import (  # noqa: E402
    ResponseUsage, ResponseUsageInputTokensDetails, ResponseUsageOutputTokensDetails)
from azure.ai.projects import AIProjectClient  # noqa: E402
from azure.identity import DefaultAzureCredential  # noqa: E402

from labs.lab03_agents import agent, tools  # noqa: E402
from labs.lab03_agents.hosted import caseio  # noqa: E402

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("lab03-workflow-agent")

LAB = os.environ["LAB"]
config = load_config() or OptimizationConfig(
    instructions=(HERE / ".agent_configs/baseline/instructions.md").read_text(encoding="utf-8"),
    model=os.environ.get("AZURE_AI_MODEL_DEPLOYMENT_NAME"), source="defaults")
MODEL = config.model or os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"]
INSTRUCTIONS = config.compose_instructions()
TOOL_DEFINITIONS = config.tool_definitions or json.loads(
    (HERE / ".agent_configs/baseline/tools.json").read_text(encoding="utf-8"))
EXTRACT = os.environ["SPECIALIST_EXTRACT_DEPLOYMENT"]
CODE = os.environ["SPECIALIST_CODE_DEPLOYMENT"]
EXTRACT_OPTIONS = json.loads(os.environ["SPECIALIST_EXTRACT_OPTIONS"])
CODE_OPTIONS = json.loads(os.environ["SPECIALIST_CODE_OPTIONS"])
logger.info("Config loaded (source=%s, model=%s, lab=%s)", config.source, MODEL, LAB)

endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT") or os.environ.get("AZURE_AI_PROJECT_ENDPOINT")
if not endpoint:
    raise EnvironmentError("FOUNDRY_PROJECT_ENDPOINT or AZURE_AI_PROJECT_ENDPOINT must be set.")
openai_client = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential()).get_openai_client()


def respond(instructions, items, tool_list):
    """The orchestrator's turn: Responses API on the GPT-5-family deployment."""
    response = openai_client.responses.create(model=MODEL, instructions=instructions, input=items, tools=tool_list,
                                              store=False, include=["reasoning.encrypted_content"])
    dumped = response.model_dump(exclude_none=True)
    return {"output": dumped.get("output", []), "usage": dumped.get("usage") or {}}


def specialist(deployment):
    """Chat Completions on one specialist deployment; the reply keeps its usage for cost evidence."""
    def call(messages, options):
        reply = openai_client.chat.completions.create(model=deployment, messages=messages, **options)
        usage = reply.usage.model_dump(exclude_none=True) if reply.usage else {}
        return {"content": reply.choices[0].message.content or "", "usage": usage, "deployment": deployment}
    return call


EXTRACT_PROMPTS = {tools.read_prompt(extract) for extract, _ in tools.FAMILIES[LAB].values()}


def route(messages, options):
    """Extraction and coding requests go to their own specialist deployments, by frozen system prompt."""
    return specialist(EXTRACT if messages[0]["content"] in EXTRACT_PROMPTS else CODE)(messages, options)


# Each request is one whole case and the handler reads only its input text, so history is never used. The
# option must be at least 1: 0 stopped the first deployed container at import ("must be > 0").
app = ResponsesAgentServerHost(options=ResponsesServerOptions(default_fetch_history_count=1))


@app.response_handler
async def handler(request: CreateResponse, context: ResponseContext, _cancellation_signal: asyncio.Event):
    case = caseio.parse_case(await context.get_input_text() or "", LAB)
    result = await asyncio.get_running_loop().run_in_executor(None, lambda: agent.run_case(
        case, instructions=INSTRUCTIONS, tool_definitions=TOOL_DEFINITIONS, respond=respond, call=route,
        extract_options=EXTRACT_OPTIONS, code_options=CODE_OPTIONS))
    text = caseio.render(result)
    tokens = caseio.total_usage(result)
    usage = ResponseUsage(input_tokens=tokens["input_tokens"], output_tokens=tokens["output_tokens"],
                          total_tokens=tokens["total_tokens"],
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
