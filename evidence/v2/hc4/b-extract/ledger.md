# Hill-climb experiment ledger

The JSONL ledger is authoritative. Unknown values remain null; they are not passes.

| Attempt | Package | Split hashes | Metrics and intervals | Cost | Latency | Gates | Decision | Reason |
|---|---|---|---|---|---|---|---|---|
| calibration-R0-sft-headroom | {"adapter_id":null,"grader_version":"957e22439682dc0e25d2edf9a07ee50068b0524ad78d2352bfae1ce36e8fd118","hyperparameters":{"max_tokens":8192,"reasoning_effort":"low"},"job_id":null,"model":"gpt-oss-120b","prompt_hash":"2f9ffac447b91a39b700bd591d88ee23f457e5588eb328c09e6865ba43b5f2b6","reasoning_setting":"low","version":"7"} | {"development":"5ef7aced828a3075a01fbcb232795fb9c354f3afa74624fdb2c5670779051111","optimizer":"68e0a85c3bd766d48e6a500e4a3bfffb95a086cff96e6182138e3bc48b12ef4f","sealed_final":"46f9fa7d762e4d592ab706c78a512584ef360fb55c0e9f378b45ab78a29db8c2","train":"8a83e1840ed1719f46359760f3dc8fd59bcbd84e62644ea69ca432c5a14043b8","validation":"2d0dc5fdf433f47feebdbbe940fc92af217f4a11ac1c40388957b5c24a0d2391"} | {"primary":{"n":300,"name":"structured_field_f1","score_interval":{"ci_high":0.9368165999531354,"ci_low":0.9166189493082195,"confidence":0.95},"split":"development","status":"measured","value":0.9269524338744526}} | {} | {} | {"G1":{"details":{"checks":{"base_below_90_percent":false,"measurable_gap":true},"ci_high":0.9368165999531354,"ci_low":0.9166189493082195,"confidence":0.95,"headroom_definition":"base mean below 0.90 and upper case-bootstrap bound below quality target","headroom_mean_max_exclusive":0.9,"mean":0.9269524338744526,"min_rollouts_per_case":2,"n_cases":300,"n_observations":600,"n_resamples":10000,"numerical_tolerance":1e-12,"pass_threshold":1.0,"quality_target":1.0,"rft":false,"seed":42},"gate":"G1","passed":false,"reason":"Headroom fails: base_below_90_percent","status":"fail"}} | baseline | Pre-training headroom measurement; no candidate or billable action |

## Sealed-final events

A start consumes both its package and final split even if evaluation fails. A changed package, split or configuration voids its claim.

| Event | Package SHA-256 | Recorded UTC | Result or failure |
|---|---|---|---|
