---
sidebar_position: 2
title: "UC2 Large-taxonomy coding"
description: "Code a case against a closed list of labels, such as dispute categories, settlement break reasons, merchant categories, complaint products and issues, or perils."
---

# UC2 Large-taxonomy coding

**Track:** Both. Track A: dispute category, settlement break reason, merchant category (IRS MCC list). Track B: complaint product and issue (CFPB taxonomy plus an FCA PS25/19 slice), peril or cause-of-loss code.  
**Business problem:** Teams assign one code from a long list. Inconsistent codes break routing, reporting and regulatory returns.  
**Measured result:** Round 1. Synthetic test sets: accuracy rose by 0.20 (Track A, 95% CI 0.15 to 0.25) and 0.14 (Track B, 0.08 to 0.19), observed. Realistic sets: **no significant difference** on either track (Track A +0.05, 0.00 to 0.15; Track B -0.15, -0.30 to 0.00). Scorecards: [Track A](../results/lab02-track-a.md), [Track B](../results/lab02-track-b.md). Round 2, Track B only: sealed-set accuracy +0.09 (+0.02 to +0.17), observed; realistic set -0.05 (-0.15 to 0.00), **no significant difference**. The untuned model ran on Managed Compute and the tuned model serverless, so the tuning effect is not isolated. [Round 2 results](../results/round2-scoped.md). Track A was outside the scoped round-2 measurement. Round 3 closed time-boxed (17 December 2026) with no held-out result for any pack: A-code selected epoch 2 on validation data but its paired comparison captured no tuned answers; A-extract and B-code are `fallback_required`; B-extract's grid is incomplete ([final round-3 report](https://github.com/dhangerkapil/foundry-compute-finetuning/blob/main/evidence/round3/RESULTS-R3.md)).  
**Effort:** Lab 2, 90 minutes ([agenda](../get-started/agenda.md)).  
**Data you need:** Synthetic case text with public taxonomies ([sources](../reference/sources.md)).  
**Model and training lane:** SFT of gpt-oss-20b. An optional reinforcement fine-tuning (RFT) variant is in the [Lab 2 RFT preview](../labs/lab02-preview.md).

## Overview

A coder reads a case and assigns exactly one label from a long, closed list: a dispute reason, a settlement break reason, a merchant category, a complaint product and issue, or a cause-of-loss code. The question is whether fine-tuning makes those codes more consistent than the same model without fine-tuning.

## Learn

### Why it matters in financial services

Codes drive routing, management information and regulatory returns. Two analysts coding the same complaint differently means the wrong queue, the wrong clock and a wrong number in a return. Public taxonomies such as the CFPB complaint categories and the IRS merchant category list are long and close together, which is where a small model struggles without training.

### How it works

The case text and the full label list go to the coder. Code checks that the answer is one label from the list. The scorer measures accuracy, macro F1 and how many cases can be auto-coded while precision stays at 99%. Base and tuned are scored on the same frozen test set and prompt with paired intervals.

![Before and after evidence flow: the same frozen test set and prompt are scored on the untuned base and on the fine-tuned model, then compared with a paired 95% confidence interval](repo:docs/images/diagrams/04-before-after-evidence-flow.png)

### Design choices

- **Chosen:** SFT on the full label list with one epoch, fixed before training (round 1 compared no epoch settings; round 2 chooses epochs on validation data).
- **Rejected:** shrinking the label list to make the task easy. The lab sweeps label-space size to show the effect instead of hiding it.
- **Rejected:** tuning settings on the frozen test set. That would overstate the result.

### What good looks like

Accuracy and macro F1 on synthetic and realistic sets, plus coverage at 99% precision: the share of cases that could skip manual coding. Labs 1 and 2 compare the model you can run without fine-tuning with the model you run after fine-tuning; the two are served differently, so the page says "observed" rather than claiming the tuning alone caused the change.

### Time and cost

Lab 2 takes 90 minutes. One-epoch SFT is planned at USD 40 and tuned evaluation at USD 2.50 per team (rates dated 11 December 2026, [Lab 2](../labs/lab02.md#1-select-the-track-and-inspect-the-taxonomy)).

## Do

Run these steps in the lab. Each link opens the exact step, with its four parts: Do this, You should see, What just happened, If it goes wrong.

1. **Select the track and inspect the taxonomy.** Follow [this step in the lab](../labs/lab02.md#1-select-the-track-and-inspect-the-taxonomy); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong. Notebook: [read it here](../notebooks/lab02/lab02_coding.md).
2. **Run the full-list baseline ladder.** Follow [this step in the lab](../labs/lab02.md#2-run-the-full-list-baseline-ladder); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
3. **Train once on the full label set.** Follow [this step in the lab](../labs/lab02.md#3-train-once-on-the-full-label-set); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
4. **Score the tuned model and run the label-space sweep.** Follow [this step in the lab](../labs/lab02.md#4-score-the-tuned-model-and-run-the-label-space-sweep); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.
5. **Measure auto-coding at the 99% precision target.** Follow [this step in the lab](../labs/lab02.md#5-measure-auto-coding-at-the-99-precision-target); it gives the command or cell, what you should see, what just happened and what to do if it goes wrong.

## Check your understanding

1. Why is macro F1 reported beside accuracy?
2. What does coverage at 99% precision mean for staffing?
3. Why can a large synthetic gain sit beside no significant difference on realistic cases?

## Next

[UC3 Dispute intake](uc3-disputes.md)

## Learn more

- [Microsoft Foundry fine-tuning overview](https://learn.microsoft.com/azure/foundry/openai/concepts/fine-tuning-considerations)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Reading the evidence](../concepts/04-reading-the-evidence.md) and [all sources](../reference/sources.md)
