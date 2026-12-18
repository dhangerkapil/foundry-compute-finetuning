# Final cost reconciliation (T97, O30)

One Cost Management query (actual cost, USD) for the workshop resource group, grouped by resource and meter, 1 to 17 December 2026, run 2026-12-17T09:29Z. Cost Management can lag by about a day, so the last day may be understated. 1 to 9 December (before the workshop): USD 0.00.

| Lane | Actual cost (USD) |
|---|---:|
| Serverless fine-tuning, gpt-oss-20b (training, tuned-model hosting, inference) | 1209.79 |
| MAI reinforcement fine-tuning, MAI-Code-1.1-Flash (training, hosting, inference) | 994.01 |
| Other preview training | 230.26 |
| Managed Compute GPU hours (open-model targets and LoRA adapters) | 96.00 |
| Hosted agents (Lab 3 and MAI-3 agents) | 82.64 |
| Serverless inference: base models, comparators and graders | 71.25 |
| Other (text analytics records, logs, registries, key vault) | 20.90 |
| Shared frontier deployments (workshop share unresolved; see below) | 100.50 |
| **Total billed to the workshop resource group, 10 to 17 December 2026** | **2805.34** |

Shared frontier deployments (USD 100.50) also serve a coding assistant that is not part of the workshop, and the billing export does not say which calls were whose. The workshop receipts that used those deployments carry token counts or retail estimates, not billed amounts: the HC-4 frontier observations (`evidence/v2/hc4/frontier-summary.json`, an uncached retail estimate of USD 69.92 with one call missing its usage record), 300 Lab 0 comparator calls (`evidence/lab00/frontier.json`), 1,680 Lab 1 and Lab 2 comparator calls (the four `runs/frontier.json.gz` files under `evidence/lab01` and `evidence/lab02`) 40 Lab 4 calls (`evidence/lab04/t79/test-frontier.json`), 20 Lab 4 calls (`evidence/lab04/t75-retry1/frontier.json`) and 76 Lab 4 grader-calibration calls (the four `evidence/lab04/t79/calibration-frontier-*.json` files). The token counts in the Lab 4 receipts give retail estimates of about USD 10.80 on 12 December and USD 5.10 on 13 December (UTC), against shared-meter totals of USD 11.04 and USD 16.23 on those days. On 15 December, when HC-4 ran, every shared meter together billed only USD 54.51, below the HC-4 retail estimate alone, so a retail estimate cannot stand in for the metered share. **The workshop share of the shared meters is unresolved: between USD 0 and USD 100.50.**

| Figure | USD |
|---|---:|
| Billed on meters used only by the workshop | 2704.84 |
| Shared frontier meters, workshop share unresolved | 0 to 100.50 |
| **Workshop cost, billed** | **2704.84 to 2805.34** |

The per-operation estimates in `evidence/SPEND.md` are planning estimates and reservations, not billed amounts; this query is the billed figure. The billing query covered one subscription (the workshop resource group). A read-only inventory of the second mapped subscription on 17 December 2026 found 125 resources, none tagged `workshop=fsi-ft` and none recorded in `evidence/RESOURCES.md` ([inventory receipt](sub2-inventory.json)). Its billing was not queried (O30 allows one query), so any charge there is **unverified**, not zero. The full meter-level table is kept internally.
