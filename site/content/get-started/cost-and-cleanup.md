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
- The [Lab 4 cost model](../labs/lab04-cost-model.md) and the [Lab 5 break-even calculator](../labs/lab05.md) show the arithmetic with dated figures.

## Clean up

:::warning[Delete what you create]

Hosted deployments of tuned models bill while they exist. Delete every deployment you created as soon as you finish the lab. Each lab guide ends with its clean-up step.

:::

## Learn more

- [Training types and where they run](../concepts/02-training-types-and-where-they-run.md)
- [All sources](../reference/sources.md)
