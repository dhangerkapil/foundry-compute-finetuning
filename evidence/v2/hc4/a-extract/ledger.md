# Hill-climb experiment ledger

The JSONL ledger is authoritative. Unknown values remain null; they are not passes.

| Attempt | Package | Split hashes | Metrics and intervals | Cost | Latency | Gates | Decision | Reason |
|---|---|---|---|---|---|---|---|---|
| calibration-R0-sft-headroom | {"adapter_id":null,"grader_version":"957e22439682dc0e25d2edf9a07ee50068b0524ad78d2352bfae1ce36e8fd118","hyperparameters":{"max_tokens":8192,"reasoning_effort":"low"},"job_id":null,"model":"gpt-oss-120b","prompt_hash":"4907390cac7a8ba6a79f506e93def6c8df29fd03c64778e9bda2a06e61da8765","reasoning_setting":"low","version":"7"} | {"development":"2f0835f876d58c411e3e2278200e9c9ebf15c18ea13825abd0c6a4f52a2fa3cf","optimizer":"4659bdc86a2c5364c205ac3ed5f19f8c72b0a0c21c1de67bf9fc5d4cae01ee4c","sealed_final":"f1561e881ede45397194a8eda99115c7e2abe6f99db53b662b99636318850296","train":"d46a9050500ca623e500c968b82dc485a6dd35ca6cbcb16b2c81540e503ce8c3","validation":"19c382f13e4ddb160d975ddb1d980ff0f33b90d6b159bda9515ab4594a20cb4d"} | {"primary":{"n":300,"name":"structured_field_f1","score_interval":{"ci_high":0.9179017736517705,"ci_low":0.8977302073452849,"confidence":0.95},"split":"development","status":"measured","value":0.908097611948198}} | {} | {} | {"G1":{"details":{"checks":{"base_below_90_percent":false,"measurable_gap":true},"ci_high":0.9179017736517705,"ci_low":0.8977302073452849,"confidence":0.95,"headroom_definition":"base mean below 0.90 and upper case-bootstrap bound below quality target","headroom_mean_max_exclusive":0.9,"mean":0.908097611948198,"min_rollouts_per_case":2,"n_cases":300,"n_observations":600,"n_resamples":10000,"numerical_tolerance":1e-12,"pass_threshold":1.0,"quality_target":1.0,"rft":false,"seed":42},"gate":"G1","passed":false,"reason":"Headroom fails: base_below_90_percent","status":"fail"}} | baseline | Pre-training headroom measurement; no candidate or billable action |

## Sealed-final events

A start consumes both its package and final split even if evaluation fails. A changed package, split or configuration voids its claim.

| Event | Package SHA-256 | Recorded UTC | Result or failure |
|---|---|---|---|
