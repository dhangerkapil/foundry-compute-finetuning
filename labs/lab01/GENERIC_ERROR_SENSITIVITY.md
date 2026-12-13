# Q20: one generic service failure in B coding

T66 implements the Q20 disclosure under the T6 implementation plan (internal build note omitted).
This is a one-off offline report helper. It does not change the scorer or
teach the runner to catch generic errors.

| Acceptance criterion | Check |
|---|---|
| Reuse only the uniquely reconstructed request without network | `audit-recovery` calls the actual cache path with forbidden dispatch and pre-call callbacks |
| Preserve 270 prior answers and the original ceiling | Raw hashes, original unmatched reservation and current retained amount are checked read-only |
| Keep the full frozen headline | Complete 1,320-row base/tuned runs and final manifest are required; headline recomputation must match it |
| Show a separate sensitivity | Remove only `b-code-test-0149` / request `535f8a37afaf41b6fecaf8ecf4e05d67e5395578f06ac2fa2e896df6368d8413` from both sides, leaving 299 test pairs |
| Use the same paired method | Reuse `compare_split`, final manifest resample count, seed 42 and 95% confidence |
| Disclose unknown cause separately | Generic HTTP 500, parser signatures and other failures have separate counts |
| Leave evidence inputs unchanged | Only scorecard Markdown, its HTML body and a separate sensitivity receipt are written |
| Detect stale disclosure | Read-only `check` binds the marked Markdown, HTML, protected input hashes and recovery receipt |
| Explain confusion-matrix indices | A separate legend links exact ordered label lists, with gold rows and predicted columns |

The [recovery receipt](../../evidence/lab02/trackB/serving-error-recovery.json)
records the generic body and inferred request binding. The cause is unknown.
All other errors remain in the sensitivity denominator. The realistic result
remains beside the full synthetic headline. The serving/version caveat is
also retained in the additional table.

Read-only audit, in a separate terminal that stays running, with a bounded runtime and saved receipts:

```powershell
.venv\Scripts\python.exe -m labs.lab01.generic_error_sensitivity audit-recovery --receipt evidence/lab02/trackB/serving-error-recovery.json --output evidence/lab02/trackB/generic500-independent-validation.json
```

Run the annotation **only after the parent signals that B coding and the
common pipeline have completed**. No final sensitivity is generated while
collection or finalization is still running:

```powershell
.venv\Scripts\python.exe -m labs.lab01.generic_error_sensitivity annotate --recovery-receipt evidence/lab02/trackB/serving-error-recovery.json
```

The helper verifies all final inputs before writing. It replaces only its own
marked disclosure on a rerun, renders the entire Markdown body with the
existing Mistune settings, preserves the HTML head/style and each file's
newline style, and binds protected run/manifest hashes with paths relative
to the evidence folder. The receipt records actual raw input Markdown/HTML
hashes separately from the normalized content hash with owned blocks removed.
If annotation replaces an older disclosure, those raw input hashes bind that
prior version; they do not reconstruct the original pre-disclosure bytes.
A later common-pipeline render removes the disclosure, so annotate again
only after that render is final. A stale manifest or incomplete sweep is refused.

Final pack acceptance must run this read-only check after any rendering:

```powershell
.venv\Scripts\python.exe -m labs.lab01.generic_error_sensitivity check --evidence evidence/lab02/trackB
```

The check fails on a missing/duplicate disclosure or any changed scorecard,
protected input or recovery receipt. It performs no model calls or writes.

The disclosure precedes the final Sources section. Its references appear
both inline and in that list. It also links the independent macro-F1 audit,
which reproduces the 300-pair result and explains why the percentile interval
falls below the observed point estimate. The score and method stay unchanged.
Confusion-matrix figures use numerical indices; linked sibling JSON files
give the exact ordered labels, with gold rows and predicted columns.
This legend has its own heading and markers outside the Q20 disclosure.
Parent T6 provides the corresponding A coding legend.

## Sources

- [Frozen paired evaluator](evaluate.py)
- [Paired statistics and deterministic seed](../../harness/fsi_ft/stats.py)
- [Generic HTTP 500 recovery](../../evidence/lab02/trackB/serving-error-recovery.json)
- T6 implementation plan (internal build note omitted)
