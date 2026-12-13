# Lab 3D cost and latency

Token charges come from each run's recorded rate card and usage. The whole-run hosting amount is allocated to splits by case count by the scorer, then to hourly model steps by call count here. That allocation is a scenario, not measured GPU occupancy. Missing hosting or usage stays unavailable ([price evidence](../../lab00/prices.json), [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Deterministic ingest, rules and queue code make no model calls; their CPU, storage and engineering costs were not measured. They are not priced as a free deployed service. Latency percentiles are per model call, not total workflow or human-review elapsed time.

The initial 3C/3D base and base-repeat GPU allocation includes the full recorded resource lifetime, from creation through confirmed deletion, including provisioning, idle and deletion time. It is split among the four sequential live phases by their wall-clock seconds, not measured GPU occupancy ([shared lifetime allocation receipt](../../lab03c/cost-allocation.json)). The per-step call-count allocation in this report is a further serving-cost scenario.

## `base`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | appetite | 75 | USD 0.0407 | USD 0.0000 | USD 0.2715 | 1.5517 | 2.3808 |
| test | code | 150 | USD 0.0000 | USD 0.3329 | USD 2.2192 | 1.0161 | 3.5628 |
| test | extract | 150 | USD 0.0000 | USD 0.3329 | USD 2.2192 | 4.0853 | 7.6669 |
| realistic | appetite | 5 | USD 0.0024 | USD 0.0000 | USD 0.2419 | 1.4606 | 1.7355 |
| realistic | code | 10 | USD 0.0000 | USD 0.0222 | USD 2.2192 | 0.9594 | 1.3538 |
| realistic | extract | 10 | USD 0.0000 | USD 0.0222 | USD 2.2192 | 3.6820 | 7.0896 |

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 4.7100 | USD 4.6804 |
| Model plus assumed review/accepted case | USD 10.0047 | USD 10.0047 |

Review assumptions recorded before scoring: {"manual": 15.0, "review": 10.0, "stp_check": 3.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## `base-repeat`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | appetite | 75 | USD 0.0399 | USD 0.0000 | USD 0.2663 | 1.7539 | 2.5518 |
| test | code | 150 | USD 0.0000 | USD 0.3244 | USD 2.1630 | 1.0023 | 3.1379 |
| test | extract | 150 | USD 0.0000 | USD 0.3244 | USD 2.1630 | 3.9854 | 6.6875 |
| realistic | appetite | 5 | USD 0.0029 | USD 0.0000 | USD 0.2859 | 1.7081 | 2.5019 |
| realistic | code | 10 | USD 0.0000 | USD 0.0216 | USD 2.1630 | 0.9196 | 1.1767 |
| realistic | extract | 10 | USD 0.0000 | USD 0.0216 | USD 2.1630 | 4.0883 | 6.3842 |

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 4.5923 | USD 4.6119 |
| Model plus assumed review/accepted case | USD 10.0046 | USD 10.0046 |

Review assumptions recorded before scoring: {"manual": 15.0, "review": 10.0, "stp_check": 3.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## Break-even

**Unavailable.** A defensible tuning break-even needs a paired tuned result, training cost, serving costs at the intended volume and measured human-review effort. A token-only saving or an assumed review saving is not enough.

## Sources

- [Scored manifest](../base-repeat/manifest.json)
- [Per-case snapshots](../base-repeat/cases.jsonl)
- [Frozen data provenance](../../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../../docs/labs/lab03d.md)
- [Dated price evidence](../../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
