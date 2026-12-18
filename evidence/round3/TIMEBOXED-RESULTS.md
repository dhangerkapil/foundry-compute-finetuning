# Round 3: time-boxed results

> **Historical report (15 December 2026).** This page is superseded by the final
> outcome in [RESULTS-R3.md](RESULTS-R3.md) (17 December 2026): A-code selected
> epoch 2; A-extract and B-code are `fallback_required`; B-extract's grid is
> incomplete; and the A-code paired held-out comparison is not completed. Where this
> page says no epoch was selected, the final report governs.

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

## T107 update, 16 December 2026

T107 is continuing evaluation of the twelve trained round-3 models under
the unchanged selection rules. The T83 outcomes above remain historical
records. At 02:15 UTC, no T107 epoch selection or held-out capture has
occurred. Existing-code repairs and their verification are in progress;
passing fixture tests are not model-performance evidence.

The new [paired-results page](RESULTS-R3.md) remains pending. T107 must
commit each complete-grid selection before held-out access, compare the
fresh untuned base with each selected model on both registered sets, and
report paired intervals or an explicit time-boxed incomplete outcome.
T107 plan (internal build note omitted), [lead scope decision](t107/Q167-decision.json).


## T107 update, 16 December 2026, 03:35 UTC

A-code epoch 3 stopped with 175 saved validation answers and 425 positions
still missing. Its deployment was confirmed absent at 03:05:52 UTC.
A-extract epoch 2 received its first score from 600 previously saved
responses. This is not equality with a prior score, a ranking or a
held-out result. The historical replay and measurement-spec preparation
failed; their causes and retained evidence are in the
[execution checkpoint](t107/execution-checkpoint-20261216T0335.json).

No epoch has been selected and no held-out request has occurred under
T107. Complete validation grids, paired comparisons and final resource
closeout remain pending. The historical T83 record above is unchanged.
T107 plan (internal build note omitted), [paired-results status](RESULTS-R3.md).


## T107 update, 16 December 2026, 04:29 UTC

The corrected historical replay reproduced both A-code epoch-1 and epoch-2
candidates byte-for-byte from their 600 saved validation records each.
A-extract epoch 1 timed out during offline verification. Its failed attempt
is preserved, and a single verification using the existing longer offline
API option is queued. No model request is repeated by this verification.
[Replay outcomes](t107/historical-replay-J1851/preservation.json).

The one authorized A-code epoch-3 continuation now has a committed
registration and hosting specification. It preserves 175 answers and admits
only 425 never-requested positions. Hosting is held for sufficient live
quota. B-code epoch 2 and B-extract epoch 3 validation remain running.
The four unused prospective registration pins were reissued with exact
field diffs; their specifications and load/test verification are pending.
[Q168 specification](measurement-hosts/a-code-e3-t107/spec.json),
[quota hold](t107/q168-developer-usage.json),
[registration amendment](t107/registration-reissue-q170.json).

No epoch has been selected and no held-out request has occurred. Historical
validation timing was independently verified for baseline planning, but
current full dispatch latency and paired evaluation remain unverified.
[Current results status](RESULTS-R3.md),
[timing verification](t107/managed-latency-verification.json).

## T107 update, 16 December 2026, 04:56 UTC

J1860 reproduced A-extract epoch 1 byte-for-byte from all 600 saved records
and exited successfully after 1,317 seconds. It used the existing offline
timeout option and made no model request. The earlier 1,200-second timeout
remains preserved. All four prospective hosting specifications are reissued
and committed with exact field diffs. Their load/test verification is queued;
the continuation hosts remain held. No epoch selection or held-out request
has occurred. The two existing B validation captures remain in progress.
[Replay receipt](t107/historical-replay-J1860/preservation.json),
[specification amendment](t107/Q168-Q170-pre-admission-amendment.json),
[current results](RESULTS-R3.md).


## T107 update, 16 December 2026, 05:29 UTC

J1847 and J1848 completed B-code epoch 2 and B-extract epoch 3 validation.
Each retained both samples of 300 responses. Their first samples have 3
and 22 invalid answers respectively, so both candidates fail the registered
maximum of 2. No answer or error was discarded. Both deployments are
confirmed deleted, at 05:22:40 and 05:25:13 UTC.
[Independent audit](t107/completed-b-captures-audit-20261216.json).

The remaining admission order is A-extract, A-code, B-extract, then B-code.
The accounts share one regional quota pool. A-code needs all 1,000 units
and follows A-extract cleanup. Under complete frozen lifecycle bounds,
both B grids are expected to miss required admission cutoffs and remain
not completed (time-boxed). Confirmed early cleanup may create an earlier
window, subject to the same bounds and priority. These are anticipated
dispositions, not selected epochs or final paired outcomes.
[Scheduling record](t107/admission-order-20261216.json),
execution plan (internal build note omitted).

Q170 verification remains queued. No continuation guard, epoch selection
or held-out request has run in this resumed session.


## T107 update, 16 December 2026, 05:40 UTC

J1864 passed all eight committed registration/specification loads and all
45 required tests. The receipt and exact test evidence are committed before
any continuation guard. No model request, selection or held-out access
occurred in this verification. A-extract remains first in the recorded
admission order. [Verification](t107/reissue-verification-q170.json),
[preserved test evidence](t107/q170-verification/preservation.json).


## T107 update, 16 December 2026, 06:57 UTC

J1872 saved all 301 missing A-extract epoch-3 responses and exited 0.
The existing guard J1867 confirmed deletion at 06:36:00 UTC and closed.
Owner J1870 exited 1 with `ProcessLockBusy`; that failure remains recorded,
and the exact contended lock is unverified. All 301 response hashes and
642 registration-bound artifact hashes match. Candidate verification and the
fresh shared-quota GET are queued through the existing path. No epoch
selection, repeated capture or held-out request has occurred.
[Capture and cleanup audit](t107/a-extract-e3-capture-cleanup-20261216.json),
[current results](RESULTS-R3.md).


## T107 update, 16 December 2026, 07:11 UTC

J1879 completed A-extract epoch-3 verification with 600 positions in 213
seconds. Its first sample has 15 invalid outputs, zero empty outputs and
zero request errors. The exact candidate and verification are committed
in `4270f469`. Epochs 1, 2 and 3 have 10, 16 and 15 invalid first answers
under the registered gate; epoch 2 includes 14 request errors and 2 invalid
outputs. All exceed the maximum of 2. The complete grid awaits the existing
registered selector; there is no selected model or held-out result.
[Verified candidate](recovery/bs1-r1/validation/a-extract-e3-lr03-bs1-r1/continuations/a-extract-e3-t107/candidate.json),
[complete selector inputs](t107/a-extract-selection-inputs.json).

J1880's fresh quota GET used `.env.round3-secondary` in `eastus2` and
confirmed 0 used of 1,000 GlobalStandard Count units at 06:59:18 UTC.
The exact receipt is committed in `5bbeec84`. The existing A-code guard
J1881 is ready and the owner is queued; no new deployment or capture has
begun at this checkpoint. The A-code lifecycle needs three durable slots.
The offline A-extract selector will start when another slot is available.
The selection deadline remains 18:00 UTC.
[Quota receipt](t107/q168-developer-usage-after-a-extract.json),
[current results](RESULTS-R3.md).


## T107 update, 16 December 2026, 07:30 UTC

A-code epoch 3's single authorized missing-only capture J1884 began at
07:26:02 UTC. Its exact segment was committed in `682dd5ca` before any new
dispatch: 125 sample-zero and 300 sample-one positions, disjoint from the
175 preserved original answers and their intents. Owner J1882 and guard
J1881 retain the immutable 11:25:42 UTC deletion deadline. This is an
in-progress validation capture, not a complete candidate or held-out result.
[Committed segment](recovery/bs1-r1/validation/a-code-e3-lr03-bs1-r1/continuations/a-code-e3-t107/segment-plan.json),
[host intent](measurement-hosts/a-code-e3-t107/intent.json).

A freed durable-job slot allowed the existing A-extract selector J1885 to
start at 07:26:03 UTC from the committed complete three-candidate map. It
requires fresh historical reconstruction; prior replay receipts do not
replace that proof. No formal selection result exists at this checkpoint.
[Selector inputs](t107/a-extract-selection-inputs.json),
execution plan (internal build note omitted).


## T107 update, 16 December 2026, 07:58 UTC

A-code epoch 3 captured all 425 new positions under J1884. Its owner
confirmed deployment absence at 07:46:22 UTC; owner J1882 and guard J1881
both exited successfully. J1886 verified all 600 positions in 60 seconds.
The complete candidate and selector input map are committed in `dcef746d`.
Epoch 3 has 10 invalid first answers, including 9 empty outputs. Epochs 1
and 2 have 4 and 1 invalid first answers. These are validation results,
not an epoch selection or held-out comparison.
[Candidate](recovery/bs1-r1/validation/a-code-e3-lr03-bs1-r1/continuations/a-code-e3-t107/candidate.json),
[selector inputs](t107/a-code-selection-inputs.json),
[cleanup](measurement-hosts/a-code-e3-t107/state.json).

A-extract selector J1885 failed before publication at a Git provenance
check after both historical workers returned. The selector looked for
1,046 later archived request/response files in an older snapshot commit.
Independent verification matched all 1,046 files to the committed main
archive. A narrow correction is being verified; the failed attempt is
preserved, and there is still no formal selection result.
[Selector implementation](../../labs/round3/recovery_select.py),
execution plan (internal build note omitted).

The fresh regional GET observed 0 of 1,000 GlobalStandard Count units used
at 07:48:41 UTC with `.env.round3-secondary` in `eastus2`. The complete
remaining B-extract grid fits its unchanged bounds after confirmed early
A-code cleanup. Its epoch-2 guard is ready and its owner is queued.
[Quota receipt](t107/developer-usage-after-a-code.json),
[full-grid admission check](t107/b-extract-grid-admission-20261216.json).


## T107 update, 16 December 2026, 08:16 UTC

The narrow Q102 archive-origin correction is committed in `c210c500`.
It binds only the exact later cont3 sample archive to committed main bytes,
while retaining the historical snapshot and dependency checks. The 57
existing selector tests passed. All eight new real-Git archive tests pass;
two Windows fixture failures remain preserved. J1895 is still checking the
real saved-proof dependencies. That metadata check does not perform ranking
or replace the fresh replay needed for formal selection. No epoch has been
selected and no held-out request has run.
[Repair and test history](t107/selector-q102-archive-repair/verification.json),
[preserved J1885 failure](t107/selection-J1885/preservation.json).

B-extract epoch 2 capture J1894 began at 08:10 UTC. Segment `cd0c6aa9`
preceded every new request and covers 441 new positions, with 159 earlier
answers preserved. Owner J1889 and guard J1888 keep the immutable
14:00:14 UTC delete-by. Capture and cleanup remain in progress. A-code's
600-position candidate and successful cleanup remain complete; its formal
selection is pending.
[B-extract binding audit](t107/b-extract-e2-binding-20261216.json),
[A-code capture and cleanup](t107/a-code-e3-capture-cleanup-20261216.json).


## T107 update, 16 December 2026, 08:20 UTC

J1895 completed successfully at 08:20:07 UTC, exit 0, after 595 seconds.
The eight new provenance tests passed. The real saved-proof metadata check
verified 5,872 dependency files, including all 1,046 later Q102 main archive
files, against the committed selector source. No ranking, fresh replay,
cloud call or held-out access occurred. The next formal selection still
requires fresh process-local proof. B-extract capture J1894 remains active
under owner J1889 and guard J1888 with the fixed 14:00:14 UTC delete-by.
[Exact metadata receipt](t107/selector-q102-archive-repair/J1895-metadata-check.json),
[test and failure history](t107/selector-q102-archive-repair/verification.json).

## T107 update, 16 December 2026, 09:32 UTC

A-extract now has a formal, committed `fallback_required` disposition. All
three complete candidates fail the registered invalid-output gate (10, 16
and 15 first answers, maximum 2). J1897 passed fresh reconstruction and
selection in 2,450 seconds. Commit `cfed2e74` precedes any held-out call.
The LR0.1 fallback is not run (T107 time-box/scope), and no substitute model
is selected. [Selection](recovery/bs1-r1/selection/a-extract.json),
[exact receipts](t107/selection-J1897/preservation.json).

B-extract epoch 2 remains incomplete: 384 new and 159 unchanged prior
responses cover 543 of 600 positions. There are 57 never-requested positions
and no unresolved intents. Capture J1894, owner J1889 and guard J1888 failed;
their exact outcomes are retained. Existing cleanup J1899 confirmed deletion
at 09:31:17 UTC, before the fixed deadline. No repeat capture or isolated
epoch-1 host is admitted. This partial grid supplies no selection or quality
claim. [Partial audit](t107/b-extract-e2-interruption-20261216/partial-audit.json),
[cleanup reconciliation](t107/b-extract-e2-interruption-20261216/closeout.json).

A-code fresh selection J1900 is running. After a qualified committed choice,
Q177 requires an offline measurement of the existing host-loading path;
if it cannot fit the 300-second admission window with margin, the host stays
unadmitted. No proof, grace, lifetime or sealing rule changes. No held-out
call or round-3 paired result exists at this checkpoint.
[Decision](t107/Q177-decision.json), [current report](RESULTS-R3.md).


## T107 update, 16 December 2026, 09:42 UTC

A-code now has a qualified, committed selection: epoch 2. J1900 completed
at 09:40:37 UTC, exit 0, after 578 seconds. Fresh reconstruction and the
registered selector covered the complete three-epoch grid. Epochs 1, 2
and 3 have 4, 1 and 10 invalid first answers respectively; only epoch 2
passes the maximum of 2. Commit `d51e3818` preserves the exact selection
and publication before any held-out call. The selection records
`heldout_eligible: true`; no held-out outcome is implied.
[Selection](recovery/bs1-r1/selection/a-code.json),
[exact publication reference](recovery/bs1-r1/selection/a-code-publication.json),
[job and fresh replay receipts](t107/selection-J1900/preservation.json).

Q177 offline preparation was queued once at 09:42 UTC, after that commit.
Its duration and the subsequent timed `load_spec` remain pending. No
held-out host is admitted and no held-out request has occurred. B-code
priority decision Q178 remains pending. A-extract's `fallback_required`
disposition and B-extract's incomplete grid remain unchanged. There is
still no round-3 paired result. The historical updates above are preserved.
[Q177 decision](t107/Q177-decision.json),
[current report](RESULTS-R3.md), execution plan (internal build note omitted).

## T107 update, 16 December 2026, 10:35 UTC

Offline preparation J1902 completed successfully at 10:04:08 UTC, with
1,043 job seconds and 1,038.872 seconds measured inside `prepare`.
Commit `9741eb5f` preserves its exact specification, timing and job log,
after the qualified A-code selection in `d51e3818`. The single timed
`load_spec` required by Q177 is queued. Preparation time does not replace
that separate measurement. No held-out host or request has been admitted.
[Exact preparation evidence](t107/q177-prepare-J1902/preservation.json),
[committed specification](measurement-hosts/a-code-selected-t107/spec.json),
[timing decision](t107/Q177-decision.json).

Q178 resolved the priority question at 09:43:43 UTC: A-code held-out hosting
has priority. Both B-code operations remain held until Q177 settles A-code
without a host. Any B admission must still meet the complete-grid, fresh
quota, four-slot and cutoff requirements. No paired result is available.
The earlier dated updates remain unchanged.
[Priority decision](t107/Q178-decision.json), [current report](RESULTS-R3.md).


## T107 update, 16 December 2026, 10:50 UTC

The single timed load J1904 completed at 10:48:51 UTC, exit 0, after
775 job seconds. It reproduced the specification committed in `9741eb5f`.
The measured load took 771.401 seconds, exceeding the unchanged 300-second
startup window. Q177 leaves A-code tuned hosting unadmitted. No guard,
owner, model request or held-out capture was launched. The exact timing
and original log are preserved. Q179 permits no second timing run or
implementation, source, grace or proof change.
[Timed-load evidence](t107/q177-load-J1904/preservation.json),
[Q177](t107/Q177-decision.json), [Q179](t107/Q179-decision.json).

Q178 now permits considering both remaining B-code validation operations
together. The fresh quota GET is queued; admission still requires at least
400 free regional units, four free durable slots and the unchanged cutoffs.
No B host is yet admitted, and no round-3 paired result is available.
[Q178](t107/Q178-decision.json), [current report](RESULTS-R3.md).

## T107 update, 16 December 2026, 11:22 UTC

Both remaining B-code validation operations were admitted together after
Q177 settled A-code without a host. J1905's fresh quota GET observed 0 of
1,000 shared regional units used at 10:52:16 UTC; 400 were required.
The job inventory had zero running jobs against a six-slot limit, with
four required. Admission evidence was committed in `8dee8897`.
[Admission check](t107/b-code-grid-admission-q178.json),
[quota receipt](t107/developer-usage-q178.json), [Q178](t107/Q178-decision.json).

Epoch 3's full lifecycle J1907 started at 10:58:05 UTC. Epoch 1 uses guard
J1906, owner J1908 and capture J1910. Its host intent was committed in
`da08c440` before bind J1909. The bind succeeded at 11:15:23 UTC. The exact
382-position segment (82 sample zero and 300 sample one) excludes all 218
retained positions and was committed in `b283bfd7` before J1910 started
at 11:20:23 UTC. Both captures remain active at this checkpoint.
[Observed job snapshot](t107/b-code-capture-starts-20261216.json),
[binding audit](t107/b-code-e1-binding-20261216.json),
[committed segment](recovery/bs1-r1/validation/b-code-e1-lr03-bs1-r1/continuations/b-code-e1-t107/segment-plan.json).

The two T107 hosts use DeveloperTier, capacity 200. Their immutable deletion
deadlines are 14:59:00.510935 UTC for epoch 3 and 16:06:57.458455 UTC for
epoch 1. Capture completion, confirmed cleanup, committed raw evidence and
existing candidate verification remain required. An epoch-3 sample-zero
candidate file alone does not prove both samples or cleanup. No partial
grid is selected. [Resources](../RESOURCES.md), [spend](../SPEND.md),
execution plan (internal build note omitted).

A-code's tuned host remains unadmitted after the measured 771.401-second
load exceeded the unchanged 300-second window. The existing evaluator
requires both primary roles to have real ready identities. It therefore
cannot supply a base-only A-code run to establish the 400 successful calls
required by Q173 for B-code's baseline forecast. B-code validation may
finish, but its paired result remains incomplete under that dependency.
No held-out request or round-3 quality claim exists. Earlier dated bytes
are preserved unchanged. [Timing evidence](t107/q177-load-J1904/preservation.json),
[Q172 and Q173](t107/Q172-decision.json), [current report](RESULTS-R3.md).

### T109 update (16 December 2026, 15:40 UTC)

T109 continues T107 while agent_b is unavailable (O70), under O67 and O69.

B-code's grid is complete:
- Epoch 1: verified by J1913, committed in `be8e72fa`.
- Epoch 2: committed earlier.
- Epoch 3: J1907 finished, with cleanup confirmed at 12:13:05 UTC.

The existing selector (J1928) returned `fallback_required`. Epochs 1, 2 and 3 have 5, 3 and 3 invalid first answers against the registered maximum of 2. This was committed in `13f4f177`, and no B-code held-out run follows.

The O67 1,800-second round3 startup grace is now committed in `7cf5309c`, as an in-process wrapper (`labs/round3/o67_grace.py`). It does not edit `measurement_host.py`, because T107 continuation registrations pin that file's hash. The first attempt, `fbf23198`, edited the file and broke reconstruction (J1926); that has been reverted byte-for-byte.

A-code's tuned specification is being prepared under the new grace (J1927). No held-out request or round-3 quality claim exists at this update. Earlier dated bytes are preserved unchanged.
[Current report](RESULTS-R3.md#t109-update-16-december-1540-utc),
[B-code selection](recovery/bs1-r1/selection/b-code.json).

### T109 final update (17 December 2026, 09:00 UTC)

T109 closes T107's round-3 scope at the time-box. The A-code paired held-out comparison is not completed (time-boxed) after seven attempts. The last attempt (o67r7) measured the untuned base on sealed-v3 (100 of 100), but the tuned host's owner went stale and the guard deleted it before any tuned request. The base frozen-round1-test cell failed its hosting-window check. A-extract and B-code are `fallback_required`, and B-extract is not completed (time-boxed). Round 3 has no held-out before/after result for any pack, and no round-3 quality claim is made. Both o67r7 hosts are deleted.
[Final outcome](RESULTS-R3.md#t109-final-outcome-17-december-0900-utc).
