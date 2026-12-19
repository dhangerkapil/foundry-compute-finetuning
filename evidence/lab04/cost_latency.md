# Cost and latency
USD estimates use recorded successful usage and dated rates, not invoices. Missing rates or hosting duration remain UNVERIFIED. Cost per 1,000 allocates the recorded evaluation hosting window to this small run; it is not a steady-state rate.
| Role | Input tokens | Output tokens | Token USD | Hosting USD | USD per 1,000 | p50 seconds | p95 seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
No evaluation usage is available.

Training estimate = job-hours × tier price. Serving estimate = input tokens × input rate / 1,000,000 + output tokens × output rate / 1,000,000 + hosting hours × hourly rate. Include grader calls, probes and retries separately. See [SPEND.md](../SPEND.md) for the complete operation ledger.
Break-even volume against a chosen reference = additional fixed training and hosting cost / (reference variable cost per item - tuned variable cost per item), only when the denominator is positive. No numeric break-even is claimed without all rates, a serving period and comparable quality.
## Rate assumptions
```json
{
  "as_of": "2026-12-11",
  "currency": "USD",
  "limitations": [
    "No MAI base inference meter was verified.",
    "No measured training or hosting charge is inferred from the cancelled admission probe.",
    "Standalone Python grader costs and HTTP 500 score-model diagnostic usage were not returned; invoice reconciliation remains unavailable.",
    "These are estimates and public list rates, not invoices."
  ],
  "prices": {
    "base": null,
    "tuned": {
      "as_of": "2026-12-11",
      "hosting_per_hour": 0.36,
      "input_per_million": 0.2,
      "output_per_million": 1.2,
      "scope": "East US 2 fine-tuned MAI Code Flash 1.1 table, HTML data-amount rates",
      "source": "https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/",
      "verified": true
    }
  },
  "training": {
    "as_of": "2026-12-10",
    "developer_per_job_hour": 40.0,
    "global_per_job_hour": 80.0,
    "source": "https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27",
    "status": "Dated T4 planning rates. T5 refresh returned HTTP 429; refreshed rates UNVERIFIED."
  }
}
```
## Sources

- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- Dated rate sources in prices.json when present.
- Local usage receipts named in manifest.json.
