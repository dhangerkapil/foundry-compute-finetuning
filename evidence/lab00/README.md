# Lab 0 live evidence

The latest audited comparison reports **no significant difference**: base
249/300 (83.00%), tuned 251/300 (83.67%). Both use the same frozen prompt and
300 test items, with at most five attempts after an invalid final output.
Read the [run comparison](run-comparison.md) for the paired 95% interval,
fresh first-attempt scores, retry counts and the unchanged original result.
Run 2 measures a different output-validation protocol, not a corrected copy of
run 1 ([run 2 evidence](run2/README.md), [frozen policy](run2/policy.json)).

The [diagnosis](diagnosis/README.md) reproduced an intermittent missing final
answer, often with separate reasoning and a normal stop. The workaround retries
only invalid final outputs and accepts the first valid label even when wrong.
It does not repair the underlying model or service. The cause of each historical
failure and the training-versus-serving attribution remain **UNVERIFIED**.
Always inspect invalid outputs before concluding that fine-tuning helped or hurt.

## Original run 1, preserved unchanged

The original [scorecard](scorecard.md) records **249/300 correct (83.00%) for
the untuned baseline and 214/300 (71.33%) for the tuned model**. The paired
accuracy difference is **−11.67 percentage points, 95% CI [−16.67, −6.33]**.
This is an unfavorable observed difference across serving routes. Underlying
base-weight equivalence is **UNVERIFIED**. Serving runtimes differ and quantization may differ;
the result cannot isolate fine-tuning's effect ([manifest](manifest.json),
[route checks](../CHECKS.md), [independent audit](final-audit.json)).

All 300 frozen items and all 44 invalid tuned outputs remain in the result.
Of the invalid predictions, 36 are empty, seven include explanatory text and
one is the unsupported label `get_virtual_card`. No label-based selective
re-scoring was applied. The original SDK could retry transport errors without
capturing each attempt. There are 16 tuned-only wins and 51 base-only wins
([audit](final-audit.json), [examples](examples.md), [failure breakdown](output-failures.json)).

| Items grouped by the tuned output | Items | Base correct | Tuned correct | Difference in correct answers |
|---|---:|---:|---:|---:|
| Valid label | 256 | 210 | 214 | +4 |
| Invalid output | 44 | 39 | 0 | -39 |
| Full frozen test | 300 | 249 | 214 | -35 |

Invalid outputs account for the net loss. These groups were selected using tuned
answers, so the valid-label subset does not establish improved classification.
The empty answers used 24 to 2,048 completion tokens; one reaches the request
limit. The original tuned cache retained neither finish reasons nor reasoning
content. Their cause is **UNVERIFIED**: token counts alone cannot distinguish a
token limit, missing final-answer content or another failure. The missing fields
cannot be recovered from the saved rows. The full 300-item result remains the
decision evidence ([breakdown with source hashes](output-failures.json),
[original tuned rows](tuned.json)).

Reproduce this diagnostic without cloud calls from the repository root:
`python labs/lab00/analyze_output_failures.py`. It writes only
`output-failures.json`; it does not alter scores or original responses
([script](../../labs/lab00/analyze_output_failures.py)).

## Evidence pack

- [Scorecard](scorecard.md), [HTML report](scorecard.html), and [manifest](manifest.json).
- [Wins and regressions](examples.md), [cost and latency](cost_latency.md),
  [training curves](training.png), and [completed configuration](config.json).
- [Terminal training status](training-status.json), [events](training-events.json),
  [training summary](training-summary.json), and [tuned lineage](tuned-lineage.json).
- [Microsoft Foundry evaluation receipts](foundry-evaluation.json) reproduce
  249 and 214 exact matches from saved predictions, with zero skipped or errored
  rows. These deterministic checks request no new model inference. The paired
  confidence interval is computed locally
  ([saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets),
  [String Checker](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders)).
- [Participant guide](../../docs/labs/lab00.md), [facilitator notes](../../docs/facilitator/lab00-notes.md),
  and [notebook validation](notebook-validation.json).

The [frozen Banking77 sample](../../data/lab00/README.md) has 1,001 training,
200 validation and 300 test items spanning 77 labels. No proprietary comparator
output enters training data. Every evaluation below contains all 300 test items.

| Run | Correct / 300 | Invalid labels | Saved result |
|---|---:|---:|---|
| Untuned gpt-oss-20b, registry asset 10 | 249 | 0 | [base.json](base.json) |
| Tuned gpt-oss-20b, training catalog 11 | 214 | 44 | [tuned.json](tuned.json) |
| gpt-oss-120b, version 1 | 251 | 0 | [oss120b.json](oss120b.json) |
| gpt-6-astra, version 2026-09-03 | 254 | 0 | [frontier.json](frontier.json) |
| MAI-Thinking-1, version 2026-06-01 | 234 | 1 | [mai.json](mai.json) |
| Microsoft-Decision-1.1, version 1 | 247 | 0 | [decision.json](decision.json) |

Comparator point estimates alone do not establish significant differences.
The [Decision companion report](decision-comparator.md) documents its different
choice API and remains separate from the strict chat-options comparison.

## Training and serving

Global SFT job `ftjob-95c693a9b1ce4e969a2004f371869fa8` succeeded. The service
accepted it at 2026-12-11 00:03:45 UTC as `gpt-oss-20b-11`, resolving omitted
hyperparameters to batch size 32, learning-rate multiplier 1.0 and two epochs,
with seed 1655973026 ([submission response](sft-submit.json)).

Fine-tuning started at 00:11:23 UTC, 458 seconds after enqueue including
preprocessing. The success event was at 01:02:10 and `finished_at` was 01:02:32.
Start to success was 3,047 seconds; enqueue to the initial reported finish was
3,527 seconds. A later GET changed `finished_at` to 03:20:13 UTC without an
explanation. Both observations are retained in the [summary](training-summary.json);
they are not treated as an immutable end timestamp or as billed duration.
The CSV's separately reported `train_runtime=344.5198` seconds does not
reconcile to those event intervals. Neither is used as billable GPU time
([summary](training-summary.json), [timings](../TIMINGS.md)).

The job reports 1,047,824 trained tokens; its final event reports
1,261,820 billed training tokens. The latter gives a retail estimate of
USD 4.542552 at the dated USD 3.60 per million rate. Invoice charges remain
unverified ([spend](../SPEND.md), [dated rates](prices.json),
[pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).
The service exposed no alternative checkpoints. The final returned artifact
was selected before test evaluation ([checkpoint response](training-checkpoints.json)).

The exact artifact was deployed as `fsi-lab00-tuned-b77a`, Global Standard,
capacity 100. ARM omits a separate serving-model version. `UNREPORTED` in the
evaluation records that absence; it is not a guessed version or an ARM input
([deployment](tuned-deploy.json), [lineage](tuned-lineage.json),
[deployment guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).
The initial `tuned-arm-error.json` is the expected pre-creation GET-not-found
receipt, followed by successful creation.

Tuned inference cost is estimated at USD 0.02526122. The separate USD 7.20
hosting allocation is a **planned 24-hour window divided across 300 items**,
not observed billed duration or steady-state throughput ([cost report](cost_latency.md)).
T21 confirmed the tuned deployment absent at 22:21:43 UTC on 12 December 2026,
after the original 03:20:19 UTC delete-by. The remote training-results CSV was
deleted at 22:25:40 UTC after its local copy was verified. The training job,
model artifact and saved evidence remain retained ([cleanup receipt](retention-cleanup.json)).
Both remote evaluation runs were confirmed absent at 22:47:17 UTC on
12 December 2026, and their definition at 22:47:18 UTC
([cleanup receipt](retention-cleanup.json)). Use the retained [screenshots](../../docs/images/lab00/README.md)
and [saved API results](foundry-evaluation.json); the private report links are
historical references. Task T13 owns the OSS120b lifecycle
([resource ledger](../RESOURCES.md)).

The historical [diagnostic script](../../labs/lab00/diagnose_outputs.py) still
names the deleted build deployment. Before a future live run, redeploy the
retained artifact with a new named owner and deadline, record spend, and update
the script's deployment selection and output location to preserve this evidence.
`config.template.json` retains the original pre-completion template;
`config.json` contains the completed run and actual training telemetry.

## Comparison qualification

Untuned 20B Global Standard serving was rejected by the live service. The lead
accepted Managed Compute for the baseline and Global Standard for the tuned
model ([route checks](../CHECKS.md),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).
The base is registry asset version `10`; the training service reports catalog
version `11`. Weight equivalence is **UNVERIFIED**. Runtime and quantization may
differ. Every paired interval must carry this qualification and describe an
observed difference across serving routes, without attributing it solely to
fine-tuning. The A100 template exposes `labels/latest`; its concrete version is
also **UNVERIFIED** ([deployment receipt](managed-base-deployment.json)).

The temporary GPU was deleted by the early-cleanup job J83, which confirmed
absence at 00:11:39 UTC on 11 December after scoring. The older lifecycle job
J62 checked again at 00:11:47 and saved `already_absent` in the final receipt.
That status records the second check, not an unexplained disappearance
([cleanup timeline](../TIMINGS.md), [final receipt](managed-base-deployment.json)).
Its measured tokens are usage evidence; the GPU cost is an estimated
USD 1.966388851 for the observed 0.4978199622-hour resource lifetime, not a token
charge ([confirmed lifetime](managed-base-cost.json)). The four comparators consumed an estimated
USD 3.279225450 at dated retail token rates, including two successful Decision
smoke calls outside the scored sample; these are not invoice charges
([spend ledger](../SPEND.md)).

## Hash conventions

The file-byte test hash is
`b773d6e31c06adf89105fb72012af8e9229c7c0adc71124730192100e67a0503`;
the file-byte prompt hash is
`3dda1ad7f80f7ff67efb10a9d55794a7be3c2934a2b6da7ab1b687b8db5ce872`.
Evaluation receipts use canonical JSON hashes of parsed content: test
`d96cf5920ec4d873d8f1652f41738756dfd996a49c5b5da7c151c6bfa6fa9049`, prompt
`00aeb7e514deaf9aea4d6200a79fbc72f05a4af8709a3cc836607b85b89b13b6`.
The [data README](../../data/lab00/README.md) explains why these conventions differ.

## Sources

- [Retention cleanup receipt](retention-cleanup.json)
- [Run comparison](run-comparison.md), [run 2](run2/README.md), and [output diagnosis](diagnosis/README.md)
- [Frozen data and licence](../../data/lab00/README.md)
- [Model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Managed Compute deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Training response](sft-submit.json), [live status](training-status.json), and [V2 admission/cancellation](v2-v2.json)
- [Dated prices](prices.json), [spend](../SPEND.md), [timings](../TIMINGS.md), and [resources](../RESOURCES.md)
- [Saved-output failure breakdown](output-failures.json) and [reproduction script](../../labs/lab00/analyze_output_failures.py)
