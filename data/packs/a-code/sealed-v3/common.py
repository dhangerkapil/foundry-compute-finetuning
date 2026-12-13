"""Shared helpers for the a-code sealed-v3 author script (blind, synthetic)."""
import random
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
R = random.Random(20261211)

FIRST = ["Maria", "James", "Priya", "Tomasz", "Aisha", "Daniel", "Chloe", "Oluwaseun", "Hannah", "Rafael",
         "Megan", "Kenji", "Sofia", "Liam", "Fatima", "Gareth", "Noor", "Elena", "Marcus", "Ines",
         "Callum", "Yasmin", "Pieter", "Rosa", "Dev", "Bethany", "Matteo", "Grace", "Hamish", "Leila"]
LAST = ["Okafor", "Brennan", "Lindqvist", "Patel", "Moreau", "Hughes", "Delgado", "Nakamura", "Fairweather",
        "Kowalski", "Ashdown", "Ferreira", "Quist", "MacLeod", "Varga", "Oyelaran", "Thornbury", "Castell",
        "Haddad", "Winslow", "Abernethy", "Ruiz", "Strand", "Pemberton", "Achebe", "Lund", "Carrow", "Dimitrov"]

CITIES = {
    "US": [("Columbus", "OH"), ("Tacoma", "WA"), ("Raleigh", "NC"), ("Boise", "ID"), ("Tucson", "AZ"),
           ("Madison", "WI"), ("Savannah", "GA"), ("Albany", "NY"), ("Omaha", "NE"), ("Fresno", "CA")],
    "UK": [("Leeds", ""), ("Bristol", ""), ("Norwich", ""), ("Cardiff", ""), ("Glasgow", ""),
           ("Brighton", ""), ("York", ""), ("Leicester", ""), ("Exeter", ""), ("Aberdeen", "")],
    "EU": [("Utrecht", "NL"), ("Lyon", "FR"), ("Porto", "PT"), ("Leipzig", "DE"), ("Ghent", "BE"),
           ("Bologna", "IT"), ("Cork", "IE"), ("Tampere", "FI")],
}
AREA = {"US": ["312", "614", "253", "919", "208", "520"], "UK": ["+44 113", "+44 117", "+44 1603", "+44 29"],
        "EU": ["+31 30", "+33 4", "+351 22", "+49 341"]}
CUR = {"US": ("USD", "$"), "UK": ("GBP", "\u00a3"), "EU": ("EUR", "\u20ac")}


def pick(x):
    return R.choice(x)


def person():
    return f"{pick(FIRST)} {pick(LAST)}"


def phone(loc):
    a = pick(AREA[loc])
    n = f"555-01{R.randint(0, 99):02d}"
    return f"({a}) {n}" if loc == "US" else f"{a} {n}"


def email(name, dom=None):
    dom = dom or pick(["example.com", "example.org", "example.net"])
    return name.lower().replace(" ", ".").replace("'", "") + "@" + dom


def fdate(d, style):
    if isinstance(d, dt.datetime):
        d0 = d.date()
    else:
        d0 = d
    if style == "us":
        return d0.strftime("%m/%d/%Y")
    if style == "uk":
        return d0.strftime("%d/%m/%Y")
    if style == "iso":
        return d0.strftime("%Y-%m-%d")
    if style == "long_uk":
        return f"{d0.day} {d0.strftime('%B %Y')}"
    if style == "long_us":
        return f"{d0.strftime('%B')} {d0.day}, {d0.year}"
    if style == "short":
        return f"{d0.day:02d} {d0.strftime('%b')} {d0.year}"
    if style == "swift":
        return d0.strftime("%Y%m%d")
    if style == "dot":
        return d0.strftime("%d.%m.%Y")
    if style == "short_us":
        return f"{d0.strftime('%b')} {d0.day}"
    return d0.isoformat()


def dstyles(loc):
    return {"US": ["us", "long_us", "iso", "short"], "UK": ["uk", "long_uk", "short", "iso"],
            "EU": ["dot", "iso", "long_uk", "short"]}[loc]


def money(a, loc, plain=False):
    code, sym = CUR[loc]
    if plain:
        return f"{a:,.2f}"
    if loc == "EU":
        s = f"{a:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{s} {sym}" if R.random() < 0.5 else f"EUR {s}"
    return f"{sym}{a:,.2f}"


def table(headers, rows, misalign=False, wrap_col=None, wrap_at=22):
    allr = [headers] + rows
    w = [max(len(str(r[i])) for r in allr) for i in range(len(headers))]
    if wrap_col is not None:
        w[wrap_col] = min(w[wrap_col], wrap_at)

    def line(r):
        return " | ".join(str(c)[:w[i]] if i == wrap_col else str(c).ljust(w[i]) for i, c in enumerate(r)).rstrip()

    out = [" | ".join(str(c).ljust(w[i]) for i, c in enumerate(headers)).rstrip(),
           "-+-".join("-" * w[i] for i in range(len(w)))]
    for r in rows:
        if wrap_col is not None and len(str(r[wrap_col])) > w[wrap_col]:
            cells = [str(c).ljust(w[i]) if i != wrap_col else str(c)[:w[i]].ljust(w[i]) for i, c in enumerate(r)]
            out.append(" | ".join(cells).rstrip())
            pad = sum(w[i] + 3 for i in range(wrap_col))
            out.append(" " * pad + str(r[wrap_col])[w[wrap_col]:])
        elif misalign and R.random() < 0.35:
            out.append(" | ".join(str(c) for c in r))
        else:
            out.append(line(r))
    return "\n".join(out)


def ocr(text, rate=0.04, protect=()):
    """Light OCR noise on words that are not protected tokens."""
    swaps = {"o": "0", "l": "1", "e": "c", "rn": "m", "i": "!", "S": "5", "B": "8"}
    words = text.split(" ")
    out = []
    for wd in words:
        if any(p and p in wd for p in protect) or any(ch.isdigit() for ch in wd) or len(wd) < 4:
            out.append(wd)
            continue
        if R.random() < rate:
            k = pick(list(swaps))
            if k in wd:
                wd = wd.replace(k, swaps[k], 1)
        out.append(wd)
    return " ".join(out)


def assemble(docs):
    """docs: list of dicts with type, date, source, body. Returns text."""
    n = len(docs)
    parts = []
    for k, d in enumerate(docs, 1):
        parts.append(f"=== Document {k} of {n}: {d['type']}, {d['date']}, {d['source']} ===\n{d['body'].strip()}")
    return "\n\n".join(parts)


def ref(prefix, n=6):
    return prefix + "".join(pick("0123456789") for _ in range(n))


def alnum(n):
    return "".join(pick("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(n))
