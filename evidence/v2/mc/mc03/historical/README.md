# Historical descriptive package comparison

All 50 registered MC-2 development cases match the round-1 serverless prompts and gold exactly. All saved outputs are rescored with the same `code_score`; all arms are retained. The MC-2 receipt binds the input dataset hash. This is a historical descriptive comparison, not the pending T83 round-3 comparison.

| Package | Correct / observations | Accuracy | Serving estimate USD | USD / correct observation | p95 latency seconds |
|---|---:|---:|---:|---:|---:|
| 20b round-1 SFT serverless | 45/50 | 0.900 | 0.30986 | 0.00689 | 16.362 |
| 120b base MC | 71/100 | 0.710 | 2.92816 | 0.04124 | 0.728 |
| 120b partial RFT step 10 MC | 83/100 | 0.830 | 2.92816 | 0.03528 | 0.899 |
| 120b partial RFT step 5 MC | 79/100 | 0.790 | 2.92816 | 0.03707 | 0.887 |

![Historical package trade-offs](pareto.png)

- Historical development examples, not a sealed-final or round-3 result.
- All 50 registered cases and all four arms retained; no winner selection, tuning, promotion, or causal model-size or fine-tuning gain claim.
- Serverless has one repeat; Managed Compute has two. Quality weights cases equally within each package; no repeat is invented.
- Partial RFT steps 5 and 10 came from a stopped pilot. The 20b package is round-1 SFT.
- Decoding settings differ: serverless max_completion_tokens=4096; MC max_tokens=4000 and reasoning_effort=low.
- Serverless saved latency includes client retry/transport behavior; it is not a controlled engine-speed comparison with MC.
- Cost is a dated list-price serving estimate: MC observed hosting allocated equally, serverless one hosting hour assumed. Different accounting windows prevent a general cost-down claim.
- Acceptance counts correct code answers, not schema, safety or a downstream human approval. Training and ancillary services are excluded.
- The historical synthetic development subset has no matched realistic-set result here. No quality improvement or confidence claim is made.

MC hosting uses the full create-to-confirmed-delete interval, including idle time, divided equally among three arms with 100 observations each. Serverless adds exactly one **assumed** hosted hour to its 50 measured token usages. No serverless historical idle duration is asserted. A cost per correct observation permits unequal observation counts but does not make these hosting policies equivalent. Pareto markers use these declared quality, cost and latency figures only; they do not select a model.

[comparison.json](comparison.json) records each prompt hash, settings, exact Retail meter provenance and cost allocation. [rows.jsonl](rows.jsonl) retains every rescored observation. [sources.json](sources.json) binds all input bytes. No model output becomes training data.

Rebuild with `python -m labs.mc03.historical_comparison --out evidence/v2/mc/mc03/historical`. Existing different artifacts are refused.

## Sources

- [Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Historical input hashes](sources.json)
