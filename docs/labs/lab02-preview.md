# Lab 2 optional preview: learn from an exact-code reward

Allow 30 minutes for the saved exercise. This is the Engineer path after
[Lab 2](lab02.md). Open the [preview notebook](../../labs/lab02/lab02_preview_rft.ipynb).
Its code cells run offline. They prepare data, test a grader and inspect saved
baseline evidence. They do not upload files, submit jobs or deploy a model.

**Reinforcement fine-tuning (RFT)** trains with a **grader**, a function that
scores a model's answer. Here the **reward** is 1 for exactly the correct code
in a valid JSON object, and 0 otherwise. Microsoft Foundry documents Python
graders for custom checks and lists `gpt-oss-120b` as a preview Managed Training
model supporting RFT ([RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning),
[supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).

## Learn

### Why this matters in financial services

Many financial services tasks have one checkable right answer, such as the
correct code for a case. RFT can reward exactly that answer instead of copying
example text. Runs can take a long time: the service estimated about 15 hours
for the pilot below. This preview shows the full contract and an honest record
of a run that did not finish.

### How RFT works in this preview

```mermaid
flowchart LR
  P[a-code pack<br/>train 1,000 and val 100] --> R[prepare<br/>preview_rft.py]
  R --> F[Prompt and reference rows<br/>plus grader and manifest]
  F --> J[RFT job in Microsoft Foundry<br/>gpt-oss-120b]
  G[grade<br/>exact-code reward 1 or 0] --> J
  J --> A{Adapter produced?}
  A -- yes --> S[Serve on Managed Compute<br/>score 300 test and 20 realistic]
  A -- no --> X[Report incomplete<br/>no RFT result claimed]
```

`prepare()` and `grade()` live in
[labs/lab02/preview_rft.py](../../labs/lab02/preview_rft.py). The notebook runs
only the left side offline. The saved pilot shows the right side.

### Design choices and trade-offs

- **An exact-code Python grader.** Rejected: a second model as judge, because
  this task has one deterministic right answer that code can check exactly.
- **Malformed answers get zero.** Rejected: partial credit for a correct code
  inside extra fields or markdown, because the downstream system needs the
  exact JSON shape.
- **Training-only single-user message format.** Rejected: keeping the system
  message in training rows, because the service refused it with "System
  messages are not supported in 'reinforcement' examples".
- **The untuned `gpt-oss-120b` is the baseline.** Rejected: the SFT
  `gpt-oss-20b` as the baseline, because a different model cannot isolate the
  effect of RFT.
- **Training reward is telemetry only.** Rejected: treating a rising reward
  curve as the result, because only frozen-test scores of a served adapter
  establish an improvement.

### What good looks like and how it is measured

Good means a served adapter scored on all 300 frozen test rows and 20 realistic
rows, with a paired 95% interval for the RFT-minus-base difference. Today there
is no completed comparison, so the only valid statement is that the result is
incomplete.

### Time and cost

Allow 30 minutes. The notebook is offline and costs USD 0. The cancelled pilot
had a USD 280 planning allowance, which is a bound and not a measured cost.
Sources are listed at the end of the page.

### Current rehearsal status

**The 364-row pilot was cancelled at 17:24:31 UTC on 11 December 2026.**
It produced no trained adapter or checkpoint
([terminal result](../../evidence/lab02/preview/oss120b-pilot-v3/result.json),
[checkpoints](../../evidence/lab02/preview/oss120b-pilot-v3/checkpoints-99999.json)).
The [pilot evidence page](../../evidence/lab02/preview/oss120b-pilot-v3/README.md)
records one seeded example per taxonomy-and-code label, unchanged 100 validation
rows and the full frozen 300 test plus 20 realistic rows. The smaller training
set changes the taxonomy and UNKNOWN proportions. Its USD 280 allowance is a
planning bound, not a completion forecast. No pilot adapter
or quality result is claimed. The notebook cells below retain the original
full-pack offline exercise; the pilot uses separate prepared artifacts.

The [active bound](../../evidence/lab02/preview/oss120b-pilot-v3/active-bound.json)
allowed 195 minutes from creation, including queue time, plus 15 minutes to
confirm cancellation. The service estimated completion at **07:18:35 UTC on
12 December 2026**, 15 hours 10 minutes after creation. That is about 4.7 times
the training window, so cancellation without an adapter was likely under this
allowance. The job was cancelled earlier because its cost monitoring had
stopped. A service estimate is not a measured training rate. Serving and the
full comparison remain unavailable
([submission estimate](../../evidence/lab02/preview/oss120b-pilot-v3/training-submit.json)).

This delivery uses the saved pilot as an example of a limited preview run.
No further training is planned for this exercise. The [saved reward curve](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.png)
contains ten training observations and two validation observations. These show
that training ran; they do not replace scores on the frozen test and realistic
sets. Read the saved outcome and continue with the offline exercise. Do not
wait for this cancelled job
([chart data](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.json)).

**Instructor note.** The service estimated many hours for this run. Show the
saved reward curve, or a separately completed run if one is available for a
later delivery, during the workshop slot. Label the 15-hour estimate as an
estimate: this cancelled pilot did not measure the duration of a full run
([service estimate](../../evidence/lab02/preview/oss120b-pilot-v3/training-submit.json)).

The pilot's input files, result file and generated evaluation records were
deleted after saving the evidence. Use the saved files for this exercise
([input cleanup](../../evidence/lab02/preview/oss120b-pilot-v3/inputs-cleanup.json),
[result and evaluation cleanup](../../evidence/lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json)).

**11 December 2026: the repaired job was cancelled at 15:52:05 UTC without a
trained adapter.** The [confirmed cancellation](../../evidence/lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/cancel.json)
records the terminal state. The subsequent
[result-file and checkpoint probe](../../evidence/lab02/preview/oss120b-user-v2/result-file-probe-1797004463.json)
reports no trained model, an empty checkpoint list and a 15-byte result file
containing only `step,timestamp`, with zero data rows. This supplies no reward
curve or measured step throughput. It does not show that training consumed
zero compute.

The earlier project-route job failed during file preprocessing.
The service reported: "System messages are not supported in 'reinforcement'
examples" ([events](../../evidence/lab02/preview/oss120b-project-v1/training-events.json)).
Its [terminal receipt](../../evidence/lab02/preview/oss120b-project-v1/training-status.json)
contains no trained model or result files. A separate training-only conversion
below addresses that format error; it is not evidence of successful training.

The [live grader check](../../evidence/lab02/preview/oss120b-project-v1/grader-check.json)
and [baseline reuse audit](../../evidence/lab02/preview/baseline-reuse.json) passed.
The accepted attempt reported `gpt-oss-120b` version 1, matching the saved base
version ([submission receipt](../../evidence/lab02/preview/oss120b-project-v1/training-submit.json)).
The model name alone did not pin that version for future attempts.

There is currently **no completed RFT comparison**: no trained adapter, RFT
predictions, paired confidence interval, or completed RFT scorecard, comparison
charts, examples and cost-latency pack. The saved training reward curve is
supporting telemetry. The observed failure does not establish that every repair
route is exhausted. The
[evidence index](../../evidence/lab02/preview/trackA/README.md) lists each artifact's
status. The T11 evidence plan (internal build note omitted) records this delivery's
limitation and the requirements for any future completed comparison.

Earlier attempts remain archived on the
[pilot evidence page](../../evidence/lab02/preview/oss120b-pilot-v3/README.md).
The current [evidence index](../../evidence/lab02/preview/trackA/README.md)
selects the cancelled pilot described above.

## Do

Each step names the notebook section and function it runs. Use the
[preview notebook](../../labs/lab02/lab02_preview_rft.ipynb) throughout.

### 1. Open the notebook and inspect the frozen data

**Do this.** Use the repo-local environment from [Lab 1](lab01.md). From the
repository root, open the notebook and select that environment's Python kernel:

```powershell
.\.venv\Scripts\python.exe -m jupyterlab labs/lab02/lab02_preview_rft.ipynb
```

Run section **1. Find the repository and inspect the data**. Read one Track A training example, its allowed-code list and
its target. This lane uses the existing `a-code` pack:

| Split | Rows | Use |
|---|---:|---|
| Training | 1,000 | Prompts and reference codes for the reward |
| Validation | 100 | Check reward behavior during training |
| Frozen test | 300 | Compare models after training |
| Realistic | 20 | Report beside the synthetic test result |

The labels were generated by code. The realistic rows are agent-written
stand-ins, **not human gold** ([pack provenance](../../data/packs/a-code/README.md)).

**You should see.** The four row counts and a message that the notebook makes no
cloud calls. A frozen test set is a set kept unchanged for the final comparison.

**What just happened.** You separated training data from the examples used to
judge the result. RFT references stay outside the input messages, where the
grader can read them ([dataset format](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#prepare-your-data)).

**If it goes wrong.** Stop on a missing file, changed hash or unexpected count.
Do not rebuild the frozen pack to make a check pass. Ask the facilitator to
reconcile the data and evidence.

### 2. Prepare the RFT files offline

**Do this.** Run section **2. Prepare prompt-and-reference training rows**. It
calls `prepare()` in [labs/lab02/preview_rft.py](../../labs/lab02/preview_rft.py).
The equivalent command runs that module's `main()`:

```powershell
.\.venv\Scripts\python.exe -m labs.lab02.preview_rft --output-dir outputs/lab02/preview/notebook/trackA

# Training-only repair for the observed service restriction. Use a new folder.
.\.venv\Scripts\python.exe -m labs.lab02.preview_rft --output-dir outputs/lab02/preview/notebook/trackA-user-v2 --message-format single-user
```

Inspect `train.rft.jsonl`, `val.rft.jsonl`, `grader.json` and `manifest.json` in
that output folder. The **manifest** records the exact file hashes and the
experiment's data contract ([preparation implementation](../../labs/lab02/preview_rft.py)).

**You should see.** `offline_prepared_not_submitted`, 1,000 training rows and 100
validation rows. The original preparation retains system and user messages.
The separate `single-user` preparation joins the exact system text, two newline
characters and the exact case text into one user message. Both keep the answer
in a separate `reference_code`. No test or realistic RFT training file is created.

**What just happened.** You converted the existing supervised examples into
prompt-and-reference examples. The repair follows the one-user-message format
in the [pinned countdown notebook](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown/notebooks/demo.ipynb).
The manifest records the role change and hashes of both message formats. No new
labels were generated. All evaluated models still use the original frozen
system and user messages. Training roles differ, so this conversion may affect
behavior. The [bounded runner](../../labs/lab02/run_preview.py) reconstructs
the manifest's chosen format before submission.

**If it goes wrong.** A different existing output artifact is refused. Preserve
that earlier experiment and choose a new local output folder after checking
why its contract changed. Never delete a live submission journal to retry.

### 3. Try the exact-code grader

**Do this.** Run section **3. Test the exact-code reward**. It calls `grade()` in
[labs/lab02/preview_rft.py](../../labs/lab02/preview_rft.py). Compare these answers against the
reference `UNKNOWN`:

| Answer | Expected reward | Reason |
|---|---:|---|
| `{"code":"UNKNOWN"}` | 1 | Correct code and shape |
| `{"code":"WRONG"}` | 0 | Incorrect code |
| `{"code":"UNKNOWN","reason":"guess"}` | 0 | Extra field |
| `{"code":"WRONG","code":"UNKNOWN"}` | 0 | Duplicate key |

**You should see.** Rewards `1, 0, 0, 0`. JSON whitespace is permitted. The code
value itself must match exactly, including case. Invalid JSON, markdown fences,
extra keys and duplicate keys receive zero
([grader source and tests](../../labs/lab02/preview_rft.py)).

**What just happened.** The grader checks a deterministic task contract. It does
not use a second model to judge the answer. Its function signature follows the
[pinned countdown RFT example](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown).

**If it goes wrong.** Do not train with a grader that rewards a wrong or malformed
answer. Fix and test the grader, then repeat the service check before submission
([grader validation](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#configure-and-test-the-grader)).

### 4. Read the baseline and calibration evidence

**Do this.** Run section **4. Read the saved baseline and calibration**. It checks the preparation manifest hash
and the saved prediction-file hashes against the
[baseline reuse audit](../../evidence/lab02/preview/baseline-reuse.json).

| Saved model | Validation correct | Synthetic test correct | Realistic correct |
|---|---:|---:|---:|
| Untuned `gpt-oss-120b`, same-model baseline | 81/100 (81%) | 256/300 (85.3%) | 20/20 (100%) |
| SFT `gpt-oss-20b`, cross-model comparator | 86/100 (86%) | 276/300 (92%) | 20/20 (100%) |

These are scores from the frozen saved responses under this exact-code grader,
with matching input messages, as recorded in the
[dated audit](../../evidence/lab02/preview/baseline-reuse.json).
They are **not RFT results**.

**You should see.** The same-model validation set has 19 wrong or invalid answers
out of 100. This is the reward calibration observation: there is some room to
improve, while the small realistic set is already at its measured ceiling.

**What just happened.** You checked the grader against actual baseline responses.
The untuned `gpt-oss-120b` is the same-model baseline. The smaller SFT model is a
useful alternative, but its comparison cannot isolate RFT versus SFT. Record
model-version and serving differences before interpreting a paired comparison
(evidence standard (internal build note omitted)).

**If it goes wrong.** If any hash differs, do not reuse the saved predictions.
The facilitator must reconcile the source or re-score the baseline with the
exact frozen prompts. Do not change the test set to create a larger improvement.

### 5. Read the saved reward curve and stopped job

**Do this.** Read notebook section **5. Conditional facilitator steps**, then open the [pilot evidence page](../../evidence/lab02/preview/oss120b-pilot-v3/README.md)
and [reward curve](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.png).
Compare the job's recorded outcome with its training and validation rewards.
This delivery uses the saved run; no new training is needed for this exercise.

**You should see.** Ten training reward observations, plus validation rewards
of 0.81 at step 1 and 0.82 at step 6. The job was cancelled at 17:24:31 UTC
without an adapter. The service estimated 15 hours 10 minutes to finish,
against a 195-minute cancellation window that included queue time
([chart data](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.json),
[terminal result](../../evidence/lab02/preview/oss120b-pilot-v3/result.json),
[recorded bound](../../evidence/lab02/preview/oss120b-pilot-v3/active-bound.json)).

**What just happened.** Training produced observable rewards, but it did not
produce a model that we could serve and score. These rewards support a
discussion of training behavior. They do not establish an improvement on the
frozen test set (evidence standard (internal build note omitted)).

**If it goes wrong.** Missing telemetry is unavailable evidence, not a zero
score. Do not restart the cancelled job or substitute a baseline score for an
RFT result. The [facilitator notes](../facilitator/T11-PREVIEW.md) retain the
operational history and requirements for a future experiment.

### 6. Compare only after the adapter is served and scored

**Do this.** If training succeeds, the facilitator follows the owned serving
window in the T11 plan (internal build note omitted) and runs
the bounded runner [labs/lab02/run_preview.py](../../labs/lab02/run_preview.py).
An **adapter** is a trained set of parameter updates attached to a base model.
The preview lane uses Managed Compute for tuned serving
([supported deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models),
[LoRA deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)).

Score the adapter on all 300 frozen test rows and 20 realistic rows with the
unchanged input messages. Read the resulting `evidence/lab02/preview/trackA/`
pack only when it contains a completed comparison. Require the scorecard and
charts, examples, reward curve, cost and latency report, and manifest with
grader, data and model identities (required pack (internal build note omitted)).

**You should see.** A paired 95% confidence interval for the RFT-minus-base
difference, plus the labelled SFT comparator. **Paired** means the difference is
computed on the same examples. If the interval includes zero, report
**no significant difference**. If serving or scoring is blocked, display the
blocker and missing artifacts, with no invented result
(interpretation rule (internal build note omitted)).

**What just happened.** You evaluated the model's answers, rather than treating
training reward as proof of improvement. Show realistic results beside the
synthetic test result. State any unresolved base-version, runtime or quantization
differences; a serving change can also affect the observed result
(comparison contract (internal build note omitted)).

**If it goes wrong.** Missing predictions, mismatched prompts or an unavailable
adapter make the comparison incomplete. Do not substitute the smaller SFT
model's result for the RFT result. Cancellation without a usable adapter is
also an incomplete comparison, not a zero score or a finding of no significant
difference. If an adapter becomes usable, the full frozen 300-row test and
20-row realistic evaluation remains required.

### 7. Clean up and keep the receipts

**Do this.** Run section **6. Cleanup and self-check**, then close the offline notebook and retain its local preparation
manifest with your notes. It creates no cloud resources. The facilitator has
already deleted the pilot's inputs, result file and evaluation records after
archiving the evidence
([input cleanup](../../evidence/lab02/preview/oss120b-pilot-v3/inputs-cleanup.json),
[generated artifact cleanup](../../evidence/lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json)).

**You should see.** A cancelled job, saved result files in this repository,
and confirmed absence of the remote artifacts
([independent absence check](../../evidence/lab02/preview/oss120b-pilot-v3/independent-absence.json)).

**What just happened.** The paid run ended while its data hashes, model identity
and training observations remained available for this exercise. No adapter
serving resource was created for this cancelled attempt
([resource record](../../evidence/RESOURCES.md)).

**If it goes wrong.** If a later workshop uses a live run, ask the facilitator
to confirm cleanup against that run's exact resource records. Closing a
notebook does not cancel remote training
([Microsoft Foundry cleanup](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#stop-training-and-clean-up)).

## Self-check

1. Why does a valid JSON answer still receive zero if it chooses the wrong code?
2. Which saved model is the same-model baseline, and why is the SFT comparison
   labelled cross-model?
3. What can you conclude if the paired interval includes zero, or if the adapter
   cannot be served?

## Sources

- [RFT in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Supported models and deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)
- [LoRA deployment on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Pinned countdown RFT reference](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Pinned prices](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing)
- [Track A provenance](../../data/packs/a-code/README.md)
- [Baseline reuse audit](../../evidence/lab02/preview/baseline-reuse.json)
- [Live grader check](../../evidence/lab02/preview/oss120b-project-v1/grader-check.json)
- [First project-route failure](../../evidence/lab02/preview/oss120b-project-v1/training-events.json)
- [Saved pilot reward curve data](../../evidence/lab02/preview/oss120b-pilot-v3/training-telemetry.json)
- [Pilot cleanup](../../evidence/lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json)
- Workshop evidence standard (internal build note omitted)
