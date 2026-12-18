# M3. Governance and risk clinic

Level 200. Session M3 on Day 2 (45 minutes), for builders, risk, compliance, legal and model-risk teams. Read [M1](01-when-to-fine-tune.md), [M2](02-training-types-and-where-they-run.md) and [Reading the evidence](04-reading-the-evidence.md) first.

This is a clinic: short input, then discussion of your own workflows. It is not legal advice. Every point marked **for Legal** or **for model risk** is a question for your own specialists.

**You will be able to:**

1. Map a before/after evidence pack to model-risk validation language.
2. Explain where fine-tuning data and weights go for each training tier and deployment option.
3. List the terms and licence questions to settle before an MVP.
4. Plan for model retirement and retraining.
5. Describe the safety evaluation that runs on fine-tuned models, and its limits.
6. Name the regulatory hooks in the workshop's workflows, and why the labs assist people rather than decide.

**Verified on 10 December 2026.** Regulations, terms and lifecycle dates change. Check again before every delivery.

## 1. Model-risk evidence mapped to SR 11-7

### What changed in 2026

[SR 11-7](https://www.federalreserve.gov/boarddocs/srletters/2011/sr1107.htm) was the US banking agencies' model risk management guidance from April 2011. On 17 April 2026, [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) "supersedes and replaces SR letter 11-7". Three points from the [revised guidance](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm) matter here:

- "Generative AI and agentic AI models are novel and rapidly evolving. As such, they are not within the scope of this guidance." It adds that a firm's own risk management and governance practices should guide what governance is appropriate.
- It "does not set forth enforceable standards or prescriptive requirements".
- It "is expected to be most relevant to banking organizations with over $30 billion in total assets".

So no US banking guidance requires the mapping below for a fine-tuned language model. Many firms still use this validation vocabulary for AI. **For model risk:** confirm which internal standard your firm applies to generative AI.

### The mapping

The revised guidance keeps the familiar validation components: conceptual soundness, outcomes analysis, ongoing monitoring, and "effective challenge" by "objective experts" ([revised guidance](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)). It also says that when vendor models "are customized to fit a banking organization's specific business needs", sound practice involves "documenting, justifying, and evaluating adjustments made to customize the model" ([same page](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)). Fine-tuning a vendor's base model is that kind of customization.

| Validation component | What the guidance asks, in plain words | Where the workshop provides evidence |
|---|---|---|
| **Conceptual soundness** | Is the design sound, and are the choices of data, assumptions and method documented? | The ladder decision ([M1](01-when-to-fine-tune.md)); the task contract with schema and UNKNOWN rule (workshop plan, Lab 1 (internal build note omitted)); data provenance READMEs ([data README](../../data/README.md)); base model, hyperparameters and job IDs in `manifest.json` (workshop plan, section 7 (internal build note omitted)) |
| **Outcomes analysis** | Compare model outputs with real outcomes, against the model's purpose | The scorecard: base versus tuned on the same frozen test set, paired 95% interval, realistic set beside synthetic, per-class or per-field deltas, examples of wins and regressions ([Reading the evidence](04-reading-the-evidence.md)) |
| **Ongoing monitoring** | Keep checking that the model performs as intended | Re-score the frozen test set and a fresh realistic sample on a schedule; watch guard metrics; track base-model retirement dates (section 5) |
| **Effective challenge** | Critical review by independent, qualified people who can force changes | An independent reviewer reads the evidence pack and the decision record; the capstone records risks and owners (workshop plan, Capstone (internal build note omitted)) |
| **Customized vendor models** | Document, justify and evaluate the adjustments | Training data hashes, hyperparameters, grader settings and the before/after comparison with the untuned base model (workshop plan, section 7 (internal build note omitted)) |

**Gaps the workshop does not close:** a human-written gold set (agents may not mark anything as human gold), 500 to 1,000 test items with a margin agreed in advance, and live monitoring (workshop plan, sections 7 and 8 (internal build note omitted)).

## 2. Data handling and residency

### What Microsoft says about fine-tuning data

From the [data privacy page](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy), written for Models sold by Azure:

- Training data is "NOT available to other customers", "NOT available to OpenAI or other providers", and "NOT used to train any generative AI foundation models without your permission or instruction".
- Stored training data "is stored at rest in the Foundry resource in the customer's Azure tenant, within the same geography as the resource", is "always encrypted at rest" with AES-256 by default, with a customer-managed key option, and "can be deleted by the customer at any time".
- "Fine-tuned models are exclusively available to the customer whose data was used to create the fine-tuned model, are encrypted at rest (when not deployed for inferencing), and can be deleted by the customer at any time."
- The page warns: "Models or features in preview might not support all of the above conditions." Several models in this workshop are preview ([M2, model lanes](02-training-types-and-where-they-run.md#5-model-lanes)).
- Abuse monitoring may review samples of prompts and completions, by automated means and by human reviewers as necessary. The page also announces that, "for models made available on or after November 1, 2026, Modified Abuse Monitoring will no longer be available", from a date still to be announced. **For risk and Legal:** check the current abuse-monitoring terms before real data.

### Where data and weights go

| Choice | Where data or weights can go | Source |
|---|---|---|
| Standard training | Stays in your resource's region; "guarantees for data residency" | [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) |
| Data Zone training | Inside the data zone; "only the US data zone is currently supported" | [Same page](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) |
| Global training | "Data and weights are copied to the region where training occurs" | [Same page](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) |
| Developer training | "No guarantees for data residency" | [Same page](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types) |
| Global Standard deployment | "Custom model weights might temporarily be stored outside the resource's geography" | [Same page](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) |
| Developer deployment | No data-residency guarantee | [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types) |
| Managed Compute | Global, or Data Zone (US or EU) | [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview) |

**What this means for an EU or UK team.** In this workshop, the GA open-weight models (gpt-oss-20b, Qwen3-32B, Llama-3.3-70B-Instruct) train on Global or the US Data Zone. The preview open-weight models (gpt-oss-120b, Qwen3.8-27B, Qwen3.6-35B-A3B, Muse-Glimmer-30B) and MAI-Code-1.1-Flash train on Global or Developer ([fine-tuning overview, supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). Developer training for the preview open-weight models is still UNVERIFIED in our test subscription ([M2, model lanes](02-training-types-and-where-they-run.md#5-model-lanes)). None of these tiers guarantees that training data stays inside the EU or UK. That is why the workshop uses synthetic data only (workshop plan, section 13 (internal build note omitted)). **For Legal and data protection:** agree the MVP's residency approach before any real data is used.

### Access control

Fine-tuning needs data-plane and control-plane permissions. Learn: "Deploying a fine-tuned model is a control plane permission." The only single built-in role with both is **Foundry Owner**; alternatively, combine **Foundry User** with **Foundry Account Owner** ([Foundry RBAC](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry)). The SFT how-to asks for "the Foundry User role for training, or the Foundry Owner role if you also deploy the fine-tuned model" ([SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)). Give participants the least privilege that lets them complete the labs.

## 3. Terms and model licences

### Using model outputs as training data (for Legal)

The Microsoft Product Terms restrict using a Microsoft generative AI service to create synthetic training data for models with "substantially similar functionality", and include a carve-out for fine-tuning certain models in Microsoft Foundry. We could not load the live [Product Terms site](https://www.microsoft.com/licensing/terms/productoffering/MicrosoftAzure/MCA) on 10 December 2026, so the exact current wording is **UNVERIFIED**. **For Legal:** confirm the current restriction and the fine-tuning carve-out before any MVP uses model outputs as training data.

Until Legal confirms, this workshop follows a stricter rule (workshop plan, rejected options (internal build note omitted)):

- Labels are generated by code ([data README](../../data/README.md)).
- Paraphrase, if used, comes only from gpt-oss-120b, which is Apache-2.0.
- Proprietary models (for example gpt-6-astra or MAI-Thinking-1) are evaluation comparators only. Their outputs are never training data.

### Model licences

| Model | Licence | Points to check | Source |
|---|---|---|---|
| gpt-oss-20b, gpt-oss-120b | Apache-2.0 | A short usage policy applies | [gpt-oss-20b model card](https://huggingface.co/openai/gpt-oss-20b) |
| Llama-3.3-70B-Instruct | Llama 3.3 Community License | Services with over 700 million monthly active users need a separate licence; "Built with Llama" attribution; a model built with it that you distribute or make available must have a name starting with "Llama" | [Llama 3.3 licence](https://www.llama.com/llama3_3/license/) |
| Muse-Glimmer-30B | Apache-2.0, per its model card; a separate usage policy applies | **For Legal:** confirm the licence that applies to the Microsoft Foundry offering | [Muse-Glimmer-30B model card](https://huggingface.co/meta-models/Muse-Glimmer-30B) |
| Qwen models | Check the model card | UNVERIFIED in this module | |
| MAI and OpenAI models | Microsoft Product Terms | See above | [Product Terms](https://www.microsoft.com/licensing/terms/productoffering/MicrosoftAzure/MCA) |

### Data licences

- Banking77 (Lab 0) is CC BY 4.0, so attribution is required ([Banking77](https://huggingface.co/datasets/PolyAI/banking77)).
- CFPB complaint narratives were removed in September 2026, so the workshop uses only the CFPB product and issue taxonomy ([CFPB release notes](https://cfpb.github.io/api/ccdb/release-notes.html)).
- ACORD forms need a licence, so none are used ([ACORD FAQ](https://www.acord.org/forms-pages/acord-forms/forms-faq)).
- Taxonomy sources and their licences are listed in [data/taxonomies/SOURCES.md](../../data/taxonomies/SOURCES.md).

## 4. Safety evaluation of fine-tuned models

Microsoft Foundry runs a safety evaluation on fine-tuning, in two stages ([safety evaluation](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation), preview):

1. **Training data.** "Your training data is evaluated automatically within your data import job." If harmful content is found, the training job fails.
2. **The tuned model.** "The model is evaluated automatically within your fine-tuning job." If it fails, "you're informed that your model isn't available for deployment".

Key facts:

- The thresholds "are set to predefined thresholds and can't be modified by customers" ([same page](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation)).
- "If the fine-tuning job fails due to the detection of harmful content in training data, you won't be charged" ([same page](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation)).
- The categories follow the content-filter harm categories: hate, sexual, violence and self-harm ([harm categories](https://learn.microsoft.com/azure/foundry/openai/concepts/content-filter-severity-levels)).
- "Only the resulting assessment (deployable or not deployable) is logged" ([data privacy](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy)).
- The page does not say which models it covers. Coverage for the open-weight and MAI models in this workshop is **UNVERIFIED**.

**Its limits.** It checks for harmful content. It does not check that your extractor is accurate, fair or within policy. Learn: "Keep application-level safety controls and evaluate the final serving runtime" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). On Managed Compute, built-in content safety filters are not in the data path ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)), so you add your own.

## 5. Lifecycle and retraining

### How models retire

Learn's [lifecycle policy](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements) defines the stages Preview, GA, Legacy (optional), Deprecated and Retired.

- **Deprecated** means "no longer available to new customers". Whether you are an existing customer is judged per subscription: has this subscription "ever deployed the specific model version"?
- **Retired** means all inference requests return `410 Gone`.
- **Notice:** at least 60 days before a GA model retires, and at least 30 days for a preview model. "Retirement dates aren't extendable."
- **Fine-tuned models retire in two phases, training and deployment.** "Unless explicitly stated, training retires no earlier than the base model retirement date." After training retires, "previously trained models remain available for deployment" until deployment retirement.

### Dates that affect this workshop

| Model | Status | Training retires | Deployment retires | Source |
|---|---|---|---|---|
| gpt-4.1, gpt-4.1-mini | Deprecated | No earlier than 2027-04-14 (existing customers only*) | 2027-10-14 | [Retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| gpt-4.1-nano | Deprecated | No earlier than 2027-04-14 (existing customers only*) | 2028-04-13 | [Same page](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| gpt-4o (2024-08-06), gpt-4o-mini (2024-07-18) | Deprecated | No earlier than 2027-04-01 (existing customers only*) | 2027-10-01 | [Same page](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| o4-mini (2025-04-16) | Deprecated; the base model retirement date, 2026-11-19, has passed | The two Learn pages differ. Schedule: no earlier than 2027-05-19. Lifecycle page: no earlier than 2027-04-16. Both for existing customers only* | Schedule: 2027-11-19 (the catalog we observed in our test subscription agrees). Lifecycle page: 2027-10-16. **Plan on the earlier dates** | [Schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule), [lifecycle](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements), [Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json) |
| Llama-3.3-70B-Instruct | GA; base model retires 2027-02-03 | | | [Schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| gpt-oss-120b | GA; base model retires 2027-09-15 | | | [Schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| Ministral-3B | Retirement date 2026-12-09 | | | [Schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) |
| MAI-Code-1.1-Flash | Preview. Inference retirement date 2026-12-09 in the catalog we observed on 10 December 2026; on 14 December 2026 the catalog showed **2027-02-09** instead ([platform status](../platform-status.md), [M2, MAI facts](02-training-types-and-where-they-run.md#mai-facts-to-teach)). Recheck before a delivery | Fine-tuning retirement date 2027-12-09 in the catalog we observed | | [Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json) |

\* Learn's footnote: "For existing customers only. Otherwise, training retirement occurs at base model retirement" ([retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)). For a new subscription, training on these models ends when the base model retires. For o4-mini that date, 2026-11-19, has already passed.

### Plan for retraining

Learn lists the reasons: fine-tuning "may need to be repeated whenever the data is updated, or when an updated base model is released" ([fine-tuning considerations](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)), and you should "reassess quality as task data changes or a base model approaches retirement" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)). Add taxonomy changes too, for example a new complaint category or merchant code.

What carries over, and what does not:

- **Portable:** the training data, the frozen test set, the harness and the evidence standard. Re-run them on a new base model and compare.
- **Not portable:** adapters and tuned weights. Learn: "An adapter isn't interchangeable across similarly named base models" ([fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)).

## 6. Regulatory hooks

The workflow labs touch real rules. In every lab, **deterministic code** computes deadlines and flags, and **people** make the decisions (workshop plan, Lab 3 (internal build note omitted)).

| Rule | What it requires (summary) | Where it appears | How the workshop handles it |
|---|---|---|---|
| [Reg E, 12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/) | Consumer notice within 60 days of the statement; investigate within 10 business days, or up to 45 days with provisional credit within 10 business days | Lab 3A dispute intake; Lab 3C notice flags | Code computes the clocks; the model only extracts dates and facts |
| [Reg Z, 12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/) | Notice within 60 days; acknowledge within 30 days; resolve within two complete billing cycles, and no later than 90 days | Lab 3A; Lab 3C | Same |
| [Reg X, 12 CFR 1024.35](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/) | Acknowledge a notice of error within five days. The general rule is to respond within 30 days, with a possible 15-day extension. All these days exclude "legal public holidays, Saturdays, and Sundays". Shorter clocks, with no extension, apply to payoff-balance errors (seven days) and to some foreclosure errors (before the foreclosure sale or within 30 days, whichever is earlier) | Lab 3C notice flags | Escalate-only flag; never suppressed |
| [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf) | Improving the complaints reporting process: a consolidated complaints return, with first submissions from 1 July 2027 | Lab 2 and 3C, UK slice of the complaint taxonomy | Coding assists reporting; people own the return |
| [EU AI Act, Annex III](https://data.europa.eu/eli/reg/2024/1689/oj) point 5(b) | High-risk: AI "to evaluate the creditworthiness of natural persons or establish their credit score", except AI used "for the purpose of detecting financial fraud" | Out of scope | No lab scores credit |
| [EU AI Act, Annex III](https://data.europa.eu/eli/reg/2024/1689/oj) point 5(c) | High-risk: AI "for risk assessment and pricing in relation to natural persons in the case of life and health insurance" | Out of scope | No lab prices insurance |

The EU AI Act links go to the Official Journal text of [Regulation (EU) 2024/1689](https://data.europa.eu/eli/reg/2024/1689/oj), published on 12 July 2024. The quoted Annex III wording was checked against it on 10 December 2026. An [unofficial reader site](https://artificialintelligenceact.eu/annex/3/) is easier to browse, but quote the Official Journal. **For Legal:** confirm how these points apply to your use cases.

**The line the workshop does not cross.** No model decides credit, underwriting, pricing, claims, AML or sanctions outcomes. Money movement, trade or instruction changes, and claim or credit outcomes are never automated (workshop plan, non-goals and Lab 3 guardrails (internal build note omitted)).

## 7. Running the clinic (45 minutes)

| Minutes | Activity |
|---|---|
| 0 to 10 | Walk sections 1 and 2 with one team's Lab 1 evidence pack on screen |
| 10 to 20 | Teams list, for one workflow step, where its real data would be trained and served, and who must approve that |
| 20 to 30 | Terms and licences: which models and data sources would an MVP use, and what must Legal confirm? |
| 30 to 40 | Lifecycle: what is the retraining trigger and owner for the step? |
| 40 to 45 | Each team adds three risks with owners to its capstone decision record (workshop plan, Capstone (internal build note omitted)) |

## 8. Self-check

1. A model-risk reviewer asks where the "outcomes analysis" is. Which files in the evidence pack do you show?
2. A UK insurer wants to fine-tune gpt-oss-20b on real claims notes. What two facts from section 2 must its data protection team review?
3. Your tuned model's base is deprecated. You already deployed it from this subscription. What can you still do, and what should you plan?

*Answers: (1) `scorecard.md` with the paired interval and the realistic set, the per-class or per-field charts, and `examples.md`. (2) Training runs only on Global (data and weights copied to where training runs) or the US Data Zone; and the tuned model serves on Global Standard, where weights may be stored outside the geography. (3) You remain an existing customer for that version until retirement, but plan retraining on a supported base model, re-running the same frozen test set and evidence standard.*

## Sources

- Supervisory guidance: [SR 11-7 (2011)](https://www.federalreserve.gov/boarddocs/srletters/2011/sr1107.htm) · [SR 26-2 (17 April 2026)](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) · [Revised guidance on model risk management](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)
- Microsoft Learn: [Data privacy](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy) · [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview) · [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types) · [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview) · [Foundry RBAC](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry) · [SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning) · [Safety evaluation of fine-tuned models](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation) · [Harm categories](https://learn.microsoft.com/azure/foundry/openai/concepts/content-filter-severity-levels) · [Lifecycle policy](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements) · [Retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) · [Fine-tuning considerations (classic)](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)
- Terms and licences: [Microsoft Product Terms](https://www.microsoft.com/licensing/terms/productoffering/MicrosoftAzure/MCA) (did not load on 10 December 2026) · [gpt-oss-20b model card](https://huggingface.co/openai/gpt-oss-20b) · [Llama 3.3 licence](https://www.llama.com/llama3_3/license/) · [Muse-Glimmer-30B model card](https://huggingface.co/meta-models/Muse-Glimmer-30B)
- Data: [Banking77](https://huggingface.co/datasets/PolyAI/banking77) · [CFPB release notes](https://cfpb.github.io/api/ccdb/release-notes.html) · [ACORD FAQ](https://www.acord.org/forms-pages/acord-forms/forms-faq) · [taxonomy sources](../../data/taxonomies/SOURCES.md)
- Regulation: [Reg E, 12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/) · [Reg Z, 12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/) · [Reg X, 12 CFR 1024.35](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/) · [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf) · [EU AI Act, Regulation (EU) 2024/1689, Official Journal text](https://data.europa.eu/eli/reg/2024/1689/oj) · [EU AI Act, Annex III (unofficial reader)](https://artificialintelligenceact.eu/annex/3/)
- Workshop: plan (internal build note omitted) · [Catalog snapshot from our test subscription](../../evidence/t4-catalog-snapshot-eastus2.json) · [data README](../../data/README.md)
