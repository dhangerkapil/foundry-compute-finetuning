---
sidebar_label: "MC-3: Operations and economics"
description: "Measure Managed Compute latency and throughput, inspect Azure Monitor telemetry, compare serving costs, and prepare an open-weight distillation example."
---

# MC-3: Operations and economics

**Time:** plan 45 minutes for saved evidence and the calculator. A live run also needs the provisioning time from [MC-2](mc-02-lora-multi-lora.md#time-and-cost).  
**Estimated cost:** the saved-evidence path runs locally. A live two-H100 target has a GPU-only list-price estimate of USD 15.82 per hosted hour, including idle time; Content Safety and other services are additional ([dated price snapshot](../../evidence/v2/hc1/prices.json)).  
**Prerequisites:** [MC-1](mc-01-deploy-and-call.md), [MC-2](mc-02-lora-multi-lora.md), and the [workshop Python environment](../../setup/README.md). Live measurements need a target and compatible registered adapter that you own.  
**What you build:** a load-test report, a telemetry receipt, a serving-cost scenario, a package comparison, and student-training JSONL from an open-weight teacher.  
**Evidence you produce:** files under the git-ignored `outputs/mc03/` folder. The notebook separates saved measurements, new live measurements and illustrative calculations.

## Overview

A model can be accurate and still be a poor fit for a workload. A customer-service queue may arrive in short bursts;
a document pipeline may run continuously. The same model and GPUs can have very different cost per useful answer in
those two settings. Managed Compute charges for dedicated GPU capacity, while fine-tuned serverless deployments combine
token charges with hosting charges ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview),
[fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

This chapter connects three questions: can the serving meet the workload, does the model meet the quality bar, and what
does each accepted item cost? The worked example uses financial-services coding requests. The method applies equally to
support classification, document extraction and other industries' structured tasks.

## Learn

### Keep one serving target for the comparison

Reuse the deployment architecture and lifecycle from [MC-2](mc-02-lora-multi-lora.md#one-target-many-adapters).
MC-3 measures the base and **one** chosen adapter on a single fresh target. The saved MC-2 target has already been
deleted. This flow shows the MC-3 measurement order; its [live runner](../../labs/mc03/run_measurement.py) saves evidence
before the [offline comparison](../../labs/mc03/historical_comparison.py).

```mermaid
flowchart TD
  Q["Check quota and ownership"] --> T["One target and one adapter"]
  T --> S["Content Safety input prechecks"]
  S --> L["Timed base and adapter load test"]
  L --> D["Teacher capture and Safety checks"]
  D --> M["Active target and adapter metrics"]
  M --> C["Delete adapters, then target"]
  C --> H["Post-delete account metrics"]
  H --> E["Offline economics and historical Pareto"]
```

Calling the target's deployment name selects the untuned base. Calling an adapter deployment's name selects that
adapter on the target ([LoRA deployment how-to](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)).
Keep the base version, prompt set, reasoning setting and token budget fixed. Record concurrency separately: one request
in flight measures a different operating point from four requests in flight.

### Know what each measurement means

The definitions below are implemented by [`operations.run_load_test`](../../labs/mc03/operations.py).

| Measurement | Meaning | How to use it |
|---|---|---|
| Concurrency | Maximum number of model requests in flight in a test block | Record it beside every latency and throughput value |
| p50 latency | Median successful model-call wall time | Describes a typical successful call in this run |
| p95 latency | 95th percentile of successful model-call wall times | Compare with the model-call portion of your latency budget |
| Request throughput | Successful requests divided by the test block's elapsed time | Use only for the tested prompt lengths, token budget and concurrency |
| Completion-token throughput | Reported completion tokens divided by elapsed time | Includes the completion usage reported by the API; it is not visible words per second |
| Per-call tokens per second | A call's completion tokens divided by its own wall time | Do not add these rates to estimate shared-target capacity |
| Errors and incomplete work | Retained outcomes, including failed calls and work not admitted before the deadline | Report alongside the percentiles; a fast successful subset can hide failures |

These are non-streaming Chat Completions measurements. They are not time to first token. The live runner checks input
and output safety outside the timed model calls. A complete application latency budget must include its input checks,
output checks, tools and queueing. Small load tests establish an operating point, not a capacity guarantee.

**What the saved evidence can establish.** The [MC-2 build](../../evidence/v2/mc/README.md) made 300 scoring calls on
50 development cases, twice per arm. Its saved p95 latencies were 0.73 seconds for the base, 0.90 for the step-10 adapter
and 0.89 for the step-5 adapter. Those are scoring observations. They are not a concurrency sweep or a saturation test.
The [`summarize_saved_rows`](../../labs/mc03/operations.py) path labels the distinction instead of inventing throughput.

The [MC-3 measured operations report](../../evidence/v2/mc/mc03/measured/README.md) adds the dedicated load test,
with its [latency and throughput chart](../../evidence/v2/mc/mc03/measured/latency-throughput.png). Read the successful,
failed and missing counts beside each concurrency point. The eight short operations prompts and small samples do not
establish model quality, a general capacity limit or a workload SLA. The report also preserves Safety, teacher-label,
telemetry and confirmed cleanup outcomes.

The captured runner kept its original `incomplete` exit: it read a cleanup-status field from the wrong return object.
The [reconciled report](../../evidence/v2/mc/mc03/measured/README.md) independently verifies all 96 load observations,
12 teacher captures, 12 student-data rows and deleted resources. It preserves that reporting defect and the telemetry
limitations. No student training or quality gain is claimed.

The adapters were partial checkpoints from a stopped pilot. Their [MC-2 development results](mc-02-lora-multi-lora.md#comparing-adapters-fairly-same-serving)
demonstrate the comparison method; they are not a sealed-final quality claim.

### Read token and GPU telemetry without guessing

Azure Monitor exposes metric definitions, units, dimensions and time series. Query the definitions before choosing a
metric, then filter deployment-specific metrics by the supported deployment dimension
([monitor Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models),
[Metrics REST API](https://learn.microsoft.com/rest/api/monitor/metrics/list)).
[`operations.collect_metrics`](../../labs/mc03/operations.py) checks the account and live target scopes, records the
definitions it finds, and requests supported token and GPU series. Adapter reads use the account's deployment-name
dimension; GPU reads use the target. This is telemetry collection, not a billing query.

The saved [MC-1 telemetry receipt](../../evidence/v2/mc/mc01/step5_metrics.json) contains one request point after two calls,
and empty input/output token arrays. Its summary says `total: 0`, but **an empty series is missing evidence, not proof
that zero tokens were used**. That receipt's saved definitions contain no GPU metric. MC-3 distinguishes `no_samples`
from an observed numeric zero and reports an absent GPU series as unobserved. Do not turn GPU allocation or elapsed
hosting time into a utilization measurement.

Collect the active target-scoped GPU definitions and samples **before deletion**, while the target resource still
exists. The [runner's `active_metrics`](../../labs/mc03/run_measurement.py) now captures before-load discovery and a
final capture before cleanup, including after a measurement failure. It writes distinct
`metrics-target-before-load.json`, `metrics-adapter-before-load.json`, `metrics-target-active.json` and
`metrics-adapter-active.json` receipts. They are separate from later `monitor*.json`
account reads, and a failed or missing active capture stays visible.

The saved [MC-3 adapter capture](../../evidence/v2/mc/mc03/live/metrics-adapter-active.json) queried the adapter under the
wrong Managed Compute child resource type and received HTTP 400. That child-scope failure cannot establish whether
GPU telemetry is available. Its account-scope series is separate evidence. The
[target capture](../../evidence/v2/mc/mc03/live/metrics-target-active.json) also records a child-scope HTTP 400; keep that
limitation visible. Returned account samples with zero values do not replace the nonzero token usage in model responses.

Metrics can arrive after the calls. Save the UTC measurement window, delete the target when the measurement ends,
and read the historical account telemetry again if needed. A post-delete read cannot rediscover a deleted target's
resource-scoped definitions. Keep any missing data visible; do not keep GPUs idle while waiting for a chart
([MC-1 metrics lesson](mc-01-deploy-and-call.md#5-read-the-metrics)).

The saved [post-delete Monitor readings](../../evidence/v2/mc/mc03/monitor-readme.md) show 48 requests for the base and
60 for the adapter, including its 12 teacher calls. The corresponding input/output token totals are 5,238/2,320 and
32,450/2,941. Earlier active readings contained zero samples before ingestion completed. These overlapping windows
are separate observations, not totals to add. GPU utilization remains unestablished.

### Compare costs at a declared workload

The calculator uses public [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
snapshots. It preserves the source file hash, date, exact meter and unit. A list price is a planning input, not your
invoice or proof that a deployment is available to your account.

The formulas in [`economics.compare_scenario`](../../labs/mc03/economics.py) are:

```text
Managed Compute = hosted hours x instances x GPUs per instance x USD per GPU-hour
Serverless      = hosted hours x USD per hosted hour
                  + input tokens / 1,000,000 x input price
                  + output tokens / 1,000,000 x output price
Cost per accepted item = serving cost / number of items accepted by the fixed acceptance rule
```

Hosted hours include idle time. Provisioning and deletion timestamps give a conservative workshop hosting window.
GPU capacity is shared by the base and its adapters: do not charge a full target to every adapter and then add the
figures as if they were separate deployments ([MC-2 serving and cost](mc-02-lora-multi-lora.md#time-and-cost)).

The dated East US 2 planning rates used by the default example are:

| Serving option | Hosting | Input, USD per million tokens | Output, USD per million tokens |
|---|---:|---:|---:|
| Managed Compute, H100 Global | 7.91 per GPU-hour | Included in the GPU model | Included in the GPU model |
| Managed Compute, H100 Data Zone | 8.701 per GPU-hour | Included in the GPU model | Included in the GPU model |
| Fine-tuned gpt-oss-20b serverless | 0.30 per hosted hour | 0.07 | 0.30 |
| Fine-tuned MAI-Code-1.1-Flash Global | 0.36 per hosted hour | 0.20 | 1.20 |

Sources, read 14 December 2026: [GPU meters](../../evidence/v2/hc1/prices.json),
[gpt-oss-20b meters](../../evidence/v2/hc1/training_prices.json),
[MAI meters](../../evidence/v2/mai/retail-prices.json).
The older gpt-oss-20b meter names omit the tier, so their Global mapping remains a planning assumption. The Retail API
also lists two Managed Compute hosting meters whose applicability is **UNVERIFIED**; the calculator discloses them
and does not silently include them in the GPU model. Training, networking, storage, Content Safety and hosted-agent
infrastructure are outside this serving-only estimate.

For the **illustrative** default workload of 100,000 items, 1,500 input tokens and 150 output tokens per item, and
730 hosted hours, the estimates are USD 11,548.60 for one two-H100 Global target, USD 234.00 for tuned gpt-oss-20b,
and USD 310.80 for tuned MAI-Code-1.1-Flash. Those figures assume the same token workload to explain the arithmetic.
They do not establish equal quality, equal output lengths or equal service capacity. Replace the workload assumptions
with measured values when available. A package comparison also needs each candidate's own captured usage.

A **break-even volume** is where two cost lines cross. The crossing is only operationally useful if the target can
serve that volume within the latency budget. Supply measured throughput for the intended workload and concurrency;
without it, feasibility stays unverified. A negative crossing, parallel lines or zero accepted items do not produce
a useful finite break-even or accepted-item cost.

### A cost-down choice compares whole packages

A package includes model and version, adapter, prompt, reasoning setting, token budget and serving configuration.
Moving from a gpt-oss-120b adapter to tuned gpt-oss-20b changes several of those at once. Compare their observed quality,
cost per accepted item and latency as packages; do not attribute every difference to model size or fine-tuning alone.

A **Pareto chart** shows the choices for which no other measured package is at least as good in every reported
dimension and strictly better in one. MC-3 checks quality, cost per accepted item and p95 latency. Its chart requires
complete measured packages with a common split, quality metric and acceptance rule. Validation summaries, missing
latency, or unrelated datasets cannot fill a point. These checks are in
[`economics.pareto_report`](../../labs/mc03/economics.py).

**Historical descriptive matched-package comparison.** The [saved comparison](../../evidence/v2/mc/mc03/historical/README.md)
uses all 50 seeded MC-2 development cases. It verifies the input dataset hash and exact prompt/gold equality, then
rescores every captured output with the same `code_score`. It retains round-1 gpt-oss-20b serverless SFT with one repeat,
the gpt-oss-120b base, and both partial RFT checkpoints with two repeats each. No repeat or package is dropped to
improve the chart. See [`historical_comparison.compare`](../../labs/mc03/historical_comparison.py) and the
[complete evidence and settings](../../evidence/v2/mc/mc03/historical/comparison.json).

Its cost measure is **USD per correct returned observation**. Managed Compute uses the observed MC-2
create-to-confirmed-delete GPU window, including idle time, allocated equally among its three equal-size arms.
Serverless uses the matched observations' measured tokens plus **one assumed hosted hour**; the actual historical
idle period is unknown. The saved serverless latency includes client transport and retry behavior. Those accounting
windows and decoding settings differ, so these are descriptive package trade-offs, with no model-size causality,
quality-gain or significance claim, deployment selection, or business-release claim. This synthetic development
subset has no matched realistic-set result here ([historical qualifications](../../evidence/v2/mc/mc03/historical/README.md)).

**The round-3 paired comparison was not completed (time-boxed).** The [final round-3 report](../../evidence/round3/RESULTS-R3.md)
records the selection separately from the comparison. On validation data, A-code selected epoch 2; A-extract and B-code
are `fallback_required`, and the B-extract grid is incomplete. The A-code paired held-out comparison measured the
untuned base (100 of 100 answers) but captured no tuned answers, so there is no measured round-3 gain, no-gain result
or regression. A selected epoch is not a held-out result, so the notebook plots no round-3 package. It shows the
historical chart and this separate status. Historical observations do not fill the missing round-3 result.

Acceptance needs its own definition. Accuracy against known evaluation labels is not automatically a rule that can
accept an unseen business item. For example, a financial-services intake queue might require a valid schema, quoted
evidence and escalation rules before routing to a person. Agree the rule and its precision target before measuring
accepted-item cost ([round-3 metric limits](../../evidence/round3/TIMEBOXED-RESULTS.md#what-realistic-packets-changed)).

### Distillation starts with traceable teacher labels

**Distillation** uses a teacher's answers as training examples for a student
([teacher-student example](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/05-data-and-distillation/01-teacher-student-basics)).
Here the teacher is a registered gpt-oss-120b adapter, and the student dataset is prepared for gpt-oss-20b supervised
fine-tuning. The gpt-oss model family is Apache-2.0
([gpt-oss model card](https://huggingface.co/openai/gpt-oss-20b)). This workshop uses no outputs from proprietary
Microsoft-hosted models as training labels.

The data flow is implemented in [`distillation.py`](../../labs/mc03/distillation.py):

1. Select a small, fixed sample from the training split and remove the existing assistant label from the request.
2. Call the registered open-weight teacher. Preserve the source hashes, deployment provenance, token usage and errors.
3. Check Content Safety and the required output schema. Keep a rejection receipt for unusable answers.
4. Write only accepted teacher answers into the student's SFT JSONL, with a provenance receipt.

Keep validation, development and sealed-final examples out of teacher-label generation. Do not repair teacher answers
using held-out labels. Safety and schema checks do not establish label correctness: review accepted labels before
submitting SFT. The existing partial-checkpoint teacher is a data-flow demonstration, not proof that it is a better
teacher. Producing JSONL does not train a student or establish a cost-down gain. Student training and paired evaluation
are separate work, and remain unexecuted in this demonstration.

### Safety and cleanup are operational steps

Managed Compute has no built-in content filter. The workshop calls Azure AI Content Safety explicitly on the input
and output ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview),
[Content Safety overview](https://learn.microsoft.com/azure/ai-services/content-safety/overview)).
[`operations.content_safety`](../../labs/mc03/operations.py) reuses the MC-1 call. The separate load measurement does
not claim that its model-only latency includes those checks.

Delete adapter deployments first, then their target, and confirm absence. MC-3 reuses
[`mc02.teardown`](../../labs/mc02/mc02.py), which checks the saved ownership receipt before deletion. It does not
delete resources merely because their names look familiar ([MC-2 teardown](mc-02-lora-multi-lora.md#6-tear-down)).

### Design choices

- **Reuse MC-1 and MC-2.** Their notebooks teach provisioning, guards, identity and teardown. Duplicating them here
  would create a second lifecycle to maintain.
- **Bound the load test.** Keep failed calls and fix the request limit, timeout and concurrency before running. A
  run-until-good-result loop would hide reliability problems.
- **Preserve missing telemetry.** An absent GPU metric or delayed token series is a useful limitation to report.
  Substituting allocated GPUs for measured utilization would answer a different question.
- **Use public list prices.** The chapter compares workload assumptions without querying billing APIs. A measured
  invoice requires a separate reconciliation; the calculator does not claim one.
- **Separate historical and final evidence.** Show the matched historical packages with their accounting assumptions,
  and keep the missing round-3 result pending. Neither validation-only nor unmatched results qualify for the final chart.
- **Prepare a small distillation dataset first.** The lesson makes lineage and validation inspectable before a
  student training job adds cost and another quality question.

## Do

Open [`mc03_operations_economics.ipynb`](../../labs/mc03/mc03_operations_economics.ipynb) with the workshop `.venv`
kernel. **Run all is offline by default:** keep `LIVE = False`. The optional live runner reuses the MC-2 lifecycle
for creation and teardown. Commands below run from the repository root.

### 1. Read setup and saved evidence

**Do this:** run notebook section **1 Setup and saved evidence** and inspect the source paths. Its saved-call summary
uses [`operations.summarize_saved_rows`](../../labs/mc03/operations.py). The command-line equivalent is:

```powershell
.venv\Scripts\python.exe -m labs.mc03.operations summarize --rows evidence/v2/mc/mc02/rows.jsonl --out outputs/mc03/serial-summary.json
```

**You should see:** a summary derived from the saved MC-2 rows, its source hash and a qualification that this is saved
scoring evidence. No Azure deployment is created.

**What just happened:** you reproduced descriptive statistics from captured calls. You did not run a fresh load test.

**If it goes wrong:** use the repository root as the working directory and restore the linked evidence files. Do not
substitute an unrelated run with different prompts or settings.

### 2. Measure the base and one adapter

**Do this:** read notebook section **2 Load test**. Its default cell reads a genuine saved MC-3 capture if present,
otherwise it prints `pending`. For live work, the optional cells use
[`run_measurement.new_plan` and `run_measurement.run`](../../labs/mc03/run_measurement.py), which reuse the
[MC-2 lifecycle](mc-02-lora-multi-lora.md#1-plan-and-check-the-base) and call
[`operations.run_load_test`](../../labs/mc03/operations.py).

After the facilitator checks quota, ownership and cost, set `LIVE = True`, rerun setup and run the local-plan cell.
Start its printed [MC-3 lifecycle guard](../../labs/mc03/guard.py) command in a **second terminal before the
measurement**. It delegates to the reviewed MC-2 guard and waits for the lifecycle receipt without a startup time limit. For the default paths:

```powershell
.venv\Scripts\python.exe -m labs.mc03.guard --plan outputs/mc03/run-plan.json --out outputs/mc03/live
```

New plans give the owner 50 minutes. The native guard adds a 10-minute grace period so the owner's cleanup can finish
before fallback deletion starts. Polling and deletion can extend beyond that hour, so USD 15.82 is a GPU-only planning
estimate, not a hard duration or billing cap. The saved 15 December capture used the earlier 60-minute configuration;
its original [plan receipt](../../evidence/v2/mc/mc03/live/plan.json) is preserved.

Keep that guard active. Set `APPROVE_BILLABLE = True` and `GUARD_STARTED = True`, then run the execution cell.
Its equivalent command is:

```powershell
.venv\Scripts\python.exe -m labs.mc03.run_measurement --plan outputs/mc03/run-plan.json --out outputs/mc03/live --execute --approve-billable
```

Use fresh plan and output paths for each new live run. The default registered adapter exists in the workshop project;
another project must use its own compatible registered adapter in a reviewed plan. For unattended execution, run the
guard and measurement through the project's durable-job mechanism.

**You should see:** separate base/adapter summaries at each requested concurrency, p50/p95 latency, token counts,
throughput and retained errors or incomplete work. A transport timeout or an admission deadline can leave a run incomplete.

**What just happened:** in a live run, identical original operations prompts and settings reached the two deployment
names on one target. The test measured model-call wall time and kept all attempts. Input and output safety checks
were recorded outside the timed calls. The runner also captured the small teacher-label demonstration and tore down
before returning; it did not score model quality or train a student.

**If it goes wrong:** a missing or mismatched adapter is a setup failure, not a slow model. Check the MC-2 receipt and
base match. Preserve errors in the run, stop at the declared deadline, and complete Step 7 even after failure.

### 3. Read Azure Monitor

**Do this:** run notebook section **3 Azure Monitor**. The default cells inspect saved telemetry. The optional live
cell uses [`operations.collect_metrics`](../../labs/mc03/operations.py) after cleanup for the target and adapter
deployment names. Inspect the earlier `metrics-*-active.json` receipts as well as the `monitor*.json` account reads.
Record the UTC window from the lifecycle receipt. Keep the two deployment outputs distinct:

```powershell
.venv\Scripts\python.exe -m labs.mc03.operations metrics --target <target-name> --resource-kind target --since <UTC-start> --until <UTC-end> --out outputs/mc03/monitor-target.json
.venv\Scripts\python.exe -m labs.mc03.operations metrics --target <adapter-name> --resource-kind adapter --since <UTC-start> --until <UTC-end> --out outputs/mc03/monitor-adapter.json
```

**You should see:** discovered definitions, queried scopes, supported token/GPU series, units and any missing-data
status. `no_samples` or `not_observed` is not a utilization or token value of zero.

**What just happened:** the active capture discovered telemetry while the target existed. The post-delete read requested
historical account telemetry for the measured time window. No billing API was called.

**If it goes wrong:** check read access and the exact UTC interval. Retain permission or unsupported-metric results.
Delete the target at the end of measurement and revisit historical telemetry later; do not extend hosting for this read.

### 4. Calculate break-even at your volume

**Do this:** run notebook section **4 Break-even**. It calls
[`economics.load_default_rates` and `economics.compare_scenario`](../../labs/mc03/economics.py). Inspect the assumptions
before replacing volume, input/output token lengths, hosted hours or acceptance rates. To reproduce the default calculation:

```powershell
.venv\Scripts\python.exe -m labs.mc03.economics --output outputs/mc03/economics.json --chart outputs/mc03/pareto.png
```

**You should see:** three serving-cost estimates, source meters and dates, mathematical crossings and explicit
unknowns for missing acceptance or capacity measurements. The default example is illustrative.

**What just happened:** the calculator applied public list prices to your declared workload, including idle hosting.
It did not establish equal quality across the three options.

**If it goes wrong:** unknown units or ambiguous meters stop the calculation. Do not replace a missing rate with zero.
If a crossing exceeds measured capacity, it is not a feasible recommendation at that deployment size.

### 5. Read the package Pareto status

**Do this:** run notebook section **5 Package Pareto**. Read the saved
[historical comparison](../../evidence/v2/mc/mc03/historical/README.md), its exact-match checks, settings, cost policy and
limitations before interpreting the chart. To rebuild those local artifacts in a fresh output directory, use
[`historical_comparison.build`](../../labs/mc03/historical_comparison.py):

```powershell
.venv\Scripts\python.exe -m labs.mc03.historical_comparison --out outputs/mc03/historical
```

The notebook also calls [`economics.pareto_report`](../../labs/mc03/economics.py) for the separate round-3 status.

**You should see:** all four historical packages on 50 matched development cases, their per-correct-observation cost
and p95 latency, and a separate round-3 chart with no plotted package (no round-3 paired held-out result exists;
see the [final round-3 report](../../evidence/round3/RESULTS-R3.md)). The historical comparison is descriptive only.

**What just happened:** saved observations were bound to the source dataset and rescored under one exact-code rule.
Managed Compute hosting was allocated across three equal-size arms; serverless hosting uses a declared one-hour
assumption. These figures do not select a deployment or establish a quality gain.

**If it goes wrong:** preserve a missing file, hash mismatch or incompatible package as an error or pending state.
Complete final evidence under its original evaluation plan; do not relabel historical development results as round-3
held-out scores or a business acceptance policy.

### 6. Prepare the distillation example

**Do this:** run notebook section **6 Distillation**. Its offline cell calls
[`distillation.prepare_prompts`](../../labs/mc03/distillation.py) and prints source hashes and counts only. It reads a
genuine saved teacher capture and student manifest when available. The optional live runner in Step 2 uses
[`capture_teacher` and `write_student`](../../labs/mc03/distillation.py). Inspect its training source and registered
open-weight adapter provenance, then read the resulting SFT JSONL and receipt.

**You should see:** the source sample count and hashes. If genuine captures exist, you also see teacher lineage and
accepted/rejected label counts for the gpt-oss-20b student dataset. Otherwise the status is `pending`. The receipt
distinguishes dataset preparation from student training and evaluation.

**What just happened:** the offline cell prepared train-only prompts with their assistant gold removed. A completed
live capture additionally turned accepted teacher answers into SFT examples. The offline path creates no model output.

**If it goes wrong:** missing provenance, a non-permitted teacher, failed safety or invalid output must remain a rejected
outcome. If no labels pass, keep that result and do not submit the empty dataset. Do not replace a bad teacher answer
with a held-out gold label or silently retry until it passes.

### 7. Check safety and tear down

**Do this:** run notebook section **7 Safety and cleanup**. Its offline cell reads MC-1's real saved Safety checks and
MC-2's deletion receipt. [`operations.content_safety`](../../labs/mc03/operations.py) exposes the MC-1 API call, while
the optional live runner performs the same HC-2 input/output checks around its measurements. The runner already calls
[`mc02.teardown`](../../labs/mc02/mc02.py) in `finally`, as in [MC-2 Step 6](mc-02-lora-multi-lora.md#6-tear-down).
Inspect its own cleanup result even if measurement failed; do not create a second deletion request from this cell.

**You should see:** explicitly labelled saved input/output Safety results and the adapters-first deletion events.
After live work, inspect that run's own Safety summary, cleanup status and hosting estimate. Missing evidence remains
pending; unresolved cleanup is not a success.

**What just happened:** the explicit safety service checked the content, and the lifecycle ended GPU hosting in the
correct order. The saved evidence can be analyzed after teardown.

**If it goes wrong:** an ownership mismatch or `manual_cleanup_required` needs inspection of the receipt and live
resource. Do not delete another team's deployment. Preserve the unresolved cleanup status and keep its named owner
and delete-by time recorded.

## Check your understanding

1. Why can lower per-call latency at concurrency one fail to predict performance at concurrency four?
2. What is missing before a low token price becomes evidence of lower cost per accepted item?
3. Why is an empty GPU or token metric series different from a measured zero, and when should the target be deleted?

## Sources

- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview), Microsoft Learn.
- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute), Microsoft Learn.
- [Monitor Foundry Models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/monitor-models), Microsoft Learn.
- [Metrics REST API](https://learn.microsoft.com/rest/api/monitor/metrics/list), Microsoft Learn.
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), Microsoft Learn.
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices), Microsoft Learn.
- [Azure AI Content Safety overview](https://learn.microsoft.com/azure/ai-services/content-safety/overview), Microsoft Learn.
- [gpt-oss model card](https://huggingface.co/openai/gpt-oss-20b), OpenAI.
- [Teacher-student basics](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/05-data-and-distillation/01-teacher-student-basics), pinned Microsoft Foundry reference example.
- [MC-3 measured operations report](../../evidence/v2/mc/mc03/measured/README.md), workshop evidence.
- [MC-1 and MC-2 build receipts](../../evidence/v2/mc/README.md), [GPU prices](../../evidence/v2/hc1/prices.json),
  [gpt-oss prices](../../evidence/v2/hc1/training_prices.json), [MAI prices](../../evidence/v2/mai/retail-prices.json),
  [historical matched-package comparison](../../evidence/v2/mc/mc03/historical/README.md),
  and [round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md), workshop evidence.
