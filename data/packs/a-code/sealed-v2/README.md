# Sealed realistic set v2: a-code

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
- Each document imitates a real operations artefact: merchant onboarding forms and emails, underwriting call notes, authorisation log lines, cardholder dispute emails, letters, chat and call notes, SWIFT MT548-style and ISO 20022 sese.024-style status messages, settlements desk chat and break tables, OCR-like scans.
- Gold labels follow the pack's schema and system prompt, including its tie-break and `UNKNOWN` rules.
- `difficulty` is the author's own tag for the main challenge in each item, using the pack's five kinds (clean, noisy, ambiguous, missing, adversarial).
- No real people, firms, card numbers or contact details: invented names, `example.com`, `example.org` and `example.net` email domains, 555-01xx phone numbers, masked cards, synthetic BIC and ISIN codes.

## Composition

| Dimension | Counts |
|---|---|
| Items | 100 |
| Subtask | mcc 50, dispute 25, settlement_break 25 |
| Difficulty | clean 35, noisy 20, adversarial 20, ambiguous 15, missing 10 |
| Renderer | email 30, form 16, call_note 14, letter 7, chat 7, ocr 6, auth_log 6, table 4, raw_line 4, swift 4, xml 2 |
| Locale | UK 51, US 49 |
| Items with at least one UNKNOWN gold | 10 |
| Distinct gold codes (excluding UNKNOWN) | dispute 23, settlement_break 22, mcc 45 |

## Checks

`python -m fsi_data.sealed --check-only` (from `data/generators`) runs the existing validator's per-item checks on this set: record format, JSON output, schema (built-in checker and jsonschema Draft 2020-12), system prompt matches `data/prompts`, the pack's `check_item` plausibility rules, linked codes exist in their taxonomy, synthetic-identity rules, no duplicate inputs, no input identical to any train, validation, test or realistic input, every gold code is in the taxonomy and has at least one train example. Result at the freeze: PASS.

## Known limits

- One AI author per pack, so the set reflects that author's idea of real documents. It is independent of the generators, not of AI writing style.
- 100 items per pack. That is five times the 20-item realistic set, but a paired 95% interval on 100 items is still several percentage points wide (how wide depends on how many items the two models disagree on), so a small real gain may still read as "no significant difference".
- Not a sample from real customer data. The mix of layouts and difficulties is chosen, not observed.
- The pack's `check_item` rules shaped some documents: UK merchant and dispute documents must show GBP, and each document uses one date style. Email Date headers therefore use slash or long dates rather than the RFC 5322 style. Most settlement documents show a cash amount, but not all: items 0054, 0078 and 0083 have none.
- Gold the author flagged as debatable (for the reviewer's spot check): a refused damaged delivery (item 0000) coded as DSP-GS-05, damaged or defective on arrival, rather than a credit not processed; a counterparty short because its own receipt failed; an old ISIN after a merger coded as a corporate action break; a bill payment the bank sent late; attended-only fuel pumps; a sports shop that also sells bike helmets.

## Gold-label fix log

No gold label changed. Round-1 review (independent reviewer, all 100 items) found every primary label defensible. The README wording above was corrected on 11 December 2026 (finding F370); the items were not edited.
