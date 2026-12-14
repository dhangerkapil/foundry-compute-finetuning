# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

**Historical reconstruction only.** These earlier measurements do not establish V2 acceptance. Round-2 validation chose the recipe. The historical sealed-v2 assessment is not the V2 sealed final. One sample per item cannot establish repeat stability. No new model requests were sent. An asterisk marks the original validation choice, not a V2 accepted package.

Untuned gpt-oss-20b uses Managed Compute and tuned models use serverless. Weight identity, runtime and quantization equivalence are UNVERIFIED; the paired difference does not isolate fine-tuning. [Original serving report](../../../round2/scoped/t78-o20-20261213-b/report.json).

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Round 1 | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e1 medium | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
| Round 2 e1 high * | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | historical_only |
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
| Round 1 | Synthetic development | 300 | 0.7233 | 0.8600 | +0.1367 [+0.0833, +0.1900] | observed favorable difference; tuning effect not isolated |
| Round 1 | Realistic | 20 | 0.9000 | 0.7500 | -0.1500 [-0.3000, +0.0000] | no significant difference |
| Round 2 e1 medium | Validation | 200 | unmeasured | 0.9200 | unmeasured | descriptive score only |
| Round 2 e1 high * | Synthetic development | 300 | unmeasured | unmeasured | unmeasured | unmeasured |
| Round 2 e1 high * | Realistic | 20 | 0.9000 | 0.8500 | -0.0500 [-0.1500, +0.0000] | no significant difference |
| Round 2 e1 high * | Historical sealed v2 | 100 | 0.8300 | 0.9200 | +0.0900 [+0.0200, +0.1700] | observed favorable difference; tuning effect not isolated |
| Round 2 e1 high * | Validation | 200 | unmeasured | 0.9250 | unmeasured | descriptive score only |
| Round 2 e2 medium | Validation | 200 | unmeasured | 0.9200 | unmeasured | descriptive score only |
| Round 2 e2 high | Validation | 200 | unmeasured | 0.9100 | unmeasured | descriptive score only |
| Round 2 e3 medium | Validation | 200 | unmeasured | 0.8500 | unmeasured | descriptive score only |
| Round 2 e3 high | Validation | 200 | unmeasured | 0.9250 | unmeasured | descriptive score only |

### Recorded output reliability

These counts are retained even when no complete V2 gate can be evaluated. A historical failed validation gate remains failed.

| Attempt | Set | n | Candidate invalid | Candidate empty | Candidate request errors | Base invalid |
|---|---|---:|---:|---:|---:|---:|
| Round 2 e1 medium | Validation | 200 | 3 | 2 | 0 | unmeasured |
| Round 2 e1 high * | Realistic | 20 | 0 | 0 | 0 | 0 |
| Round 2 e1 high * | Historical sealed v2 | 100 | 1 | 0 | 1 | 0 |
| Round 2 e1 high * | Validation | 200 | 0 | 0 | 0 | unmeasured |
| Round 2 e2 medium | Validation | 200 | 7 | 7 | 0 | unmeasured |
| Round 2 e2 high | Validation | 200 | 3 | 3 | 0 | unmeasured |
| Round 2 e3 medium | Validation | 200 | 20 | 18 | 1 | unmeasured |
| Round 2 e3 high | Validation | 200 | 5 | 4 | 1 | unmeasured |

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

**Round 2 e1 medium**: Not chosen for held-out measurement; first-attempt invalid rate is not below 1%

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
- p95 latency: 4.1666 seconds; latency ratio: unmeasured.

**Round 2 e1 high ***: Chosen for historical held-out measurement; eligible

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
- p95 latency: 7.2807 seconds; latency ratio: unmeasured.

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
- p95 latency: 3.8191 seconds; latency ratio: unmeasured.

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
- p95 latency: 8.3748 seconds; latency ratio: unmeasured.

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
- p95 latency: 3.2837 seconds; latency ratio: unmeasured.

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
- p95 latency: 6.4515 seconds; latency ratio: unmeasured.

### Sealed-final events

No sealed-final lifecycle events were supplied. This is not evidence of an unused final split.

## Do

### 1. Rebuild the report

**Do this:** Pass the saved attempt rows to [render_hillclimb](../../../../harness/fsi_ft/hillclimb_reports.py): `fsi_ft.hillclimb_reports.render_hillclimb(attempts, output_dir)`.

**You should see:** `hillclimb.png`, `pareto.png` and this `gates.md`.

**What just happened:** The renderer plotted saved metrics and copied gate decisions without selecting or scoring a model.

**If it goes wrong:** Supply finite measurements and ordered 95% intervals. Leave an unavailable measurement null.

## Sources

- [data/packs/b-code/manifest.json](../../../../data/packs/b-code/manifest.json): SHA-256 `1c18c8a090186a6a12a1c3fa3f0db6e2058953d9c6008b4c27c0ee8650db0cb4`
- [data/packs/b-code/round2/manifest.json](../../../../data/packs/b-code/round2/manifest.json): SHA-256 `58c9b5bcd01be48573880908103bb6a5a4b862b0b2f31a4b6fee0921a8d4e7e6`
- [evidence/lab02/trackB/manifest.json](../../../lab02/trackB/manifest.json): SHA-256 `1e7d200c6aa9dd3ee3987cb7d685aef694414310b13c77743076646abb36fa57`
- [evidence/lab02/trackB/scorecard.md](../../../lab02/trackB/scorecard.md): SHA-256 `8b1bf5033dab5566e9a5696069e36c930ef77f892d290f01e8e83465102de740`
- [evidence/round2/b-code/validation/b-code-e1-lr03-high-8192.json](../../../round2/b-code/validation/b-code-e1-lr03-high-8192.json): SHA-256 `923d9c3810b27c34f80451162310bd8a3deea86bcccfbf2c120161f9b223a39a`
- [evidence/round2/b-code/validation/b-code-e1-lr03-medium-8192.json](../../../round2/b-code/validation/b-code-e1-lr03-medium-8192.json): SHA-256 `548828a40c300e704886fe5b2ab9a60873b0e9a8cf8ff7cb7c15162d80fc8af0`
- [evidence/round2/b-code/validation/b-code-e2-lr03-high-8192.json](../../../round2/b-code/validation/b-code-e2-lr03-high-8192.json): SHA-256 `29c0c61a0c466d068f2fe4a46655710173fdbc36eb538c68dbd177abb06b3649`
- [evidence/round2/b-code/validation/b-code-e2-lr03-medium-8192.json](../../../round2/b-code/validation/b-code-e2-lr03-medium-8192.json): SHA-256 `df37b99c0e1fcc60cefc6649d786a812829f74219e7cb1457167997798b3f043`
- [evidence/round2/b-code/validation/b-code-e3-lr03-high-8192.json](../../../round2/b-code/validation/b-code-e3-lr03-high-8192.json): SHA-256 `28e9c4f9b16d10d1239719b466931d326bc29319000d32ab9d61fec881080db6`
- [evidence/round2/b-code/validation/b-code-e3-lr03-medium-8192.json](../../../round2/b-code/validation/b-code-e3-lr03-medium-8192.json): SHA-256 `b053bc27ca618233ab328ed84c0f9d9b78f3edd84f144c87f7f050ac14321fe4`
- [evidence/round2/o20-b-code-selection.json](../../../round2/o20-b-code-selection.json): SHA-256 `7ee0c50c6f7a9008d769a3da986804a97491c9abd53743357c719729a1d13e72`
- [evidence/round2/o20-report-bundle.json](../../../round2/o20-report-bundle.json): SHA-256 `97f50b576a2f47c35f1efc60252fc719bd0995febeb8e2de600f2c34e5545368`
- [evidence/round2/o20-selection.json](../../../round2/o20-selection.json): SHA-256 `1fcd04fb459db2924c5180962c12bf4633fce0354fcddbf02359e6fdfe85d537`
- [evidence/round2/scoped/t78-o20-20261213-b/plan.json](../../../round2/scoped/t78-o20-20261213-b/plan.json): SHA-256 `2222f89d99a3e9dd871af6d11b2344b23876be2a5682edbcd890daa457a38135`
- [evidence/round2/scoped/t78-o20-20261213-b/report.json](../../../round2/scoped/t78-o20-20261213-b/report.json): SHA-256 `de3eeb2b93db3cc0a4d70ca9939cd359c7f13b23234a5395d1ba2dad1e9ec08f`
- [evidence/round2/training/b-code-e1-lr03/status.json](../../../round2/training/b-code-e1-lr03/status.json): SHA-256 `5e2dee6409a8e57f1f84518e3e3558cd9a38364beecfd7bbe4319788714f473f`
- [evidence/round2/training/b-code-e2-lr03/status.json](../../../round2/training/b-code-e2-lr03/status.json): SHA-256 `b60e17979d368046fc5d6fd3d52cd70c1a95074e3459546827364961cc750cc4`
- [evidence/round2/training/b-code-e3-lr03/status.json](../../../round2/training/b-code-e3-lr03/status.json): SHA-256 `d37fd5cf035578de047f37cc14f779758900360b49921b155b89da134a03c6d6`
