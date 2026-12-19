---
sidebar_position: 5
title: "UC5 Complaint and regulatory-notice intake"
description: "Extract complaint issues with quoted evidence and code product and issue; notice flags and clocks are escalate-only rules."
---

# UC5 Complaint and regulatory-notice intake

**Track:** Track B.  
**Business problem:** Complaint teams must code complaints consistently and spot regulatory notices without missing a clock.  
**Measured result:** Round 1, Lab 3C. Synthetic test set: ticket exact reference agreement +0.61 (95% CI +0.51 to +0.71) and all-fields exact match +0.82 (+0.73 to +0.90), **improvements**. Realistic set: **no significant difference** on every measure (for example all-fields exact match -0.17, -0.50 to 0.00). [Lab 3C results](../results/lab03c.md). Rounds 2 and 3 are pending.  
**Effort:** Lab 3C ([agenda](../get-started/agenda.md)).  
**Data you need:** Synthetic complaints, the CFPB taxonomy and an [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf) slice.  
**Model and training lane:** The Lab 1 and Lab 2 fine-tuned models inside a rules workflow.

## Overview

Complaint intake extracts the complaint facts, with an evidence quote for each issue, flags regulatory notices, starts the right clocks, codes the product and issue, and routes the case.

## Learn

### Why it matters in financial services

Complaint teams must code consistently and never miss a notice or a clock. Public taxonomies set the codes ([CFPB complaint data](https://www.consumerfinance.gov/data-research/consumer-complaints/)) and UK rules set expectations for handling ([FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)).

### How it works

The Track B extractor and coder from Labs 1 and 2 run inside the workflow. Every extracted issue carries a verbatim evidence quote from the letter. The other fields (customer, account, product, dates, amount and desired outcome) are plain values without quotes. Rules raise notice flags and compute clocks; the coder proposes product and issue; routing picks the queue. The guided path replays saved base and tuned runs, so it makes no model calls.

![Workshop lab architecture: documents flow through ingest, extract, rules, code and route steps, with the fine-tuned extractor and coder called from Microsoft Foundry](repo:docs/images/diagrams/03-workshop-lab-architecture.png)

### Design choices

- **Chosen:** an evidence quote on every extracted issue, checked by code against the letter. Scalar fields such as the amount or the complaint date carry no quote.
- **Rejected:** free-text summaries. They cannot be checked line by line.
- **Rejected:** headlining the synthetic gains. The realistic result is stated beside them.

### What good looks like

All-fields and critical-fields exact match, code correctness and ticket exact reference agreement, paired on synthetic and realistic cases, with priced decisions.

### Time and cost

Lab 3C takes 60 minutes and costs USD 0 on the guided path (saved runs, no model calls). Live reruns are priced in [step 7](../labs/lab03c.md#7-price-each-step-and-decide).

## Do

Run these steps in the lab. Each link opens the exact step, with its four parts: Do this, You should see, What just happened, If it goes wrong.

1. **Check the workflow offline.** Follow [this step in the lab](../labs/lab03c.md#1-check-the-workflow-offline); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong. Notebook: [read it here](../notebooks/lab03c_complaints/lab03c.md).
2. **Ingest and inspect the evidence quotes.** Follow [this step in the lab](../labs/lab03c.md#2-ingest-and-inspect-the-evidence-quotes); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
3. **Inspect notice flags and clocks.** Follow [this step in the lab](../labs/lab03c.md#4-inspect-notice-flags-and-clocks); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
4. **Compare the saved base and tuned answers.** Follow [this step in the lab](../labs/lab03c.md#6-compare-the-saved-base-and-tuned-answers); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
5. **Price each step and decide.** Follow [this step in the lab](../labs/lab03c.md#7-price-each-step-and-decide); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.

## Check your understanding

1. Why does every extracted issue need an evidence quote?
2. The synthetic gain is large and the realistic one is not. What do you report?
3. Which decisions stay with a complaints officer?

## Next

[UC6 Claims and submission intake](uc6-claims.md)

## Learn more

- [Microsoft Foundry fine-tuning overview](https://learn.microsoft.com/azure/foundry/openai/concepts/fine-tuning-considerations)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Reading the evidence](../concepts/04-reading-the-evidence.md) and [all sources](../reference/sources.md)
