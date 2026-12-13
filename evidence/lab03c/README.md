# Lab 3C evidence pack

Run `tuned`. Status: **measured**.

- [Scorecard](scorecard.md) and [rendered scorecard](scorecard.html)
- [Cost and latency](cost_latency.md)
- [Priced step decisions](decision.md)
- [Diagnostic or paired examples](examples.md)
- [Report manifest](manifest.json)

## Before/after status

Paired results are measured in the scorecard.

## Training telemetry

- W5 extractor: recorded status `succeeded`. [Job receipt](../lab01/trackB/training-status.json).
- Extractor [recorded loss curve](../lab01/trackB/training.png).
- W5 coder: recorded status `succeeded`. [Job receipt](../lab02/trackB/training-status.json).
- Coder [recorded loss curve](../lab02/trackB/training.png).

The links above reuse the original W5 telemetry. Loss is supporting telemetry, not proof of workflow quality ([Microsoft Foundry fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

## Sources

- [Scored manifest](tuned/manifest.json)
- [Per-case snapshots](tuned/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03c.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
