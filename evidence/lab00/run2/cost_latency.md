# Cost and latency

Costs are estimates from the dated rate cards below, not an Azure invoice.

**Cross-serving pairing caveat. Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning.**

Base: gpt-oss-20b, AzureML registry asset version 10, Managed Compute. Tuned lineage: gpt-oss-20b, Managed Training ARM catalog version 11, Global Standard serverless. Untuned 20B Global Standard was rejected. The lead accepted Managed Compute baseline and serverless tuned hosting. Different serving runtimes and possible quantization differences prevent isolating the effect of training. [Pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure).
Cost and latency compare the observed serving configurations. Their differences cannot be attributed solely to fine-tuning.

| Run | Input tokens | Output tokens | p50 seconds | p95 seconds | USD / 1,000 items including amortised hosting |
|---|---:|---:|---:|---:|---:|
| base | 155397 | 46067 | 0.8672 | 2.6795 | unavailable |
| tuned | 191890 | 60833 | 0.7702 | 2.9839 | 24.1056 |

## Rate assumptions

tuned rate source: [https://azure.microsoft.com/en-us/pricing/details/azure-openai/](https://azure.microsoft.com/en-us/pricing/details/azure-openai/); as of 2026-12-10. Rate status: retail estimate; service tier labels require billing reconciliation; planned hosting window with explicit allocation. Hosting hours: 24.0; amortisation items: 300.

## Dedicated GPU lifetime estimates

GPU charges below are separate from the token-derived per-item table. The recorded window includes provisioning and idle time. These are estimates, not invoice charges. A final lifetime estimate requires the matching confirmed deletion receipt.

| Run | State | GPUs | USD / GPU-hour | Recorded hours | Estimate through window end, USD | Final lifetime estimate, USD | Experiment-only full lifetime / 1,000 items, USD |
|---|---|---:|---:|---:|---:|---:|---:|
| base | final lifetime estimate | 1 | 3.9500 | 0.4895 | 1.9335 | 1.9335 | 6.4449 |

The experiment-only allocation is final lifetime USD / scored items × 1,000. It assigns this entire recorded GPU lifetime to the experiment. It is not a steady-state per-item rate and is not used for break-even.

base: A100_80GB; window 2026-12-11T18:07:32.204280+00:00 to 2026-12-11T18:36:54.351431+00:00; 300 scored items. [GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) as of 2026-12-10. Deletion status: deleted; [confirmed receipt](managed-base-deployment.json). Wall time includes provisioning and idle time. Billing granularity and invoiced duration are unverified. This is an ongoing resource estimate, not an incremental per-request charge.


Break-even volume: unavailable or no positive token saving items.
Break-even uses (training cost + extra hosting over the stated time window) / token saving per item. It assumes the measured average token use remains constant. Review labour and quality costs are excluded.
## Sources

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cross-serving pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [base GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [base GPU deletion receipt](managed-base-deployment.json)
