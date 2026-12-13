# Before/after scorecard

**FIXTURE ONLY: authored outputs, no model-quality claim.**

Date: 2026-12-10T00:00:00+00:00. Paired items: 12. Dataset type: synthetic.
Test-set SHA-256: `7e3683156aca5089d743b0335e97bb7c6dee603cb4742b93a0a9e6c99d29fa98`.
Prompt SHA-256: `db4def5e94e8781f5dfa1289bb51bb72cd88795d49f5f2c71059ea5a68564362`.

## Reality check beside the main result

Primary metric: accuracy. Realistic n=12. Realistic workshop examples are not human gold unless independently documented.

| Set | Base | Tuned | Tuned minus base (95% paired CI) |
|---|---:|---:|---|
| Main set | 0.4167 | 0.9167 | 0.5000 [0.0833, 0.8333]; improvement |
| Realistic set | 0.5000 | 0.5833 | 0.0833 [0.0000, 0.2500]; no significant difference |

Realistic minus main: base=+0.0833; tuned=-0.3333. A negative value means lower quality on the realistic set; a positive value means higher quality.

## Metrics

| Metric | base | comparator_1 | tuned | Tuned minus base (95% paired CI) | Assessment |
|---|---:|---:|---:|---|---|
| accuracy | 0.4167 | 0.7500 | 0.9167 | 0.5000 [0.0833, 0.8333] | improvement |
| macro_f1 | 0.4101 | 0.7500 | 0.9153 | 0.5053 [0.1090, 0.8500] | improvement |
| invalid_label_rate | 0.0000 | 0.0000 | 0.0000 | 0.0000 [0.0000, 0.0000] | no significant difference |
| lowest_per_class_recall | 0.2500 | 0.7500 | 0.7500 | 0.5000 [-0.0954, 1.0000] | no significant difference |

Intervals use paired resampling of items, with 95% percentile bounds. A difference that includes zero is reported as no significant difference. Multiple metrics are exploratory; intervals are not adjusted for multiple comparisons.

## Models and deployments

| Role | Deployment | Model | Version |
|---|---|---|---|
| base | fixture-base | fixture-model | fixture-v1 |
| comparator_1 | fixture-comparator | fixture-comparator | fixture-v1 |
| tuned | fixture-tuned | fixture-model-ft | fixture-v1 |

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

- Workshop evidence contract (internal build note omitted)
- [Training telemetry is supporting evidence](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
