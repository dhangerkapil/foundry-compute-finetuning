# Decision choice-API comparator

Microsoft-Decision-1.1 was evaluated on all 300 frozen Lab 0 test items. It
answered through its choice API, with the frozen instruction and the same 77
labels supplied as criteria ([API contract](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)).
This is a separate comparator. It does not accept the chat runs'
`max_completion_tokens=2048` option, so it is not inserted into the harness's
strict same-options base/tuned comparison. It supplies no training examples.

| Observed measure | Value |
|---|---:|
| Correct labels / test items | 247 / 300 |
| Accuracy | 82.3333% |
| Macro-F1 | 0.8085586851820618 |
| Invalid labels | 0 |
| Scored input tokens | 462,498 |
| Scored output tokens | 300 |
| Request latency p50 / p95 | 0.1614 / 1.2419 seconds |
| Scored token retail estimate | USD 0.019437516 |

Source: the full [evaluation receipt](decision.json). The latency includes
request/retry time but excludes the local admission wait used to pace requests.
It is not end-to-end workshop throughput. The dated Decision token rate is
USD 0.042 per million reported tokens
([retail meter](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Microsoft%20Decision%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27),
[rate card](prices.json)); estimates are not invoice charges.

The append-only API history records 302 successful responses and 20 rate-limit
responses. Two early successful smoke calls failed in local parsing and are
excluded from the scored sample, but their 3,077 tokens are included in the
[spend ledger](../SPEND.md). All 302 successful responses cost an estimated
USD 0.019566750. The rate-limit responses report no usage; their billing is not
assumed to be zero. Raw response bodies, probabilities and usage are retained
in [decision-api-receipts.json](decision-api-receipts.json.gz).

## Sources

- [Microsoft-Decision API](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [Frozen test provenance](../../data/lab00/manifest.json)
- [Full evaluation](decision.json) and [raw API receipts](decision-api-receipts.json.gz)
- [Dated rate card](prices.json) and [spend ledger](../SPEND.md)
