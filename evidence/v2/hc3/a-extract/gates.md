# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

**Historical reconstruction only.** These earlier measurements do not establish V2 acceptance. Round-2 validation chose the recipe. The historical sealed-v2 assessment is not the V2 sealed final. One sample per item cannot establish repeat stability. No new model requests were sent. An asterisk marks the original validation choice, not a V2 accepted package.

Untuned gpt-oss-20b uses Managed Compute and tuned models use serverless. Weight identity, runtime and quantization equivalence are UNVERIFIED; the paired difference does not isolate fine-tuning. [Original serving report](../../../round2/scoped/t78-o20-20261213-a/report.json).

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Round 1 | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e1 medium * | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e1 high | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e2 medium | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e2 high | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e3 medium | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e3 high | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |

### Measurements

Paired intervals below are for the difference, not for either score. Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.

![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)

![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)

| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |
|---|---|---:|---:|---:|---|---|
| Round 1 | Synthetic development | 300 | 0.9459 | 0.9597 | +0.0138 [-0.0027, +0.0285] | no significant difference |
| Round 1 | Realistic | 20 | 0.9223 | 0.9628 | +0.0405 [+0.0049, +0.0881] | observed favorable difference; tuning effect not isolated |
| Round 2 e1 medium * | Synthetic development | 300 | unmeasured | unmeasured | unmeasured | unmeasured |
| Round 2 e1 medium * | Realistic | 20 | 0.9169 | 0.9626 | +0.0457 [+0.0026, +0.0950] | observed favorable difference; tuning effect not isolated |
| Round 2 e1 medium * | Historical sealed v2 | 100 | 0.9389 | 0.9479 | +0.0090 [-0.0145, +0.0294] | no significant difference |
| Round 2 e1 medium * | Validation | 200 | unmeasured | 0.9822 | unmeasured | descriptive score only |
| Round 2 e1 high | Validation | 200 | unmeasured | 0.9684 | unmeasured | descriptive score only |
| Round 2 e2 medium | Validation | 200 | unmeasured | 0.9731 | unmeasured | descriptive score only |
| Round 2 e2 high | Validation | 200 | unmeasured | 0.9747 | unmeasured | descriptive score only |
| Round 2 e3 medium | Validation | 200 | unmeasured | 0.9645 | unmeasured | descriptive score only |
| Round 2 e3 high | Validation | 200 | unmeasured | 0.9579 | unmeasured | descriptive score only |

### Recorded output reliability

These counts are retained even when no complete V2 gate can be evaluated. A historical failed validation gate remains failed.

| Attempt | Set | n | Candidate invalid | Candidate empty | Candidate request errors | Base invalid |
|---|---|---:|---:|---:|---:|---:|
| Round 2 e1 medium * | Realistic | 20 | 0 | 0 | 0 | 0 |
| Round 2 e1 medium * | Historical sealed v2 | 100 | 4 | 0 | 0 | 0 |
| Round 2 e1 medium * | Validation | 200 | 3 | 0 | 1 | unmeasured |
| Round 2 e1 high | Validation | 200 | 11 | 0 | 5 | unmeasured |
| Round 2 e2 medium | Validation | 200 | 7 | 0 | 6 | unmeasured |
| Round 2 e2 high | Validation | 200 | 11 | 0 | 5 | unmeasured |
| Round 2 e3 medium | Validation | 200 | 10 | 1 | 9 | unmeasured |
| Round 2 e3 high | Validation | 200 | 12 | 0 | 5 | unmeasured |

### Reasons and provenance

**Round 1**: Original printed round-1 synthetic and realistic scores retained. Inference settings differ from round 2; cross-round comparisons are descriptive.

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. No accepted-item measurement; original planning costs are not a measured cost per accepted item.
- p95 latency: unmeasured seconds; latency ratio: unmeasured.

**Round 2 e1 medium ***: Chosen for historical held-out measurement; first-attempt invalid rate is not below 1%

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.
- p95 latency: 7.3327 seconds; latency ratio: unmeasured.

**Round 2 e1 high**: Not chosen for held-out measurement; first-attempt invalid rate is not below 1%

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.
- p95 latency: 16.4580 seconds; latency ratio: unmeasured.

**Round 2 e2 medium**: Not chosen for held-out measurement; first-attempt invalid rate is not below 1%

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.
- p95 latency: 7.0590 seconds; latency ratio: unmeasured.

**Round 2 e2 high**: Not chosen for held-out measurement; first-attempt invalid rate is not below 1%

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.
- p95 latency: 14.5037 seconds; latency ratio: unmeasured.

**Round 2 e3 medium**: Not chosen for held-out measurement; first-attempt invalid rate is not below 1%

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.
- p95 latency: 5.7290 seconds; latency ratio: unmeasured.

**Round 2 e3 high**: Not chosen for held-out measurement; first-attempt invalid rate is not below 1%

- **G1**: No pre-training V2 development headroom decision was recorded.
- **G2**: One sample per case; V2 repeats, case-clustered interval and run spread were not measured.
- **G3**: Previously stable cases require repeated observations; V2 slice gates were not recorded.
- **G4**: Escalation and Content Safety checks were not recorded; historical validity is retained separately.
- **G5**: No use-case SLA or cost per accepted item was recorded. Latency alone is not a pass.
- **G6**: No V2 final_test_started event exists; sealed-v2 is not sealed-v3.
- **G7**: Historical report import has no billable operation and does not certify original approval flags.

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G2&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G3&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G4&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G5&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G6&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  },
  &quot;G7&quot;: {
    &quot;v2_definitions_and_parameters&quot;: &quot;not recorded in historical experiment; no defaults applied retroactively&quot;
  }
}</pre>
</details>

- Cost per accepted item: unmeasured. Accepted-case precision and total hosting allocation were not measured; token-only estimates are not total cost.
- p95 latency: 10.1761 seconds; latency ratio: unmeasured.

### Sealed-final events

No sealed-final lifecycle events were supplied. This is not evidence of an unused final split.

## Do

### 1. Rebuild the report

**Do this:** Pass the saved attempt rows to [render_hillclimb](../../../../harness/fsi_ft/hillclimb_reports.py): `fsi_ft.hillclimb_reports.render_hillclimb(attempts, output_dir)`.

**You should see:** `hillclimb.png`, `pareto.png` and this `gates.md`.

**What just happened:** The renderer plotted saved metrics and copied gate decisions without selecting or scoring a model.

**If it goes wrong:** Supply finite measurements and ordered 95% intervals. Leave an unavailable measurement null.

## Sources

- [data/packs/a-extract/manifest.json](../../../../data/packs/a-extract/manifest.json): SHA-256 `36aaa750d5c4548f90d0ac15f47a8e43a2ffbd8a0ca7a241f95f5847a22238cc`
- [data/packs/a-extract/round2/manifest.json](../../../../data/packs/a-extract/round2/manifest.json): SHA-256 `7bed06a9f50e71a6434312b0fd1b0e0ecf6becc66fb1dee6db6748311ef6024a`
- [evidence/lab01/trackA/manifest.json](../../../lab01/trackA/manifest.json): SHA-256 `41f61e04599e7c110a7c7545aeeeed9b24e405df96cba6e03678ee5129c1376f`
- [evidence/lab01/trackA/scorecard.md](../../../lab01/trackA/scorecard.md): SHA-256 `7173483ab7bedb3ddfb951470d24f8178fe2079a5c5dddea4585409a3d6da501`
- [evidence/round2/a-extract/validation/a-extract-e1-lr03-high-8192.json](../../../round2/a-extract/validation/a-extract-e1-lr03-high-8192.json): SHA-256 `8fa30c643432aace129c7c47671f6af1d378b847fdbf1222c2af8cdb68824f84`
- [evidence/round2/a-extract/validation/a-extract-e1-lr03-medium-8192.json](../../../round2/a-extract/validation/a-extract-e1-lr03-medium-8192.json): SHA-256 `1374308482c9ab19103788421e1d79b7771c872d06a66240708a882c4a2d171e`
- [evidence/round2/a-extract/validation/a-extract-e2-lr03-high-8192.json](../../../round2/a-extract/validation/a-extract-e2-lr03-high-8192.json): SHA-256 `9a40fbd320d1a0b6034c079a8a59655c263f8f957fcb8e7f38ac204e61d3b506`
- [evidence/round2/a-extract/validation/a-extract-e2-lr03-medium-8192.json](../../../round2/a-extract/validation/a-extract-e2-lr03-medium-8192.json): SHA-256 `217d82fef712aa299671ab860441aa7010f901ae7d94d957f71006ff35f25374`
- [evidence/round2/a-extract/validation/a-extract-e3-lr03-high-8192.json](../../../round2/a-extract/validation/a-extract-e3-lr03-high-8192.json): SHA-256 `f2c15868cf8d8e61cc4a7e06c716926ab3a745ea9bffa443f287e08d2576b97b`
- [evidence/round2/a-extract/validation/a-extract-e3-lr03-medium-8192.json](../../../round2/a-extract/validation/a-extract-e3-lr03-medium-8192.json): SHA-256 `6a9c959ebb0d522b6446cd17015aa8fb52ff1758f49bf0f903af1a2644e79bbc`
- [evidence/round2/o20-a-extract-selection.json](../../../round2/o20-a-extract-selection.json): SHA-256 `7ecf5793fdc79e3f77890125073b08093be7875fe918c1a52ab13a282259ee90`
- [evidence/round2/o20-report-bundle.json](../../../round2/o20-report-bundle.json): SHA-256 `97f50b576a2f47c35f1efc60252fc719bd0995febeb8e2de600f2c34e5545368`
- [evidence/round2/o20-selection.json](../../../round2/o20-selection.json): SHA-256 `1fcd04fb459db2924c5180962c12bf4633fce0354fcddbf02359e6fdfe85d537`
- [evidence/round2/scoped/t78-o20-20261213-a/plan.json](../../../round2/scoped/t78-o20-20261213-a/plan.json): SHA-256 `48bad9447263dd808996e73ddf20c741e9d52ff3582df505f38c28359cb059e8`
- [evidence/round2/scoped/t78-o20-20261213-a/report.json](../../../round2/scoped/t78-o20-20261213-a/report.json): SHA-256 `8caefb7cec05b4d3ad3257d568191602e41a69fb1d441f26b7d77dff4024172f`
- [evidence/round2/training/a-extract-e1-lr03/status.json](../../../round2/training/a-extract-e1-lr03/status.json): SHA-256 `99413b3db876c2363e5e9b855d7bfe01eeb3b8e44b718f304122815f8a8bd304`
- [evidence/round2/training/a-extract-e2-lr03/status.json](../../../round2/training/a-extract-e2-lr03/status.json): SHA-256 `ecfe34225b0d443286e08af1ba329c1bb3384f236eee9e6e5fb0ced2f37f05c7`
- [evidence/round2/training/a-extract-e3-lr03/status.json](../../../round2/training/a-extract-e3-lr03/status.json): SHA-256 `a2c970288156684031e24573f1dbe20626fdf42e1327e348941f289a3b9c33c1`
