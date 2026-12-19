# Slot 1: Banking77 SFT

## Learn

**Not completed (time-boxed). No training job or adapter was created.** The final authorized launch failed before arming on 15 December 2026. The submit worker retained `JournalBusy`; the guard retained `ValueError`. The logs contain no traceback, so the exact failing calls are unknown. The original preflight retired at 20:38:29 UTC with cloud admission impossible. All six original processes were subsequently observed absent ([terminal receipt](../../training-preflight-90c-final.json)).

```mermaid
flowchart LR
    A[Fresh G1 passes] --> B[Final authorized launch]
    B --> C[Workers fail before arm]
    C --> D[Retire attempt; no adapter]
```

The earlier public-development accuracy was 0.813333 over 300 cases and 600 observations. That is headroom calibration, not a fine-tuning gain. The realistic final set was not evaluated. The R1 prompt challenger was rejected; the original prompt remained selected ([R1 disposition](../../r1-90f/banking77/disposition.json)).

| Gate | Outcome for this training slot |
|---|---|
| G1 headroom | Passed in the earlier calibration |
| G2 improvement | Not evaluated; no trained candidate |
| G3 regressions | Not evaluated; no trained candidate |
| G4 hard gates | Not evaluated for a trained candidate |
| G5 cost and latency | Not evaluated for a trained candidate |
| G6 sealed final | Not run |
| G7 training approval | Launch authorized, but no arm or training approval event was written |

Q152 ends further fixes and retries for this slot under the O49 time box. The attempt consumed about 20 minutes of local worker time and has a paid cloud-operation estimate of USD 0. This is not a billing reconciliation. The watchdogs explicitly retain `cleanup_confirmed: false`: the evidence proves retirement before cloud admission, not successful live cloud cleanup ([terminal receipt](../../training-preflight-90c-final.json)).

The existing [ledger](../../r1-90f/banking77/ledger.md), [hill-climb chart](../../r1-90f/banking77/hillclimb.png) and [Pareto chart](../../r1-90f/banking77/pareto.png) remain R1 calibration artifacts. They show no trained candidate or sealed-final comparison. No new chart or measurement was generated. The [disposition](disposition.json) binds their original bytes and the failure receipt.

## Do

### 1. Trace the stopped launch

**Do this:** From the repository root, run `python -m json.tool evidence/v2/hc4/slots/slot-1/disposition.json`. Read `status`, `gates` and `source_evidence`, then open the [terminal receipt](../../training-preflight-90c-final.json).

**You should see:** `not_completed_timeboxed`, `training_submitted: false`, no adapter and no measured paired training gain. The original logs and runtime files have SHA-256 bindings.

**What just happened:** You read an operational outcome and its preserved evidence. No training, inference or retry ran.

**If it goes wrong:** Restore missing evidence from the reviewed commit. Missing evidence is never a successful job or a measured improvement.

## Sources

- [Slot disposition and evidence hashes](disposition.json).
- [Original final launch outcome](../../training-preflight-90c-final.json).
- [Fresh G1 and rejected R1 challenger](../../r1-90f/banking77/disposition.json).
- [R1 calibration ledger](../../r1-90f/banking77/ledger.md).
