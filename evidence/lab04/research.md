# Lab 4: public-source and API research

Checked on 11 December 2026 UTC. This record separates public documentation,
local reference code and observed service responses. A model listing is not
proof that this subscription can create a deployment or training job.

## What was verified

| Source and retrieval | Relevant evidence | Lab decision |
|---|---|---|
| [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview), HTTP 200 | `MAI-Code-1.1-Flash (preview)`: Managed Training RFT; Global and Developer training; serverless deployment. The table's footnote restricts this model to Global Standard serving. | Train with RFT; do not present SFT or a Developer serving deployment as a supported MAI option. |
| [RFT how-to](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning), HTTP 200 | Python source defines `grade(sample, item)`. Python graders run in a constrained runtime without network access. Score-model examples use `<SUPPORTED_GRADER_MODEL_ID>`. Grader deployment requirements depend on the training model. | V3 must establish MAI-specific acceptance. The general Python schema does not prove this particular grader can execute in MAI training. A current inference model is not automatically a supported score-model grader. |
| [MAI launch announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/foundry-fine-tuning-open-source-model-expansion-mai-code-and-shared-multi-lora-d/4565915), HTTP 200 | MAI-Code-1.1-Flash supports RFT only in the preview. The announcement recommends rewards around correctness and required scope, allowing different valid solutions. | Use hidden-test results for the final quality comparison, independently of any model-judged training reward. |
| [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management), HTTP 200 | RFT is time-based, with separate model-grading costs where applicable. Paused Developer jobs resume automatically and incur no training charge while paused. Hosting and inference are separate costs. | Record observed timestamps and service-reported usage. Queue or elapsed time alone is not a billed job-hour measurement. A local timeout does not cancel a remote job. |
| [Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/), HTTP 200 | The fine-tuning table row `MAI Code Flash 1.1` has East US 2 USD values in HTML `data-amount` attributes: hosting `0.36`, input `0.2`, output `1.2`. Training-per-token cell is `N/A`. | Use these dated rates for tuned serving estimates. Base serving prices remain UNVERIFIED until the applicable meter is identified. |
| [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule), HTTP 200 | `o3-mini`, version `2025-01-31`, is marked Deprecated with retirement date `2026-11-19`; the suggested replacement is `gpt-5.6-terra`. | Do not copy the reference's grader model ID unchanged. The suggested inference replacement does not establish RFT grader compatibility. |
| [GitHub changelog](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/), HTTP 200 | MAI-Code-1.1-Flash cloud model is deprecated across GitHub Copilot experiences on `2026-12-18`; suggested alternative is the latest MAI Code Flash model. | Describe this as a Copilot lifecycle announcement. Check Microsoft Foundry's own catalog and actual operations separately. |
| [MAI-Thinking-1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking), HTTP 200 | Preview reasoning model; OpenAI-style chat completions. | A prompted option, not a training-data source in this workshop. |
| [Microsoft-Decision-1.1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision), HTTP 200 | Generally available; classification, routing, ranking, grading and binary decisions. It returns typed numerical decisions rather than a free-form rationale. Validate scores on labelled examples instead of assuming absolute calibration. | A prompted comparator for suitable tasks. Its Decision API is not proof of support as an RFT `score_model`. |

## Price evidence and retrieval limits

The [Microsoft pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
rendered `$-` in extracted visible text. Its HTML contained numerical USD rate
attributes. The complete relevant table header and extracted East US 2 values
were:

| Model | Training per 1M tokens | Hosting per hour | Input per 1M tokens | Output per 1M tokens |
|---|---:|---:|---:|---:|
| MAI Code Flash 1.1 | N/A | 0.36 | 0.20 | 1.20 |

These are list-price estimates, not invoices or proof of availability. No base
MAI-Code-1.1-Flash serving row was found in that page.

The [MAI Retail Prices API query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
returned HTTP 429: `Too many requests at this point. Please retry after some time.`
A broader MAI product filter also returned 429. This run therefore did not
independently refresh the RFT hourly meters. The project's earlier
[T4 source check](../../docs/concepts/02-training-types-and-where-they-run.md#mai-facts-to-teach)
records USD 40 per Developer job-hour and USD 80 per Global job-hour, effective
1 October 2026, from that same public API. The lab uses those as **dated planning
rates; the refresh is UNVERIFIED**. Recheck before a new paid run. A Data Zone
meter in pricing would not override the model support table.

The [MAI-Code 2 announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/)
and [Microsoft AI custom-model page](https://microsoft.ai/models/custom-models/)
each returned HTTP 403 from the public site, including a second request with a
query string. Their current text could not be independently refreshed in this
run. T4's public-source review records that Code 2 Flash is in limited-access
preview in Microsoft Foundry and that licensed weights initially use Frontier
Company engagements. The guide labels this refresh limitation. No access form
was submitted.

## Pinned reference code

Read from the project's explicitly named, read-only clone at commit
[`295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6`](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6).
The [code-repair notebook and README](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)
use these settings:

| Item | Exact reference setting |
|---|---|
| Training model | `MAI-Code-1.1-Flash` |
| Training method | `method.type = "reinforcement"` |
| Training type | `extra_body.trainingType = "globalStandard"` |
| Data | 50 training and 15 validation rows; no untouched test comparison |
| Grader | `score_model`, `o3-mini-2025-01-31`, range `[0, 1]`, pass threshold `0.7`, sampling seed `42` |
| Reference fields | `reference_patch`, `test_expectations`, `requirements`; these are outside model-visible `messages` |
| RFT hyperparameters | No overrides. Notebook explicitly warns that accepted values depend on the training model. |
| Tuned deployment | Format `Microsoft`; resulting fine-tuned model ID; artifact version `1`; SKU `GlobalStandard` |

The reference grader assigns 55% to correctness, 20% to requirements, 15% to
minimality and 10% to patch/explanation. These are instructions to one model,
not four executed checks. The README says the grader does not apply patches or
execute tests. Its single inference example is not before/after evidence.
The workshop adapts the workflow, supplies original finance functions, tests a
Python grader first, uses the Developer training tier where admitted, and
requires an independent frozen-test comparison.

## Live deployment check

At 00:56:02 UTC on 11 December 2026, the base deployment PUT requested Microsoft
format, `MAI-Code-1.1-Flash`, version `2026-09-15`, SKU `GlobalStandard`, capacity
100. The service returned HTTP 400 `SpecialFeatureOrQuotaIdRequired`:
`The current subscription does not have feature required by this model ... and SKU 'GlobalStandard'.`
The exact sanitized request and response are in
[base-arm-error.json](base-arm-error.json). This is an admission failure for
that request, not proof that retirement caused the error. The subsequent
[Developer Tier request](base-developer-arm-error.json), capacity 50, returned
HTTP 400 `InvalidResourceProperties`: SKU `DeveloperTier` is unsupported for
this model/version. Neither tested serving route created a usable base
deployment. See the owner's [current evidence status](README.md) and
[CHECKS](../CHECKS.md) for the reviewed blocker disposition. No measured base or
tuned pass rate can be inferred from public documentation or these errors.

## Grader runtime checks

The owner separately tested the grader API. The
[historical Python runtime receipt](python-runtime-final-grader-check.json) records
successful source validation, reward `1.0` for a reference function and `0.0`
for its seeded bug, with no reported runtime error. This checks the submitted
grader source on one task; it does not establish MAI training-job admission or
full-corpus runtime compatibility. The earlier
[second runtime receipt](python-runtime-v2-grader-check.json) scored the bug
`0.33333333` under the historical partial-credit version. That is not the final
reward contract. That historical source is `618191ca6846...`, the source also
used in V3. Current revision 1.2.0 source `00427e6544f3...` was separately
validated and run with reference reward 1.0 and bug reward 0.0, without runtime
errors, in [J143](python-runtime-revision-1-2-0-grader-check.json). Complete hashes
are in the [provenance record](grader-provenance.json). No new RFT job was submitted
with that revised source.

The [score-model receipt](score-runtime-grader-check.json) records schema
validation for `gpt-5.6-terra-2026-07-09`, followed by HTTP 500 on both reference
and buggy runs. Therefore a working, calibrated score-model fallback is not
established by that receipt. It remains a historical diagnostic: the Python
grader was subsequently admitted, so no score-model fallback is needed. The
[RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
separates grader testing from training-job creation; the evidence must do the
same.

## V3 admission outcome

The [default-hyperparameter Python RFT probe](v3-python-defaults-probe-error.json)
and [current score-model RFT probe](v3-score-defaults-probe-error.json) both
returned HTTP 400 `invalidPayload`, with the exact message
`The fineTuningJob field is required.` The
[project-route probe with corrected token audience](v3-python-project-auth-probe-error.json)
returned the same response. These historical requests did not produce jobs.
The errors were resolved by changing the training API value from the incorrect
`Developer` to `developerTier`, as the successful request and response show.

The [corrected request](v3-developer-tier-wire-request.json) used ten training
and ten validation records, the Python grader and no hyperparameter overrides.
The [service receipt](v3-developer-tier-wire.json) records accepted job
`ftjob-ace605991ba1400c938da4d39ae48348` with model
`MAI-Code-1.1-Flash-2026-09-15`, training type `developerTier` and initial status
`pending`. Its first cancellation request returned `cancelled`. The service's
`created_at` and `finished_at` timestamps in that first response differ by one
second. The [later cleanup read](inputs-cleanup.json) still reports `cancelled`
but gives a three-second creation-to-finish interval. No tuned artifact was
produced. `trained_tokens` is null, so billed usage is not inferred as zero or
calculated from either timestamp interval alone.

This establishes Python-grader admission for the observed MAI version and
Developer training route, plus cancellation of the probe. It does not establish
completed RFT, a model-quality gain, or that fewer than ten records would be
rejected. Each separate grader runtime test establishes one reference/bug
pair only. A score-model fallback is unnecessary for this accepted route.
The probe used split revision `1.0.0`. Its request hashes identify those earlier
files and intentionally differ from current revision `1.2.0`. The probe does not
establish model quality on the final test set
([split audit](../../data/packs/mai-code-repair/split-audit.json)).

Full training was not submitted because the required complete same-model
baseline could not be produced. Before any later full training, the runner
starts an independent durable cancellation watchdog and requires readiness
before the paid POST. It retains a three-hour elapsed limit with a five-minute
safety margin. Each cancellation polling cycle uses backoff and is bounded to
three minutes. These are implementation controls, not a claim that a live
full-training/watchdog cancellation cycle completed here
([runner](../../labs/lab04/run_cloud.py)). Uploaded files still require cleanup
after rejected jobs; `cleanup-files --key inputs` reconciles recorded T5
ownership, job states and upload routes before deletion. The cleanup receipt
is [inputs-cleanup.json](inputs-cleanup.json). It confirms the final two file
deletions and a cancelled probe job. The [resource ledger](../RESOURCES.md)
records all 12 T5 uploaded files as deleted.

The lead resolved the original total/split inconsistency in favour of 70
functions with disjoint record IDs: 40 train, 10 validation, 20 held out. The ten
realistic cases are part of those twenty, not a further split
([data manifest](../../data/packs/mai-code-repair/manifest.json)).
The completed [split audit](../../data/packs/mai-code-repair/split-audit.json)
revised membership to `1.1.0` before any model quality evaluation. Fifteen
memberships moved so eight close algorithm families each stay within one split.
Cross-split alpha-equivalent algorithms and identical complete hidden-test
suites both count zero. There are 69 distinct algorithms under the audit's
variable-renaming normalization, across 70 preserved functions. The canonical
content hash excluding only split labels stayed unchanged, as did the ten-row
realistic file hash. Thus the change regrouped data without replacing functions,
tests or prompts. Retained composition tasks still share primitives, including
coupon/ex-coupon calculations, business calendars with cutoffs and scalar
rounding inside currency accumulation. These checks do not prove semantic
independence or transfer to unseen financial domains. Current revision `1.2.0`
then clarifies the system prompt's supported Python subset and work budgets.
Functions, tests, memberships and cohort labels remain unchanged, but the prompt
and JSONL hashes changed. The current evidence manifest uses those new hashes.

## Documentation validation

Durable citation check J110 finished on 11 December 2026 UTC. It checked 19
unique public URLs used by these three documents: 16 returned HTTP 200, the two
Microsoft AI pages returned HTTP 403, and the Retail API returned HTTP 429. The
non-200 responses are retained above as retrieval limits, not treated as
verified page contents. The four cited Microsoft Learn section anchors were
also found in the returned pages. The participant guide contains eight complete
Do this / You should see / What just happened / If it goes wrong steps. Static
checks found no em dashes or disallowed project terminology.

## Sources

- [Fine-tuning overview](https://learn.microsoft.com/azure/foundry/fine-tuning/overview)
- [RFT how-to and grader schemas](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Fine-tuning REST reference](https://learn.microsoft.com/rest/api/microsoft-foundry/azureopenai/fine-tuning)
- [MAI launch announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/foundry-fine-tuning-open-source-model-expansion-mai-code-and-shared-multi-lora-d/4565915)
- [Microsoft pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/)
- [MAI Retail Prices API query](https://prices.azure.com/api/retail/prices?$filter=productName%20eq%20%27MAI%20Models%27%20and%20armRegionName%20eq%20%27eastus2%27)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [GitHub Copilot deprecation](https://blog.github.com/changelog/2026-11-17-upcoming-deprecation-of-mai-code-1-1-flash-in-december/)
- [MAI-Code 2 announcement](https://microsoft.ai/news/introducing-mai-code-2-and-mai-code-2-flash/) and [Microsoft AI custom models](https://microsoft.ai/models/custom-models/) (refresh returned 403)
- [MAI-Thinking-1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-thinking)
- [Microsoft-Decision-1.1](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision)
- [Pinned code-repair sample](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)
