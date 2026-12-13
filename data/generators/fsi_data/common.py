"""Shared helpers: seeded RNG, obviously synthetic identities, renderers and noise.

Everything here is deterministic for a given random.Random instance. Never
iterate over a set or dict whose order depends on hashing when drawing from
the RNG; use sorted lists.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import random
import re
import string
from pathlib import Path
from typing import Any, Iterable, Sequence

from . import UNKNOWN

ROOT = Path(__file__).resolve().parents[2]  # .../data
TAXONOMY_DIR = ROOT / "taxonomies"
SCHEMA_DIR = ROOT / "schemas"
PROMPT_DIR = ROOT / "prompts"
PACK_DIR = ROOT / "packs"
REALISTIC_DIR = Path(__file__).resolve().parent / "realistic"

DIFFICULTIES = ("clean", "noisy", "ambiguous", "missing", "adversarial")
DIFFICULTY_MIX = {"clean": 0.40, "noisy": 0.25, "ambiguous": 0.15, "missing": 0.10, "adversarial": 0.10}


# ---------------------------------------------------------------- RNG and IO

def derive_rng(seed: int, *parts: str) -> random.Random:
    """A child RNG whose stream depends only on the seed and the parts."""
    digest = hashlib.sha256("|".join([str(seed), *parts]).encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def weighted(rng: random.Random, options: dict[str, float]) -> str:
    keys = sorted(options)
    return rng.choices(keys, weights=[options[k] for k in keys], k=1)[0]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def load_taxonomy(name: str) -> dict:
    with open(TAXONOMY_DIR / f"{name}.json", encoding="utf-8") as fh:
        tax = json.load(fh)
    tax["labels"] = sorted(tax["labels"], key=lambda lab: lab["code"])
    return tax


def normalise_text(text: str) -> str:
    """Key used for duplicate and leakage checks: case, digits-insensitive spacing."""
    return re.sub(r"\s+", " ", text.lower()).strip()


# ------------------------------------------------- obviously synthetic people

FIRST_NAMES = sorted([
    "Avery", "Bram", "Cleo", "Dana", "Elio", "Farah", "Gus", "Hana", "Ivo", "Jun",
    "Kit", "Lena", "Milo", "Nia", "Otto", "Pia", "Quin", "Rhea", "Sami", "Tova",
    "Uma", "Vik", "Wren", "Xia", "Yusuf", "Zora", "Arlo", "Bea", "Cyrus", "Dee",
    "Esme", "Femi", "Gale", "Hugo", "Ines", "Jory", "Kemi", "Luca", "Mara", "Noor",
])
# Surnames are invented words so no row reads as a real person.
SURNAMES = sorted([
    "Testwood", "Samplefield", "Mockridge", "Placeholt", "Dummer", "Fictor",
    "Exampleton", "Synthby", "Notreal", "Stubbington", "Fakenham-Lowe", "Demoworth",
    "Proxley", "Templeby", "Draftwell", "Mockford", "Sandboxer", "Quillfeather",
    "Ashgrove-Test", "Pseudon", "Nullberg", "Fixtureson", "Specimen", "Trialby",
])
STREETS = sorted([
    "Example Street", "Sample Lane", "Placeholder Avenue", "Synthetic Road",
    "Test Court", "Mock Boulevard", "Demo Drive", "Fixture Way", "Stub Close",
    "Dummy Terrace", "Specimen Place", "Trial Parkway",
])
TOWNS_US = sorted([
    ("Sampleton", "OH"), ("Testville", "TX"), ("Mockburg", "PA"), ("Exampleport", "WA"),
    ("Demo Falls", "MN"), ("Fixture City", "AZ"), ("Placeholder Springs", "CO"),
    ("Synthfield", "IL"), ("Stubbsville", "GA"), ("Notrealton", "NC"),
])
TOWNS_UK = sorted([
    "Sampleham", "Testbury", "Mockchester", "Exampleford", "Dummington", "Fixturby",
])
AREA_CODES = ["201", "312", "415", "512", "617", "702", "808", "919"]
EMAIL_DOMAINS = ["example.com", "example.org", "example.net"]  # RFC 2606 reserved


def person(rng: random.Random) -> dict:
    first = rng.choice(FIRST_NAMES)
    last = rng.choice(SURNAMES)
    return {"first": first, "last": last, "full": f"{first} {last}"}


def us_address(rng: random.Random) -> dict:
    town, state = rng.choice(TOWNS_US)
    # ZIP codes 00001 to 00099 are not assigned by USPS.
    return {
        "line1": f"{rng.randint(10, 9899)} {rng.choice(STREETS)}",
        "city": town, "state": state, "zip": f"000{rng.randint(1, 99):02d}",
    }


def uk_address(rng: random.Random) -> dict:
    # ZZ99 is the NHS pseudo-postcode area; no real delivery address uses it.
    return {
        "line1": f"{rng.randint(1, 240)} {rng.choice(STREETS)}",
        "city": rng.choice(TOWNS_UK),
        "postcode": f"ZZ99 {rng.randint(1, 9)}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}",
    }


def phone_us(rng: random.Random) -> str:
    # 555-0100 to 555-0199 is reserved for fictional use.
    return f"({rng.choice(AREA_CODES)}) 555-01{rng.randint(0, 99):02d}"


def email(rng: random.Random, p: dict) -> str:
    style = rng.randint(0, 2)
    local = [f"{p['first']}.{p['last']}", f"{p['first'][0]}{p['last']}", f"{p['first']}{rng.randint(1, 99)}"][style]
    return f"{local.lower().replace(' ', '').replace('-', '')}@{rng.choice(EMAIL_DOMAINS)}"


def card_last4(rng: random.Random) -> str:
    return f"{rng.randint(0, 9999):04d}"


def card_token(rng: random.Random) -> str:
    """A payment token, never a PAN."""
    return "tok_" + "".join(rng.choice(string.ascii_lowercase + string.digits) for _ in range(12))


def masked_card(rng: random.Random, last4: str | None = None) -> str:
    return f"XXXX-XXXX-XXXX-{last4 or card_last4(rng)}"


def account_ref(rng: random.Random, prefix: str = "ACCT") -> str:
    return f"{prefix}-{rng.randint(10000000, 99999999)}"


def case_ref(rng: random.Random, prefix: str) -> str:
    return f"{prefix}-{rng.randint(2026, 2026)}-{rng.randint(100000, 999999)}"


def synthetic_bic(rng: random.Random) -> str:
    """ZZ is a user-assigned ISO 3166 code, so these BICs cannot be real."""
    bank = "".join(rng.choice(string.ascii_uppercase) for _ in range(4))
    loc = rng.choice(string.ascii_uppercase) + rng.choice(string.digits)
    return f"{bank}ZZ{loc}" + rng.choice(["XXX", "", "001"])


def _luhn_isin_check(body: str) -> str:
    digits = "".join(str(int(c, 36)) for c in body)
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 0:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return str((10 - total % 10) % 10)


def synthetic_isin(rng: random.Random) -> str:
    """Well-formed ISIN with a valid check digit and the unassigned ZZ prefix."""
    body = "ZZ" + "".join(rng.choice(string.ascii_uppercase + string.digits) for _ in range(9))
    return body + _luhn_isin_check(body)


# --------------------------------------------------------------- dates, money

BASE_DATE = _dt.date(2026, 1, 5)


def date_between(rng: random.Random, start: _dt.date = BASE_DATE, days: int = 300) -> _dt.date:
    return start + _dt.timedelta(days=rng.randint(0, days))


# Market holidays for 2025 to 2027. US: NYSE full-day closures (SIFMA bond
# closures are close but not identical). UK: England and Wales bank holidays.
# Used so trade and settlement dates never land on a closed day.
_HOLIDAYS = {
    "US": {_dt.date(*d) for d in [
        (2025, 1, 1), (2025, 1, 20), (2025, 2, 17), (2025, 4, 18), (2025, 5, 26), (2025, 6, 19),
        (2025, 7, 4), (2025, 9, 1), (2025, 11, 27), (2025, 12, 25),
        (2026, 1, 1), (2026, 1, 19), (2026, 2, 16), (2026, 4, 3), (2026, 5, 25), (2026, 6, 19),
        (2026, 7, 3), (2026, 9, 7), (2026, 11, 26), (2026, 12, 25),
        (2027, 1, 1), (2027, 1, 18), (2027, 2, 15), (2027, 3, 26), (2027, 5, 31), (2027, 6, 18),
        (2027, 7, 5), (2027, 9, 6), (2027, 11, 25), (2027, 12, 24)]},
    "UK": {_dt.date(*d) for d in [
        (2025, 1, 1), (2025, 4, 18), (2025, 4, 21), (2025, 5, 5), (2025, 5, 26), (2025, 8, 25),
        (2025, 12, 25), (2025, 12, 26),
        (2026, 1, 1), (2026, 4, 3), (2026, 4, 6), (2026, 5, 4), (2026, 5, 25), (2026, 8, 31),
        (2026, 12, 25), (2026, 12, 28),
        (2027, 1, 1), (2027, 3, 26), (2027, 3, 29), (2027, 5, 3), (2027, 5, 31), (2027, 8, 30),
        (2027, 12, 27), (2027, 12, 28)]},
}


def is_business_day(d: _dt.date, market: str = "US") -> bool:
    """True on a weekday that is not a market holiday ("US", "UK" or "BOTH")."""
    if d.weekday() >= 5:
        return False
    markets = ("US", "UK") if market == "BOTH" else (market,)
    return not any(d in _HOLIDAYS[m] for m in markets)


def next_business_day(d: _dt.date, market: str = "US") -> _dt.date:
    """d itself when it is a business day, else the next one."""
    while not is_business_day(d, market):
        d += _dt.timedelta(days=1)
    return d


def business_date_between(rng: random.Random, start: _dt.date = BASE_DATE, days: int = 300,
                          market: str = "US") -> _dt.date:
    return next_business_day(date_between(rng, start, days), market)


def business_days_after(d: _dt.date, n: int, market: str | None = None) -> _dt.date:
    """n business days after d. With a market, its holidays are skipped too."""
    out = d
    while n > 0:
        out += _dt.timedelta(days=1)
        if (out.weekday() < 5) if market is None else is_business_day(out, market):
            n -= 1
    return out


DATE_STYLES = ("iso", "us", "long", "short", "uk")


def fmt_date(d: _dt.date, style: str) -> str:
    if style == "iso":
        return d.isoformat()
    if style == "us":
        return f"{d.month:02d}/{d.day:02d}/{d.year}"
    if style == "uk":
        return f"{d.day:02d}/{d.month:02d}/{d.year}"
    if style == "long":
        return f"{d.strftime('%B')} {d.day}, {d.year}"
    return f"{d.day} {d.strftime('%b')} {d.year}"


def amount(rng: random.Random, lo: float, hi: float) -> float:
    return round(rng.uniform(lo, hi), 2)


def fmt_amount(value: float, currency: str = "USD", style: int = 0) -> str:
    sym = {"USD": "$", "GBP": "£", "EUR": "€"}.get(currency, "")
    if style == 0:
        return f"{sym}{value:,.2f}"
    if style == 1:
        return f"{value:,.2f} {currency}"
    return f"{currency} {value:.2f}"


def money_str(value: float) -> str:
    """Canonical amount in gold labels: two decimals, no symbol or commas."""
    return f"{value:.2f}"


# ----------------------------------------------------------------- renderers

def render_email(rng: random.Random, sender: str, to: str, subject: str, body: str, date: str) -> str:
    headers = [f"From: {sender}", f"To: {to}", f"Date: {date}", f"Subject: {subject}"]
    if rng.random() < 0.3:
        headers.insert(2, "Cc: ops-queue@example.com")
    return "\n".join(headers) + "\n\n" + body.strip()


def render_letter(rng: random.Random, sender_lines: Sequence[str], recipient_lines: Sequence[str],
                  date: str, salutation: str, body: str, signoff: str, signature: str) -> str:
    parts = ["\n".join(sender_lines), date, "\n".join(recipient_lines), salutation, body.strip(),
             f"{signoff}\n{signature}"]
    return "\n\n".join(parts)


def render_call_note(rng: random.Random, agent: str, caller: str, when: str, lines: Sequence[str]) -> str:
    head = f"CALL NOTE | agent: {agent} | caller: {caller} | {when}"
    bullets = "\n".join(f"- {ln}" for ln in lines)
    return head + "\n" + bullets


def render_table(headers: Sequence[str], rows: Sequence[Sequence[str]], sep: str = " | ") -> str:
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    line = sep.join(str(h).ljust(widths[i]) for i, h in enumerate(headers))
    rule = "-+-".join("-" * w for w in widths)
    body = "\n".join(sep.join(str(r[i]).ljust(widths[i]) for i in range(len(headers))) for r in rows)
    return f"{line}\n{rule}\n{body}"


def render_kv(pairs: Sequence[tuple[str, str]], sep: str = ": ") -> str:
    return "\n".join(f"{k}{sep}{v}" for k, v in pairs)


# --------------------------------------------------------------------- noise

# Emails, URLs and phone numbers are never corrupted, so they stay on reserved
# domains and the 555-01xx range after noise.
_KEEP_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|[\w.-]+\.(?:example|test)|"
                      r"https?://\S+|\(?\d{3}\)?[ .-]?555-01\d\d")

_OCR_SWAPS = [("0", "O"), ("O", "0"), ("1", "l"), ("l", "1"), ("rn", "m"), ("m", "rn"),
              ("5", "S"), ("S", "5"), ("e", "c"), ("I", "|"), (",", "."), ("B", "8")]


def ocr_noise(rng: random.Random, text: str, rate: float = 0.02, protect: Sequence[str] = ()) -> str:
    """Character confusions, broken lines and stray marks, like a poor scan.

    Substrings in ``protect`` (for example gold values that must survive) are
    left untouched.
    """
    spans: list[tuple[int, int]] = [m.span() for m in _KEEP_RE.finditer(text)]
    for p in protect:
        if p and p != UNKNOWN:
            for m in re.finditer(re.escape(p), text):
                spans.append((m.start(), m.end()))

    def protected(i: int) -> bool:
        return any(a <= i < b for a, b in spans)

    out: list[str] = []
    i = 0
    while i < len(text):
        if not protected(i) and rng.random() < rate:
            roll = rng.random()
            if roll < 0.6:
                for a, b in _OCR_SWAPS:
                    if text.startswith(a, i) and not protected(i + len(a) - 1):
                        out.append(b)
                        i += len(a)
                        break
                else:
                    out.append(text[i])
                    i += 1
                continue
            if roll < 0.75 and text[i] == " ":
                out.append("  ")
                i += 1
                continue
            if roll < 0.85 and text[i] == " ":
                out.append("\n")
                i += 1
                continue
            if roll < 0.95:
                out.append(text[i] + rng.choice(["'", ".", "`", ""]))
                i += 1
                continue
        out.append(text[i])
        i += 1
    noisy = "".join(out)
    if rng.random() < 0.3:
        noisy = rng.choice(["[scanned copy]", "[fax copy]", "[scan quality: low]"]) + "\n" + noisy
    return noisy


def typo_noise(rng: random.Random, text: str, rate: float = 0.015, protect: Sequence[str] = ()) -> str:
    """Casual typing errors: dropped letters, doubled letters, lower case."""
    keep = [p for p in protect if p and p != UNKNOWN]
    words = text.split(" ")
    out = []
    for w in words:
        if (any(k in w or w in k for k in keep if len(w) > 2) or len(w) < 4 or _KEEP_RE.search(w)
                or "example" in w or rng.random() > rate * 10):
            out.append(w)
            continue
        j = rng.randint(1, len(w) - 2)
        out.append(w[:j] + w[j + 1:] if rng.random() < 0.5 else w[:j] + w[j] + w[j:])
    s = " ".join(out)
    return lower_except(s, keep) if rng.random() < 0.15 else s


def lower_except(text: str, protect: Sequence[str] = ()) -> str:
    """Lower-case text but keep every protected span in its original case, so
    exact-copy gold values stay verbatim in the input."""
    keep = sorted({p for p in protect if p and p != UNKNOWN}, key=len, reverse=True)
    if not keep:
        return text.lower()
    parts = re.split("(" + "|".join(re.escape(k) for k in keep) + ")", text)
    return "".join(part if i % 2 else part.lower() for i, part in enumerate(parts))


# -------------------------------------------------------- tiny schema checker

def check_schema(value: Any, schema: dict, path: str = "$") -> list[str]:
    """Validate the JSON Schema subset the packs use (type, enum, const,
    required, properties, additionalProperties false, items, pattern,
    minItems, maxItems, anyOf). Returns a list of error strings."""
    errs: list[str] = []
    if "anyOf" in schema:
        if all(check_schema(value, s, path) for s in schema["anyOf"]):
            errs.append(f"{path}: matches no anyOf branch")
        return errs
    t = schema.get("type")
    types = t if isinstance(t, list) else ([t] if t else [])
    pytypes = {"string": str, "object": dict, "array": list, "boolean": bool, "null": type(None),
               "integer": int, "number": (int, float)}
    if types and not any(isinstance(value, pytypes[x]) and not (x in ("integer", "number") and isinstance(value, bool))
                         for x in types):
        return [f"{path}: expected {types}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} not in enum")
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: {value!r} != const")
    if isinstance(value, str) and "pattern" in schema:
        # JSON Schema patterns are unanchored ECMA regexes; the schemas anchor
        # their own patterns, and UNKNOWN is an explicit branch of them.
        if not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for k in schema.get("required", []):
            if k not in value:
                errs.append(f"{path}: missing {k}")
        for k, v in value.items():
            if k in props:
                errs.extend(check_schema(v, props[k], f"{path}.{k}"))
            elif schema.get("additionalProperties") is False:
                errs.append(f"{path}: unexpected key {k}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for i, v in enumerate(value):
                errs.extend(check_schema(v, schema["items"], f"{path}[{i}]"))
    return errs


def str_or_unknown(pattern: str | None = None, description: str = "") -> dict:
    """Schema fragment for a string field that may be UNKNOWN."""
    frag: dict[str, Any] = {"type": "string"}
    if pattern:
        frag["pattern"] = f"^(?:{pattern}|{UNKNOWN})$"
    if description:
        frag["description"] = description
    return frag
