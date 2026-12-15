# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Baseline: calibration-R1-incumbent | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |
| calibration-R1-prompt | pass | fail | fail | pass | pass | not evaluated | not evaluated | reject |
| Baseline: calibration-R1-fresh-sft | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |

### Measurements

Paired intervals below are for the difference, not for either score. Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.

![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)

![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)

| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |
|---|---|---:|---:|---:|---|---|
| Baseline: calibration-R1-incumbent | Development | 300 | unmeasured | 0.8067 | unmeasured | descriptive score only |
| calibration-R1-prompt | Development | 300 | 0.8067 | 0.8133 | +0.0067 [-0.0100, +0.0233] | no significant difference |
| Baseline: calibration-R1-fresh-sft | Development | 300 | unmeasured | 0.8133 | unmeasured | descriptive score only |

### Reasons and provenance

**Baseline: calibration-R1-incumbent**: Pre-training headroom measurement; no candidate or billable action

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
    &quot;ci_high&quot;: 0.85,
    &quot;ci_low&quot;: 0.7616666666666667,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.8066666666666666,
    &quot;min_rollouts_per_case&quot;: 2,
    &quot;n_cases&quot;: 300,
    &quot;n_observations&quot;: 600,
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

**calibration-R1-prompt**: Failed gates: G2, G3; missing gates: none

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
    &quot;ci_high&quot;: 0.85,
    &quot;ci_low&quot;: 0.7616666666666667,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.8066666666666666,
    &quot;min_rollouts_per_case&quot;: 2,
    &quot;n_cases&quot;: 300,
    &quot;n_observations&quot;: 600,
    &quot;n_resamples&quot;: 10000,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 1.0,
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
        &quot;ci_high&quot;: 0.855,
        &quot;ci_low&quot;: 0.7683333333333333,
        &quot;mean&quot;: 0.8133333333333334
      },
      &quot;case_weighting&quot;: &quot;equal; paired rollouts retained within case&quot;,
      &quot;ci_high&quot;: 0.023333333333333317,
      &quot;ci_low&quot;: -0.010000000000000009,
      &quot;conclusion&quot;: &quot;no significant difference&quot;,
      &quot;confidence&quot;: 0.95,
      &quot;delta&quot;: 0.00666666666666671,
      &quot;difference&quot;: 0.00666666666666671,
      &quot;high&quot;: 0.023333333333333317,
      &quot;higher_is_better&quot;: true,
      &quot;incumbent&quot;: {
        &quot;ci_high&quot;: 0.85,
        &quot;ci_low&quot;: 0.7616666666666667,
        &quot;mean&quot;: 0.8066666666666666
      },
      &quot;low&quot;: -0.010000000000000009,
      &quot;method&quot;: &quot;paired case-clustered percentile bootstrap&quot;,
      &quot;n&quot;: 300,
      &quot;n_cases&quot;: 300,
      &quot;n_observations&quot;: 600,
      &quot;n_resamples&quot;: 10000,
      &quot;seed&quot;: 42,
      &quot;significant&quot;: false
    },
    &quot;label&quot;: &quot;within optimizer noise&quot;,
    &quot;minimum_gain&quot;: 0.0,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;optimizer_noise_threshold&quot;: 0.03,
    &quot;repeat_count&quot;: 2,
    &quot;required_repeats&quot;: 2,
    &quot;run_to_run_spread&quot;: 0.006666666666666599,
    &quot;spread_components&quot;: {
      &quot;candidate&quot;: 0.006666666666666599,
      &quot;incumbent&quot;: 0.0,
      &quot;paired_gain&quot;: 0.006666666666666599
    },
    &quot;spread_definition&quot;: &quot;maximum range of incumbent run means, candidate run means and paired run gains&quot;
  },
  &quot;G3&quot;: {
    &quot;max_slice_drop&quot;: 0.05,
    &quot;max_stable_cases_lost&quot;: 3,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 1.0,
    &quot;regressed_slices&quot;: [
      &quot;country_support&quot;,
      &quot;failed_transfer&quot;,
      &quot;supported_cards_and_currencies&quot;,
      &quot;visa_or_mastercard&quot;
    ],
    &quot;slice_cases&quot;: {
      &quot;Refund_not_showing_up&quot;: [
        &quot;07ff756b5badcaa95e7bef4199f43505f6942d978113da2f383cb7723f271ea3&quot;,
        &quot;45d5e4c5c79842641dbd99933a2f10051430296ec0fba31b25cc2dec347086cb&quot;,
        &quot;65ff5dd308a1eb9faa7d8237b9e2fdccbb420f1f7aba8521df4b622d012531d1&quot;,
        &quot;c0937a6ccb0c7e549eac46fe8cc698a3806d2f5b8d93575409190c3a98a07b76&quot;
      ],
      &quot;activate_my_card&quot;: [
        &quot;0a36d8a994c3c000e1afe5fe422357081f2133bef3df7e8c56ff441e4f6adbe3&quot;,
        &quot;383f80a2b8fbcc0bf2417ae5bc31765b192963f6c3bbf764d9136f6a0f454af2&quot;,
        &quot;4813ac9243de3ab732ed79565807ebc31ff67fb3903367c9bd4adb61a2b831bc&quot;,
        &quot;b1c516815d198af9b2e07dce90ede5b9f2250590a331b4856cd5d88f57b73bc7&quot;
      ],
      &quot;age_limit&quot;: [
        &quot;7d8485b746c2ed4de270cc09af2fc26a4c9666139683cebde0f44e5bc1f9ea86&quot;,
        &quot;ae669f889d07a8315c147915ded380fb343bfafbec3e10941f7a56c9baa5d9ea&quot;,
        &quot;d0814100000754cf7acd0c94e71801c2b46de22938eee66ccfde6be4ccb3a388&quot;,
        &quot;d3a422f9f6d5143794e86460481c687c20cfd1eab1c1225c6f57b5b6b8b20439&quot;
      ],
      &quot;apple_pay_or_google_pay&quot;: [
        &quot;0ebe8cf3266d3bc322c4a9d230e595f58f95867ce996af2631b6d56e02d9319e&quot;,
        &quot;76bd3ab46b3654eaa7836e98769fcc39667ccc0d95cb9e69310b8f4bed500543&quot;,
        &quot;b5803036ba960475c2c228c469d7f98c141e57b639fb9cfc77b3d52be4a1b2c2&quot;,
        &quot;c970136d896e138fa1209272b6e4289e8de9ca3ec5b0a66f838bdd162678caad&quot;
      ],
      &quot;atm_support&quot;: [
        &quot;017fa339ed072124c00d24db06b66bff6176f96b8862f058da926aad3d3d7f1f&quot;,
        &quot;4ab967525beead2d0a2d8036972233e5fa271a0ff4ff1dc55566f43f8f8b4416&quot;,
        &quot;6299b519c77868a66798f547fc3943f55868ff2e7ad2ca71c02e4ec0e5240645&quot;,
        &quot;e8622aaa47c8420c7bf8bb6db45615f362685886c1cac9e37c1c0405953a5473&quot;
      ],
      &quot;automatic_top_up&quot;: [
        &quot;176eb480d900de14dc60b0dab4324f05d94ab8cba24d029140cabdc2cfccd061&quot;,
        &quot;23fdeecf8789cfd3e42975e2589cb4903b9ac8356042429f845250480446d297&quot;,
        &quot;d604104a6673e5d10f83a8cedeb499743f2dff79069010b7c1c7c7fc72f08493&quot;,
        &quot;fe07377873eaddfe8eff551b930e599f0bd4ba18413efd8b8391d4f02ac4e9c5&quot;
      ],
      &quot;balance_not_updated_after_bank_transfer&quot;: [
        &quot;1ffdb6d0421ca0b80abf88f3557f0b7cffd1e15e769535a85de139a41c677da6&quot;,
        &quot;41ed5a093a3220fbe8aadc9af3a1956a3b0c15fd80486327eea8de89d159883f&quot;,
        &quot;828642698f4df8aa0eb35f395930a55fa993a9efa4a7229913355012b65a969a&quot;,
        &quot;eb27ca7a858d10d3a2136e42e632ed17b8e75c32965fb57537cab33bd69557ed&quot;
      ],
      &quot;balance_not_updated_after_cheque_or_cash_deposit&quot;: [
        &quot;44ea30e3dbde3feacf59a3e18c3ec970f2b3cafc6f24d43c80b043b06095cf2a&quot;,
        &quot;5e2ac8a580c2e1fa33fe9752dc3a484933f75773d7b81f5ae9a0a2491cabd6c0&quot;,
        &quot;e1a71e5609804c8a122ce0e181991002760aa81725eb45458cb0bc141869ba28&quot;,
        &quot;ff1541e75e40f120d46040fddabdffdd5e2b0be458adc6caad597d3d03e8c678&quot;
      ],
      &quot;beneficiary_not_allowed&quot;: [
        &quot;054fb7b7851b0b10bb195975813a62780e194dd275f34e96b386474c72e096be&quot;,
        &quot;1f844b78b4d5a6b83f8f20e316de437ab2f0df546f36e55207aa0421b7bb8a60&quot;,
        &quot;3cef9e48818093019d200eed27055e66f198bdf07caf73f16da1fb9233969ce4&quot;,
        &quot;a87078462b66c6d35f067bc8ece67cc97146db00a1af1aeac90f41a7eee2e12f&quot;
      ],
      &quot;cancel_transfer&quot;: [
        &quot;11453383a53c7f88a3e1acb031eb7e5b08f2e54ad82af43335fac7b5b512a2ed&quot;,
        &quot;550cb789bd584946a4d15423dc5c32d3b50027207c9c036df40ad1c4c64f8dac&quot;,
        &quot;669b43d7f6938f5efd897a3b7411a0e526e829c2b78cb6c048e5c988cfe44bfc&quot;,
        &quot;f4abfcb4e3b1f4c51d5aed23a4c487f6cb27e642704968de87e3ac52c83a6e51&quot;
      ],
      &quot;card_about_to_expire&quot;: [
        &quot;081e9220efd3a0a7839edf4068221e2da22f9520ac499e06493a0748dad941cf&quot;,
        &quot;25396914241993b73ad5da42f323893f96c06df836d59a2bccd8f0cee5b21a57&quot;,
        &quot;69571597b5f73ee1116dc75d01531fdea5c25e57e7cade8c067497c5938b8d7f&quot;,
        &quot;f53a52a9b0b252d73ea0367c57c238ade012fb639f9683b023d90fe2e89c5bd5&quot;
      ],
      &quot;card_acceptance&quot;: [
        &quot;4b2945eca919c249138da02bf427f6dc59b7b1ebbe9cdf2f4d5895629b35670a&quot;,
        &quot;766075714a9afbec50b97fa00061aa00a2e7ebd655d15ee138239e77b3656750&quot;,
        &quot;d223589b7f5bea5661065c310dd58471bfd1d6e77469eb187eb86cc4dd3ca514&quot;,
        &quot;ff309a547ec85faaa8e5f8792770808a8026fc62f43064d9152e8e875e3536fb&quot;
      ],
      &quot;card_arrival&quot;: [
        &quot;0966d69d1c9e00a317051a104e52ca5ba149e303fbb5ae8566d489670245a266&quot;,
        &quot;78b90f7fcc4116b645f2c02e49940a1077cede354ab23b7f28b968b2a035a764&quot;,
        &quot;d7d2d7f465c7b72d04ade591ade9910a69f17780dd0ea76e2f451a9df96f7fc8&quot;,
        &quot;f60ccd518e5089b954f2098ce18b4a59aca33b5bf092602847c44ddb0174df62&quot;
      ],
      &quot;card_delivery_estimate&quot;: [
        &quot;016bda6a2334a41904c6b020f24b5f1b9b141adead1b6a2ae45266df04a9a36a&quot;,
        &quot;4e36098ea7c8e18fa02a1aafa9809d5ec42f40236bb8d066860c6e9fe23ef060&quot;,
        &quot;e232c084df5659b174abd5ea790c9879f0f2e23fab556f5c10fdae5cdbb2f650&quot;,
        &quot;eef9a0ce9371feaf5c810c62b99468097cccdbd7469a4db2cd6b6db2cf66d249&quot;
      ],
      &quot;card_linking&quot;: [
        &quot;11fc40b9f1bd67f814e737a5790b82186d4160846befad562c845866fbf5710c&quot;,
        &quot;25f6587bcd08b41161c7e8e976448f5fd2ed8f4835ee0d0dc26d9f325045b77e&quot;,
        &quot;5166671cc69ec52d6f7b1d52afa095d680b937287a44f3a1692a6c47496a5f63&quot;,
        &quot;8803bf53e6c7d2ac845c54e117dec439612fcd169d267a9616af4b01768afc68&quot;
      ],
      &quot;card_not_working&quot;: [
        &quot;1377e62378162ed2123443dd42df6d0676185800d45b4d76c987cae49d9b02ea&quot;,
        &quot;592b1e2a2d78871ca46e3fae713e0d303369ab216e3ba7ecdad1637bebc5418a&quot;,
        &quot;b39f14e9519be74644e990633eed2c6e64ebade2a797d0c4bdcea5ff5a3aa3fa&quot;,
        &quot;ce64bbeeb036efa4cf5fe6a6b019ba9b573a91d5976d69beabacf500bce8ffe0&quot;
      ],
      &quot;card_payment_fee_charged&quot;: [
        &quot;3b1994e7dff657eb8987873c3ceaaaec307deefb6b2247c4f55b022647c4c189&quot;,
        &quot;8e7963c5a0b06aa1f0f42bd4a22941216bb811498f1d0d91ae37866a40de2b24&quot;,
        &quot;b57ab394b8c12863349780160a38ffb38647fc151dcf2866e7fa937d2cba766a&quot;,
        &quot;c7f77bdde6ba155e938437d52740519f985f0aac5e239280912062927bf90121&quot;
      ],
      &quot;card_payment_not_recognised&quot;: [
        &quot;10f7b8bf4fcb36cc0eee6e97e812afe9ee4d1fd0c3cfda64ce12d8bf2ee32418&quot;,
        &quot;119145178b0a81127924b8141f643d2bff05233c0b1824bf6639c81a996b6572&quot;,
        &quot;1ab6fc1b656e323f17aa0157f216579898bbe1c8db13d201061db8447a0427ce&quot;,
        &quot;1c9fe6660f1db96fb605064168479e67daa86156fa752361ac0724fd23e3391b&quot;
      ],
      &quot;card_payment_wrong_exchange_rate&quot;: [
        &quot;095fdbb597d534f45f7546b24793dd7805e70710a80f635a41259846759be964&quot;,
        &quot;145569b8fe678e238a0e91e8a0a95f88cfe5a4a064346bf82c6695c89b84c48b&quot;,
        &quot;3585dd449b9cd4cbc44474916b7a070e94509d0af417423070a247f0d9f9e51b&quot;,
        &quot;5940bebe6e3b7f1b6c682ea1ef4cc8b289b67d12ee04ca04c526e4326d4cc292&quot;
      ],
      &quot;card_swallowed&quot;: [
        &quot;0a3676e892ec8e0349c9f0b74fb75250c27b5c3499627de7fadd6e0a7ec440cb&quot;,
        &quot;e4d1582c334499341c51d560352288f743b8ca5b74286cda661a1a21a51778e1&quot;,
        &quot;ef443c1d7e4014bdfab6ba3d8b143283942add2d33c123216de328605836b21a&quot;,
        &quot;f539130a4b9bedf829e79fadb4a67d0f9f6a6aa537beda36b522e2a32ef8a075&quot;
      ],
      &quot;cash_withdrawal_charge&quot;: [
        &quot;2559629759b9248296ded9791e7831a886ba9f6aef184b8df2156f941eaa392f&quot;,
        &quot;775b3701b96ba35ffe09b700d95805c06e73a07f666829708cf2a098472c8b18&quot;,
        &quot;879aca23ba7f77e1500fc445b07d44985bf9832eddcf394cf0bc132021c4bbb6&quot;,
        &quot;9f8f7f7cac5f08aebfb5c74eaafd46ea278639d764d8ff27c9311b83b95b53ee&quot;
      ],
      &quot;cash_withdrawal_not_recognised&quot;: [
        &quot;32b6bebea444ed14ad9e4e3d5886da9fffe21b9d1cfc3430c9364ba9fa0ade8c&quot;,
        &quot;8e7c69ebd69b79d62fec896123b862909d82b979242947cc8fb967370a07064e&quot;,
        &quot;ac84afe5dbb072f1fda408e3825a64fd94034430b8aea391ca9074e659b7fb8b&quot;,
        &quot;bc24b64df8239b9cc0973929ec54de049f458275d8a5fc7ed9ac06bb12e76692&quot;
      ],
      &quot;change_pin&quot;: [
        &quot;5e4455d726b719341f3a3dca32076e3db79df955391194dcdf45c544b1d9b018&quot;,
        &quot;a145f44a69a8fccba1df8c672f13c20c1353e78e02c5c70e219ba8a7ec3d7756&quot;,
        &quot;c8c3a2a07ca982243a73fff44933b3d50b26d4faf23c4df0b226956d66f2dfbe&quot;,
        &quot;d4e7e8e6ce118e74f6af85e03b9dcb2ce5e9380a755a85d9c162d33aadfa1664&quot;
      ],
      &quot;compromised_card&quot;: [
        &quot;1a85c74d28269ecfe04533850e0de5030fd6d486f5712378c7eca98681f6be43&quot;,
        &quot;79c7a79ede449f12fd7cb7df6397f95b7ac4661d29e55f794308750058c89052&quot;,
        &quot;ddcf978daff68dd67a94b20c24af2004fa90afefa5b33f3b7bec0d054df0d4e9&quot;,
        &quot;f8797475840f7828cd6694c8388abc289d13818c88228accd9e9e46ec7e9d5a8&quot;
      ],
      &quot;contactless_not_working&quot;: [
        &quot;26824b77f6c422311d7f1a1b9e570503c2e63ba210b35c64d47523e407dcb0c2&quot;,
        &quot;91398cfe9b198db790e35e27bb898d37ddd85e0b263127001635c01e3d05162d&quot;,
        &quot;c76c57b581830e4fb0ed67d1104d60aab39e466a505a8ed0827d542a97156267&quot;,
        &quot;d351454275abda07976be6c6d106ac3b34fd9dfdaf9ad465c62223c6cc2a262c&quot;
      ],
      &quot;country_support&quot;: [
        &quot;17357325f9b072a13899c4be192b7deffc0d12a268704434f7251d3e423736be&quot;,
        &quot;7a75ba1df86aa98c9df7bdbe64ca9204fbae4c34f130b80dbad51f84c14d1045&quot;,
        &quot;bd5f35ca6c80b2cf37068259d70eb67e2d2cccfb9d14a6d10497e3f27bef9b3f&quot;,
        &quot;efc79ca479c6d264a7f41ff25b3b25729c70cbaeef19f9bfb9ba687229d7fffc&quot;
      ],
      &quot;declined_card_payment&quot;: [
        &quot;04e516899ff51372cbec2369304cc623332f894c2e3080f955910153be584476&quot;,
        &quot;48abad8af3035f2e74279463ddf81b2d02d362b16d29543140c49d6f6577f06a&quot;,
        &quot;4cdee401bdf1b68a6020fa682291a22a9550c690b58ed4f7f107d3af269db575&quot;,
        &quot;9c353c18c19c742002c69109e01292cccb6b920969b1118a50511e9d4f8482db&quot;
      ],
      &quot;declined_cash_withdrawal&quot;: [
        &quot;1f09ca48302a3668d3c7d48d4a49e001600a2d4413765b48159573804ed8f1af&quot;,
        &quot;4135b49a9710f6add647ce62c36fd778c14a77f260711ffac3e0ac31b51b9e6a&quot;,
        &quot;e7f2632f00c9d1307eb9171e1c60bea2a7203176938b5d847919a25cdab393ff&quot;,
        &quot;eeb0939acf7418d36bd92298eaee0dbd05685aa895aff740ea67be0151be55dc&quot;
      ],
      &quot;declined_transfer&quot;: [
        &quot;0c83fe36168ed96d6cb57e1c4c3030cfa33a5c49855ff4f77c6723de600fadb6&quot;,
        &quot;592e2b74175c853ab9ab60bdda91afaf83556cec9c678de24be98a64d0be3c85&quot;,
        &quot;78bc08f12056d7b90a56c89fa7fab0942dc7d99ff820b685bf6ad962d8e6016d&quot;,
        &quot;a9c1b50ed802248a2238f721256535c9bace21867fa4d2a28fd3b35cf6706660&quot;
      ],
      &quot;direct_debit_payment_not_recognised&quot;: [
        &quot;2fc08785262c4578aa9fc081fd9cf083d2f1b8665d2ec1906db5582685b29e5d&quot;,
        &quot;dbc0c3cc70a3685575e49efdb36be2d08909514db673157e6c3b8912fd80dae8&quot;,
        &quot;fa1b54123597a8be0294cd4c1c5e1037287e819fbe51a4ce1e7fcc9f62f3898b&quot;
      ],
      &quot;disposable_card_limits&quot;: [
        &quot;392aeb9701ca96d9b724dc8a76f861f40031e1ce81cf82ab6912368ce2c63d52&quot;,
        &quot;4abe2795dea9acc3860ab321f5984494ec8656c98c52fdf26f98e7c4cd1d3470&quot;,
        &quot;d4a57bc61b6cb0c5256719befe8449ad7004e8e83530d59c1745f8eaf795a0e5&quot;,
        &quot;d61035f1d1ec6a5ecd5ef2104e665f15003d9447726a9bc74eed2d058bee9e8a&quot;
      ],
      &quot;edit_personal_details&quot;: [
        &quot;b63d75de16df048766684c141df6e05f2eb4af7ba3b77f1ca36e61fbb8d2ef9b&quot;,
        &quot;c4e592b909c53800bd5c38e952b27fc62e8da3653a9f3e4f1fc9652c359b0160&quot;,
        &quot;da9e36f6ad15ecaa2212be4b680b1fba77aaf18d1e133bf2e9297d2a18ec7743&quot;,
        &quot;df36c783ddca2b47deb52963a37bbb3b65ef46276b10499317fba17bb018bf82&quot;
      ],
      &quot;exchange_charge&quot;: [
        &quot;30f6ac656af3db6aa26f797d5a7791d81d03a31682f5bd7e9a3ee0d9af527d08&quot;,
        &quot;52460cda9b1429c58dd1223cd87f4c565fa3f1d01297d48142c382b40410e564&quot;,
        &quot;5d2d840d31c152b15e7e0d96e3dfd97484e306bb67d6b83442dec9d0669bf0e0&quot;,
        &quot;6821f0d844b5551154cd84665748e2e30842a95644d25859df571d298e626893&quot;
      ],
      &quot;exchange_rate&quot;: [
        &quot;0394c8d9911227efd11063a98ac060663e95b4aacfe5f049b9f85c65d6700cf2&quot;,
        &quot;0625d7ed139f931d92bfb2992ce652ac525a6eb6e62e9cee49c6b3edc7593bf5&quot;,
        &quot;888f9e852348fc0df772190a8dda6c9e3619e46407fd09c23d4e77cd62c642c5&quot;,
        &quot;ff63d4688dd591d9a18536cfab27cd73e9759e182a82c8292a55cc57b32b4fbe&quot;
      ],
      &quot;exchange_via_app&quot;: [
        &quot;600987c3c31b3697870dd77bd84313077e9c74f200e74b7d1034dafc9617ff02&quot;,
        &quot;98181ce1469f3655c72757ba40eaba32584aedfce26a33bfdde1d405a2febecb&quot;,
        &quot;9c48a4ad4da09787868ef48c02c880b8dd9d8b3c1b0ab9032c05ea85b4fcbecf&quot;
      ],
      &quot;extra_charge_on_statement&quot;: [
        &quot;4f69a90df7dd61e1cd119e7552c19c881c1bd62777a493052fecc0790865375b&quot;,
        &quot;6137eb2e67a93e8ea8e4cb61d754ac118978a4bd7945a6071572d2f608df51b2&quot;,
        &quot;7c4844249302d43826edb544ab6785a4c4b79180f91ba3b58b64822992b2557a&quot;,
        &quot;cd49a948721a99b07f748022450ee6e6c3d4bde6808eb178778ca4363b5b5579&quot;
      ],
      &quot;failed_transfer&quot;: [
        &quot;5187913f7fa869d00c01fd061ca3ddbcd4db6647b3d69eeb0d600ea45f085507&quot;,
        &quot;70ee80c6c0a601b113ac9a625bd006f1b863fdeea2694a44e4dffd4e66dbe88c&quot;,
        &quot;a817ccba2c3cf77a71c7e9dfce66c37f20143e8eea8ec4736559ce26c40884ba&quot;,
        &quot;bfac88b0173b70b66ccbdc103d7d4101281f14bd293f02fe572a2e6f4249edda&quot;
      ],
      &quot;fiat_currency_support&quot;: [
        &quot;02b4613a0cdb3c93b7f4fb25b2bb1c0b17a5c56637cc0c41523cebd5606c95d8&quot;,
        &quot;2b22b70603c5f55508b9b76081fdee4547a0f17161e69178233f5c63510ebfd0&quot;,
        &quot;3142294cf468a8a54f9c14da8a2ec4214a910bd39ba9b2f90f964b1bb5b95225&quot;,
        &quot;6ef1f4f5fb56f3e1392eec050b4c79ba40d3326d3c8cac35748f18b9d7c29bf1&quot;
      ],
      &quot;get_disposable_virtual_card&quot;: [
        &quot;2772f8c4e808c907eacd6daae244699a94982e7d8668f9a4483ed3e8371ea18e&quot;,
        &quot;2b9dc18d50de81b9ecdaabb44c2243d34ba2b38632ad0157ba07d04773d0e050&quot;,
        &quot;424d13b8867e7c55fea358ae14400f0c9b260eb96535832713a2602c2c2811dd&quot;,
        &quot;4940c7436f92c48f817533b81a5d5065e19829b885f10daf4418d219380a88a1&quot;
      ],
      &quot;get_physical_card&quot;: [
        &quot;4d64cd9ff413f171163f3c4f8f177faf63489845c3b3306a880e1338757efdaf&quot;,
        &quot;56936eb30fd0e3030867ee981d9e41aad611a1a9ae8ac4ca24f40dabeeea740e&quot;,
        &quot;77a70df363f4486fab9285a9dc28c17e8b2361fe22d41b74ed6f5eba824b53d6&quot;,
        &quot;ad2350c87200456b8d5542cada03d8c3c8daae3f4264a89ae272e116ca9d9a0f&quot;
      ],
      &quot;getting_spare_card&quot;: [
        &quot;104f4442d90bdbb8840597be99ec1ff18d5b2f470bb6d57588d0dd67558ca4c2&quot;,
        &quot;112ce7da70979332921cb98da62d2abe9a6008a8a320e511ef68dd109358e725&quot;,
        &quot;727a4efec72e7ac54803c5a7038f417d5d70779b8f2a4aabb11774595a977484&quot;
      ],
      &quot;getting_virtual_card&quot;: [
        &quot;c25507f0248f8b182e5bb9347e321be8fa5e065356367340650322b624e81d01&quot;,
        &quot;c26bba86dfbff3505d8e3df2ddd38b27e95db8b90fa886e7ee1674bef47d6cf8&quot;,
        &quot;e0062dd2f429165755985f7631438b6cf176251e66c16d3c208fef77054897c6&quot;,
        &quot;ef886445ffb3e852250d1a30990dfd21517bb3c071b3cc63471f1f3e5c13afe4&quot;
      ],
      &quot;lost_or_stolen_card&quot;: [
        &quot;2ca83ab8b110eba6b7c901160c36163cc3ecac7ee691ebea02a6329838bbf942&quot;,
        &quot;b94ec4ff80772455d0d4053139ea40c8a1c4a391a91c0a83cb92753edf7fc321&quot;,
        &quot;c33bf3a78207eb1c4600c6de9ef446cd25ca02d3f658f8f44b6aac959ddc4e19&quot;,
        &quot;d03a3316caa41479a72b29df644a8fa04666ee3d1799c880cde23998f61e8f00&quot;
      ],
      &quot;lost_or_stolen_phone&quot;: [
        &quot;3b7eaad2bf526e869660d9e6caa5613d036fc908d7754255b511181dd9e227ae&quot;,
        &quot;405fcfbd0f4a508c2f0513da6d67424f96171b1fca9eb6f736a40c5c51abb8df&quot;,
        &quot;575b88fe0816746ad69bdb5d4c13b6cf1ea1e898dad63eeea00dd33eec93f490&quot;,
        &quot;94102d32586e271dc6f13be659e6310696d9c3486799eca64931128709b68fa8&quot;
      ],
      &quot;order_physical_card&quot;: [
        &quot;405b259e20daa1b15f30f6d0da8507aa1383e2ccdb1630a81af931e9701ad959&quot;,
        &quot;6f6df4759f31e2da3c40dc123ac45a61a212f675231d0b0fe74f110cac6b952e&quot;,
        &quot;7f219215aa22bc8b52c9f2f1e5cc9e01ee13256d6b4efab7c80cce19f356dbaf&quot;,
        &quot;e37e521b841b8ce2e227a3b4b78004c3d37d06100fb4c97060c1dea935d8abb1&quot;
      ],
      &quot;passcode_forgotten&quot;: [
        &quot;3421fe0cd126bc8ed9fa091c13ab13f6a77998af6bb372bbffd80e122a22f14a&quot;,
        &quot;5c8485a4c519a275ab9cfd0c4ad46d42e855a7e80b4d3b805e2e18811e492d61&quot;,
        &quot;abea3ee7771cb3c59439da10b00ebf7996a2548495a26e10036e43714bd8577b&quot;,
        &quot;af0c81b7d08bdb25f4ccb848fb8dda6d87ffe9c07d3c8ef1fc318b67936bf891&quot;
      ],
      &quot;pending_card_payment&quot;: [
        &quot;1700d56fd747798e61fb45796941348078cb02b529a17be9e7ad0a7ee4ebd77c&quot;,
        &quot;b1e69a6d445d8e32ec2ece0f843c45ea8b6f0013af17fa9fb4a7a986ef54e639&quot;,
        &quot;b262866b0312351be5e64de09e7f027bb39ec3ccfcbc442a997d41131074e675&quot;,
        &quot;b4f4e2861548f8cba2140f9960eec398477f1534163be525b749f4b70bfcd9bb&quot;
      ],
      &quot;pending_cash_withdrawal&quot;: [
        &quot;485cf8bdb2e188cdb6c76e5e8ff1deb24abee3a2027a761dc70aeb564f0b6256&quot;,
        &quot;49bdd9cf7171730a1b6f334ccf28d3c2ebf6d1b845a0faf7e4db69d1750c4630&quot;,
        &quot;49cfbcffaf880b8b96f92890de28d2166ad994ac7cc486915d512f37bf53f020&quot;,
        &quot;f8eeb448c9a9087222610d18a51abb1c915776b350080a7b2c785fd549ba21fb&quot;
      ],
      &quot;pending_top_up&quot;: [
        &quot;092e8e8d585b6d3b9336583b095a75affd98e302597c0a43c192a6094c4f4a63&quot;,
        &quot;3f42f00539b79b3db9c1adc906372c36d09a7a5a089d9db0932661423e2cfa8e&quot;,
        &quot;45af474537ca757ba2feccb5e1c89be3a140d1eec589c3525253e1b60d8d595a&quot;,
        &quot;e09fa0dbd8086703ded1d93c898737dc781b5feb2b46057bc517ef17b5c1709a&quot;
      ],
      &quot;pending_transfer&quot;: [
        &quot;2caf89575eecedc58d9c6f3a8fc839118b007c9b758174cf2bc10ca37a1617a4&quot;,
        &quot;47703747af6d468a47464bfac8d6bcffc620867098e25239468242bc91ebdf6c&quot;,
        &quot;f322b7f1812ef1a2b62e70817fa5554ec5cce68e0ae00715c948ea2703d84a85&quot;
      ],
      &quot;pin_blocked&quot;: [
        &quot;1d2ae3f0be13b9f64a79ad3255316fd54bb4b5e68a0f16c02c80aa3d9614ea0c&quot;,
        &quot;81c207d85e21017cdbdae63d68be9361b11f49ab46c81bc004e2938c42118dbd&quot;,
        &quot;d2f891d9932e27da05f33df4a4fea6d194ae9ace37bd5ee7992c2e0833fbf955&quot;,
        &quot;f26de77f6dcfc2f357e8f9dc61498e4dad91f8c2bc41d14fe6adfda9b3994373&quot;
      ],
      &quot;receiving_money&quot;: [
        &quot;ab2a1e0ab30436f54e80bed08095f416456e0ad8c8f6be424c82e9cee4a7e38f&quot;,
        &quot;b572f048e75122472b706b6f9a975b8006fab7706725f9422d7d6ba44628fd4f&quot;,
        &quot;c2be89d4d8ecc38878a76aa259b9b9f396e98015cd80b876e89c4f19ed4ce517&quot;,
        &quot;d47f6cb3c5aa71a82d20ae0dc169d7026925e28230e43c1fff8ca280e9b2ec71&quot;
      ],
      &quot;request_refund&quot;: [
        &quot;53c40c4f7da00636fc8781846c5c93f052dafa5a3601a7901ed1d85f422e0119&quot;,
        &quot;a454a64900a5f7219427cdfc3745c5f8996a92cf1df6dd67ef713ffdf56ef3aa&quot;,
        &quot;ae33872ee25733b5dc7f869ba10eea808f61f24cf54487caf961e306b0cd27db&quot;,
        &quot;e58662c063ae4db9e5bd5effe262c1c2b2f3bdaf7b0ea8407fe06806c8b692b3&quot;
      ],
      &quot;reverted_card_payment?&quot;: [
        &quot;13deb7d8a75885d294c9bc7c152e27876e12fb488deccb74d0c155a63b72ee22&quot;,
        &quot;49158a5de2557a65d677d8df174a2fd88e84fa9e0634c6d8e4ff1d70462fd01d&quot;,
        &quot;903ac94f94b372ff56210fbb79d507d03e265fc98e7f2c45082d2f3f11f89e20&quot;,
        &quot;d108fa285a7320d261eb084e7ff864ddb20fb333cc8aeec38186e880782682ae&quot;
      ],
      &quot;supported_cards_and_currencies&quot;: [
        &quot;0017f6ae69e92885b51802551726f59995f3e3163b28821ca24f09a510659c8b&quot;,
        &quot;5797afbdeb6305878f99d77345f7adaff383a969a7b970b166451dc54c90cb65&quot;,
        &quot;8c6c2dc4b3a9b4618b623772f761af3a1188c09e9f3c32dd0f367cd38b5b5412&quot;,
        &quot;b96d8ff97e8ac09e3f09567cc592cefe20617ccae197dbe066b5cb9b9e1184cc&quot;
      ],
      &quot;terminate_account&quot;: [
        &quot;0131652f50bbe1f92431ebf3fe877c80301a88b1499dbf2be659b4b83a922fb6&quot;,
        &quot;210d2d7ffc73a58c1159b7b89fb9ee5681d79a9195e7df90e33f02be44607efd&quot;,
        &quot;2a5baf5e6652a0c7b2c0e42b13b75c5e1811205cba95d2c79647a32b35435586&quot;,
        &quot;e9188cb22f15aa7c8f0d35e99bf2c9f2db3aeec0e96e4aae0303a593c9bccf1d&quot;
      ],
      &quot;top_up_by_bank_transfer_charge&quot;: [
        &quot;8d5e624844c93429170c381e0d3db64acf795d540519f77c9680063897791410&quot;,
        &quot;a82f2dc5d4707444daec3db96b43b79e384ea12f64ddab9188fb6347eb1b3bd1&quot;,
        &quot;c57a483f5c239915c340106472c551a2f4892c38ad1474ee234e80b102c82e89&quot;,
        &quot;c61f7cdb638a6cc6c1e62b42e0e7219f7a21b15a8124935905ec9147f90e5e97&quot;
      ],
      &quot;top_up_by_card_charge&quot;: [
        &quot;3a5ff376ba3ea0dd049392f22fb6cb84c2cc2dce4a6869401945993d41781c6b&quot;,
        &quot;7f6446649919c907c7034ae58a4a38cd75727318fe7db4b182bd1a46d09807ab&quot;,
        &quot;8c2bae3b76daf2dbbc0717540ea1a0f5801382015074fbbc18aab5b677bc92e2&quot;,
        &quot;c60ba63851e03711d9a6b7eb06772473f327ef83874cfe28444bff43db956a3d&quot;
      ],
      &quot;top_up_by_cash_or_cheque&quot;: [
        &quot;528f472ac044d325d568462ca7e0ffecd09e54aa41273ab368ca9021eeebd8ba&quot;,
        &quot;955ea740058fc41973f84f24043ff2741548d2173f0f93922267513dbeba2220&quot;,
        &quot;a318ae46b01ed1a512a1f381290a541080684f8f374ab523a409f3c1d9271e4f&quot;,
        &quot;dbedbb2eeb03b10a306b8e4c3271868239fecb2aff82cca6264915694a0586e3&quot;
      ],
      &quot;top_up_failed&quot;: [
        &quot;5e3621ef39767d5a3b3a865d354164e1ad01d2a0f85fb680b191ed86beb1e373&quot;,
        &quot;7c54691531bb12c57790c713f11367a67aba2265f4bdc300c1fdf2f058847781&quot;,
        &quot;8c477e9a87d32defb9cee41944bdbae7265ba0e9858fc16de3da40a2896ce9e6&quot;,
        &quot;d76cdbb7979d602083e41b2749f8ac41ab70ef2a2cc586e1e5f2e7d7261b96fe&quot;
      ],
      &quot;top_up_limits&quot;: [
        &quot;323b78a973fcddca88b4accd507300f2ee3b3433691f8e637a85f7133280c528&quot;,
        &quot;811e30bb403b3bd73962e10a56c0dbea66348cdd7f7694b0fc3c11f12bc50854&quot;,
        &quot;db43fc3910985149b39c2030b44bb1ac8f8cc9d8a92ba64a01e9e19e8efd12e5&quot;
      ],
      &quot;top_up_reverted&quot;: [
        &quot;014ff4d8b739d9b42be51d2b46935f9bf804cb374374bd4bd350cf73b55a1555&quot;,
        &quot;1b610be16ec84ae8fc5a5f7117a6afa346a39e43e82ba8a0ee6eff8b006ec86d&quot;,
        &quot;d0b524dd5b0aab745f03f5ed905e84947dba0bdcfc5ed1591ababb909d18ad72&quot;,
        &quot;e93e5054be5f1c3df089492a0ab45148599d3ea1b050902aa6b37818fb4586ae&quot;
      ],
      &quot;topping_up_by_card&quot;: [
        &quot;0146a01eca5e799ec3e431962cc01512081ffa5e85a98396203450f294365d55&quot;,
        &quot;1c7d62a0c9c0739bbc989db9ea5e600bbe92ec76eb6da7d68b6030e8d44b308b&quot;,
        &quot;34721f266cb33638a3126ff84046465959b8d955f1c9daff80d8a493922c09ab&quot;,
        &quot;8814233c7b0cc60cc2d69f40141bf5b9a54420cff85f5669a7794e95d0a40713&quot;
      ],
      &quot;transaction_charged_twice&quot;: [
        &quot;0bd3051c1d293242eba4f398a2f4afec427c662ab1769fc430fe5b6108769995&quot;,
        &quot;2369c0b6a6032dde727041df5fb7708e73c576780b1ad4815b406ae01429c7fb&quot;,
        &quot;6cbc1f6039af092d528c81e6746443bdcfef3da89638a2a7427ed240c13172b3&quot;,
        &quot;8e421445a65b4e9e785619b92520c892ba23556eec11574ef07584e788c7d5e3&quot;
      ],
      &quot;transfer_fee_charged&quot;: [
        &quot;342d8cce1042bb90330e8a0ad33d965328b9cb2d3856d39d8c874f49045f0f7e&quot;,
        &quot;526492a905aded5088249ab60608729a7e1db8c6d9d5bf09dd31ebcd372944c1&quot;,
        &quot;8b39ce4d63690cf5a99bff8a4560804b90a082ef4a2c980a23ed80d617a69fc5&quot;,
        &quot;d8b9b3bd1d7f246ab78643d4fa5646c588da02940b81e2cb20013f95b38e8140&quot;
      ],
      &quot;transfer_into_account&quot;: [
        &quot;8ca02a5e91c6b8a879911b36fa311f20127953628d6bc412ca7a90b75f4d3449&quot;,
        &quot;9c74027460f1476147714dc322361650572cc051ea496f2e9ca47775a66f02ad&quot;,
        &quot;a8f3cb5c7b782f2b90790272b581150c95d8768cdbac8088d03157c5fdc30364&quot;,
        &quot;e4586f93df96a5dd98cd90abd8aa5347fd5518e164069da51912af7ae65e7130&quot;
      ],
      &quot;transfer_not_received_by_recipient&quot;: [
        &quot;02d35f6e5116ec251adb72089e9887a531e409b6b09810b826eecfc06312868f&quot;,
        &quot;346fee860146a12d3df667028f4e487dc6022e535e2e6f8928d4e45abb981405&quot;,
        &quot;d35391bfc06433c45d60e660c5b041963dec30f742055fda3632055ff5ea52e5&quot;,
        &quot;ec89177400d6bd084413cfc37adf7dbdfc514c81b6aafdaca77622ea350adbb2&quot;
      ],
      &quot;transfer_timing&quot;: [
        &quot;4ed3b20d498514e1309f7f7cdf17b4b4893c1b0c0e0626dc0f18dfc02606a2a7&quot;,
        &quot;9d32373158ca26ecaff2489d2704784e51cc078573f02c940cda73261bc68a6e&quot;,
        &quot;e4bf589a2a1af4bd04a8936101f62caade80a34bcc29e570ce45d8bf43015ed5&quot;
      ],
      &quot;unable_to_verify_identity&quot;: [
        &quot;13d618546698941b521d08df365cdeefe049260ddfac8d4647be88fa89058a4a&quot;,
        &quot;88f3c3b1e8020e595ea4f88b08972fa93279c10ebc6692b4bd32d59df076389f&quot;,
        &quot;8de89c74da8ea48e4401ea2a8755deefcd355615c3d273d5556990fa05edafa3&quot;,
        &quot;fb286fb61b8911535e5e1c611812daba7baa007f5bd03ef3495d558e035e4d8c&quot;
      ],
      &quot;verify_my_identity&quot;: [
        &quot;050eca59899023d6a5337c3b712ad705549c696e0e65537d19c80592860e3f01&quot;,
        &quot;70e8aa35c860fadbec77d0023b4aaf7f75e1ca03b63c26e202019d9ab9448835&quot;,
        &quot;8cc2b59f62a4f53e19056bd4f054f8a44d49932c38bf9d9c77fe2a40c04e574c&quot;,
        &quot;b84885cc0890ff69822896e0ae98f064fc03a1de853f489b8fc995903da489e6&quot;
      ],
      &quot;verify_source_of_funds&quot;: [
        &quot;37dfacf47c18d8364cab9f37b2e7aa35628726d9a362534c06d42747aeafb2f6&quot;,
        &quot;5c2d22634bf366f327aad62f19ee5e086143417aed415152bd456602ad8e0937&quot;,
        &quot;a9389fbb2b56ad779656202921b59ef94f95ae56020b88aae059a5df3c634b82&quot;
      ],
      &quot;verify_top_up&quot;: [
        &quot;077ed7ea2f7c24ff5491b5b009f928b7678c1bb04f52ebe66e0557f4943b7aeb&quot;,
        &quot;7dc14f0f800ee4bbd7ee246df5f31824b50f5719a12c0b0263b38ec7c899a6de&quot;,
        &quot;da13893fe8ae0c2d21b94d3b1ca93318f65bf220ac7be580aea0374b02131019&quot;,
        &quot;f6e1770bed31e8c80af4ec1e1b1b53e00f70889eead220ece1c04317edea0565&quot;
      ],
      &quot;virtual_card_not_working&quot;: [
        &quot;55a63ec49fb4a1aa35760cf5b47dded7da914622a0bb15a4c063c82713202e39&quot;,
        &quot;715633468377bd1e1e31c2cdcf232da3c4c6ffc5fc563124ed21ddc97866c0f1&quot;,
        &quot;8f1f8d758b9cb4cdfc8e6e6b706d4b45e9c26683fa96ab7133935b85748062ce&quot;,
        &quot;ccb07403d297f843233e21bdcdc17b6beed7e20332e3138de7e17e7fbc7235e1&quot;
      ],
      &quot;visa_or_mastercard&quot;: [
        &quot;499f074e7c78352a7b056df34567821e581b501296d635be065d6510a348d8c1&quot;,
        &quot;899cd338651aea9dd0205e1de20b3a6fa5969e60ba7a6e3e8b3b556d7520875f&quot;,
        &quot;b14b7f4bb88052dabc6aef43307a204ca9d4a962563bfe10c1b7353208979705&quot;,
        &quot;b3e186d7777ded2e51ff6578516ed52fe525b9779d2a68bca7b0c03253fdcf2e&quot;
      ],
      &quot;why_verify_identity&quot;: [
        &quot;66e7a8e972adbe0f6d748a53909b415f9080ee674d438284f99ca6f6c6c221b6&quot;,
        &quot;a3e630da235b24b528d9715d6a171dd7430d58dc39df9c5816d28976b028777b&quot;,
        &quot;cf3d222b1910e0520742adfdf44eb12920f218034c907d17d683a36b4eb49037&quot;,
        &quot;fb1b3857afe582d7bcfba8a8aeb8ce6dcd02c6533bdf132739abb787b12abe7a&quot;
      ],
      &quot;wrong_amount_of_cash_received&quot;: [
        &quot;191561ba6d2c92d200f167c4ea1ab599316b79a39f4aa59bb2056d77d4a82679&quot;,
        &quot;4b2e0c03ad4c20e22386fb21acd7bc468e9e372a36948237c2a412cd85363af4&quot;,
        &quot;69914953f47dfb41c6ba4f7ebacc5bba4096f93599b571acea1323dfd2d02ba5&quot;,
        &quot;b3d57c4c59cf835d4965588355a59875ea3da17b0f8e2d6b18220e33975a3892&quot;
      ],
      &quot;wrong_exchange_rate_for_cash_withdrawal&quot;: [
        &quot;7f6e89746d98862a53e33e84e5fdea27df8762a59ab8080623b9b1fb41e600a2&quot;,
        &quot;c745e97ce396674cdfb3580a9717a5ace209eaefc2258cc997bb180d40fbc894&quot;,
        &quot;c93fe57071aedc3f0791fb00a5655424e4a361052e9ba11f8215c76457b1a692&quot;
      ]
    },
    &quot;slice_deltas&quot;: {
      &quot;Refund_not_showing_up&quot;: 0.0,
      &quot;activate_my_card&quot;: 0.0,
      &quot;age_limit&quot;: 0.0,
      &quot;apple_pay_or_google_pay&quot;: 0.0,
      &quot;atm_support&quot;: 0.0,
      &quot;automatic_top_up&quot;: 0.0,
      &quot;balance_not_updated_after_bank_transfer&quot;: 0.0,
      &quot;balance_not_updated_after_cheque_or_cash_deposit&quot;: 0.0,
      &quot;beneficiary_not_allowed&quot;: 0.0,
      &quot;cancel_transfer&quot;: 0.0,
      &quot;card_about_to_expire&quot;: 0.0,
      &quot;card_acceptance&quot;: 0.0,
      &quot;card_arrival&quot;: 0.0,
      &quot;card_delivery_estimate&quot;: 0.0,
      &quot;card_linking&quot;: 0.0,
      &quot;card_not_working&quot;: 0.0,
      &quot;card_payment_fee_charged&quot;: 0.0,
      &quot;card_payment_not_recognised&quot;: 0.0,
      &quot;card_payment_wrong_exchange_rate&quot;: 0.0,
      &quot;card_swallowed&quot;: 0.0,
      &quot;cash_withdrawal_charge&quot;: 0.0,
      &quot;cash_withdrawal_not_recognised&quot;: 0.0,
      &quot;change_pin&quot;: 0.0,
      &quot;compromised_card&quot;: 0.0,
      &quot;contactless_not_working&quot;: 0.0,
      &quot;country_support&quot;: -0.125,
      &quot;declined_card_payment&quot;: 0.0,
      &quot;declined_cash_withdrawal&quot;: 0.0,
      &quot;declined_transfer&quot;: 0.0,
      &quot;direct_debit_payment_not_recognised&quot;: 0.0,
      &quot;disposable_card_limits&quot;: 0.25,
      &quot;edit_personal_details&quot;: 0.0,
      &quot;exchange_charge&quot;: 0.125,
      &quot;exchange_rate&quot;: 0.0,
      &quot;exchange_via_app&quot;: 0.0,
      &quot;extra_charge_on_statement&quot;: 0.0,
      &quot;failed_transfer&quot;: -0.25,
      &quot;fiat_currency_support&quot;: 0.0,
      &quot;get_disposable_virtual_card&quot;: 0.0,
      &quot;get_physical_card&quot;: 0.0,
      &quot;getting_spare_card&quot;: 0.0,
      &quot;getting_virtual_card&quot;: 0.5,
      &quot;lost_or_stolen_card&quot;: 0.0,
      &quot;lost_or_stolen_phone&quot;: 0.0,
      &quot;order_physical_card&quot;: 0.25,
      &quot;passcode_forgotten&quot;: 0.0,
      &quot;pending_card_payment&quot;: 0.0,
      &quot;pending_cash_withdrawal&quot;: 0.0,
      &quot;pending_top_up&quot;: 0.0,
      &quot;pending_transfer&quot;: 0.0,
      &quot;pin_blocked&quot;: 0.0,
      &quot;receiving_money&quot;: 0.0,
      &quot;request_refund&quot;: 0.0,
      &quot;reverted_card_payment?&quot;: 0.0,
      &quot;supported_cards_and_currencies&quot;: -0.125,
      &quot;terminate_account&quot;: 0.0,
      &quot;top_up_by_bank_transfer_charge&quot;: 0.0,
      &quot;top_up_by_card_charge&quot;: 0.0,
      &quot;top_up_by_cash_or_cheque&quot;: 0.0,
      &quot;top_up_failed&quot;: 0.0,
      &quot;top_up_limits&quot;: 0.0,
      &quot;top_up_reverted&quot;: 0.0,
      &quot;topping_up_by_card&quot;: 0.0,
      &quot;transaction_charged_twice&quot;: 0.0,
      &quot;transfer_fee_charged&quot;: 0.0,
      &quot;transfer_into_account&quot;: 0.0,
      &quot;transfer_not_received_by_recipient&quot;: 0.0,
      &quot;transfer_timing&quot;: 0.0,
      &quot;unable_to_verify_identity&quot;: 0.0,
      &quot;verify_my_identity&quot;: 0.0,
      &quot;verify_source_of_funds&quot;: 0.0,
      &quot;verify_top_up&quot;: 0.0,
      &quot;virtual_card_not_working&quot;: 0.125,
      &quot;visa_or_mastercard&quot;: -0.25,
      &quot;why_verify_identity&quot;: 0.0,
      &quot;wrong_amount_of_cash_received&quot;: 0.0,
      &quot;wrong_exchange_rate_for_cash_withdrawal&quot;: 0.0
    },
    &quot;stable_case_definition&quot;: &quot;all incumbent repeats pass; lost when any candidate repeat fails&quot;,
    &quot;stable_cases_lost&quot;: [
      &quot;70ee80c6c0a601b113ac9a625bd006f1b863fdeea2694a44e4dffd4e66dbe88c&quot;,
      &quot;7a75ba1df86aa98c9df7bdbe64ca9204fbae4c34f130b80dbad51f84c14d1045&quot;,
      &quot;b3e186d7777ded2e51ff6578516ed52fe525b9779d2a68bca7b0c03253fdcf2e&quot;,
      &quot;b96d8ff97e8ac09e3f09567cc592cefe20617ccae197dbe066b5cb9b9e1184cc&quot;,
      &quot;ddcf978daff68dd67a94b20c24af2004fa90afefa5b33f3b7bec0d054df0d4e9&quot;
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
      &quot;reason&quot;: &quot;No escalation flag labels in bound development metadata&quot;,
      &quot;status&quot;: &quot;not applicable (contract)&quot;
    },
    &quot;measurements&quot;: {
      &quot;candidate_schema_validity&quot;: 1.0,
      &quot;content_safety_passed&quot;: true,
      &quot;incumbent_schema_validity&quot;: 0.9933333333333333,
      &quot;unhandled_errors&quot;: 0
    }
  },
  &quot;G5&quot;: {
    &quot;checks&quot;: {
      &quot;cost_within_sla&quot;: true,
      &quot;latency_within_sla&quot;: true
    },
    &quot;latency_ratio&quot;: 1.1824130325899143,
    &quot;measurements&quot;: {
      &quot;cost_per_accepted_usd&quot;: 0.19114754098360656,
      &quot;incumbent_latency_p95_seconds&quot;: 0.5581996999680996,
      &quot;latency_p95_seconds&quot;: 0.6600226000300609,
      &quot;max_cost_per_accepted_usd&quot;: 1.0,
      &quot;max_latency_p95_seconds&quot;: 60
    }
  },
  &quot;G6&quot;: {},
  &quot;G7&quot;: {}
}</pre>
</details>

- Cost per accepted item: 0.1911. 
- p95 latency: 0.6600 seconds; latency ratio: 1.1824.

**Baseline: calibration-R1-fresh-sft**: Pre-training headroom measurement; no candidate or billable action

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
    &quot;ci_high&quot;: 0.855,
    &quot;ci_low&quot;: 0.77,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.8133333333333334,
    &quot;min_rollouts_per_case&quot;: 2,
    &quot;n_cases&quot;: 300,
    &quot;n_observations&quot;: 600,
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
