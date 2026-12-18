# M2. The customization stack

Level 200. Session M2 on Day 1 (60 minutes). The Learn part needs no coding; the Do part runs offline.

**You will be able to:**

1. Place a change on the right layer of the stack: prompt, retrieval and tools, Managed Training, or a custom training loop.
2. Choose a training type and a training tier, and say what each tier means for where data goes.
3. Choose where a model runs: serverless, Managed Compute or your own cluster.
4. Explain how Managed Compute serves several LoRA adapters on one deployment, and its limits.
5. Size a Managed Compute target and estimate the volume where it beats per-token serving.

This page is the map. [Training types and where they run](02-training-types-and-where-they-run.md) is the detailed reading behind sections 3 and 5, and the [Managed Compute](../managed-compute/mc-01-deploy-and-call.md) and [MAI models](../mai/mai-01-meet-the-mai-models.md) sections are the hands-on depth.

## Learn

### 1. What the stack is, and why it matters

A model can be customized at four layers. Each layer costs more effort than the one below it, and each one needs the layer below to be measured first. [M1](m1-hill-climbing-machine.md) is how you climb; this page is what you climb through.

Two decisions are separate and often confused: **how a model is trained** and **where it runs**. A model fine-tuned once can be served several ways, at very different costs and with different data-location promises. In regulated industries the second decision is often the harder one, because it decides where customer data is processed. Financial services teams, for example, usually need a data-residency decision before any real customer data reaches a model.

![The customization stack on Microsoft Foundry: prompt and configuration, retrieval and tools, Managed Training and custom training loops, with serverless, Managed Compute and AKS as hosting choices and example model families beside them](../images/diagrams/06-customization-stack.png)

*Figure: the customization stack. Climb from the bottom layer; choose hosting separately.*

### 2. The four layers

| Layer | What you change | Microsoft Foundry tools | Move up when |
|---|---|---|---|
| 1. Prompt and configuration | Instructions, examples, reasoning setting, tool descriptions | Prompt agents and hosted agents; [Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview) for both | The development score stops improving and a gap remains |
| 2. Retrieval and tools | What the model can look up or call at answer time | Grounding data and function tools ([customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)) | The gap is about format, labels or behaviour, not missing knowledge |
| 3. Managed Training | The model's weights, through a fine-tuning job | SFT, DPO and RFT, by model ([fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)) | The built-in methods do not fit your model or training loop |
| 4. Custom training loops | Your own loop on managed GPUs | Programmed Training, preview with sign-up ([Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)); Frontier Tuning, by sign-up ([announcement](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/)) | Out of scope above this: your own VMs or clusters |

Agent Optimizer works on prompt agents and hosted agents. It cannot optimize an agent whose model is a connected model, which includes Managed Compute deployments ([connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models)). On Managed Compute, layer 1 is done by the workshop harness's prompt search instead.

### 3. Training types and tiers, in brief

| Type | You provide | Good for | Example in this workshop |
|---|---|---|---|
| SFT | Prompts with the right answers | Formats, closed label sets, consistent behaviour | Extraction to strict JSON (Lab 1) |
| DPO | Pairs of a better and a worse answer | Tone and preference | Discussion only |
| RFT | Prompts and a grader that scores answers | Tasks you can check by code, such as exact codes or unit tests | Exact-code coding (Lab 2), code repair ([MAI-2 notebook](../../labs/mai02/mai02_rft_mai_code.ipynb)) |

Sources: [fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types). RFT jobs can also give the model tools during training; the build saw tool-using RFT jobs accepted for MAI-Code-1.1-Flash and gpt-oss-120b ([platform status](../platform-status.md)).

**Training tiers decide where training runs.** Learn describes four: Standard (in your resource's region, with data-residency guarantees), Data Zone (currently the US data zone only), Global (data and weights copied to the training region, cheaper) and Developer (idle capacity, preemptible, no residency guarantee) ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). Not every model offers every tier: the preview open-weight models and MAI-Code-1.1-Flash train on Global or Developer only ([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). [Training types and where they run, section 3](02-training-types-and-where-they-run.md#3-training-tiers) has the quotes and what each tier means for a team.

### 4. Where the model runs

| Option | Billing | Data location | Use it when |
|---|---|---|---|
| Serverless deployment | Per token, plus an hourly hosting fee for tuned models on Standard and Global Standard ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)) | Standard, Data Zone Standard or Global Standard ([deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)) | Volume is low or spiky, and the model is offered serverless |
| Managed Compute | Per GPU-hour while the deployment exists, idle or not ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)) | Global, or Data Zone ([same page](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)) | The model is open-weight, you want several adapters on one deployment, or volume is high and steady |
| Your own cluster | Your VMs or AKS | Wherever you run it | You need what Managed Compute does not support, such as a changed architecture or tokenizer, custom code or your own serving runtime ([bring your own weights, what is supported](https://learn.microsoft.com/azure/foundry/concepts/custom-weights-managed-compute#whats-supported-in-the-preview)), or full control of the serving stack, for example with the [AI toolchain operator for AKS](https://learn.microsoft.com/azure/aks/ai-toolchain-operator). Out of scope here |

Some tuned models can only run one way. In this workshop's build, tuned gpt-oss-20b and MAI-Code-1.1-Flash ran serverless, and tuned gpt-oss-120b ran only as a LoRA adapter on Managed Compute ([training types and where they run, section 5](02-training-types-and-where-they-run.md#5-model-lanes)).

### 5. Managed Compute in detail

**Templates and accelerators.** You deploy a catalog model with a **template** that fixes the GPU type, the GPU count and the context length. For example, the gpt-oss-120b LoRA template `openai--gpt-oss-120b--lora-64k-nvidia-2xh100` runs on two H100 80 GB GPUs with a 65,536-token context. Quota is counted in GPUs, per accelerator type and per scope (Global or Data Zone) ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview); build check in the [platform status table](../platform-status.md)). A large target took about 23 minutes to provision in the build; Learn says larger models take over 20 minutes ([deploy on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)).

**LoRA and multi-LoRA.** A LoRA adapter is a small set of extra weights trained on top of a base model. On Managed Compute you deploy one LoRA-enabled **target** of the base, then add adapter deployments to it. Call the target's name for the base; call an adapter's name for that tuned model ([Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)). Limits that shape a design ([adapter overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)):

- at most eight adapter deployments per target;
- adapters must be Foundry fine-tuning outputs: "You can't yet import your own adapters";
- the adapter's base model must match the target's base model and version exactly. Pin the target's version so it does not upgrade under the adapters.

**Global and Data Zone.** Data Zone Managed Compute keeps processing in a data zone and costs more: in East US 2 in December 2026 an H100 80 GB GPU was USD 7.91 an hour Global and USD 8.701 Data Zone, about 10% more ([dated price snapshot](../../evidence/v2/hc1/prices.json), from the public [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)). Data Zone quota is separate from Global quota, and a subscription can have Global GPUs and no Data Zone GPUs.

**No built-in content filter.** Managed Compute deployments have no Content Safety filter, so call Azure AI Content Safety yourself ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). The workshop harness does this for every scored answer.

**Bring your own weights (preview).** Two routes differ here, so keep them apart:

- **Full-weight checkpoints: supported in public preview.** You can deploy "a full-weight SafeTensors checkpoint that you fine-tuned from a compatible catalog model" ([Managed Compute overview, bring your own weights](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#bring-your-own-weights-preview)). The checkpoint must keep the base model's architecture, configuration and tokenizer, and the base model's templates must use the vLLM or SGLang runtime. A LoRA adapter trained outside Foundry is merged into the base weights first and then brought as a full-weight model ([Bring your own weights to Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/custom-weights-managed-compute); [deploy your own model weights](https://learn.microsoft.com/azure/foundry/how-to/deploy-custom-weights-managed-compute)). Foundry validates the files' structure only, not their quality or safety.
- **Importing an adapter trained elsewhere: not supported.** Adapter deployments must be Foundry fine-tuning outputs: "You can't yet import your own adapters" ([adapter overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)).

UNVERIFIED in this workshop: the build did not register or deploy its own weights, so whether bring your own weights is offered for a given base model in your subscription and region is untested. A merged checkpoint also loses multi-LoRA sharing: each one is a full deployment with its own GPUs.

### 6. The MAI family in one paragraph

The Microsoft AI (MAI) models in Microsoft Foundry include a code model you can fine-tune, MAI-Code-1.1-Flash (RFT only, preview), and models you call as they are, such as MAI-Thinking-1 and Microsoft-Decision-1.1 ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models); [MAI-Thinking](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)). Plan for change: GitHub Copilot announced it is dropping MAI-Code-1.1-Flash in December 2026 ([GitHub changelog](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)), and the workshop keeps the MAI model as a setting so a newer model can swap in. [MAI-1](../mai/mai-01-meet-the-mai-models.md) lists the family, its access gates and how to call each model.

### 7. The decision tree

![Decision tree for training and hosting: adapt an existing model with Managed Training when it fits, use Programmed Training only when it does not, then choose hosting](../images/diagrams/01-training-and-hosting-decision-tree.png)

*Figure: the training and hosting decision tree. [Training types and where they run](02-training-types-and-where-they-run.md#1-the-decision-tree) walks through each node.*

Read it top to bottom: do you need to train at all (M1); does built-in fine-tuning fit your model and method; do its tiers meet your data rules; then where should the result run.

### 8. Sizing and break-even worksheet

Fill in one row per option you are considering. Use measured tokens per item from your own baseline, not guesses.

| Input | Where it comes from |
|---|---|
| Items per month | The business case |
| Input and output tokens per item | `usage` from your R0 baseline run |
| Acceptance rate | The development score at your quality bar |
| Hours the deployment exists per month | 730 if always on; fewer if you delete it between batches |
| GPUs per target and USD per GPU-hour | The template and the [dated price snapshot](../../evidence/v2/hc1/prices.json) |
| Serverless token prices and hosting fee | The model's price page |

The formulas, from [`economics.compare_scenario`](../../labs/mc03/economics.py):

```text
Managed Compute = hosted hours x GPUs x USD per GPU-hour            (idle hours included)
Serverless      = hosted hours x hosting fee
                  + input tokens / 1,000,000 x input price
                  + output tokens / 1,000,000 x output price
Cost per accepted item = serving cost / items accepted
```

**Worked example (illustrative, list prices read 14 December 2026, East US 2).** 100,000 items a month, 1,500 input and 150 output tokens each, always on (730 hours):

| Option | Monthly estimate |
|---|---|
| One two-H100 Global target (2 x USD 7.91 x 730) | USD 11,548.60 |
| Tuned gpt-oss-20b serverless | USD 234.00 |
| Tuned MAI-Code-1.1-Flash serverless | USD 310.80 |

These figures come from [MC-3](../managed-compute/mc-03-operations-economics.md), which shows the meters behind each one. They assume the same token workload for every option, so they explain the arithmetic; they do not say the options have equal quality or capacity. A Managed Compute target pays off when its fixed hourly cost is shared by enough traffic, or by several adapters on one target, and when it can serve that traffic within your latency budget. Measure throughput before you trust a break-even volume ([MC-3, break-even](../managed-compute/mc-03-operations-economics.md)).

### 9. Design choices and rejected alternatives

- **Separate the training decision from the hosting decision.** REJECTED: picking a model because it trains cheaply, then finding it can only run on an expensive host.
- **Same-serving comparison on Managed Compute.** The base and its adapters on one target is the fairest before/after. REJECTED as a headline: a tuned serverless model against a base on different hardware.
- **Content Safety called by the harness on Managed Compute.** REJECTED: assuming a filter exists because serverless deployments have one.

### 10. Time and cost

Reading takes about 25 minutes. The Do steps run offline in about 10 minutes and cost nothing.

## Do

Run these from the repository root in the workshop Python environment ([setup](../../setup/README.md)). Nothing here calls Azure.

### Step 1. Price the default scenario

**Do this:** run [`economics.py`](../../labs/mc03/economics.py):

```powershell
python -m labs.mc03.economics --output outputs/m2/economics.json
```

**You should see:** `{"output": "outputs\m2\economics.json", "pareto_status": "pending_comparable_measurements"}`. The file has two top-level keys, `economics` and `pareto`. Under `economics`, `rows` has one estimate per option (USD 11,548.60, 234.00 and 310.80), `break_even` has the crossing volumes, and `rates` names each meter and its date. Every `acceptance_status` is `UNVERIFIED` until you supply measured acceptance rates.

**What just happened:** the calculator priced the default 100,000-item workload against the dated price snapshot. No price API was called.

**If it goes wrong:** `ModuleNotFoundError: No module named 'labs'` means you are not in the repository root or ran the file as a script; use `python -m` from the root. The calculator refuses unknown keys in a scenario file, so check spelling if you add one.

### Step 2. Change the workload and see where Managed Compute pays off

**Do this:** create `outputs/m2/scenario.json` with your own volume, for example `{"items": 2000000, "mc_hosted_hours": 200, "mc_service_hours": 200}`, then run:

```powershell
python -m labs.mc03.economics --scenario outputs/m2/scenario.json --output outputs/m2/economics-mine.json
```

**You should see:** the Managed Compute row falls to USD 3,164.00 (200 hours), the tuned gpt-oss-20b row rises to USD 519.00, and `break_even` puts the crossing with gpt-oss-20b at about 19.6 million items, with `cheaper_above` naming Managed Compute.

**What just happened:** you moved along both cost lines. Fewer hosted hours (create, run a batch, delete) is often a bigger lever than the price per GPU-hour. The crossing is arithmetic only: it compares different models, assumes equal quality, and says nothing about whether one target can serve that volume until you add measured throughput (`mc_items_per_instance_second`).

**If it goes wrong:** `mc_service_hours cannot exceed billed mc_hosted_hours` means you said the target served for longer than it existed; make the hosted hours at least the service hours.

### Step 3. Read one tuned model's serving record

**Do this:** open the build's [same-serving record](../../evidence/v2/hc2/serving.md).

**You should see:** the target, its template, the pinned base model version and the adapter deployments.

**What just happened:** you saw the facts a reviewer needs to repeat a Managed Compute comparison: which base, which version, which adapters.

**If it goes wrong:** if a field is missing in your own run, the comparison cannot be repeated; record it before you delete the target.

## Sources

- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview), Microsoft Learn.
- [Connected models](https://learn.microsoft.com/azure/foundry/agents/how-to/connected-models), Microsoft Learn.
- [Customizing LLMs](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms), Microsoft Learn.
- [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview), including [training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) and [supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models), Microsoft Learn.
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), Microsoft Learn.
- [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types), Microsoft Learn.
- [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview), Microsoft Learn.
- [Frontier Tuning announcement](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/), Microsoft 365 Developer Blog.
- [Bring your own weights to Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/custom-weights-managed-compute) and [Deploy your own model weights on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-custom-weights-managed-compute), Microsoft Learn (public preview).
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), [Deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed), [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute) and [Adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview), Microsoft Learn.
- [AI toolchain operator add-on for AKS](https://learn.microsoft.com/azure/aks/ai-toolchain-operator), Microsoft Learn.
- [Use MAI-Thinking models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking), Microsoft Learn.
- [Upcoming deprecation of MAI-Code-1.1-Flash](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/), GitHub changelog.
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices), Microsoft Learn.
- Workshop evidence: [dated GPU prices](../../evidence/v2/hc1/prices.json), [serving record](../../evidence/v2/hc2/serving.md), [economics calculator](../../labs/mc03/economics.py).
