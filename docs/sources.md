# Sources

Every external source cited in the workshop's concept modules ([M1](concepts/01-when-to-fine-tune.md), [M2](concepts/02-training-types-and-where-they-run.md), [M3](concepts/03-governance-and-risk.md), [Reading the evidence](concepts/04-reading-the-evidence.md), [glossary](concepts/glossary.md)) and the [diagram specs](images/diagram-specs.md), grouped by type. All were opened on **10 December 2026**. Lab guides keep their own Sources lists and add to this page as they are written.

Only public sources are used. Microsoft-internal material is not cited anywhere in this repository.

## Microsoft Learn: fine-tuning

- [Training in Microsoft Foundry (fine-tuning overview)](https://learn.microsoft.com/azure/foundry/fine-tuning/overview): approaches, methods, training types, deployment options, supported models, regions, challenges. Sections used: [training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types), [supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models).
- [Supervised fine-tuning (SFT) how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Direct preference optimization (DPO) how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-direct-preference-optimization)
- [Reinforcement fine-tuning (RFT) how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Data generation (preview)](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation)
- [Programmed Training overview (preview)](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/overview)
- [Programmed Training quickstart (preview)](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/quickstart)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Customizing LLMs (classic portal)](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/customizing-llms)
- [Fine-tuning considerations (classic portal)](https://learn.microsoft.com/azure/foundry-classic/openai/concepts/fine-tuning-considerations)

## Microsoft Learn: deployment, hosting and models

- [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
- [Foundry Models sold by Azure](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure): the untuned gpt-oss-20b is listed "via managed compute and Foundry Local" (page updated 24 November 2026, checked 11 December 2026)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Deploy models on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Manage quota](https://learn.microsoft.com/azure/foundry/openai/how-to/quota) and [quotas and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits)
- [Microsoft Foundry portal](https://ai.azure.com)
- [Fireworks models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/how-to/fireworks/fireworks-model-catalog)
- [MAI-Thinking](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)
- [Microsoft-Decision](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Model deprecations and retirements (lifecycle policy)](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements)

## Microsoft Learn: agents and evaluation

- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Evaluate generative AI apps](https://learn.microsoft.com/azure/foundry/how-to/evaluate-generative-ai-app)
- [View evaluation results](https://learn.microsoft.com/azure/foundry/how-to/evaluate-results)

## Microsoft Learn: governance, security and pricing

- [Data, privacy and security for Models sold by Azure](https://learn.microsoft.com/azure/foundry/responsible-ai/openai/data-privacy)
- [Safety evaluation of fine-tuned models (preview)](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning-safety-evaluation)
- [Harm categories and severity levels](https://learn.microsoft.com/azure/foundry/openai/concepts/content-filter-severity-levels)
- [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry)
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices) and the [MAI Models query for East US 2](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/)
- [Microsoft Foundry Models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/). Managed Compute prices load dynamically; the workshop's GPU-hour figure is a portal estimate from our test subscription

## Microsoft announcements

- [Foundry fine-tuning: open-source model expansion, MAI-Code and shared multi-LoRA (Tech Community, October 2026)](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/foundry-fine-tuning-open-source-model-expansion-mai-code-and-shared-multi-lora-d/4565915)
- [From fine-tuning to shared serving: multi-LoRA deployment on Managed Compute (Tech Community, 23 October 2026)](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/from-fine-tuning-to-shared-serving-multi-lora-deployment-on-foundry-managed-comp/4565959)
- [RL infrastructure in Foundry (Tech Community, 9 December 2026)](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/rl-infrastructure-in-foundry-own-your-intelligence/4580110)
- [Introducing MAI-Code 2 and MAI-Code 2 Flash (Microsoft AI, 17 November 2026)](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/)
- [Microsoft AI custom models](https://microsoft.ai/models/custom-models/)
- [GitHub changelog: upcoming deprecation of MAI-Code-1.1-Flash in Copilot (17 November 2026)](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)

## Reference code (MIT), pinned at commit 295bda3

- [microsoft-foundry/fine-tuning @ 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6)
- [RFT countdown notebook](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Teacher-student basics notebook](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/05-data-and-distillation/01-teacher-student-basics)
- [Programmed Training supported models](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/supported_models.md)
- [Programmed Training deployment and inference](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/deployment-and-inference.md)
- [tool_ner_rl recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl)
- [Agentic RFT](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/04-agentic-rft)

## Regulation and supervisory guidance

- [SR 11-7, Guidance on Model Risk Management (4 April 2011)](https://www.federalreserve.gov/boarddocs/srletters/2011/sr1107.htm). Note: the URL in the plan (`/supervisionreg/srletters/sr1107.htm`) returned 404 on 10 December 2026.
- [SR 26-2, Revised Guidance on Model Risk Management (17 April 2026)](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm), which supersedes SR 11-7, and the [revised guidance text](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)
- [Reg E, 12 CFR 1005.11, procedures for resolving errors](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [Reg E, 12 CFR 1005.2, definitions (business day)](https://www.consumerfinance.gov/rules-policy/regulations/1005/2/), used for the Lab 3A business-day count
- [Reg Z, 12 CFR 1026.13, billing error resolution](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [US federal holidays (OPM)](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/), the holiday dates the Lab 3A clocks skip
- [Reg X, 12 CFR 1024.35, error resolution procedures](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/)
- [FCA PS25/19, Improving the complaints reporting process (December 2025)](https://www.fca.org.uk/publication/policy/ps25-19.pdf)
- [EU AI Act, Regulation (EU) 2024/1689, Official Journal text (12 July 2024)](https://data.europa.eu/eli/reg/2024/1689/oj), the primary source for the Annex III points 5(b) and 5(c) quotes, and an [unofficial reader site for Annex III](https://artificialintelligenceact.eu/annex/3/) that is easier to browse
- [CFPB complaint database release notes](https://cfpb.github.io/api/ccdb/release-notes.html)

## Statistics

- [FDA guidance, Non-Inferiority Clinical Trials (November 2016)](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/non-inferiority-clinical-trials), which explains how to choose a non-inferiority margin and test against it; the trigger 2 quality test in the concept modules uses the same idea

## Model licences and terms

- [Microsoft Product Terms for Azure](https://www.microsoft.com/licensing/terms/productoffering/MicrosoftAzure/MCA). Did not load on 10 December 2026; wording UNVERIFIED, for Legal to confirm.
- [gpt-oss-20b model card (Apache-2.0)](https://huggingface.co/openai/gpt-oss-20b)
- [Llama 3.3 Community License](https://www.llama.com/llama3_3/license/)
- [Muse-Glimmer-30B model card](https://huggingface.co/meta-models/Muse-Glimmer-30B)
- [Banking77 dataset (CC BY 4.0)](https://huggingface.co/datasets/PolyAI/banking77)
- [ACORD forms FAQ](https://www.acord.org/forms-pages/acord-forms/forms-faq)

## Workshop evidence (this repository)

- [Model catalog snapshot from our test subscription, East US 2, 10 December 2026](../evidence/t4-catalog-snapshot-eastus2.json)
- [Verification log](../evidence/CHECKS.md)
- [Fixture evidence pack (illustrative, no model claim)](../evidence/fixture/scorecard.md)
- [Harness statistics](../harness/fsi_ft/stats.py)
- [Data README](../data/README.md) and [taxonomy sources](../data/taxonomies/SOURCES.md)
- Workshop plan (internal build note omitted)
