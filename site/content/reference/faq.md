---
sidebar_position: 3
title: FAQ
description: Short answers to common questions about the workshop.
---

# FAQ

## Is any customer data used?

No. All data is synthetic or public. See the [use cases](/category/use-cases).

## Does the workshop build a live system?

No. It builds a PoC. No model here decides credit, underwriting, pricing, claims, AML or sanctions outcomes.

## When is an improvement claimed?

Only when the paired 95% confidence interval of the difference excludes zero. Otherwise the result is reported as no significant difference. See [Reading the evidence](../concepts/04-reading-the-evidence.md).

## Why compare against a model on different serving?

In the build environment the untuned base could not be deployed serverless. The results compare the model you can run without fine-tuning with the model you run after fine-tuning, and the evidence files keep the full caveat.
