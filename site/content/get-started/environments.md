---
sidebar_position: 4
title: Environments
description: The Microsoft Foundry environment the workshop needs, and how the build environment differs from yours.
---

# Environments

**Time:** 5 minutes to read  
**Prerequisites:** an Azure subscription where you can create a Microsoft Foundry project

## Overview

You run the labs in your own Microsoft Foundry project. The published evidence was produced in the workshop's build environment. Model availability, quota and region support can differ in your subscription, so the [setup and readiness](setup.md) check tests them before the event.

:::tip

Run the readiness check at least a day before the event. Quota requests can take time.

:::

## What differs between environments

- **Models and regions.** Check [Training types and where they run](../concepts/02-training-types-and-where-they-run.md) for the lanes the labs use.
- **Serving.** In the build environment the untuned gpt-oss-20b could not be deployed serverless, so its baseline ran on Managed Compute. The results pages compare the model you can run without fine-tuning with the model you run after fine-tuning.

## Learn more

- [Setup and readiness](setup.md)
- [Troubleshooting](../facilitator/troubleshooting.md)
