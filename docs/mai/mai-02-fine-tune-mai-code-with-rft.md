---
sidebar_label: "MAI-2: RFT on MAI-Code-1.1-Flash"
description: "How reinforcement fine-tuning works on MAI-Code-1.1-Flash, how to measure a base model you cannot deploy, and an honest before/after on repository-level code repair, replayed offline in a notebook."
---

# MAI-2: Fine-tune MAI-Code-1.1-Flash with RFT

**Time:** 45 minutes (25 to read, 20 to run the notebook)  
**Estimated cost:** USD 0. The notebook runs offline from committed evidence, with no Azure sign-in. The build's own training run cost USD 900 ([spend log](../../evidence/SPEND.md)); Step 7 explains why the workshop does not train live.  
**Prerequisites:** the workshop Python environment from [setup](../../setup/README.md). [MAI-1](mai-01-meet-the-mai-models.md) is useful background.  
**What you build:** nothing in Azure. You open a frozen task, grade answers with the unit-test grader, replay the service's own before and after answers and compute the paired result yourself.  
**Evidence you use:** the build's [T79 evidence pack](../../evidence/lab04/t79/README.md), including the [replay bundle](../../evidence/lab04/t79/replay/) of the service's saved answers.

## Overview

Reinforcement fine-tuning (RFT) trains a model with a grader instead of example answers. This page uses it on
MAI-Code-1.1-Flash, the one MAI model you can fine-tune in Microsoft Foundry
([MAI-1](mai-01-meet-the-mai-models.md#what-you-can-tune-and-why-the-base-model-is-closed)). The worked example is
repository-level code repair on financial-services codebases: payment validation, interest accrual, reconciliation,
securities settlement and payment-message translation. The same method applies to any code your team maintains and can
test.

You will learn:

- what RFT needs to work, and why "headroom" comes first;
- how to measure a base model you cannot deploy, using the training job's own Step 0 evaluation;
- how a unit-test grader turns hidden tests into a reward;
- how to read a before/after result honestly, including a result with no significant difference;
- how to call a tuned reasoning model so it actually answers.

The result is **no significant difference**. That is the honest outcome of the build's run, and the page explains why it
is still useful evidence.

## Learn

### What RFT is, and when it helps

In RFT you give the model tasks and a grader. During training the service samples answers, the grader scores each one,
and the model is updated toward answers that score well
([Learn: reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
There are no example answers to copy. The grader is the whole definition of "good".

RFT can only reward what the base model already does some of the time. Two conditions follow:

- **Headroom.** The base must solve some tasks but not all. If it solves almost every task, there is nothing to
  improve. If it solves almost none, there is nothing to reward.
- **A grader that separates good from bad.** A grader that passes wrong answers trains the model to be wrong.

The build learned the first condition the hard way. On the first, easier task set (T75), the base already scored a
validation reward of 0.896 at Step 0 and the final step scored 0.799. The tuned model and the frontier reference both
passed 20 of 20 frozen tasks, so there was no room to show a gain ([Lab 4 guide](../labs/lab04.md),
[T75 scorecard](../../evidence/lab04/scorecard.md)). The round-2 task set on this page was built to leave real
headroom (T79 plan (internal build note omitted)).

### Why MAI-Code-1.1-Flash, and why the base is measured inside the job

MAI-Code-1.1-Flash (version `2026-09-15`) is offered with fine-tuning SKUs only: Global Standard and Developer
([catalog evidence](../../evidence/v2/hc1/mai-catalog.json), plan V2.6 (internal build note omitted)).
An ordinary deployment of the base model is refused ([MAI-1, Step 3](mai-01-meet-the-mai-models.md#3-try-the-base-mai-code-11-flash)).
So you cannot score "the same model without fine-tuning" on a deployment, as the other labs do.

The build measures the base another way. An RFT job scores its validation file at **Step 0**, before any training
update, and again after each step. Each score is kept per task, in an evaluation linked to the job, with one output item
per validation task ([T79 evidence: what the probes show](../../evidence/lab04/t79/README.md#what-the-probes-show)).
So Step 0 is the base model, and the final step is the tuned model, both sampled by the service with the same settings
and graded by the same grader. That gives a paired, per-task before/after on the same tasks.

### The worked example: repository-level code repair

The task set models work an engineering team really does
([task format](../../labs/lab04/r2/FORMAT.md), T79 plan (internal build note omitted)):

- **Five small codebases**, each 4 to 6 Python modules and 250 to 500 lines, with a written `SPEC.md`: MT103 to
  pacs.008 translation (`mtmx`), payment validation (`payval`), interest accrual (`accrual`), cash reconciliation
  (`recon`) and securities identifiers and settlement dates (`secsettle`).
- **Seeded defects** from real incident classes: day-count off-by-one, cut-off time-zone slip, rounding at the wrong FX
  leg, name truncation, wrong charge-bearer mapping. There are 78 defects, 15 or 16 per codebase.
- **An operations-style ticket** for each task. It lists the symptoms operations reported. Like a real first report,
  it does not report every defect: from generator 1.3.0, operations report one defect of each multi-defect release and
  the ticket says the nightly regression run also fails elsewhere
  ([generator versions](../../labs/lab04/r2/FORMAT.md#generator-versions-and-calibration)).
- **Hidden tests** written from `SPEC.md`, 48 to 53 per codebase. Every task runs its codebase's full suite.

The model sees the ticket, `SPEC.md` and every source file. It returns only the files it changed. Each of the 40 frozen
test tasks combines two to four defects and touches more than one file
([manifest](../../data/packs/mai-code-repair-r2/manifest.json)).

### The grader

The grader is a Python grader that the RFT job runs on every sampled answer
([source](../../labs/lab04/r2/repo_grader.py)). It never calls `exec` or `eval`. It parses the returned files and runs
them in a bounded interpreter that allows only a listed Python subset, with a step budget per test. The reward is:

- **1.0 minus an edit penalty of at most 0.05** when every hidden test passes. The penalty grows only when the answer
  edits more lines than the reference repair did;
- **0** otherwise, including answers outside the Python subset.

pass@1 means every hidden test passes. Partial test success is recorded for diagnosis but earns no reward. The build
checked that the service accepts this grader before any training
([grader check](../../evidence/lab04/t79/grader-check-toy.json)).

### Calibrating for headroom

Before freezing, the build measured the base on a separate **calibration split** of 20 tasks, never the test split.
Each measurement was a probe RFT job cancelled right after its Step 0 evaluation. The target was a base reward of about
0.3 to 0.6 ([T79 calibration results](../../evidence/lab04/t79/README.md#calibration-results-calibration-split-only)).

| Generator | What changed | MAI-Code-1.1-Flash base, Step 0 reward on calibration |
|---|---|---|
| 1.0.0 | First build: 1 to 3 defects per task, 16 calibration tasks | 0.874 (14 of 16 pass) |
| 1.1.0 | 2 to 4 defects per task; tickets lose their `SPEC.md` section pointers, which operations staff would not know | 0.749 (15 of 20) |
| 1.2.0 | In multi-defect tasks, one defect is left out of the ticket, and the ticket says the regression run also fails | 0.749 (15 of 20) |
| 1.3.0 | Operations report one defect per release, and the regression run holds the rest; 3 of 78 tickets drop a "because" clause | **0.549 (11 of 20), inside the band** |

Each change follows how incidents really arrive, and the defects, hidden tests and grader stayed the same
([generator versions](../../labs/lab04/r2/FORMAT.md#generator-versions-and-calibration)).

The tasks stayed solvable: the frontier reference passed 16 of 20 on 1.3.0, and its 4 failures were answers outside
the Python subset, not wrong repairs. Then every split was hashed and frozen. From that point nothing in the pack may
change ([manifest](../../data/packs/mai-code-repair-r2/manifest.json), `frozen` block). Making tasks harder this way is
allowed only because each change makes the ticket closer to a real first report, never to force a gain.

### The run

The first main run, `main1`, trained 20 steps, failed with no error detail, was retried by the service and then
stalled. It was cancelled under a pre-agreed stall rule and left no model
([T79 evidence: main1](../../evidence/lab04/t79/README.md#main-run-main1)).

The evaluated run, `main2`, resubmitted the identical recipe and seed
([request](../../evidence/lab04/t79/main2/training-request.json)):

| Setting | Value |
|---|---|
| Model | `MAI-Code-1.1-Flash-2026-09-15` |
| Training tier | Global (the Developer tier is half the price; Global was chosen for capacity after main1) |
| Data | 83 training tasks; the 40 frozen test tasks as the validation file |
| Hyperparameters | 1 epoch, batch size 4, learning-rate multiplier 1.0, evaluation every step |
| Grader | The Python unit-test grader above, pass threshold 0.5 |
| Evaluated model | The **final step**, fixed before training. No step is chosen from the validation curve |

It succeeded after 19 training steps. The service reported "Training hours billed: 11.250", which is USD 900 at USD 80
per Global RFT hour ([collect](../../evidence/lab04/t79/main2/collect.json), [spend log](../../evidence/SPEND.md)). The rate is the
list price for MAI-Code-1.1-Flash RFT on the [Microsoft models price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/): USD 80 per hour
Global and USD 40 per hour Developer, read from the Retail Prices API on 11 December 2026 ([receipt](../../evidence/lab04/t75-retry1/pricing.json)).

### The result

The primary result is the service's own evaluation of all 40 frozen test tasks at Step 0 and at the final step
([scorecard](../../evidence/lab04/t79/main2/scorecard.json)).

| Model on the 40 frozen test tasks | Passed | pass@1 (Wilson 95% interval) | Mean reward |
|---|---|---|---|
| MAI-Code-1.1-Flash base, Step 0 | 17 | 42.5% (28.5% to 57.8%) | 0.425 |
| Tuned, final step 19 | 16 | 40.0% (26.4% to 55.4%) | 0.400 |
| Difference, paired per task | -1 | **-2.5 points (95% interval -12.5 to +5.0)** | |

The paired interval includes zero, and the exact McNemar test gives p = 1.0 (2 tasks only the base solved, 1 only the
tuned model solved). **The conclusion is no significant difference.** The validation reward moved between 0.350 and
0.499 across the 20 evaluations (Step 0 to step 19) with no trend. A local regrade of the service's saved answers
agrees on every task ([regrade](../../evidence/lab04/t79/main2/regrade.json)).

### Serving the tuned model: the lesson

The tuned model was then deployed and scored on the same 40 tasks
([T79 evidence: serving parity](../../evidence/lab04/t79/README.md#serving-parity-post-hoc-checks-labelled-as-such)).
The first score was almost zero, and the reason is a calling setting, not the model.

| How it was called (16,000-token limit) | Passed | What happened |
|---|---|---|
| Role `system`, no reasoning effort sent | 1 of 40 | 39 answers spent every token on reasoning and ended with `finish_reason` `length` and no answer ([diagnosis](../../evidence/lab04/t79/main2/deployed-diagnosis.json)) |
| Role `system`, effort `medium` (the RFT job's own setting) | 3 of 40 | 36 answers again ran out of tokens ([scorecard](../../evidence/lab04/t79/main2/parity/scorecard.json)) |
| Calibration-only diagnosis, 5 calibration tasks | n/a | Both `low` cells answered all 5 tasks; the pre-registered tie order chose role `developer`, effort `low` ([receipt](../../evidence/lab04/t79/main2/parity/calibration-diagnosis.json)) |
| Role `developer`, effort `low`, one rescoring | 20 of 40 | Every answer finished ([scorecard](../../evidence/lab04/t79/main2/parity/scorecard-calibrated.json)) |

**The 20 of 40 is not a gain.** It uses a different harness (effort `low`, chosen after the first test score was
seen) from the service's Step 0 base. It shows only that the deployed model, called this way, performs about as the
service measured. Three rules come out of it:

- send the system prompt with role `developer`, as the RFT upload did
  ([preparation](../../evidence/lab04/t79/main2/preparation.json), `transform`);
- set the reasoning effort explicitly;
- always check `finish_reason`: `length` with empty content means the model ran out of tokens while reasoning, not
  that it wrote a wrong repair.

Why the deployed calls at `medium` reason for much longer than the job's own samples (about 4,841 reasoning tokens per
answer at the final step) is UNVERIFIED: the service does not report its sampler's token limit.

### What this means for your project

- **Easy tasks (T75):** the base already solved them, so RFT could not help, and the reward fell.
- **Harder tasks with headroom (T79):** the base passed 42.5%, and one epoch of RFT on 83 tasks still gave no
  measurable gain.

Both are honest results, and a model-risk team would want to see both. Before you pay for RFT, check headroom on a
calibration split, prove the grader on known good and bad answers, fix the evaluated step in advance, and plan for
more training data or epochs chosen on validation data if the first run shows nothing. The next page in this section,
[MAI-3](mai-03-mai-agent-hill-climb.md), climbs the same kind of tasks with an agent and a `run_tests` tool before trying RFT again.

### How it works

```mermaid
flowchart LR
  P["Task pack<br/>5 codebases, hidden tests"] --> C["Calibration probes<br/>RFT job, cancel after Step 0"]
  C -->|"base reward 0.3 to 0.6"| F["Freeze splits<br/>SHA-256 in manifest"]
  F --> J["RFT job<br/>train 83, validate on 40 frozen"]
  J --> S0["Step 0 evaluation<br/>= base, per task"]
  J --> SN["Final step evaluation<br/>= tuned, per task"]
  S0 --> PC["Paired comparison<br/>bootstrap interval, McNemar"]
  SN --> PC
  J --> D["Deploy tuned model<br/>role developer, effort low,<br/>check finish_reason"]
```

### Choices the build made, and what it rejected

- **Base measured at the job's Step 0.** REJECTED: a deployed base, because the base model cannot be deployed for
  inference. REJECTED: a different model as the "before", because that measures the other model, not fine-tuning.
- **Frozen test tasks as the RFT validation file, with the final step fixed in advance.** The service then reports Step
  0 and final rewards on exactly the tasks that matter, and validation data is evaluated, not trained on. REJECTED:
  choosing the best step from the curve, because that selects on the test set and inflates the result.
- **Calibration on its own split.** REJECTED: tuning the generator on the test split, for the same reason.
- **Report a null result as the headline.** REJECTED: headlining the 20 of 40 rescoring, because its setting was chosen
  after the test score was seen.
- **40 test tasks.** A paired comparison on 40 tasks has a wide interval: a true gain of a few points cannot be told
  apart from noise. More tasks narrow it, at the cost of more authoring and longer evaluations.

### Time and cost

| Item | Time | Cost |
|---|---|---|
| One calibration probe (cancelled after Step 0) | 0.6 to 1.3 job-hours | about USD 24.50 to 50.96 at USD 40 per Developer hour ([price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)); the billing basis of a cancelled job is UNVERIFIED ([probe costs](../../evidence/lab04/t79/README.md#what-the-probes-show)) |
| main2 training, Global tier | about 12 hours from submission to finish; 11.25 billed hours | USD 900 ([spend log](../../evidence/SPEND.md)) |
| One deployed scoring pass of 40 tasks | under 1 hour of hosting | about USD 0.55 to 1.12: hosting USD 0.36 per hour plus tokens ([spend log](../../evidence/SPEND.md)) |
| This notebook | about 20 minutes | USD 0 |

Check the [Microsoft models price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/) for MAI rates, and the
[fine-tuning pricing page](https://aka.ms/oai/pricing) for other models, before you quote a figure to a customer. Prices change. The
[cost management guide](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management) explains how training
hours are billed.

## Do

Open [`labs/mai02/mai02_rft_mai_code.ipynb`](../../labs/mai02/mai02_rft_mai_code.ipynb) in VS Code or Jupyter with
the workshop's `.venv` kernel, from the `labs/mai02` folder. Each step below is one section of the notebook, and each
calls one function in [`labs/mai02/mai02.py`](../../labs/mai02/mai02.py). Every step runs offline. Terminal commands in
the "If it goes wrong" parts run from the repository root, not from `labs/mai02`.

### 0. Set up

**Do this:** run the setup cell, which runs `import mai02 as m`.

**You should see:** `ready`, and no sign-in prompt.

**What just happened:** the module found the repository root, the frozen task pack and the T79 evidence. Nothing calls
Azure.

**If it goes wrong:** `ModuleNotFoundError` means the kernel did not start in `labs/mai02`. Restart it from that folder,
or run the notebook from the workshop `.venv`.

### 1. Open one frozen task

**Do this:** run the Step 1 cell. It calls `m.load_test_rows()` and `m.task_summary(row)` for one task.

**You should see:** 40 tasks, then one task's codebase, its number of defects, how many the ticket leaves out
(`not_in_ticket`), the defect classes, the files to fix, the number of hidden tests and how many fail before the fix,
followed by the ticket text from `m.ticket(row)`.

**What just happened:** `load_test_rows` read the 40 frozen test tasks from the
[replay bundle](../../evidence/lab04/t79/replay/main2/) and checked their SHA-256 against the `frozen` hash in the
[pack manifest](../../data/packs/mai-code-repair-r2/manifest.json) (`7c085a...`). These are the exact rows the RFT job
used as its validation file.

**If it goes wrong:** `does not match the frozen hash` means your copy changed. Restore it from the repository root
with `git checkout -- evidence/lab04/t79/replay/main2/`. Never edit frozen tasks.

### 2. Run the unit-test grader

**Do this:** run the Step 2 cell. It builds the reference repair with `m.reference_answer(row)`, grades it with
`m.grade(text, row)`, then grades the unchanged files from `m.unchanged_answer(row)`.

**You should see:** the reference repair gives outcome `passed` with reward 1.0 and every hidden test passing. The
unchanged files give `incorrect` with reward 0.0; most hidden tests still pass (41 of 50 for the first task in the
build), but the reward needs all of them.

**What just happened:** you ran the same grader code the RFT job ran on every sampled answer
([`repo_grader.evaluate`](../../labs/lab04/r2/repo_grader.py)). A grader must separate good from bad answers before
you train with it.

**If it goes wrong:** an `unsupported_syntax` outcome on the reference means the grader file changed. Check it from the
repository root with `git status labs/lab04/r2/`.

### 3. Replay the service's own answers

**Do this:** run the Step 3 cell. It calls `m.regrade(0)` and `m.regrade(19)`, then `m.summary(...)` for each.

**You should see:** Step 0 with 17 passed and step 19 with 16 passed, the outcome counts for the failures (wrong
repairs, runtime errors and answers outside the Python subset) and an empty `mismatches_with_service` list.

**What just happened:** the [replay bundle](../../evidence/lab04/t79/replay/main2/) keeps the answers the service
sampled at Step 0 and at the final step. The notebook graded them locally and compared each reward with the service's
score. They agree on every task.

**If it goes wrong:** an answer hash mismatch means a replay file changed. Restore it from the repository
root with `git checkout -- evidence/lab04/t79/replay/`.

### 4. Compute the paired result

**Do this:** run the Step 4 cell. It calls `m.paired_result(base, tuned)` with the per-task pass results from Step 3.

**You should see:** a difference of -0.025, a 95% interval of -0.125 to +0.050, an exact McNemar p of 1.0 and the
conclusion `no significant difference`.

**What just happened:** the paired bootstrap (2,000 resamples, seed 42) resamples the same tasks for both models, so
it measures the change on each task, not two unrelated averages. McNemar looks only at tasks where the two disagree
([`harness/fsi_ft/stats.py`](../../harness/fsi_ft/stats.py)). You claim an improvement only when the interval excludes
zero.

**If it goes wrong:** different numbers mean the inputs are not the 40 Step 3 results in task order. Rerun Step 3.

### 5. Read the training curve

**Do this:** run the Step 5 cell. It calls `m.reward_curve()` for the values and `m.plot_reward_curve()` for the
chart.

**You should see:** the mean validation reward for each of Step 0 to step 19, and a line chart of it with a dashed
Step 0 line. The values move between 0.350 and 0.499 with no trend.

**What just happened:** the curve is descriptive. The evaluated model was fixed as the final step before training, so
no step is chosen from this chart. Picking the highest point would select on the test tasks.

**If it goes wrong:** `ModuleNotFoundError: matplotlib` means the kernel is not the workshop `.venv`, which pins
`matplotlib` in [setup/requirements.txt](../../setup/requirements.txt). Switch the kernel and rerun the cell.

### 6. Call a tuned MAI model the right way

**Do this:** run the Step 6 cell. It calls `m.serving_lessons()`, then
`m.tuned_request(row, "<your-deployment>")`.

**You should see:** the four serving settings from the table above, with their results, then a request body with the
system prompt under role `developer`, `reasoning_effort` `low` and `max_completion_tokens` 16,000.

**What just happened:** you built the request the build found works for this tuned model. If you have your own tuned
MAI-Code-1.1-Flash deployment, send this body to it, then check `finish_reason` before you grade the answer. `length`
with empty content means the model ran out of tokens while reasoning.

**If it goes wrong:** if your own deployment still returns `length`, raise `max_completion_tokens` or lower the effort,
and decide the setting on calibration tasks only, never on test tasks.

### 7. Read the RFT job request (dry run)

**Do this:** run the Step 7 cell. It calls `m.rft_request()`.

**You should see:** the committed `main2` request: model `MAI-Code-1.1-Flash-2026-09-15`, training type `global`, the
hyperparameters (1 epoch, batch size 4, evaluation every step) and the Python grader's hash. Nothing is submitted.

**What just happened:** this is everything a training job needs. Submitting it is a facilitator step with its own cost
guard: from the repository root, `python labs/lab04/r2/run_r2.py prepare` and then `submit`, as the [Lab 4 guide](../labs/lab04.md) describes.
It is billable (USD 40 per Developer hour, USD 80 per Global hour, list prices read 11 December 2026 from the
[Microsoft models price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/); `main2` billed 11.25 Global hours) and takes most
of a day, so the workshop does not train live. Models are trained before the event
(plan (internal build note omitted), REJECTED list).

**If it goes wrong:** a missing file means the evidence folder is incomplete. Restore it from the repository root
with `git checkout -- evidence/lab04/t79/main2/`.

### Clean up

Nothing to clean up: the notebook created no Azure resources. Its outputs stay in the notebook.

## Check your understanding

1. Why can't you compare a deployed base MAI-Code-1.1-Flash with the tuned model, and what does the build use instead?
2. The tuned model passed 20 of 40 in one rescoring and 16 of 40 in the service evaluation. Why is neither a gain over
   the base?
3. Name two checks you would run before paying for an RFT job.

## Sources

- [Reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning), Microsoft Learn.
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), Microsoft Learn.
- [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview), Microsoft Learn.
- [Microsoft models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/), Microsoft (MAI-Code-1.1-Flash RFT rates).
- [Fine-tuning pricing](https://aka.ms/oai/pricing), Microsoft.
- [MAI-1: Meet the MAI models](mai-01-meet-the-mai-models.md), this workshop.
- Build evidence: [T79 evidence pack](../../evidence/lab04/t79/README.md), [main2 scorecard](../../evidence/lab04/t79/main2/scorecard.json), [replay bundle](../../evidence/lab04/t79/replay/), [HC-1 catalog check](../../evidence/v2/hc1/mai-catalog.json), [spend log](../../evidence/SPEND.md).
- Design: T79 plan (internal build note omitted), [task format](../../labs/lab04/r2/FORMAT.md), [grader](../../labs/lab04/r2/repo_grader.py).
