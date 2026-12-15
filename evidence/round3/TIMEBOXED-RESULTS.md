# Round 3: time-boxed results

Evidence cutoff: 15 December 2026. This report preserves the completed
measurements and records the unfinished work as **not completed
(time-boxed)**. It does not claim a round-3 model gain.

## Scope and decision

Round 3 trained four pattern packs on realistic multi-document packets.
The intended result was a validation-selected model for each pack, paired
comparisons on sealed-v3 and frozen round-1 tests, and four end-to-end
workflow evaluations. The registered plan (internal build note omitted) and
[pre-registration](preregistration.json) retain that scope.

The [O50 time-box decision](verification/O50-timebox.json) ends further
qualification flows, successor preparations and retries after the current
work. It requires reporting the evidence as it stands, with reasons for
incomplete items, and final review by 16 December 2026 at 17:00 UTC.
Cleanup and spend controls still apply. J1749 owned both final initial
validation candidates. J1750 was a concurrent synthetic fixture check,
not a second cloud capture.

The operational outcome is distinct from model quality:

| Stage | Meaning | Round-3 result at the cutoff |
|---|---|---|
| Training complete | The training service returned a successful terminal job | All 12 batch-size-1 recovery jobs succeeded. All 12 original batch-size-32 jobs failed with out-of-memory errors. |
| Validation capture complete | All 600 registered positions are represented, including retained error outcomes | Four candidates have complete captures. Three have historical scored candidate artifacts; A-extract epoch 2 has a complete raw capture without an accepted scored candidate. |
| Validation eligible | The complete candidate passes the registered validity gate and evidence checks | No final accepted eligibility/selection pass was completed. A-code epoch 2 passes the numerical gate in its stored summary, but replay and selector integration remained unfinished. |
| Epoch selected | The registered validation-only comparison and tie rule have chosen an eligible epoch | No round-3 epoch was validly selected. |
| Held-out evaluated | Evaluation ran after selection on the prescribed held-out sets | Not completed for round 3. There are no round-3 paired held-out intervals. |

Training evidence: [original jobs](training/) and
[recovery jobs](recovery/bs1-r1/training/). Capture, gate and replay evidence
is linked in the candidate matrix below. Training success is not a quality
measurement.

## Rounds 1, 2 and 3 side by side

The table copies existing published measurements. It does not rescore old
answers. Round 1 used a 300-item synthetic test and a 20-item agent-written
realistic set, which is not human gold. Round 2 measured only A-extract and
B-code in its final scoped comparison. Its realistic set had 20 items and
sealed-v2 had 100. Changed datasets, schemas and request settings mean these
columns are descriptive history, not paired round-to-round improvement
estimates. See the [round-2 scope and qualifications](../round2/scorecard.md).

All arrows below mean untuned base to tuned. The extraction metric is field
F1; the coding metric is accuracy under that round's scoring contract.

| Pattern pack | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| A-extract | Synthetic 0.9459 to 0.9597; realistic 0.9223 to 0.9628 | Realistic 0.9169 to 0.9626; sealed-v2 0.9389 to 0.9479. Exploratory: selected recipe failed its validation gate. | Three recovery trainings succeeded. Epochs 1 and 2 have complete captures; epoch 3 is incomplete. No selected epoch or held-out comparison. |
| B-extract | Synthetic 0.9268 to 0.9913; realistic 0.9091 to 0.9208 | Unmeasured in the final scoped comparison | Three recovery trainings succeeded. No complete validation candidate. No selected epoch or held-out comparison. |
| A-code | Synthetic 0.7200 to 0.9200; realistic 0.9500 to 1.0000 | Unmeasured in the final scoped comparison | Three recovery trainings succeeded. Epochs 1 and 2 have complete captures; epoch 3 captured no positions. No selected epoch or held-out comparison. |
| B-code | Synthetic 0.7233 to 0.8600; realistic 0.9000 to 0.7500 | Realistic 0.9000 to 0.8500; sealed-v2 0.8300 to 0.9200 | Three recovery trainings succeeded. No complete validation candidate. No selected epoch or held-out comparison. |

Sources: round-1 [A-extract](../lab01/trackA/scorecard.md),
[B-extract](../lab01/trackB/scorecard.md),
[A-code](../lab02/trackA/scorecard.md),
[B-code](../lab02/trackB/scorecard.md), and the
[round-2 scorecard](../round2/scorecard.md).

**Serving qualification for rounds 1 and 2:** the untuned base used Managed
Compute with recorded version 10; tuned lineage used serverless with
recorded version 11. Weight identity, runtime and quantization equivalence
are unverified. These observed differences do not isolate fine-tuning.
[Serving evidence](../CHECKS.md),
[round-2 qualifications](../round2/scorecard.md).

### Existing paired results

These are tuned-minus-base differences copied from the cited scorecards.
An interval including zero means **no significant difference**. An absent
round-3 measurement is **not completed (time-boxed)**, not zero and not a
statistical conclusion.

| Round | Pack and metric | Set | Difference | Paired 95% interval | Assessment |
|---|---|---|---:|---|---|
| 1 | A-extract field F1 | Synthetic test | +0.0138 | [-0.0027, +0.0285] | No significant difference |
| 1 | A-extract field F1 | Realistic | +0.0405 | [+0.0049, +0.0881] | Observed favorable difference; tuning effect not isolated |
| 1 | B-extract field F1 | Synthetic test | +0.0645 | [+0.0555, +0.0741] | Observed favorable difference; tuning effect not isolated |
| 1 | B-extract field F1 | Realistic | +0.0117 | [-0.0268, +0.0482] | No significant difference |
| 1 | A-code accuracy | Synthetic test | +0.2000 | [+0.1467, +0.2533] | Observed favorable difference; tuning effect not isolated |
| 1 | A-code accuracy | Realistic | +0.0500 | [+0.0000, +0.1500] | No significant difference |
| 1 | B-code accuracy | Synthetic test | +0.1367 | [+0.0833, +0.1900] | Observed favorable difference; tuning effect not isolated |
| 1 | B-code accuracy | Realistic | -0.1500 | [-0.3000, +0.0000] | No significant difference |
| 2 | A-extract field F1 | Realistic | +0.0457 | [+0.0026, +0.0950] | Exploratory favorable difference; failed validation gate; tuning effect not isolated |
| 2 | A-extract field F1 | Sealed-v2 | +0.0090 | [-0.0145, +0.0294] | No significant difference; failed validation gate |
| 2 | B-code accuracy | Realistic | -0.0500 | [-0.1500, +0.0000] | No significant difference |
| 2 | B-code accuracy | Sealed-v2 | +0.0900 | [+0.0200, +0.1700] | Observed favorable difference; tuning effect not isolated |
| 3 | All four packs | Sealed-v3 and frozen round-1 tests | Not completed | Not computed | Time-boxed; no selected round-3 model |

Round 2 selected A-extract epoch 1 at medium reasoning effort and B-code
epoch 1 at high effort, both with learning-rate multiplier 0.3 and an
8,192-token completion cap. A-extract's validation field F1 was 0.9822,
but its 3 invalid outputs in 200 exceeded the gate. B-code's validation
accuracy was 0.9250 with 0 invalid outputs in 200 and passed. These are
validation results, not held-out scores.
[Original selection and full attempt table](../round2/scorecard.md).

## Round-3 candidate matrix

Each recovery candidate uses batch size 1 and learning-rate multiplier 0.3.
Each planned validation capture has 300 records and two samples, or 600
positions. The gate is based on the first sample: fewer than 1% invalid
outputs, so at most 2 of 300. Errors, empty final answers and schema-invalid
outputs count. Eligibility also requires complete evidence and the frozen
selection procedure. A complete raw capture alone does not satisfy that
procedure. [Registered selection rule](preregistration.json).

Every recovery training in this table succeeded. No row was selected for
round-3 held-out evaluation. Counts are copied from the saved receipts,
not reconstructed through a new scoring or replay pass.

| Pack | Epoch | Represented validation positions / 600 | Never requested | Recorded gate and eligibility status | Evidence |
|---|---:|---:|---:|---|---|
| A-extract | 1 | 600 | 0 | Historical sample-zero invalid count 10/300: fails gate. Replay equality unestablished. | [Candidate](recovery/bs1-r1/validation/a-extract-e1-lr03-bs1-r1/continuations/a-extract-e1-resume2/candidate.json) |
| A-extract | 2 | 600 | 0 | Capture complete. No accepted scored candidate or gate determination. The final capture operation includes 14 request errors. | [J1597 closeout](verification/Q102/J1597/closeout.json) |
| A-extract | 3 | 299 | 301 | Validation incomplete; explicitly ineligible under Q125. No quality aggregation or tie-break input. | [Incomplete outcome](recovery/bs1-r1/validation/a-extract-e3-lr03-bs1-r1/incomplete-Q125.json) |
| B-extract | 1 | 544 | 56 | Validation incomplete. The 544 positions include 543 saved responses and one immutable unknown-dispatch outcome. No further continuation. | [J1597 closeout](verification/Q102/J1597/closeout.json) |
| B-extract | 2 | 159 | 441 | Validation incomplete. Q96 ended before host admission; retained answers remain unchanged. No retry. | [Q96 closeout](verification/Q102-Q96-closeout.json) |
| B-extract | 3 | 0 | 600 | No first validation capture completed before the time box. Incomplete. | [Initial-candidate inventory](verification/initial-four/inventory.json), [time box](verification/O50-timebox.json) |
| A-code | 1 | 600 | 0 | Historical sample-zero invalid count 4/300: fails gate. Replay equality unestablished. | [Candidate](recovery/bs1-r1/validation/a-code-e1-lr03-bs1-r1/continuations/a-code-e1-resume2/candidate.json) |
| A-code | 2 | 600 | 0 | Historical sample-zero invalid count 1/300: numerical gate passes. Final eligibility unestablished because replay and selector integration were not completed. | [Candidate](recovery/bs1-r1/validation/a-code-e2-lr03-bs1-r1/candidate.json), [replay outcome](verification/Q126-replay/J1690/terminal.json) |
| A-code | 3 | 0 | 600 | J1749 owner failed before deployment intent, PUT, segment or capture. Time-boxed and explicitly ineligible. | [Terminal closeout](verification/Q125-initial/J1749/closeout.json) |
| B-code | 1 | 218 | 382 | Validation incomplete; explicitly ineligible under Q125. No quality aggregation or tie-break input. | [Incomplete outcome](recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/incomplete-Q125.json) |
| B-code | 2 | 0 | 600 | J1749 owner failed before deployment intent, PUT, segment or capture. Time-boxed and explicitly ineligible. | [Terminal closeout](verification/Q125-initial/J1749/closeout.json) |
| B-code | 3 | 0 | 600 | No first validation capture completed before the time box. Incomplete. | [Initial-candidate inventory](verification/initial-four/inventory.json), [time box](verification/O50-timebox.json) |

### Historical validation-only summaries

The following numbers are retained from the three existing candidate
artifacts above. They describe sample zero only. They are not new scores,
paired held-out results, or accepted epoch selections.

| Candidate | Records | Record exact | Field F1 | Whole-code-set accuracy | Code-set F1 | Invalid outputs |
|---|---:|---:|---:|---:|---:|---:|
| A-extract epoch 1 | 300 | 0.4967 | 0.9607 | Not applicable | Not applicable | 10/300 |
| A-code epoch 1 | 300 | 0.9267 | Not a co-primary extraction result | 0.9367 | 0.9471 | 4/300 |
| A-code epoch 2 | 300 | 0.9500 | Not a co-primary extraction result | 0.9600 | 0.9672 | 1/300 |

The authorized J1690 saved-answer replay failed for all three candidates
before byte equality was established. Two historical lock checks required
a write-capable open that the read-only fence rejected. The A-code epoch-2
source snapshot lacked a required private response file. These failures
establish neither a candidate-byte mismatch nor a model-quality result.
They leave the replay and selector integration unfinished.
[Preserved replay outcome](verification/Q126-replay/J1690/terminal.json).

The separate Q133 repair remained a fixture-only proposal. Its Windows
read-only lock compatibility gate passed five checks. The first full
synthetic attempt, J1746, was cancelled incomplete. The final bounded
attempt, J1750, timed out after its fixed 15-minute worker limit and ended
with exit code 1 at 16:59:14 UTC on 15 December. The last observed 85%
progress is not a passing result or a completed-test count. A late partial
XML diagnostic was written at 16:59:28 to 16:59:29 UTC, after the launcher
timeout. It reports 898.819 seconds and 73 testcase elements, including one
internal-error case, with zero failures and zero skips. The log records
83 collected items. These partial diagnostics do not establish completion or a pass of
the bounded suite. J1754 only collected the existing outcome and
rechecked 92 historical source files unchanged. The hash-only catalog
contains 1,200 journal hashes and four present/four absent lock
observations; it does not prove intent contents. Candidate-byte equality
and actual intent semantics remain unestablished. No real replay, model
call, cloud call or epoch selection followed. No further attempt is planned
under the time box.
[Fixture-only outcome](verification/Q133/fixture-outcome.json),
[additive late-XML clarification](verification/Q133/late-xml-clarification.json).

J1597 completed A-extract epoch 2's raw grid, but failed as a group after
cleanup-lock contention. The group failure does not erase the completed
capture. It also does not turn raw answers into an accepted scored
candidate. A-extract epoch 3 and B-code epoch 1 later stopped through the
guard's enable-check failure path. Its underlying exception was not
retained, so the exact initial cause remains **unverified**.
[J1597 closeout](verification/Q102/J1597/closeout.json),
[J1640 evidence](verification/Q101-secondpair/J1640/journal-verification.json),
dated explanation (internal build note omitted).

## Held-out and workflow status

No round-3 epoch was validly selected. The planned round-3 comparison of the
untuned base, available round-2 models, round-3 models, gpt-oss-120b and the
frontier deployment was not run on sealed-v3 or the frozen round-1 tests.
There are no paired round-3 confidence intervals, no per-subtask held-out
gain, and no round-3 cost-versus-quality winner. Existing round-1 and
round-2 measurements above remain historical evidence under their original
qualifications. Plan and dependencies (internal build note omitted).

| Workflow | Round-3 end-to-end status | Straight-through at fixed precision and paired result | Reason |
|---|---|---|---|
| Lab 3A | Not completed (time-boxed) | Not measured | No selected round-3 extractor/coder pair or completed held-out workflow capture |
| Lab 3B | Not completed (time-boxed) | Not measured | Selection/capture unfinished; independent joint settlement fields and coding gold remained a prerequisite |
| Lab 3C | Not completed (time-boxed) | Not measured | Selection/capture unfinished; linked coding and independent notice-flag gold remained a prerequisite |
| Lab 3D | Not completed (time-boxed) | Not measured | Selection/capture unfinished; the appetite step still required genuine captured responses and independent assessment |

Independent joint gold and review receipts remained pending for parts of
the workflow work. Sealed workflow sidecars were required for all four
workflows. Passing adapter, loader or routing fixtures does not establish
a live workflow result. No unrelated extraction and coding rows were
joined to manufacture end-to-end evidence.
Workflow scope and unresolved dependencies (internal build note omitted),
[workflow implementation](../../labs/round3/workflows.py).

## What realistic packets changed

Round 3 added longer packets, multiple documents, repeating rows,
multi-label coding and consistency checks. The measured packet
characteristics and their deviations are retained in the
[complexity audit](complexity.md) and
round-3 specification (internal build note omitted). These changes increased
both the task's operational complexity and the amount of evidence needed
to validate one candidate.

The base-model validation audit showed why field F1 alone is insufficient.
For B-extract KYC/loan, record exact was 0.0400 beside field F1 0.8737.
For A-extract settlement, record exact was 0.3500 beside field F1 0.9315.
Some coding subtasks were already near ceiling, including A-code dispute
at 0.9714. These are validation observations, not round-3 held-out results.
The registered plan retained near-ceiling subtasks as controls with no gain
expected, rather than changing packets to force a gain.
Pre-training headroom table (internal build note omitted),
[pre-registration](preregistration.json).

Record exact is a correctness ceiling: it checks whether the whole answer
matches the reference. It is not itself a deployable rule for releasing a
case, because the reference answer is unavailable at decision time. Actual
straight-through rate at fixed precision needs an independently calibrated
acceptance rule and end-to-end measurement. That round-3 workflow evidence
was not completed. The evidence supports a lesson about complete-record
weakness and evaluation reliability, not a claim that round-3 fine-tuning
improved business outcomes.
[Metric definitions](preregistration.json).

## Cleanup and spend

The final J1749 owners failed at their original deployment-existence GET,
which timed out after about 90 seconds. They wrote no hosting intent,
deployment PUT, segment or inference capture. The GET-only follow-up
finished at 16:55:22 UTC on 15 December: both exact names were absent in
both mapped accounts, and neither account had an active round-3 deployment
name. That receipt proves observed absence; it does not prove deletion of
a live host.
[Dated absence check](verification/Q125-initial/J1749-absence.json).

The separate terminal collection confirms that both owners and both guards
exited with code 1. Both guards recorded `no_owner_started`, and all
operation locks were released. The group closed as failed at 17:00:14 UTC.
Neither candidate has an unknown dispatch; all 600 positions for each
were never requested. No paid hosting or inference operation occurred for
this pair, and its recorded paid-operation estimate is USD 0. The underlying
cause of the CLI or service delay remains unverified. No live host existed
to delete, so this is not a successful live-host deletion test.
[Terminal closeout](verification/Q125-initial/J1749/closeout.json).

The workshop owner's later deployment cleanup, around 17:20 UTC, does not
explain these earlier pre-PUT failures. The pair was already closed and its
deployment names had already been observed absent. No T83 redeployment
follows under the O50 time box.
[Cleanup chronology](verification/O60-context.json).

Earlier final capture hosts have terminal cleanup receipts in
[J1597 closeout](verification/Q102/J1597/closeout.json),
[Q96 closeout](verification/Q102-Q96-closeout.json), and the
[Q125 incomplete outcomes](verification/Q125-decision.json).
The task owner retains the complete operation history, including failed
attempts, in the task plan (internal build note omitted),
[spend estimates](../SPEND.md) and [resource ledger](../RESOURCES.md).
No invoice total or new billing reconciliation is claimed here.

## Sources

- [Time-box decision and job clarification](verification/O50-timebox.json).
- [Later owner cleanup chronology](verification/O60-context.json).
- Round-3 plan, dependencies and dated execution history (internal build note omitted).
- Round-3 specification (internal build note omitted), [complexity audit](complexity.md), and [pre-registration](preregistration.json).
- [Original training receipts](training/) and [batch-size-1 recovery receipts](recovery/bs1-r1/training/).
- Round-1 scorecards: [A-extract](../lab01/trackA/scorecard.md), [B-extract](../lab01/trackB/scorecard.md), [A-code](../lab02/trackA/scorecard.md), [B-code](../lab02/trackB/scorecard.md).
- [Round-2 scorecard and full attempt history](../round2/scorecard.md).
- [J1597 capture and cleanup](verification/Q102/J1597/closeout.json), [Q96 incomplete closeout](verification/Q102-Q96-closeout.json), [Q125 disposition](verification/Q125-decision.json), and [J1690 failed replay](verification/Q126-replay/J1690/terminal.json).
- [Q133 incomplete fixture-only verification](verification/Q133/fixture-outcome.json) and [late-XML clarification](verification/Q133/late-xml-clarification.json).
- [J1749 deployment absence](verification/Q125-initial/J1749-absence.json), [terminal closeout](verification/Q125-initial/J1749/closeout.json), [spend estimates](../SPEND.md), and [resource ledger](../RESOURCES.md).
- [Microsoft Learn: evaluate generative AI applications](https://learn.microsoft.com/azure/foundry/how-to/evaluate-generative-ai-app), already cited in the workshop plan.
