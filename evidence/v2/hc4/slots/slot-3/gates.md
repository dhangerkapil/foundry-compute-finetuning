# Slot 3: Track B extraction SFT

## Learn

This slot has a completed gate disposition for the current iteration. **No adapter was trained or created.** The [disposition receipt](disposition.json) binds the existing evidence bytes and preserves the [scope decision](../../../../../docs/T90-PLAN.md#completed-calibration-15-december-2026).

The base scored 92.70% on structured field F1 over 300 synthetic-development cases and 600 observations. It does not pass the frozen requirement that the base mean be below 90%. The recorded outcome is **stopped_no_headroom**. Five Content Safety errors remain recorded. They are not passes or omitted observations. See the [original summary](../../b-extract/r0-summary.json) and [original gate report](../../b-extract/gates.md).

| Measure | Recorded outcome |
|---|---|
| Synthetic development | 0.926952 structured_field_f1; 300 cases / 600 observations |
| Realistic final | Not evaluated |
| Trained candidate | Not run; no adapter |
| Paired gain and 95% interval | Unmeasured |

| Gate | Outcome for this slot |
|---|---|
| G1 headroom | Fail: base mean is at least 90% |
| G2 improvement | Not evaluated |
| G3 regressions | Not evaluated |
| G4 hard gates | Not evaluated for a candidate; original safety checks remain recorded |
| G5 cost and latency | Not evaluated for a candidate |
| G6 sealed final | Not run |
| G7 training approval | Not run for this slot |

The existing [hill-climb chart](../../b-extract/hillclimb.png) and [Pareto chart](../../b-extract/pareto.png) retain the original baseline report. They contain no trained candidate or paired gain. The original Pareto report has no cost or latency points; empty axes are plotting defaults. No new chart was generated.

This page adds no observations, changes no labels or rules and starts no paid work. Retaining the stopped outcome is the chosen disposition. A redesigned task or changed capture configuration would require a separately registered iteration. It is not part of this result.

## Do

### 1. Inspect the outcome and its evidence hashes

**Do this:** From the repository root, run `python -m json.tool evidence/v2/hc4/slots/slot-3/disposition.json`. Read `status`, `gates` and `source_evidence` in the [receipt](disposition.json).

**You should see:** `stopped_no_headroom`, no adapter, and SHA-256 bindings for the original summary, gate report and measurement vectors.

**What just happened:** You read a saved disposition. No model, scoring or training operation ran.

**If it goes wrong:** Restore the missing receipt or cited evidence from the reviewed commit. Do not replace a missing or invalid gate with a pass.

## Sources

- [Disposition and source hashes](disposition.json).
- [Original capture summary](../../b-extract/r0-summary.json).
- [Original gate report](../../b-extract/gates.md).
- [Retained measurement vectors](../../b-extract/observation-vectors.json).
- [Calibration scope and slot decisions](../../calibration-summary.json).
