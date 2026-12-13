# a-code: macro-F1 bootstrap interpretation

The frozen synthetic-test macro-F1 difference is **0.1026**; its paired
percentile interval is **[0.0587, 0.0955]**. The interval does not contain
the observed point. An independent read-only reproduction matches the saved
manifest using all 300 pairs, seed 42 and 2000 resamples. No
score, denominator, method or model call changed
([audit receipt](macro-f1-bootstrap-audit.json), [manifest](manifest.json)).

Percentile endpoints are quantiles of the resampled differences, not a
symmetric interval centered on the original point. Here the resampled mean
is 0.0770, with a mean-minus-point bootstrap bias estimate of -0.0257.
The frozen label set has 364 classes, but only 172 have gold support
in the 300 test cases, including 109 singleton classes. Resamples retain
on average 126.53 supported classes. Each singleton is absent with
probability `(299/300)^300`, so about 40.03 singleton classes disappear
per resample on average. Macro-F1 is nonlinear and keeps all frozen classes
in its denominator, including zero-support classes; this sparse resampling
explains the shifted empirical distribution
([fixed-label calculation](../../../labs/lab01/evaluate.py),
[bootstrap calculation](../../../harness/fsi_ft/stats.py)).

Treat this as the prespecified percentile-bootstrap result with a sparse-class
limitation. Nominal 95% coverage has not been calibrated here, and the
bootstrap bias estimate does not establish population bias. Do not clamp
or recenter the interval after observing it. Read accuracy, the 20-case
realistic result, and the serving/version caveat alongside macro-F1. The
headline retains every frozen test case
([base run](runs/base.json.gz), [tuned run](runs/tuned.json.gz)).

## Reproduction

Use the base run's original test-row order and align tuned rows by case ID.
Build the complete allowed `subtask::code` label set from base schemas.
For each draw from `random.Random(42).choices(range(300), k=300)`, resample
the same indices for gold and both predictions. For each label, calculate
`2 * true_positive / (gold_count + predicted_count)`, or zero when the
denominator is zero, then average over the complete frozen label set.
Subtract base macro-F1 from tuned macro-F1. Sort the 2000 differences
and use linear-interpolated quantiles at 0.025 and 0.975. The receipt binds
the input files, scorer/statistics source and ordered draw sequence.

## Sources

- [Independent audit and exact hashes](macro-f1-bootstrap-audit.json)
- [Final manifest](manifest.json)
- [Base scored run](runs/base.json.gz)
- [Tuned scored run](runs/tuned.json.gz)
- [Frozen paired evaluator](../../../labs/lab01/evaluate.py)
- [Paired bootstrap implementation](../../../harness/fsi_ft/stats.py)
