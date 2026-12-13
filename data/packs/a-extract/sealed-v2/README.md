# Sealed realistic set v2: a-extract

**Sealed.** Only the set's author, an independent reviewer and the evaluation code may read the items in this folder. The round-2 training-data author must not open them. Do not use them to choose data, prompts, epochs or learning rates. After the freeze, items change only to fix a gold-label error that the reviewer confirms, and every such fix is logged in this README with the item id, the before and after values, and the commit.

**Agent-written, not human gold.** An AI agent wrote every document and every label. No subject-matter expert has checked them. Treat scores on this set as a realism check, not as a measured real-world accuracy.

## Files

| File | What |
|---|---|
| `src.jsonl` | The hand-written items: `subtask`, `renderer`, `difficulty`, `input`, `target`, `meta`. |
| `sealed.jsonl` | The same 100 items in the pack's chat format (`messages`: system, user, assistant), with the exact system prompt from `data/prompts/`. |
| `sealed.meta.jsonl` | One line per item, same order: `id`, `subtask`, `difficulty`, `renderer`, gold `target`, and `meta` (workflow, locale, linked codes, `not_human_gold`). |

SHA-256 hashes of the three item files are in `data/packs/SEALED-V2.sha256`. The evaluation code should check them before scoring.

## How the items were written

- Written from scratch for task T76 on 11 December 2026, blind to the generators. The authors read only the output schemas (`data/schemas/`), the system prompts (`data/prompts/`), the taxonomies (`data/taxonomies/`), `data/generators/CONTRACT.md`, `data/README.md` and the realism review `data/REVIEW.md`. They did not open the generator code, its templates, the 20-item realistic sets or any train, validation or test split.
- Each document imitates a real operations artefact: cardholder dispute emails, letters, chat and call notes; SWIFT MT548-style and ISO 20022 sese.024-style settlement status messages, desk emails and break tables; card statement lines, authorisation and acquirer log lines and forms for descriptors; OCR-like scans.
- Gold labels follow the pack's schema and system prompt, including its tie-break and `UNKNOWN` rules.
- `difficulty` is the author's own tag for the main challenge in each item, using the pack's five kinds (clean, noisy, ambiguous, missing, adversarial).
- No real people, firms, card numbers or contact details: invented names, `example.com`, `example.org` and `example.net` email domains, 555-01xx phone numbers, masked cards, synthetic BIC and ISIN codes.

## Composition

| Dimension | Counts |
|---|---|
| Items | 100 |
| Subtask | dispute 34, settlement 33, descriptor 33 |
| Difficulty | clean 35, noisy 20, ambiguous 15, missing 15, adversarial 15 |
| Renderer | email 21, raw_line 15, swift 13, table 9, ocr 8, xml 7, auth_log 7, call_note 7, chat 6, letter 5, form 2 |
| Locale | US 50, UK 50 |
| Items with at least one UNKNOWN gold | 68 |

## Checks

`python -m fsi_data.sealed --check-only` (from `data/generators`) runs the existing validator's per-item checks on this set: record format, JSON output, schema (built-in checker and jsonschema Draft 2020-12), system prompt matches `data/prompts`, the pack's `check_item` plausibility rules, linked codes exist in their taxonomy, synthetic-identity rules, no duplicate inputs, no input identical to any train, validation, test or realistic input. Result at the freeze: PASS.

## Known limits

- One AI author per pack, so the set reflects that author's idea of real documents. It is independent of the generators, not of AI writing style.
- 100 items per pack. That is five times the 20-item realistic set, but a paired 95% interval on 100 items is still several percentage points wide (how wide depends on how many items the two models disagree on), so a small real gain may still read as "no significant difference".
- Not a sample from real customer data. The mix of layouts and difficulties is chosen, not observed.
- Settlement items use only SWIFT-style, ISO 20022-style XML, email and OCR layouts; there is no chat, form or table settlement item. EUR settlement items are tagged locale UK.
- The pack's `check_item` rules shaped some items: ATM wording is read as an in-store channel, so there is no ATM-slip descriptor, and dispute narratives use only categories whose wording the check recognises (some dispute codes, for example AC-03 and FR-02, are not covered).
- Gold the author flagged as debatable (for the reviewer's spot check): a settlement reason that depends on the latest message winning; a descriptor with country UNKNOWN despite a .co.uk website; a descriptor with channel UNKNOWN when only a state is given; a dispute where the shop agreed to a GBP 225.00 refund on return, labelled accepted with refund 225.00.

## Gold-label fix log

Corrections confirmed by an independent reviewer in round-1 review, applied 11 December 2026.

| Item | Field | Before | After | Reason (finding) |
|---|---|---|---|---|
| a-extract-sealed2-0028 | meta.linked_codes.break_reason | SBR-OPS-05 | UNKNOWN | The latest message says the amendment has matched and is due to settle. No unresolved break reason remains, and the coding prompt excludes resolved reasons. The extraction target (status matched, reason_text UNKNOWN) was already correct and is unchanged (F368). |
