# Workshop spend ledger

## T6 Labs 1 and 2 pre-operation allowances, 11 December 2026 UTC

These are conservative planning bounds, not invoices. All paid operations use
the frozen packs and receipts under `evidence/lab01` and `evidence/lab02`.
One epoch per full pack is fixed before evaluation. Rates come from the dated
[Lab 0 rate card](lab00/prices.json); invoice and tier mapping remain unverified.

| Operation | Owner | USD allowance | State |
|---|---|---:|---|
| Fresh untuned 20B Managed Compute lifecycle, at most 8 A100 GPUs for 2 hours; expected one GPU, stop if allocation exceeds bound | T6 | 63.20 | Three one-GPU attempts deleted; combined lifetime estimate USD 13.248088, reconciled below |
| Global SFT a-extract, one epoch | T6 | 40.00 | Succeeded; [terminal billing telemetry](lab01/trackA/training-summary.json) estimates USD 3.9720456; invoice unverified |
| Global SFT a-code, one epoch | T6 | 40.00 | Succeeded; [terminal billing telemetry](lab02/trackA/training-summary.json) estimates USD 7.6539744; invoice unverified |
| Global SFT b-extract, one epoch | T6 | 40.00 | Succeeded; [terminal billing telemetry](lab01/trackB/training-summary.json) estimates USD 3.4014780; invoice unverified |
| Global SFT b-code, one epoch | T6 | 40.00 | Succeeded; [terminal billing telemetry](lab02/trackB/training-summary.json) estimates USD 7.0794576; invoice unverified |
| Existing frontier comparator, four packs, val/test/realistic only | T6 | 100.00 | Evaluation only; USD25 per-pack guard, raised before significant inference because each response permits 4096 output tokens |
| Existing OSS120B comparator, four packs, val/test/realistic only | T6 | 10.00 | Completed; evaluation-only usage and uncertain attempts reconciled below |
| Four tuned evaluations including coding sweeps | T6 | 10.00 | Completed; USD 0.81936011 known estimate plus retained ceilings, reconciled below |
| Four tuned deployments, initial handoff and T78 retention, at USD 0.30/hour each ([dated rate](lab00/prices.json)) | T35 | 57.197504 | Deleted; replaces USD 57.60 bound, releases USD 0.402496. Includes delayed cleanup after Q48 release; [reconciliation](#t35-completed-deployment-cleanup-13-december-2026) |
| Cancelled pre-guard comparator attempts J212/J214 with no returned usage | T6 | 12.25 | Conservative uncertainty allowance: USD12 frontier and USD0.25 OSS120B; cached successes are counted by resumed ledgers, not twice |

Historical totals before T35's additional USD 28.80 retention correction:
T6 allowance: USD **384.25**. Added to the earlier conservative T1/T3/T5
envelope of USD 186.20 and T8's USD 0.25 gives USD **570.70**, below the
USD 600 soft cap. No single operation is estimated above USD 150. Allowances
must not be added again as actual charges. Reconcile usage and release unused
allowances after completion. GPU hosting is lifetime billing, not token billing
([Managed Compute price source](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

The pre-guard comparator jobs were stopped before their first20-row progress
message. Unreturned requests cannot be priced from cached responses. The
uncertainty allowance covers up to8 concurrent requests and the old client's
initial request plus3 SDK retries. It is not measured usage. Guarded resumes
disable implicit retries and persist each reservation before sending a request;
an unresolved attempt keeps its conservative token ceiling reserved.

The first T6 baseline incarnation was confirmed deleted at 08:09:40 UTC. Its
observed 0.5501838294-hour lifetime at one A100 gives a retail estimate of
**USD 2.1732261263**, including provisioning and cleanup time. The replacement
is capped at one A100 and requests cleanup after two hours, planned at
**USD 7.90**, with fixed expiry 10:14:17 UTC. These two planned lifecycle
windows had a request-time estimate of USD 10.0732261263 and remain inside the original USD 63.20
baseline allowance; they are not new allowances. Actual invoice charges remain
unverified. Reconcile any deletion delay from the final absence receipt
([interruption and cost receipt](lab01/interrupted-baseline.json),
[replacement receipt](lab01/managed-base-v2-deployment.json),
[dated GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)).

### T6 comparator reconciliation, 11 December 2026 at 08:35 UTC

All eight comparator runs completed with 420 frozen rows each. J235 independently
matched the saved request/response caches, deployment inventory, token usage and
reservation ledgers. It made no model calls
([reconciliation receipt](lab01/comparator-progress.json),
[dated rate card](lab00/prices.json)).

| Comparator | Saved calls | Input tokens | Output tokens | Successful-use estimate USD | Unresolved guarded reserve USD |
|---|---:|---:|---:|---:|---:|
| Frontier | 1,680 | 2,204,765 | 105,880 | 27.34165000 | 0 |
| OSS120B | 1,680 | 2,312,285 | 563,157 | 0.68473695 | 0.00650100 |
| Total | 3,360 | 4,517,050 | 669,037 | **28.02638695** | **0.00650100** |

The successful-use estimate uses the dated uncached-input rates. Cache-write
charges, service tier mapping and invoiced charges remain unverified. The two
unresolved guarded attempts retain their full ceilings; their charge is not
asserted to be zero ([rate limitations and attempt counts](lab01/comparator-progress.json),
[pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).

Replace the original USD 110 comparator allowance with USD 28.03288795 of
successful-use estimates and retained reservations. Release USD 81.96711205 of
unused allowance. The separate USD 12.25 pre-guard uncertainty allowance stays
in force and is excluded from these measured-use totals. With every other
allowance unchanged, the current conservative project envelope is
**USD 488.74**, rounded up from USD 488.73288795. This replaces USD 570.70 above;
it is neither an invoice total nor an additional charge. Baseline hosting,
training and tuned serving remain separately reserved.

### T6 third baseline creation reservation, 11 December 2026 at 10:17 UTC

The second baseline was confirmed deleted at 10:16:58 UTC. Its observed lifetime
estimate is **USD 8.076591**, including deletion confirmation after the original
deadline. Together, mc6a and mc6b cost an estimated **USD 10.249817**. The earlier
USD 7.90 figure was a planned window, not the final observed lifetime.

Following lead answer Q16, the recovery may create `fsi-lab01-base-mc6c` with
one A100 and a fixed 7,200-second (two-hour) maximum, replacing the proposed
65-minute reservation. Delete early when the complete gate permits it.
The deadline estimate is **USD 7.90**, using the existing USD 3.95/hour
[dated GPU rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/).
Retain USD 0.658334 for up to ten minutes of deletion confirmation, giving a
rounded **USD 8.56** operation estimate. Record actual observed lifetime after
cleanup; these figures are not invoice totals.

This reservation uses the original USD 63.20 T6 baseline allowance. It does not
increase the project envelope or any training allowance. The first creation
cost estimate was USD 2.173226; the second creation's final lifetime is reconciled
below by the pipeline. No new deployment starts until that second creation is
confirmed absent. Preserve its response caches and repeat all required baselines
under the new creation (recovery plan (internal build note omitted)).

## T5 Lab 4 allowances and reconciliation, 11 December 2026 UTC

The pre-operation allowance was USD 155.08. The table retains that history and
records the final disposition. The [dated rate card](lab04/prices.json) verifies
tuned token rates of USD 0.20 input / 1.20 output per million and hosting at
USD 0.36/hour. Developer USD 40 and Global USD 80 per job-hour are dated T4
planning rates; the T5 Retail API refresh returned HTTP 429, so refreshed
training rates remain **UNVERIFIED**
([pricing research](lab04/research.md), [Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)).

| Operation | Owner | Original USD allowance | Final state and accounting | Receipt |
|---|---|---:|---|---|
| V3 Developer admission, grader validation/runs and score-model diagnostics | T5 | 10.00 | Includes J143 current-source revalidation; conservative allowance retained pending invoice reconciliation, actual charge unknown | [V3](lab04/v3-developer-tier-wire.json), [historical Python](lab04/python-runtime-final-grader-check.json), [current Python](lab04/python-runtime-revision-1-2-0-grader-check.json), [score diagnostic](lab04/score-runtime-grader-check.json) |
| Full MAI Developer RFT, at most three job-hours | T5 | 120.00 | Not submitted; serving blocker; allowance released | [Blocker](lab04/blocker.json) |
| Score-model tokens for full RFT fallback | T5 | 15.00 | Not used; Python admitted; allowance released | [Admission](lab04/v3-developer-tier-wire.json) |
| Untuned MAI heldout and validation inference | T5 | 3.00 | No inference; both deployment requests rejected; allowance released | [GlobalStandard](lab04/base-arm-error.json), [DeveloperTier](lab04/base-developer-arm-error.json) |
| Existing frontier reference, heldout inference only | T5 | 3.00 | Not run; allowance released | [Evidence status](lab04/README.md) |
| Tuned MAI heldout inference | T5 | 3.00 | No tuned model; allowance released | [Blocker](lab04/blocker.json) |
| Tuned hosting, at most three hours | T5 | 1.08 | No deployment created; allowance released | [Resources](RESOURCES.md) |

The single accepted ten-row probe was cancelled on the first request. The first
response reports one second between service creation and finish; the later GET
reports three seconds. `trained_tokens` remains null. Those timestamps are not
billable job-hours, and a null token count is not proof of a zero charge
([creation/cancellation](lab04/v3-developer-tier-wire.json),
[final GET and deletion](lab04/inputs-final-cleanup-files.json)). Earlier job
requests were rejected before admission. Standalone Python grader calls and
the two HTTP 500 score-model runs did not return billable usage. Their unknown
charge is covered by the conservative USD 10 diagnostic allowance, not asserted
to be zero. J143 repeated only source validation and two one-task Python runtime
calls for revision 1.2.0 on 11 December 2026 UTC. Its incremental planning
estimate is USD 0.10, included within the existing USD 10 diagnostic
allowance, with actual billed usage unavailable. No training job, uploaded file
or deployment was created by those calls. J144 read only the feature inventory;
its estimate is USD 0.00. All 12 earlier uploaded files are deleted; no T5 hosting
resource was created.

USD 145.08 of the original T5 allowance is unused and released. The remaining
USD 10 is an accounting allowance, not measured spend. The historical combined
T1/T3/T5 planning envelope was USD 331.28; after releasing unused T5 allowances
it is USD 186.20 using the earlier conservative T1/T3 allowances. These planning
figures do not add to measured-use estimates below as a second charge. No
operation was estimated above USD 150 and no full-run spending is authorized by this
reconciliation. Recheck rates and reserve funds before resuming paid work.

Amounts below are estimates, not invoices. T1 creates no paid resource. Its only
paid operation was five short inference requests against the existing
comparison deployment. The allowance below is deliberately a planning estimate:
the public [Azure OpenAI price page](https://azure.microsoft.com/pricing/details/azure-openai/)
returned unpopulated token prices when checked on 10 December 2026. Actual rates
and the invoice total remain UNVERIFIED. The live receipt records exact usage.

| Operation | Owner | USD estimate | State | Receipt |
|---|---|---:|---|---|
| T1 chat request 1, existing deployment | T1 | 0.20 | Completed; 14 input + 4 output tokens | [Request 1](t1-smoke.json) |
| T1 chat request 2, existing deployment | T1 | 0.20 | Completed; 14 input + 4 output tokens | [Request 2](t1-smoke.json) |
| T1 chat request 3, existing deployment | T1 | 0.20 | Completed; 14 input + 4 output tokens | [Request 3](t1-smoke.json) |
| T1 chat request 4, existing deployment | T1 | 0.20 | Completed; 14 input + 4 output tokens | [Request 4](t1-smoke.json) |
| T1 chat request 5, existing deployment | T1 | 0.20 | Completed; 14 input + 4 output tokens | [Request 5](t1-smoke.json) |

The USD 1.00 allowance is divided evenly above for accounting. It is not a quoted
token rate or a measured invoice charge. The [live receipt](t1-smoke.json) records
70 prompt tokens and 20 completion tokens. The earlier J8 attempt failed during
local client construction before any HTTP request; it incurred no inference call.

Sources: [Azure OpenAI pricing](https://azure.microsoft.com/pricing/details/azure-openai/),
workshop spend rules (internal build note omitted).

## T3 Lab 0 preflight allowances

Recorded before paid work on 10 December 2026. These are conservative USD planning
allowances, not quoted rates or invoices. The dated [rate card](lab00/prices.json)
and [source research](lab00/research.md) now support the measured-use estimates
below. Keep the historical allowances separate from those estimates. Training
and hosting still require their own receipts
([fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

| Operation | Owner | USD estimate | State | Receipt |
|---|---|---:|---|---|
| Base gpt-oss-20b, original serverless route | T3 | 3.00 | Rejected before creation; unused allowance, replaced by Managed Compute below | [ARM response](lab00/base-arm-error.json) |
| Global SFT, 1,001 train and 200 validation rows, service defaults | T3 | 40.00 | Succeeded. 1,047,824 trained tokens; service event reports 1,261,820 billed training tokens. Retail estimate USD 4.542552 | [Submission](lab00/sft-submit.json), [reconciliation](lab00/training-summary.json) |
| Tuned gpt-oss-20b, same 300 frozen test items | T3 | 3.00 | Completed; 300 calls, token estimate USD 0.02526122 | [Receipt](lab00/tuned.json) |
| gpt-oss-120b comparator, 300 items | T3 | 5.00 | Completed; measured-use estimate below | [Full evaluation](lab00/oss120b.json) |
| Existing frontier comparator, 300 items | T3 | 35.00 | Completed; allowance was raised before calls after rate verification | [Full evaluation](lab00/frontier.json) |
| MAI-Thinking-1 comparator, 300 items | T3 | 8.00 | Completed after rate-limit recovery; measured-use estimate below | [Full evaluation](lab00/mai.json) |
| Microsoft-Decision-1.1 comparator, 300 items | T3 | 5.00 | Completed; 302 successful calls including two parse-failed smoke calls | [Full evaluation](lab00/decision.json), [all API receipts](lab00/decision-api-receipts.json.gz) |
| Ten-row gpt-4.1-mini V2 job, cancel immediately on acceptance | T3 | 1.00 | Accepted and cancelled on first request; uploaded file deleted; trained tokens null, invoice unverified | [Exact responses](lab00/v2-v2.json), [cleanup](lab00/v2-cleanup.json) |
| Completed Lab 0 tuned hosting through confirmed deletion | T3 / T21 | 12.90753802 | Replaces the initial USD 12 allowance; lifetime estimate, final invoice unverified | [cleanup receipt](lab00/retention-cleanup.json) |
| Untuned 20B Managed Compute baseline, one instance, at most eight A100 GPUs for two hours | T3 | 63.20 | Full 300-row baseline saved; one GPU; confirmed absent at 00:11:47 UTC, 11 December. Final lifetime retail estimate USD 1.966388851 | [Deployment receipt](lab00/managed-base-deployment.json), [cost receipt](lab00/managed-base-cost.json) |

T3 historical planned allowances total USD 175.20, including the unused USD 3.00
serverless allowance. Including the T1 allowance, this conservative planning
total is USD 176.20, below the USD 600 soft cap (internal build note omitted).
Every single planned operation is below USD 150. Unused allowances are not actual spend.

Managed Compute uses the verified Global A100 rate of USD 3.95 per GPU-hour
([rate source](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)).
The initial eight-GPU bound reserved 8 × 2 × 3.95 = USD 63.20. The actual
[allocation receipt](lab00/managed-base-deployment.json) reports one A100 80 GB,
so the observed allocation is USD 3.95/hour, or USD 7.90 for two hours at that
unchanged count. Provisioning and idle time must be included when reconciling
the lifecycle. Deletion was requested at 00:02:50 UTC and confirmed absent at
00:11:47 UTC on 11 December, before its 01:41:29 delete-by. The observed window
from creation request to confirmed absence is 0.4978199622 hours, estimated at
USD 1.9663888508. Billing granularity, invoiced duration and actual billed cost
remain unverified ([final lifetime calculation](lab00/managed-base-cost.json)).
Allocating that entire lifetime to these 300 items gives USD 6.554629503 per
1,000 items for this experiment only. It is not a steady-state serving rate or
a token-price comparison.

## T3 completed comparator usage, 10 December 2026

These estimates multiply measured token counts by the dated rates. They are not
invoice charges. All four score files contain 300 rows and 300 usage observations.
Each successful two-row smoke result was reused from cache in its full evaluation,
so it is included once in the scored totals. See the [timing record](TIMINGS.md)
for retries and resumed runs.

| Operation | Successful calls accounted | Input tokens | Output tokens | USD estimate | Dated rate and receipt |
|---|---:|---:|---:|---:|---|
| gpt-oss-120b, version 1 | 300 | 154,886 | 27,473 | 0.039716700 | USD 0.15 input / 0.60 output per million; [rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/), [usage](lab00/oss120b.json) |
| gpt-6-astra, version 2026-09-03 | 300 | 135,686 | 6,591 | 1.686410000 | USD 10 input / 50 output per million; [rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/), [usage](lab00/frontier.json) |
| MAI-Thinking-1, version 2026-06-01 | 300 | 135,686 | 157,770 | 1.533532000 | USD 2 input / 8 output per million; [rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/), [usage](lab00/mai.json) |
| Microsoft-Decision-1.1, version 1, scored calls | 300 | 462,498 | 300 | 0.019437516 | USD 0.042 per million reported tokens; [rate](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27Microsoft%20Decision%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27), [usage](lab00/decision.json) |
| Microsoft-Decision-1.1, successful responses before smoke parsing failed | 2 | 3,075 | 2 | 0.000129234 | Same Decision rate; [raw API receipts](lab00/decision-api-receipts.json.gz), first two HTTP 200 responses |
| Completed comparator subtotal | 1,202 | 891,831 | 192,136 | **3.279225450** | Recorded successful usage only |

Decision's append-only request history contains 322 attempts: 302 HTTP 200
responses and 20 HTTP 429 responses. Every successful response reports usage.
The first two successes occurred at 23:35:05 and 23:35:06 UTC in J53; the local
parser failed after the service had answered. They consumed 3,077 total tokens
and are charged to the estimate above even though they are not scored twice.
All 302 successes total 465,573 input and 302 output tokens, estimated at
USD 0.019566750. The sanitized [API receipt copy](lab00/decision-api-receipts.json.gz)
preserves the raw bodies; the local source is `outputs/lab00/decision-requests.jsonl`.
The 429 responses report no usage. Their unreported billing is not asserted to be zero.

MAI's failed full run retained its successful responses. J57 reused those responses
and completed the remaining rows after the deployment was scaled; no subset score
or selected-output retry is reported. Its one invalid output remains in the
300-row denominator. SDK retries are included in recorded request latency, but
unsuccessful attempts without returned usage cannot be priced from these files.
For MAI and the frontier model, all input is priced at the uncached rate; cache
discounts and any separate cache-write meters are not reconciled
([rate-card limitations](lab00/prices.json)).

Completed comparator estimates plus the unchanged T1 USD 1.00 planning allowance
give a **cumulative recorded estimate of USD 4.279225450**. This combines measured
comparator usage with a T1 allowance; it is not an invoice total. It excludes the
then-pending Managed Compute lifecycle, V2 charge with null trained tokens,
and SFT, tuned inference and hosting. This historical subtotal is superseded below. Their allowances remain above and must
not be added a second time as completed spend. V2's job remains `cancelled` and
its uploaded file is confirmed `deleted` in the [cleanup receipt](lab00/v2-cleanup.json).

Sources: [dated rate card](lab00/prices.json), [pricing research](lab00/research.md),
[comparator timings](TIMINGS.md), [resource ledger](RESOURCES.md).

Adding the finalized GPU lifetime estimate gives USD **5.245614301** for completed
T3 comparator and baseline operations, or USD **6.245614301** including the
unchanged T1 allowance. This historical subtotal excludes V2's unknown charge,
SFT, tuned inference and hosting; the completed totals appear below and their planning allowances are not
completed spend. The GPU lease was released after J83 and J62 confirmed absence.

## T3 completed Global SFT, 11 December 2026

The [terminal status](lab00/training-status.json) reports 1,047,824 trained tokens.
The [final event](lab00/training-events.json) separately says
`Training tokens billed: 1261820`. The estimate uses that explicit billed count:
1,261,820 / 1,000,000 × USD 3.60 = **USD 4.542552**, within the original USD 40
allowance. The difference between the two service counts is retained, not
explained by an assumption. Actual invoice charges and the rate's service-tier
mapping remain unverified ([dated rate](lab00/prices.json),
[pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/),
[reconciliation](lab00/training-summary.json)).

Completed T3 baseline, comparators and training now total an estimated
**USD 9.788166301**. Including the unchanged T1 allowance gives USD 10.788166301.
This intermediate subtotal precedes tuned inference. V2's unknown charge and
tuned hosting remain separate. The planned first 24 hours of tuned hosting
are USD 7.20 at the dated USD 0.30/hour
rate, within the original USD 12 allowance. Allocating all 24 hours to the 300
evaluation items is an explicit conservative scenario, not observed billing or
a steady-state throughput assumption ([cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

For the optional Microsoft Foundry comparison, reserve USD 1.00 before creation
for two deterministic exact-match evaluation runs over saved predictions. No
model inference or model grader was requested. The allowance covers any
unreported service charge; it is not a claim that the service is free
([saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets),
[String Checker](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders)).

## T3 final inference reconciliation, 11 December 2026

The [tuned run](lab00/tuned.json) contains 300 requests, 154,886 input tokens
and 48,064 output tokens. The dated USD 0.07 input / 0.30 output per million
rates produce **USD 0.02526122** of estimated token cost
([dated rate card](lab00/prices.json), [pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).
Completed T3 baseline, comparators, SFT and tuned inference therefore total
**USD 9.813427521**. Including the unchanged T1 USD 1.00 allowance gives
USD 10.813427521. These are estimates, not invoice totals.

The planned tuned hosting window remains separate: 24 hours × USD 0.30 =
**USD 7.20**. Allocating all of it to this 300-item experiment gives a scenario
total of USD 7.22526122 for tuned inference plus hosting, or USD 24.08420407
per 1,000 items. This is neither elapsed billed duration nor a steady-state
serving rate. T21 reconciles the completed lifecycle below; this scenario is unchanged
([cost report](lab00/cost_latency.md), [resources](RESOURCES.md),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

T21 confirmed deployment absence at 2026-12-12T22:21:43Z. Its service creation
was 2026-12-11T03:20:12.5437752Z: 43.0251267292 hours at USD 0.30/hour gives
**USD 12.90753802**, replacing the hosting allowance in the table above.
That is **USD 5.70753802 above the USD 7.20 scenario** and **USD 0.90753802 above
the original USD 12 allowance**. The initial delete-by was missed by 19.0233 hours;
no retrospective extension is claimed. This is elapsed-lifetime arithmetic,
not a final invoice ([cleanup receipt](lab00/retention-cleanup.json),
[dated rate](lab00/prices.json), [pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).

Both optional deterministic cloud evaluations completed with no model usage
reported. Keep their prior USD 1.00 allowance pending invoice reconciliation;
zero model usage does not establish zero service cost
([receipts](lab00/foundry-evaluation.json)). V2's unknown charge and T5's
separate diagnostic allowance remain outside T3's completed measured-use estimate.

Sources: [dated rate card](lab00/prices.json), [retail pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management),
and the inline service receipts above.

## T8 Lab 3A and 3B provisional workflow runs, 11 December 2026 UTC

| Operation | Owner | USD estimate | Accounting | Receipt |
|---|---|---:|---|---|
| Provisional end-to-end runs, 3A (109 cases) and 3B (106 cases), extract and code steps on the existing gpt-oss-120b Global Standard deployment `fsi-lab00-oss120b-b77a` (created by T3; no new resource) | T8 | 0.17 | 468,529 input and 171,760 output tokens measured over 431 calls (one HTTP 429 failure retried) at USD 0.15 and USD 0.60 per million (dated retail estimate in [prices.json](lab00/prices.json)); round up to a USD 0.25 allowance pending invoice reconciliation | [3A summary](lab03a/provisional-oss120b/summary.json), [3B summary](lab03b/provisional-oss120b/summary.json) |

T8 created no deployment, file or job, and needs `fsi-lab00-oss120b-b77a` no
longer. The base-versus-tuned runs used the T6 Track A deployments; T8
finished calling them at 14:57 UTC on 11 December and needs no further call.

| Operation | Owner | USD estimate | Accounting | Receipt |
|---|---|---:|---|---|
| Untuned base runs, 3A (218 calls) and 3B (212 calls), on the T6 Managed Compute deployment `fsi-lab01-base-mc6b` (one A100; no new resource) | T6 (charged), T8 (share) | 0.00 added | Billed by the GPU hour inside the T6 replacement lifetime above, so not added again. Busy-time share for the T8 cost-per-case evidence: 3A 169 s (USD 0.185) and 3B 190 s (USD 0.208) at USD 3.95 per GPU-hour, 0 call errors | [handoff receipt](lab01/workflow-baseline-handoff.json), [3A summary](lab03a/base/summary.json), [3B summary](lab03b/base/summary.json) |
| Repeat check `base-mc6c`, 3A (218 calls, job J279) and 3B (212 calls, job J280), on the T6 Managed Compute deployment `fsi-lab01-base-mc6c` (one A100; no new resource) | T6 (charged), T8 (share) | 0.00 added | Billed by the GPU hour inside the mc6c lifetime (USD 3.00, T6 entry below), so not added again. Busy-time share for the T8 repeat evidence: 3A 129 s (USD 0.142) and 3B 163 s (USD 0.179) at USD 3.95 per GPU-hour; the labs ran together for 129 s, counted in both; 0 call errors | [handoff receipt](lab01/workflow-baseline-handoff-mc6c.json), [3A summary](lab03a/base-mc6c/summary.json), [3B summary](lab03b/base-mc6c/summary.json) |
| Tuned runs `tuned`, 3A (218 calls, job J405) and 3B (212 calls, job J406), on the T6 Global Standard deployments `fsi-lab01-a-extract-6a01` and `fsi-lab02-a-code-6a01` (no new resource). The mixed runs `tuned-extract-only` and `tuned-code-only` reuse these answers and the `base` answers, with no extra call | T8 (tokens), T6 (hosting) | 0.10 | 468,529 input and 216,039 output tokens over 430 calls at USD 0.07 and USD 0.30 per million (dated retail estimate in [prices.json](lab00/prices.json)): USD 0.098; round up to a USD 0.15 allowance pending invoice reconciliation. Hosting at USD 0.30 per hour per deployment is billed inside the T6 deployment lifetimes, so not added again. Busy-time share for the T8 evidence: 3A 320 s (USD 0.027), 3B 359 s (USD 0.030); 0 call errors | [3A summary](lab03a/tuned/summary.json), [3B summary](lab03b/tuned/summary.json) |

## T7 Lab 5 serving checks, 11 December 2026 UTC

| Operation | Owner | USD estimate | Accounting | Receipt |
|---|---|---:|---|---|
| Three short calls to the existing untuned gpt-oss-120b Global Standard deployment `fsi-lab00-oss120b-b77a` (created by T3; no new resource) | T7 | 0.00025 | 355 input and 328 output tokens at USD 0.15 and USD 0.60 per million (dated retail estimate in [prices.json](lab00/prices.json)); round up to a USD 0.01 allowance pending invoice reconciliation | [call receipt](lab05/base-call.json) |
| Check V4: read-only ARM GETs for Managed Compute quota, capacity, deployments and catalog | T7 | 0.00 | Read operations are not billed; zero mutations | [V4 receipt](lab05/v4-managed-compute.json) |

T7 created no deployment, file, job or other resource, and holds no lease on any
GPU. The `gpt-oss-120b` Managed Compute demo was not run; its portal deployment
form was inspected and cancelled. A future run of that demo would add at most
USD 15.80 (2 x A100 at USD 3.95 per GPU-hour for at most 2 hours), to be logged here
before it starts ([portal estimate](../docs/images/lab05/03-managed-compute-120b-wizard.png)).


<!-- pipeline-cleanup:e672e84403ad5265684c4fe4c99c7c22f2d98713f25a88f9ce1649ac409ec748 -->
Pipeline cleanup for `fsi-lab01-base-mc6b`: deleted at 2026-12-11T10:16:58.704456+00:00. Estimated hosting through confirmed absence: USD 8.076591 (2.044707 hours at USD 3.950000/hour). This is a time-based estimate, not an invoice total. This reconciles its existing allowance and adds no new operation allowance. [Lifecycle receipt](lab01/managed-base-v2-deployment.json); [admission or failure receipt](lab01/sft-admission-gate.json).


<!-- t6-workflow-repeat-mc6c -->
## T6 workflow repeat on mc6c, 11 December 2026

Plan 218 Lab 3A and 212 Lab 3B calls on the existing one-A100 baseline.
There is USD 0.00 of additional allowance: these calls use the same bounded
GPU lifetime already reserved above. T6 records the full hosting estimate;
T8 will record a workload share for its separate repeat evidence. Preserve
the original mc6b comparison baseline. No new deployment is created
([current lifecycle](lab01/managed-base-v3-deployment.json)).


<!-- pipeline-cleanup:24583841b2381098fff76ba989bb9b52e737b0870cb6adfa098192d9481b5a64 -->
Pipeline cleanup for `fsi-lab01-base-mc6c`: deleted at 2026-12-11T11:08:42.646721+00:00. Estimated hosting through confirmed absence: USD 2.998271 (0.759056 hours at USD 3.950000/hour). This is a time-based estimate, not an invoice total. This reconciles its existing allowance and adds no new operation allowance. [Lifecycle receipt](lab01/managed-base-v3-deployment.json); [admission or failure receipt](lab01/sft-admission-gate.json).


## T9 Track B workflow allowance, 11 December 2026 UTC

One new untuned gpt-oss-20b baseline `fsi-lab03-base-mc9a`, at most one A100
for two hours, has a USD 7.90 lifetime estimate plus USD 0.66 for up to ten
minutes of deletion confirmation, rounded to **USD 8.56**. Delete as soon as
3C and 3D finish. The existing untuned OSS120B deployment supplies the fixed
prompted appetite step and optional prompted comparator, with a separate
**USD 3.00** inference allowance including retries. No training is submitted.
Rates are estimates from the [test-subscription GPU check](CHECKS.md#portal-checks) and
[dated token rate card](lab00/prices.json), not invoices.

These USD 11.56 of new allowances raise the last conservative USD 488.74
project envelope to **USD 500.30**, before releasing unused prior hosting
allowances. It remains below the USD 600 soft cap. Neither operation exceeds
USD 150. T9 owns the baseline lifecycle and records its resource and cleanup
receipt in `lab03c/managed-base-deployment.json`. Undo: delete only this owned
deployment with the same lifecycle receipt. No existing deployment is deleted.


<!-- t9-saved-response-evaluation -->
## T9 saved-response evaluation allowance, 11 December 2026 UTC

Reserve **USD 1.00** for deterministic saved-response evaluations of the 3C
and 3D base and base-repeat snapshots in Microsoft Foundry. These use
`string_check` equality on canonical workflow projections, with no new model
inference. The earlier Lab 0 route reported no model usage, which does not
establish zero service cost ([Lab 0 receipt](lab00/foundry-evaluation.json),
[cloud evaluation API](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets),
[string-check grader](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders)).

This increases the conservative project allowance envelope from USD 500.30
to **USD 501.30**, before releasing unused prior allowances. T9 owns the
receipt-journalled evaluation definitions and runs. No deployment is created.
Undo: delete only the evaluation IDs recorded by the T9 adapter. Actual invoice
charges remain UNVERIFIED; keep this allowance until reconciled.


<!-- t9-mc9a-reconciled -->
## T9 completed base and repeat runs, 11 December 2026 UTC

The four original phases made **1,184 calls** across **512 case evaluations**,
with zero call errors. Deletion was requested immediately after the last phase
and confirmed at **2026-12-11T12:14:50.331192+00:00**. The one-A100 baseline existed for
**2483.345339 seconds**, measured conservatively from the local
creation receipt through confirmed absence. At the dated USD 3.95/hour estimate,
its full hosting estimate is **USD 2.724781691**
([lifecycle](lab03c/managed-base-deployment.json),
[allocation receipt](lab03c/cost-allocation.json),
[rate evidence](CHECKS.md#portal-checks)).

The two 3D samples include 160 prompted appetite calls on the existing untuned
OSS120B deployment. Recorded input/output tokens cost an estimated
**USD 0.085948800** using the
[dated rate card](lab00/prices.json). The combined observed-use estimate is
**USD 2.810730491**, replacing the T9 USD 11.56 hosting and
inference allowance. It is not an invoice or a measured billing total.
The separate USD 1.00 saved-response evaluation allowance remains reserved.

Full hosting, including provisioning, idle time and deletion, is allocated
across the four sequential phases in proportion to their observed wall seconds.
This is a workshop costing scenario, not per-step GPU occupancy. Each lab's
report then allocates its share by case and hourly-call count. Offline rescoring
made no Azure calls and preserved every original call-cache byte. Those shares
are not added to this ledger again ([phase times](lab03c/live-phases.json),
[allocation and cache hashes](lab03c/cost-allocation.json)).


<!-- t9-evaluation-completed -->
Both deterministic saved-response comparisons completed in Microsoft Foundry:
eight runs scored all 512 saved rows, with exact local metric parity, zero
errors/skips and no model usage reported. The USD 1.00 service allowance remains
reserved because empty model usage is not an invoice. Four evaluation
definitions and eight runs are recorded under T9 for the W5 comparison, with
fixed expiry 2026-12-17T06:12:00Z; no new deployment was created
([3C receipt](lab03c/foundry-evaluation.json),
[3D receipt](lab03d/foundry-evaluation.json), [resource registry](RESOURCES.md)).

<!-- t6-saved-response-evaluation -->
## T6 saved-response comparison allowance, 11 December 2026 UTC

Reserve **USD 8.00** before service creation for deterministic saved-response
comparisons of the four pattern packs. Each pack has test and realistic splits,
with base and tuned runs, giving at most 16 runs. The allowance is USD 1.00 per
paired split and is a conservative planning estimate, not a quoted service fee.
No model inference or model grader is requested. Prior workshop runs reported
no model usage, which does not establish zero service cost
([prior comparison receipts](lab03c/foundry-evaluation.json),
[cloud evaluation API](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets),
[string-check grader](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders)).

Adding this allowance to the last conservative USD 501.30 envelope gives
**USD 509.30** before releasing unused prior allowances. It stays below the
USD 600 soft cap and no operation exceeds USD 150. T63 owns journalled creation
and sanitized receipts; T6 owns acceptance. Resource expiry is 17 December 2026.
Undo: delete only the evaluation definitions and runs recorded by this adapter.
Saved-response comparisons do not change or repeat the original model calls.

<!-- t6-training-terminal -->
## T6 completed training reconciliation, 11 December 2026 UTC

All four original one-epoch Global jobs succeeded. Their service events report
6,140,821 billed training tokens in total, distinct from the trained-token
counts. At the dated USD 3.60 per million estimate this is **USD 22.1069556**:
A extraction USD 3.9720456, A coding USD 7.6539744, B extraction USD 3.4014780
and B coding USD 7.0794576. The summaries retain both service counts and the
rate qualification ([A extraction](lab01/trackA/training-summary.json),
[A coding](lab02/trackA/training-summary.json),
[B extraction](lab01/trackB/training-summary.json),
[B coding](lab02/trackB/training-summary.json),
[dated rate](lab00/prices.json),
[pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).

Replace the four original USD 40 training allowances with this retail estimate,
releasing **USD 137.8930444**. The conservative project envelope becomes
**USD 371.41**, rounded up from USD 371.4069556, before releasing unused baseline,
inference or other prior allowances. This replaces USD 509.30 above; it is not
an extra charge or an invoice total. Actual billed dollars and rate-to-tier
mapping remain unverified. No replacement training was submitted.

Three reconstructed generated-output errors retain USD 0.00149473,
USD 0.00162899 and USD 0.00157376 inside the existing tuned-inference allowance. Later directly
captured errors retain their own ceilings too. These reservations are not
measured token charges; unknown usage is not zero
([first error](lab01/trackA/serving-error-recovery.json),
[second error](lab01/trackA/serving-header-error-recovery.json),
[third error](lab01/trackA/serving-header-variant-recovery.json)).

The coding deployment rate-capacity adjustment from 100 to 350 units each
uses the existing regional quota and preserves their original creations,
model artifacts and retention windows ([quota check](lab01/tuned-capacity-check.json),
[change receipt](lab01/coding-capacity-350.json)). No extra inference allowance
was opened: each pack retains its USD 2.50 guard. The planned hosting allowance
is unchanged; actual invoice effects remain unverified. Unknown 429 and
interrupted-request ceilings remain inside those guards until reconciliation.


<!-- t6-tuned-terminal -->
## T6 completed tuned inference reconciliation, 11 December 2026 UTC

All 3,380 frozen tuned requests are saved, including four reconstructed failures.
The [reconciliation receipt](lab01/tuned-reconciliation.json) and independent
direct-cache check distinguish known usage from unknown charges. Costs below
use the [dated retail card](lab00/prices.json); they are not invoices.

| Pack | Known token estimate, USD | Saved-error ceiling, USD | Unresolved-attempt ceiling, USD | Total held, USD |
|---|---:|---:|---:|---:|
| a-extract | 0.12829582 | 0.00469748 | 0.00000000 | 0.13299330 |
| b-extract | 0.09479528 | 0.00000000 | 0.00000000 | 0.09479528 |
| a-code | 0.16689896 | 0.00000000 | 0.22626737 | 0.39316633 |
| b-code | 0.19485056 | 0.00140030 | 0.00215434 | 0.19840520 |

Known responses total **USD 0.58484062**, four saved failures retain
**USD 0.00609778**, and 127 unsettled attempts retain **USD 0.22842171**.
The latter cannot be separated into rejected 429s and interrupted requests
from this ledger alone. The combined **USD 0.81936011** replaces the original
USD 10.00 tuned-evaluation allowance, releasing USD 9.18063989.
Readiness smoke calls add the separately measured retail estimate
**USD 0.00006578**; they are not already in the evaluation ledgers.

This changes the last conservative USD 371.4069556 envelope to
**USD 362.23**, rounded up from USD 362.22638149. Other unused baseline and
earlier allowances have not been released by this calculation. The existing
USD 28.80 initial hosting window and USD 8.00 saved-response service allowance
remain reserved. The four 24-hour hosting scenarios in the reports are not
added again as observed spending. Training remains the separate USD 22.1069556
estimate above ([accounting scope](lab01/runtime-accounting-notes.md)).

Both coding deployments returned from capacity 350 to 100 after collection,
at 14:09:39 and 14:09:41 UTC. Original creation identities and retention
deadlines were preserved, and the temporary lease was released
([restoration receipt](lab01/coding-capacity-100.json)). No replacement training,
model retry for a saved failure, or retention extension was performed.

The saved-response Microsoft Foundry mirror ended with 15 completed runs and
one service-system failure, across eight definitions and sixteen submitted
runs. The failure graded no rows. No replacement resource or model inference
was created during recovery. The full **USD 8.00 allowance remains reserved**;
empty model-usage arrays do not prove zero service cost. The conservative
project envelope therefore remains **USD 362.23**, subject to the unknown
charges and retained allowances above
([terminal reconciliation](lab01/foundry-evaluation-summary.json),
[resource registry](RESOURCES.md)).

## Sources for final T6 reconciliation

- [Dated retail card](lab00/prices.json)
- [Pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
- [Tuned usage and retained ceilings](lab01/tuned-reconciliation.json)
- [Runtime and hosting assumptions](lab01/runtime-accounting-notes.md)
- [Capacity restoration](lab01/coding-capacity-100.json)
- [Saved-response service reconciliation](lab01/foundry-evaluation-summary.json)
- [Resource registry](RESOURCES.md)

<!-- t11-preview-reservation-20261211 -->
## T11 optional preview allowance, 11 December 2026 UTC

Reserved before paid dispatch. The last reconciled conservative project estimate
is USD 362.23. This reservation adds USD 96.80, making the conservative envelope
**USD 459.03**. It is not an invoice or evidence that these operations ran.

| Planned operation | USD allowance | Bound and basis |
|---|---:|---|
| One gpt-oss-120b Managed RFT job, deterministic grader | 80.00 | USD 80/job-hour; cancel at 55 minutes from job creation, with a 5-minute cancellation allowance; independent durable watchdog and no model judge |
| T11 adapter target and frozen-set scoring | 15.80 | At most two A100 GPUs for two hours at USD 3.95/GPU-hour; verify template size first, durable deletion, share evidence with T41 |
| Programmed Training FSI extraction smoke | 1.00 | At most two updates, eight training rollouts, four held-out cases scored before and after (eight rollouts), two turns each, 512 generated tokens/turn; reserve up to 100,000 tokens independently in each billable category |

The [pinned reference rate table](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing)
lists gpt-oss-120b Programmed Training per-million-token rates of USD 0.74 train,
0.84 sampling, 0.33 prefill and 0.07 cached prefill. Four separate 100,000-token
ceilings give USD 0.198; the USD 1.00 reservation leaves headroom. These are
Programmed Training rates, not Managed RFT job-hour rates. Counts and actual
charges remain unverified until a live receipt is collected. The serving rate
comes from the [dated Managed Compute rate check](lab00/research.md#same-model-base-alternative-managed-compute).

No single planned operation exceeds USD 150 and the reserved cumulative total
stays below USD 600. A new estimate or extension must re-check both gates.
The [budget receipt](lab02/preview/budget.json) binds the RFT dispatch allowance.
Read-only capability probes and local dependency installation created no Azure
training, inference or hosting charges.

### Sources for T11 allowance

- [Pinned reference prices](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing)
- [Cost categories](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Recorded Managed Compute rates](lab00/research.md#same-model-base-alternative-managed-compute)

<!-- t11-preview-rft-project-reservation-20261211 -->
T11 transfers the same USD 80 RFT allowance to the documented project endpoint after the account endpoint definitively rejected creation with HTTP 400 and returned no job ID. This adds no second USD 80 allowance; the conservative total remains USD 459.03. Original inputs are being deleted after the rejected attempt. The exact grader passed on the project route before submission ([original rejection](lab02/preview/oss120b-v1/training-submit-error.json), [project grader check](lab02/preview/oss120b-project-v1/grader-check.json), [transferred reservation](lab02/preview/budget-project.json)).


<!-- t11-preview-rft-single-user-reservation-20261211 -->
## T11 explicit single-user RFT repair allowance, 11 December 2026 UTC

The first admitted job failed during preprocessing after 103 seconds because
system messages are unsupported. It reported no trained tokens or adapter.
This does not prove a zero invoice, so its USD 80 allowance remains held.
A fresh attempt adds USD 80; the conservative envelope at this reservation is
**USD 539.03** (USD 459.03 plus USD 80). The historical build authorization raised the project soft cap
to USD 1,500 and the single-operation ask threshold to USD 300. Existing T11
serving and Programmed Training reservations are unchanged.

The repair follows the pinned countdown's single-user training format: unchanged
instructions, two newlines, then unchanged source text. Frozen evaluation prompts
and labels remain unchanged. It uses one epoch and batch size 4, the batch size
shown in the [pinned countdown notebook](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown/notebooks/demo.ipynb).
The same USD 80/job-hour estimate, cancellation at 55 minutes and five-minute
buffer apply. This is a new submission with a fresh independent watchdog,
not a retry of an ambiguous request. Both failed-attempt inputs were deleted
([terminal event](lab02/preview/oss120b-project-v1/training-events.json),
[cleanup receipt](lab02/preview/oss120b-project-v1/inputs-cleanup.json)).


<!-- t11-preview-rft-extension-reservation-20261211 -->
## T11 same-job RFT extension reserve, 11 December 2026, 15:41 UTC

BuildCoordinator Q25 selects continued full-pack training for the already-admitted job
`ftjob-1263eb36c4ea4ae59b48a17804801bc7`. Its allowance rises from USD 80 to
**USD 280 total**, adding **USD 200**, not another USD 280 reservation. The
conservative project envelope at this decision becomes **USD 739.03**. This
is below the historical build's USD 300 single-operation threshold and USD 1,500 project soft cap.
The first failed attempt's separate USD 80 remains held; no zero invoice is claimed.

At the [pinned USD 80/job-hour rate](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing),
3.5 hours is USD 280. The absolute bound is 18:55:47 UTC, from the job's
15:25:47 creation timestamp. The replacement watchdog triggers cancellation
at **18:40:47 UTC** (3h15m), leaving 15 minutes inside the allowance for stop
confirmation and billing uncertainty. The extension takes effect only after
the new watcher verifies the live job, publishes fresh readiness, and both
original durable processes are observed stopped. The handoff receipt records
that transition. No new job, upload, resume or adapter is created by this extension.

The service estimate is about 31.2 hours from creation; its accuracy is unknown.
There is no measured step throughput yet. This reservation is a bound, not a
completion forecast. Once timestamped step and total-step metrics are available,
the watcher estimates completion. A forecast beyond the training window causes
early cancellation and a separately documented stratified-subset fallback,
which still requires the full 300 test and 20 realistic evaluation rows. A job
cancelled without an adapter does not complete the RFT comparison.

The pending checkpoint-list request returned HTTP 400: checkpoints can only be
obtained in terminal state. Pause support is UNVERIFIED for this model/method;
no deployable paused checkpoint is presumed
([capability receipt](lab02/preview/oss120b-user-v2/lifecycle-capabilities.json),
[RFT lifecycle](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
[Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
uses training time for RFT billing and excludes preprocessing in its example.
The watchdog conservatively uses creation-based wall time. These figures remain
estimates, not an invoice or an Azure spending guarantee.

<!-- t11-programmed-native-result-20261211 -->
## T11 completed Programmed Training accounting, 11 December 2026, 15:47 UTC

The native smoke completed two updates and 32 sampling calls. Service response
usage counted 20,162 prompt and 5,676 completion tokens. Local planning
reservations were 20,162 prefill, 20,162 cached prefill, 16,384 sampling and
12,972 training tokens. At the [pinned rates](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing),
those reservations calculate to **USD 0.03142664**. This is not metered billing.
Prefill and cached reservations deliberately cover the same inputs; they do not
claim simultaneous actual billing. Sampling reserves maximum output lengths,
not just the observed generated tokens
([summary](preview/programmed/native-smoke-1/summary.json),
[token reservations](preview/programmed/native-smoke-1/token-budget.json)).

The service's two forward/backward metrics report 6,674 and 6,314 training
tokens, or 12,988 in total. This is 16 above the local input-token reservation
of 12,972. The cause of the counting difference is UNVERIFIED. The per-category
reservation counters are not verified upper bounds on service metering. Both
counts remain well below the 100,000-token planning ceiling, and the full USD 1
allowance is retained
([update metrics](preview/programmed/native-smoke-1/metrics.json)).

The existing **USD 1 allowance remains held**, including admission probes.
This result adds no new allowance and does not reduce the USD 739.03 conservative
project envelope. Both owned sessions were unloaded, then deleted after
checkpoint metadata was archived. Subsequent reads confirmed absence for the
sessions and checkpoint scopes. Actual billing reconciliation remains open
([smoke deletion](preview/programmed/native-smoke-1-deletion.json),
[admission deletion](preview/programmed/native-global-deletion.json),
[resource registry](RESOURCES.md),
[cost categories](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

<!-- t11-rft-cancelled-reservation-reconciliation-20261211 -->
## T11 RFT cancellation and reservation reconciliation, 11 December 2026, 15:56 UTC

J471 cancelled its exact owned job after a status-read timeout. Service creation
was 15:25:47 UTC and terminal cancellation was 15:52:05 UTC, or 26 minutes
18 seconds. The independent confirmation followed at about 15:52:10 UTC.
At the pinned USD 80/job-hour planning rate, creation through confirmation is
about USD 35.19. Retain **USD 36** as a rounded conservative wall-time estimate
and release **USD 244** of the unused USD 280 planning reservation. The current
project planning envelope becomes **USD 495.03** (USD 739.03 minus USD 244).
This does not claim the invoice amount: training began only at 15:48:42 UTC,
preprocessing and queue accounting differ, and metered billing remains unverified
([terminal probe](lab02/preview/oss120b-user-v2/result-file-probe-1797004463.json),
[confirmation](lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/cancel.json),
[pinned rate](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

No adapter or checkpoint resulted. No further training allowance is reserved
by this reconciliation; a new experiment must receive a new budget receipt.
The failed preprocessing attempt's USD 80 and Programmed Training's USD 1 remain
in the planning envelope. The historical extension receipt is preserved and
must not be reused as a new dispatch allowance.

<!-- t11-rft-q28-pilot-reservation-20261211 -->
## T11 Q28 fresh label-coverage feasibility pilot, 11 December 2026, 16:05 UTC

Copilot selected option A in Q28: a new 364-row experiment, one seeded example
per taxonomy/code label, with the same 100 validation, 300 test and 20 realistic
rows. This is NOT sized from observed throughput. It explicitly replaces Q25's
measured-sizing prerequisite. Reserve **USD 280** for this new attempt, separate
from every earlier journal. The reconciled project envelope becomes
**USD 775.03** (USD 495.03 plus USD 280), below the historical build's USD 1,500 soft cap and
USD 300 single-operation ask threshold. Q28's older USD 1,019.03 arithmetic
preceded the USD 244 unused-reservation release; it is not an additional charge.

At the [pinned USD 80/job-hour rate](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing),
the guard triggers cancellation at creation plus 195 minutes, with a 15-minute
confirmation buffer inside the absolute 210-minute bound. It must be a live,
fresh independent durable process before the single training POST. Two transient
status GET failures can recover; a third fails closed. No create or cancel POST
is replayed. Measured step forecasts spanning at least 60 seconds cause early
cancellation if completion falls outside the training window. Missing telemetry
never becomes an invented estimate
([pilot preparation](lab02/preview/oss120b-pilot-v3/preparation/manifest.json),
[runner](../labs/lab02/run_pilot.py),
[budget receipt](lab02/preview/budget-pilot-v3.json)).

A pilot adapter still needs the T11-owned verified 120b LoRA lifecycle and the
complete frozen evaluation with a paired 95% interval before any quality claim.
An adapterless cancellation leaves T11 incomplete. The allowance is a planning
bound, not a service-enforced billing cap or measured invoice
(evidence standard (internal build note omitted),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

<!-- t11-rft-q28-pilot-rescue-reconciliation-20261211 -->
## T11 pilot safety cancellation, 11 December 2026, 17:24 UTC

The independent guard did not survive the earlier owner session. J504 sent one
cancellation for the exact recorded pilot and confirmed terminal cancellation
at 17:24:31 UTC. The service reported no trained model and an empty checkpoint
list. No replacement training was submitted
([guard loss and rescue](lab02/preview/oss120b-pilot-v3/guard-loss-rescue.json),
[cancellation](lab02/preview/oss120b-pilot-v3/cancel.json),
[terminal result](lab02/preview/oss120b-pilot-v3/result.json)).

Creation at 16:08:35 UTC through confirmation at about 17:24:32 UTC is
75 minutes 57 seconds. At the [pinned USD 80/job-hour planning rate](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/README.md#pricing),
this is about USD 101.27. Retain **USD 102** as the rounded wall-time estimate
and release **USD 178** of the unused USD 280 planning reservation. The project
planning envelope becomes **USD 597.03** (USD 775.03 minus USD 178). Earlier
attempt estimates remain included. This is not a billing reconciliation:
training began at 16:20:10 UTC, and actual metered charges remain **UNVERIFIED**
([service events](lab02/preview/oss120b-pilot-v3/events-99999.json),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

The service's finish estimate was 07:18:35 UTC on 12 December, or 15 hours
10 minutes after creation and 4.67 times the 195-minute cancellation window.
Queue time counts against that client window. This was a service estimate,
not measured step throughput. The original budget receipt and reservation
marker remain historical and cannot fund another submission
([original bound](lab02/preview/oss120b-pilot-v3/active-bound.json),
[service receipt](lab02/preview/oss120b-pilot-v3/training-submit.json)).

Pilot cleanup added no training, inference or serving operation. Both inputs,
the result file and both evaluation scopes were deleted after archival.
Independent read-only checks confirmed absence, including the collections
holding 54 automatic evaluation runs. The retained USD 102 estimate and
USD 597.03 project envelope above are unchanged; actual billing is unverified.
[Cleanup](lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json) ·
[Independent absence](lab02/preview/oss120b-pilot-v3/independent-absence.json) ·
[Resource ledger](RESOURCES.md).

### T72 Lab 0 diagnostic and corrected evaluation, 11 December 2026

Authorized by the T72 task: re-query 44 invalid tuned items with full response capture (USD 0.10 allowance); if request settings change, re-score all 300 base and tuned items (USD 0.50 serverless inference allowance). The frozen prompt and test set stay unchanged. A bounded one-A100 Managed Compute baseline redeployment is approved for at most two hours, estimated USD 7.90 at USD 3.95/GPU-hour ([existing rate evidence](lab00/research.md)). Record actual measured lifetime after deletion. No new training. These are allowances, not billed totals.

Measured reconciliation after cleanup ([reproducible receipt](lab00/run2/cost-reconciliation.json)):

| Paid operation | Returned responses | Input / output tokens | Known retail estimate, USD |
|---|---:|---:|---:|
| Original-settings diagnostic | 44 | 22,698 / 6,309 | 0.00348156 |
| Low-effort diagnostic | 44 | 22,698 / 1,449 | 0.00202356 |
| Strict-schema diagnostic | 44 | 22,698 / 6,558 | 0.00355626 |
| Superseded preliminary tuned capture | 382 | 197,190 / 55,628 | 0.03049170 |
| Final audited tuned run | 372 | 191,890 / 60,833 | 0.03168220 |
| Known returned inference subtotal | 886 | 457,174 / 130,777 | 0.07123528 |
| One A100, observed 0.48948532 hours | 301 base responses | 155,397 / 46,067; no token charge added | 1.93346701 |
| Known inference plus GPU lifetime estimate | | | **2.00470229** |

Inference rates are USD 0.07/M input and USD 0.30/M output from the
[dated rate card](lab00/prices.json) and [retail pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/).
The GPU estimate uses USD 3.95/hour from [recorded rate evidence](lab00/managed-base-cost.json),
from create request at 18:07:32.204280 UTC to confirmed deletion at
18:36:54.351431 UTC on 11 December. It includes provisioning and idle time.
J534 deleted the deployment early and J519 closed its lifecycle
([deletion receipt](lab00/run2/managed-base-deployment.json)).

The unsupported `reasoning_effort=none` request returned HTTP 400 without
usage; the preliminary evaluation encountered HTTP 429 and unlogged SDK retries.
Their request counts and any token charges are unknown additions, not zero.
The three diagnostic captures also used unlogged SDK retries. Therefore
USD 2.00470229 is a known subtotal and wall-time estimate, not a complete bill
([unknown usage](lab00/run2/cost-reconciliation.json)). The audited pair had no
transport errors or missing usage. No new training or hosting extension was
submitted. T21 subsequently ended tuned hosting ([cleanup receipt](lab00/retention-cleanup.json));
the scorecard's planned
24-hour USD 7.20 hosting allocation is a comparison scenario, not another T72
charge ([cost report](lab00/run2/cost_latency.md), [resources](RESOURCES.md)).

## T41 Lab 5 LoRA demonstration allowance, 11 December 2026 UTC

| Operation | Owner | USD estimate | Accounting | Receipt |
|---|---|---:|---|---|
| Superseded plan: one LoRA-enabled `gpt-oss-120b` target on 2 x A100 for at most 2 hours (lead Q31, option A) | T41 | 0.00 | Never started on A100: no A100 template is LoRA-enabled. The run used 2 x H100 instead, logged in the next entry. Original allowance: 2 GPUs x 2 hours x USD 3.95 per GPU-hour ([rate research](lab00/research.md)) | [T41 check](CHECKS.md#t41-lab-5-gpt-oss-120b-lora-adapter-route-11-december-2026-utc) |
| Read-only GETs: fine-tuning jobs, project models, registry templates, V4 recheck | T41 | 0.00 | Read operations are not billed; zero mutations | [adapter-source receipt](lab05/t41-adapter-source.json), [V4 recheck](lab05/t41-v4-recheck.json) |

The read-only checks add nothing to the project total. The five service-registered LoRA models in
[RESOURCES.md](RESOURCES.md) are registrations, not deployments, and have no
hourly GPU charge
([adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#billing-quota-and-limits)).

### T41 correction and live demo allowance, logged 2026-12-11T19:04:13+00:00 before creation

The entry above is superseded. The portal adapter flow offers a LoRA template that
the registry check did not cover, `openai--gpt-oss-120b--lora-64k-nvidia-2xh100`, so
the demo is not blocked. Lead Q31 option A applies.

| Operation | Owner | USD estimate | Accounting | Receipt |
|---|---|---:|---|---|
| LoRA target `fsi-lab05-lora-41a1` (2 x H100_80GB, one instance) plus adapter deployment `fsi-lab05-rftckpt-41a1`, one base call and one adapter call | T41 | at most 15.82 | 2 GPUs x 1 hour cap x USD 7.91 per GPU-hour ([Foundry Models pricing](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/), dated 2026-12-10 in [rate research](lab00/research.md)). Delete-by is creation + 1 hour, enforced by a durable guard job. Adapter deployments have no separate price. Two short calls are billed only as GPU time | to follow in `lab05/lora-demo/` |

**Actual, reconciled 2026-12-11T14:35:45-05:00:** the target ran 0.4625 deployment-hours from creation (2026-12-11T19:06:35+00:00) to confirmed absence (2026-12-11T19:34:20+00:00). With 2 x H100 that is 0.925 GPU-hours, so about **USD 7.32** at USD 7.91 per GPU-hour (USD 15.82 per deployment-hour). This is a time-based estimate, not an invoice. Receipts: [guard](lab05/lora-demo/guard.json), [lifecycle](lab05/lora-demo/lifecycle.json). A post-run `check_v4.py` at 2026-12-11T21:12:09+00:00 listed no Managed Compute deployment ([post-run V4](lab05/t41-v4-postrun.json)).

## T75 authorized MAI RFT allowance, 11 December 2026

Logged before upload or training submission. T75 and decision C1 authorize one
Developer RFT on 40 training tasks and 10 validation tasks. Reserve **USD 120**
for at most 3 job-hours at USD 40/job-hour, with cancellation requested at
170 minutes of creation-based wall time to leave a 10-minute confirmation
margin. This conservative client bound includes queue time; it is not a
service-enforced billing cap or an invoice
([fresh prices](lab04/t75/pricing.json),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Also reserve **USD 1** for one tuned deployment kept for at most one hour
(USD 0.36/hour list hosting) and **USD 5** for the 20 frozen tuned calls and
20 frontier reference calls. Total new allowance: **USD 126**. No deployed
base score is funded or implied. All operations belong to T75. The training
request, actual IDs, returned tokens, observed times and missing billing fields
will be reconciled in `lab04/t75/`; allowances are not measured charges
([rate card](lab04/prices.json), execution plan (internal build note omitted)).


### T75 first-attempt reconciliation, 11 December 2026

The accepted job `ftjob-01027c3d0dd14a3eadbc219497c7cf3a` failed with a Python-grader pass-threshold configuration error. The failure and billed-hours events are dated 19:43:09 UTC; the current status subsequently records `finished_at` as 19:46:50 UTC. The service explicitly reports **0.000 training hours billed**, so the training charge estimate is **USD 0.00** at USD 40/job-hour. This is service usage evidence, not an invoice. No model, validation rewards, checkpoints or trained-token count were returned. There were no first-attempt deployment PUTs or inference calls. The USD 126 allowance was not a charge. Current creation-to-finish is **2,053 seconds (34 minutes 13 seconds)**; the distinct Training-start-to-finish proxy is **516 seconds (8 minutes 36 seconds)**. Neither elapsed interval is substituted for billing ([terminal events](lab04/t75/training-events.json), [current job status](lab04/t75/training-status.json), [reconciled accounting](lab04/t75/accounting-summary.json), [serving outcome](lab04/t75/serving-outcome.json)).

The immutable pre-deletion snapshot retains the earlier `finished_at` of 19:43:09 UTC, equivalent to 1,832 elapsed seconds and a 295-second training-event interval. Those historical figures are superseded only for current elapsed-time reporting. The original archived bytes and SHA-256 remain unchanged; the reconciled summary lists both snapshots and uses the current status hash ([archived status](lab04/t75/artifact-archive/training-status.json), [archive manifest](lab04/t75/artifact-archive.json), [source hashes](lab04/t75/accounting-summary.json)).

Both input uploads were archived and deleted, with GET and complete-list absence confirmation at 19:46:44 and 19:46:49 UTC. Source data remains local. No paid serving resource was created ([cleanup receipt](lab04/t75/artifact-cleanup.json)). The failed run does not establish the cost to complete training or a per-task training price. The separate Q34-authorized retry allowance follows below.


### T75 corrective retry allowance, Q34, 11 December 2026

Lead Q34 authorizes one corrected attempt in `t75-retry1`, adding only `grader.pass_threshold = 0.5`. Reserve USD 120 for training, USD 1 hosting and USD 5 inference before any upload or job POST. The first attempt reported USD 0 training; these are the same bounded training/serving allowances, not a measured charge. Developer training, grader source, 40/10/20 data and all hyperparameters stay unchanged. Fresh upload IDs and suffix isolate the operation. Both guards must be bound before POST; cancellation is requested at creation + 170 minutes with an absolute 180-minute bound. No further retry is authorized after another rejection or failure ([authorization](lab04/t75-retry1/retry-authorization.json), [first result](lab04/t75/training-events.json), [prices](lab04/t75-retry1/pricing.json)).

The corrected job `ftjob-e2c79e98a86149efbf52a1795260b782` was accepted at
20:08:47 UTC, initially pending. Actual billed hours, tokens and charges are
not yet reported. J598 and M2 request cancellation at 22:58:47 UTC, within the
absolute 23:08:47 UTC bound. No deployment or inference is recorded at this
admission checkpoint ([accepted response](lab04/t75-retry1/training-submit.json),
[payload difference](lab04/t75-retry1/retry-payload-diff.json)).

## T77 round-2 paraphrase pass, 11 December 2026 UTC

| Operation | Owner | USD estimate | Accounting | Receipt |
|---|---|---:|---|---|
| Paraphrase of round-2 train and validation candidates on the existing gpt-oss-120b Global Standard deployment `fsi-lab00-oss120b-b77a` (created by T3; no new resource): job J608 (2,019 outputs, 56 connection errors not retried in J608) and top-up job J615 (572 outputs, 0 errors). O1 rule 6 allows gpt-oss-120b for paraphrasing. | T77 | 0.52 | 1,351,649 input and 528,216 output tokens measured over 2,591 successful calls, at USD 0.15 and USD 0.60 per million (dated retail estimate in [prices.json](lab00/prices.json)); the planned allowance was USD 3.00 for about 2.1 million input and 1.3 million output tokens. Failed calls returned no usage. Invoice not reconciled | Per-call token usage in `data/packs/<pack>/round2/paraphrase-cache.jsonl`; job logs J608 and J615 |
| Generator 0.6.0 paraphrase pass (F381 to F385 fixes): J628 (3,095 outputs, 23 connection errors), top-ups J629 (473), J630 (713, 32 connection errors), J631 (32 retries), J632 (646, 11 connection errors) and J633 (11 retries), plus one 86-token probe call, on the same deployment `fsi-lab00-oss120b-b77a`. Before any call each job read the deployment's model from Azure Resource Manager (gpt-oss-120b, version 1, format OpenAI-OSS). No new resource. | T77 | 1.15 | 2,873,473 input and 1,191,041 output tokens measured over 4,971 successful calls, at USD 0.15 and USD 0.60 per million (dated retail estimate in [prices.json](lab00/prices.json)). Failed calls returned no usage. Invoice not reconciled | Per-call token usage in `data/packs/<pack>/round2/paraphrase-cache.jsonl`; job logs J628 to J633 |
| Option C of lead decision Q35 (about half of the prose items paraphrased, train and validation only): J638 (1,782 outputs: new picks and second attempts, 0 errors) and J639 (167 second attempts, 0 errors), on the same deployment `fsi-lab00-oss120b-b77a`. Each job checked the endpoint binding and the deployment's model in Azure Resource Manager (gpt-oss-120b, version 1, format OpenAI-OSS) before any call. No new resource. | T77 | 0.42 | 1,084,917 input and 435,813 output tokens measured over 1,949 successful calls, at USD 0.15 and USD 0.60 per million (dated retail estimate in [prices.json](lab00/prices.json)); the lead's allowance was USD 1 to 2. Invoice not reconciled | Per-call token usage in `data/packs/<pack>/round2-c/paraphrase-cache.jsonl`; job logs J638 and J639 |

T77 created no deployment, file upload or job in Microsoft Foundry.

## T73 paired Track B workflows allowance, 11 December 2026

Reserve **USD 3.00** for 512 new tuned calls: extract and code on 96 Lab 3C
cases and 160 Lab 3D cases. Reuse the existing round-1 deployments. Each call
keeps the frozen 2,048 completion-token limit. At the dated USD 0.07/input and
USD 0.30/output per million estimates, 2 million input plus the maximum
1,048,576 output tokens would cost about USD 0.455, before any missing-usage
allowance ([rate card](lab00/prices.json)). No training or deployment creation
is authorized or needed by this operation. The 80 saved appetite calls and
all mixed-variant replays add zero new paid calls. Existing tuned hosting
remains owned by T35; workflow report hosting allocations are serving scenarios,
not additional ledger charges ([resources](RESOURCES.md),
T73 plan (internal build note omitted)). Actual usage will be reconciled from
all recorded attempts, including errors; this allowance is not an invoice.

### T73 actual token usage, reconciled 11 December 2026

| Operation | Calls | Input tokens | Output tokens | Token estimate USD | Receipt |
|---|---:|---:|---:|---:|---|
| Lab 3C tuned extract/code, J618 | 192 | 335,341 | 94,888 | 0.05194027 | [execution](lab03c/tuned/execution.json) |
| Lab 3D tuned extract/code, J619 | 320 | 310,144 | 108,687 | 0.05431618 | [execution](lab03d/tuned/execution.json) |
| Total new inference | 512 | 645,485 | 203,575 | **0.10625645** | [rate card](lab00/prices.json) |

All 512 logical calls returned usage with zero recorded API errors. This is
returned-usage pricing, not an invoice; the SDK does not expose separate usage
for transport retries. Earlier jobs J616/J617 failed on read-only deployment
GETs before inference and incurred no recorded token usage. Replayed base
steps and 80 frozen appetite calls were not billed again. No resource was
created or deleted. Existing tuned hosting remains with T35 until T73 approval.
The USD 3 allowance is replaced by the measured estimate above, not added to it.
The reports preserve historical allocations as diagnostics and price decisions
on a separate common scenario: 10,000 cases/day, 24-hour retention, charging
each distinct required deployment once ([3C costs](lab03c/cost_latency.md),
[3D costs](lab03d/cost_latency.md)). Scenario charges are not ledger spend.

## T78 round-2 initial experiment reserve, 12 December 2026 UTC

Recorded before any T78 paid operation. Six pilot SFT jobs use a-extract and
b-code, epochs 1, 2 and 3, learning-rate multiplier 0.3. Two later jobs use
the validation-selected recipe on the other pack in each track. No final
admission or held-out scoring is permitted before the validation gate.

| Operation | Owner | USD reserve | Basis |
|---|---|---:|---|
| Six pilots and at most 3 epochs on each remaining pack | T78 | 400.00 | Prior service-billed tokens scaled by actual training-file byte ratio give nominal USD 249.34; 50% margin gives USD 374.01. Largest single job estimate is USD 82.94. [Frozen recipe](round2/recipe.json), [preparation estimate](round2/preparation-estimate.json) |
| Validation-only diagnosis, pilot validation and five-model held-out inference | T78 | 40.00 | Existing dated rates, per-run durable reservations include unknown usage. Initial request diagnosis reserves USD 6 of this amount. [Rate card](lab00/prices.json) |
| Temporary pilot/final serverless hosting and one bounded Managed Compute baseline window | T78 | 35.00 | Serverless list estimate USD 0.30/hour; one A100 USD 3.95/GPU-hour. Create baseline only once selection is frozen. Timed ownership and deletion required. [Rate card](lab00/prices.json), [GPU rate research](lab00/research.md) |
| **Total reserve, not a charge** | T78 | **475.00** | The task's expected USD 250 to 300 remains plausible without contingency use. Actual usage must replace the reserve, not be added to it. |

The latest prior project envelope is USD 597.03. Retaining the full T75
USD 126 reserve and USD 30 for later smaller operations gives an envelope
of **USD 1,228.03** including T78, below the historical build's USD 1,500 soft cap. Every
initial operation is below the historical build's USD 300 single-operation threshold.
An optional second learning-rate grid requires a separately costed update
against remaining allowance before admission. No service-enforced dollar
cap or invoice is implied ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).


## T75 corrected run: measured costs, reconciled 12 December 2026 UTC

The corrected 40-training-task run succeeded. The service explicitly reports
**1.250 billed training hours**, giving **USD 50.00** at the dated Developer
rate of USD 40 per job-hour. The 6,350-second elapsed time and 21,308 trained
tokens are separate observations, not the pricing multiplier. These are
list-price estimates from service usage, not invoice-confirmed charges
([accounting](lab04/t75-retry1/accounting-summary.json),
[service events](lab04/t75-retry1/training-events.json),
[rate](lab04/t75-retry1/pricing.json)).

| Operation | Measured usage or elapsed lifetime | USD estimate |
|---|---|---:|
| Developer RFT | 1.250 service-reported billed job-hours | 50.00000000 |
| Final tuned model, 20 first-response tests | 5,426 input and 15,403 output tokens | 0.01956880 |
| Frontier reference, 20 first-response tests | 5,426 input and 1,356 output tokens | 0.12206000 |
| One owned tuned deployment | 350.673670 seconds from intent to confirmed absence, including provisioning | 0.03506737 |
| Corrected-run total | Training plus serving estimates | **50.17669617** |

All 40 inference calls returned usage and no request errors. The hosting
estimate includes provisioning and deletion time; it is not a billed hosting
duration. The exact deployed resource was deleted at 00:09:31 UTC and no T75
paid hosting remains. The measured estimates replace the USD 126 allowance;
they are not added to it. The first failed attempt remains separately recorded
at USD 0 training. The stale-lock recovery and offline reporting made no
additional training or inference calls
([serving accounting](lab04/t75-retry1/serving-accounting.json),
[serving and deletion](lab04/t75-retry1/serving-outcome.json),
[recovery audit](lab04/t75-retry1/recovery-audit.json)).


<!-- T78 evaluation reserve revision 2026-12-12 -->
## T78 full evaluation reserve correction, 12 December 2026 UTC

Replace the initial USD 40 inference reserve with **USD 200**. Training remains
USD 400 and temporary hosting USD 35, so the T78 reserve is now **USD 635**,
replacing USD 475. These are allowances, not charges. The original allowance
is [preserved](round2/preparation/allowance-v2-before-evaluation-forecast.json).
The frozen training and sampling recipe is unchanged.

The [full forecast](round2/evaluation-forecast.md) covers 27,600 requests,
including pilot validation and diagnostics. Historical usage projects USD
85.58 in token charges and USD 293.62 to 359.11 for the task including training
and hosting. Longer completions can cost more. The owner notified the lead
before expected cumulative T78 spending exceeded USD 300. Admission still
reserves each actual request and retains unknown-usage ceilings; the maximum
completion scenario would exceed the project cap and is not admitted as a
pre-funded workload ([calculation](round2/evaluation-forecast.json),
[dated prices](lab00/prices.json)).

Conservatively retaining the previous USD 597.03 project envelope, USD 126
T75 reserve and USD 30 for later smaller work yields **USD 1,388.03**, leaving
USD 111.97 below the historical build's USD 1,500 cap. This calculation deliberately retains the
larger T75 reserve even though its measured estimate is lower; do not add the
measured T75 estimate again. A future round-1 retention extension is separate:
24 more hours on all four deployments would reserve USD 28.80 and raise the
envelope to USD 1,416.83. No extension is performed by this entry. T35 rechecks
the existing ownership deadlines before expiry ([resources](RESOURCES.md)).

The new [allowance](round2/allowance.json) binds the unchanged recipe and the
forecast hash. No final evaluation call or new serving resource is created by
this reserve correction. A revised forecast is required if observed validation
usage, another training grid or additional retention no longer fits.

## T78 completed reference validation, 12 December 2026 UTC

The two retained round-1 deployments each received 200 first-attempt
validation requests. A's saved usage plus two full error-response reserves
is USD 0.06310090. B's 200 responses report complete usage estimated at
USD 0.03778743. Combined charged-or-reserved token estimate is
**USD 0.10088833**, within the existing T78 inference allowance, not an
additional allowance. These dated-rate estimates are not invoices
([A capture and budget](round2/a-extract/validation/r1-medium-4096.json),
[B capture and budget](round2/b-code/validation/r1-medium-4096.json)).

B's local ledger has 201 reservation records because one proven pre-dispatch
pacing failure was reconciled as `not_sent` with zero charge. It does not
represent an extra inference request. All 11 prior returned responses were
preserved unchanged before continuation
([reconciliation](round2/reconciliation/J664-b-code-r1-medium-4096/source-amendment.json)).
Existing round-1 hosting remains owned and accounted for by its retention
tasks. No new deployment was created for these reference calls.

## T78 first completed pilot, 12 December 2026 UTC

The A extractor at two epochs completed at 01:15:43 UTC. Its exact service
status reports 5,165,114 trained tokens. At the dated USD 3.60 per million
training-token estimate, that is **USD 18.59441040**, within this candidate's
USD 32.11 conservative reservation. This is a service-usage estimate, not an
invoice; it is part of the existing training allowance
([status](round2/training/a-extract-e2-lr03/status.json),
[dated rate](lab00/prices.json)).

Its temporary validation deployment, `fsi-r2-a-extract-e2-78a1`, was requested
at 01:18:51 UTC with a fixed delete-by of 03:18:51 UTC. Two hours at USD 0.30
per hour reserves **USD 0.60** within the existing hosting allowance. The two
predeclared 200-request configurations each have a USD 1 inference ceiling
inside the shared allowance. Cleanup will record the observed serving
lifetime separately. These reservations do not add to the USD 635 reserve
([intent](round2/serving/a-extract-e2-lr03/intent.json),
[hosting reservation](round2/serving/reservations.json),
[validation state](round2/serving/a-extract-e2-lr03/validation.json)).

## T78 worker-loss hosting interval, 12 December 2026 UTC

A2 had no live validation worker from BuildCoordinator's loss observation at
01:27:10 UTC until replacement J708 started at 02:00:16 UTC. That interval
is 1,986 seconds. At the dated USD 0.30/hour hosting estimate, the interval
accounts for **USD 0.165500** of the existing USD 0.60 two-hour reservation.
It is not an additional charge or reserve. Provisioning was still reported
as `creating`, so this is an upper-bound hosting proxy, not an invoice.
The independent recurring safety monitor remained active. The original
03:18:51 UTC expiry was not extended
([intent](round2/serving/a-extract-e2-lr03/intent.json),
[state](round2/serving/a-extract-e2-lr03/state.json),
[dated rate](lab00/prices.json)). Final cleanup accounting covers the entire
observed lifetime and includes this interval; do not add it again.

The one-epoch A extractor also completed with 2,582,557 service-reported
training tokens, estimated at **USD 9.29720520** using USD 3.60 per million.
This replaces its conservative USD 16.05 training reservation within the
existing allowance; it is not additional to that reserve
([status](round2/training/a-extract-e1-lr03/status.json),
[dated rate](lab00/prices.json)). No training job was submitted again during
worker recovery.

## T78 three-epoch A pilot completed, 12 December 2026 UTC

The A extractor at three epochs succeeded at 02:37:20 UTC with 7,747,671
service-reported training tokens. At the dated USD 3.60 per million-token
estimate, this is **USD 27.89161560**, within its USD 48.16 conservative
reservation. It replaces that candidate's estimate within the existing
training allowance; it is not added to the allowance. All three A pilot
training jobs have now succeeded, with estimated usage costs totalling
**USD 55.78323120**. Validation and selection remain separate and incomplete
([A3 status](round2/training/a-extract-e3-lr03/status.json),
[A1 status](round2/training/a-extract-e1-lr03/status.json),
[A2 status](round2/training/a-extract-e2-lr03/status.json),
[dated rate](lab00/prices.json)). No training job was resubmitted.

## T78 A2 validation and deletion, 12 December 2026 UTC

The two completed first-attempt validation configurations retain inference
estimates of USD 0.07390726 (medium) and USD 0.13268502 (high), totalling
**USD 0.20659228** within the existing inference allowance. This includes
the full reservations for six medium and five high error responses whose
usage is unverified. No retry replaces an error
([medium](round2/a-extract/validation/a-extract-e2-lr03-medium-8192.json),
[high](round2/a-extract/validation/a-extract-e2-lr03-high-8192.json)).

Exact deployment absence was confirmed at 02:57:37 UTC. The recorded
5,919.298996-second lifetime, from ARM creation to confirmed absence,
estimates **USD 0.49327492** hosting at the dated USD 0.30/hour rate.
It remains inside the original USD 0.60 hosting reservation. The earlier
USD 0.165500 worker-loss interval is already included; do not add it again.
No deadline was renewed. These are usage estimates, not invoices
([cleanup receipt](round2/serving/a-extract-e2-lr03/state.json),
[dated rate](lab00/prices.json)).


<!-- T78 temporary serving a-extract-e2-lr03 -->
Temporary pilot `fsi-r2-a-extract-e2-78a1` was confirmed absent at 2026-12-12T02:57:37+00:00. Observed lifetime estimate: 1.644250 hours at USD 0.30/hour, **USD 0.493275**. Basis: ARM createdAt to confirmed absence; not an invoice. Owner T78. [Receipt](round2/serving/a-extract-e2-lr03/state.json), [dated pricing](lab00/prices.json).


## T78 one-epoch B pilot completed, 12 December 2026 UTC

The B classifier at one epoch succeeded at 03:11:45 UTC with 4,163,862
service-reported training tokens. At the dated USD 3.60 per million-token
rate, this estimates **USD 14.98990320**, within its USD 25.58 conservative
reservation. The four completed pilots now total **USD 70.77313440** in
estimated training usage. This replaces the candidate reservation within
the current allowance; it is not added to that allowance or represented
as an invoice. B epochs 2 and 3 remain running, and validation is separate
([B1 status](round2/training/b-code-e1-lr03/status.json),
[dated rate](lab00/prices.json)). No job was submitted again.


## T78 A1 temporary validation window, 12 December 2026 UTC

The queue recorded the original A1 serving intent at 2026-12-12T03:21:25.974193+00:00
for `fsi-r2-a-extract-e1-78a1`, with fixed delete-by 2026-12-12T05:21:25.974193+00:00.
Its two-hour USD 0.60 hosting ceiling is inside the existing USD 35 hosting
allowance. Each predeclared 200-row first-attempt configuration has a USD 1
inference ceiling inside the existing inference allowance. These are
reservations, not completed measurements or additional task allowances.
Exact state, observed usage and confirmed deletion must be reconciled later
([intent](round2/serving/a-extract-e1-lr03/intent.json),
[state](round2/serving/a-extract-e1-lr03/state.json),
[validation](round2/serving/a-extract-e1-lr03/validation.json),
[dated rate](lab00/prices.json)).


## T78 pilot accounting correction, 12 December 2026 UTC

Explicit service billing events report 45,370,332 billed training tokens
across all six pilots. At the dated USD 3.60 per million-token estimate,
this is **USD 163.33319520**. This supersedes the earlier spending estimates
based on `status.trained_tokens`. The earlier four-pilot total of
USD 70.77313440 becomes **USD 79.42439520 for those same four jobs**.
B2 adds USD 33.56352000 and B3 USD 50.34528000 within the existing
training reserve. These replace earlier estimates; do not add them twice
([accounting and source hashes](round2/pilot-accounting-20261212.json),
[rate card](lab00/prices.json),
[Azure pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).

The twelve completed inference captures total **USD 0.78922522**:
USD 0.73290886 from reported usage and USD 0.05631636 retained for
unknown usage. This includes 21 saved error reservations and no pending
dispatch reservation. Previously unreported completed totals are A1
USD 0.20701878, B1 USD 0.09260826, B2 USD 0.09324876 and B3
USD 0.08886881. Existing reference and A2 costs remain counted once.

Five confirmed-deleted deployments total **USD 1.78974343** in observed
hosting estimates. Their cleanup rows already exist. The A2 worker-loss
interval is included in its full lifetime, not an additional charge.
Combined training, hosting and inference estimates, including retained
unknown usage, are **USD 165.91216385**, not an invoice.

The T78 reserve remains USD 635. These usage corrections are inside it.
The recorded project reserve calculation remains USD 1,388.03; later
T79/T82 operations and retention still need mapping to existing commitments
before asserting current whole-project headroom.

If the predeclared validation trigger permits the A learning-rate 0.1 grid,
its frozen estimates are USD 64.21573440 nominal or USD 96.32360160
conservative. Keeping USD 124.18446960 for both remaining final models
leaves USD 16.15873360 within the USD 400 training allowance after that
fallback. This requires audited settlement of completed-pilot reservations
against billing receipts first: the live ledger still retains its original
USD 249.82199280. This report releases no reservation and admits no training
([accounting note](round2/pilot-accounting-20261212.md)).



<!-- T78 temporary serving a-extract-e1-lr03 -->
Temporary pilot `fsi-r2-a-extract-e1-78a1` was confirmed absent at 2026-12-12T04:21:21+00:00. Observed lifetime estimate: 0.990800 hours at USD 0.30/hour, **USD 0.297240**. Basis: ARM createdAt to confirmed absence; not an invoice. Owner T78. [Receipt](round2/serving/a-extract-e1-lr03/state.json), [dated pricing](lab00/prices.json).


<!-- T78 temporary serving b-code-e1-lr03 -->
Temporary pilot `fsi-r2-b-code-e1-78a1` was confirmed absent at 2026-12-12T05:49:41+00:00. Observed lifetime estimate: 1.131684 hours at USD 0.30/hour, **USD 0.339505**. Basis: ARM createdAt to confirmed absence; not an invoice. Owner T78. [Receipt](round2/serving/b-code-e1-lr03/state.json), [dated pricing](lab00/prices.json).

<!-- T82 round-3 base on validation -->
T82 untuned gpt-oss-20b on the round-3 **validation** split only (realism check, ROUND3-SPEC acceptance check 5), on one bounded Managed Compute deployment `fsi-lab01-r3base-82a` (one A100, at most 2 hours, deleted by its lifecycle job J788; scoring job J789). **Estimate USD 7.90** at USD 3.95/GPU-hour ([recorded rate evidence](lab00/managed-base-cost.json)). Time-based estimate, not an invoice; the actual lifetime is reconciled after deletion. Owner T82. Reconciled: the deployment lived from 06:55:13 to 09:03:02 UTC (2.13 GPU-hours, deletion was requested at 08:54:54 and completed 8 minutes later), so the time-based estimate is **USD 8.42**; invoice unverified ([deployment receipt](round3/base/managed-base-deployment.json)).

<!-- T82 round-3 base on validation, generator 1.7.6 -->
T82 untuned gpt-oss-20b on the final round-3 **validation** split (generator 1.7.6, commit 7916a53) only, as the realism check of ROUND3-SPEC acceptance check 5, on a second bounded Managed Compute deployment `fsi-lab01-r3base-82b` (one A100, at most 2 hours, deleted by its own lifecycle job). The first deployment (82a) scored the generator 1.0.0 split, which the realism reviews later replaced. **Estimate USD 7.90** at USD 3.95/GPU-hour ([recorded rate evidence](lab00/managed-base-cost.json)). Time-based estimate, not an invoice; reconciled after deletion. Owner T82. **Settled from the receipt:** created 08:54:43 UTC, deleted 10:58:22 UTC by J1021 (2.06 GPU-hours), about **USD 8.15** at the same rate, USD 0.25 above the estimate; the a-code pack scored the 1.7.7 split (commit e679217), the other three the 1.7.6 split (commit 7916a53), as each result file's `build` field records ([receipt](round3/base/managed-base-deployment-82b.json)).


<!-- T78 temporary serving b-code-e2-lr03 -->
Temporary pilot `fsi-r2-b-code-e2-78a1` was confirmed absent at 2026-12-12T06:59:44+00:00. Observed lifetime estimate: 1.105949 hours at USD 0.30/hour, **USD 0.331785**. Basis: ARM createdAt to confirmed absence; not an invoice. Owner T78. [Receipt](round2/serving/b-code-e2-lr03/state.json), [dated pricing](lab00/prices.json).


<!-- T78 temporary serving b-code-e3-lr03 -->
Temporary pilot `fsi-r2-b-code-e3-78a1` was confirmed absent at 2026-12-12T08:07:31+00:00. Observed lifetime estimate: 1.093129 hours at USD 0.30/hour, **USD 0.327939**. Basis: ARM createdAt to confirmed absence; not an invoice. Owner T78. [Receipt](round2/serving/b-code-e3-lr03/state.json), [dated pricing](lab00/prices.json).



<!-- T78 A3 first serving and validation estimate -->
T78 A3 first serving and first-attempt validation, 12 December 2026.
The prior two local preflight failures made no deployment or inference call;
[the fresh audit](round2/reconciliation/J803-a3-no-dispatch/audit.json) retains
their evidence. The following estimates are within the existing funded task,
not additional top-level allowances. No resource deadline is renewed.

| Operation | USD estimate or bound | Basis |
|---|---:|---|
| Temporary A3 serverless hosting | 0.60 | At most 2 hours at USD 0.30/hour |
| A3 medium-effort validation | 1.00 | Existing 200-first-attempt request ceiling |
| A3 high-effort validation | 1.00 | Existing 200-first-attempt request ceiling |

Total pre-dispatch bound: **USD 2.60**. Reconcile request usage and the exact
created-to-deleted lifetime after completion; these are estimates, not an
invoice. [Frozen request recipe](round2/recipe.json),
[dated rates](lab00/prices.json). Cleanup: exact owned incarnation under J736.

<!-- T79 preliminary difficulty probe -->
T79 preliminary difficulty probe on the interim calibration split (16 tasks, 4 codebases), on the existing deployments `gpt-6-astra` and `fsi-lab00-oss120b-b77a` (no new resource): **USD 2.333519**. gpt-6-astra used 98,860 input and 26,166 output tokens at USD 10 and USD 50 per million (USD 2.296900). gpt-oss-120b used 99,884 input and 36,056 output tokens at USD 0.15 and USD 0.60 per million (USD 0.036619). Dated retail rates are in [prices.json](lab00/prices.json). Grader validate and run checks report no separate charge ([frontier](lab04/t79/calibration-frontier-probe.json), [oss120b](lab04/t79/calibration-oss120b-probe.json)).

<!-- T79 probe RFT job probe1 -->
T79 probe RFT job `probe1` (MAI-Code-1.1-Flash, Developer tier, 67 interim training tasks, the 16-task interim calibration split as the validation file), cancelled by a durable BuildCoordinator watcher right after the Step 0 validation evaluation: **settled estimate USD 24.50** (0.613 h from 'Job started' to cancel at USD 40 per Developer job-hour, as in [T75 pricing](lab04/t75-retry1/pricing.json); 0.441 h of training, USD 17.66). The cancelled job emitted no billed-hours event, so the billing basis is UNVERIFIED ([receipts](lab04/t79/probe1/), [spend record](lab04/t79/spend.json)).

<!-- T79 probe RFT job probe2 -->
T79 probe RFT job `probe2` (generator 1.1.0, 83 training tasks, the 20-task calibration split as the validation file), cancelled right after Step 0 (`ftjob-2f47b3214d1e41bca8c442e539b08f67`): **settled estimate USD 30.46** (0.761 h from 'Job started' to cancel at USD 40 per Developer job-hour; 0.593 h of training, USD 23.72). No billed-hours event; billing basis UNVERIFIED ([receipts](lab04/t79/probe2/)).

<!-- T79 calibration signals generator 1.1.0 -->
T79 difficulty signals on the generator 1.1.0 calibration split (20 tasks) on the existing deployments `fsi-lab00-oss120b-b77a` and `gpt-6-astra` (no new resource): **USD 3.348717**. gpt-oss-120b used 123,592 input and 72,430 output tokens (USD 0.061997); gpt-6-astra used 122,312 input and 41,272 output tokens (USD 3.286720), at the rates of the preliminary probe ([oss120b](lab04/t79/calibration-oss120b-g110.json), [frontier](lab04/t79/calibration-frontier-g110.json)).

<!-- T79 probe RFT job probe3 -->
T79 probe RFT job `probe3` (generator 1.2.0, 83 training tasks, the 20-task calibration split as the validation file, `ftjob-c78e2a27dc984cc8be20a302752ae446`), cancelled by BuildCoordinator job J857 right after Step 0: **settled estimate USD 34.06** (0.851 h from 'Job started' at 23:21:03 to cancel at 00:12:08 UTC, at USD 40 per Developer job-hour; 0.638 h of training, USD 25.51). No billed-hours event; billing basis UNVERIFIED ([receipts](lab04/t79/probe3/)). Uploads deleted by BuildCoordinator job J890 ([receipt](lab04/t79/probe3/cleanup-files.json)).

<!-- T79 calibration signals generator 1.2.0 -->
T79 difficulty signals on the generator 1.2.0 calibration split (20 tasks), BuildCoordinator job J859, on the existing deployments `fsi-lab00-oss120b-b77a` and `gpt-6-astra` (no new resource): **USD 5.144804**. gpt-oss-120b used 123,298 input and 60,299 output tokens (USD 0.054674); gpt-6-astra used 122,018 input and 77,399 output tokens (USD 5.090130), at the rates of the preliminary probe ([oss120b](lab04/t79/calibration-oss120b-g120.json), [frontier](lab04/t79/calibration-frontier-g120.json)).

<!-- T79 MAI-Thinking-1 difficulty signal -->
T79 MAI-Thinking-1 difficulty signal on the generator 1.2.0 calibration split (20 tasks), BuildCoordinator job J864, on the short-lived Global Standard deployment `fsi-lab04-maithink-79c` (created and deleted by the job; pay per token, no hourly hosting meter in the [dated rate card](lab00/prices.json)): **settled USD 1.319596** at USD 2 input and USD 8 output per million tokens, as in Lab 0: 122,018 input (USD 0.244036) and 134,445 output tokens (USD 1.075560) in [the receipt](lab04/t79/calibration-maithinking-g120.json). Deployment deleted at 00:08:56 UTC ([receipt](lab04/t79/signals/fsi-lab04-maithink-79c-delete.json)).

<!-- T79 probe RFT job probe4 -->
T79 probe RFT job `probe4` (generator 1.3.0, 83 training tasks, the 20-task calibration split as the validation file, `ftjob-64fcfa94040f4820a414a0506ac2a3c5`), cancelled by BuildCoordinator job J891 right after Step 0: **settled estimate USD 50.96** (1.274 h from 'Job started' at 02:13:05 to cancel at 03:29:31 UTC, at USD 40 per Developer job-hour; 1.075 h of training, USD 43.00). No billed-hours event; billing basis UNVERIFIED ([receipts](lab04/t79/probe4/)). BuildCoordinator job J896 failed before its cleanup steps, so the job was marked cancelled and both uploads were deleted by hand at 04:40:29 UTC ([receipt](lab04/t79/probe4/cleanup-files.json)).

<!-- T79 calibration signals generator 1.3.0 -->
T79 difficulty signals on the generator 1.3.0 calibration split (20 tasks): gpt-oss-120b and gpt-6-astra on the existing deployments, BuildCoordinator job J892, **settled USD 5.154328**: gpt-oss-120b used 122,028 input and 62,656 output tokens (USD 0.055898), gpt-6-astra 120,748 input and 77,819 output tokens (USD 5.098430), at the rates of the preliminary probe ([oss120b](lab04/t79/calibration-oss120b-g130.json), [frontier](lab04/t79/calibration-frontier-g130.json)); MAI-Thinking-1 on the short-lived deployment `fsi-lab04-maithink-79d`, created and deleted (02:47:49 UTC) by BuildCoordinator job J893, **settled USD 1.444280**: 120,748 input (USD 0.241496) and 150,348 output tokens (USD 1.202784) at USD 2 and USD 8 per million ([receipt](lab04/t79/calibration-maithinking-g130.json), [deletion](lab04/t79/signals/fsi-lab04-maithink-79d-delete.json)).

<!-- T79 main RFT run main1 -->
T79 main RFT run `main1` (MAI-Code-1.1-Flash, Developer tier, 1 epoch, 83 training tasks, the frozen 40-task test split as the validation file, `ftjob-1418667cd2984c53b972db75bb7d26c3`, submitted 04:51:08 UTC on 13 December 2026): **estimate USD 760** (19.0 job-hours, the service's own estimated finish for this job, at USD 40 per Developer job-hour as in [T75 pricing](lab04/t75-retry1/pricing.json)); the 26 job-hour cost guard bounds it at about USD 1,040 (lead decisions Q55 and Q56, [pre-registration](lab04/t79/main1-preregistration.md)). **Settled estimate USD 1,013.01**: cancelled under the O32 stall rule at 06:18:37 UTC on 14 December 2026, 25.325 h after 'Job started' (04:59:06 UTC on 13 December) at USD 40 per Developer job-hour. Attempt 1 ran 14.866 h (USD 594.64) to 'Job failed. (attempt 1)' at 19:51:04 UTC; the service's retry ran 10.459 h with no training step. The service reported no billed-hours event, so whether the failed attempt or the stalled retry billed is UNVERIFIED; this is the upper bound ([collect](lab04/t79/main1/collect.json), [cancel](lab04/t79/main1/cancel.json)).

<!-- T79 main RFT run main2 -->
T79 main RFT run `main2` (O32 resubmission of main1's identical recipe and seed 956002718 after main1's service retry stalled; main1 was cancelled at 06:18:36 UTC on 14 December 2026, [receipt](lab04/t79/main1/cancel.json); its own line above is settled from the service's billing events once collected). MAI-Code-1.1-Flash, Global training tier, 1 epoch, 83 training tasks, the frozen 40-task test split as the validation file, `ftjob-c174e6c485c24513876ac8aa07a75220`, submitted 06:21:41 UTC on 14 December 2026: **estimate USD 1,520** (19.0 job-hours as for main1, at USD 80 per Global RFT hour, meter 'MAI code flash 11 RFT Gl Unit' in the [dated price list](v2/hc1/training_prices.json)); the 30-hour cost guard (O32 rule 2) bounds it at about USD 2,400. No spend limit applies (O19, O30). Settled from the service's billed-hours event, or 'Job started' to end, when the job ends. **Settled USD 900.00**: the job succeeded at 18:40:33 UTC on 14 December 2026 and the service reported 'Training hours billed: 11.250', at USD 80 per Global RFT hour ([collect](lab04/t79/main2/collect.json), `billed_events`). Its two uploaded files were deleted at 22:37:53 UTC ([receipt](lab04/t79/main2/cleanup-files.json)).

<!-- T79 frontier reference on the frozen test split -->
T79 frontier reference `gpt-6-astra` on the frozen 40-task test split (pre-registered reference, scored while main1 trains; no decision depends on it), on the existing shared deployment (no new resource), BuildCoordinator job J1014 started 13 December 2026: **settled USD 10.284180** (estimate was USD 10.40): 241,508 input and 157,382 output tokens at USD 10 and USD 50 per million as in the preliminary probe, 40 answers and no request errors ([receipt](lab04/t79/test-frontier.json)).

<!-- T79 main1 tuned deployment and test scoring -->
T79 `main1` tuned model: one Global Standard deployment `fsi-lab04-tuned-79m1` (owner T79, delete-by 8 hours after creation, deleted right after scoring), created, scored on the frozen 40-task test split and deleted by BuildCoordinator job J1016, which starts when J951 ends: **estimate USD 3.00** (about 3 hours of hosting at the T75 rate of about USD 0.36 per hour, plus about 245,000 input and 320,000 output tokens, at most about USD 1.00 at the T75 tuned-model rates; [T75 serving accounting](lab04/t75-retry1/serving-accounting.json)). Settled from the deletion receipt and the scoring receipt's token counts. **Settled USD 0.00**: not created. `main1` was cancelled under the O32 stall rule with no deployable model, so J1016 never deployed.

<!-- T79 main2 tuned deployment and test scoring -->
T79 `main2` tuned model: one Global Standard deployment `fsi-lab04-tuned-79m2` (owner T79, delete-by 8 hours after creation), created at 19:49:59 UTC on 14 December 2026, scored on the frozen 40-task test split and deleted at 20:40:57 UTC by BuildCoordinator job J1422 ([create](lab04/t79/main2/deployment-create.json), [delete](lab04/t79/main2/deployment-delete.json), [scoring](lab04/t79/test-tuned-main2.json)): **settled USD 1.120743**: 0.8494 hours of hosting at USD 0.36 per hour (USD 0.305800), 241,508 input tokens at USD 0.20 per million (USD 0.048302) and 638,868 output tokens at USD 1.20 per million (USD 0.766642), at the T75 tuned-model rates ([T75 serving accounting](lab04/t75-retry1/serving-accounting.json)). The frontier reference reused its cached answers, so it cost nothing new.

<!-- T79 main2 post-hoc parity rescoring -->
T79 `main2` post-hoc parity check (lead decision Q103, after the pre-registered deployed score was seen): one Global Standard deployment `fsi-lab04-tuned-79m2p` of the same final-step model (owner T79, delete-by 3 hours after creation, deleted in the same job), scoring the frozen 40-task test split once at reasoning effort `medium`, the RFT job's own sampling setting, by BuildCoordinator job J1485 started 14 December 2026: **estimate USD 1.20** (about 1 hour of hosting at USD 0.36 per hour, about 241,508 input and 280,000 output tokens at USD 0.20 and USD 1.20 per million, the T75 tuned-model rates; at most about USD 2.00 if every answer reaches the 16,000-token cap; [T75 serving accounting](lab04/t75-retry1/serving-accounting.json)). Settled from the job's deletion receipt and scoring receipt. **Settled USD 1.090200**: created 22:43:07 UTC and deleted 23:29:35 UTC on 14 December 2026, 0.7744 hours of hosting (USD 0.278800), 241,508 input tokens (USD 0.048302) and 635,915 output tokens (USD 0.763098) ([scoring](lab04/t79/test-tuned-main2-parity-medium.json), [deletion](lab04/t79/main2/parity/deployment-delete.json)).

<!-- T79 main2 calibration-only serving-parity diagnosis -->
T79 `main2` serving-parity diagnosis on the calibration split only (lead decision Q104, [pre-registration](lab04/t79/main2/parity/calibration-preregistration.md)): one Global Standard deployment `fsi-lab04-tuned-79m2c` of the same final-step model (owner T79, delete-by 2 hours after creation, deleted in the same job), 20 calls (5 calibration tasks, role `system` or `developer` times effort `medium` or `low`, 16,000-token cap), BuildCoordinator job J1489 started 14 December 2026: **estimate USD 0.65** (about 0.6 hours of hosting at USD 0.36 per hour, about 120,000 input tokens at USD 0.20 per million and at most 320,000 output tokens at USD 1.20 per million, the T75 tuned-model rates; [T75 serving accounting](lab04/t75-retry1/serving-accounting.json)). Settled from the job's receipt. **Settled USD 0.413611**: created 22:57:20 UTC and deleted 23:16:20 UTC on 14 December 2026, 0.3167 hours of hosting (USD 0.114000), 122,344 input tokens (USD 0.024469) and 229,285 output tokens (USD 0.275142) ([receipt](lab04/t79/main2/parity/calibration-diagnosis.json)).

<!-- T79 main2 calibrated parity rescoring -->
T79 `main2` calibrated parity rescoring (lead decision Q104; the one test rescoring the [pre-registered rule](lab04/t79/main2/parity/calibration-preregistration.md) allows after the calibration diagnosis chose role `developer` and effort `low`): one Global Standard deployment `fsi-lab04-tuned-79m2q` of the same final-step model (owner T79, delete-by 3 hours after creation, deleted in the same job), scoring the frozen 40-task test split once, BuildCoordinator job J1492 started 14 December 2026: **estimate USD 0.80** (about 1 hour of hosting at USD 0.36 per hour, about 241,508 input and 260,000 output tokens at USD 0.20 and USD 1.20 per million, the T75 tuned-model rates; [T75 serving accounting](lab04/t75-retry1/serving-accounting.json)). Settled from the job's deletion receipt and scoring receipt. **Settled USD 0.549320**: created 23:17:36 UTC and deleted 23:43:20 UTC on 14 December 2026, 0.4289 hours of hosting (USD 0.154400), 241,508 input tokens (USD 0.048302) and 288,849 output tokens (USD 0.346619) ([scoring](lab04/t79/test-tuned-main2-parity-low-developer.json), [deletion](lab04/t79/main2/parity/deployment-delete-calibrated.json)).

<!-- T78 completed pilot hosting settlement -->
O18 settlement, 12 December 2026: replaced the five completed pilot hosting
bounds of USD 0.60 each in the existing reservation file with their exact
deletion-receipt estimates, totaling **USD 1.7897434254**. Released unused
headroom: **USD 1.2102565746**. These costs were already recorded in the
individual cleanup entries above; this is no additional charge. Any A3
allocation is preserved. Training and inference amounts are unchanged.
[Existing state](round2/serving/reservations.json); [receipt audit](round2/pilot-accounting-20261212.md).


## T35 round-1 retention correction, 12 December 2026

Historical estimate, now settled by the [completed cleanup](#t35-completed-deployment-cleanup-13-december-2026).

The existing four-deployment operation above now carries a **USD 57.60**
48-hour hosting estimate: original allowance USD 28.80 plus **USD 28.80**
for the interval from each original deadline to its new deadline, 13 December
13:11 to 13:25 UTC. This is funded under the existing T78 consumer claim and
O19; T78 still requires the round-1 comparators (internal build note omitted).
It is a forward correction recorded after missed deadlines, not a claim that
the earlier overrun had a prelogged bounded extension.

Exact GET observations at 22:13 to 22:14 UTC give a cumulative lifetime
estimate of **USD 39.534657**, including **USD 10.734657** beyond the original
24-hour windows. That accrued amount is already inside the added USD 28.80;
the remaining estimate after those observations is **USD 18.065343**. Do not
add the accrued figure or the initial allowance to USD 57.60 again. No amount
has been released while the four deployments remain present. Settle against
confirmed absence and release unused hosting after deletion
([per-deployment timestamps and arithmetic](lab01/t35/inventory-20261212.json)).

These estimates assume continuous retention from each original ARM creation
and use the dated **USD 0.30 per deployment-hour** rate; they are not invoice
charges ([rate receipt](lab00/prices.json),
[pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).
This hosting is separate from T78's temporary pilot/final hosting allowance.
No inference, new deployment or training operation was performed. Q48 was
unanswered when the correction was recorded; no new lead approval is claimed.
T35 rechecks at 13 December 12:30 UTC and may clean up earlier upon release
([current resources](RESOURCES.md#t35-round-1-retention-correction-12-december-2026)).


<!-- T78 O20 hosting fsi-lab00-r2-base-o20a -->
O20 bounded hosting `fsi-lab00-r2-base-o20a`: estimate up to USD 7.90, owner T78, delete by 2026-12-13T06:13:10.430705+00:00. This is an estimate, not an invoice. [Dated pricing](lab00/prices.json).


<!-- T78 O20 hosting fsi-r2-b-code-o20a -->
O20 bounded hosting `fsi-r2-b-code-o20a`: initial estimate USD 0.60, owner T78, original delete-by 2026-12-13T06:13:19.830307+00:00. Deleted and confirmed absent at 05:01:04 UTC, 13 December. The 0.79319027-hour service-created-to-absence interval gives a settled hosting estimate of **USD 0.23795708**, releasing **USD 0.36204292** of unused hosting headroom. This replaces the initial estimate; it is not an additional charge or an invoice. [Deletion receipt](round2/scoped-hosting/b-code/state.json), [dated pricing](lab00/prices.json).

<!-- T78 O20 B first-response inference -->
O20 selected B-code sealed-v2 (100) and realistic (20) first responses:
initially **estimated USD 0.50** for tuned serverless inference, at USD 0.07 input and
USD 0.30 output per million tokens. Saved usage for 119 of 120 requests is
223,549 input and 53,437 output tokens, an estimated **USD 0.03167953**.
One sealed request ended with `APIConnectionError`; its usage is unknown,
so this is the recorded-usage subtotal, not the total invoice or a zero
charge for that request. This excludes the already logged hosting.
Untuned Managed Compute inference is included in its GPU hosting estimate,
so no serverless token charge is added for it. No retries or additional
samples are planned. [Dated pricing](lab00/prices.json),
capture contract (internal build note omitted).

<!-- T78 O20 A first-response inference -->
O20 selected A-extract sealed-v2 (100) and realistic (20) first responses,
after validation-only selection: initial estimate USD 0.50 for tuned
serverless inference. All 120 requests have saved usage: 117,866 input and
117,443 output tokens. At USD 0.07 input and USD 0.30 output per million,
the settled inference estimate is **USD 0.04348352**; unused inference
headroom is **USD 0.45651648**. This replaces the initial estimate, excludes
hosting and is not an invoice. Managed Compute inference remains included
in its existing GPU hosting estimate. Each item has one first response.
Sealed usage: `round2/scoped/t78-o20-20261213-a/a-extract/round2/sealed-v2/result.json`
(kept in the source repository; sealed items are not published),
[realistic usage](round2/scoped/t78-o20-20261213-a/a-extract/round2/realistic/result.json),
[dated pricing](lab00/prices.json), capture contract (internal build note omitted).


<!-- T78 temporary serving a-extract-e3-lr03 -->
Temporary pilot `fsi-r2-a-extract-e3-78a1` was confirmed absent at 2026-12-13T05:06:09+00:00. Observed lifetime estimate: 0.940139 hours at USD 0.30/hour, **USD 0.282042**. Basis: ARM createdAt to confirmed absence; not an invoice. Owner T78. [Receipt](round2/serving/a-extract-e3-lr03/state.json), [dated pricing](lab00/prices.json).


<!-- T78 O20 hosting fsi-r2-a-extract-o20a -->
O20 bounded hosting `fsi-r2-a-extract-o20a`: initial estimate USD 0.60, owner T78, original delete-by 2026-12-13T07:08:58.086636+00:00. Confirmed absent at 05:27:38.555136 UTC on 13 December. From service creation at 05:09:03.9544192 UTC, the 0.3096113103-hour interval gives a settled hosting estimate of **USD 0.09288339**, releasing **USD 0.50711661** of unused hosting headroom. This replaces the initial estimate; it is not an additional charge or an invoice. [Deletion receipt](round2/scoped-hosting/a-extract/state.json), [dated pricing](lab00/prices.json).


<!-- T78 A3 completed validation reconciliation 20261213 -->
## T78 A3 validation reconciliation, 13 December 2026 UTC

This reconciles the original **USD 2.60** pre-dispatch bound (USD 0.60 hosting
and USD 1.00 for each of two validation captures). A3 was confirmed absent at
05:06:09 UTC. Its exact lifetime hosting estimate is **USD 0.2820416628321012**,
already recorded above as USD 0.282042; this is not another hosting charge.
The existing [serving reservation](round2/serving/reservations.json) now uses
that deletion-receipt estimate and releases only the unused hosting headroom,
**USD 0.3179583371678988**.
[Deletion receipt](round2/serving/a-extract-e3-lr03/state.json).

| First-attempt validation | Requests with recorded token usage | Missing usage | Recorded input tokens | Recorded output tokens | Known token-cost subtotal, USD |
|---|---:|---:|---:|---:|---:|
| Medium effort | 191/200 | 9/200 | 191,441 | 111,901 | 0.04697117 |
| High effort | 195/200 | 5/200 | 195,694 | 228,018 | 0.08210398 |
| Total | 386/400 | 14/400 | 387,135 | 339,919 | 0.12907515 |

The recorded-usage subtotal uses USD 0.07 per million input tokens and
USD 0.30 per million output tokens from the [dated rate card](lab00/prices.json).
[Medium receipt](round2/a-extract/validation/a-extract-e3-lr03-medium-8192.json),
[high receipt](round2/a-extract/validation/a-extract-e3-lr03-high-8192.json).
Hosting plus recorded token usage is **USD 0.4111168128321012**, a known
subtotal, not an invoice or a complete A3 cost. Usage for 14 requests is
**unknown**, so the full inference and operation totals remain unavailable.
Missing usage is never priced as zero, and no unused inference headroom is
released by this entry. The earlier bound remains historical; known amounts
here replace its estimates rather than adding another operation charge.


<!-- T78 O20 base settlement -->
The shared O20 Managed Compute base `fsi-lab00-r2-base-o20a` was confirmed absent at 2026-12-13T05:21:10.740711+00:00. The service-created-to-absence interval from 2026-12-13T04:21:39.5365321Z is 0.9920011608 hours at USD 3.95/hour, a settled hosting estimate of **USD 3.91840459**. This replaces its initial USD 7.90 bound and releases **USD 3.98159541** of unused hosting headroom; it is not an additional charge or an invoice. Both packs completed 100 sealed-v2 and 20 realistic first responses on this shared host. [Cleanup receipt](round2/scoped-hosting/base/managed.json), [dated pricing](lab00/prices.json).

## T35 completed deployment cleanup, 13 December 2026

The existing four-deployment hosting operation is settled to a conservative
**USD 57.197504** lifetime estimate, replacing its USD 57.60 bound and
releasing **USD 0.402496** of unused allowance. This is one operation,
not a second charge. It assumes continuous hosting from original ARM creation
through the final confirmed absence at **2026-12-13T12:57:01.164984+00:00**, including the read-only
reconciliation interval ([absence proof](lab01/t35/absence-20261213.json)).

| Deployment | Lifetime hours through confirmation | USD estimate |
|---|---:|---:|
| `fsi-lab01-a-extract-6a01` | 47.754962 | 14.326489 |
| `fsi-lab02-a-code-6a01` | 47.697295 | 14.309189 |
| `fsi-lab01-b-extract-6a01` | 47.678624 | 14.303587 |
| `fsi-lab02-b-code-6a01` | 47.527465 | 14.258240 |

The total includes **USD 28.397504** after the original 24-hour deadlines.
It also includes **USD 16.954722** from Q48's release at 12 December
22:49:17 UTC through confirmed absence. Those intervals overlap and are
already inside the lifetime total; do not add them again. The fixed-time wait
missed the release and delayed cleanup. This is disclosed as a lifecycle
failure, not a funded extension after release. All four deletions were
confirmed before their amended deadlines. No further retention was added.

The rate remains the dated USD 0.30 per deployment-hour estimate. Invoice
charges are unverified ([rate receipt](lab00/prices.json),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
Four tuned model artifacts and all audit files remain preserved; no training,
inference or new deployment was performed by this cleanup. J1034's ambiguous
missing responses remain in its original journal. J1036 confirmed absence
using only GETs ([journal](lab01/t35/cleanup-20261213.json),
[confirmation](lab01/t35/absence-20261213.json)).

Sources: [rate receipt](lab00/prices.json),
[final lifecycle and arithmetic](lab01/t35/absence-20261213.json),
[resource disposition](RESOURCES.md#t35-completed-deployment-cleanup-13-december-2026).

<!-- T83 training a-extract-e1-lr03 -->
- 2026-12-13T17:15:36+00:00: T83 `a-extract-e1-lr03` SFT, estimated USD 67.306932. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 1 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/a-extract-e1-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/a-extract-e1-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training a-extract-e2-lr03 -->
- 2026-12-13T17:16:18+00:00: T83 `a-extract-e2-lr03` SFT, estimated USD 134.613864. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 2 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/a-extract-e2-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/a-extract-e2-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training a-extract-e3-lr03 -->
- 2026-12-13T17:17:21+00:00: T83 `a-extract-e3-lr03` SFT, estimated USD 201.920796. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 3 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/a-extract-e3-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/a-extract-e3-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training a-code-e1-lr03 -->
- 2026-12-13T17:18:40+00:00: T83 `a-code-e1-lr03` SFT, estimated USD 61.894033. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 1 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/a-code-e1-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/a-code-e1-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training a-code-e2-lr03 -->
- 2026-12-13T17:19:20+00:00: T83 `a-code-e2-lr03` SFT, estimated USD 123.788066. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 2 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/a-code-e2-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/a-code-e2-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training a-code-e3-lr03 -->
- 2026-12-13T17:19:53+00:00: T83 `a-code-e3-lr03` SFT, estimated USD 185.682100. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 3 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/a-code-e3-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/a-code-e3-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training b-extract-e1-lr03 -->
- 2026-12-13T17:21:32+00:00: T83 `b-extract-e1-lr03` SFT, estimated USD 76.233496. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 1 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/b-extract-e1-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/b-extract-e1-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training b-extract-e2-lr03 -->
- 2026-12-13T17:22:39+00:00: T83 `b-extract-e2-lr03` SFT, estimated USD 152.466991. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 2 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/b-extract-e2-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/b-extract-e2-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training b-extract-e3-lr03 -->
- 2026-12-13T17:23:32+00:00: T83 `b-extract-e3-lr03` SFT, estimated USD 228.700487. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 3 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/b-extract-e3-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/b-extract-e3-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training b-code-e1-lr03 -->
- 2026-12-13T17:24:31+00:00: T83 `b-code-e1-lr03` SFT, estimated USD 57.852911. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 1 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/b-code-e1-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/b-code-e1-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training b-code-e2-lr03 -->
- 2026-12-13T17:24:49+00:00: T83 `b-code-e2-lr03` SFT, estimated USD 115.705822. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 2 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/b-code-e2-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/b-code-e2-lr03/summary.json). Service telemetry, not an invoice.

<!-- T83 training b-code-e3-lr03 -->
- 2026-12-13T17:25:10+00:00: T83 `b-code-e3-lr03` SFT, estimated USD 173.558732. UTF-8 training-file bytes divided by 3, plus 50% margin; planning estimate, not measured tokens. 3 epochs, USD 3.60/million training tokens ([dated pricing basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)). [Operation intent](round3/training/b-code-e3-lr03/intent.json). Reconcile against terminal telemetry; this is not an invoice. Terminal receipt: `failed`, 0 reported training tokens; settled estimate USD 0.000000, replacing the earlier estimate. [Terminal summary](round3/training/b-code-e3-lr03/summary.json). Service telemetry, not an invoice.


<!-- T83 bs1-r1 amendment -->
T83 Q79 batch-size-one recovery plan: the A-extract epoch1/2/3 grid has an estimated USD 403.841592 training envelope. Conditional recovery for all four packs would total USD 1579.724230; other packs qualify only after an original terminal out-of-memory failure. These planning totals are not paid operations or additional reservations. Each actual operation receives its own estimate and terminal reconciliation below. The unchanged UTF-8 byte estimate and [dated token-rate basis](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) are detailed in the [prospective amendment](round3/recovery/bs1-r1/amendment.json). No recovery request has been sent at this entry.

<!-- T83 recovery bs1-r1 a-extract-e1-lr03-bs1-r1 -->
- 2026-12-13T18:21:34+00:00 (admitted): Recovery `a-extract-e1-lr03-bs1-r1`: USD 67.306932 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/a-extract-e1-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 10719996 reported training tokens; settled estimate USD 38.591986, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/a-extract-e1-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 a-extract-e2-lr03-bs1-r1 -->
- 2026-12-13T18:22:12+00:00 (admitted): Recovery `a-extract-e2-lr03-bs1-r1`: USD 134.613864 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/a-extract-e2-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 21439992 reported training tokens; settled estimate USD 77.183971, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/a-extract-e2-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 a-extract-e3-lr03-bs1-r1 -->
- 2026-12-13T18:23:01+00:00 (admitted): Recovery `a-extract-e3-lr03-bs1-r1`: USD 201.920796 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/a-extract-e3-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 32159988 reported training tokens; settled estimate USD 115.775957, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/a-extract-e3-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 a-code-e1-lr03-bs1-r1 -->
- 2026-12-13T22:04:53+00:00 (admitted): Recovery `a-code-e1-lr03-bs1-r1`: USD 61.894033 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/a-code-e1-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 10118526 reported training tokens; settled estimate USD 36.426694, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/a-code-e1-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 b-code-e1-lr03-bs1-r1 -->
- 2026-12-13T22:11:50+00:00 (admitted): Recovery `b-code-e1-lr03-bs1-r1`: USD 57.852911 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/b-code-e1-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 10543956 reported training tokens; settled estimate USD 37.958242, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/b-code-e1-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 b-extract-e1-lr03-bs1-r1 -->
- 2026-12-13T22:24:20+00:00 (admitted): Recovery `b-extract-e1-lr03-bs1-r1`: USD 76.233496 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/b-extract-e1-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 12038903 reported training tokens; settled estimate USD 43.340051, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/b-extract-e1-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 a-code-e2-lr03-bs1-r1 -->
- 2026-12-14T00:22:02+00:00 (admitted): Recovery `a-code-e2-lr03-bs1-r1`: USD 123.788066 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/a-code-e2-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 20237052 reported training tokens; settled estimate USD 72.853387, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/a-code-e2-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 b-extract-e2-lr03-bs1-r1 -->
- 2026-12-14T00:20:36+00:00 (admitted): Recovery `b-extract-e2-lr03-bs1-r1`: USD 152.466991 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/b-extract-e2-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 24077806 reported training tokens; settled estimate USD 86.680102, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/b-extract-e2-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 b-code-e2-lr03-bs1-r1 -->
- 2026-12-14T00:23:02+00:00 (admitted): Recovery `b-code-e2-lr03-bs1-r1`: USD 115.705822 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/b-code-e2-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 21087912 reported training tokens; settled estimate USD 75.916483, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/b-code-e2-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 a-code-e3-lr03-bs1-r1 -->
- 2026-12-14T00:25:23+00:00 (admitted): Recovery `a-code-e3-lr03-bs1-r1`: USD 185.682100 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/a-code-e3-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 30355578 reported training tokens; settled estimate USD 109.280081, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/a-code-e3-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 b-extract-e3-lr03-bs1-r1 -->
- 2026-12-14T00:26:15+00:00 (admitted): Recovery `b-extract-e3-lr03-bs1-r1`: USD 228.700487 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/b-extract-e3-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 36116709 reported training tokens; settled estimate USD 130.020152, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/b-extract-e3-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.

<!-- T83 recovery bs1-r1 b-code-e3-lr03-bs1-r1 -->
- 2026-12-14T00:27:19+00:00 (admitted): Recovery `b-code-e3-lr03-bs1-r1`: USD 173.558732 training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice. [Operation intent](round3/recovery/bs1-r1/training/b-code-e3-lr03-bs1-r1/intent.json). [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/). Terminal receipt: `succeeded`, 31631868 reported training tokens; settled estimate USD 113.874725, replacing the earlier estimate. [Terminal summary](round3/recovery/bs1-r1/training/b-code-e3-lr03-bs1-r1/summary.json). Service telemetry, not an invoice.


<!-- T83 validation hosting a-extract-e1-lr03-bs1-r1 -->
Validation host `fsi-r3-a-extract-e1-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T05:31:56.119694+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).


<!-- T83 validation hosting a-code-e1-lr03-bs1-r1 -->
Validation host `fsi-r3-a-code-e1-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T05:32:09.748719+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).

<!-- T83 validation a-code-e1-lr03-bs1-r1 sample0 -->
- 2026-12-14T01:37:17+00:00: T83 `a-code-e1-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.887888 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.

<!-- T83 validation a-extract-e1-lr03-bs1-r1 sample0 -->
- 2026-12-14T01:37:53+00:00: T83 `a-extract-e1-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.882259 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.


<!-- T83 validation hosting settled a-code-e1-lr03-bs1-r1 -->
`fsi-r3-a-code-e1-bs1-83v1` deleted at 2026-12-14T02:02:31.998770+00:00; observed hosting window 0.4865 hours, USD 0.1460 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/a-code-e1-lr03-bs1-r1/state.json).


<!-- T83 validation hosting settled a-extract-e1-lr03-bs1-r1 -->
`fsi-r3-a-extract-e1-bs1-83v1` deleted at 2026-12-14T02:03:30.368038+00:00; observed hosting window 0.5060 hours, USD 0.1518 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/a-extract-e1-lr03-bs1-r1/state.json).


<!-- T83 validation hosting a-extract-e2-lr03-bs1-r1 -->
Validation host `fsi-r3-a-extract-e2-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T08:04:05.071562+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).


<!-- T83 validation hosting b-code-e1-lr03-bs1-r1 -->
Validation host `fsi-r3-b-code-e1-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T08:04:09.799417+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).


<!-- T87 HC-1 LoRA target -->
T87 HC-1 spike: one gpt-oss-120b LoRA target `fsi-hc1-lora-87a` on 2 x H100_80GB GlobalManagedCompute, estimate up to USD 30 (2 GPUs x USD 7.91/GPU-hour x at most about 1.9 hours, guard delete-by at creation + 100 minutes plus cleanup). Adapter deployments add no separate GPU charge ([adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#billing-quota-and-limits)). Owner T87, logged 2026-12-14T04:23:43+00:00. Estimate, not an invoice. [Dated rate](lab00/prices.json).

<!-- T83 validation a-extract-e2-lr03-bs1-r1 sample0 -->
- 2026-12-14T04:09:43+00:00: T83 `a-extract-e2-lr03-bs1-r1` validation sample 0, 300 planned first requests, USD 0.882259 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt. Capture interrupted after 16 saved first answers; sample one did not start. This is the original full-sample planning estimate, not an executed-request count. [Interrupted capture](round3/recovery/bs1-r1/validation/a-extract-e2-lr03-bs1-r1/lifecycle/J1200-reconciliation.json).


<!-- T83 validation hosting settled a-extract-e2-lr03-bs1-r1 -->
`fsi-r3-a-extract-e2-bs1-83v1` deleted at 2026-12-14T04:28:50.562177+00:00; observed hosting window 0.3878 hours, USD 0.1163 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/a-extract-e2-lr03-bs1-r1/state.json).

<!-- T87 HC-1 serverless gpt-oss-120b check -->
T87 HC-1: create untuned gpt-oss-120b on serverless Global Standard, one short call, delete. Estimate under USD 0.01 (pay per token, one call). Owner T87, logged 2026-12-14T04:50:33+00:00. Estimate, not an invoice.

<!-- T87 HC-1 LoRA target settled -->
T87 HC-1: `fsi-hc1-lora-87a` and both adapters are deleted; the target was confirmed absent at 2026-12-14T05:31:59Z. Observed hosting window 04:24:54Z to 05:31:59Z: 1.12 hours x 2 GPUs x USD 7.91/GPU-hour = USD 17.69 estimated. The unused USD 12.31 of the USD 30 estimate is released. Estimate, not an invoice. [Deletion receipt](v2/hc1/run.json).

<!-- T87 HC-1 agentic RFT probes -->
T87 HC-1 agentic RFT access probes, 2026-12-14T05:57Z to 06:23Z: two tool-using RFT jobs were accepted and cancelled before any training step (`ftjob-2a35c4b6a10c41979ba288781d08f78f`, MAI-Code-1.1-Flash Developer, cancelled 06:01:47Z; `ftjob-523c3b0871ad4632a27a7f508b57981a`, gpt-oss-120b Global, cancelled 06:22:51Z). Six other submissions were rejected with HTTP 400 and created nothing. RFT bills training hours (USD 40/hour MAI Developer, USD 80/hour gpt-oss-120b Global, [dated meters](v2/hc1/training_prices.json)). No training started, so the estimate is USD 0, with an upper bound of USD 10 if the preprocessing minutes were billed. The Agent Optimizer checks (list, estimate, one rejected create) are free. Estimate, not an invoice. [Probe receipts](v2/hc1/).


<!-- T83 validation b-code-e1-lr03-bs1-r1 sample0 -->
- 2026-12-14T04:09:35+00:00: T83 `b-code-e1-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.875770 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt. Capture interrupted after 91 saved first answers; sample one did not start. This is the original full-sample planning estimate, not an executed-request count. [Interrupted capture](round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/lifecycle/J1200-reconciliation.json).


<!-- T83 validation hosting settled b-code-e1-lr03-bs1-r1 -->
`fsi-r3-b-code-e1-bs1-83v1` deleted at 2026-12-14T05:19:17.958039+00:00; observed hosting window 1.2267 hours, USD 0.3680 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/b-code-e1-lr03-bs1-r1/state.json).

<!-- T83 validation hosting b-extract-e1-lr03-bs1-r1 -->
Validation host `fsi-r3-b-extract-e1-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T11:06:10.847372+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).


<!-- T83 validation b-extract-e1-lr03-bs1-r1 sample0 -->
- 2026-12-14T07:14:57+00:00: T83 `b-extract-e1-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.887002 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt. Capture stopped after 51 saved first answers; sample 1 did not start. The 300 requests above are the original planning count, not the executed count. Saved service usage: 184128 input and 122869 output tokens, USD 0.049750 estimated at the dated rate. The unused planning estimate is released; this is not an invoice. [Interrupted capture](round3/recovery/bs1-r1/validation/b-extract-e1-lr03-bs1-r1/lifecycle/J1248-reconciliation.json).


<!-- T83 validation hosting settled b-extract-e1-lr03-bs1-r1 -->
`fsi-r3-b-extract-e1-bs1-83v1` deleted at 2026-12-14T07:33:21.794736+00:00; observed hosting window 0.4157 hours, USD 0.1247 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/b-extract-e1-lr03-bs1-r1/state.json).

<!-- T83 validation hosting a-extract-e3-lr03-bs1-r1 -->
Validation host `fsi-r3-a-extract-e3-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T12:51:47.251358+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).

<!-- T83 measurement hosting a-code-e1-resume2 -->
- T83 `fsi-r3-measure-a-code-e1-resume2` (validation, a-code): hosting estimate USD 5.400000; delete by 2026-12-15T03:24:55.168433+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 1.853859 hours, settled estimate USD 0.556158, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-e1-resume2/state.json).

<!-- T83 measurement hosting a-extract-e1-resume2 -->
- T83 `fsi-r3-measure-a-extract-e1-resume2` (validation, a-extract): hosting estimate USD 5.400000; delete by 2026-12-15T03:25:00.620053+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 1.972014 hours, settled estimate USD 0.591604, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e1-resume2/state.json).

<!-- T83 validation a-extract-e3-lr03-bs1-r1 sample0 -->
- 2026-12-14T08:59:35+00:00: T83 `a-extract-e3-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.882259 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt. Q93 attempt 2 stopped after 181 saved first answers; sample 1 did not start. The 300 requests above are the original planning count, not the executed count. Saved service usage: 635527 input and 279772 output tokens; USD 0.128418 estimated at the dated rate. The unused planning estimate is released; this is not an invoice. The retained diagnostic identifies a 90-second Azure CLI GET identity-check timeout; the underlying delay is UNVERIFIED. No third attempt is authorized. [Interrupted capture](round3/recovery/bs1-r1/validation/a-extract-e3-lr03-bs1-r1/lifecycle/J1261-reconciliation.json).

<!-- T83 validation hosting settled a-extract-e3-lr03-bs1-r1 -->
`fsi-r3-a-extract-e3-bs1-83v1` deleted at 2026-12-14T09:49:23.319582+00:00; observed hosting window 0.9435 hours, USD 0.2831 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/a-extract-e3-lr03-bs1-r1/state.json).

<!-- T83 validation continuation a-code-e1-resume2 -->
- T83 `a-code-e1-lr03-bs1-r1` continuation: 527 previously undispatched case/sample slots, 1979225 known input and 336483 output tokens; USD 0.23949065 settled inference estimate, replacing USD 1.559240 planning estimate. No missing usage. Hosting separate. [Receipt](round3/recovery/bs1-r1/validation/a-code-e1-lr03-bs1-r1/continuations/a-code-e1-resume2/lifecycle/J1267-reconciliation.json). [Dated rates](lab00/prices.json). Not an invoice.

<!-- T83 validation continuation a-extract-e1-resume2 -->
- T83 `a-extract-e1-lr03-bs1-r1` continuation: 524 previously undispatched case/sample slots, 1834966 known input and 655948 output tokens; USD 0.32523202 known-usage subtotal; 1 answer(s) lack usage, so total cost is unavailable. Retain USD 1.541757 planning estimate pending usage reconciliation; missing usage is not zero. Hosting separate. [Receipt](round3/recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/continuations/a-extract-e1-resume2/lifecycle/J1267-reconciliation.json). [Dated rates](lab00/prices.json). Not an invoice.

<!-- T83 validation hosting a-code-e2-lr03-bs1-r1 -->
Validation host `fsi-r3-a-code-e2-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T16:08:16.452533+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).

<!-- T83 validation a-code-e2-lr03-bs1-r1 sample0 -->
- 2026-12-14T12:09:58+00:00: T83 `a-code-e2-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.887888 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.

<!-- T83 validation hosting b-extract-e2-lr03-bs1-r1 -->
Validation host `fsi-r3-b-extract-e2-bs1-83v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T83, delete by 2026-12-14T16:08:19.900854+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).

<!-- T83 validation b-extract-e2-lr03-bs1-r1 sample0 -->
- 2026-12-14T12:10:14+00:00: T83 `b-extract-e2-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.887002 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.

<!-- T83 validation hosting settled b-extract-e2-lr03-bs1-r1 -->
`fsi-r3-b-extract-e2-bs1-83v1` deleted at 2026-12-14T12:49:12.244026+00:00; observed hosting window 0.6724 hours, USD 0.2017 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/b-extract-e2-lr03-bs1-r1/state.json).

<!-- T87 HC-1 F660 and F662 probes -->
T87 HC-1 round-2 probes, 2026-12-14T14:07Z onwards. (1) F660: one tool-using RFT submission on the account route with an ai.azure.com token, refused with HTTP 400, no job created, files deleted: USD 0. (2) F662: Agent Optimizer job `opt_0243e23fe94441578262e58b441b58ba` (one candidate, three inline queries, instructions only) on the hosted agent `fsi-hc1-optagent-87b` (1 vCPU, 2 GiB, code deploy), with pay-per-token deployments `fsi-hc1-optmodel-87b` (gpt-5.4) and `fsi-hc1-agentmodel-87b` (gpt-5.4-mini). The service's own estimate for a one-candidate job was USD 0.15 to 3.79 ([estimate receipt](v2/hc1/agent-optimizer.json)); hosted-agent compute for under 2 hours is not priced here (rate UNVERIFIED). Planning estimate up to USD 5 in total. Owner T87, logged 2026-12-14T14:20Z. Estimate, not an invoice. [Receipt](v2/hc1/agent-optimizer-hosted.json).

<!-- T87 HC-1 F662 optimizer probe settled -->
T87 HC-1 F662 settled: optimizer job `opt_823d01d133974bcb8b95ea05c7e90296` succeeded at 2026-12-14T14:35:27Z after one failed attempt (`opt_0243e23fe94441578262e58b441b58ba`, about 1.5 minutes). Token use for the successful job: agent 15,751 and evaluation 93,636 tokens on gpt-5.4-mini, optimization 9,451 tokens on gpt-5.4. The hosted agent lived 14:17:17Z to 14:38:50Z (about 22 minutes, 1 vCPU, 2 GiB), and both deployments were deleted by 14:38:59Z. Settled at under USD 1 estimated, so the rest of the USD 5 planning estimate is released. Estimate, not an invoice. [Receipt](v2/hc1/agent-optimizer-hosted.json).

<!-- T83 validation a-code-e2-lr03-bs1-r1 sample1 -->
- 2026-12-14T13:21:46+00:00: T83 `a-code-e2-lr03-bs1-r1` validation sample 1, 300 first requests, USD 0.887888 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.

<!-- T83 validation hosting settled a-code-e2-lr03-bs1-r1 -->
`fsi-r3-a-code-e2-bs1-83v1` deleted at 2026-12-14T14:33:05.014246+00:00; observed hosting window 2.4072 hours, USD 0.7222 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/a-code-e2-lr03-bs1-r1/state.json).

<!-- T88 HC-2 LoRA target -->
T88 HC-2 live dry run: one gpt-oss-120b LoRA target `fsi-hc2-lora-88a` on 2 x H100_80GB GlobalManagedCompute with adapters `fsi-hc2-rft10-88a` and `fsi-hc2-rft5-88a`, create requested 2026-12-14T15:10:10Z, delete-by 16:50:10Z (lifetime 100 minutes). Estimate up to USD 26.37 (2 GPUs x USD 7.91/GPU-hour x 100 minutes; plan budget USD 30). Adapter deployments add no separate GPU charge ([adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)). Content Safety: about 250 text records (50 inputs analysed and shielded, 150 outputs analysed), estimate under USD 0.50. Owner T88, job J1339, guard J1340. Estimate, not an invoice. [Lifecycle receipt](v2/hc2/lifecycle.json).

<!-- T83 measurement hosting a-extract-e2-cont1 -->
- T83 `fsi-r3-measure-a-extract-e2-cont1` (validation, a-extract): hosting estimate USD 5.400000; delete by 2026-12-15T09:13:19.313050+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.239705 hours, settled estimate USD 0.071912, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e2-cont1/state.json).

<!-- T83 validation continuation a-extract-e2-cont1 -->
- 2026-12-14T15:19:17+00:00: T83 `a-extract-e2-lr03-bs1-r1` continuation, 584 previously undispatched case/sample slots, USD 1.717727 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Interrupted capture: 61 saved responses from 61 intents; sample one did not start. Saved-response usage 209634 input and 74554 output tokens gives USD 0.037041 at the dated rates. This settles only the executed requests; the unused planned requests were never dispatched. [Preserved interruption](round3/recovery/bs1-r1/validation/a-extract-e2-lr03-bs1-r1/continuations/a-extract-e2-cont1/lifecycle/J1342-reconciliation.json). Service telemetry, not an invoice.

<!-- T83 measurement hosting b-extract-e1-cont1 -->
- T83 `fsi-r3-measure-b-extract-e1-cont1` (validation, b-extract): hosting estimate USD 5.400000; delete by 2026-12-15T09:13:44.076509+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.236545 hours, settled estimate USD 0.070963, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-extract-e1-cont1/state.json).

<!-- T83 validation continuation b-extract-e1-cont1 -->
- 2026-12-14T15:21:56+00:00: T83 `b-extract-e1-lr03-bs1-r1` continuation, 549 previously undispatched case/sample slots, USD 1.623182 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Interrupted capture: 35 saved responses from 36 intents; sample one did not start. Saved-response usage 121568 input and 69223 output tokens gives USD 0.029277 at the dated rates. One unresolved request has unknown usage; this saved-response subtotal is not the total operation cost. The planning estimate stays unreconciled. [Preserved interruption](round3/recovery/bs1-r1/validation/b-extract-e1-lr03-bs1-r1/continuations/b-extract-e1-cont1/lifecycle/J1342-reconciliation.json). Service telemetry, not an invoice. Q99 later permanently closes sample 0, ordinal 85 (`b-extract-r3val-0085`) as "dispatched, outcome and usage unknown". Its per-request planning estimate is USD 0.00325357: 22,742 JSON UTF-8 bytes / 2 = 11,371 estimated input tokens, plus the maximum 8,192 output tokens at the dated tuned rates. This amount is already part of the existing planning estimate, not an added operation; actual usage and the full operation cost remain unknown. The request must never be repeated. [Permanent closure](round3/recovery/bs1-r1/validation/b-extract-e1-lr03-bs1-r1/continuations/b-extract-e1-cont1/lifecycle/Q99-unknown-dispatch-closure.json).

<!-- T88 HC-2 LoRA target settled -->
T88 HC-2: `fsi-hc2-lora-88a` and both adapters are deleted; the adapters were confirmed absent at 15:39:21Z and 15:40:23Z, and the target at 2026-12-14T15:41:59Z. Observed hosting window 15:10:10Z (create sent) to 15:41:59Z: 0.53 hours x 2 GPUs x USD 7.91/GPU-hour = USD 8.39 estimated. The unused USD 17.98 of the USD 26.37 estimate is released. Content Safety: 50 inputs analysed and shielded plus 150 outputs analysed (250 text records, under USD 0.50). Inference on Managed Compute is billed through the GPU-hours above. Estimate, not an invoice. [Lifecycle receipt](v2/hc2/lifecycle.json).

<!-- T83 measurement hosting a-extract-e3-cont1 -->
- T83 `fsi-r3-measure-a-extract-e3-cont1` (validation, a-extract): hosting estimate USD 5.400000; delete by 2026-12-15T10:22:23.455112+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 1.896203 hours, settled estimate USD 0.568861, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e3-cont1/state.json). Original J1375 cleanup was unconfirmed; J1399 later verified exact absence. [Supplemental cleanup](round3/measurement-hosts/a-extract-e3-cont1/J1399-cleanup-reconciliation.json).

<!-- T83 validation continuation a-extract-e3-cont1 -->
- 2026-12-14T16:31:30+00:00: T83 `a-extract-e3-lr03-bs1-r1` continuation, 419 previously undispatched case/sample slots, USD 1.231620 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Interrupted capture: 97 saved responses from 97 intents; sample one did not start. Saved-response usage 334446 input and 151321 output tokens gives a settled inference estimate USD 0.068808 at the dated rates, replacing the earlier planning estimate. Every dispatched request has a saved response with complete usage; no request usage is unknown. The unused planned requests were never dispatched. [Preserved interruption](round3/recovery/bs1-r1/validation/a-extract-e3-lr03-bs1-r1/continuations/a-extract-e3-cont1/lifecycle/J1375-reconciliation.json). Service telemetry, not an invoice.

<!-- T83 measurement hosting b-code-e1-cont1 -->
- T83 `fsi-r3-measure-b-code-e1-cont1` (validation, b-code): hosting estimate USD 5.400000; delete by 2026-12-15T10:22:09.467161+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.607241 hours, settled estimate USD 0.182172, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-code-e1-cont1/state.json).

<!-- T83 validation continuation b-code-e1-cont1 -->
- 2026-12-14T16:32:24+00:00: T83 `b-code-e1-lr03-bs1-r1` continuation, 509 previously undispatched case/sample slots, USD 1.485358 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Interrupted capture: 103 saved responses from 103 intents; sample one did not start. Saved-response usage 409331 input and 77711 output tokens gives a settled inference estimate USD 0.051966 at the dated rates, replacing the earlier planning estimate. Every dispatched request has a saved response with complete usage; no request usage is unknown. The unused planned requests were never dispatched. [Preserved interruption](round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/continuations/b-code-e1-cont1/lifecycle/J1375-reconciliation.json). Service telemetry, not an invoice.

<!-- T101 MAI-1 notebook runs -->
- 2026-12-14T16:43:41Z: T101 MAI-1 notebook, two live runs (`12141139`, `12141142`), all deployments serverless and deleted. MAI-Thinking-1: 102 input and 594 output tokens at USD 2 / 8 per million = USD 0.004956. Microsoft-Decision-1.1: 210 tokens at USD 0.042 per million = USD 0.000009. MAI-Transcribe-2-Streaming: 10.62 audio seconds (run 2 only; run 1 sent no audio) at USD 0.54 per audio hour = USD 0.001593. MAI-Code-1.1-Flash base deployment and the MAI-Transcribe-2 file route were refused, so USD 0. Total about **USD 0.0066**. [Dated rates](v2/mai/retail-prices.json); usage in [run 1](v2/mai/mai01-run-12141139.json) and [run 2](v2/mai/mai01-run-12141142.json). Estimate, not an invoice.
- 2026-12-14T18:17:16Z: T101 MAI-1 notebook, live run 3 (`12141316`, review round 1 fixes), all deployments serverless and deleted. MAI-Thinking-1: 51 input and 223 output tokens = USD 0.001886. Microsoft-Decision-1.1: 106 tokens = USD 0.000004. MAI-Transcribe-2-Streaming: 10.62 audio seconds = USD 0.001593. Refused steps USD 0. Total about **USD 0.0035**; all three T101 runs about USD 0.0101. Same [dated rates](v2/mai/retail-prices.json); usage in [run 3](v2/mai/mai01-run-12141316.json). Estimate, not an invoice.
- 2026-12-14T19:07:58Z: T101 MAI-1 notebook, live run 4 (`12141406-03c1fc`, review round 2 fixes), all deployments serverless and deleted. MAI-Thinking-1: 51 input and 1,072 output tokens = USD 0.008678. Microsoft-Decision-1.1: 106 tokens = USD 0.000004. MAI-Transcribe-2-Streaming: 10.62 audio seconds = USD 0.001593. Refused steps USD 0. Total about **USD 0.0103**; all four T101 runs about USD 0.0204. Same [dated rates](v2/mai/retail-prices.json); usage in [run 4](v2/mai/mai01-run-12141406-03c1fc.json). Estimate, not an invoice.
- 2026-12-14T20:32:34Z: T101 MAI-1 notebook, review round 3 (F716 ownership tags): rehearsal run `12141527-715c9f` (git-ignored outputs/) and build run 5 `12141529-8a2e53`, all deployments serverless and deleted. Rehearsal: MAI-Thinking-1 51 input and 475 output tokens = USD 0.003902; Decision 106 tokens = USD 0.000004; Transcribe 10.62 audio seconds = USD 0.001593; about USD 0.0055. Build run: MAI-Thinking-1 51 input and 378 output tokens = USD 0.003126; Decision USD 0.000004; Transcribe USD 0.001593; about USD 0.0047. Refused steps USD 0. Total about **USD 0.0102**; all six T101 runs about USD 0.0306. Same [dated rates](v2/mai/retail-prices.json); usage in [build run 5](v2/mai/mai01-run-12141529-8a2e53.json). Estimate, not an invoice.
- 2026-12-14T21:14:01Z: T101 MAI-1 notebook, review round 4 (F734 per-kernel receipts): build run 6 `12141613-853ce9`, all deployments serverless and deleted. MAI-Thinking-1: 51 input and 901 output tokens = USD 0.007310. Microsoft-Decision-1.1: 106 tokens = USD 0.000004. MAI-Transcribe-2-Streaming: 10.62 audio seconds = USD 0.001593. Refused steps USD 0. Total about **USD 0.0089**; all seven T101 runs about USD 0.0395. Same [dated rates](v2/mai/retail-prices.json); usage in [build run 6](v2/mai/mai01-run-12141613-853ce9.json). Estimate, not an invoice.

<!-- T83 measurement hosting a-extract-e2-cont2 -->
- T83 `fsi-r3-measure-a-extract-e2-cont2` (validation, a-extract): hosting estimate USD 5.400000; delete by 2026-12-15T14:23:49.618442+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.121724 hours, settled estimate USD 0.036517, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e2-cont2/state.json).

<!-- T83 measurement hosting b-extract-e1-cont2 -->
- T83 `fsi-r3-measure-b-extract-e1-cont2` (validation, b-extract): hosting estimate USD 5.400000; delete by 2026-12-15T14:23:58.464546+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.118522 hours, settled estimate USD 0.035557, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-extract-e1-cont2/state.json).

<!-- T100 Managed Compute MC-1 and MC-2 build runs -->
- 2026-12-14T23:20Z: T100 MC-1 build run, `fsi-mc01-gptoss20b-045d02` (gpt-oss-20b, 1 x A100 80 GB, GlobalManagedCompute, East US 2): create request 22:35:48Z to confirmed delete 23:11:03Z = 0.587 GPU-hours at USD 3.95 = about **USD 2.32** (upper bound on billed time). Two chat calls, no token meter on Managed Compute. Receipt and dated rate: `evidence/v2/mc/mc01/` at commit 3516da4 (replaced by the round-2 run below). Estimate, not an invoice.
- 2026-12-14T23:20Z: T100 MC-2 build run, target `fsi-mc02-lora-a3288` (gpt-oss-120b LoRA template, 2 x H100 80 GB, GlobalManagedCompute) with adapters `fsi-mc02-rft10-a3288` and `fsi-mc02-rft5-a3288`: create request 22:38:00Z to confirmed delete 23:19:56Z = 0.699 hours x 2 GPUs at USD 7.91 = about **USD 11.06**; adapters add no separate meter. 300 scored calls plus 3 smoke calls. Lifecycle receipt: `evidence/v2/mc/mc02/lifecycle.json` at commit 3516da4 (replaced by the round-2 run below). Estimate, not an invoice. Round-1 total about **USD 13.38**.

<!-- T100 Managed Compute round-2 re-runs (review fixes) -->
- 2026-12-15T00:35Z: T100 MC-1 round-2 attempt `fsi-mc01-gptoss20b-dbab66`: the create was refused with HTTP 409 `RequestConflict` (another operation on the Foundry account); nothing was created, confirmed absent: **USD 0**. [Receipt](v2/mc/mc01-conflict-receipt.json); the RESOURCES row is `deleted`.
- 2026-12-15T00:35Z: T100 MC-1 round-2 run `fsi-mc01-gptoss20b-eff0b1` (gpt-oss-20b, 1 x A100 80 GB, GlobalManagedCompute, East US 2): create request 00:04:06Z to confirmed delete 00:27:49Z = 0.395 GPU-hours at USD 3.95 = about **USD 1.56** (upper bound on billed time). [Receipt](v2/mc/mc01/receipt.json), [dated rate](v2/mc/mc01/step1_quota_price.json). Estimate, not an invoice.
- 2026-12-15T00:35Z: T100 MC-2 round-2 run, target `fsi-mc02-lora-b116f` (gpt-oss-120b LoRA template, 2 x H100 80 GB, GlobalManagedCompute) with adapters `fsi-mc02-rft10-b116f` and `fsi-mc02-rft5-b116f`: create request 00:01:19Z to confirmed delete 00:34:38Z = 0.555 hours x 2 GPUs at USD 7.91 = about **USD 8.78**; adapters add no separate meter. 300 scored calls plus 3 smoke calls, 600 Content Safety checks. [Lifecycle receipt](v2/mc/mc02/lifecycle.json). Estimate, not an invoice. Round-2 total about **USD 10.34**; T100 total about **USD 23.72**.

<!-- T90 HC4 R0 calibration 90a -->
- 2026-12-14: T90 full development R0 calibration, target `fsi-hc4-r0-90a`, up to 240 minutes on 2 H100 GPUs at USD 7.91/GPU-hour: **USD 0 executed estimate after definite create refusal** (original plan USD 63.28). Owner T90; fixed delete-by is recorded before create, with independent guard. Managed Compute inference uses the GPU meter. [Dated rate](v2/hc1/prices.json). No billing API queried.
- 2026-12-14: T90 input/output Content Safety for up to 3,600 calibration observations: **USD 0 executed estimate after definite create refusal** (original plan USD 15); zero safety calls. No training submission is included.

- T90 calibration `90a` settled: numeric-template create was refused HTTP 400 before any resource existed. GPU and Content Safety executed estimates are USD 0; release the USD 63.28 and USD 15 planned amounts above. No inference ran. [Refusal and confirmed absence](v2/hc4/numeric-template-refusal.json). Any successor is a separate operation.

<!-- T90 HC4 R0 calibration 90b -->
- 2026-12-14: T90 supported-label calibration `fsi-hc4-r0-90b`: **USD 24.705567** estimated hosting for 93.7 minutes from create request to confirmed absence on 2 H100 GPUs at USD 7.91/GPU-hour (original maximum plan USD 63.28, unused estimate USD 38.574433 released). Inference uses this GPU meter. Target confirmed absent at 01:30:54 UTC on 15 December. This timestamp-based estimate is not an invoice. [Lifecycle](v2/hc4/calibration-summary.json), [dated rate](v2/hc1/prices.json).
- 2026-12-14: T90 `90b` input/output Content Safety: **USD 15** planning estimate retained for 7,200 recorded checks across 3,600 observations. Five checks returned service errors; no safety pass is claimed for B-extract. No training is included. [Calibration summary](v2/hc4/calibration-summary.json).

<!-- T90 HC4 descriptive frontier reference -->
- 2026-12-15: T90 `gpt-6-astra` descriptive reference completed 1,500 observations: **USD 69.915270 known-usage subtotal**, from 4,452,367 input and 507,832 completion tokens at the frozen uncached-input/output rates of USD 10 / 50 per million. One request error has missing usage, so the complete token cost remains unavailable; it is not USD 69.915270 or zero for that call. Original conservative plan was USD 700.54. Existing GlobalStandard deployment, no new hosting, no SDK retries. [Dated rates](lab00/prices.json), [usage and limitation](v2/hc4/frontier-summary.json).
- 2026-12-15: T90 descriptive frontier input/output Content Safety: **USD 7** planning estimate retained. Actual checks and errors are recorded in the [frontier summary](v2/hc4/frontier-summary.json). No training or sealed-final calls are included.

<!-- T90 native RFT grader service probe -->
- 2026-12-15: T90 bounded native Python-grader validation and gold/invalid parity probe across two existing training resources: **USD 1** planning allowance. No model inference, upload, deployment or training job. The service execution meter is UNVERIFIED; this allowance is not a zero-cost claim or an invoice. Fixed 20-minute request-admission window, 90-second timeouts and no SDK retries. [Grader API contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown).

- Probe completion: 30 operations attempted, 29 passed. Primary passed 15/15; secondary had one timeout with unknown delivery and no reward. The USD 1 allowance remains UNVERIFIED, not a measured charge. The first resumed launch stopped before any claim or request and is not an additional service run. [Receipt](v2/hc4/grader-service-probe.json).

<!-- T90 HC4 R1 calibration 90c -->
- 2026-12-15: T90 R1 target `fsi-hc4-r1-90c`, fixed maximum 240 minutes on two H100 GPUs: **USD 63.28** maximum planning estimate at USD 7.91 per GPU-hour. The measured schedule including reserves is 104.30 minutes; delete immediately when capture ends. [Dated rate](v2/hc1/prices.json), [registered schedule](v2/hc4/r1-schedule.json.gz).
- 2026-12-15: T90 R1 input/output Content Safety for up to 6,532 target observations: **USD 28** planning allowance. Record actual checks and errors after capture; this is not a measured charge. [Preparation](v2/hc4/r1-preparation.json).
- 2026-12-15: T90 owned `fsi-hc4-proposer-90c`, GPT-5.4 instruction proposals, at most two calls with at most 4,096 completion tokens each: **USD 20 UNVERIFIED planning allowance**. The allowance is not a verified model rate or a billed amount. Keep actual token usage; delete the owned deployment with the target. No output becomes training data. [Preparation and model observation](v2/hc4/r1-preparation.json).
- R1 `90c` startup settled at **USD 0**: the independent guard expired before the capture claim or cloud-client construction. No target, proposer, inference or training operation was admitted. Release this attempt's USD 63.28 GPU, USD 28 safety and USD 20 proposer planning allowances. A successor requires its own registration and operation lines. [Startup refusal](v2/hc4/r1-startup-90c.json).

<!-- T90 HC4 R1 calibration 90d -->
- 2026-12-15: T90 successor target `fsi-hc4-r1-90d`, fixed maximum 240 minutes on two H100 GPUs: **USD 6.714711** settled GPU-time estimate (1528 seconds from create intent to confirmed absence); replaces the USD 63.28 maximum planning estimate at USD 7.91 per GPU-hour. Retains the prior 6,532-call schedule and all gates; only startup sequencing and unique names change. Delete immediately after capture. [Dated rate](v2/hc1/prices.json), [unchanged schedule](v2/hc4/r1-schedule.json.gz).
- 2026-12-15: T90 `90d` input/output Content Safety for up to 6,532 target observations: **USD 28** planning allowance, not a measured charge. Actual checks and errors will be retained.
- 2026-12-15: T90 owned `fsi-hc4-proposer-90d`, GPT-5.4 instruction proposals, at most two calls and 4,096 completion tokens per call: **USD 20 UNVERIFIED planning allowance**. This is not a verified model rate or invoice. Retain actual token usage and delete with the target. Proposals change instructions only; no output becomes a training label. [Model observation and prior settings](v2/hc4/r1-preparation.json).


- `90d` stopped before model inference because the proposer settings wrapper omitted a computed identity property. Target and proposer deletion are confirmed. Content Safety and proposer inference estimates settle at **USD 0** because no inference was attempted; this is not a claim about unmetered service charges. [Terminal receipt](v2/hc4/r1-terminal-90d.json).

<!-- T90 native RFT grader project-route probe -->
- 2026-12-15: T90 separate primary project-route native Python-grader validation and parity probe, at most 15 operations: **USD 1 UNVERIFIED planning allowance**. It preserves the earlier account-route receipts. No model inference, upload, deployment or training job. The service execution meter remains unverified; this is not a measured charge. The request-admission window is 20 minutes, each request has a 90-second timeout and SDK retries are disabled. [Grader API contract](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown).

<!-- T90 Q113 prospective eligible training jobs, not yet armed or submitted -->
- 2026-12-15: T90 slot 1, Banking77 SFT on secondary, one epoch: **USD 11.564874 planning estimate**, recalculated from the frozen `training-90c-slot1` prepared bytes before arming. The 1,001 native training rows contain 1,895,447 UTF-8 message bytes; one planning token per byte plus 32 framing tokens per row gives 1,927,479 tokens at USD 6 per million. The original USD 110 envelope assumed a maximum-length instruction suffix; R1 rejected that challenger, so the registered recipe retains the original prompt. This is an unverified sizing convention, not tokenizer output or a measured charge. The original guard-timeout attempt and its corrected restart both stopped before any cloud operation; their paid-operation estimate is **USD 0**, and no training job was submitted. The final Q152 launch also failed unarmed at 20:38 UTC; slot 1 is not completed (time-boxed), and its USD 11.564874 prospective training estimate is released. [Final attempt](v2/hc4/training-preflight-90c-final.json). [Dated Global SFT rate](v2/hc1/training_prices.json), [unarmed failure receipt](v2/hc4/training-preflight-90c.json).
- 2026-12-15: T90 slot 5, B-code SFT on primary, one epoch: **USD 425 historical planning estimate, released under Q158; USD 0 training spend**. No slot-5 job was created because the unchanged path requires an accepted slot-1 job. The 2,400 native training rows contain 30,998,898 UTF-8 message bytes. The same conservative suffix/framing convention gives 70,402,098 planning tokens at USD 6 per million, rounded upward. This is an unverified estimate; recalculate from the selected prompt and prepared bytes before arming. [Dated Global SFT rate](v2/hc1/training_prices.json).
- 2026-12-15: T90 slot 7, B-code RFT on primary after slot 5 is terminal: **USD 3,840 historical maximum planning estimate, released under Q158; USD 0 training spend**. This earlier estimate assumed 48 hours at USD 80 per hour Global; no slot-7 job was created because SFT evidence is absent. Q113 fixes cancellation 30 minutes before the end and an earlier stop if the first available service completion estimate exceeds that trigger. This is a finite operating bound, not a runtime forecast or invoice. No job has been submitted. [Dated Global RFT rate](v2/hc1/training_prices.json).

<!-- T92 HC-6 MAI-3 incumbent serving -->
- 2026-12-15: T92 incumbent agent model (decision D1): one Global Standard deployment `fsi-mai03-agent-92a` of the T79 `main2` tuned MAI-Code-1.1-Flash, capacity 10, owner T92, delete-by 12 hours after creation, for the smoke test, the descriptive calibration on validation (20 tasks, 3 rollouts) and the R0 baseline on development (40 tasks, 3 rollouts): **USD 15** planning estimate (hosting USD 0.36 per hour for up to 12 hours, plus about 4 million input and 2 million output tokens at USD 0.20 and USD 1.20 per million; rounded up). Rates as in T79's serving lines above ([price page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)). [Receipts](v2/hc6/serving/).
- T92 first lifecycle of `fsi-mai03-agent-92a` (capacity 10, created 04:51, deleted 05:00 UTC): about **USD 0.06** of hosting. Its one smoke request was refused with HTTP 429: at capacity 10 the deployment allows 10 requests and 10,000 tokens per minute (read from the deployment's rate limits), below one agent turn's 16,000-token completion cap plus its prompt. Redeployed at capacity 100 under the same name, owner and estimate above. [Receipts](v2/hc6/serving/).
- T92 second lifecycle of `fsi-mai03-agent-92a` (capacity 100, created 05:01, deleted 05:48 UTC): about **USD 3.00**. Hosting about 0.8 hours at USD 0.36 is USD 0.28. The smoke test and the descriptive validation calibration (60 episodes, the smoke episode among them) used 2,739,029 input and 1,795,677 output tokens: USD 0.55 plus USD 2.15 at the rates above. Within the USD 15 estimate. [Calibration summary](v2/hc6/calibration.json), [receipts](v2/hc6/serving/).
- T92 decision D1 Agent Optimizer probe, 15 Dec 16:36 to 16:58 UTC: third lifecycle of `fsi-mai03-agent-92a` (capacity 100, created 16:36, deleted about 16:56 UTC; ARM NotFound confirmed 17:02 UTC), the gpt-5.4 optimization and evaluation model `fsi-mai03-optmodel-92a` (Global Standard, pay per token, created 16:42, deleted 16:55 UTC), the prompt agent `fsi-mai03-optagent-92a` (deleted 16:54 UTC) and job `opt_3de7ac864b4e429986f700deaacc638c`, which failed at the baseline after 79 seconds with no token usage reported. About **USD 0.25**: about 0.35 hours of MAI hosting at USD 0.36, plus one Chat Completions call and the optimizer's preparation calls. UNVERIFIED against billing (O30). [Probe](v2/hc6/optimizer-probe.md)

<!-- T90 HC4 R1 calibration 90e, terminal incomplete with confirmed cleanup -->
- 2026-12-15: T90 target `fsi-hc4-r1-90e`: **USD 8.217611 GPU-time estimate**, settled from the USD 63.28 maximum envelope. Creation requested 06:37:51 UTC; absence confirmed 07:09:01 UTC, 3,740 GPU-seconds at USD 7.91 per GPU-hour. Capture stopped after 200 B-code optimizer observations including one service error. This is not an invoice. [Dated rate](v2/hc1/prices.json), [terminal receipt](v2/hc4/r1-terminal-90e.json).
- 2026-12-15: T90 `90e` Content Safety: **USD 0.86 prorated planning estimate** from USD 28 times 200/6,532 retained target observations. Actual service volume and charge remain unmeasured; this settles the larger unused envelope without claiming a bill. [Terminal scope](v2/hc4/r1-terminal-90e.json).
- 2026-12-15: T90 owned `fsi-hc4-proposer-90e`: **USD 0 inference estimate**, zero proposer calls before the strict optimizer-baseline stop. The USD 20 prospective inference allowance is released. Deployment absence confirmed 07:04:34 UTC. [Terminal receipt](v2/hc4/r1-terminal-90e.json).

<!-- T83 measurement hosting a-extract-e2-cont3 -->
- T83 `fsi-r3-measure-a-extract-e2-cont3` (validation, a-extract): hosting estimate USD 5.400000; delete by 2026-12-16T00:58:33.854011+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 1.632438 hours, settled estimate USD 0.489732, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e2-cont3/state.json).

<!-- T83 validation continuation a-extract-e2-cont3 -->
- 2026-12-15T07:07:47+00:00: T83 `a-extract-e2-lr03-bs1-r1` continuation, 523 previously undispatched case/sample slots, USD 1.538641 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Final capture estimate: 523 saved responses, 0 unused slots never dispatched. Known usage from 509 answers is 1788584 input and 640141 output tokens, estimated USD 0.317243. 14 timeout answers have unknown service usage; the original input-bytes/2 and output-budget method estimates USD 0.040664 for those requests. Combined estimate USD 0.357907 replaces the earlier planning estimate; unused slots are released. Timeout usage remains unknown, so this is not a fully measured cost or an invoice. [Usage and estimation details](round3/verification/Q102/J1597/accounting.json). Historical requests are not charged again.

<!-- T83 measurement hosting b-extract-e1-cont3 -->
- T83 `fsi-r3-measure-b-extract-e1-cont3` (validation, b-extract): hosting estimate USD 5.400000; delete by 2026-12-16T00:58:46.761466+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 1.633603 hours, settled estimate USD 0.490081, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-extract-e1-cont3/state.json).

<!-- T83 validation continuation b-extract-e1-cont3 -->
- 2026-12-15T07:08:03+00:00: T83 `b-extract-e1-lr03-bs1-r1` continuation, 513 previously undispatched case/sample slots, USD 1.516940 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Final capture estimate: 457 saved responses, 56 unused slots never dispatched. Known usage from 442 answers is 1605044 input and 971794 output tokens, estimated USD 0.403891. 15 timeout answers have unknown service usage; the original input-bytes/2 and output-budget method estimates USD 0.043787 for those requests. Combined estimate USD 0.447678 replaces the earlier planning estimate; unused slots are released. Timeout usage remains unknown, so this is not a fully measured cost or an invoice. [Usage and estimation details](round3/verification/Q102/J1597/accounting.json). Historical requests are not charged again.

<!-- T90 Q115 one separately registered project-route grader successor -->
- 2026-12-15: T90 `grader-project-90b`, one native validation and 14 reward checks: **USD 1 UNVERIFIED planning allowance retained**, with no measured charge asserted. J1607 passed all 15 operations on the same primary project route and samples, using named 180-second requests, 30-minute admission and a 35-minute outer bound, zero retries. J1606 refused before authentication or any service request. Earlier 14/15 outcome retained. [Registration](v2/hc4/grader-project-90b-preparation.json), [result](v2/hc4/grader-project-90b.json).

<!-- T90 Q117 fresh both-pack R1 iteration, Banking77 first -->
- 2026-12-15: T90 target `fsi-hc4-r1-90f`: **USD 14.426961 duration-based GPU-time estimate**, replacing the USD 63.28 maximum planning estimate. Two GPUs at USD 7.91 per GPU-hour, from create request to confirmed absence; includes provisioning and cleanup. Complete and deleted, not an invoice. [Retained timestamps](v2/hc4/r1-90f/summary.json). [Dated rate](v2/hc1/prices.json), [registration](v2/hc4/r1-preparation-90f.json).
- 2026-12-15: T90 `90f` Content Safety: **USD 28 planning estimate retained** for the completed 6,532 target-call schedule. Service charge remains unmeasured. [Registered schedule](v2/hc4/r1-preparation-90f.json).
- 2026-12-15: T90 owned `fsi-hc4-proposer-90f`: **USD 20 UNVERIFIED planning allowance retained**, two proposer requests completed. Token usage is retained in the [calibration summary](v2/hc4/r1-90f/summary.json); service pricing remains unmeasured. Owned proposer deleted. [Registration and limit](v2/hc4/r1-preparation-90f.json).

<!-- T102 Route A admission smoke -->
- 2026-12-15T08:26Z-08:32Z: T102 Route A admission smoke, Programmed Training session `session_a0b0248c` (Qwen/Qwen3.8-27B, LoRA rank 32, GlobalStandard): 13 samples, one forward_backward and one optim_step, about 6 minutes. **USD 5 UNVERIFIED planning allowance**; no measured charge asserted and no billing query (O30). Closed, and the independent watchdog observed status succeeded. [Receipts](v2/rle/route-a-admission/summary.json).
- 2026-12-15T09:58Z: T102 Route A G1 baseline, Programmed Training session `session_fe83bd12` (Qwen/Qwen3.8-27B, LoRA rank 32, GlobalStandard): 64 development cases x 3 seeded rollouts at the base checkpoint, watchdog deadline 50 minutes. **USD 40 UNVERIFIED planning allowance**; no billing query (O30). Two earlier launch attempts (outputs g1-1, pilot-1) failed before any session create (Azure CLI token timeout), no charge.
- 2026-12-15T10:00Z: T102 Route A 20-step pilot (8 groups x 4, GRPO importance_sampling, LR 4e-5) plus trained-arm development eval (64 x 3), Programmed Training session `session_225575d6` (Qwen/Qwen3.8-27B, LoRA rank 32, GlobalStandard), watchdog deadline 60 minutes. **USD 60 UNVERIFIED planning allowance**; no billing query (O30).

<!-- T83 measurement hosting b-code-e1-cont2 -->
- T83 `fsi-r3-measure-b-code-e1-cont2` (validation, b-code): hosting estimate USD 5.400000; delete by 2026-12-16T04:00:42.736668+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.293886 hours, settled estimate USD 0.088166, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-code-e1-cont2/state.json).

<!-- T83 validation continuation b-code-e1-cont2 -->
- 2026-12-15T10:10:40+00:00: T83 `b-code-e1-lr03-bs1-r1` continuation, 406 previously undispatched case/sample slots, USD 1.183747 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Final capture estimate: 24 saved responses, 382 unused slots never dispatched. Known usage from 24 answers is 87183 input and 17806 output tokens, estimated USD 0.011445. All 24 saved responses contain complete service usage; no unknown-usage estimate is needed. The inference estimate USD 0.011445 replaces the earlier planning estimate; unused slots are released. This uses dated prices and is not an invoice. [Usage and estimation details](round3/verification/Q101-secondpair/J1640/accounting.json). Historical requests are not charged again.

<!-- T83 measurement hosting a-extract-e3-cont2 -->
- T83 `fsi-r3-measure-a-extract-e3-cont2` (validation, a-extract): hosting estimate USD 5.400000; delete by 2026-12-16T04:02:22.250761+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. Terminal receipt: `deleted`; observed 0.262388 hours, settled estimate USD 0.078716, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e3-cont2/state.json).

<!-- T83 validation continuation a-extract-e3-cont2 -->
- 2026-12-15T10:11:09+00:00: T83 `a-extract-e3-lr03-bs1-r1` continuation, 322 previously undispatched case/sample slots, USD 0.947081 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json). Final capture estimate: 21 saved responses, 301 unused slots never dispatched. Known usage from 21 answers is 75402 input and 28730 output tokens, estimated USD 0.013897. All 21 saved responses contain complete service usage; no unknown-usage estimate is needed. The inference estimate USD 0.013897 replaces the earlier planning estimate; unused slots are released. This uses dated prices and is not an invoice. [Usage and estimation details](round3/verification/Q101-secondpair/J1640/accounting.json). Historical requests are not charged again.

<!-- T102 pilot attempt 3 segment 1 -->
- 2026-12-15T10:20Z: T102 Route A pilot segment 1 (attempt 3), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Attempt 2 (session_225575d6) hung at step 1 and was unloaded by the watchdog; no step completed.
- 2026-12-15T10:45Z: T102 Route A pilot segment 1 (attempt 4), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Attempt 3 (session_7f0d0c8f) lost its driver at 10:24Z when the launching session ended; unloaded 10:43Z; no step saved. Attempt 4 is launched outside the job object (CIM Win32_Process).
- 2026-12-15T11:11Z: T102 Route B container registry fsirleacr06283 (Basic), about USD 0.17/day, UNVERIFIED (no billing query, O30). Details in internal/rle/evidence/SPEND.md.
- 2026-12-15T11:30Z: T102 Route A pilot segment from step 9 (attempt 5), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Resumes session_8386f164 checkpoint from pilot-4 (steps up to 8 done). Launched by outputs/t102-live/chain.ps1.
- 2026-12-15T11:36-11:58Z: T102 Route B (internal) publish rebuild, 6 local rollouts and an RLE smoke train job (4 GRPO steps), about USD 37 combined planning estimate, UNVERIFIED (no billing query, O30). Details in internal/rle/evidence/SPEND.md.
- 2026-12-15T12:13Z: T102 Route A pilot segment from step 15 (attempt 6), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Resumes session_b52a4ec2 checkpoint from pilot-5 (steps up to 14 done). Launched by outputs/t102-live/chain.ps1.
- 2026-12-15T13:48Z: T102 Route B (internal) RLE eval on 8 smoke validation tasks with the existing gpt-oss-120b serverless deployment as policy, under USD 1 planning estimate, UNVERIFIED (no billing query, O30). Route A paired eval and MC-2 attempt were offline or failed before any billable work (USD 0). Details in internal/rle/evidence/SPEND.md.

<!-- T83 Q132 J1749 terminal pre-PUT -->
- 2026-12-15T17:00:14Z: T83 A-code epoch-3 initial validation attempt (J1749), paid-operation estimate USD 0. No hosting intent, deployment PUT or inference request was dispatched; all 600 planned positions remain unrequested. The original 90-second deployment-existence GET timed out. This is an estimate, not a billing reconciliation. [Terminal receipt](round3/verification/Q125-initial/J1749/closeout.json).
- 2026-12-15T17:00:14Z: T83 B-code epoch-2 initial validation attempt (J1749), paid-operation estimate USD 0. No hosting intent, deployment PUT or inference request was dispatched; all 600 planned positions remain unrequested. The original 90-second deployment-existence GET timed out. This is an estimate, not a billing reconciliation. [Terminal receipt](round3/verification/Q125-initial/J1749/closeout.json).

<!-- T93 MC-3 bounded measurement 93a1215 -->
- 2026-12-15: T93 MC-3 `fsi-mc03-lora-93a1215`, one 2xH100 Global target: USD 8.59 GPU hosting estimate at USD 7.91/GPU-hour over the observed 17:54:39 to 18:27:14 UTC creation-to-absence window (32 minutes 35 seconds; original plan USD 15.82). Completed 96 load calls and 12 train-only teacher calls; 12 student labels prepared, no student training submitted. Adapter confirmed absent 18:23:24 UTC, then target 18:27:14 UTC. Azure AI Content Safety has a separate USD 1 planning allowance, UNVERIFIED. [Lifecycle](v2/mc/mc03/live/lifecycle.json), [independent absence checks](v2/mc/mc03/cleanup-observed.json), [dated Retail rates](v2/mc/mc03/rates.json). Estimates only; no billing API used. The original run summary retains exit 1 from a cleanup-status reporting defect; it does not negate the deletion receipts.
- 2026-12-15: T91 step 5 serverless deployments `fsi-lab03-oss120b-91a` (gpt-oss-120b version 1, Global Standard, capacity 1000) and `fsi-lab03-orch-91a` (gpt-5.4-mini 2026-03-17, Global Standard, capacity 500), created 19:55 UTC, delete-by 17 Dec 11:55 UTC (monitor `t91-serving-sweep`); pay per token, so no hosting charge. Live smoke of the 3A and 3D agent code (one optimizer case per family, three cases): planning estimate **USD 0.10** at USD 0.15 and 0.60 per million input and output tokens for gpt-oss-120b ([dated rates](lab00/prices.json)) and USD 0.75 and 4.50 for gpt-5.4-mini (the optimizer's own cost estimate in the [HC-1 receipt](v2/hc1/agent-optimizer-hosted.json)). Estimate, not an invoice. [Receipts](v2/hc5/serving/).

<!-- T96 Lab 6 llm_judge_rl integration -->
- 2026-12-15: T96 Lab 6 integration demonstration, one gpt-oss-120b GlobalStandard Programmed Training session, two optimizer calls and 28 policy/judge sample calls completed: **USD 5 planning estimate**, billing UNVERIFIED. Zero learning signal; no serving deployment. Independent unload observed 20:25:59Z; owned session and checkpoint scope confirmed absent after deletion 20:29:55Z, before the 20:50:41Z deadline. [Run status](v2/hc10/status.json), [cleanup](v2/hc10/live1/deletion.json).

<!-- T106 Managed Compute serving of RL adapters -->
- 2026-12-15: T106 one 2xH100 Global Managed Compute target `fsi-rle-mc2-c3e1a` (Qwen3.8-27B LoRA template) with two adapter deployments, created 18:47:11 UTC, target confirmed absent 20:18:07 UTC: 1.52 h x USD 15.82/h = **USD 24 estimate**, billing UNVERIFIED (O30). Adapters add no separate GPU charge. [Lifecycle](v2/rle/mc2-serving/lifecycle.json).
- 2026-12-15: T106 G4 Content Safety checks (Azure AI Content Safety text analysis and Prompt Shields): about 1,000 calls in the eval at 20:02 UTC plus the same again in the receipt re-check at 21:16 UTC. **USD 1 planning allowance**, UNVERIFIED (O30).
- 2026-12-15: T91 step 6, rung R0 on development (3 rollouts per case) through the hosted agents `fsi-lab03a-agent-91a` (135 cases, 405 rollouts) and `fsi-lab03d-agent-91a` (150 cases, 450 rollouts), one new session per rollout, on `fsi-lab03-orch-91a` (gpt-5.4-mini) and `fsi-lab03-oss120b-91a` (gpt-oss-120b). Planning estimate **USD 10** for tokens: about 0.010 USD per 3A rollout and 0.006 USD per 3D rollout at the smoke's measured usage, at USD 0.15 and 0.60 per million input and output tokens for gpt-oss-120b ([dated rates](lab00/prices.json)) and USD 0.75 and 4.50 for gpt-5.4-mini, with headroom for retries. Hosted-agent session compute (1 vCPU, 2 GiB, about 30 seconds per rollout) is not priced here (UNVERIFIED). Estimate, not an invoice. [Receipts](v2/hc5/).
- 2026-12-15: T91 step 6 R0 settled from measured tokens (rollout receipts `v2/hc5/3A/R0-development.json`, `v2/hc5/3D/R0-development.json`): 3A 405 rollouts, gpt-5.4-mini 5,761,551 input and 51,228 output tokens, gpt-oss-120b 3,733,382 and 1,696,816: **USD 6.13**; 3D 450 rollouts, gpt-5.4-mini 6,490,038 and 56,956, gpt-oss-120b 4,089,344 and 3,207,027: **USD 7.66**. Total **USD 13.79** against the USD 10 planning estimate (the orchestrator's input tokens were higher than the smoke suggested). This covers answered rollouts only (F941): 7 3A attempts (HTTP 500) and 4 3D attempts (dropped connections) failed and were retried, and any tokens they used inside the hosted container are not observable from the client. At one mean rollout each (USD 0.015 for 3A, USD 0.017 for 3D) they add about USD 0.17, so about **USD 13.96** in all. Same list prices as the estimate line; hosted-agent session compute still not priced (UNVERIFIED). Estimate, not an invoice.
- 2026-12-15: T91 step 7, rung R1 (Agent Optimizer) for Labs 3A and 3D on the HC-3 optimizer split (45 and 50 rows): serverless deployment `fsi-lab03-optmodel-91a` (gpt-5.4 2026-03-05, Global Standard, capacity 100), created 23:16 UTC, delete-by 17 Dec 11:16 UTC (monitor `t91-serving-sweep`), pay per token; one baseline evaluation run per lab (`azd ai eval run`, judge `fsi-lab03-orch-91a`, `builtin.task_level_rubric`) and one optimization job per lab (`azd ai agent optimize`, at most 3 candidates, optimization model `fsi-lab03-optmodel-91a`, model search over `fsi-lab03-orch-91a` and `fsi-lab03-optmodel-91a`). Every candidate calls the hosted agent and its specialists on every row. Planning estimate **USD 60** in total: about USD 1.6 per baseline pass at R0's measured USD 0.016 per rollout, and the HC-1 service estimate of USD 0.15 to 3.79 per candidate on 3 queries scaled to 45 or 50 rows ([estimate receipt](v2/hc1/agent-optimizer.json)). Hosted-agent session compute is not priced (UNVERIFIED). Estimate, not an invoice. [Receipts](v2/hc5/).
- T92 R0/G1 (16 Dec, after O60 deleted the earlier deployments): fourth lifecycle of `fsi-mai03-agent-92a` (capacity 100, created 01:31 UTC, delete-by 06:31 UTC, released by the run itself) for the R0 baseline and formal G1 on development (40 tasks, 3 rollouts, 120 episodes). **USD 10** planning estimate: up to 5 hours of hosting at USD 0.36 per hour, plus about 5.5 million input and 3.6 million output tokens (twice the calibration's 60 episodes) at USD 0.20 and USD 1.20 per million; rounded up. Settled against the run's token counts when it ends. [Receipts](v2/hc6/serving/).
- T92 R0/G1 settled (lead job J1819, 16 Dec 01:45 to 02:57 UTC; `fsi-mai03-agent-92a` lifecycle 4 created 01:31, deleted 02:57:54 UTC): about **USD 5.43**. Hosting about 1.44 hours at USD 0.36 is USD 0.52. The 120 development episodes used 5,162,644 input and 3,229,741 output tokens: USD 1.03 plus USD 3.88 at the rates above. Within the USD 10 estimate. UNVERIFIED against billing (O30). [R0 summary](v2/hc6/r0/development-48f5163fae6c78ca.json).
- T92 R1 (16 Dec, Agent Optimizer on the hosted agent, then rescoring): fifth lifecycle of `fsi-mai03-agent-92a` (capacity 100, created 04:11 UTC, delete-by 12:10 UTC), the gpt-5.4 optimization and judge model `fsi-mai03-optmodel-92a` (Global Standard, pay per token, created 04:15 UTC, delete-by 12:15 UTC), one real-task smoke (44,020 input and 24,403 output tokens) and optimizer job `opt_41f3af119113407498e28933ffe3a8c6` (20 optimizer tasks, baseline plus up to 3 candidates). **USD 40** planning estimate: up to 8 hours of MAI hosting at USD 0.36 (USD 2.88); about 80 optimizer episodes at about 44,000 input and 24,000 output tokens each (about USD 3); gpt-5.4 optimization and judging up to USD 15; and rescoring up to 3 candidates on development at about R0's USD 4.91 of tokens each (about USD 15); rounded up. Settled from the job's token counts and the rescoring summaries when R1 ends. [Receipts](v2/hc6/serving.md#r1-agent-optimizer-job).
- T92 MAI-Code-2-Flash access probe (16 Dec, 04:55 to 04:56 UTC): Global Standard deployment `fsi-mai03-code2-92a` (capacity 10, created and deleted within about a minute) and one Chat Completions call with 13 input and 4 output tokens. Under **USD 0.01**; MAI-Code-2-Flash rates were not checked (UNVERIFIED). [Probe](v2/hc6/code2-access-probe.json).
- T92 AC10 comparators (16 Dec, from 06:15 UTC): the incumbent's agent, tools, prompt and settings with only the model changed, scored on development (40 tasks, 3 rollouts, 120 episodes each), each on its own Global Standard deployment (capacity 100, pay per token, delete-by 10:15 UTC, released by its run): `fsi-mai03-code2-92b` (MAI-Code-2-Flash 2026-11-17, the model swap) and `fsi-mai03-think1-92a` (MAI-Thinking-1 2026-06-01, a comparator only, never training data). Smoke episodes on validation used 56,629 input and 14,673 output tokens (MAI-Code-2-Flash) and 6,469 and 16,000 (MAI-Thinking-1). **USD 60** planning estimate: MAI-Thinking-1 at [USD 2 input and 8 output per million](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/) on about R0's 5.2 million input and up to 4 million output tokens (about USD 43), and MAI-Code-2-Flash at R0's volume with its rates not checked (UNVERIFIED, planned at up to USD 15); rounded up. Settled from the summaries' token counts when the runs end. [Code-2 receipt](v2/hc6/comparators/code2/deployment-create.json), [Thinking-1 receipt](v2/hc6/comparators/thinking1/deployment-create.json).
- T92 R1 settled (16 Dec; `fsi-mai03-agent-92a` lifecycle 5 created 04:11, deleted 07:36:14 UTC by chain J1875; `fsi-mai03-optmodel-92a` deleted 06:27:36 UTC): about **USD 11.01**. MAI hosting about 3.42 hours at USD 0.36 is USD 1.23. Tuned MAI tokens at USD 0.2 input and 1.2 output per million: the optimizer job's agent calls 3,149,653 and 1,765,338 (USD 2.75), the smoke 44,020 and 24,403 (USD 0.04), and candidate 1's rescoring on development (120 episodes) 4,287,297 and 3,124,152 (USD 4.61). gpt-5.4 judging and optimization 855,609 input and 16,648 output tokens at USD 2.50 and 15.00 per million (rates UNVERIFIED): USD 2.39. Within the USD 40 estimate; the unused USD 29 is released. UNVERIFIED against billing (O30). [Rescoring summary](v2/hc6/r1/development-34eb436e7438d011.json), [optimizer record](v2/hc6/serving.md#r1-agent-optimizer-job).
- T92 AC10 comparators settled (16 Dec; `fsi-mai03-code2-92b` deleted 07:22:54 UTC, `fsi-mai03-think1-92a` deleted 08:41:08 UTC, both by their runs): about **USD 21.82**. MAI-Thinking-1, smoke plus 120 development episodes, 3,882,526 input and 1,397,373 output tokens at USD 2 and 8 per million: USD 18.94. MAI-Code-2-Flash, smoke plus 120 episodes, 5,003,802 input and 1,567,922 output tokens: USD 2.88 at MAI-Code-1.1-Flash's tuned rates as a proxy, because MAI-Code-2-Flash rates were not checked (UNVERIFIED). Both are pay per token; the [dated rate card](lab00/prices.json) has no hourly hosting meter for MAI-Thinking-1, and none is assumed for MAI-Code-2-Flash (UNVERIFIED). Within the USD 60 estimate; the unused USD 38 is released. UNVERIFIED against billing (O30). [Code-2 summary](v2/hc6/comparators/code2/development-01d124e0b12f3b48.json), [Thinking-1 summary](v2/hc6/comparators/thinking1/development-2de8cc40f42804a5.json).
- 2026-12-16T02:09Z: T108 RL environments training job (internal) for MAI-Code-2-Flash, smoke submission refused by the service (HTTP 400) before a job was created: **USD 0**. No files uploaded, no rollouts or sessions. Internal receipts only.


<!-- T107 validation hosting a-code-e3-lr03-bs1-r1 -->
Validation host `fsi-r3-a-code-e3-bs1-107v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T107, delete by 2026-12-16T06:33:34.775928+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).
DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED.

<!-- T107 validation a-code-e3-lr03-bs1-r1 sample0 -->
- 2026-12-16T02:36:58+00:00: T107 `a-code-e3-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.887888 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.
- 2026-12-16: T91 step 7 R1 (Agent Optimizer) settled from the jobs' own token counts ([route receipt](v2/hc5/R1-optimizer-route.json), `r1_results`): 3A `opt_0633003d60a34392b08669d8764c0bfa` and 3D `opt_6216c64a1cd44d29b2554b42f6d4a9c0`, each a baseline and 3 candidates on 45 and 50 rows. Every stage the service reports (agent, evaluation, optimization) priced at gpt-5.4-mini rates (USD 0.75 and 4.50 per million input and output tokens), the optimization stage and the 3D gpt-5.4 candidate at USD 2.50 and 15.00 (the rate implied by the service's own candidate estimate, UNVERIFIED against the price list), plus the specialists' gpt-oss-120b calls at R0's measured cost per rollout (207 and 229 agent calls): 3A **USD 8.01**, 3D **USD 9.11**. The two rubric-check runs (45 and 50 rows, `per_model_usage` in the receipt): **USD 1.92**. Total **USD 19.04** against the USD 60 planning estimate. The service's own candidate cost estimates (orchestrator tokens only) sum to USD 2.22 and 3.45. Stages may overlap, so this errs high. `fsi-lab03-optmodel-91a` deleted 16 Dec 03:11 UTC ([lifecycle receipt](v2/hc5/serving/fsi-lab03-optmodel-91a.json)); the unused estimate is released. Estimate, not an invoice.
- 2026-12-16: T91 step 7, R1 measured on development for 3A: the optimizer's best candidate (`cand_opt_0633003d60a34392b08669d8764c0bfa_0001`, rewritten tool descriptions) deployed as agent version 4 of `fsi-lab03a-agent-91a` (`azd ai agent optimize apply`, then `azd deploy`), 135 cases with 3 rollouts (405) on `fsi-lab03-orch-91a` and `fsi-lab03-oss120b-91a`, plus a 3-rollout smoke. Planning estimate **USD 7** at R0's measured USD 0.015 per rollout with headroom for longer tool descriptions. 3D needs no development run: its optimizer kept the baseline as best. Estimate, not an invoice. [Receipts](v2/hc5/).

<!-- T107 validation hosting settled a-code-e3-lr03-bs1-r1 -->
`fsi-r3-a-code-e3-bs1-107v1` deleted at 2026-12-16T03:05:52.170601+00:00; observed hosting window 0.5340 hours, USD 0.1602 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/a-code-e3-lr03-bs1-r1/state.json).
- 2026-12-16: T91 step 7 R1 3A development settled from measured tokens (rollout receipt `v2/hc5/3A/R1-development.json`, job J1841): 405 rollouts, gpt-5.4-mini 6,570,396 input and 49,534 output tokens, gpt-oss-120b 3,734,051 and 1,721,889: **USD 6.74** (plus the 3-rollout smoke, about USD 0.05), against the USD 7 planning estimate. No failed attempt. Same list prices as the R0 line; hosted-agent session compute not priced (UNVERIFIED). The serverless deployments `fsi-lab03-oss120b-91a` and `fsi-lab03-orch-91a` were deleted at 03:41 UTC on 16 December ([receipts](v2/hc5/serving/)); pay per token, so no hosting charge. Estimate, not an invoice.

<!-- T107 validation hosting b-code-e2-lr03-bs1-r1 -->
Validation host `fsi-r3-b-code-e2-bs1-107v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T107, delete by 2026-12-16T07:48:04.322346+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).
DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED.


<!-- T107 validation hosting b-extract-e3-lr03-bs1-r1 -->
Validation host `fsi-r3-b-extract-e3-bs1-107v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T107, delete by 2026-12-16T07:48:13.512248+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).
DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED.

<!-- T107 validation b-code-e2-lr03-bs1-r1 sample0 -->
- 2026-12-16T03:50:11+00:00: T107 `b-code-e2-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.13371782 estimated from saved service tokens and the dated rates. Replaces the planning estimate; unused estimate released. Hosting accounted separately; estimate, not an invoice. [Capture receipt](round3/recovery/bs1-r1/validation/b-code-e2-lr03-bs1-r1/sample0-receipt.json).

<!-- T107 validation b-extract-e3-lr03-bs1-r1 sample0 -->
- 2026-12-16T03:51:20+00:00: T107 `b-extract-e3-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.29586985 estimated from saved service tokens and the dated rates. Replaces the planning estimate; unused estimate released. Hosting accounted separately; estimate, not an invoice. [Capture receipt](round3/recovery/bs1-r1/validation/b-extract-e3-lr03-bs1-r1/sample0-receipt.json).

<!-- T107 validation b-code-e2-lr03-bs1-r1 sample1 -->
- 2026-12-16T04:40:46+00:00: T107 `b-code-e2-lr03-bs1-r1` validation sample 1, 300 first requests, USD 0.13244252 estimated from saved service tokens and the dated rates. Replaces the planning estimate; unused estimate released. Hosting accounted separately; estimate, not an invoice. [Capture receipt](round3/recovery/bs1-r1/validation/b-code-e2-lr03-bs1-r1/sample1-receipt.json).

<!-- T107 validation b-extract-e3-lr03-bs1-r1 sample1 -->
- 2026-12-16T04:44:34+00:00: T107 `b-extract-e3-lr03-bs1-r1` validation sample 1, 300 first requests, USD 0.29978755 estimated from saved service tokens and the dated rates. Replaces the planning estimate; unused estimate released. Hosting accounted separately; estimate, not an invoice. [Capture receipt](round3/recovery/bs1-r1/validation/b-extract-e3-lr03-bs1-r1/sample1-receipt.json).

<!-- T107 validation hosting settled b-code-e2-lr03-bs1-r1 -->
`fsi-r3-b-code-e2-bs1-107v1` deleted at 2026-12-16T05:22:40.851181+00:00; observed hosting window 1.5720 hours, USD 0.4716 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/b-code-e2-lr03-bs1-r1/state.json).

<!-- T107 validation hosting settled b-extract-e3-lr03-bs1-r1 -->
`fsi-r3-b-extract-e3-bs1-107v1` deleted at 2026-12-16T05:25:13.171538+00:00; observed hosting window 1.6117 hours, USD 0.4835 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/b-extract-e3-lr03-bs1-r1/state.json).

<!-- T107 measurement hosting a-extract-e3-t107 -->
- T107 `fsi-r3-measure-a-extract-e3-t107` (validation, a-extract): hosting estimate USD 1.200000; delete by 2026-12-16T09:49:46.841708+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.769924 hours, settled estimate USD 0.230977, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-extract-e3-t107/state.json).

<!-- T107 validation continuation a-extract-e3-t107 -->
- 2026-12-16T06:00:08+00:00: T107 `a-extract-e3-lr03-bs1-r1` continuation, 301 previously undispatched case/sample slots. Saved service usage: 1,053,049 input and 440,481 output tokens, USD 0.20585773 estimated using the dated tuned rates, replacing the USD 0.885272 planning estimate; unused estimate released. Hosting separate. DeveloperTier billing rate UNVERIFIED; estimate, not an invoice. [Usage and cleanup audit](round3/t107/a-extract-e3-capture-cleanup-20261216.json).

<!-- T107 measurement hosting a-code-e3-t107 -->
- T107 `fsi-r3-measure-a-code-e3-t107` (validation, a-code): hosting estimate USD 1.250000; delete by 2026-12-16T11:25:42.150138+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.511285 hours, settled estimate USD 0.153385, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-e3-t107/state.json).

<!-- T107 validation continuation a-code-e3-t107 -->
- 2026-12-16T07:26:21+00:00: T107 `a-code-e3-lr03-bs1-r1` continuation, 425 previously undispatched case/sample slots. Saved service usage: 1,592,379 input and 135,269 output tokens, USD 0.15204723 estimated using the dated tuned rates, replacing the USD 1.256927 planning estimate; unused estimate released. Hosting separate. DeveloperTier billing rate UNVERIFIED; estimate, not an invoice. [Usage and cleanup audit](round3/t107/a-code-e3-capture-cleanup-20261216.json).

<!-- T107 measurement hosting b-extract-e2-t107 -->
- T107 `fsi-r3-measure-b-extract-e2-t107` (validation, b-extract): hosting estimate USD 1.800000; delete by 2026-12-16T14:00:14.639118+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 1.517419 hours, settled estimate USD 0.455226, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-extract-e2-t107/state.json).

<!-- T107 validation continuation b-extract-e2-t107 -->
- 2026-12-16T08:10:56+00:00: T107 `b-extract-e2-lr03-bs1-r1` continuation stopped after 384 of 441 planned new positions. The 383 responses with saved usage contain 1,378,369 input and 850,006 output tokens: USD 0.35148763 known subtotal at the dated tuned rates. One retained request error has unknown usage, so the full inference estimate is unknown; it is not priced as zero. The original planning envelope was USD 1.303206. No repeat capture. Hosting settled separately; DeveloperTier-specific rates UNVERIFIED; estimate, not an invoice. [Partial usage audit](round3/t107/b-extract-e2-interruption-20261216/partial-audit.json).
- 2026-12-16: T91 steps 5-6 for 3B (joint rows): serverless deployments `fsi-lab03-oss120b-91a` (gpt-oss-120b, Global Standard, capacity 1000) and `fsi-lab03-orch-91a` (gpt-5.4-mini, capacity 500) created again at 08:29 UTC, delete-by 17 Dec 08:29 UTC, pay per token; hosted agent `fsi-lab03b-agent-91a` (version 1, azd deploy) with a Foundry User role; a local and a hosted 1-case smoke; R0 on development, 120 cases with 3 rollouts (360), through the lead job queue. Planning estimate **USD 7** at 3A R1's measured USD 0.017 per rollout. Hosted-agent session compute not priced (UNVERIFIED). Estimate, not an invoice. [Receipts](v2/hc5/serving/).
- 2026-12-16: T91 step 6 R0 3B development settled from measured tokens (rollout receipt `v2/hc5/3B/R0-development.json`, job J1896, scored by J1898): 360 rollouts, gpt-5.4-mini 3,582,686 input and 37,020 output tokens, gpt-oss-120b 2,767,239 and 1,553,271 (736 specialist calls): **USD 4.20**, against the USD 7 planning estimate. No failed attempt. Same list prices as the 3A R0 line; hosted-agent session compute not priced (UNVERIFIED). Estimate, not an invoice.
- 2026-12-16: T91 step 7, rung R1 (Agent Optimizer) for Lab 3B on its 40 joint optimizer rows (dataset `t91-opt-3b:1.0`): serverless deployment `fsi-lab03-optmodel-91a` (gpt-5.4 2026-03-05, Global Standard, capacity 100) created again at 12:16 UTC, delete-by 17 Dec 08:17 UTC, pay per token; one optimization job `opt_f69bb65833d142e7ab9779c72101ba41` (`azd ai agent optimize`, `builtin.task_completion`, eval model `fsi-lab03-orch-91a`, at most 3 candidates, model search over `fsi-lab03-orch-91a` and `fsi-lab03-optmodel-91a`). Planning estimate **USD 10**, scaled from the settled 3A job (USD 8.01 for 45 rows). Hosted-agent session compute not priced (UNVERIFIED). Estimate, not an invoice. [Receipts](v2/hc5/).
- 2026-12-16: T91 Lab 3C under fallback B (Q176) on the HC-3 optimizer (25) and HC-4 development (75) complaint rows, on the same serverless deployments `fsi-lab03-oss120b-91a` and `fsi-lab03-orch-91a` (pay per token): hosted agent `fsi-lab03c-agent-91a` (versions 1 and 2 by azd deploy; version 2 adds the UK coder files the first package missed) with a Foundry User role, a local and a hosted 1-case smoke; R0 on development, 75 cases with 3 rollouts (225), through the lead job queue, planning estimate **USD 5** at 3B R0's measured USD 0.012 per rollout; R1 Agent Optimizer job `opt_21ff1910642e4b2c9fd0d9415b5183fe` on dataset `t91-opt-3c:1.0` (25 rows, `builtin.task_completion`, at most 3 candidates, optimization model `fsi-lab03-optmodel-91a`), planning estimate **USD 6**, scaled from the settled 3A job. Hosted-agent session compute not priced (UNVERIFIED). Estimate, not an invoice. [Receipts](v2/hc5/serving/).
- 2026-12-16: T91 step 6 R0 3C development settled from measured tokens (rollout receipt `v2/hc5/3C/R0-development.json`, lead-queue job J1915): 225 rollouts, gpt-5.4-mini 2,199,924 input and 28,954 output tokens, gpt-oss-120b 1,568,029 and 1,018,937 (456 specialist calls): **USD 2.63**, against the USD 5 planning estimate. One attempt failed with HTTP 408 and was answered on a retry. Same list prices as the 3A R0 line; hosted-agent session compute not priced (UNVERIFIED). Estimate, not an invoice.


<!-- T107 validation hosting b-code-e3-lr03-bs1-r1 -->
Validation host `fsi-r3-b-code-e3-bs1-107v1`: estimate up to USD 1.20 at USD 0.30/hour, owner T107, delete by 2026-12-16T14:59:00.510935+00:00. Inference is logged separately. Estimate, not an invoice. [Dated rate](lab00/prices.json).
DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED.

<!-- T107 validation b-code-e3-lr03-bs1-r1 sample0 -->
- 2026-12-16T11:00:35+00:00: T107 `b-code-e3-lr03-bs1-r1` validation sample 0, 300 first requests, USD 0.875770 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.

<!-- T107 measurement hosting b-code-e1-t107 -->
- T107 `fsi-r3-measure-b-code-e1-t107` (validation, b-code): hosting estimate USD 1.500000; delete by 2026-12-16T16:06:57.458455+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.993728 hours, settled estimate USD 0.298118, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/b-code-e1-t107/state.json).

<!-- T107 validation continuation b-code-e1-t107 -->
- 2026-12-16T11:21:20+00:00: T107 `b-code-e1-lr03-bs1-r1` continuation, 382 previously undispatched case/sample slots, USD 1.114144 planning estimate. Input bytes/2 and maximum output budget. Hosting logged separately. [Dated rates](lab00/prices.json).

<!-- T107 validation b-code-e3-lr03-bs1-r1 sample1 -->
- 2026-12-16T11:38:16+00:00: T107 `b-code-e3-lr03-bs1-r1` validation sample 1, 300 first requests, USD 0.875770 planning estimate. Input bytes/2; maximum output budget; hosting accounted separately. [Dated rate](lab00/prices.json). Actual token estimate recorded in the capture receipt.


<!-- T107 validation hosting settled b-code-e3-lr03-bs1-r1 -->
`fsi-r3-b-code-e3-bs1-107v1` deleted at 2026-12-16T12:13:05.723360+00:00; observed hosting window 1.2351 hours, USD 0.3705 estimated. The unused estimate is released; this is not an invoice. [Cleanup receipt](round3/recovery/bs1-r1/hosting/b-code-e3-lr03-bs1-r1/state.json).
- 2026-12-16: T91 step 7 R1 (Agent Optimizer) for 3B and 3C settled from the jobs' own token counts, by the 3A and 3D method: every stage the service reports at gpt-5.4-mini rates (USD 0.75 and 4.50 per million input and output tokens), the optimization stage and the gpt-5.4 candidates' tokens at USD 2.50 and 15.00 (the rate implied by the service's own candidate estimate, UNVERIFIED against the price list), plus the specialists' gpt-oss-120b calls at R0's measured cost per rollout. 3C `opt_21ff1910642e4b2c9fd0d9415b5183fe` (25 rows, 121 agent calls, gpt-5.4 candidate tokens 509,279 and 20,395): **USD 4.45**. 3B `opt_f69bb65833d142e7ab9779c72101ba41` (40 rows, 190 agent calls, gpt-5.4 candidate tokens 932,127 and 8,030): **USD 7.03**. Total **USD 11.48** against the USD 10 (3B) and the 3C planning estimates. The service's own candidate estimates (orchestrator tokens only) sum to USD 2.00 and 3.21. Stages may overlap, so this errs high. `fsi-lab03-optmodel-91a` stays for the 3B R1 development run (its orchestrator is gpt-5.4), delete-by 17 Dec 08:17 UTC. Estimate, not an invoice. [Receipts](v2/hc5/).
- 2026-12-16: T91 step 7 R1 development runs, planning estimates from the R0 receipts: 3C candidate 2 (rewritten instructions, gpt-5.4-mini orchestrator; hosted agent `fsi-lab03c-agent-91a` version 3, lead-queue job J1921), 225 rollouts, about **USD 3.50** (R0 USD 2.63 plus longer instructions); 3B candidate 3 (orchestrator on `fsi-lab03-optmodel-91a`, gpt-5.4; hosted agent `fsi-lab03b-agent-91a` version 2, lead-queue spec T91-r1-3b), 360 rollouts, about **USD 11** (R0's 3,582,686 and 37,020 orchestrator tokens at gpt-5.4 rates plus R0's USD 1.35 specialist cost). Two 2-case smokes before them, under USD 0.10. Hosted-agent session compute not priced (UNVERIFIED). Settled from the receipts when the runs end. Estimate, not an invoice.
- 2026-12-16: T91 F1027 recipe check: hosted agent `fsi-lab03a-agent-91a` deployed from a new azd project folder at 14:33 UTC, its Foundry User role at 14:35 UTC, one smoke case (9,360 orchestrator tokens on `fsi-lab03-orch-91a` and two gpt-oss-120b calls), then role and agent deleted at 14:37 UTC: under **USD 0.02** in tokens; hosted-agent session compute not priced (UNVERIFIED). [Receipt](v2/hc5/serving/recipe-check-3A.json). Estimate, not an invoice.
- 2026-12-16: T91 step 7 R1 3C development settled from measured tokens (rollout receipt `v2/hc5/3C/R1-development.json`, lead-queue job J1921, hosted agent `fsi-lab03c-agent-91a` version 3 with candidate `cand_opt_21ff1910642e4b2c9fd0d9415b5183fe_0002`): 225 rollouts, gpt-5.4-mini 2,889,465 input and 22,209 output tokens, gpt-oss-120b 1,549,071 and 955,096 (452 specialist calls): **USD 3.07**, against the USD 3.50 estimate; the difference is released. Estimate, not an invoice.
- 2026-12-16: T109 (O67, O69 cap USD 30) A-code held-out pattern run on sealed-v3 and the original frozen round-1 test, planning estimate before any paid step: tuned epoch-2 host `fsi-r3-measure-a-code-selected-o67` (DeveloperTier, capacity 1000, at most 4 hours at USD 0.30/hour = USD 1.20) plus at most 400 calls (about 2.1 million input tokens at USD 0.07 and at most 3.3 million output tokens at USD 0.30 per million = USD 1.13); untuned base `fsi-lab03-a-code-base-107a` on Managed Compute (one A100 80 GB, two-hour fixed window at USD 3.95/hour = USD 7.90, no token meter). **USD 10.23 maximum**, within the O69 USD 30 cap. Each host is deleted as soon as its capture ends; settled figures follow the receipts. Estimate, not an invoice.
- 2026-12-16: T91 step 7 R1 3B development settled from measured tokens (rollout receipt `v2/hc5/3B/R1-development.json`, lead-queue job J1922, hosted agent `fsi-lab03b-agent-91a` version 2 with candidate `cand_opt_f69bb65833d142e7ab9779c72101ba41_0003`, orchestrator on `fsi-lab03-optmodel-91a`): 360 rollouts, gpt-5.4 3,866,250 input and 38,757 output tokens (USD 2.50 and 15.00 per million, UNVERIFIED as above), gpt-oss-120b 2,740,273 and 1,519,670 (731 specialist calls): **USD 11.57**, against the USD 11 estimate. 3B and 3C hosted agents and role assignments deleted 16 Dec (14:59 and 15:23 UTC); the three serverless deployments released after J1922. Estimate, not an invoice.
- 2026-12-16: T104 Route A G1 baseline (Qwen3.8-27B base, 96 development cases x 3 rollouts, balanced three buckets, grader 1.4), one Programmed Training session (GlobalStandard) under watchdog: USD 40 planning allowance, UNVERIFIED (no billing query, O30). Launched by outputs/t104-live/job.ps1 g1 through the lead job queue.
- 2026-12-16: T104 Route A 20-step pilot (T102 settings: 8 groups x 4 rollouts per step on the balanced train split) plus trained eval on development, first segment: USD 60 planning allowance; each resumed segment adds its own line (chain.ps1). UNVERIFIED (no billing query, O30). Launched by outputs/t104-live/job.ps1 pilot.
- 2026-12-16: T104 Route B (internal, O44): ACR fsirleacr21755 (Basic, about USD 0.17/day, UNVERIFIED) for the fsi_desk 1.1.0 remote build, plus ACR Tasks build minutes; deleted after publish. Detail in internal/rle/evidence/SPEND.md.
- 2026-12-16: T104 Route B (internal, O44): temporary gpt-4.1-mini deployment fsi-rle-t104-pol for one 9-task RLE eval, under USD 1 planning allowance, UNVERIFIED (O30); deleted after the eval.
- 2026-12-16: T104 Route A pilot attempt 1 stopped at step 5 of 20 (16:41 UTC, job J1939 cancelled): it started alongside G1 instead of after it (F1055) and trained on grader 1.4, which F1042 and F1053 show needs fixing. Session session_2916047d unloaded (watchdog receipt outputs/t104-live/watchdog-pilot-1-cleanup.json). Charge at most the USD 60 segment allowance above, UNVERIFIED (O30). No later segment ran. Kept as an ungated, superseded attempt; its numbers are not reported.

<!-- T107 measurement hosting a-code-selected-o67 -->
- T107 `fsi-r3-measure-a-code-selected-o67` (round3, a-code): hosting estimate USD 1.200000; delete by 2026-12-16T20:47:40.550459+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.166616 hours, settled estimate USD 0.049985, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-selected-o67/state.json).
- 2026-12-16: T104 Route B (internal, O44) torn down 16:48 UTC: the temporary deployment and ACR fsirleacr21755 deleted after about 35 minutes; under USD 1 in total, UNVERIFIED (O30).

<!-- T107 measurement hosting a-code-selected-o67r2 -->
- T107 `fsi-r3-measure-a-code-selected-o67r2` (round3, a-code): hosting estimate USD 1.200000; delete by 2026-12-16T22:11:21.333238+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.078315 hours, settled estimate USD 0.023494, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-selected-o67r2/state.json).

<!-- T107 managed-host fsi-lab03-a-code-base-107a -->
- T107 `fsi-lab03-a-code-base-107a` dedicated hosting, USD 7.900000 fixed-window estimate. One A100 GPU at USD 3.95/hour; provisioning and idle time included. [Immutable intent](round3/managed/fsi-lab03-a-code-base-107a/intent.json); [dated rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/). No token charge or repeated per-cell allocation. Reconcile after confirmed deletion.
- 2026-12-16 T109: `fsi-lab03-a-code-base-107a` was rejected by ARM at create (HTTP 400, versioned template reference no longer accepted, J1952). Nothing was created; settled estimate USD 0, replacing the USD 7.90 window estimate above. Replacement workload `fsi-lab03-a-code-base-109a` uses `labels/latest`.
- 2026-12-16T19:23Z: T104 Route A pilot segment from step 10 (attempt 3), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Resumes session_9cc82fc5 checkpoint from pilot-2 (steps up to 9 done). Launched by outputs/t104-live/chain.ps1.
- 2026-12-16T19:32Z: T104 Route A pilot segment from step 10 (attempt 4), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Resumes session_9cc82fc5 checkpoint fsi-desk-pilot-step-9-state from pilot-2. Launched by outputs/t104-live/job3.ps1.
- 2026-12-16T18:25Z: T104 Route A G1 attempt 2 (grader 1.6, J1954; 96 development cases x 3 rollouts, session_0487b5e5, unloaded 18:38Z), USD 40 planning allowance, UNVERIFIED (no billing query, O30).
- 2026-12-16T18:39Z: T104 Route A pilot attempt 2 (grader 1.6, J1954; steps 1 to 9, session_9cc82fc5, unloaded 19:23Z), USD 60 planning allowance, UNVERIFIED (O30).
- 2026-12-16T19:23Z: T104 pilot attempt 3 (the 19:23Z line) created no session (create failed with a TLS error; outputs/t104-live/pilot-3-reconcile.json): settled estimate USD 0, replacing its USD 60 allowance. The retry runs as attempt 4 onward (J1959, outputs/t104-live/job3.ps1), each segment with its own line.
- 2026-12-16T20:19Z: T104 Route A pilot segment from step 20 (attempt 5), USD 60 planning allowance, UNVERIFIED (no billing query, O30). Resumes session_4394d7a9 checkpoint fsi-desk-pilot-step-19-state from pilot-4. Launched by outputs/t104-live/job3.ps1.

<!-- T107 measurement hosting a-code-selected-o67r4 -->
- T107 `fsi-r3-measure-a-code-selected-o67r4` (round3, a-code): hosting estimate USD 1.200000; delete by 2026-12-17T03:26:24.618651+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.368899 hours, settled estimate USD 0.110670, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-selected-o67r4/state.json).

<!-- T107 managed-host fsi-lab03-a-code-base-109a -->
- T107 `fsi-lab03-a-code-base-109a` dedicated hosting, USD 7.900000 fixed-window estimate. One A100 GPU at USD 3.95/hour; provisioning and idle time included. [Immutable intent](round3/managed/fsi-lab03-a-code-base-109a/intent.json); [dated rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/). No token charge or repeated per-cell allocation. Reconcile after confirmed deletion.

<!-- T107 measurement hosting a-code-selected-o67r5 -->
- T107 `fsi-r3-measure-a-code-selected-o67r5` (round3, a-code): hosting estimate USD 1.200000; delete by 2026-12-17T05:10:17.366873+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.795569 hours, settled estimate USD 0.238671, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-selected-o67r5/state.json).

<!-- T107 managed-host fsi-lab03-a-code-base-109b -->
- T107 `fsi-lab03-a-code-base-109b` dedicated hosting, USD 7.900000 fixed-window estimate. One A100 GPU at USD 3.95/hour; provisioning and idle time included. [Immutable intent](round3/managed/fsi-lab03-a-code-base-109b/intent.json); [dated rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/). No token charge or repeated per-cell allocation. Reconcile after confirmed deletion.

<!-- T107 measurement hosting a-code-selected-o67r6 -->
- T107 `fsi-r3-measure-a-code-selected-o67r6` (round3, a-code): hosting estimate USD 1.200000; delete by 2026-12-17T07:11:57.966787+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 1.453462 hours, settled estimate USD 0.436039, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-selected-o67r6/state.json).

<!-- T107 managed-host fsi-lab03-a-code-base-109c -->
- T107 `fsi-lab03-a-code-base-109c` dedicated hosting, USD 7.900000 fixed-window estimate. One A100 GPU at USD 3.95/hour; provisioning and idle time included. [Immutable intent](round3/managed/fsi-lab03-a-code-base-109c/intent.json); [dated rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/). No token charge or repeated per-cell allocation. Reconcile after confirmed deletion.

<!-- T107 measurement hosting a-code-selected-o67r7 -->
- T107 `fsi-r3-measure-a-code-selected-o67r7` (round3, a-code): hosting estimate USD 1.200000; delete by 2026-12-17T10:32:54.879146+00:00. [Dated rate](lab00/prices.json). Inference logged separately; not an invoice. DeveloperTier hosting uses the dated GlobalStandard rate as a conservative planning proxy; the DeveloperTier hourly rate is UNVERIFIED. Terminal receipt: `deleted`; observed 0.880066 hours, settled estimate USD 0.264020, replacing the earlier estimate. [Cleanup receipt](round3/measurement-hosts/a-code-selected-o67r7/state.json).

<!-- T107 managed-host fsi-lab03-a-code-base-109d -->
- T107 `fsi-lab03-a-code-base-109d` dedicated hosting, USD 7.900000 fixed-window estimate. One A100 GPU at USD 3.95/hour; provisioning and idle time included. [Immutable intent](round3/managed/fsi-lab03-a-code-base-109d/intent.json); [dated rate](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/). No token charge or repeated per-cell allocation. Reconcile after confirmed deletion.

<!-- T107 heldout t109-a-code-o67r7 a-code sealed-v3 round3 -->
- 2026-12-17T07:28:16+00:00: T107 `t109-a-code-o67r7/a-code/sealed-v3/round3`, 100 first requests, USD 0.295310 planning estimate. Input bytes/2 and maximum output budget; hosting logged by its owner. [Dated rate](lab00/prices.json). Saved token telemetry supplies the capture receipt estimate.
- 2026-12-17T09:00:00+00:00: T109 settlement for o67r7. `t109-a-code-o67r7/a-code/sealed-v3/round3` sent no request (no `records.json`), so its USD 0.295310 planning estimate settles at USD 0. Tuned host observed 0.880066 h (about USD 0.26). Base `fsi-lab03-a-code-base-109d` deleted 08:19:49 UTC after about 1.67 h (about USD 6.6 of the USD 7.90 window). Estimates, not an invoice.

<!-- T97 A7 live reachability smokes -->
- 2026-12-17T16:41:54Z: T97 A7 live reachability smoke (J2095), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder.
- 2026-12-17T19:22:44Z: T97 A7 live reachability smoke (J2096), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder.
- 2026-12-17T22:07:25Z: T97 A7 live reachability smoke (J2097), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder.
- 2026-12-18T01:17:09Z: T97 A7 live reachability smoke (J2098), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder.
- 2026-12-18T04:17:51Z: T97 A7 live reachability smoke (J2099), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder.
- 2026-12-18T10:56:26Z: T97 A7 live reachability smoke (J2100), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder.
- Each later T97 A7 validation run makes one more call of the same size (USD 0.00033), recorded with that run's source-only validation receipt.
- 2026-12-18T13:33:13Z: T97 A7 live reachability smoke (J2101, validation of record for RC `ad39bda0`), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder. Not in the RC reconciliation (lines 1-1959), which it postdates.
- 2026-12-18T16:52:03Z: T97 A7 live reachability smoke (J2102, validation of candidate `34f1cf1f`), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt in the job's git-ignored validation folder. Not in the RC reconciliation (lines 1-1959), which it postdates.
- 2026-12-18T19:35:16Z: T97 A7 live reachability smoke (J2103, validation of record for RC `e18d6bc9`), one chat completion on the existing `gpt-6-astra` deployment (no deployment created): 13 input + 4 output tokens, USD 0.00033 estimate at USD 10 input / 50 output per million (the gpt-6-astra rate in the Lab 0 table above). Estimate, not an invoice; receipt `evidence/v2/t97/live-smoke.json` (source repository only). Not in the RC reconciliation (lines 1-1959), which it postdates.
