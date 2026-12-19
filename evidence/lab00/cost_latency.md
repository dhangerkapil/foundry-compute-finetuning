# Cost and latency

Costs are estimates from the dated rate cards below, not an Azure invoice.

**Cross-serving pairing caveat. Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning.**

Base: gpt-oss-20b, AzureML registry asset version 10, Managed Compute. Tuned lineage: gpt-oss-20b, Managed Training ARM catalog version 11, Global Standard serverless. Untuned 20B Global Standard was rejected. The lead accepted Managed Compute baseline and serverless tuned hosting. Different serving runtimes and possible quantization differences prevent isolating the effect of training. [Pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure).
Cost and latency compare the observed serving configurations. Their differences cannot be attributed solely to fine-tuning.

| Run | Input tokens | Output tokens | p50 seconds | p95 seconds | USD / 1,000 items including amortised hosting |
|---|---:|---:|---:|---:|---:|
| base | 154886 | 44847 | 0.8439 | 3.2322 | unavailable |
| comparator_1 | 154886 | 27473 | 0.4388 | 9.7091 | 0.1324 |
| comparator_2 | 135686 | 6591 | 1.2870 | 2.9931 | 5.6214 |
| comparator_3 | 135686 | 157770 | 7.1527 | 20.1935 | 5.1118 |
| tuned | 154886 | 48064 | 0.6942 | 6.8034 | 24.0842 |

## Rate assumptions

comparator_1 rate source: [https://azure.microsoft.com/en-us/pricing/details/azure-openai/](https://azure.microsoft.com/en-us/pricing/details/azure-openai/); as of 2026-12-10. Rate status: GlobalStandard base-model retail estimate. Hosting hours: 0; amortisation items: 300.

comparator_2 rate source: [https://azure.microsoft.com/en-us/pricing/details/azure-openai/](https://azure.microsoft.com/en-us/pricing/details/azure-openai/); as of 2026-12-10. Rate status: GPT-6 Astra short-context GlobalStandard retail estimate. Hosting hours: 0; amortisation items: 300.

comparator_3 rate source: [https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/); as of 2026-12-10. Rate status: GlobalStandard base-model retail estimate. Hosting hours: 0; amortisation items: 300.

tuned rate source: [https://azure.microsoft.com/en-us/pricing/details/azure-openai/](https://azure.microsoft.com/en-us/pricing/details/azure-openai/); as of 2026-12-10. Rate status: retail estimate; service tier labels require billing reconciliation; planned hosting window with explicit allocation. Hosting hours: 24.0; amortisation items: 300.

## Dedicated GPU lifetime estimates

GPU charges below are separate from the token-derived per-item table. The recorded window includes provisioning and idle time. These are estimates, not invoice charges. A final lifetime estimate requires the matching confirmed deletion receipt.

| Run | State | GPUs | USD / GPU-hour | Recorded hours | Estimate through window end, USD | Final lifetime estimate, USD | Experiment-only full lifetime / 1,000 items, USD |
|---|---|---:|---:|---:|---:|---:|---:|
| base | final lifetime estimate | 1 | 3.9500 | 0.4978 | 1.9664 | 1.9664 | 6.5546 |

The experiment-only allocation is final lifetime USD / scored items × 1,000. It assigns this entire recorded GPU lifetime to the experiment. It is not a steady-state per-item rate and is not used for break-even.

base: A100_80GB; window 2026-12-10T23:41:55.437334+00:00 to 2026-12-11T00:11:47.589198+00:00; 300 scored items. [GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) as of 2026-12-10. Deletion status: already_absent; [confirmed receipt](managed-base-deployment.json). Observed window runs from create request to confirmed absence and includes provisioning, evaluation, idle time and deletion. Billing granularity and invoice remain unverified. Any per-1000 allocation describes this one experiment only.


Break-even volume: unavailable or no positive token saving items.
Break-even uses (training cost + extra hosting over the stated time window) / token saving per item. It assumes the measured average token use remains constant. Review labour and quality costs are excluded.
## Sources

- [Workshop evidence contract](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cross-serving pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [base GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [base GPU deletion receipt](managed-base-deployment.json)
