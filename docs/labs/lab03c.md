# Lab 3C: Complaint and regulatory-notice intake (Track B)

Allow 60 minutes. Put the Track B extractor from Lab 1 and coder from Lab 2
into a complaint intake workflow. The result is a proposed review ticket.
A person owns the investigation and any reply to the customer
(workshop scope (internal build note omitted)).

**Paired round-1 results are measured.** Exact ticket agreement rose from
0/90 to 55/90 on synthetic complaints, with a paired 95% interval of
51.1 to 71.1 percentage points. It stayed at 0/6 on the realistic stand-ins,
so that split shows **no significant difference**. This is a synthetic
workflow gain, not evidence of a realistic-case gain
([paired scorecard](../../evidence/lab03c/scorecard.md)). The offline oracle
checks rules; it is separate from these measured model results.

Open [the notebook](../../labs/lab03c_complaints/lab03c.ipynb), or use the
commands below from the repository root. The notebook and participant
commands run offline using saved answers. The facilitator notes cover a
separate live rerun.

The pipeline is: ingest the complaint and jurisdiction; extract a JSON
record; apply deterministic notice rules; propose a product and issue code;
route the ticket to a simulated human review queue. JSON is a structured
record of named values. UNKNOWN means the document does not supply a value.
An **escalation flag** means a person must check a possible obligation.
**Recall** is the share of expected flags the workflow retained.

The rules detect possible notices under [Regulation E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/),
[Regulation Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
and [Regulation X](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/).
The UK coding lane uses a selected product and cause taxonomy from
[FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf).
The category names and cited pages in its 40 pairs were rechecked against
the primary PDF ([verification receipt](../../evidence/lab03c/fca-source-verification.json)).
The product-to-issue pairings and explanatory cues are workshop choices.
Those categories do not themselves establish one response deadline for every
UK complaint. UK clock applicability is **UNVERIFIED** here. The lab flags
candidates for review; it does not determine legal applicability.

## Learn

### Why this matters in financial services

A complaint can also be a formal notice of error that starts a legal clock.
If intake misses that notice, the firm can miss a response obligation. A
model can read the letter and propose codes, but the notice and clock checks
must be repeatable and must never be cleared by a model answer.

### How the pipeline works

Extraction and coding call a model and can be fine-tuned. Notice detection,
clocks, the acknowledgement draft and routing are fixed code in
[labs/lab03c_complaints/rules.py](../../labs/lab03c_complaints/rules.py). The
receipt date comes from a frozen simulated envelope built by
[labs/lab03_trackb/ingress.py](../../labs/lab03_trackb/ingress.py). The runner
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py) joins the steps.

```mermaid
flowchart LR
  C[Complaint text and jurisdiction] --> N[Notice rules on original text<br/>rules.py, fixed code]
  E[Simulated receipt envelope<br/>complaint-ingress.json] --> K[Response clocks<br/>or CLOCK_UNKNOWN]
  N --> K
  C --> X[Extract JSON record<br/>model, can be tuned]
  C --> P[Product and issue code<br/>model, can be tuned]
  X --> T[Review ticket<br/>flags only added, never cleared]
  P --> T
  K --> T
  T --> H[Person investigates<br/>and replies to the customer]
```

### Design choices and trade-offs

- **Notice flags come from fixed rules on the original text.** The function
  `detect_notices()` in [rules.py](../../labs/lab03c_complaints/rules.py)
  reads the complaint itself. Rejected: letting the model decide whether a
  notice exists, because a model error could then clear an escalation.
  Escalation only adds flags.
- **The receipt date comes from a separate frozen envelope.** Rejected:
  inferring the receipt date from the letter or the model, because a clock
  must start from a known system date. A missing date gives `CLOCK_UNKNOWN`.
- **The acknowledgement is a deterministic draft for review.** Rejected:
  sending a model-written reply, because a reply could promise an outcome or
  an unverified deadline.
- **UK clock applicability stays UNVERIFIED.** Rejected: deriving one UK
  deadline from the complaint category, because the categories do not
  establish one response deadline for every UK complaint.
- **Each flag's recall and precision is reported.** Rejected: one aggregate
  recall, because it can hide a missed rare flag, and flagging everything
  would score perfect recall.

### What good looks like and how it is measured

Good means every expected notice flag is kept, extra flags stay few, and
more tickets match the reference end to end. The lab measures exact
extraction, coding accuracy, per-flag recall and precision, and exact ticket
agreement. A gain needs a paired 95% interval above zero, read beside the
realistic split ([paired scorecard](../../evidence/lab03c/scorecard.md)).

### Time and cost

Allow 60 minutes. The participant steps read saved runs and rebuild mixed
variants locally. They make no model calls and need no new spend. Live
reruns are a facilitator task and are priced in step 7
([cost assumptions](../../evidence/lab03c/cost_latency.md)). The sources for
this lab are listed at the end of the page.

### Round 3 time-boxed outcome

The earlier measured workflow evidence above remains unchanged. The
round-3 workflow rerun is **not completed (time-boxed)**. Validation and
model selection remained incomplete. Across the workflow scope, independent
joint reference answers also had unresolved gaps. No round-3 end-to-end or
step-level paired intervals were produced. Do not infer a round-3
straight-through gain
([time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md)).

The round-3 complaint design adds follow-ups, corrections and several
issues with their own evidence. The intended workflow must join those facts
while retaining the deterministic notice checks. The earlier measured run
does not test that new packet contract
(packet specification (internal build note omitted)).

| Round | Evidence for this workflow |
|---|---|
| 1 | [Measured complaint workflow](../../evidence/lab03c/README.md), with its synthetic and realistic limits |
| 2 | [Pattern-model results](../../evidence/round2/scorecard.md); these do not establish a new end-to-end workflow result |
| 3 | [Not completed (time-boxed)](../../evidence/round3/TIMEBOXED-RESULTS.md); no paired workflow gain |

Allow five minutes to read the final report offline. No model call or cloud
resource is needed for that reading step.

### The hosted agent version: a measured hill-climb

The same complaint workflow also runs as a Microsoft Foundry **hosted agent**:
your own agent code, packaged and run by Microsoft Foundry, answering on the
Responses protocol
([hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)).
The worked example is consumer complaints in the US and the UK, but the method
fits any intake where a model prepares a record and a person decides. Lab 3A
explains the method in full
([Lab 3A, the hosted agent version](lab03a.md#the-hosted-agent-version-a-measured-hill-climb));
this section gives what differs for complaints and the measured results.

**What it is.** An orchestrator model reads one complaint file and calls four
function tools: the extractor specialist, the coder specialist for the case's
jurisdiction (US or UK), the rules (notice-of-error flags, response clocks,
the acknowledgement draft and the queue, all in code) and a tool that sends
named fields to a person. The orchestrator never writes a field value, a code
or a date itself. No tool replies to the customer, upholds a complaint or
refunds money.

```mermaid
flowchart LR
  P[Complaint file and<br/>complaint-log facts] --> O[Hosted agent<br/>orchestrator model]
  O -->|extract_fields| X[Extractor specialist]
  O -->|assign_code| C[Coder specialist<br/>US or UK]
  O -->|apply_rules| R[Rules in code<br/>notice flags, clocks,<br/>draft, queue]
  O -->|send_to_review| H[Fields for a person]
  R --> T[Proposed record<br/>for a complaints handler]
  H --> T
```

The agent code is shared by all four workflow labs:
[agent.py](../../labs/lab03_agents/agent.py) (`run_case`),
[tools.py](../../labs/lab03_agents/tools.py) and
[hosted/main.py](../../labs/lab03_agents/hosted/main.py). The complaint log
supplies the jurisdiction and the date of the customer's first contact
([ingress.py](../../labs/lab03_agents/ingress.py)).

**What this lab can and cannot score.** The round-3 complaint files have no
complaint code linked to their facts: only 51 of the 161 complaint codes map
faithfully to an extracted issue kind, so a linked code would be a guess. This
lab therefore scores the parts of the ticket that do not depend on the code:
the queue, the flags, the clocks, the notice flags and the acknowledgement
draft. A code from the wrong jurisdiction still fails, because the coder's
answer must be valid. Code accuracy is **not measured**, and no code-dependent
improvement is claimed
([gate report scope note](../../evidence/v2/hc5/3C/gates.md)).

**What we measured.** On development, 75 complaint files with 3 runs each
([gate report](../../evidence/v2/hc5/3C/gates.md),
[ledger](../../evidence/v2/hc5/3C/ledger.md)):

| Measure | R0 baseline (untuned specialists) | R1 Agent Optimizer candidate |
|---|---|---|
| Ticket accuracy, code-independent fields | 91.6% | 92.9% |
| Correct straight-through | 28.0% (ceiling with perfect specialists: 34.7%, 26 of 75 cases) | 32.0% |
| Escaped errors | 0.4% | 2.2% |
| Escalation-flag recall | 96.9% | 95.2% |
| Answers valid under the frozen schemas | 99.6% | 100.0% |
| Release at 95% precision: folds whose calibration pool qualified | 5 of 5 | 2 of 5 (folds 3 and 4); the other three folds released nothing |
| Release at 95% precision: achieved precision on the released tickets | 98.4% pooled (63 of 64; 95% interval 94.7% to 100%). By fold: 92.9% in fold 0 (13 of 14), 100% in folds 1 to 4 (2, 23, 15 and 10 tickets) | 86.7% pooled (26 of 30; 95% interval 64.3% to 100%). By fold: 87.5% in fold 3 (14 of 16) and 85.7% in fold 4 (12 of 14), so neither reached 95% |
| Straight-through at fixed precision | 28.4% | not defined (target missed) |
| Cost per case, and per accepted case (token list prices) | USD 0.035 and USD 0.105 | USD 0.041 and USD 0.341 |

This is the one workflow lab where the release policy lets cases skip the
intake check at the 95% precision target. Read it with the scope above: the
code step, the hardest part of complaint intake, is not in the score. So a
high ticket accuracy here does not mean the whole task is easy.

**R1 and R2.** Agent Optimizer tried three candidates on the 25 optimizer
rows. The best rewrote the instructions and scored 0.822 against the
baseline's 0.793 on the optimizer's own scale
([optimizer receipt](../../evidence/v2/hc5/R1-optimizer-route.json)). On
the 75 development cases it raised correct straight-through by 4.0 points
(95% interval +0.9 to +7.6, so the interval excludes zero). The gates still
said **hold**, and the baseline stays. The new instructions told the agent to
avoid "unnecessary" reviews. On three cases it then dropped flags the rules
had raised in all three baseline runs, including a Reg Z billing-error notice
and a Reg E error notice, in two of three runs. Flag recall fell from 96.9%
to 95.2%, and the flag gate (G4) blocks any fall. The release policy also
qualified for release in only 2 of 5 folds: their calibration pools reached
the 0.95 target. On the tickets those two folds then released, precision was
87.5% and 85.7% (26 of 30 correct overall), so neither fold reached 95%.
Fewer cases were accepted, and cost per accepted case rose from USD
0.105 to USD 0.341 ([gate report](../../evidence/v2/hc5/3C/gates.md),
[hill-climb chart](../../evidence/v2/hc5/3C/hillclimb.png),
[cost chart](../../evidence/v2/hc5/3C/pareto.png)). This is why an
optimizer's own score is never the decision: a prompt that sends fewer cases
to people can look better until you check which cases it stopped sending.
The tuned-adapter rung (R2) was not run: the adapter training step trained
no adapter within its time-box, so no tuned-adapter gain is claimed.

**Time and cost.** The R0 development pass (225 runs) took 18 minutes and
cost about USD 2.63 in tokens. The optimizer job took about 1 hour 45 minutes and
about USD 4.45, and the R1 development pass 16 minutes and USD 3.07. Hosted-agent compute was not priced separately
(UNVERIFIED) ([spend log](../../evidence/SPEND.md)).

## Do

Each step names the file and function it runs. The
[Lab 3C notebook](../../labs/lab03c_complaints/lab03c.ipynb) runs the same
steps in its numbered sections.

### 1. Check the workflow offline

**Do this.** Complete [Module 0](../../setup/README.md), then run the rule
tests in [labs/lab03c_complaints/tests](../../labs/lab03c_complaints/tests/test_rules.py)
and the oracle run. The second command calls `main()` and then `score()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **3. Run the offline oracle**.

```powershell
.\.venv\Scripts\python.exe -m pytest labs/lab03c_complaints/tests -q
.\.venv\Scripts\python.exe -m labs.lab03_trackb.run score --lab 3c --run oracle --oracle
```

**You should see.** Passing rule tests and a summary for each data split.
The runner writes [evidence/lab03c/oracle/scorecard.md](../../evidence/lab03c/oracle/scorecard.md)
and [summary.json](../../evidence/lab03c/oracle/summary.json).

**What just happened.** The oracle supplied the saved reference extraction
and code without calling a model. The tests exercise missing information,
invalid outputs and preservation of notice flags. Reference answers are
generated by code; they are not a legal determination.

**If it goes wrong.** Use the repository `.venv` interpreter and run from the
repository root. A frozen-file mismatch means the data or prompts changed;
resolve that difference before scoring. Do not refresh the frozen hashes to
make a check pass.

### 2. Ingest and inspect the evidence quotes

**Do this.** Open [data/packs/b-extract/realistic.jsonl](../../data/packs/b-extract/realistic.jsonl)
and the matching [realistic.meta.jsonl](../../data/packs/b-extract/realistic.meta.jsonl).
Read complaint `b-extract-realistic-0000`, then open
[b-extract.complaint.system.txt](../../data/prompts/b-extract.complaint.system.txt).
Find the same case ID in
[`data/workflow/complaint-ingress.json`](../../data/workflow/complaint-ingress.json).
The runner loads these inputs in `load_cases()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **2. Inspect the frozen data**.

**You should see.** A complaint, the expected fields and issues with verbatim
evidence quotes. The workflow uses 90 synthetic test complaints and six
realistic stand-ins from the frozen extraction pack
([pack counts and limitations](../../data/packs/b-extract/README.md)).

**What just happened.** Ingest preserves the original text. The jurisdiction
comes from the scenario context. A separate frozen, simulated mailroom/CRM
envelope supplies a receipt date. The
[ingress generator](../../labs/lab03_trackb/ingress.py) derives the envelope
from the case ID without reading the gold answers. It is fictional teaching
context, not a receipt date inferred from the letter or the model.
The expected flags in the metadata are reserved for scoring; they are not
inputs to the detector or the model.
The realistic documents are agent-written stand-ins, **not human gold**
([data provenance](../../data/packs/b-extract/README.md#known-limits)).
The same pack also contains `kyc_loan` documents for Lab 1. They are outside
both workflow labs; Lab 3D uses only FNOL and submission records.
Notice-rule results on these template-derived cases are diagnostics after
rule development. They do not establish performance on untouched natural
language complaints.

**If it goes wrong.** Match the metadata by item ID and line order. Do not
send the assistant answer or metadata flags as part of the model prompt.

### 3. Read the saved base model run

**Do this.** Open the saved baseline
[scorecard](../../evidence/lab03c/base/scorecard.md) and
[manifest](../../evidence/lab03c/base/manifest.json), written by `score()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **5. Open the saved measured runs**. Its endpoint has
been deleted, so this walkthrough uses the recorded answers and their
original costs:

```powershell
Get-Content evidence/lab03c/base/scorecard.md
Get-Content evidence/lab03c/base/manifest.json
```

**You should see.** An extraction score, code score and review-ticket result
for both splits in the scorecard. Open
[cases.jsonl](../../evidence/lab03c/base/cases.jsonl) to
see the actual outputs and errors behind the totals.

**What just happened.** The base model read the complaint twice, once for
extraction and once for coding. The tuned comparison uses those same frozen
prompts and cases. In our test subscription, the untuned gpt-oss-20b baseline used Managed
Compute, because its serverless base route was unsupported
([Build check V1](../../evidence/CHECKS.md),
[Learn: gpt-oss options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)).
This shows the model you can run without fine-tuning compared with the model
you run after fine-tuning. The saved
[resource receipt](../../evidence/lab03c/managed-base-deployment.json) records
the baseline's cleanup.

**If it goes wrong.** Check that the evidence files came with your copy of
the repository. Do not recreate the baseline for this walkthrough. Its cost
includes the recorded hosting allocation; it is not a per-token estimate
([Managed Compute billing](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

### 4. Inspect notice flags and clocks

**Do this.** Read [labs/lab03c_complaints/rules.py](../../labs/lab03c_complaints/rules.py),
focusing on `detect_notices()`, `response_clocks()` and `build_ticket()`.
Then inspect three tickets in
[evidence/lab03c/base/cases.jsonl](../../evidence/lab03c/base/cases.jsonl).
Include one failed extraction. The notebook equivalent is section
**4. Inspect a review ticket**.

**You should see.** Possible notice flags such as `reg_e_error_notice`,
`reg_z_billing_error_notice` and `reg_x_notice_of_error`. A UK complaint
carries `fca_complaint_review`. A missing clock input produces `CLOCK_UNKNOWN`.
An invalid extraction must still retain flags detected from the original text.

**What just happened.** The rule results only add escalation. A model's code
or extraction cannot clear an existing flag. The frozen simulated ingress
envelope supplies the receipt date used for clock calculations. Removing
that envelope or date must produce UNKNOWN and `CLOCK_UNKNOWN`, not a date
inferred from the complaint. The envelope is hashed with the comparison
inputs. Read the clock labels carefully: an internal reminder or outer cap
is not a verified statutory due date. Missing bank calendars, billing cycles
or applicability facts still require a person. The statutory conditions and
exceptions remain in the primary sources:
[Reg E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/),
[Reg Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/),
[Reg X](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/).

Read aggregate recall and each of the five expected flag recalls separately:
the three US notice flags, `vulnerability` and `regulator_mentioned`. A high
aggregate can hide a missed rare flag. Read extra flags and precision too:
always flagging everything is not evidence of useful detection. The scoring
labels are separate from runtime inputs, but the synthetic test's shared
templates and use during rule development limit any generalization claim.

**If it goes wrong.** A missed expected notice is a safety finding. Inspect
the original words and the independent metadata flag. Preserve the review
requirement while fixing detection. Do not delete an expected flag or weaken
the recall denominator to improve the score.

### 5. Read coding and routing results

**Do this.** Read the US and UK prompts in
[b-code.complaint_us.system.txt](../../data/prompts/b-code.complaint_us.system.txt) and
[b-code.complaint_uk.system.txt](../../data/prompts/b-code.complaint_uk.system.txt).
Inspect `queue`, `reasons` and flag fields for several
[saved tickets](../../evidence/lab03c/base/cases.jsonl). The queue is chosen
in `build_ticket()` in [rules.py](../../labs/lab03c_complaints/rules.py).

**You should see.** A permitted code or UNKNOWN and a simulated human queue.
US codes represent CFPB product and issue pairs; UK codes use the selected
FCA product and cause pairs
([taxonomy provenance](../../data/taxonomies/SOURCES.md),
[FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)).

**What just happened.** Coding helps organize the person's work. It does not
decide whether a notice is valid. The workflow can prepare a deterministic
acknowledgement draft for human review; it never sends that draft or promises
an outcome or an unverified deadline. A
**straight-through rate at fixed precision** measures the share eligible to
skip intake rework only after its correctness gate meets the stated target.
It never means a legal investigation or customer outcome was automated.
Flagged and uncertain cases remain review work.

**If it goes wrong.** Read invalid-code errors separately from notice recall.
An accurate product code cannot compensate for a missed escalation flag.

### 6. Compare the saved base and tuned answers

**Do this.** Recalculate the paired comparison from the saved answers. The
`compare` command calls `compare()` in
[labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py). The notebook
equivalent is section **6. Read the paired intervals**. This
step needs no live endpoint and buys no inference:

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m labs.lab03_trackb.run compare --lab 3c --before base --after tuned
Get-Content evidence/lab03c/examples.md
```

The [historical base-repeat report](../../evidence/lab03c/repeat-diagnostic/scorecard.md)
shows ordinary sampling variation from two passes through the same untuned
deployment. It is a separate diagnostic, not a tuning effect. Keep that
report beside the paired tuned result. Optional live reruns are for the
original build resource, with their own run names and costs
([facilitator notes](../facilitator/lab03cd-notes.md#before-participants-arrive)).

**You should see.** Paired differences for extraction, coding and ticket
correctness, with a 95% confidence interval. Read the realistic result and
its small sample size beside each synthetic result. Inspect the saved
examples, including regressions or unchanged failures when present.

Exact extraction rose from 0/90 to 74/90 on the synthetic split, but fell
from 1/6 to 0/6 on the realistic split, whose interval includes zero. Coding
shows no significant difference on either split. Notice recall stays at
86/86 synthetic and 7/7 realistic flags in both runs. Tuned flag precision
is 90.5% and 63.6% respectively; do not present recall without these extra
flag costs ([step results](../../evidence/lab03c/scorecard.md)).

**What just happened.** A **paired difference** compares the two answers to
each same case. The interval expresses uncertainty in that measured
difference. Report an improvement only when the interval is entirely above
zero; below zero means regression; otherwise say **no significant
difference** (evidence standard (internal build note omitted)).
The detailed [evidence manifest](../../evidence/lab03c/manifest.json) records
the model versions and serving qualification alongside this comparison.

**If it goes wrong.** A comparison mismatch requires identical frozen cases,
prompts, rules and settings before recomputing the interval. Ask the
facilitator for the matching evidence pack. Do not change the frozen data or
remove checks to make the comparison run.

### 7. Price each step and decide

**Do this.** Compose two mixed variants from the saved model answers: tuned
extractor with base coder, then base extractor with tuned coder. A mixed
variant changes one step and keeps the other step's exact answer. The first
command calls `compose()` in
[labs/lab03_trackb/compose.py](../../labs/lab03_trackb/compose.py); the next
two call `compare()` in [labs/lab03_trackb/run.py](../../labs/lab03_trackb/run.py).
The notebook equivalent is section **7. Make the priced decision and clean up**.
The command rebuilds their tickets locally; it makes no model call:

```powershell
& $py -m labs.lab03_trackb.compose --lab 3c --base base --tuned tuned
& $py -m labs.lab03_trackb.run compare --lab 3c --before base --after tuned-extract-only
& $py -m labs.lab03_trackb.run compare --lab 3c --before base --after tuned-code-only
```

Read the [priced decisions](../../evidence/lab03c/decision.md) and
[cost assumptions](../../evidence/lab03c/cost_latency.md), then fill in the
table for your own workload. The variants are replays of measured step
outputs. They are not additional live workflow runs.

| Step | Evidence to read | Cost to include | Decision |
|---|---|---|---|
| Ingest | missing context, frozen data checks | local processing and review time | keep deterministic checks / stop |
| Extract | field accuracy, quote grounding, valid JSON | tokens and hosting | keep prompt / add retrieval / tune extractor / stop |
| Notice rules | independent notice recall, missed flags, unknown clocks | local processing and specialist review | retain rules; fix gaps before proceeding |
| Code | allowed-label rate, code accuracy | tokens and hosting | keep prompt / add definitions / tune coder / stop |
| Route | ticket correctness, review minutes, escaped errors | reviewer time and model cost per accepted case | retain human review / stop |

**You should see.** A priced choice for every step, including steps that
should remain fixed code or human work. Review minutes and labour rates are
planning assumptions until someone times the work. An accepted case in the
cost model is not an approved complaint outcome.

The measured runs do not establish straight-through processing at 95%
precision: the eligibility gate has fewer than its required 30 cases.
Every case remains in review, at an assumed eight minutes per case for both
base and tuned. The cost report also compares every variant at the same
assumed 10,000 cases per day and 24-hour retention. Those workload assumptions
are separate from the recorded evaluation spend
([cost model](../../evidence/lab03c/cost_latency.md)).

**What just happened.** You separated measured quality from assumed business
value. Include tuned hosting when estimating break-even volume
([fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
Use the recorded rate sources and current prices; an unavailable cost is not
zero cost ([rate card](../../evidence/lab00/prices.json)). Reused tokens and
latency estimate a complete serving scenario. The replay itself incurs no
new inference or hosting charge.

**If it goes wrong.** Leave the decision open when the paired result or the
hosting allocation is missing. A better synthetic score alone is insufficient
for an MVP decision ([data limitations](../../data/packs/b-extract/README.md#known-limits)).

### 8. Clean up and self-check

**Do this.** Keep the saved evidence in [evidence/lab03c](../../evidence/lab03c/README.md)
and tell the facilitator the walkthrough
is finished. These offline steps created no cloud resources and bought no
inference. They require no cloud deletion or new spend/resource ledger entry.

**You should see.** Your local evidence files remain available. No cloud
deletion receipt is expected from this participant walkthrough.

**What just happened.** You inspected and replayed existing answers without
creating another hosted deployment.

**If it goes wrong.** Historical resource entries are not participant cleanup
instructions. For a separate paid build run, its recorded resource owner
handles expiry, deletion and logging
after the final consumer finishes
(workshop lifecycle rule (internal build note omitted)).

Three questions:

1. Can the coder clear a notice flag? **No. Escalation only adds flags.**
2. Can a complaint date replace the receipt envelope? **No. The lab uses a
   separate frozen simulated receipt. Missing receipt or applicability facts
   remain UNKNOWN and require review.**
3. What do you report when the paired interval includes zero? **No
   significant difference, with realistic results beside synthetic results.**

### 9. Read the round-3 workflow outcome

**Do this.** Read the Lab 3C row in the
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

### 10. Read the hosted agent's gate report

**Do this.** Open the saved gate report for this lab, built by
[gates_report.py](../../labs/lab03_agents/gates_report.py) from the run
receipts:

```powershell
Get-Content evidence/v2/hc5/3C/gates.md
```

**You should see.** The R0 and R1 rows, the scoring rule and scope notes, the
gold-input ceiling, and the release policy per fold. For R0, all five folds'
calibration pools qualified for release at the 0.95 target. Achieved
precision on the tickets each fold released is a separate measurement: 92.9%
in fold 0 (13 of 14) and 100% in the other four, 98.4% pooled. For R1, only
folds 3 and 4 qualified, and their released tickets reached 87.5% and 85.7%.

**What just happened.** You read a result whose scope is stated beside it.
The release decision for each fold was fitted on the other four folds, so no
case judged its own policy. A fold qualifies when its calibration pool meets
the target; whether the tickets it then releases meet the target is measured
afterwards, on cases the policy never saw.

**If it goes wrong.** If a number here differs from the table above, trust
the gate report and tell the facilitator: the guide was written from it.

### 11. Measure a rung yourself (facilitator or optional)

**Do this.** Set up the `azd` project folder and environment once, with
steps 1 and 2 of
[Lab 3A step 12](lab03a.md#12-package-and-deploy-the-agent-facilitator-or-optional).
Then build and deploy the 3C agent into the same folder, give its identity
the Foundry User role, and measure it on development as in Lab 3A step 13:

```powershell
$p = "outputs\lab03-agents"
.\.venv\Scripts\python.exe -m labs.lab03_agents.package --lab 3C --out $p
azd deploy fsi-lab03c-agent-91a --no-prompt --cwd $p
$principal = azd env get-value AGENT_FSI_LAB03C_AGENT_91A_INSTANCE_IDENTITY_PRINCIPAL_ID --cwd $p
$account = az cognitiveservices account show --name <foundry-account-name> --resource-group <resource-group> --query id -o tsv
az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal --role "Foundry User" --scope $account
.\.venv\Scripts\python.exe -m labs.lab03_agents.rollout run --lab 3C --split development --rung R0 --repeats 3
.\.venv\Scripts\python.exe -m labs.lab03_agents.rollout score --lab 3C --split development --rung R0 --run-dir outputs\lab03-runs
.\.venv\Scripts\python.exe -m labs.lab03_agents.gates_report --lab 3C --run-dir outputs\lab03-runs --configs $p\lab3c\.agent_configs --price <orchestrator-deployment>=<model>,<USD per 1M input tokens>,<USD per 1M output tokens>
.\.venv\Scripts\python.exe -m labs.lab03_agents.charts --lab 3C --run-dir outputs\lab03-runs
```

Your results go into `outputs\lab03-runs\3C`, separate from the published
evidence, which these commands never overwrite. The report shows R0 alone
until an R1 receipt exists in that folder. Give one `--price` for each
orchestrator deployment your runs used, at your current token prices.

**You should see.** The package lists both coders' files (US and UK), then
225 answered runs and a gate report like the saved one. Run-to-run numbers
vary a little, because the orchestrator samples.

**What just happened.** The package probe runs one US and one UK case, so
both coders' schemas and prompts ship with the agent.

**If it goes wrong.** An HTTP 500 on a UK case only usually means the UK
coder's files are missing from the package; rebuild it. In our test
subscription the first package missed them for exactly this reason
([test receipts](../../evidence/v2/hc5/serving/)). Delete the agent, its role
assignment and any deployments you created, and record each deletion.

## Sources

- [Round-3 time-boxed results](../../evidence/round3/TIMEBOXED-RESULTS.md) and packet specification (internal build note omitted).
- [Microsoft Learn: hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Learn: Agent Optimizer overview](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Hosted agent hill-climb evidence for this lab: gate report](../../evidence/v2/hc5/3C/gates.md), [ledger](../../evidence/v2/hc5/3C/ledger.md), [serving](../../evidence/v2/hc5/3C/serving.md) and [code-to-kind table](../../data/generators/fsi_data/round3/joint_complaint_kinds.json) (evidence only, not used by any generator)

- Workshop plan (internal build note omitted)
- [Track B extraction pack](../../data/packs/b-extract/README.md)
- [Track B coding pack](../../data/packs/b-code/README.md)
- [Frozen simulated complaint ingress](../../data/workflow/complaint-ingress.json)
- [Ingress generator](../../labs/lab03_trackb/ingress.py)
- [Taxonomy sources](../../data/taxonomies/SOURCES.md)
- [Regulation E](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)
- [Regulation Z](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)
- [Regulation X](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/)
- [FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)
- [Learn: gpt-oss deployment options](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure#gpt-oss)
- [Learn: Managed Compute](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Learn: fine-tuning cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Build checks](../../evidence/CHECKS.md)
- [Lab 3C evidence](../../evidence/lab03c/README.md)
- [FCA category verification receipt](../../evidence/lab03c/fca-source-verification.json)
