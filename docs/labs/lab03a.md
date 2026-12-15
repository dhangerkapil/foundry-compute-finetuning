# Lab 3A: Dispute intake workflow (Track A)

Allow 60 minutes (half of the 120-minute Lab 3 slot; Lab 3B takes the other half).
This lab puts the Lab 1 **extractor** and the Lab 2 **coder** into a card dispute
intake pipeline. You will see which steps a model does, which steps fixed rules
do, and which decisions always stay with a person. Then you price each step and
decide whether tuning it is worth the money (workshop plan (internal build note omitted)).

**Build status (11 December 2026): MEASURED, BASE AND TUNED.** The saved
`base` run uses the untuned gpt-oss-20b on Managed Compute for both model
steps, because the untuned model cannot be deployed serverless in this
subscription ([Build check V1](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). So the comparison is
the model you can run without fine-tuning against the model you run after
fine-tuning. The saved `tuned` run uses the tuned extractor and coder from
Labs 1 and 2, on the same frozen cases with the same prompts. On the
synthetic test set the tuned extractor improves all-fields exact match by
31.4 points (95% interval +19.6 to +43.1). Critical fields, code accuracy and
ticket correctness show no significant difference, and every interval on the
7 realistic cases includes zero. Straight-through stays at 0%. An earlier run
with the untuned gpt-oss-120b as a prompted stand-in is kept for reference only
([evidence](../../evidence/lab03a/README.md)).

Work through [the Lab 3A notebook](../../labs/lab03a_disputes/lab03a_dispute_intake.ipynb) or run the commands below from a terminal. The notebook runs the same commands; its cloud cells stay off until you set `LIVE = True`.

## Learn

### Why this matters in financial services

A card dispute starts a regulatory clock. Under Regulation E or Regulation Z,
the bank must investigate and resolve the error within set time limits. Intake
analysts spend time reading letters, finding dates and amounts, and choosing
a category before an investigator can start. A model can prepare that file.
The deadlines and the outcome must stay with fixed rules and a person.

### The pipeline in one picture

```mermaid
flowchart LR
  B[Dispute bundle] --> I[1 Ingest<br/>statement date from<br/>bank systems]
  I --> X[2 Extract, model<br/>12 fields as JSON<br/>UNKNOWN if missing]
  X --> R[3 Rules, fixed code<br/>Reg E or Reg Z clocks<br/>evidence checklist]
  I --> C[4 Code, model<br/>dispute category<br/>or UNKNOWN]
  C --> R
  R --> Q[5 Review queue, people<br/>clocks, flags,<br/>checklist, owner]
```

The rules live in
[labs/lab03a_disputes/rules.py](../../labs/lab03a_disputes/rules.py). The
runner that calls the models and scores each step is
[labs/lab03_common/run.py](../../labs/lab03_common/run.py), with shared step
code in [labs/lab03_common/workflow.py](../../labs/lab03_common/workflow.py).

The two model steps are the ones you can fine-tune. The rules and the review
queue never change with tuning. Nothing in this pipeline credits an account,
refunds money, files a chargeback or denies a claim. Those decisions stay with
an investigator (plan guardrails (internal build note omitted)).

Terms used in this lab:

- **Straight-through case:** a case the pipeline prepares fully, so the intake
  analyst only confirms it. In this lab, a case goes straight through only if
  the extraction is valid, the clock inputs are known, the code is a valid
  label that fits the card type and the customer's story, and no escalation
  flag is raised.
- **Precision of the gate:** of the cases that went straight through, the share
  whose ticket was correct end to end: every critical fact in the extraction
  (transaction date, amount, notice date, card type, claimed issue and
  merchant), the category code, and the whole derived ticket (queue,
  regulation, clocks, flags and evidence requests) match the gold answer.
- **Straight-through rate at fixed precision:** the share of cases that go
  straight through, counted only if the gate meets a precision target fixed in
  advance (95% here). If the gate misses the target, every case goes to a
  person and the rate is 0%. With fewer than 30 straight-through cases the
  precision cannot be judged, so every case goes to a person and the rate
  shows as "not judged".
- **Escalation flag:** a reason a person must look, such as a late notice or
  suspected fraud. A flag may never be suppressed. An unknown input raises a
  flag rather than clearing one.

### Design choices and trade-offs

- **Fixed code sets the clocks.** `clocks()` and `regulation_for()` in
  [rules.py](../../labs/lab03a_disputes/rules.py) compute the deadlines from
  the extracted dates, card type and category. Rejected: asking the model for
  the deadlines, because a deadline must be reproducible and traceable to a
  regulation paragraph. The model only supplies the inputs.
- **Bank-system facts come from ingest.** Rejected: letting the model guess
  the statement date, because the bank already knows it and a guess could
  move a legal deadline.
- **An invalid record goes to manual intake.** Rejected: passing a partial
  record to the rules, because an unknown input must raise a flag such as
  `CLOCK_UNKNOWN`, never clear one.
- **The shorter deadline is the default.** Rejected: giving 90 days when the
  merchant or category is unknown, because the earlier deadline is the safe
  choice.
- **Mixed runs measure each model step on its own.** Rejected: comparing only
  the full base and full tuned pipelines, because that cannot show which step
  caused a change.
- **Straight-through counts only when the gate meets 95% precision.**
  Rejected: reporting the raw straight-through share, because a gate that is
  often wrong would look like a saving.

### What good looks like and how it is measured

Good means more correct end-to-end tickets, no lost escalation flag, and a
cost per accepted case that falls once tuned hosting is included. The lab
measures extraction (all fields and critical fields), code accuracy, flag
recall, ticket correctness and straight-through rate at fixed precision. A
gain needs a paired 95% interval above zero, read beside the realistic split
([evidence pack](../../evidence/lab03a/README.md)).

### Time and cost

Allow 60 minutes. The offline checks and saved evidence cost nothing. Live
scoring uses tuned token rates plus Managed Compute hosting for the base at
the dated USD 3.95 per A100 hour estimate; step 8 prices each step
([rate card](../../evidence/lab00/prices.json)). The sources for this lab are
listed at the end of the page.

### Round 3 time-boxed outcome

The earlier measured workflow evidence above remains unchanged. The
round-3 workflow rerun is **not completed (time-boxed)**. Validation and
model selection remained incomplete. Across the workflow scope, independent
joint reference answers also had unresolved gaps. No round-3 end-to-end or
step-level paired intervals were produced. Do not infer a round-3
straight-through gain
([time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md)).

The round-3 dispute design adds contacts, transaction rows and supporting
documents. The intended workflow must reconcile those facts before applying
the fixed rules. The earlier measured run does not test that new packet
contract (packet specification (internal build note omitted)).

| Round | Evidence for this workflow |
|---|---|
| 1 | [Measured dispute workflow](../../evidence/lab03a/README.md), with its synthetic and realistic limits |
| 2 | [Pattern-model results](../../evidence/round2/scorecard.md); these do not establish a new end-to-end workflow result |
| 3 | [Not completed (time-boxed)](../../evidence/round3/TIMEBOXED-RESULTS.md); no paired workflow gain |

Allow five minutes to read the final report offline. No model call or cloud
resource is needed for that reading step.

## Do

Each step names the file and function it runs. The
[Lab 3A notebook](../../labs/lab03a_disputes/lab03a_dispute_intake.ipynb)
runs the same commands in its numbered sections.

### 1. Check the lab offline

**Do this.** From the repository root, after [Module 0](../../setup/README.md),
run the unit tests in
[labs/lab03a_disputes/tests/test_rules.py](../../labs/lab03a_disputes/tests/test_rules.py)
and the offline "oracle" run. The oracle feeds the gold
answers through the pipeline, so it tests the rules, not a model. The second
command calls `main()` and then `score()` in
[labs/lab03_common/run.py](../../labs/lab03_common/run.py). The notebook
equivalent is section **1. Setup and offline check**.

```powershell
.\.venv\Scripts\python.exe -m unittest labs.lab03a_disputes.tests.test_rules labs.lab03b_settlement.tests.test_rules
.\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3a --run oracle --oracle --status "offline rules check"
```

**You should see.** The test run ends with `OK` (every test passes). The oracle summary shows
`ticket_correct: 1.0` and `flag_recall: 1.0` for the test and realistic splits.

**What just happened.** One test rebuilds the regulation, rule reference and
statement deadline for every dispute case and checks them against the metadata
the data generator wrote. So the rules and the gold data agree before any model
is called.

**If it goes wrong.** A `ModuleNotFoundError` means you are not in the
repository root or not using the `.venv` interpreter. A failing gold-agreement
test means the data pack changed: check its hashes in
[data/README.md](../../data/README.md) against the frozen values.

### 2. Ingest: look at one case

**Do this.** Open [data/packs/a-extract/test.jsonl](../../data/packs/a-extract/test.jsonl)
and find `a-extract-test-0002` (a debit card "wrong amount" letter). Its
metadata line in [test.meta.jsonl](../../data/packs/a-extract/test.meta.jsonl)
has `statement_date`. Ingest reads it in `system_data()` in
[rules.py](../../labs/lab03a_disputes/rules.py). The notebook equivalent is
section **2. Ingest: one case**.

**You should see.** A cardholder letter, a transaction table with two rows, and
a merchant reply that refuses a refund. The metadata gives the statement date
2026-04-26.

**What just happened.** Ingest joins the document with what the bank's own
systems already know: the statement date and the customer's country. The model
never guesses those. The 102 test cases and 7 realistic cases come from the
frozen Lab 1 Track A extraction pack, so Lab 1 and Lab 3 score the same items
([pack README](../../data/packs/a-extract/README.md)).

**If it goes wrong.** If you cannot find the item, the pack may have been
rebuilt. Compare `test.jsonl` with the frozen SHA-256 in
[data/README.md](../../data/README.md).

### 3. Extract: turn the bundle into a record

**Do this.** Read the extraction prompt
[a-extract.dispute.system.txt](../../data/prompts/a-extract.dispute.system.txt).
Then run the pipeline on the base model. The command calls `score()` in
[labs/lab03_common/run.py](../../labs/lab03_common/run.py), which sends each
model request through `call_steps()` in
[workflow.py](../../labs/lab03_common/workflow.py). The notebook equivalent is
section **4. Run the pipeline in Microsoft Foundry**. Use your base and tuned deployment
names from Labs 1 and 2 (your facilitator gives them):

```powershell
.\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3a --run base `
  --extract-deployment <base-deployment> --code-deployment <base-deployment> --status measured `
  --extract-price managed-compute --code-price managed-compute --hosting-usd <base-hosting-usd>
```

**You should see.** About 220 calls (two per case), then a summary per split
with `extract_json_valid`, `extract_all_fields_exact` and the end-to-end
measures. The scorecard is in
[evidence/lab03a/base/scorecard.md](../../evidence/lab03a/base/scorecard.md).

**What just happened.** The extractor returned 12 fields as JSON, with UNKNOWN
for anything the bundle does not state. The pipeline checks the JSON against
the schema. An invalid record never reaches the rules as if it were valid: the
case goes to manual intake with the flags `MANUAL_INTAKE` and `CLOCK_UNKNOWN`,
plus `FRAUD_REVIEW` if the coder proposed a fraud category.

**If it goes wrong.** `DeploymentNotFound` means the name is wrong or the
deployment was deleted. A 429 error means rate limiting: lower
`--concurrency`. The run caches every answer in `outputs/lab03a/<run>/calls.jsonl`,
so running the same command again resumes where it stopped. The cache is
reused only for the identical request: if you change the deployment, prompt
or data, the run stops and asks for a new `--run` name. The untuned
gpt-oss-20b is not offered as serverless in the test subscription; it runs on
Managed Compute, which bills by the GPU hour, so delete it as soon as scoring
ends. Note its creation and deletion times: `<base-hosting-usd>` is those
hours times USD 3.95 per A100 GPU-hour. That rate is the estimate the portal in our test subscription
showed ([Portal check in our test subscription](../../evidence/CHECKS.md#portal-checks)); it is
UNVERIFIED against the [pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/),
which loads Managed Compute prices dynamically. Managed Compute bills
accelerators times instances times hours times the hourly rate
([Learn: Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview))
([Learn: gpt-oss deployment options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss),
[Build check V1](../../evidence/CHECKS.md)).

### 4. Rules: apply the Reg E and Reg Z clocks

**Do this.** Open [labs/lab03a_disputes/rules.py](../../labs/lab03a_disputes/rules.py)
and read `clocks()` and `build_ticket()`. Then open
[evidence/lab03a/base/cases.jsonl](../../evidence/lab03a/base/cases.jsonl)
and find the `ticket` for `a-extract-test-0002`. The notebook equivalent is
section **3. Rules on the gold record**.

**You should see.** For that debit case: `regulation: "Reg E"`,
`statement_deadline: "2026-06-25"`, `notice_timely: "yes"`,
`investigate_or_provisional_credit_by: "2026-05-07"` and `resolve_by: "2026-07-22"`.

**What just happened.** Fixed code, not a model, set the clocks:

- **Which rule applies.** A debit card at a US bank falls under Regulation E
  error resolution ([12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)),
  a credit card under Regulation Z billing errors
  ([12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)).
  The category decides whether the rule covers the error at all; otherwise the
  case goes to the network dispute queue under card network rules or bank policy,
  with no Reg E or Reg Z clock (the dispute team sets those timelines).
  The category list records the paragraph for each label
  ([dispute categories](../../data/taxonomies/dispute_categories.json)).
- **Reg E.** The notice must arrive within 60 days of the statement that first
  showed the error, 1005.11(b)(1)(i). The bank investigates within 10 business
  days, 1005.11(c)(1), or provisionally credits the account within 10 business
  days and takes up to 45 days, 1005.11(c)(2). Only point-of-sale debit card
  transactions get 90 days, 1005.11(c)(3)(ii), including mail and telephone
  orders but never ATM transactions
  ([12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/),
  [official interpretation](https://www.consumerfinance.gov/rules-policy/regulations/1005/interp-11/)).
  The lab gives 90 days only when two things hold: the category can be a
  debit card purchase (a wrong amount, a duplicate, paid by other means, or a
  card used without permission: card not present, lost or stolen, skimmed, or
  household use), and the record shows a merchant purchase (a known merchant whose
  name is not an ATM, and no ATM claim). A lost, stolen or skimmed card used at
  an ATM gets 45 days. Everything else gets 45 days too, including any new
  code or an unknown merchant: the earlier deadline is the safe default.
  The lab counts business days as Monday to Friday without US federal holidays,
  a simplification of the definition (days the consumer's institution is open
  for substantially all business) in
  [12 CFR 1005.2](https://www.consumerfinance.gov/rules-policy/regulations/1005/2/)
  ([holiday dates: OPM](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/)).
- **Reg Z.** The notice must arrive within 60 days of the first statement that
  showed the error, 1026.13(b)(1). The creditor acknowledges within 30 days,
  1026.13(c)(1), and resolves within two complete billing cycles and never more
  than 90 days, 1026.13(c)(2). The lab uses the 90-day upper bound
  ([12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)).
- **Evidence checklist.** Each category family asks for its own evidence, for
  example the merchant contact for a goods dispute. Missing evidence becomes a
  request to the cardholder, not a denial.
- **Flags.** `LATE_NOTICE` (the notice arrived after the deadline: a person
  decides, never an automatic denial), `CLOCK_UNKNOWN` (an input to a clock is
  unknown) and `FRAUD_REVIEW` (a fraud category, or a cardholder who does not
  recognize the charge, so a wrong code cannot clear it).

These timelines are teaching simplifications, not legal advice. The 20-business-day
and new-account rules in 1005.11(c)(3) need account-opening data this lab does
not have. The provisional-credit step also has conditions the lab does not
model, such as notifying the consumer, 1005.11(c)(2).

**If it goes wrong.** If a clock is missing, check `notice_timely`. A
`NOT_APPLICABLE` deadline means the category is a Reg Z claim or defense about
goods the cardholder accepted (1026.12(c)), which is not a billing error and has
no 60-day statement clock ([dispute categories](../../data/taxonomies/dispute_categories.json)).

### 5. Code: propose the dispute category

**Do this.** Read [a-code.dispute.system.txt](../../data/prompts/a-code.dispute.system.txt).
In [evidence/lab03a/base/scorecard.md](../../evidence/lab03a/base/scorecard.md),
read `Code: accuracy` and `Code: invalid label`. The scorecard is written by
`scorecard()` in [labs/lab03_common/run.py](../../labs/lab03_common/run.py).
The notebook equivalent is section **5. Read the scorecards**.

**You should see.** The coder's accuracy on the workflow cases and the share of
answers that were not an allowed code.

**What just happened.** The coder read the same bundle and returned one of 36
categories or UNKNOWN. Two cross-checks make its answer safer to use. The code
must fit the card type (a debit-only category on a credit card is a conflict).
And it must fit what the extractor says the customer claimed (a fraud code
for a "wrong amount" letter is a conflict). Any conflict sends the case to
`intake-exception` for a person.

**If it goes wrong.** A high invalid-label rate usually means the model wrapped
its answer in text. The parser accepts the outermost JSON object only. Read a
few raw answers in `outputs/lab03a/<run>/calls.jsonl`.

### 6. Route: read the review queue

**Do this.** In `evidence/lab03a/<run>/cases.jsonl` (for example the
[base run's cases](../../evidence/lab03a/base/cases.jsonl)), count the `queue`
values, and read three cases where `stp` is false and their `reasons` and
`pred_flags`. The queue is chosen in `build_ticket()` in
[rules.py](../../labs/lab03a_disputes/rules.py).

**You should see.** Four queues: `reg-e-error-resolution`,
`reg-z-billing-error`, `network-dispute` and `intake-exception`. Every ticket
says `"action": "prepare case file for an investigator"`.

**What just happened.** Each case became a ticket for a simulated review queue:
the owner, the clocks, the flags and the evidence still to request. The
pipeline prepares work; a person still decides credit, refunds and filing.

**If it goes wrong.** Many `intake-exception` tickets with "unknown critical
fields" point to the extractor. Many "conflicts with claimed issue" point to
the coder. That tells you which step to improve first.

### 7. Compare base and tuned, step by step

**Do this.** Score the tuned models, then two mixed runs, so each step is
measured on its own. Then compare each against the base run. The commands
call `score()`, `compare()` and `examples()` in
[labs/lab03_common/run.py](../../labs/lab03_common/run.py); the paired
intervals come from `compare_runs()` in
[workflow.py](../../labs/lab03_common/workflow.py). The notebook equivalent
is section **6. Compare base and tuned**:

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m labs.lab03_common.run score --lab 3a --run tuned --extract-deployment <tuned-extract> --code-deployment <tuned-code> --status measured --extract-price tuned --code-price tuned --hosting-usd <tuned-hosting-usd>
& $py -m labs.lab03_common.run score --lab 3a --run tuned-extract-only --extract-deployment <tuned-extract> --code-deployment <base-deployment> --status measured --extract-price tuned --code-price managed-compute --hosting-usd <hosting-usd-of-both>
& $py -m labs.lab03_common.run score --lab 3a --run tuned-code-only --extract-deployment <base-deployment> --code-deployment <tuned-code> --status measured --extract-price managed-compute --code-price tuned --hosting-usd <hosting-usd-of-both>
& $py -m labs.lab03_common.run compare --lab 3a --before base --after tuned
& $py -m labs.lab03_common.run examples --lab 3a --before base --after tuned
```

**You should see.** [evidence/lab03a/compare-base-vs-tuned.json](../../evidence/lab03a/compare-base-vs-tuned.json) with, for each
split, the paired difference and its 95% confidence interval for extraction
(all fields and critical fields), code accuracy and ticket correctness. The
last command writes [evidence/lab03a/examples.md](../../evidence/lab03a/examples.md): up to five cases the tuned
models fixed and at least two they broke or left wrong, side by side, realistic
cases first. It never invents a case: if fewer exist, it says so.

**What just happened.** Both runs used the same cases, prompts and rules, so
the difference comes from the models. The **paired bootstrap** resamples the
same cases for both runs many times to give a 95% confidence interval
(evidence standard (internal build note omitted),
[reading the evidence](../concepts/04-reading-the-evidence.md)). Each interval
is after minus before, so above zero is better for these accuracy measures. If
the interval is entirely above zero, report an improvement. If it is entirely
below zero, report a regression. If it includes zero, report "no significant
difference", which is a valid result. Always read
the realistic split beside the synthetic test split: synthetic text is
templated and overstates accuracy ([pack limitation](../../data/packs/a-extract/README.md#known-limitation-templated-synthetic-text)).
The interval resamples cases, not model answers. In the build environment a second
run of the same untuned base moved critical-field extraction by about 8
points, and that interval excluded zero
([repeat check](../../evidence/lab03a/README.md#repeat-check-base-mc6c-same-base-second-gpu-not-the-before)),
so read a small gain beside that.

**If it goes wrong.** `Runs must cover the same cases` means one run used
different splits. Rerun with the same `--splits`.
`Runs are not comparable` names what differs (data, prompts, schemas,
scoring code, options or assumptions): score both runs from the same
commit. The runner checks this before it computes any interval, so a
difference in inputs can never be reported as a fine-tuning gain.
`examples` stops with `differs from the file it was scored on` or `differs
from the case it was scored on` when the data changed after scoring, and with
`no case and answer snapshots` for a run scored by an older runner. Rescore
the run with the same command: its answers come from the cache, so no model
is called. Examples show only what was scored, never a newer cache or file.

### 8. Price each step and decide

**Do this.** Fill in this table from the scorecards, using your team's monthly
case volume, review minutes and labour rate. Costs in the scorecard come from
`add_costs()` in [workflow.py](../../labs/lab03_common/workflow.py). The
notebook equivalent is section **7. Decide and clean up**.

| Step | Base result | Tuned result (95% CI) | Cost change per 1,000 cases | Decision |
|---|---|---|---|---|
| Extract | | | | keep the prompt / add retrieval / tune the extractor / stop |
| Code | | | | keep the prompt / add retrieval / tune the coder / stop |
| End to end | straight-through at 95% precision, review minutes, cost per accepted case | | | |

**You should see.** Cost per accepted case combines model cost (tokens, plus
hosting for hourly routes) and review labour. It assumes review fixes every
reviewed case; the scorecard row "Wrong tickets a reviewer must correct"
shows how much work that is. Tuned models also add an hourly hosting fee for serverless tuned
deployments, so the saving must cover it at your volume
([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
The table filled in from the build environment, with the measured intervals and a
decision for each step, is in the
[evidence pack](../../evidence/lab03a/README.md#priced-decision-for-each-step-measured).
Compare your decisions with it.

**What just happened.** You made a priced decision for each step. The review
minutes per case and the labour rate in the scorecard are planning
assumptions, not measurements: replace them with your own. A gate that cannot
reach 95% precision sends every case to a person, so tuning only pays when it
lifts the gate over the target or cuts review time.

**If it goes wrong.** If a cost cell says `n/a (no price route given)`, pass
`--extract-price` and `--code-price`, one serving route per step: `tuned` or
`oss120b` (token rates from `evidence/lab00/prices.json`) or `managed-compute`
(USD 3.95 per A100 GPU-hour, one GPU observed in Lab 0; the rate is the estimate the portal in our test subscription showed, [Portal check in our test subscription](../../evidence/CHECKS.md#portal-checks),
UNVERIFIED against the [pricing page](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/),
which loads Managed Compute prices dynamically).
If it says `unavailable`, a step runs on an hourly route (Managed Compute, or
tuned hosting at USD 0.30 per hour) and you gave no `--hosting-usd`: pass the
hours the deployments were up for this run times their hourly rate. Never
price the Managed Compute base with token rates: it bills GPU hours. Check the
rates against the current
[pricing page](https://azure.microsoft.com/en-us/pricing/details/azure-openai/).

### 9. Clean up and self-check

**Do this.** Delete any deployment you created for this lab, record the
deletion in [evidence/RESOURCES.md](../../evidence/RESOURCES.md), and log any
spend in [evidence/SPEND.md](../../evidence/SPEND.md).
Managed Compute bills by the hour until the deployment is deleted
([Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).
If you ran in review mode, you created nothing, so there is nothing to delete.

**You should see.** No deployment of yours left in the portal's **Deployments**
list, and one line per deletion in `evidence/RESOURCES.md`.

**What just happened.** You stopped the hourly charge. A tuned or Managed Compute
deployment bills while it exists, called or not.

**If it goes wrong.** If you cannot delete a deployment, give its name to the
facilitator. Do not delete a deployment another team or lab still uses; its owner
is in `evidence/RESOURCES.md`.

**Self-check.**

1. Which step decides the Reg E deadline: the model or the rules? (The rules.
   The model only supplies the dates and card type.)
2. A gate goes straight through on 60% of cases with 92% precision, against a
   95% target. What is the straight-through rate at fixed precision? (0%. Every
   case goes to a person.)
3. The tuned coder's accuracy interval is -1 to +6 points. What do you report?
   (No significant difference.)

### 10. Read the round-3 workflow outcome

**Do this.** Read the Lab 3A row in the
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

- Workshop plan: Lab 3 and the evidence standard (internal build note omitted)
- [12 CFR 1005.11, Regulation E error resolution (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [12 CFR 1005.2, Regulation E definitions (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1005/2/)
- [12 CFR 1026.13, Regulation Z billing error resolution (CFPB)](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [US federal holidays (OPM)](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/)
- [Microsoft Learn: models sold directly by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Microsoft Learn: deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Microsoft Learn: fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Microsoft Learn: Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Microsoft Foundry Models pricing, Managed Compute section (prices load dynamically)](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [Portal check in our test subscription: Managed Compute A100 hourly estimate](../../evidence/CHECKS.md#portal-checks)
- [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
- [Track A extraction pack](../../data/packs/a-extract/README.md) and [dispute categories](../../data/taxonomies/dispute_categories.json)
