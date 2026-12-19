# Cost and latency

Values are estimates from supplied rate cards. Missing prices or usage remain unavailable. Token totals below include known observations only; missing values are not measured zeroes. Latency summaries use only known observations. Managed Compute is GPU hosting, not token billing. Hosting amortization is a scenario and not an invoice.

| Model | Split | Input tokens observed | Output tokens observed | Usage observations / n | Latency observations / n | p50 seconds | p95 seconds | USD per 1,000 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 248418 | 181969 | 300 / 300 | 300 / 300 | 4.4937 | 8.9401 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| base | realistic | 16704 | 13755 | 20 / 20 | 20 / 20 | 5.2742 | 8.5068 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| tuned | test | 248418 | 166538 | 300 / 300 | 300 / 300 | 2.6755 | 5.0941 | [7.4245](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| tuned | realistic | 16704 | 13400 | 20 / 20 | 20 / 20 | 2.8189 | 4.9512 | [7.4595](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | test | 248418 | 139734 | 300 / 300 | 300 / 300 | 1.1766 | 2.0818 | [0.4037](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | realistic | 16704 | 10115 | 20 / 20 | 20 / 20 | 1.1214 | 1.6465 | [0.4287](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | test | 229218 | 33449 | 300 / 300 | 300 / 300 | 2.1583 | 3.5320 | [13.2154](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | realistic | 15424 | 2569 | 20 / 20 | 20 / 20 | 2.6267 | 3.6734 | [14.1345](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |

## Hosting assumptions

| Model | Hosting hours | Amortization items | Status |
|---|---:|---:|---|
| base | 24.0000 | 1000.0000 | dedicated one-A100 planning scenario; not token-metered |
| tuned | 24.0000 | 1000.0000 | retail estimate; service tier labels require billing reconciliation |
| oss120b | 0.0000 | 1000.0000 | GlobalStandard base-model retail estimate |
| frontier | 0.0000 | 1000.0000 | GPT-6 Astra short-context GlobalStandard retail estimate |

Break-even volume under the recorded hosting windows: 390196.6217 items. V = (H_tuned - H_base) / (c_base - c_tuned), where H is the fixed hosting cost and c is variable token cost per item. It is unavailable when token usage is missing for some rows, rate cards are incomplete, variable costs are equal, or the intersection is negative. Use the same time horizon for both hosting windows. Review minutes saved assume three minutes per record accepted by a gate whose held-out precision meets 99%; otherwise savings are zero. This is a scenario, not an operational observation.

## Runtime and accounting scope

Latency includes client-side rate-limit retry waits and only known observations.
Coding collection spans capacity and worker phases. The 24-hour, 1,000-item
cost comparison and break-even volume are scenarios, not measured throughput
or an invoice. Read the [runtime and accounting notes](../runtime-accounting-notes.md).

## Sources

- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
