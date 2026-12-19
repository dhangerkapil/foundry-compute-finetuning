# Lab 0 facilitator notes

The teaching outcome is an honest comparison, including “no significant
difference”. This warm-up does not establish value for an FSI workflow. Use the
[participant guide](../labs/lab00.md), [notebook](../../labs/lab00/lab00_evaluate_first.ipynb)
and evidence standard (internal build note omitted).

**Teach both runs.** The original comparison, with one captured response per
item, is **run 1**: base
249/300 (83.00%), tuned 214/300 (71.33%), and tuned minus base -11.67 percentage
points with a 95% interval of [-16.67, -6.33]. Its 44 invalid tuned outputs remain
failures. The [run 1 index](../../evidence/lab00/run1/README.md) points to the
unchanged original scorecard, inputs and hashes.

**Run 2 is a different evaluation protocol, not a corrected copy of run 1.**
Both models receive the same 300 frozen inputs and unchanged prompt. An empty
or invalid final label can trigger another identical request, with a maximum of
five attempts. The first valid label is accepted, including a valid wrong label.
The policy was frozen before scoring the full set. It changes output handling,
not the training artifact ([policy](../../evidence/lab00/run2/policy.json)).
**Run 2 result: no significant difference.** Base accuracy is 249/300 (83.00%);
tuned accuracy is 251/300 (83.67%). Tuned minus base is +0.67 percentage points,
with a paired 95% interval of [-2.67, +4.00]. Both finish with zero invalid
answers. Show the fresh first-attempt result beside the final retry result so
the effect of the retry policy remains visible
([paired comparison and retry audit](../../evidence/lab00/run-comparison.json)).

An intermediate tuned sample had 249/300 correct, one invalid final answer and
382 captured completed responses. It was superseded **before any base scoring**
to make transport attempts auditable, not because of accuracy. Automatic SDK
retries were not individually logged in that sample or in run 1, so neither
can rule out hidden generation attempts or unreported usage. Preserve and
disclose the [preliminary sample](../../evidence/lab00/run2/pre-sdk-audit/README.md).
Final run 2 disables SDK retries and journals each HTTP attempt. Its explicit
policy counts a service output-parser failure against the five-attempt limit
and logs rate-limit backoff separately; neither event occurred in the final
paired runs ([transport policy](../../evidence/lab00/run2/transport-policy.json),
[transport audit](../../evidence/lab00/run-comparison.json)).

The diagnostic re-query of the original 44 invalid items reproduced nine empty
final answers at the original settings. Eight of the nine had separate reasoning
text; all 44 responses reported `finish_reason="stop"`, and the empty responses
used only 26 to 318 completion tokens with no refusal. This demonstrates a
missing-final-answer mechanism in the new calls. Run 1 did not retain these
fields, so do not claim that every original empty answer had the same cause, or
that training rather than serving caused it. Low reasoning effort and a strict
schema did not eliminate the omission; `reasoning_effort="none"` was rejected
([diagnostic summary](../../evidence/lab00/diagnosis/summary.json),
[original settings captures](../../evidence/lab00/diagnosis/original-settings-responses.json)).

**Teaching point:** always inspect empty and invalid outputs before concluding
that fine-tuning helped or hurt. The retry policy mitigates intermittent output
failures. It does not prove that the underlying behavior is repaired. Never
extract a label from reasoning, retry a valid wrong answer, or silently drop an
item whose attempts are exhausted ([runner](../../labs/lab00/evaluate_run2.py)).

For participants, say “the model you can run without fine-tuning compared with
the model you run after fine-tuning.” The base runs on Managed Compute because
the recorded untuned serverless request was rejected; the tuned model runs on
Global Standard ([live route check](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).
The evidence keeps the fuller qualification: base registry asset version `10`,
training catalog version `11`, **UNVERIFIED** weight equivalence, and possible
runtime or quantization differences. The paired intervals describe these observed
serving routes and do not isolate training's effect
([run 1 manifest](../../evidence/lab00/manifest.json),
[run 2 manifest](../../evidence/lab00/run2/manifest.json)).

The same successful SFT artifact is used in both runs. No new training or
checkpoint selection was part of T72. The service exposed no alternative
checkpoints; `UNREPORTED` is the absent serving-version field, not an ARM version
value ([terminal job](../../evidence/lab00/training-status.json),
[checkpoint response](../../evidence/lab00/training-checkpoints.json),
[lineage](../../evidence/lab00/tuned-lineage.json)).
Run 1's baseline GPU was deleted after an observed 0.498-hour lifetime, estimated
at USD 1.9664. Run 2 has its own deployment name, receipt, owner and bounded
cleanup window. Its GPU deletion was confirmed at 18:36:54 UTC on 11 December
2026 ([run 1 cost](../../evidence/lab00/managed-base-cost.json),
[run 2 lifecycle receipt](../../evidence/lab00/run2/managed-base-deployment.json),
[resource ledger](../../evidence/RESOURCES.md)). Estimates are not invoices.

## Before the session

Start the training preparation 72 hours before delivery, as scheduled in the
workshop plan (internal build note omitted). This is a planning buffer,
not a service completion guarantee. Check the current training and deployment
choices against [Microsoft Learn](https://learn.microsoft.com/azure/foundry/fine-tuning/overview).

Verify the saved baseline's hashes and deletion receipt. If using a live tuned
deployment, verify it with one classification request and account for that call.
Check their lineage against the manifest for the run you will show. Record the Managed Compute asset
version separately from the fine-tuning ARM version. Do not equate their version
numbers with verified base-weight equivalence. Open both run 1 and run 2 HTML
scorecards locally and check that their charts are readable. Review the matching
`examples.md` and pick one win plus one unchanged or regressed example. Use the full scored set when discussing the result.

Read [SPEND.md](../../evidence/SPEND.md), [TIMINGS.md](../../evidence/TIMINGS.md),
[RESOURCES.md](../../evidence/RESOURCES.md) and [CHECKS.md](../../evidence/CHECKS.md).
Confirm that retained shared deployments have an owner and a current delete-by
date. Recheck prices before delivery; a cost estimate is not an invoice
([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Portal navigation observed in our test subscription on 10 December 2026: project home → **Training** →
**Start training** → **Train a model**. Its steps are **Basic details**, **Datasets**
and **Optional settings**, followed by the **Submit** button. Basic details contains **Customization method**,
**Model** and **Training type** ([browser receipt](../../evidence/CHECKS.md#portal-checks)).
This checks navigation only. Training admission and successful deployment require
their own receipts. Use the [training basics screenshot](../images/lab00/01-training-basic.png)
and [datasets screenshot](../images/lab00/02-training-datasets.png). Private headers
were replaced before capture; controls were unchanged and no upload occurred in
the captured form ([provenance](../images/lab00/README.md)).

## A 75-minute run

| Minutes | Action | What to say |
|---|---|---|
| 0-8 | Open notebook; confirm mode and readiness | “We measure the untuned model first. The goal is a good decision, not a guaranteed training win.” |
| 8-18 | Inspect three splits and all 77 labels | “Training teaches. Validation monitors. Test stays frozen. We never put the test answers into the request.” |
| 18-30 | Show base deployment and saved or live baseline | “This is the original model on a simple deployment. Record the version and the exact prompt.” |
| 30-37 | Compare larger prompted models | “These are evaluation comparators. Their outputs are not training labels.” |
| 37-47 | Validate and submit one participant job | “We request Global training and let the service select its defaults. Save the returned values, file IDs and job ID.” |
| 47-55 | Read job state and training plot; switch to prepared model | “The service may still be running. We use an artifact prepared before the session for the after measurement.” |
| 55-68 | Compare run 1, fresh first attempts and run 2, with cost and examples | “Inspect invalid answers first. The same retry policy applies to both models. If the paired interval crosses zero, the result is no significant difference.” |
| 68-75 | Decision, cleanup plan and three self-check questions | “Name the next step, its cost, and who owns the resources still running.” |

This timetable uses the saved baseline and prepared tuned result. Actual operation durations must come from
[TIMINGS.md](../../evidence/TIMINGS.md). Do not start a long evaluation if the saved
evidence is enough to teach the comparison in the remaining time.

The recorded job took 50 minutes 47 seconds from the fine-tuning-start event to
the success event. Its first successful status response reported 58 minutes
47 seconds from creation to `finished_at`.
The result CSV separately reports 344.5198 seconds of training runtime. These
service fields describe different timing scopes and do not reconcile into a
measured GPU billing duration. A pure queue duration is unavailable.
The later cleanup GET returned a different `finished_at`; retain both timestamps
without treating either as a billing duration
([training summary](../../evidence/lab00/training-summary.json),
[cleanup receipt](../../evidence/lab00/training-input-cleanup.json)). Keep the prepared
fallback; none of these observations guarantees a participant's finish time.

## Reproduce run 2 without cloud calls

The notebook's saved review cells reproduce run 1. To rebuild run 2 after its
baseline deletion is confirmed, run these commands from the repository root:

```powershell
.\.venv\Scripts\python.exe -m labs.lab00.evaluate_run2 report
.\.venv\Scripts\python.exe -m labs.lab00.summarize_run2
```

These commands read saved responses. The first checks that both complete runs
match the frozen policy and writes the run 2 scorecard, charts, examples and
manifest. The second verifies attempt sequences, token and latency totals,
unchanged run 1 hashes and paired intervals. It writes the
[comparison receipt](../../evidence/lab00/run-comparison.json). No cloud call or
new prediction is needed ([report runner](../../labs/lab00/evaluate_run2.py),
[audit script](../../labs/lab00/summarize_run2.py)).

Keep the original comparator scores with run 1. They were not rerun under the
run 2 output-validation policy. The run 1 portal screenshots also remain
historical evidence; they do not display run 2.

## Managed Compute lifecycle

### Run 2 lifecycle and cleanup

T72 uses `fsi-lab00-base-mc72`, one A100, with its own local receipt
`outputs/lab00/run2/managed-base.json` and
[public receipt](../../evidence/lab00/run2/managed-base-deployment.json).
The recorded paired run is complete and the GPU is deleted. The command below
is the exact cleanup route for that receipt, not a request to start a new run.
The durable lifecycle job has a two-hour maximum and retains its original
delete-by time across resumes. Run 2 inference is complete only when both
`run2/base.json` and `run2/tuned.json` contain all 300 rows. Keep that job alive
until cleanup is confirmed. Once the baseline no longer needs the GPU, request
early cleanup with the matching name and receipts:

```powershell
.\.venv\Scripts\python.exe -m labs.lab00.managed_base delete --name fsi-lab00-base-mc72 --owner-task T72 --max-accelerators 1 --receipt outputs/lab00/run2/managed-base.json --public-receipt evidence/lab00/run2/managed-base-deployment.json
```

Confirm `deleted` or `already_absent` in that public receipt and reconcile the
[resource ledger](../../evidence/RESOURCES.md) and
[spend ledger](../../evidence/SPEND.md). A closed receipt is not reusable for a
new paid experiment ([bounded lifecycle helper](../../labs/lab00/managed_base.py)).

### Original run 1 recipe

The commands below document run 1 and its separate receipt. Do not use its
default deletion command for the distinct run 2 deployment.

With its default arguments, the [lifecycle helper](../../labs/lab00/managed_base.py)
creates or resumes `fsi-lab00-base-mc77`. It records the request before polling. It keeps running after
the ready message so that it can request deletion at the original two-hour
deadline. Run it **only as a long-lived background process** that survives the
facilitator's session (a scheduled task, a `Start-Process` window or a job runner);
a notebook cell or transient shell must not own this timer. Reuse the running process
while it is active. For a new authorized experiment with no active lifecycle process,
the facilitator starts the helper in its own window and keeps its log:

```powershell
Start-Process -FilePath .\.venv\Scripts\python.exe -ArgumentList 'labs/lab00/managed_base.py','run','--lifetime-seconds','7200' -RedirectStandardOutput outputs/lab00/managed-base.log -RedirectStandardError outputs/lab00/managed-base.err.log
```

The fixed receipt retains the original deadline across resumes. A closed receipt
is not a fresh experiment. Reconcile it and update the checked recipe before a
later delivery. Read status without creating anything:

```powershell
.\.venv\Scripts\python.exe labs/lab00/managed_base.py status
```

Run inference in a separate background process once the lifecycle receipt is ready:

```powershell
Start-Process -FilePath .\.venv\Scripts\python.exe -ArgumentList 'labs/lab00/evaluate_managed.py' -RedirectStandardOutput outputs/lab00/managed-evaluate.log -RedirectStandardError outputs/lab00/managed-evaluate.err.log
```

The complete run writes `base.json`, `base-raw-responses.json` and
`base-managed-evaluate.json` in `evidence/lab00/`. The optional `--limit 2` argument
is a smoke test; its outputs have `-smoke` suffixes and cannot replace the full
baseline. The evaluator checks the lifecycle receipt's environment, ready state,
age and deletion deadline, and caches responses for that specific deployment
incarnation ([checked evaluator](../../labs/lab00/evaluate_managed.py)).

A lifecycle status of `ready` does not mean the lifecycle job should exit.
Once the frozen baseline has been captured,
request early cleanup:

```powershell
.\.venv\Scripts\python.exe labs/lab00/managed_base.py delete
```

Confirm `deleted` or `already_absent` in
[the receipt](../../evidence/lab00/managed-base-deployment.json) and
[the resource ledger](../../evidence/RESOURCES.md). A hard-stopped process or failed
deletion can leave cleanup unconfirmed; recover using the same exact receipt and
helper. Retain the evaluation files instead of keeping the GPU running for later
labs. The recorded one-A100 lifetime estimate is USD 1.9664; billable duration and
the final invoice charge remain unverified
([cost receipt](../../evidence/lab00/managed-base-cost.json)).

## Fallback order

1. If participant training is still running, use the prepared tuned deployment
   whose job and lineage appear in the evidence manifest. Keep the participant's
   own job ID for a later check. Fine-tuned deployment uses the completed model
   artifact ([deployment guide](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).
2. If inference is unavailable, set `RUN_LIVE = False` to read the notebook's
   run 1 evidence and use the offline commands above for run 2. State the date and
   protocol on each scorecard. This teaches evidence interpretation, not current
   endpoint availability.
3. If a real tuned run has not been recorded, say the before/after exercise is
   incomplete. You may demonstrate the harness's labelled fixture pack from
   Module 0, but never substitute fixture numbers for model results.

If submission has an unknown outcome, retain its journal and reconcile the job
in Microsoft Foundry. Do not repeat a paid POST under a new experiment name until
the outcome is known ([harness recovery contract](../HARNESS_API.md#monitoring-receipts-and-recovery)).

## Reading the result

Define the main terms as you point to the scorecard. Accuracy is the share of
correct classifications. Macro-F1 gives every label equal weight. Invalid-label
rate counts outputs outside the allowed list. The harness includes failures in
these metrics rather than silently excluding them
([metric definitions](../../harness/EVALUATION.md)).

Start with run 1: “The tuned route answered 35 fewer items correctly and returned
44 invalid answers. We kept that result intact and investigated the failures.”
The 36 empty answers, seven explanatory answers and one unsupported label all
count as failures. Their original completion-token counts ranged from 24 to
2,048. That information alone cannot show why generation ended
([original failure breakdown](../../evidence/lab00/output-failures.json)).

Then open the diagnostic capture for `lab00-test-001`: final `content` is null,
`reasoning` contains a short classification rationale, and `finish_reason` is
`stop` after 26 completion tokens. Do not turn that rationale into a prediction.
Explain that a re-query can expose the same kind of failure without reconstructing
the original missing response fields
([full diagnostic response](../../evidence/lab00/diagnosis/original-settings-responses.json)).

Show these three comparisons in order:

| Protocol | What it answers | Result |
|---|---|---|
| Run 1, one captured response per item | What did the original serving routes return? | Base 249/300 (83.00%); tuned 214/300 (71.33%); difference -11.67 points, 95% interval [-16.67, -6.33]. Invalid: base 0, tuned 44. |
| Fresh run 2 first attempts | What did the two routes return before the new retry rule acted? | Base 248/300 (82.67%); tuned 204/300 (68.00%); difference -14.67 points, 95% interval [-19.67, -9.33]. Invalid: base 1, tuned 52. |
| Run 2, up to five attempts on invalid final labels | What happens under the same bounded output-validation policy? | Base 249/300 (83.00%); tuned 251/300 (83.67%); difference +0.67 points, 95% interval [-2.67, +4.00]. Invalid: 0 for both. No significant difference. |

Use the [paired comparison and retry audit](../../evidence/lab00/run-comparison.json)
for the fresh first-attempt accuracy, invalid-answer counts, paired 95% interval,
final retry result and attempts histogram for each model. These are complete
300-item comparisons, not a selected subset. Run 1 and run 2 are different
protocols; their difference alone cannot be attributed to the retry rule because
the fresh calls can also vary.

Show the full first-attempt response breakdown, rather than relying only on the
44-item diagnostic subset:

| First-attempt response state | Base | Tuned |
|---|---:|---:|
| Valid final label, reasoning present | 299 | 248 |
| Empty final answer, reasoning present | 0 | 47 |
| Empty final answer, reasoning absent | 0 | 1 |
| Other invalid final text or label | 1 | 4 |

The empty tuned answers have a median of 41 completion tokens. The single
response with neither final content nor reasoning stopped normally after 41
tokens with no refusal; its cause is a separate **UNVERIFIED** loss path. All
301 base responses, including its retry, contain reasoning. Reasoning presence
alone is therefore not a cause of failure. Across all 372 tuned responses,
63 were empty: 62 with reasoning and one without; 368 ended with `stop` and
four with `length`. These observations do not identify training versus serving
as the underlying cause ([full response audit](../../evidence/lab00/run-comparison.json)).

The attempt histogram makes the cost of output validation visible:

| Attempts needed per item | Base items | Tuned items |
|---|---:|---:|
| 1 | 299 | 248 |
| 2 | 1 | 37 |
| 3 | 0 | 11 |
| 4 | 0 | 3 |
| 5 | 0 | 1 |
| Total HTTP requests | 301 | 372 |

The final runs had no transport errors, parser errors or rejected rate-limit
requests. Every request returned usage. The latency calculation includes logged
request time, pacing and completed backoffs; it excludes job downtime and any
interrupted backoff duration ([transport and usage audit](../../evidence/lab00/run-comparison.json)).

The run 2 policy uses the same prompt, labels, maximum completion-token setting
and five-attempt limit for both models. The first valid label wins even when it
is incorrect. All completed response attempts contribute tokens and latency.
Exhausted invalid outputs stay in the denominator. The report explains any
operational timing limits separately
([policy](../../evidence/lab00/run2/policy.json),
[run 2 cost and latency](../../evidence/lab00/run2/cost_latency.md)).

The run 1 Microsoft Foundry exact-match checks and portal screenshots are
historical. They checked the saved answers and did not rerun model inference or
compute the paired bootstrap interval. Use the saved links or the
[baseline screenshot](../images/lab00/04-base-evaluation-completed.png) and
[tuned screenshot](../images/lab00/05-tuned-evaluation-completed.png), labelled
**run 1**. The pages show 249/300 and 214/300 exact matches, with the tuned
percentage rounded to 71%. Navigation from project home through the Evaluations
list was not exercised and remains **UNVERIFIED**
([cloud receipt](../../evidence/lab00/foundry-evaluation.json),
[cloud evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)).

Say “tuned minus base” when reading a paired interval. An accuracy interval
including zero means **no significant difference**. That does not prove the
models equivalent. Lab 0 is the negative control; do not keep changing the
experiment to manufacture a gain. Both intervals are observations across
serving routes, with weight identity **UNVERIFIED** and possible runtime or
quantization differences, as recorded in their manifests
(evidence standard (internal build note omitted),
[run 2 manifest](../../evidence/lab00/run2/manifest.json)).

Treat loss curves as supporting telemetry. The original validation loss ended
lower, from 0.3166 to 0.1046, while run 1's held-out score fell. This is why the
class should inspect actual outputs and the paired test result before drawing a
conclusion ([training CSV](../../evidence/lab00/training-results/file-a9587aedbb274e438e3f177cd95446a1.csv),
[run 1 scorecard](../../evidence/lab00/scorecard.md)). No checkpoint was changed for
run 2. Never invent wins or error examples to fill an evidence template.

Discuss cost and latency alongside output validity. Read p50 and p95, the dated
rates and hosting allocation. Run 2 carries the original explicit planned
24-hour tuned-hosting scenario, allocated across 300 items. This is a scenario,
not a second hosting charge or observed billing. Managed Compute uses the
separately measured resource lifetime. Neither estimate is an invoice
([run 2 cost and latency](../../evidence/lab00/run2/cost_latency.md),
[dated rates](../../evidence/lab00/prices.json),
[spend ledger](../../evidence/SPEND.md),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

The job's `trained_tokens` value is 1,047,824, while its final event says
“Training tokens billed: 1261820”. Preserve both; do not silently substitute the
smaller count when estimating training cost. Neither value is an invoice
([job receipt](../../evidence/lab00/training-status.json),
[service events](../../evidence/lab00/training-events.json),
[spend reconciliation](../../evidence/SPEND.md)).

## V2 is an environment check, not a participant lane

The task includes a 10-row `gpt-4.1-mini` SFT admission probe and immediate
cancellation if accepted. Its exact response belongs in
[CHECKS.md](../../evidence/CHECKS.md). Do not run that probe in every workshop or
infer admission from catalog presence. The workshop default stays `gpt-oss-20b`;
check current lifecycle restrictions in the
[retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule).

The probe in our test subscription on 10 December 2026 was accepted and immediately returned
`cancelled` after the cancellation request. This confirms admission for the
mapped subscription only. Its `trained_tokens` field is null, so it does not
establish zero billed tokens ([exact responses](../../evidence/lab00/v2-v2.json)).

## Finish and retain only what later labs need

Have each team preview cleanup by exact resource name. Shared serverless tuned
and comparator deployments remain only while later labs need them. The Managed
Compute base follows the bounded lifecycle above and is deleted after its needed
evaluation, with the original two-hour deadline as the latest planned point.
Participant jobs can be
cancelled if no longer wanted; confirm the terminal status. Update the resource
ledger after confirmed cleanup. The harness processes jobs before files so active
training dependencies are protected
([cleanup contract](../HARNESS_API.md#resource-cleanup)).

T21 confirmed the build's tuned deployment absent at 22:21:43 UTC on
12 December 2026. The remote training-results CSV was also deleted after its
saved copy was verified; the training job, model artifact and local evidence
remain retained ([cleanup receipt](../../evidence/lab00/retention-cleanup.json)).
Use the retained [evaluation screenshots](../images/lab00/README.md) and
[saved API results](../../evidence/lab00/foundry-evaluation.json) for the build
walkthrough. Both remote evaluation runs were confirmed absent at 22:47:17 UTC
on 12 December 2026, and their definition at 22:47:18 UTC
([cleanup receipt](../../evidence/lab00/retention-cleanup.json)). The private
report links are historical references.

The historical [diagnostic script](../../labs/lab00/diagnose_outputs.py) names
the deleted build deployment. A future live diagnostic run needs a redeployment
of the retained artifact under a new named owner and delete-by time, with spend
recorded. Update the script's deployment selection and use a separate output
location before running it, so the saved diagnosis stays intact. The OSS120b
comparator has its own T13 expiry and ownership check
([resource ledger](../../evidence/RESOURCES.md)).
The two uploaded SFT input files were deleted after the job was confirmed
terminal, at 03:42:56 UTC on 11 December. The successful model artifact remains
retained ([cleanup receipt](../../evidence/lab00/training-input-cleanup.json)).

Ask the three self-check questions in the participant guide. Expected ideas:
the same input and output-validation contract makes the pair fair; an interval
including zero yields no significant difference; empty and invalid answers need
diagnostics before interpreting training loss or accuracy.

## Sources

- [Lab 0 retention cleanup](../../evidence/lab00/retention-cleanup.json)
- [Run 1 preserved evidence](../../evidence/lab00/run1/README.md)
- [Superseded preliminary tuned capture](../../evidence/lab00/run2/pre-sdk-audit/README.md)
- [Final transport policy](../../evidence/lab00/run2/transport-policy.json)
- [Diagnostic summary](../../evidence/lab00/diagnosis/summary.json) and [full original-settings capture](../../evidence/lab00/diagnosis/original-settings-responses.json)
- [Run 2 policy](../../evidence/lab00/run2/policy.json), [report](../../evidence/lab00/run2/scorecard.md), and [paired comparison](../../evidence/lab00/run-comparison.json)
- Workshop plan and evidence standard (internal build note omitted)
- [Participant guide](../labs/lab00.md)
- [Harness evaluation definitions](../../harness/EVALUATION.md)
- [Harness API, receipts and cleanup](../HARNESS_API.md)
- [Microsoft Foundry fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [SFT training and monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Deploy a tuned model](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Untuned model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Cloud evaluation from a dataset](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)
- [Model lifecycle](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Recorded base outputs](../../evidence/lab00/base.json) and [tuned outputs](../../evidence/lab00/tuned.json)
- [Training loss telemetry](../../evidence/lab00/training-results/file-a9587aedbb274e438e3f177cd95446a1.csv)
- [Saved-answer cloud evaluation receipt](../../evidence/lab00/foundry-evaluation.json)
