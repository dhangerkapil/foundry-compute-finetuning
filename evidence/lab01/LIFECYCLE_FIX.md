# Managed baseline receipt resilience

T31 supports T6. A transient Windows `PermissionError` during atomic replacement of the ready receipt caused the lifecycle's `finally` block to delete a healthy baseline before its original expiry. The owner confirmed the original `WinError 5` after cleanup completed. A retained temporary receipt had status `ready` and the same failure timestamp.

The [lifecycle implementation](../../labs/lab00/managed_base.py) now retries only receipt read/replacement `PermissionError`, for eight attempts with seven seconds of total backoff. It retains the complete temporary file while retrying and leaves the old receipt intact until replacement succeeds. Complete temporary files are intentionally retained after final replacement failure for incident forensics. The scoped evidence/**/*.json.*.tmp ignore prevents accidental publication; outputs is already ignored.

Observation retries ARM 408, 429 and 5xx, HTTP transport failures, Azure client-authentication failures, receipt permission failures and the named receipt-lock error. A successful ARM GET resets the ten-minute outage clock. A stale local receipt still stops new evaluator calls after 180 seconds. The original fixed expiry never moves. Ownership or creation mismatch, template mismatch, accelerator breach, fatal service state, other ARM 4xx and the thirty-minute provisioning timeout remain fatal.

Retry events identify the failed operation: a local receipt read, an ARM GET, receipt publication or a registry update. The ten-minute timeout reports the last failing operation. Persistent local read failures stop the loop before it reaches ARM, so this timeout does not by itself prove an ARM outage. These paths are covered by the [observation regressions](../../harness/tests/test_managed_observation_recovery.py).

If receipt writes remain blocked while ARM GETs succeed, the outage clock keeps resetting. The [evaluator gate](../../labs/lab01/evaluate.py) stops new calls after 180 seconds without a receipt refresh. An already-ready deployment can therefore remain allocated and billed but unusable by the evaluator until its original fixed expiry, up to the script's two-hour lifetime. Dedicated GPU allocation is billed while retained ([Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)). For a stale `<receipt>.lock`, first confirm through the owning BuildCoordinator job that no writer is alive, then remove only that stale lock. Alternatively, run the lifecycle's `delete` action early with the same name, private and public receipt paths, and saved accelerator bound. Never clear a live writer's lock. Confirm deletion through the receipt or stderr recovery event and reconcile the registry if persistence failed.

If receipt access remains unavailable at cleanup, the process uses its last in-memory owned receipt, confirms the current ARM account/name/model/template and exact createdAt, and deletes only that creation. Receipt and registry writes are best effort after confirmed absence. Emergency persistence takes the same private-receipt lock as normal publication. It preserves existing terminal statuses and deletion timestamps, and skips unreadable receipts instead of overwriting an unknown result. An available terminal receipt repairs a readable stale companion receipt. A DELETE already sent by this process stays recorded as `deleted`, with its original absence-confirmation timestamp if known, even if final publication fails. Stderr events name the receipt and registry recovery paths and retain the DELETE timestamp. Missing or changed creation identity refuses deletion. These cases are covered by the [cleanup audit regressions](../../harness/tests/test_managed_cleanup_audit.py).

Readiness is printed only after successful publication returns `ready`. A receipt already requesting deletion keeps the observer from announcing readiness or treating a failed service state as a fresh provisioning failure. Fatal observations outside requested deletion still trigger cleanup even when receipt publication fails ([implementation](../../labs/lab00/managed_base.py)).

The original exception is printed before cleanup starts. A safe error type and timestamp are recorded in the receipt. This avoids waiting for deletion polling to expose the first failure.

`--max-accelerators 1` sets a stricter observed accelerator ceiling for the replacement experiment. The default remains eight. The ceiling is saved with the receipt and cannot change on resume. A mismatch reports the exact saved --max-accelerators argument. The fixed deletion deadline never moves. An ownership mismatch, accelerator breach or fatal service state still triggers the existing failure/cleanup path.

## Acceptance and verification

| Criterion | Evidence |
|---|---|
| A short reader conflict does not cause early deletion | Fake lifecycle test injects a ready-receipt replacement failure and reaches the original expiry |
| Reads and writes retry only permission errors | Focused tests check transient read/write success and fatal non-permission errors |
| Persistent conflicts remain bounded | Test verifies seven sleeps totaling seven seconds |
| The original fatal error is visible before cleanup | Fake accelerator breach asserts stderr before the cleanup callback |
| The one-accelerator ceiling and deadline survive restart | Test rejects a changed ceiling and verifies the saved deadline |
| A single service, transport, token or receipt blip does not cause early deletion | Seven transient categories reach the unchanged fixed expiry |
| A sustained observation outage has a finite bound | Ten minutes without a successful GET triggers owned cleanup |
| Persistent local I/O failure cannot suppress verified cleanup | Read/write failure tests confirm deletion; six wrong-ownership variants refuse it |
| Retry diagnostics distinguish local receipt failures from ARM failures | Read and ARM outage tests assert the failed operation and timeout cause |
| Emergency persistence cannot overwrite another writer's terminal outcome | Canonical lock, terminal timestamp and unreadable-receipt regressions |
| A successful DELETE survives a final receipt-publication failure in the audit trail | Private and public write-failure cases require one DELETE and a `deleted` result |
| Requested deletion cannot advertise readiness | Saved and concurrent deletion cases suppress ready stdout; failed-state cases keep observing |

All six [focused regressions](../../harness/tests/test_managed_receipt_resilience.py) passed in durable job J226. No cloud operation was performed by this support task. The T6 owner verifies the replacement deployment separately.

The expanded recovery batch passed all 39 tests in J249 (exit code 0): 20 [observation and emergency-cleanup tests](../../harness/tests/test_managed_observation_recovery.py), those six receipt tests, and 13 existing lifecycle tests including concurrent deletion races. The tests make no cloud calls.

The T38 review repair batch passed all 58 mocked tests in J262 (exit code 0, 4.19 seconds): 17 independent cleanup audit cases from T42, 22 observation cases, six receipt resilience cases and 13 existing lifecycle cases. This includes fatal observations combined with failed receipt writes. The acceptance table above maps the fixes to their regression evidence. No cloud calls or observer restarts were performed in this repair run. An observer already running keeps its loaded code; adopting this revision requires an owner-controlled restart using the same saved receipt and original expiry. A live restart is outside this support task's scope.

## Sources

- [Lifecycle implementation](../../labs/lab00/managed_base.py)
- [Receipt resilience regressions](../../harness/tests/test_managed_receipt_resilience.py)
- [Observation and emergency-cleanup regressions](../../harness/tests/test_managed_observation_recovery.py)
- [Cleanup audit regressions](../../harness/tests/test_managed_cleanup_audit.py)
- [Evaluator receipt gate](../../labs/lab01/evaluate.py)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- Workshop evidence and lifecycle requirements (internal build note omitted)
