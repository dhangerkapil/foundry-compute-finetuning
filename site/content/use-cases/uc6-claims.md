---
sidebar_position: 6
title: "UC6 Claims and submission intake"
description: "Extract first-notice-of-loss fields with a page reference and commercial submission fields with evidence spans, then check completeness and route."
---

# UC6 Claims and submission intake

**Track:** Track B.  
**Business problem:** Claims and underwriting teams re-key long notices, submissions and loss runs before any decision can start.  
**Measured result:** Round 1, Lab 3D. Synthetic test set: ticket exact reference agreement +0.37 (95% CI +0.29 to +0.46), all-fields exact match +0.38 (+0.29 to +0.47) and code correctness +0.05 (+0.01 to +0.09), **improvements**. Realistic set: **no significant difference** on every measure (for example ticket exact reference agreement 0.00, -0.40 to +0.40). [Lab 3D results](../results/lab03d.md). Rounds 2 and 3 are pending.  
**Effort:** Lab 3D ([agenda](../get-started/agenda.md)).  
**Data you need:** Synthetic notices, submissions and loss runs.  
**Model and training lane:** The Lab 1 and Lab 2 fine-tuned models inside a rules workflow.

## Overview

Claims and submission intake extracts first-notice-of-loss (FNOL) fields, including one page reference for the FNOL, and commercial submission fields with supplementary evidence spans. It codes the FNOL peril or the submission line of business, checks completeness and routes the case. A separate prompted step, on a model with no fine-tuning, proposes an appetite recommendation for submissions. The submission schema has no model-produced page reference, so this use case does not promise field-by-field page grounding for submissions.

## Learn

### Why it matters in financial services

Claims and underwriting teams re-key long notices, submissions and loss runs before any decision can start. Faster, checked intake shortens time to first contact and lets underwriters spend time on judgement rather than data entry.

### How it works

The Track B extractor and coder run inside the workflow. The fine-tuned coder predicts the peril for an FNOL or the line of business for a submission. Rules check completeness and build the queue. Appetite is not a fine-tuning target: a fixed prompt on an untuned model reads an original appetite guideline and proposes a recommendation, which an underwriter reviews. Its saved base answers are reused unchanged in the tuned and mixed runs, so appetite results do not change between them and no tuning gain is attributed to them ([Lab 3D, step 3](../labs/lab03d.md#3-read-the-saved-base-pipeline-and-appetite-answers)). The guided path replays saved base and tuned runs with no model calls.

![Workshop lab architecture: documents flow through ingest, extract, rules, code and route steps, with the fine-tuned extractor and coder called from Microsoft Foundry](repo:docs/images/diagrams/03-workshop-lab-architecture.png)

### Design choices

- **Chosen:** an underwriter reviews every appetite recommendation.
- **Rejected:** automated declines. Appetite is a judgement with conduct risk.
- **Rejected:** claiming page grounding for every submission field. The schema does not support it.

### What good looks like

All-fields and critical-fields exact match, code correctness and ticket exact reference agreement, paired on synthetic and realistic cases, plus completeness and source-evidence checks.

### Time and cost

Lab 3D takes 60 minutes and costs USD 0 on the guided path. Live reruns are priced in [step 8](../labs/lab03d.md#8-price-each-step-and-decide).

## Do

Run these steps in the lab. Each link opens the exact step, with its four parts: Do this, You should see, What just happened, If it goes wrong.

1. **Check the workflow offline.** Follow [this step in the lab](../labs/lab03d.md#1-check-the-workflow-offline); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong. Notebook: [read it here](../notebooks/lab03d_claims/lab03d.md).
2. **Ingest an FNOL and a submission.** Follow [this step in the lab](../labs/lab03d.md#2-ingest-an-fnol-and-a-submission); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
3. **Read completeness and source evidence.** Follow [this step in the lab](../labs/lab03d.md#4-read-completeness-and-source-evidence); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
4. **Compare the base and tuned extractor and coder.** Follow [this step in the lab](../labs/lab03d.md#7-compare-the-base-and-tuned-extractor-and-coder); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
5. **Price each step and decide.** Follow [this step in the lab](../labs/lab03d.md#8-price-each-step-and-decide); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.

## Check your understanding

1. Which record carries a page reference, and which does not?
2. Why does an underwriter review the appetite recommendation?
3. How do you read a realistic interval of -0.40 to +0.40?

## Next

[Labs](../labs/lab00.md)

## Learn more

- [Microsoft Foundry fine-tuning overview](https://learn.microsoft.com/azure/foundry/openai/concepts/fine-tuning-considerations)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Reading the evidence](../concepts/04-reading-the-evidence.md) and [all sources](../reference/sources.md)
