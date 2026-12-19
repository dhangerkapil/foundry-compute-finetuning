# Workshop timings

Times are observed UTC timestamps from durable-job receipts. They are not a
workshop-duration guarantee. Queue and training durations will be recorded from
service events, not inferred from local command runtime ([cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

| Task | Operation | Started UTC | Ended UTC | Observed outcome |
|---|---|---|---|---|
| T3 | Read-only readiness J26 | 2026-12-10 23:10:38 | 2026-12-10 23:12:41 | Authentication chain timed out; mapped CLI read-only catalog succeeded separately |
| T3 | Base deployment preflight J27 | 2026-12-10 23:12:10 | 2026-12-10 23:14:19 | No creation; CLI inventory exceeded shared deadline |
| T3 | Base deployment API request J31 | 2026-12-10 23:14:54 | 2026-12-10 23:17:39 | No creation; GlobalStandard unsupported for untuned gpt-oss-20b version 11 |
| T3 | OSS120b deployment J37 | 2026-12-10 23:20:55 | 2026-12-10 23:23:31 | Global Standard deployment succeeded |
| T3 | MAI comparator deployment J42 | 2026-12-10 23:25:16 | 2026-12-10 23:27:09 | Global Standard deployment succeeded |
| T3 | Ten-row V2 probe J44 | 2026-12-10 23:26:29 | 2026-12-10 23:29:21 | Accepted; first cancellation returned cancelled. Service creation and finish both 23:29:14 UTC |
| T3 | OSS120b full frozen evaluation J45 | 2026-12-10 23:28:24 | 2026-12-10 23:33:02 | 300 rows scored; two smoke rows reused from cache; [receipt](lab00/oss120b-evaluate.json) |
| T3 | Frontier full frozen evaluation J48 | 2026-12-10 23:30:06 | 2026-12-10 23:34:44 | 300 rows scored; two smoke rows reused from cache; [receipt](lab00/frontier-evaluate.json) |
| T3 | MAI initial full evaluation J51 | 2026-12-10 23:31:57 | 2026-12-10 23:34:55 | HTTP 429 stopped the run; successful responses cached; no subset score; [error](lab00/mai-evaluate-error.json) |
| T3 | Decision first smoke J53 | 2026-12-10 23:33:58 | 2026-12-10 23:35:08 | Two HTTP 200 responses at 23:35:05 and 23:35:06, then local parse failure; usage included in spend; [raw receipts](lab00/decision-api-receipts.json.gz) |
| T3 | MAI throughput increase J54 | 2026-12-10 23:35:48 | 2026-12-10 23:37:03 | Global Standard capacity 100 confirmed; [receipt](lab00/mai-scale.json) |
| T3 | Decision corrected smoke J56 | 2026-12-10 23:38:28 | 2026-12-10 23:39:33 | Two rows completed and later reused by the full evaluation; [smoke](lab00/decision-smoke.json) |
| T3 | MAI resumed full evaluation J57 | 2026-12-10 23:39:08 | 2026-12-10 23:50:28 | All 300 rows scored using preserved cache and remaining calls; [receipt](lab00/mai-evaluate.json) |
| T3 | Decision initial full evaluation J60 | 2026-12-10 23:40:01 | 2026-12-10 23:40:59 | HTTP 429 stopped the run; successful responses cached; [error](lab00/decision-evaluate-error.json) |
| T3 | Managed Compute lifecycle J62 | 2026-12-10 23:41:07 | 2026-12-11 00:11:50 | Create requested 23:41:55, accepted 23:42:08; readiness observed 23:56:48; deletion requested 00:02:50, confirmed absent 00:11:47; [receipt](lab00/managed-base-deployment.json) |
| T3 | Decision resumed, paced full evaluation J63 | 2026-12-10 23:42:17 | 2026-12-10 23:47:29 | All 300 rows scored; complete history has 302 successes and 20 rate-limit responses; [receipt](lab00/decision-evaluate.json) |
| T3 | V2 scoped cleanup J72 | 2026-12-10 23:50:43 | 2026-12-10 23:51:42 | At 23:51:39, job confirmed cancelled and uploaded file deleted; [receipt](lab00/v2-cleanup.json) |
| T3 | Managed baseline smoke J79 | 2026-12-10 23:57:00 | 2026-12-10 23:57:32 | Two successful responses, reused in full evaluation; [receipt](lab00/base-managed-evaluate-smoke.json) |
| T3 | Managed baseline full frozen set J81 | 2026-12-10 23:58:24 | 2026-12-11 00:00:57 | 300 rows, 249 correct, zero invalid, all finish reasons stop; [receipt](lab00/base-managed-evaluate.json) |
| T3 | Global default SFT submission J82 | 2026-12-11 00:01:56 | 2026-12-11 00:03:52 | Accepted at service timestamp 00:03:45; defaults 2 epochs, batch 32, learning-rate multiplier 1.0; [receipt](lab00/sft-submit.json) |
| T3 | Early Managed Compute cleanup J83 | 2026-12-11 00:02:02 | 2026-12-11 00:11:44 | DELETE requested at 00:02:50; deletion confirmed at 00:11:39, reconfirmed by J62 at 00:11:47; final cost uses the later observation |
| T3 | SFT monitor J91 | 2026-12-11 00:07:00 | 2026-12-11 00:32:27 | Monitor lost; the cloud job continued. Recovered by J153 without resubmission |
| T3 | Recovered SFT monitor J153 | 2026-12-11 03:06:37 | 2026-12-11 03:13:32 | Existing job succeeded; final events, checkpoints and CSV saved; [receipt](lab00/training-monitor.json) |
| T3 | MAI and Decision cleanup J95 | 2026-12-11 00:12:37 | 2026-12-11 00:14:01 | Both workshop deployments confirmed deleted; [receipt](lab00/comparator-cleanup.json) |
| T3 | In-flight event capture J98 | 2026-12-11 00:21:14 | 2026-12-11 00:22:41 | Service events retained; training still running; [events](lab00/training-events-inflight.json) |
| T3 | Read-only partial metrics check J99 | 2026-12-11 00:23:38 | 2026-12-11 00:24:55 | The service-created result file had zero metric rows. No training curve or completed result was inferred |
| T3 | Tuned artifact deployment J156 | 2026-12-11 03:15:21 | 2026-12-11 03:21:13 | Exact succeeded-job artifact; Global Standard capacity 100; separate serving version absent; [receipt](lab00/tuned-deploy.json) |
| T3 | Tuned full frozen evaluation J158 | 2026-12-11 03:23:15 | 2026-12-11 03:27:41 | All 300 rows preserved; 214 correct and 44 invalid; no selective retry; [receipt](lab00/tuned-evaluate.json) |
| T3 | Paired pack generation J160 | 2026-12-11 03:28:20 | 2026-12-11 03:29:55 | Real frozen base/tuned data, paired confidence intervals and charts; [manifest](lab00/manifest.json) |
| T3 | Microsoft Foundry saved-prediction checks J161 | 2026-12-11 03:28:22 | 2026-12-11 03:35:34 | Both exact-match runs completed; 249 and 214 passes, zero errors/skips; [receipt](lab00/foundry-evaluation.json) |

The table uses BuildCoordinator job timestamps, which include interpreter startup and
local orchestration. The evaluation receipts record narrower invocation windows:
OSS120b 23:29:41 to 23:32:53; frontier 23:31:54 to 23:34:37; resumed MAI 23:39:54 to
23:50:23; resumed Decision 23:42:26.797368 to 23:47:13.364276, all UTC. A resumed
window is not the total time from the first smoke request to completion.

## Request latency on the full frozen set

Every row below has 300 latency observations. Percentiles use the original request
latencies retained in cache, including request retries, rather than the time needed
to load cached files. All four successful two-row smoke results are included in
their full runs once. Decision's pacing delay before request admission is excluded;
its latency is therefore not end-to-end throughput latency
([adapter and run contract](../labs/lab00/run_decision.py)).

| Comparator | p50 seconds | p95 seconds | Result receipt |
|---|---:|---:|---|
| Untuned gpt-oss-20b, Managed Compute | 0.843921 | 3.232228 | [300 rows](lab00/base.json) |
| Tuned gpt-oss-20b, Global Standard | 0.694223 | 6.803423 | [300 rows](lab00/tuned.json) |
| gpt-oss-120b | 0.438845 | 9.709141 | [300 rows](lab00/oss120b.json) |
| gpt-6-astra | 1.286965 | 2.993087 | [300 rows](lab00/frontier.json) |
| MAI-Thinking-1 | 7.152747 | 20.193461 | [300 rows](lab00/mai.json) |
| Microsoft-Decision-1.1 | 0.161379 | 1.241918 | [300 rows](lab00/decision.json) |

MAI's result includes its one invalid output. Neither the MAI rate-limit failure
nor the Decision parse and rate-limit failures are reported as successful subset
evaluations. Token usage from Decision's two additional successful calls is
separately accounted in [SPEND.md](SPEND.md).

The SFT job `ftjob-95c693a9b1ce4e969a2004f371869fa8` succeeded.
[Service events](lab00/training-events-inflight.json)
record enqueue at 00:03:45 UTC, training-file preprocessing at 00:04:35,
preprocessing completion at 00:10:37, job start at 00:10:39 and fine-tuning start
at 00:11:23 on 11 December. Enqueue to preprocessing is 50 seconds; enqueue to
job start is 6 minutes 54 seconds including preprocessing. The service does not
separately report a pure scheduler-queue duration. Enqueue to fine-tuning start
is 7 minutes 38 seconds. The success event is at 01:02:10 UTC and the job's
`finished_at` is 01:02:32 UTC. Fine-tuning start to success is 50 minutes 47
seconds; enqueue to finished is 58 minutes 47 seconds, including preprocessing
and finalization. These are service elapsed intervals, not pure GPU training
time. The result CSV separately reports `train_runtime=344.5198` seconds.
Its metrics event timestamps do not reconcile to that runtime, so neither is
used to infer billable GPU hours. The model uses token-based training pricing
([terminal events](lab00/training-events.json), [summary](lab00/training-summary.json),
[cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
The original estimated finish of 17:44:45 UTC was not the observed finish.
A later GET during J168 (03:41:19 to 03:42:56 UTC) changed the job's
`finished_at` to 03:20:13 UTC. The service gave no explanation. The original
terminal receipt, event chronology and later response are all preserved;
the intervals above describe the initial receipt, not an immutable service
end timestamp or billed duration ([later response](lab00/training-input-cleanup.json),
[reconciliation](lab00/training-summary.json)).
The job reports 1,047,824 trained tokens; its final event reports 1,261,820 billed
training tokens. [SPEND.md](SPEND.md) retains both and prices the latter.
The ten-row V2 admission probe was a separate cancelled job; its null trained-token
count is not a measured zero. The completed baseline's invocation window was
23:58:51 to 00:00:54 UTC; its saved original request latencies include the earlier
two-row smoke. See [route checks](CHECKS.md) for the accepted serving difference.

## Sources

- [Lab 0 redacted API receipt](lab00/base-arm-error.json)
- [Comparator rates and measured-use estimates](SPEND.md)
- [V2 cancellation](lab00/v2-v2.json) and [cleanup](lab00/v2-cleanup.json)
- [Managed Compute lifecycle receipt](lab00/managed-base-deployment.json)
- [Training timing and cost guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
