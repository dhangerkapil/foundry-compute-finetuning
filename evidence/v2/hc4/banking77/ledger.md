# Hill-climb experiment ledger

The JSONL ledger is authoritative. Unknown values remain null; they are not passes.

| Attempt | Package | Split hashes | Metrics and intervals | Cost | Latency | Gates | Decision | Reason |
|---|---|---|---|---|---|---|---|---|
| calibration-R0-sft-headroom | {"adapter_id":null,"grader_version":"957e22439682dc0e25d2edf9a07ee50068b0524ad78d2352bfae1ce36e8fd118","hyperparameters":{"max_tokens":8192,"reasoning_effort":"low"},"job_id":null,"model":"gpt-oss-120b","prompt_hash":"21cf63dae46ab5b7057975a4b01f57760ad41dcaffbb5899b8d0584717edb404","reasoning_setting":"low","version":"7"} | {"development":"b773d6e31c06adf89105fb72012af8e9229c7c0adc71124730192100e67a0503","optimizer":"7ceb3cab8b8a8f77656f8029f9b4055ec6ea401f67395afa4154b3a2427e0e3c","sealed_final":null,"train":"a9d11637d22c00bdd7016f25ab54b5538e96fd1af125f26b23688beec31f020f","validation":"f26d2c5f7d9e96be7e365ae2975bba5e58e4d9a0b5f61e8bc26bd3ba1c81881f"} | {"primary":{"n":300,"name":"accuracy","score_interval":{"ci_high":0.8616666666666667,"ci_low":0.7766666666666666,"confidence":0.95},"split":"development","status":"measured","value":0.82}} | {} | {} | {"G1":{"details":{"checks":{"base_below_90_percent":true,"measurable_gap":true},"ci_high":0.8616666666666667,"ci_low":0.7766666666666666,"confidence":0.95,"headroom_definition":"base mean below 0.90 and upper case-bootstrap bound below quality target","headroom_mean_max_exclusive":0.9,"mean":0.82,"min_rollouts_per_case":2,"n_cases":300,"n_observations":600,"n_resamples":10000,"numerical_tolerance":1e-12,"pass_threshold":1.0,"quality_target":1.0,"rft":false,"seed":42},"gate":"G1","passed":true,"reason":"Measurable headroom","status":"pass"}} | baseline | Pre-training headroom measurement; no candidate or billable action |

## Sealed-final events

A start consumes both its package and final split even if evaluation fails. A changed package, split or configuration voids its claim.

| Event | Package SHA-256 | Recorded UTC | Result or failure |
|---|---|---|---|
