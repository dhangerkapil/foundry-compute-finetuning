# MC-3: Operations and economics

Read the [Learn-then-Do guide](../../docs/managed-compute/mc-03-operations-economics.md), then open
[`mc03_operations_economics.ipynb`](mc03_operations_economics.ipynb) with the workshop `.venv` kernel.
Run all uses the saved-evidence path by default (`LIVE = False`). It needs no Azure deployment or sign-in.

| Notebook section | Code | Result |
|---|---|---|
| 1 Setup and saved evidence | [`operations.summarize_saved_rows`](operations.py) | Descriptive statistics from saved MC-2 calls, qualified as scoring evidence |
| 2 Load test | [`operations.run_load_test`](operations.py) | Base versus one adapter at fixed concurrency; latency, tokens, throughput and retained errors |
| 3 Azure Monitor | [`operations.collect_metrics`](operations.py) | Token/GPU metric definitions and samples, or explicit missing-evidence status |
| 4 Break-even | [`economics.load_default_rates`, `compare_scenario`](economics.py) | Serving-only list-price estimates with source dates, units and assumptions |
| 5 Package Pareto | [`historical_comparison.compare`](historical_comparison.py), [`economics.pareto_report`](economics.py) | Historical matched packages with declared cost policies, plus a separate round-3 chart with no plotted package |
| 6 Distillation | [`distillation.prepare_prompts`, `capture_teacher`, `write_student`](distillation.py) | Open-weight teacher labels and a student SFT dataset with provenance |
| 7 Safety and cleanup | [`operations.content_safety`](operations.py), [`mc02.teardown`](../mc02/mc02.py) | Explicit safety checks; owned adapters deleted before the target |

For optional live measurement, the notebook creates a local plan with
[`run_measurement.new_plan`](run_measurement.py), then prints the separate [lifecycle guard](guard.py) command. Start the guard before
running with both G7 flags. New plans use a 50-minute owner lifetime and the native 10-minute cleanup grace; polling and deletion can extend beyond that hour. This is a planning estimate, not a billing cap. [`run_measurement.run`](run_measurement.py) reuses the MC-2 lifecycle to create, measure
and delete one compatible target/adapter pair. The model-call timer excludes the recorded input/output Safety checks.
The saved MC-2 target is already deleted. Every new run needs fresh names and output paths.

Read the [measured operations report](../../evidence/v2/mc/mc03/measured/README.md) and [latency/throughput chart](../../evidence/v2/mc/mc03/measured/latency-throughput.png) for the saved live results. The [historical matched-package comparison](../../evidence/v2/mc/mc03/historical/README.md) is descriptive, with no quality-gain, model-size causality, deployment-selection or business-release claim.

The default cost scenario is illustrative. In round 3, A-code selected epoch 2 on validation data, but the paired held-out comparison was
[not completed (time-boxed)](../../evidence/round3/RESULTS-R3.md), so no round-3 package has a held-out result for a
Pareto comparison. Distillation dataset preparation does not claim that a student has been trained or evaluated.

Commands from the repository root:

```powershell
.venv\Scripts\python.exe -m labs.mc03.operations summarize --rows evidence/v2/mc/mc02/rows.jsonl --out outputs/mc03/serial-summary.json
.venv\Scripts\python.exe -m labs.mc03.economics --output outputs/mc03/economics.json --chart outputs/mc03/pareto.png
```

Local outputs belong in `outputs/mc03/`. Live resource receipts and cost estimates use the same ownership and
adapters-first cleanup rules as [MC-2](../../docs/managed-compute/mc-02-lora-multi-lora.md#6-tear-down).

## Sources

- [MC-3 guide and its public sources](../../docs/managed-compute/mc-03-operations-economics.md#sources).
- [MC-1 and MC-2 measured evidence](../../evidence/v2/mc/README.md).
- [Historical matched-package comparison](../../evidence/v2/mc/mc03/historical/README.md).
- [MC-3 measured operations report](../../evidence/v2/mc/mc03/measured/README.md).
- [Final round-3 report](../../evidence/round3/RESULTS-R3.md).
