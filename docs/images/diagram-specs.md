# Diagram specifications

Specifications for the workshop diagrams in [diagrams/](diagrams/). The lead produced the current `.drawio`, `.png` and `.svg` files. Use these specs when a diagram needs to change, and keep every label consistent with the concept modules, which carry the citations.

Facts verified on **10 December 2026** against Microsoft Learn and the model catalog snapshot from our test subscription ([M2, verification note](../concepts/02-training-types-and-where-they-run.md), [catalog snapshot](../../evidence/t4-catalog-snapshot-eastus2.json)).

## Common rules

- **Icons:** the official [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/). Use the Microsoft Foundry icon for the resource and project, the AI model icon for deployments, Microsoft Entra ID for sign-in, Machine Learning for Managed Compute, and Cost Management for spend.
- **Colours:** blue boxes for generally available features; lavender boxes with the word "PREVIEW" for preview features; a dashed grey border for anything out of scope. Include a legend.
- **Text:** plain English, sentence case, no em dashes, "Microsoft Foundry" in full at least once per diagram. No customer names, tenant IDs, subscription IDs or resource names.
- **Size:** readable at 1920 x 1080 on a projector. Minimum font 14 pt at that size. Export `.png` at 2x, plus `.svg`. Keep the `.drawio` source beside each export.
- **Alt text:** every Markdown reference to a diagram needs alt text that states the diagram's main message.
- **Dates:** put "December 2026" in the title of any diagram that shows model names or lanes.

## Diagram 01. Training and hosting decision tree

File: `diagrams/01-training-and-hosting-decision-tree.*`. Used in [M1](../concepts/01-when-to-fine-tune.md) and [M2, section 1](../concepts/02-training-types-and-where-they-run.md#1-the-decision-tree).

**Message:** adapt an existing model with Managed Training when it fits; use Programmed Training (preview) only when it does not; then choose hosting.

**Nodes, top to bottom:**

| ID | Shape | Label | Style |
|---|---|---|---|
| N0 | Rounded rectangle | Start | GA |
| N1 | Diamond | Training from scratch? | GA |
| N2 | Rectangle | Adapt an existing model | GA |
| N3 | Diamond | Does built-in fine-tuning fit your model and technique? | GA |
| N4 | Diamond | Do training location, data handling, limits and outputs meet your requirements? | GA |
| N5 | Rectangle with Foundry icon | Foundry Managed Training: model-specific SFT, DPO or RFT | GA |
| N6 | Diamond | PREVIEW: Does Programmed Training fit your model and custom training loop? | Preview |
| N7 | Rectangle with Foundry icon | PREVIEW: Foundry Programmed Training (sign-up required) | Preview |
| N8 | Wide band at the top, with VM and AKS icons | Azure AI infrastructure: VMs or AKS (out of scope) | Out of scope |
| N9 | Rectangle | Choose hosting for the trained model or adapter | GA |
| N10 | Rectangle with AI model icon | Serverless deployment: billed per token. Tuned models on Standard and Global Standard also pay hourly hosting; Developer (24 h, evaluation only) has none. Standard, Data Zone Standard, Global Standard, Developer. Options depend on the model. | GA |
| N11 | Rectangle with Machine Learning icon | Managed Compute: dedicated GPUs, billed per hour. LoRA adapters and multi-LoRA (preview) | GA, with a preview tag on adapters |
| N12 | Rectangle with partner icon | Partner hosting: Fireworks. Programmed Training checkpoints need Fireworks preview access | Preview |
| Note | Note shape, top right | Before training: prompt engineering, then retrieval, then Agent Optimizer. Train only when the quality bar is not met or cost at scale is too high. | Note |

**Edges:** N0 to N1. N1 Yes to N8; N1 No to N2. N2 to N3. N3 Yes to N4; N3 No to N6. N4 Yes to N5; N4 No to N8. N6 Yes to N7; N6 No to N8. N5 and N7 to N9. N9 to N10, N11 and N12.

**Changes needed in the current file:** N10 should add "options depend on the model", because tuned gpt-oss-20b and MAI-Code-1.1-Flash support Global Standard only ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). N10 should not say every tuned deployment pays hourly hosting: Learn lists the hosting fee for Standard and Global Standard, "no hourly hosting fee" for Developer, and does not mention a hosting fee for Data Zone Standard, so that one is UNVERIFIED ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). N11 should mark adapter serving as preview, as Learn does ([same page](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)).

## Diagram 02. Model lanes

File: `diagrams/02-model-lanes.*`. Used in [M2, section 5](../concepts/02-training-types-and-where-they-run.md#5-model-lanes).

**Message:** which models you can tune, how, where training runs, and where the tuned model is served.

**Layout:** a table inside a "Microsoft Foundry" container. Five column headers as chevrons: Lane, Models, Techniques, Training tiers, Where the tuned model is served. One row per lane. A footer band for "Not available".

| Lane (row style) | Models | Techniques | Training tiers | Where the tuned model is served (icon) |
|---|---|---|---|---|
| GA open-weight (blue) | **gpt-oss-20b (workshop default)**, Qwen3-32B, Llama-3.3-70B-Instruct | SFT | US Data Zone, Global | Serverless Global Standard only (AI model icon) |
| Preview open-weight (lavender) | gpt-oss-120b, Qwen3.8-27B, Qwen3.6-35B-A3B, Muse-Glimmer-30B (Meta) | SFT, RFT | Global, Developer | Managed Compute only: LoRA adapters and multi-LoRA (preview) (Machine Learning icon) |
| MAI (lavender) | MAI-Code-1.1-Flash (preview) | RFT only | Global, Developer | Serverless Global Standard only (AI model icon) |
| MAI sub-row (dashed) | MAI-Thinking-1 and Microsoft-Decision-1.1: not tunable; prompted comparators. MAI-Code-2-Flash: limited-access preview | | | |
| Programmed Training (lavender, "preview, sign-up") | Qwen3.8-27B, Qwen3.6-35B-A3B, gpt-oss-120b, Muse-Glimmer-30B | Custom SFT, RL, DPO, distillation loops in Python | Service-managed | Fireworks, with preview access (partner icon) |
| Legacy OpenAI (grey, "existing customers; deprecated, retiring 2027") | gpt-4.1 family, gpt-4o, gpt-4o-mini, o4-mini | SFT, DPO, RFT (by model) | Standard, Data Zone, Global, Developer | Serverless; Provisioned Throughput for some (AI model icon) |
| Footer | Not available: Phi fine-tuning; Ministral-3B (retired 2026-12-09). gpt-5 RFT by invitation. Verify the model catalog before each delivery. | | | |

**Changes needed in the current file** (sources in [M2](../concepts/02-training-types-and-where-they-run.md#5-model-lanes)):

1. Preview open-weight serving: say "Managed Compute only"; Learn lists no serverless option for these tuned models.
2. GA open-weight and MAI serving: say "Global Standard only".
3. Legacy row: add "deprecated, retiring 2027-04-14" for the gpt-4.1 and gpt-4o families; Learn's retirement schedule lists them as Deprecated.
4. Footer: add Ministral-3B (retired 2026-12-09) and gpt-5 RFT by invitation.

## Diagram 03. Workshop lab architecture

File: `diagrams/03-workshop-lab-architecture.*`. Used in the lab guides and the facilitator runbook.

**Message:** what runs on the participant's laptop, what runs in Microsoft Foundry, and the six steps of a lab.

**Containers:**

1. **Participant laptop** (dashed, left): VS Code or Jupyter; Synthetic FSI data packs (JSONL); Python harness `fsi_ft`; Before/after evidence pack (local repo).
2. **Microsoft Entra ID** (top right, outside the subscription).
3. **Azure subscription** (right) containing:
   - **Microsoft Foundry resource**, "one fine-tuning region, for example East US 2", containing a **Microsoft Foundry project** with: Files (training and validation JSONL); Fine-tuning jobs (Managed Training: SFT and RFT; training tier depends on the model); Fine-tuned model; Evaluations; Managed Compute (optional, dashed: dedicated GPUs, base model plus LoRA adapters, preview); and a **Deployments** group with two boxes: "Base model, no fine-tuning: Managed Compute" and "Fine-tuned model: serverless Global Standard". The base box says Managed Compute because the workshop default, untuned gpt-oss-20b, is listed only "via managed compute and Foundry Local", and our test subscription rejected it on Global Standard ([Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss), [V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). If a Developer deployment is shown at all, put it outside the group as a dashed grey "not used in this workshop" note: none of the workshop's tuned models supports it.
   - **Facilitator project** with pre-trained models.
   - **Azure Cost Management** (spend tracking).

**Numbered flows:**

1. Laptop to Entra ID: "1. Sign in". Entra ID to the Foundry resource: "Token".
2. Data packs to Files: "2. Upload data".
3. Files to Fine-tuning jobs: "3. Training job".
4. Fine-tuned model to the Fine-tuned deployment: "4. Deploy".
5. Harness to both the Base and the Fine-tuned deployment: "5. Same frozen test set, same prompt".
6. Harness to Evidence pack: "6. Results".
7. Harness to Facilitator project: "Call pre-trained models".

**Changes needed in the current file:** remove the "Developer deployment" box from the Deployments group, or move it out as a dashed grey "not used in this workshop" note. Tuned gpt-oss-20b, Qwen3-32B, Llama-3.3-70B-Instruct and MAI-Code-1.1-Flash support Global Standard only, and the preview open-weight adapters serve on Managed Compute only ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). Add "same prompt" to flow 5. The base box's second line now reads "Managed Compute" instead of "serverless" (T4, finding F79, 11 December 2026).

## Diagram 04. Before/after evidence flow

File: `diagrams/04-before-after-evidence-flow.*`. Used in [Reading the evidence](../concepts/04-reading-the-evidence.md). It must show: one frozen test set (with its SHA-256) and one prompt feeding both the base deployment and the tuned deployment; scoring of both; the paired 95% bootstrap interval; the realistic set beside the synthetic set; and the six files of the evidence pack (workshop plan, section 7 (internal build note omitted)).

**The interval step has three outcomes, not two.** After "Paired statistics", use a decision labelled "Where is the 95% interval? (direction-adjusted)" with three branches: "Entirely above zero: report improvement"; "Entirely below zero: report regression"; "Includes zero: report no significant difference (a valid result)". A Yes/No "Interval excludes zero?" diamond is wrong, because a wholly negative interval also excludes zero ([Reading the evidence, section 4](../concepts/04-reading-the-evidence.md#4-paired-differences-and-confidence-intervals-in-plain-words), [harness statistics](../../harness/fsi_ft/stats.py)). All three outcomes flow into the Evidence pack box: a regression is reported too. The footer note explains "direction-adjusted": above zero always means better, and for lower-is-better metrics the sign of the difference is flipped first.

**The base box must not promise serverless.** Label it "Base model, no fine-tuning" with the second line "simplest supported deployment" and a third line "gpt-oss-20b: Managed Compute". Untuned gpt-oss-20b has no serverless option, so its baseline is a cross-serving pairing with the serverless tuned model ([Reading the evidence, section 1](../concepts/04-reading-the-evidence.md#1-the-one-comparison-that-matters), [V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)).

**Status:** the current file was corrected to this three-outcome design on 10 December 2026 (T4, finding F35), keeping the lead's layout, styles, step numbers and footer note. The base box label was corrected on 11 December 2026 (T4, finding F79). Exports: `.png` at 2x and `.svg` with embedded images, from the draw.io desktop CLI.

## Sources

- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/)
- [Microsoft Learn: fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [Microsoft Learn: model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Microsoft Learn: Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Build check V1: untuned gpt-oss-20b route](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)
- Workshop: [M2](../concepts/02-training-types-and-where-they-run.md) · [Reading the evidence](../concepts/04-reading-the-evidence.md) · plan, sections 4 and 7 (internal build note omitted)
