---
sidebar_position: 4
title: "UC4 Settlement-exception intake"
description: "Extract fields from settlement status messages and custodian emails and propose a break reason; field comparison and routing stay in rules."
---

# UC4 Settlement-exception intake

**Track:** Track A.  
**Business problem:** Settlement desks triage breaks from MT and ISO 20022-style messages and emails. Slow triage delays fixes.  
**Measured result:** Round 1, Lab 3B. Synthetic test set (99 messages): ticket correctness +15.2 points (95% CI +4.0 to +27.3), an **improvement**; code accuracy shows no significant difference. Realistic set (7 messages): every interval includes zero, and the tuned extractor returned a schema-valid answer for 4 of 7 against 6 of 7 for the base, a warning sign. [Lab 3B results](../results/lab03b.md). Rounds 2 and 3 are pending.  
**Effort:** Lab 3B ([agenda](../get-started/agenda.md)).  
**Data you need:** Synthetic MT and ISO 20022-style status messages and custodian emails.  
**Model and training lane:** The Lab 1 and Lab 2 fine-tuned models inside a rules workflow.

## Overview

Settlement-exception intake reads MT and ISO 20022-style status messages and custodian emails, extracts the break details, proposes a break reason and routes the exception to the right desk queue.

## Learn

### Why it matters in financial services

Settlement desks triage breaks under time pressure. Slow or wrong triage delays the fix and can turn a timing difference into a failed settlement. Messages follow public formats ([ISO 20022](https://www.iso20022.org/)), but emails and free-text fields are noisy.

### How it works

Ingest, extract, rules, code and route run in sequence, as in UC3. Rules compare the extracted record with the expected settlement instructions; the coder proposes the break reason; routing picks the desk queue.

![Workshop lab architecture: documents flow through ingest, extract, rules, code and route steps, with the fine-tuned extractor and coder called from Microsoft Foundry](repo:docs/images/diagrams/03-workshop-lab-architecture.png)

### Design choices

- **Chosen:** rules compare extracted values with expected instructions.
- **Rejected:** letting the model decide whether a break is real. That comparison is exact and belongs in code.
- **Rejected:** reporting the synthetic improvement alone. The realistic schema-validity drop is shown beside it.

### What good looks like

Critical-field exact match, code accuracy, ticket correctness and schema validity on synthetic and realistic messages, paired base against tuned.

### Time and cost

Lab 3B takes 60 minutes. Cost is tuned inference plus base hosting at USD 3.95 per A100 hour (a portal estimate from our test subscription, UNVERIFIED against the public pricing page) for the hours the shared host runs ([step 8](../labs/lab03b.md#8-price-each-step-and-decide)).

## Do

Run these steps in the lab. Each link opens the exact step, with its four parts: Do this, You should see, What just happened, If it goes wrong.

1. **Check the lab offline.** Follow [this step in the lab](../labs/lab03b.md#1-check-the-lab-offline); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong. Notebook: [read it here](../notebooks/lab03b_settlement/lab03b_settlement_intake.md).
2. **Ingest one message and extract the record.** Follow [this step in the lab](../labs/lab03b.md#2-ingest-look-at-one-case); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
3. **Compare with the expected instructions.** Follow [this step in the lab](../labs/lab03b.md#4-rules-compare-with-the-expected-instructions); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
4. **Compare base and tuned, step by step.** Follow [this step in the lab](../labs/lab03b.md#7-compare-base-and-tuned-step-by-step); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
5. **Price each step and decide.** Follow [this step in the lab](../labs/lab03b.md#8-price-each-step-and-decide); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.

## Check your understanding

1. Why is a drop in schema validity on realistic messages a stop sign?
2. Which comparison must stay in code?
3. What would you need before routing breaks without review?

## Next

[UC5 Complaint and regulatory-notice intake](uc5-complaints.md)

## Learn more

- [Microsoft Foundry fine-tuning overview](https://learn.microsoft.com/azure/foundry/openai/concepts/fine-tuning-considerations)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Reading the evidence](../concepts/04-reading-the-evidence.md) and [all sources](../reference/sources.md)
