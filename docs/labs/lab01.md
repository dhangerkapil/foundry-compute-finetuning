# Lab 1: turn documents into checked records

Allow 105 minutes. Choose Track A or Track B. You will compare an untuned **base
model**, the model before task-specific training, with an extractor trained on
examples. Supervised fine-tuning (SFT) learns from inputs and desired answers
([Microsoft Foundry SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

Use [the notebook](../../labs/lab01/lab01_extraction.ipynb). It starts in review
mode and makes no cloud calls. It reads the frozen data and any saved evidence.
Absent runs are reported as **INCOMPLETE**, never as an improvement. Builders
use their configured environment and the facilitator's ready deployments.

## Learn

| Track | Pack | Documents | Evidence folder |
|---|---|---|---|
| A: payments and capital markets | `a-extract` | Dispute bundles, settlement messages and custodian emails, card descriptors | `evidence/lab01/trackA/` |
| B: banking and insurance | `b-extract` | Complaints, first notices of loss, commercial submissions, KYC and loan pages | `evidence/lab01/trackB/` |

Both packs contain 900 training examples, 100 validation examples, 300 frozen
test examples and 20 realistic stand-ins. The stand-ins were written by an AI
agent and are **not human gold**. Synthetic train and test items share templates.
Always show the realistic result beside the synthetic result
([Track A provenance](../../data/packs/a-extract/README.md),
[Track B provenance](../../data/packs/b-extract/README.md)).

**Serving qualification.** The recorded route in our test subscription for untuned `gpt-oss-20b` is
Managed Compute. The tuned model uses Global Standard serverless serving.
The service exposes different version systems, and equality of the underlying
weights, runtime and quantization is **UNVERIFIED**. A paired interval measures
the observed route-to-route difference; it does not isolate training alone
([route checks](../../evidence/CHECKS.md),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).

### How this extraction workflow works

Financial operations teams need checked facts before routing a dispute or
investigating a settlement exception. The model proposes fields; a schema
checks their shape and a person handles uncertainty. `UNKNOWN` preserves
missing information instead of inventing it. The
[data contract](../../data/packs/a-extract/README.md) defines the fields.

```mermaid
flowchart LR
  D[Financial documents] --> M[Base or tuned extractor]
  M --> V[JSON and schema checks]
  V --> H[Human review]
  V --> E[Paired evidence on the same documents]
```

Keep document retrieval, deterministic checks and financial decisions
outside the tuned extractor. Prompting remains a valid choice when the
measured gain does not justify training. This lab measures field F1,
record exact match, invalid output and invented fields; a training-loss
curve alone is insufficient. A gain needs a paired 95% interval above
zero, with realistic results beside synthetic scores.
[Scoring implementation](../../labs/lab01/evaluate.py),
evidence standard (internal build note omitted).

### Round 2 results

Track A's selected one-epoch extractor uses medium reasoning. It is
**exploratory: failed pre-registered validation invalid-output gate (3/200)**.
On the 100 sealed-v2 items, field F1 is 0.9389 for the current base and
0.9479 for round 2. The paired difference is +0.0090 [-0.0145, +0.0294],
so there is **no significant difference**. Four tuned outputs were invalid,
and none was empty. Zero empty answers did not fix output reliability.
[Final scorecard and strict sensitivity](../../evidence/round2/scorecard.md).

On the 20 realistic items, field F1 is 0.9169 to 0.9626, a difference of
+0.0457 [+0.0026, +0.0950]. Both models returned valid nonempty answers.
This favorable served comparison does not isolate a tuning effect. The
strict field-F1 sensitivity gives invalid records zero credit and agrees
with the primary results. Track B extraction was not retrained in this
scoped measurement. [Paired reports](../../evidence/round2/scorecard.md#source-components).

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

The round-3 design adds multi-document packets, nested rows, source references
and conflicting or superseded documents where the task needs them. Short
card descriptors stay short. These changes make extraction depend on finding
and reconciling facts across documents. They do not prove better performance
(packet specification (internal build note omitted),
[measured complexity](../../evidence/round3/complexity.md)).

| Round | Extraction evidence to read | Limit |
|---|---|---|
| 1 | [Track A](../../evidence/lab01/trackA/scorecard.md) and [Track B](../../evidence/lab01/trackB/scorecard.md), synthetic and realistic results | Keep the original serving qualification and small realistic-set limits |
| 2 | [Scoped scorecard](../../evidence/round2/scorecard.md), A-extract | Exploratory model failed its validation invalid-output gate; B-extract was outside the measured scope |
| 3 | [Final round-3 report](../../evidence/round3/RESULTS-R3.md), both extraction packs | A-extract `fallback_required`, B-extract grid incomplete; no selected model or held-out paired interval |

Allow five minutes to read the final report offline. This reading step buys
no inference and creates no resource. Validation scores cannot substitute
for a held-out result or establish a straight-through gain.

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

What the build recorded for extraction:

| Track | R0 baseline on synthetic development | Decision |
|---|---|---|
| Track A | Structured field F1 0.908 on 300 cases, 600 observations | Stopped at G1: the base already scores 90% or more, so no training was spent ([slot 2 gates](../../evidence/v2/hc4/slots/slot-2/gates.md)) |
| Track B | Structured field F1 0.927 on 300 cases, 600 observations | Stopped at G1 for the same reason ([slot 3 gates](../../evidence/v2/hc4/slots/slot-3/gates.md)) |

These are synthetic development scores. The realistic final set was not run, so
they say the base leaves little headroom on this synthetic data, not that it is
ready for real documents. Stopping at G1 is the machine doing its job: it
refuses to pay for training when there is no gap to close ([M1, when to train
and when to
stop](../concepts/m1-hill-climbing-machine.md#7-when-to-train-and-when-to-stop)).

**What this means for you.** The build trained no gpt-oss-120b adapter for this
lab, so it claims no gain from this climb, and the working Do path below is
still the gpt-oss-20b lane. The records still show the method at work: it
measured the base with an interval and refused to spend on training where G1
found no headroom. For a same-serving before-and-after that ran end to end, with
paired intervals and gates, see
[MC-2](../managed-compute/mc-02-lora-multi-lora.md). The hub's hill-climb board
shows every rung's status with its evidence.

## Do

### 1. Open the notebook and select your track

**Do this.** Complete [Module 0](../../setup/README.md). From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r setup/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e harness --no-deps
.\.venv\Scripts\python.exe -m jupyterlab labs/lab01/lab01_extraction.ipynb
```

Use this environment's kernel. Set `TRACK = "A"` or `TRACK = "B"`. Before any
live step, replace `TEAM = "choose-your-team"` with a unique team identifier.
Keep it for the whole experiment: it names the saved runs and submission journal.
The notebook refuses live mode with the placeholder. Leave
`RUN_LIVE = False` while reviewing the saved exercise. Builders use the private
`.env` from Module 0 and set their deployment configuration in the notebook.
Keep `EVAL_CONCURRENCY = 1` initially. This controls simultaneous requests,
not model settings. The notebook accepts integers from 1 to 32; raise it only
after checking the deployment's available request capacity
([quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota),
recovery observed in the build environment (internal build note omitted)).
Record planned paid operations in [SPEND.md](../../evidence/SPEND.md) and follow
the workshop spend limits (internal build note omitted).

Plan these amounts **per team, per pack** before enabling a paid step. They are
conservative allowances for this exercise, not price quotes or invoice totals
([11 December build allowances](../../evidence/SPEND.md),
[dated rate card](../../evidence/lab00/prices.json)).

| Step | USD planning allowance | Allocation |
|---|---:|---|
| New full-list SFT job | 40.00 | One epoch on this pack; the notebook pins `n_epochs=1`. |
| Tuned evaluation | 2.50 | Per pack, including the coding sweep in Lab 2; token-cost guard. |
| Saved OSS120B and frontier evidence | 0 additional inference | Reading local saved runs makes no new inference calls. |
| Optional OSS120B rerun | 2.50 | Per pack; facilitator rerun with a price card and guard. |
| Optional frontier rerun | 25.00 | Per pack; facilitator rerun with a price card and guard. |
| Shared Managed Compute base | 7.90 per shared two-hour window for one GPU | The dated one-A100 estimate is USD 3.95/hour. Allocate its actual lifetime across teams and packs once; no separate token charge. |
| Shared tuned hosting | 7.20 per deployment per 24 hours | Allocate the dated USD 0.30/hour estimate across teams using that deployment. |

Hosting figures use the dated
[Managed Compute research](../../evidence/lab00/research.md) and
[rate card](../../evidence/lab00/prices.json); reconcile the actual allocation and
billing. With saved comparators, one team's allowance for a new job and tuned
evaluation is USD **42.50 per lab**, or **85.00 for both labs**, plus its share of
any additional hosting. Do not count an already reserved shared hosting window
twice. Recheck the allocation if the deployed GPU count differs.

Before each submission, reconcile the current ledger's paid estimates and
remaining allowances, then add the proposed team operation. This repository's
soft cap is USD 1,500; obtain the required approval before exceeding it or before
any single operation above USD 300 (raised on 11 December 2026, plan, section 9 (internal build note omitted)). Historical planning snapshots are not current
headroom. Each delivery must reserve team operations within its own budget;
the notebook's per-run guard does not account for other teams
([current ledger](../../evidence/SPEND.md),
budget rule (internal build note omitted)).

**You should see.** Your selected pack, its split sizes and whether each saved
run is available. No endpoint, tenant, subscription or account value is printed.

**What just happened.** You selected one extractor for all subtasks in your track.
The notebook will keep that track's prompt, schema and test data fixed.

**If it goes wrong.** Select the `.venv` kernel and restart it. Run cells from the
top after changing tracks. A missing saved result means the comparison has not
been supplied, not that its score is zero.

### 2. Read five examples and the extraction contract

**Do this.** Run the data cells. Inspect the five displayed training documents,
their desired JSON, and the relevant files in `data/prompts/` and `data/schemas/`.
Read one realistic document too. A **schema** specifies the permitted fields,
types and formats. Find an `UNKNOWN` field and check why the source lacks it.
Inspect quoted evidence or page references where that subtask's schema requires
them. Track A's descriptor schema does not have the same fields as its dispute
schema; do not add a common wrapper to either prompt
([Track A contract](../../data/packs/a-extract/README.md),
[Track B contract](../../data/packs/b-extract/README.md)).

Track B's FNOL schema has `page_ref`; complaint issues have evidence quotes.
The commercial-submission schema has no page-reference field. This frozen
experiment therefore does not meet the full submission page-reference goal.
Supplementary literal spans in the workflow lab do not establish tuned page
grounding. That goal needs a new versioned data, schema and training experiment
([grounding limitation](../../evidence/CHECKS.md#t9-track-b-grounding-and-clock-limits)).

Validate without making cloud calls:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-extract
```

For Track B, use `--pack b-extract`.

**You should see.** Valid JSON, each subtask's schema and file hashes matching its
manifest. A SHA-256 hash identifies a file's bytes. The assistant message is the
gold answer; the evaluation runner sends only the system and user messages.

**What just happened.** Training examples teach the mapping. Validation examples
are held aside while training and selecting the acceptance rule. The **frozen
test set** is reserved for the final comparison. Labels here come from code,
not from a proprietary model (data plan (internal build note omitted)).

**If it goes wrong.** Resolve the validation error before upload. Do not edit
frozen test labels after looking at model answers. A schema-valid record can
still have a wrong amount, date or quote; schema validation is only one check.

### 3. Measure the baseline ladder

**Do this.** Read the saved baseline and comparator cells. For a new live run,
the facilitator must first provide a ready Managed Compute base, a deployment
receipt and a bounded cleanup job. See the
[facilitator recipe](../facilitator/lab01-lab02.md).
Set the notebook's `MODELS` entries from the current receipts, then enable
`RUN_LIVE`. Live runs use team-suffixed `RUN_KEYS`; review mode reads the supplied
build runs. Evaluate `base` on `val`, `test` and `realistic`. By default the
notebook reuses the facilitator's complete frozen `oss120b` and `frontier` runs.
Leave `RERUN_COMPARATORS = False`. A facilitator can enable a separately budgeted
rerun with the same team identifier. The notebook prints the exact command before
executing it.
The equivalent base command, with values from your receipt, is:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.evaluate run --pack a-extract --key base --deployment '<base-deployment>' --model-id gpt-oss-20b --model-version '<asset-version>' --serving managed --deployment-receipt '<current-base-receipt>' --splits val,test,realistic --concurrency 1
```

Set `<current-base-receipt>` to the local lifecycle JSON path supplied by the
facilitator for this ready deployment. It must match the deployment name and
creation; a receipt from a deleted build deployment cannot authorize live calls.
Use `b-extract` for Track B. Comparator calls use `--serving serverless` and their
actual model metadata. **Do not run this placeholder command unchanged.** Do not
use `--limit` for a final pack; a small smoke test is separate evidence.

For priced evidence, set each model entry's `price_file`, `price_key`,
`hosting_hours` and `amortization_items` from the dated rate card and your stated
hosting allocation. Managed Compute uses zero token charges plus its GPU rate;
do not select the serverless `base` price entry. Unknown prices remain unavailable.
Shared hosting hours must be allocated once across the evaluated packs
([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**You should see.** Complete saved runs with the same case IDs and frozen
contracts. The comparator is a larger prompted model, not the same-model
baseline. Raw invalid or empty answers remain in the denominator.

**What just happened.** You established the untuned result before training.
`gpt-oss-120b` and the configured frontier model help judge whether a larger
prompted model already solves the task. Their outputs are evaluation evidence
only (workshop model rule (internal build note omitted)).
For standard forms, Microsoft Document Intelligence is an optional extra rung.
It was **not run** for these evidence packs, so no Document Intelligence score
or cost comparison is implied
([model overview](https://learn.microsoft.com/azure/ai-services/document-intelligence/model-overview)).

**If it goes wrong.** Check deployment readiness and current quota with the
facilitator. If a request, prompt hash or deployment generation differs from a
cached request, use a new run key and rerun the complete comparison. Never relabel
old outputs as answers from a new model.
If HTTP 429 retries are exhausted, lower `EVAL_CONCURRENCY` (or CLI
`--concurrency`) and resume the same run key and cache after the service's
retry interval. Keep the prompt, model, options and frozen data unchanged.
Unresolved attempt reservations remain in the budget; do not erase the ledger
to make room for retries. Follow any retry interval reported by the error; the
The build environment exhausted retries with eight workers even after a capacity increase
([retry implementation](../../labs/lab01/evaluate.py),
recorded recovery (internal build note omitted),
[quota guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)).

### 4. Submit your own SFT job

**Do this.** After the baseline completes, keep the same `TEAM` value and run the
notebook's submission cell with `SUBMIT_OWN_JOB = True` and `RUN_LIVE = True`. Rerun
the setup cell after changing the switches, keeping the same team identifier. This uploads only
`train.jsonl` and `val.jsonl`. It stores your receipt in a team-specific local
journal. The cell creates `hyperparameters.json` with `{"n_epochs": 1}`. For
command-line use, create that UTF-8 JSON file at the journal path first. The
equivalent Track A command is:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft sft submit --training-file data/packs/a-extract/train.jsonl --validation-file data/packs/a-extract/val.jsonl --model gpt-oss-20b --training-type global --suffix fsi-lab01-a-extract-team01 --owner-task LAB01-TEAM01 --journal-dir outputs/submissions/lab01-a-extract-team01 --hyperparameters outputs/submissions/lab01-a-extract-team01/hyperparameters.json --execute --approve-billable
```

Replace every `team01` with your existing team identifier and every `a-extract`
with `b-extract` for Track B. This command pins one epoch. The service chooses
other unset hyperparameters; read the returned values. The facilitator's recorded job may specify its own values,
which stay in the evidence manifest. An **epoch** is a pass through the training
data. A **learning-rate multiplier** scales the training update size
([SFT settings](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).
Global training may process data outside the resource's region; use only the
workshop's synthetic records
([training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)).

**You should see.** File IDs and a training job ID, with the actual model version
and chosen hyperparameters. An accepted job may still be queued or validating.

**What just happened.** You taught one extractor the full mix of track documents.
You did not upload the test set or realistic stand-ins. Your receipt is separate
from the facilitator's pre-training receipt.

**If it goes wrong.** Read the submission journal before retrying. A pending
request can have an unknown outcome; reconcile it before changing the journal
path. Follow the [harness recovery instructions](../../harness/README.md#recovery-and-cleanup).

### 5. Read status and training telemetry

**Do this.** Check your saved job once. Continue with the facilitator's completed
model while yours runs; this lab does not wait for training.

```powershell
.\.venv\Scripts\python.exe -m fsi_ft sft status '<your-job-id>'
.\.venv\Scripts\python.exe -m fsi_ft sft events '<your-job-id>'
.\.venv\Scripts\python.exe -m fsi_ft sft checkpoints '<your-job-id>'
```

Read the saved training receipt and `training.png` when they exist. **Training
loss** measures fit to the training examples. **Validation loss** measures fit
to held-aside examples ([monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).

**You should see.** A real job state and the available events or loss points.
Missing telemetry is labelled unavailable. A failed job is not a tuned model.

**What just happened.** You inspected supporting telemetry. Lower loss does not
prove better extraction on the frozen test
([pinned evaluation contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/00-foundations/01-evaluation-contract)).

**If it goes wrong.** Keep the actual error and job ID. Use a background job that survives closing
the notebook for a long monitor. If the service exposes no checkpoints, record that fact and
evaluate the successful returned final artifact; do not invent a checkpoint
selection exercise.

### 6. Score the tuned extractor and build the evidence pack

**Do this.** Fill the notebook's `tuned` model entry from a successful job and
deployment receipt. Set `base_model_id` to `gpt-oss-20b` and `base_model_version`
to the training base version returned by that job. These identify its lineage,
separately from the served artifact's `model_version`. Run it on the same three splits, with the same prompt and
inference options. Then run the evidence cell. For live mode, set
`TRAINING_RECEIPT` to the matching saved training summary; never attach another
artifact's receipt. In review mode, it writes a copy
under `outputs/lab01/review-<pack>/`. The notebook then displays the committed source
scorecard and [accounting note](../../evidence/lab01/runtime-accounting-notes.md).
The generated copy reproduces core metrics; the source report preserves the
supplemental methods and error disclosures. For a facilitator build:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.evaluate render --pack a-extract --training-receipt evidence/lab01/trackA/training-summary.json
```

Track B uses `b-extract` and `trackB`. Open `scorecard.html`, `examples.md`,
`cost_latency.md`, the manifest and the charts. Inspect field-level F1, per-field
exact match, JSON/schema validity, invented-field rate and the correctness of
`UNKNOWN`. Read the evaluator's definitions beside the table
([evaluation implementation](../../labs/lab01/evaluate.py)).

**You should see.** Synthetic and realistic results together, model and data
identifiers, a paired 95% interval, error examples, and cost/latency observations.
When usage is complete, **USD per 1,000 documents** includes token charges and
the stated hosting allocation; it is not measured steady-state throughput.
Read the request-failure table too. A saved service error with no assistant
answer remains an invalid answer in the quality and paired denominators. It is
not replaced with a successful retry. Missing usage is unavailable, not free;
the ledger keeps its reservation. p50/p95 latency uses known observations only.
The build discloses reconstructed error records separately from original
captures ([serving-error evidence](../../evidence/CHECKS.md#t6-tuned-serving-parser-check-11-december-2026)).
The **invented-field rate** counts non-`UNKNOWN` assertions where the gold has no
supported value, including extra keys or a value supplied when the gold says
`UNKNOWN`, divided by all non-`UNKNOWN` assertions. A wrong replacement for a
known value is a field error; read both metrics together.

**What just happened.** A **paired difference** subtracts the base score from the
tuned score on the same items. A **confidence interval** expresses uncertainty
under resampling of those pairs. An accuracy or F1 interval wholly above zero
supports an observed improvement; one wholly below zero is a regression. If it
includes zero, report **no significant difference**. Keep the serving and weight
qualification beside the interval
(evidence standard (internal build note omitted)).

**If it goes wrong.** Stop on incompatible data, prompts or inference options.
Keep missing telemetry and prices visibly unavailable. If fewer than five wins
exist, say so; never manufacture favorable examples to fill a template.

### 7. Make the operations decision, clean up and self-check

**Do this.** Read the validation-selected acceptance rule and its held-out
precision and coverage. **Precision** is the share of accepted records that are
correct. **Coverage** is the share of all records accepted. A validation result
does not guarantee the same precision on new documents. If no rule meets the
target, zero auto-acceptance is a valid result. Record assumed review minutes per
document separately from measured model latency. Multiply accepted correct
volume by that assumption, then account for correction and review work
(operations requirement (internal build note omitted)).

Write one sentence choosing to keep prompting, investigate tuning, or investigate
a regression. Cite both test sets, the interval and the cost. Keep the shared
tuned extractor for your track's workflow labs. Its owner and delete-by date
belong in [RESOURCES.md](../../evidence/RESOURCES.md). For an unused serverless
deployment that you own, preview cleanup:

```powershell
.\.venv\Scripts\python.exe -m fsi_ft cleanup --name '<your-unused-deployment>'
```

Add `--execute` only for that unused resource. The facilitator's Managed Compute
baseline uses its own bounded lifecycle helper, not serverless cleanup. To stop
your unwanted training job, run `fsi_ft sft cancel <job-id>` and confirm its
terminal state ([cleanup contract](../HARNESS_API.md#resource-cleanup)).

**You should see.** A qualified decision, explicit human-review assumptions and
a named owner for every retained model.

**What just happened.** You separated extraction quality from the business
decision. These lab models propose records; deterministic checks and people
handle the workflow outcomes (workshop scope (internal build note omitted)).

**If it goes wrong.** Do not report an MVP saving from synthetic accuracy alone.
Keep resources in the ledger until deletion is confirmed. Never remove a model
that the next workflow lab still needs.

Self-check:

1. Why can a valid JSON record still be unsafe to accept automatically?
2. What must remain identical between base and tuned runs, and which serving
   differences still limit the interpretation?
3. Why must a realistic-set result and a measured precision accompany a claimed saving?

### 8. Rebuild and read the round-2 scorecard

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

### 9. Read the round-3 outcome

**Do this.** Open the [final round-3 results](../../evidence/round3/RESULTS-R3.md)
and read the A-extract and B-extract outcomes beside the round-1 and round-2
evidence. From the repository root:

```powershell
Get-Content evidence/round3/RESULTS-R3.md
```

**You should see.** Training and validation outcomes, their limits, and
uncompleted comparisons labelled **not completed (time-boxed)**.

**What just happened.** You read the saved outcome without calling a model
or changing selection. Earlier measured results remain separate from the
round-3 validation evidence.

**If it goes wrong.** Use the repository copy that includes the final report.
Do not substitute a training success or a partial validation score for the
missing held-out comparison.

## Sources

- [Round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md), packet specification (internal build note omitted) and [measured complexity](../../evidence/round3/complexity.md).

- [Final round-2 scorecard](../../evidence/round2/scorecard.md), [scoped measurement guide](../../labs/round2/README.md) and [report renderer](../../labs/round2/scoped_report.py).

- Round-2 experiment and measured validation evidence (internal build note omitted).
- [Frozen round-2 recipe](../../evidence/round2/recipe.json).
- [Quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)
- [Document Intelligence model overview](https://learn.microsoft.com/azure/ai-services/document-intelligence/model-overview)
- [Microsoft Foundry SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Training types](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types)
- [Model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Deploy tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Pinned evaluation contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/00-foundations/01-evaluation-contract)
- [Track A data](../../data/packs/a-extract/README.md) and [Track B data](../../data/packs/b-extract/README.md)
- [Route evidence](../../evidence/CHECKS.md)
- Workshop evidence standard (internal build note omitted)
- [Runtime accounting notes](../../evidence/lab01/runtime-accounting-notes.md)
