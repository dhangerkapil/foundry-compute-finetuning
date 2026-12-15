# Lab 2 all-label RFT feasibility pilot

**11 December 2026: pilot cancelled at 17:24:31 UTC after its guard was lost.**
The [terminal receipt](result.json) records
`ftjob-9b660d08df914e2493dfcf646fbbfdac` with no fine-tuned model. The
[checkpoint list](checkpoints-99999.json) is empty. One cancellation request
was made and terminal cancellation was confirmed ([cancellation](cancel.json)).
No adapter or RFT quality comparison was produced. The comparison remains
**unavailable**.

The lead selected Q29 route A: close this delivery's RFT scope as a **documented
limitation of the bounded preview**, with no new training. Final review follows
the guard corrections and cleanup. The separate Programmed Training smoke is
complete. This disposition makes no RFT improvement claim and does not mean
every future technical route is exhausted
([delivery disposition](../../../../docs/T11-IMPLEMENTATION.md#delivery-disposition-11-december-2026),
[Q29 receipt](delivery-disposition.json)).

The [recorded bound](active-bound.json) allowed USD 280, with cancellation at
**19:23:35 UTC** and an absolute confirmation deadline of **19:38:35 UTC** on
11 December 2026. These were client controls, not a service-enforced billing cap.

The service's [submission estimate](training-submit.json) was **07:18:35 UTC on
12 December 2026**, 15 hours 10 minutes after creation. That is **4.67 times**
the 195-minute cancellation window. Queue time counts against that window.
This was a service estimate, not measured step throughput. It made cancellation
without an adapter the likely outcome under the recorded allowance, even with
a working guard. The saved [queue events](events-00029.json) report that the job
was waiting behind other jobs after preprocessing.

## Guard failure history

The first guard, J493, failed at 16:08:39 UTC while reconciling a nullable
non-RFT list row. J494 did not start until 16:09:36 UTC, leaving a gap of about
57 seconds. J496 later adopted the same exact job after the parsing fix, with
no new training submission or upload
([initial error](watcher-error.json), [historical recovery](guard-recovery.json)).
That recovery did not provide lasting protection: J496 was lost at 16:17:38 UTC
when the preceding agent session ended. Its last heartbeat was 16:17:32 UTC.
The old generation `ab9ede2e0688421399446d4aeaa34b2c` must not be described as a
live guard. Protection cannot be established after that last heartbeat; the
guard was confirmed lost at 16:17:38 UTC. J504 cancelled the exact recorded job
at 17:24:31 UTC
without a replacement submission ([guard loss and intervention](guard-loss-rescue.json)).
The earlier readiness receipt cannot establish current protection. The
[continuation procedure](../../../../docs/T11-CONTINUATION.md) distinguishes
inspection, recovery of an active job and preparation of a new experiment.

## Observed training telemetry

The [terminal events](events-99999.json) report that fine-tuning started at
16:20:10 UTC, while the guard was absent. They contain these reward observations:

| Step | Training mean reward | Validation mean reward |
|---|---:|---:|
| 1 | 0.71875 | 0.81 |
| 6 | 0.50 | 0.82 |
| 10 | 0.78125 | Not reported |

The [archived result file](terminal-artifacts.json) contains all ten observed
training steps. The [saved reward curve](training-telemetry.png) plots them,
plus the two validation observations, without interpolating missing values.
Its [data and source hash](training-telemetry.json) make the chart reproducible
with the [plotting code](../../../../labs/lab02/plot_pilot_telemetry.py).

These are training and validation observations, not frozen-test quality. The
events contain no `total_steps`, so the guarded forecast could not derive a
completion time under its required metric contract. Cancellation occurred
before the planned time bound because protection had failed, not because a
measured completion forecast exceeded it. Actual billing remains unverified
([terminal result](result.json), [spend log](../../../SPEND.md)).

## Frozen preparation

The [preparation manifest](preparation/manifest.json) records the fixed seed
20261211, original and selected row-ID hashes, source and output hashes, and
the unchanged exact-code grader. Selection is recomputed from the validated
frozen source: choose one row per `(subtask, code)` by the lowest
`SHA256(seed|subtask|code|id)`, breaking ties by ID. The
[selected IDs](preparation/selected-train-ids.json) and
[per-label counts](preparation/label-counts.json) make the choice reviewable.

| Taxonomy | Original training rows | Pilot rows | Pilot share |
|---|---:|---:|---:|
| Dispute | 250 | 37 | 10.2% |
| MCC | 500 | 283 | 77.7% |
| Settlement break | 250 | 44 | 12.1% |
| **Total** | **1,000** | **364** | **100%** |

All 364 observed taxonomy-and-code labels are represented. This is the minimum
all-label subset, not a representative sample: the original taxonomy shares
were 25%, 50% and 25%. UNKNOWN falls from 100/1,000 to 3/364, one per taxonomy
([selection manifest](preparation/manifest.json)). No rows are duplicated and
no new labels are generated.

Validation retains **100 rows**. The frozen evaluation retains **300 test and
20 realistic rows**, with the original system and user messages. The training
and validation files use the documented single-user conversion, preserving the
instruction and case text. The original source and earlier prepared files are
unchanged ([manifest](preparation/manifest.json),
[preparation code](../../../../labs/lab02/pilot_prepare.py)). Realistic rows are
agent-written stand-ins, not human gold.

## Allowance and unavailable comparison

The [pilot allowance](../budget-pilot-v3.json) was **USD 280**. The planned project
envelope at submission was **USD 775.03**, after the cancelled attempt released USD 244 of its
unused allowance. These are planning figures, not measured billing
([spend reconciliation](../../../SPEND.md)). The observed steps do not include
the service's total step count, so they do not support the guarded completion
forecast; the service estimate above is retained separately.

The [current evidence index](../trackA/README.md) selects this cancelled pilot
and preserves the baseline comparison contract. The **historical cancelled
full-data attempt** remains separately recorded: its
[terminal probe](../oss120b-user-v2/result-file-probe-1797004463.json) reports no
trained model, no checkpoints and a header-only result file with zero data rows.

This cancelled pilot produced no adapter to serve. A future successful attempt
must verify its serving route and score the full frozen test and realistic sets.
A completed evidence pack still
requires the base comparison, labelled SFT comparator, paired 95% interval,
scorecard, charts, observed examples, real reward telemetry and cost-latency
report. A cancellation without an adapter leaves those outputs unavailable;
it is neither a zero score nor a finding of no significant difference
([required evidence](../../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)).

Future work must use the observed telemetry to review batch size, record a
separate budget and prove guard survival after its owner session ends before
any paid submission. Those are reopening conditions, not another dispatched
experiment ([continuation](../../../../docs/T11-CONTINUATION.md)).

## Cleanup

The two [input uploads](inputs-cleanup.json) were deleted. The result file and
both generated evaluations were also deleted, with subsequent GET requests
returning 404 ([cleanup and observations](generated-artifacts-cleanup.json)).
The [terminal archive](terminal-artifacts.json) retains result contents and
evaluation metadata. No adapter or serving target was created. The cancelled
job record is retained as evidence.

The [independent monitor](independent-monitor.json) runs a read-only check every
five minutes. It flags a heartbeat older than 60 seconds at that cadence,
not within a guaranteed 60-second response time. This terminal pilot requires
no active guard and the monitor starts no paid work.

## Sources

The [historical status archive](historical-status.jsonl) preserves all 36 original
polling files. Each JSONL row records the original filename, SHA-256 and exact
UTF-8 content. New guards keep one latest status, full receipts on changes,
and compact JSONL observations for unchanged polls
([runner](../../../../labs/lab02/run_pilot.py)).

- [Pilot preparation manifest](preparation/manifest.json)
- [Exact-code grader](preparation/grader.json)
- [Pilot budget](../budget-pilot-v3.json)
- [Accepted pilot job](training-submit.json)
- [Current pilot status](training-status.json)
- [Confirmed cancellation](cancel.json)
- [Terminal result](result.json)
- [Terminal checkpoint list](checkpoints-99999.json)
- [Terminal events and observed rewards](events-99999.json)
- [Archived terminal result file](terminal-artifacts.json)
- [Reward chart and source data](training-telemetry.json)
- [Reward plotting code](../../../../labs/lab02/plot_pilot_telemetry.py)
- [Q29 delivery disposition](delivery-disposition.json)
- [Input cleanup](inputs-cleanup.json)
- [Generated-artifact cleanup](generated-artifacts-cleanup.json)
- [Independent monitor registration](independent-monitor.json)
- [Guard loss and intervention](guard-loss-rescue.json)
- [Active bound](active-bound.json)
- [Guard recovery without resubmission](guard-recovery.json)
- [Initial guard failure](watcher-error.json)
- [Queue events](events-00029.json)
- [Continuation and recovery](../../../../docs/T11-CONTINUATION.md)
- [Spend log](../../../SPEND.md)
- [T11 implementation and serving contract](../../../../docs/T11-IMPLEMENTATION.md)
- [Workshop evidence standard](../../../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
