# Cost and latency

Values are estimates from supplied rate cards. Missing prices or usage remain unavailable. Token totals below include known observations only; missing values are not measured zeroes. Latency summaries use only known observations. Managed Compute is GPU hosting, not token billing. Hosting amortization is a scenario and not an invoice.

| Model | Split | Input tokens observed | Output tokens observed | Usage observations / n | Latency observations / n | p50 seconds | p95 seconds | USD per 1,000 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 532142 | 92823 | 300 / 300 | 300 / 300 | 1.7917 | 6.4305 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| base | realistic | 36021 | 3896 | 20 / 20 | 20 / 20 | 1.3861 | 3.7748 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| tuned | test | 531751 | 56705 | 299 / 300 | 299 / 300 | 1.4812 | 6.5903 | [unavailable](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| tuned | realistic | 36021 | 4495 | 20 / 20 | 20 / 20 | 1.1573 | 3.1626 | [7.3935](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | test | 532142 | 44193 | 300 / 300 | 300 / 300 | 0.7386 | 1.7429 | [0.3545](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | realistic | 36021 | 2925 | 20 / 20 | 20 / 20 | 0.5943 | 1.8808 | [0.3579](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | test | 512942 | 6434 | 300 / 300 | 300 / 300 | 1.6054 | 3.3629 | [18.1704](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | realistic | 34741 | 381 | 20 / 20 | 20 / 20 | 1.4896 | 3.5483 | [18.3230](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |

## Hosting assumptions

| Model | Hosting hours | Amortization items | Status |
|---|---:|---:|---|
| base | 24.0000 | 1000.0000 | dedicated one-A100 planning scenario; not token-metered |
| tuned | 24.0000 | 1000.0000 | unavailable: Token usage is missing for some rows |
| oss120b | 0.0000 | 1000.0000 | GlobalStandard base-model retail estimate |
| frontier | 0.0000 | 1000.0000 | GPT-6 Astra short-context GlobalStandard retail estimate |

Break-even volume under the recorded hosting windows: unavailable items. V = (H_tuned - H_base) / (c_base - c_tuned), where H is the fixed hosting cost and c is variable token cost per item. It is unavailable when token usage is missing for some rows, rate cards are incomplete, variable costs are equal, or the intersection is negative. Use the same time horizon for both hosting windows. Review minutes saved assume three minutes per record accepted by a gate whose held-out precision meets 99%; otherwise savings are zero. This is a scenario, not an operational observation.

## Runtime and accounting scope

Latency includes client-side rate-limit retry waits and only known observations.
Coding collection spans capacity and worker phases. The 24-hour, 1,000-item
cost comparison and break-even volume are scenarios, not measured throughput
or an invoice. Read the [runtime and accounting notes](../../lab01/runtime-accounting-notes.md).

## Sources

- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
