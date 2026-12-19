# Agenda: fine-tuning workshop on Microsoft Foundry

This page gives four formats: the full two days, an optional Day 3, a one-day cut and a two-hour executive briefing. All times are local and include breaks. The facilitator's minute-by-minute plan for each session is in the [runbook](facilitator/RUNBOOK.md).

Every format follows the same rule. Nobody waits for training in the room. Models are trained before the event, because one example job in Microsoft Learn took 2 hours 15 minutes ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). Participants still submit their own small job to learn the steps.

## Who should come

| Path | Who | What they do | They need |
|---|---|---|---|
| Observer | Business owners, operations leaders, risk and compliance | Follow the demos, read the evidence packs, complete the capstone | Nothing |
| Builder (default) | Developers, analysts, solution engineers | Run the prepared notebooks cell by cell | An Azure sign-in, and the ability to read basic Python |
| Engineer | ML engineers, data scientists | Also change the data, the settings and the graders, and try the preview lanes | Python and Git |

Pick an example track at the welcome session. **Track A** is payments and capital markets. **Track B** is banking and insurance. Both tracks get the same lab time and the same scorecard (plan, decision D2 (internal build note omitted)).

## Before the event

| When | Who | What |
|---|---|---|
| 3 weeks before | Facilitator and customer admin | Request roles and quota for every team project. See [Module 0](../setup/README.md#1-check-the-project-roles-and-region) for the exact roles and the [RBAC page](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) |
| 72 hours before | Facilitator | Start the pre-training jobs and create the fallback deployments ([runbook, T-72 hours](facilitator/RUNBOOK.md#t-72-hours-pre-train-and-pre-deploy)) |
| 1 day before | Facilitator | Run every pre-check in the [runbook](facilitator/RUNBOOK.md#t-1-day-verify-everything) |
| Self-paced, 60 to 90 minutes | Every participant | [Module 0: setup and readiness](../setup/README.md), then read [When to fine-tune](concepts/01-when-to-fine-tune.md) |

## Day 1: foundations and the two patterns

| Time | Session | Format | Material |
|---|---|---|---|
| 09:00 | Welcome, outcomes, choose Track A or B | Talk | [Runbook](facilitator/RUNBOOK.md#day-1-0900-welcome) |
| 09:20 | **M1 The hill-climbing machine.** The improvement loop, the package as the unit of comparison, rungs, splits and gates, when to train, value measures | Talk and examples | [M1](concepts/m1-hill-climbing-machine.md), [When to fine-tune](concepts/01-when-to-fine-tune.md) |
| 10:05 | **M2 The customization stack.** Training types and tiers, Managed Compute templates and LoRA adapters, Global and Data Zone, the MAI family, the decision tree and a break-even worksheet | Talk and diagrams | [M2](concepts/m2-customization-stack.md), [Training types](concepts/02-training-types-and-where-they-run.md) |
| 11:05 | Break | | |
| 11:20 | **Lab 0 Evaluate first.** Score the model with no fine-tuning, submit a job, compare with the pre-trained tuned model, read the first evidence pack | Hands-on | [Lab 0](labs/lab00.md) |
| 12:30 | Lunch | | |
| 13:15 | **Lab 1 Document-to-data extraction** on your track's documents | Hands-on | [Lab 1](labs/lab01.md) |
| 15:00 | Break | | |
| 15:15 | **Lab 2 Large-taxonomy coding** on your track's label list. Label-space sweep, then the RFT variant as a demo | Hands-on and demo | [Lab 2](labs/lab02.md), [RFT variant](labs/lab02-preview.md) |
| 16:45 | Results wall: each team posts its before/after numbers | Group | [Reading the evidence](concepts/04-reading-the-evidence.md) |
| 17:15 | Close | | |

Lab 0 is planned as 75 minutes in the plan (internal build note omitted) and has a 70-minute slot here. The comparator scores are saved in advance, so show them rather than run them.

## Day 2: workflows, MAI, serving, governance, decision

| Time | Session | Format | Material |
|---|---|---|---|
| 09:00 | Recap of Day 1 evidence | Group | Results wall |
| 09:15 | **Lab 3 workflow labs, in parallel rooms.** Track A: 3A disputes and 3B settlement exceptions. Track B: 3C complaints and notices, 3D claims and submissions | Hands-on | [3A](labs/lab03a.md), [3B](labs/lab03b.md), [3C](labs/lab03c.md), [3D](labs/lab03d.md) |
| 11:15 | Break | | |
| 11:30 | **Lab 4 MAI hill-climb:** MAI-2, reinforcement fine-tuning on MAI-Code-1.1-Flash with its before/after replayed offline, then MAI-3, the MAI code-repair agent climb, as a demo | Hands-on and demo | [MAI-2](mai/mai-02-fine-tune-mai-code-with-rft.md), [MAI-3](mai/mai-03-mai-agent-hill-climb.md), [Lab 4, the first run](labs/lab04.md) |
| 12:30 | Lunch | | |
| 13:15 | **Lab 5 Serving choices:** the deployment with no fine-tuning, the Developer deployment, Managed Compute and adapters, and the cost break-even | Hands-on and demo | [Lab 5](labs/lab05.md) |
| 14:15 | **M3 Governance and risk clinic** | Talk and discussion | [M3](concepts/03-governance-and-risk.md) |
| 15:00 | Break | | |
| 15:15 | **Capstone:** a priced decision record and MVP plan for each team | Team work | [Template](capstone/decision-record.md), [worked example](capstone/worked-example.md) |
| 16:30 | Readouts and next steps | Group | |
| 17:00 | Close | | |

In Lab 3, each team runs one workflow lab and reads the other lab's evidence pack. A team that finishes early runs the second lab. The last 15 minutes of each lab read its hosted agent hill-climb: the same workflow run as a Microsoft Foundry hosted agent and improved one measured step at a time, from the saved gate reports. Deploying and measuring a rung is facilitator-only or optional ([runbook](facilitator/RUNBOOK.md#both-tracks-the-hosted-agent-hill-climb)).

Lab 4 has 60 minutes. Teams run MAI-2's offline notebook (45 minutes), then the facilitator shows MAI-3's results as a 15-minute demo. [MAI-1](mai/mai-01-meet-the-mai-models.md) is optional reading before the session. The [Lab 4 guide](labs/lab04.md) records the first MAI fine-tuning run and is background for MAI-2.

## Optional Day 3: preview lanes for the Engineer path

Run Day 3 only when the preview access is approved for the delivery project. Check access the week before ([runbook](facilitator/RUNBOOK.md#optional-day-3-preview-lanes)).

| Time | Session | Material |
|---|---|---|
| 09:00 | Programmed Training (preview) with the tool_ner_rl recipe, applied to FSI extraction ([quickstart](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/quickstart), [recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl)) | [Day 3 guide](labs/day03-preview.md) |
| 11:00 | Break | |
| 11:15 | DPO and LLM-judge reinforcement recipes ([DPO how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization)) | [Day 3 guide](labs/day03-preview.md) |
| 12:30 | Lunch | |
| 13:15 | Agentic RFT ([reference repo](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/04-agentic-rft)) | Reference repo |
| 14:45 | The legacy OpenAI lane, for subscriptions that still qualify ([retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)) | [M2, model lanes](concepts/02-training-types-and-where-they-run.md#5-model-lanes) |
| 15:30 | Close | |

## One-day cut

Use this when the customer can give only one day. Track choice still applies.

| Time | Session | Material |
|---|---|---|
| 09:00 | Welcome and track choice | |
| 09:15 | M1 and M2, condensed: the ladder, the two triggers, the decision tree and the model lanes | [M1](concepts/m1-hill-climbing-machine.md), [M2](concepts/m2-customization-stack.md) |
| 10:15 | Break | |
| 10:30 | Lab 0 Evaluate first | [Lab 0](labs/lab00.md) |
| 11:45 | Lunch | |
| 12:30 | Lab 1 **or** Lab 2. The team chooses: extraction or coding | [Lab 1](labs/lab01.md), [Lab 2](labs/lab02.md) |
| 14:15 | Break | |
| 14:30 | Lab 4 as a demo: MAI reinforcement fine-tuning and the MAI landscape | [MAI-2](mai/mai-02-fine-tune-mai-code-with-rft.md), [MAI-1](mai/mai-01-meet-the-mai-models.md) |
| 15:00 | Capstone, shortened to the decision table and the MVP thresholds | [Template](capstone/decision-record.md) |
| 16:00 | Readouts and close | |

## Two-hour executive briefing

No hands-on work. The facilitator drives every demo from saved evidence.

| Minutes | Session | Material |
|---|---|---|
| 0 to 25 | M1: when fine-tuning pays, and when prompting, retrieval or [Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview) is enough | [M1](concepts/m1-hill-climbing-machine.md), [When to fine-tune](concepts/01-when-to-fine-tune.md) |
| 25 to 60 | A live before/after evidence demo: open a scorecard, read the paired interval, then show one workflow's priced decision | [Reading the evidence](concepts/04-reading-the-evidence.md), [Lab 3A evidence](../evidence/lab03a/README.md) |
| 60 to 80 | MAI: what is self-service today, what goes through an engagement | [MAI-1](mai/mai-01-meet-the-mai-models.md), [MAI-2](mai/mai-02-fine-tune-mai-code-with-rft.md), [M2 MAI facts](concepts/02-training-types-and-where-they-run.md#mai-facts-to-teach) |
| 80 to 105 | The decision framework: the capstone record, governance and the 12-week MVP | [Worked example](capstone/worked-example.md), [M3](concepts/03-governance-and-risk.md) |
| 105 to 120 | Questions and next steps | |

## Sources

- Workshop plan, sections 2, 5 and 6 (internal build note omitted)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry)
- [Programmed Training quickstart](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/quickstart)
- [DPO how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Reference repo microsoft-foundry/fine-tuning at commit 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6)
