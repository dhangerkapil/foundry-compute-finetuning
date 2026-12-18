# Lab 2: code against a closed label list

Allow 90 minutes. Use the same track as Lab 1. You will train one coder on the
full label list and compare it with an untuned base model. A **taxonomy** is the
list of allowed categories and their definitions. A **closed label set** means
the response must use one of those codes, or `UNKNOWN` when the text lacks enough
information ([pack contracts](../../data/README.md)).

Open [the Lab 2 notebook](../../labs/lab02/lab02_coding.ipynb). Review mode makes
no cloud calls and labels missing runs **INCOMPLETE**. For the data, environment,
training concepts and serving qualification, finish
[Lab 1 steps 1 to 5](lab01.md) first.

## Learn

| Track | Pack | Label families | Evidence |
|---|---|---|---|
| A | `a-code` | Original dispute categories, original settlement break reasons, IRS merchant category codes | `evidence/lab02/trackA/` |
| B | `b-code` | CFPB product/issue pairs, FCA PS25/19 slice, original peril and line-of-business lists | `evidence/lab02/trackB/` |

There are 1,000 training, 100 validation, 300 frozen test and 20 realistic items
per pack. The realistic items are AI-written stand-ins, **not human gold**. Code
generates the labels. Synthetic train and test templates and cue phrases overlap,
so always show realistic results beside synthetic scores
([Track A provenance](../../data/packs/a-code/README.md),
[Track B provenance](../../data/packs/b-code/README.md)).
The public sources provide category definitions, not customer text:
[IRS category source](https://www.irs.gov/pub/irs-irbs/irb04-31.pdf),
[CFPB database](https://www.consumerfinance.gov/data-research/consumer-complaints/),
[FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf).

**Serving qualification.** In our test subscription, the untuned `gpt-oss-20b` baseline uses Managed
Compute; the tuned model uses Global Standard serverless. Exact base-weight,
runtime and quantization equivalence remain **UNVERIFIED**. Paired intervals
measure the observed difference across those routes, not training alone
([route evidence](../../evidence/CHECKS.md),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).

### How this coding workflow works

Complaint and insurance teams route incoming cases using defined product,
issue and peril categories. A coder proposes a permitted label; validation
checks membership before a person reviews uncertainty. Category definitions
and examples matter more than a large vocabulary by itself.
[Track B contract](../../data/packs/b-code/README.md).

```mermaid
flowchart LR
  T[Case text and allowed labels] --> M[Base or tuned coder]
  M --> V[Validate the proposed code]
  V --> H[Human review queue]
  V --> E[Paired accuracy and reliability evidence]
```

Train on the full label set and use a fixed prompt for each paired
comparison. Training a different model for every label-space sweep would
confound the task-size comparison. Prompting remains sufficient when
tuning brings no useful measured gain. Judge accuracy, per-class recall,
invalid labels and the separately calibrated auto-coding precision; a
high accuracy alone does not establish 99% auto-coding precision.
[Scoring implementation](../../labs/lab01/evaluate.py),
evidence standard (internal build note omitted).

### Round 2 results

Track B's selected one-epoch coder uses high reasoning. It returned 200
valid first answers out of 200 in validation, at 92.5% accuracy. Selection
used those validation results only. On the 100 sealed-v2 items, accuracy
is 83% for the current base and 92% for round 2. The paired difference is
+9 percentage points [+2, +17], a favorable served comparison. The tuned
result includes one request error, counted wrong and invalid; there were
no empty final answers. [Final scorecard](../../evidence/round2/scorecard.md).

On the 20 realistic items, accuracy is 90% to 85%, a difference of -5
points [-15, 0]: **no significant difference**. All outputs on this set
were valid and nonempty. More epochs did not guarantee greater reliability,
and the sealed gain did not carry across to this small realistic set.
Neither comparison isolates the effect of training from serving changes.
Track A coding was not retrained in this scoped measurement.
[Paired reports](../../evidence/round2/scorecard.md#source-components).

The new round uses 2,400 code-labelled training examples and 200 validation
examples per pilot pack. It compares one, two and three epochs at a
learning-rate multiplier of 0.3, then chooses medium or high reasoning
with an 8,192-token completion limit on validation only. An epoch is one
pass through the training data. Round 1 used a 4,096-token cap without an
explicit reasoning setting in the historical held-out calls. These changes
were tested together; the comparison cannot identify which change helped.
[Frozen recipe](../../evidence/round2/recipe.json),
[all twelve validation configurations](../../evidence/round2/scorecard.md#every-validation-configuration).

Selecting settings on the sealed results, retrying failed answers, and
discarding request errors would bias the comparison. Those alternatives
were rejected. The original round-1 results stay unchanged. Current
synthetic test results are **unmeasured**; no paired comparison with round 1
was made. The two other pattern packs and larger comparator models are
outside this scoped round. No 99%-precision auto-accept or review-time
saving was measured. [Scope and limitations](../../evidence/round2/scorecard.md).

Allow about 10 minutes to read and rebuild the saved scorecard; this
offline exercise has no model-call cost. Completed selected hosting was
estimated at USD 3.9184 for the shared base, USD 0.0929 for A and USD 0.2380
for B. Training and token usage are separate. These are dated estimates,
not invoices. [Paid-operation ledger](../../evidence/SPEND.md),
[cleanup receipts](../../evidence/RESOURCES.md),
[Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).

### Round 3 time-boxed outcome

Round 3 is **not completed (time-boxed)**. Training produced candidates after
batch-size recovery. All registered outcomes, including failures, remain
reported. The final report (17 December 2026) records each pack's
selection outcome on validation data: A-code selected epoch 2; A-extract and
B-code are `fallback_required`; B-extract's grid is incomplete. The A-code
paired held-out comparison was not completed: the untuned model answered
100 of 100 sealed-v3 items and the tuned model 0, so no round-3 gain, no-gain
result or regression is claimed for any pack
([final round-3 report](../../evidence/round3/RESULTS-R3.md),
[earlier time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md)).

The round-3 design uses document packets and multiple labels where the
scenario needs them. A coder may need to reconcile a message sequence or
code several issues in one case. Merchant category coding keeps one primary
category. This changes the task beyond memorising one cue for one label;
it does not establish a tuning gain
(packet specification (internal build note omitted),
[measured complexity](../../evidence/round3/complexity.md)).

| Round | Coding evidence to read | Limit |
|---|---|---|
| 1 | [Track A](../../evidence/lab02/trackA/scorecard.md) and [Track B](../../evidence/lab02/trackB/scorecard.md), synthetic and realistic results | Keep the original serving qualification and small realistic-set limits |
| 2 | [Scoped scorecard](../../evidence/round2/scorecard.md), B-code | Favorable sealed-v2 comparison did not carry over to the small realistic set; A-code was outside the measured scope |
| 3 | [Final round-3 report](../../evidence/round3/RESULTS-R3.md), both coding packs | A-code selected epoch 2 on validation data, but its held-out comparison captured no tuned answers; B-code `fallback_required`; no held-out paired interval |

Allow five minutes to read the final report offline. This reading step buys
no inference and creates no resource. Validation scores cannot substitute
for a held-out result or establish an auto-coding gain.

### The same-serving climb on gpt-oss-120b

The steps below use the serverless gpt-oss-20b lane, where the untuned base and
the tuned model are served differently. The workshop's V2 method, the
[hill-climbing machine](../concepts/m1-hill-climbing-machine.md), removes the
serving difference. It deploys one LoRA-enabled gpt-oss-120b **target** on
Managed Compute, calls the target's name for the untuned base and an adapter's
name for each tuned model ([Deploy LoRA adapters on Managed
Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)),
and climbs one rung at a time: R0 baseline, R1 prompt search, R2 SFT adapter, R3
RFT adapter. Each step is gated (G1 to G7) and every attempt is written to a
ledger.

What the build recorded for coding:

| Track | R0 baseline on synthetic development | R1 prompt search | R2 SFT and R3 RFT adapters |
|---|---|---|---|
| Track A | Exact-code mean 0.754 on 300 cases, 900 observations, but one empty final answer invalidated headroom admission under the frozen rule, so it cannot authorize training ([slot 4 gates](../../evidence/v2/hc4/slots/slot-4/gates.md)) | Not run | Not completed (time-boxed): no adapter trained ([slot 4](../../evidence/v2/hc4/slots/slot-4/gates.md), [slot 6](../../evidence/v2/hc4/slots/slot-6/gates.md)) |
| Track B | Exact-code mean 0.528 on 300 cases, 900 observations; a failure rate of 0.47, inside the 25 to 50% band where RFT can learn ([slot 5 gates](../../evidence/v2/hc4/slots/slot-5/gates.md)) | Best challenger rejected on development; the original prompt stayed ([R1 disposition](../../evidence/v2/hc4/r1-90f/b-code/disposition.json)) | Not completed (time-boxed): no adapter trained ([slot 5](../../evidence/v2/hc4/slots/slot-5/gates.md), [slot 7](../../evidence/v2/hc4/slots/slot-7/gates.md)) |

Track B coding is the use case where the machine found real headroom: about half
the development cases fail, which is the range RFT with a code grader is meant
for ([M1, the gates](../concepts/m1-hill-climbing-machine.md#5-the-gates)). The
training rungs were time-boxed before any job ran, so that headroom is measured
but not yet closed.

**What this means for you.** The build trained no gpt-oss-120b adapter for this
lab, so it claims no gain from this climb, and the working Do path below is
still the gpt-oss-20b lane. The records still show the method at work: it
measured the base with an interval, refused an admission that broke the frozen
rule, and kept the original prompt when the challenger did not beat it. Track
B's training rungs stopped for time, not because of a gate. For a same-serving
before-and-after that ran end to end, with paired intervals and gates, see
[MC-2](../managed-compute/mc-02-lora-multi-lora.md). The hub's hill-climb board
shows every rung's status with its evidence.

## Do

### 1. Select the track and inspect the taxonomy

**Do this.** From the environment created in [Lab 1](lab01.md#1-open-the-notebook-and-select-your-track):

```powershell
.\.venv\Scripts\python.exe -m jupyterlab labs/lab02/lab02_coding.ipynb
```

Select `TRACK = "A"` or `"B"`. Set a unique `TEAM` before any live call and keep
it unchanged throughout the experiment. The placeholder `choose-your-team` is
refused in live mode. Keep `RUN_LIVE = False` for the saved exercise. For this
lab, reserve USD 40 for one-epoch SFT plus USD 2.50 for tuned evaluation and the
allocated shared hosting. The default uses saved comparators, with no new
comparator inference charge. Optional facilitator reruns reserve USD 2.50 for
OSS120B or USD 25 for frontier per pack
([complete cost plan and cap rule](lab01.md#1-open-the-notebook-and-select-your-track),
[dated allowances](../../evidence/SPEND.md)).
Start live evaluation with `EVAL_CONCURRENCY = 1`. It controls simultaneous
requests and accepts integers from 1 to 32. A larger value needs sufficient
deployment request capacity; it does not change the frozen model request
([quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota),
retry exhaustion observed in the build environment (internal build note omitted)).
Inspect five training examples, their system prompts and `{"code": "..."}`
answers. Read the `UNKNOWN` rule. Validate the pack:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-code
```

Track B uses `--pack b-code`. The shared `lab01` module intentionally supports
both labs.

**You should see.** A full label list per subtask, file hashes, split sizes and
schema-valid gold responses. The test answer is never sent to the model.

**What just happened.** You separated a label's definition from evidence that
supports assigning it. A valid code can still be the wrong code.

**If it goes wrong.** Stop on a changed hash or invalid gold answer. Do not ask
the model to add a confidence field: that changes the fixed prompt and schema.
The lab's acceptance rule does not use an invented confidence score.

### 2. Run the full-list baseline ladder

**Do this.** Configure the notebook's model entries using current deployment
receipts, as in Lab 1. Run `base` on `val`, `test` and `realistic`. Leave
`RERUN_COMPARATORS = False` to reuse the facilitator's saved OSS120B and frontier
runs. The same prompt lists the full taxonomy for each subtask. For example:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.evaluate run --pack a-code --key base --deployment '<base-deployment>' --model-id gpt-oss-20b --model-version '<asset-version>' --serving managed --deployment-receipt '<current-base-receipt>' --splits val,test,realistic --concurrency 1
```

Replace placeholders from the receipt; use `b-code` for Track B. Set
`<current-base-receipt>` to the facilitator's local lifecycle JSON for that ready
deployment, as in [Lab 1 step 3](lab01.md#3-measure-the-baseline-ladder). The facilitator
supplies the Managed Compute baseline and cleanup window. Larger-model comparators
are evaluation only, never training-label sources
(data rule (internal build note omitted)).
Live notebook runs use team-suffixed keys. Set dated prices and explicit hosting
allocations as explained in [Lab 1 step 3](lab01.md#3-measure-the-baseline-ladder).

**You should see.** Full saved runs. **Top-1 accuracy** is the share with the
correct code. **Macro-F1** weights each label equally. **Parent accuracy** checks
the broader category. **Invalid-label rate** counts replies outside the permitted
schema/list. Read the evaluator's exact denominators, including how `UNKNOWN`
and classes without test support are handled
([implementation](../../labs/lab01/evaluate.py)).
Macro-F1 here averages over the whole taxonomy, including labels with no test
items, so a small realistic set can have 100% accuracy and a low macro-F1.
Read `lowest_supported_class_recall` for the worst recall among labels that
actually have examples; `lowest_per_class_recall` also includes absent labels.

**What just happened.** You measured the full task before tuning. Read the lowest
supported per-class recall as well as the average. A rare class can have few
training or test examples, so its recall is unstable
([label coverage](../../data/packs/a-code/README.md#train-label-coverage),
[Track B coverage](../../data/packs/b-code/README.md#train-label-coverage)).

**If it goes wrong.** Keep invalid and empty outputs in the denominator. A
partial smoke test does not replace the 300-item frozen test. Do not reuse a
cache across different prompts, deployments or deployment generations.
For exhausted HTTP 429 retries, lower `EVAL_CONCURRENCY` or `--concurrency`
and resume the original run key/cache after the service's retry interval.
Keep unresolved attempt reservations and the original prompt, model, options
and data ([Lab 1 recovery](lab01.md#3-measure-the-baseline-ladder),
recovery evidence from the build environment (internal build note omitted),
[quota guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)).

### 3. Train once on the full label set

**Do this.** Keep the `TEAM` used for the baseline and enable `SUBMIT_OWN_JOB`
with `RUN_LIVE` in the notebook. Rerun setup after changing the switches, keeping
the same team identifier. The cell writes `{"n_epochs": 1}` to the journal's
`hyperparameters.json`. For command-line use, create that UTF-8 JSON file first.
After the baseline is complete, submit training and validation only:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/packs/a-code/train.jsonl --validation-file data/packs/a-code/val.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab02-a-code-team01 --owner-task LAB02-TEAM01 --journal-dir outputs/submissions/lab02-a-code-team01 --hyperparameters outputs/submissions/lab02-a-code-team01/hyperparameters.json --execute --approve-billable
```

Use your existing team name and Track B pack when appropriate. This command pins
one epoch; the service chooses the remaining unset hyperparameters. Save the
actual returned settings. SFT learns
from supplied answers; Global training can process data outside the resource's
region ([SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning),
[training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)).
Run the notebook's one-shot status check, then use the facilitator's completed
model for the remaining steps. Inspect events, checkpoints and available loss
curves as in [Lab 1 step 5](lab01.md#5-read-status-and-training-telemetry).

**You should see.** One journal and one job per track experiment. The trained
model sees the full label set once; the sweep does not create extra training jobs.

**What just happened.** You kept the training experiment fixed. The next step
changes the allowed list at evaluation time only.

**If it goes wrong.** Reconcile pending submissions before retrying. Do not
change journal directories to bypass an uncertain outcome. A decreasing loss
supports diagnosis, not an improvement claim
([pinned evaluation contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/00-foundations/01-evaluation-contract)).

### 4. Score the tuned model and run the label-space sweep

**Do this.** Fill `MODELS["tuned"]` from the successful training and deployment
receipts, including `base_model_id` and `base_model_version` for its actual
training lineage. Score the same three full-list splits. Then run the notebook's sweep
cell for `base` and `tuned`. It adds `--sweep` to their evaluation commands.
The sweep uses the frozen files under `data/packs/<pack>/label_subsets/`.

| Track/subtask | Available label counts, excluding `UNKNOWN` |
|---|---|
| A: merchant categories | 10, 50, 150, full 282 |
| A: disputes | 10, full 36 |
| A: settlement breaks | 10, full 43 |
| B: US complaints | 10, 50, full 121 |
| B: UK complaints | 10, full 40 |
| B: perils | 10, 50, full 84 |
| B: lines of business | full 16 |

These are the actual frozen subsets. No Track B taxonomy has 150 labels; that
point is **not applicable**, not a missing model result
([Track A sweep](../../data/packs/a-code/README.md#lab-2-label-space-sweep),
[Track B sweep](../../data/packs/b-code/README.md#lab-2-label-space-sweep)).

**You should see.** One point for each supported subset. Each point uses 100
frozen sweep items and its own subset prompt. Base and tuned see the same items
at that point. The sweep items are separate from the main test set.

**What just happened.** You compared label-space sizes without retraining the
coder. Different points use different item sets; the curve is descriptive and
does not isolate label count from item difficulty. The paired base/tuned result
at a given point keeps its data and prompt fixed.

**If it goes wrong.** Do not pad a small taxonomy with invented categories. Do
not score only the few main-test items inside a small subset and present them as
the 100-item sweep. Use its saved `sweep_set` and preserve every outcome.

### 5. Measure auto-coding at the 99% precision target

**Do this.** Run the evidence cell. Inspect the validation-selected gate and its
test and realistic outcomes. The current gate accepts only schema-valid,
non-`UNKNOWN` codes when that rule reaches at least 99% empirical precision on
validation. Otherwise it accepts none. The full-list prompt has no calibrated
confidence score, so the runner does not invent a threshold or choose one using
test answers ([gate implementation](../../labs/lab01/evaluate.py)).

**You should see.** Validation accepted count and precision, then held-out
accepted count, precision and coverage. An empty accepted set has undefined
precision and zero coverage. It is not reported as 100% precise.

**What just happened.** **Abstention** means sending a case for review instead of
assigning a code automatically. The 99% value is a selection target on validation,
not a guarantee or lower confidence bound for future precision. Report held-out
performance even when it misses that target. A 100-item validation split cannot
establish a durable operational guarantee
(workshop evidence limits (internal build note omitted)).

**If it goes wrong.** Zero auto-coded share is an honest outcome. Do not lower
the target after seeing test results. A future confidence-based gate requires a
new predeclared experiment and separate calibration data.

### 6. Read the paired evidence, decide and clean up

**Do this.** Review mode renders a copy under `outputs/lab02/review-<pack>/`.
The notebook then displays the committed source scorecard and
[accounting note](../../evidence/lab01/runtime-accounting-notes.md). The generated
copy reproduces core metrics; the source report preserves the bootstrap audit
and service-error sensitivity disclosures. The facilitator can build the
committed pack with:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.evaluate render --pack a-code --training-receipt evidence/lab02/trackA/training-summary.json
```

Use `b-code` and `trackB` for Track B. Open the scorecard, confusion matrices,
per-class charts, label-space curve, examples, loss telemetry and cost/latency
report. Cost must include the hosting route's allocation, not only tokens
([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Read request failures and observation counts before comparing costs or latency.
A saved service error with no assistant answer stays invalid in the quality
and paired denominators. It is not replaced with a successful retry. Missing
usage stays unavailable with its reservation retained; p50/p95 uses only known
latency observations. Reconstructed historical error records are identified
separately ([serving-error evidence](../../evidence/CHECKS.md#t6-tuned-serving-parser-check-11-december-2026)).

**You should see.** Synthetic and realistic scores together, the paired
tuned-minus-base difference and its 95% confidence interval. An interval above
zero for accuracy supports a higher observed score; one below zero is a
regression. If it includes zero, report **no significant difference**. Repeat
the serving qualification beside each conclusion
(evidence standard (internal build note omitted)).

**What just happened.** You tested a closed-list coder and measured how much work
can actually pass the chosen acceptance gate. Keep prompting is a valid decision.
The [optional RFT variant](lab02-preview.md) is a separate preview exercise; it is not evidence for
this SFT model (lab plan (internal build note omitted)).

**If it goes wrong.** Label absent curves, prices or results unavailable. Do not
copy another pack's results or cherry-pick winning items. Where there are fewer
than five wins, the example report must say so.

Keep your track's shared tuned coder for the workflow labs, with an owner and
delete-by date in [RESOURCES.md](../../evidence/RESOURCES.md). Preview cleanup of
an unused deployment you own with `fsi_ft cleanup --name <name>`, then add
`--execute` when no lab needs it. Cancel unwanted training with
`fsi_ft sft cancel <job-id>` and confirm the terminal state. The facilitator
handles the bounded Managed Compute lifecycle separately
([cleanup instructions](lab01.md#7-make-the-operations-decision-clean-up-and-self-check)).

Self-check:

1. Why is a valid category code not enough to establish correct auto-coding?
2. Why is the 150-label point unavailable for Track B, and why do sweep points
   not isolate the effect of label count alone?
3. What do you report when the validation gate accepts nothing or the test
   precision falls below 99%?

### 7. Rebuild and read the round-2 scorecard

**Do this.** Run [`scoped_report.write`](../../labs/round2/scoped_report.py)
with the immutable reporting bundle. This reads saved reports only.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_report --bundle evidence/round2/o20-report-bundle.json --output evidence/round2/scorecard.md
```

**You should see.** The [round-2 scorecard](../../evidence/round2/scorecard.md)
with the original round-1 synthetic and realistic values beside the new
realistic and sealed measurements. Missing measurements say `unmeasured`.

**What just happened.** You rebuilt a presentation of already measured
evidence. No model was trained or called, and no selection was changed.
Read the reliability counts and paired intervals before judging usefulness.

**If it goes wrong.** A changed input hash must be investigated. Preserve
the original receipts. Never retry an answered test item, change its gold
label, or choose a new setting because of its held-out score. All scoped
hosts are already deleted; [the round-2 guide](../../labs/round2/README.md)
documents the original capture and cleanup entry points.

### 8. Read the round-3 outcome

**Do this.** Open the [final round-3 results](../../evidence/round3/RESULTS-R3.md)
and read the A-code and B-code outcomes beside the round-1 and round-2 evidence.
From the repository root:

```powershell
Get-Content evidence/round3/RESULTS-R3.md
```

**You should see.** Training and validation outcomes, their limits, and
uncompleted comparisons labelled **not completed (time-boxed)**.

**What just happened.** You read the saved outcome without calling a model
or changing selection. Earlier measured results remain separate from the
round-3 validation evidence.

**If it goes wrong.** Use the repository copy that includes the final report.
Do not treat completed training or a partial validation score as evidence
that the coder improves held-out accuracy or auto-coding precision.

## Sources

- [Round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md), packet specification (internal build note omitted) and [measured complexity](../../evidence/round3/complexity.md).

- [Final round-2 scorecard](../../evidence/round2/scorecard.md), [scoped measurement guide](../../labs/round2/README.md) and [report renderer](../../labs/round2/scoped_report.py).

- Round-2 experiment and measured validation evidence (internal build note omitted).
- [One-epoch code pilot, high reasoning effort](../../evidence/round2/b-code/validation/b-code-e1-lr03-high-8192.json).
- [Quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)
- [Microsoft Foundry SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)
- [Model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [IRS category source](https://www.irs.gov/pub/irs-irbs/irb04-31.pdf)
- [CFPB database](https://www.consumerfinance.gov/data-research/consumer-complaints/)
- [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)
- [Pinned evaluation contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/00-foundations/01-evaluation-contract)
- [Track A data](../../data/packs/a-code/README.md) and [Track B data](../../data/packs/b-code/README.md)
- [Route evidence](../../evidence/CHECKS.md)
- Workshop evidence standard (internal build note omitted)
- [Runtime accounting notes](../../evidence/lab01/runtime-accounting-notes.md)
