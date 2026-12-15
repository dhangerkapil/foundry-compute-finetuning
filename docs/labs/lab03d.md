# Lab 3D: Claims and submission intake (Track B)

Allow 60 minutes. Use the Track B extractor and coder to prepare two kinds
of review ticket: a first notice of loss (FNOL) and a commercial submission.
An FNOL reports an event. A submission asks a reviewer to consider an
insurance risk. The workflow organizes documents and proposed codes;
coverage, liability and payment decisions remain outside the lab
(workshop scope (internal build note omitted)).

**Paired round-1 results are measured.** Exact ticket agreement rose from
73/150 to 129/150 on synthetic cases, with a paired 95% interval of
28.7 to 46.0 percentage points. It stayed at 5/10 on the realistic stand-ins;
their interval is -40.0 to 40.0 percentage points, so that split shows
**no significant difference**. Do not carry the synthetic gain over to
realistic cases ([paired scorecard](../../evidence/lab03d/scorecard.md)).
The oracle remains a separate rule check with reference answers.

Open [the notebook](../../labs/lab03d_claims/lab03d.ipynb), or run these
commands from the repository root. The notebook and participant commands
run offline using saved answers. The facilitator notes cover a separate
live rerun.

The pipeline is: ingest; extract a JSON record; check completeness; propose a
peril or line-of-business code; route a ticket for human review. Submissions
also receive a separately evaluated **prompted appetite recommendation**.
Here appetite means an original workshop guideline about which reviewer
should examine the case or what information is missing. It is not a decision
to accept, decline, price or pay for a risk.

## Learn

### Why this matters in financial services

Claims and underwriting teams receive loss reports and broker submissions in
many layouts. Before a person can act, someone must find the key facts, spot
what is missing and send the case to the right reviewer. That intake work is
repetitive and error-prone. A model can prepare it. A person still makes
every coverage, liability, pricing and payment decision.

### How the pipeline works

Two steps call a model and can be fine-tuned: extraction and coding. The
completeness, source-evidence and queue steps are fixed code in
[labs/lab03d_claims/rules.py](../../labs/lab03d_claims/rules.py). The appetite
step is a prompted, untuned model call defined in
[labs/lab03d_claims/appetite.py](../../labs/lab03d_claims/appetite.py). The
runner in [labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py) joins
the steps and scores them.

```mermaid
flowchart LR
  I[FNOL or submission<br/>frozen Track B case] --> X[Extract JSON record<br/>model, can be tuned]
  X --> R[Completeness and source checks<br/>rules.py, fixed code]
  I --> C[Peril or line-of-business code<br/>model, can be tuned]
  I --> A[Appetite recommendation<br/>prompted untuned model<br/>submissions only]
  R --> T[Review ticket<br/>queue, flags, reasons]
  C --> T
  A --> T
  T --> H[Person decides<br/>coverage, liability, payment]
```

The appetite answer can only add review reasons. It cannot clear a rule
flag or approve a case
([appetite.py](../../labs/lab03d_claims/appetite.py)).

### Design choices and trade-offs

- **Completeness is checked by fixed code, not by the model.** The function
  `completeness()` in [rules.py](../../labs/lab03d_claims/rules.py) lists
  missing required facts and contradictions, and unit tests cover it.
  Rejected: asking the model whether a case is complete, because a model
  answer cannot be unit-tested against the required-field list.
- **Missing facts stay UNKNOWN.** Rejected: filling gaps from the case
  metadata, because the metadata is the scoring reference, not evidence the
  model is allowed to see.
- **The appetite step stays a fixed prompt on an untuned model.** Rejected:
  fine-tuning the appetite step, because its guideline is an original teaching
  assumption, and the lab measures it separately rather than training on it.
- **The tuned comparison reuses the exact saved base appetite answers.**
  Rejected: requesting fresh appetite answers for each run, because new samples
  could change the ticket score and hide or invent an extractor or coder
  difference. Also rejected: substituting the deterministic reference
  evaluator, because it would replace a real model call.
- **Source evidence uses literal spans only.** Rejected: assigning page
  numbers to derived totals and counts, because they have no literal span in
  the source text ([rules.py](../../labs/lab03d_claims/rules.py)).
- **Every case goes to a person.** Rejected: auto-approving a complete case,
  because completeness only prepares intake work.

### What good looks like and how it is measured

Good means more tickets match the reference end to end, no missing fact is
silently cleared, and no ticket decides an insurance outcome. The lab
measures exact extraction, coding accuracy, review-flag recall, exact ticket
agreement and appetite agreement. Each before-and-after gain needs a paired
95% interval above zero. Read the realistic split beside the synthetic split
([paired scorecard](../../evidence/lab03d/scorecard.md)).

### Time and cost

Allow 60 minutes. The participant steps read saved runs and rebuild mixed
variants locally. They make no model calls and need no new spend. Live
reruns are a facilitator task and are priced in step 8
([cost assumptions](../../evidence/lab03d/cost_latency.md)). The sources
for this lab are listed at the end of the page.

### Round 3 time-boxed outcome

The earlier measured workflow evidence above remains unchanged. The
round-3 workflow rerun is **not completed (time-boxed)**. Validation and
model selection remained incomplete. Across the workflow scope, independent
joint reference answers also had unresolved gaps. No round-3 end-to-end or
step-level paired intervals were produced. Do not infer a round-3
straight-through gain
([time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md)).

The round-3 claims design adds supporting documents, location rows and
individual loss rows. The intended workflow must reconcile the rows and
their totals before deciding which intake checks need review. The earlier
measured run does not test that new packet contract
(packet specification (internal build note omitted)).

| Round | Evidence for this workflow |
|---|---|
| 1 | [Measured claims workflow](../../evidence/lab03d/README.md), with its synthetic and realistic limits |
| 2 | [Pattern-model results](../../evidence/round2/scorecard.md); these do not establish a new end-to-end workflow result |
| 3 | [Not completed (time-boxed)](../../evidence/round3/TIMEBOXED-RESULTS.md); no paired workflow gain |

Allow five minutes to read the final report offline. No model call or cloud
resource is needed for that reading step.

## Do

Each step names the file and function it runs. The
[Lab 3D notebook](../../labs/lab03d_claims/lab03d.ipynb) runs the same steps
in its numbered sections.

### 1. Check the workflow offline

**Do this.** Complete [Module 0](../../setup/README.md), then run the rule
tests in [labs/lab03d_claims/tests](../../labs/lab03d_claims/tests/test_rules.py)
and the oracle run. The second command calls `main()` and then `score()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **3. Run the offline oracle**.

```powershell
.\.venv\Scripts\python.exe -m pytest labs/lab03d_claims/tests -q
.\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3d --run oracle --oracle
```

**You should see.** Passing checks and separate results for test and realistic
cases. Read [evidence/lab03d/oracle/scorecard.md](../../evidence/lab03d/oracle/scorecard.md)
and [summary.json](../../evidence/lab03d/oracle/summary.json).

**What just happened.** The oracle supplied saved reference records and
codes. Rule tests cover incomplete and inconsistent inputs, allowed codes,
source evidence and appetite outputs. No model inference was purchased.

**If it goes wrong.** Use the repository `.venv` and run from its root. If a
frozen-file check fails, resolve the changed data or prompt before scoring;
do not overwrite the expected hashes to bypass the check.

### 2. Ingest an FNOL and a submission

**Do this.** Open [data/packs/b-extract/test.jsonl](../../data/packs/b-extract/test.jsonl)
and its matching [test.meta.jsonl](../../data/packs/b-extract/test.meta.jsonl).
Read one `fnol` item and submission `b-extract-test-0000`. Then inspect the
two extraction schemas,
[b-extract.fnol.schema.json](../../data/schemas/b-extract.fnol.schema.json) and
[b-extract.submission.schema.json](../../data/schemas/b-extract.submission.schema.json).
The runner loads these cases in `load_cases()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **2. Inspect the frozen data**.

**You should see.** FNOL fields include date and location of loss, injury
status and `page_ref`. Submission fields include the requested limit,
locations and reported losses. The workflow uses 75 FNOLs and 75 submissions
from the synthetic test split, plus five realistic stand-ins of each kind
([pack counts](../../data/packs/b-extract/README.md)).

**What just happened.** The workflow selected the correct schema and coding
task for each document. A **schema** defines required fields and their value
formats. UNKNOWN records missing information. The realistic cases are
agent-written stand-ins, **not human gold**
([provenance and limitations](../../data/packs/b-extract/README.md#known-limits)).
The pack's `kyc_loan` records remain part of Lab 1. They are excluded from
Labs 3C and 3D, which cover complaints, FNOLs and submissions only.

**If it goes wrong.** Do not fill missing fields from the metadata when
preparing a model request. The metadata is the scoring reference, not
additional evidence available to the model.

### 3. Read the saved base pipeline and appetite answers

**Do this.** Open the saved baseline
[scorecard](../../evidence/lab03d/base/scorecard.md) and its
[model manifest](../../evidence/lab03d/base/manifest.json). Both were written
by `score()` and `scorecard()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **5. Open the saved measured runs**. The baseline
endpoint has been deleted. The saved run includes its original prompted
appetite answers and costs:

```powershell
Get-Content evidence/lab03d/base/scorecard.md
Get-Content evidence/lab03d/base/manifest.json
```

**You should see.** Extraction and coding scores, ticket results and appetite
evaluation in `evidence/lab03d/base/`. Keep both data splits in the report.

**What just happened.** Two model steps read each case. The submission
appetite step read the fixed guideline and original submission text using
an untuned model. In our test subscription, the untuned gpt-oss-20b baseline used Managed Compute
([Build check V1](../../evidence/CHECKS.md),
[Learn: gpt-oss options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)).
This shows the model you can run without fine-tuning compared with the model
you run after fine-tuning. Tuned and mixed comparisons reuse the exact saved
base appetite answers, as described in step 7. Keeping only the appetite
model and prompt fixed would still allow fresh samples to change the ticket
score. Reading these records purchases no new inference.

**If it goes wrong.** Check that the evidence files came with your copy of
the repository. Preserve the original appetite records. Do not substitute
a deterministic reference answer or request a fresh appetite answer for
this comparison.

### 4. Read completeness and source evidence

**Do this.** Open [labs/lab03d_claims/rules.py](../../labs/lab03d_claims/rules.py)
and read three functions: `completeness()`, `source_references()` and
`build_ticket()`. Then inspect a complete case, one with UNKNOWN fields and
one with inconsistent values in the
[saved tickets](../../evidence/lab03d/base/cases.jsonl). The notebook
equivalent is section **4. Inspect a review ticket**.

**You should see.** Missing fields and contradictions become review reasons.
No absent value is silently replaced with zero or a favourable answer.
FNOL page references are checked against the source. An unavailable source
reference remains unavailable.

**What just happened.** Fixed code tested the extracted record before it was
used. The FNOL check looks for the stated loss date on the referenced page;
its evidence metric should be read separately from JSON validity. The frozen
FNOL schema has one `page_ref`; it does not provide a
separate model-generated citation for every field. The frozen submission
schema has **no model-produced page references**. Literal source spans can
help a reviewer locate stated values, but derived totals can lack a matching
literal span. This lab therefore does not prove full field-by-field page
grounding for submissions
([FNOL schema](../../data/schemas/b-extract.fnol.schema.json),
[submission schema](../../data/schemas/b-extract.submission.schema.json)).

**If it goes wrong.** Examine the original text and record the missing
evidence. Do not add a made-up page number or treat an ungrounded reference
as proof that the value is correct.

### 5. Evaluate coding and the appetite recommendation

**Do this.** Read the coding prompts
[b-code.peril.system.txt](../../data/prompts/b-code.peril.system.txt) and
[b-code.lob.system.txt](../../data/prompts/b-code.lob.system.txt), the
[appetite guideline](../../labs/lab03d_claims/appetite-guideline.md) and
[labs/lab03d_claims/appetite.py](../../labs/lab03d_claims/appetite.py). In
`appetite.py`, `reference()` builds the deterministic reference answer,
`evaluate()` compares a model answer with it, and `apply()` adds the answer's
review reasons to a ticket. Compare saved appetite answers in the
[saved base cases](../../evidence/lab03d/base/cases.jsonl) with the reference
recommendations.

**You should see.** The FNOL coder proposes a peril or cause of loss. The
submission coder proposes a line of business. Both use original workshop
taxonomies ([perils](../../data/taxonomies/perils.json),
[lines of business](../../data/taxonomies/lines_of_business.json)).
Appetite recommendations are limited to `request_information`, `refer` or
`manual_review`, with allowed reason codes. Every option requires a person.

**What just happened.** The fixed appetite prompt applied an original
teaching guideline. Its thresholds are assumptions for this synthetic
exercise, not an insurer's policy or a regulatory requirement. A deterministic
reference evaluator makes that prompt's agreement measurable. The reference
does not replace the model call. The appetite step stays prompted and
evaluated; it is not a fine-tuning target
(Lab 3D scope (internal build note omitted)).

**If it goes wrong.** Reject an output that contains an accept, deny, coverage
or payment decision. An invalid appetite answer adds review work; it cannot
clear a completeness flag or approve the case.

### 6. Inspect the simulated queues

**Do this.** Read `queue`, `reasons` and `ticket` for three cases in
[evidence/lab03d/base/cases.jsonl](../../evidence/lab03d/base/cases.jsonl).
The queue is chosen at the end of `build_ticket()` in
[labs/lab03d_claims/rules.py](../../labs/lab03d_claims/rules.py).

**You should see.** Proposed intake work for people, including requests for
missing information and specialist referral. No ticket instructs a payment
or decides coverage or liability.

**What just happened.** The pipeline assembled facts and suggestions for a
reviewer. A **straight-through case** can at most skip intake rework under
the reported precision gate. It never bypasses the person's insurance
decision. Review minutes are planning assumptions until actual reviews are
timed. The cost model's accepted-case count is not a count of paid claims.

In the saved base run, three submissions missed `COMPLETENESS_REVIEW`: two
synthetic cases and one realistic case. The extractor supplied a numeric
`largest_single_loss` where the reference was UNKNOWN, so the fixed rule
did not detect that missing fact. All three still entered human review,
but not the intake-exception queue. Fixed rules depend on the quality of
their extracted inputs ([saved cases](../../evidence/lab03d/base/cases.jsonl)).

**If it goes wrong.** Trace the review reason back to the extraction, code or
appetite output. Treat any automated claim outcome as a scope failure.

### 7. Compare the base and tuned extractor and coder

**Do this.** Recalculate the paired comparison from the saved answers. The
`compare` command calls `compare()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **6. Read the paired intervals**. This step needs no
live endpoint and buys no inference:

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m labs.lab03_trackb.run compare --lab 3d --before base --after tuned
Get-Content evidence/lab03d/examples.md
```

The tuned run used `--appetite-source-run base` to import the exact saved
base appetite calls. The source was a completed live run, not the oracle.
The [historical base-repeat report](../../evidence/lab03d/repeat-diagnostic/scorecard.md)
instead requested fresh appetite answers. Read its appetite agreement as a
sampling diagnostic, not as a tuning gain. Optional live tuned reruns are
for the original build resource, with their own run names and costs
([facilitator notes](../facilitator/lab03cd-notes.md#before-participants-arrive)).

**You should see.** Paired differences and 95% confidence intervals for
extraction, coding and end-to-end ticket correctness. The tuned manifest
records `appetite_source` with source run `base` and hashes of its saved
evidence and calls. Its appetite call digest matches the base's digest.
Read each realistic result beside its synthetic counterpart. Read errors
as well as wins.

Exact extraction rose from 85/150 to 142/150 on synthetic cases, while the
realistic result stayed at 5/10 with no significant difference. Coding rose
from 138/150 to 145/150, with a paired interval of 0.7 to 8.7 percentage
points, while remaining 10/10 on the realistic split. The tuned workflow
still misses one of 13 synthetic review flags; it retains all five realistic
flags and adds two extra flags. Fixed rules still depend on extracted facts
([step and flag results](../../evidence/lab03d/scorecard.md)).

**What just happened.** The comparison paired answers to the same frozen
cases. It held the actual appetite answers fixed, so new samples from the
untuned advisory model cannot create or hide the extractor/coder difference.
The runner checks the source cases, request hashes and appetite deployment
provenance before importing the original calls. It sends no new appetite
request for this variant. An interval entirely above zero supports improvement on that metric;
entirely below zero supports regression; otherwise report **no significant
difference** (evidence standard (internal build note omitted)).
The detailed [evidence manifest](../../evidence/lab03d/manifest.json) records
the model versions and serving qualification alongside this comparison.

**If it goes wrong.** Do not compare different cases, prompts, appetite
deployments, advisory call digests or rule versions as a tuning gain. An
appetite import mismatch must fail the run. Ask the facilitator for matching
saved runs; do not remove the source check to bypass it.

### 8. Price each step and decide

**Do this.** Compose two mixed variants from saved answers: tuned extractor
with base coder, then base extractor with tuned coder. Both retain the exact
base appetite answers. The first command calls `compose()` in
[labs/lab03_trackb/compose.py](../../labs/lab03_trackb/compose.py); the next
two call `compare()` in [labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py).
The notebook equivalent is section **7. Make the priced decision and clean up**.
The command rebuilds the tickets locally and makes no model call:

```powershell
& $py -m labs.lab03_trackb.compose --lab 3d --base base --tuned tuned
& $py -m labs.lab03_trackb.run compare --lab 3d --before base --after tuned-extract-only
& $py -m labs.lab03_trackb.run compare --lab 3d --before base --after tuned-code-only
```

Read the [priced decisions](../../evidence/lab03d/decision.md) and
[cost assumptions](../../evidence/lab03d/cost_latency.md), then fill in the
table for your workload. These mixed variants replay measured step outputs.
They are not additional live workflow runs.

| Step | Evidence to read | Cost to include | Decision |
|---|---|---|---|
| Ingest | correct case type and frozen inputs | local processing | keep checks / stop |
| Extract | per-field accuracy, validity, source evidence | tokens and hosting | keep prompt / add retrieval / tune extractor / stop |
| Completeness rules | missing and contradictory fields caught | local processing and review | retain deterministic checks; fix gaps |
| Code | allowed codes and accuracy by case type | tokens and hosting | keep prompt / add definitions / tune coder / stop |
| Appetite | recommendation and reason agreement, invalid outputs | prompted inference and review | keep prompt / revise guideline / stop; never tune here |
| Queue | ticket correctness, review minutes, cost per accepted case | reviewer time and all model steps | retain human review / stop |

**You should see.** Cost and quality for all model steps, including appetite.
Use the recorded price sources and the stated hosting allocation. Missing
cost information is not zero cost ([rate card](../../evidence/lab00/prices.json),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

Straight-through rate at the 95% precision target remains 0% on the synthetic
split. The realistic gate is unavailable because it has fewer than 30
eligible cases. Both runs therefore retain an assumed ten review minutes
per case. The cost report compares variants at a common assumed 10,000 cases
per day and 24-hour retention; this is a workload scenario, separate from
evaluation spend ([cost model](../../evidence/lab03d/cost_latency.md)).

**What just happened.** You priced a workflow choice. Better extraction can
still fail to reduce review work when an intake condition remains unresolved.
Hosting and labour assumptions can change the decision even if accuracy
does not change ([serving cost discussion](lab05.md)). When a variant reuses
appetite calls, their token counts and original latency describe a serving
scenario for the complete workflow. Importing those saved calls purchased
no new appetite inference; do not count that scenario cost as another paid run.

**If it goes wrong.** Leave the decision open when evidence or costs are
missing. Never infer insurance business value solely from the templated
synthetic split ([known limitations](../../data/packs/b-extract/README.md#known-limits)).

### 9. Clean up and self-check

**Do this.** Keep the saved answers in [evidence/lab03d](../../evidence/lab03d/README.md)
and notify the facilitator that the walkthrough is finished. These offline steps created no cloud resources and
bought no inference. They require no cloud deletion or new spend/resource
ledger entry.

**You should see.** Your local evidence remains available. No cloud deletion
receipt is expected from this participant walkthrough.

**What just happened.** You replayed the saved extraction, coding and appetite
answers without creating another hosted deployment.

**If it goes wrong.** Historical resource entries are not participant cleanup
instructions. For a separate paid build run, its recorded resource owner
handles expiry, deletion and logging
after the final consumer finishes
(workshop lifecycle rule (internal build note omitted)).

Three questions:

1. Is a complete FNOL an approved claim? **No. Completeness only prepares
   intake work; claim outcomes are outside the lab.**
2. Does the appetite guideline get fine-tuned? **No. It stays a fixed prompt
   on an untuned model and is evaluated separately.**
3. Does a literal source span prove every submission field has a page
   citation? **No. The frozen submission schema has no model-produced page
   references, and some derived values have no literal span.**

### 10. Read the round-3 workflow outcome

**Do this.** Read the Lab 3D row in the
[time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md). From the
repository root:

```powershell
Get-Content evidence/round3/TIMEBOXED-RESULTS.md
```

**You should see.** The round-3 workflow result is labelled
**not completed (time-boxed)**, with the reasons recorded.

**What just happened.** You kept the earlier measured comparison separate
from an unfinished evaluation of the new packets. Reading the report buys
no inference and creates no resource.

**If it goes wrong.** Do not relabel the earlier scorecard as round 3 or use
validation-only extractor and coder scores as an end-to-end workflow gain.

## Sources

- [Round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md) and packet specification (internal build note omitted).

- Workshop plan (internal build note omitted)
- [Track B extraction pack](../../data/packs/b-extract/README.md)
- [Track B coding pack](../../data/packs/b-code/README.md)
- [FNOL schema](../../data/schemas/b-extract.fnol.schema.json)
- [Submission schema](../../data/schemas/b-extract.submission.schema.json)
- [Perils, original workshop taxonomy](../../data/taxonomies/perils.json)
- [Lines of business, original workshop taxonomy](../../data/taxonomies/lines_of_business.json)
- [Learn: gpt-oss deployment options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Learn: fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Build checks](../../evidence/CHECKS.md)
- [Lab 3D evidence](../../evidence/lab03d/README.md)
- [Lab 3D saved base cases](../../evidence/lab03d/base/cases.jsonl)
