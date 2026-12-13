# Cost and latency

Values are estimates from supplied rate cards. Missing prices or usage remain unavailable. Token totals below include known observations only; missing values are not measured zeroes. Latency summaries use only known observations. Managed Compute is GPU hosting, not token billing. Hosting amortization is a scenario and not an invoice.

| Model | Split | Input tokens observed | Output tokens observed | Usage observations / n | Latency observations / n | p50 seconds | p95 seconds | USD per 1,000 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 575840 | 76694 | 300 / 300 | 300 / 300 | 1.6403 | 5.9025 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| base | realistic | 33403 | 3310 | 20 / 20 | 20 / 20 | 1.3104 | 3.0446 | [94.8000](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/) |
| tuned | test | 575840 | 41363 | 300 / 300 | 300 / 300 | 0.9035 | 7.5946 | [7.3757](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| tuned | realistic | 33403 | 1973 | 20 / 20 | 20 / 20 | 2.1091 | 6.8560 | [7.3465](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | test | 575840 | 39342 | 300 / 300 | 300 / 300 | 0.7058 | 1.5378 | [0.3666](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| oss120b | realistic | 33403 | 2072 | 20 / 20 | 20 / 20 | 0.6743 | 1.4228 | [0.3127](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | test | 556640 | 5288 | 300 / 300 | 300 / 300 | 1.4651 | 2.7949 | [19.4360](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |
| frontier | realistic | 32123 | 231 | 20 / 20 | 20 / 20 | 1.3989 | 2.1425 | [16.6390](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) |

## Hosting assumptions

| Model | Hosting hours | Amortization items | Status |
|---|---:|---:|---|
| base | 24.0000 | 1000.0000 | dedicated one-A100 planning scenario; not token-metered |
| tuned | 24.0000 | 1000.0000 | retail estimate; service tier labels require billing reconciliation |
| oss120b | 0.0000 | 1000.0000 | GlobalStandard base-model retail estimate |
| frontier | 0.0000 | 1000.0000 | GPT-6 Astra short-context GlobalStandard retail estimate |

Break-even volume under the recorded hosting windows: 498504.2974 items. V = (H_tuned - H_base) / (c_base - c_tuned), where H is the fixed hosting cost and c is variable token cost per item. It is unavailable when token usage is missing for some rows, rate cards are incomplete, variable costs are equal, or the intersection is negative. Use the same time horizon for both hosting windows. Review minutes saved assume three minutes per record accepted by a gate whose held-out precision meets 99%; otherwise savings are zero. This is a scenario, not an operational observation.

## Runtime and accounting scope

Latency includes client-side rate-limit retry waits and only known observations.
Coding collection spans capacity and worker phases. The 24-hour, 1,000-item
cost comparison and break-even volume are scenarios, not measured throughput
or an invoice. Read the [runtime and accounting notes](../../lab01/runtime-accounting-notes.md).

## Sources

- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
