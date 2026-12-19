# a-code: paired evaluation

Generated 2026-12-11T14:10:37+00:00.

Untuned model: gpt-oss-20b, recorded version 10, serving managed. Tuned base lineage: gpt-oss-20b, recorded version 11, serving serverless. The recorded version identifiers differ. Weight identity, runtime and quantization equivalence are UNVERIFIED. The observed paired difference does not isolate the effect of fine-tuning.
[Serving provenance](../../CHECKS.md).

Synthetic results are always shown beside the 20-item realistic set. The realistic set is agent-written and is **not human gold**.

| Model | Split | n | accuracy | macro_f1 | parent_accuracy | invalid_label_rate | lowest_per_class_recall | lowest_supported_class_recall |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 300 | 0.7200 | 0.3139 | 0.8467 | 0.0033 | 0.0000 | 0.0000 |
| base | realistic | 20 | 0.9500 | 0.0485 | 0.9500 | 0.0000 | 0.0000 | 0.0000 |
| tuned | test | 300 | 0.9200 | 0.4165 | 0.9733 | 0.0067 | 0.0000 | 0.0000 |
| tuned | realistic | 20 | 1.0000 | 0.0522 | 1.0000 | 0.0000 | 0.0000 | 1.0000 |
| oss120b | test | 300 | 0.8533 | 0.3823 | 0.9267 | 0.0033 | 0.0000 | 0.0000 |
| oss120b | realistic | 20 | 1.0000 | 0.0522 | 1.0000 | 0.0000 | 0.0000 | 1.0000 |
| frontier | test | 300 | 0.9633 | 0.4434 | 0.9733 | 0.0000 | 0.0000 | 0.0000 |
| frontier | realistic | 20 | 1.0000 | 0.0522 | 1.0000 | 0.0000 | 0.0000 | 1.0000 |

## Paired tuned minus base

| Split | Metric | Difference | 95% interval | Assessment |
|---|---|---:|---|---|
| test | accuracy | 0.2000 | [0.1467, 0.2533] | observed favorable difference; tuning effect not isolated |
| test | macro_f1 | 0.1026 | [0.0587, 0.0955] | observed favorable difference; tuning effect not isolated |
| realistic | accuracy | 0.0500 | [0.0000, 0.1500] | no significant difference |
| realistic | macro_f1 | 0.0037 | [0.0000, 0.0044] | no significant difference |

The paired percentile bootstrap uses independent document resampling, 95% confidence, seed 42. Template correlation can make these intervals optimistic. A difference whose interval includes zero is reported as no significant difference.

Sparse-class interval qualification: the macro-F1 percentile interval does not
contain the observed point estimate. Resampling sparse classes shifts this
nonlinear metric downward. This is the prespecified bootstrap result, not a
calibrated coverage guarantee. Read the [independent bootstrap audit](macro-f1-bootstrap-audit.md)
alongside the accuracy interval and serving-version qualification above.

## Validation-selected gate

The score is 1 only for a schema-valid answer with no UNKNOWN. The frozen threshold accepts that group only when its validation precision reaches 99%. Otherwise all records go to review. This preserves the original prompt. It is an empirical gate, not a probability model or a precision guarantee.

| Model | Validation precision | Threshold | Test auto share | Test precision | Realistic auto share | Realistic precision |
|---|---:|---|---:|---:|---:|---:|
| base | 0.6742 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| tuned | 0.8587 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| oss120b | 0.8022 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| frontier | 0.9663 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |

## Provenance

| Model | Deployment | Model ID | Version |
|---|---|---|---|
| base | fsi-lab01-base-mc6c | gpt-oss-20b | 10 |
| tuned | fsi-lab02-a-code-6a01 | gpt-oss-20b-11.ft-19daead453bb447cb7eb132a94034f49-fsi-lab02-a-code-6a01 | UNREPORTED |
| oss120b | fsi-lab00-oss120b-b77a | gpt-oss-120b | 1 |
| frontier | gpt-6-astra | gpt-6-astra | 2026-09-03 |

Field/class details: [before and after table](field-class-details.md).

Frozen test SHA-256: `86c454e7cf81372b4a1505a4b06ff1bf4fbed5cfe6cf05f9e5b9cb1c3040a9b5`.
Realistic SHA-256: `1b80c0f7f0ecfa838a36df13388ba0b494d0d65c711b38ab2d4603f511b7d6c3`.

Large confusion matrices use numerical indices. Their exact ordered labels
are in the JSON files below; rows are gold and columns are predicted.
Zero-support classes remain in the macro-F1 denominator. A zero class-recall
delta can include a class with no test examples; read support in the
[field/class detail table](field-class-details.md).

[confusion-base-dispute.json](charts/confusion-base-dispute.json) · [confusion-base-mcc.json](charts/confusion-base-mcc.json) · [confusion-base-settlement_break.json](charts/confusion-base-settlement_break.json) · [confusion-tuned-dispute.json](charts/confusion-tuned-dispute.json) · [confusion-tuned-mcc.json](charts/confusion-tuned-mcc.json) · [confusion-tuned-settlement_break.json](charts/confusion-tuned-settlement_break.json)

## Sources

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry limitations](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)

- [Independent bootstrap audit](macro-f1-bootstrap-audit.md)
