# Lab 2 Track A RFT evidence index

Snapshot generated 2026-12-11T17:44:24.282273+00:00 from saved local receipts. No cloud calls were made.

**Delivery disposition: documented bounded-preview limitation.** The [lead's Q29 decision](../oss120b-pilot-v3/delivery-disposition.json) selects this outcome for the optional preview lane and directs no new training now. This is a delivery scope decision. It does not claim that the RFT comparison was produced, that the model improved, or that future technical recovery routes are exhausted.

[Archived reward telemetry](../oss120b-pilot-v3/training-telemetry.png) shows the reported training observations and the available validation observations. Missing validation values are omitted. The [source archive](../oss120b-pilot-v3/terminal-artifacts.json) and [plot data](../oss120b-pilot-v3/training-telemetry.json) are supporting evidence only; they do not supply an adapter, frozen-test predictions or a paired comparison.

The [saved service estimate](../oss120b-pilot-v3/result.json) was `2026-12-12T07:18:35+00:00`, 910 minutes after creation, or 4.67 times the 195-minute cancellation window. Queue time counts against that window. This is a service estimate, not measured step throughput. The job was cancelled without a reported trained model; this is the observed outcome for this attempt.

This is the 364-row all-label feasibility pilot, selected from 1000 original training rows. The complete 100-row validation and frozen 300 test plus 20 realistic rows remain unchanged. It was not sized from measured throughput, and label coverage sampling changes the taxonomy mix and UNKNOWN frequency ([preparation](../oss120b-pilot-v3/preparation/manifest.json), [verified submission bindings](../oss120b-pilot-v3/submission-bindings.json)).

**RFT comparison incomplete.** The [latest saved job receipt](../oss120b-pilot-v3/result.json) reports `cancelled` for `ftjob-9b660d08df914e2493dfcf646fbbfdac`. Phase: `attempt_terminal_without_trained_model`. The receipt reports base `gpt-oss-120b` version `1`.

**No RFT quality conclusion is available.** Missing predictions or intervals are unavailable, not zero. The phrase 'no significant difference' applies only after a paired comparison exists; it does not describe this missing result.

The [current request](../oss120b-pilot-v3/training-request.json) identifies this attempt. Its preparation uses a [recorded training-only message conversion](../oss120b-pilot-v3/prepared-manifest.json). Frozen inference prompts remain unchanged. Pending work is not an exhausted blocker.

This attempt is terminal without a reported trained model. Serving and paired evaluation remain unavailable for this attempt. The index does not mark all recovery routes exhausted.

If cancellation or failure produces no usable adapter, the RFT predictions, paired interval and quality artifacts stay unavailable. A listed checkpoint alone does not prove an adapter can be served. If a usable adapter is produced, the full frozen evaluation remains required.

## Saved baselines, not RFT results

The [reuse audit](../baseline-reuse.json) binds the original prompts, splits and saved response hashes. This index also verifies that the repaired preparation retains those source/evaluation identities. Realistic rows are agent-written stand-ins, not human gold.

| Model role | Validation | Synthetic test | Realistic |
|---|---:|---:|---:|
| same-model serverless baseline (gpt-oss-120b) | 81/100 | 256/300 | 20/20 |
| cross-model SFT comparator (gpt-oss-20b-11.ft-19daead453bb447cb7eb132a94034f49-fsi-lab02-a-code-6a01) | 86/100 | 276/300 | 20/20 |

The smaller SFT model is a cross-model comparator. It cannot isolate the effect of RFT versus SFT. No runtime or quantization equivalence has been established for future adapter serving.

## PLAN section 7 artifact status

| Required artifact | Status | Acceptance still needed |
|---|---|---|
| `scorecard.md` | unavailable | RFT, same-model base and labelled SFT metrics; paired 95% CI, n and identities. |
| `scorecard.html` | unavailable | Rendered scorecard inspected at delivery size. |
| `charts/*.png` | unavailable | Before/after metrics, per-class deltas, confusion matrices and Lab 2 label-space sweep. |
| `examples.md` | unavailable | Five measured wins and at least two regressions or unchanged cases. |
| `training.png` | unavailable | Actual job reward telemetry, labelled as supporting evidence only. |
| `cost_latency.md` | unavailable | Measured tokens/latency, cost per 1,000 including hosting, p50/p95 and break-even. |
| `manifest.json` | partial | This index records known inputs and receipts; tuned serving/evaluation identity and measured costs remain outstanding. |

File presence alone is not validation. No empty charts, invented rewards or placeholder quality scores are created.

## Future experiment

No new training is planned for this delivery. A future experiment requires a telemetry-informed batch-size design, a separate budget, independent proof that the guard survives its owner session, and a verified 120b LoRA lifecycle. Only then can a usable adapter be served and scored on the frozen 300 test plus 20 realistic rows with the full PLAN section 7 pack. Technical recovery routes are not declared exhausted.

The [manifest](manifest.json) separates requested and service-reported hyperparameters. A null service value is unreported, not proof that the requested value was applied. The historical authorized allowance was USD 280; it is not a currently active reservation. Actual billing is unavailable; the spend log holds any later planning-estimate reconciliation. Keep [spend](../../../SPEND.md), [resources](../../../RESOURCES.md), serving and cleanup receipts aligned.

Refresh this incomplete index from the repository root after the owner saves a new job receipt:

```powershell
.\.venv\Scripts\python.exe -m labs.lab02.preview_index --key oss120b-pilot-v3
```

The command refuses to overwrite a final comparison manifest.

## Sources

- Required evidence standard (internal build note omitted)
- T11 serving and acceptance contract (internal build note omitted)
- [Baseline reuse audit](../baseline-reuse.json)
- [Original preparation](../prepared-manifest.json)
- [Current preparation](../oss120b-pilot-v3/prepared-manifest.json)
- [Requested job configuration](../oss120b-pilot-v3/training-request.json)
- [Latest saved job status](../oss120b-pilot-v3/result.json)
- [Recorded delivery disposition](../oss120b-pilot-v3/delivery-disposition.json)
