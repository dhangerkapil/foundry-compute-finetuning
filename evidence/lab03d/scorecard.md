# Lab 3D measured workflow evidence

Status: **measured**.

Synthetic test cases and agent-written realistic stand-ins are shown together. Neither is human gold.

## Run `base`

Historical baseline note, preserved from before training completed: Actual untuned 20B catalog version 10; W5 training version 11 pending. Serving and weight equivalence UNVERIFIED. Base repeat diagnoses sampling variability.

Deployment and model provenance: [manifest](base/manifest.json). Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain.

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Cases | 150 | 10 |
| Valid extraction JSON | 100.0% | 100.0% |
| All fields exact | 56.7% | 50.0% |
| Critical fields exact | 56.7% | 50.0% |
| Code accuracy | 92.0% | 100.0% |
| Ticket exact reference agreement | 48.7% | 50.0% |
| Review flag recall | 84.6% | 80.0% |
| Review flag precision | 84.6% | 100.0% |
| Straight-through at target precision | 0.0% | unavailable |
| Assumed review minutes/case | 10.0000 | 10.0000 |
| Call errors | 0 | 0 |
| FNOL page reference exact | 100.0% | 100.0% |

A straight-through gate needs the recorded minimum case count and precision target. An unavailable gate result is not evidence that the target was met.

### Review flags: completeness, injury and coding

| Flag | Test hits/gold | Test extra | Realistic hits/gold | Realistic extra |
|---|---:|---:|---:|---:|
| CODE_FACT_CONFLICT | no positive cases | 0 | 1/1 | 0 |
| CODE_REVIEW | no positive cases | 2 | no positive cases | 0 |
| COMPLETENESS_REVIEW | 8/10 | 0 | 1/2 | 0 |
| INJURY_REVIEW | 1/1 | 0 | 2/2 | 0 |
| INJURY_STATUS_UNKNOWN | 2/2 | 0 | no positive cases | 0 |

These are intake review flags, not regulatory escalation flags. Hits count recovered gold flags; extra flags are predicted without a matching gold flag. A split with no positive cases has no measurable recall. Completeness rules read extracted fields, so an invented value can hide a missing fact and suppress its review flag ([rules](../../labs/lab03d_claims/rules.py), [scored cases](base/cases.jsonl)).

### Prompted appetite check on submissions

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Submissions | 75 | 5 |
| Valid advisory JSON | 100.0% | 100.0% |
| Exact advisory result | 89.3% | 80.0% |
| Recommendation accuracy | 90.7% | 80.0% |

| Gold recommendation class | Synthetic recall (n) | Realistic recall (n) |
|---|---:|---:|
| refer | 90.5% (n=42) | 0.0% (n=1) |
| request_information | 71.4% (n=7) | 100.0% (n=1) |
| manual_review | 96.2% (n=26) | 100.0% (n=3) |

The appetite guideline stays prompted. It produces advisory review work and cannot determine coverage, liability or payment ([guideline](../../labs/lab03d_claims/appetite-guideline.md)).

The frozen W5 submission schema has no gold page-reference target. Supplementary literal source spans are not trained or scored as gold pages ([schema](../../data/schemas/b-extract.submission.schema.json)).

This run sampled its own appetite responses. A same-deployment repeat can change them. The repeat diagnoses that variation; later tuned and mixed variants must import the chosen base appetite rows rather than sample them again.

## Run `tuned`

Fine-tuned extractor and coder. An improvement claim requires a paired comparison with the untuned base.

Deployment and model provenance: [manifest](tuned/manifest.json). Weight identity, runtime and quantization equivalence are UNVERIFIED; serving confounds remain.

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Cases | 150 | 10 |
| Valid extraction JSON | 100.0% | 100.0% |
| All fields exact | 94.7% | 50.0% |
| Critical fields exact | 94.7% | 60.0% |
| Code accuracy | 96.7% | 100.0% |
| Ticket exact reference agreement | 86.0% | 50.0% |
| Review flag recall | 92.3% | 100.0% |
| Review flag precision | 92.3% | 71.4% |
| Straight-through at target precision | 0.0% | unavailable |
| Assumed review minutes/case | 10.0000 | 10.0000 |
| Call errors | 0 | 0 |
| FNOL page reference exact | 100.0% | 100.0% |

A straight-through gate needs the recorded minimum case count and precision target. An unavailable gate result is not evidence that the target was met.

### Review flags: completeness, injury and coding

| Flag | Test hits/gold | Test extra | Realistic hits/gold | Realistic extra |
|---|---:|---:|---:|---:|
| CODE_FACT_CONFLICT | no positive cases | 0 | 1/1 | 2 |
| COMPLETENESS_REVIEW | 9/10 | 1 | 2/2 | 0 |
| INJURY_REVIEW | 1/1 | 0 | 2/2 | 0 |
| INJURY_STATUS_UNKNOWN | 2/2 | 0 | no positive cases | 0 |

These are intake review flags, not regulatory escalation flags. Hits count recovered gold flags; extra flags are predicted without a matching gold flag. A split with no positive cases has no measurable recall. Completeness rules read extracted fields, so an invented value can hide a missing fact and suppress its review flag ([rules](../../labs/lab03d_claims/rules.py), [scored cases](tuned/cases.jsonl)).

### Prompted appetite check on submissions

| Measure | Synthetic test | Realistic stand-ins |
|---|---:|---:|
| Submissions | 75 | 5 |
| Valid advisory JSON | 100.0% | 100.0% |
| Exact advisory result | 89.3% | 80.0% |
| Recommendation accuracy | 90.7% | 80.0% |

| Gold recommendation class | Synthetic recall (n) | Realistic recall (n) |
|---|---:|---:|
| refer | 90.5% (n=42) | 0.0% (n=1) |
| request_information | 71.4% (n=7) | 100.0% (n=1) |
| manual_review | 96.2% (n=26) | 100.0% (n=3) |

The appetite guideline stays prompted. It produces advisory review work and cannot determine coverage, liability or payment ([guideline](../../labs/lab03d_claims/appetite-guideline.md)).

The frozen W5 submission schema has no gold page-reference target. Supplementary literal source spans are not trained or scored as gold pages ([schema](../../data/schemas/b-extract.submission.schema.json)).

Appetite rows reused from run `base`. The recorded source manifest, case and call digests bind the exact advisory rows. Later tuned or mixed variants must use these same rows to isolate extractor and coder changes ([import provenance](tuned/manifest.json)).

## Paired changes

After minus before, using the same frozen cases, prompts and scoring contract. A gain is an improvement only when the entire paired 95% confidence interval is above zero. An interval containing zero means **no significant difference**.

| Split | Measure | Difference | Paired 95% CI | Conclusion |
|---|---|---:|---|---|
| test | extract_all_fields_exact | +0.3800 | [+0.2933, +0.4667] | improvement |
| test | extract_critical_fields_exact | +0.3800 | [+0.2933, +0.4667] | improvement |
| test | code_correct | +0.0467 | [+0.0067, +0.0867] | improvement |
| test | ticket_correct | +0.3733 | [+0.2867, +0.4600] | improvement |
| realistic | extract_all_fields_exact | +0.0000 | [-0.4000, +0.4000] | no significant difference |
| realistic | extract_critical_fields_exact | +0.1000 | [-0.3000, +0.5000] | no significant difference |
| realistic | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| realistic | ticket_correct | +0.0000 | [-0.4000, +0.4000] | no significant difference |

These small, templated samples are smoke tests. The percentile bootstrap assumes independent cases; shared templates and serving differences limit generalisation.

## Untuned repeatability beside the workflow change

Fresh calls to the same untuned deployments measure run-to-run variation. Read this interval beside any base-to-tuned interval. A measured difference alone does not establish a causal fine-tuning gain; model-version and serving differences also remain.

| Split | Measure | Base-repeat minus base | Repeat paired 95% CI | Selected after minus before | Selected paired 95% CI |
|---|---|---:|---|---:|---|
| test | extract_all_fields_exact | +0.0200 | [-0.0733, +0.1000] | +0.3800 | [+0.2933, +0.4667] |
| test | extract_critical_fields_exact | +0.0200 | [-0.0733, +0.1000] | +0.3800 | [+0.2933, +0.4667] |
| test | code_correct | +0.0267 | [-0.0133, +0.0667] | +0.0467 | [+0.0067, +0.0867] |
| test | ticket_correct | +0.0267 | [-0.0667, +0.1133] | +0.3733 | [+0.2867, +0.4600] |
| realistic | extract_all_fields_exact | -0.1000 | [-0.3000, +0.0000] | +0.0000 | [-0.4000, +0.4000] |
| realistic | extract_critical_fields_exact | -0.1000 | [-0.3000, +0.0000] | +0.1000 | [-0.3000, +0.5000] |
| realistic | code_correct | +0.0000 | [+0.0000, +0.0000] | +0.0000 | [+0.0000, +0.0000] |
| realistic | ticket_correct | -0.2000 | [-0.5000, +0.0000] | +0.0000 | [-0.4000, +0.4000] |

Repeat source: [base](base/manifest.json) and [base-repeat](base-repeat/manifest.json).

### Independent appetite repeatability

These are fresh, independently sampled appetite responses from the same untuned deployment. Agreement measures sampling stability, not accuracy or a tuning benefit.

| Split | Submissions | Both valid | Raw output agreement | Valid advisory agreement | Recommendation agreement |
|---|---:|---:|---:|---:|---:|
| test | 75 | 75 | 69.3% | 86.7% | 88.0% |
| realistic | 5 | 5 | 40.0% | 40.0% | 40.0% |

Every agreement uses all submissions as its denominator. Invalid outputs count as disagreements for advisory and recommendation agreement. Matching raw text alone does not make an output valid.

### Frozen appetite row control

These appetite rows are frozen from the comparison source. Their agreement confirms controlled row reuse, not independently sampled stability or a tuning benefit.

| Split | Submissions | Both valid | Raw output agreement | Valid advisory agreement | Recommendation agreement |
|---|---:|---:|---:|---:|---:|
| test | 75 | 75 | 100.0% | 100.0% | 100.0% |
| realistic | 5 | 5 | 100.0% | 100.0% | 100.0% |

Every agreement uses all submissions as its denominator. Invalid outputs count as disagreements for advisory and recommendation agreement. Matching raw text alone does not make an output valid.

## Full and single-step comparisons

The full tuned run calls the two tuned models. Single-step variants replay exact saved answers from the base and tuned runs. Each model sees the original document, so replay holds the other step constant. Replay is not a fresh service call or a new latency measurement. Lab 3D also holds the exact base appetite answers constant.

| Run | Split | Exact extraction | Code accuracy | Ticket agreement | Flag recall | Straight-through at 95% precision | Review min/case | USD/accepted case |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [base](base/manifest.json) | test | 56.7% | 92.0% | 48.7% | 84.6% | 0.0% | 10.0000 | USD 10.0098 |
| [base](base/manifest.json) | realistic | 50.0% | 100.0% | 50.0% | 80.0% | unavailable | 10.0000 | USD 10.0097 |
| [tuned](tuned/manifest.json) | test | 94.7% | 96.7% | 86.0% | 92.3% | 0.0% | 10.0000 | USD 10.0021 |
| [tuned](tuned/manifest.json) | realistic | 50.0% | 100.0% | 50.0% | 100.0% | unavailable | 10.0000 | USD 10.0020 |
| [tuned-extract-only](tuned-extract-only/manifest.json) | test | 94.7% | 92.0% | 81.3% | 92.3% | 0.0% | 10.0000 | USD 10.0107 |
| [tuned-extract-only](tuned-extract-only/manifest.json) | realistic | 50.0% | 100.0% | 50.0% | 100.0% | unavailable | 10.0000 | USD 10.0107 |
| [tuned-code-only](tuned-code-only/manifest.json) | test | 56.7% | 96.7% | 52.7% | 84.6% | 0.0% | 10.0000 | USD 10.0106 |
| [tuned-code-only](tuned-code-only/manifest.json) | realistic | 50.0% | 100.0% | 50.0% | 80.0% | unavailable | 10.0000 | USD 10.0105 |

A gate needs at least 30 eligible cases and observed precision of 95%. Unavailable means the gate could not be judged; it does not mean acceptance is safe. Review times, perfect human correction and hosting allocations are scenarios. Costs use the common 10,000-cases/day, 24-hour-retention basis in [cost and latency](cost_latency.md). Missing usage makes the full cost unavailable.

| After minus base | Split | Measure | Difference | Paired 95% CI | Conclusion |
|---|---|---|---:|---|---|
| tuned | test | extract_all_fields_exact | +0.3800 | [+0.2933, +0.4667] | improvement |
| tuned | test | extract_critical_fields_exact | +0.3800 | [+0.2933, +0.4667] | improvement |
| tuned | test | code_correct | +0.0467 | [+0.0067, +0.0867] | improvement |
| tuned | test | ticket_correct | +0.3733 | [+0.2867, +0.4600] | improvement |
| tuned | realistic | extract_all_fields_exact | +0.0000 | [-0.4000, +0.4000] | no significant difference |
| tuned | realistic | extract_critical_fields_exact | +0.1000 | [-0.3000, +0.5000] | no significant difference |
| tuned | realistic | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned | realistic | ticket_correct | +0.0000 | [-0.4000, +0.4000] | no significant difference |
| tuned-extract-only | test | extract_all_fields_exact | +0.3800 | [+0.2933, +0.4667] | improvement |
| tuned-extract-only | test | extract_critical_fields_exact | +0.3800 | [+0.2933, +0.4667] | improvement |
| tuned-extract-only | test | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-extract-only | test | ticket_correct | +0.3267 | [+0.2333, +0.4133] | improvement |
| tuned-extract-only | realistic | extract_all_fields_exact | +0.0000 | [-0.4000, +0.4000] | no significant difference |
| tuned-extract-only | realistic | extract_critical_fields_exact | +0.1000 | [-0.3000, +0.5000] | no significant difference |
| tuned-extract-only | realistic | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-extract-only | realistic | ticket_correct | +0.0000 | [-0.4000, +0.4000] | no significant difference |
| tuned-code-only | test | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | test | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | test | code_correct | +0.0467 | [+0.0067, +0.0867] | improvement |
| tuned-code-only | test | ticket_correct | +0.0400 | [+0.0133, +0.0733] | improvement |
| tuned-code-only | realistic | extract_all_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | realistic | extract_critical_fields_exact | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | realistic | code_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |
| tuned-code-only | realistic | ticket_correct | +0.0000 | [+0.0000, +0.0000] | no significant difference |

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
- [Participant guide](../../docs/labs/lab03d.md)
- [Dated price evidence](../lab00/prices.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
