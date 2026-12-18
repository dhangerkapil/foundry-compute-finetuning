---
sidebar_position: 3
title: Cost and clean-up
description: What the workshop costs to run, where the rates come from, and how to delete what you create.
---

# Cost and clean-up

**Time:** 10 minutes to read  
**Estimated cost:** depends on your region, quota and how many labs you run. See the dated rates below.  
**Prerequisites:** [setup and readiness](setup.md)

## Overview

Fine-tuning has three cost parts: training, hosting the tuned model, and inference. Each lab page states the cost of its own run. Prices change, so check the live rate sources before you run a lab.

## Where the rates come from

- [Microsoft Foundry Models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
- The [Lab 4 cost model](../mai/lab04-cost-model.md) and the [Lab 5 break-even calculator](../managed-compute/lab05-serving-choices.md) show the arithmetic with dated figures.

## What the reference run cost

The team that built this workshop ran the labs, several training rounds and repeated evaluations in one Azure resource group from 10 to 17 December 2026 (round 3 and some evaluations were time-boxed before completion). Afterwards it ran one Cost Management query (actual cost, USD), grouped by resource and meter. Cost Management can lag by about a day, so the last day may be understated.

| Lane | Actual cost (USD) |
|---|---:|
| Serverless fine-tuning, gpt-oss-20b (training, tuned-model hosting, inference) | 1,209.79 |
| MAI reinforcement fine-tuning, MAI-Code-1.1-Flash (training, hosting, inference) | 994.01 |
| Other preview training | 230.26 |
| Managed Compute GPU hours (open-model targets and LoRA adapters) | 96.00 |
| Hosted agents (Lab 3 and MAI-3 agents) | 82.64 |
| Serverless inference: base models, comparators and graders | 71.25 |
| Other (text analytics records, logs, registries, key vault) | 20.90 |
| **Billed on workshop-only meters** | **2,704.84** |
| Shared frontier deployments (workshop share unresolved) | 0 to 100.50 |
| **Workshop total, billed** | **2,704.84 to 2,805.34** |

This is the cost of building the evidence: several training rounds, hyperparameter sweeps and repeated held-out evaluations. A participant who runs each lab once spends far less; each lab page states the cost of its own run. The shared frontier deployments also served work outside the workshop, and billing does not separate the two, so the workshop's share of those meters is shown as a range rather than estimated. Source: [cost reconciliation receipt](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/main/evidence/v2/t97/cost-reconciliation.md).

## Clean up

:::warning[Delete what you create]

Hosted deployments of tuned models bill while they exist. Delete every deployment you created as soon as you finish the lab. Each lab guide ends with its clean-up step.

:::

## Learn more

- [Training types and where they run](../concepts/02-training-types-and-where-they-run.md)
- [All sources](../reference/sources.md)
