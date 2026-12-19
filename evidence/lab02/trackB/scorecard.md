# b-code: paired evaluation

Generated 2026-12-11T14:11:09+00:00.

Untuned model: gpt-oss-20b, recorded version 10, serving managed. Tuned base lineage: gpt-oss-20b, recorded version 11, serving serverless. The recorded version identifiers differ. Weight identity, runtime and quantization equivalence are UNVERIFIED. The observed paired difference does not isolate the effect of fine-tuning.
[Serving provenance](../../CHECKS.md).

Synthetic results are always shown beside the 20-item realistic set. The realistic set is agent-written and is **not human gold**.

| Model | Split | n | accuracy | macro_f1 | parent_accuracy | invalid_label_rate | lowest_per_class_recall | lowest_supported_class_recall |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| base | test | 300 | 0.7233 | 0.4003 | 0.9167 | 0.0033 | 0.0000 | 0.0000 |
| base | realistic | 20 | 0.9000 | 0.0667 | 0.9500 | 0.0000 | 0.0000 | 0.0000 |
| tuned | test | 300 | 0.8600 | 0.5298 | 0.9633 | 0.0067 | 0.0000 | 0.0000 |
| tuned | realistic | 20 | 0.7500 | 0.0566 | 0.9500 | 0.0000 | 0.0000 | 0.0000 |
| oss120b | test | 300 | 0.8233 | 0.4934 | 0.9533 | 0.0133 | 0.0000 | 0.0000 |
| oss120b | realistic | 20 | 0.9000 | 0.0667 | 0.9500 | 0.0000 | 0.0000 | 0.0000 |
| frontier | test | 300 | 0.9367 | 0.5755 | 0.9700 | 0.0000 | 0.0000 | 0.0000 |
| frontier | realistic | 20 | 0.9500 | 0.0717 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |

## Request failures

The service returned no assistant output for these requests. Each saved error is an invalid empty-output sentinel, remains in the quality and paired denominators, and is not retried. Missing usage stays unavailable; its full inference reservation is retained. Latency summaries use only known observations.

| Model | Split | Failed requests / n | Usage observations / n | Latency observations / n |
|---|---|---:|---:|---:|
| tuned | test | 1 / 300 | 299 / 300 | 299 / 300 |

## Paired tuned minus base

| Split | Metric | Difference | 95% interval | Assessment |
|---|---|---:|---|---|
| test | accuracy | 0.1367 | [0.0833, 0.1900] | observed favorable difference; tuning effect not isolated |
| test | macro_f1 | 0.1295 | [0.0642, 0.1146] | observed favorable difference; tuning effect not isolated |
| realistic | accuracy | -0.1500 | [-0.3000, 0.0000] | no significant difference |
| realistic | macro_f1 | -0.0101 | [-0.0113, 0.0000] | no significant difference |

The paired percentile bootstrap uses independent document resampling, 95% confidence, seed 42. Template correlation can make these intervals optimistic. A difference whose interval includes zero is reported as no significant difference.

## Validation-selected gate

The score is 1 only for a schema-valid answer with no UNKNOWN. The frozen threshold accepts that group only when its validation precision reaches 99%. Otherwise all records go to review. This preserves the original prompt. It is an empirical gate, not a probability model or a precision guarantee.

| Model | Validation precision | Threshold | Test auto share | Test precision | Realistic auto share | Realistic precision |
|---|---:|---|---:|---:|---:|---:|
| base | 0.8090 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| tuned | 0.9222 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| oss120b | 0.7978 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |
| frontier | 0.9663 | accept none | 0.0000 | unavailable | 0.0000 | unavailable |

## Provenance

| Model | Deployment | Model ID | Version |
|---|---|---|---|
| base | fsi-lab01-base-mc6c | gpt-oss-20b | 10 |
| tuned | fsi-lab02-b-code-6a01 | gpt-oss-20b-11.ft-dd72bef27ddf4418b98e129bc281833a-fsi-lab02-b-code-6a01 | UNREPORTED |
| oss120b | fsi-lab00-oss120b-b77a | gpt-oss-120b | 1 |
| frontier | gpt-6-astra | gpt-6-astra | 2026-09-03 |

Field/class details: [before and after table](field-class-details.md).

Frozen test SHA-256: `4445a25c5697f8fd3309c05c510c869e78ae931cf682bb62aeb48d8f8bb85603`.
Realistic SHA-256: `d72e2bb22329d2a53136b29541103e4f24e89663ddc3b2cfe8c356172c81f168`.

<!-- Q20-GENERIC-SENSITIVITY-BEGIN -->
## Generic service failure and paired sensitivity

The headline keeps all **300 frozen test pairs**, including the failed case. This separate sensitivity removes only `b-code-test-0149` from both models, leaving **299 pairs**. The service returned HTTP 500 with `Internal server error`; its cause is **unknown**, and it is not classified as a parser-signature failure. No failed case was retried.

Failure counts below cover each model's complete saved run, including sweeps where present.

| Model | Saved rows | Generic service HTTP 500 | Parser-signature failures | Other failures |
|---|---:|---:|---:|---:|
| base | 1320 | 0 | 0 | 0 |
| tuned | 1320 | 1 | 0 | 0 |
| oss120b | 420 | 0 | 0 | 0 |
| frontier | 420 | 0 | 0 | 0 |

| Analysis | Pairs | Metric | Tuned minus base | 95% interval | Assessment |
|---|---:|---|---:|---|---|
| Headline, unchanged | 300 | accuracy | 0.1367 | [0.0833, 0.1900] | observed favorable difference; tuning effect not isolated |
| Headline, unchanged | 300 | macro_f1 | 0.1295 | [0.0642, 0.1146] | observed favorable difference; tuning effect not isolated |
| Excluding only the generic failure pair | 299 | accuracy | 0.1405 | [0.0870, 0.1940] | observed favorable difference; tuning effect not isolated |
| Excluding only the generic failure pair | 299 | macro_f1 | 0.1299 | [0.0653, 0.1143] | observed favorable difference; tuning effect not isolated |

Both analyses use the existing paired percentile bootstrap, 95% confidence, seed 42 and 2000 resamples. All other errors stay in both denominators. The 20-case realistic result above is unchanged; this synthetic sensitivity does not replace it.

Macro-F1's percentile interval does not contain its observed point estimate. Sparse class support shifts the resampling distribution; nominal 95% coverage has not been calibrated here. The [independent audit](macro-f1-bootstrap-audit.md) reproduces the full 300-pair headline and explains this limitation. The prescribed scorer is unchanged.

Untuned model: gpt-oss-20b, recorded version 10, serving managed. Tuned base lineage: gpt-oss-20b, recorded version 11, serving serverless. The recorded version identifiers differ. Weight identity, runtime and quantization equivalence are UNVERIFIED. The observed paired difference does not isolate the effect of fine-tuning.

[Recovery and unknown-cause provenance](serving-error-recovery.json) · [Sensitivity receipt](generic500-sensitivity.json)

Unchanged realistic set, shown alongside this synthetic sensitivity. These 20 hand-written cases are not human gold.

| Model | Realistic cases | Accuracy | Macro-F1 |
|---|---:|---:|---:|
| base | 20 | 0.9000 | 0.0667 |
| tuned | 20 | 0.7500 | 0.0566 |
<!-- Q20-GENERIC-SENSITIVITY-END -->

<!-- CODING-CONFUSION-LEGEND-BEGIN -->
## Reading confusion-matrix labels

Large confusion-matrix figures show numerical indices. Each sibling `confusion-*.json` supplies the exact ordered `labels`: rows are gold labels and columns are predicted labels. [confusion-base-complaint_uk.json](charts/confusion-base-complaint_uk.json) · [confusion-base-complaint_us.json](charts/confusion-base-complaint_us.json) · [confusion-base-lob.json](charts/confusion-base-lob.json) · [confusion-base-peril.json](charts/confusion-base-peril.json) · [confusion-tuned-complaint_uk.json](charts/confusion-tuned-complaint_uk.json) · [confusion-tuned-complaint_us.json](charts/confusion-tuned-complaint_us.json) · [confusion-tuned-lob.json](charts/confusion-tuned-lob.json) · [confusion-tuned-peril.json](charts/confusion-tuned-peril.json)
<!-- CODING-CONFUSION-LEGEND-END -->

## Sources

- [Workshop evidence contract](../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Training telemetry limitations](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)

<!-- Q20-GENERIC-SOURCES-BEGIN -->
- [Generic HTTP 500 recovery](serving-error-recovery.json)
- [Generic HTTP 500 paired sensitivity](generic500-sensitivity.json)
- [Independent macro-F1 bootstrap audit](macro-f1-bootstrap-audit.md)
- [Macro-F1 audit receipt](macro-f1-bootstrap-audit.json)
- [Confusion labels: confusion-base-complaint_uk.json](charts/confusion-base-complaint_uk.json)
- [Confusion labels: confusion-base-complaint_us.json](charts/confusion-base-complaint_us.json)
- [Confusion labels: confusion-base-lob.json](charts/confusion-base-lob.json)
- [Confusion labels: confusion-base-peril.json](charts/confusion-base-peril.json)
- [Confusion labels: confusion-tuned-complaint_uk.json](charts/confusion-tuned-complaint_uk.json)
- [Confusion labels: confusion-tuned-complaint_us.json](charts/confusion-tuned-complaint_us.json)
- [Confusion labels: confusion-tuned-lob.json](charts/confusion-tuned-lob.json)
- [Confusion labels: confusion-tuned-peril.json](charts/confusion-tuned-peril.json)
<!-- Q20-GENERIC-SOURCES-END -->
