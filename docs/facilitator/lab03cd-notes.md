# Lab 3C and 3D facilitator notes: Track B workflows

Participant guides: [3C complaints and notices](../labs/lab03c.md) and
[3D claims and submissions](../labs/lab03d.md). Run each for 60 minutes in
the 120-minute workflow slot (agenda (internal build note omitted)).

**Hosted agent hill-climb (V2).** Each guide now ends with the same workflow run as a
Microsoft Foundry hosted agent, improved one measured step at a time. Teams spend the
last 15 minutes of their lab reading its gate report; deploying and measuring a rung is
facilitator-only or optional. Talk tracks, the pre-check and common errors are in the
[runbook](RUNBOOK.md#both-tracks-the-hosted-agent-hill-climb), and each lab's rung
statuses are on the hub's hill-climb board.

## Evidence status and delivery gate

The current status lives in [Lab 3C evidence](../../evidence/lab03c/README.md)
and [Lab 3D evidence](../../evidence/lab03d/README.md). Read both before each
delivery. Both round-1 tuned comparisons are measured. The extractor and
coder were scored on the same frozen cases and prompts as the saved base.
The mixed variants replay those measured answers, replacing one step at a
time. An oracle remains a separate rules check, not a measured model.

As of 11 December 2026, the [3C](../../evidence/lab03c/scorecard.html) and
[3D](../../evidence/lab03d/scorecard.html) paired packs include step results,
costs, decisions and examples. Read synthetic and realistic results together:

| Measure | Synthetic base to tuned | Realistic base to tuned |
|---|---|---|
| 3C exact extraction | 0/90 to 74/90 | 1/6 to 0/6 |
| 3C code accuracy | 55/90 to 61/90 | 3/6 to 3/6 |
| 3C exact ticket agreement | 0/90 to 55/90 | 0/6 to 0/6 |
| 3D exact extraction | 85/150 to 142/150 | 5/10 to 5/10 |
| 3D code accuracy | 138/150 to 145/150 | 10/10 to 10/10 |
| 3D exact ticket agreement | 73/150 to 129/150 | 5/10 to 5/10 |

The synthetic exact-ticket gains have paired 95% intervals of 51.1 to 71.1
percentage points for 3C and 28.7 to 46.0 for 3D. Neither lab has a significant
realistic exact-ticket gain. The realistic intervals are 0 to 0 points for
3C and -40.0 to 40.0 for 3D. All realistic extraction and coding intervals
also include zero. For synthetic coding, 3C shows no significant difference;
3D's interval is 0.7 to 8.7 points
([3C comparison](../../evidence/lab03c/compare-base-vs-tuned.json),
[3D comparison](../../evidence/lab03d/compare-base-vs-tuned.json)).

The historical, separate
[3C repeat report](../../evidence/lab03c/repeat-diagnostic/scorecard.html) and
[3D repeat report](../../evidence/lab03d/repeat-diagnostic/scorecard.html)
show sampling diagnostics. All reported repeat paired intervals include
zero. That supports "no significant difference" for those repeat comparisons,
which do not measure a tuning effect.

Read the [complaint interpretation note](../../evidence/lab03c/INTERPRETATION.md)
before showing the zero ticket score. The critical `issues` field requires
exact issue labels, quote boundaries and array order. The post-hoc diagnostic
finds matching issue-label multisets in 79/90 synthetic and 4/6 realistic
base cases, and grounded quotes in 90/90 and 5/6. These diagnostics do not
replace the frozen exact metric or a human quality review.

Eight historical deterministic Microsoft Foundry evaluations cover all 512
saved base and base-repeat rows, with matching local counts, no service errors/skips and
no recorded model usage ([3C receipt](../../evidence/lab03c/foundry-evaluation.json),
[3D receipt](../../evidence/lab03d/foundry-evaluation.json)). They verify saved
canonical ticket scores; they add no new inference or semantic judgment.
They do not cover the new tuned outputs. Paired confidence intervals remain
local. Track B portal navigation is
**UNVERIFIED**; these are API completion receipts
([saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)).

The review fixes changed local metadata hashes. A separate offline check
revalidated all 512 rows against the historical service results, requiring
unchanged datasets, projection code, cases, cached calls and counts
([3C revalidation](../../evidence/lab03c/service-revalidation.json),
[3D revalidation](../../evidence/lab03d/service-revalidation.json)). The original
service receipts remain intact. No new service evaluation, model call or
current portal check took place.

The historical [T9 validation](../../evidence/lab03c/validation.json) and
[T9 render receipt](../../evidence/lab03c/render-check.json) remain intact.
For the current participant path, use the T73 clean-venv receipts
([3C](../../evidence/lab03c/t73-clean-venv.json),
[3D](../../evidence/lab03d/t73-clean-venv.json)) and
[current rendered-scorecard check](../../evidence/lab03c/t73-render-check.json).
The notebooks now execute only offline checks and saved comparisons.

Before presenting a completed comparison, check the following evidence:

| Requirement | Where to check |
|---|---|
| Both test and realistic sets are reported | each run's `scorecard.md` and `summary.json` |
| Same frozen cases, prompts, options and rule version | both run manifests and comparison validation |
| Exact saved appetite answers held fixed in tuned/mixed 3D comparisons | `--appetite-source-run base`, source provenance and matching appetite call digests; base-repeat resamples separately |
| Same-model base and tuned versions, serving caveat | manifests and model notes |
| Metadata-referenced notice-flag recall in 3C | aggregate and per-flag recall, extra flags and precision for three US notice flags, vulnerability and regulator mention |
| Completeness and prompted appetite in 3D | case tickets and appetite agreement/invalid-output results |
| Paired 95% intervals | comparison output, per step and end to end |
| Priced decision for each step | evidence cost records and participant decision table |
| Training trace | Track B job receipts and curves from Labs 1 and 2 |
| Resource cleanup or named live consumer | `evidence/RESOURCES.md` |

The reference data's realistic split is agent-written, not human gold.
Report its result beside the synthetic result and show each sample size
([Track B pack limitations](../../data/packs/b-extract/README.md#known-limits)).

## Before participants arrive

1. Follow [Module 0](../../setup/README.md#2-create-a-python-environment)
   to install the pinned requirements and local harness in a clean `.venv`.
   Run both notebooks with their default offline settings and the rule tests
   in the guides. Keep the notebooks free of environment details.
2. Open each saved `base`, `tuned`, `tuned-extract-only` and `tuned-code-only`
   report. The participant walkthrough uses these answers without sign-in,
   a live baseline or a paid model call. Keep the historical `base-repeat`
   report as a separate sampling diagnostic.
3. Rebuild the mixed variants and paired comparisons with the commands in
   the guides. The composer verifies the saved source runs and keeps the
   unchanged step's exact answer. It is an offline replay of measured
   outputs, not another live end-to-end run. In 3D it also preserves the
   exact base appetite calls. Include the frozen simulated
   [receipt envelopes](../../data/workflow/complaint-ingress.json) in 3C's
   checked inputs.
4. A separate paid rerun is a build-operator option in the original Foundry
   resource only. Verify the retained Track B extractor and coder from Labs
   1 and 2 and give the new run a new name. Do not
   overwrite the measured `tuned` run or recreate the deleted baseline.
   Training stays outside the workshop slot
   (delivery plan (internal build note omitted)).
5. Restore the validated packaged base receipts before a build rerun, using
   the `--restore-run base` command below. For every later 3D tuned comparison,
   set `--appetite-source-run base`
   and retain the base appetite deployment provenance. This imports saved
   answers; it does not need a live appetite endpoint. Do not use the tuned
   coder as appetite or bypass a source mismatch by requesting fresh answers.
6. Record prices, the hosting allocation and review assumptions before a
   paid rerun. Separate the full-workflow cost scenario from newly purchased
   inference. Copied baseline and appetite tokens are not new spend.
7. Coordinate shared endpoints and expiry with their resource owners.
   Record paid work in [SPEND.md](../../evidence/SPEND.md); record deployments
   and cleanup in [RESOURCES.md](../../evidence/RESOURCES.md). Managed Compute
   uses hourly billing; the saved baseline's historical hosting remains part
   of its cost even after deletion
   ([Learn](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

**Optional original-build rerun only.** The commands below require the local,
git-ignored `.env` to point to the **same original Foundry resource endpoint**
used by the saved base requests. They are not a portable customer-project
recipe. A new project uses the default saved-evidence walkthrough above.
The request hashes bind the saved appetite answers to their original endpoint
and deployment; retaining only the deployment name does not reproduce that
request contract.

First restore the validated packaged base receipts into the local cache.
Then replace the new run name and hosting allocations with recorded values.
Keep the same prompts and frozen cases. The restore commands are offline;
the scoring commands purchase tuned inference only:

```powershell
$py = ".\.venv\Scripts\python.exe"
$extract = "fsi-lab01-b-extract-6a01"
$coder = "fsi-lab02-b-code-6a01"
$newRun = "tuned-build-rerun"
$hosting3c = "REPLACE_WITH_RECORDED_3C_HOSTING_ALLOCATION_USD"
$hosting3d = "REPLACE_WITH_RECORDED_3D_HOSTING_ALLOCATION_USD"
& $py -m labs.lab03_trackb.compose --lab 3c --restore-run base
& $py -m labs.lab03_trackb.compose --lab 3d --restore-run base
& $py -m labs.lab03_trackb.run score --lab 3c --run $newRun `
  --extract-deployment $extract --code-deployment $coder `
  --extract-price tuned --code-price tuned --hosting-usd $hosting3c `
  --status measured --concurrency 2
& $py -m labs.lab03_trackb.run score --lab 3d --run $newRun `
  --extract-deployment $extract --code-deployment $coder `
  --extract-price tuned --code-price tuned --hosting-usd $hosting3d `
  --appetite-deployment fsi-lab00-oss120b-b77a --appetite-price oss120b `
  --appetite-source-run base --status measured --concurrency 2
```

Use the baseline's recorded untuned appetite identity even if its endpoint
has expired. Source validation checks that identity and the original resource
endpoint against the saved calls. If the `.env` endpoint differs, keep using
the saved paired evidence; do not change the archived request hashes.
Then compare `base` with the new run name, and compose its mixed variants
using `python -m labs.lab03_trackb.compose --lab 3c --base base --tuned $newRun`
(use `--lab 3d` for claims). Keep the rerun's artifacts separate from the
committed T73 results.

## Run of show

| Minutes | Lab 3C | Lab 3D |
|---|---|---|
| 0 to 10 | Locate extraction and coding in the pipeline; explain candidate notice flags | Separate intake assistance from claim outcomes; explain FNOL and submission |
| 10 to 20 | Offline checks; read one complaint and its evidence quotes | Offline checks; read one FNOL and one submission |
| 20 to 35 | Read base outputs; inspect a failed extraction with preserved flags | Read base outputs; inspect missing facts and source references |
| 35 to 45 | Read codes, queues and independent notice recall | Read codes, prompted appetite and simulated queues |
| 45 to 55 | Read paired comparison and price each step | Read paired comparison and price every model step |
| 55 to 60 | Self-check and cleanup handoff | Self-check and cleanup handoff |

Repeat with the other lab for the second hour, or let each room go deeper
while preserving equal Track A and Track B time
(workshop plan (internal build note omitted)).

## Talk track: complaints and clocks

"The code raises a possible notice. A person determines applicability.
Changing the predicted issue code cannot remove an existing notice flag."
The detector sees the original complaint and the scenario jurisdiction.
Expected flags in the data metadata are for evaluation only. Check recall
against those separate labels as well as preservation through routing.
Also show extra flags and precision. The synthetic cases share generator
templates and were visible during rule development, so their recall is a
diagnostic. It is not an untouched natural-language generalization result.
The first base pass recalls all seven realistic reference flags, with four
extra flags: precision is 7/11, or 63.6%, beside 89.6% on the synthetic test
split ([scorecard](../../evidence/lab03c/scorecard.md)). Do not headline the
100% recall without the precision, denominators and development limitations.
The tuned pass also retains all 86 synthetic and seven realistic reference
flags. It has nine synthetic extra flags, giving 90.5% precision, and the
same four realistic extra flags. Neither extraction nor coding suppresses
a source-detected escalation flag.

The source complaint does not provide a verified mailroom receipt. A separate
frozen, simulated CRM envelope provides one for the workflow exercise. The
[generator](../../labs/lab03_trackb/ingress.py) uses the case ID without gold
answers. This is an explicit teaching fixture, not a date inferred from a
letter. A missing envelope or date still produces UNKNOWN and `CLOCK_UNKNOWN`.
An internal reminder or outer cap is not a statutory due date. Missing bank
calendar, billing-cycle and applicability facts remain visible review work.
Discuss conditions and exceptions using the primary rule text:
[Reg E, 12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/),
[Reg Z, 12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
and [Reg X, 12 CFR 1024.35](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/).

The UK lane uses an [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)
category slice. Do not teach that slice as a universal response clock.
All 80 product/issue name checks across the 40 selected pairs match their
cited primary pages after whitespace and dash normalization
([source verification](../../evidence/lab03c/fca-source-verification.json)).
The category names are sourced; the product-to-issue pairings and cues are
workshop choices.
UK clock applicability is UNVERIFIED here and stays with the reviewer. A
fully correct product code does not compensate for a missed notice flag.
The deterministic acknowledgement draft is unsent and requires human review.
It must not promise refunds, outcomes or deadlines that were not verified.

## Talk track: completeness, source references and appetite

"A complete intake packet is ready for someone to review. It does not mean
the claim is covered, anyone is liable or a payment is approved."
Completeness is fixed code. A model can propose a peril or line of business;
the downstream human decisions remain outside the exercise
(scope (internal build note omitted)).
The frozen mapping is FNOL to peril and submission to line of business.
FNOL has no line-of-business target in this pack; do not invent that result.

Fixed completeness rules still depend on model-extracted facts. The saved
base run missed `COMPLETENESS_REVIEW` for `b-extract-test-0005`,
`b-extract-test-0155` and `b-extract-realistic-0014`: in each, the extractor
supplied a numeric `largest_single_loss` where the reference was UNKNOWN.
All three reached human review, but none reached the intake-exception queue
([saved base cases](../../evidence/lab03d/base/cases.jsonl)). Show these two
synthetic misses beside the one realistic miss. An unsupported value can prevent
a missing-field rule from firing even when the rule itself is fixed code.
The tuned run still misses one of 13 synthetic flags and has one extra
flag. It retains all five realistic flags but adds two extra flags
([tuned summary](../../evidence/lab03d/tuned/summary.json)). Better aggregate
ticket accuracy does not remove this completeness limitation.

The FNOL schema includes one `page_ref`, checked against the source. The
submission schema has no model-produced page references. The FNOL check
locates the loss date on the referenced page; inspect its evidence metric
separately from field and schema accuracy. Literal source
spans help locate some stated values but do not prove full field grounding,
especially for derived totals
([FNOL schema](../../data/schemas/b-extract.fnol.schema.json),
[submission schema](../../data/schemas/b-extract.submission.schema.json)).
Do not present this as a complete document-grounding solution. The pack's
`kyc_loan` items remain in Lab 1 and are excluded from both workflow labs.

The appetite prompt in `labs/lab03d_claims/appetite.py` is an original
synthetic workshop guideline. Its thresholds are teaching choices, not an
insurer's policy. Its only recommendation labels are `request_information`,
`refer` and `manual_review`. A deterministic reference evaluator lets us
measure the prompted model's agreement. Holding its model and prompt fixed
does not freeze the answers: base-repeat recommendation agreement is 88%
over 75 synthetic submissions and 40% over five realistic submissions
([repeat report](../../evidence/lab03d/repeat-diagnostic/scorecard.md)). This
is stability, not accuracy. The base realistic `refer` recall is 0/1 even
though aggregate recommendation accuracy is 4/5
([base metrics](../../evidence/lab03d/base/summary.json)). Show per-class counts.

The tuned/mixed comparisons import the exact saved base appetite calls,
after request, case and deployment-provenance checks. This keeps advisory
sampling noise out of the extractor/coder comparison. The
[offline reuse check](../../evidence/lab03d/appetite-reuse-validation.json)
reused 80 calls with no new inference. Reused token/latency figures describe
a complete-workflow serving scenario, not another paid appetite run.
Appetite never becomes a fine-tuning target
(plan (internal build note omitted)).

## Explain the scorecard without overselling it

- A paired 95% interval entirely above zero supports an improvement on that
  measured metric. Entirely below zero is a regression. An interval that
  includes zero means "no significant difference"
  (evidence standard (internal build note omitted)).
- Serving-stack and model-version differences remain a caveat even with
  identical prompts and data ([baseline qualification](../../evidence/lab00/research.md)).
  This baseline uses catalog version 10 on Managed Compute; W5 training uses
  version 11, and its tuned serving route differs. Weight/serving equivalence
  remains UNVERIFIED ([lifecycle receipt](../../evidence/lab03c/managed-base-deployment.json)).
- A straight-through rate means intake preparation at the stated precision,
  never permission to bypass legal or insurance decisions. Escalation and
  unknown information can keep every case in human review.
- Review minutes are assumptions until timed. Cost per accepted case may
  assume a reviewer corrects all reviewed errors; state that assumption.
  Include every model step, hosting allocation and review labour.
- No measured tuning gain reduced review work here. 3C's straight-through
  gate is unjudged because it has fewer than 30 eligible cases. 3D's synthetic
  gate fails the 95% target, leaving straight-through rate at 0%; its realistic
  gate is unjudged. Review remains an assumed eight minutes per complaint and
  ten minutes per claim or submission in every variant
  ([3C costs](../../evidence/lab03c/cost_latency.md),
  [3D costs](../../evidence/lab03d/cost_latency.md)).
- Compare the priced variants using the report's common scenario: 10,000
  cases per day and 24 hours of retention for every arm. A mixed arm pays
  for the whole Managed Compute base and one tuned deployment. Do not halve
  the GPU cost simply because only one model step uses it. These estimates
  are separate from actual evaluation spend and the original busy-window
  allocations ([3C costs](../../evidence/lab03c/cost_latency.md),
  [3D costs](../../evidence/lab03d/cost_latency.md)).
- Do not claim break-even without the run's recorded prices, measured hosting
  and stated workload. Check rates before delivery
  ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management),
  [recorded rate card](../../evidence/lab00/prices.json)).

## Failure handling

| Symptom | Action |
|---|---|
| The tuned endpoint is unavailable | Use the saved paired results. A new inference run is unavailable; the recorded comparison remains measured. |
| An oracle run has a failed notice or rule check | Stop the claim of rule correctness; inspect the independent expected flag and raw text. |
| 429 or rate-limit error | Lower concurrency and resume the identical run; retain failed-call evidence. |
| Deployment not found | Verify the supplied name and its resource receipt. Read saved evidence while the owner checks it. |
| Frozen-data or comparison mismatch | Resolve the differing cases, prompts, rules or settings; use a new run name for a changed request. |
| Clock values are UNKNOWN | Check the frozen simulated receipt envelope and required calendar/applicability facts; never infer receipt from the letter date. |
| Appetite output says accept, deny, cover or pay | Treat it as invalid and keep human review. Inspect the schema and prompt. |
| Appetite-source comparison fails | Preserve the source run and digest. Resolve changed requests, cases or provenance; do not silently resample appetite for a tuned/mixed comparison. |
| A cost is unavailable | Supply the right price route and documented hosting allocation. Never replace unknown cost with zero. |
| Page evidence is unavailable | Show the original input and the frozen-schema limit; do not invent a reference. |

## Self-check answers and cleanup handoff

3C: a code cannot clear a notice flag; the simulated frozen receipt is
separate from the complaint date; an interval including zero means no
significant difference. Synthetic notice recall is a diagnostic after rule
development, not independent language-generalization evidence.

3D: a complete FNOL is not an approved claim; appetite stays prompted and
evaluated; a literal source span is not full model-produced page grounding.

The default offline walkthrough and notebooks create no cloud resources,
buy no inference and require no deletion receipt or new spend/resource
ledger entries. Keep their local evidence files.

For the separate paid build rerun only, the named resource owner deletes
unneeded deployments after the final consumer finishes, records the receipt
and reconciles spend. Retained resources need an owner, an explicit remaining
consumer and an expiry
(lifecycle rules (internal build note omitted)).

The T9 baseline `fsi-lab03-base-mc9a` is already deleted. Confirmed lifetime
hosting plus appetite tokens totals an estimated **USD 2.8107304914**; it is
not an invoice ([cost allocation](../../evidence/lab03c/cost-allocation.json)).
Use the saved evidence without recreating that endpoint for a walkthrough.
The four historical evaluation definitions and eight evaluation runs are
retained until **2026-12-17T06:12:00Z**. Their owner must
delete only the receipt-recorded IDs, confirm absence and update the
[resource register](../../evidence/RESOURCES.md). Follow the
scoped evaluation cleanup instructions (internal build note omitted).

## Sources

- Workshop plan (internal build note omitted)
- [Lab 3C participant guide](../labs/lab03c.md)
- [Lab 3D participant guide](../labs/lab03d.md)
- [Track B extraction data](../../data/packs/b-extract/README.md)
- [Frozen simulated complaint ingress](../../data/workflow/complaint-ingress.json)
- [Ingress generator](../../labs/lab03_trackb/ingress.py)
- [Regulation E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [Regulation Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [Regulation X](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/)
- [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)
- [Learn: gpt-oss deployment options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Learn: Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Learn: fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Build checks](../../evidence/CHECKS.md)
- [FCA category verification receipt](../../evidence/lab03c/fca-source-verification.json)
- [Lab 3C paired report](../../evidence/lab03c/scorecard.md)
- [Lab 3D paired report](../../evidence/lab03d/scorecard.md)
- [Lab 3D saved base cases](../../evidence/lab03d/base/cases.jsonl)
- [Complaint exact-match interpretation](../../evidence/lab03c/INTERPRETATION.md)
- [Independent appetite repeatability](../../evidence/lab03d/repeat-diagnostic/scorecard.md)
- [Lab 3C saved-response service receipt](../../evidence/lab03c/foundry-evaluation.json)
- [Lab 3D saved-response service receipt](../../evidence/lab03d/foundry-evaluation.json)
- [Lab 3C local service revalidation](../../evidence/lab03c/service-revalidation.json)
- [Lab 3D local service revalidation](../../evidence/lab03d/service-revalidation.json)
- [Microsoft Foundry saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)
- [Historical T9 test and notebook validation](../../evidence/lab03c/validation.json)
- [T73 clean-venv validation](../../evidence/lab03c/t73-clean-venv.json)
- [T73 scorecard rendering](../../evidence/lab03c/t73-render-check.json)
- [Lifetime and cost reconciliation](../../evidence/lab03c/cost-allocation.json)
