# Cost and latency

Values are estimates from supplied rate cards. Missing prices or usage remain unavailable. Token totals below include known observations only; missing values are not measured zeroes. Latency summaries use only known observations. Managed Compute is GPU hosting, not token billing. Hosting amortization is a scenario and not an invoice.

| Model | Split | Input tokens observed | Output tokens observed | Usage observations / n | Latency observations / n | p50 seconds | p95 seconds | USD per 1,000 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 299556 | 238691 | 300 / 300 | 300 / 300 | 5.8351 | 11.6353 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| base | realistic | 19429 | 17543 | 20 / 20 | 20 / 20 | 5.9833 | 11.5013 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| tuned | test | 296555 | 238099 | 297 / 300 | 297 / 300 | 3.8237 | 7.3631 | [unavailable](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| tuned | realistic | 19429 | 15871 | 20 / 20 | 20 / 20 | 3.9489 | 5.5236 | [7.5061](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | test | 299556 | 176140 | 300 / 300 | 300 / 300 | 1.6228 | 4.5859 | [0.5021](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | realistic | 19429 | 12088 | 20 / 20 | 20 / 20 | 1.6832 | 2.8478 | [0.5084](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | test | 280356 | 30474 | 300 / 300 | 300 / 300 | 2.3333 | 3.7072 | [14.4242](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | realistic | 18149 | 2388 | 20 / 20 | 20 / 20 | 2.3171 | 4.1779 | [15.0445](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |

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
or an invoice. Read the [runtime and accounting notes](../runtime-accounting-notes.md).

## Sources

- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
