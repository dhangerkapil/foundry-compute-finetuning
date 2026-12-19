# Pack module contract

Each pack is one Python module in `data/generators/fsi_data/packs/`. The build script (`fsi_data/build.py`) owns splits, sizes, difficulty mix, de-duplication, IDs, the chat JSONL files, prompts, schemas and hashes. A pack module only knows how to make one item.

## Module attributes

| Name | Type | Meaning |
|---|---|---|
| `PACK` | str | `a-extract`, `a-code`, `b-extract` or `b-code` |
| `KIND` | str | `extract` or `code` |
| `SUBTASKS` | dict[str, float] | Subtask name to its share of every split. Shares sum to 1.0. |
| `TRAIN_SIZE` | int | 600 to 1,000. Validation is always 100 and test 300. |
| `TASK_TEXT` | dict[str, str] | One paragraph per subtask: what the model reads and what it must return, including tie-break rules (for example "the transaction record wins over the narrative"). Plain English. |
| `WORKFLOW` | dict[str, str] | Subtask to workflow lab (`3A`, `3B`, `3C`, `3D`) where it applies. |

Extract packs also define `schema(subtask) -> dict`: the JSON Schema of the assistant output. Every scalar field is a string. A field the document does not state must be the string `UNKNOWN`. Use `additionalProperties: false` and list every field in `required`. Only the keywords that `common.check_schema` supports.

Code packs also define `TAXONOMY: dict[str, str]` (subtask to the taxonomy file stem in `data/taxonomies/`) and `SWEEP: dict[str, list]` (subtask to the label-subset sizes for the Lab 2 sweep, from `[10, 50, 150, "full"]`, only sizes smaller than the taxonomy). The target is always `{"code": "<code or UNKNOWN>"}`; the build writes the schema and the label list into the prompt.

## Functions

```python
def generate_one(rng: random.Random, subtask: str, difficulty: str) -> dict:
    """Return {"input": str, "target": dict, "renderer": str, "meta": dict}."""

def realistic() -> list[dict]:
    """Twenty hand-written stand-ins for the whole pack, spread across subtasks.
    Each: {"subtask", "renderer", "input", "target", "meta"}. Load them from
    fsi_data/realistic/<pack>.jsonl. They are marked not human gold by the build."""
```

```python
def check_item(subtask: str, text: str, target: dict, meta: dict) -> list[str]:
    """Plausibility and gold-consistency problems in one built item (empty list
    when it is fine). validate.py runs it on every split and sweep set and FAILs
    on any problem."""
```

`check_item` encodes the realism rules in code, so a regression fails the build instead of waiting for a human review: exact-copy gold appears verbatim in the input, a stated value is never gold `UNKNOWN`, amounts sit in a plausible range for the product, peril or merchant category, the wording matches the renderer (a call note never says "attached"; an email never says "Caller reports"), US documents use US dates and USD while UK documents use UK dates and GBP, and trade or settlement dates fall on business days (`common.is_business_day`).

- Use only `rng` for randomness. No `random` module globals, no time, no set iteration.
- `difficulty` is one of `clean`, `noisy`, `ambiguous`, `missing`, `adversarial`:
  - `clean`: everything stated once, clearly.
  - `noisy`: OCR-like or typing noise (`common.ocr_noise`, `common.typo_noise`; pass gold values in `protect` so the label stays recoverable), abbreviations, odd layout.
  - `ambiguous`: two candidate values or labels; a rule stated in `TASK_TEXT` decides which one is gold.
  - `missing`: at least one field (extract) or the whole label (code) is not recoverable, so gold is `UNKNOWN`.
  - `adversarial`: distractors such as a previous transaction's amount, a negated category ("this is not fraud"), a quoted older email, or a look-alike reference number.
- Renderers: use the helpers in `common` (`render_email`, `render_letter`, `render_call_note`, `render_table`, `render_kv`) and say which in `renderer` (for example `email`, `letter`, `call_note`, `chat`, `table`, `form`, `swift`, `xml`, `auth_log`, `raw_line`, `ocr`).
- Schema fragments come from `common.str_or_unknown`, which adds an explicit `UNKNOWN` branch to every pattern, so a standard JSON Schema validator accepts `UNKNOWN`.
- `meta` must include `workflow` and, where the same document also has a code (for example a dispute narrative and its dispute category), `linked_codes` such as `{"dispute_category": "DSP-FR-01"}`. Lab 3 uses these.
- Identities: only the helpers in `common` (`person`, `us_address`, `uk_address`, `phone_us`, `email`, `masked_card`, `card_token`, `synthetic_bic`, `synthetic_isin`). Never a full card number.
