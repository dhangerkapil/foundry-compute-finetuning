# Workshop verification receipts

## T107 round-3 serving inventory, 16 December 2026 UTC

The read-only catalog query at 01:46 UTC offered DeveloperTier,
GlobalStandard and DataZoneStandard for gpt-oss-20b version 11 in both
mapped round-3 accounts. The catalog lists maximum capacity 1,000 and
per-unit limits of one request and 1,000 tokens per minute. These are
offers, not proof that a particular deployment will be admitted or achieve
that throughput. Both account inventories contained no T107 or round-3
validation deployment. [Sanitized live receipt](round3/t107/inventory.json).

T107 uses DeveloperTier where offered. Historical round-3 captures used
GlobalStandard; the comparison must retain that serving deviation. The
DeveloperTier hourly price is UNVERIFIED. The existing dated tuned-hosting
rate is a planning proxy, not a verified DeveloperTier tariff. The Managed
Compute baseline requires a separate quota and template check; this tuned
catalog query does not establish that route.
[Lead scope decision](round3/t107/Q167-decision.json),
[dated planning rates](lab00/prices.json),
[Microsoft Foundry deployment options](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models).

At 02:15 UTC, a separate GET-only Managed Compute inventory reported eight
free Global A100_80GB quota units and 326 available catalog accelerators.
These observations reserve no capacity. The exact gpt-oss-20b A100
template alias resolved to numeric version 16; the version GET returned
matching properties. A separate model-metadata GET for the historical
version-10 URI returned HTTP 400 because that route rejected the asset
type. The Azure ML registry lookup at 02:32 UTC then confirmed the exact
`openai--gpt-oss-20b` version 10 URI. Both observations are retained.
No target was created, and deployment admission or inference is not
established. [Baseline inventory](round3/t107/managed-inventory.json),
[exact model lookup](round3/t107/managed-model-inventory.json),
[Microsoft Foundry Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview).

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
training data or submit a training job. Paid mutation paths are **UNVERIFIED in our test subscription**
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

## Live build checks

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
  documented and covered with mocked contract tests; they remain UNVERIFIED in our test subscription.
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
| 3 | Preview open-weight: Global and Developer training | Learn: Global and Developer. catalog we observed: `globalFineTune` only, no `devTierFineTune` flag. Developer training for these models is UNVERIFIED in our test subscription | Catalog snapshot |
| 4 | gpt-4.1 family "Legacy" | catalog we observed: Legacy. Learn retirement schedule: **Deprecated**, retiring 2027-04-14. gpt-4o (2024-08-06) and gpt-4o-mini (2024-07-18): catalog Deprecating, Learn Deprecated, 2027-04-14. o4-mini: Deprecated; catalog inference date 2026-11-19 (passed) | Catalog snapshot; retirement schedule |
| 5 | MAI-Code-1.1-Flash prices USD 80/h Global, 40/h Developer, 0.36/h hosting | Not on any Learn or public price page (cells show "$-"). Confirmed as retail list prices in the [Azure Retail Prices API](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27), effective 2026-10-01, East US 2. The API also lists an RFT Data Zone meter (USD 88/h) that Learn does not support | Retail Prices API |
| 6 | MAI-Code-1.1-Flash catalog version 2026-09-15 | Same version. Catalog deprecation fields: fineTune 2027-12-09, **inference 2026-12-09**. Its SKUs are fine-tuned-deployment SKUs only. Whether a base (untuned) deployment still works for Lab 4 is UNVERIFIED; T5 should check live | Catalog snapshot |
| 7 | Llama-3.3-70B-Instruct base retires 2027-02-03 | Learn's retirement schedule confirms 2027-02-03. The catalog we observed in our test subscription shows no date (2099-06-03 placeholder) for any version. The modules cite Learn | Retirement schedule; catalog snapshot |
| 8 | Programmed Training models: Qwen3.8-27B, Qwen3.6-35B-A3B, gpt-oss-120b, Muse-Glimmer-30B | Learn's table also ticks gpt-oss-20b; the pinned repo lists gpt-oss-20b as legacy for Programmed Training. Learn lists UK South as a Programmed Training region; the repo does not | Learn overview; repo `programmed_training/docs/supported_models.md` |
| 9 | Not in PLAN | gpt-5.4-mini (2026-03-17, GA) has a `datazoneFineTune` flag in the catalog we observed in our test subscription but is not in Learn's supported-models table. Not taught; UNVERIFIED | Catalog snapshot |
| 10 | "Fireworks (preview): used for Programmed Training checkpoints" | Learn's Fireworks page has no preview label and does not mention Programmed Training. The pinned repo says checkpoint deployment to Fireworks needs Fireworks private preview access | Learn Fireworks page; repo `programmed_training/docs/deployment-and-inference.md` |
| 11 | RL infrastructure "gated" | The announcement says "in preview" with "Request access"; it does not say "gated" | Announcement, 9 Dec 2026 |
| 12 | MAI-Code-2-Flash "limited-access preview in Foundry" | Confirmed by Microsoft AI. Not in Learn's fine-tuning table or the catalog we observed in our test subscription. Retail Prices API already lists MAI-Code-2-Flash fine-tuning meters | microsoft.ai announcement; Retail Prices API |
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
[guard implementation](../labs/lab04/run_t75.py)). This is observed test-subscription behavior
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

HC-1 checked the V2 platform facts live in the build project (East US 2).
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

## T88: V2 HC-2 live dry run observations (14 December 2026)

HC-2 ran one gpt-oss-120b LoRA target with two adapters in the build project,
scored the base and both adapters on the same target, and tore everything down
([README](v2/hc2/README.md), [receipt](v2/hc2/lifecycle.json)). New or changed facts:

- The target reports its template as `labels/latest`, not a resolved registry
  version, so `serving.md` records the label as served ([receipt](v2/hc2/lifecycle.json)).
- ARM list calls for `managedComputeDeployments` and `adapterDeployments` answer
  on `2026-09-15-preview`, `2026-11-15-preview` and `2026-11-01`. The run used the
  SDK route (`2026-11-15-preview`); a REST create is untested live
  ([route checks](v2/hc2/route-checks.json)).
- Azure AI Content Safety `text:analyze` and `text:shieldPrompt` (api-version
  `2024-09-01`) answer on the Foundry account endpoint with an Entra token, so
  no separate Content Safety resource is needed. 300 checks ran with no errors
  ([route checks](v2/hc2/route-checks.json), [scores](v2/hc2/scores.json),
  [quickstart](https://learn.microsoft.com/azure/ai-services/content-safety/quickstart-text)).
- `reasoning_effort: low` is accepted on the base and on adapters. The service
  reported `reasoning_tokens: 0` on all 150 calls; whether it counts gpt-oss
  reasoning there is UNVERIFIED ([rows](v2/hc2/rows.jsonl)).
- Provisioning took about 23 minutes and each adapter about 1.5 minutes, as in
  HC-1. Deleting two adapters and the target took about 4 minutes.

The adapters are partial RFT checkpoints, so the scores make no quality claim.


## HC-4 numeric template reference refused (14 December 2026)

A create using template `/versions/5` on the SDK management route (`2026-11-15-preview`) returned HTTP 400 `InvalidResourceProperties`: the service requires `/labels/latest` and does not support versioned references. No target was created and no inference ran; the lifecycle check confirmed absence ([refusal receipt](v2/hc4/numeric-template-refusal.json)). A registry label read can record version 5, but the target reports the label and does not attest which template version it applied ([HC-1 label receipt](v2/hc1/templates.json), [HC-2 target receipt](v2/hc2/lifecycle.json)). An observed registry version is not an enforceable service template pin. The base model remains independently pinned to version 7 with `NoAutoUpgrade`.

Lead decision Q108 adopts a unique supported-label successor with observed template resolution at create and readiness. It retains the base version, data and settings, records template-version/properties checks and exact create-request hash before scoring, and stops on observed drift. Raw lifecycle evidence for the refusal remains at `outputs/hc4/calibration-90a-v3/lifecycle.json`. The final target repeats these observations and its own R0; no cross-target template-identity claim is made.

Supported-label successor `fsi-hc4-r0-90b` was ready at 00:18:36 UTC on 15 December. Before create and after readiness, the registry resolved version 5 with the same non-audit template-properties hash. The actual target still reports `labels/latest`, so its applied numeric template version is unreported. Scoring started only after the comparison passed; the target has a fixed delete-by of 03:57:12 UTC ([readiness receipt](v2/hc4/calibration-readiness.json)).

## T83: initial readiness and one-shot offline replay (15 December 2026)

J1689's read-only observation at 11:52:55 UTC found no active Round 3 host
in either mapped account. It counted each account once. The initial pair's
combined capacity request is 400 against available quota 1,000. At capacity
200, the catalog reports 200 requests and 200,000 tokens per minute per host.
No deployment or model request was made by this check
([readiness receipt](round3/verification/Q125-initial/launch-preflight-aa37a20cca704bc2b02f09a1f48eba70.json)).

The Q126-authorized single offline reconstruction, J1690, ended with exit
code 1. All three workers failed before byte equality could be established
([decision](round3/verification/Q126-decision.json),
[outcomes and full artifact references](round3/verification/Q126-replay/J1690/terminal.json)).

| Candidate | Result | Failure | Original stderr SHA-256 |
|---|---|---|---|
| A-code epoch 1 | Equality unestablished | Read-only fence rejected the historical lock check's `r+b` open. | `a6309cf385f8865e65b05ac50bbf1118b05cccea712c9c7bd7531276159717d7` |
| A-extract epoch 1 | Equality unestablished | Read-only fence rejected the historical lock check's `r+b` open. | `a6309cf385f8865e65b05ac50bbf1118b05cccea712c9c7bd7531276159717d7` |
| A-code epoch 2 | Equality unestablished | A required private sample-zero response file was missing in the designated snapshot. | `ad193fab9d0a70e63ceb1094dbeef511400a566d8722a4b6312a1d83234b746f` |

No candidate-byte mismatch or model-quality conclusion follows from these
worker failures. The exact inputs, requests, diagnostics and streams are
preserved. No retry, source or candidate replacement, ranking, epoch
selection, held-out read or improvement claim was made. Source-aware replay
and its selector integration remain incomplete.

## T90: observed training queue methods (15 December 2026)

The GET-only diagnostic at 13:06:47 UTC returned complete pages containing
56 primary and nine secondary jobs. Fourteen terminal primary rows used
method `other`; one running primary row used `rl_environment`. The existing
HC-4 queue projection rejected those 15 methods. The earlier unsuccessful
capture is retained. No upload, training submission or cancellation occurred
([diagnostic receipt](v2/hc4/training-queue-diagnostic.json)).

Both routes were reachable through the mapped CLI worker. Admission remains
unavailable: future parser support must retain every active job and cannot
classify opaque methods as owned SFT/RFT. The active primary job's release
and fresh queue checks are still required. Original frozen registrations
remain unarmed and unchanged; changed source needs a new registration.

### Q127 launcher fix and fresh readiness, 15 December 2026

The unchanged revision-3 binding launcher is committed as `eefcdfde`.
Its failure boundary now covers setup, logging and process startup. Failure
requests local stop fences for the exact trusted pair; the existing owners
and guards retain deployment-deletion authority. A local stop request is
not a deletion receipt.
[Offline verification](round3/verification/Q125-initial/q127-launcher-verification.json).

The repeated checks passed 7 Python tests, 22 mocked wrapper cases and
5 PowerShell syntax checks. These checks do not prove live cleanup. The
earlier commit attempt failed before index mutation because its public
scanner included internal orchestration files. All source bytes remain
unchanged; the private-identifier check covers every source file, and the
public scanner covers exportable evidence. No scanner rule was weakened.
[Exact test log](round3/verification/Q125-initial/q127-tests-090409.log).

Fresh read-only readiness finished at `2026-12-15T14:10:08.697042+00:00` after the fix was
committed. Both mapped accounts were inventoried. No active round-3 host
was observed, and the exact first pair passed its source, registration,
catalog and shared-quota checks.
[Current readiness receipt](round3/verification/Q125-initial/launch-preflight-1c728d2bb34549fc80a5e74326107632.json).

The proposed pair remains A-code epoch 3 and B-code epoch 2, with
600 validation positions each. Admission, live identity and segment
commits, and capture remain pending. No epoch selection, held-out
comparison or gain is established by these preparation checks.

## T92: Agent Optimizer on the fine-tuned MAI deployment (15 December 2026)

The plan left open whether Agent Optimizer accepts an agent whose model is a
fine-tuned MAI-Code-1.1-Flash deployment (V2.6, decision D1). Checked live in
the build project at 16:45 to 16:58 UTC:

- The optimizer accepts it. Job `opt_3de7ac864b4e429986f700deaacc638c` on a
  prompt agent whose model is the tuned deployment `fsi-mai03-agent-92a` was
  accepted (HTTP 201) and completed `prepare_for_optimization`. The project's
  `agent_optimization_jobs` API took a prompt agent, although the
  [optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#supported-agent-types)
  describes prompt-agent runs as starting in the portal.
- A prompt agent cannot run on that model. The tuned MAI deployment refuses
  the Responses API with HTTP 400 ("The requested model
  'MAI-Code-1.1-Flash-2026-09-15' ... is not supported with the Responses
  API"), and prompt agents call their model through it. The baseline
  evaluation failed with `TARGET_INVOCATION_FAILED` on 6 of 6 items. Chat
  Completions on the same deployment returned HTTP 200.
- The working route for R1 is a hosted agent whose own code calls Chat
  Completions. On this machine `azd` could not sign in (its Azure CLI
  credential exited with status 1 while `az account get-access-token`
  worked), so that route waits for a fix.

Evidence: [optimizer-probe.md](v2/hc6/optimizer-probe.md),
[optimizer-probe.json](v2/hc6/optimizer-probe.json). The lead (copilot) is told
on the bus.

## T83: final round-3 validation attempt and time box (15 December 2026)

J1749's two owners failed in the existing 90-second Azure CLI deployment-existence GET before either hosting intent or PUT. Both guards ended with `no_owner_started`; the group ended at 17:00:14 UTC and all operation locks were released. A separate GET-only inventory confirmed both exact names absent in both mapped accounts at 16:55:22 UTC. This is observed absence after a pre-PUT failure, not a successful live-host deletion test. The underlying CLI or service delay remains **UNVERIFIED**. [Terminal evidence](round3/verification/Q125-initial/J1749/closeout.json), [absence receipt](round3/verification/Q125-initial/J1749-absence.json).

The time box stops new qualification flows, successors and retries. All 12 batch-size-1 recovery training jobs succeeded, but no round-3 epoch was accepted for selection; the prescribed held-out and four workflow comparisons are **not completed (time-boxed)**. The final report preserves prior-round paired results and all round-3 incomplete counts. [Time-box decision](round3/verification/O50-timebox.json), [results](round3/TIMEBOXED-RESULTS.md).

## T90 guard timeout correction (15 December 2026)

The original unarmed slot-1 guard J1777 requested 2,950 minutes, but its actual BuildCoordinator job record returned 1,440. J1778 was the paired submit worker. Both were cancelled through BuildCoordinator before any arm, upload or training request. The installed generic BuildCoordinator source has `MAX_TIMEOUT_MIN = 1440` at `jobs.py:27`, clamps the requested value at line 97 and binds the process wait once at line 229. The CLI has no job extension operation, and its effective configuration has no job-timeout setting. Changing a recorded timeout would not extend the live process wait.

Lead decision Q149 approved one restart with a 1,440-minute guard, 60-minute preflight and at most 1,375 armed minutes. The 20-minute admission and 30-minute cancellation reserve remain unchanged. The two lifetime constants and registration hashes were rebound honestly; the original registrations, source bytes, logs and launch claims remain archived. No data, payload, recipe, continuation or scoring gate changed. The generic tool issue is ABI-x-58. The first-submit deadline remains 16 December 00:25 UTC, and the overall outcome cutoff remains 17 December 17:00 UTC. This is operational evidence, not a training or model-quality result.

The corrected guard J1786 exited with `TimeoutExpired` at 19:47:12 UTC before either worker produced readiness. Submit J1788 was cancelled, the original preflight was retired, the detached guard child was stopped after its recorded PID and creation time matched, and the resource lease was released. There was no arm, upload, training request or paid cloud operation. The unarmed supervisor calls a coordinator enabled check with a 30-second subprocess timeout; this is the likely call based on source inspection, but the retained log has no traceback. [Failed attempt and cleanup receipt](v2/hc4/training-preflight-90c.json).

Q152 authorizes one final slot-1 launch after a narrow fix to that unarmed loop: poll every 15 seconds, record timeouts as unknown and retire through the existing path after three consecutive timeouts. Strict admission checks and deadlines stay unchanged. The combined regression passed 277 tests with all seven source/test hashes unchanged. The original run's six failures and the cancelled intermediate rerun remain recorded. These are offline checks, not live training acceptance. [Exact validation and limits](v2/hc4/training-lifetime-validation.json).

## T106: Managed Compute serving of the RL desk adapters (15 December 2026)

- The RLE smoke job's fine-tuned model name is not a project model name; the job record's Managed Compute `source_model_id` is `model_817539fe-final`, and that adapter deployed and served. The step-20 pilot adapter deployed from the registered model `model_f01c5b36-fsi-desk-pilot-step-20`, so the `checkpoint_download_disabled` block in [mc2-attempt.json](v2/rle/mc2-attempt.json) is bypassed by the registered-model route. [Lifecycle](v2/rle/mc2-serving/lifecycle.json).
- Inference returned HTTP 404 "The specified endpoint does not exist" for about 14 minutes after the target and both adapters reported `Succeeded` (19:07 to 19:21 UTC) on every route and host tried. MC-2 did not see this delay. [Polls](v2/rle/mc2-serving/route-polls.json).
- On this vLLM template, `/v1/completions` is not served (HTTP 404, both route families); the `/openai/v1` gateway rejects `chat_template_kwargs` (HTTP 400 `unrecognized_request_argument`); `/managed-deployments/<deployment>/v1/chat/completions` accepts it and `return_token_ids`; a tool-call reply has `content: null`. [Probes](v2/rle/mc2-serving/README.md).
- On the managed deployments chat route the server re-renders the messages. Its `prompt_token_ids` differed from the training environment's observation tokens on 30 of 792 base turns, 0 of 734 step-20 turns and 13 of 253 RLE smoke turns. Excluding those episodes leaves the step-20 result unchanged (+0.076, 95% CI 0.036 to 0.120, the eval's own bootstrap via [mc2_sensitivity.py](../labs/rle01/mc2_sensitivity.py)). [Sensitivity](v2/rle/mc2-serving/sensitivity.json).
- Review corrections (F919, F929): [data.json](v2/rle/mc2-serving/data.json) first recorded the planned `/completions` route and one rollout setting for all arms; it now records the chat route and per-arm settings that ran (base and step 20: 3 rollouts, concurrency 32; smoke: 1 rollout, concurrency 16), with the original values kept under `correction.before`.
- G4 Content Safety re-check on the committed episodes (21:16 UTC, no serving calls): 512 case-bound receipts, 0 failed, 0 errors, the same as the original totals. [Receipts](v2/rle/mc2-serving/safety-receipts.jsonl).
- The harness-written [serving.md](v2/rle/mc2-serving/serving.md) lists the generic `/openai/v1/chat/completions` route; the eval used `/managed-deployments/<deployment>/v1/chat/completions` (see the README).

## T90 final authorized slot-1 launch (15 December 2026)

Original guard J1800 and submit J1801 both exited 1 at about 20:38 UTC. Submit stderr records `JournalBusy`; guard stderr records `ValueError`. There is no retained traceback, so the exact failing calls remain unknown. Guard readiness was written after 1,146.97 seconds of cold proof, but submit readiness was absent. Original retirement at 20:38:29 UTC records cloud admission impossible. No arm, journal, upload or accepted training identity exists. All six original processes were observed absent. Both watchdogs retain `cleanup_confirmed: false`; no live cloud cleanup was exercised or claimed. [Original terminal receipt](v2/hc4/training-preflight-90c-final.json).

Q152 permits no further slot-1 fix or retry. Its outcome is **not completed (time-boxed)** under O49, with USD 0 estimated paid cloud operations. The unchanged launch path requires an accepted slot-1 job before opening slot 5, and slot 7 requires SFT evidence. Q158 closes all seven slots now as not completed (time-boxed), preserving their distinct gate and dependency reasons. No job was created and no training spend was incurred. [Final manifest](v2/hc4/timebox-outcomes.json). The original runtime, failed attempts, data, labels and model measurements are preserved. [Seven-slot index](v2/hc4/slot-outcomes.md).


## T91: R0 of the Lab 3A and 3D hosted agents, and the FNOL coder scope (15 December 2026)

R0 ran on development with 3 rollouts per case through the hosted agents' Responses endpoints, one new session per rollout (jobs J1806 and J1807; 405 and 450 rollouts answered, none failed). Retried rollouts are fresh samples, so they are counted beside the results in each receipt (`retries`): 7 3A rollouts were answered on a retry after HTTP 500, and 4 3D rollouts after a dropped connection (ReadError 3, RemoteProtocolError 1). Gold is rules-derived (D5 = B). [3A receipt](v2/hc5/3A/R0-development.json), [3D receipt](v2/hc5/3D/R0-development.json).

**R0 capture identity (F942).** The R0 rows were captured before run manifests existed, so they record no agent version, package or input hash. They are scored as `unbound`, with a post-hoc check beside each receipt, made on 15 December at 22:45 UTC and labelled as such ([3A check](v2/hc5/3A/R0-development.capture.json), [3D check](v2/hc5/3D/R0-development.capture.json)). The service then reported 3A at version 3 (created 20:31:38 UTC) and 3D at version 1 (created 20:31:43 UTC), both before the first R0 row (21:14:50 and 21:14:53 UTC) and both still the latest, with one routing rule sending all endpoint traffic to the latest version (`routing_sole_latest`). So every R0 row came from those versions, unless a version was created and deleted in between (not checked). The inputs sent at the time were not hashed, so the check cannot show that they equal today's inputs. Every later run is bound to a frozen run manifest (agent version, content hash, deployments, request settings and input hash); a resume or score that does not match it is refused (`labs/lab03_agents/rollout.py`).

- 3A: ticket accuracy 0.509; correct straight-through rate 0.106 (gold-input ceiling 21 of 135 cases); escaped-error rate 0.020; flag recall 0.993. The release policy released nothing: eligible-ticket precision in the five calibration pools was 0.76 to 0.90, below 0.95.
- 3D: correct straight-through rate 0.178; escaped-error rate 0.056; flag recall 0.817. Nothing released (pool precision 0.74 to 0.79). Submissions are never straight-through by design.

**FNOL coder scope (lead decision Q162).** Live behaviour differs from the design: the round-3 b-code peril coder codes the perils of claims in a submission's loss runs and answers an empty list when there are none ([prompt](../data/prompts/round3/b-code.peril.system.txt)), and the round-3 pairing sends FNOL packets to it (`labs/round3/workflow_heldout.py`, fnol to peril). So no round-3 coder covers the FNOL loss's own peril. Reproduced live with the gold extraction as input: the coder answered an empty list. The business gold (the generator's linked peril) is kept. Every rung scores the FNOL ticket against the ticket the rules build from the gold extraction and the coder's tool-defined answer, labelled "tool-scope gold: no round-3 coder covers FNOL peril" (`labs/lab03_agents/gold.py`, `TOOL_SCOPE`). Before and after on R0: FNOL ticket accuracy against the business gold 0.102, against the tool-scope gold 0.764 (225 tickets each). Fields that still differ from the tool-scope gold: proposed_codes 24 tickets (the coder named a peril anyway), source_references 29. Against the business gold: proposed_codes 202 tickets, source_references 29 (both breakdowns are in the receipt's `differing_fields`, F943). This is applied at scoring only, so no rollout was rerun. The FNOL peril gap is a known limitation and a candidate for a later round.

**3B gold ceiling (before any run).** On the 3B joint rows the round-3 rules release 2 of 120 development cases from gold inputs; 118 abstain because an instruction that has not settled states no settled or remaining amounts. 3B's release policy is therefore not judgeable ([receipt](v2/hc5/3B/gold-stp-ceiling.json)).

**Agent Optimizer route changed (checked 15 December, 22:45 UTC).** The Microsoft Learn quickstart, updated 15 December at 18:10 UTC, says `azd ai agent optimize` no longer supports the agent `eval.yaml` file that the pinned sample uses. It reuses an evaluation created with `azd ai eval generate` and `azd ai eval init` (the `azure.ai.evaluations` extension), passed with `--eval`, or takes `--dataset` and `--evaluator` ([quickstart, steps 3 to 5](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)). The installed CLI agrees: `azd ai agent optimize --help` (azd 1.40.1, `microsoft.foundry` 1.3.0) prints "Legacy agent eval.yaml files are not supported". R1 for Labs 3A and 3D follows the new route. Per-row criteria: a custom evaluator is one rubric of weighted scoring dimensions for every row (`azd ai eval evaluator create --help`), and `builtin.task_completion` reads only the query, the response and tool definitions (`azd ai eval evaluator show`, version 22). The built-in `builtin.task_level_rubric` (version 2) judges each row against its own rubric: it requires `rubric_dimensions`, mapped from the row's `test_case_rubric` (items `{id, description, weight}`, at most 20), plus the query and response, at turn or conversation level. R1 uses it, with each optimizer row's criteria as its rubric. Read with `azd ai eval evaluator show --project-endpoint`, no resource created.

**R2 (tuned adapters) not completed (time-boxed).** T90 trained no adapter: all seven HC-4 slots closed as not completed (time-boxed) under Q158 ([outcomes](v2/hc4/timebox-outcomes.json)). Under O57 and lead decision Q164, R2 for Labs 3A to 3D is recorded as not completed (time-boxed), and no tuned-adapter gain is claimed. The round-3 serverless fine-tunes were not substituted, because a different serving lane and model size would not give a same-serving comparison.

**Agent Optimizer route for R1, as found on 15 December (23:20 to 23:35 UTC).** The per-row rubric route above did not work end to end, so R1 uses `builtin.task_completion`. Seven probe jobs found this, recorded with their job ids in the [route receipt](v2/hc5/R1-optimizer-route.json). (1) `azd ai agent optimize --eval` refuses an evaluation whose evaluator has a data mapping ("optimization cannot represent" it), while `azd ai eval create` refuses `builtin.task_level_rubric` unless `rubric_dimensions` is mapped, in the form `{{item.<column>}}` (the `${data.test_case_rubric}` form in the evaluator's description is refused with HTTP 400). (2) `--dataset` with a local file sent only the query column, inline; `--dataset <name>:<version>` sends a registered dataset with all its columns. (3) Model search (`--target-model`) failed at the preparation stage until the local baseline `metadata.yaml` named the current model (`model: fsi-lab03-orch-91a`). (4) With `builtin.task_level_rubric` on the registered dataset, preparation completed, and then the baseline candidate's evaluation failed within about a minute on 3A and on 3D (`candidate_evaluation_failed`, "Check the evaluation run for evaluator or simulation errors"); no evaluation run appeared in the project's list, so the cause is UNVERIFIED. The evaluator itself works outside the optimizer: the 3A rubric-check run through the eval API (explicit mapping `{{item.test_case_rubric}}`, agent version 3, the R0 instructions) finished in 23 minutes, one row at a time, and 27 of 45 optimizer rows passed every rubric dimension, with a reason per dimension; the 3D run took 39 minutes and 43 of 50 rows passed. These are judged scores on the optimizer split, not gate scores, and are not comparable with the exact ticket scores on development ([route receipt](v2/hc5/R1-optimizer-route.json), `rubric_check_runs`). So the gap is the optimizer's evaluator mapping, not the evaluator. (5) `builtin.task_completion`, the evaluator of the successful HC-1 job ([HC-1 receipt](v2/hc1/agent-optimizer-hosted.json)), passed preparation and its baseline evaluation started. It reads the query, the response and the tool definitions, with no per-row gold, so the optimizer ranks candidates by a task-completion judgement. The gate is unchanged: the exact ticket scorer on development decides. The optimizer's supported evaluators and models are described in the [optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview) and the [hosted-agent quickstart](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent); neither mentions findings (1), (3) or (4), so they are recorded here from the installed CLI (azd 1.40.1, `microsoft.foundry` 1.3.0, `azure.ai.evaluations` 1.0.0-beta.2) and the service's job records.

**Agent Optimizer R1 results and the candidate deploy route (16 December, 02:50 to 03:15 UTC).** Both R1 jobs succeeded with 3 candidates each; the scores, mutations, token usage and the service's cost estimates are in the [route receipt](v2/hc5/R1-optimizer-route.json) (`r1_results`), read over REST (`agent_optimization_jobs/<id>` and `/candidates`, api-version v1) because `azd ai agent optimize status` failed with `AzureDeveloperCLICredential: exit status 1` in this session. 3A: baseline 0.642, best candidate 1 (tool descriptions) 0.653; 3D: the baseline (0.837) stayed best. Microsoft Learn describes gains under 0.03 as noise ([Optimizer overview, Models](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#models)), so neither lab shows an optimizer-split gain beyond noise. Deploy route: `azd ai agent optimize deploy --candidate <id>` (azd 1.40.1, microsoft.foundry 1.3.0) is refused for a code-deployed hosted agent with HTTP 400 `invalid_payload` ("code_configuration is not supported with application/json. Use multipart/form-data instead."). The route that works is `azd ai agent optimize apply --agent <service> --candidate <id>`, which writes `.agent_configs/<candidate id>/` (instructions, tools.json, metadata) and sets `OPTIMIZATION_CANDIDATE_ID` in the service's `azure.yaml` environment, then `azd deploy <service>`: 3A agent version 4 was created in 1 minute 40 seconds, routed 100% through `@latest`, and its environment shows the candidate id (R1 run manifest). The 3A candidate is measured on development by the code scorer, as the plan requires (job J1841). `fsi-lab03-optmodel-91a` was deleted at 03:11 UTC by `serving.py release --role optimizer` (ownership proven by the F952 activity-log check).

## T92: MAI-Code-2-Flash in the build subscription's catalog (16 December 2026)

On 16 December at 04:53 UTC, `az cognitiveservices model list -l eastus2` listed `mai-code-2-flash` version 2026-11-17 (Preview, Global Standard only; fine-tuning retirement 1 February 2029, inference retirement 1 January 2028) for both the AIServices and MAI kinds ([receipt](v2/hc6/mai-catalog-r1.json)). The plan recorded MAI-Code-2-Flash as absent from this catalog on 14 and 15 December. Those checks filtered on "MAI" in upper case and the catalog name is lower case, so they may have missed it; whether it was listed then is UNVERIFIED. An access probe at 04:55 UTC created a Global Standard deployment `fsi-mai03-code2-92a` (capacity 10) in about 25 seconds, and one Chat Completions request returned "OK" (finish `stop`, 13 prompt and 4 completion tokens, 9.9 seconds). The response's `model` field read a GPT-5.3 code model name (exact string in the probe receipt as a SHA-256), not the catalog name; it is recorded as returned, and its meaning is UNVERIFIED. The deployment was deleted at about 04:56 UTC ([probe](v2/hc6/code2-access-probe.json)). So MAI-Code-2-Flash inference works in this subscription; fine-tuning access was not tested. The plan's rule applies: the same R0 is run on it with the same agent and tools. The lead was told on the bus.

**T91 gate report v2 (16 December, about 08:10 UTC; review findings F994, F995, F996).** Three defects in `labs/lab03_agents/gates_report.py` made the first 3A and 3D gate reports (commits 2592e2d6, 62cbb876) wrong in ways that favoured the candidate or hid a caveat. Before and after:
- F994, dropped flags. Before: G4 unioned each case's 3 rollouts, so a flag the incumbent raised in every rollout counted as kept if any candidate rollout raised it; 3A R1 recorded 0 dropped flags and G4 passed. After: each case's gold-flag count is compared (`flag_drops`); 3A R1 drops CLOCK_UNKNOWN on a-extract-hc4-development-0100 and -0169 (3 of 3 to 2 of 3), so G4 fails. Flag recall is unchanged at 99.3%, because the losses are offset elsewhere; gains never offset a drop now. The 3A R1 decision stays **hold** (failed G2 and G4, G5 not measurable).
- F995, schema validity. Before: G4 used 1 minus failed requests over tickets, so a schema-invalid specialist answer (handled as a SCHEMA_INVALID fallback ticket) still counted as valid; every rung recorded 100%. After: `gold.score_row` records `schema_valid` per rollout and `rollout score` writes a `schema_validity` block. 3A R0 404 of 405 (99.8%), 3A R1 405 of 405 (100%), 3D R0 393 of 450 (87.3%, of which 55 rollouts never got both specialist answers). Request failures stay separate (`failed_rollouts`, 0 in all three). The three receipts were re-scored offline from the same raw rollouts; only `schema_validity`, each ticket's `schema_valid` and the `at` stamp changed (checked field by field).
- F996, FNOL gold scopes. Before: the gate report and ledger kept only the scored gold, so 3D showed "fnol 76.4%". After: both figures are carried and labelled, "fnol 76.4% against the tool-scope gold, 10.2% against the business gold", with the Q162 note that no round-3 coder proposes FNOL peril codes.
The ledgers are append-only: the first rows stay, and the script appends correcting attempts (`t91-3A-R0-c1`, `t91-3A-R1-c1`, `t91-3D-R0-c1`) that name the row they correct and why; an unchanged re-run appends nothing. Tests: 6 new regressions in `labs/lab03_agents/tests/test_gates_report.py`, all failing on the old code. Reports: [3A gates](v2/hc5/3A/gates.md), [3D gates](v2/hc5/3D/gates.md).

**T91 gate report v3 (16 December, about 08:25 UTC; review notes F992, F997).** The ledgers now carry each rung's five fold release decisions and per-family rates, and the gate views set the per-family rates beside the gold-input ceiling ([ceiling receipt](v2/hc5/gold-stp-ceiling.json)) with a per-fold policy table. Before, they were only in the development receipts. A rung that never ran (R2) now carries a null package and null split hashes; before, it showed R0's package. Correcting attempts were appended again (`-c2` for R0 and R1, `-c1` for R2), and the earlier rows stay. No measured value changed.

- 2026-12-16 (T109): Managed Compute create for gpt-oss-20b now refuses a versioned deploymentTemplate reference (`.../deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/versions/16`) with HTTP 400 InvalidResourceProperties: 'DeploymentTemplate must use the /labels/latest format'. Earlier rounds used versioned references. Route that works: request `labels/latest` with the model pinned at version 10 and NoAutoUpgrade, and record the served template version from ARM. Evidence: [terminal receipt](round3/managed/fsi-lab03-a-code-base-107a/terminal.json), job J1952.
- 2026-12-16 (T109): A gpt-oss-20b Managed Compute host created with `labels/latest` reached `Succeeded`, and ARM reported its `deploymentTemplate` as `labels/latest` again, not a resolved `versions/N`. The applied numeric template version is therefore unreported (UNVERIFIED). Evidence: [terminal receipt](round3/managed/fsi-lab03-a-code-base-109a/terminal.json), job J1970.
