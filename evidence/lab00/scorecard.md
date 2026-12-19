# Before/after scorecard

**observed unfavorable difference; tuning effect not isolated.**

Date: 2026-12-11T03:28:41.293537+00:00. Paired items: 300. Dataset type: benchmark.
Test-set SHA-256: `d96cf5920ec4d873d8f1652f41738756dfd996a49c5b5da7c151c6bfa6fa9049`.
Prompt SHA-256: `00aeb7e514deaf9aea4d6200a79fbc72f05a4af8709a3cc836607b85b89b13b6`.

**Cross-serving pairing caveat. Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning.**

Base: gpt-oss-20b, AzureML registry asset version 10, Managed Compute. Tuned lineage: gpt-oss-20b, Managed Training ARM catalog version 11, Global Standard serverless. Untuned 20B Global Standard was rejected. The lead accepted Managed Compute baseline and serverless tuned hosting. Different serving runtimes and possible quantization differences prevent isolating the effect of training. [Pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure).

Reality-check result: unavailable. These results do not establish performance on realistic cases.

## Metrics

| Metric | base | comparator_1 | comparator_2 | comparator_3 | tuned | Tuned minus base (95% paired CI) | Assessment |
|---|---:|---:|---:|---:|---:|---|---|
| accuracy | 0.8300 | 0.8367 | 0.8467 | 0.7800 | 0.7133 | -0.1167 [-0.1667, -0.0633] | observed unfavorable difference; tuning effect not isolated Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |
| macro_f1 | 0.8173 | 0.8248 | 0.8338 | 0.7636 | 0.7493 | -0.0680 [-0.1243, -0.0265] | observed unfavorable difference; tuning effect not isolated Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |
| invalid_label_rate | 0.0000 | 0.0000 | 0.0000 | 0.0033 | 0.1467 | 0.1467 [0.1067, 0.1867] | observed unfavorable difference; tuning effect not isolated Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |
| lowest_per_class_recall | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 [0.0000, 0.0000] | no significant difference in this cross-serving observation Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |

Intervals use paired resampling of items, with 95% percentile bounds. A difference that includes zero is reported as no significant difference. Multiple metrics are exploratory; intervals are not adjusted for multiple comparisons.

## Models and deployments

| Role | Deployment | Model | Version |
|---|---|---|---|
| base | fsi-lab00-base-mc77 | gpt-oss-20b | 10 |
| comparator_1 | fsi-lab00-oss120b-b77a | gpt-oss-120b | 1 |
| comparator_2 | gpt-6-astra | gpt-6-astra | 2026-09-03 |
| comparator_3 | fsi-lab00-mai-b77a | MAI-Thinking-1 | 2026-06-01 |
| tuned | fsi-lab00-tuned-b77a | gpt-oss-20b-11.ft-95c693a9b1ce4e969a2004f371869fa8-fsi-lab00-sft-b77a | UNREPORTED |

Workshop smoke tests support a PoC discussion. They do not replace a larger, independently reviewed MVP evaluation.

## Charts

![charts/accuracy.png](charts/accuracy.png)
![charts/macro_f1.png](charts/macro_f1.png)
![charts/invalid_label_rate.png](charts/invalid_label_rate.png)
![charts/lowest_per_class_recall.png](charts/lowest_per_class_recall.png)
![charts/per_class_or_field_delta.png](charts/per_class_or_field_delta.png)
![charts/confusion_base.png](charts/confusion_base.png)
![charts/confusion_tuned.png](charts/confusion_tuned.png)
![training.png](training.png)
## Sources

- [Workshop evidence contract](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cross-serving pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [base GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [base GPU deletion receipt](managed-base-deployment.json)
