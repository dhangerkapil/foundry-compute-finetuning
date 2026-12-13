# Lab 0 run 2: audited output-validation policy

**No significant difference:** base 249/300 (83.00%), tuned 251/300 (83.67%).
The paired accuracy difference is +0.67 percentage points, 95% CI [-2.67, +4.00].
Both have zero invalid final labels after bounded retries. The fresh first
attempt scored 248/300 base and 204/300 tuned, with one and 52 invalid outputs.
Read [all three comparisons](../run-comparison.md) together. The serving routes
differ and weight identity is **UNVERIFIED** ([manifest](manifest.json)).

This protocol permits at most five identical requests after invalid final
output and accepts the first valid label, even when wrong. It does not extract
labels from reasoning, change the prompt or test set, or retrain the model.
The underlying final-answer omission remains unresolved
([frozen output policy](policy.json), [diagnosis](../diagnosis/README.md)).

## Evidence

- [Scorecard](scorecard.md), [rendered HTML](scorecard.html), [examples](examples.md), [cost and latency](cost_latency.md).
- [Base scored rows](base.json) and [all 301 responses](base-responses.json.gz).
- [Tuned scored rows](tuned.json) and [all 372 responses](tuned-responses.json.gz).
- [Transport policy](transport-policy.json): SDK retries disabled; every attempt and HTTP rejection journalled. This pair had no transport errors or rejections, and all usage was reported.
- [Independent raw audit](independent-audit.json), [operation history](operation-events.json), [configuration](config.json), [manifest](manifest.json).
- [Final validation](validation.json) and [static privacy/hash checks](final-static-check.json).
- [Tuned artifact identity check](tuned-deployment-check.json), [temporary GPU deletion](managed-base-deployment.json), [cost reconciliation](cost-reconciliation.json).
- [Local navigation check](local-links.json), [public citation check](web-links.json), [render check](render-check.json), [report screenshot](report-preview.png).

The confusion charts include all 77 labels. Open the [base PNG](charts/confusion_base.png)
or [tuned PNG](charts/confusion_tuned.png) at full resolution to inspect individual
labels; the saved scored rows above provide their exact text.

An earlier full tuned sample is preserved in [pre-sdk-audit](pre-sdk-audit/README.md).
It returned 249/300 correct, one invalid and 382 captured completions. It was
replaced because hidden SDK retries prevented a complete transport audit, before
any base scoring and not because of its accuracy. The final pair used a new,
audited cache; the frozen prompt, request body and output policy were unchanged.

Unknown transport outcomes intentionally stop the runner and cannot be replayed
automatically. Future runs that encounter one need a reviewed recovery protocol
and retained partial evidence. No such condition occurred in this pair
([runner](../../../labs/lab00/evaluate_run2.py), plan (internal build note omitted)).

## Offline reproduction

```powershell
.venv\Scripts\python.exe -m labs.lab00.evaluate_run2 report
.venv\Scripts\python.exe -m labs.lab00.summarize_run2
.venv\Scripts\python.exe -m labs.lab00.audit_run2
.venv\Scripts\python.exe -m labs.lab00.reconcile_run2_cost
```

The report command requires both saved runs and a confirmed deletion receipt.
It does not call either model. The comparison checks all frozen inputs, scored
responses and all 23 original run 1 hashes. Re-render and refresh validation
receipts after regenerating the report. Live `base` and `tuned` commands make
paid calls and require the project's BuildCoordinator lifecycle
([participant guide](../../../docs/labs/lab00.md), [facilitator notes](../../../docs/facilitator/lab00-notes.md)).

## Sources

- [Paired comparison](../run-comparison.json), [output diagnosis](../diagnosis/README.md), [original run](../run1/README.md)
- [Policies](policy.json), [transport settings](transport-policy.json), [independent audit](independent-audit.json)
- [Resource ledger](../../RESOURCES.md), [spend ledger](../../SPEND.md)
