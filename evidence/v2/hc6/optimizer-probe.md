# MAI-3 decision D1: Agent Optimizer on a fine-tuned MAI deployment

Decision D1 of the MAI-3 build plan asked for one cheap
probe before the Agent Optimizer rung (R1): does Agent Optimizer accept an
agent whose model is the fine-tuned MAI-Code-1.1-Flash deployment? This page
records that probe, run on 15 December 2026 in the build project (East US 2).
It is an access check, not a quality result. The raw receipt is
[`optimizer-probe.json`](optimizer-probe.json), written by
[`labs/mai03/optimizer_probe.py`](../../../labs/mai03/optimizer_probe.py).

## Result in one paragraph

The optimizer accepted the job (HTTP 201) and completed its preparation step
with the fine-tuned MAI deployment as the agent's model, so it does not refuse
the model. The run then failed at the baseline: every evaluation call to the
agent returned `TARGET_INVOCATION_FAILED`, because the fine-tuned
MAI-Code-1.1-Flash deployment does not support the Responses API ("The
requested model 'MAI-Code-1.1-Flash-2026-09-15' ... is not supported with the
Responses API", HTTP 400). The same deployment answered the same question
through Chat Completions (HTTP 200). A prompt agent always calls its model
through the Responses API, so a prompt agent on this model cannot run. R1 is
therefore not skipped: it needs a hosted agent whose own code calls the model
through Chat Completions, which is how the MAI-3 agent loop already works.

## What ran

| Item | Value |
|---|---|
| Agent | `fsi-mai03-optagent-92a`, a prompt agent created through the project's agents API (version 1, instructions "You are a helpful customer support agent.") |
| Agent model | `fsi-mai03-agent-92a`, the T79 `main2` tuned MAI-Code-1.1-Flash (the deployable MAI package nearest the base, never the base), Global Standard, capacity 100 ([serving](serving.md)) |
| Optimization and evaluation model | `fsi-mai03-optmodel-92a`, gpt-5.4 `2026-03-05`, Global Standard, capacity 100. gpt-5.4 is on the optimizer's supported list ([optimizer overview, Models](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#models)) |
| Data | The three quick evaluation queries from Microsoft's optimizer sample, inline, as in the HC-1 access check ([HC-1 receipt](../hc1/agent-optimizer-hosted.json)) |
| Search | One candidate, instructions only, evaluator `builtin.task_completion` |
| Job | `opt_3de7ac864b4e429986f700deaacc638c`: accepted 16:47 UTC, failed 16:48:50 UTC after 79 seconds in `run_optimization` |

The plan's route was a hosted agent deployed with `azd deploy`, like HC-1.
On this machine on 15 December, `azd` could not sign in: its Azure CLI
credential exited with status 1 (`azd auth token` failed the same way), while
`az account get-access-token` for the same account and tenant worked. The
likely cause is load, not sign-in: a wrapper showed `azd` running
`az account get-access-token` and getting no result, and the same command
took 51 seconds on the loaded machine, longer than the Azure SDK for Go's
default 10-second limit for that call (UNVERIFIED for this `azd` build). The
optimizer also supports prompt agents ([optimizer overview, Supported agent
types](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#supported-agent-types)),
so the probe asked the same question of a prompt agent. The overview says
prompt-agent runs start in the portal wizard. The project's
`agent_optimization_jobs` API accepted one anyway.

## What the service reported

1. `create_optimization_job` and `prepare_for_optimization` completed. The
   job's warning: "Ignored optimization_config key(s) [system_prompt, model]
   for prompt agent ...: the agent's origin definition is authoritative for
   instructions, model, and tools."
2. `run_optimization` failed. The baseline candidate ended with
   `candidate_evaluation_failed`. Its two evaluation runs each had 3 of 3 items
   `errored`, every one with `TARGET_INVOCATION_FAILED` and the HTTP 400
   Responses API message above.
3. Direct calls with the first query (the `diagnose` step) confirmed the cause:

| Call | HTTP | Outcome |
|---|---|---|
| The prompt agent through its Responses endpoint | 400 | The same "not supported with the Responses API" message |
| The model deployment through the Responses API | 400 | The same message |
| The model deployment through Chat Completions | 200 | An answer |

The error text names a deployment called `gpt-5`, not ours. That looks like a
service-side label and does not change the result.

## What it means for R1

- Agent Optimizer does not refuse the fine-tuned MAI model, so decision D1's
  "skip R1 if refused" branch does not apply.
- A prompt agent on this model cannot run, because its runtime uses the
  Responses API. This also rules out prompt-agent tool-description
  optimization on this model.
- A hosted agent can work: the optimizer calls the agent through the
  Responses protocol, and the agent's own code can call the MAI deployment
  through Chat Completions, as `labs/mai03/agent_loop.py` does. That is the
  R1 route. It needs `azd` sign-in working on the build machine first. Until
  a hosted agent completes a baseline evaluation, whether the optimizer
  completes a full run on this model stays UNVERIFIED.

## Cost and clean-up

Both deployments and the agent were created for this probe and deleted after
it. Rows are in [RESOURCES.md](../../RESOURCES.md) and the estimate line in
[SPEND.md](../../SPEND.md). The model work was small: six agent calls that
were refused with HTTP 400 before any answer, three direct calls, and the
optimizer's own preparation. The job reported no token usage
(`result.token_usage` is empty). Most of the estimate is hosting time.

## Sources

- [Agent optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Quickstart: optimize a hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)
- [Microsoft's optimizer sample, pinned](https://github.com/microsoft-foundry/foundry-samples/tree/07b287f02fa88adeaba4ef81d01dddb8f600060d/samples/python/hosted-agents/bring-your-own/responses/optimization-customer-support)
- [HC-1 hosted-agent access check](../hc1/agent-optimizer-hosted.json)
- [MAI-3 serving](serving.md)
