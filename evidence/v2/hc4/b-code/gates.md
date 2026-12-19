# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Baseline: calibration-R0-sft-headroom | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |
| Baseline: calibration-R0-rft-headroom | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |

### Measurements

Paired intervals below are for the difference, not for either score. Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.

![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)

![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)

| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |
|---|---|---:|---:|---:|---|---|
| Baseline: calibration-R0-sft-headroom | Synthetic development | 300 | unmeasured | 0.5344 | unmeasured | descriptive score only |
| Baseline: calibration-R0-rft-headroom | Synthetic development | 300 | unmeasured | 0.5344 | unmeasured | descriptive score only |

### Reasons and provenance

**Baseline: calibration-R0-sft-headroom**: Pre-training headroom measurement; no candidate or billable action

- **G1**: Measurable headroom
- **G2**: No gate evidence supplied
- **G3**: No gate evidence supplied
- **G4**: No gate evidence supplied
- **G5**: No gate evidence supplied
- **G6**: No gate evidence supplied
- **G7**: No gate evidence supplied

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;checks&quot;: {
      &quot;base_below_90_percent&quot;: true,
      &quot;measurable_gap&quot;: true
    },
    &quot;ci_high&quot;: 0.5877777777777778,
    &quot;ci_low&quot;: 0.48222222222222216,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5344444444444445,
    &quot;min_rollouts_per_case&quot;: 3,
    &quot;n_cases&quot;: 300,
    &quot;n_observations&quot;: 900,
    &quot;n_resamples&quot;: 10000,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 1.0,
    &quot;quality_target&quot;: 1.0,
    &quot;rft&quot;: false,
    &quot;seed&quot;: 42
  },
  &quot;G2&quot;: {},
  &quot;G3&quot;: {},
  &quot;G4&quot;: {},
  &quot;G5&quot;: {},
  &quot;G6&quot;: {},
  &quot;G7&quot;: {}
}</pre>
</details>

- Cost per accepted item: unmeasured. 
- p95 latency: unmeasured seconds; latency ratio: unmeasured.

**Baseline: calibration-R0-rft-headroom**: Pre-training headroom measurement; no candidate or billable action

- **G1**: Measurable headroom
- **G2**: No gate evidence supplied
- **G3**: No gate evidence supplied
- **G4**: No gate evidence supplied
- **G5**: No gate evidence supplied
- **G6**: No gate evidence supplied
- **G7**: No gate evidence supplied

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;calibration&quot;: {
      &quot;failure_definition&quot;: &quot;score below pass_threshold&quot;,
      &quot;failure_rate_max&quot;: 0.5,
      &quot;failure_rate_min&quot;: 0.25,
      &quot;min_cases&quot;: 20,
      &quot;min_observations&quot;: 60,
      &quot;min_rollouts_per_case&quot;: 3
    },
    &quot;checks&quot;: {
      &quot;at_least_20_cases&quot;: true,
      &quot;at_least_3_rollouts&quot;: true,
      &quot;at_least_60_observations&quot;: true,
      &quot;base_below_90_percent&quot;: true,
      &quot;failure_rate_25_to_50&quot;: true,
      &quot;measurable_gap&quot;: true
    },
    &quot;ci_high&quot;: 0.5877777777777778,
    &quot;ci_low&quot;: 0.48222222222222216,
    &quot;confidence&quot;: 0.95,
    &quot;failure_rate&quot;: 0.46555555555555556,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5344444444444445,
    &quot;min_rollouts_per_case&quot;: 3,
    &quot;n_cases&quot;: 300,
    &quot;n_observations&quot;: 900,
    &quot;n_resamples&quot;: 10000,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 1.0,
    &quot;quality_target&quot;: 1.0,
    &quot;rft&quot;: true,
    &quot;seed&quot;: 42
  },
  &quot;G2&quot;: {},
  &quot;G3&quot;: {},
  &quot;G4&quot;: {},
  &quot;G5&quot;: {},
  &quot;G6&quot;: {},
  &quot;G7&quot;: {}
}</pre>
</details>

- Cost per accepted item: unmeasured. 
- p95 latency: unmeasured seconds; latency ratio: unmeasured.

### Sealed-final events

No sealed-final lifecycle events were supplied. This is not evidence of an unused final split.

## Do

### 1. Rebuild the report

**Do this:** Pass the saved attempt rows to [render_hillclimb](../../../../harness/fsi_ft/hillclimb_reports.py): `fsi_ft.hillclimb_reports.render_hillclimb(attempts, output_dir)`.

**You should see:** `hillclimb.png`, `pareto.png` and this `gates.md`.

**What just happened:** The renderer plotted saved metrics and copied gate decisions without selecting or scoring a model.

**If it goes wrong:** Supply finite measurements and ordered 95% intervals. Leave an unavailable measurement null.

## Sources

- Saved experiment ledger supplied to this renderer.
