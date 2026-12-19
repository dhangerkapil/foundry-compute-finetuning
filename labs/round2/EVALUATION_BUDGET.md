# Evaluation budget handoff

`evaluation_budget.py` now surrounds the actual inference call in the separate
[`FrozenServerlessCapture` adapter](capture.py). **No live evaluation has been
admitted. Existing `infer.py` validation and Managed Compute inference are not
integrated with this adapter.** Tests use invented records, fake clients and
temporary ledgers only. The budget wrapper alone never unlocks held-out data.

The serverless adapter first calls `freeze_eval.check`, then loads one complete
held-out split. It keeps the frozen model role, request settings, gate and
records unchanged. Every new call checks the live ARM deployment incarnation
after quota pacing and invokes a required owning-lifecycle admission function.
The latter must verify the original deadline, time for the request to finish,
independent cleanup coverage and hosting allowance. There is no default
admission function or command-line path that bypasses this requirement.
Managed Compute is refused until its own lifecycle integration exists.

The adapter disables SDK retries, persists one reservation and dispatch intent,
calls `infer._capture` once, saves the raw response exclusively, then settles its
budget ticket. Empty and failed responses remain first-attempt outcomes. A
second sample cannot replace the first. Saved responses can replay after a
deployment expires without a network request or another charge. Only a complete
two-sample capture with an unchanged freeze can publish evidence and release
the unused run allowance. The full evaluation matrix, calibration orchestration,
Managed Compute capture and deployment lifecycles remain separate work.

The wrapper keeps `outputs/round2/validation-allowance.json` as the authoritative cumulative inference ledger. It preserves historical entries and counts both completed charges and outstanding run reservations. New keys start with `evaluation/`. A run reserves its fixed maximum under the same cross-process file lock used by validation. Every request must then fit that run's durable `CostBudget` before dispatch. Thus the sum of reserved run maxima or completed charges stays within the recorded inference allowance, and each active run stays within its own reserved maximum.

The authoritative ledger must already exist. A missing shared ledger is never treated as an empty account. An existing shared reservation with a missing local ledger also blocks before an empty replacement ledger can be created, including on repeated open attempts.

The small API is:

1. Open `EvaluationBudget(root, directory, key, freeze_sha256=..., incarnation_sha256=..., price=..., maximum=...)`. The directory must be under `outputs/round2`. Its repository-relative path, the freeze, deployment incarnation, complete price card and run maximum become an immutable contract. A second directory cannot acquire the same run's shared envelope, including after a failed first attempt.
2. Add `budget.binding` to the immutable request contract. It supplies `freeze_sha256`, `incarnation_sha256` and `price_sha256`. Include messages and the bounded completion-token option.
3. Call `ticket = budget.reserve(request)` immediately before a possible dispatch. If `ticket.replay` is true, read the saved response and send nothing. Otherwise, `ticket.attempt_id` identifies the sole permitted dispatch.
4. Disable SDK retries. Persist the response exclusively at `responses/<ticket.request_sha256>.json` before calling `budget.settle(ticket.request_sha256)`. The envelope must contain `contract`, `request_sha256`, `response`, and `response_sha256`. Set `response._budget_attempt_id` to the ticket's attempt ID. Hashes use the harness's `canonical_hash`.
5. Call `budget.complete()` only after the capture runner has verified its required coverage. This settles the shared run entry to recorded charges. Context exit alone never releases a reservation.

Settlement reads the durable envelope, validates its request and response hashes, and retains a response hash with the local ledger. Missing usage and error responses keep the full request ceiling. A changed settled response cannot be replayed or used to release funds.

Before settlement changes the local ledger, it writes a shared `pending_transaction` intent. Charge, response status and response hash are then written atomically to the local ledger. Only a successful final shared write clears the intent. A crash or write failure leaves a global stop. The adapter deliberately refuses to replay or clear an interrupted settlement, including on restart of an over-budget run; the owner must reconcile it with all writers stopped. This is a fail-closed recovery boundary, not an automatic recovery feature.

A reservation without a settled response may already have reached the service. A restart therefore refuses all new requests for that run until it is reconciled. If an exact durable response was captured before interruption, `settle(request_sha256)` can reconcile it before the caller asks for another ticket. A missing response is never permission to retry. Unknown shared transaction states, duplicate reservations, missing local ledgers, and nonfinite or negative amounts fail closed.

If observed usage exceeds its conservative request ceiling, settlement records the overage and a persistent `evaluation_block` in the shared ledger. Every wrapper participant checks that block before its next dispatch, including runs already admitted. The wrapper does not clear this block automatically. Existing dispatched calls cannot be undone.

**Integration gap:** the old live validation runner does not yet call this wrapper or check its `evaluation_block`. The new module therefore cannot stop an already-running old runner. Before claiming an end-to-end shared stop, the owner must finish or stop those runs, preserve their receipts, and integrate the wrapper or a compatible block check into every future paid capture path. No old reservation may be reset or silently imported as zero. Managed Compute inference also requires its separate lifetime and hosting-reserve guard; this wrapper only covers token charges at the supplied rates.

Other capture routes must separately verify the freeze before opening held-out data, the live deployment incarnation and owned deadline before every dispatch, the permitted request settings, the model-to-price mapping, and complete evidence coverage. The budget binding is not a substitute for any of those checks. Binding a price makes it immutable for the run; it does not verify a current tariff or invoice.

Sources: [budget implementation](evaluation_budget.py), [capture adapter](capture.py), [accounting tests](tests/test_evaluation_budget.py), [capture integration tests](tests/test_capture.py), [existing per-dispatch cost ledger](../lab01/evaluate.py), [existing shared validation allowance](infer.py), [evaluation freeze](freeze_eval.py).
