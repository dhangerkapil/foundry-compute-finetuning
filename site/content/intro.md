---
slug: /overview
sidebar_position: 1
sidebar_label: Overview
title: Fine-tuning workshop on Microsoft Foundry
description: A hands-on workshop, for any industry, that shows which steps of a business workflow are worth fine-tuning in Microsoft Foundry, with before/after evidence.
---

# Fine-tuning workshop on Microsoft Foundry

A hands-on workshop for any industry. You learn which steps of a business workflow are worth fine-tuning in Microsoft Foundry, and you prove it with before/after numbers. The worked examples use financial-services scenarios (payments, capital markets, banking and insurance), and the same steps apply to your own documents, labels and graders. Sections on Managed Compute and on MAI models are being added.

## Overview

Every fine-tuning lab scores the model you can run without fine-tuning against the model you run after fine-tuning. Both run on the same frozen test set, with the same prompt, and the difference gets a paired 95% confidence interval. An improvement is claimed only when the interval excludes zero. Otherwise the page says **no significant difference**. [Reading the evidence](concepts/04-reading-the-evidence.md) explains how to read these numbers.

All data is synthetic or public. The workshop builds a PoC, not a live system. In the financial-services examples, no model decides credit, underwriting, pricing, claims, AML or sanctions outcomes.

![The workshop's labs and the Microsoft Foundry services they use](repo:docs/images/diagrams/03-workshop-lab-architecture.png)

## Who it is for

| You are | Start with | Then |
|---|---|---|
| A participant | [Setup and readiness](get-started/setup.md), 60 to 90 minutes before the event | [When to fine-tune](concepts/01-when-to-fine-tune.md), then the [labs](/category/labs) in agenda order |
| A facilitator | [Facilitator runbook](facilitator/runbook.md) | [Agenda](get-started/agenda.md), [troubleshooting](facilitator/troubleshooting.md) |
| A business or risk reader | [Reading the evidence](concepts/04-reading-the-evidence.md) | [Capstone worked example](facilitator/capstone-worked-example.md), [governance and risk](concepts/03-governance-and-risk.md) |

## Two example tracks

The labs run in two example tracks of equal depth, both drawn from financial services. Swap in your own industry's documents and labels; the method is the same. Each track builds the same two fine-tuned skills, extraction and coding, and then uses them inside two realistic workflows.

| Track | Documents and messages | Workflow labs |
|---|---|---|
| **Example Track A: payments and markets operations** | Dispute documents, settlement status messages, custodian emails, card descriptors | [3A dispute intake](labs/lab03a.md), [3B settlement exceptions](labs/lab03b.md) |
| **Example Track B: banking and insurance service** | Complaint letters, first notices of loss, commercial submissions, KYC and loan packets | [3C complaints and notices](labs/lab03c.md), [3D claims and submissions](labs/lab03d.md) |

## What you take away

- A decision rule for when fine-tuning is worth it, and when prompting or retrieval is enough ([When to fine-tune](concepts/01-when-to-fine-tune.md)).
- Hands-on experience of supervised fine-tuning and reinforcement fine-tuning in Microsoft Foundry ([Training types and where they run](concepts/02-training-types-and-where-they-run.md)).
- An evidence pack per lab that a model-risk team can read ([Results](/category/results)).
- A priced decision record and a 12-week MVP plan ([capstone template](facilitator/capstone-decision-record.md)).

## Quick start

1. **Prepare your environment.** Follow [setup and readiness](get-started/setup.md).
2. **Learn the concepts.** Read [When to fine-tune](concepts/01-when-to-fine-tune.md) and [Training types](concepts/02-training-types-and-where-they-run.md).
3. **Run the labs.** Start with [Lab 0: evaluate first](labs/lab00.md).
4. **Read the evidence.** Compare your numbers with the [published results](/category/results).

## Learn more

- [Use cases](/category/use-cases)
- [Glossary](concepts/glossary.md)
- [All sources](reference/sources.md)
