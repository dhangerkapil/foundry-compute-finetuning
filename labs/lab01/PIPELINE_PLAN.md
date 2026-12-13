# Baseline, cleanup and training pipeline

This implements the lead's baseline-first ordering. One durable process waits for the separately started pattern baseline, checks both workflow baselines, posts their receipt, confirms owned GPU deletion, submits the four fixed jobs and runs the existing finalizer.

Acceptance checks:

- The baseline batch is always evaluation-only. `--no-submit` remains a compatibility option. Only the pipeline admits training. The batch completion receipt identifies the managed deployment creation and includes both coding sweeps. Lifecycle receipt reads use the bounded sharing-conflict retry.
- Admission requires all four complete frozen pattern runs, both full coding sweeps, and exactly 218 and 212 successful unique workflow calls. Workflow manifests, request hashes, case hashes, prompts and input hashes must match the current frozen contract and named deployment.
- A gate completed after the fixed resource deadline is refused. At expiry, the pipeline attempts owned cleanup even if the separate observer died, records its outcome, notifies both tasks, and never admits training. A stale observer receipt (older than 180 seconds, missing, or future-dated `updated_at`) triggers one warning per recipient and never early deletion. No resource creation or lifetime extension is available.
- A failed baseline child, gate notice or evidence write leaves the pipeline guarding the original deadline. It does not retry uncertain external effects. The baseline child also has a timeout bounded by the remaining lifetime. If the observer confirms deletion first, the pipeline exits with the original error.
- Both owner and workflow tasks receive a journalled gate notice before normal cleanup. Known pre-append CLI validation rejections are safe to retry. Timeouts, crashes and unclassified errors remain unknown until reconciled against bus history. A notification failure cannot suppress expiry cleanup.
- `evidence/lab01/sft-admission-gate.json` is written through the settings sanitizer before notices. It then records gate notices, cleanup, each admission and their ordered events. Private CLI diagnostics are excluded. This path is part of the committed evidence tree; a pending or failed receipt is not proof that the gate passed.
- Cleanup uses the explicit deployment name, owner, private receipt and separate public receipt. Training begins only after a closed lifecycle receipt for the same creation exists.
- After confirmed deletion, a journalled best-effort command releases the compute lease. Failed or unknown outcomes remain visible and cannot recreate a resource.
- The managed cleanup command updates `evidence/RESOURCES.md`. The pipeline appends one time-based hosting reconciliation to `evidence/SPEND.md` for this creation. It reconciles the existing allowance, adds no new allowance, and labels unavailable rates or timestamps UNVERIFIED.
- Workflow timestamps identify first and last request starts. The existing cache does not capture exact response completion times.
- A restart reuses the saved gate, cleanup and submission journals. Existing jobs are never replaced. A failure keeps evidence for a later resume.
- Tests use temporary files and mocked cloud/bus operations. They challenge missing and mismatched evidence, expiry, ordering and resumed admissions.

The dedicated retained-deployment cleanup task remains responsible for tuned deployment expiry. The pipeline does not claim training or deployment will finish before the current owner session ends.

## Recovering a notice failure

Read the private pipeline journal and AgentBus notice history. If this job is
guarding expiry, stop it with AgentBus before restarting; two pipelines must
never write the same journal. Keep the same receipt, journal and task arguments.
Add `--reconcile-notice T8=recorded` only when history proves that notice exists.
Use `--reconcile-notice T8=absent` only when the failed attempt appended nothing.
The option may be repeated for the owner task. It records the previous state,
time and operator's decision, then skips a recorded notice or retries an absent
one. Remove the option on later ordinary restarts. Definite validation failures
already have state `failed` and can be retried without a reconciliation option.

The pipeline does not clear an expiry failure on restart. It can retry unconfirmed
owned cleanup and post its confirmed result, but it cannot admit training after
that failed gate. The parent task must record any changed experiment separately.

## Sweep time preflight

Before either coding sweep starts, `batch.py` checks the original deployment
identity and counts the unique frozen sweep requests still absent from its
matching response cache. It refuses changed request contracts, changed cache
envelopes, missing main-response latencies, and changed deletion deadlines.

For each pack, the estimate is the remaining request count divided into batches
of eight, rounded up, multiplied by 1.5 times the measured main coding p95
latency. Each pack also gets 60 seconds of overhead. The nearest-rank p95 and
the safety factor make this a conservative planning estimate, not a guarantee.
It must fit before the original expiry minus the 180-second fresh-call guard
and a measured reserve for both workflow baselines. The reserve is retained
even when workflow results already exist. The evaluator and lifecycle still
enforce the fixed deadline on every fresh call and on cleanup.

The workflow reserve uses the retained mc6b `outputs/lab03a/base/calls.jsonl`
and `outputs/lab03b/base/calls.jsonl` caches. It verifies 218 and 212 unique
successful calls against frozen case IDs, reconstructed requests, the source
deployment lifetime and `workflow-baseline-handoff.json`. It does not depend
on scored case hashes. The budget assumes eight concurrent case batches and
two sequential steps per case. The live runner queues extraction and coding
as independent requests; the sequential budget is a conservative assumption.
Its estimate is `ceil(cases / 8) * 2 *
max(extract p95, code p95) * 1.5 + 60` seconds. Adding the two estimates assumes
3A and 3B run sequentially, even if the live jobs overlap. The reserve is at
least 600 seconds. This includes slower observed request tails and the assumed
sequential schedule; it is still a planning estimate.

The settings sanitizer writes `evidence/lab01/sweep-time-budget.json` on both
admission and refusal. The receipt includes exact remaining counts, the latency
observation count and nearest-rank p95, the estimate and available time. A refusal starts no sweep
calls and never extends the paid lifetime. Tests in `test_sweep_budget.py` use
temporary caches and clocks; `test_batch.py` checks refusal before sweep calls.
The workflow basis also records each raw cache hash, handoff hash, frozen
request hash, call counts, step p95 values and the sequential scheduling rule.

On refusal, the owner must promptly post a notice to T6 and T8 with the budget
receipt and decide whether any independent work can still use the remaining
window. If none can, stop the waiting batch or gate jobs through AgentBus and
run owned early cleanup with the exact original receipt and deployment name.
Record confirmed deletion and the spending reconciliation. Do not leave the
GPU idle merely to wait for expiry. Do not extend the deadline or bypass the
refused preflight; the normal fixed-expiry cleanup remains the backstop.

## Verification trace

| Review finding | Deliverable | Offline acceptance |
|---|---|---|
| F180 | Deadline cleanup, stale warning and failure guard in `pipeline.py` | `test_pipeline_expiry.py`, `test_pipeline_guard.py`: no early delete, same owned creation, cleanup once after confirmation, no admission, notices to both tasks |
| F181, F182 | Evaluation-only `batch.py`, shared receipt reader | `test_batch.py`: default and legacy flag never submit, transient read lock recovers |
| F183 | Journalled failure classification and reconciliation option | `test_pipeline_notices.py`: retry only confirmed absence, no replay of unknown sends, preserve successful recipients |
| F184 | Real gate and cleanup checks; submission receipt reuse | `test_pipeline.py`: reject another creation or missing sweeps, refuse unconfirmed cleanup, resume after two accepted jobs |
| F185 | Sanitized public gate, cleanup and admission receipts | `test_pipeline_evidence.py`: publication order, redaction, write failure prevents admission, one ledger reconciliation |

All external operations are mocked in these checks. Live baseline completion,
GPU absence, SFT and final evidence remain T6's acceptance work. Tests do not
establish live cleanup or successful training.

Known limitation: the gate retries invalid evidence as well as missing evidence
until the original fixed deadline. A permanent mismatch can therefore consume
the remaining planned GPU window, but it never admits training or extends the
expiry. Coordinate a confirmed permanent mismatch with the owner before early
cleanup, because a separate baseline writer may still be using that deployment.

## Sources

- [Workshop plan](../../docs/PLAN.md)
- [T6 implementation and evidence trace](../../docs/T6-IMPLEMENTATION.md)
- [Pipeline implementation](pipeline.py)
- [Managed lifecycle and owned cleanup](../lab00/managed_base.py)
