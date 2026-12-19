---
slug: /fine-tuning
sidebar_position: 2.5
sidebar_label: Fine-tuning section
title: Fine-tuning
description: The fine-tuning section of the workshop. Concepts, six worked example use cases, the hands-on labs, the capstone and one scorecard per lab, in the order a delivery uses them.
---

# Fine-tuning

This section teaches when fine-tuning in Microsoft Foundry is worth it, and how to prove it with before/after evidence. The worked examples come from financial services (payments, capital markets, banking and insurance), and the same steps apply to your own documents, labels and graders. Every lab explains its topic first, then gives numbered steps linked to the notebook or code they run.

The section sits beside two others: [Managed Compute](/category/managed-compute) (deploy open-weight models on GPUs, serve several adapters on one deployment, and price the result) and [MAI models](/category/mai-models) (the Microsoft AI models in Microsoft Foundry).

## A suggested path

1. **Read the two core concepts.** [M1, the hill-climbing machine](concepts/m1-hill-climbing-machine.md) is the method: one serving path, one change at a time, every attempt gated and logged. [M2, the customization stack](concepts/m2-customization-stack.md) is the map: which layer to change, which training type and tier, and where the model runs.
2. **Pick a use case.** Each [use case](/category/use-cases) states the business problem, the measured result and the labs that build it.
3. **Run the labs in agenda order.** [Lab 0](labs/lab00.md) measures before it trains. [Lab 1](labs/lab01.md) extracts records from documents, and [Lab 2](labs/lab02.md) codes against a closed label list. The Lab 3 workflow labs put the pieces into one workflow for your track. The [agenda](get-started/agenda.md) gives the order and timings.
4. **Read the results the way a reviewer would.** [Reading the evidence](concepts/04-reading-the-evidence.md) explains paired intervals and why synthetic scores overstate quality. Then open the [results](/category/results), one scorecard per lab.
5. **Write the capstone.** Fill in the [decision record](facilitator/capstone-decision-record.md) for one workflow, using the [worked example](facilitator/capstone-worked-example.md) as a model answer.

## What is in this section

| Part | What it holds |
|---|---|
| [Concepts](/category/concepts) | M1 and M2, when to fine-tune, training types and where they run, governance and risk, reading the evidence, real-world complexity and the glossary |
| [Use cases](/category/use-cases) | Six worked example use cases from financial services |
| [Labs](/category/labs) | Labs 0 to 3 for both tracks, and optional previews |
| Capstone | The [decision-record template](facilitator/capstone-decision-record.md) and its [worked example](facilitator/capstone-worked-example.md) |
| [Results](/category/results) | One scorecard per lab, with paired 95% confidence intervals where a comparison was run |

The hub's hill-climb board shows the status of every rung for each use case, with a link to its evidence. A rung that was not completed says so; no gain is shown where none was measured.
