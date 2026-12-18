# Training types and where they run

Level 100 to 200. The detailed reading behind [M2, the customization stack](m2-customization-stack.md). Read [When to fine-tune](01-when-to-fine-tune.md) first.

**You will be able to:**

1. Walk the decision tree from "should we train?" to "where do we host it?".
2. Explain SFT, DPO, RFT, distillation and Programmed Training, each with an FSI example.
3. Choose a training tier and a deployment option, knowing what each means for cost and data location.
4. Pick a model lane: GA open-weight, preview open-weight, MAI, Programmed Training or legacy OpenAI.

**Verification date.** Every row in sections 4 to 6 was checked on **10 December 2026** against Microsoft Learn and a fresh snapshot of the Microsoft Foundry model catalog in East US 2, taken with `az cognitiveservices model list` ([snapshot](../../evidence/t4-catalog-snapshot-eastus2.json), [check log](../../evidence/CHECKS.md#t4-model-catalog-and-learn-check-10-december-2026)). Models, tiers and regions change often. Check again before every delivery.

## 1. The decision tree

![Decision tree: training from scratch, built-in fine-tuning, Programmed Training, then hosting](../images/diagrams/01-training-and-hosting-decision-tree.png)

*Figure: how to choose how to train and where to host. A text version and a Mermaid version follow.*

```mermaid
flowchart TD
    S([Start: a measured gap remains after prompting, retrieval and Agent Optimizer]) --> Q1{Training from scratch?}
    Q1 -- Yes --> INF[Azure AI infrastructure: VMs or AKS. Out of scope]
    Q1 -- No --> Q2{Does built-in fine-tuning support your model and technique?}
    Q2 -- Yes --> Q3{Do training location, data handling, limits and outputs meet your requirements?}
    Q3 -- Yes --> MT[Managed Training: model-specific SFT, DPO or RFT]
    Q3 -- No --> INF
    Q2 -- No --> Q4{"PREVIEW: does Programmed Training fit your model and custom loop?"}
    Q4 -- Yes --> PT["Programmed Training (preview, sign-up)"]
    Q4 -- No --> INF
    MT --> H{Choose hosting for the tuned model or adapter}
    PT --> H
    H --> H1[Serverless: Standard, Data Zone Standard, Global Standard, Developer]
    H --> H2["Managed Compute: dedicated GPUs per hour; LoRA adapters (preview)"]
    H --> H3["Partner hosting: Fireworks (preview access for Programmed Training checkpoints)"]
```

**The same tree in words:**

1. **Are you training a model from scratch?** If yes, you need Azure AI infrastructure (virtual machines or AKS). This workshop does not cover it (workshop plan, non-goals (internal build note omitted)).
2. **Does built-in fine-tuning support your model and technique?** Check the supported-models table. It lists, for each model, the techniques (SFT, DPO, RFT), the training tiers and the deployment types ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).
3. **Do the training location, data handling, limits and outputs meet your requirements?** Each training tier moves data differently (section 3). If they fit, use **Managed Training**: Microsoft Foundry runs the job for you with SFT, DPO or RFT ([fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)).
4. **If built-in fine-tuning does not fit,** check **Programmed Training** (preview). It is "an API for building your own post-training loop over open-weight models", and it "requires explicit access approval" ([Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)). If it does not fit either, use Azure AI infrastructure.
5. **Choose hosting** for the tuned model or adapter (section 4): serverless deployment, Managed Compute, or a partner such as Fireworks.

## 2. Training techniques

| Technique | In plain words | What you provide | FSI example in this workshop | Source |
|---|---|---|---|---|
| **SFT** (supervised fine-tuning) | Show the model many examples of the right answer. It learns to copy the pattern. | Chat examples: prompt and the desired response, in JSONL | Labs 0 to 3: extract dispute fields to JSON; code a complaint to a CFPB product and issue | [SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) |
| **DPO** (direct preference optimization) | Show the model two answers to the same prompt, and say which one is better. | `input`, `preferred_output`, `non_preferred_output` | Tone of complaint replies (legacy lane, discussion only) | [DPO how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization) |
| **RFT** (reinforcement fine-tuning) | Let the model try answers. A **grader** scores each one. The model learns to earn higher scores. | Prompts, plus a grader: string check, text similarity, model grader, Python, or a multi-grader | Lab 4: MAI code repair with a unit-test grader. Lab 2 variant: exact-code grader | [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning) |
| **Distillation** | Use a larger "teacher" model's answers as SFT data for a smaller "student". | Teacher outputs, filtered and checked | Discussed, not used for training here: this workshop's labels come from code (see [M3](03-governance-and-risk.md#3-terms-and-model-licences)) | [Fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations), [teacher-student notebook @ 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/05-data-and-distillation/01-teacher-student-basics) |
| **Data generation** (preview) | Microsoft Foundry drafts training examples from a reference file. | One PDF, Markdown or text file, or an OpenAPI file for tool use | Not used: our data comes from seeded generators ([data README](../../data/README.md)) | [Data generation](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation) |
| **Programmed Training** (preview, sign-up) | Write your own training loop in Python. Microsoft Foundry runs "model sampling and low-rank adaptation (LoRA) updates on serverless GPUs". | Python code using the Programmed Training API | Optional Day 3: grounded entity extraction with the [tool_ner_rl recipe @ 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl) | [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview) |
| **RL infrastructure** (preview, access by request) | "Reusable RL environments, rollout execution, trajectory capture and GPU-backed training", announced 9 December 2026 | An access request | Mention only | [Announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/rl-infrastructure-in-foundry-own-your-intelligence/4580110) |

Techniques can be stacked: "first use supervised fine-tuning (SFT) ... then use DPO to align the responses to your specific preferences" ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)).

**Key terms.** An **epoch** is one full pass over the training data. The **learning-rate multiplier** scales how big each training step is. Both can be set or left on `auto` ([SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)). An **adapter (LoRA)** is a small set of extra weights trained on top of a frozen base model ([Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)). More terms are in the [glossary](glossary.md).

**How SFT and RFT are billed differently.** "SFT and DPO use token-based billing. RFT uses training-time billing, with separate model-grading costs" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

## 3. Training tiers

The training tier decides where your training data and weights go, and what you pay ([fine-tuning overview, training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)):

| Tier | What Learn says | What it means for your team |
|---|---|---|
| **Standard** | "Training occurs in the current Foundry resource's region and provides guarantees for data residency." | Strongest residency. Not offered for the open-weight or MAI models in this workshop (section 5). |
| **Data Zone** | "Only the US data zone is currently supported." | US teams can keep training inside the US data zone. EU and UK teams cannot use it yet. |
| **Global** | "Data and weights are copied to the region where training occurs." Pricing is "more affordable ... compared to Standard". | Cheaper, but data can leave your geography. Fine for synthetic workshop data. Needs a residency decision for real data. |
| **Developer** | "Uses idle capacity", with "no latency or SLA guarantees", so jobs "might be automatically preempted and resumed later". "There are no guarantees for data residency either." | Cheapest. Good for experiments. You "don't incur charges while they're paused" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). |

A real run takes time. In Learn's cost example, a 1-million-token, 2-epoch SFT job "takes 2 hours and 15 minutes" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). That is why models are trained before the workshop, and participants still submit their own job to learn the steps (workshop plan, rejected options (internal build note omitted)).

## 4. Deployment options

After training, you deploy the tuned model (or adapter) to use it. The options are listed in the [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview), with billing in [cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) and data location in [deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types).

| Option | How it is billed | Data location | Notes |
|---|---|---|---|
| **Serverless Standard** | Per token, plus a "fine-tuned-model hourly hosting fee" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)) | "Within the customer-specified Azure geography" ([deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)) | Only some OpenAI models. In East US 2, only gpt-4o and o4-mini ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)) |
| **Serverless Data Zone Standard** | Per token ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). The overview does not mention a hosting fee for this option, and the cost page does not list the option, so whether a hosting fee applies is UNVERIFIED | Inside a data zone. For fine-tuned models, "only the US data zone is supported" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)) | |
| **Serverless Global Standard** | Per token, plus a "fine-tuned-model hourly hosting fee" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)) | "May be processed in any Azure region" ([deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)); "custom model weights might temporarily be stored outside the resource's geography" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)) | The only serverless option for tuned gpt-oss-20b, Qwen3-32B, Llama-3.3-70B-Instruct and MAI-Code-1.1-Flash |
| **Developer deployment** | Per token, with "no hourly hosting fee" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)) | "No ... data-residency guarantee" ([deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)) | "For evaluation only; lasts 24 hours and has no availability SLA" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). Removed "after 24 hours, regardless of usage" ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). Not every model supports it. Of the models in this workshop, only the legacy gpt-4.1 family and o4-mini list it; tuned gpt-oss-20b and MAI-Code-1.1-Flash support Global Standard only ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). |
| **Provisioned Throughput** | PTU-hours ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)) | By deployment type | For some tuned OpenAI models only: gpt-4o-mini and gpt-4o (North Central US, Sweden Central), gpt-4.1 (Sweden Central) ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)) |
| **Managed Compute** | "Billed hourly per accelerator", while the deployment runs ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)) | Global, or Data Zone (US or EU) ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)) | Dedicated GPUs. "A base deployment with a compatible LoRA-enabled template can host one or more adapters" (preview). Built-in content safety filters are not in the Managed Compute data path ([same page](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). Deleting a deployment "stops billing immediately" ([deploy on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)). Multi-LoRA serving is in preview ([announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/from-fine-tuning-to-shared-serving-multi-lora-deployment-on-foundry-managed-comp/4565959)). |
| **Fireworks** (partner) | See the [Fireworks catalog page](https://learn.microsoft.com/azure/foundry/how-to/fireworks/fireworks-model-catalog) | For Fireworks Data Zone options, "currently support only the US data zone" ([same page](https://learn.microsoft.com/azure/foundry/how-to/fireworks/fireworks-model-catalog)) | Programmed Training checkpoints deploy to Fireworks only with Fireworks private preview access ([reference repo @ 295bda3](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/deployment-and-inference.md)) |

**The deployment with no fine-tuning.** Every lab also deploys the **base** model, with no fine-tuning, and scores it first. That is the "before" in every before/after evidence pack (workshop plan, decision D4 and section 7 (internal build note omitted)). The plan asks for a simple serverless deployment. Use one when the base model offers it. Otherwise use the simplest option it does offer, and record the serving difference beside the result ([Reading the evidence, section 1](04-reading-the-evidence.md#1-the-one-comparison-that-matters)). The workshop default needs this. Learn lists the untuned gpt-oss-20b as "Available via managed compute and Foundry Local" ([Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)), and our test subscription rejected an untuned Global Standard deployment ([V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). So Lab 0 scored the base on Managed Compute, one A100 GPU billed by the hour, and the tuned model serves on Global Standard ([Lab 0 evidence](../../evidence/lab00/README.md#comparison-qualification)). For MAI-Code-1.1-Flash, no untuned deployment has succeeded yet; see [MAI facts to teach](#mai-facts-to-teach). Lab 5 compares the serving options and their break-even (workshop plan, Lab 5 (internal build note omitted)).

**Prices.** Learn's cost page uses "symbolic rates", and the public price page did not show live figures when we checked ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), [check log](../../evidence/CHECKS.md#t4-model-catalog-and-learn-check-10-december-2026)). Dollar figures in this workshop come from three sources:

- **Retail list prices** from the [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices), always with the region and the effective date, as in section 5.
- **Prices shown in the Azure portal** for your own subscription.
- **Measured charges** from our own runs in the build environment, recorded in [evidence/SPEND.md](../../evidence/SPEND.md).

A list price is not an invoice. Your agreement may give different prices, so keep list prices and measured charges apart. Treat a figure from any other source as UNVERIFIED.

## 5. Model lanes

![Model lanes: GA open-weight, preview open-weight, MAI, Programmed Training, legacy OpenAI](../images/diagrams/02-model-lanes.png)

*Figure: the model lanes as of December 2026. The table below is the checked version; where it differs from the figure, the table wins.*

A **lane** is a group of models that share techniques, tiers and hosting. Columns "Learn" and "Catalog we observed" show what each source said on 10 December 2026.

| Lane | Models | Techniques (Learn) | Training tiers (Learn) | Catalog flags we observed, East US 2 | Serving of the tuned model (Learn) | Workshop use |
|---|---|---|---|---|---|---|
| **GA open-weight** | **gpt-oss-20b** (default; catalog version 11); Qwen3-32B; Llama-3.3-70B-Instruct (base retires 2027-02-03 per Learn; the catalog we observed in our test subscription shows no date) | SFT | Data Zone (US) and Global; no Developer tier | GA; Global and Data Zone fine-tuning | **Serverless Global Standard only**; no Developer deployment | Labs 0 to 3 |
| **Preview open-weight** | gpt-oss-120b (base retires 2027-09-15); Qwen3.8-27B; Qwen3.6-35B-A3B; Muse-Glimmer-30B (a Meta model) | SFT, RFT | Global and Developer | Global fine-tuning flag only; no Developer flag shown | **Managed Compute only** (LoRA adapters, preview); no serverless | Lab 2 RFT variant (gpt-oss-120b); Lab 5 |
| **MAI, tunable** | **MAI-Code-1.1-Flash** (preview; catalog version 2026-09-15) | **RFT only** | Global and Developer | Preview; Global and Developer fine-tuning | **Serverless Global Standard only**; no Developer deployment | Lab 4 |
| **MAI, prompted comparators** | MAI-Thinking-1 (preview, reasoning); Microsoft-Decision-1.1 (GA, returns numerical decision scores; validate thresholds and calibration on your own labelled examples first) | None (not in the supported-models table) | n/a | No fine-tuning flags | n/a (base model on serverless) | Comparators in Labs 0 to 3 |
| **MAI, limited access or engagement** | MAI-Code-2-Flash (limited-access preview in Microsoft Foundry), MAI-Code-2 | Not in Learn's table yet; licensed weights through engagements ([announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/), [custom models](https://microsoft.ai/models/custom-models/)) | n/a | Not in the catalog we observed in our test subscription | n/a | Lab 4 discussion |
| **Programmed Training** (preview, sign-up) | Qwen3.8-27B, Qwen3.6-35B-A3B, gpt-oss-120b, Muse-Glimmer-30B ([supported models @ 295bda3](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/supported_models.md)). Learn's table also ticks gpt-oss-20b, which the repo lists as legacy | Your own loop: custom SFT, RL, DPO, distillation | Service-managed | n/a | Fireworks, with private preview access | Optional Day 3 |
| **Legacy OpenAI** (existing customers) | gpt-4.1, gpt-4.1-mini, gpt-4.1-nano; gpt-4o (2024-08-06), gpt-4o-mini (2024-07-18); o4-mini | gpt-4.1 family: SFT, DPO. gpt-4o: SFT, DPO. gpt-4o-mini: SFT. o4-mini: RFT | Standard, Data Zone, Global, Developer | gpt-4.1 family "Legacy"; gpt-4o and gpt-4o-mini "Deprecating"; o4-mini "Deprecated" | Serverless; Provisioned Throughput for some; gpt-4o and gpt-4o-mini cannot use Developer deployment | Optional appendix, showing the dates |
| **By invitation** | gpt-5 | RFT, "requires an invitation" | | No fine-tuning flag | Standard deployment only | State plainly |
| **Not available** | Phi family; Ministral-3B | None | n/a | Phi: no fine-tuning flags. Ministral-3B: still listed, retirement date 2026-12-09 | n/a | State plainly |

Sources for the table: [fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models), [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule), [Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json), and the [MAI-Code and open-source expansion announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/foundry-fine-tuning-open-source-model-expansion-mai-code-and-shared-multi-lora-d/4565915).

**Read the table carefully. Five differences matter:**

1. **"GA" for open-weight models.** Learn's supported-models table marks the second group as preview and puts no preview label on the first group. The catalog marks all of them "GenerallyAvailable" as models. Preview status here is about **fine-tuning**, not about the base model ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models), [Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json)).
2. **Preview open-weight models have no serverless option for the tuned model.** They serve only on Managed Compute, as LoRA adapters (preview) ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).
3. **Developer tier for preview open-weight models.** Learn lists Global and Developer training. The catalog we observed in our test subscription shows only the Global flag. Treat Developer training for these models as UNVERIFIED in our test subscription until a job is accepted ([check log](../../evidence/CHECKS.md#t4-model-catalog-and-learn-check-10-december-2026)).
4. **Lifecycle labels differ.** The catalog we observed in our test subscription calls the gpt-4.1 family "Legacy". Learn's retirement schedule calls it "Deprecated", retiring 2027-04-14. gpt-4o (2024-08-06) and gpt-4o-mini (2024-07-18) also retire 2027-04-14 ([retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)). Deprecated models are closed to new customers ([lifecycle policy](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements)), so a new subscription may not be able to train them.
5. **Ministral-3B.** The retirement schedule shows it retiring 2026-12-09, but the fine-tuning overview (updated 17 November 2026) still lists it, and the catalog we observed in our test subscription still shows it. Do not use it ([retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule), [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).

**Also seen in the catalog we observed in our test subscription but not in Learn's table:** gpt-5.4-mini (2026-03-17) carries a Data Zone fine-tuning flag. It does not appear in Learn's supported-models table, so this workshop does not teach it. UNVERIFIED ([Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json)).

### MAI facts to teach

- **MAI-Code-1.1-Flash** is the only MAI model with self-service fine-tuning: preview, RFT only, trained on Global or Developer, served on Global Standard ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models), [announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/foundry-fine-tuning-open-source-model-expansion-mai-code-and-shared-multi-lora-d/4565915)).
- **Dates: one has already passed.** The MAI-Code-1.1-Flash entry in the catalog we observed (East US 2, 10 December 2026) shows a fine-tuning retirement date of 2027-12-09 and an inference retirement date of **2026-12-09, which passed the day before our check** ([Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json)). What this means for a new deployment of the untuned base model is UNVERIFIED. It is a risk for Lab 4: the before/after rule needs a base deployment with no fine-tuning, scored first. So Lab 4 must confirm that an untuned MAI-Code-1.1-Flash deployment succeeds **before** any training is started. **Update, 14 December 2026:** the catalog then showed an inference retirement date of 2027-02-09 and a fine-tuning retirement date of 2027-12-09, so the earlier date no longer applies ([platform status](../platform-status.md)).
- **First live attempt: rejected, cause not established.** On 11 December 2026, our test subscription rejected the untuned Global Standard deployment with `SpecialFeatureOrQuotaIdRequired`: "The current subscription does not have feature required by this model" ([exact response](../../evidence/lab04/base-arm-error.json)). A Developer deployment of the untuned model was rejected as an unsupported SKU ([exact response](../../evidence/lab04/base-developer-arm-error.json)). Neither request created a deployment. Whether the passed inference date caused the rejection remains UNVERIFIED ([Lab 4 evidence](../../evidence/lab04/README.md)). So Lab 4 has no "before" score on this model, and no improvement can be claimed ([Lab 4 blocker](../../evidence/lab04/blocker.json)).
- **One RFT run without a base score.** The build then ran one approved RFT job anyway, to teach the steps. Training succeeded. The tuned model and a frontier reference, which is a different model, each passed 20 of 20 frozen tasks. With no base score and no headroom on these tasks, that shows no fine-tuning gain ([Lab 4 scorecard](../../evidence/lab04/scorecard.md), [Lab 4 guide](../labs/lab04.md)).
- **Copilot deprecation.** GitHub Copilot deprecates its own MAI-Code-1.1-Flash in December 2026 ([GitHub changelog](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)). Keep Lab 4 model-agnostic (workshop plan, section 4.4 (internal build note omitted)).
- **Prices.** No Learn page or public price page showed figures when we checked. The [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices) lists these retail prices for MAI-Code-1.1-Flash in East US 2, in USD, effective 1 October 2026: RFT training USD 80 per hour on Global and USD 40 per hour on Developer, and tuned-model hosting USD 0.36 per hour on Global Standard ([API query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)). RFT bills training time, not queue time ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). These are list prices; your agreement may differ. Lab 4 records real charges in [evidence/SPEND.md](../../evidence/SPEND.md). The API also lists a Data Zone RFT meter, although Learn says Data Zone training is not supported for this model; we follow Learn.
- **Successors.** MAI-Code-2 and MAI-Code-2-Flash are announced by Microsoft AI. "Code 2 Flash is in limited-access preview in Microsoft Foundry" ([announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/)). It is not yet in Learn's fine-tuning table. MAI licensed weights "will initially be available through our Frontier Company engagements"; ask your Microsoft account team ([custom models](https://microsoft.ai/models/custom-models/)).
- **Prompted MAI options.** MAI-Thinking-1 is a preview reasoning model ([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)). Microsoft-Decision-1.1 is generally available "for classification, routing, ranking, grading, and binary decisions"; it returns "a typed, numerical decision" rather than free text ([Learn](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)). Its scores are not calibrated probabilities you can trust as they are. Learn says: "Validate scores on your own labeled examples. Prefer scores for relative ordering and thresholds rather than as absolute, calibrated ratings", and "Calibration is strongest on familiar task types" ([same page](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)). So set any auto-accept threshold on your own labelled data, at the precision you agreed. Neither is in the fine-tuning table. They serve as comparators only, and their outputs are never used as training data (workshop plan, rejected options (internal build note omitted)).

## 6. Lifecycle in one paragraph

Base models move through preview, general availability, deprecation and retirement. When a base model retires, its fine-tuned models are affected too, so plan to retrain ([lifecycle policy](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements), [retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)). The governance view is in [M3, section 5](03-governance-and-risk.md#5-lifecycle-and-retraining).

## Try it

Two short exercises. Neither creates a cloud resource or costs money. Allow 10 minutes.

### 1. Compare two deployment options with the calculator

**Do this.** From the repository root, run the Lab 5 calculator, [labs/lab05/serving_costs.py](../../labs/lab05/serving_costs.py). Its command line calls `compare()` and `break_even_items()`:

```powershell
.\.venv\Scripts\python.exe labs/lab05/serving_costs.py --items 100000 --input-tokens 1500 --output-tokens 150
```

**You should see.** JSON with two rows. Tuned gpt-oss-20b on Global Standard totals USD 234.00 a month (USD 219.00 of it is hourly hosting). One A100 80GB on Managed Compute totals USD 2,883.50. `break_even_items` is about 17.8 million requests.

**What just happened.** You priced two rows of the [deployment options](#4-deployment-options) table at one volume. Serverless bills per token plus hosting. Managed Compute bills per GPU-hour whether you use it or not. The rates are dated list prices from the file's rate card, not an invoice.

**If it goes wrong.** If `.venv` is missing, run the setup in [Lab 0](../labs/lab00.md) first. If the numbers differ, the rate card in the file has been updated; trust the file and its `as_of` date.

### 2. Find the training type and tier in a real job record

**Do this.** Open [evidence/lab04/t75-retry1/training-status.json](../../evidence/lab04/t75-retry1/training-status.json). Find `base_model`, `trainingType` and `status`.

**You should see.** `MAI-Code-1.1-Flash`, `developerTier` and `succeeded`.

**What just happened.** You matched a real job to the [model lanes](#5-model-lanes) table. MAI-Code-1.1-Flash is RFT only and can train on the Developer tier. Section 3 explains that Developer uses idle capacity and gives no residency guarantee.

**If it goes wrong.** If the file does not open, you are on the published site. Open it in your clone of the workshop repository.

## 7. Self-check

1. A UK bank wants fine-tuning with no data leaving the UK. Which tiers rule themselves out for gpt-oss-20b, and what would you tell them?
2. Your Lab 2 RFT adapter on gpt-oss-120b is ready. Can you deploy it as serverless Global Standard?
3. Why is the Developer deployment a good fit for evaluating a tuned model, and a poor fit for an MVP?

*Answers: (1) gpt-oss-20b trains only on Data Zone (US only today) or Global, which copies data and weights to where training runs. Neither guarantees that training stays in the UK, so use synthetic data in the workshop and agree a residency approach before any real data. (2) No. Preview open-weight models serve only on Managed Compute as LoRA adapters. (3) It has no hourly hosting fee, but it lasts only 24 hours and has no SLA or data-residency guarantee.*

## Sources

- Microsoft Learn: [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) · [SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) · [DPO](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization) · [RFT](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning) · [Data generation](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation) · [Programmed Training overview](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview) · [Fine-tuning considerations (classic)](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations) · [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) · [Deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models) · [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types) · [Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss) · [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview) · [Deploy on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed) · [Fireworks](https://learn.microsoft.com/azure/foundry/how-to/fireworks/fireworks-model-catalog) · [Retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) · [Lifecycle policy](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements) · [MAI-Thinking](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking) · [Microsoft-Decision](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- Prices: [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices) · [MAI Models query, East US 2](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- Announcements: [Open-source expansion, MAI-Code and multi-LoRA](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/foundry-fine-tuning-open-source-model-expansion-mai-code-and-shared-multi-lora-d/4565915) · [Multi-LoRA on Managed Compute](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/from-fine-tuning-to-shared-serving-multi-lora-deployment-on-foundry-managed-comp/4565959) · [RL infrastructure](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/rl-infrastructure-in-foundry-own-your-intelligence/4580110) · [MAI-Code 2 and 2 Flash](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/) · [MAI custom models](https://microsoft.ai/models/custom-models/) · [GitHub changelog: MAI-Code-1.1-Flash in Copilot](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)
- Reference repo @ 295bda3: [teacher-student notebook](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/05-data-and-distillation/01-teacher-student-basics) · [Programmed Training supported models](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/supported_models.md) · [Programmed Training deployment](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/deployment-and-inference.md) · [tool_ner_rl recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl)
- Build evidence: [catalog snapshot, East US 2, 10 December 2026](../../evidence/t4-catalog-snapshot-eastus2.json) · [check log](../../evidence/CHECKS.md) · [V1 check: untuned gpt-oss-20b route](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026) · [Lab 0 evidence](../../evidence/lab00/README.md) · [Lab 4 evidence](../../evidence/lab04/README.md) · [Lab 4 base deployment responses: Global Standard](../../evidence/lab04/base-arm-error.json), [Developer](../../evidence/lab04/base-developer-arm-error.json) · [Lab 4 blocker](../../evidence/lab04/blocker.json)
- Workshop: plan, section 4 (internal build note omitted)
