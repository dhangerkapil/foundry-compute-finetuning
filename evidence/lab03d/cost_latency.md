# Lab 3D cost and latency

Token charges come from each run's recorded rate card and usage. The whole-run hosting amount is allocated to splits by case count by the scorer, then to hourly model steps by call count here. That allocation is a scenario, not measured GPU occupancy. Missing hosting or usage stays unavailable ([price evidence](../lab00/prices.json), [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Deterministic ingest, rules and queue code make no model calls; their CPU, storage and engineering costs were not measured. They are not priced as a free deployed service. Latency percentiles are per model call, not total workflow or human-review elapsed time.

The saved base used concurrency 8 on one GPU; the tuned run used concurrency 2 on its serverless models. Latency differences therefore include request load and serving-route differences as well as model version ([base arguments](../lab03c/live-phases.json), [tuned arguments](tuned/execution.json)). Replayed variants reuse source call latencies and are not fresh latency benchmarks.

The initial 3C/3D base and base-repeat GPU allocation includes the full recorded resource lifetime, from creation through confirmed deletion, including provisioning, idle and deletion time. It is split among the four sequential live phases by their wall-clock seconds, not measured GPU occupancy ([shared lifetime allocation receipt](../lab03c/cost-allocation.json)). The per-step call-count allocation in this report is a further serving-cost scenario.

## Common basis for the priced decision

The decision uses 10,000 workflow cases per day with every required deployment retained for 24 hours. These are planning assumptions, not a throughput benchmark. Each distinct deployment is charged once: both base steps share one GPU, the full tuned workflow has two tuned deployments, and a mixed workflow still needs the whole base GPU plus one tuned deployment. Shared hosting is allocated equally to its steps. Token usage comes from the frozen calls. Training amortisation and engineering costs are excluded. The same volume and retention apply to both arms; historical allocations below do not drive the decision.

| Run | Split | Model USD/1,000 cases | Assumed review USD/1,000 | USD/accepted case |
|---|---|---:|---:|---:|
| base | test | USD 9.7515 | USD 10,000.0000 | USD 10.0098 |
| base | realistic | USD 9.7219 | USD 10,000.0000 | USD 10.0097 |
| tuned | test | USD 2.0503 | USD 10,000.0000 | USD 10.0021 |
| tuned | realistic | USD 2.0319 | USD 10,000.0000 | USD 10.0020 |
| tuned-extract-only | test | USD 10.7044 | USD 10,000.0000 | USD 10.0107 |
| tuned-extract-only | realistic | USD 10.6895 | USD 10,000.0000 | USD 10.0107 |
| tuned-code-only | test | USD 10.5773 | USD 10,000.0000 | USD 10.0106 |
| tuned-code-only | realistic | USD 10.5443 | USD 10,000.0000 | USD 10.0105 |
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

## `tuned`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | appetite | 75 | USD 0.0407 | USD 0.0000 | USD 0.2715 | 1.5517 | 2.3808 |
| test | code | 150 | USD 0.0159 | USD 0.0329 | USD 0.3250 | 0.8444 | 5.1206 |
| test | extract | 150 | USD 0.0349 | USD 0.0329 | USD 0.4521 | 2.8219 | 5.6884 |
| realistic | appetite | 5 | USD 0.0024 | USD 0.0000 | USD 0.2419 | 1.4606 | 1.7355 |
| realistic | code | 10 | USD 0.0010 | USD 0.0022 | USD 0.3215 | 1.7782 | 6.0050 |
| realistic | extract | 10 | USD 0.0025 | USD 0.0022 | USD 0.4668 | 3.4686 | 4.4574 |

Tuned hosting uses the measured busy window for the two existing deployments. Idle retention is excluded and belongs to the shared lifecycle owner. The baseline includes its full GPU lifetime, so these costs are serving scenarios with different allocation boundaries, not a like-for-like deployment saving or additional paid hosting ([allocation](tuned/manifest.json)).


Appetite samples are imported from `base`. The appetite row count, token cost and latency above describe the source calls as a serving scenario. They are not new paid appetite calls or new latency measurements in this variant. Incremental paid appetite calls for the import are zero ([reuse provenance](tuned/manifest.json)).


| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 1.0486 | USD 1.0302 |
| Model plus assumed review/accepted case | USD 10.0010 | USD 10.0010 |

Review assumptions recorded before scoring: {"manual": 15.0, "review": 10.0, "stp_check": 3.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## `tuned-extract-only`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | appetite | 75 | USD 0.0407 | USD 0.0000 | USD 0.2715 | 1.5517 | 2.3808 |
| test | code | 150 | USD 0.0000 | USD 0.3329 | USD 2.2192 | 1.0161 | 3.5628 |
| test | extract | 150 | USD 0.0349 | USD 0.0329 | USD 0.4521 | 2.8219 | 5.6884 |
| realistic | appetite | 5 | USD 0.0024 | USD 0.0000 | USD 0.2419 | 1.4606 | 1.7355 |
| realistic | code | 10 | USD 0.0000 | USD 0.0222 | USD 2.2192 | 0.9594 | 1.3538 |
| realistic | extract | 10 | USD 0.0025 | USD 0.0022 | USD 0.4668 | 3.4686 | 4.4574 |

This offline composition preserves each selected step's source hosting allocation. Copied token usage and latency are serving scenarios; the composition made no new calls ([source bindings](tuned-extract-only/manifest.json)).


Appetite samples are imported from `base`. The appetite row count, token cost and latency above describe the source calls as a serving scenario. They are not new paid appetite calls or new latency measurements in this variant. Incremental paid appetite calls for the import are zero ([reuse provenance](tuned-extract-only/manifest.json)).


| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 2.9428 | USD 2.9279 |
| Model plus assumed review/accepted case | USD 10.0029 | USD 10.0029 |

Review assumptions recorded before scoring: {"manual": 15.0, "review": 10.0, "stp_check": 3.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## `tuned-code-only`

| Split | Step | Calls | Token cost | Allocated hosting | Model cost/1,000 workflow cases | p50 seconds | p95 seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| test | appetite | 75 | USD 0.0407 | USD 0.0000 | USD 0.2715 | 1.5517 | 2.3808 |
| test | code | 150 | USD 0.0159 | USD 0.0329 | USD 0.3250 | 0.8444 | 5.1206 |
| test | extract | 150 | USD 0.0000 | USD 0.3329 | USD 2.2192 | 4.0853 | 7.6669 |
| realistic | appetite | 5 | USD 0.0024 | USD 0.0000 | USD 0.2419 | 1.4606 | 1.7355 |
| realistic | code | 10 | USD 0.0010 | USD 0.0022 | USD 0.3215 | 1.7782 | 6.0050 |
| realistic | extract | 10 | USD 0.0000 | USD 0.0222 | USD 2.2192 | 3.6820 | 7.0896 |

This offline composition preserves each selected step's source hosting allocation. Copied token usage and latency are serving scenarios; the composition made no new calls ([source bindings](tuned-code-only/manifest.json)).


Appetite samples are imported from `base`. The appetite row count, token cost and latency above describe the source calls as a serving scenario. They are not new paid appetite calls or new latency measurements in this variant. Incremental paid appetite calls for the import are zero ([reuse provenance](tuned-code-only/manifest.json)).


| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| All model steps/1,000 workflow cases | USD 2.8157 | USD 2.7827 |
| Model plus assumed review/accepted case | USD 10.0028 | USD 10.0028 |

Review assumptions recorded before scoring: {"manual": 15.0, "review": 10.0, "stp_check": 3.0}; labour USD/minute: 1.0000. Accepted-case costing assumes every reviewed error is corrected by a person. Actual review times, correction rates and service quality were not measured.

## Break-even

**Unavailable.** A defensible tuning break-even needs paired evidence, amortised training cost, comparable serving costs at the intended volume and measured human-review effort. A token-only saving or an assumed review saving is not enough.

## Sources

- [Scored manifest](tuned-code-only/manifest.json)
- [Per-case snapshots](tuned-code-only/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03d.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
