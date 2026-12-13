# Lab 4: observed MAI results

Snapshot: 2026-12-12T00:10:56+00:00. Training status: **succeeded**. Serving: **scored**.
[Accepted job](t75-retry1/training-submit.json) · [status snapshot](t75-retry1/report-status.json) · [serving receipt](t75-retry1/serving-outcome.json).



## Attempts kept separately

| Attempt | Job | Status | Service-reported billed hours | Final model |
|---|---|---|---:|---|
| [First attempt](t75/training-status.json) | `ftjob-01027c3d0dd14a3eadbc219497c7cf3a` | failed | 0.000 | No final model |
| [Q34 corrected retry](t75-retry1/report-status.json) | `ftjob-e2c79e98a86149efbf52a1795260b782` | succeeded | 1.250 | Returned |

Reported hours are service usage evidence, not invoices. A failed attempt cannot establish completion cost.

Q34 authorizes this one corrected retry with `pass_threshold = 0.5`. The executable revision 1.2.0 grader source is unchanged; the request hashes confirm that ([first request](t75/training-request.json), [retry request](t75-retry1/training-request.json)). Training settings and frozen datasets remain fixed. This is a configuration correction, not selection on frozen-test results ([exact payload difference](t75-retry1/retry-payload-diff.json)).


The base has **no deployed score**. Earlier serving attempts were rejected
([Global Standard response](base-arm-error.json), [Developer response](base-developer-arm-error.json)).
Only the two authorized T75 MAI1 attempts use first and final service validation telemetry in place of a deployed-base comparison.
It does not supply a paired base-versus-tuned test or a fine-tuning improvement claim.

## Service validation telemetry

Mean grader reward on **10 validation tasks**, including the edit penalty,
**not pass@1**. These tasks are separate from the 20 frozen deployed-model tests.
[Grader](../../labs/lab04/grader.py) · [saved telemetry](t75-retry1/telemetry.json).

| Observation | Reported value |
|---|---|
| First validation reward | 0.896071, step 0 |
| Final validation reward | 0.798571, step 5 |
| Validation at service step 0 | reported |
| Paired 95% interval | Unavailable from aggregate rewards |
| Significance | No significance test possible from these aggregates |

The final job model is chosen without selecting on validation or frozen test scores.
No deployed untuned score is inferred even if a service step 0 is reported.

![Observed service reward points](t75-retry1/training.png)

## Frozen deployed-model results

The frontier is a different model used as a reference. Each result uses one
first response per case, the same frozen prompt and the hidden tests. Request
errors remain failed cases. Individual Wilson intervals describe each model's
pass rate; they are not paired fine-tuning-effect intervals.

### All 20 frozen tasks

| Deployment result | n | Pass@1 | Wilson 95% interval | Request errors |
|---|---:|---:|---|---:|
| Final tuned model (after) | 20 | 20/20 (100.0%) | 83.9% to 100.0% | 0 |
| Frontier reference (different model) | 20 | 20/20 (100.0%) | 83.9% to 100.0% | 0 |
### 10 ordinary synthetic tasks

| Deployment result | n | Pass@1 | Wilson 95% interval | Request errors |
|---|---:|---:|---|---:|
| Final tuned model (after) | 10 | 10/10 (100.0%) | 72.2% to 100.0% | 0 |
| Frontier reference (different model) | 10 | 10/10 (100.0%) | 72.2% to 100.0% | 0 |
### 10 realistic-style synthetic tasks

| Deployment result | n | Pass@1 | Wilson 95% interval | Request errors |
|---|---:|---:|---|---:|
| Final tuned model (after) | 10 | 10/10 (100.0%) | 72.2% to 100.0% | 0 |
| Frontier reference (different model) | 10 | 10/10 (100.0%) | 72.2% to 100.0% | 0 |

All cases, including the realistic-style subset, are synthetic and not human
gold ([data provenance](../../data/packs/mai-code-repair/README.md)). This small
workshop set does not establish an MVP quality bar.

Frozen test SHA-256: `fcf48c094d0f88783d0353cc0e9956769b70dd570f7f717f4ffb961f49aca84e`.

## Training cost and elapsed time

| Quantity for this 40-task run | Value |
|---|---|
| Training / validation / frozen test tasks | 40 / 10 / 20 |
| Service-reported trained tokens | 21308 |
| Billed job-hours | 1.2500 |
| Training charge estimate from service-reported hours | 50.0000 USD |
| Observed training-event interval, after explicit paired pauses | 1.4339 hours |
| Timeline-based estimate, not billing | Not used: service-reported billed hours are available |
| Actual invoice cost | UNVERIFIED |
| Authorized training allowance | USD 120; not a charge |
| Tuned hosting and test inference estimate | 0.1767 USD |

RFT uses job-hours, not training tokens. Developer is USD 40/job-hour and Global
USD 80/job-hour in the [fresh retail receipt](t75-retry1/pricing.json). Queue and
preprocessing are separate from billed training; see the
[billing guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).
The [accounting summary](t75-retry1/accounting-summary.json) retains actual event bounds,
missing billing fields and uncertainty. Use the [customer cost method](../../docs/labs/lab04-cost-model.md)
for larger datasets, including the added work from interval-1 validation.
The [serving accounting](t75-retry1/serving-accounting.json) distinguishes zero attempted operations from missing token or hosting measurements. This run's uploaded files are archived and deleted ([cleanup](t75-retry1/artifact-cleanup.json)).

## Sources

- [RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Immutable request](t75-retry1/training-request.json)
- [Telemetry and source hashes](t75-retry1/telemetry.json)
- [Accounting and source hashes](t75-retry1/accounting-summary.json)
- [Current MAI2 access check](t75/mai-code-2-probe.json)
