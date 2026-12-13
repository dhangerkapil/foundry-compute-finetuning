# Lab 0: original, first-attempt and retry results

Under the frozen output-validation policy, **run 2 shows no significant
difference**: base 83.00%, tuned 83.67%; tuned minus base **+0.67 percentage
points, paired 95% CI [-2.67, +4.00]**. This is an observed comparison across
serving routes. Weight identity, runtime and quantization equivalence remain
**UNVERIFIED** ([audited comparison](run-comparison.json), [run 2 manifest](run2/manifest.json)).

| Evaluation | Base correct / 300 | Tuned correct / 300 | Invalid base / tuned | Difference, percentage points (paired 95% CI) |
|---|---:|---:|---:|---|
| Original run 1, one scored answer | 249 (83.00%) | 214 (71.33%) | 0 / 44 | -11.67 [-16.67, -6.33] |
| Fresh first attempt, run 2 | 248 (82.67%) | 204 (68.00%) | 1 / 52 | -14.67 [-19.67, -9.33] |
| Run 2, first valid answer within five attempts | 249 (83.00%) | 251 (83.67%) | 0 / 0 | +0.67 [-2.67, +4.00] |

All rows use the same 300 frozen IDs and prompt. Intervals use paired item
resampling, 2,000 resamples, seed 42, and 95% percentile bounds. Invalid outputs
stay in the denominator. The original 23 report and input artifacts are
unchanged ([run 1 inventory](run1/source-hashes.json), [reproduction](../../labs/lab00/summarize_run2.py)).

## What the workaround changes

Run 2 is a **different evaluation protocol, not a corrected copy of run 1**.
Only an invalid final label permits another identical request. The first valid
label is accepted even when wrong; no label is extracted from reasoning and no
gold label controls a retry. Both models use the same limit and unchanged
request body. The fresh first-attempt row exposes run-to-run variation and the
remaining output problem ([policy](run2/policy.json), [independent audit](run2/independent-audit.json)).

| Attempts per item | Base items | Tuned items |
|---|---:|---:|
| 1 | 299 | 248 |
| 2 | 1 | 37 |
| 3 | 0 | 11 |
| 4 | 0 | 3 |
| 5 | 0 | 1 |
| Total model calls | 301 | 372 |

Five tuned retry chains accepted a valid but wrong label. Retrying added 72
tuned calls and one base call. No HTTP 429, service parser error or missing usage
occurred in this audited pair. SDK retries were disabled and every response
was retained. All returned tokens and attempt latencies are included
([base captures](run2/base-responses.json.gz), [tuned captures](run2/tuned-responses.json.gz),
[transport policy](run2/transport-policy.json), [cost and latency](run2/cost_latency.md)).

## What was diagnosed

Re-querying the 44 original invalid items reproduced nine empty final answers
at the original settings. Eight included separate reasoning; all nine stopped
normally below the token limit without refusal. This verifies missing final
content in those new responses, not the cause of each historical failure.
The full audited sample also has one no-content/no-reasoning response whose
cause is separately **UNVERIFIED**. Reasoning presence alone is not the cause:
every base response contains reasoning and 300 of its 301 attempts return valid
labels ([diagnosis](diagnosis/README.md), [full response cross-tabs](run-comparison.json)).

Low reasoning effort and strict schema did not eliminate the omission; the
service rejected reasoning effort `none`. The workaround improves delivery
reliability but does not repair the model or service. Attribution to training
or serving remains **UNVERIFIED**. Always inspect empty and invalid outputs
before concluding that fine-tuning helped or hurt ([diagnostic receipts](diagnosis/summary.json)).

An earlier full tuned sample returned 249/300 correct, one invalid and 382
captured completions. It was superseded for transport auditability before any
base scoring, not because of its accuracy. Its SDK retries were not individually
recorded; the original run and selected diagnostic captures have that same
historical limitation ([preserved preliminary result](run2/pre-sdk-audit/README.md)).

## Reproduce without model calls

```powershell
.venv\Scripts\python.exe -m labs.lab00.summarize_run2
.venv\Scripts\python.exe -m labs.lab00.audit_run2
```

The temporary A100 was deleted after evaluation; the tuned deployment remains
under its existing T21 retention. Cost estimates use observed returned tokens
and the confirmed GPU lifetime, with historical unknown usage stated explicitly
([cleanup receipt](run2/managed-base-deployment.json), [spend ledger](../SPEND.md)).

## Sources

- [Machine-readable comparison and hashes](run-comparison.json)
- [Original run 1](run1/README.md), [final run 2](run2/README.md), [preliminary capture](run2/pre-sdk-audit/README.md)
- [Diagnostic evidence](diagnosis/README.md), [independent audit](run2/independent-audit.json)
- [Participant guide](../../docs/labs/lab00.md), [facilitator notes](../../docs/facilitator/lab00-notes.md)
