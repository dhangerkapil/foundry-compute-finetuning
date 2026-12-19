# Lab 0: evaluate first with banking intents

Allow 75 minutes. Both workshop tracks use this lab. You will measure a **base
model**, the model before task-specific training, then compare it with a model
trained on examples. Supervised fine-tuning (SFT) learns from inputs and desired
answers ([SFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).
The valid outcome may be **no significant difference**. See the
workshop evidence rule (internal build note omitted).

**Teaching point: inspect empty and invalid outputs before concluding that
fine-tuning helped or hurt.** Run 1 scored the base at 249/300 (83.00%) and the
tuned model at 214/300 (71.33%). The tuned run included 44 invalid answers. Its
original scorecard and inputs are preserved, unchanged, in the
[run 1 index](../../evidence/lab00/run1/README.md).

A diagnostic re-query of those 44 items reproduced missing final answers. With
the original request settings, nine answers were empty; eight had separate
reasoning text. All 44 reported a normal stop. These new responses show a failure
mechanism, but cannot recover the missing diagnostics from run 1 or prove whether
training or serving caused the omission
([diagnostic evidence](../../evidence/lab00/diagnosis/summary.json)).

**Run 2 is a different evaluation protocol, not a corrected copy of run 1.**
It applies one output-validation policy to all 300 base and tuned items. It
retries only empty or invalid final labels, up to five attempts, then accepts the
first valid label even when it is wrong. The prompt, test set and model artifact
stay unchanged. The report retains residual failures and counts every completed
response's tokens and latency. Reasoning text is never scored as the answer
([frozen policy](../../evidence/lab00/run2/policy.json),
[run 2 report](../../evidence/lab00/run2/scorecard.md)).
**Run 2 result: no significant difference.** The base scored 249/300 (83.00%)
and the tuned model 251/300 (83.67%). The paired difference is +0.67 percentage
points, with a 95% interval of [-2.67, +4.00]. Both finished with zero invalid
labels. This measures the output-validation workaround, not a newly trained
model or proof that the underlying behavior is repaired
([paired comparison](../../evidence/lab00/run-comparison.json)).

The comparison is **the model you can run without fine-tuning compared with the
model you run after fine-tuning**: the base uses Managed Compute and the tuned
model uses serverless hosting. The detailed serving and weight-identity limits
remain in the [evidence manifest](../../evidence/lab00/manifest.json).
The untuned serverless request was rejected in the recorded environment
([live response](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).

Use the [Lab 0 notebook](../../labs/lab00/lab00_evaluate_first.ipynb) for the full
training loop. Its saved review cells reproduce **run 1**, with no cloud calls.
Open the separate [run 2 report](../../evidence/lab00/run2/scorecard.html) for the
new evaluation policy and use step 8 to compare both runs. Builder mode
makes paid calls in your configured environment. The recorded notebook check
covers run 1; it is not a run 2 validation
([notebook validation](../../evidence/lab00/notebook-validation.json)).

## Learn

### Why this matters in financial services

Banks route customer messages by intent: a lost card, a failed transfer, a
fee question. A wrong label sends the customer to the wrong team. Before
paying to fine-tune, measure how well the untuned model already does. A
trained model is worth it only when it beats that baseline on the same
frozen test, by more than chance.

### How the evaluate-first loop works

```mermaid
flowchart LR
  D[Banking77 selection<br/>train, validation, frozen test] --> V[Validate and hash<br/>prepare_data.py]
  V --> B[Score untuned base<br/>Managed Compute]
  V --> S[One SFT job<br/>train and validation only]
  S --> T[Score tuned model<br/>serverless]
  B --> P[Paired comparison<br/>same 300 items, prompt and policy]
  T --> P
  P --> E[Evidence pack<br/>and decision]
```

The data is prepared by
[labs/lab00/prepare_data.py](../../labs/lab00/prepare_data.py). The base is
scored by [labs/lab00/evaluate_managed.py](../../labs/lab00/evaluate_managed.py),
and run 2 rescores both models with
[labs/lab00/evaluate_run2.py](../../labs/lab00/evaluate_run2.py). The shared
harness in [harness/fsi_ft](../../harness/README.md) submits the SFT job and
computes the paired interval.

### The same-serving climb on gpt-oss-120b

The steps below use the serverless gpt-oss-20b lane: the untuned base runs on
Managed Compute and the tuned model serverless, so the serving path differs
between them. The workshop's V2 method, the [hill-climbing
machine](../concepts/m1-hill-climbing-machine.md), removes the serving
difference. It deploys one LoRA-enabled gpt-oss-120b **target** on Managed
Compute, calls the target's name for the untuned base and an adapter's name for
each tuned model ([Deploy LoRA adapters on Managed
Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)),
and climbs one rung at a time: R0 baseline, R1 prompt search, R2 SFT adapter, R3
RFT adapter. Each step is gated (G1 to G7) and every attempt is written to a
ledger.

What the build recorded for banking intents:

| Rung | What it does | Build outcome |
|---|---|---|
| R0 Baseline | Untuned gpt-oss-120b, called by the target's name, scored on the development split | Accuracy 0.813 (95% interval 0.770 to 0.855) on 300 cases, 600 observations; G1 headroom passed ([slot 1 gates](../../evidence/v2/hc4/slots/slot-1/gates.md)) |
| R1 Prompt search | Proposes prompts on the optimizer split and gates the best one on development | Best challenger rejected on development; the original prompt stayed ([R1 disposition](../../evidence/v2/hc4/r1-90f/banking77/disposition.json)) |
| R2 SFT adapter | One SFT adapter on the same target | Not completed (time-boxed): the launch failed before a job was created, so no adapter was trained ([slot outcomes](../../evidence/v2/hc4/slot-outcomes.md)) |

**What this means for you.** The build trained no gpt-oss-120b adapter for this
lab, so it claims no gain from this climb, and the working Do path below is
still the gpt-oss-20b lane. The records still show the method at work: it
measured the base with an interval, found headroom, and kept the original prompt
when the challenger did not beat it on development. The training rung did not
stop at a gate: its launch failed before any job was created, and the slot was
then closed under the time box. For a same-serving before-and-after that ran end
to end, with paired intervals and gates, see
[MC-2](../managed-compute/mc-02-lora-multi-lora.md). The hub's hill-climb board
shows every rung's status with its evidence. To build the target yourself on the
engineer path, [MC-1, step
2](../managed-compute/mc-01-deploy-and-call.md#2-plan-the-deployment) prints the
Azure CLI `managed-compute-deployment create` command, and [MC-2, steps 2 to
4](../managed-compute/mc-02-lora-multi-lora.md#2-create-the-target) create a
LoRA target, deploy adapters and call each by name.

### Design choices and trade-offs

- **Score the base before training.** Rejected: training first and reading
  only the tuned score, because without a baseline there is no gain to measure.
- **The untuned base runs on Managed Compute.** Rejected: an untuned
  serverless base, because that request was rejected in the recorded
  environment ([V1 check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)).
- **The frozen test set is never uploaded.** Rejected: training on all
  available data, because the final comparison would then score examples the
  model has seen.
- **Run 2 applies one bounded output-validation policy to both models.**
  Rejected: extracting a label from reasoning text, because reasoning is never
  the scored answer. Also rejected: retrying a valid but wrong label, because
  that would hide real classification errors
  ([run 2 policy](../../evidence/lab00/run2/policy.json)).
- **Larger-model comparators are evaluation evidence only.** Rejected: using
  their answers as training labels, because the workshop's data rule keeps
  them out of training.

### What good looks like and how it is measured

Good means the tuned model's accuracy is higher than the base on the same 300
frozen items, with a paired 95% interval entirely above zero, and no rise in
invalid or empty answers. The lab reports accuracy, macro-F1, invalid-label
rate, latency and tokens. **No significant difference** is a valid outcome
([run 2 report](../../evidence/lab00/run2/scorecard.md)).

### Time and cost

Allow 75 minutes. Review mode reads saved evidence and costs nothing. In
builder mode, plan one SFT job (planning allowance USD 40), USD 2.50 for tuned
evaluation, and a share of the shared base host at the dated USD 3.95 per A100
hour estimate. These are planning figures, not invoices
([rate card](../../evidence/lab00/prices.json),
[spend log](../../evidence/SPEND.md)). The sources for this lab are listed at
the end of the page.

## Do

Each step names the notebook section, file or function it runs. Use the
[Lab 0 notebook](../../labs/lab00/lab00_evaluate_first.ipynb) throughout.

### 1. Open the notebook in the workshop environment

**Do this.** Complete [Module 0](../../setup/README.md), including sign-in and the
local `.env` file. This step covers notebook sections **1. Set up the notebook**
and **2. Check readiness**. From the repository root, create the environment if you have not
already done so:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e harness --no-deps
.\.venv\Scripts\python.exe -m jupyterlab labs/lab00/lab00_evaluate_first.ipynb
```

Select the kernel belonging to this `.venv`. Run the setup cell. Leave
`RUN_LIVE = False` to inspect available saved evidence. Builders complete Module 0
and record their operation estimates in the [spend ledger](../../evidence/SPEND.md)
before enabling live steps. Check the saved [evidence](../../evidence/lab00/) and
current resource availability. Follow the project's
spend limits (internal build note omitted).

**You should see.** The repository root is found, the harness imports, and the
notebook reports its mode. In builder mode, the next cell reports readiness
without printing connection details.

**What just happened.** You selected the Python environment and, in builder mode,
checked authentication, model inventory and quota. The harness uses Microsoft Entra
authentication ([client contract](../HARNESS_API.md#authentication-and-versions)).

**If it goes wrong.** Check the kernel and repository root. Follow Module 0 for
access errors. A quota inventory read does not prove that a training submission
will be accepted ([readiness contract](../../harness/README.md#readiness-and-offline-checks)).

### 2. Inspect and freeze the data

**Do this.** Run notebook section **3. Inspect and validate the frozen data**.
Read one example from each split and inspect
[data/lab00/prompt.txt](../../data/lab00/prompt.txt). It lists all 77 allowed labels. The selected data contains
1,001 training examples, 200 validation examples and 300 test examples; the
[data README](../../data/lab00/README.md) records the source, selection and hashes.
To rebuild from the pinned source, run `build()` in
[labs/lab00/prepare_data.py](../../labs/lab00/prepare_data.py):

```powershell
.\.venv\Scripts\python.exe labs/lab00/prepare_data.py
```

Banking77 is distributed by PolyAI under CC BY 4.0. Preserve the attribution when
reusing the selected records ([dataset card](https://huggingface.co/datasets/PolyAI/banking77)).

**You should see.** Three split sizes, 77 labels, validation success and SHA-256
hashes. A SHA-256 hash identifies the bytes of a file. The training set has 13
examples for each label. The test examples come from the upstream held-out split
([selection manifest](../../data/lab00/manifest.json)).
The notebook labels file-byte hashes separately from the harness's evaluation
hashes, which cover consistently serialized JSON values. Compare evaluation hashes
between model runs; do not expect them to equal the JSONL file-byte hash
([hash implementation](../../harness/fsi_ft/evaluate.py)).

**What just happened.** Training examples teach the task. Validation examples
monitor learning. The **frozen test set** stays unchanged for the final comparison.
The harness checks structure, duplicate inputs, likely secrets and exact leakage
between splits ([validation contract](../../harness/README.md#data-contracts)).
Each label has only three or four test examples in this warm-up. Use per-class
charts to inspect errors; do not treat those tiny class samples as stable workflow
performance estimates ([split counts](../../data/lab00/manifest.json)).

**If it goes wrong.** Stop before upload. Keep the validation error and rerun the
preparation script from the pinned source. Do not remove inconvenient test items
or change their labels after seeing a model's answers.

### 3. Use the corrected base deployment route

**Do this.** Read notebook section **4. Reuse the corrected untuned base route**
and the exact [V1 deployment response](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026).
Keep the notebook in review mode until the facilitator has a successful Managed
Compute baseline receipt. The catalog's fine-tuning SKU does not establish an
untuned serverless deployment route. The approved replacement is Managed Compute.
The notebook does not repeat the rejected request
([current base-model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).
For this recorded exercise, reuse the facilitator's saved Managed Compute baseline;
the temporary GPU has been deleted. The shared harness's `deploy-base` command does
not implement Managed Compute creation. For a new baseline, follow the checked
facilitator recipe
([current harness scope](../HARNESS_API.md#base-and-tuned-deployments)).

**You should see.** The recorded serverless rejection and saved Managed Compute
baseline metadata. Its temporary GPU has been deleted. For a new baseline, require
a successful deployment receipt and full evaluation; a catalog entry or chosen
form does not establish either result.

The facilitator uses the bounded [Managed Compute lifecycle helper](../../labs/lab00/managed_base.py).
Run 1 used `fsi-lab00-base-mc77`; run 2 uses its own name and receipt,
`fsi-lab00-base-mc72`. A `run` operation **must run as a durable background job**. It continues after reporting ready and requests deletion at the
original two-hour deadline. Reuse the existing lifecycle job while it is active.
The facilitator recipe is in [the notes](../facilitator/lab00-notes.md#managed-compute-lifecycle).
The observed allocation is one A100 at an estimated USD 3.95 per hour; this is a
dated retail estimate, not an invoice ([rate and deployment research](../../evidence/lab00/research.md),
[allocation receipt](../../evidence/lab00/managed-base-deployment.json)).

![Observed Managed Compute deployment panel showing registry model asset version 10 and the vLLM template for one A100 80 GB with 128K context.](../images/lab00/03-managed-baseline-template.png)

The portal and ARM response both retain the template reference `labels/latest`;
the concrete template version remains **UNVERIFIED**. This panel was inspected
without submitting a second deployment. Private headers were replaced before
capture ([screenshot provenance](../images/lab00/README.md)).

**What just happened.** You distinguished catalog visibility from actual
deployment support. The evidence standard (internal build note omitted)
still requires an untuned model with the same base lineage as the tuned model.
The saved baseline, completed SFT and tuned evaluation retain the model versions
and serving details in their manifests. Use those records when interpreting a
comparison; a catalog entry alone is not an evaluation result.

**If it goes wrong.** Keep the exact error and the failed request's model version.
Do not keep retrying the unsupported serverless SKU. Check the Managed Compute
receipt, model package and capacity with the facilitator.

### 4. Score the base and inspect the comparators

**Do this.** For the original one-response evaluation, the facilitator runs
`main()` in [labs/lab00/evaluate_managed.py](../../labs/lab00/evaluate_managed.py)
in a separate durable job
while the Managed Compute lifecycle job remains active. The checked command is in
[the facilitator notes](../facilitator/lab00-notes.md#managed-compute-lifecycle).
It sends the 300 test inputs with the same fixed label-list prompt and preserves
each raw completion. It does not send the gold answer to the model
([evaluation contract](../../harness/EVALUATION.md)). Run notebook section
**5. Score the base on 300 held-out items** to read the run 1 file
[evidence/lab00/base.json](../../evidence/lab00/base.json); it verifies the full 300-item
contract before displaying the result. Run 2 has a separate full baseline under
`evidence/lab00/run2/`. Review the precomputed comparator table in section
**6. Inspect the prompted comparators**
as run 1 evidence; those models were not rerun under the run 2 retry policy. Missing comparator runs are
reported as unavailable, with the reason in [checks](../../evidence/CHECKS.md).

**You should see.** Accuracy, macro-F1, invalid-label rate, latency and token
counts. **Accuracy** is the share of correct labels. **Macro-F1** gives each label
equal weight in a score combining precision and recall. The **invalid-label rate**
is the share of answers outside the allowed list. The harness's definitions are
in its [evaluation contract](../../harness/EVALUATION.md).

**What just happened.** You established a baseline before training. Larger-model
comparators answer the same task. Their outputs are evaluation evidence only;
they are never training labels in this workshop (data rule (internal build note omitted)).

**If it goes wrong.** Check deployment readiness and request limits. The harness
stops on a request failure rather than reporting an incomplete 300-item score.
Keep that failure separate from a completed run. Never score different subsets
and label them a paired comparison. `--limit 2` is a smoke test only. Its separate
[base-smoke.json](../../evidence/lab00/base-smoke.json) output is never used as the 300-item baseline.

### 5. Submit one supervised training job

**Do this.** After the baseline route is resolved and its evaluation completes,
run validation first. Set a unique `EXPERIMENT` name in the notebook.
Run section **7. Submit SFT with service defaults** in builder mode after the
spend estimate is recorded. The cell and the command below call `submit_sft()`
in [harness/fsi_ft/jobs.py](../../harness/fsi_ft/jobs.py). It uploads
only the training and validation files, selects Global training and omits custom
hyperparameters so the service chooses its defaults. Save the returned job ID
and actual parameters. A **hyperparameter** is a setting that controls training,
such as the number of **epochs**, or passes through the training data
([SFT hyperparameters](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

The equivalent command is:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/lab00/train.jsonl --validation-file data/lab00/validation.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab00-intents-team01 --owner-task LAB00-TEAM01 --journal-dir outputs/submissions/lab00-team01 --execute --approve-billable
```

Use your own team identifier. The notebook and CLI save journals so repeating
the same request can reuse its receipt. See
[submission recovery](../../harness/README.md#recovery-and-cleanup). Global training
can process data outside the resource's region; this lab uses the public benchmark
([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)).

Portal structure observed in our test subscription on 10 December 2026: project home → **Training** →
**Start training** → **Train a model**. The wizard has **Basic details**
(**Customization method**, **Model**, **Training type**), **Datasets**,
**Optional settings**, and a **Submit** button. This confirms the navigation, not admission
of a submitted job ([browser observation](../../evidence/CHECKS.md#portal-checks)).

![Observed training form with supervised customization, gpt-oss-20b and Global training selected.](../images/lab00/01-training-basic.png)

![Observed Datasets step with separate training and validation data selectors.](../images/lab00/02-training-datasets.png)

These are observed portal pages. Private header labels were replaced before
capture. The training form and controls are unchanged; no file was uploaded in
the pictured form ([screenshot provenance](../images/lab00/README.md)).

**You should see.** Uploaded file IDs and a training job ID. Its initial state can
still be queued or validating. The resource ledger records the IDs.

**What just happened.** You submitted paired input/output examples. You did not
upload the frozen test set. Training admission and completion are different facts
([job monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

**If it goes wrong.** Read the saved journal before retrying. A pending receipt
means the outcome is unknown; reconcile it in Microsoft Foundry before creating a
new experiment. A rejected request needs its cause corrected. Do not change the
journal directory just to get around an unresolved submission.

### 6. Read status and training telemetry

**Do this.** Run notebook section **8. Read job status without waiting through
the workshop** once. It calls `get_job()`, `list_events()` and
`list_checkpoints()` in [harness/fsi_ft/jobs.py](../../harness/fsi_ft/jobs.py).
Inspect events and checkpoints. Continue
with the facilitator's pre-trained tuned model while your job runs. Do not wait
for training inside this 75-minute lab. Use the recorded
[training timings](../../evidence/TIMINGS.md), rather than promising a finish time.
For a later check:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft sft status '<your-job-id>'
.\.venv\Scripts\python.exe -m fsi_ft sft events '<your-job-id>'
.\.venv\Scripts\python.exe -m fsi_ft sft checkpoints '<your-job-id>'
```

Replace the placeholder with your receipt's ID.

**You should see.** A current state and any telemetry the service has produced.
**Training loss** measures fit to training examples. **Validation loss** measures
fit to examples held aside during training ([SFT monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

The recorded workshop job succeeded. Its checkpoint list is empty, so this run
uses the returned final artifact rather than selecting an unexposed checkpoint.
The result file contains training loss and validation loss; inspect those values
before scoring the frozen test set
([terminal status](../../evidence/lab00/training-status.json),
[checkpoint response](../../evidence/lab00/training-checkpoints.json),
[training events](../../evidence/lab00/training-events.json)).

**What just happened.** You inspected supporting telemetry. A falling loss does
not establish improvement on the frozen test set. The
[reference evaluation contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/00-foundations/01-evaluation-contract)
keeps training telemetry separate from held-out evidence.
In run 1, validation loss ended lower: 0.3166 at step 0 and 0.1046 at step 64,
yet the tuned route scored lower on the frozen test. Read the
[training CSV](../../evidence/lab00/training-results/file-a9587aedbb274e438e3f177cd95446a1.csv)
alongside the [run 1 scorecard](../../evidence/lab00/scorecard.md). Then inspect
the output failures and run 2 before interpreting that difference.

**If it goes wrong.** A failed or cancelled job is not a tuned model. Keep its
error and receipt. Use the pre-trained artifact only when its successful job and
base-model lineage are recorded. If none exists, report that the live comparison
is incomplete.

### 7. Score the tuned model on exactly the same contract

**Do this.** Notebook section **10. Score the tuned model on the same contract**
follows the original one-response
contract. Enter the facilitator's `TUNED_DEPLOYMENT`, `TUNED_MODEL_ID` and
`TUNED_VERSION` from the evidence manifest, then run that cell when building your
own experiment. For the saved run 2 result, use its separate report;
its [runner](../../labs/lab00/evaluate_run2.py) applies the same bounded output
validation to both models.
For this recorded artifact, `TUNED_VERSION = "UNREPORTED"` means the ARM response
did not expose a separate serving version. It is a missing-metadata label; the
exact artifact ID and successful job still identify the run. The optional
deployment cell omits `--model-version` for that label. Never send `UNREPORTED`
as a model version value ([lineage receipt](../../evidence/lab00/tuned-lineage.json)).
Also set `TUNED_HOSTING_HOURS`, `TUNED_HOSTING_ITEMS`, `TUNED_HOSTING_BASIS` and
`TUNED_HOSTING_NOTE`. Hours describe the hosting window; items describe how many
requests share its cost. Use `planned` for an explicit scenario or `measured` for
an observed interval, and explain its source in the note. Live mode leaves these
values unset so you must choose the window and allocation for your own run.
For `measured`, also set `TUNED_HOSTING_RECEIPT` to an existing file inside this
repository. Put the observed start and end times in that file and the note.
The helper records its path and SHA-256; it does not validate a timestamp schema
or prove that your stated duration matches those times. Review that calculation
before running. For `planned`, the receipt is optional. The notebook loads the
dated rate card; it does not silently price paid hosting at zero
([cost inputs](../../labs/lab00/run_cloud.py),
[dated rates](../../evidence/lab00/prices.json),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
Keep the test set, label list, prompt and inference options unchanged. If deploying
your own completed artifact later, use the notebook's optional deployment cell
with the returned model ID and the serving version if the service exposes one.
Fine-tuned deployment uses a
separate serving configuration from training
([deployment guide](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).

**You should see.** 300 tuned predictions and the same test-set and prompt hashes
as the base run. The evidence contract records both routes and their versions.
The [lineage checks](../../evidence/CHECKS.md) retain the detailed comparison limits.

**What just happened.** You kept the evaluation contract fixed between the two
models. For run 2, that contract also includes the same retry limit and acceptance
rule. A valid but wrong label stops the retry loop and remains a classification
error.

**If it goes wrong.** Stop on a hash, label, inference-option or lineage mismatch.
The harness rejects these mismatches. Correct the cause and rerun; never edit a
result's hash to force acceptance. This lab has one explicit exception for distinct
service version systems: `pairing_caveat` preserves Managed Compute asset version
`10` and Managed Training ARM version `11`, marks weight identity `UNVERIFIED`, and
qualifies the interpretation. It does not waive any prompt, test or inference-option
check ([evidence contract](../../harness/README.md#metrics-and-evidence)).

### 8. Build and interpret the evidence pack

**Do this.** Open both reports: [run 1](../../evidence/lab00/scorecard.html) and
[run 2](../../evidence/lab00/run2/scorecard.html). Notebook section
**11. Build the evidence pack** rebuilds run 1 into `outputs/lab00/review-pack/`.
Run 2's report is built by `report()` in
[labs/lab00/evaluate_run2.py](../../labs/lab00/evaluate_run2.py) and is reproduced with
the offline commands in [the facilitator notes](../facilitator/lab00-notes.md#reproduce-run-2-without-cloud-calls).
Read each scorecard alongside its examples, training plot and cost/latency table.

**You should see.** Complete 300-item comparisons with paired 95% confidence
intervals. The fresh first-attempt scores show what both models returned before
the retry rule acted, alongside the final result and the preserved original:

| Evaluation | Base correct | Tuned correct | Tuned minus base accuracy | Invalid base / tuned answers |
|---|---:|---:|---|---:|
| Run 1: one captured response per item | 249/300 (83.00%) | 214/300 (71.33%) | -11.67 points; 95% interval [-16.67, -6.33] | 0 / 44 |
| Fresh run 2 first attempts | 248/300 (82.67%) | 204/300 (68.00%) | -14.67 points; 95% interval [-19.67, -9.33] | 1 / 52 |
| Run 2: bounded output validation | 249/300 (83.00%) | 251/300 (83.67%) | +0.67 points; 95% interval [-2.67, +4.00] | 0 / 0 |

The serving comparison and its limits are recorded with each interval
([run 1 manifest](../../evidence/lab00/manifest.json),
[run 2 manifest](../../evidence/lab00/run2/manifest.json)). Run 2 does not replace
failed run 1 rows. It evaluates both models again on the full frozen set. Use the
[comparison and attempt counts](../../evidence/lab00/run-comparison.json) to see
first-attempt validity and the work done by the retry policy. Fresh calls can
vary, so the difference between run 1 and run 2 alone does not measure the retry
policy's effect. The base needed 301 requests and the tuned model 372 requests
to reach the final run 2 result. This added work belongs in the cost and latency
comparison.

An intermediate tuned sample scored 249/300, with one invalid answer and 382
captured responses. It was replaced before any base scoring because individual
automatic retries were not logged, not because of its accuracy. It remains in
the [preliminary archive](../../evidence/lab00/run2/pre-sdk-audit/README.md). Run 1
has the same retry-audit limitation. Final run 2 logs every HTTP request and
observed no transport errors or rejected requests
([transport audit](../../evidence/lab00/run-comparison.json)).

Run 1's 44 invalid outputs were 36 empty answers, seven with explanatory text,
and one unsupported label. They account for its overall loss: the base was
correct on 39 of those 44 items. The remaining 256 items are a selected subset,
so their scores cannot establish a gain from training
([original failure analysis](../../evidence/lab00/output-failures.json)).

The diagnostic re-query found missing final answers even after normal stops,
with reasoning often present in a separate field. Lower reasoning effort and a
strict schema did not resolve the omission; disabling reasoning was rejected.
The bounded retry policy is therefore a workaround. It never extracts a label
from reasoning or retries a valid answer because the answer is wrong
([diagnostic summary](../../evidence/lab00/diagnosis/summary.json),
[run 2 policy](../../evidence/lab00/run2/policy.json)). In the full fresh
first-attempt sample, the tuned model returned 48 empty answers, 47 with separate
reasoning, while the base returned no empty answers. Both models also returned
reasoning with valid answers, so reasoning alone does not explain the failure
([full response breakdown](../../evidence/lab00/run-comparison.json)).

The Microsoft Foundry exact-match checks and screenshots below show **run 1**.
They checked already saved predictions, made no new model inference calls, and
did not calculate the paired bootstrap interval. Run 2's report is a separate
local evaluation ([run 1 cloud receipt](../../evidence/lab00/foundry-evaluation.json),
[cloud evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)).

![Run 1 baseline evaluation in Microsoft Foundry: 83% exact match, 249 of 300 items.](../images/lab00/04-base-evaluation-completed.png)

![Run 1 tuned evaluation in Microsoft Foundry: rounded 71% exact match, 214 of 300 items.](../images/lab00/05-tuned-evaluation-completed.png)

**What just happened.** A **paired difference** subtracts the base result from the
tuned result on the same items. A **confidence interval** expresses uncertainty
under resampling of those pairs. An accuracy interval wholly above zero supports
higher observed accuracy; one including zero means **no significant difference**;
one wholly below zero supports lower observed accuracy. This warm-up is a
negative control, so no significant difference is an expected, valid teaching
outcome, not a reason to keep changing the experiment
(workshop decision rules (internal build note omitted)).

Always inspect empty and invalid outputs before concluding that fine-tuning
helped or hurt. Record the final answer, why generation stopped, any refusal,
and token usage. A model can produce tokens without returning a usable final
answer. Keep diagnostics separate from predictions, preserve the original run,
and apply any correction equally to both full evaluations.

**If it goes wrong.** Keep residual failures in the denominator. Do not patch only
the failed test rows, read answers from reasoning, or rerun valid wrong labels.
A missing price or telemetry field stays unavailable. Read the run 2 retry counts
and cost before deciding whether the workaround is useful. This benchmark
warm-up does not establish that an FSI workflow is ready for an MVP
(evidence standard (internal build note omitted)).

### 9. Decide, clean up and self-check

**Do this.** In notebook section **12. Decide and preview cleanup**, write one sentence choosing “keep prompting”, “test fine-tuning on a
larger set” or “investigate a regression”, and cite the paired interval and cost.
Preview cleanup for each resource you own. The cleanup command uses
[harness/fsi_ft/cleanup.py](../../harness/fsi_ft/cleanup.py):

```powershell
.\.venv\Scripts\python.exe -m fsi_ft cleanup --name '<your-tuned-deployment>'
```

Use the deployment name your own job created. In review mode you created nothing,
so skip this command: a name that is not in the cleanup registry gives
`A requested resource is not recorded in the registry`.
Run the same command with `--execute` only when that serverless deployment is no
longer needed. Keep shared serverless tuned and comparator deployments only while
later labs need them; their owner and delete-by dates are in
[RESOURCES.md](../../evidence/RESOURCES.md). The Managed Compute baseline is
different: its lifecycle job requests deletion within the original two-hour
window, and the facilitator can end it earlier with `main()` in
[labs/lab00/managed_base.py](../../labs/lab00/managed_base.py):

```powershell
.\.venv\Scripts\python.exe labs/lab00/managed_base.py delete
```

This default command refers to the original run 1 deployment. For the distinct
run 2 deployment, use the exact name and receipt in the
[facilitator cleanup command](../facilitator/lab00-notes.md#run-2-lifecycle-and-cleanup).
Check the matching receipt for confirmed deletion. Preserve saved evaluation results for later labs.
For the recorded SFT job, both uploaded input files are now deleted after terminal
status was confirmed. The successful artifact is retained
([cleanup receipt](../../evidence/lab00/training-input-cleanup.json)).
To stop an unwanted participant job, use
`.\.venv\Scripts\python.exe -m fsi_ft sft cancel <job-id>`, then check
its status until cancellation is confirmed
([cleanup contract](../HARNESS_API.md#resource-cleanup)).

**You should see.** A specific cleanup plan. After execution, deletion or pending
cancellation is recorded. A preview does not delete a resource.

**What just happened.** You made a measured decision and assigned responsibility
for any resources that remain.

**If it goes wrong.** Keep the resource active in the ledger until deletion is
confirmed. Never delete a shared model needed by another lab. Give the facilitator
the exact name and failed action.

Self-check:

1. Why must both models use the same prompt, test set and output-validation policy?
2. What conclusion is justified when the accuracy interval includes zero?
3. What should you inspect when an answer is empty, before drawing a conclusion
   from training loss or accuracy?

## Sources

- [Run 1 preserved evidence](../../evidence/lab00/run1/README.md)
- [Final paired comparison and attempt audit](../../evidence/lab00/run-comparison.json)
- [Superseded preliminary tuned sample](../../evidence/lab00/run2/pre-sdk-audit/README.md)
- [Diagnostic response summary](../../evidence/lab00/diagnosis/summary.json)
- [Run 2 frozen policy](../../evidence/lab00/run2/policy.json) and [scorecard](../../evidence/lab00/run2/scorecard.md)
- [Banking77 dataset and licence](https://huggingface.co/datasets/PolyAI/banking77)
- [Lab 0 dataset provenance](../../data/lab00/README.md)
- [Microsoft Foundry SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)
- [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
- [Untuned model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Deploy a tuned model](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cloud evaluation from a dataset](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)
- [Pinned evaluation contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/00-foundations/01-evaluation-contract)
- [Harness API and recovery](../HARNESS_API.md)
- [Harness evaluation definitions](../../harness/EVALUATION.md)
- [Recorded base outputs](../../evidence/lab00/base.json) and [tuned outputs](../../evidence/lab00/tuned.json)
- [Training loss telemetry](../../evidence/lab00/training-results/file-a9587aedbb274e438e3f177cd95446a1.csv)
- [Saved-answer cloud evaluation receipt](../../evidence/lab00/foundry-evaluation.json)
- Workshop evidence standard (internal build note omitted)
