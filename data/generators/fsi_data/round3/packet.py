"""Shared packet helpers for generator 1.0 (round 3), per the round-3 build specification (not published).

A packet is an ordered list of documents in one user turn. Each document starts
with the header line `=== Document k of n: <type>, <date>, <source> ===`, which
scripts/measure_complexity.py counts. Gold values carry the number k of the
document they come from (`source_document`); a value the packet does not state
is UNKNOWN with source_document null.

Noise helpers here change layout and surface text only. They take the gold
strings in `protect`, so every gold value stays recoverable from the packet.
"""
from __future__ import annotations

import datetime as _dt
import random
import re
from dataclasses import dataclass, field
from typing import Sequence

from .. import UNKNOWN
from ..common import fmt_amount, fmt_date, normalise_text, ocr_noise

HEADER_RE = re.compile(r"^=== Document (\d+) of (\d+): (.+?) ===$", re.M)


@dataclass
class Doc:
    """One document in a packet. `body` is the text after the header line."""
    doc_type: str
    date: str          # as shown in the header (any realistic style)
    source: str
    body: str
    tags: list[str] = field(default_factory=list)   # e.g. ["scanned", "superseded", "duplicate"]


# Real area codes for the states in common.TOWNS_US, so a phone number fits the address.
STATE_AREA_CODES = {
    "AZ": ["602", "480", "520"], "CO": ["303", "719", "970"], "GA": ["404", "770", "912"],
    "IL": ["312", "217", "630"], "MN": ["612", "651", "218"], "NC": ["919", "704", "336"],
    "OH": ["614", "216", "513"], "PA": ["215", "412", "717"], "TX": ["512", "214", "713"],
    "WA": ["206", "509", "253"],
}


def phone_for_state(rng: random.Random, state: str) -> str:
    """A fictional (555-0100 to 555-0199) US number with an area code of that state."""
    return f"({rng.choice(STATE_AREA_CODES[state])}) 555-01{rng.randint(0, 99):02d}"


def sv(value: str, doc: int | None) -> dict:
    """A grounded scalar: {"value", "source_document"}. UNKNOWN has no source."""
    if value == UNKNOWN:
        return {"value": UNKNOWN, "source_document": None}
    return {"value": value, "source_document": doc}


def assemble(docs: Sequence[Doc]) -> str:
    n = len(docs)
    parts = []
    for k, d in enumerate(docs, start=1):
        parts.append(f"=== Document {k} of {n}: {d.doc_type}, {d.date}, {d.source} ===\n{d.body.strip()}")
    return "\n\n".join(parts)


def split_documents(text: str) -> list[str]:
    """Documents of a packet, header line included, in order (index 0 is document 1)."""
    heads = list(HEADER_RE.finditer(text))
    bodies = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        bodies.append(text[m.start():end])
    return bodies


# ------------------------------------------------------------ value matching

def date_variants(iso: str) -> list[str]:
    """Every surface form fmt_date can give an ISO date, plus a few common extras."""
    d = _dt.date.fromisoformat(iso)
    out = {fmt_date(d, s) for s in ("iso", "us", "long", "short", "uk")}
    out.add(f"{d.month}/{d.day}/{d.year}")
    out.add(f"{d.day}/{d.month}/{d.year}")
    out.add(f"{d.strftime('%b')} {d.day}, {d.year}")
    out.add(f"{d.day} {d.strftime('%B')} {d.year}")
    out.add(f"{d.day:02d}.{d.month:02d}.{d.year}")
    out.add(d.strftime("%Y%m%d"))
    out.add(f"{d.day:02d}-{d.strftime('%b').upper()}-{d.year}")
    out.add(f"{d.day:02d}{d.strftime('%b').upper()}{str(d.year)[2:]}")
    return sorted(out)


def amount_variants(value: str) -> list[str]:
    v = float(value)
    out = {value, f"{v:,.2f}", f"{v:.2f}"}
    for cur in ("USD", "GBP", "EUR"):
        for style in (0, 1, 2):
            out.add(fmt_amount(v, cur, style))
    return sorted(out)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", normalise_text(s)).strip().lower()


def appears(value: str, text: str, kind: str = "text") -> bool:
    """True when `value` (gold form) is recoverable verbatim from `text`.

    kind: "text" (case-insensitive, whitespace-normalised), "date" (ISO gold,
    any date_variants form) or "amount" (two-decimal gold, any amount form,
    with or without thousands separators)."""
    t = _norm(text)
    if kind == "date":
        return any(_norm(v) in t for v in date_variants(value))
    if kind == "amount":
        return any(_norm(v) in t for v in amount_variants(value))
    return _norm(value) in t


def grounded(value: str, doc: int | None, text: str, kind: str = "text") -> str | None:
    """Problem string when a grounded value is not in its source document."""
    if value == UNKNOWN:
        return None if doc is None else f"UNKNOWN with source_document {doc}"
    bodies = split_documents(text)
    if doc is None or not 1 <= doc <= len(bodies):
        return f"{value!r}: source_document {doc} outside 1..{len(bodies)}"
    if not appears(value, bodies[doc - 1], kind):
        return f"{value!r} ({kind}) not found in document {doc}"
    return None


# --------------------------------------------------------------------- noise

def scanned(rng: random.Random, body: str, protect: Sequence[str], rate: float = 0.025) -> str:
    """OCR-like noise for a scanned page. Gold strings in `protect` stay intact."""
    return ocr_noise(rng, body, rate=rate, protect=list(protect))


def forwarded(rng: random.Random, body: str, forwarder: str, when: str) -> str:
    """Wrap an email body in a forwarded-mail chain, quoting the original."""
    quoted = "\n".join("> " + ln if ln.strip() else ">" for ln in body.strip().splitlines())
    lead = rng.choice(["FYI, see below.", "Forwarding for the case file.", "Please see the customer's email below.",
                       "Fwd for review."])
    return f"{lead}\n\n---------- Forwarded message ----------\nFrom: {forwarder}\nDate: {when}\n\n{quoted}"


def wrap_lines(text: str, width: int) -> str:
    """Hard-wrap long table lines the way a PDF-to-text export does."""
    out = []
    for ln in text.splitlines():
        while len(ln) > width:
            out.append(ln[:width])
            ln = "    " + ln[width:]
        out.append(ln)
    return "\n".join(out)


NOISE_OPS = ("ocr", "forwarded", "duplicate_attachment", "mixed_date_formats", "superseded_document",
             "wrapped_table", "correction", "out_of_order", "thousands", "subtotal_rows", "name_variant",
             "quoted_thread", "stale_document", "broken_alignment", "valuation_date_mismatch",
             "cancel_resend", "duplicate_advice", "tone")


def date_style(rng: random.Random, locale: str = "US") -> str:
    if locale == "UK":
        return rng.choice(["uk", "short", "iso"])
    return rng.choice(["us", "long", "iso", "short"])
