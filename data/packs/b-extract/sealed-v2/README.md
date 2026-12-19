# Sealed realistic set v2: b-extract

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
- Each document imitates a real operations artefact: customer complaint emails, letters, chat and call notes; FNOL web forms and call notes; broker submission emails with loss-run tables; key-value application forms written from scratch (not ACORD forms); OCR-like scanned KYC and loan packets.
- Gold labels follow the pack's schema and system prompt, including its tie-break and `UNKNOWN` rules.
- `difficulty` is the author's own tag for the main challenge in each item, using the pack's five kinds (clean, noisy, ambiguous, missing, adversarial).
- No real people, firms, card numbers or contact details: invented names, `example.com`, `example.org` and `example.net` email domains, 555-01xx phone numbers, masked cards, synthetic BIC and ISIN codes.

## Composition

| Dimension | Counts |
|---|---|
| Items | 100 |
| Subtask | complaint 30, fnol 25, submission 25, kyc_loan 20 |
| Difficulty | clean 35, noisy 20, ambiguous 15, missing 15, adversarial 15 |
| Renderer | email 34, form 20, ocr 13, call_note 10, letter 9, table 8, chat 5, raw_line 1 |
| Locale | US 53, UK 47 |
| Items with at least one UNKNOWN gold | 37 |

## Checks

`python -m fsi_data.sealed --check-only` (from `data/generators`) runs the existing validator's per-item checks on this set: record format, JSON output, schema (built-in checker and jsonschema Draft 2020-12), system prompt matches `data/prompts`, the pack's `check_item` plausibility rules, linked codes exist in their taxonomy, synthetic-identity rules, no duplicate inputs, no input identical to any train, validation, test or realistic input. Result at the freeze: PASS.

## Known limits

- One AI author per pack, so the set reflects that author's idea of real documents. It is independent of the generators, not of AI writing style.
- 100 items per pack. That is five times the 20-item realistic set, but a paired 95% interval on 100 items is still several percentage points wide (how wide depends on how many items the two models disagree on), so a small real gain may still read as "no significant difference".
- Not a sample from real customer data. The mix of layouts and difficulties is chosen, not observed.
- The pack's `check_item` amount ranges shaped some UK submissions: public liability limits of GBP 1,000,000 or 2,000,000 where GBP 5,000,000 is common in practice; no UK business-purpose loans.
- Gold the author flagged as debatable (for the reviewer's spot check): a misapplied payment amount used as the disputed amount; payments taken after a cancelled recurring payment labelled unauthorised; an account block labelled a servicing delay; an overdraft removal labelled account closure; time of loss taken as when damage was noticed; wedding and moving costs labelled loan purpose `other`.

## Gold-label fix log

Corrections confirmed by an independent reviewer in round-1 review, applied 11 December 2026. Counts in the tables above are after the fix.

| Item | Field | Before | After | Reason (finding) |
|---|---|---|---|---|
| b-extract-sealed2-0007 | target.amount_disputed | 1130.55 | UNKNOWN | GBP 1,130.55 is the balance left in the closed account. The customer contests the closure, not a transaction amount, and the prompt excludes balances (F366). |
| b-extract-sealed2-0007 | meta.linked_codes.fca_code | FCA-EM-03 | UNKNOWN | The chat shows an app account with a card, but not whether it is e-money or a current account, so the linked FCA code cannot be chosen (F369). |

The pack's `check_item` heuristics reject both corrected values (a linked FCA code must be a taxonomy code, and an amount near the evidence sentence must be the disputed amount). `fsi_data.sealed` waives exactly those two messages for this one item, in `CHECK_ITEM_WAIVERS`, with the finding named.
