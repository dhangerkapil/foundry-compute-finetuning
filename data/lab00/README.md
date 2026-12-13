# Lab 0: frozen Banking77 sample

This public benchmark contains banking queries labelled with one of 77 intents.
An intent is the reason for a query. The original release contains 10,003 training
and 3,080 test examples ([upstream description](https://github.com/PolyAI-LDN/task-specific-datasets/blob/57ec275d8078af65b7731c2a98be812d844a6d6b/README.md#banking)).
The workshop uses the published text and labels. No model generated or changed
the training examples or their answers.

## Attribution and licence

Banking77 is by Iñigo Casanueva, Tadas Temcinas, Daniela Gerz, Matthew Henderson
and Ivan Vulić, released by PolyAI with *Efficient Intent Detection with Dual
Sentence Encoders* ([paper, 2020](https://arxiv.org/abs/2003.04807)). The dataset is
licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
as stated in its [pinned upstream licence](https://github.com/PolyAI-LDN/task-specific-datasets/blob/57ec275d8078af65b7731c2a98be812d844a6d6b/LICENSE).
A copy is in [source/LICENSE](source/LICENSE).

Changes for this workshop: select smaller balanced splits, reject repeated inputs
and contact-like patterns, reorder records, and package them as chat JSONL and
evaluation JSONL. The text and published labels of selected records are unchanged.
The 77-label instruction prompt is original workshop text. This adaptation does
not imply endorsement by the authors or PolyAI.

## Files and frozen contract

| File | Purpose |
|---|---|
| `train.jsonl` | 1,001 SFT rows, exactly 13 per label; each has system, user and assistant messages |
| `validation.jsonl` | 200 SFT rows from the upstream training pool; 46 labels have 3 rows and 31 have 2 |
| `test.jsonl` | 300 evaluation rows from the upstream test pool; 69 labels have 4 rows and 8 have 3; keys are `id`, `input`, `gold`, `source_id` |
| `v2_probe.jsonl` | First 10 training rows for the V2 job-creation access probe; this is a training subset, not another evaluation split |
| `prompt.txt` | Fixed instruction and all 77 labels; identical bytes in every training system message and both model evaluations |
| `labels.json` | The 77 labels in sorted order |
| `split-membership.jsonl` | Original split and zero-based CSV record index, assigned split and one-based output row, input hash and gold label |
| `manifest.json` | Source URLs and SHA-256 hashes, generator version/hash, seed, split counts and artifact hashes |
| `validation.json` | Harness checks for schemas, duplicate prompts, likely credentials and split overlap |
| `source/` | Unchanged pinned upstream train/test CSV files, category list and licence for offline rebuilding |

The frozen test **file-byte SHA-256** is
`b773d6e31c06adf89105fb72012af8e9229c7c0adc71124730192100e67a0503`.
The prompt **file-byte SHA-256** is
`3dda1ad7f80f7ff67efb10a9d55794a7be3c2934a2b6da7ab1b687b8db5ce872`.
Rebuilding must preserve these values. Changing the sample or prompt creates a
new experiment and requires rerunning all compared models on it.

Evaluation files use the harness's canonical JSON hashes of parsed content,
rather than file bytes. Their `test_set_sha256` is
`d96cf5920ec4d873d8f1652f41738756dfd996a49c5b5da7c151c6bfa6fa9049`;
their `prompt_sha256` is
`00aeb7e514deaf9aea4d6200a79fbc72f05a4af8709a3cc836607b85b89b13b6`.
The latter hashes the JSON-encoded prompt string, including JSON quotation and
escaping. Matching canonical hashes establishes the same parsed test or prompt;
matching file-byte hashes establishes the same source files. These conventions
are deliberately different ([harness implementation](../../harness/fsi_ft/evaluate.py)).

## Rebuild and validate

Install the pinned workshop environment using [Module 0](../../setup/README.md),
then run from the repository root:

```powershell
.\.venv\Scripts\python.exe labs/lab00/prepare_data.py
```

This verifies the vendored source hashes before preparing and validating files.
No Azure connection is needed. If a source file is missing, `--download` fetches
only its pinned URL and requires the expected hash before saving it. A hash
mismatch stops the build. To compare a fresh rebuild without replacing frozen
files, pass `--output-dir outputs/lab00-rebuild`.

The source is pinned to commit
[`57ec275d8078af65b7731c2a98be812d844a6d6b`](https://github.com/PolyAI-LDN/task-specific-datasets/tree/57ec275d8078af65b7731c2a98be812d844a6d6b/banking_data).
The pinned source files were retrieved on 10 December 2026. Generator version 2
uses seed `20261210`. A SHA-256 rank of seed, split name and
source record ID selects rows within each label. Training is selected first,
then validation from unused upstream training rows, then test from the original
held-out pool. Inputs are case-folded, have Unicode punctuation removed, and have
repeated whitespace collapsed before deduplication. They cannot appear twice
across these three splits, even with differences in punctuation, case or spacing.
Each split is deterministically interleaved. Training has exactly 13 rows for
each of 77 labels. The validation allocation is `46 × 3 + 31 × 2 = 200`; the test
allocation is `69 × 4 + 8 × 3 = 300`. A seeded hash order of label names assigns
the extra row in each nearly balanced split, independently of the examples.

The code also excludes candidate rows that contain an email address, a URL or a
run of at least eight digits separated only by spaces or hyphens. Counts of
skipped candidates are recorded per split. This is a screening heuristic, not
a certification that the public corpus contains no personal information.
Credential scanning uses the [shared harness validator](../../harness/fsi_ft/data.py).

For this frozen build, selection skipped 0 training candidates, 32 validation
candidates and 1 test candidate because their normalized input had already been
selected. No candidate reached by this selection order matched the contact or
long-number exclusion. These are counts encountered while filling the quotas,
not counts of all duplicates or contact patterns in the full upstream corpus.

Cross-split checks extract the same raw user text from chat rows and evaluation
rows before hashing. The harness default input fingerprint uses different
shapes for these formats, so `prepare_data.py` explicitly supplies the common
input function. It checks both exact and normalized inputs. The membership map
separately proves that every selected source record is assigned once.

## Known limits

- The workshop sample is small and nearly class balanced. It is not an estimate
  of the mix of queries received by a bank.
- Some intents overlap in meaning. The published label is the scoring target;
  a plausible alternative still counts as an error.
- Exact and normalized text checks do not catch all paraphrases. The dataset
  authors' held-out split is preserved, but model pretraining exposure is unknown.
- This is a public benchmark, not a subject-matter-expert gold set for a customer
  PoC. Report `dataset_type=benchmark`; never label it workshop synthetic data.
- The V2 probe is only an access check. Its ten rows cannot support a quality claim.
- Keep the gold answer and source ID out of inference requests. The harness sends
  only `prompt.txt` and each row's `input` ([evaluation contract](../../harness/EVALUATION.md)).

## Sources

- [Pinned Banking77 release and authors](https://github.com/PolyAI-LDN/task-specific-datasets/blob/57ec275d8078af65b7731c2a98be812d844a6d6b/README.md#banking)
- [Pinned source files](https://github.com/PolyAI-LDN/task-specific-datasets/tree/57ec275d8078af65b7731c2a98be812d844a6d6b/banking_data)
- [Pinned licence](https://github.com/PolyAI-LDN/task-specific-datasets/blob/57ec275d8078af65b7731c2a98be812d844a6d6b/LICENSE)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Casanueva et al., 2020](https://arxiv.org/abs/2003.04807)
- Workshop evidence standard (internal build note omitted)
