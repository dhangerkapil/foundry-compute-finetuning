# Seven model-lane slot outcomes

## Learn

Final outcome, 15 December 2026: **seven slots not completed (time-boxed), zero trained adapters, no before/after fine-tuning comparison and no gain claimed**. No training job was created, so no training spend was incurred. Lead decision Q158 accepts these records under the O49 time box, preserving each slot's exact reason. No final same-target comparison or sealed realistic result exists ([seven outcome records](timebox-outcomes.json), [final launch receipt](training-preflight-90c-final.json)).

The seven slots record what happened to each planned training rung. The amended acceptance condition is met by these explicit outcome records, subject to review. It does not mean that the intended seven-adapter run succeeded. The earlier no-headroom and invalid-G1 records remain unchanged beneath the final time-box disposition ([calibration scope](calibration-summary.json), [final outcome manifest](timebox-outcomes.json)).

```mermaid
flowchart TD
    A[Recorded headroom evidence] --> B[Slots 2 and 3: no headroom]
    A --> C[Slots 4 and 6: invalid admission]
    A --> D[Slots 1, 5 and 7: fresh G1 passes]
    B --> E[Time-boxed; preserve no-headroom stop]
    C --> F[Time-boxed; preserve invalid G1]
    D --> G[Slot 1: launch failed; time-boxed]
    G --> H[Slots 5 and 7: time-boxed; prerequisite absent]
```

| Slot | Planned rung | Development evidence | Current outcome | Realistic final |
|---|---|---|---|---|
| 1 | Banking77 SFT | Fresh public-development accuracy 0.813333; 300 cases / 600 observations | [Not completed (time-boxed)](slots/slot-1/gates.md): final launch failed unarmed; no adapter | Not evaluated |
| 2 | Track A extraction SFT | Synthetic structured field F1 0.908098; 300 cases / 600 observations | Not completed (time-boxed): [no headroom](slots/slot-2/gates.md); no adapter | Not evaluated |
| 3 | Track B extraction SFT | Synthetic structured field F1 0.926952; 300 cases / 600 observations; five retained safety errors | Not completed (time-boxed): [no headroom](slots/slot-3/gates.md); no adapter | Not evaluated |
| 4 | Track A coding SFT | Synthetic descriptive exact-code mean 0.754444; 300 cases / 900 observations; one retained empty answer | Not completed (time-boxed): [invalid G1](slots/slot-4/gates.md); no adapter | Not evaluated |
| 5 | Track B coding SFT | Fresh synthetic exact-code mean 0.527778; 300 cases / 900 observations | [Not completed (time-boxed)](slots/slot-5/gates.md): unchanged launch path requires slot 1's accepted job; no adapter | Not evaluated |
| 6 | Track A coding RFT | Same invalid capture as slot 4, not a second measurement | Not completed (time-boxed): [invalid G1](slots/slot-6/gates.md); no adapter | Not evaluated |
| 7 | Track B coding RFT | Same fresh capture as slot 5; failure rate 0.472222 | [Not completed (time-boxed)](slots/slot-7/gates.md): SFT evidence is absent; no adapter | Not evaluated |

The original [R0 reports](CALIBRATION.md) keep their dates and observations. The later [90f prompt search](r1-90f/summary.json) completed for Banking77 and Track B coding. Both selected challengers were rejected on development, with no significant difference; the original prompts remain selected. The [offline preparation](training-preparation-90a.json) independently reconstructed the admission prerequisites. It does not establish that the complete live launch fits its admission window or that its detached guard survives a session ending.

For the four stopped or invalid slots, G2 to G6 are unmeasured or not run, and no training G7 was used. No paired gain is claimed. The extraction slots link their preserved baseline-only charts. Track A coding has no valid baseline ledger and therefore no fabricated hill-climb or Pareto chart. Its two dispositions bind the same invalidity evidence ([slot 4 receipt](slots/slot-4/disposition.json), [slot 6 receipt](slots/slot-6/disposition.json)).

The chosen disposition preserves the data, labels, capture rules and unsuccessful observations. No further fix, retry, changed dependency or successor path is authorized for this iteration. Reading this index starts no paid work. The earlier [calibration cost and cleanup](calibration-summary.json) and [90f cost and cleanup](r1-90f/summary.json) remain separate from unstarted training. The [final resource inventory](cleanup-final.json) records the dated check for remaining targets, adapters and deployments.

## Do

### 1. Trace a stopped slot to its original evidence

**Do this:** Open a slot page in the table, then its `disposition.json`. For slot 2, run `python -m json.tool evidence/v2/hc4/slots/slot-2/disposition.json` from the repository root.

**You should see:** `stopped_no_headroom`, a failed G1, no adapter, unmeasured final results and SHA-256 bindings to the original files. Slots 4 and 6 instead show `incomplete_configuration` and an invalid G1 admission.

**What just happened:** You followed a saved outcome to its measured source. No evaluation or training ran.

**If it goes wrong:** Restore missing evidence from the reviewed commit. A missing, failed or invalid gate is never a pass.

### 2. Check how far the eligible slots have progressed

**Do this:** Run `python -m json.tool evidence/v2/hc4/slots/slot-1/disposition.json`. Read `status`, `training_submitted`, `gates` and `source_evidence` in the [slot-1 receipt](slots/slot-1/disposition.json).

**You should see:** Slot 1 is `not_completed_timeboxed`, no training job exists, and the paired training gain and realistic final remain unmeasured. The [final manifest](timebox-outcomes.json) records all seven time-boxed outcomes and their distinct reasons.

**What just happened:** You distinguished complete preparation from live training and final evaluation.

**If it goes wrong:** Keep preparation, training and final evaluation as separate states. Do not infer an adapter or a final gain from a passing preparation check.

## Sources

- [Current training preparation and limitations](training-preparation-90a.json).
- [Final authorized slot-1 launch outcome](training-preflight-90c-final.json).
- [Slot-1 disposition](slots/slot-1/disposition.json).
- [Final seven-slot manifest](timebox-outcomes.json).
- [Final resource inventory](cleanup-final.json).
- [Original calibration scope, metrics and slot outcomes](calibration-summary.json).
- [Completed 90f prompt-search record](r1-90f/summary.json).
- Frozen plan and Q111 scope (internal build note omitted).
- [Slot 2](slots/slot-2/disposition.json), [slot 3](slots/slot-3/disposition.json), [slot 4](slots/slot-4/disposition.json) and [slot 6](slots/slot-6/disposition.json) evidence bindings.
