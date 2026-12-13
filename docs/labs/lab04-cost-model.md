# What does MAI reinforcement fine-tuning cost?

MAI reinforcement fine-tuning (RFT) is charged for training time, not for the
number of input tokens. Multiply billable job-hours by the training tier's hourly
rate. A model grader adds separate inference charges. Hosting and testing the
result add separate costs ([Microsoft Foundry cost guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

## Learn

### Why this matters in financial services

A fine-tuning business case needs a defensible cost before anyone signs off
the spend. RFT is billed by job-hour, so a guess based on row count can be
far off. This page shows how to price one measured run and how to scale it
with the uncertainty visible.

### How the cost adds up

```mermaid
flowchart LR
  H[Billable job-hours<br/>from the service event] --> TR[Training cost]
  R[Tier hourly rate<br/>dated price receipt] --> TR
  TR --> TOT[Experiment total]
  GR[Model-grader inference<br/>if used] --> TOT
  EV[Test inference<br/>input and output tokens] --> TOT
  HO[Hosting hours<br/>x hosting rate] --> TOT
```

The training, token and hosting lines are implemented by `estimate_cost()` in
[labs/lab04/evidence_pack.py](../../labs/lab04/evidence_pack.py). Lab 4 uses a
Python grader, so it has no model-grader line.

### Design choices and trade-offs

- **Use the service's billed-hours event.** Rejected: elapsed wall-clock time,
  because it includes queue time and work that is not billed.
- **Developer tier for the pilot.** Rejected: Global, because its dated rate
  is twice the Developer rate. The trade-off is that Developer jobs can be
  pre-empted.
- **Scale from measured pilots with stated assumptions.** Rejected: a per-task
  price from one run, because work does not have to grow linearly with task
  count.
- **Hosting and evaluation are separate lines.** Rejected: a training-only
  estimate, because a deployment keeps costing money while it exists.

### What good looks like and how it is measured

Good means every cost line has a dated rate and a measured or clearly labelled
quantity, unknown values stay **UNVERIFIED**, and allowances are never added
to measured estimates. The corrected run is the worked example: 1.250 billed
hours at USD 40 per job-hour gives USD 50.00.

### Time and cost

Allow 20 minutes. Reading this page costs nothing. Sources are listed at the
end of the page.

## Do

These steps read saved receipts. No step creates a cloud resource.

### 1. Pick the available tier and its rate

**Do this.** Check model access and refresh the hourly rate before a new run.
The public East US 2 USD list rates retrieved on 11 December 2026 are below
([dated API receipt](../../evidence/lab04/t75/pricing.json),
[Azure Retail Prices API](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)).

| MAI-Code-1.1-Flash RFT tier | USD per job-hour | Three billable hours | Availability evidence |
|---|---:|---:|---|
| Developer | 40 | 120 | Advertised in the observed catalog; earlier job admission succeeded |
| Global | 80 | 240 | Advertised in the observed catalog; this lab uses Developer |
| Data Zone | 88 | 264 | Retail meter only; not advertised as supported by the observed catalog |

The [catalog receipt](../../evidence/lab04/base-catalog.json) and
[Developer admission](../../evidence/lab04/v3-developer-tier-wire.json) support the
availability column. A listed price alone proves neither training access nor
deployment access. The API also lists MAI-Code-2-Flash RFT rates, but those meters
do not establish access to that model ([pricing receipt](../../evidence/lab04/t75/pricing.json)).

**You should see.** A supported training tier and a dated price, with training
and hosting listed separately. Developer jobs can be pre-empted. Paused time
does not incur training charges ([cost guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**What just happened.** The hourly rate prices the work. It does not predict how
long the run will take. Developer's lower rate does not promise a shorter
elapsed time ([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)).

**If it goes wrong.** Preserve the access error and use an available tier only
after checking its cost. Do not substitute an unsupported tier because its
price appears in the table.

### 2. Read the first 40-task attempt

**Do this.** Read the [first attempt's status](../../evidence/lab04/t75/training-status.json)
alongside the fields below. The [current report](../../evidence/lab04/README.md)
keeps that attempt separate from its authorized corrected retry. The frozen
input has 40 training tasks and ten
validation tasks. Twenty test tasks remain outside training and validation;
ten of those are realistic-style synthetic tasks, not human gold
([data manifest](../../data/packs/mai-code-repair/manifest.json)).

| Measurement | Current value |
|---|---|
| Job outcome | Failed; no final model, result files or validation rewards reported |
| Service-reported billable training duration | `0.000` hours (0 seconds), from the terminal billed-hours event |
| Service-reported billable job-hours for the 40-task attempt | `0.000`; this failed attempt does not measure completed training |
| Creation-to-finish elapsed time | 34 minutes 13 seconds (2,053 seconds), from the current status receipt |
| Training-start event to terminal finish | 8 minutes 36 seconds (516 seconds); an observed interval, not billed duration |
| Service-reported trained tokens | Unavailable; the terminal field is null |
| Training estimate from service-reported billed hours | USD 0.00 at USD 40 per job-hour; not an invoice |
| Invoice-confirmed training charge | Unavailable |
| Planning allowance | USD 120 for at most three Developer job-hours |

The current status records creation at 19:12:37 and completion at 19:46:50 UTC
on 11 December 2026. Its billed-hours event at 19:43:09 says
`Training hours billed: 0.000`. The service rejected the Python
grader because it lacked explicit pass/fail semantics and requested a
`pass_threshold`. Preserve that outcome alongside the zero-hour event; it is
not evidence of free completed training
([terminal status](../../evidence/lab04/t75/training-status.json),
[complete events](../../evidence/lab04/t75/training-events.json)).

The immutable cleanup snapshot recorded an earlier completion timestamp of
19:43:09 UTC, giving 1,832 elapsed seconds and a 295-second training-event
interval. The service later revised `finished_at` to 19:46:50. The current
totals above use that newer status; the earlier bytes and their hash remain
preserved, and neither timestamp changes the explicit zero billed hours
([archived status](../../evidence/lab04/t75/artifact-archive/training-status.json),
[archive manifest](../../evidence/lab04/t75/artifact-archive.json),
[reconciled accounting and source hashes](../../evidence/lab04/t75/accounting-summary.json)).

The allowance is a bound, not an actual charge. Retain the exact status, event
and usage receipts. The observed 516-second interval starts at the explicit
`Training started.` event and ends at the job's terminal timestamp. It can
include nontraining work and does not replace the explicit billed-hours event
([events](../../evidence/lab04/t75/training-events.json)). Microsoft's
RFT example excludes preprocessing and model creation from training charges
and expresses billed time in hours rounded to two decimal places
([cost guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**You should see.** Separate values for elapsed time, observed training time,
service-reported usage and the invoice when available. Missing fields stay
unavailable. A cancellation can leave usable training telemetry without a
deployable model; the run evidence must record the actual outcome.

**What just happened.** The failed attempt supplies elapsed-time and
service-reported billing evidence. It establishes neither a cost to complete
40 training tasks nor a throughput to scale to a larger dataset. No trained
token count was returned. When available, that count describes usage; it is
not the pricing multiplier for RFT
([cost guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**If it goes wrong.** A failed run or one stopped by the cap is an incomplete
measurement: it does not reveal the cost to finish training on 40 tasks. Keep
any measured cost, completed steps and stopping reason, and leave completion
cost unknown. This attempt reported no completed-step rewards
([events](../../evidence/lab04/t75/training-events.json)).

### 2a. Read the successful corrected run beside the failure

**Do this.** Open the corrected run's [accounting summary](../../evidence/lab04/t75-retry1/accounting-summary.json)
and [service events](../../evidence/lab04/t75-retry1/training-events.json).
It completed the same 40 training tasks and ten validation tasks. The only
training-request correction was explicit grader metadata `pass_threshold: 0.5`
([payload difference](../../evidence/lab04/t75-retry1/retry-payload-diff.json)).

| Measurement | Corrected run |
|---|---|
| Outcome | Succeeded at 21:54:37 UTC on 11 December 2026 |
| Service-reported billable duration | 1.250 hours (4,500 seconds) |
| Training estimate | USD 50.00 at the dated Developer rate of USD 40 per job-hour |
| Creation-to-finish elapsed time | 1 hour 45 minutes 50 seconds (6,350 seconds) |
| Training-start event to terminal finish | 1 hour 26 minutes 2 seconds (5,162 seconds); not billed duration |
| Trained tokens | 21,308; descriptive usage, not the RFT pricing multiplier |
| Invoice-confirmed charge | Unavailable |

The service event says `Training hours billed: 1.250`. Use that duration for
the USD 50.00 list-price estimate. Do not replace it with either elapsed-time
interval or add the USD 120 allowance to the measured estimate
([accounting and source hashes](../../evidence/lab04/t75-retry1/accounting-summary.json),
[dated rate](../../evidence/lab04/t75-retry1/pricing.json)). Hosting and frozen-set
inference are separate in the [current scorecard](../../evidence/lab04/scorecard.md).

**You should see.** One successful pilot with a service-reported training
duration, beside the failed first attempt's zero billed hours. The invoice
remains unverified. The [telemetry](../../evidence/lab04/t75-retry1/telemetry.json)
also records step-0 validation reward 0.8961 and final step-5 reward 0.7986.
The reward fell. These ten-task aggregate means do not support a paired
significance test or prove a quality gain.

**What just happened.** This run establishes a measured training-cost example
for this exact model, workload and configuration. It does not establish a
per-task price or linear scaling to a larger dataset
([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**If it goes wrong.** Keep the service event, dated rate and invoice separate.
If a future run changes the dataset, epochs, response lengths, validation
frequency or grader, measure that run again. A successful training job can
still produce a model that does not improve the task.

### 3. Estimate a larger dataset cautiously

**Do this.** Run a small, representative pilot before committing the larger
budget. Keep the model, tier, epochs, batch size, response limits, grader,
compute multiplier and validation settings fixed. Record the accepted service
settings, completed training steps and billable duration. Start with a second
pilot at a larger size if you need a defensible scaling estimate
([cost-control guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management),
[model-specific RFT controls](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/notebooks/demo.ipynb)).

**You should see.** A range for job-hours under explicit assumptions, then a
cost range calculated as `job-hours x hourly rate`. Include hosting and
evaluation separately. A practical planning model is:

```text
estimated hours = fixed training overhead
                + training steps x measured hours per training step
                + validation runs x measured hours per validation run
estimated training cost = estimated hours x applicable hourly rate
```

This is a planning method, not Microsoft's billing algorithm. Fit its terms
from measured pilots only. If telemetry does not separate training and
validation, use the combined measured time per completed step, keep the
validation cadence fixed, and state that the components cannot be separated.
Do not invent overhead or throughput values. The failed 40-task attempt above
cannot calibrate this model, including by multiplying its reported zero hours.

**What just happened.** You have made the uncertainty visible. Scaling
`measured 40-task hours x new task count / 40` is only a rough scenario, and
only after that 40-task run completes. It assumes comparable task and answer
lengths, the same settings and approximately proportional work. It is not a
quote or a confidence interval. More frequent validation, more evaluation
samples and greater exploration add work; accepted settings vary by model
([pinned MAI controls](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/notebooks/demo.ipynb)).

**If it goes wrong.** When pilots have different settings, incomplete runs or
large timing variation, do not publish a per-task price. Report the measured
range and price another bounded pilot. Give a larger run its own cancellation
deadline and budget. Queue time and Developer pre-emption affect scheduling,
so elapsed-time forecasts remain separate from billable-hours forecasts
([cost guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

### 4. Add the cost of using the result

**Do this.** Add evaluation inference and the tuned deployment's lifetime to
the training estimate, as `estimate_cost()` in
[labs/lab04/evidence_pack.py](../../labs/lab04/evidence_pack.py) does. The dated MAI-Code-1.1-Flash tuned-serving rates are USD
0.36 per hosting hour, USD 0.20 per million input tokens and USD 1.20 per million
output tokens ([dated pricing record](../../evidence/lab04/prices.json),
[Microsoft model pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)).

**You should see.** Training, any model-grader inference, test inference and
hosting as separate cost lines. Use the actual deployment lifetime, not just
the time spent making requests ([cost guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**What just happened.** The estimate now covers the experiment rather than
only its training step. Lab 4 uses a Python grader; it does not use a model
grader's token-price formula ([grader source](../../labs/lab04/grader.py)).

**If it goes wrong.** If the tuned model cannot be deployed, report the exact
deployment outcome and leave deployed quality, inference usage and serving
break-even unavailable. Delete any owned deployment after testing and confirm
deletion before closing the resource record
([deployment guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).

## Sources

- [Microsoft Foundry fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Fine-tuning model and tier support](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)
- [Azure Retail Prices API, MAI East US 2](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Dated retail response](../../evidence/lab04/t75/pricing.json)
- [Microsoft model pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
- [Pinned MAI code-repair notebook and RFT controls](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/notebooks/demo.ipynb)
- [Deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Frozen Lab 4 data manifest](../../data/packs/mai-code-repair/manifest.json)
- [Current Lab 4 evidence](../../evidence/lab04/README.md)
- [Terminal 40-task attempt status](../../evidence/lab04/t75/training-status.json)
- [Complete 40-task attempt events](../../evidence/lab04/t75/training-events.json)
- [Immutable cleanup-time status snapshot](../../evidence/lab04/t75/artifact-archive/training-status.json)
- [Reconciled accounting and source hashes](../../evidence/lab04/t75/accounting-summary.json)
