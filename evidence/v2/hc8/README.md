# fsi-hillclimb: clean-clone dry run of UC2 Track B

**These scores are SIMULATED.** They exercise the contract, policy, ledger and
gates. They are not model results and are not evidence about any model.

## What was run

A fresh `git clone` of this repository at commit
`e9c12ee9a7701e10ebe0ba9964d12abe986e993d` (no tracked changes), then from the
clone's root:

```powershell
python harness\skills\fsi-hillclimb\scripts\climb.py dry-run --use-case uc2-b --output outputs\hillclimb\uc2-b-dry-run --yes
```

`--yes` approved each offline step; nothing in the dry run is billable, and the
script rejects `--execute` and `--approve-billable`. No Azure call was made. The run took 28 seconds.

A later clean clone at commit `193dcf1af41e03bd0a4fa5aa6bb9cbfd14c44789` (after the
training-input binding fix), same command, exited 0 in 26 seconds with the same step
statuses as the table below. Its output files were not copied here; the files in this
folder are from the `e9c12ee` run.

## Result (exit code 0)

| Step | Status | Detail |
|---|---|---|
| S0 preflight | passed | Harness resolved inside the clone; 0 tracked changes |
| S1 contract | passed | All five splits of `data/packs/b-code/hillclimb/contract.json` verified (contract SHA-256 `ad03b690...c2f4b2`); the schema limitation is recorded, so a live UC2-B climb is BLOCKED until an outcome mapping is declared |
| S2 policy | passed | Bundled policy with placeholder SLA limits frozen (SHA-256 `cd24b380...8074`); slices complaint_uk, complaint_us, lob, peril |
| R0 baseline | recorded | G1 pass, simulated mean 0.563 on 300 development cases |
| R1 configuration | recorded | Prompt-only candidate, G1 to G5 pass, decision promote (simulated) |
| R2 SFT adapter | stopped at G7 (expected) | `climb.py train` without the flags; `run_training` refused with `Billable execution requires --execute --approve-billable` |
| R3, FINAL | planned, not run | PENDING HC-2: no Managed Compute deploy or same-serving scorer in the harness |
| R4 | planned, not run | PENDING HC-6: `fsi_ft rft submit` has no tools option |
| R5 | planned, not run | PENDING: the engine has no non-inferiority rule |
| views | labelled SIMULATED | Banner prepended to `gates.md` and `ledger.md`; red band added to both PNGs |

## Files

- [dry-run-summary.json](dry-run-summary.json): the script's summary (clone path replaced by `<clean-clone>`).
- [ledger.md](ledger.md) and [gates.md](gates.md): the ledger views the harness wrote, with
  [hillclimb.png](hillclimb.png) and [pareto.png](pareto.png). The harness wrote these
  one folder deeper in the clone, so the one relative link to the harness module in
  `gates.md` was re-pointed to this folder's depth when they were copied here. Nothing
  else in them was changed. The SIMULATED banners and image bands were written by
  `climb.py` itself (`stamp_simulated`).

## Limits

- Live scoring was not exercised. The Managed Compute same-serving scorer is not
  yet in the harness, so the model lane's live path is UNVERIFIED.
- R3 to FINAL were not run; the dry run only proves the guard stops at the first
  billable rung. A guarded training submission through `climb.py train` is covered
  by `harness/tests/test_fsi_hillclimb_skill.py` with a fake runner, not a real job.
- The UC2-B live climb is BLOCKED by the recorded schema limitation until the scorer
  declares a versioned outcome mapping.
