# Lab 3B: Settlement-exception intake workflow (Track A)

Allow 60 minutes (half of the 120-minute Lab 3 slot; Lab 3A takes the other half).
This lab puts the Lab 1 **extractor** and the Lab 2 **coder** into a securities
settlement-exception pipeline. A custodian status message or email arrives.
The pipeline reads it, compares it with what the firm expected to settle,
proposes a break reason and sends a ticket to the desk that owns that break
(workshop plan (internal build note omitted)).

**Build status (11 December 2026): MEASURED, BASE AND TUNED.** The saved
`base` run uses the untuned gpt-oss-20b on Managed Compute for both model
steps, because the untuned model cannot be deployed serverless in this
subscription ([Build check V1](../../evidence/CHECKS.md#v1-lab-0-base-route-10-december-2026)). So the comparison is
the model you can run without fine-tuning against the model you run after
fine-tuning. The saved `tuned` run uses the tuned extractor and coder from
Labs 1 and 2, on the same frozen messages with the same prompts. On the
synthetic test set the tuned pipeline improves critical-field extraction by
13.1 points (95% interval +2.0 to +24.2) and ticket correctness by 15.2
points (+4.0 to +27.3); code accuracy shows no significant difference. On the
7 realistic messages every interval includes zero, and the tuned extractor
gave a schema-valid answer for 4 of 7 (6 of 7 for the base). Straight-through
stays at 0%. An earlier run with the untuned gpt-oss-120b as a prompted
stand-in is kept for reference only
([evidence](../../evidence/lab03b/README.md)).

Work through [the Lab 3B notebook](../../labs/lab03b_settlement/lab03b_settlement_intake.ipynb) or run the commands below from a terminal. The notebook uses the same scoring functions. Its cloud cells stay off until you set `LIVE = True`.

## Learn

### Why this matters in financial services

A failed or pending securities settlement can cost a firm fees and funding,
and it needs a person on the right desk quickly. Operations staff read
custodian messages, compare them with the firm's own records and name the
reason for the break. A model can read the message and propose a reason. The
comparison with the firm's records and any fix to an instruction stay with
fixed code and a person.

### The pipeline in one picture

```mermaid
flowchart LR
  M[Status message<br/>MT548-style, sese.024-style<br/>or email] --> I[1 Ingest<br/>expected instructions<br/>from firm records]
  I --> X[2 Extract, model<br/>13 fields as JSON<br/>UNKNOWN if missing]
  X --> R[3 Rules, fixed code<br/>compare PSET, counterparty BIC<br/>and quantity]
  I --> C[4 Code, model<br/>break reason<br/>or UNKNOWN]
  C --> R
  R --> Q[5 Desk queue, people<br/>owner desk, differences,<br/>flags, investigate only]
```

The rules live in
[labs/lab03b_settlement/rules.py](../../labs/lab03b_settlement/rules.py). The
runner that calls the models and scores each step is
[labs/lab03_common/run.py](../../labs/lab03_common/run.py), with shared step
code in [labs/lab03_common/workflow.py](../../labs/lab03_common/workflow.py).

The message layouts imitate the style of SWIFT MT548 and ISO 20022 sese.024
status advice only; no code-list text is copied
([pack README](../../data/packs/a-extract/README.md)).

**Guardrail.** The pipeline never amends or cancels an instruction, never
changes a trade and never moves cash or securities. Every ticket says
`"action": "investigate only; no instruction or trade change"`. A person on the
owning desk decides what to do (plan guardrails (internal build note omitted)).

Terms used in this lab:

- **Expected settlement instructions:** what the firm's own trade and standing
  settlement instruction (SSI) records say should settle: the place of
  settlement (PSET), the counterparty BIC and the quantity. They come from the
  firm's systems at ingest, never from the model.
- **Break reason:** why a settlement failed or is pending, from the workshop's
  original list of 43 reasons in eight families
  ([break reasons](../../data/taxonomies/settlement_break_reasons.json)).
- **Straight-through case, gate precision and straight-through rate at fixed
  precision:** as defined in [Lab 3A](lab03a.md#the-pipeline-in-one-picture).
  Here a case goes straight through when the extraction is valid, the
  comparison is complete, every difference is explained by the break reason
  and no escalation flag is raised. A ticket is correct end to end when every
  critical fact in the extraction, the break reason code, and the desk, queue,
  differences and flags all match the gold answer.

### Design choices and trade-offs

- **Expected instructions come from the firm's records at ingest.**
  `system_data()` in [rules.py](../../labs/lab03b_settlement/rules.py) reads
  them. Rejected: asking the model what should have settled, because the
  firm's trade and SSI records are the source of truth.
- **Fixed code compares the fields.** `compare_fields()` checks place of
  settlement, counterparty BIC and quantity. Rejected: asking the model to
  spot the differences, because the comparison must be exact and repeatable.
- **The break reason must explain every difference.** Rejected: accepting
  any allowed break reason, because a reason that does not fit the observed
  difference would send the ticket to the wrong desk.
- **Every ticket says "investigate only".** Rejected: letting the pipeline
  amend or cancel an instruction, because a wrong change moves cash or
  securities.
- **Mixed runs measure each model step on its own.** Rejected: comparing only
  the full base and full tuned pipelines, because that cannot show which step
  caused a change.

### What good looks like and how it is measured

Good means more tickets reach the right desk with the right differences, no
lost escalation flag, and a lower cost per accepted case once tuned hosting
is included. The lab measures critical-field extraction, code accuracy,
ticket correctness and straight-through rate at fixed precision. A gain needs
a paired 95% interval above zero, read beside the realistic split
([evidence pack](../../evidence/lab03b/README.md)).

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

The round-3 settlement design replaces a single status message with a
sequence, including partial settlement and revised instructions. The
intended workflow must recover the latest state before applying fixed
comparisons. The earlier measured run does not test that new packet
contract (packet specification (internal build note omitted)).

| Round | Evidence for this workflow |
|---|---|
| 1 | [Measured settlement workflow](../../evidence/lab03b/README.md), with its synthetic and realistic limits |
| 2 | [Pattern-model results](../../evidence/round2/scorecard.md); these do not establish a new end-to-end workflow result |
| 3 | [Not completed (time-boxed)](../../evidence/round3/TIMEBOXED-RESULTS.md); no paired workflow gain |

Allow five minutes to read the final report offline. No model call or cloud
resource is needed for that reading step.

### The hosted agent version: a measured hill-climb

The same settlement workflow also runs as a Microsoft Foundry **hosted
agent**: your own agent code, packaged and run by Microsoft Foundry, answering
on the Responses protocol
([hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)).
The worked example is securities settlement exceptions, but the method fits
any intake where a model prepares a case and a person decides. Lab 3A explains
the method in full
([Lab 3A, the hosted agent version](lab03a.md#the-hosted-agent-version-a-measured-hill-climb));
this section gives what differs for settlement and the measured results.

**What it is.** An orchestrator model reads one exception packet (the
instruction, custodian and depository advices and messages) and calls four
function tools: the extractor specialist, the coder specialist (the break
reason), the rules (the comparison with the firm's booking and standing
settlement instructions, hold flags and the desk queue, all in code) and a
tool that sends named fields to a person. The orchestrator never writes a
field value, a code or an amount itself. No tool cancels, amends or releases
an instruction, moves cash or securities, or changes a trade.

```mermaid
flowchart LR
  P[Exception packet and<br/>booking and SSI record] --> O[Hosted agent<br/>orchestrator model]
  O -->|extract_fields| X[Extractor specialist]
  O -->|assign_code| C[Coder specialist]
  O -->|apply_rules| R[Rules in code<br/>field comparison,<br/>hold flags, desk queue]
  O -->|send_to_review| H[Fields for a person]
  R --> T[Proposed ticket<br/>for a settlements analyst]
  H --> T
```

The agent code is shared by all four workflow labs:
[agent.py](../../labs/lab03_agents/agent.py) (`run_case`),
[tools.py](../../labs/lab03_agents/tools.py) and
[hosted/main.py](../../labs/lab03_agents/hosted/main.py).

**The cases.** The settlement cases for this version are drawn so that one
scenario gives the packet, the extraction target and the linked break code
together, so the code is never guessed after the fact. The firm's booking and
standing settlement instructions are the system-of-record facts the rules
compare against. **Coverage limit:** these cases leave out 2 of the 43 primary
break codes (SBR-STA-03 and SBR-OPS-04). A rejected instruction never reaches
matching, and the extraction schema cannot express its "rejected" status; a
schema change that could was rejected, because it would change the extraction
contract that other labs and the frozen evaluation splits use
([case contract](../../data/packs/a-extract/joint-3b/contract.json)).

**What we measured.** On development, 120 cases with 3 runs each
([gate report](../../evidence/v2/hc5/3B/gates.md),
[ledger](../../evidence/v2/hc5/3B/ledger.md)):

| Measure | R0 baseline (untuned specialists) | R1 Agent Optimizer candidate |
|---|---|---|
| Ticket accuracy | 76.7% | 75.0% |
| Correct straight-through | 1.7% (ceiling with perfect specialists: 1.7%, 2 of 120 cases) | 1.7% |
| Escaped errors | 0.0% | 0.0% |
| Escalation-flag recall | 100.0% | 100.0% |
| Answers valid under the frozen schemas | 98.9% | 98.3% |
| Cases released at 95% precision | none (each fold has 1 or 2 eligible cases, under the 10-case floor) | none |
| Cost per case (token list prices) | USD 0.035 | USD 0.096 |

Almost every case needs a person by design: an instruction that has not
settled states no settled or remaining amounts, so the rules ask for
reconciliation facts. The agent reached the ceiling. The fields it got wrong
most often were the desks, the primary break code and the secondary codes.

**R1 and R2.** Agent Optimizer tried three candidates on the 40 optimizer
rows. The best moved the orchestrator from gpt-5.4-mini to gpt-5.4 and scored
0.525 against the baseline's 0.498 on the optimizer's own scale, a gain under
the 0.03 that Microsoft Learn describes as noise
([optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#models),
[optimizer receipt](../../evidence/v2/hc5/R1-optimizer-route.json)). We
measured it on the 120 development cases anyway. Correct straight-through
stayed at the 1.7% ceiling, ticket accuracy was 75.0% against 76.7% (95%
interval -5.0 to +1.7 points: no significant difference), escaped errors and
flag recall did not move, and schema validity fell from 98.9% to 98.3%, which
the flag-and-schema gate (G4) blocks. Cost per case rose from USD 0.035 to
USD 0.096, because the larger model costs more per token. The gates said
**hold**, and the baseline stays
([gate report](../../evidence/v2/hc5/3B/gates.md),
[hill-climb chart](../../evidence/v2/hc5/3B/hillclimb.png),
[cost chart](../../evidence/v2/hc5/3B/pareto.png)). Here the rules, not the
model, set the limit, so a bigger orchestrator only adds cost. The
tuned-adapter rung (R2) was not run: the adapter training step trained no
adapter within its time-box, so no tuned-adapter gain is claimed.

**Time and cost.** The R0 development pass (360 runs) took about 25 minutes
and cost about USD 4.20 in tokens. The optimizer job took about 2 hours 20 minutes
and about USD 7.03, and the R1 development pass 27 minutes and USD 11.57. Hosted-agent compute was not priced
separately (UNVERIFIED) ([spend log](../../evidence/SPEND.md)).

## Do

Each step names the file and function it runs. The
[Lab 3B notebook](../../labs/lab03b_settlement/lab03b_settlement_intake.ipynb)
shows the comparisons in memory and saves your examples in `evidence/lab03b/notebook-examples.md`.

### 1. Check the lab offline

**Do this.** From the repository root, after [Module 0](../../setup/README.md),
run the unit tests in
[labs/lab03b_settlement/tests/test_rules.py](../../labs/lab03b_settlement/tests/test_rules.py)
and the oracle run. The second command calls `main()` and then `score()` in
[labs/lab03_common/run.py](../../labs/lab03_common/run.py). The notebook
equivalent is section **1. Setup and offline check**:

```powershell
.\.venv\Scripts\python.exe -m unittest labs.lab03b_settlement.tests.test_rules
.\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3b --run notebook-oracle --oracle --status "offline rules check"
```

**You should see.** The tests pass. The oracle summary shows
`ticket_correct: 1.0` for the test and realistic splits.

**What just happened.** The oracle passes the gold record and gold break reason
through the rules. One test checks that no gold case has a field difference
that its own break reason fails to explain, so the rules and the data agree
before any model is called.

**If it goes wrong.** Use the `.venv` interpreter from the repository root. If
the gold test fails, compare the pack hashes with the frozen values in
[data/README.md](../../data/README.md).

### 2. Ingest: look at one case

**Do this.** Open [data/packs/a-extract/test.jsonl](../../data/packs/a-extract/test.jsonl)
and find `a-extract-test-0000`. In
[test.meta.jsonl](../../data/packs/a-extract/test.meta.jsonl), read
`expected_pset`, `expected_counterparty_bic` and `expected_quantity` for the
same item. Ingest reads them in `system_data()` in
[rules.py](../../labs/lab03b_settlement/rules.py). The notebook equivalent is
section **2. Ingest: one case**.

**You should see.** A sese.024-style status advice for 34,750 units, status
pending failure, with the reason "Trade instructed twice". The expected
instructions match the message.

**What just happened.** Ingest joins the message with the firm's expected
instructions. The 99 test cases and 7 realistic cases are the settlement items
of the frozen Lab 1 Track A extraction pack, so Lab 1 and Lab 3 score the same
items ([pack README](../../data/packs/a-extract/README.md)).

**If it goes wrong.** If the item differs, check the pack hashes in
[data/README.md](../../data/README.md).

### 3. Extract: turn the message into a record

**Do this.** Read [a-extract.settlement.system.txt](../../data/prompts/a-extract.settlement.system.txt).
Then run the pipeline on the base model, with the deployment names your
facilitator gives. The command calls `score()` in
[labs/lab03_common/run.py](../../labs/lab03_common/run.py), which sends each
model request through `call_steps()` in
[workflow.py](../../labs/lab03_common/workflow.py). The notebook equivalent is
section **4. Run the pipeline in Microsoft Foundry**:

```powershell
.\.venv\Scripts\python.exe -m labs.lab03_common.run score --lab 3b --run base `
  --extract-deployment <base-deployment> --code-deployment <base-deployment> --status measured `
  --extract-price managed-compute --code-price managed-compute --hosting-usd <base-hosting-usd>
```

**You should see.** About 210 calls, then a summary per split. The scorecard
is in [evidence/lab03b/base/scorecard.md](../../evidence/lab03b/base/scorecard.md).

**What just happened.** The extractor returned 13 fields as JSON, with UNKNOWN
for anything the message does not state. An invalid record goes to manual
intake with the flags `MANUAL_INTAKE` and `COMPARISON_INCOMPLETE` (plus
`LEGAL_OR_REGULATORY_HOLD` if the coder proposed a hold); it never reaches the
comparison as if it were valid.

**If it goes wrong.** A 429 error means rate limiting: lower `--concurrency`
and run the same command again. Answers are cached in
`outputs/lab03b/<run>/calls.jsonl`, so only missing calls are sent. The
untuned gpt-oss-20b runs on Managed Compute in the test subscription and bills
by the hour, so delete it when scoring ends
([Learn: gpt-oss deployment options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss),
[Build check V1](../../evidence/CHECKS.md)).

### 4. Rules: compare with the expected instructions

**Do this.** Open [labs/lab03b_settlement/rules.py](../../labs/lab03b_settlement/rules.py)
and read `compare_fields()` and `build_ticket()`. The notebook equivalent is
section **3. Rules on the gold record**.

**You should see.** Three comparisons: place of settlement, counterparty BIC
and quantity. Each difference becomes a finding (`PSET_MISMATCH`,
`COUNTERPARTY_MISMATCH`, `QUANTITY_MISMATCH`). An UNKNOWN value is never treated
as a match: it raises the flag `COMPARISON_INCOMPLETE`.

**What just happened.** Fixed code compared the message with the firm's own
records. The model only read the message. That split matters: a wrong BIC in
an instruction is a fact to check against a record, not a judgement to leave
to a model.

**If it goes wrong.** Many `COMPARISON_INCOMPLETE` flags point to the extractor
missing fields. Read those cases in `evidence/lab03b/<run>/cases.jsonl`.

### 5. Code: propose the break reason

**Do this.** Read [a-code.settlement_break.system.txt](../../data/prompts/a-code.settlement_break.system.txt).
In the [base scorecard](../../evidence/lab03b/base/scorecard.md), read
`Code: accuracy` and `Code: invalid label`. The scorecard is written by
`scorecard()` in [labs/lab03_common/run.py](../../labs/lab03_common/run.py).
The notebook equivalent is section **5. Read the scorecards**.

**You should see.** The coder's accuracy on the workflow messages and the share
of answers that were not an allowed code.

**What just happened.** The coder proposed one of 43 break reasons or UNKNOWN.
The rules then cross-check it: a PSET difference must come with "wrong place of
settlement", a counterparty difference with an SSI or static-data reason, and a
quantity difference with "quantity mismatch". A difference the break reason
does not explain sends the case to `intake-exception`.

**If it goes wrong.** Close siblings are deliberate in the list (for example
quantity mismatch and partial settlement). Read the confused pairs before
deciding the coder needs tuning ([break reasons](../../data/taxonomies/settlement_break_reasons.json)).

### 6. Route: read the desk queues

**Do this.** In `evidence/lab03b/<run>/cases.jsonl` (for example the
[base run's cases](../../evidence/lab03b/base/cases.jsonl)), count the `queue`
values and read three cases where `stp` is false. The desk and queue are
chosen in `build_ticket()` in [rules.py](../../labs/lab03b_settlement/rules.py).

**You should see.** Desk queues such as `desk:Settlements`,
`desk:Trade support`, `desk:Static data`, `desk:Treasury` and
`desk:Corporate actions`, plus `intake-exception`. A legal or regulatory hold
always carries the flag `LEGAL_OR_REGULATORY_HOLD` and never goes straight
through. The flag comes from the break reason or from hold words in the
extracted reason text (court, sanctions, legal, regulatory, compliance), so a
wrong code cannot clear it.

**What just happened.** Each break went to the desk that usually owns that
break reason, as recorded in the list. The desk investigates; the pipeline
changes nothing.

**If it goes wrong.** If most cases land in `intake-exception`, read their
`reasons`. Unknown fields point to the extractor; unexplained differences point
to the coder or the extractor.

### 7. Compare base and tuned, step by step

**Do this.** Score the tuned models and the two mixed runs, then compare. The
commands call `score()`, `compare()` and `examples()` in
[labs/lab03_common/run.py](../../labs/lab03_common/run.py); the paired
intervals come from `compare_runs()` in
[workflow.py](../../labs/lab03_common/workflow.py). The notebook equivalent
is section **6. Compare base and tuned**:

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m labs.lab03_common.run score --lab 3b --run tuned --extract-deployment <tuned-extract> --code-deployment <tuned-code> --status measured --extract-price tuned --code-price tuned --hosting-usd <tuned-hosting-usd>
& $py -m labs.lab03_common.run score --lab 3b --run tuned-extract-only --extract-deployment <tuned-extract> --code-deployment <base-deployment> --status measured --extract-price tuned --code-price managed-compute --hosting-usd <hosting-usd-of-both>
& $py -m labs.lab03_common.run score --lab 3b --run tuned-code-only --extract-deployment <base-deployment> --code-deployment <tuned-code> --status measured --extract-price managed-compute --code-price tuned --hosting-usd <hosting-usd-of-both>
& $py -m labs.lab03_common.run compare --lab 3b --before base --after tuned
& $py -m labs.lab03_common.run examples --lab 3b --before base --after tuned
```

**You should see.** [evidence/lab03b/compare-base-vs-tuned.json](../../evidence/lab03b/compare-base-vs-tuned.json) with the paired
difference and 95% confidence interval for extraction, code accuracy and
ticket correctness, for each split. The last command writes
[evidence/lab03b/examples.md](../../evidence/lab03b/examples.md): up to five breaks the tuned models fixed and at
least two they broke or left wrong, side by side, realistic cases first. It
never invents a case: if fewer exist, it says so.

**What just happened.** Same cases, prompts and rules, so the difference comes
from the models. Each interval is after minus before, so above zero is better
for these accuracy measures. If the interval is entirely above zero, report an
improvement. If it is entirely below zero, report a regression. If it includes
zero, report "no significant difference", which is a valid result
(evidence standard (internal build note omitted),
[reading the evidence](../concepts/04-reading-the-evidence.md)). Read the
realistic split beside the synthetic one: synthetic text is templated and
overstates accuracy ([pack limitation](../../data/packs/a-extract/README.md#known-limitation-templated-synthetic-text)).
The interval resamples cases, not model answers. In the build environment a second
run of the same untuned base moved critical-field extraction by about 8
points ([repeat check](../../evidence/lab03b/README.md#repeat-check-base-mc6c-same-base-second-gpu-not-the-before)),
so read a small gain beside that.

**If it goes wrong.** `Runs must cover the same cases` means the runs used
different `--splits`.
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

**Do this.** Fill in the table with your monthly break volume, review minutes
and labour rate. Costs in the scorecard come from `add_costs()` in
[workflow.py](../../labs/lab03_common/workflow.py). The notebook equivalent is
section **7. Decide and clean up**.

| Step | Base result | Tuned result (95% CI) | Cost change per 1,000 breaks | Decision |
|---|---|---|---|---|
| Extract | | | | keep the prompt / add retrieval / tune the extractor / stop |
| Code | | | | keep the prompt / add retrieval / tune the coder / stop |
| End to end | straight-through at 95% precision, review minutes, cost per accepted case | | | |

**You should see.** Cost per accepted case combines model cost (tokens, plus
hosting for hourly routes) and review labour. It assumes review fixes every
reviewed case; the scorecard row "Wrong tickets a reviewer must correct"
shows how much work that is. Tuned serverless deployments add an hourly hosting fee, so the saving
must cover it at your volume
([deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models),
[cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
The table filled in from the build environment, with the measured intervals and a
decision for each step, is in the
[evidence pack](../../evidence/lab03b/README.md#priced-decision-for-each-step-measured).
Compare your decisions with it.

**What just happened.** You priced each step. The review minutes and labour
rate are planning assumptions, not measurements. Retrieval is worth trying
before tuning when the coder confuses close siblings: put the definitions of
the likely candidates in the prompt and measure again.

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

**Do this.** Delete any deployment you created, record it in
[evidence/RESOURCES.md](../../evidence/RESOURCES.md), and log spend in
[evidence/SPEND.md](../../evidence/SPEND.md)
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

1. Where do the expected place of settlement and counterparty BIC come from?
   (The firm's own trade and SSI records at ingest, never the model.)
2. The extractor returns UNKNOWN for the quantity. Does the case go straight
   through? (No. `COMPARISON_INCOMPLETE` is raised and a person checks it.)
3. The tuned coder lifts ticket correctness by 4 points with an interval of
   +1 to +7, but the gate still misses 95% precision. What changes in review
   minutes? (Nothing yet: every case still goes to a person. The gain is real
   but not yet worth hosting a tuned model for this step alone.)

### 10. Read the round-3 workflow outcome

**Do this.** Read the Lab 3B row in the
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

### 11. Read the hosted agent's gate report

**Do this.** Open the saved gate report for this lab, built by
[gates_report.py](../../labs/lab03_agents/gates_report.py) from the run
receipts:

```powershell
Get-Content evidence/v2/hc5/3B/gates.md
```

**You should see.** The R0 row, the scope note on the two excluded break
codes, the gold-input ceiling of 2 of 120 cases, and five folds that did not
release.

**What just happened.** You read a result that is bounded by the rules, not
by the models: with perfect specialists only 2 cases could go straight
through, so the useful measures here are ticket accuracy and escaped errors.

**If it goes wrong.** If a number here differs from the table above, trust
the gate report and tell the facilitator: the guide was written from it.

### 12. Measure a rung yourself (facilitator or optional)

**Do this.** Set up the `azd` project folder and environment once, with
steps 1 and 2 of
[Lab 3A step 12](lab03a.md#12-package-and-deploy-the-agent-facilitator-or-optional).
Then build and deploy the 3B agent into the same folder, give its identity
the Foundry User role, and measure it on development as in Lab 3A step 13:

```powershell
$p = "outputs\lab03-agents"
.\.venv\Scripts\python.exe -m labs.lab03_agents.package --lab 3B --out $p
azd deploy fsi-lab03b-agent-91a --no-prompt --cwd $p
$principal = azd env get-value AGENT_FSI_LAB03B_AGENT_91A_INSTANCE_IDENTITY_PRINCIPAL_ID --cwd $p
$account = az cognitiveservices account show --name <foundry-account-name> --resource-group <resource-group> --query id -o tsv
az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal --role "Foundry User" --scope $account
.\.venv\Scripts\python.exe -m labs.lab03_agents.rollout run --lab 3B --split development --rung R0 --repeats 3
.\.venv\Scripts\python.exe -m labs.lab03_agents.rollout score --lab 3B --split development --rung R0 --run-dir outputs\lab03-runs
.\.venv\Scripts\python.exe -m labs.lab03_agents.gates_report --lab 3B --run-dir outputs\lab03-runs --configs $p\lab3b\.agent_configs --price <orchestrator-deployment>=<model>,<USD per 1M input tokens>,<USD per 1M output tokens>
.\.venv\Scripts\python.exe -m labs.lab03_agents.charts --lab 3B --run-dir outputs\lab03-runs
```

Your results go into `outputs\lab03-runs\3B`, separate from the published
evidence, which these commands never overwrite. The report shows R0 alone
until an R1 receipt exists in that folder. Give one `--price` for each
orchestrator deployment your runs used, at your current token prices.

**You should see.** 360 answered runs and a gate report like the saved one.
Run-to-run numbers vary a little, because the orchestrator samples.

**What just happened.** Scoring draws each case again from its recorded seed
and checks it byte for byte before reading the booking record, so the rules
compare against the same facts every time.

**If it goes wrong.** Scoring this lab takes longer than the others because
of that check; on a busy machine, run it as a background job. Delete the
agent, its role assignment and any deployments you created, and record each
deletion.

## Sources

- [Round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md) and packet specification (internal build note omitted).
- [Microsoft Learn: hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Learn: Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Hosted agent hill-climb evidence for this lab: gate report](../../evidence/v2/hc5/3B/gates.md), [ledger](../../evidence/v2/hc5/3B/ledger.md), [serving](../../evidence/v2/hc5/3B/serving.md) and [case contract](../../data/packs/a-extract/joint-3b/contract.json)

- Workshop plan: Lab 3 and the evidence standard (internal build note omitted)
- [Settlement break reasons (original list)](../../data/taxonomies/settlement_break_reasons.json)
- [Track A extraction pack](../../data/packs/a-extract/README.md)
- [Microsoft Learn: models sold directly by Azure, gpt-oss](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Microsoft Learn: deploy fine-tuned models](https://learn.microsoft.com/azure/foundry/fine-tuning/deploy-fine-tuned-models)
- [Microsoft Learn: fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Microsoft Learn: Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Microsoft Foundry Models pricing, Managed Compute section (prices load dynamically)](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)
- [Portal check in our test subscription: Managed Compute A100 hourly estimate](../../evidence/CHECKS.md#portal-checks)
- [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
