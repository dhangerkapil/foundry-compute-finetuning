# Data for Labs 1 to 3

Synthetic documents and labels for the extraction lab (Lab 1), the coding lab (Lab 2) and the four workflow labs (3A to 3D). Code generates every label (the assistant turn), in every split. The round-1 splits and every frozen test set use only code-rendered text. In the round-2 train and validation splits only, part of the input text (the user turn) is a gpt-oss-120b rewrite of the code-rendered document, kept only when it passes the checks in "Round-2 training data" below. No other model's output is used anywhere in the data.

## Layout

| Path | What |
|---|---|
| `generators/fsi_data/` | Seeded generators (Python standard library only; the validator also uses `jsonschema`, pinned in `setup/requirements.txt`). `common.py` holds the shared helpers, `packs/` one module per pack, `realistic/` the hand-written stand-ins. |
| `generators/CONTRACT.md` | The interface every pack module follows. |
| `taxonomies/` | Label lists: IRS merchant category codes, the CFPB product and issue taxonomy, an FCA PS25/19 slice, and original lists for disputes, settlement breaks, perils and lines of business. `SOURCES.md` records where each came from. |
| `schemas/` | JSON Schema of the expected output for each pack and subtask. |
| `prompts/` | The exact system prompt for each pack and subtask. Base and tuned runs use the same file. `*.subset-<size>.system.txt` are the Lab 2 sweep prompts. |
| `packs/<pack>/` | `train`, `val`, `test` (frozen) and `realistic` splits, their metadata, label subsets, `manifest.json` and a provenance `README.md`. |
| `packs/<pack>/round2/` | Round-2 `train` (2,400) and `val` (200) splits from generator 0.6.0 (T77), their metadata, the paraphrase cache and `manifest.json`. Round-2 training started on this build (build A). See "Round-2 training data" below. |
| `packs/<pack>/round2-c/` | The same round-2 items with about half of the prose items paraphrased (build C, lead decision Q35), their metadata, the extra paraphrase cache and `manifest.json`. |
| `packs/VALIDATION.md` | The latest validation report. |
| `packs/VALIDATION-ROUND2.md` | The validation report for the round-2 splits (build A). |
| `packs/VALIDATION-ROUND2-C.md` | The validation report for build C. |
| `REVIEW.md` | Realism review of 10 random items per pack. |

## Packs

| Pack | Lab | Subtasks | Workflow labs |
|---|---|---|---|
| `a-extract` | 1, Track A | dispute documents, settlement exceptions, card descriptors | 3A, 3B |
| `a-code` | 2, Track A | merchant category (IRS MCC), dispute category, settlement break reason | 3A, 3B |
| `b-extract` | 1, Track B | complaints with evidence quotes, first notices of loss, commercial submissions, KYC and loan packets | 3C, 3D |
| `b-code` | 2, Track B | CFPB product and issue, FCA PS25/19 slice, peril or cause of loss, line of business | 3C, 3D |

Each pack has train 900 to 1,000, validation 100, a frozen test set of 300 and 20 realistic stand-ins. The stand-ins are marked `not_human_gold`.

**Lab 2 sweep.** Code packs ship nested label subsets in `packs/<pack>/label_subsets/`. Track A sweeps the IRS MCC list (282 labels) at 10, 50, 150 and 282. Track B sweeps the CFPB list at 10, 50 and 121: the CFPB taxonomy has only 126 product and issue pairs with at least 50 complaints since 2024, and 121 after five equivalent aliases were merged (see `taxonomies/SOURCES.md`), so a 150-label point does not exist there. In every code pack the train split has at least one example of every label, so no sweep or frozen test item asks for a label the tuned model never saw. Smaller sweeps cover the other subtasks.

Every synthetic split mixes five kinds of item: clean (40%), noisy (25%), ambiguous (15%), missing fields that must become `UNKNOWN` (10%) and adversarial distractors (10%). Renderers include email, letter, call note, table, key-value form, SWIFT-style block and OCR-like noise.

## Format

Each line of `train.jsonl`, `val.jsonl`, `test.jsonl` and `realistic.jsonl` is one chat example in the SFT chat format ([Microsoft Learn: fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)):

```json
{"messages": [{"role": "system", "content": "<data/prompts/...>"}, {"role": "user", "content": "<document>"}, {"role": "assistant", "content": "<gold JSON>"}]}
```

The matching `<split>.meta.jsonl` has the same line order and holds `id`, `subtask`, `difficulty`, `renderer`, the gold `target`, and workflow metadata. For the workflow labs, `meta.workflow` names the lab, and `meta.linked_codes` gives the code for the same document (for example the dispute category of a dispute narrative), so Lab 3 can score the extract and code steps on one frozen test item.

## Build and check

```bash
cd data/generators
python -m fsi_data.build                    # writes packs, prompts, schemas, manifests, READMEs
python -m fsi_data.validate --determinism   # format, schema (also jsonschema 2020-12), sizes, duplicates, leakage, identities,
                                            # linked codes, train label coverage, per-item plausibility, same hashes on rebuild
python -m fsi_data.review_sample --round 5  # writes the review sample used in data/REVIEW.md (round 3 or later is a fresh draw)
```

The default seed is `20261210`. The same seed always gives the same SHA-256 hashes (see each pack's `manifest.json`). This was also checked by rebuilding in a fresh process with a different `PYTHONHASHSEED`.

The split files also pass the W1 harness checks (`fsi_ft.data.validate_jsonl` and `validate_split_isolation`), run against the harness as it stood on 10 December 2026 while W1 was still in progress.

Offline unit tests: `python -m unittest discover -s tests` (from `data/generators`).

## Frozen test sets

The packs are frozen at generator `0.4.1`, seed `20261210` (freeze commit `36f2a24`). The split files have been byte-identical since commit `7a31b48`, and generator 0.4.1 rebuilds them unchanged. Downstream labs pin these SHA-256 hashes and check them before scoring:

| Pack | `test.jsonl` | `test.meta.jsonl` | `realistic.jsonl` |
|---|---|---|---|
| `a-extract` | `27b68adcba38114829a09881c13da976d335e015bae56231c6d3c00566764469` | `d86c3b7157a002cfea5f5e7eaf558adc60e9000e5245146c160fcfe7c7e7b951` | `f5af6859a89788ca3e8bc2f7cf8cf882f49d19e709f1099be1ec3e68a3ef2219` |
| `a-code` | `86c454e7cf81372b4a1505a4b06ff1bf4fbed5cfe6cf05f9e5b9cb1c3040a9b5` | `ecb2d0126fee53d05cea4807f3a8f9ae82c9e08e88220f479c7ab5412cfe9d44` | `1b80c0f7f0ecfa838a36df13388ba0b494d0d65c711b38ab2d4603f511b7d6c3` |
| `b-extract` | `ca6519e20d4adc40273ffcf8f546c8b5a12b40069d2fb8290eb08ac0bead5d6f` | `715e9e76e62f25f2bd917d70e59cff3b930b186a71ee1395f71eac2633fcc012` | `40555a9279ccb14be6a653146ae24b09045cd4b1d24b3148a4c5163ee814bf5b` |
| `b-code` | `4445a25c5697f8fd3309c05c510c869e78ae931cf682bb62aeb48d8f8bb85603` | `24565272cd342378bf32e2f1cc48d6f64d79a3cc67212499da4518924d0575e3` | `d72e2bb22329d2a53136b29541103e4f24e89663ddc3b2cfe8c356172c81f168` |

Every other file (train, validation, the Lab 2 sweep sets, prompts and schemas) is hashed in the pack's `manifest.json`. A later generator version may change train and validation, for example a paraphrase pass, but it must leave these test files and their hashes unchanged.

## Sealed realistic sets v2 (round 2)

Each pack also has `packs/<pack>/sealed-v2/`: 100 realistic items written by an agent from scratch, blind to the generators, for the round-2 reality check (task T76). They are sealed: only the set's author, an independent reviewer and the evaluation code read them, and nobody tunes or selects anything on them. Their SHA-256 hashes are in `packs/SEALED-V2.sha256`. Check them with `python -m fsi_data.sealed --check-only` (from `data/generators`). Each folder's README explains how the items were written and their limits. They are agent-written, not human gold.

## Sealed realistic sets v3 (round 3)

Each pack also has `packs/<pack>/sealed-v3/`: 100 multi-document packets in the round-3 format of the round-3 build specification (not published) (internal build note omitted), written by the set's author blind to generator 1.0 (task T81). Blind is not the same as first. Timing, stated plainly: the author scripts were started on 11 December 2026, but generator 1.0 and its training data were committed first (commit 5d37607, 12 December 01:53 local). The sealed items were first committed at 9c111a5 (15:56 local) and frozen at commit 4704025 (12 December 16:15 local) and reissued as version 3.1 before any model was scored on them, after the reviewer found gold and realism defects; that reissue is also later than generator 1.0. The author never opened the generator code or its outputs. Each folder's README records the version history and the v3.0 hashes stay in git history. The round-3 output schemas and system prompts they use are public contracts in `schemas/round3/` and `prompts/round3/`; generator 1.0 must emit the same schemas. The packet folders are sealed: only the set's author, an independent reviewer and the evaluation code read them. The training-data author must not open them. Their SHA-256 hashes are in `packs/SEALED-V3.sha256`; the evaluation code should check them before scoring. Aggregate composition is in `evidence/complexity/stats.md` (split `sealed_v3`). They are agent-written, not human gold.

## Round-2 training data (generator 0.6.0, task T77)

Round 1 tuned models gained 14 to 46 points on the synthetic test sets but showed no significant gain on the 20-item realistic sets. That pattern suggests they learned the generator's templates. Round 2 adds new train and validation splits in `packs/<pack>/round2/`, built by `generators/fsi_data/round2.py`. It does not change any round-1 file, so the frozen test hashes above still hold.

| What | Round 1 (0.4.1) | Round 2 (0.6.0) |
|---|---|---|
| Train items per pack | 900 to 1,000 | 2,400 |
| Validation items per pack | 100 | 200 (fresh) |
| Difficulty mix: clean, noisy, ambiguous, missing (UNKNOWN), adversarial | 40, 25, 15, 10, 10 | 30, 25, 15, 15, 15 |
| Layout variety | pack renderers | pack renderers plus a style layer (below) |
| Paraphrased by gpt-oss-120b | none | Build A: 1,704 of 9,600 train items (17.8%; 32.4% of prose items) and 129 of 800 validation items (16.1%). Build C: 2,485 train items (25.9%; 47.2% of prose items) and 177 validation items (22.1%; 42.0% of prose items) |

**Style layer.** It changes layout, never a gold value: case-system and ticket wrappers matched to the queue, forwarded mail with a covering note, footers that fit the sender (a phone signature for a consumer, a disclaimer for a firm), an external-sender banner above the body, letter stamps and page footers, call-note wrap-up lines, chat headers, other key separators and upper-case keys on forms and call notes only, other bullet styles, lines re-wrapped at 60 to 80 characters (never header lines), light OCR noise on scanned paper only (letters, forms and OCR renderers), and stray whitespace. On a single-message email it may quote an earlier, unrelated thread from a team that fits the sender, under a real Gmail, Outlook or Apple Mail reply header dated the year before, with no number in it. OCR noise never touches a gold value, and in the code packs never touches a label name, cue phrase or name stem. Each item has its own seeded style stream, so a style change never shifts the base items. A short email cut by `[page N]` markers is drawn again. If a styled item breaks a pack's `check_item` rule, the build keeps the unstyled item, and draws again if that also fails.

**No layout shortcut to the answer.** Every style op is drawn at the same rate for every difficulty and gold label. `validate` checks this: for each op, and for the paraphrase, the count in each difficulty and in UNKNOWN versus known gold must sit within 4 binomial standard deviations of the op's overall rate (largest observed on the committed build: 2.9). Noisy items are exempt from the OCR op only, because they carry the pack's own scan noise. Round 0.5.0 failed this: its quoted reply went only on ambiguous, missing and adversarial emails.

**Paraphrases.** Items from prose renderers (email, letter, call note, chat) were sent once to gpt-oss-120b (O1 rule 6) on the existing `fsi-lab00-oss120b-b77a` deployment by `generators/paraphrase_round2.py`: 2,891 train and 232 validation items. The extraction packs send more items (a-extract sends every prose item), because more of their outputs fail the checks. Before any call the script checks in Azure Resource Manager that the inference endpoint belongs to the account it reads, and that the deployment there serves gpt-oss-120b, and stops otherwise. Each response must name that deployment. These facts are written to the cache row with `provenance: verified` and `endpoint_bound`, and the build admits no other row. The rows from jobs J628 to J633 were made before the endpoint check existed; it was run once afterwards on the same `.env`, unchanged since 10 December 2026, and passed, so those rows say `endpoint_bound: checked-after-calls`. Older rows without that record (generator 0.5.0) are never used. Raw outputs are committed in `packs/<pack>/round2/paraphrase-cache.jsonl`. The build uses a paraphrase only when it keeps every gold value and every number, reference and email address verbatim, adds no number, stays within a length band, passes the pack's `check_item` and the identity rules, and repeats no other input. Otherwise the item keeps its code-rendered text. Gold labels always come from code. Acceptance differs by gold class, so the build returns a seeded share of accepted paraphrases to their code-rendered text until UNKNOWN and known items are paraphrased at the same rate (a-extract returned 129, b-extract 34, b-code 8 and a-code 2). Accepted share of train items by pack: a-code 19.3%, b-code 19.0%, b-extract 19.4% and a-extract 13.3%. Most a-extract rejections are `check_item` rules. Each pack's `round2/manifest.json` gives the picked, cached, accepted, balanced-out and rejected counts with reasons.

**Build C (lead decision Q35).** `packs/<pack>/round2-c/` holds the same base items, style layer and gold labels as build A, with about half of the prose items paraphrased, in train and validation only. It picks more prose items by the same seeded rolls (so every build A pick is included) and sends a second attempt when the first output fails a check. Jobs J638 and J639 added 1,949 outputs to `round2-c/paraphrase-cache.jsonl` under the same endpoint and model checks (USD 0.42 in `evidence/SPEND.md`). Share of prose train items paraphrased: a-code 51.8%, b-code 49.3%, b-extract 44.3% and a-extract 43.8%; a-extract stays lower because its `check_item` rules reject most failed outputs even on a second attempt. Item ids start `<pack>-r2c`. Round-2 training started on build A; build C is a separately hashed alternative for the round-2 recipe task to choose on validation data. The two builds share their base items, so never combine them in one training set.

**Isolation.** Round-2 items never repeat a round-1 input (train, validation, frozen test, realistic or sweep sets), and never match a frozen test item even with digits and punctuation removed. The sealed-v2 folders are never read. The 20-item realistic stand-ins were used only as a qualitative style reference; no model was scored in T77.

**Determinism.** The same seed and the committed paraphrase caches give the same files and SHA-256 hashes (`round2/manifest.json` and `round2-c/manifest.json`). Building C never changes build A.

**Realism review.** Fresh blind draws of 40 round-2 items are in `REVIEW.md`, with a cause for each unrealistic item. The task's first target was at most 4 unrealistic items of 40. It was not met, and on Q35 the lead revised it to **at most 4 of 40 unrealistic items caused by round-2 code or the style layer**, with template-origin items counted separately as a known limitation (below). Gold labels were wrong in 0 of 160 reviewed round-2 items.

| Round | Build | Unrealistic of 40 | With a round-2 (style-layer) cause | Template cause only |
|---|---|---|---|---|
| 7 | 0.5.0 | 9 | 3 | 6 |
| 8 | interim 0.6.0, stricter reviewers | 21 | 5 | 16 |
| 9 | 0.6.0, build A | 13 | 2 | 11 |
| 10 | 0.6.0, build C | 9 | 4 | 5 |

Every round-2 cause in rounds 9 and 10 sat beside a template cause except one in round 9, which was fixed before the build A commit. Round 10 meets the revised criterion at its limit (4). Its four style-layer causes (a case wrapper's queue or priority that does not fit, a wrapper around a form, a quoted thread from another mailbox) are not fixed, because the style layer is shared with build A and round-2 training already uses it. No unrealistic item in any round was caused by a paraphrase. Template-only items fell from 11 in round 9 to 5 in round 10. With reviewer counts ranging from 9 to 21 and only 6 paraphrased items in the round 10 draw, this does not show that the larger paraphrase share cut the template-origin count.

```bash
cd data/generators
python -m fsi_data.round2 build                      # writes packs/<pack>/round2/ (build A)
python -m fsi_data.round2 validate --determinism     # writes packs/VALIDATION-ROUND2.md
python -m fsi_data.round2 build --variant c          # writes packs/<pack>/round2-c/ (build C)
python -m fsi_data.round2 validate --variant c --determinism   # writes packs/VALIDATION-ROUND2-C.md
python -m fsi_data.review_sample --round2-data --variant c --round 10   # review sample for data/REVIEW.md
```

## Known limitation: templated synthetic text

Inputs are rendered from templates, so many read as templated or stilted. On the last three fresh 40-item AI reviews in `REVIEW.md` (rounds 3b, 5 and 6), 12, 9 and 12 of 40 items were judged unrealistic. Reviewers differed in strictness: b-code was 1 of 10 in round 5 and 6 of 10 in round 6. Gold labels were wrong in 0 of 160 reviewed items.

Three generator passes fixed every pattern the reviews named, but did not bring the rate down to the target of at most 4 of 40. The lead accepted this as a known limitation and froze the packs so that downstream labs can pin the test hashes. The gpt-oss-120b paraphrase of train and validation that followed is the round-2 data (T77) above; it never touches the frozen test sets.

**Round 2 shares this limitation.** The round-2 builds keep the same pack templates under the style layer and the paraphrase, because those templates also made the frozen test sets. In rounds 9 and 10, 12 and 9 of 40 round-2 items were judged unrealistic with a template cause: adversarial decoy frames such as "we do not offer X. What we do: Y", typos on fixed form labels and inside dates, voice that does not fit the channel, and overlong card descriptors. Rewriting the templates for round 2 only (option B) was not chosen: it would take hours, make round-2 training text differ in style from the frozen test sets, and still depend on reviewer strictness. The realistic and sealed-v2 sets, not these reviews, measure whether round 2 carries over to real documents.

**Synthetic scores therefore overstate real-world accuracy.** Show the `realistic` split result beside every synthetic score, as PLAN section 7 requires. Each pack README gives its own rates.

## Rules the data follows

- Labels come from code. A paraphrase pass may use only gpt-oss-120b and is logged in `evidence/SPEND.md`. Versions 0.1.0 to 0.4.1 have no paraphrase pass. Versions 0.5.0 and 0.6.0 paraphrase part of the round-2 train and validation splits only (builds A and C), and keep a paraphrase only when it passes the checks described in "Round-2 training data".
- No real personal data. Names and addresses are invented and read as invented. Phones use 555-01xx. Emails use the reserved `example.com`, `example.org` and `example.net` domains ([RFC 2606](https://www.rfc-editor.org/rfc/rfc2606)). Cards are masked or tokens, never a full number.
- No card network rulebook text, no ACORD forms, no CFPB complaint narratives.
- **Synthetic data overstates accuracy.** Always report the `realistic` split beside synthetic scores.

## Sources

- [Microsoft Learn: customize a model with fine-tuning](https://learn.microsoft.com/azure/foundry/openai/how-to/fine-tuning)
- [RFC 2606, reserved top-level and example domains](https://www.rfc-editor.org/rfc/rfc2606)
- Taxonomy sources: `taxonomies/SOURCES.md`
