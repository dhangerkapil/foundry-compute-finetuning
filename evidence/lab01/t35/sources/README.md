# T35 lifecycle source snapshots

These files preserve the exact source bytes used by the lifecycle receipts.
They are audit evidence, not participant commands. Keep them unchanged.

| Snapshot | SHA-256 | Purpose |
|---|---|---|
| [Inventory](t35-inspect-20261212.py.txt) | `96854c7c3716c5a5a5fb9a4e56a2867ec24cb1322d05c17fd84d7dc793884067` | Four exact GETs on 12 December; matches the [original receipt](../inventory-20261212.json) |
| [Cleanup](t35-cleanup-20261213.py.txt) | `b1dbed260fe3073b5783f77d79b683fbe97c7039b0159b9257dd071fa67f2a25` | One-shot deployment deletion after the lead released the four names in Q48 |
| [Offline checks](t35-cleanup-checks.py.txt) | `ff3974ae2fe2caf794d0d1b281f83d645fd8edf416bc04c80d77e41f1d4a5277` | Seven tests, including all six identity mismatch cases, missing resources, uncertain deletion and replay refusal |
| [Absence reconciliation](t35-confirm-absence-20261213.py.txt) | `e5a6956a2b8b4b1ced3e0eb92b2888eb8e40c3fca8cbcc7ee108a8d6a80fd913` | GET-only confirmation when ARM returns a generic `NotFound` after accepted deletion |

Commit `a03e31d` preserved all three snapshots before live cleanup. The
cleanup runner checks its bytes against the committed snapshot. It checks
all 20 original receipt hashes, then makes an exact GET immediately before
each deletion. Account, creation timestamp, model, full SKU and workshop
tag must match. Only the four deployment paths can be deleted. It preserves
models, training files and local evidence, journals before dispatch and
never retries an uncertain DELETE.

J1033 passed all seven offline tests on 13 December 2026. That result checks
the deletion boundaries with mocks; actual absence must come from the
cleanup receipt. The scripts resolve the repository from their original
`outputs/` location. The snapshots cannot be run in place. Never rerun a
completed lifecycle operation. Reconcile its receipt first.

J1034 accepted all four identity-bound DELETEs but returned
`reconciliation_required`, because its subsequent GETs received generic
`NotFound`, not `DeploymentNotFound`. Commit `8fdb34a` preserved the separate
GET-only reconciliation source before use. Eleven mocked scenarios checked
parent identity, recognized missing responses, rejection of other errors,
present deployments and the four-name allowlist. The confirmation requires
two exact missing responses per name between successful GETs of the same
parent account. It never lists or changes unrelated deployments.

The publication step hashes opaque ARM etags. It preserves the original
journal bytes in the ignored workspace and records the exact JSON paths,
replacement hashes, original byte hash and normalization source. All 20
original deployment, readiness, handoff and training receipts stay unchanged.

## Sources

- [Original exact deployment inventory](../inventory-20261212.json)
- [Implementation and acceptance trace](../../../../docs/T6-IMPLEMENTATION.md)
