# Platform status: verified on

What this workshop checked live, when, and what it found. Microsoft Foundry changes quickly, and previews, quotas and catalog entries differ by subscription and region. Read every row as "true in the build project in East US 2 on that date", not as a promise for your subscription. Run the [readiness checks](../setup/README.md) in your own project before a delivery.

**Status values**

- **VERIFIED:** checked live and matches the public documentation or the workshop's plan.
- **CHANGED:** checked live and differs from what the documentation, a community report or an earlier check said. The row gives the fact to build on.
- **NOT AVAILABLE:** not offered to the build subscription, or not supported for that model.
- **UNVERIFIED:** a sign of it was seen (a price meter, for example), but it was not tested.
- **MEASURED:** a number from one build run. Treat it as a planning figure, not a benchmark.

## Managed Compute and LoRA adapters

| Verified on | Fact | Status | Source |
|---|---|---|---|
| 14 Dec 2026 | The gpt-oss-120b LoRA template `openai--gpt-oss-120b--lora-64k-nvidia-2xh100` deploys on two H100 80 GB GPUs with a 65,536-token context | VERIFIED | [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute); [templates](../evidence/v2/hc1/templates.json) |
| 14 Dec 2026 | LoRA templates also exist for Qwen3.8-27B and Qwen3.6-35B-A3B (262,144 tokens) and Muse-Glimmer-30B (131,072 tokens), each on two H100 GPUs | VERIFIED | [templates](../evidence/v2/hc1/templates.json) |
| 14 Dec 2026 | A gpt-oss-120b LoRA target took about 23 minutes to provision | MEASURED | [Deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed) ("over 20 minutes" for larger models); [run record](../evidence/v2/hc1/run.json) |
| 14 Dec 2026 | Calling the target's deployment name through Chat Completions gives the untuned base; calling an adapter deployment's name gives that adapter | VERIFIED | [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute); [run record](../evidence/v2/hc1/run.json) |
| 14 Dec 2026 | An adapter deployment was ready in about 1.5 minutes by SDK and 2.5 minutes by the Azure CLI `adapter-deployment` command | MEASURED | [Azure CLI reference](https://learn.microsoft.com/cli/azure/cognitiveservices/account/adapter-deployment); [run record](../evidence/v2/hc1/run.json) |
| 14 Dec 2026 | The target must be pinned to the adapters' exact base model version, with automatic upgrade off | VERIFIED | [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute); [registry](../evidence/v2/hc1/registry.json) |
| 14 Dec 2026 | Delete the adapters first, then the target, and confirm each is gone | VERIFIED | [run record, cleanup](../evidence/v2/hc1/run.json) |
| 14 Dec 2026 | Tags sent with the SDK request for a Managed Compute target were not kept, and adapter deployments have no tags. Record ownership and delete-by times elsewhere | CHANGED | [create record](../evidence/v2/hc1/create.json) |
| 14 Dec 2026 | On one two-H100 target, an adapter generated about 17% fewer tokens per second than the base at the median (115.1 against 138.8, 20 calls each) | MEASURED | [run record, speed](../evidence/v2/hc1/run.json) |
| 14 Dec 2026 | Managed Compute quota is counted in GPUs per accelerator type and scope. The build subscription had Global GPUs and no US Data Zone GPUs | VERIFIED | [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview); [quota](../evidence/v2/hc1/quota.json) |
| 14 Dec 2026 | List prices in East US 2: H100 80 GB USD 7.91 per GPU-hour Global and USD 8.701 Data Zone; A100 80 GB USD 3.95 and 4.345 | VERIFIED | [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices); [price snapshot](../evidence/v2/hc1/prices.json) |
| 14 Dec 2026 | Managed Compute has no built-in content filter; the harness calls Azure AI Content Safety | VERIFIED | [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview) |
| 14 Dec 2026 | Importing a LoRA adapter trained outside Foundry as an adapter deployment: adapters must be Foundry fine-tuning outputs | NOT AVAILABLE | [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview) ("You can't yet import your own adapters") |
| 16 Dec 2026 | Bring your own full-weight SafeTensors checkpoint, fine-tuned from a compatible catalog model (vLLM or SGLang templates, same architecture and tokenizer); an adapter trained elsewhere is merged into full weights first. Documented as public preview; the build did not register or deploy its own weights | UNVERIFIED | [Managed Compute overview, bring your own weights](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#bring-your-own-weights-preview); [Bring your own weights to Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/custom-weights-managed-compute); [Deploy your own model weights](https://learn.microsoft.com/azure/foundry/how-to/deploy-custom-weights-managed-compute) |

## Serverless deployments

| Verified on | Fact | Status | Source |
|---|---|---|---|
| 10 Dec 2026 | Untuned gpt-oss-20b could not be deployed serverless in the build subscription, so its baseline runs on Managed Compute | CHANGED | [Lab 0 base route check](../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026) |
| 14 Dec 2026 | Untuned gpt-oss-120b deployed on serverless Global Standard (capacity 1 gave 1 request and 1,000 tokens per minute) and answered a call | CHANGED | [serverless check](../evidence/v2/hc1/serverless-gpt-oss-120b.json) |

## Fine-tuning jobs

| Verified on | Fact | Status | Source |
|---|---|---|---|
| 14 Dec 2026 | RFT with tools and a `string_check` grader was accepted for MAI-Code-1.1-Flash (Developer tier) and for gpt-oss-120b (Global, through the project endpoint only). The jobs were cancelled before training | VERIFIED | [MAI job record](../evidence/v2/hc1/agentic-rft.json); [gpt-oss-120b project route](../evidence/v2/hc1/agentic-rft-gpt-oss-120b-project.json) |
| 14 Dec 2026 | An endpoint grader was refused: gated for MAI-Code-1.1-Flash in this region and subscription, and not a supported grader type for gpt-oss-120b | NOT AVAILABLE | [MAI job record](../evidence/v2/hc1/agentic-rft.json); [gpt-oss-120b job record](../evidence/v2/hc1/agentic-rft-gpt-oss-120b.json) |
| 14 Dec 2026 | Fine-tuning jobs submitted by API registered their LoRA models without a portal-submitted job first (a community report said one was needed) | CHANGED | [jobs](../evidence/v2/hc1/jobs.json); [registry](../evidence/v2/hc1/registry.json) |
| 14 Dec 2026 | Data Zone training price meters exist for the preview open-weight models; whether a Data Zone training job is accepted was not tested | UNVERIFIED | [training price snapshot](../evidence/v2/hc1/training_prices.json); [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) |

## Agents and Agent Optimizer

| Verified on | Fact | Status | Source |
|---|---|---|---|
| 14 Dec 2026 | Agent Optimizer ran a one-candidate job on a hosted agent in East US 2 and succeeded in about 10 minutes. This was an access check, not a quality result | VERIFIED | [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview); [job record](../evidence/v2/hc1/agent-optimizer-hosted.json) |
| 14 Dec 2026 | Agent Optimizer cannot optimize agents whose model is a connected model, which includes Managed Compute | VERIFIED (documented) | [Connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models) |
| 15 Dec 2026 | Agent Optimizer accepted a job whose agent model was a fine-tuned MAI-Code-1.1-Flash deployment, but the baseline failed: that deployment does not support the Responses API, while Chat Completions works. Use a hosted agent that calls the model through Chat Completions | CHANGED | [optimizer probe](../evidence/v2/hc6/optimizer-probe.md) |
| 16 Dec 2026 | Agent Optimizer (`azd ai agent optimize`, azd 1.40.1) completed three candidates on each of the four Lab 3 hosted agents, which are code-deployed. The route that worked used the `builtin.task_completion` evaluator and a registered dataset; a local dataset file sent only the query column. The per-row `builtin.task_level_rubric` evaluator failed at the baseline evaluation, and the service gave no cause | VERIFIED | [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview); [route receipt](../evidence/v2/hc5/R1-optimizer-route.json) |

## MAI models

| Verified on | Fact | Status | Source |
|---|---|---|---|
| 14 Dec 2026 | MAI-Code-1.1-Flash (version 2026-09-15) is in preview with fine-tuning on Global Standard and Developer. The catalog lists inference retirement on 9 February 2027 and fine-tuning retirement on 9 December 2027 | CHANGED | [catalog snapshot](../evidence/v2/hc1/catalog.json); [fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models) |
| 17 Nov 2026 | GitHub Copilot announced it is dropping MAI-Code-1.1-Flash in December 2026. This is a GitHub Copilot change, not a Microsoft Foundry retirement | VERIFIED (public notice) | [GitHub changelog](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/) |
| 14 Dec 2026 | MAI-Code-2-Flash was not in the East US 2 catalog of either build subscription | NOT AVAILABLE | [MAI catalog snapshot](../evidence/v2/hc1/mai-catalog.json); [announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/) |
| 16 Dec 2026 | MAI-Code-2-Flash (version 2026-11-17, preview, Global Standard only) is listed in the East US 2 catalog, and a test deployment answered one Chat Completions request before it was deleted. The 14 Dec check filtered names case-sensitively and may have missed it. Fine-tuning access was not tested | CHANGED | [catalog receipt](../evidence/v2/hc6/mai-catalog-r1.json); [access probe](../evidence/v2/hc6/code2-access-probe.json) |

## Previews

| Verified on | Fact | Status | Source |
|---|---|---|---|
| 15 Dec 2026 | Programmed Training: a short LLM-judge integration run completed and was deleted. It produced no learning signal, so it shows the mechanics only, with no quality claim | VERIFIED (mechanics only) | [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview); [Lab 6 evidence](../evidence/v2/hc10/README.md) |
| 15 Dec 2026 | Frontier Tuning: sign-up submitted; access not confirmed. Taught from public sources only | NOT AVAILABLE (pending) | [announcement](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/); [dated status](../evidence/v2/hc10/status.json) |
| 15 Dec 2026 | Serving Programmed Training checkpoints on the Fireworks partner: access not granted, no deployment attempted | NOT AVAILABLE | [dated status](../evidence/v2/hc10/status.json) |
| 15 Dec 2026 | RL environments: a preview with access by request. The workshop's optional page uses only public material | VERIFIED (access by request) | [RL environment preview page](labs/rle-preview.md) |

## Sources

- Microsoft Learn: [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), [Bring your own weights to Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/custom-weights-managed-compute), [Deploy your own model weights on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-custom-weights-managed-compute), [Deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed), [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute), [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview), [Azure CLI adapter-deployment reference](https://learn.microsoft.com/cli/azure/cognitiveservices/account/adapter-deployment), [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview), [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview), [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview), [Connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models), [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices).
- Announcements: [Frontier Tuning](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/), [MAI-Code-2 and MAI-Code-2-Flash](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/), [GitHub changelog on MAI-Code-1.1-Flash](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/).
- Workshop evidence: the raw receipts linked in each row, under [`evidence/v2/`](../evidence/v2/hc1/run.json).
