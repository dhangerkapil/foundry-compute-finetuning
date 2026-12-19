# Sealed realistic set v2: b-code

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
- Each document imitates a real operations artefact: consumer complaint emails, letters and web-form text, chat transcripts, call notes, FNOL forms, adjuster notes, broker submission emails and schedule tables, OCR-like scans.
- Gold labels follow the pack's schema and system prompt, including its tie-break and `UNKNOWN` rules.
- `difficulty` is the author's own tag for the main challenge in each item, using the pack's five kinds (clean, noisy, ambiguous, missing, adversarial).
- No real people, firms, card numbers or contact details: invented names, `example.com`, `example.org` and `example.net` email domains, 555-01xx phone numbers, masked cards, synthetic BIC and ISIN codes.

## Composition

| Dimension | Counts |
|---|---|
| Items | 100 |
| Subtask | complaint_us 40, peril 30, lob 20, complaint_uk 10 |
| Difficulty | clean 35, noisy 20, adversarial 20, ambiguous 15, missing 10 |
| Renderer | email 48, form 14, letter 14, call_note 8, chat 7, ocr 6, table 2, raw_line 1 |
| Locale | US 90, UK 10 |
| Items with at least one UNKNOWN gold | 11 |
| Distinct gold codes (excluding UNKNOWN) | complaint_us 36, peril 27, lob 16, complaint_uk 8 |

## Checks

`python -m fsi_data.sealed --check-only` (from `data/generators`) runs the existing validator's per-item checks on this set: record format, JSON output, schema (built-in checker and jsonschema Draft 2020-12), system prompt matches `data/prompts`, the pack's `check_item` plausibility rules, linked codes exist in their taxonomy, synthetic-identity rules, no duplicate inputs, no input identical to any train, validation, test or realistic input, every gold code is in the taxonomy and has at least one train example. Result at the freeze: PASS.

## Known limits

- One AI author per pack, so the set reflects that author's idea of real documents. It is independent of the generators, not of AI writing style.
- 100 items per pack. That is five times the 20-item realistic set, but a paired 95% interval on 100 items is still several percentage points wide (how wide depends on how many items the two models disagree on), so a small real gain may still read as "no significant difference".
- Not a sample from real customer data. The mix of layouts and difficulties is chosen, not observed.
- **Peril and line-of-business items are all US documents.** The pack's `check_item` rules treat every peril and lob item as US (GBP amounts, day-first dates and UK spelling fail), so the UK share is only the 10 complaint_uk items. UK insurance wording is not tested by this set.
- Gold the author flagged as debatable (for the reviewer's spot check): storm then rain ingress coded as wind under the first-event rule; lightning before fire; an electrical fault that started a fire coded as fire; a sump-pump failure; a fraud loss where the insured's systems were not breached; two overlapping FCA codes (DCC-03 versus PCA-07); several CFPB items decided by the "more specific" rule.
- **Item 0083 has an inconsistent total.** The broker email states a peak-stock total insured value of USD 10.1 million, but its building (6.2 million) and peak stock (3.8 million) add to 10.0 million, and with business income (1.1 million) to 11.1 million. The LOB-CP gold does not depend on the total, and the sealing rule allows only gold fixes, so the prose stays as frozen (finding F371).

## Gold-label fix log

Corrections confirmed by an independent reviewer in round-1 review, applied 11 December 2026. Counts in the tables above are after the fix.

| Item | Field | Before | After | Reason (finding) |
|---|---|---|---|---|
| b-code-sealed2-0098 | target.code | FCA-EM-02 | UNKNOWN | The email shows an app account with a card and a verification restriction, but never says whether it is an e-money account or a personal current account. The prompt requires the product before the cause, so the model must abstain (F367). |
| b-code-sealed2-0098 | meta.linked_codes.fca_code | FCA-EM-02 | UNKNOWN | Same reason (F367). |
