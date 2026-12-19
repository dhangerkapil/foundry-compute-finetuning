# Slot 5: Track B coding SFT

## Learn

**Not completed (time-boxed). No adapter was trained or created.** The unchanged slot-5 launcher requires an accepted slot-1 job before opening its window; slot 1 failed unarmed and its accepted identity is absent. Q158 closes this slot under O49 because no unchanged authorized route remains ([dependency receipt](../../training-preflight-90c-final.json)).

```mermaid
flowchart LR
    A[Fresh G1 passes] --> B[Prerequisite training absent]
    B --> C[No SFT launch]
```

The prior synthetic-development exact-code mean was 0.527778 over 300 cases and 900 observations. The corresponding failure rate was 0.472222. These are headroom measurements, not fine-tuning gains. Realistic final results and the paired training gain remain unmeasured ([fresh G1 record](../../r1-90f/b-code/disposition.json)).

| Gate | Outcome for this training slot |
|---|---|
| G1 headroom | Passed in the earlier calibration |
| G2 improvement | Not evaluated; no trained candidate |
| G3 regressions | Not evaluated; no trained candidate |
| G4 hard gates | Not evaluated for a trained candidate |
| G5 cost and latency | Not evaluated for a trained candidate |
| G6 sealed final | Not run |
| G7 training approval | Not run for this slot |

No training time or paid cloud operation was consumed by this slot. The estimated paid-operation cost is USD 0. No new retry, altered prerequisite or model measurement is represented here. The [disposition](disposition.json) binds the preserved evidence bytes.

The original [ledger](../../r1-90f/b-code/ledger.md), [hill-climb chart](../../r1-90f/b-code/hillclimb.png) and [Pareto chart](../../r1-90f/b-code/pareto.png) show R1 prompt-search calibration only. They contain no trained adapter or sealed-final result. No new chart was generated.

## Do

### 1. Inspect the outcome and its evidence

**Do this:** Run `python -m json.tool evidence/v2/hc4/slots/slot-5/disposition.json` from the repository root. Read `status`, `reason`, `gates` and `source_evidence` in the [receipt](disposition.json).

**You should see:** `not_completed_timeboxed`, no submitted training job, no adapter and no paired training gain or realistic-final score.

**What just happened:** You traced a blocked training rung to the preserved headroom and dependency evidence. No model operation ran.

**If it goes wrong:** Restore missing evidence from the reviewed commit. A passing headroom check never proves that a training job ran.

## Sources

- [Slot disposition and evidence hashes](disposition.json).
- [Original failed launch and missing prerequisite](../../training-preflight-90c-final.json).
- [Fresh G1 and rejected prompt challenger](../../r1-90f/b-code/disposition.json).
- [Preserved calibration ledger](../../r1-90f/b-code/ledger.md).
