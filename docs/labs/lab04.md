# Lab 4: MAI fine-tuning for finance code repair

Allow 60 minutes. Both tracks use this lab. You will inspect a repair task,
read a bounded training experiment, and distinguish training feedback from
performance on untouched tasks. **Reinforcement fine-tuning (RFT)** generates candidate answers
and learns from a **grader**, a function or model that assigns a numerical
**reward**. Microsoft Foundry documents MAI-Code-1.1-Flash as a preview model
with RFT on Global or Developer training, and Global Standard serverless
serving ([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).

**Build status:** neither tested base serving route was admitted. Global Standard
returned `SpecialFeatureOrQuotaIdRequired`; Developer Tier returned
`InvalidResourceProperties` because that SKU is unsupported for this model
([Global response](../../evidence/lab04/base-arm-error.json),
[Developer response](../../evidence/lab04/base-developer-arm-error.json)).
**V3 succeeded:** a Developer RFT job with the Python grader, ten training rows
and ten validation rows was accepted, then cancelled on the first request. That
response reported a one-second creation-to-finish interval. The accepted training API value is
`trainingType: "developerTier"`. Earlier payload errors came from the incorrect
`Developer` value; they are not evidence of Python-grader incompatibility
([accepted job and cancellation](../../evidence/lab04/v3-developer-tier-wire.json),
[request](../../evidence/lab04/v3-developer-tier-wire-request.json)).
T75 initially authorized one Developer run with the current grader, 40 training
tasks and all 10 validation tasks, even though the base cannot be deployed.
This replaces the earlier requirement to wait for a deployed base
(T75 plan (internal build note omitted)). The 20 frozen test tasks remain reserved
for deployed-model scoring. Read the
[current evidence status](../../evidence/lab04/README.md) and
[compatibility checks](../../evidence/CHECKS.md) before enabling cloud steps.
If a required result is absent, report it as unavailable. Do not replace the
base model with a frontier model and call the comparison a fine-tuning gain.
The first attempt's receipts live in `evidence/lab04/t75/`. Prepared commands
and authorization do not establish job acceptance, completion or serving access.
The service accepted job `ftjob-01027c3d0dd14a3eadbc219497c7cf3a` at
19:12:37 UTC on 11 December 2026, initially queued. The returned evaluation
interval is 1. That receipt records admission; the terminal outcome is below
([T75 submission](../../evidence/lab04/t75/training-submit.json)).

**First attempt:** the terminal failure event occurred at 19:43:09 UTC on
11 December 2026. The final status reports `finished_at` 19:46:50 UTC, including
postprocessing after that event. The service required an explicit Python-grader
`pass_threshold`. It returned no rewards or model and reported **0.000 training
hours billed**. No deployment or scoring followed; both uploaded inputs are
deleted. This failed attempt provides no quality or completion-cost result
([terminal events](../../evidence/lab04/t75/training-events.json),
[final status](../../evidence/lab04/t75/training-status.json),
[cleanup](../../evidence/lab04/t75/artifact-cleanup.json)).

**Authorized correction:** Q34 authorizes exactly one retry, `t75-retry1`, adding
Python-grader metadata `pass_threshold: 0.5`. The grader's executable code,
rewards, frozen data, hyperparameters and time bounds remain unchanged. Fresh
upload IDs and a new suffix keep the attempts separate
([authorization](../../evidence/lab04/t75-retry1/retry-authorization.json),
[exact payload difference](../../evidence/lab04/t75-retry1/retry-payload-diff.json)).
The corrected retry succeeded at 21:54:37 UTC on 11 December 2026 and returned
21,308 trained tokens. The service reports 1.250 billed training hours, giving
a USD 50.00 estimate at the dated Developer rate; the invoice remains
unverified ([status](../../evidence/lab04/t75-retry1/training-status.json),
[accounting](../../evidence/lab04/t75-retry1/accounting-summary.json)).
Its step-0 validation reward was 0.8961. The final step-5 reward was 0.7986,
so the observed reward fell. These aggregate means on ten validation tasks
support no paired significance test and establish no quality gain
([telemetry](../../evidence/lab04/t75-retry1/telemetry.json)).
The separate deployed test result: the tuned deployment passed 20 of 20 frozen
tasks (Wilson 95% interval 83.9% to 100.0%), and the frontier reference also
passed 20 of 20. Both passed all 10 ordinary and all 10 realistic-style tasks.
With both models at 100%, these tasks leave no room to show a difference. There
is no base score, and the frontier is a different model, so this shows no
fine-tuning gain ([current report](../../evidence/lab04/scorecard.md)).
Keep the first failure beside the corrected result.
No further training submission is authorized by
[Q34](../../evidence/lab04/t75-retry1/retry-authorization.json).

Keep three evidence sources separate:

| Source | Meaning |
|---|---|
| First and final service validation rewards on 10 tasks | Training feedback. Record their steps and whether a step-0 reward exists. A post-update evaluation is not an untuned score. |
| Tuned deployment on 20 frozen tasks | The after pass@1 result, only if serving and evaluation succeed. |
| Frontier deployment on the same 20 tasks | A reference comparator. It is not the untuned MAI baseline. |

Validation reward is the mean grader reward on 10 tasks, including the edit
penalty. It is not pass@1. If only aggregate means exist, no paired validation
significance test is possible. Validation was available during training. Its reward cannot replace a deployed
base score or an untouched test result
([RFT monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning),
T75 evidence contract (internal build note omitted)).

Use [the Lab 4 notebook](../../labs/lab04/lab04_mai_code_repair.ipynb).
Review mode reads the prepared data and saved evidence. Builder mode performs
the same workflow in an environment where the required operations are admitted.
Training is prepared before the workshop; the 60-minute slot is for learning
the steps and reading evidence, not waiting for a job to finish
(workshop plan (internal build note omitted)).

## Learn

### Why this matters in financial services

Finance teams maintain many small calculation functions: interest, fees,
day counts. A repair that compiles but changes the result is worse than no
repair. RFT with an executable grader rewards only repairs that pass hidden
tests. This lab shows how to run such an experiment within a fixed bound and
how to report it honestly when the base model cannot be served.

### How the experiment works

```mermaid
flowchart LR
  D[mai-code-repair pack<br/>40 train, 10 val, 20 frozen] --> G[Calibrate grader<br/>grader.py]
  G --> J[Bounded Developer RFT job<br/>run_t75.py]
  J --> V[Validation reward<br/>training feedback only]
  J --> T[Tuned deployment<br/>Global Standard]
  T --> S[Score 20 frozen tasks<br/>pass@1 and Wilson interval]
  F[Frontier reference] --> S
  B[Untuned base deployment] -.->|not admitted| S
  S --> R[Report<br/>report_t75.py]
```

The grader is `grade()` and `evaluate()` in
[labs/lab04/grader.py](../../labs/lab04/grader.py). The bounded run is
`submit()` and `guard_once()` in
[labs/lab04/run_t75.py](../../labs/lab04/run_t75.py). The report is `build()`
in [labs/lab04/report_t75.py](../../labs/lab04/report_t75.py).

### Design choices and trade-offs

- **A Python grader that runs hidden tests.** Rejected: the `score_model`
  fallback, because it is a code-review score and does not execute the hidden
  tests. It is kept only for a model that rejects the Python grader.
- **Developer training tier.** Rejected: Global training, because its dated
  rate is USD 80 per job-hour against USD 40 for Developer. The trade-off is
  that Developer jobs can be pre-empted and have no SLA.
- **A wall-clock bound with an independent cancellation check.** Rejected:
  waiting for the job to finish, because queue time also consumes the window
  and paid work must stop at a known limit.
- **The frontier model is a reference only.** Rejected: using it as the base,
  because a different model cannot show a fine-tuning gain.
- **Validation reward is reported apart from pass@1.** Rejected: treating the
  first post-update validation reward as an untuned score, because training
  had already updated the model.
- **Candidate code runs in the constrained evaluator.** Rejected: running
  returned code in a signed-in shell, because model output is untrusted.

### What good looks like and how it is measured

Good means a tuned pass@1 on the 20 frozen tasks that beats a deployed base
pass@1, with each model's Wilson 95% interval reported and the ordinary and
realistic cohorts shown apart. In this build there is no base score, and both
the tuned model and the frontier reference passed 20 of 20, so the lab shows
no fine-tuning gain.

### Time and cost

Allow 60 minutes. Review mode reads saved evidence at no cost. The corrected
retry reported 1.250 billed training hours, a USD 50.00 estimate at the dated
Developer rate; the invoice is unverified
([accounting](../../evidence/lab04/t75-retry1/accounting-summary.json)).
Sources are listed at the end of the page.

## Do

Each step names the notebook section, file or function it runs. Use the
[Lab 4 notebook](../../labs/lab04/lab04_mai_code_repair.ipynb) throughout.

### 1. Open the notebook and read the evidence status

**Do this.** Complete [Module 0](../../setup/README.md). From the repository root,
open the notebook with the repository's Python environment:

```powershell
.\.venv\Scripts\python.exe -m jupyterlab labs/lab04/lab04_mai_code_repair.ipynb
```

Select the `.venv` kernel and run section **1. Setup and evidence status**. Start in
review mode. Read the [spend ledger](../../evidence/SPEND.md) and
[resource ledger](../../evidence/RESOURCES.md) before any live operation.

**You should see.** The notebook finds the repository and distinguishes saved
evidence from pending or blocked cloud work. An absent result is labelled as
unavailable rather than assigned a score of zero.

**What just happened.** You selected the lab's code and evidence without creating
a training job. Connection settings remain in your local `.env`; they are not
part of the evidence you share ([setup contract](../../setup/README.md)).

**If it goes wrong.** Check the kernel and working directory. For authentication
or access errors, follow Module 0 and retain the sanitized error. Do not rerun a
submission after an unknown outcome until its saved job ID has been reconciled
([submission contract](../HARNESS_API.md)).

### 2. Inspect the frozen tasks and the grader

**Do this.** Run section **2. Frozen data and grader calibration**. It reads
the pack built by `build()` in
[labs/lab04/prepare_data.py](../../labs/lab04/prepare_data.py) and calls
`evaluate()` in [labs/lab04/grader.py](../../labs/lab04/grader.py), which the
training grader's `grade()` wraps. The same local
check runs from `main()` in
[labs/lab04/validate_local.py](../../labs/lab04/validate_local.py). Read the
[data manifest and README](../../data/packs/mai-code-repair/), then inspect a
training task's instructions, buggy function, reference repair and hidden tests.
The pack contains 40 training, 10 validation and 20 untouched evaluation tasks.
The 20 evaluation tasks contain 10 ordinary test tasks and 10 extra realistic
tasks. They are original workshop examples, not human gold or a compliance
certification. Use the manifest as the count and hash record.
Split revision `1.1.0` completed a code and contract audit before any model
quality evaluation. It moved 15 memberships so eight close algorithm families
stay within one split. No algorithms equivalent after renaming variables, and
no identical complete hidden-test suites, cross the final splits. All 70
functions, tests and prompts were preserved in that revision. Current revision
`1.2.0` then clarifies the system prompt's supported Python subset and work
budgets. It preserves functions, tests, memberships and cohort labels, but changes
the prompt and JSONL hashes
([split audit](../../data/packs/mai-code-repair/split-audit.json)).
Some held-out tasks still combine arithmetic or calendar primitives seen in
training. The audit does not prove semantic independence or performance on
unseen financial domains ([data limits](../../data/packs/mai-code-repair/README.md)).

Keep `hidden_tests` and `reference_code` outside the `messages` sent to the coding
model. Run known-correct, unchanged-buggy, empty and malformed candidates through
the grader. Inspect both test results and the edit penalty.

**You should see.** Correct reference functions satisfy their tests. Every seeded
bug fails at least one test. An invalid candidate cannot earn a passing result.
The grader applies a small penalty for unnecessary edits, while the final
**pass@1** score records whether the first candidate passes all hidden tests.
The [grader source](../../labs/lab04/grader.py) defines the exact contract.
The local [validation receipt](../../data/packs/mai-code-repair/validation.json)
records 70 passing reference functions and 70 detected seeded bugs. It measures
the fixtures, not a model. The evaluator interprets a bounded Python subset;
unsupported syntax and work-limit rejections count as unsuccessful repairs but
are reported separately. Such a rejection does not prove the finance algorithm
is wrong ([data limitations](../../data/packs/mai-code-repair/README.md)).

**What just happened.** You checked the measurement before measuring a model.
A **frozen test set** is a set you stop changing before comparing models. A
**validation set** is used during training or model selection; it is not an
untouched test. The public RFT guide recommends testing correct, incorrect and
malformed responses before training
([grader calibration](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#configure-and-test-the-grader)).

**If it goes wrong.** Stop if a reference fails, a seeded bug passes every test,
or any test row appears in training. Fix the corpus and freeze new hashes before
running either model. Do not loosen tests after seeing the model's answers.
Candidate execution uses the lab's constrained evaluator; do not paste returned
code into a signed-in shell ([grader source](../../labs/lab04/grader.py)).

### 3. Read the missing-base evidence honestly

**Do this.** Run section **3. Missing deployed base**. Read the historical base-deployment responses and the new
experiment's scorecard. The requested base was `MAI-Code-1.1-Flash`, Microsoft
format, version `2026-09-15`, on `GlobalStandard`
([catalog receipt](../../evidence/lab04/base-catalog.json)). T75 proceeds under
its approved validation-reward evidence contract. A frontier model from `.env`
may be a reference comparator; it never supplies training answers.

**You should see.** No deployed base pass@1 exists in this build. Preserve that
missing result next to the saved admission error
([deployment response](../../evidence/lab04/base-arm-error.json)).

**What just happened.** You identified what this experiment can measure.
A catalog entry by itself does not prove deployment access; the requested feature
must be admitted by the service ([live check](../../evidence/lab04/research.md#live-deployment-check)).

**If it goes wrong.** Keep the exact request and error. Distinguish missing
feature access from quota exhaustion or retirement; do not infer the cause from
the date alone. Do not insert zero for the base, call the first post-update
validation reward an untuned score, or calculate a base/tuned paired interval
from a frontier reference. T75's explicitly approved run does not waive these
reporting limits (T75 plan (internal build note omitted)).

### 4. Read V3 before choosing the training grader

**Do this.** Inspect notebook section **4. Historical V3 compatibility evidence** and its accepted
ten-training-row, ten-validation-row probe. It uses the Python grader and
cancels immediately after acceptance. Read the complete
[admission and cancellation receipt](../../evidence/lab04/v3-developer-tier-wire.json).
The successful request uses `trainingType: "developerTier"`
([request contract](../../evidence/lab04/v3-developer-tier-wire-request.json)).
That admission probe used split revision `1.0.0`. Its saved hashes intentionally
differ from current revision `1.2.0`; it is not a quality evaluation of the final test
set ([split audit](../../data/packs/mai-code-repair/split-audit.json)).

No score-model fallback is needed for this admitted Python grader. On a future
model/version, if the Python grader is rejected for compatibility, use the documented
`score_model` fallback only after a current grader model is accepted and
calibrated. Record its model/version and rubric. The fallback is a code-review
score, not execution of the hidden tests
([reference grader](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/graders)).

**You should see.** Job `ftjob-ace605991ba1400c938da4d39ae48348`, initially
`pending`, then `cancelled`. The first cancellation response's timestamps are
one second apart; the later cleanup read reports three seconds
([cleanup receipt](../../evidence/lab04/inputs-cleanup.json)).
`fine_tuned_model` and `trained_tokens` are null; null is not proof of a zero
charge ([receipt](../../evidence/lab04/v3-developer-tier-wire.json)).
The [historical Python runtime check](../../evidence/lab04/python-runtime-final-grader-check.json)
tested the same earlier source as V3, SHA-256 `618191ca6846...`.
The [current revision 1.2.0 runtime check](../../evidence/lab04/python-runtime-revision-1-2-0-grader-check.json)
validates source `00427e6544f3...` and scores one reference at `1.0` and its bug
at `0.0`, without reported runtime errors. The
[provenance record](../../evidence/lab04/grader-provenance.json) gives full hashes.
Current-source runtime validation and earlier-source job admission are separate.
The T75 receipts establish the new submission's actual outcome. Neither
historical check shows completed training or improved model quality. The
[score-model test](../../evidence/lab04/score-runtime-grader-check.json) validated
its schema but returned HTTP 500 during execution. It is a historical diagnostic,
not the selected training grader or a required fallback.

**What just happened.** You tested a capability before funding a full run.
Python graders run in a constrained runtime without network access; that
general API description does not prove every Python operation works for every
training model. Score-model support also depends on the selected workflow
([RFT grader guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).

**If it goes wrong.** Keep the probe's job ID and confirm cancellation. A stopped
notebook is not a cancelled cloud job. Do not reuse the sample's retired
`o3-mini-2025-01-31` grader. Its retirement date is 19 November 2026; an inference
replacement is not automatically a supported RFT grader
([retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule),
[reference settings](../../evidence/lab04/research.md#pinned-reference-code)).

### 5. Inspect the bounded Developer run

**Do this.** Run section **5. Read the bounded Developer run**. Read [model-config.json](../../labs/lab04/model-config.json) and
T75's preparation, request and status receipts. Confirm Developer training,
grader revision 1.2.0, 40 training rows, all 10 validation rows and unchanged
frozen test hashes. The request starts with evaluation interval 1. A higher
interval requires an explicit service rejection and the recorded minimum.
The run is `submit()` and the cancellation check is `guard_once()` in the
[T75 runner](../../labs/lab04/run_t75.py).

The facilitator operates the one Q34 corrective retry using `--run-key t75-retry1`.
The first failed attempt stays in its original folder
([authorization](../../evidence/lab04/t75-retry1/retry-authorization.json)). Before its paid
POST, a durable watcher and an independent scheduled cancellation check must
be registered and exercised. They begin cancellation at 170 elapsed minutes
against an absolute 180-minute limit. The bound starts at creation, so queue
and preprocessing time also consume it. This conservative wall-clock bound
is not a billed-duration measurement (T75 operating plan (internal build note omitted)).

Inspect the saved job ID, status, events and available checkpoints. An **epoch**
is one pass through the training set. A **learning-rate multiplier** scales
training updates. Use the submitted and returned hyperparameters as evidence;
do not assume controls have the same defaults on every model
([RFT configuration](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning#configure-hyperparameters)).

**You should see.** A job receipt and an explicit state such as queued, running,
succeeded, failed or cancelled. A successful job supplies a tuned artifact ID.
Training or validation reward curves, when supplied, are supporting telemetry.
They do not establish held-out improvement
([RFT monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
Read the [current report](../../evidence/lab04/scorecard.md) for the selected
attempt's actual state and the preserved first failure. Record first and final
validation steps and whether step 0 exists.
Missing telemetry stays unavailable; do not invent an initial reward.

**What just happened.** Developer is a training tier that uses spare capacity.
Jobs can be pre-empted and resumed, have no latency or availability SLA, and do
not guarantee data residency. Paused training time is not billed
([training tiers](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#training-types),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**If it goes wrong.** Resume monitoring the saved job; do not automatically
submit a replacement. Q34 authorizes only `t75-retry1`, not further retries or
a tuning loop ([retry limit](../../evidence/lab04/t75-retry1/retry-authorization.json)). If the
service cannot confirm cancellation at the cap, treat that as unresolved paid
work and continue reconciliation. If training fails or reaches the cap, report
that result. Do not show a planned tuned model as an available deployment.

### 6. Read validation feedback and the deployed after result

**Do this.** Run section **6. Validation telemetry and deployed after scores**.
The scorecard it reads is built by `build()` in
[labs/lab04/report_t75.py](../../labs/lab04/report_t75.py).
Read first versus final service validation reward as one result.
Then inspect the tuned-deployment attempts: Global Standard first, followed
by other tuned SKUs advertised for the exact model/version. Preserve the exact
responses (T75 serving contract (internal build note omitted),
[deployment guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).
If serving works, score the tuned model and the configured frontier on all 20
frozen tasks with the same prompt and inference options. Show the ordinary and
realistic cohorts beside the total. Delete the tuned deployment after scoring.

**You should see.** Clearly labelled service validation rewards and, only when
measured, tuned after pass@1 and frontier-reference pass@1. The pack records
examples, counts, model IDs, hashes, cost and latency. Missing deployed results
remain unavailable. No deployed base/tuned confidence interval exists without
a base score ([evidence pack](../../evidence/lab04/)).

**What just happened.** Each deployed model gets its own **Wilson 95% confidence
interval**, which describes uncertainty in its pass rate on these 20 tasks.
The tuned model and frontier reference are different models. Lab 4 does not
compute a paired interval or significance test between them, and their scores
cannot establish the effect of MAI fine-tuning. Aggregate service validation
rewards also permit no paired significance test. Twenty tasks are a workshop
smoke test, not an MVP acceptance set
(T75 evidence contract (internal build note omitted),
workshop evidence standard (internal build note omitted)).

**If it goes wrong.** Check hashes, prompts, model versions and complete sample
counts before interpreting scores. Do not drop failed answers or select a
better retry for pass@1. Show realistic-set results beside synthetic-set results.
If fewer than five wins exist, report the actual count instead of inventing
examples. Model-grader reward remains separate from executable-test pass@1.

### 7. Price the experiment

**Do this.** Run section **7. Read saved evidence and price the experiment**.
It calls `estimate_cost()` in
[labs/lab04/evidence_pack.py](../../labs/lab04/evidence_pack.py). Then
read the [MAI cost model](lab04-cost-model.md). Use actual reported
billing fields when available, observed durations, token counts and hosting
lifetime. RFT training is priced by job-hour, not trained tokens. Retain any
unknown quantity as **UNVERIFIED**
([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
These dated USD list rates are estimates, not an invoice:

| Component | Rate | Source and scope |
|---|---:|---|
| Developer RFT | USD 40 per job-hour | [Retail API](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27), recorded by T4 on 10 December; this run's refresh returned 429. |
| Global RFT | USD 80 per job-hour | [Same dated Retail API check](../../evidence/lab04/research.md#price-evidence-and-retrieval-limits). Global is not this lab's default. |
| Tuned Global Standard hosting | USD 0.36 per hour | [Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/), East US 2 HTML rate verified 11 December UTC. |
| Tuned input tokens | USD 0.20 per million | [Same Microsoft fine-tuning table](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/). |
| Tuned output tokens | USD 1.20 per million | [Same Microsoft fine-tuning table](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/). |
| Base inference and any score-model grader | UNVERIFIED until applicable meters are confirmed | Separate usage and rates are required; do not assume these costs are zero ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). |

**You should see.** The calculation separates training, grading, base inference,
tuned inference and hosting. Three Developer job-hours at the planning rate are
USD 120 for training alone. T75 also reserves USD 1 for hosting and USD 5 for
evaluation. These are allowances, not charges
(T75 plan (internal build note omitted)). Unknown usage or rates make the total incomplete.
For larger datasets, use the measured workload and uncertainty method in the
[cost guide](lab04-cost-model.md); row count alone is not a quote.

**What just happened.** The complete estimate is training hours × training rate,
plus grading charges, base charges, tuned input/output tokens × their rates,
plus hosting hours × hosting rate. Hosting can continue while the notebook is
closed; deleting the deployment is a separate action
([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

**If it goes wrong.** Recheck meters before spending. Do not treat wall-clock time
as confirmed billed time or mix allowances with completed charges. Record
unknown amounts and keep the project's USD 1,500 total soft cap and USD 300
single-operation approval rule visible (raised on 11 December 2026) (spend rules (internal build note omitted)).

### 8. Clean up and explain the result

**Do this.** Run section **8. Cleanup and self-check**. Reconcile T75's exact job, uploads and deployment names. Confirm
terminal training, archive results and delete the tuned deployment immediately
after scoring. Record the deletion and actual
lifetime in [RESOURCES](../../evidence/RESOURCES.md) and [SPEND](../../evidence/SPEND.md).
Cancel any unfinished lab job using its saved ID. Retain the input hashes and
sanitized receipts needed to explain the experiment.

Once owned jobs are terminal and every submission outcome is reconciled, remove
T75's uploaded training and validation files using the exact recorded IDs.
The historical T5 input-cleanup receipt does not prove T75 cleanup
(T75 resource contract (internal build note omitted)).
Likewise, the first attempt's cleanup does not prove cleanup of `t75-retry1`;
read each attempt's own receipts in the [current report](../../evidence/lab04/scorecard.md).

**You should see.** The ledger distinguishes deleted resources, resources never
created and anything still awaiting cleanup. The shared frontier deployment is
not a Lab 4 resource to remove.
This build's ledger records all 12 uploaded T5 files as deleted and the accepted
probe job as cancelled. The final cleanup receipt confirms the last two file
deletions and rechecks the job's terminal state
([resource ledger](../../evidence/RESOURCES.md),
[final cleanup](../../evidence/lab04/inputs-cleanup.json)).

**What just happened.** You closed the paid experiment while retaining its
evidence. Closing the Python client does not remove a deployment
([reference cleanup guidance](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/POST_TRAINING.md)).

**If it goes wrong.** Keep the deletion error and the exact resource name in the
ledger. Resume cleanup for that resource. Do not delete shared files or models
to clear a generic quota error.

Answer these three self-check questions:

1. Why is the first validation reward not necessarily an untuned base score?
2. What can tuned pass@1 and a frontier reference establish without a MAI base score?
3. Which costs can continue after you close the notebook, and what stops them?

## Switch when MAI-Code-2-Flash access arrives

**Update, 16 December 2026.** The model catalog lists `mai-code-2-flash`
version 2026-11-17 in East US 2 (preview, Global Standard), and a base
deployment answered a test request in the build's subscription, although the
response reported a different model name, whose meaning is UNVERIFIED
([catalog check](../../evidence/v2/hc6/mai-catalog-r1.json),
[access probe](../../evidence/v2/hc6/code2-access-probe.json)). Fine-tuning
it was not tested, so the steps below still apply before any MAI-Code-2-Flash
training run. MAI-3 compares it as the agent's model.

**Do this.** Read the latest result of the six-hour
[read-only access probe](../../labs/lab04/probe_access.py). Only the facilitator
refreshes it, and only in the build repository, because the probe needs the
build team's scheduling tool and environment map. In your own project, check the
model catalog in the portal instead. The build refresh command is:

```powershell
.\.venv\Scripts\python.exe -m labs.lab04.probe_access
```

When the successor appears, change `model_id`, `version` and `technique` in
[model-config.json](../../labs/lab04/model-config.json). Choose `rft` or `sft`
only when the exact catalog entry names that method, or an exact-model
admission receipt establishes it. Remove the MAI1 `technique_evidence` pointer
when switching. That historical receipt cannot prove MAI2 compatibility.
Recheck training tier, prices and deployment SKUs from fresh evidence.

For RFT, prepare the same 40 training and 10 validation tasks with the current
grader and check its compatibility with the new model. For **supervised
fine-tuning (SFT)**, prepare chat examples whose assistant answer is the
original workshop `reference_code`, using train and validation only. The
[preparation code](../../labs/lab04/run_t75.py) derives these labels from
existing code, never from proprietary-model outputs. Keep the 20 frozen test
tasks, evaluation prompts and hidden tests unchanged
([SFT data format](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning),
[data provenance](../../data/packs/mai-code-repair/README.md)).

Preserve T75's immutable run and evidence. Use a fresh run key, for example
`python -m labs.lab04.run_t75 prepare --run-key mai2-first`, after the model
config and the successor plan are reviewed. That selects separate
`outputs/lab04/mai2-first/` and `evidence/lab04/mai2-first/` folders. The successor
also needs its own budget, guards and deployment names. Recheck base serving
and score it before successor training if admitted. T75's missing-base exception
covers only the first attempt and its Q34 corrective retry
([authorization scope](../../evidence/lab04/t75-retry1/retry-authorization.json)). The normal baseline gate and full PLAN section 7
pack apply to successor runs: same-model base and tuned pass@1, identical prompt
and frozen tasks, and a paired 95% confidence interval
(evidence standard (internal build note omitted)).
Recheck tuned serving after training.
Publish successor evidence separately; never relabel MAI1 results as MAI2
results (switch contract (internal build note omitted)).

The harder round-2 pack is reusable in the same way
([round-2 pack](../../data/packs/mai-code-repair-r2/README.md)). Keep its 40
frozen test tasks, prompt and grader unchanged, and give the successor its own
run key and a new pre-registration
([main-run rules as a template](../../evidence/lab04/t79/main1-preregistration.md)).
Measure the successor's Step 0 on the 20 calibration tasks first, with a short
probe that is cancelled after the first evaluation:

```powershell
.\.venv\Scripts\python.exe labs\lab04\r2\run_r2.py prepare --run mai2-probe --validation calibration
.\.venv\Scripts\python.exe labs\lab04\r2\run_r2.py submit --run mai2-probe --model <successor model version>
.\.venv\Scripts\python.exe labs\lab04\r2\run_r2.py watch --run mai2-probe --cancel-after-step0
```

If the successor already solves nearly every calibration task, training has
no room to show a gain, as round 1 showed. Never edit the frozen test tasks to
make room.

**You should see.** The probe distinguishes catalog visibility, advertised
SKUs/quota, MAI feature registrations and an existing successful deployment.
Its Azure requests are GET only. It posts a coordination notice when positive
catalog evidence or a MAI feature registration changes, even if the model is
still absent. A generic feature change does not prove model access. The probe
never deploys, trains or submits an access request.

**What just happened.** You changed the model choice while preserving the
evaluation contract. Generic `fineTune` flags do not identify SFT or RFT.
Unknown technique or deployment admission stays **UNVERIFIED**
([config validation](../../labs/lab04/model_config.py)).

**If it goes wrong.** Do not guess a version, method or grader. Retain the
access receipt and current lab. A monitor notice invites a fresh catalog
review; it does not prove deployment or authorize repeating T75's paid job.

## Round 2 results

> **Round 2 result: no significant difference.** On 40 frozen, harder
> code-repair tasks, the base model passed 17 and the tuned model passed 16.
> The paired 95% interval of the difference is -12.5 to +5.0 percentage
> points, which includes zero. The build's reviewers accepted this result. The round-1
> results above stay unchanged beside it
> ([round-1 report](../../evidence/lab04/scorecard.md),
> [T79 evidence](../../evidence/lab04/t79/README.md#result-on-the-frozen-test-split)).

| Round 2, 40 frozen test tasks | Passed | pass@1 (Wilson 95%) |
|---|---|---|
| Base MAI-Code-1.1-Flash, before training (service Step 0) | 17 | 42.5% (28.5% to 57.8%) |
| Tuned, after one epoch of RFT (service final step) | 16 | 40.0% (26.4% to 55.4%) |
| Frontier reference `gpt-6-astra`, deployed | 33 | 82.5% (68.1% to 91.3%) |

Both MAI rows come from the training service's own evaluation of the same 40
tasks, with the same grader, before and after training. Validation data is
evaluated, not trained on
([RFT guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
The comparison pairs each task's before and after answers. That is the
pre-registered primary result
([run rules](../../evidence/lab04/t79/main1-preregistration.md)).

The tuned model was also deployed and scored, and it passed only 1 of 40. Do
not read that as a regression. In 39 of 40 answers the deployed model used
all 16,000 output tokens on reasoning and returned no answer text. Training
had sampled at reasoning effort `medium`, using about 4,800 reasoning tokens
per answer. The scoring call sent no reasoning effort, so the deployment used
its own default and did not finish reasoning within the limit
([diagnosis](../../evidence/lab04/t79/main2/deployed-diagnosis.json)).

A small diagnosis on 5 calibration tasks, with its rule written down before
the first call, showed how to call this tuned model
([pre-registration](../../evidence/lab04/t79/main2/parity/calibration-preregistration.md),
[receipt](../../evidence/lab04/t79/main2/parity/calibration-diagnosis.json)):

- **Send the system prompt with role `developer`.** The training upload
  turned the system message into a `developer` message, so call the tuned
  model the same way.
- **Set the reasoning effort explicitly.** At effort `medium`, 9 of 10 calls
  ran out of tokens while reasoning. At effort `low`, all 10 answered.
- **Check `finish_reason` before you trust a low score.** `length` with an
  empty answer means the model ran out of tokens while reasoning, not that
  it made a wrong repair.

Five tasks are too few to measure a pass rate, so this is calling guidance,
not a result. On the 40 test tasks, effort `medium` alone still ran out of
tokens on 36 answers (3 of 40 passed). One labelled rescoring with role
`developer` and effort `low` then answered every task and passed 20 of 40
(50.0%, Wilson 95% interval 35.2% to 64.8%)
([scorecard](../../evidence/lab04/t79/main2/parity/scorecard-calibrated.json)).
That is close to the 16 of 40 the training service measured for the same
model. It is not a gain over the base: the setting was chosen after a test
score was seen, and it differs from the service's own settings. The primary
result stays "no significant difference". Why deployed calls at `medium`
reason for longer than the training service's own answers is UNVERIFIED.

Together, the two rounds teach one point. In round 1, the base already solved
the tasks, so RFT had nothing to add and the reward fell. In round 2, the base
had room to improve (42.5%), and one epoch of this recipe still did not
improve it. A gain is the outcome to measure, not a promise. Every run is
reported.

Round 2 uses five small finance codebases (payment
translation, payment validation, interest accrual, reconciliation and
securities settlement). Each task is a release that broke two to four things,
and the incident ticket does not report every defect
([task format](../../labs/lab04/r2/FORMAT.md)). Difficulty is set on a
separate calibration split, never on the test split. The aim is a base model
that solves some tasks but not all, so training has room to help
([T79 evidence](../../evidence/lab04/t79/README.md)). It took four
generator versions to get there: the base model's score on the calibration
tasks went from 0.874 to 0.749, 0.749 and finally 0.549 (11 of 20 tasks),
inside the 0.3 to 0.6 target. The tasks were then frozen, and the first
training run started on 13 December 2026. The run that is evaluated started
on 14 December (see below). It trained for 11.25 billed hours on the Global
tier, about USD 900 at USD 80 per hour
([spend record](../../evidence/SPEND.md)).

Round 2 also shows a planning point. Harder tasks make the model think much
longer: its answers use about 15 times as many reasoning tokens as round 1.
The service's own estimate for one training pass rose from under an hour
in round 1 to about 14 to 19 hours, so the run's cost limit was raised to
26 job-hours, about USD 1,040 at USD 40 per Developer job-hour
([MAI cost model](lab04-cost-model.md),
[Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)). Check the job's estimated finish
before you set a time limit: a job stopped early leaves no model to deploy
([run rules](../../evidence/lab04/t79/main1-preregistration.md)).

Leave room for a retry, too. Near the end of its first attempt, the round 2
run failed with no error detail, and the service retried it by itself
([retry receipt](../../evidence/lab04/t79/main1/retry.json)). The time limit
was then extended to 52 hours after submission, before any test result
existed, and nothing else changed. The retry then logged no training step for
10 hours. Under a stall rule set in advance, the run was cancelled
([stall check](../../evidence/lab04/t79/main1/o32-check.json),
[cancel receipt](../../evidence/lab04/t79/main1/cancel.json)), and the
identical recipe, with the same seed, was resubmitted on the Global training
tier ([T79 evidence](../../evidence/lab04/t79/README.md#main-run-main2),
[training tiers](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).
The cancelled run left no model, so its first attempt is recorded as
descriptive only and makes no claim
([descriptive record](../../evidence/lab04/t79/main1/scorecard.json)).
Whether a retry resumes from a checkpoint or starts again is UNVERIFIED here.

## Next: the MAI agent hill-climb

The workshop's MAI models section packages this lab in two pages, each with an
offline notebook:

- [MAI-2: Fine-tune MAI-Code-1.1-Flash with RFT](../mai/mai-02-fine-tune-mai-code-with-rft.md)
  replays this lab's before/after from the committed evidence.
- [MAI-3: MAI agent hill-climb](../mai/mai-03-mai-agent-hill-climb.md) puts
  the tuned model in a tool-using repair agent with a `run_tests` tool, and
  climbs one gated step at a time: a baseline with 3 rollouts, Agent Optimizer,
  then RFT only if gate 1 passes, and one sealed check at the end for a
  promoted package. In this build the sealed check does not run, because its
  sealed tasks are synthetic, which the sealed gate does not accept
  ([disposition](../../evidence/v2/hc6/dispositions.md)).

MAI-3 has measured results. On this lab's 40 frozen test tasks, which
are MAI-3's development split, the agent running the Round 2 tuned model scored
a mean repair reward of 0.400 (95% interval 0.275 to 0.533) over 3 rollouts per
task, and 60 percent of the attempts failed
([serving record](../../evidence/v2/hc6/serving.md#r0-and-g1-development-3-rollouts)).
That is above the 25 to 50 percent failure band that gate 1 needs before RFT,
so MAI-3 skips the RFT rung for this agent. It does not reshape the test tasks
to pass the gate. The earlier calibration on 20 validation tasks had previewed
a failure rate of 0.45, which shows why a preview never replaces the formal
gate.

Agent Optimizer then searched instruction rewrites on a separate optimizer
split. Its best candidate was the original instructions
([optimizer record](../../evidence/v2/hc6/serving.md#r1-agent-optimizer-job)).
Rescored with the hidden unit tests on the development split, its one
rewritten candidate scored 0.425 against 0.400: a paired difference of +0.025
(95% interval -0.050 to +0.100), no significant difference. It also failed the
improvement and regression gates, so it was rejected and the baseline stays
([dispositions](../../evidence/v2/hc6/dispositions.md#select-r0-stays-the-incumbent)).
Two comparisons used the same agent with only the model changed, on the same
tasks: MAI-Code-2-Flash scored 0.490, a difference of +0.091 (-0.017 to
+0.199), no significant difference; MAI-Thinking-1 scored 0.117 under the same
settings, lower than the baseline
([comparators](../../evidence/v2/hc6/serving.md#ac10-comparators-the-same-agent-with-only-the-model-changed)).
These are descriptive development-set results on synthetic tasks, not held-out
claims. MAI-3 explains each one.

## The MAI landscape to discuss

| Option | What this workshop can say |
|---|---|
| MAI-Code-1.1-Flash | Documented self-service preview RFT on Global and Developer; tuned Global Standard serving. Admission still has to succeed in your subscription ([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). |
| MAI-Code-2-Flash | The public announcement describes limited-access preview in Microsoft Foundry ([announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/)). On 16 December 2026 a base deployment answered requests in the build's subscription (Global Standard, East US 2; [access probe](../../evidence/v2/hc6/code2-access-probe.json)), but the probe's response reported a different model name, whose meaning is UNVERIFIED. As the agent's model on MAI-3's development tasks it showed no significant difference from the tuned MAI-Code-1.1-Flash ([MAI-3](../mai/mai-03-mai-agent-hill-climb.md#swapping-the-model-descriptive-comparators)). Fine-tuning access and general access terms are **UNVERIFIED** ([research record](../../evidence/lab04/research.md)). |
| Custom MAI models | Microsoft AI describes an engagement route for licensed custom models. Current terms need confirmation; the page refresh returned 403. An engagement is not a self-service button in this lab ([custom models](https://microsoft.ai/models/custom-models/)). |
| MAI-Thinking-1 | A prompted preview reasoning option. It is not listed as a fine-tuning model here ([model guide](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking), [fine-tuning table](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)). |
| Microsoft-Decision-1.1 | A generally available option for typed numerical judgments such as classification and routing. Validate thresholds on your own labelled set; do not assume scores are calibrated probabilities ([model guide](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)). |

GitHub Copilot deprecates MAI-Code-1.1-Flash across its experiences on
18 December 2026 ([GitHub changelog](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)).
That announcement describes Copilot. Microsoft Foundry's own lifecycle and
admission checks are separate: this project's catalog reports an inference
deprecation field dated 9 December 2026, and the actual Global Standard base
request failed a feature gate ([catalog](../../evidence/lab04/base-catalog.json),
[request](../../evidence/lab04/base-arm-error.json)). Keep those observations
distinct. Check again before delivery and retain a portable data/evaluation
contract.

## Sources

- T75 plan (internal build note omitted), [model config](../../labs/lab04/model-config.json), [read-only probe](../../labs/lab04/probe_access.py)
- [Q34 corrective-retry authorization](../../evidence/lab04/t75-retry1/retry-authorization.json), [payload difference](../../evidence/lab04/t75-retry1/retry-payload-diff.json), [current report](../../evidence/lab04/scorecard.md)
- [MAI cost model](lab04-cost-model.md)
- [SFT data format](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Fine-tuning overview and model support](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Deployment guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/) and [Retail API query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Pinned MAI code-repair sample](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)
- [GitHub Copilot lifecycle announcement](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)
- [MAI-Code 2 announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/) and [custom-model engagements](https://microsoft.ai/models/custom-models/)
- [MAI-Thinking-1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking) and [Microsoft-Decision-1.1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [Dated research and retrieval limits](../../evidence/lab04/research.md), [current evidence](../../evidence/lab04/README.md), [checks](../../evidence/CHECKS.md)
