# Round-2 training and evaluation

The O20 milestone (internal build note omitted) compares one
validation-selected A-extract model and one validation-selected B-code model
with the untuned base. B selected one epoch, learning-rate multiplier 0.3,
high reasoning, 8,192 completion tokens and temperature 1. A selected one
epoch with the same multiplier and token limit, using medium reasoning.
A is **exploratory: failed pre-registered validation invalid-output gate (3/200)**.
It had no empty validation finals, but its invalid-output defect is not fixed.
See the [validation selections](../../evidence/round2/o20-selection.json)
and [round-2 scorecard](../../evidence/round2/scorecard.md).

## Learn

### What this experiment measures

A-extract turns payment descriptions, disputes and settlement messages into
structured fields. B-code maps insurance and complaint text to a defined
set of categories. These workshop tasks represent two useful financial
services patterns: extracting facts for a case and choosing the category
that routes it. A correct category or a valid JSON object is only part of
success. The facts must also match the source. The
[A-extract pack](../../data/packs/a-extract/README.md) and
[B-code pack](../../data/packs/b-code/README.md) describe the data, sources
and limits.

Round 2 asks whether a different training recipe and request setting can
reduce empty or invalid first answers and improve measured quality. It
uses the same frozen prompt and request settings for each base/tuned pair.
It keeps the original round-1 results beside the new measurement. Training
loss is supporting telemetry; it does not establish a held-out gain.
Measurement contract (internal build note omitted).

### How selection and measurement work

The [frozen recipe](../../evidence/round2/recipe.json) uses 2,400 training
records and 200 validation records per pilot pack. A-extract and B-code
were each trained for one, two and three epochs with learning-rate
multiplier 0.3. Validation compares medium and high reasoning, with 8,192
completion tokens, temperature 1 and one first answer per item. Keep every
attempted setting, including failed and rejected runs.

```mermaid
flowchart TD
    A[Training and validation] --> B[Select using validation only]
    B --> C[Freeze model, prompt, settings and evidence hashes]
    C --> D[Capture first final answers on held-out sets]
    D --> E[Score paired differences and report every result]
    E --> F[Delete hosts and confirm absence]
```

The [B capture plan](../../evidence/round2/scoped/t78-o20-20261213-b/plan.json)
declares `sealed-v2`, `realistic` and `test`, in that order. They contain
100 sealed-v2 items, 20 realistic items and 300 original synthetic test
items per pack. Each set compares the roles `base` and `round2`. Sealed
items are opened only by evaluation code for this workflow; selection
reads validation evidence. A has its own
[frozen choice and plan](../../evidence/round2/scoped/t78-o20-20261213-a/plan.json).
[B plan](../../evidence/round2/scoped/t78-o20-20261213-b/plan.json),
[dataset loader and sizes](evaluate.py).

### Design choices and their limits

Selection uses validation only. Test results cannot change a model,
prompt or setting. Each request contributes its first final answer. There
are no SDK retries to improve an answer and no substitution of reasoning
text for a missing final answer. Saved answers are reused. An unresolved
dispatch intent blocks replay because the service may already have
processed that request. [Capture contract](scoped_eval.py).

B finished independently while A3 was evaluated. B's held-out results
did not enter A's ranking. At the round-2 cutoff, the learning-rate
multiplier 0.1 fallback was deferred: **fallback not run under lead
instruction O20; carried into round 3 (T83)**. This milestone uses one
sample per item and makes no agreement-based auto-accept claim.
[O20 and Q64 scope](../../evidence/round2/o20-approval.json).
The later round-3 evaluation is **not completed (time-boxed)**. Its final
[results](../../evidence/round3/TIMEBOXED-RESULTS.md) record the completed
work and remaining gaps; the historical deferral is not a promise of a
future run.

In this Microsoft Foundry environment, the untuned base runs on Managed
Compute and the tuned models run serverless: the model you can run without
fine-tuning compared with the model you run after fine-tuning.
[Observed workshop route](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026),
[Managed Compute documentation](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed).
Weight identity and runtime equivalence remain **UNVERIFIED**. The paired
difference measures the served comparison; it does not isolate fine-tuning
from serving differences. Measurement limits (internal build note omitted).

### What good looks like

The extraction headline is field F1. It balances how many expected fields
were recovered against how many predicted fields were correct. The coding
headline is accuracy, the fraction of records with the expected output.
[Metric implementation](evaluate.py).

The original validation gate requires an invalid first-output rate strictly
below 1%: zero or one invalid result among 200 records. Empty final answers,
schema errors and request errors remain in that denominator. Request errors
and empty answers are also reported separately. Passing this gate does not
establish an improvement on unseen items.
[Selection rule](scoped_select.py), [frozen recipe](../../evidence/round2/recipe.json).

If every A candidate fails the gate, Q64 permits the registered validation
ranking to select A for exploratory measurement. Its result must say
`exploratory: failed pre-registered validation invalid-output gate (N/200)`,
using the selected candidate's actual count. This permission does not waive
the gate or establish that the output defect is fixed.
[Q64 decision](../../evidence/round2/o20-approval.json).

Invalid or empty outputs always count as wrong for exact match and business
metrics. Field F1 uses the unchanged pre-registered scorer: invalid and
empty answers stay in the denominator, and correctly parsed fields from
schema-invalid objects can still earn field credit. Apply the identical
primary scorer to validation selection and both held-out models. Report
empty and invalid rates beside every result.
[Q66 metric clarification](../../evidence/round2/o20-metric-clarification.json),
[primary scorer](evaluate.py).

A secondary **strict field-F1 sensitivity** assigns zero field credit to
schema-invalid records. It has its own paired 95% confidence interval and
never affects selection. Report any disagreement with the primary metric
in direction or significance plainly.
[Q66](../../evidence/round2/o20-metric-clarification.json),
[strict sensitivity scorer](scoped_sensitivity.py).

Report the tuned-minus-base difference with a paired 95% confidence
interval. An interval containing zero means **no significant difference**.
An incomplete or missing cell means **unmeasured**. Show realistic results
beside synthetic results, and keep round 1 visible. These small workshop
sets do not establish readiness for an operational decision.
Evidence standard (internal build note omitted),
[paired scoring](evaluate.py).

### Measured outcome

The [final scorecard](../../evidence/round2/scorecard.md) shows no significant
sealed-v2 extraction difference: field F1 0.9389 to 0.9479, paired delta
+0.0090 [-0.0145, +0.0294]. The 20-item realistic extraction result is
0.9169 to 0.9626, +0.0457 [+0.0026, +0.0950]. A remains exploratory and
has 4% invalid sealed outputs, despite zero empty final answers.

Coding accuracy is 83% to 92% on sealed-v2, +9 percentage points [+2, +17].
On the realistic set it is 90% to 85%, -5 points [-15, 0], **no significant
difference**. B has one sealed request error among 100 first attempts.
The primary and strict extraction sensitivity agree. Round-1 columns are
historical descriptions, not a paired round-2 gain over round 1. Current
synthetic tests, other packs, larger comparators and the agreement-based
auto-accept experiment remain unmeasured in this scoped round.
[Measured reports and limitations](../../evidence/round2/scorecard.md).

### Time and cost

Each selected tuned host and the shared Managed Compute base have a fixed
two-hour lifetime. This is a hosting limit, not a promise that all captures
will finish. The initial hosting bounds were USD 0.60 per tuned host and
USD 7.90 for the single-accelerator base, or USD 9.10 for three hosts.
Training and inference are additional. These are dated planning estimates,
not invoices. Record paid work in [SPEND.md](../../evidence/SPEND.md), and
record owners, deletion deadlines and cleanup in
[RESOURCES.md](../../evidence/RESOURCES.md).
[Hosting implementation](scoped_host.py),
[dated price card and caveats](../../evidence/lab00/prices.json).

## Do

Run commands from the repository root with the repository's `.venv`.
Paid work and long captures run as long-running jobs in a separate terminal that stays running, with a bounded runtime and saved receipts. Check the
current task and job state before dispatching anything. Both packs have completed 100 sealed and 20 realistic first answers per
role, and all temporary hosts are deleted. The capture commands below
document the completed jobs. Use the saved reports for this exercise;
a new experiment needs its own approved freeze and hosting lifecycle.

### 1. Inspect validation-only selection

**Do this:** Run [`scoped_select.build`](scoped_select.py#L139) in preview
mode. This reads saved validation evidence without publishing a selection
or making an inference call.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_select --packs b-code --preview
```

**You should see:** B's attempted settings and the selected candidate
`b-code-e1-lr03-high-8192`. Its validation receipt records zero invalid and
zero empty answers among 200 items. This is validation evidence, not a
held-out gain. [Saved selection](../../evidence/round2/o20-b-code-selection.json).

**What just happened:** The selector checked the frozen validation inputs
and applied the invalid-output gate, primary metric and registered
tie-breaks. A's separate frozen choice is one epoch with medium reasoning;
its 3/200 invalid outputs fail the gate and make it exploratory.

**If it goes wrong:** Preserve the error and the original receipts. A
missing or changed input needs reconciliation. Do not fill a missing run
with a test-set score or remove an unsuccessful candidate.

### 2. Check the existing measurement freeze

**Do this:** Use [`scoped_eval.freeze`](scoped_eval.py#L197) to recheck B's
existing freeze. The owner uses [`o20_plan.main`](o20_plan.py#L15) to build
an independently selected pack's plan before its first capture.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_eval freeze --plan evidence/round2/scoped/t78-o20-20261213-b/plan.json
```

**You should see:** The same plan hash as the saved freeze. The plan binds
selection, prompts, datasets, scoring and capture code, deployment
identities and original deletion deadlines.

**What just happened:** The check established which inputs a capture may
use. It did not change selection or renew a host's lifetime.

**If it goes wrong:** Stop that capture path and record the mismatch. Do
not edit a pinned source, change the freeze or create a new identifier to
bypass the error. A's saved plan was built after its own validation choice.

### 3. Capture one first answer per item

**Do this:** The capture owner runs [`scoped_eval.capture`](scoped_eval.py#L296)
through durable jobs. These are the two sealed-v2 entry points for B.
Do not run them while J942/J943 or a successor already owns the same work.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_eval capture --plan evidence/round2/scoped/t78-o20-20261213-b/plan.json --pack b-code --role base --split sealed-v2 --concurrency 4
.venv\Scripts\python.exe -m labs.round2.scoped_eval capture --plan evidence/round2/scoped/t78-o20-20261213-b/plan.json --pack b-code --role round2 --split sealed-v2 --concurrency 4
```

After sealed-v2, both roles completed `realistic`. The declared `test`
cells were not captured in this scoped measurement and remain unmeasured.
A uses its own frozen plan and selected request settings.

**You should see:** Saved raw responses and a result for each completed
role/set cell under `evidence/round2/scoped/<plan-id>/`. Sealed-v2 has 100
records for each role; realistic has 20 and test has 300.

**What just happened:** Each role answered the same items with matched
prompts and settings. Existing saved answers were reused. An empty or
invalid final answer remains part of the result.

**If it goes wrong:** Preserve partial work and pending dispatch intents.
A pending intent requires reconciliation before another request. Do not
retry to obtain a better answer or extend the original host deadline.

### 4. Recompute and present paired results

**Do this:** After capture, run [`scoped_eval.report`](scoped_eval.py#L372)
on the saved answers. Use a fresh output path if an earlier partial report
already exists; reports are immutable.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_eval report --plan evidence/round2/scoped/t78-o20-20261213-b/plan.json --output evidence/round2/scoped/t78-o20-20261213-b/report.json
```

Render B's report with [`scoped_report.write`](scoped_report.py). The final
combined scorecard can instead use `--bundle <presentation-manifest>` to
join independently frozen reports without changing their capture plans.
Markdown outputs must stay under `evidence/round2/`.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_report --report evidence/round2/scoped/t78-o20-20261213-b/report.json --plan evidence/round2/scoped/t78-o20-20261213-b/plan.json --selection evidence/round2/o20-b-code-selection.json --output evidence/round2/b-code-scorecard.md
```

For A, rebuild the reporting-only sensitivity from its saved captures
with [`scoped_sensitivity.write`](scoped_sensitivity.py). Then regenerate
the final combined page using the immutable presentation bundle.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_sensitivity --plan evidence/round2/scoped/t78-o20-20261213-a/plan.json --output evidence/round2/o20-a-strict-sensitivity.json --clarification evidence/round2/o20-metric-clarification.json
.venv\Scripts\python.exe -m labs.round2.scoped_report --bundle evidence/round2/o20-report-bundle.json --output evidence/round2/scorecard.md
```

**You should see:** Paired results for complete cells and `unmeasured` for
missing comparisons. The Markdown keeps historical round-1 results beside
round 2. The A presentation also includes the strict-F1 sensitivity row,
its paired interval and any disagreement with the primary result.

**What just happened:** Reporting recomputed scores from saved first
answers without loading held-out datasets or making inference requests.
The sensitivity is reporting only and cannot alter selection.

**If it goes wrong:** Keep the earlier report and its hash. Resolve a raw
response or scorer mismatch before presenting a number. Never turn a
missing cell into zero or call an interval containing zero an improvement.

### 5. Delete hosts and verify absence

**Do this:** Once no remaining capture needs a host, use
[`scoped_host.main`](scoped_host.py#L302) to request cleanup. Keep each
hosting owner alive through cleanup. The shared base remains needed until
both packs finish their base captures.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_host request-stop --pack b-code
.venv\Scripts\python.exe -m labs.round2.scoped_host request-stop --pack base
```

Use `--pack a-extract` when A's captures finish.

**You should see:** Terminal cleanup receipts under
`evidence/round2/scoped-hosting/`, with a confirmed absence observation,
and corresponding resource-ledger updates. A stop request alone is not a
deletion receipt.

**What just happened:** The hosting owner checked the exact deployment
identity, deleted the resource and confirmed it was absent.
[Cleanup implementation](scoped_host.py#L115).

**If it goes wrong:** If the owner has stopped or cleanup is unconfirmed,
run the existing emergency `delete --pack <pack>` entry point through a
durable job. Preserve the failure and require an absence receipt before
marking cleanup complete. Do not create a replacement host under the same
measurement intent.

## Historical full-scope workflow

The original implementation plan (internal build note omitted) and
original evaluation plan (internal build note omitted) describe a
broader experiment: four packs, five model roles, three evaluation sets
and two-sample agreement calibration. O20/Q64 narrowed this milestone to
the two pilot packs, each compared with the untuned base. The broader
workflow remains historical context and is not a prerequisite for the
current scoped capture.
[Scope decision](../../evidence/round2/o20-approval.json).

The original components remain available for that broader design:

| Component | Historical purpose |
|---|---|
| [`final_serving`](final_serving.py) | Admit the selected artifacts with the broader serving plan and cleanup coverage |
| [`freeze_eval`](freeze_eval.py) | Require all 20 two-sample validation calibration cells before the broader held-out evaluation |
| [`capture.FrozenServerlessCapture`](capture.py) | Capture against the original multi-model freeze and lifecycle bindings |
| [`report`](report.py) | Require the five-role matrix across three sets and compare all four reference roles |

Keep unsuccessful runs, rejected candidates and earlier no-dispatch
failures. The historical recovery receipts and training reports remain
evidence of what happened; they are not held-out quality results. Do not
re-run the original pilot queue or launch additional training to finish
O20. Its deliverable is the honest scoped scorecard with cleanup receipts.
Current measurement plan (internal build note omitted).

## Sources

- [Round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md).
- Workshop plan and evidence standard (internal build note omitted).
- Current scoped measurement contract (internal build note omitted).
- [O20 instruction](../../evidence/round2/o20-instruction.json), [Q64 scope decision](../../evidence/round2/o20-approval.json) and [Q66 metric clarification](../../evidence/round2/o20-metric-clarification.json).
- [Frozen training recipe](../../evidence/round2/recipe.json) and [B validation selection](../../evidence/round2/o20-b-code-selection.json).
- [B frozen capture plan](../../evidence/round2/scoped/t78-o20-20261213-b/plan.json).
- Original implementation (internal build note omitted) and original evaluation design (internal build note omitted).
- [Primary scoring and paired intervals](evaluate.py), [scoped capture and reporting](scoped_eval.py), [strict-F1 sensitivity](scoped_sensitivity.py) and [hosting lifecycle](scoped_host.py).
- [Managed Compute deployment in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed).
- [Observed base-serving route](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026) and [dated price card](../../evidence/lab00/prices.json).
