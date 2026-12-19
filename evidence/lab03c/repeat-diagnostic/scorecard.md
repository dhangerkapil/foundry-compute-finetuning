# Lab 3C measured workflow evidence

Status: **provisional**.

Synthetic test cases and agent-written realistic stand-ins are shown together. Neither is human gold.

## Run `base`

Actual untuned 20B catalog version 10; W5 training version 11 pending. Serving and weight equivalence UNVERIFIED. Base repeat diagnoses sampling variability.

Deployment and model provenance: [manifest](../base/manifest.json). Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain.

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Cases | 90 | 6 |
| Valid extraction JSON | 100.0% | 100.0% |
| All fields exact | 0.0% | 16.7% |
| Critical fields exact | 0.0% | 16.7% |
| Code accuracy | 61.1% | 50.0% |
| Ticket exact reference agreement | 0.0% | 0.0% |
| Escalation flag recall | 100.0% | 100.0% |
| Escalation flag precision | 89.6% | 63.6% |
| Straight-through at target precision | unavailable | unavailable |
| Assumed review minutes/case | 8.0000 | 8.0000 |
| Call errors | 0 | 0 |
| Complaints with every issue quote grounded | 100.0% | 83.3% |

A straight-through gate needs the recorded minimum case count and precision target. An unavailable gate result is not evidence that the target was met.

The primary ticket measure requires exact issue arrays, including quote boundaries and order. It is reference agreement, not a human judgement of semantic correctness. Alternative grounded spans can fail it ([interpretation and post-hoc diagnostic](../INTERPRETATION.md)).

### Notice flags against separate metadata labels

| Flag | Test hits/gold | Realistic hits/gold |
|---|---:|---:|
| reg_e_error_notice | 14/14 | 1/1 |
| reg_z_billing_error_notice | 9/9 | 2/2 |
| reg_x_notice_of_error | 16/16 | 1/1 |
| vulnerability | 22/22 | 1/1 |
| regulator_mentioned | 25/25 | 2/2 |

The detector cues are template-derived. Initial rule development saw holdout text, so the test and realistic sets are now diagnostics, not independent evidence of generalisation ([rule provenance](../../../labs/lab03c_complaints/rules.py)). Flags are scored against separate pack metadata labels. Extra flags are conservative review candidates, not proven legal notices. Clock dates come only from the recorded ingress envelope; missing receipt dates remain UNKNOWN ([rule contract](../../../labs/lab03c_complaints/rules.py)).

## Run `base-repeat`

Actual untuned 20B catalog version 10; W5 training version 11 pending. Serving and weight equivalence UNVERIFIED. Base repeat diagnoses sampling variability.

Deployment and model provenance: [manifest](../base-repeat/manifest.json). Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain.

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Cases | 90 | 6 |
| Valid extraction JSON | 100.0% | 83.3% |
| All fields exact | 0.0% | 0.0% |
| Critical fields exact | 0.0% | 0.0% |
| Code accuracy | 63.3% | 83.3% |
| Ticket exact reference agreement | 0.0% | 0.0% |
| Escalation flag recall | 100.0% | 100.0% |
| Escalation flag precision | 88.7% | 63.6% |
| Straight-through at target precision | unavailable | unavailable |
| Assumed review minutes/case | 8.0000 | 8.0000 |
| Call errors | 0 | 0 |
| Complaints with every issue quote grounded | 100.0% | 83.3% |

A straight-through gate needs the recorded minimum case count and precision target. An unavailable gate result is not evidence that the target was met.

The primary ticket measure requires exact issue arrays, including quote boundaries and order. It is reference agreement, not a human judgement of semantic correctness. Alternative grounded spans can fail it ([interpretation and post-hoc diagnostic](../INTERPRETATION.md)).

### Notice flags against separate metadata labels

| Flag | Test hits/gold | Realistic hits/gold |
|---|---:|---:|
| reg_e_error_notice | 14/14 | 1/1 |
| reg_z_billing_error_notice | 9/9 | 2/2 |
| reg_x_notice_of_error | 16/16 | 1/1 |
| vulnerability | 22/22 | 1/1 |
| regulator_mentioned | 25/25 | 2/2 |

The detector cues are template-derived. Initial rule development saw holdout text, so the test and realistic sets are now diagnostics, not independent evidence of generalisation ([rule provenance](../../../labs/lab03c_complaints/rules.py)). Flags are scored against separate pack metadata labels. Extra flags are conservative review candidates, not proven legal notices. Clock dates come only from the recorded ingress envelope; missing receipt dates remain UNKNOWN ([rule contract](../../../labs/lab03c_complaints/rules.py)).

## Paired changes

After minus before, using the same frozen cases, prompts and scoring contract. A gain is an improvement only when the entire paired 95% confidence interval is above zero. An interval containing zero means **no significant difference**.

These runs use the same deployments. This is a repeatability comparison, not a fine-tuning gain.

| Split | Measure | Difference | Paired 95% CI | Conclusion |
|---|---|---:|---|---|
| test | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| test | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| test | code_correct | +0.0222 | [-0.0556, +0.1000] | no significant difference |
| test | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| realistic | extract_all_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| realistic | extract_critical_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| realistic | code_correct | +0.3333 | [+0.0000, +0.6667] | no significant difference |
| realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |

These small, templated samples are smoke tests. The percentile bootstrap assumes independent cases; shared templates and serving differences limit generalisation.

## Untuned repeatability beside the workflow change

Fresh calls to the same untuned deployments measure run-to-run variation. Read this interval beside any base-to-tuned interval. A measured difference alone does not establish a causal fine-tuning gain; model-version and serving differences also remain.

| Split | Measure | Base-repeat minus base | Repeat paired 95% CI | Selected after minus before | Selected paired 95% CI |
|---|---|---:|---|---:|---|
| test | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | +0.0000 | [+0.0000, +0.0000] |
| test | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | +0.0000 | [+0.0000, +0.0000] |
| test | code_correct | +0.0222 | [-0.0556, +0.1000] | +0.0222 | [-0.0556, +0.1000] |
| test | ticket_correct | +0.0000 | [+0.0000, +0.0000] | +0.0000 | [+0.0000, +0.0000] |
| realistic | extract_all_fields_exact | -0.1667 | [-0.5000, +0.0000] | -0.1667 | [-0.5000, +0.0000] |
| realistic | extract_critical_fields_exact | -0.1667 | [-0.5000, +0.0000] | -0.1667 | [-0.5000, +0.0000] |
| realistic | code_correct | +0.3333 | [+0.0000, +0.6667] | +0.3333 | [+0.0000, +0.6667] |
| realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | +0.0000 | [+0.0000, +0.0000] |

Repeat source: [base](../base/manifest.json) and [base-repeat](../base-repeat/manifest.json).

## Charts

![Workflow metrics, with both data splits](charts/metrics.png)

![Per-field exact match, with both data splits](charts/fields.png)

![Code confusion counts, with both data splits](charts/confusion.png)

The confusion chart groups less frequent labels as OTHER. Its OTHER diagonal can include errors between omitted labels. Use the [complete nonzero counts](charts/confusion-counts.csv) for class-level analysis.

### Paired field and class deltas

After minus before, in percentage points. Each label shows its denominator in each split. A class absent from a split is unavailable, not a zero change. Class recall covers labels present in the scored gold set. These are point differences, not confidence intervals or causal fine-tuning claims.

![Paired field exact-match deltas](charts/field-deltas.png)

![Paired class recall deltas](charts/class-deltas.png)

[Delta values, denominators and run provenance](charts/deltas.json)

## Sources

- [Scored manifest](../base-repeat/manifest.json)
- [Per-case snapshots](../base-repeat/cases.jsonl)
- [Frozen data provenance](../../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../../docs/labs/lab03c.md)
- [Dated price evidence](../../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
