# Workshop verification receipts

## T7 Lab 5: V4 Managed Compute quota and serving checks, 11 December 2026 UTC

Owner: agent_a (T7). No resource was created, changed or deleted.

**V4 status: done (read-only).** Global quota exists, so the plan's optional deploy step
applies. The lead chose to defer the live `gpt-oss-120b` run until a W11 adapter
exists (BuildCoordinator Q15, option B). Follow-up task T41 then ran it on a
LoRA-enabled template that only the adapter flow offers. See [T41 below](#t41-lab-5-gpt-oss-120b-lora-adapter-route-11-december-2026-utc).

**V4 (read-only).** [check_v4.py](../labs/lab05/check_v4.py) ran at 09:11 UTC with the
project's Azure CLI profile. It made only ARM GETs with API version `2026-11-01`
for Managed Compute and `2025-06-01` for the catalog. Every call returned HTTP 200
([sanitized receipt](lab05/v4-managed-compute.json)).

| GPU type | Global used / limit | US Data Zone used / limit | Global capacity (GPUs) | US Data Zone capacity (GPUs) |
|---|---:|---:|---:|---:|
| A100_80GB | 1 / 8 | 0 / 0 | 326 | 326 |
| H100_80GB | 0 / 8 | 0 / 0 | 57 | 57 |
| H200_141GB | 0 / 8 | 0 / 0 | 402 | 15 |
| MI300_192GB | 0 / 8 | 0 / 0 | 3,627 | 1,396 |

The one A100 in use is T6's `fsi-lab01-base-mc6b`. The portal's **Manage, Quota,
Managed compute** tab showed the same Global figures
([capture](../docs/images/lab05/04-quota-managed-compute.png)). Capacity is a
point-in-time observation, not a reservation
([Managed Compute quota](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#quota)).

**Differences from the plan or Learn** (reported to the lead on the bus):

| # | Plan or Learn says | Observed in the build project | Evidence |
|---|---|---|---|
| 1 | Lab 5: deploy gpt-oss-120b on Managed Compute "with a LoRA-enabled template" | The deployment form for `openai--gpt-oss-120b` registry version 8 offered four templates (`128k-amd-mi300x`, `128k-nvidia-2xa100`, `128k-nvidia-2xh100`, `128k-nvidia-h200`). None was labelled LoRA-enabled and the page had no "LoRA" text. Learn creates the LoRA target inside the adapter flow, which needs a registered adapter; none exists (T11 open). The form was cancelled | [capture](../docs/images/lab05/03-managed-compute-120b-wizard.png), [LoRA how-to](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute#deploy-adapters-in-the-portal) |
| 2 | Learn: Data Zone Managed Compute keeps traffic in the US or EU zone | Available as a scope, but US Data Zone quota is 0 for every GPU type here. A quota request is needed first | [V4 receipt](lab05/v4-managed-compute.json), [deployment scope](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#deployment-scope) |
| 3 | Learn supported-models table: tuned gpt-oss-20b is Global Standard only (legend 1) | The account catalog lists `DataZoneStandard`, `DeveloperTier` and `GlobalStandard` SKUs for `gpt-oss-20b` version 11, and the same three for `gpt-oss-120b` versions 1 to 4. Catalog SKUs do not prove deployment support; neither Developer route was tested. **UNVERIFIED** | [V4 receipt](lab05/v4-managed-compute.json), [supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models) |
| 4 | Lab 5 portal estimate for gpt-oss-120b | USD 7.90 per hour for 2 x A100, matching the dated USD 3.95 per GPU-hour rate | [capture](../docs/images/lab05/03-managed-compute-120b-wizard.png), [rate research](lab00/research.md) |

**Serving check.** [call_base.py](../labs/lab05/call_base.py) sent three short
messages to the untuned `gpt-oss-120b` Global Standard deployment
`fsi-lab00-oss120b-b77a`. All three succeeded: 355 input and 328 output tokens,
an estimated USD 0.00025. The first call took 26.0 seconds and the others about
0.4 seconds; the cause of the slow first call is **UNVERIFIED**
([call receipt](lab05/base-call.json)).

Confirmed against Learn on 11 December 2026: Developer deployment bills tokens at
Global Standard rates with no hourly hosting fee, is removed after 24 hours and has
no availability or data-residency guarantee
([serverless pricing](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management#serverless));
Managed Compute bills GPUs per instance x instances x hours x rate, even with no
traffic ([Managed Compute pricing](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management#managed-compute));
one target deployment supports up to eight adapter deployments, and adapters have
no separate price ([LoRA how-to](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute),
[adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#billing-quota-and-limits)).

## T41 Lab 5: gpt-oss-120b LoRA adapter route, 11 December 2026 UTC

Owner: agent_a (T41). Lead decision Q31 (option A): serve a registered `gpt-oss-120b`
LoRA checkpoint on a LoRA-enabled Managed Compute target, call the base and the
adapter once each with the same prompt, then delete both.

**What was served.** `model_381d4bf8-10` is a **10-step partial RFT checkpoint from a
cancelled pilot job, used only to show adapter serving**. T11's RFT pilot
(`ftjob-9b660d08df914e2493dfcf646fbbfdac`) was cancelled with no completed model, but
the service had registered LoRA models from its checkpoints. No quality claim is
made and no score is given. The PLAN section 7 evidence pack does not apply: this
is an infrastructure demonstration, not a fine-tuning result.

**Correction.** Commit 5a138c0 recorded this route as blocked, because the four
templates in the catalog form all have `lora.enabled: false`. That was wrong. The
adapter flow's target creation window offers a fifth template,
`openai--gpt-oss-120b--lora-64k-nvidia-2xh100` (registry version 5,
`lora.enabled: true`), which the registry list call did not return. The check now
includes it ([check_adapter_source.py](../labs/lab05/check_adapter_source.py),
[receipt](lab05/t41-adapter-source.json)).

**Read-only checks** ([receipt](lab05/t41-adapter-source.json), 19:10 UTC):

| Check | Result |
|---|---|
| Fine-tuning jobs on `gpt-oss-120b` | Three reinforcement jobs: one failed, two cancelled; none has a `fine_tuned_model`. The cancelled jobs name `openai--gpt-oss-120b` registry version 7 as their Managed Compute base |
| Models registered in the project | Five LoRA models, `managedBy: FineTuning`, base version 7, rank 32: `model_381d4bf8-5` and `-10` (RFT pilot) and `model_aaca72ba-fsi-native-step-0`, `-1`, `-2` (Programmed Training smoke) ([registry receipt](lab05/t41-registered-models.json)) |
| Template LoRA flags | `128k-nvidia-2xa100` v15, `128k-nvidia-2xh100` v15, `128k-nvidia-h200` v1 and `128k-amd-mi300x` v13: `false`. `lora-64k-nvidia-2xh100` v5: `true` |
| Quota | Global H100 quota 8, none in use before the run ([V4 recheck](lab05/t41-v4-recheck.json)) |

**Live run** ([guard receipt](lab05/lora-demo/guard.json),
[lifecycle receipt](lab05/lora-demo/lifecycle.json)):

| Step | Result |
|---|---|
| Target created in the portal adapter flow | `fsi-lab05-lora-41a1`, Global Managed Compute, template `openai--gpt-oss-120b--lora-64k-nvidia-2xh100`, model `openai--gpt-oss-120b` version 7, H100_80GB, one instance (2 GPUs). Created 2026-12-11T19:06:35+00:00. Two GPUs at the dated rate of USD 7.91 per H100 GPU-hour ([Foundry Models pricing](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/), [rate research](lab00/research.md)), so USD 15.82 per deployment-hour. The [form capture](../docs/images/lab05/07-lora-target-form.png) shows the template, accelerator and instance count, not a price |
| Delete-by guard | Durable job J547, delete-by 2026-12-11T20:06:35+00:00 (creation + 1 hour). Final state: `already_absent` |
| Target ready | 2026-12-11T19:27:07+00:00 (`Succeeded`) |
| Adapter deployment by REST | `fsi-lab05-rftckpt-41a1`, PUT status 201, ready 2026-12-11T19:29:08+00:00 (`Succeeded`) |
| Lifecycle state | `called` |
| Deletion | Adapter `fsi-lab05-rftckpt-41a1` confirmed absent 2026-12-11T19:32:31+00:00. Target `fsi-lab05-lora-41a1` confirmed absent 2026-12-11T19:34:20+00:00. Cleanup state `deleted` |
| Deployment runtime and GPU-hours | 0.4625 deployment-hours from creation to confirmed absence, on one instance with 2 x H100, so 0.925 GPU-hours. About USD 7.32 at USD 7.91 per GPU-hour (time-based estimate, not an invoice) |
| Post-run absence, `check_v4.py` | 2026-12-11T21:12:09+00:00: no Managed Compute deployments in the project, Global H100 quota 0 of 8 in use, no errors ([post-run V4](lab05/t41-v4-postrun.json)) |

**Guard hardened after review.** Round 1 review (F363) showed that one failed GET
or receipt write could end the guard or skip cleanup. The guard now keeps polling
through read errors, retries cleanup for 2 hours after delete-by, keeps the earlier
delete-by on restart, and exits non-zero with a visible state if deletion stays
unconfirmed. Round 2 review showed two more gaps. A restarted guard now loads the
saved delete-by before its first read, so failed reads at startup no longer skip it.
Log output is best-effort, so a full disk that breaks both the receipt and stderr
no longer skips cleanup. Offline tests cover each path
([tests](../labs/lab05/tests/test_lora_demo.py)). The live run above used the earlier
version and met no read or write error.

Calls, same prompt: "A cardholder says a restaurant charged them twice for the same meal. Which card dispute category fits best? Answer in one short sentence."

| Call | `model` sent | `model` returned, then content (first 220 characters) | Tokens in / out | Finish | Seconds |
|---|---|---|---|---|---|
| Base (target) | `fsi-lab05-lora-41a1` | `openai--gpt-oss-120b` | 94 / 131 | stop | 20.9 |
| | | "This is a duplicate‑charge (billing‑error) dispute." | | | |
| Adapter | `fsi-lab05-rftckpt-41a1` | `rp-980da8d4afa8dfdf959b1d521c800177-1` | 94 / 106 | stop | 17.88 |
| | | "Duplicate charge (duplicate transaction)." | | | |

Two calls show only that the target and the adapter answer on the same account
endpoint under different `model` names, as Learn describes
([inference](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#how-inference-selects-an-adapter)).
They say nothing about quality. Multi-LoRA serving (a second adapter on the same
target) was not tested and stays **UNVERIFIED**.

**Differences from Learn** (reported to the lead on the bus):

| # | Learn says | Observed | Evidence |
|---|---|---|---|
| 1 | The adapter response "returns the selected adapter deployment name in `model`" ([test an adapter](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute#test-an-adapter-with-chat-completions)) | The adapter call returned an internal ID, `rp-980da8d4afa8dfdf959b1d521c800177-1`. The base call returned `openai--gpt-oss-120b` | [lifecycle receipt](lab05/lora-demo/lifecycle.json) |
| 2 | Provisioning "typically takes 10 to 15 minutes" ([deploy](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#deploy-the-model)) | The LoRA target took about 20.5 minutes (19:06:35 to 19:27:07 UTC). The adapter deployment took about 1.5 minutes | [lifecycle receipt](lab05/lora-demo/lifecycle.json) |
| 3 | The catalog form shows the templates for a model ([deploy](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed#choose-a-model-in-the-catalog)) | The LoRA template appeared only in the adapter flow's target window, not in the catalog form for version 8 | [catalog form](../docs/images/lab05/03-managed-compute-120b-wizard.png), [target form](../docs/images/lab05/07-lora-target-form.png) |

### Sources for T41

- [Deploy fine-tuned LoRA adapters to Managed Compute (preview)](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute)
- [Adapter deployments for Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview)
- [Deploy open-source models with Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)
- [Foundry Models pricing](https://azure.microsoft.com/pricing/details/ai-foundry-models/aoai/)

## Labs 1 and 2 baseline replacement, 11 December 2026 UTC

The first baseline incarnation, `fsi-lab01-base-mc6a`, was deleted after its
lifecycle process hit a Windows `PermissionError` replacing the local receipt.
Its 187 successful extraction responses are preserved separately and excluded
from the final paired evidence. The replacement repeats the complete frozen
evaluation; outputs are not selected by score
([incident receipt](lab01/interrupted-baseline.json),
[repair and verification](lab01/LIFECYCLE_FIX.md)).

The replacement `fsi-lab01-base-mc6b` was accepted with one A100 and became ready
at 08:28 UTC, with a fixed delete-by of 10:14:17 UTC. Its observer was resumed
on the same creation after transient-error and persistent-receipt-lock recovery
passed 39 mocked checks. Creation and expiry were independently checked unchanged
([observer receipt](lab01/observer-recovery.json)). Its lifetime process retries
bounded transient failures and logs the original error before cleanup
([deployment receipt](lab01/managed-base-v2-deployment.json),
[Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)).

The same catalog qualification applies: baseline asset version 10 and training
catalog version 11 have **UNVERIFIED** weight and runtime equivalence. No paired
improvement or four-model completion is claimed at this checkpoint
([Lab 0 research](lab00/research.md), implementation trace (internal build note omitted)).

Sources: the linked local receipts and
[Managed Compute documentation](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed).

## T5 V3 and MAI serving checks, 11 December 2026 UTC

**V3 passed for the earlier Python source `618191ca6846...`.** It was accepted in Developer RFT job
`ftjob-ace605991ba1400c938da4d39ae48348`, with ten training and ten validation
rows and service-default hyperparameters. The correct request wire value is
`developerTier`; the former `Developer` spelling caused the misleading
`invalidPayload: The fineTuningJob field is required` rejection. The shared
harness mapping and regression expectations are corrected
([exact request](lab04/v3-developer-tier-wire-request.json),
[accepted job and immediate cancellation](lab04/v3-developer-tier-wire.json)).
The first cancel response reports a one-second interval; the later GET reports
three seconds. Both are terminal `cancelled`, with `trained_tokens: null`.
Neither establishes billed duration ([final GET](lab04/inputs-final-cleanup-files.json)).

The [historical Python runtime check](lab04/python-runtime-final-grader-check.json)
validated that same earlier source and scored reference 1.0 / bug 0.0.
The current revision 1.2.0 source `00427e6544f3...` independently passed validation
and returned reference 1.0 / bug 0.0 with no runtime errors in
[J143](lab04/python-runtime-revision-1-2-0-grader-check.json). It has not been
submitted in a new RFT job. See [complete source hashes](lab04/grader-provenance.json).
The initial forbidden-`getattr` source and early partial-credit reward were
corrected. All 70 local references pass and all seeded bugs receive zero
([local regressions](../data/packs/mai-code-repair/tests-receipt.json)). These
checks establish grader behavior, not model repair quality. The current
`gpt-5.6-terra-2026-07-09` score-model diagnostic validated but both runs returned
HTTP 500 without usage ([historical receipt](lab04/score-runtime-grader-check.json)).
No score-model fallback is needed after Python admission succeeded. The first
project-route upload's token-audience error was corrected by using
`https://ai.azure.com/.default`; it did not establish grader incompatibility.

**Full-run blocker:** untuned `MAI-Code-1.1-Flash`, version `2026-09-15`,
GlobalStandard PUT returned HTTP 400 `SpecialFeatureOrQuotaIdRequired`: the
subscription lacks a required model feature
([exact response](lab04/base-arm-error.json)). The DeveloperTier diagnostic
returned HTTP 400 `InvalidResourceProperties`, unsupported for the untuned
model ([exact response](lab04/base-developer-arm-error.json)). Neither created
a deployment. The [live catalog](lab04/base-catalog.json) lists only that version,
with tuned SKU quota names and inference/fine-tuning deprecation dates of
`2026-12-09`/`2027-12-09`. Those dates do not prove the cause of the rejection.
Both tuned quotas have 2,000 unused units; quota does not establish feature
admission ([filtered access check](lab04/availability-access-check.json)).
Tuned deployment admission remains **UNVERIFIED**. Our reasoning, not a separately
tested route, is that an inference URL still requires an admitted deployment.
The new [read-only feature receipt](lab04/feature-flags-check.json) includes all
16 MAI-named flags from 239 features. None is MAI-Code-specific and all are
`NotRegistered`, including `MAIExperimental`. No generic feature was registered
and no access-request form was submitted.

Copilot answered Q5 on 11 December 2026 UTC and independently confirmed this
access-gate blocker. Agent-A independently checked the routes and closed F66.
These checks are blocker verification, not task approval or permission to request
access. Q8 tracks the lead's access decision card; see the
[disposition record](lab04/blocker.json).
Full training remains gated on a complete frozen same-model baseline. No base,
tuned or frontier scores, paired interval, training curve or improvement are
claimed. The [blocker](lab04/blocker.json) and [scorecard](lab04/scorecard.md)
make the missing evidence explicit. Current revision 1.2.0 retains the eight-family
isolation introduced in 1.1.0 and all 70 original functions, tests and memberships.
Its clarified system prompt changes the frozen prompt and JSONL hashes. V3 used
pre-audit hashes and is labelled historical admission evidence
([split audit](../data/packs/mai-code-repair/split-audit.json)). All 12 uploaded
files are deleted; the accepted job is cancelled
([first ten](lab04/inputs-cleanup-files.json), [last two](lab04/inputs-final-cleanup-files.json)).

Sources: [RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning),
[supported models](https://learn.microsoft.com/azure/foundry/fine-tuning/overview),
[pinned MAI example](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair),
[public-source research](lab04/research.md), [current evidence status](lab04/README.md).

## T75 MAI catalog refresh, 11 December 2026, 19:12 UTC

The account catalog GET returned HTTP 200 at 19:12:11 UTC. For
`MAI-Code-1.1-Flash`, version `2026-09-15`, its inference-deprecation field is
now **2027-02-09**. The historical T5 snapshot reported **2026-12-09** and is
retained unchanged. Both snapshots report fine-tuning deprecation
**2027-12-09** ([fresh catalog](lab04/t75/catalog.json),
[historical catalog](lab04/base-catalog.json)).

This is a change between dated catalog observations. It does not establish
untuned-base deployment access or prove why the earlier GlobalStandard request
was rejected. The earlier HTTP 400 `SpecialFeatureOrQuotaIdRequired` remains the
recorded base-serving response ([exact rejection](lab04/base-arm-error.json)).
T75's separately authorized Developer RFT was accepted at 19:12:37 UTC and was
running at the 19:33 UTC checkpoint; admission does not supply a deployed-base score or completed model
comparison ([admission](lab04/t75/training-submit.json),
[current status](lab04/t75/training-status.json),
accepted execution and evidence contract (internal build note omitted)).

**Failure event, 19:43:09 UTC:** that job failed with `InvalidGraderError`.
The returned message requires an explicit `pass_threshold` for the Python
grader. Earlier runtime validation and job admission therefore did not prove
full RFT compatibility. No model, checkpoint, validation reward or trained-token
count was returned. A terminal event explicitly reports `Training hours billed:
0.000`; this is service usage evidence, not an invoice. No serving operation was
possible. The two input uploads were archived and deleted at 19:46:44 and
19:46:49 UTC ([terminal events](lab04/t75/training-events.json),
[cleanup](lab04/t75/artifact-cleanup.json)). The future-run configuration adds
threshold `0.5`, keeping the executable grader and rewards unchanged. At this
earlier checkpoint, training admission/completion with the correction was **UNVERIFIED**
(correction (internal build note omitted)).

**Q34 corrective retry, 20:08:47 UTC:** the service accepted
`ftjob-e2c79e98a86149efbf52a1795260b782`, initially pending. The exact payload
comparison permits only `pass_threshold = 0.5`, fresh upload IDs and a fresh
suffix; grader code, corpus, model, tier and training settings are unchanged
([authorization](lab04/t75-retry1/retry-authorization.json),
[payload difference](lab04/t75-retry1/retry-payload-diff.json),
[accepted response](lab04/t75-retry1/training-submit.json)). Completion and
serving are still unverified. The retry has independent cancellation checks at
creation plus 170 minutes and an absolute three-hour bound; another automatic
submission is not authorised. The first status later reported `finished_at`
19:46:50 UTC, giving 2,053 seconds wall time and a 516-second training-start
proxy. Its earlier 1,832/295-second snapshot is preserved. Neither proxy is
billed time; the service billing event remains 0.000 hours
([snapshot accounting](lab04/t75/accounting-summary.json)).

Sources: [fresh account catalog](lab04/t75/catalog.json),
[historical account catalog](lab04/base-catalog.json),
[base-serving response](lab04/base-arm-error.json),
[Microsoft Foundry model lifecycle](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements).

## Scope

T1 implements the harness and setup kit. It does not create a deployment, upload
training data or submit a training job. Paid mutation paths are **UNVERIFIED in E7**
until later lab tasks exercise them. The mocked contracts and primary sources are
recorded in [HARNESS_API.md](../docs/HARNESS_API.md).

## Documentation and API checks, 10 December 2026

- Opened the current [SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
  and [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning).
  They use the OpenAI v1 files and fine-tuning endpoints. The harness records `v1`.
- Compared payloads with the [reference at commit 295bda3](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6).
  Older RFT examples use different training-type casing. T1 follows the current
  Learn example and leaves actual service acceptance UNVERIFIED, as explained in
  [the API contract](../docs/HARNESS_API.md).
- Checked 24 distinct external citation URLs used by Module 0, the harness and
  its evidence; none failed. This confirms reachability, not every claim on a page.
- The public [Azure OpenAI price page](https://azure.microsoft.com/pricing/details/azure-openai/)
  returned placeholder token rates. Live rate-card numbers remain UNVERIFIED;
  the harness reports unavailable cost when rates are missing. Fixture prices are
  explicitly illustrative.

## Offline and notebook checks

The repo-local environment uses Python 3.14.8 and the 117 exact versions in
[`setup/requirements.txt`](../setup/requirements.txt), including pytest, JupyterLab
and ipykernel. `pip check` reports no broken requirements.

The initial offline suite passed **145 tests** in 190.66 seconds in durable job
J14. Network connections are prohibited by its autouse fixture. Coverage includes
data syntax, secrets, split leakage, nonlinear paired statistics, metric arithmetic,
creation journals, request payloads, cleanup ownership checks, actual SDK credential
construction, token-provider caching, result pairing, realistic-set provenance and
restricted code execution. Client lifecycle cases verify one shared client per
evaluation, worker completion before closing it, and cleanup after a failed request.

The actual Jupyter kernel executed the harness import and a data-helper assertion
successfully in J13. See the [notebook receipt](t1-notebook.json). No model call was
made by the notebook check.

## Live E7 checks

The [readiness receipt](t1-readiness.json) records successful authentication,
project lookup, configured endpoint matching, deployment inventory, model catalog
and quota inventory. ARM API version `2025-06-01` worked for these read-only calls.
The catalog returned `gpt-oss-20b` version `11`, and the existing comparison
deployment was ready. This is observed inventory, not training admission. Model
and tier eligibility must still be checked before training against the current
[supported-model guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/overview#supported-models).

The [five-call smoke receipt](t1-smoke.json) records five successful OpenAI v1
responses through `fsi_ft.clients.chat`, using Entra authentication and the existing
deployment. Outputs were `1`, `2`, `3`, `4`, `5`. Recorded usage was 70 prompt tokens,
20 completion tokens, 90 total. This proves connectivity and usage capture, not
model quality. The [spend ledger](SPEND.md) keeps the USD 1 planning allowance
separate from the still-unverified invoice cost.

Two local SDK compatibility issues were found and corrected: the installed
`DefaultAzureCredential` constructor does not accept `tenant_id`, and
`get_bearer_token_provider` does not accept credential options. The harness binds
the tenant at token request time through a credential wrapper. Tests exercise the
installed SDK instead of only mocks. The failed smoke attempt occurred before
HTTP and is retained as a `not_sent` reconciliation in its receipt.

No training file, training job, model deployment or other paid cloud resource was
created. The shared existing deployment remains outside this task's cleanup list.

## Evidence rendering and integrity

The one-command fixture build completed in J12. The [fixture scorecard](fixture/scorecard.html)
and manifest are authored test evidence, not measured model results. They include
the realistic-style result beside the main set and explain the signed
realistic-minus-main difference. The cost table shows all runs before its source notes.

All eight PNGs were inspected at their intended size. The HTML was also rendered
in the mapped automation browser at 1440 by 1050 pixels: all eight images loaded,
all three tables were visible, and there was no horizontal overflow. Its temporary
tab was closed and the browser leases released. Confusion matrices use a common
colour scale. Generated artifacts are preserved byte for byte by `.gitattributes`.
All 12 artifact hashes in the fixture manifest matched the generated files.
The Markdown audit checked 13 files and found no broken relative links.

A scan of 58 deliverable text files found no configured tenant, subscription,
account or project identifiers, prohibited style terms, or em dashes.

## T1 review remediation, 10 December 2026

Findings F7 to F16 are addressed in the shared harness and Module 0. The
implementation trace (internal build note omitted)
maps each finding to its code, documentation and regression checks.

**Read-only ARM behavior.** J22 queried a randomly named missing deployment with
ARM `2025-06-01`; the exact service code was `NotFound`. J23 then used the corrected
harness to confirm absence through a successful, complete deployment inventory
of the configured account. The [sanitized receipt](t1-absence-check.json) records
the child GET and inventory GET, with zero cloud mutations and zero paid operations.
This avoids both falsely treating a missing parent as deletion and rejecting a
valid missing child. Offline tests also cover pagination, malformed inventory,
case-insensitive name matches, access errors and shared timeout budgets.

**Source checks.** The current [RBAC fine-tuning requirements](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#notes-and-limitations)
specify Foundry Owner alone or Foundry User plus Foundry Account Owner. The
[quota API requires subscription-level access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information),
such as Cognitive Services Usages Reader. Module 0 now includes both scopes.
The checked [2025-06-01 deployment request schema](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/deployments)
matches the harness PUT body. The older REST operation reference remains labelled
separately. These pages and the new training-region section links returned HTTP 200,
with every cited section anchor present. The lead was notified of the RBAC wording
change needed in the plan. No live deployment PUT or DELETE was performed.

**Regression checks.** Durable J21 passed 45 evaluator tests, including immutable
module exports and builtin-shadow protection. J24 passed 75 deployment and cleanup
tests. The final combined suite, durable J25, passed **280 tests in 111.18 seconds**
with exit code 0. It also covers
rejected-versus-uncertain submission outcomes, actual SDK authentication callbacks,
malformed token claims, fresh CLI experiment directories, RFT defaults and sanitized
CLI errors. Nonfinite grader values fail before a pending journal is created.

An intermediate integration run, J18, passed 234 tests and failed a code-runner
correctness assertion that did not report its failure status. The exact cause is
unconfirmed. Five subsequent probes using the default timeout passed in J19.
Correctness-only tests now allow 15 seconds for interpreter startup and report the
full result on failure. The harness default remains 3 seconds, and the intentional
0.3-second timeout regression still requires an actual timeout result.

The earlier five paid chat calls, readiness checks and notebook check were not
repeated. All 12 committed fixture artifact hashes still match the manifest.
The existing visual inspection applies to those unchanged artifacts.
The final scan of 18 changed files found no configured environment identifiers,
prohibited style terms, em dashes or broken relative links.

## Limits carried forward

- Training submissions, grader acceptance, deployment creation and deletion are
  documented and covered with mocked contract tests; they remain UNVERIFIED in E7.
- Managed Compute extension points raise `NotImplementedError`; Lab 5 supplies its recipe.
- Live prices remain unavailable until dated rates are supplied. Fixture prices
  are arithmetic examples.
- The code runner is restricted Python in a subprocess, not an OS security boundary.
  Windows has a timeout but no memory cap. See [the evaluation contract](../harness/EVALUATION.md).

## T4 model catalog and Learn check, 10 December 2026

Owner: agent_a (T4, concept modules). Read-only checks; no paid operation and no resource created.

**Catalog snapshot.** `az cognitiveservices model list --location eastus2` ran at about 22:17 UTC with the
project's Azure CLI profile. It returned 356 entries. The [compact copy](t4-catalog-snapshot-eastus2.json) keeps
the 138 rows for fine-tunable models and the models the workshop names (name, version, format, lifecycle,
fine-tuning flags, retirement dates, SKUs). It contains no tenant or subscription identifiers.

**Learn pages opened the same day:** [fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
(updated 17 Nov 2026), [cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management),
[deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types),
[Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview),
[retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) and the
other pages cited in [M2](../docs/concepts/02-training-types-and-where-they-run.md).

**Differences from PLAN section 4 that the concept modules follow** (reported to the lead on the bus):

| # | PLAN says | Reality on 10 Dec 2026 | Evidence |
|---|---|---|---|
| 1 | Lab 5: Developer deployment of a tuned model | Tuned gpt-oss-20b, Qwen3-32B, Llama-3.3-70B-Instruct and MAI-Code-1.1-Flash support **Global Standard only** (legend 1). Developer deployment is listed for the gpt-4.1 family and o4-mini, not for gpt-4o or gpt-4o-mini (legend 4) | Learn overview, supported models |
| 2 | Preview open-weight lane: serving "Managed Compute LoRA adapters" | Correct, and **Managed Compute only**: "Serverless: ❌" for gpt-oss-120b, Qwen3.8-27B, Qwen3.6-35B-A3B, Muse-Glimmer-30B. Managed Training for these four is not supported in regions marked 1 | Learn overview |
| 3 | Preview open-weight: Global and Developer training | Learn: Global and Developer. E7 catalog: `globalFineTune` only, no `devTierFineTune` flag. Developer training for these models is UNVERIFIED in E7 | Catalog snapshot |
| 4 | gpt-4.1 family "Legacy" | E7 catalog: Legacy. Learn retirement schedule: **Deprecated**, retiring 2027-04-14. gpt-4o (2024-08-06) and gpt-4o-mini (2024-07-18): catalog Deprecating, Learn Deprecated, 2027-04-14. o4-mini: Deprecated; catalog inference date 2026-11-19 (passed) | Catalog snapshot; retirement schedule |
| 5 | MAI-Code-1.1-Flash prices USD 80/h Global, 40/h Developer, 0.36/h hosting | Not on any Learn or public price page (cells show "$-"). Confirmed as retail list prices in the [Azure Retail Prices API](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27), effective 2026-10-01, East US 2. The API also lists an RFT Data Zone meter (USD 88/h) that Learn does not support | Retail Prices API |
| 6 | MAI-Code-1.1-Flash catalog version 2026-09-15 | Same version. Catalog deprecation fields: fineTune 2027-12-09, **inference 2026-12-09**. Its SKUs are fine-tuned-deployment SKUs only. Whether a base (untuned) deployment still works for Lab 4 is UNVERIFIED; T5 should check live | Catalog snapshot |
| 7 | Llama-3.3-70B-Instruct base retires 2027-02-03 | Learn's retirement schedule confirms 2027-02-03. The E7 catalog shows no date (2099-06-03 placeholder) for any version. The modules cite Learn | Retirement schedule; catalog snapshot |
| 8 | Programmed Training models: Qwen3.8-27B, Qwen3.6-35B-A3B, gpt-oss-120b, Muse-Glimmer-30B | Learn's table also ticks gpt-oss-20b; the pinned repo lists gpt-oss-20b as legacy for Programmed Training. Learn lists UK South as a Programmed Training region; the repo does not | Learn overview; repo `programmed_training/docs/supported_models.md` |
| 9 | Not in PLAN | gpt-5.4-mini (2026-03-17, GA) has a `datazoneFineTune` flag in the E7 catalog but is not in Learn's supported-models table. Not taught; UNVERIFIED | Catalog snapshot |
| 10 | "Fireworks (preview): used for Programmed Training checkpoints" | Learn's Fireworks page has no preview label and does not mention Programmed Training. The pinned repo says checkpoint deployment to Fireworks needs Fireworks private preview access | Learn Fireworks page; repo `programmed_training/docs/deployment-and-inference.md` |
| 11 | RL infrastructure "gated" | The announcement says "in preview" with "Request access"; it does not say "gated" | Announcement, 9 Dec 2026 |
| 12 | MAI-Code-2-Flash "limited-access preview in Foundry" | Confirmed by Microsoft AI. Not in Learn's fine-tuning table or the E7 catalog. Retail Prices API already lists MAI-Code-2-Flash fine-tuning meters | microsoft.ai announcement; Retail Prices API |
| 13 | M3: "Map the evidence pack to SR 11-7", linked at `federalreserve.gov/supervisionreg/srletters/sr1107.htm` | That URL returns **404**. SR 11-7 lives at `boarddocs/srletters/2011/sr1107.htm`. It was **superseded on 17 April 2026 by SR 26-2**, whose guidance says generative and agentic AI "are not within the scope" and that it "does not set forth enforceable standards". M3 teaches the mapping as a voluntary frame and cites both | federalreserve.gov SR 26-2 letter and guidance page |
| 14 | M3: "Product Terms carve-out ... needs Legal to confirm" | The live Product Terms pages did not load (timeouts and 403) on 10 Dec 2026. The current wording is UNVERIFIED; M3 keeps it as a question for Legal | curl and browser fetch attempts |
| 15 | M3: "check Llama's and Muse-Glimmer's" licences | Llama 3.3 Community License (700 million MAU clause, "Built with Llama", name prefix). The Muse-Glimmer-30B model card says Apache-2.0; Legal to confirm for the Microsoft Foundry offering | Model cards and licence page |
| 16 | Not in PLAN | The data privacy page warns that "Models or features in preview might not support all of the above conditions", and that Modified Abuse Monitoring will not be available for models made available on or after 1 Nov 2026. The fine-tuning safety evaluation page does not say which models it covers | Learn data privacy; safety evaluation |

Confirmed as in PLAN: training tier definitions (Standard, US-only Data Zone, Global copies data and weights,
Developer pre-emptible), Developer deployment 24 hours with no SLA, hourly hosting fee for tuned models,
Provisioned Throughput regions, Managed Compute billed per accelerator-hour, multi-LoRA in preview, MAI-Code-1.1-Flash
RFT only on Global and Developer, MAI-Thinking-1 preview, Microsoft-Decision-1.1 GA, Phi without fine-tuning,
Ministral-3B retiring 2026-12-09, gpt-5 RFT by invitation, the 2 h 15 min example run.

## Sources

- [SFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Pinned reference](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6)
- [Azure OpenAI pricing](https://azure.microsoft.com/pricing/details/azure-openai/)
- [Harness API contract](../docs/HARNESS_API.md)
- [Fine-tuning role requirements](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#notes-and-limitations)
- [Subscription quota access](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry#access-quota-and-usage-information)
- [2025-06-01 ARM deployment schema](https://learn.microsoft.com/azure/templates/microsoft.cognitiveservices/2025-06-01/accounts/deployments)

## T3 live workshop checks

## V1: Lab 0 base route, 10 December 2026

The mapped East US 2 account catalog lists `gpt-oss-20b`, format `OpenAI-OSS`,
version `11`. Its Global Standard SKU uses a fine-tuning quota name. An actual
untuned deployment PUT at capacity 100 returned this response:

```json
{"error":{"code":"InvalidResourceProperties","message":"The specified SKU 'GlobalStandard' of account deployment is not supported by the model 'gpt-oss-20b' version: '11'."}}
```

Source: [redacted live ARM receipt](lab00/base-arm-error.json). No deployment was
created by this request. The current primary model table lists the untuned
20B model through Managed Compute and Foundry Local; it separately lists 120B
for serverless deployment ([model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).
Fine-tuned 20B hosting is a separate supported route ([fine-tuned deployment](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).

This conflicts with the original Lab 0 plan (internal build note omitted).
The lead accepted the corrected route through BuildCoordinator Q1: untuned 20B on
Managed Compute, followed by tuned 20B on Global Standard. An evaluation of 120B
cannot stand in for the required untuned 20B comparison. No before/after
improvement is claimed.

The Managed Compute request was accepted for `fsi-lab00-base-mc77` at
23:42:08 UTC. The service reports one A100 80 GB accelerator. Its bounded
lifecycle job deletes the resource at 01:41:29 UTC on 11 December at the latest,
or immediately after the baseline is saved. The current state is in the
[deployment receipt](lab00/managed-base-deployment.json). Acceptance alone does
not prove inference readiness ([Managed Compute deployment](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed)).

The untuned model is registry asset version `10`; the fine-tuning catalog uses
ARM version `11`. These are different version systems. Equivalence of the
underlying weights is **UNVERIFIED**, and runtime and quantization may differ.
Every later paired interval must describe an observed difference and carry this
qualification. It cannot isolate the effect of fine-tuning alone. Both the live
ARM receipt and portal expose the A100 deployment template through `labels/latest`;
a concrete template version is **UNVERIFIED**. The screenshot records the
observed vLLM, one-A100 configuration
([template screenshot](../docs/images/lab00/03-managed-baseline-template.png),
[model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)).

## V2: gpt-4.1-mini admission

The existing project's East US 2 region is listed for Global managed training;
the legacy model version is `2025-04-14` ([supported models and regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)).
A ten-row Global SFT request was accepted on 10 December 2026 at 23:29:14 UTC.
The job ID is `ftjob-ca52ef0bcf8148288e5007a348e59735`. The first cancellation
request returned `cancelled`; the service reports the same second for creation
and finish. Its `trained_tokens` is null, so billed tokens are not inferred as zero.
The complete accepted and cancellation responses are in
[v2-v2.json](lab00/v2-v2.json). This proves admission for this existing mapped
subscription only. It does not prove that every new subscription has access
([lifecycle schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)).

## Portal checks

Observed in the mapped signed-in automation browser on 10 December 2026:
project home, **Training → Start training**, opens **Train a model**, with
**Basic details**, **Datasets**, **Optional settings** and **Submit**. The Basic
details form has **Customization method**, **Model** and **Training type**.
The training and validation selectors/upload controls were observed on the
Datasets page. Three [redacted screenshots](../docs/images/lab00/README.md) were
captured and inspected at their original size. Catalog search for
`openai--gpt-oss-20b`, version `10`, opens a Deploy dialog with Global Managed
Compute, A100 template, one accelerator, and a displayed USD 3.95 hourly estimate.
The dialog was cancelled; it did not submit a second deployment
([deployment screenshot](../docs/images/lab00/03-managed-baseline-template.png),
[dated pricing source](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)).
No preview sign-up form was submitted. The initial browser-start command was rejected by automatic approval
review; an already-running leased CDP session was available and used.

## Foundry evaluation comparison

Completed on 11 December 2026 through the project `/openai/v1/evals` API.
The deterministic `string_check` / `eq` grader compared saved normalized
predictions to frozen gold labels. Both runs completed: base 249 passed / 51
failed; tuned 214 passed / 86 failed; each has 300 total, zero skipped and zero
errored. Counts match the local harness. No model inference or model grader was
requested. The paired confidence interval remains local
([redacted receipt](lab00/foundry-evaluation.json),
[saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets),
[String Checker](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders)).
API completion and both portal detail pages were verified. In the mapped
automation profile, saved report links opened both runs under evaluation
**fsi-lab00-exact-b77a**. Navigation through the Evaluations list was not
exercised and remains **UNVERIFIED**. **fsi-lab00-base-b77a** displayed Completed,
83%, 249/300; **fsi-lab00-tuned-b77a** displayed Completed, rounded 71%, 214/300.
The [redacted screenshots](../docs/images/lab00/README.md) were inspected at
1440 by 1000. Empty tuned outputs remain failed rows.

## Sources

- [Model availability](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure)
- [Supported fine-tuning models and regions](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [Fine-tuned deployment](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Lifecycle schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Cloud evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation)
- [Live ARM response](lab00/base-arm-error.json)
- [Lab 0 API and pricing research](lab00/research.md)

## V1 completion and tuned metadata, 11 December 2026

The baseline completed on all 300 rows before the one-A100 deployment was
deleted. J83 confirmed absence at 00:11:39 UTC; J62 reconfirmed it at 00:11:47.
The preserved final receipt's `already_absent` describes that second check
([baseline](lab00/base.json), [deletion receipt](lab00/managed-base-deployment.json),
[timings](TIMINGS.md)).

The original Global SFT succeeded as `ftjob-95c693a9b1ce4e969a2004f371869fa8`;
no replacement job was submitted. Its exact returned artifact was deployed as
`fsi-lab00-tuned-b77a` using OpenAI-OSS, Global Standard and capacity 100.
The actual ARM model object has no `version` field. The evaluator uses
`UNREPORTED` to label absent serving metadata while retaining exact artifact,
job and training-base catalog version 11. This marker is never sent to ARM
([terminal status](lab00/training-status.json), [lineage](lab00/tuned-lineage.json),
[deployment](lab00/tuned-deploy.json),
[deployment guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)).

The paired accuracy difference is −11.67 percentage points with 95% CI
[−16.67, −6.33]. The tuned run has 44 invalid outputs, all retained. It is an
unfavorable cross-serving observation; baseline/training weight identity
remains **UNVERIFIED** ([scorecard](lab00/scorecard.md), [independent audit](lab00/final-audit.json)).

Sources: [fine-tuned deployment](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models),
[saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets),
[String Checker](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders),
and the inline service receipts above.


## T9 Track B grounding and clock limits

Checked 11 December 2026. The frozen W5 submission extraction schema has no
page-reference field. The FNOL schema has `page_ref`; complaint issues contain
verbatim evidence quotes. T9 validates FNOL pages and complaint quotes, and
adds literal source spans to submission tickets where text supports them.
Those supplementary spans are not a tuned page-reference result. Missing
page markers and derived totals stay unavailable. Closing the plan's full
submission page-reference goal needs a new versioned W5 data/schema/training
contract, not invented gold ([schema](../data/schemas/b-extract.submission.schema.json),
[FNOL contract](../data/schemas/b-extract.fnol.schema.json),
[complaint contract](../data/schemas/b-extract.complaint.schema.json)).

Complaint letter dates are not receipt dates. The frozen cases have no
observed receipt timestamp. A separate [frozen simulated intake envelope](../data/workflow/complaint-ingress.json)
supplies fictional January 2027 receipt dates to exercise clocks end to end.
The [generator](../labs/lab03_trackb/ingress.py) uses only case-ID hashes, never
gold fields, flags or letter dates. A missing envelope/date still gives
`CLOCK_UNKNOWN` and triggers review. Reg E statutory business-day dates and
Reg Z billing-cycle dates remain unavailable without the firm's calendar or
actual cycles; internal reminders and outer caps are labelled separately.
The [Reg E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/),
[Reg Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/) and
[Reg X](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/) primary
pages returned HTTP 200 during the rules audit. The
[FCA PS25/19 PDF](https://www.fca.org.uk/publication/policy/ps25-19.pdf) initially
returned HTTP 403, then returned HTTP 200 on retry. The
[sanitized source-verification receipt](lab03c/fca-source-verification.json)
records the PDF hash, 80/80 category-name checks across 40 product/issue pairs,
and visual inspection of cited pages 34-36, 39-41, 44-45 and 54-57. Pairings,
definitions and cues are workshop choices. UK statutory-clock applicability
remains **UNVERIFIED**. UK categories remain reporting proposals with mandatory
UK review; no US deadline is applied to a UK case.

Sources: [Reg E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/),
[Reg Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/),
[Reg X](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/),
[FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf),
and the linked schemas, simulated-ingress generator and verification receipt.

## T6 tuned serving parser check, 11 December 2026

The first A extraction evaluation returned HTTP 500 with the nested message
`Unknown role: assistant<|channel|>commentary` after 114 saved successful
answers. This is an observed serving failure, not evidence of its underlying
cause. The [error recovery receipt](lab01/trackA/serving-error-recovery.json)
preserves the error text and binds the case by the only unmatched reservation
among 115 attempts. That request binding is explicitly reconstructed. The
original response ID, exact latency and token usage were not retained.

The case remains invalid in the frozen denominator, with no selective retry.
Its full USD 0.00149473 reservation remains held. Unknown usage is not zero cost.
Later occurrences are captured directly by the evaluation runner. This policy
keeps all frozen cases and distinguishes returned answers from serving errors;
it does not change the prompt, decoding or model. The independent source check,
regressions and final run manifests must verify this handling before acceptance.

Sources: [observed error and reconstruction](lab01/trackA/serving-error-recovery.json),
[evaluation implementation](../labs/lab01/evaluate.py),
mandatory paired evidence standard (internal build note omitted).

The resumed run encountered a second concrete parser signature:
`unexpected tokens remaining in message header: Some(...)`. The
[second reconstruction receipt](lab01/trackA/serving-header-error-recovery.json)
records the decoded message hash, redacts its generated payload and binds the
only unmatched reservation to `a-extract-test-0052`. Both reconstructed cases
remain invalid and are never resubmitted. Future instances of the two observed
signatures are captured directly; unrelated request errors still stop the run.
The [76-test receipt](lab01/output-error-validation.json) includes the historical
pending-reservation path, exact request binding and visible missing-usage reason.

J338 exposed another payload spelling inside that same constrained-header
signature. The [third reconstruction receipt](lab01/trackA/serving-header-variant-recovery.json)
binds `a-extract-test-0264` by the sole unmatched reservation after the process
stopped. All 366 previous envelopes and the budget were preserved byte for byte.
The hash identifies the original diagnostic without publishing its generated
payload. All three reconstructed failures retain unknown telemetry and their
original ceilings. A extraction subsequently completed all 420 frozen cases;
the [scorecard](lab01/trackA/scorecard.md) includes every failed case.

## T6 generic server failure, 11 December 2026

J360 returned a generic HTTP 500 while collecting B coding. The response said
`Internal server error`; it contained no assistant response and did not identify
a parser cause. The [separate recovery receipt](lab02/trackB/serving-error-recovery.json)
labels the binding to `b-code-test-0149` as uniquely inferred from the only
unmatched reservation. All 270 saved envelopes and the original budget bytes
were preserved. This case remains invalid, with null usage and latency and
its original USD 0.0014003 ceiling. It is not retried. The general runner still
stops on unrelated server errors; no broad HTTP 500 catcher was added.

The parent continued on a stated working assumption before reading Q20's
answer. The lead's answer, recorded at 13:58:21 UTC, confirmed retention without
retry and required a separate count and an excluding-pair sensitivity result.
J366 started at 13:58:39 UTC; the targeted actual-cache check occurred later,
at 14:02:46 UTC. That sequence is disclosed, not backdated. The
[check receipt](lab02/trackB/generic500-skip-validation.json) proves the recovered
case cannot dispatch and all prior response hashes remain unchanged. Any new
generic HTTP 500 still stops the runner and requires a deployment-health check
and a bus notice before another continuation. Runtime and cost qualifications
are collected in the [accounting notes](lab01/runtime-accounting-notes.md).

## T6 final teaching and service checks, 11 December 2026

J402 executed four notebook variants, 46 code cells and eight guide commands
from the clean environment installed from pinned requirements. All passed in
review mode with no cloud calls, and all 55 committed inputs stayed unchanged.
The receipt binds the final teaching source `e3a07ad` to the paired packs at
`93c5ec5`. This supersedes J396 after the two worksheet defaults changed
from five to three minutes per case to match the scorecards. Earlier J398
checked 340 actual browser link targets and six rendered notebook views at
source `cd8c56f`; those images and their hashes remain historical. Four final
worksheet views at `e3a07ad` verify the aligned three-minute assumption
([execution receipt](lab01/notebook-validation.json),
[historical visual receipt](lab01/notebook-visual-validation.json),
[final worksheet receipt](lab01/notebook-worksheet-validation.json)).

The optional Microsoft Foundry saved-response mirror completed and verified
15 of 16 runs, comprising 2,260 graded rows and seven complete base/tuned split
pairs. The A coding base test run failed with code `SystemError` and message
`Evaluation system error: cannot reindex on an axis with duplicate labels`.
All 300 submitted item IDs were unique. A read-only output-items probe returned
HTTP 200, zero items and no further page. This is a service-system failure,
not 300 model errors. The A coding service test pair is unverified. Its complete
local frozen comparison is unchanged. No replacement evaluation or inference
was submitted ([terminal reconciliation](lab01/foundry-evaluation-summary.json),
[A coding service receipt](lab02/trackA/foundry-evaluation.json)).

The optional service mirror covers deterministic exact match only. It does
not reproduce local paired intervals, field F1, macro-F1 or label-space sweeps.
All 24 service resources are registered with the original deletion deadline;
the USD 8 allowance is still reserved because no reported model usage does
not establish zero billed service cost
([service scope](../labs/lab01/FOUNDRY_EVALUATION.md),
[registry](RESOURCES.md), [spend ledger](SPEND.md)).

## Sources for final T6 checks

- Workshop evidence standard (internal build note omitted)
- [Notebook execution](lab01/notebook-validation.json)
- [Notebook visual inspection](lab01/notebook-visual-validation.json)
- [Final worksheet inspection](lab01/notebook-worksheet-validation.json)
- [Final pack visual inspection](lab01/final-visual-inspection.json)
- [Saved-response service reconciliation](lab01/foundry-evaluation-summary.json)
- [Service comparison scope](../labs/lab01/FOUNDRY_EVALUATION.md)
- [Generic server failure recovery](lab02/trackB/serving-error-recovery.json)
- [Runtime and accounting notes](lab01/runtime-accounting-notes.md)


## T11 V5 and optional RFT admission, 11 December 2026 UTC

**V5 access: confirmed for token-native GlobalStandard.** The canonical session
list returned HTTP 200, then a token-native `openai/gpt-oss-120b` creation
returned HTTP 200. An independent watchdog inspected the owned session,
unloaded it, and observed terminal `succeeded`. That probe sampled no tokens
and performed no updates. Listing, admission, successful training and billing
are separate checks ([capability receipt](lab02/preview/capabilities-followup.json),
[admission receipt](preview/programmed/native-admission-globalstandard.json),
[independent cleanup](preview/programmed/native-global-cleanup.json)).

The same environment rejected DeveloperTier with `developer_tier_disabled`.
The SDK text-only mode returned HTTP 403 and `Text-only mode is not supported
for this model`. These are specific tier/mode rejections, not a project-wide
access denial. No preview signup form was submitted
([DeveloperTier receipt](preview/programmed/native-admission.json),
[text-only receipt](preview/programmed/text-mode-admission.json),
[pinned quickstart](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/quickstart.md)).

**RFT route and data findings.** The account endpoint accepted grader tests
but rejected job creation with an oid/tid claim error. Cached tokens for both
required scopes contained those claims; their values and tokens were not saved.
The documented project endpoint admitted the job. Its model metadata records
`gpt-oss-120b` version `1`, matching the audited saved baseline
([account rejection](lab02/preview/oss120b-v1/training-submit-error.json),
[claims presence check](lab02/preview/token-claims-check.json),
[accepted project receipt](lab02/preview/oss120b-project-v1/training-submit.json),
[baseline audit](lab02/preview/baseline-reuse.json)).

That first admitted job failed during preprocessing after 103 seconds because
reinforcement examples do not support system messages. Both input files were
deleted after terminal state was independently confirmed. The explicit repair
joins the unchanged instructions, two newlines and unchanged source text in one
user message, following the pinned countdown example. It preserves the original
attempt and all frozen evaluation inputs. A fresh attempt uses batch size 4,
one epoch and a separately logged USD 80 allowance. The service receipt reports
`compute_multiplier: null`; requested multiplier 1 is not claimed as applied
([failure event](lab02/preview/oss120b-project-v1/training-events.json),
[cleanup](lab02/preview/oss120b-project-v1/inputs-cleanup.json),
[repaired manifest](lab02/preview/prepared-single-user-manifest.json),
[repair receipt](lab02/preview/oss120b-user-v2/training-submit.json),
[pinned example](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown/notebooks/demo.ipynb)).

The 14:54 UTC Managed Compute quota refresh found eight free GPUs in each
Global A100, H100, H200 and MI300 family; US Data Zone limits remained zero.
This proves quota at that time, not adapter compatibility or reserved capacity.
T11 owns any adapter target and frozen-set scoring. The lead agreed that T41
will reuse T11's serving evidence rather than create a second target
([quota receipt](lab02/preview/v4-managed-compute.json),
T11 serving contract (internal build note omitted)).

Live RFT training and the native Programmed Training smoke are still being
collected as of 15:29 UTC. No completed RFT adapter, paired RFT result or native
training-loop result is claimed by these admission checks. The
[participant RFT guide](../docs/labs/lab02-preview.md),
[Day 3 guide](../docs/labs/day03-preview.md) and
[facilitator notes](../docs/facilitator/T11-PREVIEW.md) distinguish these states.

### Sources for T11 admission checks

- [Reinforcement fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Pinned countdown example](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown/notebooks/demo.ipynb)
- [Programmed Training quickstart](https://learn.microsoft.com/azure/foundry/fine-tuning/programmed-training/quickstart)
- [Pinned cookbook quickstart](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/quickstart.md)
- [Resource registry](RESOURCES.md) and [spend ledger](SPEND.md)


### T11 checkpoint and pause check before deadline extension, 15:38 UTC

The live native Managed RFT checkpoint-list route rejected the pending job with
HTTP400 `unexpectedEntityState`: `Checkpoints can only be obtained after job is
in terminal state`. No usable checkpoint was returned. Pause support remains
**UNVERIFIED** for this model and method. Learn warns that pause/resume is not
available for every model or method, so the extension cannot presume that a
paused adapter is selectable ([probe receipt](lab02/preview/oss120b-user-v2/lifecycle-capabilities.json),
[RFT lifecycle guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)).
The published RFT cost example bills training time and excludes preprocessing;
the planned extension still uses an absolute creation-based wall-clock bound
([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

### T11 completed native smoke and deletion, 11 December 2026, 15:47 UTC

The token-native GlobalStandard smoke completed two optimizer updates, eight
training rollouts and 32 sampling calls. Its loop lasted 177.9 seconds. The same
three of four held-out synthetic cases scored 1.0 before and after; the fourth
scored -0.1 both times. The two updates had zero and two nonzero advantages,
respectively. These results exercise the infrastructure and tool trajectory
path; they establish no held-out quality improvement
([summary](preview/programmed/native-smoke-1/summary.json),
[metrics](preview/programmed/native-smoke-1/metrics.json),
[frozen synthetic data](preview/programmed/native-smoke-1/data.json)).

The isolated Python 3.14.5 x64 runtime passes dependency and import checks.
All 130 installed cookbook Python files match the pinned source. The pinned
math launcher's help prints fully but returns 1 for the omitted required
endpoint. Earlier diagnostic receipts preserve a temporary harness-path
dependency-check failure and a missing native environment decorator; both were
resolved before dispatch. The real renderer preflight passed with 391-token
initial prompts and no Azure calls
([final runtime check](preview/programmed/runtime-check.json),
[source provenance](preview/programmed/runtime-provenance.json),
[native preflight](preview/programmed/native-smoke-1/preflight.json)).

An independent watchdog unloaded the owned smoke session and observed terminal
`succeeded`. The completed admission and smoke sessions were then deleted after
archiving the smoke's three sampler checkpoint records and final training
checkpoint record. Both DELETE requests returned HTTP 200; subsequent session
and checkpoint-scope reads returned HTTP 404. No Programmed Training session or
checkpoint from these attempts remains available for reuse. Billing is still
unverified; the USD 1 allowance remains held
([unload](preview/programmed/native-smoke-1/cleanup.json),
[admission deletion](preview/programmed/native-global-deletion.json),
[smoke deletion and archived metadata](preview/programmed/native-smoke-1-deletion.json),
[accounting](SPEND.md)).

### T11 same-job extension handoff and incomplete comparison, 15:50 UTC

The repaired RFT job was created at 15:25:47 UTC. Its reported `estimated_finish`
is 22:39:47 UTC on 12 December, about 31.2 hours later, far beyond the historical
55-minute watchdog deadline near 16:20 UTC. The service estimate has no measured
step throughput behind it in the saved events. It is neither a completion
promise nor a basis for claiming that an adapter will fit the allowance
([original status](lab02/preview/oss120b-user-v2/training-status.json),
[events](lab02/preview/oss120b-user-v2/training-events-live.json)).

Under Q25, J471 independently verified the exact job, grader, input files and
creation time, then published fresh readiness before both original durable
processes were stopped. The bound for that same job is now USD 280 total,
cancellation at 18:40:47 UTC, and an absolute creation-based deadline of
18:55:47 UTC on 11 December. The reservation adds USD 200, bringing the recorded
conservative project envelope to USD 739.03. No create, upload or resume was
issued during handoff. The original status file is historical; the evidence
index reads the extension only when its generation and exact budget hash match
the handoff
([budget](lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/extension-budget.json),
[readiness check](lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/parent-readiness.json),
[handoff](lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/handoff.json),
[current index](lab02/preview/trackA/README.md)).

The job entered `running` at 15:48:42 UTC and has a result-file identifier, but
no adapter or measured step throughput yet. Once explicit service step and
total-step observations span at least 60 seconds, the watcher records measured
seconds per step and a linear finish forecast. A forecast outside the training
window triggers early cancellation. Without those metrics it records that a
forecast cannot be measured and retains the hard deadline. A later subset
attempt requires its own documented stratification, allowance and journal,
while keeping the complete frozen 300 test and 20 realistic evaluation rows.
A cancellation without an adapter leaves serving and all RFT comparison
artifacts unavailable. It cannot complete T11. Pending work is not an exhausted
blocker. `compute_multiplier` remains UNREPORTED, and pause/checkpoint support
is limited by the exact probe above
([watcher](../labs/lab02/extend_preview.py),
acceptance plan (internal build note omitted),
[participant fallback](../docs/labs/lab02-preview.md)).

### Sources for completed T11 smoke and guarded extension

- [Pinned tool_ner_rl recipe](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/programmed_training/recipes/tool_ner_rl)
- [Programmed Training session lifecycle](https://github.com/microsoft-foundry/fine-tuning/blob/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/programmed_training/docs/session-management.md)
- [RFT lifecycle](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Run summary](preview/programmed/native-smoke-1/summary.json)
- [Current RFT evidence index](lab02/preview/trackA/README.md)

### T11 cancellation correction, 11 December 2026, 15:56 UTC

The earlier running snapshot is historical. J471's status GET hit a read timeout,
and the watcher's fail-safe cancelled the exact job. The service reports terminal
`cancelled` at 15:52:05 UTC, with no fine-tuned model. An independent read confirmed
the same identity and terminal state. The checkpoint list is empty; the result
file has 15 bytes, only `step,timestamp` and its line ending. No measured step
throughput or reward data exists
([cancellation](lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/cancel.json),
[terminal probe](lab02/preview/oss120b-user-v2/result-file-probe-1797004463.json)).

The fault was an overly strict response to one transient read, not an over-budget
forecast. The correction tolerates two consecutive transient GET failures;
a third or nontransient failure still cancels to avoid unattended spending.
Retries do not move the deadline or replay a mutation. The exception path now
archives terminal status and checkpoints. Regression tests cover a recovered
read, repeated failures, and a timeout at the existing deadline. The public
receipt writer also redacts account/project scopes in service-supplied asset
URIs, including scopes outside the configured environment. No such URI was
followed
([watcher tests](../labs/lab02/tests/test_extend_preview.py),
[privacy test](../labs/lab02/tests/test_run_preview.py)).

T11's RFT comparison is unavailable, not complete or an exhausted access blocker.
Q28 asks the lead to choose a fresh label-stratified feasibility experiment or
throughput guidance first. Any pilot needs a new allowance, journal and guard;
its sizing cannot claim measurements that do not exist. The next attempt still
owes the full frozen evaluation and reviewed evidence pack
(acceptance plan (internal build note omitted),
[current index](lab02/preview/trackA/README.md)).

### T11 Q28 pilot admission and same-job guard recovery, 16:11 UTC

Q28 selected a fresh all-label feasibility pilot, explicitly replacing Q25's
measured-sizing prerequisite. The immutable preparation contains 364 training
examples selected with seed 20261211, one per taxonomy/code label. It preserves
100 validation, 300 test and 20 realistic examples and all frozen evaluation
prompts. It changes class and UNKNOWN proportions; it is not a representative
quality experiment or a throughput-sized run
([pilot manifest](lab02/preview/oss120b-pilot-v3/preparation/manifest.json),
[label counts](lab02/preview/oss120b-pilot-v3/preparation/label-counts.json)).

The fresh job was accepted at 16:08:35 UTC. At the 16:11 UTC checkpoint it was pending and had no
fine-tuned model. The initial independent guard hit an `AttributeError` while
reading a non-RFT job whose reinforcement field was null, during the short
pending-POST reconciliation window. The corrected filter skips non-RFT methods
before reading the grader. J493 failed at 16:08:39 UTC. The temporary watchdog
J494 started at 16:09:36 UTC, leaving about 57 seconds without a guard. After
that gap, J496 adopted the same job with fresh generation
`ab9ede2e0688421399446d4aeaa34b2c`; exact remote identity, new readiness and a
post-handoff heartbeat were recorded before finalizing the recovery. The
temporary process was stopped through BuildCoordinator. There was no second create,
upload or additional reservation
([accepted job](lab02/preview/oss120b-pilot-v3/training-submit.json),
[original guard error](lab02/preview/oss120b-pilot-v3/watcher-error.json),
[recovery receipt](lab02/preview/oss120b-pilot-v3/guard-recovery.json),
[current status](lab02/preview/oss120b-pilot-v3/training-status.json)).

The USD 280 allowance and creation-based limits were cancellation at
19:23:35 UTC and absolute confirmation deadline at 19:38:35 UTC. The recorded
project envelope was USD 775.03. The service estimated completion at
**07:18:35 UTC on 12 December 2026**, 15 hours 10 minutes after creation and
**4.67 times** the 195-minute cancellation window. Queue time counts against
that window. This is a service estimate, not measured step throughput; it made
cancellation without an adapter the likely outcome under the recorded cap.
Missing step metrics remain unmeasurable. A measured forecast exceeding the
window would trigger early cancellation, but a working guard is required
([service estimate](lab02/preview/oss120b-pilot-v3/training-submit.json),
[queue events](lab02/preview/oss120b-pilot-v3/events-00029.json)).

The 16:11 UTC recovery was not lasting protection. J496 was lost at 16:17:38 UTC
when the preceding agent session ended. Its last heartbeat was at 16:17:32 UTC.
The task therefore resumed with a stale readiness file and no live guard.
The continuation and intervention receipts supersede the earlier description
of J496 as protecting the job. T11 still requires an adapter, verified owned
serving and the complete paired comparison to claim a completed RFT result
([bound](lab02/preview/oss120b-pilot-v3/active-bound.json),
[spend](SPEND.md), continuation (internal build note omitted),
[guard loss and intervention](lab02/preview/oss120b-pilot-v3/guard-loss-rescue.json)).

### T11 lost-guard intervention, 17:24 UTC

J504 retrieved and verified the exact recorded pilot identity, issued one
cancellation request and observed terminal `cancelled` at **17:24:31 UTC**.
No replacement was submitted. The terminal job has no fine-tuned model and
the checkpoint list is empty
([cancellation](lab02/preview/oss120b-pilot-v3/cancel.json),
[terminal result](lab02/preview/oss120b-pilot-v3/result.json),
[checkpoints](lab02/preview/oss120b-pilot-v3/checkpoints-99999.json)).

The terminal event list reports that fine-tuning started at 16:20:10 UTC,
while the guard was absent. Step 1 has training reward 0.71875 and validation
reward 0.81. Step 6 has training reward 0.5 and validation reward 0.82. Step 10
has training reward 0.78125, with no validation reward reported. There is no
`total_steps` field, so these events do not support the guard's completion
forecast. They do prove that training ran, and must not be described as zero
compute or as a job that remained queued. Actual billing is unverified
([complete event page](lab02/preview/oss120b-pilot-v3/events-99999.json),
[spend log](SPEND.md)).

This cancellation was a safety intervention after guard loss, not a measured
throughput stop or a completed comparison. RFT predictions, paired intervals,
adapter latency and the full PLAN section 7 pack remain unavailable. The
archived result file contains ten training reward observations and validation
rewards only at steps 1 and 6. The saved chart plots the actual observations,
without replacing missing validation values or claiming held-out improvement
([result archive](lab02/preview/oss120b-pilot-v3/terminal-artifacts.json),
[reward chart](lab02/preview/oss120b-pilot-v3/training-telemetry.png),
[chart data and source hash](lab02/preview/oss120b-pilot-v3/training-telemetry.json)).

### T11 delivery disposition and liveness monitoring, 11 December

The lead chose Q29 route A: close this delivery's RFT scope as a documented
limitation of the bounded preview and retain the completed Programmed Training
smoke. No new training is planned. Final review requires the F314-F319 fixes
and confirmed cleanup. The full RFT comparison remains unavailable, and no
claim is made that every future technical route is exhausted. Reopening needs
a telemetry-informed batch-size design, a separate reviewed budget and proof
that the guard survives the end of its owner session
(acceptance plan (internal build note omitted),
continuation (internal build note omitted),
[native smoke](preview/programmed/native-smoke-1/summary.json),
[Q29 disposition](lab02/preview/oss120b-pilot-v3/delivery-disposition.json)).

Independent BuildCoordinator monitor M1, `t11-pilot-guard-liveness`, runs the read-only
`check-guard --key oss120b-pilot-v3` command every five minutes with `always`
enabled. A one-minute schedule was rejected because five minutes is the
scheduler minimum. The command rejects heartbeat ages above 60 seconds, but
the monitor observes that condition only at its five-minute cadence. This is
delayed detection, not a promise of a 60-second response or an independent
cancellation service. For the confirmed cancelled pilot it reports a healthy
terminal state and makes no mutation
([liveness code](../labs/lab02/run_pilot.py),
[registration receipt](lab02/preview/oss120b-pilot-v3/independent-monitor.json),
operator procedure (internal build note omitted)).

### T11 pilot cleanup, 17:32 UTC

Both uploaded inputs were deleted. The generated result file returned GET 404
at 17:28:14 UTC. The validation and training evaluation scopes returned GET 404
at 17:32:33 and 17:32:34 UTC after asynchronous deletion. Result contents and
evaluation metadata were archived before deletion; the cancelled job record
is retained. No adapter or serving target was created
([input deletion](lab02/preview/oss120b-pilot-v3/inputs-cleanup.json),
[generated-artifact deletion](lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json),
[terminal archive](lab02/preview/oss120b-pilot-v3/terminal-artifacts.json)).

### Sources for Q28 pilot admission

- [Pilot preparation](lab02/preview/oss120b-pilot-v3/preparation/manifest.json)
- [Guarded lifecycle](../labs/lab02/run_pilot.py)
- [Exact admission tests](../labs/lab02/tests/test_run_pilot_launch.py)
- [RFT lifecycle guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- Required comparison evidence (internal build note omitted)
- [Guard loss and exact-job intervention](lab02/preview/oss120b-pilot-v3/guard-loss-rescue.json)
- [Terminal pilot result](lab02/preview/oss120b-pilot-v3/result.json)
- [Observed pilot telemetry](lab02/preview/oss120b-pilot-v3/events-99999.json)
- [Saved pilot reward curve data](lab02/preview/oss120b-pilot-v3/training-telemetry.json)
- [Telemetry plotting code](../labs/lab02/plot_pilot_telemetry.py)
- [Q29 delivery disposition](lab02/preview/oss120b-pilot-v3/delivery-disposition.json)
- [Independent monitor registration](lab02/preview/oss120b-pilot-v3/independent-monitor.json)
- [Pilot cleanup](lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json)


## T73 paired Track B workflow check, 11 December 2026

The existing round-1 Track B extractor and coder completed 512 workflow calls
with no recorded API errors or missing usage. Lab 3C used 96 frozen cases;
Lab 3D used 160 and reused 80 exact baseline appetite responses. The saved
Managed Compute baseline was not redeployed. Both source contracts and
all original baseline snapshots are preserved; offline mixed variants bind
selected steps to original requests and scored rows
([3C check](lab03c/t73-evidence-check.json),
[3D check](lab03d/t73-evidence-check.json),
[3C execution](lab03c/tuned/execution.json),
[3D execution](lab03d/tuned/execution.json)).

The initial read-only Azure CLI deployment GETs timed out before inference
(J616/J617). Bounded direct ARM GETs using the existing mapped sign-in
confirmed both deployments ready; J618/J619 then completed. No tenant,
resource, model, prompt or training-data change was needed. Synthetic ticket
agreement improved, but both small realistic sets showed no significant
end-to-end difference. The earlier catalog-version and serving qualification
still applies ([3C scorecard](lab03c/scorecard.md),
[3D scorecard](lab03d/scorecard.md)). These are measured workflow smoke tests,
not proof of generalisation or a causal tuning-only gain.


## T75 corrected MAI run and tuned serving, 12 December 2026 UTC

The corrected Developer RFT succeeded at 21:54:37 UTC on 11 December with
21,308 trained tokens. The service reports 1.250 billed hours, giving a
USD 50.00 list-price training estimate, not an invoice. Step-0 validation
reward was 0.896071429 and final step-5 reward was 0.798571429. The observed
reward declined; ten-task aggregate means support no paired significance test
([telemetry](lab04/t75-retry1/telemetry.json),
[accounting](lab04/t75-retry1/accounting-summary.json)).

The job's fixed final model deployed successfully on Global Standard in the
primary build environment. It and the frontier reference each passed all
20 frozen tests, including all ten realistic-style cases, with zero request
errors. Each 20-item Wilson 95% interval is 83.9% to 100%; each ten-item
cohort interval is 72.2% to 100%. No deployed MAI base score exists. These
results establish neither a paired fine-tuning effect nor an MVP quality bar.
Secondary serving was unnecessary because primary tuned serving succeeded
([scorecard](lab04/scorecard.md),
[deployment and evaluation](lab04/t75-retry1/serving-outcome.json)).

The tuned deployment and the three owned input/result files are deleted.
The two input delete-by times were missed by about two minutes during
recovery of the interrupted finalizer. The original deadlines and failed
attempts are retained in the audit. No new training or inference was needed
for the archive/report recovery
([cleanup](lab04/t75-retry1/artifact-cleanup.json),
[recovery audit](lab04/t75-retry1/recovery-audit.json)).


## T78 service-resolved training model, 12 December 2026 UTC

All six initial round-2 SFT submission responses resolve the requested alias
`gpt-oss-20b` to `gpt-oss-20b-11`. Their subsequent status responses report
that same exact version. This is an observed service mapping for these jobs,
not permission to accept arbitrary model names
([one-epoch extractor admission](round2/training/a-extract-e1-lr03/submit.json),
[three-epoch coder admission](round2/training/b-code-e3-lr03/submit.json)).

The first validation queue rejected the resolved version before creating a
serving intent or dispatching validation. Its failed receipt is retained.
The corrected check binds status to the exact admission response and permits
only the requested alias or this observed version. Dataset hashes, training
hyperparameters, request settings and the frozen recipe are unchanged.


## T75 terminal evidence after result-file deletion, 12 December 2026 UTC

After deletion of the exact owned result file, a later Microsoft Foundry job
GET changed `finished_at` from 21:54:37 UTC on 11 December to 00:10:54 UTC on
12 December, the deletion-confirmation second. The later elapsed-time
accounting therefore grew from 6,350 to 14,527 seconds. A later event list
omitted six previously archived metric events and added a missing-results
warning. Those later service views are preserved separately
([status and accounting restoration](lab04/t75-retry1/status-accounting-restoration.json),
[event restoration](lab04/t75-retry1/training-events-restoration.json),
[owned-file cleanup](lab04/t75-retry1/artifact-cleanup.json)).

Published evidence retains the immutable pre-deletion status and events,
including the service-reported 1.250 billed hours. The existing summary and
serving-accounting hashes still bind those original bytes. The guard now
recognizes the exact completed recovery and its preserved J648 completion,
so another scheduled guard check preserves these published snapshots
([recovery receipt](lab04/t75-retry1/recovery-completion.json),
[guard implementation](../labs/lab04/run_t75.py)). This is observed E7 behavior
for this job, not a general service guarantee. Elapsed time is separate from
billed training duration and an invoice
([Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Sources:

- [Status and accounting restoration](lab04/t75-retry1/status-accounting-restoration.json)
- [Event restoration](lab04/t75-retry1/training-events-restoration.json)
- [Owned-file cleanup](lab04/t75-retry1/artifact-cleanup.json)
- [Exact completed recovery](lab04/t75-retry1/recovery-completion.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)


## T10 Lab 0 wording edits after recorded receipts, 12 December 2026 UTC

Two Lab 0 files linked participants to `the build agent instructions (not published)`, a build-team file that is
not in the repository, so the link failed in every fresh clone. T10 removed
that one sentence from each file. Both files are bound by earlier receipts,
which are left unchanged because they record what was validated at the time
([post-receipt edits](lab00/post-receipt-edits.json)).

| File | Commit | Receipt hash (old) | Current hash | Change |
|---|---|---|---|---|
| `docs/labs/lab00.md` | 6c0df06 | `4a95419d...` in the [run 2 validation](lab00/run2/validation.json) | `b230c727...` | Wording only, one sentence |
| `labs/lab00/lab00_evaluate_first.ipynb` | d2106f2 | `179bd09e...` in the [notebook validation](lab00/notebook-validation.json) | `586bc7c1...` | Wording only, one sentence in Markdown cell 16; code cells byte-identical |

The new notebook bytes were executed in their default safe mode in a new
clone with Git's default settings and no `the build agent instructions (not published)` (job J741): 13 of 13
code cells ran with 0 errors, and the Lab 0 tests passed (180). No cloud call
was made and no result changed.


## T21 evaluation cleanup observations, 12 December 2026 UTC

The exact Lab 0 evaluation-run DELETE requests returned HTTP 200 with
`deleted: false`; subsequent GETs initially still returned the objects.
That response was recorded as unconfirmed. The response schema contains a
separate `deleted` boolean, so HTTP success alone does not state that the
object is deleted ([OpenAI run-delete response type](https://github.com/openai/openai-python/blob/main/src/openai/types/evals/run_delete_response.py),
[delete operation](https://github.com/openai/openai-python/blob/main/src/openai/resources/evals/runs/runs.py#L282)).

Reconciliation checked only the saved IDs, rejected unexpected children, and
retained every attempt. Bounded polling observed both exact run GETs, their
definition GET and the parent run-list route returning 404 by 22:47:18 UTC.
Those observations establish absence for this cleanup. They do not establish
general timing or archival semantics for the service
([cleanup receipt](lab00/retention-cleanup.json),
[executed sources](lab00/retention-sources/README.md)). No legacy evaluation
route was used.

J844 then failed a post-cleanup assertion without identifying its predicate.
The separate GET-only J849 check confirmed the deployment and remote metrics
file absent, the training job succeeded with the exact model artifact, and the
shared frontier identity unchanged. All 127 original local paths remained;
only the explicitly updated evidence README changed its hash. The earlier
failure remains recorded; its cause is unlocalized
([postcheck](lab00/retention-postcheck.json)). No new training, inference or
deployment was needed.

Sources:

- [Cleanup receipt](lab00/retention-cleanup.json)
- [GET-only postcheck](lab00/retention-postcheck.json)
- [Operation source archive](lab00/retention-sources/README.md)
- [OpenAI run-delete response type](https://github.com/openai/openai-python/blob/main/src/openai/types/evals/run_delete_response.py)
- [OpenAI run-delete operation](https://github.com/openai/openai-python/blob/main/src/openai/resources/evals/runs/runs.py#L282)

## Round-3 packet training observations, 14 December 2026 UTC

The round-2 batch size of 32 did not complete the realistic round-3 packet
grid. All twelve original candidates ended with an out-of-memory failure,
including the last [B-code epoch-2](round3/training/b-code-e2-lr03/summary.json)
and [epoch-3](round3/training/b-code-e3-lr03/summary.json) attempts. Every
original receipt remains in the [training archive](round3/training/).
The approved [recovery amendment](round3/recovery/bs1-r1/amendment.json)
changes the batch size to 1 and keeps the registered data, learning rate
and validation-only epoch choice. This is an observed outcome for these
packets and jobs, not a general batch-size limit.

Two epoch-1 recoveries have succeeded: [A-code](round3/recovery/bs1-r1/training/a-code-e1-lr03-bs1-r1/summary.json)
and [A-extract](round3/recovery/bs1-r1/training/a-extract-e1-lr03-bs1-r1/summary.json).
Their service-token estimates are USD 36.426694 and USD 38.591986,
respectively. These replace their initial training estimates in
[SPEND.md](SPEND.md); they are not invoices. Other candidates remain pending
or running, and no selected round-3 model or held-out gain exists yet.

The A-code service summary reports 1,873.3814 seconds of training runtime,
0.16 steps per second and 1.281 samples per second. The observed interval
from the training-start event to terminal status is 5,511 seconds. The
[throughput receipt](round3/recovery/bs1-r1/throughput-20261214.json)
preserves both observations and the unexplained difference. Its linear
epoch projections are conditional scenarios. Queue time and a whole-grid
completion time remain unknown.

Sources:

- [Original training archive](round3/training/)
- [Recovery amendment](round3/recovery/bs1-r1/amendment.json)
- [A-code terminal summary](round3/recovery/bs1-r1/training/a-code-e1-lr03-bs1-r1/summary.json)
- [A-extract terminal summary](round3/recovery/bs1-r1/training/a-extract-e1-lr03-bs1-r1/summary.json)
- [Timing and conditional forecast](round3/recovery/bs1-r1/throughput-20261214.json)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)


## Round-3 interrupted validation and isolated source, 14 December 2026

The two validation lifecycles stopped after 73 A-code and 76 A-extract first
answers. All 149 request intents have matching saved answers; none was
repeated. Both serving deployments were confirmed absent. Their observed
hosting estimates are USD 0.1460 and USD 0.1518, respectively, using the
[dated rate](lab00/prices.json). These are estimates, not invoices.
[A-code receipt](round3/recovery/bs1-r1/validation/a-code-e1-lr03-bs1-r1/lifecycle/J1170-reconciliation.json),
[A-extract receipt](round3/recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/lifecycle/J1170-reconciliation.json).

The A-code lifecycle and both training collectors rejected changed shared
source bytes after optional RFT seed support was added in commit `417867e`.
The A-extract cause remains **UNVERIFIED**; its exception record does not
prove that attribution. The [correction receipt](round3/recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/lifecycle/J1170-cause-correction.json)
states the limitation without replacing any original evidence.

The recovery uses an isolated checkout of the source already bound by the
training plans, starting at `00789e0`. Every bound hash must match before
restarting a collector. The admitted jobs, registered data, model recipe
and fixed training horizon remain unchanged. This checkout is temporary;
remove it after its durable owners finish. Completion of the remaining
validation requests, epoch selection and all held-out comparisons is pending.

Sources:

- [Training source and fixed horizon](round3/training-window-v2/plan.json).
- [Additional-resource source and fixed horizon](round3/recovery/bs1-r1/resource-amendment-q80.json).
- [Validation and cleanup reconciliation](round3/recovery/bs1-r1/validation/a-code-e1-lr03-bs1-r1/lifecycle/J1170-reconciliation.json).
- [Cause correction](round3/recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/lifecycle/J1170-cause-correction.json).

## Round-3 continuation checks and two more successful candidates

A-extract epoch 2 and B-code epoch 1 succeeded. Their terminal receipts
settle the training estimates at USD 77.183971 and USD 37.958242,
respectively. These are service-based estimates, not invoices.
[A-extract summary](round3/recovery/bs1-r1/training/a-extract-e2-lr03-bs1-r1/summary.json),
[B-code summary](round3/recovery/bs1-r1/training/b-code-e1-lr03-bs1-r1/summary.json).
Their bounded validation hosts are ready and have returned their first
answers. Each has a fixed deletion deadline around 08:04 UTC on 14 December
and an estimated hosting maximum of USD 1.20.
[A-extract host](round3/recovery/bs1-r1/hosting/a-extract-e2-lr03-bs1-r1/intent.json),
[B-code host](round3/recovery/bs1-r1/hosting/b-code-e1-lr03-bs1-r1/intent.json),
[dated rate](lab00/prices.json).

J1198 passed 119 continuation and host checks in 950.05 seconds. Its five
source and test hashes were unchanged, including the complete 600-ordinal
capture and rebuild fixture. [Exact verification](round3/verification/J1198-q86-continuation-and-host-checks.json).
This is implementation evidence. It does not prove a model gain or a
completed live continuation. The final selector suite remains pending.

The two committed continuation registrations retain all 149 earlier
answers and assign only the 527 and 524 missing ordinals. Before issuing
a fresh host specification, the forecast must include deployment identity
checks. The recorded response-only nearest-rank p95 is 13.14894 seconds
for A-code and 13.95244 seconds for A-extract; it excludes those checks.
The draft two-second assumption was rejected. Q87 remains pending.
[Latency scope and all source hashes](round3/verification/continuation-latency-planning.json).

Sources:

- [A-code continuation registration](round3/recovery/bs1-r1/validation/a-code-e1-lr03-bs1-r1/continuations/a-code-e1-resume1/registration.json).
- [A-extract continuation registration](round3/recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/continuations/a-extract-e1-resume1/registration.json).
- [No-dispatch launcher failure](round3/verification/J1196-prelaunch-diagnostic.json).

### T83 bounded update, 14 December 2026 at 04:28 UTC

B-extract epoch 1 succeeded at 04:19:42 UTC, the fifth successful recovery.
Its [terminal summary](round3/recovery/bs1-r1/training/b-extract-e1-lr03-bs1-r1/summary.json)
and exact source/result hashes were reconciled without repeating admission.

A-extract epoch 2 validation failed after 16 first answers. The
[reconciliation](round3/recovery/bs1-r1/validation/a-extract-e2-lr03-bs1-r1/lifecycle/J1200-reconciliation.json)
preserves all 16 intents and responses, records no unresolved intent or
sample-one request, and marks the cause UNVERIFIED. The initial failed
cleanup state is preserved separately. J1203 then confirmed deletion at
04:28:50 UTC. B-code epoch 1 remains in J1200's bounded lifecycle.

Q87 now authorizes a 103-second planning latency and an 18-hour maximum
for validation continuations, inside the original Q80 horizon. The patch
has not passed its focused tests: J1202 was cancelled for the cleanup slot.
J1199's selector suite also remains unfinished. No continuation has run,
and no new epoch choice, held-out score or gain is claimed.

### T83 cleanup and continuation checks, 14 December 2026 at 05:21 UTC

J1200 B-code epoch 1 ended after 91 saved first answers. Every intent has
one matching response; sample one never started. The exception class was
TimeoutExpired, with its underlying cause UNVERIFIED. Its failed cleanup
state is preserved beside the unchanged response journals. J1213 confirmed
exact deployment deletion and absence at 05:19:17 UTC.
[Preserved capture](round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/lifecycle/J1200-reconciliation.json),
[cleanup receipt](round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/lifecycle/J1213-cleanup.json).
Both J1200 hosts are now absent. Their combined 107 saved answers and the
149 earlier J1170 answers remain unchanged, with no replay or scoring.

J1204 passed 13 focused lifetime checks with unchanged source hashes.
The explicit validation-only maximum is 18 hours; other roles and the
default retain four hours. Q87's 103-second latency remains a planning
assumption, with no new host or capture at this checkpoint.
[Exact offline verification](round3/verification/J1204-q87-validation-lifetime-checks.json).
J1199 timed out and J1211 was cancelled before testing; neither is a full
selector pass. Full validation, model choices and held-out results remain
pending. These checks support no model-quality claim.

Sources:

- [B-code interrupted validation](round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/lifecycle/J1200-reconciliation.json).
- [Exact cleanup](round3/recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/lifecycle/J1213-cleanup.json).
- [Q87 check receipt](round3/verification/J1204-q87-validation-lifetime-checks.json).

## T87: V2 HC-1 platform checks that differ from the plan (14 December 2026)

HC-1 checked the V2 platform facts live in the E7 build project (East US 2).
The full dated table is in PLAN V2.6 (internal build note omitted). These results
differ from the plan or the research, and the lead has been told on the bus:

- Untuned gpt-oss-120b deploys on serverless Global Standard here, so the
  120b lane has a serverless base option ([receipt](v2/hc1/serverless-gpt-oss-120b.json)).
- The endpoint grader is refused for MAI-Code-1.1-Flash ("not supported in
  this region or subscription") and is not a supported grader type for
  gpt-oss-120b. RFT with tools and a `string_check` grader is accepted on
  both models; for gpt-oss-120b only on the project route
  ([MAI](v2/hc1/agentic-rft.json), [gpt-oss-120b](v2/hc1/agentic-rft-gpt-oss-120b-project.json)).
- Tags in the SDK target body are not kept, and adapters take no tags, so
  owner and delete-by live in RESOURCES.md ([create](v2/hc1/create.json)).
- The project `models` API accepts only the `https://ai.azure.com/.default`
  scope ([registry](v2/hc1/registry.json)).
- The adapter-registration quirk was not reproduced: this project never ran a
  portal-submitted job, and API jobs registered adapters ([jobs](v2/hc1/jobs.json)).
- MAI-Code-1.1-Flash catalog dates are inference 9 Feb 2027 and fine-tuning
  9 Dec 2027; MAI-Code-2-Flash is not in either catalog ([MAI](v2/hc1/mai-catalog.json)).
- Training meters sit under the Retail product `FT Models`, and Data Zone
  meters exist for the preview open-weight models; a Data Zone training job
  is untested ([meters](v2/hc1/training_prices.json)).
- Agent Optimizer's job API answers in East US 2, but no optimization job has
  run: the project has no hosted agent and no optimizer-supported model
  ([optimizer](v2/hc1/agent-optimizer.json)).

These checks make no model-quality claim. The adapters were partial RFT
checkpoints used only to test serving.

Sources:

- [Deploy LoRA adapters on Managed Compute](https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute).
- [Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview).
- [Azure Retail Prices API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices).
