"""The exact system prompts used for base and tuned runs.

Base and tuned models get the same prompt for the same item. Code prompts
list the allowed labels; the Lab 2 sweep swaps in a subset of them.
"""

from __future__ import annotations

import json

from . import UNKNOWN

PAIR_TAXONOMIES = {"cfpb_product_issue", "fca_ps25_19_slice"}

EXTRACT_RULES = """Rules:
- Return only one JSON object that matches the schema below. No other text, no markdown.
- Use the string "UNKNOWN" for any field the document does not state. Never guess or infer a value that is not written.
- Dates are YYYY-MM-DD. Amounts have two decimals and no currency symbol or thousands separator, for example 1234.50.
- Copy names, references and quoted evidence exactly as written in the document."""

CODE_RULES = """Rules:
- Return only one JSON object with one key, "code", whose value is exactly one allowed code from the list. No other text, no markdown.
- Use "UNKNOWN" when the text does not give enough information to choose a code. Never invent a code."""


def extract_prompt(task_text: str, schema: dict) -> str:
    schema_text = json.dumps(schema, ensure_ascii=False, separators=(",", ":"))
    return f"{task_text.strip()}\n\n{EXTRACT_RULES}\n\nJSON schema:\n{schema_text}"


def label_line(taxonomy_stem: str, label: dict) -> str:
    if taxonomy_stem in PAIR_TAXONOMIES:
        return f"{label['code']}: {label['parent']} > {label['name']}"
    return f"{label['code']}: {label['name']}"


def code_prompt(task_text: str, taxonomy_stem: str, labels: list[dict]) -> str:
    lines = "\n".join(label_line(taxonomy_stem, lab) for lab in sorted(labels, key=lambda x: x["code"]))
    return (f"{task_text.strip()}\n\n{CODE_RULES}\n\nAllowed codes:\n{lines}\n"
            f"{UNKNOWN}: not enough information to choose a code\n\n"
            'Output format: {"code": "<one allowed code>"}')


def code_schema(codes: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {"code": {"type": "string", "enum": sorted(codes) + [UNKNOWN]}},
        "required": ["code"],
        "additionalProperties": False,
    }
