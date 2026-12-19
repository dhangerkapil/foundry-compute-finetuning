# T64 tuned accounting plan

This offline check supports T6 (internal build note omitted) and the
workshop evidence contract (internal build note omitted).
It reads existing files and writes one new receipt. It does not submit training,
perform inference, rescore, change budgets, or edit the spend ledger.

## Acceptance and evidence

| Requirement | Check | Evidence |
|---|---|---|
| Complete frozen tuned work | Current scorer; every frozen validation, test, realistic and coding sweep ID exactly once | Run, manifest, request and response hashes |
| Actual model provenance | Submission, successful status, summary, deployment and readiness agree on job and model; account and endpoint match local configuration; creation identifies incarnation | Hashed source receipts; public job and deployment names |
| Every saved response counted once | One unique settled attempt per request, matching the response attempt ID; exact cached output and usage match the scored row | Attempt counts, cache hashes and per-split totals; reconstructed responses counted and their basis hashed |
| Preserve unknown spend | Errors and unknown-usage responses retain their full ceiling; unresolved attempts also retain their full ceiling | Separate known-use estimates and reservation totals |
| Training and smoke | Billed-token event matches summary; successful readiness smoke has validated usage | Separate training and smoke estimates |
| Hosting stays a scenario | Four initial 24-hour windows are separate from observed use | Scenario hours, rate and estimate; never invoice or elapsed lifetime |
| No drift or allowance release by assumption | Dated rates match; all source hashes and cache membership stay unchanged; per-pack inference USD 2.50 and training USD 40 allowances hold | Final snapshot verification and guard totals |

Run after all four tuned runs are complete and any offline rescoring is finished:

```powershell
.venv\Scripts\python.exe -m labs.lab01.reconcile_tuned
```

The default output is `evidence/lab01/tuned-reconciliation.json`. Run in a separate terminal that stays running, with a bounded runtime and saved receipts. This task requests its own code review; the parent owns
`SPEND.md`, `RESOURCES.md`, generated cost reports and final T6 acceptance.

Amounts use the dated [local card](../../evidence/lab00/prices.json), whose
[retail source](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
does not establish the final billed tier or invoice. Errors have no verified
billable usage. Full reservations bound them conservatively and are not charges.
The smoke estimate covers only its recorded successful response. Earlier
unrecorded requests, workflow inference, other labs, and hosting after the
initial window remain outside this receipt. Final invoicing is UNVERIFIED.

Unresolved attempts include retained 429 retry ceilings and requests interrupted
in flight. The ledger does not distinguish those causes. When prompt and
completion counts are known but `total_tokens` is absent, their sum is reported
as a derived total and counted in `derived_total_observations`.

Reconstruction bases are recorded and hashed as claimed by their saved
envelopes. This helper does not reverify original reconstruction logs or
historical budget snapshots. Reservation ceilings are independently recomputed;
a focused test compares that formula with the evaluator's current guard without
opening a ledger. A future guard formula change requires an explicit accounting
update and review, rather than silently accepting old and new formulas together.

Tests use temporary fixtures to challenge duplicate and swapped attempts,
partial sweeps, stale scoring, changed source files, invalid amounts, rate
mismatches, unknown usage, training provenance and scenario separation.

## Sources

- Workshop plan (internal build note omitted)
- [Dated local rates](../../evidence/lab00/prices.json)
- [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
