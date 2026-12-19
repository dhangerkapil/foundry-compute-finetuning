# a-extract: paired evaluation

Generated 2026-12-11T14:10:21+00:00.

Untuned model: gpt-oss-20b, recorded version 10, serving managed. Tuned base lineage: gpt-oss-20b, recorded version 11, serving serverless. The recorded version identifiers differ. Weight identity, runtime and quantization equivalence are UNVERIFIED. The observed paired difference does not isolate the effect of fine-tuning.
[Serving provenance](../../CHECKS.md).

Synthetic results are always shown beside the 20-item realistic set. The realistic set is agent-written and is **not human gold**.

| Model | Split | n | field_f1 | record_exact_match | json_validity | schema_validity | invented_field_rate | abstention_precision |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 300 | 0.9459 | 0.5067 | 1.0000 | 1.0000 | 0.0137 | 0.8439 |
| base | realistic | 20 | 0.9223 | 0.4500 | 1.0000 | 0.9500 | 0.0152 | 0.7895 |
| tuned | test | 300 | 0.9597 | 0.7833 | 0.9633 | 0.9433 | 0.0058 | 0.9911 |
| tuned | realistic | 20 | 0.9628 | 0.6500 | 1.0000 | 0.9000 | 0.0000 | 0.9706 |
| oss120b | test | 300 | 0.9548 | 0.5100 | 0.9967 | 0.9967 | 0.0193 | 0.8524 |
| oss120b | realistic | 20 | 0.9296 | 0.4000 | 1.0000 | 0.9500 | 0.0153 | 0.7692 |
| frontier | test | 300 | 0.9895 | 0.9000 | 1.0000 | 1.0000 | 0.0023 | 0.9978 |
| frontier | realistic | 20 | 0.9724 | 0.7500 | 1.0000 | 1.0000 | 0.0000 | 0.8684 |

## Request failures

The service returned no assistant output for these requests. Each saved error is an invalid empty-output sentinel, remains in the quality and paired denominators, and is not retried. Missing usage stays unavailable; its full inference reservation is retained. Latency summaries use only known observations.

| Model | Split | Failed requests / n | Usage observations / n | Latency observations / n |
|---|---|---:|---:|---:|
| tuned | test | 3 / 300 | 297 / 300 | 297 / 300 |

## Paired tuned minus base

| Split | Metric | Difference | 95% interval | Assessment |
|---|---|---:|---|---|
| test | record_exact_match | 0.2767 | [0.2067, 0.3467] | observed favorable difference; tuning effect not isolated |
| test | field_f1 | 0.0138 | [-0.0027, 0.0285] | no significant difference |
| realistic | record_exact_match | 0.2000 | [0.0000, 0.4000] | no significant difference |
| realistic | field_f1 | 0.0405 | [0.0049, 0.0881] | observed favorable difference; tuning effect not isolated |

The paired percentile bootstrap uses independent document resampling, 95% confidence, seed 42. Template correlation can make these intervals optimistic. A difference whose interval includes zero is reported as no significant difference.

## Validation-selected gate

The score is 1 only for a schema-valid answer with no UNKNOWN. The frozen threshold accepts that group only when its validation precision reaches 99%. Otherwise all records go to review. This preserves the original prompt. It is an empirical gate, not a probability model or a precision guarantee.

| Model | Validation precision | Threshold | Test auto share | Test precision | Realistic auto share | Realistic precision |
|---|---:|---|---:|---:|---:|---:|
| base | 0.9310 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| tuned | 0.9688 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| oss120b | 0.9310 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| frontier | 0.9375 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |

## Provenance

| Model | Deployment | Model ID | Version |
|---|---|---|---|
| base | fsi-lab01-base-mc6c | gpt-oss-20b | 10 |
| tuned | fsi-lab01-a-extract-6a01 | gpt-oss-20b-11.ft-4d63dc794f604600bcf5871f126ac20a-fsi-lab01-a-extract-6a01 | UNREPORTED |
| oss120b | fsi-lab00-oss120b-b77a | gpt-oss-120b | 1 |
| frontier | gpt-6-astra | gpt-6-astra | 2026-09-03 |

Field/class details: [before and after table](field-class-details.md).

Frozen test SHA-256: `27b68adcba38114829a09881c13da976d335e015bae56231c6d3c00566764469`.
Realistic SHA-256: `f5af6859a89788ca3e8bc2f7cf8cf882f49d19e709f1099be1ec3e68a3ef2219`.

## Sources

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry limitations](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
