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

## Diagram 05. The hill-climbing machine

File: `diagrams/05-hill-climbing-machine.*`. Used in [M1, section 2](../concepts/m1-hill-climbing-machine.md#2-how-it-works).

**Message:** climb one lever at a time on one serving path; every attempt is a package scored on the development split, passed through gates and written to a ledger; the sealed final runs once.

**Layout:** four columns (splits, ladder, decision gates, ledger), a serving row below the ladder and gates, a full-width G6 band, then the legend. The title names no models, so it carries no date. Gates are amber hexagons. Splits, rungs, ledger and charts are white boxes ("Workshop method step" in the legend), because they are the workshop's method, not Foundry features.

| ID | Shape | Label | Style |
|---|---|---|---|
| S0 | Container with Storage Accounts icon | Five splits: seeded, hashed, disjoint | Method |
| S1 | Rectangle | Optimizer: prompt and configuration search only | Method |
| S2 | Rectangle | Train: training | Method |
| S3 | Rectangle | Validation: checkpoint choice | Method |
| S4 | Rectangle | Development: every gate decision | Method |
| S5 | Rectangle, thick navy border | Sealed final: once per chosen package | Method, emphasised |
| L0 | Container with two ladder rails | The ladder: one lever per rung | Method |
| R0 | Rung with numbered badge (bottom) | R0 Baseline: the untuned base model. Second line: changes nothing: the first incumbent | Method |
| R1 | Rung with numbered badge | R1 Prompt and configuration search. Second line: changes instructions, examples, reasoning setting | Method |
| R2 | Rung with numbered badge | R2 Supervised fine-tuning (SFT) adapter. Second line: changes the weights, from labelled examples | Method |
| R3 | Rung with numbered badge (top) | R3 Reinforcement fine-tuning (RFT) adapter. Second line: changes the weights, from a grader's reward | Method |
| G1a | Hexagon between R1 and R2 | G1 Headroom: the base must leave a measurable gap | Gate |
| G7a | Hexagon after G1a | G7 Billable approval: before any training job or GPU deployment | Gate |
| G1b, G7b | Hexagons between R2 and R3 | G1 Headroom; G7 Billable approval (short labels, defined at G1a and G7a) | Gate |
| D0 | Container | Decision gates for every candidate: scored on the development split | Method |
| G2 | Hexagon | G2 Improvement: paired 95% lower bound above the minimum gain | Gate |
| G3 | Hexagon | G3 No hidden regressions: no slice drops more than 5 points | Gate |
| G4 | Hexagon | G4 Hard gates: escalation recall, schema validity, no unhandled errors, Content Safety | Gate |
| G5 | Hexagon | G5 Cost and latency within the SLA | Gate |
| P | Rectangle, green tint | Pass: the candidate becomes the new incumbent | Outcome |
| X | Rectangle, red tint | Stop: Any gate fails (for G2: interval or run spread): keep the incumbent. The "within optimizer noise" label is not a check (revised 16 December 2026) | Outcome |
| LG0 | Container with Table icon | Ledger: every attempt, pass or fail | Method |
| LG1 | Rectangle | ledger.jsonl: one row per attempt: package, split hashes, metrics with intervals, cost, latency, gate outcomes, decision and reason | Method |
| C1 | Rectangle with Metrics icon | hill-climb chart | Method |
| C2 | Rectangle with Cost Analysis icon | Pareto chart (quality vs cost) | Method |
| F0 | Container with Microsoft Foundry icon | Microsoft Foundry project: one target, one serving path | GA |
| F1 | Rectangle with Machine Learning icon | Managed Compute LoRA target: call the target's name for the base | GA |
| F2 | Stacked rectangles with AI model icon | PREVIEW: LoRA adapter deployments: call an adapter deployment's name for a tuned model (up to 8 adapters per target) | Preview |
| N | Note, bottom right | Package = model + prompt + reasoning setting + fine-tuning method. The package, not the model, is the unit of comparison. | Note |
| G6 | Full-width hexagon band | G6 Sealed final: runs once on the chosen package; any later change voids the sealed claim | Gate |
| Legend | Strip at the bottom | Generally available; PREVIEW; Out of scope; Workshop method step; Gate | Legend |

**Edges:** R0 to R1. R1 to G1a to G7a to R2. R2 to G1b to G7b to R3. R1, R2 and R3 to D0 (the three arrows merge into one). D0 to P and to X. D0 to LG1. LG1 to C1 and C2. L0 to F0, labelled "every rung calls this one serving path". S5 to G6, labelled "opened once, after selection". F1 to F2 (plain line).

**Facts behind the labels:** R0 and R1 have no entry gate; R2 and R3 are entered through G1, then G7; G2 to G5 decide whether a candidate is promoted ([M1, sections 3 and 5](../concepts/m1-hill-climbing-machine.md#3-the-rungs)). One target holds up to eight adapters, and adapter serving on Managed Compute is preview while Managed Compute deployments carry no preview label ([adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview), [MC-2](../managed-compute/mc-02-lora-multi-lora.md)). "Out of scope" is in the legend for consistency with the other diagrams; no element of this diagram is out of scope.

**Status:** produced on 15 December 2026. Additions beyond the original brief: the second line on each rung (from M1, section 3), the Pass box, and the three edge labels.

## Diagram 06. The customization stack

File: `diagrams/06-customization-stack.*`. Used in [M2, section 1](../concepts/m2-customization-stack.md#1-what-the-stack-is-and-why-it-matters).

**Message:** customize from the cheapest layer up, and choose where the model runs separately from how it is trained.

**Layout:** four layer bands stacked bottom (cheapest) to top (most effort), with an upward effort arrow on the left; a model-families column on the right; a dashed divider labelled as a separate decision; a full-width hosting band; then the legend. The title carries "December 2026" because the diagram names models.

| ID | Shape | Label | Style |
|---|---|---|---|
| T | Note, top right | Climb only when a measured gap remains at the layer below. | Note |
| A | Upward arrow with rotated label | Start at the bottom: each layer up costs more effort | Arrow |
| L4 | Band with badge 4 (top) | Custom training loops: your own loop on managed GPUs | Neutral band |
| L4a | Rectangle | PREVIEW: Programmed Training (sign-up) | Preview |
| L4b | Rectangle | PREVIEW: Frontier Tuning (sign-up) | Preview |
| L4c | Dashed rectangle with Virtual Machine and Kubernetes Services icons | Azure AI infrastructure: your own VMs or AKS (out of scope) | Out of scope |
| L3 | Band with badge 3 | Managed Training (fine-tuning jobs): changes the weights | Neutral band |
| L3a | Rectangle with Microsoft Foundry icon | SFT, DPO, RFT. Second line: RFT with tools: release status UNVERIFIED (revised 16 December 2026) | GA box; the second line is explicitly UNVERIFIED |
| L3b | Rectangle | Training tiers: Global, Data Zone, Standard, Developer (options depend on the model) | GA |
| L2 | Band with badge 2 | Retrieval and tools: what the model can look up or call at answer time | Neutral band |
| L2a | Rectangle with Search Services icon | Grounding data | GA |
| L2b | Rectangle with Code icon | Function tools | GA |
| L1 | Band with badge 1 (bottom) | Prompt and configuration: the model is unchanged | Neutral band |
| L1a | Rectangle | Instructions, few-shot examples, reasoning setting | GA |
| L1b | Rectangle | Agent Optimizer: optimizes prompt and hosted agents; not agents whose model is a Managed Compute deployment | GA |
| M0 | Container | Model families (examples) | Neutral |
| M1 | Rectangle with AI model icon | Open-weight: gpt-oss-20b; gpt-oss-120b (fine-tuning PREVIEW); Qwen3.8-27B (fine-tuning PREVIEW) | GA, with inline preview marks |
| M2 | Rectangle with AI model icon | MAI models: MAI-Code-1.1-Flash (fine-tune with RFT; PREVIEW) | Preview |
| M3 | Rectangle with Azure OpenAI icon | Azure OpenAI models | GA |
| M4 | Italic caption | Which layers and hosting options a model supports depends on the model: check the model catalog. | Caption |
| D | Dashed divider with a pill | Separate decision: where the model runs | Divider |
| H0 | Container | Where it runs | Neutral |
| H1 | Rectangle with AI model icon | Serverless deployment: billed per token: Global Standard, Data Zone Standard, Standard, Developer (options depend on the model). Italic: Tuned models on Standard and Global Standard also pay an hourly hosting fee. | GA |
| H2 | Rectangle with Machine Learning icon and a lavender chip | Managed Compute: dedicated GPUs billed per hour, Global or Data Zone. Chip: PREVIEW: LoRA adapters on one target | GA, chip Preview |
| H3 | Dashed rectangle with Kubernetes Services icon | AKS: you run the serving stack (alternative, out of scope) | Out of scope |
| Legend | Strip at the bottom | Generally available; PREVIEW; Out of scope | Legend |

**Edges:** none between nodes. The effort arrow (A) and the dashed divider (D) are free lines.

**Facts behind the labels:** the four layers, the Agent Optimizer limit and the hosting options follow [M2, sections 2 and 4](../concepts/m2-customization-stack.md#2-the-four-layers). Agent Optimizer optimizes prompt agents and hosted agents; the Learn overview read on 15 December 2026 shows no preview label for the optimizer itself, only for skill optimization ([Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)). Frontier Tuning is a private preview with sign-up ([announcement](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/)). The preview marks on gpt-oss-120b and Qwen3.8-27B match the preview open-weight lane in diagram 02. UNVERIFIED: the release status of RFT with tools. The build saw it accepted only on preview models ([platform status](../platform-status.md)), so on 16 December 2026 its label was changed to say "release status UNVERIFIED" instead of sitting in the GA box unqualified.

**Status:** produced on 15 December 2026. Additions beyond the original brief, each taken from M2: Data Zone in the training tiers (M2, section 3 lists four tiers), the hosting-fee line on serverless (M2, section 4), the inline preview marks on the open-weight models, the layer subtitles (M2, section 2, "What you change"), and the model-families caption.

**Exports (diagrams 05 and 06):** `.png` at 2x and `.svg` from the draw.io desktop CLI. Export the SVG with `--embed-svg-images`. Without it, the built-in Azure icons are linked to local `file:///` paths that break on the site.

## Sources

- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/)
- [Microsoft Learn: fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [Microsoft Learn: model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Microsoft Learn: Foundry Models sold by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Build check V1: untuned gpt-oss-20b route](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)
- [Microsoft Learn: adapter deployment overview](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview) and [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute) (diagram 05)
- [Microsoft Learn: Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview) (diagram 06)
- [Frontier Tuning announcement](https://devblogs.microsoft.com/microsoft365dev/frontier-tuning-opens-to-more-customers-with-new-tools-for-your-teams/), Microsoft 365 Developer Blog (diagram 06)
- Workshop: [M1, the hill-climbing machine](../concepts/m1-hill-climbing-machine.md) · [M2, the customization stack](../concepts/m2-customization-stack.md) (diagrams 05 and 06)
- Workshop: [M2](../concepts/02-training-types-and-where-they-run.md) · [Reading the evidence](../concepts/04-reading-the-evidence.md) · plan, sections 4 and 7 (internal build note omitted)
