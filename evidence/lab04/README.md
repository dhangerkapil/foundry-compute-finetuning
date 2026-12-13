# Lab 4 evidence: MAI RFT and successor access

Current snapshot 2026-12-12T00:10:56+00:00: **succeeded training**, **scored serving**.
Read the [scorecard](scorecard.md), [rendered report](scorecard.html) and
[manifest](manifest.json). Only `t75` and its Q34-authorized `t75-retry1` use the
exception to the unavailable deployed-base comparison. No base score or
fine-tuning improvement is implied.



## Attempts kept separately

| Attempt | Job | Status | Service-reported billed hours | Final model |
|---|---|---|---:|---|
| [First attempt](t75/training-status.json) | `ftjob-01027c3d0dd14a3eadbc219497c7cf3a` | failed | 0.000 | No final model |
| [Q34 corrected retry](t75-retry1/report-status.json) | `ftjob-e2c79e98a86149efbf52a1795260b782` | succeeded | 1.250 | Returned |

Reported hours are service usage evidence, not invoices. A failed attempt cannot establish completion cost.

Q34 authorizes this one corrected retry with `pass_threshold = 0.5`. The executable revision 1.2.0 grader source is unchanged; the request hashes confirm that ([first request](t75/training-request.json), [retry request](t75-retry1/training-request.json)). Training settings and frozen datasets remain fixed. This is a configuration correction, not selection on frozen-test results ([exact payload difference](t75-retry1/retry-payload-diff.json)).


The accepted Developer job `ftjob-e2c79e98a86149efbf52a1795260b782` uses 40 training tasks and 10 validation
tasks, current grader revision 1.2.0, one epoch and evaluation interval 1.
All requested hyperparameters are in the [admission receipt](t75-retry1/training-submit.json).
The prepared training messages use developer instead of system roles, following
the pinned MAI example; text, grader metadata and original corpus remain unchanged
([transformation and hashes](t75-retry1/preparation.json)). The 20 frozen test tasks were
not uploaded. Ten of those are a realistic-style synthetic subset, not additional
examples and not human gold ([data pack](../../data/packs/mai-code-repair/README.md)).

## Read the three evidence sources separately

1. [Service validation rewards](t75-retry1/telemetry.json): first and final mean grader
   reward on the 10 training-validation tasks, including the edit penalty.
   Record the actual step labels and whether step 0 exists. Aggregate rewards
   are not pass@1 and permit no paired significance test.
2. Final tuned deployment: frozen 20-task pass@1, when serving succeeds.
3. Frontier deployment: a different-model reference on those same 20 tasks.

The [serving outcome](t75-retry1/serving-outcome.json) records GlobalStandard first and
any further advertised tuned SKU attempted. Owned serving must be removed after
scoring, with an independent expiry bound. See [resources](../RESOURCES.md) and
[spend](../SPEND.md). Billing fields remain unreported when the service omits them;
wall time is not substituted for billed job-hours
([accounting](t75-retry1/accounting-summary.json), [billing guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
This run's uploaded files are archived and deleted ([cleanup](t75-retry1/artifact-cleanup.json)).

The lead accepted the conservative bound in Q33: cancellation is requested at
service creation plus **170 minutes**, within an absolute **three-hour** limit.
The remaining ten minutes are a confirmation margin. Queue or preemption time
can consume this wall-clock allowance, leaving less actual training time; this
is not a measurement of billed job-hours ([accepted execution plan](../../docs/T75-IMPLEMENTATION.md),
[guard deadlines](t75-retry1/guard-watch.json)). If the cap ends the job without a usable
model, tuned serving and its comparison remain unavailable. That outcome is not
a completed comparison or completed training result. Q34 authorizes one corrected
retry only; it does not authorize automatic repeats or a further attempt.

## What changed since T5

T5's admission job was immediately cancelled and its input files deleted.
The [historical V3 receipt](v3-developer-tier-wire.json) used an older grader;
the [current revision's runtime receipt](python-runtime-revision-1-2-0-grader-check.json)
is separate. Neither is a model quality result. Original deployment failures,
runtime checks and split audit remain available at their existing paths.
The historical [blocker](blocker.json) is superseded for training by T75's explicit
authorization, not by a claim that deployed-base access was granted.

The new account catalog reports MAI1 inference deprecation **2027-02-09**,
where the earlier snapshot reported **2026-12-09**. These are dated catalog
observations, not a proven reason for the older feature rejection
([current catalog](t75/catalog.json), [earlier catalog](base-catalog.json)).

## MAI-Code-2 switch

The six-hour, GET-only AgentBus monitor is registered and running with `always`
enabled ([registration](t75/access-monitor-registration.json)). The current
[E7 probe](t75/mai-code-2-probe.json) and [secondary check](t75/secondary-access.json)
find no MAI-Code-2-Flash catalog entry. MAI feature-registration changes also
trigger a notice; quota and catalog visibility never prove deployment admission.
The monitor never deploys or requests access.

Change model ID, version and SFT/RFT in
[`model-config.json`](../../labs/lab04/model-config.json) only after the exact
method is verified. Use a fresh `--run-key` and preserve this run's evidence.
Restore the same-model baseline and full paired evidence requirement when a
successor base is deployable. Follow the concrete
[switch steps](../../docs/labs/lab04.md#switch-when-mai-code-2-flash-access-arrives).

## Sources

- [RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Customer cost method](../../docs/labs/lab04-cost-model.md)
- [T75 plan and acceptance trace](../../docs/T75-IMPLEMENTATION.md)
- [Current scorecard](scorecard.md)
