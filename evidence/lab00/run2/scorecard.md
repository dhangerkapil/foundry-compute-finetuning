# Run 2 before/after scorecard

Run 2 uses the same frozen prompt and request options with at most 5 attempts per item. Only an invalid final label triggers a retry; the first valid label is accepted even if wrong. SDK retries are disabled. Recognized model-output parser errors consume an attempt. Every response and rejection is journalled. Missing usage stays unknown; all returned usage is retained. Base model attempts: 301; tuned model attempts: 372. This mitigates output reliability; it does not repair the underlying final-channel omission. Reported latency includes journalled HTTP 429 request durations and completed backoff waits; it excludes job downtime and any interrupted backoff duration. [Frozen policy](policy.json).

## First attempt and bounded retries

| Evaluation policy | Base accuracy; invalid outputs | Tuned accuracy; invalid outputs | Tuned minus base, paired 95% CI |
|---|---|---|---|
| Fresh first attempt | 248/300 (82.67%); 1 invalid | 204/300 (68.00%); 52 invalid | -14.67 pp [-19.67, -9.33] |
| Run 2, up to 5 attempts | 249/300 (83.00%); 0 invalid | 251/300 (83.67%); 0 invalid | +0.67 pp [-2.67, +4.00] |

Both rows use the same 300 frozen pairs. The first-attempt row comes from the fresh audited captures, not the historical run 1. The intervals describe an observed cross-serving difference; weight identity remains unverified. This set was inspected during diagnosis, so it is not a new independent holdout.

[Original run 1](../run1/README.md) and [preliminary tuned disclosure](pre-sdk-audit/README.md) remain available. The preliminary tuned capture recorded 249/300 correct, 1 invalid output, and 382 captured completion responses. It was replaced for transport auditability before base scoring, not because of its accuracy. Hidden SDK attempts in that preliminary capture and run 1 were not fully logged.

**no significant difference in this cross-serving observation.**

Date: 2026-12-11T18:39:49.429429+00:00. Paired items: 300. Dataset type: benchmark.
Test-set SHA-256: `d96cf5920ec4d873d8f1652f41738756dfd996a49c5b5da7c151c6bfa6fa9049`.
Prompt SHA-256: `00aeb7e514deaf9aea4d6200a79fbc72f05a4af8709a3cc836607b85b89b13b6`.

**Cross-serving pairing caveat. Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning.**

Base: gpt-oss-20b, AzureML registry asset version 10, Managed Compute. Tuned lineage: gpt-oss-20b, Managed Training ARM catalog version 11, Global Standard serverless. Untuned 20B Global Standard was rejected. The lead accepted Managed Compute baseline and serverless tuned hosting. Different serving runtimes and possible quantization differences prevent isolating the effect of training. [Pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure).

Reality-check result: unavailable. These results do not establish performance on realistic cases.

## Metrics

| Metric | base | tuned | Tuned minus base (95% paired CI) | Assessment |
|---|---:|---:|---|---|
| accuracy | 0.8300 | 0.8367 | 0.0067 [-0.0267, 0.0400] | no significant difference in this cross-serving observation Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |
| macro_f1 | 0.8177 | 0.8263 | 0.0086 [-0.0270, 0.0483] | no significant difference in this cross-serving observation Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |
| invalid_label_rate | 0.0000 | 0.0000 | 0.0000 [0.0000, 0.0000] | no significant difference in this cross-serving observation Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |
| lowest_per_class_recall | 0.0000 | 0.0000 | 0.0000 [0.0000, 0.0000] | no significant difference in this cross-serving observation Weight identity is UNVERIFIED. Serving runtime and quantization may differ. This observed cross-serving difference does not isolate the effect of fine-tuning. |

Intervals use paired resampling of items, with 95% percentile bounds. A difference that includes zero is reported as no significant difference. Multiple metrics are exploratory; intervals are not adjusted for multiple comparisons.

## Models and deployments

| Role | Deployment | Model | Version |
|---|---|---|---|
| base | fsi-lab00-base-mc72 | gpt-oss-20b | 10 |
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

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cross-serving pairing provenance](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [base GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [base GPU deletion receipt](managed-base-deployment.json)
