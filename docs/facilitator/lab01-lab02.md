# Labs 1 and 2: facilitator notes

These notes cover Track A and Track B. Follow the participant guides for
[Lab 1](../labs/lab01.md) and [Lab 2](../labs/lab02.md). The implementation plan
and acceptance contract are [PLAN sections 6 and 7](../PLAN.md#6-lab-specifications).
The workshop technical owner maintains the successful model and evaluation
receipts before delivery.

## Readiness and acceptance

| Requirement | Deliverable | Evidence to check before presenting |
|---|---|---|
| Extractors for both tracks | `a-extract`, `b-extract` jobs and deployments | Successful job, returned artifact, ready deployment receipt |
| Coders for both tracks | `a-code`, `b-code` jobs and deployments | Same receipts; one full-label training job per coder |
| Same-model comparison | Untuned `gpt-oss-20b` versus each tuned model | Frozen input, prompt, schema and inference-option hashes match; serving and lineage qualification retained |
| Baseline ladder | Base, `gpt-oss-120b`, frontier, tuned runs | Complete test and realistic sets; comparators remain evaluation only |
| Extraction metrics | Field scores, validity, inventions, abstention and operations view | Actual evaluator definitions, denominators and both dataset types |
| Coding metrics | Accuracy, macro-F1, parent accuracy, invalid codes, recall and gate | Calibration uses validation only; held-out precision and coverage reported |
| Label-space sweep | Available frozen 10/50/150/full subset runs | 100 cases per point, same base/tuned inputs at each point, no fabricated points |
| Four evidence packs | `evidence/lab01/trackA`, `trackB`, `evidence/lab02/trackA`, `trackB` | Scorecard Markdown/HTML, charts, examples, training telemetry, cost/latency, manifest |
| Participant route | Two notebooks and two guides | Review mode executes for both tracks in a clean venv; live calls have separate receipts |
| Workflow handoff | Four retained tuned deployments | Names given to workflow owners, ownership and delete-by in resource ledger |
| Optional RFT demo | Separate preview lane, currently **INCOMPLETE** | Show only after successful training, adapter serving and base/SFT/RFT comparison evidence exist |

Missing evidence means **INCOMPLETE**. A completed training job alone does not
complete the lab. Do not announce an improvement before the frozen comparison
and realistic-set result exist. The workshop accepts **no significant difference**
and regressions as measured outcomes
([evidence rule](../PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)).

## Prepare before the workshop

1. Complete [Module 0](../../setup/README.md) in the mapped environment. Keep
   private connection details only in the ignored `.env`.
2. Validate each frozen pack with `python -m labs.lab01.live validate --pack
   <pack>`. Preserve the data, prompt, schema and taxonomy manifests. Training
   uses only `train.jsonl` and `val.jsonl`.
3. Establish a bounded Managed Compute baseline lifecycle. The current E7 route
   uses untuned `gpt-oss-20b` on Managed Compute, while tuned serving is Global
   Standard. The service version systems differ; base-weight identity and
   runtime/quantization equality remain **UNVERIFIED**
   ([route checks](../../evidence/CHECKS.md),
   [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).
4. Record all paid estimates and resources in
   [SPEND.md](../../evidence/SPEND.md) and [RESOURCES.md](../../evidence/RESOURCES.md).
   Use the project's limits. A configured price is an estimate, not an invoice.
5. Evaluate the base on all four packs before submitting their SFT jobs. Reuse
   a ready comparator deployment while another task owns it. Coordinate its
   retention date before starting a long evaluation.
6. Submit the four Global SFT jobs, preserve their journals, and monitor through
   background jobs that survive the session. Check returned checkpoints; if none are exposed,
   record that and use the successful final artifact. Do not promise completion
   inside the teaching slot ([training and monitoring](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)).
7. Deploy and score the tuned models, render the four packs, inspect all charts,
   and verify that route and realistic-set qualifications stay visible.
8. Run the two notebooks in review mode from a clean venv, once per track. A
   successful offline execution does not certify unexecuted live operations.
   Record those checks separately from actual cloud receipts.

## Facilitator build commands

The shared helper supports all four packs. These are facilitator commands;
participants use their own team-specific harness submission journals instead.

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.live validate --pack a-extract
.\.venv\Scripts\python.exe -m labs.lab01.live submit --pack a-extract
.\.venv\Scripts\python.exe -m labs.lab01.live status --pack a-extract
.\.venv\Scripts\python.exe -m labs.lab01.live deploy --pack a-extract
```

Repeat with `b-extract`, `a-code`, and `b-code`. `submit` validates and uploads the
two permitted splits. It defaults to one epoch for the recorded build. It writes
`training-submit.json`; the returned actual hyperparameters are authoritative.
`deploy` requires a successful saved training result. See the helper for the
current receipt contract ([build helper](../../labs/lab01/live.py)).

Run long monitors and deployment operations under the workshop's background
job runner so they survive closing the terminal. Use
`.\.venv\Scripts\python.exe -m labs.lab01.live monitor --pack a-extract` and retain
the runner's job ID with the training receipt. A later run resumes from that
receipt instead of submitting again. The background runner must respect the
resource's recorded expiry window.

The evaluation module supports `run` and `render` for either lab:

```powershell
.\.venv\Scripts\python.exe -m labs.lab01.evaluate run --pack a-extract --key base --deployment '<base-deployment>' --model-id gpt-oss-20b --model-version '<asset-version>' --serving managed --deployment-receipt '<current-base-receipt>' --splits val,test,realistic --concurrency 1
.\.venv\Scripts\python.exe -m labs.lab01.evaluate render --pack a-extract --training-receipt evidence/lab01/trackA/training-summary.json
```

Replace the placeholders from the actual ready deployment's receipt. Set
`<current-base-receipt>` to its local lifecycle JSON path. The saved build's
complete baseline used `mc6c`, recorded in `outputs/lab01/managed-base-v3.json`.
That deployment and the earlier `mc6a` and `mc6b` attempts are deleted. Use the
saved evidence for review mode; a new live exercise needs its own ready lifecycle
and receipt ([final lifecycle](../../evidence/lab01/managed-base-v3-deployment.json),
[build trace](../T6-IMPLEMENTATION.md#training-admission-11-december-2026-at-1110-utc)). For serverless
roles, use the actual model metadata, `--serving serverless` and
`--incarnation <deployment-generation>`. A deployment name can be reused after
deletion; its generation must therefore be part of the cache identity. Add
`--base-model-id gpt-oss-20b --base-model-version <training-base-version>` for a
tuned artifact. Use the version recorded by its training job, not the serving
artifact version. An optional `--max-cost-usd <cap>` bounds estimated serverless
request costs when a price card is supplied. Add
`--sweep` to the full-list `base` and `tuned` coding runs. A `--limit` call is a
smoke test, not a final evidence pack. The renderer refuses incomplete runs
([evaluation implementation](../../labs/lab01/evaluate.py)).

Keep a record of the managed serving window and how its cost is allocated among
these four packs. Do not charge each pack the whole shared interval and then add
all four figures, or silently price a paid GPU at zero. Report token costs,
amortized hosting, p50/p95 latency and break-even assumptions separately
([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

## Teaching sequence

| Lab | Minutes | Facilitation |
|---|---:|---|
| 1 | 0 to 15 | Open the notebook, choose a track, compare five sources with their labels. |
| 1 | 15 to 35 | Inspect the baseline ladder. Show one schema-valid but incorrect record. |
| 1 | 35 to 50 | Submit participants' jobs; read one status response and loss curve. |
| 1 | 50 to 80 | Score the ready tuned model and inspect field deltas, paired intervals and realistic-set results. |
| 1 | 80 to 105 | Discuss the acceptance gate, review-time assumptions, cost, cleanup and three self-check questions. |
| 2 | 0 to 15 | Inspect full taxonomies and distinguish UNKNOWN from an invented code. |
| 2 | 15 to 35 | Review full-list baselines, submit one full-label training job and use the ready tuned coder. |
| 2 | 35 to 60 | Walk the sweep. Show why Track B has no 150-label point and why different points use different cases. |
| 2 | 60 to 75 | Interpret the validation gate, test precision/coverage, rare-class recall and priced comparison. |
| 2 | 75 to 80 | State the optional RFT lane's status; demonstrate it only when separately verified evidence is ready. |
| 2 | 80 to 90 | Capture a decision, preserve the workflow models and finish the self-check. |

Talk track for a result: "On these frozen synthetic items the paired difference
is X, with interval Y. On the realistic stand-ins it is Z. Those stand-ins are
not human gold. These serving routes may differ in weights, runtime or
quantization. This is what the result supports, and this is what still needs
testing." Fill X, Y and Z only from the actual scorecard.

Do not promise that 99% validation precision will persist on the test set. The
current code-only response schema does not provide a calibrated confidence.
The fixed valid/non-UNKNOWN gate may accept nothing. Report that without lowering
the target after looking at test answers. Even 100 correct out of 100 is not a
statistical guarantee of future 99% precision
([gate implementation](../../labs/lab01/evaluate.py),
[workshop evidence limits](../PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)).


The optional Lab 2 RFT demonstration is **INCOMPLETE** in this build. Its planned
contract uses `gpt-oss-120b`, a deterministic exact-code grader and a Managed
Compute adapter, compared with the base and SFT model
([Lab 2 plan](../PLAN.md#lab-2-uc2-large-taxonomy-coding-90-minutes)). It is a
separate preview workstream, not a result from these SFT notebooks. If it is not
ready, say: "The RFT demonstration is not available in this delivery. We can
explain its grader and serving contract, but we do not have a verified RFT
comparison to show." Do not substitute a reconstructed score or imply the
adapter is ready.

Before live participant calls, assign unique team identifiers and reserve their
budgets. Keep `RERUN_COMPARATORS = False` for teams. The allowance for each team's
new one-epoch training and tuned evaluation is USD 42.50 per pack, plus an
explicit share of any additional GPU/tuned hosting. A facilitator rerun adds
USD 2.50 for OSS120B or USD 25 for frontier per pack. Refer to the
[participant budget table](../labs/lab01.md#1-open-the-notebook-and-select-your-track)
and [ledger](../../evidence/SPEND.md) before enabling those operations. Default
per-run inference caps are not a shared workshop budget manager.

## Known data limitations to say aloud

The extraction packs have 900 training items; the coding packs have 1,000.
Every pack has 100 validation, 300 test and 20 realistic stand-ins. Code produced
the synthetic labels. The stand-ins are AI-written and **not human gold**.
Templated language and repeated taxonomy cues make the synthetic results easier
than a real intake queue
([Track A extraction](../../data/packs/a-extract/README.md),
[Track A coding](../../data/packs/a-code/README.md),
[Track B extraction](../../data/packs/b-extract/README.md),
[Track B coding](../../data/packs/b-code/README.md)).

Track B's commercial-submission schema has no page-reference field. FNOL pages
and complaint quotes are separate schema features. The workflow's supplementary
literal submission spans do not close the plan's tuned page-reference goal.
State that limitation explicitly; closing it requires a new versioned W5
data, schema and training contract
([grounding check](../../evidence/CHECKS.md#t9-track-b-grounding-and-clock-limits)).

The observed tuned-serving parser failures returned no assistant answer. Each
recorded failure remains invalid in the frozen quality and paired denominators;
do not retry it to substitute a better outcome. Read the scorecard's failure
counts with the usage and latency observation counts. Missing usage is not
priced as free, and p50/p95 covers known latency observations only. The ledger
retains uncertain request reservations. Historical reconstructed error records
are labelled and linked to their recovery basis; they are not original complete
API captures ([serving check](../../evidence/CHECKS.md#t6-tuned-serving-parser-check-11-december-2026)).

Sweep points contain 100 examples apiece but use different sets. Interpret the
base/tuned difference at each point; do not claim that a slope proves a causal
effect of label count. The 150-label point exists only for Track A merchant
categories. Track B's largest taxonomy has 121 labels. Smaller subtasks use their
actual supported subsets, as listed in [Lab 2](../labs/lab02.md#4-score-the-tuned-model-and-run-the-label-space-sweep).

## Troubleshooting and fallback

| Symptom | Action and teaching fallback |
|---|---|
| Notebook cannot import `fsi_ft` | Select the clean venv kernel and install the harness editable with `--no-deps`. |
| Frozen hash differs | Stop before paid calls. Restore the intended frozen version or start a separately versioned experiment. |
| Managed base is no longer ready | Read its lifecycle receipt. Use saved evidence for teaching; do not retry the rejected serverless 20B route. |
| New deployment name reuses an old cache | Supply its current incarnation and a new run key. Never alter old provenance fields. |
| Training remains queued | Continue with the successful pre-trained artifact; preserve the participant receipt. |
| No successful tuned artifact exists | Mark the before/after comparison incomplete. Teach the data and baseline steps without inventing a tuned score. |
| Tuned output is empty or invalid | Keep it in the denominator. Read the saved diagnostics before designing a new experiment. |
| HTTP 429 retries exhausted | Start with notebook `EVAL_CONCURRENCY = 1` or CLI `--concurrency 1`; lower a higher setting and resume the original run key/cache after any reported retry interval. The supported integer range is 1 to 32. Keep all unresolved attempt reservations and the frozen request unchanged; never erase the ledger to bypass its cap ([E7 retry exhaustion](../T6-IMPLEMENTATION.md#independent-pack-collection-11-december-2026-at-1345-utc), [quota guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)). |
| Gate accepts zero cases | Report zero coverage and undefined accepted precision. Keep the predeclared 99% target. |
| Missing telemetry or price | Label it unavailable. A schematic curve or fixture rate is not live evidence. |
| Confidence interval spans zero | Report no significant difference, with cost and realistic-set results beside it. |

## Handoff and cleanup

Retain the four tuned deployments for Labs 3A/3B and 3C/3D. Post their names,
successful job IDs, artifact IDs and current delete-by dates to the workflow
owners. Record them in [RESOURCES.md](../../evidence/RESOURCES.md).
Keep account, project, tenant and subscription values out of committed notes.
The Managed Compute baseline has a separate bounded deletion job. End it when
the four base evaluations and two coding sweeps no longer need it, and confirm
deletion rather than merely recording a request.

Participants preview cleanup with `fsi_ft cleanup --name <their-deployment>`.
They execute only when no later exercise needs that deployment. Keep successful
model artifacts needed by workflow labs, but delete unused deployments and
uploaded training inputs when their lifecycle allows it
([harness cleanup](../HARNESS_API.md#resource-cleanup),
[deployment lifecycle](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).

## Sources

- [Quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)
- [Microsoft Foundry SFT](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Deploy tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Workshop plan](../PLAN.md)
- [Route checks](../../evidence/CHECKS.md)
- [Pack provenance](../../data/README.md)
- [Lab 1 participant guide](../labs/lab01.md) and [Lab 2 participant guide](../labs/lab02.md)
