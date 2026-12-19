# Lab 3C measured workflow evidence

Status: **measured**.

Synthetic test cases and agent-written realistic stand-ins are shown together. Neither is human gold.

## Run `base`

Historical baseline note, preserved from before training completed: Actual untuned 20B catalog version 10; W5 training version 11 pending. Serving and weight equivalence UNVERIFIED. Base repeat diagnoses sampling variability.

Deployment and model provenance: [manifest](base/manifest.json). Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain.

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

The primary ticket measure requires exact issue arrays, including quote boundaries and order. It is reference agreement, not a human judgement of semantic correctness. Alternative grounded spans can fail it ([interpretation and post-hoc diagnostic](INTERPRETATION.md)).

### Notice flags against separate metadata labels

| Flag | Test hits/gold | Realistic hits/gold |
|---|---:|---:|
| reg_e_error_notice | 14/14 | 1/1 |
| reg_z_billing_error_notice | 9/9 | 2/2 |
| reg_x_notice_of_error | 16/16 | 1/1 |
| vulnerability | 22/22 | 1/1 |
| regulator_mentioned | 25/25 | 2/2 |

The detector cues are template-derived. Initial rule development saw holdout text, so the test and realistic sets are now diagnostics, not independent evidence of generalisation ([rule provenance](../../labs/lab03c_complaints/rules.py)). Flags are scored against separate pack metadata labels. Extra flags are conservative review candidates, not proven legal notices. Clock dates come only from the recorded ingress envelope; missing receipt dates remain UNKNOWN ([rule contract](../../labs/lab03c_complaints/rules.py)).

## Run `tuned`

Fine-tuned extractor and coder. An improvement claim requires a paired comparison with the untuned base.

Deployment and model provenance: [manifest](tuned/manifest.json). Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain.

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Cases | 90 | 6 |
| Valid extraction JSON | 100.0% | 100.0% |
| All fields exact | 82.2% | 0.0% |
| Critical fields exact | 84.4% | 0.0% |
| Code accuracy | 67.8% | 50.0% |
| Ticket exact reference agreement | 61.1% | 0.0% |
| Escalation flag recall | 100.0% | 100.0% |
| Escalation flag precision | 90.5% | 63.6% |
| Straight-through at target precision | unavailable | unavailable |
| Assumed review minutes/case | 8.0000 | 8.0000 |
| Call errors | 0 | 0 |
| Complaints with every issue quote grounded | 98.9% | 66.7% |

A straight-through gate needs the recorded minimum case count and precision target. An unavailable gate result is not evidence that the target was met.

The primary ticket measure requires exact issue arrays, including quote boundaries and order. It is reference agreement, not a human judgement of semantic correctness. Alternative grounded spans can fail it ([interpretation and post-hoc diagnostic](INTERPRETATION.md)).

### Notice flags against separate metadata labels

| Flag | Test hits/gold | Realistic hits/gold |
|---|---:|---:|
| reg_e_error_notice | 14/14 | 1/1 |
| reg_z_billing_error_notice | 9/9 | 2/2 |
| reg_x_notice_of_error | 16/16 | 1/1 |
| vulnerability | 22/22 | 1/1 |
| regulator_mentioned | 25/25 | 2/2 |

The detector cues are template-derived. Initial rule development saw holdout text, so the test and realistic sets are now diagnostics, not independent evidence of generalisation ([rule provenance](../../labs/lab03c_complaints/rules.py)). Flags are scored against separate pack metadata labels. Extra flags are conservative review candidates, not proven legal notices. Clock dates come only from the recorded ingress envelope; missing receipt dates remain UNKNOWN ([rule contract](../../labs/lab03c_complaints/rules.py)).

## Paired changes

After minus before, using the same frozen cases, prompts and scoring contract. A gain is an improvement only when the entire paired 95% confidence interval is above zero. An interval containing zero means **no significant difference**.

| Split | Measure | Difference | Paired 95% CI | Conclusion |
|---|---|---:|---|---|
| test | extract_all_fields_exact | +0.8222 | [+0.7333, +0.9000] | improvement |
| test | extract_critical_fields_exact | +0.8444 | [+0.7667, +0.9111] | improvement |
| test | code_correct | +0.0667 | [-0.0333, +0.1667] | no significant difference |
| test | ticket_correct | +0.6111 | [+0.5111, +0.7111] | improvement |
| realistic | extract_all_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| realistic | extract_critical_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| realistic | code_correct | +0.0000 | [-0.5000, +0.5000] | no significant difference |
| realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |

These small, templated samples are smoke tests. The percentile bootstrap assumes independent cases; shared templates and serving differences limit generalisation.

## Untuned repeatability beside the workflow change

Fresh calls to the same untuned deployments measure run-to-run variation. Read this interval beside any base-to-tuned interval. A measured difference alone does not establish a causal fine-tuning gain; model-version and serving differences also remain.

| Split | Measure | Base-repeat minus base | Repeat paired 95% CI | Selected after minus before | Selected paired 95% CI |
|---|---|---:|---|---:|---|
| test | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | +0.8222 | [+0.7333, +0.9000] |
| test | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | +0.8444 | [+0.7667, +0.9111] |
| test | code_correct | +0.0222 | [-0.0556, +0.1000] | +0.0667 | [-0.0333, +0.1667] |
| test | ticket_correct | +0.0000 | [+0.0000, +0.0000] | +0.6111 | [+0.5111, +0.7111] |
| realistic | extract_all_fields_exact | -0.1667 | [-0.5000, +0.0000] | -0.1667 | [-0.5000, +0.0000] |
| realistic | extract_critical_fields_exact | -0.1667 | [-0.5000, +0.0000] | -0.1667 | [-0.5000, +0.0000] |
| realistic | code_correct | +0.3333 | [+0.0000, +0.6667] | +0.0000 | [-0.5000, +0.5000] |
| realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | +0.0000 | [+0.0000, +0.0000] |

Repeat source: [base](base/manifest.json) and [base-repeat](base-repeat/manifest.json).

## Full and single-step comparisons

The full tuned run calls the two tuned models. Single-step variants replay exact saved answers from the base and tuned runs. Each model sees the original document, so replay holds the other step constant. Replay is not a fresh service call or a new latency measurement. Lab 3D also holds the exact base appetite answers constant.

| Run | Split | Exact extraction | Code accuracy | Ticket agreement | Flag recall | Straight-through at 95% precision | Review min/case | USD/accepted case |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [base](base/manifest.json) | test | 0.0% | 61.1% | 0.0% | 100.0% | unavailable | 8.0000 | USD 8.0095 |
| [base](base/manifest.json) | realistic | 16.7% | 50.0% | 0.0% | 100.0% | unavailable | 8.0000 | USD 8.0095 |
| [tuned](tuned/manifest.json) | test | 82.2% | 67.8% | 61.1% | 100.0% | unavailable | 8.0000 | USD 8.0020 |
| [tuned](tuned/manifest.json) | realistic | 0.0% | 50.0% | 0.0% | 100.0% | unavailable | 8.0000 | USD 8.0021 |
| [tuned-extract-only](tuned-extract-only/manifest.json) | test | 82.2% | 61.1% | 55.6% | 100.0% | unavailable | 8.0000 | USD 8.0104 |
| [tuned-extract-only](tuned-extract-only/manifest.json) | realistic | 0.0% | 50.0% | 0.0% | 100.0% | unavailable | 8.0000 | USD 8.0105 |
| [tuned-code-only](tuned-code-only/manifest.json) | test | 0.0% | 67.8% | 0.0% | 100.0% | unavailable | 8.0000 | USD 8.0105 |
| [tuned-code-only](tuned-code-only/manifest.json) | realistic | 16.7% | 50.0% | 16.7% | 100.0% | unavailable | 8.0000 | USD 8.0105 |

A gate needs at least 30 eligible cases and observed precision of 95%. Unavailable means the gate could not be judged; it does not mean acceptance is safe. Review times, perfect human correction and hosting allocations are scenarios. Costs use the common 10,000-cases/day, 24-hour-retention basis in [cost and latency](cost_latency.md). Missing usage makes the full cost unavailable.

| After minus base | Split | Measure | Difference | Paired 95% CI | Conclusion |
|---|---|---|---:|---|---|
| tuned | test | extract_all_fields_exact | +0.8222 | [+0.7333, +0.9000] | improvement |
| tuned | test | extract_critical_fields_exact | +0.8444 | [+0.7667, +0.9111] | improvement |
| tuned | test | code_correct | +0.0667 | [-0.0333, +0.1667] | no significant difference |
| tuned | test | ticket_correct | +0.6111 | [+0.5111, +0.7111] | improvement |
| tuned | realistic | extract_all_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| tuned | realistic | extract_critical_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| tuned | realistic | code_correct | +0.0000 | [-0.5000, +0.5000] | no significant difference |
| tuned | realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-extract-only | test | extract_all_fields_exact | +0.8222 | [+0.7333, +0.9000] | improvement |
| tuned-extract-only | test | extract_critical_fields_exact | +0.8444 | [+0.7667, +0.9111] | improvement |
| tuned-extract-only | test | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-extract-only | test | ticket_correct | +0.5556 | [+0.4556, +0.6556] | improvement |
| tuned-extract-only | realistic | extract_all_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| tuned-extract-only | realistic | extract_critical_fields_exact | -0.1667 | [-0.5000, +0.0000] | no significant difference |
| tuned-extract-only | realistic | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-extract-only | realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | test | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | test | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | test | code_correct | +0.0667 | [-0.0333, +0.1667] | no significant difference |
| tuned-code-only | test | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | realistic | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | realistic | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | realistic | code_correct | +0.0000 | [-0.5000, +0.5000] | no significant difference |
| tuned-code-only | realistic | ticket_correct | +0.1667 | [+0.0000, +0.5000] | no significant difference |

All intervals resample the same case IDs 2,000 times (seed 42). They describe observed differences under the frozen scoring contract. Model-version and serving differences remain; these intervals do not isolate a causal fine-tuning effect.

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

- [Scored manifest](tuned/manifest.json)
- [Per-case snapshots](tuned/cases.jsonl)
- [Frozen data provenance](../../data/packs/b-extract/README.md)
- Workshop evidence standard (internal build note omitted)
- [Participant guide](../../docs/labs/lab03c.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
