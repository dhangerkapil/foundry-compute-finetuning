---
sidebar_position: 3
title: "UC3 Dispute intake"
description: "Extract dispute facts and propose a dispute category, with Reg E and Reg Z deadlines and the evidence checklist handled by rules."
---

# UC3 Dispute intake

**Track:** Track A.  
**Business problem:** Card dispute teams must capture facts and start regulatory clocks quickly and consistently.  
**Measured result:** Round 1, Lab 3A. Synthetic test set (102 cases): the tuned extractor improved all-fields exact match; ticket correctness +8.8 points (95% CI -1.0 to +18.6), **no significant difference**. Realistic set (7 cases): every interval includes zero. Straight-through processing stayed at 0%. [Lab 3A results](../results/lab03a.md). Rounds 2 and 3 are pending.  
**Effort:** Lab 3A ([agenda](../get-started/agenda.md)).  
**Data you need:** Synthetic narratives with transaction records.  
**Model and training lane:** The Lab 1 and Lab 2 fine-tuned models inside a rules workflow.

## Overview

Dispute intake turns a cardholder's narrative and transaction records into a dispute record, proposes a dispute category, starts the right regulatory clocks and routes the case. The extractor and coder from Labs 1 and 2 run inside this workflow; rules own the clocks and the evidence checklist.

## Learn

### Why it matters in financial services

Card dispute teams must capture facts and start Regulation E and Regulation Z clocks quickly and consistently ([12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/), [12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)). A missed clock is a compliance failure; a wrong category sends the case to the wrong team.

### How it works

Ingest, extract, rules, code and route run in sequence. The extractor fills the dispute record, rules compute the deadlines, the coder proposes the category, and routing sends the case to a review queue. Mixed runs swap one step at a time between base and tuned to show which step changed the outcome.

![Workshop lab architecture: documents flow through ingest, extract, rules, code and route steps, with the fine-tuned extractor and coder called from Microsoft Foundry](repo:docs/images/diagrams/03-workshop-lab-architecture.png)

### Design choices

- **Chosen:** rules compute every regulatory deadline from extracted dates.
- **Rejected:** asking the model for the deadline. A model can be wrong on a date calculation; a rule cannot drift.
- **Rejected:** judging the workflow by one end score only. The mixed runs show which step to improve next.

### What good looks like

Critical-field exact match, code accuracy, ticket correctness and straight-through rate, each paired base against tuned on the same cases, with the review minutes and cost per accepted case.

### Time and cost

Lab 3A takes 60 minutes. It reuses the Lab 1 and 2 models; cost is tuned inference plus base hosting at USD 3.95 per A100 hour (a portal estimate from our test subscription, UNVERIFIED against the public pricing page) for the hours the shared host runs ([step 8](../labs/lab03a.md#8-price-each-step-and-decide)).

## Do

Run these steps in the lab. Each link opens the exact step, with its four parts: Do this, You should see, What just happened, If it goes wrong.

1. **Check the lab offline.** Follow [this step in the lab](../labs/lab03a.md#1-check-the-lab-offline); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong. Notebook: [read it here](../notebooks/lab03a_disputes/lab03a_dispute_intake.md).
2. **Ingest one case and extract the record.** Follow [this step in the lab](../labs/lab03a.md#2-ingest-look-at-one-case); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
3. **Apply the Reg E and Reg Z clocks.** Follow [this step in the lab](../labs/lab03a.md#4-rules-apply-the-reg-e-and-reg-z-clocks); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
4. **Compare base and tuned, step by step.** Follow [this step in the lab](../labs/lab03a.md#7-compare-base-and-tuned-step-by-step); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
5. **Price each step and decide.** Follow [this step in the lab](../labs/lab03a.md#8-price-each-step-and-decide); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.

## Check your understanding

1. Who owns the regulatory clock: the model or the rules?
2. What do the mixed runs tell you about where to invest next?
3. Why does a 0% straight-through rate limit the business case?

## Next

[UC4 Settlement-exception intake](uc4-settlement-exceptions.md)

## Learn more

- [Microsoft Foundry fine-tuning overview](https://learn.microsoft.com/azure/foundry/openai/concepts/fine-tuning-considerations)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Reading the evidence](../concepts/04-reading-the-evidence.md) and [all sources](../reference/sources.md)
