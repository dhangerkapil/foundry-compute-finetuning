# T78 evaluation cost and throughput forecast

Offline forecast, 12 December 2026 UTC. The full design projects to **USD 85.58 in token charges**, including pilot selection and the initial diagnostics. The current **USD 40 inference reserve is too small**. Propose replacing it with **USD 200** and notifying the lead now: the initial training grid plus evaluation and temporary hosting projects to **USD 293.62 to 359.11**, depending on selected epochs and hosting windows. This is a planning estimate, not a charge or an invoice. The [machine-readable calculation](evaluation-forecast.json) records the formulas, source hashes and assumptions. No allowance, recipe or cloud resource was changed.

F410 corrects the GPU-rate attribution only. The [previous forecast](preparation/forecast-before-F410/evaluation-forecast.md) and [previous calculation](preparation/forecast-before-F410/evaluation-forecast.json) retain their exact bytes. All arithmetic is unchanged. The A100 rate below is a historical planning assumption whose current validity is explicitly unverified.

Only validation records were used to size prompts. Historical run bundles supplied their telemetry and request-option metadata; their item rows and model outputs were not inspected. No frozen test, realistic or sealed-v2 item file was opened. Sealed-v2 token usage is projected from the historical realistic-set averages, with uncertainty retained.

## Request count

| Work | Formula | Requests |
|---|---|---:|
| Final matrix | 5 models x 4 packs x (200 validation + 300 test + 20 realistic + 100 sealed-v2) x 2 samples | 24,800 |
| Each model in that matrix | 4 packs x 620 items x 2 samples | 4,960 |
| Pilot selection | 6 trained artifacts x 2 reasoning settings x 200 validation items x 1 sample | 2,400 |
| Initial round-1 diagnostics | 2 packs x 200 validation items x 1 sample | 400 |
| Total before readiness or additional experiments | Final matrix + pilot selection + diagnostics | **27,600** |

Pilot selection currently uses one sample per setting. The final two-sample validation runs can supply the two nonpilot models' first-answer validity gates. Do not add a separate 400 calls for those gates if orchestration combines them. The count above assumes fresh final-matrix calls. Reusing the two pilot winners' first samples could save 400 calls only after an exact-provenance import is implemented and verified. Readiness calls and a separately authorized second learning-rate grid are excluded (plan (internal build note omitted), [pilot runner](../../labs/round2/serving.py), [selection contract](../../labs/round2/select.py)).

## Token-cost estimate

The dated card is from 10 December 2026: tuned 20B is USD 0.07 input and 0.30 output per million tokens; 120B is USD 0.15 and 0.60; frontier is USD 10 and 50. These are retail estimates with the recorded tier caveats, not newly verified prices. All input is priced without a cache discount ([card](../lab00/prices.json), [pricing source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)).

| Final-matrix model | Projected input tokens | Projected output tokens | Token estimate USD |
|---|---:|---:|---:|
| Untuned 20B, Managed Compute | 6,798,098 | 2,399,354 | GPU lifetime, shown separately |
| Round-1 tuned 20B | 6,800,862 | 2,116,411 | 1.11 |
| Round-2 tuned 20B | 6,800,862 | 2,116,411 | 1.11, proxy from round 1 |
| 120B | 6,798,098 | 1,671,410 | 2.02 |
| Frontier | 6,479,740 | 316,782 | **80.64** |
| Final matrix total | | | **84.88** |
| Pilot selection | | | 0.60 |
| Initial diagnostics | | | 0.10 |
| All planned token inference | | | **85.58** |

For each pack, projected input is `400 x old validation input/observed response x validation byte ratio + 600 x old test input/observed response + 240 x old realistic input/observed response`. The last term covers 40 realistic and 200 sealed-v2 requests. Output uses the same split weights without the input-length ratio. Cost is `(input x input rate + output x output rate) / 1,000,000`. Current validation message bytes are 0.3% to 2.2% above the original validation means. The JSON stores all 48 source telemetry summaries and exact arithmetic ([extraction A](../lab01/trackA/cost_latency.md), [extraction B](../lab01/trackB/cost_latency.md), [coding A](../lab02/trackA/cost_latency.md), [coding B](../lab02/trackB/cost_latency.md)).

Four historical tuned responses have missing usage. Per-observed-response averages are a projection of future work; they do not price those old missing observations at zero. Round-2 behavior is still unknown. Historical runs used a 4,096-token cap with no explicit reasoning setting in their saved contracts. The new medium/high settings and larger cap can change completion length substantially. Output budgets can include reasoning as well as visible answer tokens ([historical contracts and summaries](evaluation-forecast.json), [reasoning cost guidance](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning#control-costs)).

| Frontier mean output tokens per request | Frontier USD at projected input | Full planned token inference USD |
|---|---:|---:|
| Historical projection, about 64 | 80.64 | 85.58 |
| 256 | 128.29 | 133.23 |
| 512 | 191.77 | 196.71 |
| 1,024 | 318.75 | 323.69 |
| 8,192 | 2,096.41 | 2,101.35 |

These sensitivity rows hold the other models' historical estimates constant. A USD 200 reserve is therefore useful planning headroom, not a guarantee that every possible completion fits. Reforecast from complete validation telemetry before unlocking held-out work. An inference forecast approaching USD 150 should trigger an early owner review; it is an advisory warning, not a new project limit.

## Request ceilings and pacing

The current cost guard and quota pacer use serialized message UTF-8 bytes plus 1,024 as the conservative input-token reservation, then add the full completion cap. That is intentionally larger than typical measured prompt usage ([cost guard](../../labs/lab01/evaluate.py), [pacer](../../labs/round2/infer.py)).

| Pack | Validation input reservation, mean | Validation input reservation, maximum | Final dispatch minutes at 100,000 tokens/minute |
|---|---:|---:|---:|
| a-extract | 4,894.985 | 6,776 | 162.28 |
| a-code | 8,479.815 | 12,985 | 206.73 |
| b-extract | 4,337.790 | 5,726 | 155.37 |
| b-code | 7,885.740 | 13,826 | 199.36 |

Each timing projects 1,240 requests with the validation prompt-size distribution, an 8,192-token cap, at least 60 requests/minute and the pacer's one-second minimum spacing. It excludes service latency beyond that spacing, provisioning and cleanup. For one deployment handling all four packs, the spacing alone is **12.06 hours at 100,000 tokens/minute**, **3.45 hours at 350,000**, or **1.46 hours at 1 million**. Four distinct tuned deployments may run in parallel; one shared frontier or 120B deployment has the all-pack workload. These are quota scenarios, not a claim about current assigned quotas. Read the actual ARM limits before dispatch. Raising worker count cannot bypass the pacer.

The existing two-hour lifecycle is appropriate to assess separately for each pilot. It cannot be reused unchanged for the full final matrix at the 100,000-token/minute scenario above. A four-hour final-serverless window is a reasonable planning scenario, with enough time reserved for startup and confirmed deletion. The exact quota, owner, lease and independent expiry guard must be established before creation ([current lifecycle](../../labs/round2/serving.py), [historical pacing limits](../lab01/runtime-accounting-notes.md)).

If every frontier request consumes all 8,192 output tokens, completion cost alone is **USD 2,031.62**, before input. Using exact validation reservations plus each pack's validation maximum for its held-out prompts yields a **USD 2,525.54** final-matrix token scenario across all token-metered models. That held-out input envelope is unverified and is not a universal ceiling. The evaluator must calculate each actual request's reservation without exposing held-out text. An all-maximum run does not fit the USD 1,500 project cap. Shared admission and settlement must stop before a reserve is exceeded; a forecast must never be mistaken for that control ([calculation](evaluation-forecast.json), [cost guard](../../labs/lab01/evaluate.py)).

## Managed Compute window and hosting

The baseline needs 4,960 new requests. This calculation retains the prior one-A100 **USD 3.95/hour** estimate as an **UNVERIFIED current-rate assumption**. Two hours therefore project to USD 7.90 and four to USD 15.80. The historical records establish which assumption was used; they do not establish a current tariff or an invoice ([recorded estimate dated 10 December](../lab00/managed-base-cost.json), [prior owned deployment](../lab01/managed-base-v3-deployment.json)). Managed Compute uses GPU-hour billing; observed resource lifetime is a planning proxy for billed duration ([Managed Compute billing guidance](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

A two-hour window with 20 minutes for provisioning and 10 for deletion leaves 90 minutes, requiring **0.919 requests/second**. T6 completed 1,680 main requests in 28.53 minutes measured from its create request, about **0.982 requests/second** across that lifecycle interval. It then took 6.23 minutes to confirm deletion. Naively scaling the create-to-main-completion interval gives 84.22 minutes for 4,960 requests. That supports investigating a two-hour window but does not prove it will fit the new workload ([completion receipt](../lab01/main-baseline-complete-mc6c.json), [lifetime receipt](../lab01/managed-base-v3-deployment.json)).

Weighting historical per-split p50 latency by the planned request counts and dividing by four workers gives 71.88 minutes; doing the same with p95 gives 164.24 minutes. These are workload scenarios, not means, confidence bounds or measured concurrency scaling. New reasoning settings, queueing and longer generations remain unverified. Prefer preparing a bounded **four-hour baseline window**, with a progress-based finish forecast and cleanup buffer, rather than relying on the optimistic two-hour case. The current validation runner checks serverless identities, so the baseline also needs its dedicated Managed Compute route before creation ([runner](../../labs/round2/infer.py), [runtime caveats](../lab01/runtime-accounting-notes.md)).

| Temporary hosting scenario | USD |
|---|---:|
| Six pilot artifacts, two hours each at USD 0.30/hour | 3.60 |
| Four final round-2 artifacts, four hours each at USD 0.30/hour | 4.80 |
| One A100 baseline, four hours | 15.80 |
| Total scenario | **24.20** |
| Existing hosting reserve | **35.00** |

These are proposed lifetime bounds, including their overhead. The serverless price is the dated tuned-model estimate ([rate card](../lab00/prices.json)). Existing round-1 retention remains with its current owner and must not be charged twice. No retention extension, quota change or resource creation is implied.

Round-1 retention beyond the recorded delete-by times is **extra**, outside this USD 35 T78 hosting reserve. The four pattern deployments expire between **13:11 and 13:25 UTC on 12 December** in the [resource ledger](../RESOURCES.md). The root owner reports that T35 will recheck retention at **12:30 UTC**. That recheck is pending, not an extension receipt. At the dated USD 0.30/hour per deployment, keeping all four for another 4 hours adds USD 4.80; 24 hours adds USD 28.80. T35 must record any new owner, delete-by and incremental reserve before the old window expires. Existing hours must not be counted again.

## Lead notice and reserve proposal

Nominal training is USD 194.14 if both remaining packs use one epoch, or USD 249.34 if both use three. Add expected token inference and the respective hosting scenarios to obtain USD 293.62 to 359.11. Keeping the existing 50% training margin produces a USD 483.78 planning scenario with expected inference and four-hour hosting ([training estimate](preparation-estimate.json), [full calculation](evaluation-forecast.json)). The prior claim that the whole task should remain near USD 250 to 300 is no longer a reliable upper expectation.

**Notify the lead now**, as the implementation plan (internal build note omitted) requires notice before expected cumulative T78 charges pass USD 300. This is separate from O6's approval threshold for a single operation above USD 300 and its USD 1,500 project soft cap. A frontier run averaging 1,024 output tokens would itself project above USD 300 and would need that separate check before admission ([current spend policy and ledger](../SPEND.md)).

Propose replacing inference USD 40 with **USD 200**, retaining training USD 400 and hosting USD 35. The task reserve becomes **USD 635**, an increase of USD 160. The initial-diagnosis reserve is inside inference, not an extra charge. The owner intends to retain the full old USD 126 T75 reserve for conservative admission. With the prior USD 597.03 envelope and USD 30 for later smaller work, this gives **USD 1,388.03**, leaving **USD 111.97** under the project cap. A separate 24-hour extension of all four round-1 deployments would raise that to **USD 1,416.83**, leaving USD 83.17. No such extension is assumed or recorded here ([ledger](../SPEND.md), [resource ownership](../RESOURCES.md)).

If the owner later replaces T75's USD 126 reserve with its reconciled USD 50.17669617, the envelope would fall to USD 1,312.21 before any new round-1 extension. That replacement must happen once; never add its measured estimate to its old reserve ([T75 accounting](../lab04/t75-retry1/accounting-summary.json), [T75 serving](../lab04/t75-retry1/serving-accounting.json)).

The owner should reconcile this proposal with concurrent reservations, update the allowance and ledger together, and use one shared cumulative guard across validation and held-out inference. The current guard is validation-specific; extending evaluation must preserve this cumulative binding. Keep unknown-usage ceilings and all failed runs. Any second learning-rate grid needs a separate forecast. Do not reduce the evidence design or change settings after viewing held-out results to fit the budget.

## Sources

- [Machine-readable forecast with exact inputs, formulas and source hashes](evaluation-forecast.json).
- T78 plan (internal build note omitted), [recipe](recipe.json), [allowance](allowance.json) and [training estimate](preparation-estimate.json).
- [Dated model price card](../lab00/prices.json) and [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/).
- [Historical A100 planning estimate, current rate unverified](../lab00/managed-base-cost.json) and [Managed Compute billing guidance](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview).
- [Reasoning output budgets](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning#control-costs).
- [T6 runtime and accounting caveats](../lab01/runtime-accounting-notes.md), [main completion](../lab01/main-baseline-complete-mc6c.json) and [owned baseline lifetime](../lab01/managed-base-v3-deployment.json).
- [Cost ledger](../SPEND.md) and [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).
