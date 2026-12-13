# Saved-answer comparisons

Owner: T63, integrated into T6. This implements the optional service comparison
in PLAN section 7 (internal build note omitted).

The adapter sends existing base and tuned answers to Microsoft Foundry's
deterministic String Checker, using the same project-verified route as
[Lab 3's adapter](../lab03_trackb/foundry_eval.py). The API accepts
[saved-response datasets](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)
and [string-check criteria](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders).
No new inference or model grader is requested.

| Acceptance criterion | Check |
|---|---|
| Same real frozen evidence | Complete base and tuned runs, current scorer, paired manifest and training lineage must agree |
| Original answers retained | Every scored row must match its byte-hashed raw response envelope |
| No selected-success subset | Invalid JSON and recorded serving failures remain failed rows in the full 300-test and 20-realistic splits |
| Exact metric parity | Recompute each row from output and schema; compare canonical JSON to frozen gold; require local count parity |
| Safe restart | Reserve each POST in a private journal; reuse recorded results and refuse uncertain outcomes |
| Service result verification | Check definition, echoed dataset hash, IDs, exact counts and absence of model usage |
| Resource ownership | Record evaluation/run IDs under T6 with fixed deletion dates; parent reserves spend before execution |
| Honest limitations | Service mirrors record exact match or coding accuracy only; field F1, sweeps and paired intervals remain local |

Preparation is local:

```powershell
.venv\Scripts\python.exe -m labs.lab01.foundry_eval --pack a-extract
```

After the parent records an allowance, run this in a separate terminal that stays running, with a bounded runtime and saved receipts.
The parent checks the spend ledger; this adapter does not enforce the allowance:

```powershell
.venv\Scripts\python.exe -m labs.lab01.foundry_eval --pack a-extract --execute --delete-by 2026-12-17T06:12:00Z
```

Use the other frozen pack names for the remaining comparisons. Each pack creates
two definitions, one per held-out split, and four runs, base and tuned per split.
Changed source or raw cache bytes stop publication. A saved service receipt with
different inputs, project scope or expiry is refused rather than silently
creating another experiment. The inference requests and local scored runs are
never changed by this adapter.

A failed or canceled service run leaves an `incomplete` receipt with its terminal
service status. Keep its journals and IDs, disclose the refused comparison in
T6 evidence, and reconcile the service failure with the owner before planning
another series. Never remove or overwrite a POST journal to force a retry.

Canonical JSON preserves object content and JSON value types. A schema-invalid
or unreturned answer maps to an invalid sentinel distinct from any JSON object.
Before submission, the adapter requires each comparison to agree with the
freshly recomputed local exact metric. It does not merely send a saved pass/fail
label back to the service. Any mismatch stops before external creation.

Each run and split discloses `reconstructed_response_count` beside
`model_request_failures`, plus per-case reconstruction-basis hashes and their
combined `reconstruction_basis_sha256`. Reconstructed failures are inferred from
the recorded recovery evidence, not original HTTP captures. They retain their
original cache bytes and remain failed items with unknown usage and latency.

Public receipts omit project URLs and creator details. Full operation bodies and
report URLs stay in ignored local journals. Empty model usage is not evidence of
zero service cost. The parent retains the service allowance until billing is
reconciled. The base/tuned serving and registry-version qualification remains
attached to the comparison, as in the [local evidence contract](EVALUATION.md).

## Recorded service outcome, 11 December 2026

The [aggregate receipt](../../evidence/lab01/foundry-evaluation-summary.json)
records **15 completed and verified runs, with 2,260 graded rows**, from
16 submitted runs. Seven of the eight split comparisons are verified. The
[A coding base test run](../../evidence/lab02/trackA/foundry-evaluation.json)
failed with `SystemError`: `cannot reindex on an axis with duplicate labels`.
It returned zero output items, although all 300 submitted item IDs were unique.
The A coding service test pair is **unverified**. Its complete local paired
evidence remains valid and unchanged. No replacement run or new inference was
started.

The receipts preserve all 24 evaluation definitions and runs through
17 December 2026. Completed runs reported no model usage. Service cost remains
unknown, so the [USD 8 allowance](../../evidence/SPEND.md#t6-saved-response-comparison-allowance-11-december-2026-utc)
is retained. These service outcomes do not change the local confidence
intervals, realistic-set qualifications or serving caveats.

## Sources

- Workshop plan (internal build note omitted)
- [Saved-response evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/cloud-evaluation-datasets)
- [String Checker](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/azure-openai-graders)
- [Verified existing adapter](../lab03_trackb/foundry_eval.py)
- [Recorded service outcomes](../../evidence/lab01/foundry-evaluation-summary.json)
