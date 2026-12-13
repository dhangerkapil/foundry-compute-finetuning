# Lab 3C cost and latency

Token charges come from each run's recorded rate card and usage. The whole-run hosting amount is allocated to splits by case count by the scorer, then to hourly model steps by call count here. That allocation is a scenario, not measured GPU occupancy. Missing hosting or usage stays unavailable ([price evidence](../../lab00/prices.json), [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Deterministic ingest, rules and queue code make no model calls; their CPU, storage and engineering costs were not measured. They are not priced as a free deployed service. Latency percentiles are per model call, not total workflow or human-review elapsed time.

The initial 3C/3D base and base-repeat GPU allocation includes the full recorded resource lifetime, from creation through confirmed deletion, including provisioning, idle and deletion time. It is split among the four sequential live phases by their wall-clock seconds, not measured GPU occupancy ([shared lifetime allocation receipt](../cost-allocation.json)). The per-step call-count allocation in this report is a further serving-cost scenario.

## `base`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | code | 90 | USD 0.0000 | USD 0.3138 | USD 3.4866 | 3.3486 | 10.1625 |
| test | extract | 90 | USD 0.0000 | USD 0.3138 | USD 3.4866 | 5.6478 | 11.0665 |
| realistic | code | 6 | USD 0.0000 | USD 0.0209 | USD 3.4866 | 2.7908 | 6.0686 |
| realistic | extract | 6 | USD 0.0000 | USD 0.0209 | USD 3.4866 | 6.5536 | 6.9731 |

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 6.9731 | USD 6.9731 |
| Model plus assumed review/accepted case | USD 8.0070 | USD 8.0070 |

Review assumptions recorded before scoring: {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## `base-repeat`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | code | 90 | USD 0.0000 | USD 0.3061 | USD 3.4013 | 3.2739 | 7.5823 |
| test | extract | 90 | USD 0.0000 | USD 0.3061 | USD 3.4013 | 6.1947 | 11.0051 |
| realistic | code | 6 | USD 0.0000 | USD 0.0204 | USD 3.4013 | 2.8099 | 7.2208 |
| realistic | extract | 6 | USD 0.0000 | USD 0.0204 | USD 3.4013 | 6.0977 | 12.5757 |

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 6.8025 | USD 6.8025 |
| Model plus assumed review/accepted case | USD 8.0068 | USD 8.0068 |

Review assumptions recorded before scoring: {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## Break-even

**Unavailable.** A defensible tuning break-even needs a paired tuned result, training cost, serving costs at the intended volume and measured human-review effort. A token-only saving or an assumed review saving is not enough.

## Sources

- [Scored manifest](../base-repeat/manifest.json)
- [Per-case snapshots](../base-repeat/cases.jsonl)
- [Frozen data provenance](../../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../../docs/labs/lab03c.md)
- [Dated price evidence](../../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
