# Lab 3C cost and latency

Token charges come from each run's recorded rate card and usage. The whole-run hosting amount is allocated to splits by case count by the scorer, then to hourly model steps by call count here. That allocation is a scenario, not measured GPU occupancy. Missing hosting or usage stays unavailable ([price evidence](../lab00/prices.json), [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Deterministic ingest, rules and queue code make no model calls; their CPU, storage and engineering costs were not measured. They are not priced as a free deployed service. Latency percentiles are per model call, not total workflow or human-review elapsed time.

The saved base used concurrency 8 on one GPU; the tuned run used concurrency 2 on its serverless models. Latency differences therefore include request load and serving-route differences as well as model version ([base arguments](live-phases.json), [tuned arguments](tuned/execution.json)). Replayed variants reuse source call latencies and are not fresh latency benchmarks.

The initial 3C/3D base and base-repeat GPU allocation includes the full recorded resource lifetime, from creation through confirmed deletion, including provisioning, idle and deletion time. It is split among the four sequential live phases by their wall-clock seconds, not measured GPU occupancy ([shared lifetime allocation receipt](cost-allocation.json)). The per-step call-count allocation in this report is a further serving-cost scenario.

## Common basis for the priced decision

The decision uses 10,000 workflow cases per day with every required deployment retained for 24 hours. These are planning assumptions, not a throughput benchmark. Each distinct deployment is charged once: both base steps share one GPU, the full tuned workflow has two tuned deployments, and a mixed workflow still needs the whole base GPU plus one tuned deployment. Shared hosting is allocated equally to its steps. Token usage comes from the frozen calls. Training amortisation and engineering costs are excluded. The same volume and retention apply to both arms; historical allocations below do not drive the decision.

| Run | Split | Model USD/1,000 cases | Assumed review USD/1,000 | USD/accepted case |
|---|---|---:|---:|---:|
| base | test | USD 9.4800 | USD 8,000.0000 | USD 8.0095 |
| base | realistic | USD 9.4800 | USD 8,000.0000 | USD 8.0095 |
| tuned | test | USD 1.9752 | USD 8,000.0000 | USD 8.0020 |
| tuned | realistic | USD 2.0680 | USD 8,000.0000 | USD 8.0021 |
| tuned-extract-only | test | USD 10.4203 | USD 8,000.0000 | USD 8.0104 |
| tuned-extract-only | realistic | USD 10.4978 | USD 8,000.0000 | USD 8.0105 |
| tuned-code-only | test | USD 10.5150 | USD 8,000.0000 | USD 8.0105 |
| tuned-code-only | realistic | USD 10.5303 | USD 8,000.0000 | USD 8.0105 |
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

## `tuned`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | code | 90 | USD 0.0283 | USD 0.0279 | USD 0.6246 | 3.1071 | 8.7543 |
| test | extract | 90 | USD 0.0198 | USD 0.0279 | USD 0.5299 | 2.6624 | 5.2005 |
| realistic | code | 6 | USD 0.0020 | USD 0.0019 | USD 0.6399 | 3.4518 | 9.4208 |
| realistic | extract | 6 | USD 0.0018 | USD 0.0019 | USD 0.6074 | 4.0563 | 11.1442 |

Tuned hosting uses the measured busy window for the two existing deployments. Idle retention is excluded and belongs to the shared lifecycle owner. The baseline includes its full GPU lifetime, so these costs are serving scenarios with different allocation boundaries, not a like-for-like deployment saving or additional paid hosting ([allocation](tuned/manifest.json)).


| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 1.1545 | USD 1.2473 |
| Model plus assumed review/accepted case | USD 8.0012 | USD 8.0012 |

Review assumptions recorded before scoring: {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## `tuned-extract-only`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | code | 90 | USD 0.0000 | USD 0.3138 | USD 3.4866 | 3.3486 | 10.1625 |
| test | extract | 90 | USD 0.0198 | USD 0.0279 | USD 0.5299 | 2.6624 | 5.2005 |
| realistic | code | 6 | USD 0.0000 | USD 0.0209 | USD 3.4866 | 2.7908 | 6.0686 |
| realistic | extract | 6 | USD 0.0018 | USD 0.0019 | USD 0.6074 | 4.0563 | 11.1442 |

This offline composition preserves each selected step's source hosting allocation. Copied token usage and latency are serving scenarios; the composition made no new calls ([source bindings](tuned-extract-only/manifest.json)).


| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 4.0164 | USD 4.0939 |
| Model plus assumed review/accepted case | USD 8.0040 | USD 8.0041 |

Review assumptions recorded before scoring: {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## `tuned-code-only`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | code | 90 | USD 0.0283 | USD 0.0279 | USD 0.6246 | 3.1071 | 8.7543 |
| test | extract | 90 | USD 0.0000 | USD 0.3138 | USD 3.4866 | 5.6478 | 11.0665 |
| realistic | code | 6 | USD 0.0020 | USD 0.0019 | USD 0.6399 | 3.4518 | 9.4208 |
| realistic | extract | 6 | USD 0.0000 | USD 0.0209 | USD 3.4866 | 6.5536 | 6.9731 |

This offline composition preserves each selected step's source hosting allocation. Copied token usage and latency are serving scenarios; the composition made no new calls ([source bindings](tuned-code-only/manifest.json)).


| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 4.1112 | USD 4.1265 |
| Model plus assumed review/accepted case | USD 8.0041 | USD 8.0041 |

Review assumptions recorded before scoring: {"manual": 12.0, "review": 8.0, "stp_check": 2.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## Break-even

**Unavailable.** A defensible tuning break-even needs paired evidence, amortised training cost, comparable serving costs at the intended volume and measured human-review effort. A token-only saving or an assumed review saving is not enough.

## Sources

- [Scored manifest](tuned-code-only/manifest.json)
- [Per-case snapshots](tuned-code-only/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03c.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
