# T97 validation receipts

Release candidate (RC): `e18d6bc9e891d64aca7cbb7729e6777d8d838a9c`. Durable job **J2103** (BuildCoordinator, submitted through the O59 queue as `outputs/jobq/pending/T97-validate-rc-e18d.json`), command `pwsh -NoProfile -File outputs/t97/validate-rc.ps1 -Sha e18d6bc9e891d64aca7cbb7729e6777d8d838a9c`, ran 2026-12-18T18:11:18.482Z to 2026-12-18T20:43:05.432Z, exit **0**, failed steps: none. Raw logs and JUnit files: `outputs/t97/validate-20261218-131118/` (git-ignored).

This file is committed to the source repository only, after RC. The published RC carries the stub at this path (an internal build note (not published), Done when 1 and Order).

Earlier candidates: J2095 (`fbf09550`, failed: A1 clone round2 guard sources, A6 bundle members; fixed in `86fe90cc`), J2096 (`86fe90cc`, failed: A3 external, one 404 citation; fixed in `186d05c0`), J2097 (`186d05c0`, passed, but its two Track B notebook rows ran Track A, F1114; withdrawn), J2098 (`66e27618`, A1 clone transient WinError 5 rename lock, passed on rerun), J2099 (`a297bc9e`, passed), J2100 (`269a84fc`, passed), J2101 (`ad39bda0`, passed; its receipt commit `e96972c9` overstated A1 collection (F1127) and A6 coverage (F1124), superseded), J2102 (`34f1cf1f`, passed, but that candidate inherited J2101's receipts; superseded). Only J2103 on RC is the receipt of record.

Steps follow `an internal build note (not published)` section A. Every step ran from a clean clone of RC (`outputs/t97-clean-clone`) and, where the plan says so, again on the export stage (a sibling folder outside the source repository, never pushed).

| Step | Result |
|---|---|
| A0 clone setup | exit 0: clone HEAD = RC and clean; terms file present; scanner rejects all four aliased names and passes the control fixture; clone and stage venvs and kernels verified |
| A2 site build | `npm ci` exit 0, `npm run build` exit 0; built-site link check: 6930 internal links in 124 pages |
| A3 links | internal broken links 0; external on the clone: 947 URLs, 939 OK, 0 blocking, 8 listed for manual click-through (HTTP 403 bot blocks); external on the export: 947 URLs, 939 OK, 0 blocking |
| A4 export and confidentiality | publisher `-Build` (no `-Push`) exit 0: scanner self-test 107 cases, confidentiality scan passed on the export and on the built site (6873 internal links in 124 pages), round-2 scorecard rebuilt byte-identical. Sealed absence: 24 sealed files, 2400 rows checked over 15194 exported files (2497398 objects); path, row and input hits 0; planted-row self-tests detected |
| A6 evidence validators | `check_sealed_v3.py --tokenizer-python` exit 0; `check_evidence_packs.py --self-test` exit 0 on the clean clone (see A6 below) |
| A7 live smoke | offline self-test exit 0; one live call on the existing `gpt-6-astra` deployment: response `chatcmpl-EwY1USsvTGio9O27VPZxdOV0uGw90`, created 2026-12-18T19:35:16+00:00 after job start 2026-12-18T19:35:10.620756+00:00, 13 prompt and 4 completion tokens. Reachability check only, no deployment created. Receipt: `evidence/v2/t97/live-smoke.json`; spend row in `evidence/SPEND.md` |

A3 manual click-through list (HTTP 403 to automated clients; not broken):

- https://www.consumerfinance.gov/data-research/consumer-complaints/
- https://www.consumerfinance.gov/owning-a-home/prepare/create-a-loan-application-packet/
- https://www.consumerfinance.gov/rules-policy/regulations/1005/11/
- https://www.consumerfinance.gov/rules-policy/regulations/1005/2/
- https://www.consumerfinance.gov/rules-policy/regulations/1005/interp-11/
- https://www.consumerfinance.gov/rules-policy/regulations/1024/35/
- https://www.consumerfinance.gov/rules-policy/regulations/1026/13/
- https://www.iso20022.org/

## A6 evidence packs (clean clone)

`scripts/check_evidence_packs.py --self-test`, exit 0, pass:

- 47 manifests, 15,271 hash bindings; 1,666 verified (16 with row counts), including references resolved relative to the producer's own base folder and field (Lab 2 preview, Labs 3A and 3B, Lab 4 and its replay, prepared-manifest outputs).
- 444 frozen input hashes verified against `data/packs/<pack>` (0 unresolved); 400 bundle members verified; 1 gzip pair verified.
- 2 re-serialized Lab 2 preview baselines verified through the packaging receipt (`evidence/packaging/compression.json`, stored and content hashes of the originals under `evidence/packaging/originals`): `evidence/lab02/trackA/runs/oss120b.json`, `evidence/lab02/trackA/runs/tuned.json`.
- 14,847 files parsed, 0 parse failures; 0 unresolved delivered reports; 0 hash failures.
- Private members: 13,136 absent (not required in a clone), 19 present and verified.
- 2 code-drift entries: `labs/lab03_trackb/run.py` bound at `db4cab08` in the Lab 3C and 3D oracle manifests (a matching commit exists).
- Self-tests: a zeroed Lab 3A test-split digest fails; zeroed `rows_sha256`, wrong row counts and changed input bytes in the Lab 4 replay manifest fail; a changed decompressed original of either packaging-receipt baseline fails; a zeroed or 63-character frozen hash and an absent pack fail; a tracked invalid JSON file fails.

46 hash bindings (38 distinct entries; the Lab 3C and 3D top-level manifests bind each of their eight cache references twice) are left unresolved, by design: their files are intentionally absent from a clone, so the validator lists them and does not count them as failures.

- 32 bindings (24 distinct entries) to 8 local model-call caches that are git-ignored and never committed (Lab 3C and 3D composition sources):
  - `outputs/lab03c/base/complaint-complaint_uk/calls.jsonl`
  - `outputs/lab03c/base/complaint-complaint_us/calls.jsonl`
  - `outputs/lab03c/tuned/complaint-complaint_uk/calls.jsonl`
  - `outputs/lab03c/tuned/complaint-complaint_us/calls.jsonl`
  - `outputs/lab03d/base/fnol-peril/calls.jsonl`
  - `outputs/lab03d/base/submission-lob/calls.jsonl`
  - `outputs/lab03d/tuned/fnol-peril/calls.jsonl`
  - `outputs/lab03d/tuned/submission-lob/calls.jsonl`
- 14 bindings to prepared training-upload files that are produced locally and never committed (Lab 2 preview `train.rft.jsonl` and `val.rft.jsonl` in four preparation manifests, and Lab 4 `train.jsonl` and `validation.jsonl`):
  - evidence/lab02/preview/oss120b-pilot-v3/preparation/manifest.json [original_output_sha256] train.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/preparation/manifest.json [original_output_sha256] val.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/preparation/manifest.json [output_sha256] train.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/preparation/manifest.json [output_sha256] val.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/prepared-manifest.json [original_output_sha256] train.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/prepared-manifest.json [original_output_sha256] val.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/prepared-manifest.json [output_sha256] train.rft.jsonl
  - evidence/lab02/preview/oss120b-pilot-v3/prepared-manifest.json [output_sha256] val.rft.jsonl
  - evidence/lab02/preview/prepared-manifest.json [output_sha256] train.rft.jsonl
  - evidence/lab02/preview/prepared-manifest.json [output_sha256] val.rft.jsonl
  - evidence/lab02/preview/prepared-single-user-manifest.json [output_sha256] train.rft.jsonl
  - evidence/lab02/preview/prepared-single-user-manifest.json [output_sha256] val.rft.jsonl
  - evidence/lab04/manifest.json [prepared_sha256] train.jsonl
  - evidence/lab04/manifest.json [prepared_sha256] validation.jsonl

## A1 on the clone

| Folder | Interpreter | Collected (testcases) | Subtests | Skipped | Exit |
|---|---|---|---|---|---|
| `data/generators/tests` | clone .venv | 324 | 0 | 0 | 0 |
| `harness/tests` | clone .venv | 930 | 0 | 0 | 0 |
| `labs/hc4/tests` | clone .venv | 1365 | 5 | 2 | 0 |
| `labs/lab00/tests` | clone .venv | 189 | 0 | 0 | 0 |
| `labs/lab01/tests` | clone .venv | 251 | 0 | 0 | 0 |
| `labs/lab02/tests` | clone .venv | 186 | 0 | 0 | 0 |
| `labs/lab03_agents/tests` | clone .venv | 128 | 0 | 0 | 0 |
| `labs/lab03_common/tests` | clone .venv | 13 | 0 | 0 | 0 |
| `labs/lab03_trackb/tests` | clone .venv | 97 | 0 | 0 | 0 |
| `labs/lab03a_disputes/tests` | clone .venv | 12 | 0 | 0 | 0 |
| `labs/lab03b_settlement/tests` | clone .venv | 20 | 0 | 0 | 0 |
| `labs/lab03c_complaints/tests` | clone .venv | 40 | 0 | 0 | 0 |
| `labs/lab03d_claims/tests` | clone .venv | 49 | 10 | 0 | 0 |
| `labs/lab04/r2/tests` | clone .venv | 143 | 0 | 0 | 0 |
| `labs/lab04/tests` | clone .venv | 434 | 0 | 0 | 0 |
| `labs/lab05/tests` | clone .venv | 56 | 0 | 0 | 0 |
| `labs/lab06/tests` | clone .venv | 9 | 2 | 2 | 0 |
| `labs/mai01/tests` | clone .venv | 15 | 0 | 0 | 0 |
| `labs/mai02/tests` | clone .venv | 11 | 0 | 0 | 0 |
| `labs/mai03/tests` | clone .venv | 133 | 0 | 0 | 0 |
| `labs/mc01/tests` | clone .venv | 10 | 0 | 0 | 0 |
| `labs/mc03/tests` | clone .venv | 92 | 0 | 0 | 0 |
| `labs/preview/tests` | clone .venv | 62 | 0 | 0 | 0 |
| `labs/rle01/fsi_desk/tests` | programmed-x64 | 40 | 0 | 1 | 0 |
| `labs/rle01/tests` | programmed-x64 | 54 | 0 | 0 | 0 |
| `labs/round2/tests` | clone .venv | 945 | 0 | 0 | 0 |
| `labs/round3/tests` | clone .venv | 1361 | 0 | 0 | 0 |
| `scripts/tests` | clone .venv | 231 | 0 | 2 | 0 |

28 folders, all exit 0: 7,200 testcases collected (7,193 passed, 7 skipped, 0 failed), plus 17 subtests reported separately (they pass inside their parent testcases and are not part of the collection count). Counts are testcase elements in the 28 JUnit files, cross-checked against the runner's results.json.

## A1 on the stage

| Folder | Interpreter | Collected (testcases) | Subtests | Skipped | Exit |
|---|---|---|---|---|---|
| `data/generators/tests` | stage .venv | 324 | 0 | 0 | 0 |
| `harness/tests` | stage .venv | 930 | 0 | 0 | 0 |
| `labs/hc4/tests` | stage .venv | 1365 | 5 | 2 | 0 |
| `labs/lab00/tests` | stage .venv | 189 | 0 | 0 | 0 |
| `labs/lab01/tests` | stage .venv | 251 | 0 | 0 | 0 |
| `labs/lab02/tests` | stage .venv | 186 | 0 | 0 | 0 |
| `labs/lab03_agents/tests` | stage .venv | 128 | 0 | 0 | 0 |
| `labs/lab03_common/tests` | stage .venv | 13 | 0 | 0 | 0 |
| `labs/lab03_trackb/tests` | stage .venv | 97 | 0 | 0 | 0 |
| `labs/lab03a_disputes/tests` | stage .venv | 12 | 0 | 0 | 0 |
| `labs/lab03b_settlement/tests` | stage .venv | 20 | 0 | 0 | 0 |
| `labs/lab03c_complaints/tests` | stage .venv | 40 | 0 | 0 | 0 |
| `labs/lab03d_claims/tests` | stage .venv | 49 | 10 | 0 | 0 |
| `labs/lab04/r2/tests` | stage .venv | 143 | 0 | 0 | 0 |
| `labs/lab04/tests` | stage .venv | 434 | 0 | 0 | 0 |
| `labs/lab05/tests` | stage .venv | 56 | 0 | 0 | 0 |
| `labs/lab06/tests` | stage .venv | 9 | 2 | 2 | 0 |
| `labs/mai01/tests` | stage .venv | 15 | 0 | 0 | 0 |
| `labs/mai02/tests` | stage .venv | 11 | 0 | 0 | 0 |
| `labs/mai03/tests` | stage .venv | 133 | 0 | 0 | 0 |
| `labs/mc01/tests` | stage .venv | 10 | 0 | 0 | 0 |
| `labs/mc03/tests` | stage .venv | 92 | 0 | 0 | 0 |
| `labs/preview/tests` | stage .venv | 62 | 0 | 0 | 0 |
| `labs/rle01/fsi_desk/tests` | programmed-x64 | 40 | 0 | 1 | 0 |
| `labs/rle01/tests` | programmed-x64 | 54 | 0 | 0 | 0 |
| `labs/round2/tests` | stage .venv | 945 | 0 | 0 | 0 |
| `labs/round3/tests` | stage .venv | 1361 | 0 | 0 | 0 |
| `scripts/tests` | stage .venv | 231 | 0 | 2 | 0 |

28 folders, all exit 0: 7,200 testcases collected (7,193 passed, 7 skipped, 0 failed), plus 17 subtests reported separately (they pass inside their parent testcases and are not part of the collection count). Counts are testcase elements in the 28 JUnit files, cross-checked against the runner's results.json.

## A5 notebooks on the clone

19 notebooks, 21 executions: 21 pass, 0 live-only, 0 fail.

| Notebook | Track | Kernel | Result | Seconds |
|---|---|---|---|---|
| `labs/lab00/lab00_evaluate_first.ipynb` | - | t97-clone | pass | 9 |
| `labs/lab01/lab01_extraction.ipynb` | A | t97-clone | pass | 10.4 |
| `labs/lab01/lab01_extraction.ipynb` | B | t97-clone | pass | 10.1 |
| `labs/lab02/lab02_coding.ipynb` | A | t97-clone | pass | 17.4 |
| `labs/lab02/lab02_coding.ipynb` | B | t97-clone | pass | 15.9 |
| `labs/lab02/lab02_preview_rft.ipynb` | - | t97-clone | pass | 7.8 |
| `labs/lab03a_disputes/lab03a_dispute_intake.ipynb` | - | t97-clone | pass | 6.1 |
| `labs/lab03b_settlement/lab03b_settlement_intake.ipynb` | - | t97-clone | pass | 5 |
| `labs/lab03c_complaints/lab03c.ipynb` | - | t97-clone | pass | 6.2 |
| `labs/lab03d_claims/lab03d.ipynb` | - | t97-clone | pass | 5.9 |
| `labs/lab04/lab04_mai_code_repair.ipynb` | - | t97-clone | pass | 1.4 |
| `labs/lab05/lab05_serving_choices.ipynb` | - | t97-clone | pass | 1.6 |
| `labs/lab06/lab06_optional.ipynb` | - | t97-clone | pass | 1.8 |
| `labs/mai01/mai01_meet_the_mai_models.ipynb` | - | t97-clone | pass | 1.7 |
| `labs/mai02/mai02_rft_mai_code.ipynb` | - | t97-clone | pass | 8.2 |
| `labs/mai03/mai03_agent_hillclimb.ipynb` | - | t97-clone | pass | 1.7 |
| `labs/mc01/mc01_deploy_and_call.ipynb` | - | t97-clone | pass | 1.4 |
| `labs/mc02/mc02_lora_multi_lora.ipynb` | - | t97-clone | pass | 3 |
| `labs/mc03/mc03_operations_economics.ipynb` | - | t97-clone | pass | 4.1 |
| `labs/preview/day03_programmed_training.ipynb` | - | t97-clone | pass | 1.3 |
| `labs/rle01/rle01_fsi_desk.ipynb` | - | t97-programmed | pass | 146.5 |

## A5 notebooks on the export stage

19 notebooks, 21 executions: 21 pass, 0 live-only, 0 fail.

| Notebook | Track | Kernel | Result | Seconds |
|---|---|---|---|---|
| `labs/lab00/lab00_evaluate_first.ipynb` | - | t97-stage | pass | 9.2 |
| `labs/lab01/lab01_extraction.ipynb` | A | t97-stage | pass | 8.8 |
| `labs/lab01/lab01_extraction.ipynb` | B | t97-stage | pass | 9 |
| `labs/lab02/lab02_coding.ipynb` | A | t97-stage | pass | 15.6 |
| `labs/lab02/lab02_coding.ipynb` | B | t97-stage | pass | 13.5 |
| `labs/lab02/lab02_preview_rft.ipynb` | - | t97-stage | pass | 6.1 |
| `labs/lab03a_disputes/lab03a_dispute_intake.ipynb` | - | t97-stage | pass | 5.3 |
| `labs/lab03b_settlement/lab03b_settlement_intake.ipynb` | - | t97-stage | pass | 4.4 |
| `labs/lab03c_complaints/lab03c.ipynb` | - | t97-stage | pass | 4.7 |
| `labs/lab03d_claims/lab03d.ipynb` | - | t97-stage | pass | 5.2 |
| `labs/lab04/lab04_mai_code_repair.ipynb` | - | t97-stage | pass | 1.5 |
| `labs/lab05/lab05_serving_choices.ipynb` | - | t97-stage | pass | 1.2 |
| `labs/lab06/lab06_optional.ipynb` | - | t97-stage | pass | 1.3 |
| `labs/mai01/mai01_meet_the_mai_models.ipynb` | - | t97-stage | pass | 1.5 |
| `labs/mai02/mai02_rft_mai_code.ipynb` | - | t97-stage | pass | 10 |
| `labs/mai03/mai03_agent_hillclimb.ipynb` | - | t97-stage | pass | 1.7 |
| `labs/mc01/mc01_deploy_and_call.ipynb` | - | t97-stage | pass | 1.7 |
| `labs/mc02/mc02_lora_multi_lora.ipynb` | - | t97-stage | pass | 2.6 |
| `labs/mc03/mc03_operations_economics.ipynb` | - | t97-stage | pass | 4 |
| `labs/preview/day03_programmed_training.ipynb` | - | t97-stage | pass | 1.6 |
| `labs/rle01/rle01_fsi_desk.ipynb` | - | t97-stage-programmed | pass | 140.4 |

## Track B check (F1114)

The runner rewrites the setup cell's `TRACK = "A"` assignment in memory (exactly one match, or it fails) and asserts the effective pack and evidence folder before the notebook runs. In J2103 both trees wrote separate scorecard folders: `outputs/lab01/review-a-extract`, `review-b-extract`, `outputs/lab02/review-a-code` and `review-b-code` (clone 19:35:40Z-19:36:24Z, stage 20:39:12Z-20:39:51Z, both inside the job window).

Scope (plan section A): notebooks run in their committed offline mode against committed evidence, plus the A7 live call. Training and evaluation were not re-run live.
