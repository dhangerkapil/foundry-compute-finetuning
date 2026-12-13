# Pattern-lab evaluation plan and contract

This runner implements the [Lab 1 and Lab 2 specifications](../../docs/PLAN.md#6-lab-specifications) and the [before/after evidence contract](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab). The parent task owns cloud resources, training and the spend ledger. This support task owns `evaluate.py` and its offline tests.

## Acceptance and evidence

| Requirement | Deliverable | Verification |
|---|---|---|
| Four frozen packs | `inspect --pack` verifies the manifest, taxonomies, schema and metadata | Offline tests load all four packs and every sweep |
| Same inputs and prompts | Request hashes cover endpoint, deployment incarnation, messages and options | Cache tests change each contract component |
| No selected-success subset | Every answer, including empty text, is cached and scored. The two observed output-parser HTTP 500 diagnostics are retained as invalid cases. Other request errors stop the run at once. HTTP 429 keeps its existing bounded retry policy | Empty-answer, parser-error continuation, cache-reuse and paired-denominator tests |
| Held-out evidence | Separate 300 test, 20 realistic and 100 validation records | Counts checked before final rendering |
| Extraction metrics | Field F1, exact match, JSON/schema validity, invented fields, UNKNOWN precision | Negative field and abstention tests |
| Coding metrics | Closed-label accuracy, macro-F1, parent accuracy, invalid rate, per-class recall | Invalid JSON and label tests |
| Honest 99% gate | Validate the binary schema-valid/no-UNKNOWN gate on validation only; accept none if it misses 99% | Validation/test separation test |
| Label sweep | Use frozen subset sets with their own prompts; no new tuning | All sweep sets validated before calls |
| Paired inference | Same frozen cases and prompt, bootstrap 95% interval | Comparison refuses changed prompt, data, options or scorer |
| Reproducibility | Store raw text, safe response diagnostics, usage, deployment and hashes | Offline `rescore` checks requests against frozen records |

## Commands

Run from the repository root with the repository virtual environment.

```powershell
python -m labs.lab01.evaluate inspect --pack a-extract
python -m labs.lab01.evaluate run --pack a-extract --key base --deployment '<name>' --model-id gpt-oss-20b --model-version '<asset-version>' --base-model-version '<asset-version>' --serving managed --deployment-receipt '<current-base-receipt>' --concurrency 1
python -m labs.lab01.evaluate run --pack a-code --key tuned --deployment '<name>' --model-id '<fine-tuned-model-id>' --model-version '<served-version>' --base-model-id gpt-oss-20b --base-model-version '<training-base-version>' --serving serverless --incarnation '<creation-receipt-id>' --sweep --concurrency 1
python -m labs.lab01.evaluate rescore --pack a-extract --key base
python -m labs.lab01.evaluate render --pack a-extract --training-receipt '<sanitized-training-receipt.json>'
```

Replace each placeholder from the current training and ready-deployment receipts.
Use `UNREPORTED` when the service does not report the served version; do not
invent version `1`. A deleted build's lifecycle receipt cannot authorize a new
live baseline. Start with one worker and preserve the same run key/cache when
lowering dispatch concurrency after rate-limit errors
([E7 recovery](../../docs/T6-IMPLEMENTATION.md#independent-pack-collection-11-december-2026-at-1345-utc),
[quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)).

`run` is a paid operation. Use an AgentBus durable job after the owner records its estimate. It checks that AgentBus is enabled before making calls. `--limit N` is a smoke run saved under a separate `-smoke` key. A full run defaults to `val,test,realistic`. Coding base and tuned runs need `--sweep`; comparators do not. Baseline and tuned runs use the same 4,096-token output limit. A run key refuses a different deployment, incarnation, prompt, data hash or request options. Cached answers and recognized error cases survive interruption.

The runner recognizes two observed service diagnostics, both HTTP 500 with a nested `InternalServerError` and code `500` ([observed checks and reconstructions](../../evidence/CHECKS.md#t6-tuned-serving-parser-check-11-december-2026)):

- The exact message `Unknown role: assistant<|channel|>commentary`.
- A message beginning `unexpected tokens remaining in message header: Some("<|constrain|>` and ending `")`. Observed payloads include `json>` followed by partial JSON and `JSON|analysis`. Payload spelling does not select the outcome. The payload is removed from the diagnostic; only a fixed description and SHA-256 of the original message are retained.

Both store an empty-output sentinel. The sentinel is not a returned assistant answer. The case is invalid, stays in the quality and paired denominators, and is never retried. Later cases continue. Authentication, configuration and other unrecognized service errors still stop the run. HTTP 429 retains its existing bounded retry policy, with a separate reservation per attempt. Cache settlement checks that the original attempt's request hash matches the cached request before changing the cost ledger.

The two historical header reconstructions use the fixed description `unexpected tokens remaining in message header: [generated payload omitted]`. Their original-message hash is in `error_reconstruction.source_error_message_sha256`, rather than `error.message_sha256`. This preserves their reconstruction provenance and distinguishes their diagnostic shape from direct captures ([recovery records](../../evidence/CHECKS.md#t6-tuned-serving-parser-check-11-december-2026)).

Recognized error rows have null token usage. Latency is measured when directly captured; the historical reconstructed rows have null latency. The original recovery provenance remains in each saved row. Unknown values are not measured zeroes. The full request reservation remains held, even if an error row contains zero token counts. Scorecards show failure counts and known usage/latency observations. Cost per 1,000 and break-even remain unavailable when usage is missing; the cost report explicitly gives missing usage as a reason. Known hosting hours, amortization items, hosting cost and rate-card provenance remain visible because they do not depend on token usage. The report does not impute the cost of a failed request from successful answers. The reserved cost remains in the allowance and spending reconciliation. Latency percentiles use only known observations. This records the service outcome without asserting its underlying cause.

Results are in `evidence/lab01/trackA/runs`, `evidence/lab01/trackB/runs`, `evidence/lab02/trackA/runs` or `evidence/lab02/trackB/runs`. Caches stay under git-ignored `outputs/pattern-evaluation`. `rescore` recomputes only derived metrics and makes no calls. Run it for all four roles when the evaluator changes between cloud runs. Rendering refuses stale scoring versions. Source-code hashes normalize line endings so Git's platform conversion does not invalidate otherwise identical code. Data and response hashes remain byte-exact. The two comparator keys default to `oss120b` and `frontier`; use `--comparator-key` twice for team-specific keys.

Supply `--price-file` and `--price-key` from a sourced rate card, plus `--hosting-hours` and `--amortization-items`. Missing prices stay unavailable. Managed Compute requires a GPU hosting rate with zero token rates, and the Lab 0 placeholder `base` rate is refused. Token inference and hosting are separate costs in [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).

For a serverless allowance, add `--max-cost-usd 25`. This is cumulative for that pack and run key, including saved responses. The durable budget ledger reserves a conservative plain-text prompt bound and the full output cap before dispatch. In-flight requests count toward the allowance. SDK retries are disabled under the guard; interrupted or failed attempts retain their reservation until reconciled. A second process cannot use the same ledger concurrently. When the allowance is reached, the command stops with its caches intact. The owner reconciles spend before changing the allowance. Hosting remains the resource lifecycle's responsibility.

The live client warms its tenant-bound Azure CLI credential before starting inference threads. Refresh is serialized; tokens remain only in memory.

Managed receipt reads use the lifecycle's bounded retry for transient Windows permission errors. Reads stop after eight attempts and seven seconds of total delay. Readiness, incarnation, freshness and deletion-deadline checks still apply after the read succeeds.

Pass the facilitator's `training-summary.json` to `--training-receipt`. The renderer requires status `succeeded`, a `model_id` or `fine_tuned_model` matching the tuned run, and a matching `base_model_version`. If the service explicitly left that version `UNREPORTED`, the scorecard and manifest carry a lineage caveat. Missing or conflicting identifiers fail before any evidence is written. The renderer reads the receipt's `result_files` CSVs, including separate `train_loss` and `eval_loss` rows, and writes normalized `training-telemetry.json`. A normalized receipt may also include a `training_curve` array of `{step, train_loss, valid_loss}` observations, with either loss omitted when absent. Unavailable telemetry is labeled rather than drawn as an invented curve. Training loss is supporting telemetry, not proof of held-out quality ([reference notebook](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)).

For a local review, pass `render --output-dir outputs/lab01/review-a-extract`. The committed run files remain the source. Rendering requires both complete base and tuned runs; it does not manufacture missing results.

## Limits

The 99% gate is deliberately conservative and may accept no records. Its precision is an empirical held-out observation, not a guarantee. It does not request model confidence because that would change the frozen code-only prompt. Review-minute savings assume three minutes per accepted record and are a scenario, not measured operations data.

The untuned Managed Compute catalog and training catalog use different version systems. Record both; weight identity and serving-runtime equivalence remain UNVERIFIED. The observed paired difference does not isolate the effect of fine-tuning ([project check](../../evidence/CHECKS.md)). The realistic set is agent-written, not human gold. It has only 20 items; it is a diagnostic, not an MVP approval set.

## Sources

- [Workshop plan](../../docs/PLAN.md)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Training telemetry reference](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown)
- [Project serving checks](../../evidence/CHECKS.md)
- [Quota and rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)
