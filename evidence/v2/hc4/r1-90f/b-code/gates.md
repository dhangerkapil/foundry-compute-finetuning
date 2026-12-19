# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Baseline: calibration-R1-incumbent | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |
| calibration-R1-prompt | pass | fail | fail | fail | pass | not evaluated | not evaluated | reject |
| Baseline: calibration-R1-fresh-sft | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |
| Baseline: calibration-R1-fresh-rft | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |

### Measurements

Paired intervals below are for the difference, not for either score. Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.

![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)

![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)

| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |
|---|---|---:|---:|---:|---|---|
| Baseline: calibration-R1-incumbent | Synthetic development | 300 | unmeasured | 0.5322 | unmeasured | descriptive score only |
| calibration-R1-prompt | Synthetic development | 300 | 0.5322 | 0.5478 | +0.0156 [-0.0078, +0.0389] | no significant difference |
| Baseline: calibration-R1-fresh-sft | Synthetic development | 300 | unmeasured | 0.5278 | unmeasured | descriptive score only |
| Baseline: calibration-R1-fresh-rft | Synthetic development | 300 | unmeasured | 0.5278 | unmeasured | descriptive score only |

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
    &quot;ci_high&quot;: 0.5844444444444444,
    &quot;ci_low&quot;: 0.47888888888888886,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5322222222222222,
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

**calibration-R1-prompt**: Failed gates: G2, G3, G4; missing gates: none

- **G1**: Measurable headroom
- **G2**: Improvement fails: lower_bound_above_minimum, gain_above_run_spread
- **G3**: Slice or stable-case regression exceeds the limit
- **G4**: FSI gate fails: no_unhandled_errors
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
    &quot;ci_high&quot;: 0.5844444444444444,
    &quot;ci_low&quot;: 0.47888888888888886,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5322222222222222,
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
  &quot;G2&quot;: {
    &quot;checks&quot;: {
      &quot;gain_above_run_spread&quot;: false,
      &quot;lower_bound_above_minimum&quot;: false,
      &quot;repeat_coverage&quot;: true
    },
    &quot;interval&quot;: {
      &quot;candidate&quot;: {
        &quot;ci_high&quot;: 0.6,
        &quot;ci_low&quot;: 0.49444444444444446,
        &quot;mean&quot;: 0.5477777777777778
      },
      &quot;case_weighting&quot;: &quot;equal; paired rollouts retained within case&quot;,
      &quot;ci_high&quot;: 0.03888888888888886,
      &quot;ci_low&quot;: -0.007777777777777772,
      &quot;conclusion&quot;: &quot;no significant difference&quot;,
      &quot;confidence&quot;: 0.95,
      &quot;delta&quot;: 0.015555555555555656,
      &quot;difference&quot;: 0.015555555555555656,
      &quot;high&quot;: 0.03888888888888886,
      &quot;higher_is_better&quot;: true,
      &quot;incumbent&quot;: {
        &quot;ci_high&quot;: 0.5844444444444444,
        &quot;ci_low&quot;: 0.47888888888888886,
        &quot;mean&quot;: 0.5322222222222222
      },
      &quot;low&quot;: -0.007777777777777772,
      &quot;method&quot;: &quot;paired case-clustered percentile bootstrap&quot;,
      &quot;n&quot;: 300,
      &quot;n_cases&quot;: 300,
      &quot;n_observations&quot;: 900,
      &quot;n_resamples&quot;: 10000,
      &quot;seed&quot;: 42,
      &quot;significant&quot;: false
    },
    &quot;label&quot;: &quot;within optimizer noise&quot;,
    &quot;minimum_gain&quot;: 0.0,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;optimizer_noise_threshold&quot;: 0.03,
    &quot;repeat_count&quot;: 3,
    &quot;required_repeats&quot;: 2,
    &quot;run_to_run_spread&quot;: 0.026666666666666727,
    &quot;spread_components&quot;: {
      &quot;candidate&quot;: 0.020000000000000018,
      &quot;incumbent&quot;: 0.010000000000000009,
      &quot;paired_gain&quot;: 0.026666666666666727
    },
    &quot;spread_definition&quot;: &quot;maximum range of incumbent run means, candidate run means and paired run gains&quot;
  },
  &quot;G3&quot;: {
    &quot;max_slice_drop&quot;: 0.05,
    &quot;max_stable_cases_lost&quot;: 3,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;pass_threshold&quot;: 1.0,
    &quot;regressed_slices&quot;: [],
    &quot;slice_cases&quot;: {
      &quot;complaint_uk&quot;: [
        &quot;0046dfc6c1137698dd2454702167720b8073927ee788cc86d858b1087aae2c98&quot;,
        &quot;044b24bfe2be10e9ddfbc5a7750602d59ea05e204404637cbd1fba493703b602&quot;,
        &quot;0a2f082a2f9e6af1e4f4b98e95c9bd2cac26bc08114919b9d01fe01778436e68&quot;,
        &quot;104db50364fd0f18f5d2802a611b540afd49a69086d175e097dfb6b0b02b9357&quot;,
        &quot;10a194c6c2976de14f019cdfb0550c8898df30ab3674b8aff44132b8eb26404f&quot;,
        &quot;15f64229e0121eee61967417fb345971ae5517f0204bcaa1a3c304d9dddcf323&quot;,
        &quot;17bdddbf290dd725da0c0e377f545f112568afb18fb83aab3c6ad0e25809a014&quot;,
        &quot;17efb99759db6910edad274b7daca71ca7820ab03ea48300bf89cbf81dbbac6b&quot;,
        &quot;1ba2d20a0c15eeb72707f8601d137cfacc249da5254f8f9ad6093c972a0fcd9e&quot;,
        &quot;1dc91021f49a5e77670bc5a1435233af5a057599c84c473d4d992f1917cd5875&quot;,
        &quot;1dd6502ef38a60bd144c1f96c994d190f9f2e95dead02c13e2dc1f577af615ad&quot;,
        &quot;1fd748d429f18c3ca62f7ff0ddcb8b4943c7cfc99da64b0d296fb983349ccdc6&quot;,
        &quot;243b6bdd7e4131b1e7b5257d8a0a451dd159caece8ef21b54a6a0d567a695ec7&quot;,
        &quot;26274bc4f902aef879a0de12258590a7716be6ad00c3f38cdae6df699f48e3d7&quot;,
        &quot;2f479ec03d9b1e129d5bd1b4742cca6baf8a1c1ff1e22ec35228608122dafb08&quot;,
        &quot;3075a53066a5400a0cb0ebfdd52cef7d76c498ed989bc78cb204f25f900666fb&quot;,
        &quot;32565d71b177a5544a5ca9b8bb2bfa2de0959c75b662f6bf43f5f74408aeb27c&quot;,
        &quot;32ac8ef4ebe1552b6aed00468be2e481863485ae15ad637ef88a394dd68f0b40&quot;,
        &quot;342956ef57f864436b8f3b53c6b5c68be48b731256717cc4cd19e9ff3d764a1e&quot;,
        &quot;3747e61835401b774f39649e11f1de233e5d6765e46e0698d912279c399bfaad&quot;,
        &quot;3bb5d48de959ee786290d20085ef768560bbac542e7fa4aca19a7752c3d51661&quot;,
        &quot;3d2432843cc53f14ea917c4e41438ecb1d46d978118bb7732408a1703ed12faa&quot;,
        &quot;3dc4c45b11b856aaecd53ffd058f0fd43e0d72364398e7586a35b5fb7a632091&quot;,
        &quot;41329e463b9052cac9c71397928c14f32af77bf4bcccac30ef6ab405ff336d51&quot;,
        &quot;449f2cc05435473552eb173ffecd04da56edf3d76d056f860291ee2a2f107877&quot;,
        &quot;45b15a8db63435e555fa47d3eb3a37e60e56b0139a9961d701f396e46ca0e3eb&quot;,
        &quot;46be110b238f93e6896eb4b52a3fd4bfb1d0809d5f6d36396d8534046954f230&quot;,
        &quot;4dbeb505fb4ecb38652417d080eca0e9fbf840c2beb3ecf08ea1b4df08e0eb34&quot;,
        &quot;5d41f22bc4be9da45a1abe35289b92eed77ac01731759e0088ca14fc47eca2aa&quot;,
        &quot;60432313e4c3c3bab0332f6641bfbe358682a1f85ab8f760996499058e0bb388&quot;,
        &quot;61f0e3d5ff1eaa895b928adf590630594c85f8557dcc347b7bd1e7cb0fd3ac06&quot;,
        &quot;6670f9739bab166a6db23ab974be7ba6220ea68b030a11878bc578550a8de8a1&quot;,
        &quot;67e19fab7d64093d28dbfd297e52b29397b24d1e8e80a244c99e327d00616571&quot;,
        &quot;7aa3ad6c2152823adc6da30e5977a9f4ffbce8b1b795792db4ba1bd956119648&quot;,
        &quot;7aafb45726e45074f41bd566f09026024cb704596de05d2c9fa4c8cb1f6a0c5b&quot;,
        &quot;7cb688bc6f0c2a668c69b3ebd7562fde1dc24df0612d84324aba0047781b556d&quot;,
        &quot;89c3c9f6e2c6baa7a971ae2db0d1cbb77702b11f94a2adee79324fb2fad5973a&quot;,
        &quot;8d226f7757eae589821d6dae71340023d698e1a79467039b17e24733c72acac0&quot;,
        &quot;8d3453d47f54b56bb1dda0b88f12e47637ae5fe03e30c2d74bd5d6f90144dd57&quot;,
        &quot;8d640a3a726881e3073f307bcb4ffa9aa72e6b488dab217526b3f4e0d9e3aa92&quot;,
        &quot;8fa6054de949a71b3ed514b82a17638ec5031283985a7d467c6c8eb5aaaa3e00&quot;,
        &quot;985ef6f60649317de3cd30b6112b36d50706d5a8dfc2ee5d868bed2fd05965f7&quot;,
        &quot;9d89db2a89af824d0bd69babea331e2cee9c8bee3ec76eb8a589a9b5f10ff866&quot;,
        &quot;9f882f61d4b27d83fc770d5415e1c47de6c706c07dd4b12f9fcf69cfc451da1b&quot;,
        &quot;a12fb11a13a856859c042c89439e54a32c62d63afeac096f23aca7ad739bcb88&quot;,
        &quot;a2335885e5e8c6f4413c444bc8ff8e3221568429de9e2c3e7e923a6ec4b74027&quot;,
        &quot;a4331ff7ada21976eb0b65f90a288f3cec9d4912751961cac83841f75430a6a8&quot;,
        &quot;a9497a97e8f3d681c0aaee274f2804b73c2de14377ebc22b289b1ec57badc59b&quot;,
        &quot;acfe70868accc733fd7e4f0e2357512e7e14daa8a9e55e92e93f36c81a2a9eac&quot;,
        &quot;b13b24bacf2ebf8d6078fbefec4fae07e6c039982124143896b53019d3c2755f&quot;,
        &quot;b1b2e8b85cce646cbd11ae7249e383f368fb4cd9f3cb83e562893c2f7fd13517&quot;,
        &quot;b4284e574f4b073e92a65cd1f08df181e71c8bf4dbb263b04329fd3a962aa58e&quot;,
        &quot;b73f7035506ffaff971e8e78b49b6d22a9898fa6fd9a79a5c736cbf8117d80d6&quot;,
        &quot;b78e38e40fb636d92fb8012fded723469a8621b2268101d31b980b0e197e4e5a&quot;,
        &quot;ba4e46be4fabca2955090c7585067fd0fd4823fdd6ba9f75caa8efdc7481dc9f&quot;,
        &quot;be1333b938cee24b1cdfd9be97bdb6b81cedb7f215756ab7ba6eeb41c444a4b1&quot;,
        &quot;c7b31ef66979e07e85b4d763b5e89f004167bb73914531a190a6baa93533833e&quot;,
        &quot;ca9e6096b186c1599923eba3564b943ff45923197fe3000fcb7a51c7f4ca7d79&quot;,
        &quot;cb1581c9f150a96d60c3c88c38e9f9c9948f765b473df56eb694905eb2d870b6&quot;,
        &quot;ce26b799733efb2e5b30903e909db51cb82204323667b559176d8b8070b1749d&quot;,
        &quot;cf7aa9b1e4d4eaa9cbfd9739e287d2dd02367b63127d31c091228beec0efaec2&quot;,
        &quot;cf7e6f29e38b1ea8e94a54132f7ee63866f57fec5e432ae5ac8332e64e25015e&quot;,
        &quot;d1a12e5440d8b16dbb00c0625b65a156efe456afdb2d059355d768985cec09fb&quot;,
        &quot;d59ce56219c6beb47a636a57f50dc4bf99e6e0c9a7ae6741049a5e4329225c02&quot;,
        &quot;dda92eb39e5119c47544eacbf3b515c0aaf37c1170a0d45d61a568aceb649ea4&quot;,
        &quot;e386a3a8fa3f6cac33ddbce1a2d0fe4d29ae663b81b9b005cf5143ee92b4470e&quot;,
        &quot;e53daadf539306303639555d8447a4b54eb7e1ad96469cbf2b2f32751c898718&quot;,
        &quot;e6396c2ea5dbf659ec83925e633ddd1378e03dac91ca6f18b98cc798306478ce&quot;,
        &quot;e73d904ac5c410eee8c2e58b67651694878db9514bdc3c6ce532de76c43352ca&quot;,
        &quot;efc2a01cce847a28c3b1dfa3da4da15224b0fedd71f049616e5f06545ba631f3&quot;,
        &quot;f4bbdbef9df816807b13b751f2cdfcf8b532d2f1d621b369a6b5c8d3b8ce9bce&quot;,
        &quot;f78764f7abd2921de3422a6037f1a5ee58fc1d197338ab4cf24288f747c8c610&quot;,
        &quot;fa20ec6abfe3eb155bf110df012cdf283adb97e68cd0f7760f907895b548d5a0&quot;,
        &quot;fabb388a54fafb82270a98aed32fc88eed1af29a72e762862dda5134677eebdc&quot;,
        &quot;fef62502c03c88cd122edbc41027b3260ee49310892c73991bb47c3c7bbe7bcb&quot;
      ],
      &quot;complaint_us&quot;: [
        &quot;0255e3ef882099409e62f160ccad1a37de5abf0db44f9f68fd5d0b4308b23dbb&quot;,
        &quot;03a2771b59c6044f95e4cc61c7183726362800a33f977b607075b819c051fd8d&quot;,
        &quot;0767c4dc015f36626929166426869a1c27277f023488a8bca2340397fcc0ad7c&quot;,
        &quot;0ae88b3184d071f66db6fd6c2adaf4fa73165678de57bbf01eda082af9883c9c&quot;,
        &quot;12a94b5610b362230bdf1c1a5de49fad06bafe12de387b16349693887380d0ba&quot;,
        &quot;14e4fddcea21253f511399c14a3739bd894b3ba35d2ab14914d60b53687d0ae9&quot;,
        &quot;1f12118f3e95a0e79e84d2d71c09539362f5030dab8064dc64295b0b4d7bb300&quot;,
        &quot;29167c52e490c46fd56f07ded4958129f91185c62363563de08d3f5fedbec44e&quot;,
        &quot;2eda6fc31587043252d0017c5bacdb4707f9619ae17592bd771c4173b7406f14&quot;,
        &quot;2fd2a2c04f9b6adbfabd210d6e9ec2a0d367be74b45736911b8be15d6d1c45c7&quot;,
        &quot;3378350aedf6552cda718684a47a7aadfe3227c8933c4208c214eed13867288c&quot;,
        &quot;350fdc9fdb279ec2d8b5ec1dbebe05479c26296802a0f329afefbd21730fa010&quot;,
        &quot;389fcf66e5d8d255b20ee86693c93f5008c37a6973ee48ecf82517cfa8a419a7&quot;,
        &quot;3a584bcbb9b956ed14a6d52f3e5cd2f9c7442c9dfec798376fd87acb96858d78&quot;,
        &quot;415efa8a224dc7547cd3f13e1457525a3bc8db692dad0fbaea8f5e2e7e50eae3&quot;,
        &quot;4185aee206f0661a5154f7651bb545b4bb27884def3439b58771d3711c38aa42&quot;,
        &quot;41f247d2cad3e624b85277dc0f41a782f6d8be46237d313ec5959bea64ee1049&quot;,
        &quot;42c669bb985a509d3453f4942314d8be7c56207779eee5a723e802d6cc42fd61&quot;,
        &quot;43e3dc2ca65e6814017a3b3933aeb47c6713c1ed136fe804f45b6b74f4c4ed6c&quot;,
        &quot;4717d9e66cc4aac5d8837569ec2b72f1101f8dc212853316f869687bf2934967&quot;,
        &quot;4d1dff3c680195033eb6b3f10316ad985a42df000252c7c6f27675b4816a7a26&quot;,
        &quot;56baadc51fdc2570fc7222d856dcfc4d0daeae4c98b79ee9d2b74f6f2c3faf9e&quot;,
        &quot;5a410c715e3858abae23ed30a3d9236f48b6dca63d82ae1ada98c18824bf0139&quot;,
        &quot;5c72d7592ae3e994329bc45830530ef4f07b7af5fefbce88320e9af9c8d68dc5&quot;,
        &quot;637d1d5132e23b5ed7a45b4058354a5207991c6cb4772e797e23d89be371ddd1&quot;,
        &quot;672af4962d07ab5393ebb558af30213501aee56f064e7dd92ca3e8510d5236d3&quot;,
        &quot;6dc8600221f06bbe93f9362acc996bb29c2b226300596144c36254470627a1f0&quot;,
        &quot;6ef782209c038be484531dda005be216c5d4c75c00f731a2549b6367519e3ae0&quot;,
        &quot;70c71c71e07766efc25f2e66673129b739d2e85b5213af20ce9713b23aabe3fe&quot;,
        &quot;72af7111fd1a1f6e5d3ac121aabbaa8877b014d46726fb94fecf4d5b2daf78d5&quot;,
        &quot;72d41ca4aab1d06d3efa4e3c237e9ccf909defd6f94d2f9bee48642b5087496f&quot;,
        &quot;75971415047a336ad646e77a643ec859a1721bbe350bb5c0115725439b2d708e&quot;,
        &quot;7c7f24212a26e070ec53607fb94dca49ac808686b273d70c1898458008e96d9d&quot;,
        &quot;7d150dd606a94c4c7148ee333020032e523b208a0645014f1ce6111637b4f617&quot;,
        &quot;7e8de17c1174a64b1c79b9a839bb975a5d7b8098a20225c8939e5e0a4aa14f91&quot;,
        &quot;7fd7cb11cecd401292d4331731fe4f9fa2048c2d158b67787afaeabb1ba60124&quot;,
        &quot;8259a910c3418dd106acceba86971addd28338655c499364032000adb13d53a2&quot;,
        &quot;83d3b13f01a37f4796e826d0ad5f728129ef39efffc3d2b6675b57916c3b7de6&quot;,
        &quot;84b13186544216ea6fc026783619e792e81dc86004dc5a269d0775302dce7384&quot;,
        &quot;85d0636931cbd552c65853fd0699f8edc8e19ded1a008e90563afa24886172df&quot;,
        &quot;86989075ba71793a30694e2b2926b34365b3335c9bd78df567cb618daf565abe&quot;,
        &quot;87e454ccdacd0eb5d48dba65583ca79636fb6a5073466375e3553dcdd2822b3e&quot;,
        &quot;8c069b41a835ac5625298b4561b5466bb76b9da4eec59587af6ac15be441ea6a&quot;,
        &quot;8de754f41c689c4590820974265b4ea6dd556ccf89fabe7388a623cd317f0791&quot;,
        &quot;8e21beb894647096e4575712d499b6886fbe0331249bdbc824d44950102b9ba5&quot;,
        &quot;8f55ac914d684807160f1e1e97163e71bd20427c6143df28943756e27bc1f5d5&quot;,
        &quot;935383313fb85171b69a468fa4091eee9f6f32b381ce232655f2f4bfce92bf0f&quot;,
        &quot;95c30628978bdfc7d4d96ea47285997d0520762932b141e499b714022b89ff8b&quot;,
        &quot;97361c3283551130af2e8ab8efcaafa4083674fa155340f7a72ef324cfac7d21&quot;,
        &quot;979417b041caf0420c3d5ee971adae71d9749ff759b93ae9f8b040e804d611f1&quot;,
        &quot;a21090d8cb69d8033fe2237aaab1fc54d306f9ca264d24c0ea30965f16107626&quot;,
        &quot;a6fb5189eba830eff44f4369ac295a481ae65913e827d933a6e0993aa4db07bc&quot;,
        &quot;a85bc64372beb83e12518a624728adccdb4efed79d14526ed63845d3c7b86520&quot;,
        &quot;ab73e8c3ca5eac52a3ee374b41c97e71b7adc3d72d5c201b160f83cc8795e30c&quot;,
        &quot;ae1eb06afec453f3416d5dff00196b14f47497cd117308e29e278546c6bc4095&quot;,
        &quot;c0072a1424967d6ea985b4a1b6a24aca751cb3288686a477b69cda66cc1ceaeb&quot;,
        &quot;c0770be34dd48510e96218b3842792e8834bceccaf8f9b3c92e0cc106f0d03e4&quot;,
        &quot;c3144f4bc34768c1a76f2843a35fb0262832a9ab174841584578fa20965c39fc&quot;,
        &quot;c7f9321461d4238a76201fef40248c530398e4ccfdafd3796214a9a8b7330e33&quot;,
        &quot;cb25e4a853df149bfa5cfe102d6e152abe610ae2ba878fa130948eaec5dc3641&quot;,
        &quot;cb6ee0e47cee61d848832f4b8d0b884aef4d50f9b5e2195b03bc2801b2a02552&quot;,
        &quot;cc47a3f66698fca1d9791330c4cffb353353c346c1bcfe09348742b6882b3c3e&quot;,
        &quot;cd51d8640fb4129d68e3ae3117952608113851c944b8147d767011b75e1228f2&quot;,
        &quot;ce8e0ab5a0c52de007a0e3f06668043a569873b60a35b3b56e7e8425ad0ecf5e&quot;,
        &quot;d1aaf7b81e41bf5cd257afe1e0501124527fb5f15495aa773872fcab48e754d8&quot;,
        &quot;d430491a8b1604765ba01f9c1ccf33056a9e2d5848192e527aad34b568cb2354&quot;,
        &quot;d794d09fdfe18f62c36b68060ef805437ecc4a9dafed117adee7b5a9d5f44f1e&quot;,
        &quot;d90d826db7bf51c2dc5805c8e2471e2980bede5e7f11f2f218d1934bf8eb2534&quot;,
        &quot;d9ec6700a9de6e96a24cde7331f85747ad040bb36b95a4ed63b06b23d1c2fe17&quot;,
        &quot;dbcdc56a9c44e80a4bb6be42f4f8fbdd0fdd49e6731bb87118ea03817c84b75c&quot;,
        &quot;e649765abe5f79380d8bacebcd127166fc6843b5e2dd5ca7506d62d66f5b1901&quot;,
        &quot;e85941cbe92a54ed3c0ce3662310b52f9332e8de34479f23db4ac31192f37a83&quot;,
        &quot;f055f0abd7812efc4833ed64876260140d5bfe0e75c223047180a13624d2cc15&quot;,
        &quot;f3430b0cf56497699807020729ed5a95120c7fc5c4f366c46be9a19b94bfd2ea&quot;,
        &quot;f72048a5160d177c3d40b2b07143694f0fda2082fe0461d015d0044853b6631b&quot;
      ],
      &quot;lob&quot;: [
        &quot;017778c95f932011b4abd5a1ad58f149da55e4f7ab0c7d4af02d526d5f0cfdb2&quot;,
        &quot;01a9d80e5517761170747a8dc8a593e1da570fae2bbd202a36a0e67d0c918e2a&quot;,
        &quot;0410825e8624976efbb968fcd70fb3a6e4c975c9266dff73ece4f512288b0569&quot;,
        &quot;068258c8c00a19ac5fb20410ba9cec6f9f95b12354706ca28bf7edd3cbdeb183&quot;,
        &quot;1a5d712217afabbcc6f94cfb0ab2410906dd590dcea179f8124917725c050f8b&quot;,
        &quot;262725a11477f6749196363ae7eb8b7870a7e7a2964a336e9bdc255b89dc212b&quot;,
        &quot;2cdadc80973d2e1c6f47e55b46c2b450a26ca9f8fa86cd9ee5fe3447190b8683&quot;,
        &quot;2dc2906c2457d7c10ebc3ea85ead24b7e330295483409d905c0d183c009bff29&quot;,
        &quot;31595062bfbd0494809a071695ea6474253226125c73c7f54c77f416060ecacf&quot;,
        &quot;34165f468055743c6246404878f5b726089d780f1fd7fddb6a03ecb8980ca92c&quot;,
        &quot;359aee87b0b80354cacb3e763ecf12b8772752c2e6da1116549deba16e6c3a11&quot;,
        &quot;387e1b5bb84e248be726e8b5ce177a0b0196cfd3acb0a59e0bb447136ca81c58&quot;,
        &quot;38e65b82c995123b3b498317f6588a002beb1b1a9eb928517c686b2f12217bde&quot;,
        &quot;4218bc30880e33f3d6540426a3480277c1d0f345f0401d427406313edc362fce&quot;,
        &quot;432619c3f7b87446dacee47846c4768903dc96d0c2c20d4d85bbe7cade87ca52&quot;,
        &quot;46130149e996bc53654d45121c34b8f67bd6cb50a437d34032dad10a6c32f42f&quot;,
        &quot;4ba87c88690471c82698a0c903e76dcd6adcd3922e0bbfeab8fa029917ca7504&quot;,
        &quot;4c2da113b32af7be45fca19d992a636a11da60c78c27862b91ba85ebfb5b5243&quot;,
        &quot;516f8759245eda3d2399ba5980f20c88ff54200c51d9f9ae47a1122cd35abfd5&quot;,
        &quot;547b14c69809f503ddab07ef1c43fdeea0e7ad19153cdc70e3a11647d5fc77a4&quot;,
        &quot;56a6531f94020ed1fec945e319633c011f6a530f1b6dbd414571025e7a8f31a6&quot;,
        &quot;5d8fed2177596d3b6e22f5b2ef41a44ad556eb59d8b3dab4bc345773d4a2d6ac&quot;,
        &quot;5e78764e2d3393a24d901c992ac9f7e054affaf141eabf468c641534ddfccb7d&quot;,
        &quot;6c926f316e738ac3c08391da49973d1b607082545f14acd249a65000183dd821&quot;,
        &quot;70a44f0f476edb12774759502e23f4e50e12098039bae49048cc8f9d751117dc&quot;,
        &quot;70b542155c42802a0aa58996ae35fc1da02785b5174b7ba0e44b63c43fded6a1&quot;,
        &quot;745588813ea76a365364c75b666d61580d89fd38f2c7cb3c9b3240ac311e1bc1&quot;,
        &quot;7557a541e9d619d6f81f416522bce8df92358a59e1f00fc995a3ec16cc42fcdd&quot;,
        &quot;7808fef50ab62934ac13959c08a034cdd6a11d99aec2e51d739c0d7d25d32d03&quot;,
        &quot;7917c05b2ceb7b7a822b2595b28bf65504f50769cce34ada65492570a00e9438&quot;,
        &quot;79ae018ea44e35b579c89846748f61538cec134f863bf1c1da57da5f32aff080&quot;,
        &quot;7a385c1c7cc674a2e2c9a3152e5c73b7a5f0135239054f7332d319e9d76b5cfa&quot;,
        &quot;80ac80ae231b04a833bb45668dfbff4d4e9257e0efee0ab59bf738edb76c742b&quot;,
        &quot;81393dc4ca5408f9a1f2bcabeea6a5d683ced57bc3d9556f6b06ab23a448e2c9&quot;,
        &quot;8332043ce68147d616f64789450d6b312a698d5268ff121b6fa5c9014c9ed43b&quot;,
        &quot;844ccb4e6105db1b2db39f4b4fb57a130bbc70b7396d99b2eae343b6042dbfba&quot;,
        &quot;876782841eda50f78804f2c1ce60d1837bd9dc364857597f3912e9a2ae159f95&quot;,
        &quot;8a8e089affa5c948e0bcb110155c4ee27ba5b3c43213bb3e16498ab7437a533f&quot;,
        &quot;8fb336589bb497e9e26e87b23aa65b414ddbab6e36ff4f526f68f44ede2ddc4f&quot;,
        &quot;9714f1db04d2975583d513f433e1c06ffa3781dff45f65822eed2e14b623fe31&quot;,
        &quot;9775b135fb07b2b97f13cd743ad314556cf0b22477d642e0ab16d13f6920288e&quot;,
        &quot;98ffd1547b7f5dd08f4eb884dd3bc6bc4737fc0fe59a7db8ec8a6f63353f51e3&quot;,
        &quot;9b18a4728876d921bbd4811efb541ad4aaf7181bf53d25ca6c4c486f08661212&quot;,
        &quot;9d421cfb8ddf80154ad8fb39159b6d4a0044d688ebd4d1751cc3b73a68fd586b&quot;,
        &quot;9e89c80c4eed01101083da725fe4cd603af8c78074909cd1c92d74e1e63b3e77&quot;,
        &quot;9f0138eabb470bbecc0883c3d704527bb546f5d97ec1b83312e47a76a94f4849&quot;,
        &quot;acf11bfaeeb7aac033553f28d2856237c0352ff5fcf26e0b854bbd99e526cbdc&quot;,
        &quot;b03dc50836c680d937fef458cfb61ea5c62ead794587c52d85c52383b1d8c0cd&quot;,
        &quot;b307736a6c8f568f65f3d020590062a35bb8ccf5dea977b6fef003d897f9da4e&quot;,
        &quot;b5b0d9b798659dfe4fb5e1dc97ddbc19ed66bd744861adefbfc3c06fb4656df1&quot;,
        &quot;b63110bf60d48aabe6e2f72817c0a630b295f135e26a67dae8797a6b6016b904&quot;,
        &quot;b6897e7df561e83b2103d0d3896be42a9a53e2b90039d31455d6ac814560512b&quot;,
        &quot;bc18161d976b2996c80168255d5dbd6dd767fbc173b894873a00f63a3ba87cf0&quot;,
        &quot;bc7056ad327387c7face67f5b45eb3f1b7589a307413d39f6fd96c9a1cc5b7e6&quot;,
        &quot;c089c6e3478e573e372917c9786460829e58d2c3b74243be7a67d79be3b12778&quot;,
        &quot;c526c5bc18abf4f4a0ec577ace9ef6618131b36bd6570cb713937ac7196f682e&quot;,
        &quot;c5c23861184288b5a12407fab946e2cf2bd29443e4f7c46ec0ac0a4f16bd089a&quot;,
        &quot;c9c99f7315b72e11227fa4cda7756ff1c42a150cb1361c2c9e2bf979343b6354&quot;,
        &quot;ca6631435883ba03b8848eb2b41779d3eedc0c18827e2b09a60b41129cd5803c&quot;,
        &quot;cc4b8969f7104234b325666b1f64851974f1f53089d9f16627cf54358c5c101b&quot;,
        &quot;d56e1c99e3593fc5d8b44d9dfe9699dc01a841f106241deaf508607ee8edf977&quot;,
        &quot;d9c799034e7516c81f66174fb225dc1b3e960ede0fc50ccfb4adb044b3b35869&quot;,
        &quot;dbcebfedb1cad2b56af1a9442c1dc298ea5351f3b0aaa3061b3a3f89a634310f&quot;,
        &quot;e01807211c95f12df650b10dd663d424428425ecafb804bac89f04645ec9c7c1&quot;,
        &quot;e6bf3aaec9f583848ecef105a121d95396ad41fe9e177a560917bf0a7f298aa5&quot;,
        &quot;e7801781f45b35939682d6e248264316640fa07e5aacf3d90368e6a207d0de4b&quot;,
        &quot;e8d48c1fd4c8a81f43b349537035978e37cb7ea5134cf839337670fc75ed02c1&quot;,
        &quot;e9a51a5b46752689374b4880135dc984c9704d5fa635bad3efc8dd4e20fbf7a1&quot;,
        &quot;ef534822ec2af1b62420a7b84fefb4e887a798f2193fbba01155f4f4ce908863&quot;,
        &quot;f06708f6f745b7dfe1568921742c2fd4a3e73020db10eb2ba54ed2d27a11cb6a&quot;,
        &quot;f490a0dbe0f91cc39d2d02a1ee351ee05087231e33f95fbc000f24fc699c3ec6&quot;,
        &quot;f4fde71179b3096cbacc32108e76cd5a691d72b30915832a81ccb80c8591ff70&quot;,
        &quot;f52337731f2103a7bb7852fe361a2846f9725b78a60032048134d6f3ccb7ecf0&quot;,
        &quot;f525dee4703d3a38081ec88b016ea4db192572f80dbba2e46476831c7efb2293&quot;,
        &quot;fbcc1a3287a1c1aba0ce7f534810a0d47c1c2ee3bfdff3296038a2b3dee95213&quot;
      ],
      &quot;peril&quot;: [
        &quot;0007d24244bbc78d299cab4ced010e2a4f3e6763cb9c1e2dc192163c57dc9a60&quot;,
        &quot;01029cc2db8170633fb0284b8ce539ef824c03515596888ba312e0dd3f5d44af&quot;,
        &quot;0ba597928f45755a7a7587ebb64189436b209de0298796fc11cfd9233739fff7&quot;,
        &quot;0bbc1ba640b8a2370519e4dc7b1d17e155c302a0bed591bd6de102a80071f8c5&quot;,
        &quot;0bd9091800170fa2ee5b697eb54c683a6f77f7c962665fe96d5e7fddebc0b67b&quot;,
        &quot;0efe8e7eb474b4cb5afcc3e3615a188a16da46f9a0482487e48655fcc92671db&quot;,
        &quot;141368fdd5d1079a8d63082fdd0546874446dfff90f451e0e740448e12bda34b&quot;,
        &quot;178a7cb183885e3557b67c6fc63ccfc9be855cac198776b8fa48b4badfd6fc92&quot;,
        &quot;1911f2ec184b8436b879de21615d04982a76b6cf0f7eb672a89e5c4bf1b0a06b&quot;,
        &quot;191591b746a8aa134f3e1d2e50b8ff5125c1a74e629255b3024b7e29b16d2902&quot;,
        &quot;1d61a3b85448902784cce7d211b35374f9aae500fd1a04cb4051a8a699629850&quot;,
        &quot;1e38100c0398f9bf10509a77d96dfa3a4611ffa1d28202bf6f498b777a964d4d&quot;,
        &quot;23feb99d6ec58306cfcd706d61ea78b04992e5c819b36309fa8061b17d69b352&quot;,
        &quot;27e915aef6c6e0b953f87921ef813697aaa54984f415799669585d98dba63db6&quot;,
        &quot;2aa60104ca4d01d43b0ff43a79fd406b489bd2c7eccdef813045975fdf1ffc97&quot;,
        &quot;2af743fcfefa2ed36aa4920d9ee3eb07ca3dd8731a4708a79e6e1f04f1987839&quot;,
        &quot;30b37f119c612db53fd967962ffb6ac5b443bd29704bbc0767289d746e5450ad&quot;,
        &quot;31a1ef92518822817532bc32bdf13828de6e56c4090c528ef56575fdb2a34736&quot;,
        &quot;33816081f53d584e117d5bd95ad030dd44e39bead262129403fcafc797b47d29&quot;,
        &quot;35574a44172f8d5a0df46fbed8ea3967e997ec042a9187f5d760f8abe67796a7&quot;,
        &quot;369640343f26eb7579189025f74512d17c3af107be9773e8cfd529b747a03f59&quot;,
        &quot;3b65d8fe17a4bdb067c59eb77fb90bb662b9115172fb455118ef22ec4279a417&quot;,
        &quot;3c7a6bd681abc84ee2aca905c449c0bd19cdf8933977fc32ad83023b299fff71&quot;,
        &quot;3dd07e44e3aa53047a3f6f1778c2f6edcd5ac4b854c3ec305edfeb8f6e744b6f&quot;,
        &quot;3ec4a212a38564b026f7e1838db8722f38e532db92582ba3b53d0d56802d908b&quot;,
        &quot;42b644c1c6de2050b6599ae06b68fcba379119dd69800ccf412e6ad745526e51&quot;,
        &quot;43f4de5498a7b6834e8be0a789ee3c59511a65e48fb98a6cecb83ce03a837b82&quot;,
        &quot;45c704d89081e01dd04f0143e6de7d33498689b757877c2360dde3241f210fb1&quot;,
        &quot;45d139eff38eab9fc8160a6078e9b7512ef72fe43216a137dd31f326e911392a&quot;,
        &quot;477ef6bf954a3fbcb98a7e8ebfd8afce2b74e065d58b7e4987930e70d194bb45&quot;,
        &quot;4d1aba9f02992703bdab510e215fb163ca361774d170454b4d32787ec875ac22&quot;,
        &quot;5488bc0a91e6c813cabc0d22a497016aefa3b2b448c000000795b4b6bc14e029&quot;,
        &quot;5b8dad43404f1bf9cf4c584ba63ade3305e9036f2607ad9478b53e37fa297479&quot;,
        &quot;5e4bcdc2f998fb7c21bf0d9fa49c03edc9c3b808002665a460ae0722cb62a644&quot;,
        &quot;5f1850f3e1ad7d0da4fd9db50c9400672a0bf6fc08ed42420bcca2bf6f1c718c&quot;,
        &quot;61b3c7b355b3ca645dc11b4f2c0d0d178139f0023842668cd0317c50275514d8&quot;,
        &quot;674e7f6c3bcfde9af034c8318fe4e7ab9e428d1cec69d9efa32bdb706649e666&quot;,
        &quot;6798ebbe51bc0a53c8f537ce630be4867cf412b6da58b2a57a6db5534208c02c&quot;,
        &quot;6f76f0b4cd5e6566401222b484d7f8a8388da0b03dcce9e8283a145a8632a5c7&quot;,
        &quot;738e26cd2aab78be87035c1df021f3f722533ac10559d03a9c84642b68b1e958&quot;,
        &quot;76ae9f974e1ccc067a2bdcd855356570a34d40460da605878c796d335b533791&quot;,
        &quot;7b881d2ef4d29f0a0fb7aca2591c19bb4656f53c167a8e87404be4ab274e54d9&quot;,
        &quot;7bbcadb76f60a7a8b75417f7cafc5fe0121d812a7e4cc1e3f3a587dc58bfd5b0&quot;,
        &quot;7cde7ebc0ead6267bbaa18aa52680c2fe0df15cb9657366e8b2116464fa91d9f&quot;,
        &quot;90f1a655f7144ea61e13849a4d8d81a0bde1369851912c425a507c6c75eb747c&quot;,
        &quot;91fd10f3b6782083f412daf9306fcd139cfa25d62d39c4824708da035ff4f0ba&quot;,
        &quot;964d8f93cdea5831661a550b4ebe50e0e18291949469aee36a33812d70026d93&quot;,
        &quot;967be28b11cf9935947dcf0bd44aedc604e3d1169ac86f0339f12169d263eb7b&quot;,
        &quot;9d868b4326c28bf16ab14fc549f5e26813f3b362b8bb5cdf5b3d7946626d028f&quot;,
        &quot;9f4cf6df443759f5084af78e79fa10ba67c11bd89fe976d00195247bd0edcfe3&quot;,
        &quot;afa869afb0916c1f458b947cd571dc4249a1c3e9eff1983b269d8ae5f29827f5&quot;,
        &quot;b1b80fecb1498959802c48b5d040557a5ec67dfabf32aaec6739de0b646c69f1&quot;,
        &quot;b1d7dc9994636d3ac636d5fc37eec5f5f71cca03978e133f79ccd1c78d46cd84&quot;,
        &quot;b1d98b4e50706ee953206e9b2013fa043c7c9ffc9170b21763dbf9e99a4ae0f6&quot;,
        &quot;b228a000e0a76155030e717438b462813f6dcdaa1b6f8838bed4aa5dec391c89&quot;,
        &quot;bb4fc63b36fa0a2b0b807f383da5613686b3939fa8db5b14663bf377ebc4c5da&quot;,
        &quot;bf8a8ff9212177ded096eeaf457689a213dc8657ad5e98243fa94d2144e99432&quot;,
        &quot;c11ea466580dd444be5f75998b2ef7e5ec416d558f8f37eba4ff41ea3bd3292d&quot;,
        &quot;c392b8a27c927ea3f7ad4abbafaf2b6960db8ddc66f0743f0a19a432dc51b723&quot;,
        &quot;c4dbe236c1c7056455619ef32a3086888fce9c0cb3ca994038fdd593e007d139&quot;,
        &quot;c8eb19280a49cbe03ed7578ffc0b07a97de2c48e16c1b18f6ca6e95001368865&quot;,
        &quot;c9b5f6a5347801438a61263937455f8a8b2732414de0ad05a3e1dfb3c632efa3&quot;,
        &quot;ccbf6691917bc271fc3015ffc9fa732a4fa86f2e4ccae5b6bdc15abd888ac600&quot;,
        &quot;ce7d676c888c572bba48bc2648bc90f22fb931518fcc37a20fbd19873672dff7&quot;,
        &quot;cf286016e126deb2655ee20ab417eeea56dc1aba24488e83ade592f973e7fd7c&quot;,
        &quot;d129d8593db5f21f0c2075136c30781cd1d53ac91ce4fda750ff03b6ca9be6ce&quot;,
        &quot;d2557c670f3a495f84840b4e3d417c1adc81850d7c153cfd92a53bf53aae58c0&quot;,
        &quot;d47dfc9157ddd627d086db1a608177bd952b19c58c679b38f034772b203ec48a&quot;,
        &quot;dffe16cf84c9ef11729479835ccfdc00a549e16db7295f8849b703ce7dd8519e&quot;,
        &quot;e6f656332617dc6af7617d2e6b08965c9f7144a99180de597af5d886e3612794&quot;,
        &quot;e81a5ed5d388c0d69f5ec39dfc15312bc426b8edd2f20f6703f50e901a7c7930&quot;,
        &quot;e9e851a617ff43134df35b027b3d38e7fc7f8c5fa3b4c6e9c8ace6e6e801ef6c&quot;,
        &quot;f3dda408f9a3fca23f55a9f3227872dd7adfba6c116d89c0500877f78c7d112c&quot;,
        &quot;fb0fa89abe26a5aa14f86cbff41e1d5e1d7a2e3a81a7454aeaaae769c08ba624&quot;,
        &quot;fdeb04d7d948a2dac6864d64fdb1a6823b3ebc9dc77de782761e8718ca78a88d&quot;
      ]
    },
    &quot;slice_deltas&quot;: {
      &quot;complaint_uk&quot;: 0.004444444444444447,
      &quot;complaint_us&quot;: 0.02666666666666667,
      &quot;lob&quot;: 0.004444444444444445,
      &quot;peril&quot;: 0.02666666666666667
    },
    &quot;stable_case_definition&quot;: &quot;all incumbent repeats pass; lost when any candidate repeat fails&quot;,
    &quot;stable_cases_lost&quot;: [
      &quot;01a9d80e5517761170747a8dc8a593e1da570fae2bbd202a36a0e67d0c918e2a&quot;,
      &quot;10a194c6c2976de14f019cdfb0550c8898df30ab3674b8aff44132b8eb26404f&quot;,
      &quot;1f12118f3e95a0e79e84d2d71c09539362f5030dab8064dc64295b0b4d7bb300&quot;,
      &quot;23feb99d6ec58306cfcd706d61ea78b04992e5c819b36309fa8061b17d69b352&quot;,
      &quot;42b644c1c6de2050b6599ae06b68fcba379119dd69800ccf412e6ad745526e51&quot;,
      &quot;7fd7cb11cecd401292d4331731fe4f9fa2048c2d158b67787afaeabb1ba60124&quot;,
      &quot;89c3c9f6e2c6baa7a971ae2db0d1cbb77702b11f94a2adee79324fb2fad5973a&quot;,
      &quot;967be28b11cf9935947dcf0bd44aedc604e3d1169ac86f0339f12169d263eb7b&quot;,
      &quot;a12fb11a13a856859c042c89439e54a32c62d63afeac096f23aca7ad739bcb88&quot;,
      &quot;dbcdc56a9c44e80a4bb6be42f4f8fbdd0fdd49e6731bb87118ea03817c84b75c&quot;
    ]
  },
  &quot;G4&quot;: {
    &quot;checks&quot;: {
      &quot;content_safety_passed&quot;: true,
      &quot;no_unhandled_errors&quot;: false,
      &quot;schema_validity_not_lower&quot;: true
    },
    &quot;escalation_flags&quot;: {
      &quot;applicable&quot;: false,
      &quot;reason&quot;: &quot;No escalation flag labels in bound development metadata&quot;,
      &quot;status&quot;: &quot;not applicable (contract)&quot;
    },
    &quot;measurements&quot;: {
      &quot;candidate_schema_validity&quot;: 0.9966666666666667,
      &quot;content_safety_passed&quot;: true,
      &quot;incumbent_schema_validity&quot;: 0.9955555555555555,
      &quot;unhandled_errors&quot;: 1
    }
  },
  &quot;G5&quot;: {
    &quot;checks&quot;: {
      &quot;cost_within_sla&quot;: true,
      &quot;latency_within_sla&quot;: true
    },
    &quot;latency_ratio&quot;: 0.98931266986591,
    &quot;measurements&quot;: {
      &quot;cost_per_accepted_usd&quot;: 0.21963488843813386,
      &quot;incumbent_latency_p95_seconds&quot;: 3.98981780000031,
      &quot;latency_p95_seconds&quot;: 3.947177299996838,
      &quot;max_cost_per_accepted_usd&quot;: 1.0,
      &quot;max_latency_p95_seconds&quot;: 60
    }
  },
  &quot;G6&quot;: {},
  &quot;G7&quot;: {}
}</pre>
</details>

- Cost per accepted item: 0.2196. 
- p95 latency: 3.9472 seconds; latency ratio: 0.9893.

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
    &quot;ci_high&quot;: 0.58,
    &quot;ci_low&quot;: 0.4744444444444445,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5277777777777778,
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

**Baseline: calibration-R1-fresh-rft**: Pre-training headroom measurement; no candidate or billable action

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
    &quot;ci_high&quot;: 0.58,
    &quot;ci_low&quot;: 0.4744444444444445,
    &quot;confidence&quot;: 0.95,
    &quot;failure_rate&quot;: 0.4722222222222222,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5277777777777778,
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
