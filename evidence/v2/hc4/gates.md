# Calibration gate outcomes

## Learn

Only G1 was assessed for adapter admission. No adapter, paired improvement or sealed-final result exists yet. Stopped slots retain their measured evidence. The four synthetic packs have no measured realistic-final result yet.

| Slot | Pack | Method | Admission | R1 / training / final |
|---|---|---|---|---|
| 1 | [banking77](banking77/gates.md) | SFT | eligible_pending_R1 | Pending for eligible slots; unrun for stopped slots |
| 2 | [a-extract](a-extract/gates.md) | SFT | stopped_no_headroom | Pending for eligible slots; unrun for stopped slots |
| 3 | [b-extract](b-extract/gates.md) | SFT | stopped_no_headroom | Pending for eligible slots; unrun for stopped slots |
| 4 | [a-code](a-code/gates.md) | SFT | incomplete_configuration | Pending for eligible slots; unrun for stopped slots |
| 5 | [b-code](b-code/gates.md) | SFT | eligible_pending_R1 | Pending for eligible slots; unrun for stopped slots |
| 6 | [a-code](a-code/gates.md) | RFT | incomplete_configuration | Pending for eligible slots; unrun for stopped slots |
| 7 | [b-code](b-code/gates.md) | RFT | eligible_pending_R1 | Pending for eligible slots; unrun for stopped slots |

The [reference ledger](reference-ledger.md) is descriptive. Microsoft-Decision-1.1 is a **HISTORICAL comparator, captured 10 Dec 2026, Choice API**. Its settings differ from target Chat Completions; historical latency and cost are not comparable for G5. Neither it nor the frontier comparator authorizes a gate.

The [service-grader probe](grader-service-probe.json) passed all 15 primary-resource checks. One secondary-resource timeout remains unknown; the overall probe is incomplete. This does not authorize training before fresh G1.

## Do

### 1. Inspect the saved gate decisions

**Do this:** Open each pack link above and its `ledger.jsonl`, using `ExperimentLedger.read` in [ledger.py](../../../harness/fsi_ft/ledger.py). For example: `python -c "from fsi_ft.ledger import ExperimentLedger; print(ExperimentLedger('evidence/v2/hc4/banking77').read())"`.

**You should see:** A passing or failing G1 baseline. A-code instead has an invalidity receipt. G2 to G6 are unmeasured.

**What just happened:** You inspected retained admission evidence; no model was called.

**If it goes wrong:** Restore the published evidence files. Do not substitute a missing gate with a pass.

## Sources

- [Calibration summary](calibration-summary.json).
- [Frozen execution plan](../../../docs/T90-PLAN.md).
- [Reference ledger](reference-ledger.jsonl).
- [Service-grader probe](grader-service-probe.json).
