# b-extract: prospective packet development split

Status: **draft amendment for F740**. Lead authorization is required before this
contract replaces the HC-3 development mapping in a gate. This preparation does
not score a model or change an existing gate result.

## Learn

The [HC-3 contract](../hillclimb/contract.json) mapped development to legacy
single-document examples while optimizer, training, validation and final data
used round-3 packets. This prospective amendment supplies 300 new development
packets using the same schemas and family proportions as round-3 training. It is
prepared before HC-4 model results are used to select any package, following the
[five-split contract](../../../../docs/HILLCLIMB_API.md#data-and-measurement-contract).

Labels are computed by the existing seeded generators. No model supplies labels
or paraphrases. These are synthetic examples, not human gold. No existing label,
dataset, contract, prompt or schema is changed. Sealed input identities are read
only by isolation code; sealed content does not determine new examples.

The seed is `20261214`. Each RNG stream uses
`hc4|development|pack|subtask|index|attempt`. Only an exact normalized input
collision causes a retry. The check excludes every original split, including
the legacy development file, and also excludes duplicates within this new set.
Lexical disjointness does not prove semantic independence or eliminate shared
generator structure. A realistic sealed comparison remains required.

| Family | Development rows |
|---|---|
| complaint | 75 |
| fnol | 75 |
| kyc_loan | 75 |
| submission | 75 |

The new [contract](contract.json) keeps the original optimizer, train, validation
and sealed-final paths, seeds and hashes. It also keeps all original provenance
source bindings and adds the preparation script and development metadata. The
original contract identity is `c12f333e233ffa9628b2dca889246edb2b01c57b2d66fd001b1aa49a2e45be96`.

## Do

1. **Do this.** From the repository root, run
   `python labs/hc4/prepare_data.py --pack b-extract --check`.
   [The preparation function](../../../../labs/hc4/prepare_data.py) generates in
   memory and runs the existing generator validators.
   **You should see.** A draft summary with 300 rows, zero validation problems
   and the expected family counts. **What just happened.** Data was regenerated
   without writing files or calling a model. **If it goes wrong.** Investigate
   the validation error; do not change gold labels to obtain a passing score.
2. **Do this.** Run `python labs/hc4/prepare_data.py --pack b-extract` to create the
   draft files. **You should see.** `development.jsonl`,
   `development.meta.jsonl`, `contract.json` and this README.
   **What just happened.** The writer created new artifacts and verified the
   five splits. Identical files are reusable; different existing bytes are
   refused. **If it goes wrong.** Preserve existing files and inspect the mismatch.
3. **Do this.** After the lead accepts the prospective amendment, verify with
   `python -m fsi_ft.splits --verify data/packs/b-extract/hc4/contract.json --root .`.
   **You should see.** Five verified splits. **What just happened.** Hashes,
   normalized membership and bound sources were rechecked. **If it goes wrong.**
   Stop gate admission and resolve the changed input or source.

## Sources

- Workshop data contract (internal build note omitted).
- [HC-3 original contract](../hillclimb/contract.json).
- [Round-3 generator](../../../generators/fsi_data/round3/build.py).
- [HC-4 preparation](../../../../labs/hc4/prepare_data.py).
