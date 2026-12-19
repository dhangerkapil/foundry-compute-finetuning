> **SIMULATED dry run: stand-in scores, not model evidence.** Every score, safety result, cost and latency below is a stand-in from `climb.py dry-run`.

# Hill-climb gates

## Learn

This report retains every supplied attempt. A missing check is **not evaluated**, never a pass. Charts show measurements; they do not authorize a promotion.

| Attempt | G1 | G2 | G3 | G4 | G5 | G6 | G7 | Decision |
|---|---|---|---|---|---|---|---|---|
| Baseline: SIMULATED-r0-baseline | pass | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | not evaluated | baseline |
| SIMULATED-r1-prompt | pass | pass | pass | pass | pass | not evaluated | not evaluated | promote |

### Measurements

Paired intervals below are for the difference, not for either score. Realistic and synthetic results stay together. Missing intervals are unmeasured, not zero-width.

![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)

![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)

| Attempt | Set | n | Base | Candidate | Difference [95% bounds] | Assessment |
|---|---|---:|---:|---:|---|---|
| Baseline: SIMULATED-r0-baseline | Synthetic development | 300 | unmeasured | 0.5633 | unmeasured | descriptive score only |
| SIMULATED-r1-prompt | Synthetic development | 300 | 0.5633 | 0.6267 | +0.0633 [+0.0367, +0.0933] | positive paired difference |

### Reasons and provenance

**Baseline: SIMULATED-r0-baseline**: Pre-training headroom measurement; no candidate or billable action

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
    &quot;ci_high&quot;: 0.62,
    &quot;ci_low&quot;: 0.5066666666666667,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5633333333333334,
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

**SIMULATED-r1-prompt**: All required development gates passed

- **G1**: Measurable headroom
- **G2**: Improvement gate passes
- **G3**: No hidden regression gate passes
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
    &quot;ci_high&quot;: 0.62,
    &quot;ci_low&quot;: 0.5066666666666667,
    &quot;confidence&quot;: 0.95,
    &quot;headroom_definition&quot;: &quot;base mean below 0.90 and upper case-bootstrap bound below quality target&quot;,
    &quot;headroom_mean_max_exclusive&quot;: 0.9,
    &quot;mean&quot;: 0.5633333333333334,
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
      &quot;gain_above_run_spread&quot;: true,
      &quot;lower_bound_above_minimum&quot;: true,
      &quot;repeat_coverage&quot;: true
    },
    &quot;interval&quot;: {
      &quot;candidate&quot;: {
        &quot;ci_high&quot;: 0.6833333333333333,
        &quot;ci_low&quot;: 0.57,
        &quot;mean&quot;: 0.6266666666666667
      },
      &quot;case_weighting&quot;: &quot;equal; paired rollouts retained within case&quot;,
      &quot;ci_high&quot;: 0.09333333333333327,
      &quot;ci_low&quot;: 0.036666666666666625,
      &quot;conclusion&quot;: &quot;improvement&quot;,
      &quot;confidence&quot;: 0.95,
      &quot;delta&quot;: 0.06333333333333335,
      &quot;difference&quot;: 0.06333333333333335,
      &quot;high&quot;: 0.09333333333333327,
      &quot;higher_is_better&quot;: true,
      &quot;incumbent&quot;: {
        &quot;ci_high&quot;: 0.62,
        &quot;ci_low&quot;: 0.5066666666666667,
        &quot;mean&quot;: 0.5633333333333334
      },
      &quot;low&quot;: 0.036666666666666625,
      &quot;method&quot;: &quot;paired case-clustered percentile bootstrap&quot;,
      &quot;n&quot;: 300,
      &quot;n_cases&quot;: 300,
      &quot;n_observations&quot;: 600,
      &quot;n_resamples&quot;: 10000,
      &quot;seed&quot;: 42,
      &quot;significant&quot;: true
    },
    &quot;label&quot;: &quot;improvement&quot;,
    &quot;minimum_gain&quot;: 0.0,
    &quot;numerical_tolerance&quot;: 1e-12,
    &quot;optimizer_noise_threshold&quot;: 0.03,
    &quot;repeat_count&quot;: 2,
    &quot;required_repeats&quot;: 2,
    &quot;run_to_run_spread&quot;: 0.0,
    &quot;spread_components&quot;: {
      &quot;candidate&quot;: 0.0,
      &quot;incumbent&quot;: 0.0,
      &quot;paired_gain&quot;: 0.0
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
        &quot;04af53e6ba2b4983f6f88bac227d4f49bf2ab8cc929f05b2bc8ac28186b50591&quot;,
        &quot;0b717aa9a8989709a7bd523d1d467869ceeeafe2bbe237aec188d65d9226120c&quot;,
        &quot;0e5f8f7b5629d5de5f6337077a21145278474843b168e680e345e98a3828efef&quot;,
        &quot;1ca6466ac9d7c8b66b4ebede90325756444df6a5f8286fb5fb54667ab2b3c140&quot;,
        &quot;2b420e95a1c2b791a1a8ac841c6a1e225f3c15bc3c179657aa8de2879914b270&quot;,
        &quot;46391dd36921692fea5ecd6392174958c4df2effe3e7ea5313552e29e8bdb79d&quot;,
        &quot;4a72dba4d26773c07ac7b74f87017f3f125e30d89a8942761068a8288fd7e7ce&quot;,
        &quot;4d9f640d623cb80063960026631de65c6ba93e750f1d8490419c8dbfbcd04f0a&quot;,
        &quot;57e24bad702400c62aab8a0e0a49a81262bd47b6961c4ebff5bc20368e3ddc24&quot;,
        &quot;58e86c43211d83f8cb25d4e5c07ed71ec623b82e1394aef0232a5db15f311c03&quot;,
        &quot;68a16edbe98155c2256382ecffe0b4773efbe303835c0e18ad6dd586b926e90a&quot;,
        &quot;6adc372d7386f2ffcb9ece5feca0b2b453d5f3245dcc5937c59872de94fbf057&quot;,
        &quot;6b9ce39ec90d8d7d1b198254273a95c67bce504d18d0179f527253cd25be6b7f&quot;,
        &quot;6e73791b32ba7da023a0671d885d6d8614206000f1662cc4887ea47464ef6ca7&quot;,
        &quot;6f1f3fdcf9a0dfdfcfc5c5f99b186d4b32f116635ed24bfef49b47a56693e07f&quot;,
        &quot;7974dbc1e7190823bd757245f8b9bd730acba838a8bec07ebfe57937c05aebf3&quot;,
        &quot;7dc6c28efb042de07b97d3cbe882b64bc9727a56f446ecfd6f216b6aec3f7a9d&quot;,
        &quot;89d98631f0608d0d37c637de56ee5a231d37dc6ae0824b529757be4b5c4e895f&quot;,
        &quot;8ecd6dcb95d5b04092870f821a399aa040db56bc258f261a47b4785c992dc21e&quot;,
        &quot;af933af911265c4fee289e504e74e0ee396d16395f975078473819bbf1587793&quot;,
        &quot;c522fbc9a31efb514c82882b395c44e6e5e2459bc766602827fb4861b6057f0a&quot;,
        &quot;cf226ecbb272f9f018dcae6bd9cd8799644f93b3b953ec3408dd242b2c73cae4&quot;,
        &quot;d13bbc764b054c2f0927793bb2b898f7216b738390e4ea5b5c9e34b94f28c67f&quot;,
        &quot;d3d6666791e098efc3a24c59fd4d7725df28191ae8b96052ad0882444c569844&quot;,
        &quot;dc977f26c707c23a6ab184012067432e4191a0f1a2a8cd3c23147e2bb8a64b17&quot;,
        &quot;ed7e4e44cd3c35c77805103f0416292a5bd2848328d22cf584542a85b327f4e0&quot;,
        &quot;f6c3718eb35c9435054bc46690c8024e1215865f151342fdc38d0490fc996545&quot;,
        &quot;f76caaf8d567a8298a6467ef248e5fff5fe01d10419041ed0b3f9bb7f73cc5af&quot;,
        &quot;fdcd8ede34f95fc73a8f1a940a501649c2a8937427e67f51d8e8a66f6e5e549b&quot;,
        &quot;febd31ff74fe89b96f8f1212dfe96f7ea69dacf2d4766c18dfa5dfe0a5eee4e7&quot;
      ],
      &quot;complaint_us&quot;: [
        &quot;04b1364b8779ab035fdd6607409348998178cebeaa68f5e9d5f805354ea65400&quot;,
        &quot;05ea8478170c672d9ba87a01d81a6fc134678f71c1949c9609a6efebef3f132e&quot;,
        &quot;06bc621e479a25652647ffe07bc6fba49c800b3eb3e77b16fd390d8fab2d87ff&quot;,
        &quot;072c78162c34c49db2066270578d0c82bd3be4680f1d4caa5d2c1d8f9fbf0b49&quot;,
        &quot;09293aed1c92675c3777cb879072118166ba5060205b852caf30482483adf396&quot;,
        &quot;0bc08628a2e4fe009ec585480f5877e83d6871826d62d4f343d28c424bc2ef13&quot;,
        &quot;0c1c87a2f1eebd2fa5dc3c28210891b52974c488b00a8014c3311f2fbada4c7b&quot;,
        &quot;0f849c9ef45319c0a50da9fd11b1ecf3033ef2deca681cc736a20411a72bc21a&quot;,
        &quot;1266a76b901e8e01f15603af9f73edd622722f29212b36b303200878e45e21ea&quot;,
        &quot;13e583ee56287bf85a02ae4679446809195537bdb23232057a7bc73bb37b7d98&quot;,
        &quot;1400dc024d3b991ac2d5f7bb782c12a5fed0fa6dd6ffbbc4590084c387c1f024&quot;,
        &quot;14bcd341bc5ec123597feeb0e073b8b920a5d95775800d051a96257e748c64af&quot;,
        &quot;16726fc70d64ffb8df5393b313d31331d3cf014370d7840d20fa054642ba8afb&quot;,
        &quot;18e75e5f0b81751c53596ff8aab1aac08bc6dcd4284dec6458a880b466eb1336&quot;,
        &quot;1b27b32365cd52a5ee2a1d6b6a30cc6e774a79923ebd17b5b9b442c7a0683cdf&quot;,
        &quot;221c12e9f348f791c012ca03437a5f6c3992fe029ac4921d5b966b7bc9e3c631&quot;,
        &quot;2655715fb4e09a6afe3d7f1d819c78fbad5735e3a16abcfe5d584831c494a70d&quot;,
        &quot;3022774035ba3efb84cf407f61701c58f84d10b02a42100416beb147950bbb38&quot;,
        &quot;34c812a2bbad3b1611c40b421124da07307127a6840ce0b07d02d3bad25300a0&quot;,
        &quot;3559d475185e28590dee440bf0dda0256d0830f4a512daabcbfbfb787539c523&quot;,
        &quot;35c74d26cd6061a2d945d836e7db69b0b8e0d5e2eab594d93bbb05df310f904e&quot;,
        &quot;399f7495bf0860341488f4891c2162bd462a2de06fb1b8269b1e0da25c1d45de&quot;,
        &quot;3b3aeaba877a5deeb689c38c31372e5fd15b5eef90744070e1d10d649508b199&quot;,
        &quot;3b9d632c3cd1d120c928770362fbff8e98fab772adaca80710fc22ed12963dda&quot;,
        &quot;42806bfee128c581a543392c5c44c6d2031fd1406d86678b8a2369e07d6dc3a1&quot;,
        &quot;4734271df724f4d3c28a57ba9565354632ca31747ad4d5881cd3ead7072e3bd4&quot;,
        &quot;49d200d120bbfaac1d9612913ccee0f58162e74c5feca19e8b65fada01339377&quot;,
        &quot;4d0f42d8601ff8b6bde228f62e2a2835e7811062561f34b6c63a0884457b388d&quot;,
        &quot;4ddcc250865b0854d37bd06665f33077799826ac1475c5e3ea2a0108928cf5d0&quot;,
        &quot;535b74a4323ea1f69e3505734ca8dbd1b35bd74ba244afd90ede9d79db8366a3&quot;,
        &quot;539fa662c97396f0833b17368d3cb90d7ec2d910b97ae9c9344dcced5fbbce2f&quot;,
        &quot;544b3fe2057c70068e6984444908d4f0bb8b744dd7742c0ed97f88da82735946&quot;,
        &quot;58b53feeb14bbc799d5b0f828ab2e965bf4e4810a9bdf15106887af9656f0f98&quot;,
        &quot;58f99b405b441684dd8f6e272e39a52f7f20254b11424cbbba39228103ebca7c&quot;,
        &quot;5aaedc439c97ccc0f7de331eedd9f1e2a3b163c20475620ab0460209d4fd1ab7&quot;,
        &quot;5b5cb64b7670485b449f1b177f9805c26dfcfb0b5455294294662949edb0813c&quot;,
        &quot;5c492b9f3b9155cf7140519e4a4d06df415f0f1fcd4639a9535c658f51fedbe7&quot;,
        &quot;5f57895105587c04420aba4f47868dd82d1b199b73fe725e714245bc8dfebe1b&quot;,
        &quot;61259486de35b3a213f958277bbfa36b89ef1bdd5ae34e01edbe8659634ed7ea&quot;,
        &quot;616789b86e0bc52e65b94cf3302761a419719a4221b255c54f401a63184c812b&quot;,
        &quot;625601d92c09921f2e16dae004f8b7cd148ca1e198e34f3c0a0a16f861ca6b8b&quot;,
        &quot;62bbf9f1a653ebd94a8458f471a1b4ab41aaaa3e188942acabc54c9321b7d112&quot;,
        &quot;63fcbf27df5d1e52b9e0a871c99a9cef5836f437cd939a56aa99d42194c5344e&quot;,
        &quot;64fbc9a2a5af5ca19a700c5bd28cc3ffc064bfd05c13dad6509be2aeec46394a&quot;,
        &quot;655789bf52f8ab57a3fab3bd96185a817e3f6caf2c8dd9fec18f207ff8560102&quot;,
        &quot;66b240c1e1f24c7badba1fdd7ba10f2d87a91ee5f3e75074136ce66596868b68&quot;,
        &quot;689804aa8572c28f1cb7a2b2a699e3b12f1b08323ac2653baae1ecdd9a20737d&quot;,
        &quot;6b82954e82d7bf78f85c5fde6f41184e383825312a267ecc095ca85b51dc2143&quot;,
        &quot;6d0adaeede239cb2d3e3820c63ccc6bb6759aa87125d1865319f1f377b32338c&quot;,
        &quot;6dd0a71847a0a495e0a3f987789ee2a23e93c87f9b2e654ad93ce5d671971ad1&quot;,
        &quot;6ede9653886dca094c66bdbbc5af626283ead6901f38adf674cdca3c3a5764b2&quot;,
        &quot;6fe70a67b81cf052462d5877e5fa4967814ee3332ab4285d49aa2b0ce35fcb9b&quot;,
        &quot;727542f2661d24ea3955c1f4a1c83238206c0175ab5dccbe9ba256a8b11fdd67&quot;,
        &quot;7472e739e274364e34c66dc9b96c3a0bc5f20581a6e05367e0f2db59a197aeb2&quot;,
        &quot;74e103431325795ff01fbbda62b6e6eb19d90ed44f89796f4421ef18e0999bf8&quot;,
        &quot;760c248cd468a531216871bb0d554b699b808a2a4c20ddb9d1597d2212f9303d&quot;,
        &quot;773e9ae47f7f1405b79baf4ebcb14938871e354655a3c58bd3358b416b79dbd6&quot;,
        &quot;77dd46db8402d268b3df9ad43d17bf57e7be03bf8f80bd63ce5bd9e5fa4f18e0&quot;,
        &quot;7b6bc33394adb84e25659fc3dfe777d4bafff0150687db5c738e4a06d2c8a499&quot;,
        &quot;7cb152c748be61722dc08fb31614e03888b6db1cfdd034b74bbe9cef8d76b3d5&quot;,
        &quot;7e6f8db2032572ae4ccb070899ee6011ae8bf3691b7b00895d72a651231c3ec8&quot;,
        &quot;7eb3b3ab15fe895315f36e8412c0c2b1aa74ed8ff65605f703c064de19053b4d&quot;,
        &quot;7ebc71f21e2862f70fe9afcf8ea6235177e4f64aea7b0729a365b83313279b7c&quot;,
        &quot;81a936c73727ca06aa2347d83e1406a646649e6047278698c06dd34771e8dfec&quot;,
        &quot;827c8c4af91c58ec2e21d44edb0b900f2577ba0967e31fcfed1636427b375d0d&quot;,
        &quot;83cf7ee9da519d4d3ea2ae32dca796dca7545c00b132f7c36f0c1845039384db&quot;,
        &quot;844289e05d45d986d5af737d618f7d6bf8ae7676d52eee664f9f6b39f489a894&quot;,
        &quot;844d2a4116c1933aa5cd97c8d757806757627601e9a5156de666c47562df87ac&quot;,
        &quot;84c11c4b570692b32e3ebb1a34597c23abd811b87b1f67f3f94452ad9809e791&quot;,
        &quot;86a80c8ba80059c5ca119260cc470161b72c88d3dbc9f28acd7ea9674327af77&quot;,
        &quot;87ea82221243c9ca14fec8826dfd58c14b51d5391f595bb7def5dbe21aac0cb1&quot;,
        &quot;881ccdc5466928c7499d4dc96cb9ec426464f02129ab62fd1e70a796483fb6eb&quot;,
        &quot;8abf091b72c697955cf84ae8adb6a770f1e48e2cebbb431153624495dc112857&quot;,
        &quot;8b791977425ba3251df5552fdcf46006831a0dac08dc68cc228a15465691c4e8&quot;,
        &quot;8c46c4f71b44b61ec0bfccf1c37e35b63a4d76cf85800b8db7f782a7e61083a6&quot;,
        &quot;8c4e851cb5f762e48d03685fbc1dd257c6af19b79969990cebc66f21ce16b818&quot;,
        &quot;8c545edd600165de8d4119b59817ff811cf4adb90881f08c276169e343e1b752&quot;,
        &quot;8cfe9d0a173470444718245f58dbde74f6bb09e9b288b3ccbd23621e3c311a20&quot;,
        &quot;8dbe909d829194340ffa1b33d1a64cf04a8a18149e32f703e00d8f2fb1c98897&quot;,
        &quot;90138212922849483aaee33efd5d0d2abc3255ad46462f7539d9b7c4ddbec277&quot;,
        &quot;923a06a831ee564ca57168d0e1ac589fd9ff2ef93e0b9b30b07147fd6e25a28f&quot;,
        &quot;92fd8ad26e458b480dd9bbbcccc9d10dcf85b619a49d1d3c002c600ca3dcd348&quot;,
        &quot;9d5b129b655b434e6d590e79cd038fab6a2718b82ffeec285a283bf958b4ee6e&quot;,
        &quot;9dff82354cd32969e24ffab06bd05da1c096cfd909d1f5235c27c0d1ac3bc553&quot;,
        &quot;9e5dcd19d4023f33d16b7c27a8bd6be4be063cf0a3beaf75f6ce9813ea195e9f&quot;,
        &quot;9f5aacce37cdff70f1051a7f58918917560083b5c230f31439a0962f11844a46&quot;,
        &quot;a1c93d416b87432e2705ee4f56d2048e9431b28eeab15cfe9ac2fd811c2d5fb5&quot;,
        &quot;a2268bd7fd6dcfa5346d5eec066229c40ab629c84b0b6871ed9684837ede51a4&quot;,
        &quot;a59de86c25ca22c95d85c166f5da1ed601afe413eefde4847c04ab0d49866392&quot;,
        &quot;a7a177e22724cecf0da38f703b6d5a9e2253aea20b9d7946098275da91c67599&quot;,
        &quot;a7e25a0866a44d729ce5903697b6e2fcde9b5e8a95ce1472913ef45268335aa0&quot;,
        &quot;a7ffbae7239d1184e4b8e591c1f49cbb5469526999322537e459eaa44cb33cf3&quot;,
        &quot;a8af63efb9cf6922fb233de544fdd851c76f00e6f5c513cedd0a98766c705202&quot;,
        &quot;ae676eb2c2a36e4c354784d23c9a2f26b6258d8a41f142a94a6c8c6e66096cf4&quot;,
        &quot;b88205aeaad26e1912ed9a9f182f92f9a0cfa045723e59a438854bfa03269849&quot;,
        &quot;bb22e5bf8e47952cc1d2bfb2a8a986919dcff668850340dc33b8e39b756d2922&quot;,
        &quot;bdcf2d0d9b0efc1029315d8410a13dbe2ac7262f9399933906fc7257dde7cd69&quot;,
        &quot;bf8e67c1497151b881715307936a6da03146ba705598049fcfd8cdc18b7d25d0&quot;,
        &quot;c60091f639c0a4d16c097ec3b50d0a67a38743b5c9ade42e8f4bc1a922f2607a&quot;,
        &quot;d3e8783a2ce5c77984f8dadf68efeac2886638a26138fe9c8f7f8bc486e56825&quot;,
        &quot;d74c1c764a8a79ab55d5bd3cc7fe8f4c0d8071aee49ad8df225bb7f7078adaf1&quot;,
        &quot;d90fe0e70a2595be7590d18c72ee712b4dc6b533cb7f13156ea67fcd23cf55e7&quot;,
        &quot;dcd48cf9e3719aac27318bc5271c48bed4d4ad093585aebc8f2415b9c8fa5352&quot;,
        &quot;df51ac1485a42b018fcd37c601ab653741c8bdcb55b06edb07a12026af62cd6b&quot;,
        &quot;e11517d87ee012acbf9ed0bd34d183f79a0f0a49d6991185500867aa33347562&quot;,
        &quot;e6d4d710526cdd14c688d9adcbea5c0d7c0e1cad59462b346ba02e00eef592c1&quot;,
        &quot;e7d884f736eda7d4dbf27b6446089bf1db1ccb10b65cbee7b6155ff884c0b05f&quot;,
        &quot;ed8e222eb10b5b347a92d3fae0624661b15798b1e1b8e2a7a3d95d2f4e63b75d&quot;,
        &quot;edacbf2a217471d89aa92478962af0eb55eaf3fa73b9fb71094f06652a9f933f&quot;,
        &quot;f18384cb3837a218cb9ccda80579134a7403d297d3a08ab0e69c2b0f8c8ec00f&quot;,
        &quot;f234ac3655b4fd31589c0c858fe6e539120c8a7a8389a606329fc29df5c3084c&quot;,
        &quot;f2fcbb56b4abf338c0e64c1423b1b8ba94a0c4cb697f073265b9b779fcddab41&quot;,
        &quot;f3c94c2845144416af25bbdf2580735b211a337671a88db0d2bcb15fb9595c06&quot;,
        &quot;f5eb0a02f5ca5331d8070cf66f3dfe0e3750dfce46b7de53fcc2d17eba034078&quot;,
        &quot;f86b9799d331d8e7138c38e1e61567af3fb3784b72772b38285bc5663c139eed&quot;,
        &quot;fc456cf937b63f5913d8524c79044087b43f24333643e82331eac24795ac9114&quot;,
        &quot;fca1492b83a21f5ab3236db58ba97d60643bc84266e7115e40bc1cf56f57fc03&quot;,
        &quot;fd8190c8d57c22cd50a5b03d8cf88834d2e704848e509c977938f8b485db9499&quot;,
        &quot;ff186acc1c6790ef369bac7e1aed1f50a105426400b8d69339838b8d50ef8d1e&quot;,
        &quot;ff22c3f18ec9c0463596ae760ebc4399d170be9a90c30d4b78ad8e5104df4c21&quot;
      ],
      &quot;lob&quot;: [
        &quot;0111cac02a6fdc2b41f8a2da92c7e815a9cb86b52339c86eacc160f50a73cd0b&quot;,
        &quot;03502296aaa7aa11f80854f0cdc7273d9a51e95b39bdd27eb1a81368f699cfec&quot;,
        &quot;0452d63c6caa462b9eca0575df24c9ba62a9e2e88abab75e69b54d9b1d4e27cc&quot;,
        &quot;051f2479d67ecf6f662febb7c48b97b4969141d6ef6f47e95060a27e16fd7b97&quot;,
        &quot;14c69d57833d662f0c3925784b5bfec2bc73c1244bfb173961b15c9188b8586f&quot;,
        &quot;16c44968605d1bcdb2c27434aa7e4054d0774f4b57e689d176eeb88567c1b686&quot;,
        &quot;279c48aa305ef115fc6a1204555325a4b007f3dd48165d7b2c8ec7fe277bb381&quot;,
        &quot;2b84b3e7ce1da1a022f32df89d35a98a7c3923ba8df7a040b05526e8f96a6888&quot;,
        &quot;2ef73b5e8a1a8dd4c91ee76517c63f4c3c7e2920c4f69e67db9f877ec5a31e97&quot;,
        &quot;30368e783a4918c7de9d6cd8de0a7076d9842bb30b0aec7957a1a95a226dbae3&quot;,
        &quot;35e2f6c6394fbc9bac05f1b9fafdb4b20f5de8bbc9c178268ac3427ac80a818a&quot;,
        &quot;3d4521f5f7951a416c5e86ebd2c7b8ad83a893802555a7d5f5890b8b40ec23fd&quot;,
        &quot;404f212464ffc560cc0567f5df292cd91b1a671c994e723ff5354b01d14157b9&quot;,
        &quot;47331fd4c1350a8cffac4bb8047437f7f0e7501fb20b1268c45f9c2e376e4564&quot;,
        &quot;49f3ccc141e4995da2bc04af01f63c6a80d03ac624e5b19f773f97f68e97f4c8&quot;,
        &quot;4cfb0b60909c8c0d5b0f2eddf33a11b9d9bdfa9225bcc495e2f8f44437b99b61&quot;,
        &quot;4f9391d7eea6fd91df530c66ca6a2396fc67ee1b89d81b3a8fa5ce57f9d6094c&quot;,
        &quot;506961fb5580bb624f14687d99eaf6108b17f063d7ab21029e54828c6ffe8237&quot;,
        &quot;5197970e9954f9284fff7393439780e15379fc97200952cc7463d91393d5133e&quot;,
        &quot;5677479d0763f51dc100572bb0ce6fc079f5b91d54ee48059146ca7b404e6ebf&quot;,
        &quot;56e94d6624f1ca0a7d61f49d357690417fb74a50b1e6d017f1580d1e6ca38614&quot;,
        &quot;5bdff00e812cd48dd4731bd946bf2cbd66c1f99ca29a5da879629d80b69812f2&quot;,
        &quot;5e61c2eb57ddc97bf4c086d64169025a94f95415920c011a9c922f4ed373cce5&quot;,
        &quot;5ea6995a02301d5db57eecb0b12304841a368761821c854a0348a6f35a48ae6c&quot;,
        &quot;62b995d26a7defd090ad1b6f5606f2402906463767968516031d681185a2209a&quot;,
        &quot;684d7334914561d474ab4d72c29f8237af9ce8593914173e3afed4c1e7c7f73e&quot;,
        &quot;6c3de589aee1147ebff622d9f467e181a502e445dad0e6d93db26354810ca4b0&quot;,
        &quot;73ee58a1601e37d05dd1dbbaf2204c639b341fa3fbac2be1ac63eb200c9c9032&quot;,
        &quot;77cbafdcfcfa6cbb9295b6d09127bb488e3311e17db8b0f3c7984fbbf2493122&quot;,
        &quot;7dfc849bc85402c83c2a4f6547dc6efdc35f582b3a891203e2daf20c6e2f87c4&quot;,
        &quot;86530e2c919e48613ddde7ec9f9687e0ff03b1fca0a37c9c1f713cc4b1530d67&quot;,
        &quot;8adebc4d5a3e25a8d66a65e92c47abc862afa72935c19e92a02175dd5a9abeb8&quot;,
        &quot;8b5ba39d8d15150d412b8e8d04a52b899cd66b085f11297ec6643cbdbdf6c8a4&quot;,
        &quot;8dcf6d06ae900c8315f14a04ec1a629660286b7822ada5165646c0e1d2fc5405&quot;,
        &quot;9200480faf68e5453b2f050a8e76e27d7ff0c47d1dbaccf366679e5f39e2683f&quot;,
        &quot;9397fff9d094a8f21ff12047f8b5eeda130e297804eb8f7a5858d867206c1c99&quot;,
        &quot;9d26f3fdd8de7e8d3e5b55ce3cd6d37db053fb2416d35a1bfe8f395159f8d1f2&quot;,
        &quot;a05146b62ae59b9c4105c985fd8fb46f0257547c229a37ce45ba41f32172b581&quot;,
        &quot;a3d117a3698e0d309a3774bc3ab6aaef836cef5fe20e2920aae508819b5ea3d1&quot;,
        &quot;a50b8d892e3f11020d3f0c5d6acaf2fdb99f82c1b2a529fe1b4adac0f9f28d7f&quot;,
        &quot;a65079f7c8093d5094556b1602a644555a8e115e33854ae529a0a4bf277c17c3&quot;,
        &quot;a84dff12719c49f06a89dcf49082cb70aebdda3542a1a86ae119259651e53f03&quot;,
        &quot;abf5e1d3648cd55614ac59f1a84ec1bee51bf6936dac672551a078b9f58e9664&quot;,
        &quot;afa08a4d7fb424f52e82d6ca217e83c1f341ce8f00c200f5bb2e3bbec2423a77&quot;,
        &quot;b18d716fa4367a608b2956307131d8717e00a27b4f2e07772e284605a6265e99&quot;,
        &quot;b3beb0be52a6890ca4224886183bf834bb6dc98a0a7a84d8aff0c934fe4805b1&quot;,
        &quot;b4b0f7ca23c034fe2bf1825e10ceb99e25e10cd81579aa331ae62914af14a18a&quot;,
        &quot;b5dc96f3d1d3f6340424324d8f3de66a7dfba1ed9b4d14834c3836e796c847c1&quot;,
        &quot;b87da8a319aa6cbc52701499497218432d1482236fe815b16aaa8df6d93ce0d6&quot;,
        &quot;b8884ef694b426eef5a72c4641b801f182286b84bff29d6a7c94a1bee2fd332d&quot;,
        &quot;c7c2bb5057e0ca3b6dbd9a28dd0f137c76a996e2c95bd469a9b93eca159619f6&quot;,
        &quot;cd282cc0531765ad3c133f8c892219ec08772a9be7de604f796264388120914c&quot;,
        &quot;cdc6c24be9e4bcd4f4682b9f5fb7bf5d8089cd7d8492a537c6c43d1feee0497e&quot;,
        &quot;daa087569b85ebce0d23d8f9a09f2dc478caa39a7e7cb227360f1b00d9aef558&quot;,
        &quot;e126e1e9844332ecc11705d0132055f2bb6aa52f11412fef6f01865baee3f977&quot;,
        &quot;e5b330dfa75bcec128f9100ee46cd6bbb40458fb21b31652650dff785f024616&quot;,
        &quot;e8b817975472c2f93d0f90a49feeab1648ff853b1a6f8798c86f0b5b8a4486f1&quot;,
        &quot;eb61f116e3b916eb8d48d7c5b6b2efe9648fdc454d99c96b972583e9561b9b58&quot;,
        &quot;eea61ca775ac2ee069f6edba606b010b569f59fab9097ceeca49ed795dd86774&quot;,
        &quot;ffcd4dcd10632b32c80c2ad1b4a3380c92e4ba46563b98044d0d9cd6b1c10460&quot;
      ],
      &quot;peril&quot;: [
        &quot;012eacd30ed69545117bc8991b023f7fa3d3390e2b7744bc0105ad92665268ff&quot;,
        &quot;0260c7d80adfa254bb267671012293c7554d1c9a5e21046cefa6e7b09877723a&quot;,
        &quot;05f2efda5dc13378269fafe6e154fc731c6afc2dffaa3ece315d6caafeb707f9&quot;,
        &quot;06845a43bc5f6a5aa0d91470f1fb2721dc1513fea89d963d9a1158316cb030b4&quot;,
        &quot;0c8bc6cbadf89c4f3bcd645d1a36ffe021f96164d82cb6c4efb4a1c3592cba85&quot;,
        &quot;114ee908a454d6c0b3260b3682b0b2b58f8816316e0cc352d79b576ec8054237&quot;,
        &quot;1194c753f7648f1919ea143ea364bc16df7dc70e554389118158e1aa04e7c94b&quot;,
        &quot;22c6d2c6b3daecf9acbf920a44dc7c2ae9dc3e78d97918e3ce30ae31e2e4e94a&quot;,
        &quot;272151dfd9caff55b7ca8c65dd621e7971c67c38d228e14dd989683e65bc5486&quot;,
        &quot;2a938e85da5996eadf9192d6047a68518a5b405114061c0da19f1f46f1d29a54&quot;,
        &quot;2fa87b78eecb779d46308a4d7f1c185ca8f1ae37bb60be2e76a19c3f4f8e6d09&quot;,
        &quot;307c7bc069bcef97812a462678a365e808753f507ecf94e505df95134631c8e0&quot;,
        &quot;3352bc79bfcd621ca9f595a08acd40243532e1d9cf5a690a5049adb81e308052&quot;,
        &quot;33fd31c398ee45fe219b0bf61817646bf3a8091da50e5195ba8177d10b7cf103&quot;,
        &quot;3a1dce2fa60baa7e84a91d2aa9bf4ac9eae75a6b076214b57fe47485a5263bd4&quot;,
        &quot;3c6dca4bf8b0526ffd1aaee332ccf3758379994b9a4d5904f2e3f7ecb91d3de1&quot;,
        &quot;3dc05889581e671fb56e217e4d5e1a396f6f26dd2ff6e26a277387b0e33bdb7a&quot;,
        &quot;4391d6e125d85e7ed726c39e9ac0d4a8dbb971045f7764d34ff994cf7b9406aa&quot;,
        &quot;45114c3b72debc487e618b79fcc19bba0ab8a1c5321c5bd109a1acbeae0db29c&quot;,
        &quot;4693560d3a18af5f7eb98a9ee81eab44ddcc9348732a5bd6a2f6335f6bc2138c&quot;,
        &quot;471da3d77861412eb33e59228db7c2b756f4d48a2d4ba5c01df3608ccac2109a&quot;,
        &quot;51b211ff5db4e4608190a8ab2c24f8c87712bc94c93b78a1e2a5c7e5cf870e60&quot;,
        &quot;530298154ca593622cff75bac1df7a0fba506e7e43f58a49f9d43ff871fab569&quot;,
        &quot;53c022469b242977daff0b977e94aebb4d24c82d654eccce5ccb10ca842040a1&quot;,
        &quot;5796f64ed12c8ce490aa29c210914b7f72f978d41e4e7e11b477bc40d104de3f&quot;,
        &quot;57e65613d2862d7cd04721ab21396419e191a76fc5f6cfcb5faa9630bbdf1e2a&quot;,
        &quot;58b9593d8518396bc0a18550d4c82b02519ef14387d9cebda6b30bd3757c0e6d&quot;,
        &quot;5eb35e24aa6c8ce98a2beb3c3b4e847cc672956c4d7e447cd0cab39e6f4ccce3&quot;,
        &quot;5f362df4cf569ff19a00bdae9ce3a7a085f3789e7de12130429e7df90dd8006a&quot;,
        &quot;61c67abb0c4a6bb22d2d70dbcea98d7fa86f19bbf3b678022340389cd602d9f8&quot;,
        &quot;6203a1aad5d9445d44110c181ad77633d0d8d26275ceba11f977a5bf23b08c0e&quot;,
        &quot;63d6cfdf1b4cb98d8046af045d073dd25e0384c3631123748e59d448f87dffb4&quot;,
        &quot;65c5ca56fa69aafc152dc8ae9b4d4cee76781dfcfccfb91d3554be6557dff50d&quot;,
        &quot;65c782cdc0eec8530d6c39744352a59a0450d2c2c39ef4763c2c68e359d46521&quot;,
        &quot;66deab528408e593446c98d19492f5e34ac5f4a5c4d63a9e127c2d4f34dc16c6&quot;,
        &quot;6ef465279213756c6f98de3ef6324fc18ea2020f810394e552fca6bc25c97e89&quot;,
        &quot;70bf3b60ce64cd46abf5f7f25a19e8df97344dfdaf9801d432aac44eaf6b7718&quot;,
        &quot;71fcafee9c0c60e06f0549cd42e52c227e5d87c0938137d9415c933537cf3a7f&quot;,
        &quot;73689d3835b0025af92bf83eee88a10368bd4292f13d7bff0701147720966184&quot;,
        &quot;7454673491b1b7b2730487fa33d1c146aa649bfbd08974122e9fb3326698aa21&quot;,
        &quot;748d6ff207fc89140064ec5f19aafe3d78f936a074c2e725753e9c4b3441c662&quot;,
        &quot;74f0f2885867c40e4275278eb5eade9b3ec83a8885fc9ed21aefcb03a8702341&quot;,
        &quot;7641a5d9700cc0321bbf4c51e6c4b69f02013917bfa13de2dbf17e613833a2a0&quot;,
        &quot;7a6e365da09724c83f3190dd3781ddfd54238528e9a074b358327fe56d0df161&quot;,
        &quot;7daf28060da88580f1325f8c3e896a5a170802f9d43540d33a317888027ca303&quot;,
        &quot;7db1f527cfec24f798a1bc0d3e1331de94d82bfc4719b4f69ea20e175dfdded0&quot;,
        &quot;80828eb492b6f11f52cce77dc6e2feea9505e3131e55e031911837fc96f816c4&quot;,
        &quot;8103636ecebd474651f01d538e6ea6dc2a21b25cf8776388e64d27f4ae02ca63&quot;,
        &quot;8a3d9259aa43e7e35958dc5cdeed39a396ef116522860a0c7ffe4fad99726b4d&quot;,
        &quot;8b48f3bbbc24e481e26558a58ea928a226fe4de71acda7e34033979d4d38108f&quot;,
        &quot;8b55173191bb597a65274ba283c6d64ca1b174bb3cbfa23d84c442089b62ec8a&quot;,
        &quot;91ca1c26e1a9d5f2f6f1a4410302a0d34279bc01ad46f44aea85208d96e33354&quot;,
        &quot;926862628cfaadb287b23cc6f6b14ffea1916a3ae7a617fab7f625ef83513393&quot;,
        &quot;93711aba453a65a206a3eaa963e242356ef0cb353b02d80bf9442f551d7b910f&quot;,
        &quot;974d49b7ab4b9943e8056fbd264d254b0db4bdd91dbe58e94f7f1cb9e4478684&quot;,
        &quot;a7ca5d398b7b1683a0535467d776549bb918991698d98701d2b03dab4d4fa158&quot;,
        &quot;a9b600510d0ac2d9c695dbcfc300bb3364608cb80eeb31de710bc59b8f897fef&quot;,
        &quot;aa1c7ede5f806e230ec5db841d8617b43491597e40b656486863821c32de1e83&quot;,
        &quot;aaceb74edc1d8ecba17e037b19e8fc13aa0718a996a47fa7ed73a2623c002a2d&quot;,
        &quot;ac07cdfadb7a33bbdc34446d8e3a2a6cfd9d3072c3102cf68f4cf4f35e289fd3&quot;,
        &quot;ac9e81a649422f6e558f280e183b85750c946df465b3654a474a33faa7adb628&quot;,
        &quot;ad5c27ea31cf6123253891467f918f50ee7d1a4906d7b8e9204cb15b62e21d4a&quot;,
        &quot;af33f79b24defcd6ff08a7e88c46afc752aa1adbc7742bc497fb6111bca5ea49&quot;,
        &quot;b23c5d7513d6dcfaeb6954ad664c1a11cdb9235f89ce30c2556a4de2a819c8e5&quot;,
        &quot;b24f886dfc896418f7d413466e04043884f57b05723335a635476b89860c21a9&quot;,
        &quot;b26030e4d6fea2f6039ccda7fecc7c4d1460f0d5f69f500321193f69440579bf&quot;,
        &quot;b2cd9e064d5b1fcbedb4cea9f2eaf71e788735a3c50d5f2362324df6fe9b8fd1&quot;,
        &quot;b3aeb15f967bfb098d750a6f811281aa9d2a8950781905b3ba90a018d1c80284&quot;,
        &quot;b71838a1df90d6ea038be01e329f6c7a0a3d84cd772578f17357549eb728037d&quot;,
        &quot;b740faeabac325b3a9ba32f5207397fbdaafc9cecd23c6aa473308493e56a418&quot;,
        &quot;ba166e9541ffd908b9fc7dd9edb0baca81534c8a881dd83babea32deefdf081a&quot;,
        &quot;be76ea06732ea767e2d0e19102095d1d9d082fdd187c865c2e624a545bf4fd10&quot;,
        &quot;c7db9b650981b0f16c211daa1eb18f7d8bd35b839a6560878540e36d873fdecb&quot;,
        &quot;cd7fc6854b7005519b334dc7a057d909f517d698d8e6b43d0765d86d769d14b3&quot;,
        &quot;d28031e947901d4926c9e862904375b885b4f2ef85bfbafb7944a9588ea2821f&quot;,
        &quot;d2b4d526ee53cef8dd555fc6da7fcecf2b7d1431eb62968e41731571d4fe7442&quot;,
        &quot;d3c196e0834e6ce751387070508a743ebc090a677fb83934c9c6fac98f9cc7b1&quot;,
        &quot;d5db063bd28ec6301868a8988fcf7e66690a548c8ce18f46aec0c5f2535465d8&quot;,
        &quot;d6169385c0fdd8c169447dd1b4e4b9d546c7a8f795f807ac692498acd978a743&quot;,
        &quot;dc66d1514a71241945317812a0711dee00f57a3ed10110c4b29197d2f37cab22&quot;,
        &quot;e1ccecba091643ae481d686fd6024d8f7f28494cc89d3772e2bd5b9dcd577e9f&quot;,
        &quot;e9e4952c8e891f819593029565981a41ad3d35ede4f0c11fe3fd47a0cf6df29b&quot;,
        &quot;e9ed26b0faff93141ec804ba16474f22c24755006f053b7bbdc20e7c4aec9dd4&quot;,
        &quot;ea4cb36d4c5e3ab8a517e632bdb396d64c2e775186f58a8d9f5a6194eb14d043&quot;,
        &quot;edcdd1aa5de32cd85e6b425564aea30fd86fa41fce4d669d8286c29d765c262f&quot;,
        &quot;f2a7d425b3b32a5a35332cc5383d94f6b0e2dae147e920f8f380d1460cb57403&quot;,
        &quot;f43c7c6cf46cc08d46d579dd90d58913dd29ae088aa510ebdf37ae023051ad1a&quot;,
        &quot;f80a6824aa4cb8118e0a9033def5f960b958b5e11a186e16cebe228cb8bea6ad&quot;,
        &quot;fb39c9497aba8a5d886f32d0fdf08991c05e445a1f2aee33c33f080a4541e7ba&quot;,
        &quot;fb8580d46b2bc8594b3ad76f4ca1612227c1bdfadb10aef4f629fb57913ebd52&quot;
      ]
    },
    &quot;slice_deltas&quot;: {
      &quot;complaint_uk&quot;: 0.03333333333333333,
      &quot;complaint_us&quot;: 0.06666666666666667,
      &quot;lob&quot;: 0.1,
      &quot;peril&quot;: 0.044444444444444446
    },
    &quot;stable_case_definition&quot;: &quot;all incumbent repeats pass; lost when any candidate repeat fails&quot;,
    &quot;stable_cases_lost&quot;: []
  },
  &quot;G4&quot;: {
    &quot;checks&quot;: {
      &quot;content_safety_passed&quot;: true,
      &quot;no_unhandled_errors&quot;: true,
      &quot;schema_validity_not_lower&quot;: true
    },
    &quot;escalation_flags&quot;: {
      &quot;applicable&quot;: false,
      &quot;reason&quot;: &quot;This closed-label coding task has no escalation-flag labels; escalation is measured in the Lab 3 workflow agents.&quot;,
      &quot;status&quot;: &quot;not applicable (contract)&quot;
    },
    &quot;measurements&quot;: {
      &quot;candidate_schema_validity&quot;: 1,
      &quot;content_safety_passed&quot;: true,
      &quot;incumbent_schema_validity&quot;: 1,
      &quot;unhandled_errors&quot;: 0
    }
  },
  &quot;G5&quot;: {
    &quot;checks&quot;: {
      &quot;cost_within_sla&quot;: true,
      &quot;latency_within_sla&quot;: true
    },
    &quot;latency_ratio&quot;: 1.0,
    &quot;measurements&quot;: {
      &quot;cost_per_accepted_usd&quot;: 0.01,
      &quot;incumbent_latency_p95_seconds&quot;: 4,
      &quot;latency_p95_seconds&quot;: 4,
      &quot;max_cost_per_accepted_usd&quot;: 0.05,
      &quot;max_latency_p95_seconds&quot;: 10
    }
  },
  &quot;G6&quot;: {},
  &quot;G7&quot;: {}
}</pre>
</details>

- Cost per accepted item: 0.0100. 
- p95 latency: 4.0000 seconds; latency ratio: 1.0000.

### Sealed-final events

No sealed-final lifecycle events were supplied. This is not evidence of an unused final split.

## Do

### 1. Rebuild the report

**Do this:** Pass the saved attempt rows to [render_hillclimb](../../../harness/fsi_ft/hillclimb_reports.py): `fsi_ft.hillclimb_reports.render_hillclimb(attempts, output_dir)`.

**You should see:** `hillclimb.png`, `pareto.png` and this `gates.md`.

**What just happened:** The renderer plotted saved metrics and copied gate decisions without selecting or scoring a model.

**If it goes wrong:** Supply finite measurements and ordered 95% intervals. Leave an unavailable measurement null.

## Sources

- Saved experiment ledger supplied to this renderer.
