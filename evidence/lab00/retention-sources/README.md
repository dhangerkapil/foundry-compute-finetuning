# T21 operation source snapshots

These are historical audit copies, not participant commands. Connection values
were loaded from local configuration during execution. The exact target names
and IDs remain visible so reviewers can check the cleanup scope.

The [manifest](manifest.json) records byte hashes and job IDs. The initial source
hash matches the runtime value in the [cleanup receipt](../retention-cleanup.json).
The read-only and first reconciliation sources were captured after execution;
their jobs did not record a runtime hash. The reviewed UTF-8 revision was frozen
before its launch. J844 stopped after confirming evaluation absence but before
recording its runtime hash. Its archived bytes match that prelaunch snapshot;
no runtime-hash attestation is claimed for J844. The separate GET-only postcheck
J849 records its own runtime hash and each preservation check.

The initial job stopped after an immediate evaluation read still returned the
run. The later jobs preserved that failure and checked only remaining
objects. Version 2 reads the original JSON explicitly as UTF-8 and uses a bounded
observation window. Source snapshots preserve the unsuccessful attempts as well
as the final revision. The repository's existing `evidence/** -text` attribute
preserves these bytes across checkouts.

The offline receipt closure, ledger finalizer and final verifier are also
archived. They make no cloud calls. Their manifest entries identify execution
in this owner session rather than inventing durable-job IDs. Small GET-only
diagnostic probes are excluded; they did not mutate the cloud or the public
receipt. Their observed outcomes are retained in the reconciliation history.
The [postcheck](../retention-postcheck.json) and
[offline validation](../retention-validation.json) distinguish live observations
from local verification.

## Sources

- [Source manifest](manifest.json)
- [Operation receipt](../retention-cleanup.json)
- [Read-only postcheck](../retention-postcheck.json)
- [Offline validation](../retention-validation.json)
- T21 plan and acceptance trace (internal build note omitted)
