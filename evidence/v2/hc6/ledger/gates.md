# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Baseline: r0-incumbent | fail | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |
| r1-1 | pass | fail | fail | pass | pass | not evaluated | not evaluated | reject |

### Measurements

Paired intervals below are for the difference, not for either score. Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.

![Every package score on synthetic development, with paired differences against R0 and their 95% intervals. None of these is a held-out result.](hillclimb.png)

![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows the measured p95 time of whole episodes, not of single requests.](pareto.png)

| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |
|---|---|---:|---:|---:|---|---|
| Baseline: r0-incumbent | Synthetic development | 40 | unmeasured | 0.3997 | unmeasured | descriptive score only |
| r1-1 | Synthetic development | 40 | 0.3997 | 0.4246 | +0.0249 [-0.0500, +0.0998] | no significant difference |

### Reasons and provenance

**Baseline: r0-incumbent**: Pre-training headroom measurement; no candidate or billable action

- **G1**: Headroom fails: failure_rate_25_to_50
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
      &quot;failure_rate_25_to_50&quot;: false,
      &quot;measurable_gap&quot;: true
    },
    &quot;ci_high&quot;: 0.5328786038708333,
    &quot;ci_low&quot;: 0.27483505750625,
    &quot;confidence&quot;: 0.95,
    &quot;failure_rate&quot;: 0.6,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.39972603716666666,
    &quot;min_rollouts_per_case&quot;: 3,
    &quot;n_cases&quot;: 40,
    &quot;n_observations&quot;: 120,
    &quot;n_resamples&quot;: 10000,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 0.5,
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

**r1-1**: Failed gates: G2, G3; missing gates: none

- **G1**: Measurable headroom
- **G2**: Improvement fails: lower_bound_above_minimum, gain_above_run_spread
- **G3**: Slice or stable-case regression exceeds the limit
- **G4**: FSI hard gates pass
- **G5**: Within the use case SLA
- **G6**: Sealed final has not been run for this development attempt
- **G7**: Offline evaluation authorizes no billable action

<details><summary>Recorded gate definitions and parameters</summary>

<pre>{
  &quot;G1&quot;: {
    &quot;checks&quot;: {
      &quot;base_below_90_percent&quot;: true,
      &quot;measurable_gap&quot;: true
    },
    &quot;ci_high&quot;: 0.5328786038708333,
    &quot;ci_low&quot;: 0.27483505750625,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.39972603716666666,
    &quot;min_rollouts_per_case&quot;: 3,
    &quot;n_cases&quot;: 40,
    &quot;n_observations&quot;: 120,
    &quot;n_resamples&quot;: 10000,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 0.5,
    &quot;quality_target&quot;: 1.0,
    &quot;rft&quot;: false,
    &quot;seed&quot;: 42
  },
  &quot;G2&quot;: {
    &quot;checks&quot;: {
      &quot;gain_above_run_spread&quot;: false,
      &quot;lower_bound_above_minimum&quot;: false,
      &quot;repeat_coverage&quot;: true
    },
    &quot;interval&quot;: {
      &quot;candidate&quot;: {
        &quot;ci_high&quot;: 0.5411319885958333,
        &quot;ci_low&quot;: 0.31630969198750003,
        &quot;mean&quot;: 0.424609591
      },
      &quot;case_weighting&quot;: &quot;equal; paired rollouts retained within case&quot;,
      &quot;ci_high&quot;: 0.09984446778333332,
      &quot;ci_low&quot;: -0.05002513907708332,
      &quot;conclusion&quot;: &quot;no significant difference&quot;,
      &quot;confidence&quot;: 0.95,
      &quot;delta&quot;: 0.02488355383333335,
      &quot;difference&quot;: 0.02488355383333335,
      &quot;high&quot;: 0.09984446778333332,
      &quot;higher_is_better&quot;: true,
      &quot;incumbent&quot;: {
        &quot;ci_high&quot;: 0.5246938677541666,
        &quot;ci_low&quot;: 0.27485874839791663,
        &quot;mean&quot;: 0.39972603716666666
      },
      &quot;low&quot;: -0.05002513907708332,
      &quot;method&quot;: &quot;paired case-clustered percentile bootstrap&quot;,
      &quot;n&quot;: 40,
      &quot;n_cases&quot;: 40,
      &quot;n_observations&quot;: 120,
      &quot;n_resamples&quot;: 10000,
      &quot;seed&quot;: 42,
      &quot;significant&quot;: false
    },
    &quot;label&quot;: &quot;within optimizer noise&quot;,
    &quot;minimum_gain&quot;: 0.0,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;optimizer_noise_threshold&quot;: 0.03,
    &quot;repeat_count&quot;: 3,
    &quot;required_repeats&quot;: 3,
    &quot;run_to_run_spread&quot;: 0.12453927299999995,
    &quot;spread_components&quot;: {
      &quot;candidate&quot;: 0.12453927299999995,
      &quot;incumbent&quot;: 0.09964045774999991,
      &quot;paired_gain&quot;: 0.04971299500000004
    },
    &quot;spread_definition&quot;: &quot;maximum range of incumbent run means, candidate run means and paired run gains&quot;
  },
  &quot;G3&quot;: {
    &quot;max_slice_drop&quot;: 0.05,
    &quot;max_stable_cases_lost&quot;: 3,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 0.5,
    &quot;regressed_slices&quot;: [
      &quot;recon&quot;
    ],
    &quot;slice_cases&quot;: {
      &quot;accrual&quot;: [
        &quot;0ffe6eaaba7edb9180531aac490df6822a2734c6acfcf7187011875da9b5698c&quot;,
        &quot;10324c9832fe6f1b1e526a2df35700671ef8938f414756d6765260f2c2b244a7&quot;,
        &quot;1f7d09fda13dbc954b7420a4caea5f93859c48ed97b08a6869e88ce127c3966d&quot;,
        &quot;618c5d4f417bd6c47421b149390a22163c34e36dcadd03f7e7682e2e6976c1c9&quot;,
        &quot;8212a3dbb469145264da4734a0d107f28808700e38dc9dd4e043ba4698c0afab&quot;,
        &quot;8bc2b7eac34a8b3a538d999211df75e04a2547cf2ad00e99ba9d982f26fdb2da&quot;,
        &quot;8dcf0298ce75aa53100ee3e97a5124b2bc97717d2d3f7a3b4e89ad05ce945fa9&quot;,
        &quot;a64a4871c1085d812e7eb29820c4f00aa120bb0b214656dfdf6b3bf615906d4e&quot;
      ],
      &quot;mtmx&quot;: [
        &quot;06bb6538023bccaf1056716ff8c2d634d1dd28364c513efe57d45cf1dda1c598&quot;,
        &quot;273cf03dcfb1270c5139f2f5b9212a7a4be2268b46aaabc38186895f81fe8f10&quot;,
        &quot;31a921b0a3797a2d7f6b3974d4f5f3e0ea7e855fda6de6fb573c4acf435ba431&quot;,
        &quot;42e99cf46ecfe128e8eb945546cb15ad228b7fcffdceba4cdca6efb0c73b2477&quot;,
        &quot;7f847a5d8cb7a76bd4bca63a459b03e176e4243148d9f2bbd458be0f32fc9f20&quot;,
        &quot;a68d20356c881d4b0d8904993bb1606e13ac34c29900a229df58dea7947c3e68&quot;,
        &quot;b4de12886960946a5fc17dc8a99c143154152be2204131470627aa94cef1b929&quot;,
        &quot;fe6ebc6153894425dae2f84156115bf8ef1da779f3ffaf95b6eb72e43d0611d7&quot;
      ],
      &quot;payval&quot;: [
        &quot;29b5909664910aa234cc860c4ce82e11e57bda23a38af275201038b7ca50304b&quot;,
        &quot;3606a74a0bdd404f6f67039252faf0aa0a227ac0738fee5ad542b71380c0b729&quot;,
        &quot;3c11a8fd3810d77b57413834b62ee23e17e771138cfaef2b775e2540541c65a4&quot;,
        &quot;4edc92398086f24aa88016050b7863f20584acf5940620b68d3042ecb848fd85&quot;,
        &quot;55df50add77913ee75d4f1b780ddf7b0396157fef5caba8e35babf9c6d838939&quot;,
        &quot;5e7aab0eca0526bf22a258ee316bb5a33fbabf93322650271d250d9f58e6f970&quot;,
        &quot;aa579f4277e2a85a3c2a43ceb10d464a5ec3a5a13e58853f792bfa0afc0fe263&quot;,
        &quot;e5f6ad0e2c65031b715d7fbc8d92b328857cfe5b3b07c003938f1b271a58faba&quot;
      ],
      &quot;recon&quot;: [
        &quot;42cbda0cc2e96ac28ddd708f36b9765b7eb7e0641ce175fb3b0e064fad50ea52&quot;,
        &quot;74ddabb54ee24df998bf410d5891dfd1dd7698a6bcfafd054b51161efd863e88&quot;,
        &quot;8de999576dc8115ba8e62449af4d14a8226e32e810bea56413c2a3e0d21b567c&quot;,
        &quot;8f48f8ef8a9bd691e4ac5eb79d7952bed38ca7c50064cce280faf2dcc4014778&quot;,
        &quot;a0cd7d2a3abdf68182da6daba0ea6c0d33c8aca1fe95a92c9cbbfb1024530880&quot;,
        &quot;d312b224e596cf04d4ff01732857c38735491eb80e7f3324a9a052c3698d23f2&quot;,
        &quot;dcabd550d989645ba73d5e84ce1e0707fd7913aee925fca4693c89aa16a4adf4&quot;,
        &quot;ef25f5ff50fdaf6ed0841fbc1d338ba64ef7d12fa79889acd06d7178b291bd9c&quot;
      ],
      &quot;secsettle&quot;: [
        &quot;6994850594b719150299f5ef9b92b3e4369ca7e8ccebc2a036f6379649f94e53&quot;,
        &quot;750cbf97f6c168758e0adb6127c8bb4abe8a6db00b53518e83b962aebd8bb0a5&quot;,
        &quot;8895d6c9e5691570d7994ad9b225f39df7e00a9b0167fae8ed7215303249ae08&quot;,
        &quot;9a14d7416d0bbcdd2a98434ef1eb33d4cc55580c233e5d8ce0c2147f8401ce45&quot;,
        &quot;a6a6faa2b5d118dadaf9f3a5937e1125d7e96e896b3b37f50bf25a4ed6556ed0&quot;,
        &quot;cd3822f3958a1140c2c716de6e7f92f76b59dad6e234e7e7dc67300f4541bcd6&quot;,
        &quot;ce37ad29359809a40efc430f3b239bb940cb1be95f53c268a04c175a306cd36b&quot;,
        &quot;dadc4ae422bb6583498a9190747eabc85b1d92bc65c07a22e805f1c799955119&quot;
      ]
    },
    &quot;slice_deltas&quot;: {
      &quot;accrual&quot;: 0.12483310375,
      &quot;mtmx&quot;: 0.08334619166666668,
      &quot;payval&quot;: -0.042155211249999984,
      &quot;recon&quot;: -0.08337534166666666,
      &quot;secsettle&quot;: 0.04176902666666667
    },
    &quot;stable_case_definition&quot;: &quot;all incumbent repeats pass; lost when any candidate repeat fails&quot;,
    &quot;stable_cases_lost&quot;: [
      &quot;42cbda0cc2e96ac28ddd708f36b9765b7eb7e0641ce175fb3b0e064fad50ea52&quot;,
      &quot;42e99cf46ecfe128e8eb945546cb15ad228b7fcffdceba4cdca6efb0c73b2477&quot;,
      &quot;8de999576dc8115ba8e62449af4d14a8226e32e810bea56413c2a3e0d21b567c&quot;,
      &quot;d312b224e596cf04d4ff01732857c38735491eb80e7f3324a9a052c3698d23f2&quot;,
      &quot;e5f6ad0e2c65031b715d7fbc8d92b328857cfe5b3b07c003938f1b271a58faba&quot;
    ]
  },
  &quot;G4&quot;: {
    &quot;checks&quot;: {
      &quot;content_safety_passed&quot;: true,
      &quot;no_unhandled_errors&quot;: true,
      &quot;schema_validity_not_lower&quot;: true
    },
    &quot;escalation_flags&quot;: {
      &quot;applicable&quot;: false,
      &quot;reason&quot;: &quot;Code repair has no escalation flag labels in the bound development metadata&quot;,
      &quot;status&quot;: &quot;not applicable (contract)&quot;
    },
    &quot;measurements&quot;: {
      &quot;candidate_schema_validity&quot;: 0.925,
      &quot;content_safety_passed&quot;: true,
      &quot;incumbent_schema_validity&quot;: 0.8666666666666667,
      &quot;unhandled_errors&quot;: 0
    }
  },
  &quot;G5&quot;: {
    &quot;checks&quot;: {
      &quot;cost_within_sla&quot;: true,
      &quot;latency_within_sla&quot;: true
    },
    &quot;latency_ratio&quot;: 1.0430733410942956,
    &quot;measurements&quot;: {
      &quot;cost_per_accepted_usd&quot;: 0.0983,
      &quot;incumbent_latency_p95_seconds&quot;: 171.8,
      &quot;latency_p95_seconds&quot;: 179.2,
      &quot;max_cost_per_accepted_usd&quot;: 0.5,
      &quot;max_latency_p95_seconds&quot;: 300
    }
  },
  &quot;G6&quot;: {},
  &quot;G7&quot;: {}
}</pre>
</details>

- Cost per accepted item: 0.0983. 
- p95 latency: 179.2000 seconds; latency ratio: 1.0431.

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
