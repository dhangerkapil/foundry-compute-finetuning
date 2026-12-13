# Lab 3C evidence pack

Run `base-repeat`. Status: **provisional**.

- [Scorecard](scorecard.md) and [rendered scorecard](scorecard.html)
- [Cost and latency](cost_latency.md)
- [Priced step decisions](decision.md)
- [Diagnostic or paired examples](examples.md)
- [Report manifest](manifest.json)

## Before/after status

This same-deployment pair is a repeatability diagnostic. Its paired intervals do not measure a tuning benefit. No tuned after-run has been supplied.

## Training telemetry

- W5 extractor: recorded status `pending`. [Job receipt](../../lab01/trackB/training-status.json).
- W5 coder: recorded status `pending`. [Job receipt](../../lab02/trackB/training-status.json).

No training curve is fabricated. W5 training telemetry is not included in this workflow report. Link the completed W5 loss curves when they exist; loss is supporting telemetry, not proof of workflow quality ([Microsoft Foundry fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

## Sources

- [Scored manifest](../base-repeat/manifest.json)
- [Per-case snapshots](../base-repeat/cases.jsonl)
- [Frozen data provenance](../../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../../docs/labs/lab03c.md)
- [Dated price evidence](../../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
