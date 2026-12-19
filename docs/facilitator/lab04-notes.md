# Lab 4 facilitator notes: MAI code repair

> **In the current agenda, the Lab 4 session teaches [MAI-2](../mai/mai-02-fine-tune-mai-code-with-rft.md) hands-on and shows [MAI-3](../mai/mai-03-mai-agent-hill-climb.md) as a demo.** The runbook's [Lab 4 session](RUNBOOK.md#day-2-1130-lab-4-mai-hill-climb) has the clicks, commands, numbers and talk track. These notes cover the first MAI fine-tuning run in the [Lab 4 guide](../labs/lab04.md), which is background for MAI-2.

Allow 60 minutes. Use the [participant guide](../labs/lab04.md) and
[notebook](../../labs/lab04/lab04_mai_code_repair.ipynb). T75 permits a Developer
RFT experiment without a deployed base. After the first attempt failed, Q34
authorized exactly one corrective retry, `t75-retry1`
([authorization](../../evidence/lab04/t75-retry1/retry-authorization.json)). Show first and final
service validation rewards separately from tuned pass@1 and the frontier
reference. There is no deployed MAI base score and no paired base/tuned gain
to claim (T75 evidence contract (internal build note omitted)).

## Current build state

**T75's first attempt has a terminal failure event at 19:43:09 UTC on
11 December 2026.** Its final status reports `finished_at` 19:46:50 UTC,
including postprocessing after the failure event
([events](../../evidence/lab04/t75/training-events.json),
[final status](../../evidence/lab04/t75/training-status.json)). The service
required an explicit `pass_threshold` on the Python grader. That attempt returned
no final model, validation reward, checkpoint or deployed score. The billing event says
**0.000 training hours billed**, which supports a USD 0 training estimate at the
dated rate, not an invoice claim. Both inputs were archived and deleted; no
deployment or inference was attempted ([events](../../evidence/lab04/t75/training-events.json),
[cleanup](../../evidence/lab04/t75/artifact-cleanup.json),
[cost](../labs/lab04-cost-model.md)).

**Q34 authorizes exactly one correction:** `t75-retry1` adds Python-grader
metadata `pass_threshold: 0.5`. Executable code, rewards, frozen data,
hyperparameters and time bounds remain unchanged; only that metadata, fresh
upload IDs and the suffix differ
([authorization](../../evidence/lab04/t75-retry1/retry-authorization.json),
[exact payload difference](../../evidence/lab04/t75-retry1/retry-payload-diff.json)).
The corrected run succeeded at 21:54:37 UTC on 11 December and returned
21,308 trained tokens. Its service billing event reports 1.250 hours, giving
a USD 50.00 estimate at the dated Developer rate. The invoice is not verified
([accounting](../../evidence/lab04/t75-retry1/accounting-summary.json)).
Step-0 mean validation reward was 0.8961 and final step-5 reward was 0.7986.
Say plainly that the observed reward fell; the aggregate ten-task means permit
no paired significance test. The final model was fixed before examining these
rewards, so the higher intermediate reward is not substituted for the final
result ([telemetry](../../evidence/lab04/t75-retry1/telemetry.json),
selection contract (internal build note omitted)).
The separate deployed test result: the tuned deployment passed 20 of 20 frozen
tasks (Wilson 95% interval 83.9% to 100.0%), and the frontier reference also
passed 20 of 20. Both passed all 10 ordinary and all 10 realistic-style tasks
([current report](../../evidence/lab04/scorecard.md)). Say that the set leaves
no headroom, that there is no base score, and that the frontier is a different
model, so none of this shows a fine-tuning gain. Keep the first failure beside
the corrected run.
Do not start another training job under
[Q34](../../evidence/lab04/t75-retry1/retry-authorization.json).

The Global Standard base deployment PUT returned HTTP 400
`SpecialFeatureOrQuotaIdRequired` on 11 December 2026 UTC
([exact request and response](../../evidence/lab04/base-arm-error.json)).
The additional Developer Tier request returned `InvalidResourceProperties`:
that SKU is unsupported for this model
([Developer response](../../evidence/lab04/base-developer-arm-error.json)).
V3 was accepted after correcting the training API value from `Developer` to
`developerTier`. The ten-training-row, ten-validation-row Python-grader job
`ftjob-ace605991ba1400c938da4d39ae48348` was cancelled on the first request;
the first cancellation response's creation and finish times differ by one second
([request](../../evidence/lab04/v3-developer-tier-wire-request.json),
[accepted job and cancellation](../../evidence/lab04/v3-developer-tier-wire.json)).
The [later cleanup read](../../evidence/lab04/inputs-cleanup.json) still reports
`cancelled`, with a three-second creation-to-finish interval. Neither observation
is an invoiced duration. V3 used split revision `1.0.0`; its hashes are historical
admission evidence, not quality results on current revision `1.2.0`
([split audit](../../data/packs/mai-code-repair/split-audit.json)).
The earlier `invalidPayload` errors are resolved by that wire-value correction,
not by changing to a score-model grader. No fallback is needed. `trained_tokens`
is null, so the probe's charge is not asserted to be zero. The later T75
authorization replaces the earlier full-training baseline gate while retaining
the missing-base disclosure. V3 used earlier source `618191ca6846...`,
also tested by the [historical runtime receipt](../../evidence/lab04/python-runtime-final-grader-check.json).
The revised source `00427e6544f3...` separately validated and scored a reference
at `1.0` and its bug at `0.0`, without reported runtime errors, in the
[current runtime receipt](../../evidence/lab04/python-runtime-revision-1-2-0-grader-check.json).
The T75 request and response determine the current source's actual submission
outcome. These historical checks are one-task grader checks, not model results.
The [provenance record](../../evidence/lab04/grader-provenance.json)
gives complete hashes and links each claim to its receipt.
Read [the current owner status](../../evidence/lab04/README.md) before presenting.
Do not promise a tuned endpoint or show a fabricated before/after chart while
the required service operations are unresolved. The public model support table
does not establish access for a particular subscription
([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).

T75 uses revision 1.2.0, 40 training tasks and all 10 validation tasks. The
20 frozen tasks stay out of training and model selection. Read
the [current report](../../evidence/lab04/scorecard.md) for actual results from
`evidence/lab04/t75/` and `evidence/lab04/t75-retry1/`; prepared code is not an
accepted or completed run. The first and final validation observations must include their
steps, and the scorecard must say whether step 0 exists. If the first reward
comes after an update, never label it an untuned-model measurement
(T75 plan (internal build note omitted)).
The service accepted `ftjob-01027c3d0dd14a3eadbc219497c7cf3a` at 19:12:37 UTC
on 11 December, initially queued, with evaluation interval 1. This establishes
admission only; read later status before describing training or serving
([submission receipt](../../evidence/lab04/t75/training-submit.json)).

## Before the workshop

1. Re-run read-only readiness in the mapped environment. Preserve the missing
   base score while T75 performs the approved validation-reward experiment. The dated
   catalog carries an inference deprecation date that has passed; the observed
   base failure is a feature gate, so do not attribute it to retirement without
   further evidence ([catalog](../../evidence/lab04/base-catalog.json),
   [research](../../evidence/lab04/research.md#live-deployment-check)).
2. Inspect data hashes, split counts, grader calibration and V3 receipts.
   Verify that reference code and hidden tests never enter model-visible
   messages. Show V3's accepted Python-grader job and confirmed cancellation.
   Admission and a one-example runtime check do not show completed training.
   The current model-grader diagnostic returned HTTP 500 and is not needed as a
   fallback. If a future model requires one, show its actual acceptance and
   calibration, then retain executable tests for the final score
   ([RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
3. After an artifact exists, try tuned Global Standard first, then other tuned
   SKUs advertised for that exact catalog version. Preserve each exact
   response. If serving works, score the tuned model and the frontier reference
   on the same frozen 20 tasks. Keep the 10 ordinary and 10 realistic tasks
   visible as separate cohorts. These are workshop examples, not human gold
   ([data pack](../../data/packs/mai-code-repair/)).
4. Read every evidence receipt. Check the validation steps, missing
   rows, model/version, inference options, cost assumptions and resource cleanup.
   Review code and error examples yourself; a high score is not a code-review
   waiver. Report a separate Wilson 95% interval for each deployed model's
   pass rate. Do not report a paired tuned/frontier interval or significance
   test: different-model scores cannot establish the effect of MAI fine-tuning
   (T75 evidence contract (internal build note omitted)).
5. Recheck rates. The 11 December Retail API refresh returned HTTP 200 and
   confirms USD 40 Developer and USD 80 Global per job-hour
   ([fresh rate receipt](../../evidence/lab04/t75/pricing.json)). Tuned USD 0.36/hour hosting and USD 0.20/1M input plus
   USD 1.20/1M output were independently extracted from the Microsoft pricing
   HTML. Base and score-model grading costs remain separate
   ([dated price evidence](../../evidence/lab04/research.md#price-evidence-and-retrieval-limits),
   [cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

The approved allowances are USD 120 training, USD 1 tuned hosting and USD 5
evaluation. They are not invoice charges. Use the
[customer cost model](../labs/lab04-cost-model.md) to distinguish measured
workload, service-reported billing and uncertainty when scaling beyond
40 tasks (T75 budget (internal build note omitted),
[spend ledger](../../evidence/SPEND.md)).

## Operate the authorized corrective retry

The model selection is [model-config.json](../../labs/lab04/model-config.json).
The guarded operation is [run_t75.py](../../labs/lab04/run_t75.py); historical
[run_cloud.py](../../labs/lab04/run_cloud.py) retains T5's contract. Do not use
the old full-training cell to bypass T75's immutable journal or guards.
Use `--run-key t75-retry1` for the Q34 correction. Preserve the first attempt's
folder and its zero-reported-billing failure beside the retry
([authorization](../../evidence/lab04/t75-retry1/retry-authorization.json),
[current report](../../evidence/lab04/scorecard.md)).

`prepare` verifies the frozen 40/10/20 corpus and prepares train/validation
files. `preflight` reads the exact catalog and validates model, version,
technique and tier. `submit` is the single owner-operated paid action. It
requires fresh guard readiness and the independent monitor registration.
`watch` and `guard-once` reconcile the existing exact job; they do not create
a replacement. Run long operations as background processes that outlive your session
([implementation](../../labs/lab04/run_t75.py)).

Request evaluation interval 1 first. Change it only after saving an explicit
service rejection that states the accepted minimum. Keep all 10 validation
tasks. The scheduled guard checks every five minutes, and cancellation begins
at 170 elapsed minutes against a 180-minute absolute creation-based bound.
Read the registration and fresh readiness receipts before submission. A
running notebook alone is insufficient protection. A job with unresolved
cancellation remains paid work to reconcile, even if the local process stops
(operating plan (internal build note omitted)).

Q34 authorizes one corrective retry only. Preserve every attempt's response and
stop if that retry is rejected or fails. Reconcile an ambiguous POST before any
further mutation; never replay it to obtain a new job
([retry limit](../../evidence/lab04/t75-retry1/retry-authorization.json)).
Keep output-format, hyperparameter or dataset improvements for a separately
reviewed run; do not select them from frozen test scores.

## Run of show

| Minutes | Activity | Evidence to show |
|---|---|---|
| 0-7 | Explain RFT, base model, grader and reward. Contrast code-review reward with test execution. | One original task, its seeded bug and hidden tests. |
| 7-17 | Run local correct, incorrect, empty and malformed candidates. Explain the minimal-edit penalty. | Actual grader output and data validation report. |
| 17-27 | Explain the missing deployed base, then inspect first and final validation rewards and their steps. | Exact base error, service telemetry, explicit step-0 presence or absence. |
| 27-37 | Read historical V3 and the current guarded Developer run. Explain the single-submission journal and cap. | Job ID/status, guard receipts, selected grader and returned hyperparameters. |
| 37-49 | Read deployed tuned after scores and the frontier reference if available. Keep ordinary and realistic cohorts visible. | Source-labelled scorecard, examples, missing results and limitations. |
| 49-56 | Use the cost calculator and discuss the MAI landscape. | Sourced rate table and actual usage fields. |
| 56-60 | Three-question self-check, cleanup and the team's decision. | Resource ledger and saved decision. |

The notebook's review mode is the fallback when the live route is unavailable.
It teaches the workflow and shows whatever real evidence exists. It is not a
reconstruction of a successful training run. Do not create sample model scores
to fill missing cells.

The local [fixture validation](../../data/packs/mai-code-repair/validation.json)
records 70 passing references and 70 detected seeded bugs. This is grader/data
evidence, not a model score. Split revision `1.1.0` moved 15 memberships and
isolated eight close algorithm families before any model quality evaluation.
The audit reports zero cross-split algorithms equivalent after variable renaming
and zero identical complete hidden-test suites. All 70 functions, tests and
prompts, plus the ten realistic rows, were preserved in that revision.
Current revision `1.2.0` then clarifies the system prompt's supported subset and
work budgets. Functions, tests, memberships and cohort labels remain unchanged;
the prompt and JSONL hashes changed
([split audit](../../data/packs/mai-code-repair/split-audit.json)). Retained
composition tasks still share arithmetic/calendar primitives. Do not present
the audit as proof of semantic independence or unseen-domain generalization.
The evaluator interprets a limited Python subset.
An unsupported construct or exceeded work limit is an unsuccessful repair under
the frozen contract, but it does not prove the financial logic is wrong. Show
those outcomes separately from incorrect values
([grader limitations](../../data/packs/mai-code-repair/README.md)).

## Talk track

"The reward is the signal used to train. Pass@1 is the fraction of tasks whose
first candidate passes every hidden test. A model can learn to please a grader
without getting better at the task, so the final tests stay independent.”
The reference sample explicitly says its score-model grader does not execute
tests and that validation reward is not held-out quality
([pinned README](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair/README.md)).

“Developer describes the training tier here. It does not mean we can deploy a
fine-tuned MAI model on the Developer serving SKU.” MAI-Code-1.1-Flash supports
Global and Developer RFT, with Global Standard serverless serving
([supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models)).

“An interval containing zero means we have no significant difference at this
sample size. A wide interval is a reason to collect more independent examples,
not a reason to hide uncertainty.” The workshop calls for 500-1,000 items and
an agreed margin before an MVP decision
(evidence standard (internal build note omitted)).

Use the [MAI landscape table](../labs/lab04.md#the-mai-landscape-to-discuss).
Keep self-service Code 1.1 RFT separate from limited-access Code 2 Flash and
Microsoft AI custom-model engagements. Current Code 2 and custom-model page
refreshes returned 403, so present current terms as UNVERIFIED in this run.
MAI-Thinking-1 and Microsoft-Decision-1.1 are prompted options, not training-data
sources here. GitHub's 18 December deprecation concerns Copilot; it does not
replace Microsoft Foundry's own lifecycle check
([landscape sources and retrieval record](../../evidence/lab04/research.md)).

## Failure handling

| What happens | What to do and say |
|---|---|
| Base deployment fails | Show the error and keep base pass@1 unavailable. T75 can still compare first/final service validation and report deployed tuned after scores with a frontier reference. Never label either as a base/tuned gain. |
| V3 fails before validating the grader | Record the admission failure; label Python-grader compatibility unverified. Do not claim a score-model fallback is proven merely because its JSON is valid. |
| Python grader is explicitly unsupported | Inspect a current score-model fallback's admission and calibration. Explain that the training reward changed; final pass@1 still comes from tests. |
| Accepted probe is not confirmed cancelled | Resume cancellation for that exact job ID and retain the spend allowance until reconciled. |
| Training queues or pauses | Show status from the existing job. Do not create duplicates. Developer jobs can be pre-empted; paused training is not charged ([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)). |
| Transient status lookup error | Read the current watcher and scheduled-guard receipts. Reconcile the exact job without repeating its create request. Retain the absolute cap during retries ([T75 runner](../../labs/lab04/run_t75.py)). |
| Q34 corrective retry is rejected or fails | Preserve its receipt beside the first failure and stop. Exactly one `t75-retry1` submission is authorized; further training needs a new decision ([authorization](../../evidence/lab04/t75-retry1/retry-authorization.json)). |
| Three-hour cap approaches | The durable watcher and scheduled guard must be ready before the paid POST. Cancellation begins at 170 elapsed minutes, with an absolute creation-based limit of 180 minutes. Confirm a terminal state. An unconfirmed cancellation remains unresolved paid work ([T75 runner](../../labs/lab04/run_t75.py)). |
| Reward rises but pass@1 does not | Report the disagreement. Inspect grader failure modes and preserve the frozen test. |
| Pairing or hash mismatch | Stop interpretation and repair the evidence inputs. Never splice unrelated runs into a paired interval. |
| Too few wins or regressions | Report the actual cases. Do not manufacture the plan's requested example count. |
| Unknown billed usage | Report a partial estimate and the missing meter. Do not turn null into zero. |

## Expected self-check answers

1. The first reported reward may follow an optimizer update. Record its step
   and step-0 presence. Validation was available during training and is not a
   deployed base pass@1 measurement.
2. Tuned pass@1 describes the after result on frozen tasks. The frontier is a
   reference, not untuned MAI. Without a MAI base score neither establishes the
   effect of fine-tuning. Each model gets its own Wilson 95% interval. There is
   no paired tuned/frontier interval or significance test.
3. An unfinished training job and an existing tuned deployment can incur costs.
   Confirm job cancellation/completion and deployment deletion; closing a local
   client is not cleanup ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

## Cleanup receipt

After scoring, reconcile every T75 resource in
[RESOURCES](../../evidence/RESOURCES.md). Record the exact deleted deployment,
confirmation time and hosting lifetime. Keep the shared frontier endpoint.
After all owned jobs are terminal and no submission has an unknown outcome,
archive their artifacts and delete the exact uploaded input IDs from the
T75 journals. Confirm absence using the original routes and recorded
ownership. A rejected training request does not prove its earlier uploads
were deleted (T75 cleanup contract (internal build note omitted),
[participant step 8](../labs/lab04.md#8-clean-up-and-explain-the-result)).
This build's [resource ledger](../../evidence/RESOURCES.md) records all 12 T5
uploaded files as deleted and the admitted probe as cancelled. The
[final cleanup receipt](../../evidence/lab04/inputs-cleanup.json) confirms the
last two deletions and the cancelled job state.
Those historical T5 receipts do not establish cleanup of the new T75 run.
The first attempt's completed cleanup likewise does not establish cleanup of
`t75-retry1`. Check the selected attempt and its exact IDs in the
[current report](../../evidence/lab04/scorecard.md).
Retain sanitized job IDs, input hashes and evidence; do not print tenant,
subscription, project or account identifiers in a customer-facing capture
(project evidence and confidentiality rules (internal build note omitted)).

## When successor access appears

The [saved probe](../../labs/lab04/probe_access.py) is a build-only monitor.
It requires the original private environment map, which is not delivered.
For a customer project, the facilitator checks its own Microsoft Foundry
catalog and access in the portal before choosing a successor. Catalog
visibility, advertised SKUs and quota do not prove successful deployment
or inference. Do not reuse the build monitor's registration or submit
an access form as part of this check. Keep a dated, sanitized receipt
of the project's observed result.

Follow [the concrete switch steps](../labs/lab04.md#switch-when-mai-code-2-flash-access-arrives):
change ID/version/technique in one config, replace MAI1-specific method evidence,
validate the new catalog, prepare RFT or original-code SFT inputs for train and
validation, and establish a fresh `--run-key mai2-first` with its own guards,
budget and evidence folders.
Preserve the frozen evaluation contract and all MAI1 evidence. A generic
fine-tuning flag never establishes SFT or RFT support for the successor
([model configuration](../../labs/lab04/model_config.py)).
The T75 missing-base exception ends for successor runs. Once the successor
base can deploy, score it before training and restore the complete same-model
comparison with identical prompts, frozen tasks and a paired 95% interval.
The normal baseline gate remains the default
(PLAN section 7 (internal build note omitted)).

## Sources

- T75 plan (internal build note omitted), [runner](../../labs/lab04/run_t75.py), [model config](../../labs/lab04/model-config.json), [access probe](../../labs/lab04/probe_access.py)
- [Q34 corrective-retry authorization](../../evidence/lab04/t75-retry1/retry-authorization.json), [payload difference](../../evidence/lab04/t75-retry1/retry-payload-diff.json), [current report](../../evidence/lab04/scorecard.md)
- [Customer MAI cost model](../labs/lab04-cost-model.md)
- [Participant guide and rate table](../labs/lab04.md)
- [Dated public-source research](../../evidence/lab04/research.md)
- [Fine-tuning support and tiers](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
- [MAI Retail Prices API](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Pinned code-repair sample](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)
- [MAI-Code 2 announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/) and [custom-model engagements](https://microsoft.ai/models/custom-models/) (refresh unverified)
- [MAI-Thinking-1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking) and [Microsoft-Decision-1.1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [GitHub Copilot deprecation](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)
- [Current evidence](../../evidence/lab04/README.md), [checks](../../evidence/CHECKS.md), [spend](../../evidence/SPEND.md), [resources](../../evidence/RESOURCES.md)
