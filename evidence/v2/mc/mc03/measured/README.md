# MC-3 measured operations report

Recorded run status: **incomplete**. Verified measurement evidence: **complete**. Lifecycle status: **deleted**. This report is derived after teardown from preserved receipts. The adapter is a partial RFT checkpoint from a stopped pilot. This is an operations and teacher-label preparation demonstration, with no model-quality or cost-down claim.

The recorded runner outcome remains incomplete. Its cleanup-status lookup read the MC-2 teardown detail, which has no status field, instead of the lifecycle receipt. The preserved lifecycle verifies deletion; load coverage and safety, teacher outcomes and student hashes independently verify complete measurement evidence. This reconciliation does not change the original exit code or claim student training or model quality.

## Load measurements

Load status: **complete**. Both arms use the same eight original arithmetic prompts, two repeats and concurrency 1, 2 and 4. A complete point has 16 observations. Cold calls remain included. Failed or missing calls do not become successful samples.

| Arm | Concurrency | Successful / failed / not attempted / unrecorded | p50 (s) | p95 (s) | Returned completion tokens/s | Summed batch wall (s) |
|---|---:|---|---:|---:|---:|---:|
| base | 1 | 16 / 0 / 0 / 0 | 0.426 | 1.978 | 67.361 | 11.713 |
| adapter | 1 | 16 / 0 / 0 / 0 | 0.464 | 1.249 | 74.379 | 10.178 |
| base | 2 | 16 / 0 / 0 / 0 | 0.377 | 0.647 | 215.493 | 3.518 |
| adapter | 2 | 16 / 0 / 0 / 0 | 0.547 | 1.044 | 149.034 | 5.361 |
| base | 4 | 16 / 0 / 0 / 0 | 0.455 | 1.756 | 267.208 | 2.893 |
| adapter | 4 | 16 / 0 / 0 / 0 | 0.555 | 0.879 | 304.124 | 2.584 |

![Measured latency and throughput](latency-throughput.png)

Latency percentiles pool successful requests from both repeats and measure full completion wall time, not time to first token. Throughput divides known returned completion tokens by the sum of the matching arm/concurrency batch wall durations. It does not add overlapping request latencies or average per-batch rates. Input Content Safety checks precede the load timer; output checks follow each timed batch. Unreported usage remains unknown. These are small samples with short prompts, not workload sizing or SLA guarantees. [report.json](report.json) preserves coverage, errors, finish reasons and safety outcomes.

## Teacher-label preparation

Teacher status: **complete**. Captured: **12**; successful, safely finished calls: **12**. Student labels accepted: **12**; rejected: **0**. Student training: **not_submitted**; evaluation: **not_run**.

The teacher uses a registered gpt-oss-120b adapter and the student target is gpt-oss-20b. Captured labels come only from the declared training split; gold assistant turns were removed before inference. Safety and schema validity do not establish label correctness. No student improvement is claimed. The report verifies the saved teacher-capture, student-data and decision counts where those artifacts exist ([data generation](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation), [gpt-oss model card](https://huggingface.co/openai/gpt-oss-120b)).

## Telemetry and serving estimate

| Capture phase | Receipt | Token metrics | GPU metrics |
|---|---|---|---|
| Before load | Target deployment | not_captured | not_captured |
| Before load | Adapter deployment | not_captured | not_captured |
| Active, before cleanup | Target deployment | observed | not_observed |
| Active, before cleanup | Adapter deployment | observed | not_observed |

Availability is reported independently from load-client usage. Empty series, query errors, unsupported scopes and explicit zero samples remain separate in the raw metrics receipts. No GPU utilization is invented from token counts. Capture phases and account/target series are not summed. Legacy adapter receipts without a resource-kind field queried the wrong child-resource scope; that scope is labelled invalid in report.json and is not evidence that GPU telemetry is unavailable ([Azure Monitor metrics](https://learn.microsoft.com/rest/api/monitor/metrics/list)).

The GPU hosting estimate is **USD 8.59**, using the saved summary's GPU count and hourly rate with target create request through observed target absence, including later guard cleanup, as an upper bound on billed time. This is a list-price estimate, not an invoice. It includes provisioning and idle time but is not allocated as a quality-adjusted cost per item; Content Safety, training and other infrastructure are outside it ([Managed Compute pricing model](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)).

## Reproduce and verify

```powershell
python -m labs.mc03.report_live --live evidence/v2/mc/mc03/live --out evidence/v2/mc/mc03/measured
```

The helper refuses a lifecycle that is not deleted or has no confirmed target absence. A terminal incomplete run can still be reported, with unavailable components preserved. Existing identical reports are retained; different outputs require a fresh directory. No live receipt is altered.

| Source | SHA-256 |
|---|---|
| [evidence/v2/mc/mc03/live/summary.json](../live/summary.json) | `3b974e36e436c5f4bdfb99a868c7fc00270ea8a18c7dd74941985a85b6aef699` |
| [evidence/v2/mc/mc03/live/lifecycle.json](../live/lifecycle.json) | `d421d1ba6c68b1b2a125dc5f2eff50de96feff1591932f8bcfd105f89669e5d7` |
| [evidence/v2/mc/mc03/live/load.json](../live/load.json) | `4fadc3354ade2f59f64a2ad7c6d2fb770327aa0c981c68a168535309f51931bf` |
| [evidence/v2/mc/mc03/live/teacher.json](../live/teacher.json) | `814ca1262032185135af06866b18fb497b95924efe2e7f8b722ed6358ea33042` |
| [evidence/v2/mc/mc03/live/student/student-manifest.json](../live/student/student-manifest.json) | `1701fa0402b092375a10097089c060b52301196ec6fc0fed12603d329bbae5e9` |
| [evidence/v2/mc/mc03/live/student/student.train.jsonl](../live/student/student.train.jsonl) | `89e72b28dc727be40da64266e5c6db1427d870d853e8ae0b05af6d1d4aa66ee2` |
| [evidence/v2/mc/mc03/live/metrics-target-active.json](../live/metrics-target-active.json) | `4a9dff3b7e2d617ed8b2ce7d8202cae3b39fd0dad271e09fe5ecb465d19a5767` |
| [evidence/v2/mc/mc03/live/metrics-adapter-active.json](../live/metrics-adapter-active.json) | `064f025a139842aa66d7f5cdff7e49b1304d73325856c23ec6ea3cf802ceac82` |
| [labs/mc03/report_live.py](../../../../../labs/mc03/report_live.py) | `e6d0b2288c8ae44f0e7666eb42390a7fd44f717fa120cf7ec30fa2a17be97453` |
| [labs/mc03/operations.py](../../../../../labs/mc03/operations.py) | `7e99e72f072975d0470955247f8a3f6e471983fa84267d13d3116b40449ac960` |

Unavailable inputs: `metrics-target-before-load.json`, `metrics-adapter-before-load.json`.


## Sources

- [Azure Monitor metrics](https://learn.microsoft.com/rest/api/monitor/metrics/list)
- [Managed Compute overview](https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview)
- [Fine-tuning data generation](https://learn.microsoft.com/azure/foundry/fine-tuning/data-generation)
- [gpt-oss-120b model card](https://huggingface.co/openai/gpt-oss-120b)
- The preserved local receipts and hashes listed above.
