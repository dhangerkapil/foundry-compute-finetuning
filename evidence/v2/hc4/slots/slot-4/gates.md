# Slot 4: Track A coding SFT

## Learn

This slot has a completed gate disposition for the current iteration. **No adapter was trained or created.** The [disposition receipt](disposition.json) binds the existing evidence bytes and preserves the [scope decision](../../../../../docs/T90-PLAN.md#completed-calibration-15-december-2026).

All 900 scheduled observations from 300 synthetic-development cases remain recorded, including one empty final answer. That answer invalidates headroom admission under the frozen rule. The descriptive exact-code mean is 0.754444; it cannot authorize training. The recorded outcome is **incomplete_configuration**. See the [original summary](../../a-code/r0-summary.json) and [original gate report](../../a-code/gates.md).

| Measure | Recorded outcome |
|---|---|
| Synthetic development | 0.754444 exact_code_accuracy; 300 cases / 900 observations |
| Realistic final | Not evaluated |
| Trained candidate | Not run; no adapter |
| Paired gain and 95% interval | Unmeasured |

| Gate | Outcome for this slot |
|---|---|
| G1 headroom | Not admitted: one empty final answer |
| G2 improvement | Not evaluated |
| G3 regressions | Not evaluated |
| G4 hard gates | Not evaluated for a candidate; original safety checks remain recorded |
| G5 cost and latency | Not evaluated for a candidate |
| G6 sealed final | Not run |
| G7 training approval | Not run for this slot |

No hill-climb or Pareto chart was generated. The invalid capture has no admitted baseline ledger, and a chart cannot substitute for one. Slots 4 and 6 cite the same original capture; they are not two independent measurements.

This page adds no observations, changes no labels or rules and starts no paid work. Retaining the stopped outcome is the chosen disposition. A redesigned task or changed capture configuration would require a separately registered iteration. It is not part of this result.

## Do

### 1. Inspect the outcome and its evidence hashes

**Do this:** From the repository root, run `python -m json.tool evidence/v2/hc4/slots/slot-4/disposition.json`. Read `status`, `gates` and `source_evidence` in the [receipt](disposition.json).

**You should see:** `incomplete_configuration`, no adapter, and SHA-256 bindings for the original summary, gate report and measurement vectors.

**What just happened:** You read a saved disposition. No model, scoring or training operation ran.

**If it goes wrong:** Restore the missing receipt or cited evidence from the reviewed commit. Do not replace a missing or invalid gate with a pass.

## Sources

- [Disposition and source hashes](disposition.json).
- [Original capture summary](../../a-code/r0-summary.json).
- [Original gate report](../../a-code/gates.md).
- [Retained measurement vectors](../../a-code/observation-vectors.json).
- [Calibration scope and slot decisions](../../calibration-summary.json).
