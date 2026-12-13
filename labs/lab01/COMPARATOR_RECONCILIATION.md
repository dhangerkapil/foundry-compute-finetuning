# Comparator progress reconciliation

This check independently verifies completed comparator work and refreshes derived scores. It does not create a base/tuned comparison or certify a finished lab pack. The progress receipt labels paired evidence **INCOMPLETE, 0 of 4**.

Run from the repository root:

```powershell
python -m labs.lab01.reconcile_comparators --rescore
```

This is an offline data operation. It makes no model calls and does not change the spend or resource ledgers. It reads the eight saved frontier and gpt-oss-120b runs, their cached responses, the saved deployment inventory and their durable inference allowance files. `--rescore` rewrites derived metrics with the current evaluator while preserving recorded requests and answers.

## Acceptance and evidence

| Criterion | Check |
|---|---|
| Eight complete comparator runs | Exactly 100 validation, 300 test and 20 realistic rows in each pack/role |
| Correct frozen inputs and deployment | Manifest/schema/prompt hashes, full request hashes, current project endpoint hash and saved inventory incarnation match |
| Scores come from retained answers | Saved text, usage, response identifiers, finish reason and latency match the corresponding response cache |
| Independent usage arithmetic | Integer input/output/total token counts and Decimal cost calculation agree with run telemetry |
| Durable allowance reconciles | Every settled attempt matches saved usage; unresolved attempts retain their full ceiling; their sum remains within the guard |
| No inference or source mutation | Only derived run files and the progress receipt are written; cache and allowance hashes remain stable |
| Incomplete paired evidence stays visible | Progress receipt records 0 of 4 paired packs and explains the missing proof |

The output is [comparator-progress.json](../../evidence/lab01/comparator-progress.json). It records per-run counts, frozen hashes, cache-file hashes, run-file hashes before and after rescoring, usage, retail cost estimates, unresolved reservations and remaining allowance. Each quality snapshot shows synthetic test and realistic-set scores together. The realistic set is not human gold.

Budget reservations are conservative ceilings, not invoices. The receipt separates recorded successful usage from unresolved attempt reservations. Any cancelled request made before a durable guard existed remains outside these totals unless it left a saved response. The run owner retains a separate allowance for that uncertainty. GPU hosting, training and other work are accounted by the owner in their own ledger entries.

## Sources

- [Workshop evidence requirements](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Dated comparator rate cards](../../evidence/lab00/prices.json)
- [Saved deployment inventory](../../evidence/lab01/comparator-deployments.json)
- [Reconciliation implementation](reconcile_comparators.py)
- [Current evaluator](evaluate.py)
