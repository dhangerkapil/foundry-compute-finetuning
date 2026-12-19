# MC-3 operations and economics evidence

This is a deterministic offline rebuild of historical serving observations and dated list-price scenarios. It makes no Azure calls. Fresh load-test, teacher-label and Azure Monitor receipts, when captured, are separate artifacts; this report does not claim that those live steps have run.

## Historical measurements

The [MC-2 rows](../../mc02/rows.jsonl) contain a serial same-serving exercise with a base and two partial RFT checkpoints. The checkpoints came from a stopped pilot, not completed candidate models ([pilot provenance](../../../../lab02/preview/oss120b-pilot-v3/README.md), [MC-2 scope and settings](../../mc02/scores.json)). They support a serving lesson, not a general quality gain or a cost-down claim. The source used 50 development cases and two repeats per arm; it is not a sealed-final package comparison. No gold or held-out answer is used as a teacher label by this builder.

| Arm | Attempts | Failures | p50 wall latency (s) | p95 wall latency (s) | Median completion tokens / request wall second |
|---|---:|---:|---:|---:|---:|
| `base` | 100 | 0 | 0.395 | 0.728 | 112.029 |
| `fsi-mc02-rft10-b116f` | 100 | 0 | 0.522 | 0.899 | 93.884 |
| `fsi-mc02-rft5-b116f` | 100 | 0 | 0.520 | 0.887 | 90.791 |

See [serial-summary.json](serial-summary.json). Request wall latency includes a full completion, not time to first token. The historical row file has no per-arm batch wall duration, so aggregate concurrent throughput is unavailable. Dividing tokens by the sum of overlapping latencies would not establish it. The served base, template label, adapter identity and teardown are in [the serving record](../../mc02/serving.md) and [the lifecycle receipt](../../mc02/lifecycle.json). The historical template is recorded as `labels/latest`, not falsely relabelled as a resolved immutable template version.

## List-price worksheet

[rates.json](rates.json) preserves exact public Retail meter names, original units, normalized units, retrieval dates, source paths and SHA-256 hashes. These are dated public list prices, not billed costs or proof of access ([Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)).

The illustrative workload is 100,000 requests, 1,500 input and 150 output tokens per request, and 730 hosted hours. Output tokens include any reported reasoning tokens. Managed Compute uses one instance with two H100 GPUs. Every hosted GPU-hour, including idle time, is included ([Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). Tuned serverless models use hosting plus tokens ([fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

| Scenario | Estimated serving USD |
|---|---:|
| Managed Compute, Global GPU meter | 11548.60 |
| Managed Compute, Data Zone GPU meter | 12703.46 |
| Tuned gpt-oss-20b serverless planning meters | 234.00 |
| Tuned MAI-Code-1.1-Flash Global meters | 310.80 |

The Global and Data Zone comparison is a GPU-meter scenario, not a live Data Zone deployment. Only the Managed Compute meter changes between [economics-global.json](economics-global.json) and [economics-data-zone.json](economics-data-zone.json); the serverless scenarios keep their stated rates. Capacity, latency SLA and acceptance remain UNVERIFIED for this workload. Cost per accepted item is absent until an acceptance rate is supplied. A mathematical break-even is not a capacity or quality guarantee.

Known limits: the older gpt-oss-20b meters omit a Global label, so the tier mapping remains a planning assumption. The unexplained Managed Compute hosting meters are excluded; their applicability is UNVERIFIED. Training, networking, storage, Content Safety and hosted-agent infrastructure are outside this serving-only worksheet. The rates and limitations are explicit in each scenario. Identical token assumptions do not establish equal outputs or quality across different models.

## Historical packages and the pending round-3 comparison

The separate [historical descriptive comparison](../historical/README.md) rescored all 350 observations across four packages on 50 exactly matched prompts. It includes round-1 gpt-oss-20b serverless SFT and the MC-2 base and both partial RFT checkpoints, with one scorer and explicit unequal repeats, settings and hosting allocation. Its chart makes no quality-gain, general cost-down or model-size causal claim. Rebuild it with `python -m labs.mc03.historical_comparison --out <new-historical-folder>`.

[package-manifest.json](package-manifest.json), [package-report.json](package-report.json) and [pareto.png](pareto.png) retain the separate pending final round-3 comparison. Historical observations do not replace that missing result. Round-3 results require a matched dataset hash, quality metric, acceptance policy, priced period, complete measured usage and latency, and reviewable evidence sources. No winning model or distillation quality gain is asserted.

## Rebuild and source integrity

From the repository root:

```powershell
python -m labs.mc03.build_evidence --out evidence/v2/mc/mc03
```

Run rendering through the project's durable-job mechanism. Existing identical outputs are retained. Different existing outputs cause a refusal; use a new output folder after input changes. The builder writes only its nine named derived artifacts and never changes a live receipt. [sources.json](sources.json) binds every input byte sequence. No generated timestamp changes the results.

| Input | SHA-256 |
|---|---|
| [evidence/v2/mc/mc02/rows.jsonl](../../mc02/rows.jsonl) | `2f000757cb539255cce33572bc154638824b8a2969578e7f3951b6940c1b1626` |
| [evidence/v2/mc/mc02/scores.json](../../mc02/scores.json) | `d306258c337d1faf396eac1bde50ec38ab267e2aa4e624354f949ed357670194` |
| [evidence/v2/mc/mc02/plan.json](../../mc02/plan.json) | `56a5a030123d1e1bdfadbb3414cc147c834f259ebcd089646ad5e76d36c33080` |
| [evidence/v2/mc/mc02/serving.md](../../mc02/serving.md) | `5e28ade216bcb988dd2d94a1d138140a88608c831acec7fc8d83ffb6246464f9` |
| [evidence/v2/mc/mc02/lifecycle.json](../../mc02/lifecycle.json) | `a2d52e9907afad4d3653c3812ab1ef4f68f52ddc8975359b63a24abaf48308aa` |
| [evidence/v2/hc2/README.md](../../../hc2/README.md) | `457656149661f6b45090eb0d2a148bfc25223941ad81e6e62dae289167b7c112` |
| [evidence/lab02/preview/oss120b-pilot-v3/README.md](../../../../lab02/preview/oss120b-pilot-v3/README.md) | `7f31787e5c4c232175be13a614cde2f2ad0a6eb1729732bb2c181c93ee9a5132` |
| [evidence/v2/hc1/prices.json](../../../hc1/prices.json) | `9fed5e83faeedc48f7652ef0fe6c50c8dd51aca2c0e900574a51db80278a12e3` |
| [evidence/v2/hc1/training_prices.json](../../../hc1/training_prices.json) | `051d40a0fe4e724e4f03318aaa40452bf49fa64c1eae5a42b62b425369a60ce6` |
| [evidence/v2/mai/retail-prices.json](../../../mai/retail-prices.json) | `5f41a7e131162901f3550499f1b4e35ed2788b5ed8732b9ee1924e7869a6a2ca` |
| [labs/mc03/build_evidence.py](../../../../../labs/mc03/build_evidence.py) | `cd3b33885d7520f67712b1e421e6e5170584fb08dd2c66530f9a0e7fc262d369` |
| [labs/mc03/economics.py](../../../../../labs/mc03/economics.py) | `7784dcf499a68598b0722080ab163d4dc46d3d9609f2f0b5c4128809f90ddbad` |
| [labs/mc03/operations.py](../../../../../labs/mc03/operations.py) | `7e99e72f072975d0470955247f8a3f6e471983fa84267d13d3116b40449ac960` |
| [labs/lab05/serving_costs.py](../../../../../labs/lab05/serving_costs.py) | `831ff87921c02b07e950ae1d30db0508646360d4c0734ea1012700739b885b35` |

## Sources

- [Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Deploy LoRA adapters](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- The local evidence and source hashes linked above.
