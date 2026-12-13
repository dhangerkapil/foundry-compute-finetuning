# b-extract: paired evaluation

Generated 2026-12-11T14:10:53+00:00.

Untuned model: gpt-oss-20b, recorded version 10, serving managed. Tuned base lineage: gpt-oss-20b, recorded version 11, serving serverless. The recorded version identifiers differ. Weight identity, runtime and quantization equivalence are UNVERIFIED. The observed paired difference does not isolate the effect of fine-tuning.
[Serving provenance](../../CHECKS.md).

Synthetic results are always shown beside the 20-item realistic set. The realistic set is agent-written and is **not human gold**.

| Model | Split | n | field_f1 | record_exact_match | json_validity | schema_validity | invented_field_rate | abstention_precision |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 300 | 0.9268 | 0.4600 | 1.0000 | 1.0000 | 0.0049 | 0.9952 |
| base | realistic | 20 | 0.9091 | 0.3500 | 1.0000 | 1.0000 | 0.0289 | 1.0000 |
| tuned | test | 300 | 0.9913 | 0.9200 | 1.0000 | 1.0000 | 0.0008 | 1.0000 |
| tuned | realistic | 20 | 0.9208 | 0.3500 | 1.0000 | 1.0000 | 0.0289 | 1.0000 |
| oss120b | test | 300 | 0.9344 | 0.5333 | 0.9967 | 0.9933 | 0.0042 | 0.9953 |
| oss120b | realistic | 20 | 0.9204 | 0.4500 | 1.0000 | 1.0000 | 0.0175 | 1.0000 |
| frontier | test | 300 | 0.9591 | 0.6700 | 1.0000 | 1.0000 | 0.0019 | 0.9775 |
| frontier | realistic | 20 | 0.9349 | 0.5500 | 1.0000 | 1.0000 | 0.0176 | 0.9524 |

## Paired tuned minus base

| Split | Metric | Difference | 95% interval | Assessment |
|---|---|---:|---|---|
| test | record_exact_match | 0.4600 | [0.4033, 0.5200] | observed favorable difference; tuning effect not isolated |
| test | field_f1 | 0.0645 | [0.0555, 0.0741] | observed favorable difference; tuning effect not isolated |
| realistic | record_exact_match | 0.0000 | [-0.1500, 0.1500] | no significant difference |
| realistic | field_f1 | 0.0117 | [-0.0268, 0.0482] | no significant difference |

The paired percentile bootstrap uses independent document resampling, 95% confidence, seed 42. Template correlation can make these intervals optimistic. A difference whose interval includes zero is reported as no significant difference.

## Validation-selected gate

The score is 1 only for a schema-valid answer with no UNKNOWN. The frozen threshold accepts that group only when its validation precision reaches 99%. Otherwise all records go to review. This preserves the original prompt. It is an empirical gate, not a probability model or a precision guarantee.

| Model | Validation precision | Threshold | Test auto share | Test precision | Realistic auto share | Realistic precision |
|---|---:|---|---:|---:|---:|---:|
| base | 0.4828 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| tuned | 0.9310 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| oss120b | 0.5862 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| frontier | 0.6441 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |

## Provenance

| Model | Deployment | Model ID | Version |
|---|---|---|---|
| base | fsi-lab01-base-mc6c | gpt-oss-20b | 10 |
| tuned | fsi-lab01-b-extract-6a01 | gpt-oss-20b-11.ft-52e2ec6b722a4277ab8a9c2fbfabedee-fsi-lab01-b-extract-6a01 | UNREPORTED |
| oss120b | fsi-lab00-oss120b-b77a | gpt-oss-120b | 1 |
| frontier | gpt-6-astra | gpt-6-astra | 2026-09-03 |

Field/class details: [before and after table](field-class-details.md).

Frozen test SHA-256: `ca6519e20d4adc40273ffcf8f546c8b5a12b40069d2fb8290eb08ac0bead5d6f`.
Realistic SHA-256: `40555a9279ccb14be6a653146ae24b09045cd4b1d24b3148a4c5163ee814bf5b`.

## Sources

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry limitations](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
