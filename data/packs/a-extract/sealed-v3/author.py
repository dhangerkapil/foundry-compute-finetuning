"""Deterministic author script for the a-extract sealed-v3 set (task T81).

Written blind to the generators. Composes each packet from hand-written fragments
and computes gold from the same facts. Run from the repository root:

    .venv/Scripts/python.exe data/packs/a-extract/sealed-v3/author.py

It writes src.jsonl, sealed.jsonl, sealed.meta.jsonl and checks.json next to this
file, and calls .venv-measure (tiktoken o200k_harmony) for exact token counts.
"""
from __future__ import annotations

import datetime as dt
import json
import random
import re
import statistics
import subprocess
import sys
from pathlib import Path

import jsonschema

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PACK = "a-extract"
SCHEMAS = {s: json.loads((ROOT / "data" / "schemas" / "round3" / f"{PACK}.{s}.schema.json").read_text(encoding="utf-8"))
           for s in ("dispute", "settlement", "descriptor")}
PROMPTS = {s: (ROOT / "data" / "prompts" / "round3" / f"{PACK}.{s}.system.txt").read_text(encoding="utf-8")
           for s in ("dispute", "settlement", "descriptor")}

R = random.Random(81_2026)
U = "UNKNOWN"


def side_rng(seed: int, fn, *args):
    """Run fn with its own fixed-seed RNG, so the main dispute stream (and every later case) is unchanged."""
    global R
    saved = R
    R = random.Random(seed)
    try:
        return fn(*args)
    finally:
        R = saved

# ---------------------------------------------------------------- helpers
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
         "October", "November", "December"]


def fd(d: dt.date, style: str) -> str:
    if style == "iso":
        return d.isoformat()
    if style == "us":
        return f"{d.month:02d}/{d.day:02d}/{d.year}"
    if style == "uk":
        return f"{d.day:02d}/{d.month:02d}/{d.year}"
    if style == "long_us":
        return f"{MONTH[d.month-1]} {d.day}, {d.year}"
    if style == "long_uk":
        return f"{d.day} {MONTH[d.month-1]} {d.year}"
    if style == "short":
        return f"{d.day:02d} {MON[d.month-1]} {d.year}"
    if style == "dash":
        return f"{d.day:02d}-{MON[d.month-1]}-{d.year}"
    if style == "dot":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    if style == "compact":
        return d.strftime("%Y%m%d")
    raise ValueError(style)


def date_forms(d: dt.date) -> list[str]:
    forms = [fd(d, s) for s in ("iso", "us", "uk", "long_us", "long_uk", "short", "dash", "dot", "compact")]
    forms += [f"{MON[d.month-1]} {d.day:02d}", f"{d.day:02d} {MON[d.month-1]}", f"{MON[d.month-1]} {d.day}",
              f"{d.day} {MON[d.month-1]}", f"{MONTH[d.month-1]} {d.day}", f"{d.day} {MONTH[d.month-1]}",
              f"{d.day:02d}/{d.month:02d}", f"{d.month:02d}/{d.day:02d}", f"{d.day:02d}{MON[d.month-1].upper()}"]
    return forms


def money(x: float, sym: str = "", commas: bool = True) -> str:
    s = f"{x:,.2f}" if commas else f"{x:.2f}"
    return f"{sym}{s}"


def a2(x: float) -> str:
    return f"{x:.2f}"


def pick(seq):
    return R.choice(seq)


def chance(p: float) -> bool:
    return R.random() < p


def header(k: int, n: int, typ: str, date: str, source: str) -> str:
    return f"=== Document {k} of {n}: {typ}, {date}, {source} ==="


def table(cols: list[str], rows: list[list[str]], misalign: bool = False) -> str:
    widths = [max(len(c), *(len(r[i]) for r in rows)) for i, c in enumerate(cols)]
    def line(cells):
        return " | ".join(c.ljust(widths[i]) for i, c in enumerate(cells)).rstrip()
    out = [line(cols), "-+-".join("-" * w for w in widths)]
    for r in rows:
        ln = line(r)
        if misalign and chance(0.25):
            ln = re.sub(r"  +\| ", " | ", ln, count=1)
        out.append(ln)
    return "\n".join(out)


def V(value, src):
    return {"value": value, "source_document": None if value == U else src}


FIRST = ["Priya", "Daniel", "Aisha", "Tomasz", "Grace", "Marcus", "Elena", "Owen", "Hannah", "Rafael", "Chloe",
         "Kwame", "Imogen", "Liam", "Sofia", "Theo", "Naomi", "Victor", "Yara", "Callum", "Bethany", "Jonah",
         "Mei", "Ruth", "Arjun", "Fiona", "Gareth", "Lucia", "Desmond", "Harriet", "Ibrahim", "Maeve", "Noel"]
LAST = ["Raman", "Okafor", "Whitlow", "Brennan", "Castellano", "Pryce", "Lindqvist", "Ashdown", "Morrell", "Tan",
        "Hallworth", "Delacroix", "Ferreira", "Kaczmarek", "Abernathy", "Quill", "Oduya", "Strand", "Bellamy",
        "Harrow", "Nakashima", "Vance", "Treadwell", "Eskew", "Mulholland", "Ritter", "Sorensen", "Penhale"]
AGENTS = ["Maya", "Jordan", "Sam", "Priti", "Leon", "Kate", "Ade", "Rosa", "Femi", "Gus", "Ines"]

US_CITIES = [("PORTLAND", "OR", "503"), ("AUSTIN", "TX", "512"), ("DENVER", "CO", "303"), ("RALEIGH", "NC", "919"),
             ("COLUMBUS", "OH", "614"), ("TUCSON", "AZ", "520"), ("BOISE", "ID", "208"), ("MADISON", "WI", "608"),
             ("RICHMOND", "VA", "804"), ("SPOKANE", "WA", "509"), ("DAYTON", "OH", "937"), ("RENO", "NV", "775")]
UK_CITIES = ["LEEDS", "BRISTOL", "YORK", "NORWICH", "CARDIFF", "EXETER", "BATH", "DERBY", "HULL", "PERTH",
             "SHEFFIELD", "BRIGHTON", "OXFORD", "CHESTER"]
EU_CITIES = [("LISBOA", "PRT", "PT", "EUR"), ("PARIS", "FRA", "FR", "EUR"), ("MADRID", "ESP", "ES", "EUR"),
             ("ROTTERDAM", "NLD", "NL", "EUR"), ("MUNCHEN", "DEU", "DE", "EUR"), ("DUBLIN", "IRL", "IE", "EUR"),
             ("PRAHA", "CZE", "CZ", "CZK"), ("KOBENHAVN", "DNK", "DK", "DKK")]

# merchant: (display name, statement stem, pos?, kind)
MERCHANTS = [
    ("Blue Heron Cafe", "BLUE HERON CAFE", True, "food"), ("Greenleaf Supply", "GREENLEAF SUPPLY", False, "goods"),
    ("Northpoint Electronics", "NORTHPOINT ELECTRON", True, "goods"), ("Kestrel Fitness", "KESTREL FITNESS", False, "sub"),
    ("Saltmarsh Outfitters", "SALTMARSH OUTFITTRS", True, "goods"), ("Lumen Streaming", "LUMEN STREAMING", False, "sub"),
    ("Copperpot Kitchenware", "COPPERPOT KITCHEN", False, "goods"), ("Harbourline Ferries", "HARBOURLINE FERRY", False, "travel"),
    ("Tallgrass Hotels", "TALLGRASS HOTEL", True, "travel"), ("Fernhill Garden Centre", "FERNHILL GARDEN", True, "goods"),
    ("Quayside Autos", "QUAYSIDE AUTOS", True, "service"), ("Brightwater Tickets", "BRIGHTWATER TIX", False, "tickets"),
    ("Mossgate Pharmacy", "MOSSGATE PHARM", True, "goods"), ("Oakridge Furniture", "OAKRIDGE FURNITUR", True, "goods"),
    ("Pinecrest Software", "PINECREST SOFTWR", False, "sub"), ("Redwing Couriers", "REDWING COURIER", False, "service"),
    ("Silverbirch Spa", "SILVERBIRCH SPA", True, "service"), ("Wavecrest Mobile", "WAVECREST MOBILE", False, "sub"),
    ("Driftwood Books", "DRIFTWOOD BOOKS", False, "goods"), ("Ironbridge Tyres", "IRONBRIDGE TYRES", True, "service"),
    ("Starling Air", "STARLING AIR", False, "travel"), ("Cobalt Gym Co", "COBALT GYM", False, "sub"),
]
# v3.3 (F457): statement description words that state a recurring, subscription or online charge
RECUR_DESC = re.compile(r"\b(?:RECURRING|SUBSCR|MEMBERSHIP|ONLINE)\b")
FILLER_MERCH = ["CORNER GROCERY", "CITY PARKING", "FUEL STOP 2231", "SUNRISE BAKERY", "METRO TRANSIT",
                "HOMEWARE DEPOT", "PIXEL GAMES ONLINE", "RIVERSIDE PUB", "QUICKWASH LAUNDRY", "GREEN TAXI",
                "VALLEY PHARMACY", "TOWN CINEMA", "NOODLE HOUSE", "PET PANTRY", "OFFICE PLUS", "BURGER BARN",
                "MARKET HALL DELI", "ROSE FLORIST", "ACE HARDWARE CTR", "CLOUD STORAGE SUBS"]


def card_mask(last4: str) -> str:
    return pick([f"**** **** **** {last4}", f"XXXX-XXXX-XXXX-{last4}", f"ending {last4}", f"xxxx xxxx xxxx {last4}",
                 f"************{last4}"])


def split_amt(total: float, n: int) -> list[float]:
    """Split a total into n positive line amounts that add up exactly."""
    if n <= 1:
        return [total]
    w = [R.uniform(1, 3) for _ in range(n)]
    parts = [round(total * x / sum(w), 2) for x in w[:-1]]
    last = round(total - sum(parts), 2)
    return parts + [last] if last > 0 and all(p > 0 for p in parts) else [total]


def ocr(text: str, rate: float = 0.04, protect: list[str] | None = None) -> str:
    """Light OCR noise on non-gold text only: protected substrings are kept intact."""
    protect = protect or []
    marks = {}
    for i, p in enumerate(sorted(set(protect), key=len, reverse=True)):
        if p and p in text:
            key = f"\x00{i}\x00"
            marks[key] = p
            text = text.replace(p, key)
    subs = {"o": "0", "l": "1", "e": "c", "rn": "m", "S": "5", "a": "o", "i": "l"}
    out = []
    for word in re.split(r"(\s+)", text):
        if "\x00" not in word and len(word) > 4 and word.isalpha() and chance(rate):
            k = pick(list(subs))
            if k in word:
                word = word.replace(k, subs[k], 1)
        out.append(word)
    text = "".join(out)
    for key, p in marks.items():
        text = text.replace(key, p)
    return text


DIFFS = ["clean", "noisy", "ambiguous", "missing", "adversarial"]
PLAN31: dict[str, set[int]] = {}


def diff_plan(n: int) -> list[str]:
    base = {"clean": 0.30, "noisy": 0.22, "ambiguous": 0.16, "missing": 0.16, "adversarial": 0.16}
    out = []
    for d, p in base.items():
        out += [d] * round(p * n)
    while len(out) < n:
        out.append("clean")
    out = out[:n]
    R.shuffle(out)
    return out


# ================================================================= DISPUTES
ISSUE_TEXT = {
    "not_recognized": [
        "I do not recognise the {amt} charge from {m} on {d}. I have never shopped there and nobody else uses my card.",
        "There is a payment to {m} for {amt} dated {d} that I did not make. I have the card with me and I have not shared the details.",
        "Can you look at {m}, {amt}, {d}? That is not me. I have no idea who they are.",
        "I noticed a transaction for {amt} at {m} on {d} that I did not authorise.",
    ],
    "not_received": [
        "I paid {m} {amt} on {d} for an order that never arrived. The tracking page has said 'label created' for weeks.",
        "My order from {m} ({amt}, {d}) was never delivered. I have chased them twice.",
        "I was charged {amt} by {m} on {d} but the goods never turned up.",
        "Nothing has been delivered for the {amt} I paid {m} on {d}.",
    ],
    "not_as_described": [
        "The item I bought from {m} on {d} for {amt} arrived damaged and is not what the listing showed.",
        "What {m} sent me for {amt} ({d}) is a cheaper model than the one I ordered.",
        "I paid {amt} to {m} on {d}. The product does not match the description at all.",
    ],
    "duplicate": [
        "{m} charged me twice. The second charge of {amt} on {d} is a duplicate of the first one.",
        "I made one purchase at {m} but I can see a second identical charge of {amt} on {d}. Please remove the duplicate.",
        "The payment to {m} went through twice. I am disputing the repeat charge of {amt} dated {d}.",
    ],
    "refund_not_credited": [
        "I returned what I bought from {m} ({amt}, {d}) and the money has still not come back to my card.",
        "I sent the goods back to {m}. I paid {amt} on {d} and nothing has been credited since.",
        "I am still waiting for my money back from {m} for the {amt} purchase on {d}.",
    ],
    "wrong_amount": [
        "{m} charged me {amt} on {d}, but the agreed price was lower. I want the difference back.",
        "The bill at {m} on {d} was more than I was told; {amt} was taken from my card.",
        "I was overcharged by {m}: {amt} on {d} instead of the price I was quoted.",
    ],
    "cancelled_recurring": [
        "I cancelled my {m} membership, but they still took {amt} on {d}.",
        "{m} charged {amt} on {d} after I had cancelled the subscription. I have the cancellation email.",
        "The {amt} taken by {m} on {d} is a renewal I had already cancelled.",
    ],
    "paid_by_other_means": [
        "I paid {m} in cash, but my card was also charged {amt} on {d}.",
    ],
}
# v3.2 (F458): issue wording that only fits some merchant kinds
ISSUE_TEXT_K = {
    ("not_received", "tickets"): [
        "I paid {m} {amt} on {d} for tickets that were never sent to me.",
        "The tickets I bought from {m} ({amt}, {d}) never arrived.",
    ],
    ("not_as_described", "travel"): [
        "The {m} booking on {d} for {amt} was not what was advertised. We were given a lower class than the one I paid for.",
        "What {m} provided on {d} ({amt}) was not what I booked.",
    ],
    ("not_as_described", "service"): [
        "The service from {m} on {d} ({amt}) was not what was agreed. Half the work was never done.",
        "I paid {m} {amt} on {d} and the work was not done to the standard quoted.",
    ],
    ("refund_not_credited", "travel"): [
        "I cancelled my booking with {m} ({amt}, {d}) and the refund has still not come back to my card.",
        "{m} cancelled my booking. I paid {amt} on {d} and nothing has been credited since.",
    ],
    ("refund_not_credited", "tickets"): [
        "The event I bought tickets for from {m} ({amt}, {d}) was cancelled and the refund has not arrived.",
        "I am still waiting for my money back from {m} for the {amt} tickets bought on {d}. The show was cancelled.",
    ],
    ("paid_by_other_means", "food"): [
        "I paid {m} in cash, but my card was also charged {amt} on {d}.",
        "{m} took {amt} on {d} even though I had already paid with a gift voucher.",
    ],
    ("paid_by_other_means", "service"): [
        "I settled the {m} invoice by bank transfer, yet {amt} was also taken from my card on {d}.",
        "I paid {m} in cash when I collected, but my card was also charged {amt} on {d}.",
    ],
}
DETAIL_K = {
    ("not_received", "tickets"): ["The e-tickets never appeared in my account on their website.",
                                  "Their help page says tickets are sent two weeks before the event, and that date has passed."],
    ("not_as_described", "travel"): ["I have the booking confirmation that shows what I paid for.",
                                     "I complained on the day and the staff agreed it was not what was booked.",
                                     "I have photos taken on the day."],
    ("not_as_described", "service"): ["I have the written quote that lists the work agreed.",
                                      "Another firm has since confirmed the job was not finished.",
                                      "I have photos of the work as it was left."],
    ("refund_not_credited", "travel"): ["I cancelled well inside their free cancellation window.",
                                        "I have the cancellation confirmation email.",
                                        "Their website still shows the booking as cancelled with the refund pending."],
    ("refund_not_credited", "tickets"): ["The organiser cancelled the event.",
                                         "Their email said refunds for the cancelled show would be automatic."],
    ("paid_by_other_means", "food"): ["I have the receipt that shows how I paid.",
                                      "The staff told me the card payment had failed, so I paid another way."],
}
# v3.2 (F458): channel statements per merchant kind, with the card-present method they imply
POS_CUE = {
    "food": [(" I paid at the till by contactless.", "contactless"), (" I paid at the counter with my card.", None),
             (" I paid in the cafe itself, chip and PIN.", "chip")],
    "goods": [(" It was an in-store purchase, I tapped my card at the till.", "contactless"),
              (" I paid at the counter with my card.", None), (" That was in the shop itself, chip and PIN.", "chip")],
    "travel": [(" I paid at the reception desk with my card, chip and PIN.", "chip"),
               (" I tapped my card at the front desk when I checked out.", "contactless")],
    "service": [(" I paid at the counter with my card.", None), (" I paid in person at their premises, chip and PIN.", "chip"),
                (" I tapped my card at their front desk.", "contactless")],
}
NP_CUE = {
    "food": [" I ordered it online for collection."],
    "goods": [" This was an online order.", " I placed it through their website."],
    "sub": [" It is a monthly card-on-file charge."],
    "travel": [" I booked it online through their website.", " It was booked online."],
    "tickets": [" I bought the tickets through their website."],
    "service": [" I paid over the phone when I booked.", " I paid through their website."],
}
ITEMS = {
    "Blue Heron Cafe": ["Flat white", "Breakfast plate", "Sandwich", "Soup of the day", "Pastry"],
    "Greenleaf Supply": ["Planter", "Compost 40L", "Seed tray", "Delivery"],
    "Northpoint Electronics": ["Headphones", "USB-C cable", "Adapter", "Screen protector"],
    "Saltmarsh Outfitters": ["Rain jacket", "Walking socks", "Dry bag", "Gift wrap"],
    "Copperpot Kitchenware": ["Saucepan set", "Chef knife", "Chopping board", "Delivery"],
    "Fernhill Garden Centre": ["Shrub", "Pots x3", "Bird feeder", "Bark mulch"],
    "Mossgate Pharmacy": ["Vitamins", "Sun cream", "First aid kit", "Toiletries"],
    "Oakridge Furniture": ["Side table", "Lamp", "Cushion set", "Delivery"],
    "Driftwood Books": ["Paperback", "Hardback", "Notebook", "Gift wrap"],
    "Harbourline Ferries": ["Passenger fare", "Vehicle fare", "Cabin", "Booking fee"],
    "Tallgrass Hotels": ["Room 1 night", "Breakfast", "Parking", "City tax"],
    "Starling Air": ["Fare", "Seat selection", "Checked bag", "Booking fee"],
    "Quayside Autos": ["Labour", "Parts", "Inspection", "Fluids"],
    "Redwing Couriers": ["Collection", "Delivery", "Insurance cover"],
    "Silverbirch Spa": ["Treatment", "Day pass", "Product"],
    "Ironbridge Tyres": ["Tyre", "Fitting", "Wheel balancing", "Valve"],
    "Brightwater Tickets": ["Ticket", "Booking fee", "Delivery"],
}
SUB_ITEMS = ["Monthly plan"]


def issue_texts(issue: str, kind: str) -> list[str]:
    return ISSUE_TEXT_K.get((issue, kind), ISSUE_TEXT[issue])


def detail_texts(issue: str, kind: str) -> list[str]:
    return DETAIL_K.get((issue, kind), DETAIL[issue])


def items_for(m) -> list[str]:
    return ITEMS.get(m[0], SUB_ITEMS)
DETAIL = {
    "not_recognized": ["I was at home all that day and the card never left my wallet.",
                       "I searched my email for any order confirmation and found nothing from them.",
                       "Nobody in my household has heard of this company either.",
                       "I have checked with my children in case they used it for a game, and they did not."],
    "not_received": ["The expected delivery date was over three weeks ago.",
                     "Their chat bot keeps telling me the parcel is 'in transit'.",
                     "I asked my neighbours and the building concierge, and nothing was left with them.",
                     "The courier's website shows no record of the parcel at all."],
    "not_as_described": ["I have photos of the item next to the listing, and the difference is obvious.",
                         "The colour, the size and the material are all different from what was advertised.",
                         "I still have the item and can send it back if that helps.",
                         "Two of the parts were missing and the instructions were for another model."],
    "duplicate": ["I only have one receipt and one order confirmation.",
                  "The first attempt showed an error message, so I tried again.",
                  "My banking app showed one pending payment, then two appeared a day later."],
    "refund_not_credited": ["They sent me a returns label and the parcel was signed for at their warehouse.",
                            "I kept the post office receipt for the return.",
                            "I have the courier's proof of delivery for the return."],
    "wrong_amount": ["The price I was quoted was lower than what was charged, and nobody told me why.",
                     "They added a service charge that nobody mentioned when I paid.",
                     "I think an extra item was added by mistake."],
    "cancelled_recurring": ["I cancelled through my online account and took a screenshot at the time.",
                            "They confirmed the cancellation by email, so this charge should not exist.",
                            "I have not used the service since I cancelled."],
    "paid_by_other_means": ["I have the receipt that shows the payment method.",
                            "I was told the first payment had not gone through, so I paid another way.",
                            "My bank transfer reference matches their invoice number."],
}
ISSUE_BY_KIND = {
    "food": ["not_recognized", "duplicate", "wrong_amount", "paid_by_other_means"],
    "goods": ["not_received", "not_as_described", "refund_not_credited", "not_recognized", "duplicate", "wrong_amount"],
    "sub": ["cancelled_recurring", "not_recognized", "duplicate"],
    "travel": ["not_as_described", "refund_not_credited", "not_recognized", "wrong_amount"],
    "service": ["not_as_described", "paid_by_other_means", "wrong_amount", "not_recognized"],
    "tickets": ["refund_not_credited", "not_received", "not_recognized"],
}
OPENERS = [
    "I am writing about some transactions on my card account that I need you to look into.",
    "I hope this reaches the right team. I have a problem with my card statement.",
    "Following my review of this month's statement I want to raise a dispute.",
    "Please treat this as a formal dispute about payments on my card.",
    "I have been a customer for years and have never had to do this before, but I need help with my account.",
    "I'm getting in touch because something on my latest statement is wrong.",
]
FILLER = [
    "I have attached what I could find, including screenshots from my email.",
    "I would appreciate a provisional credit while you investigate, if that is possible.",
    "Please call me if you need anything else. Evenings are best.",
    "This has been very stressful, and I have spent hours on hold with the merchant.",
    "My partner also checked the online banking app and agrees these are wrong.",
    "I have changed my online passwords just in case.",
    "I travel a lot for work, so please email rather than post anything.",
    "I would like written confirmation that the dispute has been logged.",
    "I am not disputing any of the other payments on the statement, only the ones listed here.",
    "I spoke to the merchant's support line and was told to contact my bank.",
    "If you need the original receipts I can bring them to a branch.",
    "Please do not cancel my card yet; I use it for my direct debits.",
    "I kept the packaging and the delivery note in case you need them.",
    "I only noticed these when I sat down to check the statement line by line at the weekend.",
    "I would rather not have a new card number if it can be avoided, because several bills are set up on this one.",
    "I have printed the statement page and highlighted the lines I mean.",
    "If someone from the team needs to call me, I am usually free after 5pm on weekdays.",
    "I have been through my receipts folder and my email again to be sure before contacting you.",
    "Please let me know if you need a signed form, and where to send it.",
]
CLOSINGS_US = ["Thanks,", "Sincerely,", "Best regards,", "Thank you,"]
CLOSINGS_UK = ["Kind regards,", "Yours sincerely,", "Many thanks,", "Best wishes,"]
CHANNEL_DOC = {"phone": "Call note", "chat": "Chat transcript", "email": "Email", "letter": "Letter",
               "web_form": "Web form submission", "mobile_app": "Secure message (mobile app)", "branch": "Branch visit note"}


def dispute_item(idx: int, diff: str) -> dict:
    uk = idx % 2 == 1
    loc = "UK" if uk else "US"
    cur, sym = ("GBP", "£") if uk else ("USD", "$")
    dstyle = pick(["uk", "long_uk", "short", "dash"]) if uk else pick(["us", "long_us", "short", "iso"])
    name = f"{pick(FIRST)} {pick(LAST)}"
    last4 = f"{R.randint(1000, 9999)}"
    rail = pick(["debit", "credit"])
    noise: list[str] = []
    novel = False
    consistency = []

    stmt_date = dt.date(2026, R.randint(1, 10), R.randint(3, 27))
    period_start = stmt_date - dt.timedelta(days=30)
    n_disp = R.choices([1, 2, 3, 4, 5], [48, 26, 13, 8, 5])[0]
    n_lines = R.randint(16, 30 if n_disp < 3 else 36)
    long_case = idx in PLAN31["long"]
    if long_case:
        # a busy month: the extract runs to a full statement page or more
        n_lines += R.randint(65, 100)
    merchants = R.sample(MERCHANTS, n_disp)
    # some multi-txn cases share one merchant (repeat charges)
    if n_disp >= 2 and chance(0.35):
        merchants = [merchants[0]] * n_disp
    txns = []
    used_days = set()
    for m in merchants:
        while True:
            off = R.randint(1, 27)
            if off not in used_days:
                used_days.add(off)
                break
        tdate = period_start + dt.timedelta(days=off)
        amt = round(R.uniform(8, 60) if m[3] in ("food", "sub") else R.uniform(25, 1450), 2)
        issue = pick(ISSUE_BY_KIND[m[3]])
        if m[3] == "sub" and txns and txns[-1]["merchant"] == m:
            issue = txns[-1]["issue"]
        elif txns and txns[-1]["merchant"] == m:
            # v3.2 (F458): one account per merchant; a cardholder who never shopped there says so for every charge
            prev = txns[-1]["issue"]
            issue = prev if prev == "not_recognized" else pick([x for x in ISSUE_BY_KIND[m[3]] if x != "not_recognized"])
        pos = m[2] and issue not in ("cancelled_recurring",) and chance(0.85)
        city, st, ac = pick(US_CITIES)
        ukcity = pick(UK_CITIES)
        if pos:
            desc = f"{m[1]} {ukcity}" if uk else f"{m[1]} {city} {st}"
            ttype = "point_of_sale"
        else:
            desc = pick([f"{m[1]}.EXAMPLE.COM", f"{m[1]} ONLINE", f"SP *{m[1][:14]}", f"PAYPAL *{m[1][:12].replace(' ', '')}",
                         f"{m[1]} {ac}-555-01{R.randint(10, 99)}"])
            if m[3] == "sub":
                desc = pick([f"{m[1]} SUBSCR", f"{m[1]} MEMBERSHIP", f"{m[1]} RECURRING"])
            ttype = "not_point_of_sale"
        txns.append({"merchant": m, "date": tdate, "post": tdate + dt.timedelta(days=R.choice([0, 1, 1, 2, 3])),
                     "amount": amt, "issue": issue, "desc": desc, "ttype": ttype, "type_stated": True,
                     "town": (ukcity if uk else city).title()})
    txns.sort(key=lambda t: t["date"])
    if n_disp == 1 and txns[0]["issue"] == "duplicate":
        pass

    # statement layout
    layout = pick(["classic", "classic", "type_col", "type_col", "app", "sheet"]) if not uk else \
        pick(["classic", "uk_bank", "classic", "type_col", "app", "sheet"])
    app_post = layout == "app" and chance(0.7)
    has_post = layout in ("classic", "type_col", "sheet") or app_post
    has_type = layout == "type_col"
    has_stmt_date = not (diff == "missing" and chance(0.6)) and layout != "app"
    if layout in ("app", "sheet"):
        novel = True

    # filler rows
    rows = []
    for _ in range(n_lines - n_disp):
        d = period_start + dt.timedelta(days=R.randint(0, 29))
        rows.append({"date": d, "post": min(stmt_date, d + dt.timedelta(days=R.choice([0, 1, 2]))), "desc": pick(FILLER_MERCH),
                     "amount": round(R.uniform(3, 220), 2), "kind": "purchase", "tt": pick(["POS", "CNP", "POS", "DD"])})
    # duplicate: add the original charge one or two days before
    for t in txns:
        if t["issue"] == "duplicate":
            od = t["date"] - dt.timedelta(days=R.choice([0, 1]))
            t["orig_date"] = od
            rows.append({"date": od, "post": od + dt.timedelta(days=1), "desc": t["desc"], "amount": t["amount"],
                         "kind": "purchase", "tt": "POS" if t["ttype"] == "point_of_sale" else "CNP"})
            t["post"] = max(t["post"], od + dt.timedelta(days=2))
    for t in txns:
        rows.append({"date": t["date"], "post": t["post"], "desc": t["desc"], "amount": t["amount"], "kind": "disp",
                     "tt": "POS" if t["ttype"] == "point_of_sale" else "CNP", "t": t})
    rows.append({"date": period_start + dt.timedelta(days=R.randint(5, 25)), "post": None,
                 "desc": "PAYMENT RECEIVED THANK YOU" if rail == "credit" else "SALARY CREDIT",
                 "amount": -round(R.uniform(400, 3000), 2), "kind": "credit", "tt": "PMT"})
    rows.sort(key=lambda r: (r["date"], r["kind"] == "disp"))
    # wrapped lines on long descriptors
    wrap_ids = set()
    if diff in ("noisy", "adversarial") or chance(0.35):
        for i, r in enumerate(rows):
            if len(r["desc"]) > 14 and chance(0.3):
                wrap_ids.add(i)
        if wrap_ids:
            noise.append("wrapped_statement_lines")

    def amt_cell(x: float) -> str:
        if layout == "uk_bank":
            return money(abs(x))
        if x < 0:
            return pick([f"-{money(-x, sym)}", f"{money(-x)} CR"])
        return pick([money(x, sym), money(x)]) if layout != "sheet" else money(x, commas=False)

    ds_short = "short" if chance(0.5) else ("uk" if uk else "us")
    cols = {"classic": ["Trans date", "Post date", "Description", "Amount"],
            "type_col": ["Txn date", "Posted", "Type", "Merchant / description", f"Amount ({cur})"],
            "uk_bank": ["Date", "Description", "Paid out", "Paid in"],
            "app": ["When", "Posted", "Merchant", "Amount"] if app_post else ["When", "Merchant", "Amount"],
            "sheet": ["txn_date", "post_date", "description", "amount", "ref"]}[layout]
    trows = []
    for i, r in enumerate(rows):
        desc = r["desc"]
        cont = None
        if i in wrap_ids:
            cut = desc.rfind(" ", 0, max(8, len(desc) - 5))
            if cut > 4:
                desc, cont = desc[:cut], desc[cut + 1:]
                if r["kind"] == "disp":
                    r["t"]["wrapped"] = True
        dcell = fd(r["date"], ds_short) if layout != "sheet" else fd(r["date"], "iso")
        pcell = fd(r["post"], ds_short) if (r["post"] and layout != "sheet") else (fd(r["post"], "iso") if r["post"] else "")
        if layout == "classic":
            row = [dcell, pcell, desc, amt_cell(r["amount"])]
        elif layout == "type_col":
            row = [dcell, pcell, r["tt"], desc, amt_cell(r["amount"])]
        elif layout == "uk_bank":
            row = [dcell, desc, money(r["amount"]) if r["amount"] > 0 else "", money(-r["amount"]) if r["amount"] < 0 else ""]
        elif layout == "app":
            row = ([dcell, pcell] if app_post else [dcell]) + [desc, (f"-{money(r['amount'], sym)}" if r["amount"] > 0 else f"+{money(-r['amount'], sym)}")]
        else:
            row = [dcell, pcell, desc, amt_cell(r["amount"]), f"R{R.randint(100000, 999999)}"]
        trows.append(row)
        if cont:
            blank = ["" for _ in row]
            di = cols.index(next(c for c in cols if c.lower().startswith(("desc", "merchant"))))
            blank[di] = cont
            trows.append(blank)
    tbl = table(cols, trows, misalign=diff == "noisy")
    for t in txns:
        t["stmt_desc"] = t["desc"]
    mask = card_mask(last4)
    rail_word = {"debit": pick(["Debit card", "Visa Debit", "Debit Mastercard"]),
                 "credit": pick(["Credit card", "Platinum Credit Card", "Rewards Credit Card"])}[rail]
    rail_in_stmt = chance(0.85)
    bank = pick(["Harbourstone Bank", "Meridian Federal", "Northgate Building Society", "Calder Savings Bank",
                 "Lakeshore Credit Union", "Albion & Co Bank"])
    acct_type_line = f"Account: {rail_word} {mask}" if rail_in_stmt else f"Card: {mask}"
    if layout == "app":
        stmt_text = (f"[Screenshot transcription: {bank} mobile app, 'Recent activity' screen]\n"
                     f"{name}  |  {acct_type_line}\n"
                     f"Showing {fd(period_start, ds_short)} to {fd(stmt_date, ds_short)}\n\n{tbl}\n\n"
                     "[Bottom of screen: 'Pull to refresh'. Pending items not shown.]")
    elif layout == "sheet":
        stmt_text = (f"Pasted from spreadsheet 'card_txns_export.xlsx', sheet 'Statement'\n"
                     f"holder: {name}\n{acct_type_line}\n"
                     + (f"statement_date: {fd(stmt_date, 'iso')}\n" if has_stmt_date else "")
                     + f"\n{tbl}\n")
    else:
        stmt_text = (f"{bank.upper()}  |  STATEMENT EXTRACT\n"
                     f"Account holder: {name}\n{acct_type_line}\n"
                     + (f"Statement date: {fd(stmt_date, dstyle)}\n" if has_stmt_date else "Statement date: (not shown on this extract)\n")
                     + f"Period: {fd(period_start, dstyle)} - {fd(stmt_date, dstyle)}\n\n{tbl}\n\n"
                     + pick(["Minimum payment due shown on page 2.", "Balances exclude pending transactions.",
                             "Page 1 of 3", "Continued overleaf.", "Interest rates are shown on the back of this page."]))
    if not has_stmt_date:
        stmt_date_val = U
    else:
        stmt_date_val = stmt_date.isoformat()

    # contacts
    n_contacts = 3 if long_case else R.choices([1, 2, 3], [30, 45, 25])[0]
    chans = R.sample(["phone", "chat", "email", "letter", "web_form", "mobile_app", "branch"], n_contacts)
    first_contact = stmt_date + dt.timedelta(days=R.randint(2, 40))
    cdates = sorted({first_contact + dt.timedelta(days=R.randint(0, 3) + 4 * i) for i in range(n_contacts)})
    while len(cdates) < n_contacts:
        cdates.append(cdates[-1] + dt.timedelta(days=2))
    contacts = [{"ch": c, "date": d} for c, d in zip(chans, cdates)]

    # earlier call claim (adversarial)
    earlier_call = None
    if diff == "adversarial" and chance(0.6) and contacts[-1]["ch"] in ("letter", "email", "web_form"):
        earlier_call = first_contact - dt.timedelta(days=R.randint(3, 12))
        if earlier_call <= stmt_date:
            earlier_call = stmt_date + dt.timedelta(days=1)
        if earlier_call >= first_contact:
            earlier_call = None

    # amount correction (second contact corrects)
    correction = None
    if n_contacts >= 2 and (diff in ("ambiguous", "adversarial", "noisy")) and chance(0.55):
        ti = R.randrange(len(txns))
        wrong = round(txns[ti]["amount"] + pick([-10, -5.5, 9, 4.5, 20, -1.1]), 2)
        if wrong > 0:
            correction = (ti, wrong)

    # refund agreements reported by the cardholder (refund_not_credited means the merchant agreed to refund)
    for ti, t in enumerate(txns):
        if t["issue"] == "refund_not_credited":
            t["agree_amt"] = t["amount"] if chance(0.7) else round(t["amount"] * pick([0.5, 0.6, 0.8]), 2)
            t["agree_stated"] = chance(0.65) and not (correction and correction[0] == ti)

    # account opening / first deposit
    acct_open = U
    first_dep = U
    open_date = period_start - dt.timedelta(days=R.randint(12, 400))
    dep_date = open_date + dt.timedelta(days=R.randint(1, 10))
    open_stated = chance(0.22)
    dep_stated = rail == "debit" and chance(0.25)
    # v3.2 (F459): call and branch notes show what the agent sees on the account screen
    agent_open = chance(0.8)
    agent_dep = rail == "debit" and chance(0.7)

    # merchant docs
    merch_doc = idx in PLAN31["merchant"]
    receipt_doc = idx in PLAN31["receipt"]
    merch_t = R.randrange(len(txns))
    mresp = R.choices(["accepted", "declined", "accepted_partial"], [40, 25, 35])[0]
    if txns[merch_t]["issue"] == "refund_not_credited":
        mresp = "agreed_customer"
    superseded_kind = None
    if idx in PLAN31["superseded"]:
        superseded_kind = pick(["merchant", "pending"]) if merch_doc else "pending"
    no_reply_claim = (not merch_doc) and chance(0.5) and txns[merch_t]["issue"] != "refund_not_credited"
    bank_ack = chance(0.4)
    # v3.2 (F459): what the cardholder says the merchant did, when they say it
    merch_stance: dict[str, str | None] = {}
    for ti, t in enumerate(txns):
        t["stance"] = None
        mn = t["merchant"][0]
        if t["issue"] == "refund_not_credited" or (mn == txns[merch_t]["merchant"][0] and (merch_doc or no_reply_claim)):
            continue
        if mn not in merch_stance:
            agreed_elsewhere = any(x["merchant"][0] == mn and x["issue"] == "refund_not_credited" for x in txns)
            if t["issue"] == "not_recognized":
                merch_stance[mn] = R.choices([None, "no_reply", "offered"], [30, 20, 50])[0]
            elif agreed_elsewhere:
                merch_stance[mn] = R.choices([None, "offered"], [30, 70])[0]
            else:
                merch_stance[mn] = R.choices([None, "declined", "offered", "no_reply"], [10, 20, 60, 10])[0]
        t["stance"] = merch_stance[mn]
        if t["stance"] == "offered":
            t["offer_amt"] = t["amount"] if chance(0.6) else round(t["amount"] * pick([0.5, 0.6, 0.75]), 2)
    # v3.2 (F458): a receipt only for a purchase the cardholder made
    receipt_pool = [ti for ti, t in enumerate(txns) if t["issue"] != "not_recognized"]
    if not receipt_pool:
        receipt_doc = False

    # ---- build documents list (content generated after numbering)
    docs = []
    for c in contacts:
        docs.append(("contact", c))
    docs.append(("statement", None))
    if superseded_kind == "pending":
        docs.append(("pending", None))
    if merch_doc:
        if superseded_kind == "merchant":
            docs.append(("merchant_old", None))
        docs.append(("merchant", None))
    if receipt_doc:
        docs.append(("receipt", None))
    if bank_ack:
        docs.append(("ack", None))
    if chance(0.12) and diff == "noisy":
        docs.append(("dup_statement", None))
        noise.append("duplicated_attachment")
    # order: usually contacts first; sometimes statement first; cap at 6
    order_style = pick(["contacts_first", "statement_first", "chrono"])
    if order_style == "statement_first":
        docs.sort(key=lambda x: 0 if x[0] in ("statement", "pending") else 1)
    elif order_style == "chrono":
        pass
    for drop in ("ack", "dup_statement", "receipt"):
        while len(docs) > 6 and any(d[0] == drop for d in docs):
            j = max(i for i, d in enumerate(docs) if d[0] == drop)
            docs.pop(j)
    if not any(d[0] == "receipt" for d in docs):
        receipt_doc = False
    if len(docs) < 3:
        if receipt_pool:
            docs.append(("receipt", None))
            receipt_doc = True
        else:
            docs.append(("ack", None))
            bank_ack = True
    # v3.3 (F459): receipt or cancellation proof in at least 40% of cases. A cardholder disputing a
    # cancelled plan attaches the cancellation confirmation; in the PLAN33 cases a cardholder disputing
    # a purchase they made attaches its receipt. Never for a charge they say they never made. Rendered
    # with a side RNG and appended last, so the rest of the case and every later case are unchanged.
    extra_rt = None
    if not receipt_doc and len(docs) < 6:
        cr = [ti for ti, t in enumerate(txns) if t["issue"] == "cancelled_recurring"]
        pr = [ti for ti, t in enumerate(txns) if t["issue"] in ("not_as_described", "not_received", "refund_not_credited")]
        if cr:
            extra_rt = cr[0]
        elif idx in PLAN31.get("receipt33", set()) and pr:
            extra_rt = pr[0]
        if extra_rt is not None:
            docs.append(("receipt_extra", None))
            receipt_doc = True
    # v3.3 (F459): merchant reply in at least 60% of cases. In the first case with room, no merchant email,
    # no "never replied" claim and a cardholder who reports what the merchant said about a purchase they
    # made, the cardholder also attaches that merchant email. It confirms what they reported.
    extra_mt = None
    if not merch_doc and not no_reply_claim and len(docs) < 6 and not PLAN31.get("merchant33_done"):
        cand = [ti for ti, t in enumerate(txns) if t["stance"] in ("declined", "offered") and t["issue"] != "not_recognized"]
        if cand:
            extra_mt = cand[0]
            docs.append(("merchant_extra", None))
            PLAN31["merchant33_done"] = {idx}
    n = len(docs)
    kmap = {}
    for k, (typ, obj) in enumerate(docs, 1):
        kmap.setdefault(typ, []).append(k)
    stmt_k = kmap["statement"][0]
    contact_ks = kmap["contact"]

    # merchant response gold per transaction
    mtx = txns[merch_t]
    mname = mtx["merchant"][0]
    sym_amt = lambda x: f"{sym}{money(x)}"
    refund = None
    if merch_doc:
        if mresp == "accepted":
            refund = mtx["amount"]
        elif mresp == "accepted_partial":
            refund = round(mtx["amount"] * pick([0.5, 0.4, 0.75]), 2)
        elif mresp == "agreed_customer":
            refund = mtx["agree_amt"]
            if mtx["agree_stated"] and diff in ("ambiguous", "adversarial") and chance(0.6):
                refund = round(mtx["amount"] * pick([0.3, 0.45, 0.9]), 2)
                if refund == mtx["agree_amt"]:
                    refund = round(refund - 1.0, 2)
        mresp_val = "declined" if mresp == "declined" else "accepted"
    # contact amount strings
    def amt_said(ti, first=True):
        t = txns[ti]
        if correction and correction[0] == ti and first:
            return sym_amt(correction[1])
        return sym_amt(t["amount"])

    contact_texts = []
    texts = {}
    for ci, k in enumerate(contact_ks):
        c = docs[k - 1][1]
        first = ci == 0
        lines = []
        for ti, t in enumerate(txns):
            m = t["merchant"][0]
            if "sent" in t:
                # later contacts restate the same account of this transaction
                lines.append(t["sent"])
                continue
            if pick([True, False]):
                ref_m = m
            else:
                ref_m = t["stmt_desc"].split(" ")[0].title() + " " + (t["stmt_desc"].split(" ")[1].title() if " " in t["stmt_desc"] else "")
                ref_m = ref_m.strip() if ref_m.strip() else m
            ds = fd(t["date"], pick([dstyle, "long_uk" if uk else "long_us"]))
            kind = t["merchant"][3]
            s = pick(issue_texts(t["issue"], kind)).format(m=m, amt=amt_said(ti, first), d=ds)
            # v3.2 (F457/F458): channel only from an explicit statement, never for a purchase the cardholder denies making
            if t["issue"] != "not_recognized":
                if t["ttype"] == "point_of_sale" and chance(0.85):
                    cue, meth = pick(POS_CUE[kind])
                    s += cue
                    t["pos_method"] = meth
                elif t["ttype"] == "not_point_of_sale" and chance(0.85):
                    s += pick(NP_CUE[kind])
            if chance(0.85):
                s += " " + " ".join(R.sample(detail_texts(t["issue"], kind), R.choice([1, 2])))
            st_before = s
            if t["stance"] == "declined":
                s += " " + pick([f"I asked {m} for a refund and they refused.", f"{m} told me they will not refund it.",
                                 f"{m} said they would not give me my money back."])
            elif t["stance"] == "offered":
                oa = sym_amt(t["offer_amt"])
                s += " " + pick([f"{m} told me they would refund {oa}, but nothing has come through.",
                                 f"{m} agreed to refund {oa} but it has not reached my card."])
            elif t["stance"] == "no_reply":
                s += " " + pick([f"I contacted {m} about it and they never replied.", f"{m} has not answered any of my emails about it."])
            if t["stance"]:
                t["stance_text"] = s[len(st_before) + 1:]
            if t["issue"] == "refund_not_credited":
                if "agree_text" not in t:
                    ra = sym_amt(t["agree_amt"])
                    if t["agree_stated"] and t["agree_amt"] != t["amount"]:
                        t["agree_text"] = pick([f"{m} agreed to refund {ra} of it as a partial refund.",
                                                f"Their email said they would refund {ra}, not the full amount, because I kept one item."
                                                if kind == "goods" else
                                                f"Their email said they would refund {ra}, not the full amount, because of their cancellation fee."])
                    elif t["agree_stated"]:
                        t["agree_text"] = pick([f"{m} emailed me to say they would refund {ra}.",
                                                f"Their email said the refund of {ra} would appear within five working days.",
                                                f"{m} agreed on the phone to refund {ra}."])
                    else:
                        t["agree_text"] = pick(["Their email said the refund would appear within five working days.",
                                                f"{m} confirmed they would refund me, but nothing has arrived."])
                s += " " + t["agree_text"]
            t["sent"] = s
            lines.append(s)
        if not first and correction:
            ti, wrong = correction
            lines = [pick([f"Correction to my earlier message: the {txns[ti]['merchant'][0]} charge is {sym_amt(txns[ti]['amount'])}, not {sym_amt(wrong)}. I misread the statement.",
                           f"Sorry, I gave the wrong amount before. The {txns[ti]['merchant'][0]} payment was {sym_amt(txns[ti]['amount'])}.",
                           f"Update: I checked again and {txns[ti]['merchant'][0]} took {sym_amt(txns[ti]['amount'])}, not {sym_amt(wrong)} as I said."])] + \
                    ([pick(["Everything else in my first message stands.", "The other details are unchanged."])] if n_disp > 1 else [])
        elif not first:
            lines = [pick(["I am following up on my dispute.", "Just checking on the status of my claim.",
                           "I have not heard back about the charges I reported."]),
                     pick(["Is there any update?", "Please confirm you have everything you need.",
                           "The merchant still has not resolved it."])] + R.sample(lines, min(len(lines), 1))
        extra = R.sample(FILLER, R.randint(5, 9))
        # v3.2 (F458): no packaging talk without goods, no "support line" story when a merchant never replied
        if not any(x["merchant"][3] == "goods" for x in txns):
            extra = [e for e in extra if "packaging" not in e]
        if no_reply_claim or any(x.get("stance") == "no_reply" for x in txns):
            extra = [e for e in extra if "support line" not in e]
        if first:
            for t in txns:
                if t["issue"] in ("not_received", "not_as_described", "wrong_amount", "cancelled_recurring") and chance(0.5):
                    hd_m = t["date"] + dt.timedelta(days=R.randint(2, 9))
                    if hd_m < c["date"]:
                        extra.insert(0, pick([f"I raised it with {t['merchant'][0]} through their help page on {fd(hd_m, dstyle)}.",
                                              f"I first complained to {t['merchant'][0]} on {fd(hd_m, dstyle)}."]))
        if first and open_stated:
            extra.append(pick([f"For context, I only opened this account on {fd(open_date, dstyle)}.",
                               f"The account is fairly new; it was opened on {fd(open_date, dstyle)}."]))
        if first and dep_stated:
            extra.append(pick([f"My first deposit went in on {fd(dep_date, dstyle)}.",
                               f"I made the first deposit into the account on {fd(dep_date, dstyle)}."]))
        if ci == len(contact_ks) - 1 and earlier_call:
            extra.insert(0, pick([f"I first phoned your helpline about this on {fd(earlier_call, dstyle)}, but nothing seems to have been logged.",
                                  f"I already rang you on {fd(earlier_call, dstyle)} and was told it was being looked at."]))
        if no_reply_claim and ci == 0:
            extra.append(pick([f"I contacted {mname} first and they never replied.", f"{mname} has not answered any of my emails.",
                               f"I wrote to {mname} twice and heard nothing back."]))
        if not rail_in_stmt and chance(0.9):
            extra.append(f"This is on my {rail} card.")
        body = [pick(OPENERS)] + lines + extra if first else lines + extra[:3]
        texts[k] = (c, body)

    if not rail_in_stmt and not any(f"my {rail} card" in " ".join(b) for _, b in texts.values()):
        rail_val, rail_src = U, None
    elif rail_in_stmt:
        rail_val, rail_src = rail, stmt_k
    else:
        rail_val = rail
        rail_src = min(k for k, (_, b) in texts.items() if f"my {rail} card" in " ".join(b))
    if open_stated:
        acct_open = open_date.isoformat()
    if dep_stated:
        first_dep = dep_date.isoformat()

    case_ref = f"{pick(['DSP', 'CB', 'DISP', 'CLM'])}-{R.randint(2026001, 2026999)}-{pick('ABCDEFGHJK')}"
    case_ref_stated = False
    stated_open: set[int] = set()
    stated_dep: set[int] = set()
    if open_stated:
        stated_open.add(contact_ks[0])
    if dep_stated:
        stated_dep.add(contact_ks[0])
    def render_contact(k, c, body):
        nonlocal case_ref_stated, novel
        ch = c["ch"]
        d = c["date"]
        hd = fd(d, dstyle)
        closing = pick(CLOSINGS_UK if uk else CLOSINGS_US)
        email_addr = f"{name.split()[0].lower()}.{name.split()[1].lower()}@example.{pick(['com', 'net', 'org'])}"
        if ch == "email":
            fw = chance(0.3)
            t = (f"From: {name} <{email_addr}>\nTo: disputes@{bank.split()[0].lower()}.example.com\n"
                 f"Date: {fd(d, pick(['long_us', 'long_uk', 'iso', 'dash']))} {R.randint(7, 22):02d}:{R.randint(0, 59):02d}\n"
                 f"Subject: {pick(['Dispute - card ending ' + last4, 'Unauthorised and wrong charges', 'Please help - charges on my card', 'Card dispute'])}\n\n"
                 f"Hello,\n\n" + "\n\n".join(body) + f"\n\n{closing}\n{name}")
            if fw:
                noise.append("forwarded_chain")
                t = (f"---------- Forwarded message ----------\nFrom: {name} <{email_addr}>\n"
                     f"Note added when forwarding: sending again in case the first one went to junk.\n\n" + t)
            return t
        if ch == "letter":
            fax = chance(0.35)
            t = (f"{name}\n{R.randint(2, 180)} {pick(['Elm Road', 'Station Street', 'Mill Lane', 'Harbour View', 'Ashgrove Avenue'])}\n"
                 f"{pick(UK_CITIES).title() if uk else pick(US_CITIES)[0].title()}\n\n{hd}\n\nDear Sir or Madam,\n\nRe: card {mask}\n\n"
                 + "\n\n".join(body) + f"\n\n{closing}\n\n[signature] {name}")
            if fax:
                novel = True
                noise.append("ocr_fax")
                protect = [name, mask, hd] + [sym_amt(x["amount"]) for x in txns] + [x["merchant"][0] for x in txns]
                protect += re.findall(r"\b(?:\d{1,2} \w+ \d{4}|\w+ \d{1,2}, \d{4}|\d{2}/\d{2}/\d{4}|\d{2}-\w{3}-\d{4}|\d{2} \w{3} \d{4}|\d{4}-\d{2}-\d{2})\b", t)
                protect += [f"{sym}{money(correction[1])}"] if correction else []
                protect += [x[key] for x in txns for key in ("stance_text", "agree_text") if x.get(key)]
                t = (f"FAX COVER SHEET\nTo: Card Disputes Unit   Fax: {pick(['212', '617', '303'])}-555-01{R.randint(10, 99)}\n"
                     f"From: {name}   Pages: {R.randint(2, 4)} (including cover)\nHandwritten note on cover: 'urgent - 2nd time sending'\n"
                     f"--- page 2 (scanned, OCR) ---\n" + ocr(t, 0.06, protect))
            return t
        if ch == "phone":
            agent = pick(AGENTS)
            case_ref_stated = True
            acct = ""
            if agent_open:
                acct = f"Account screen: opened {fd(open_date, dstyle)}"
                stated_open.add(k)
                if agent_dep:
                    acct += f"; first deposit {fd(dep_date, dstyle)}"
                    stated_dep.add(k)
                acct += "\n"
            t = (f"CALL NOTE  |  Agent: {agent}  |  {hd} {R.randint(8, 19):02d}:{R.randint(0, 59):02d}\n"
                 f"Caller: {name} (ID&V passed: {pick(['OTP', 'security questions', 'voice ID'])})\nCase ref: {case_ref}\n{acct}\n"
                 "Summary of what the customer said:\n- " + "\n- ".join(body)
                 + f"\n\nAgent actions: {pick(['Card blocked and reissued.', 'Dispute form sent by email.', 'Advised 10 business days for an update.', 'Card left active at customer request.'])}")
            return t
        if ch == "chat":
            agent = pick(AGENTS)
            clock = dt.datetime.combine(d, dt.time(R.randint(8, 20), R.randint(0, 50)))
            def stamp():
                nonlocal clock
                s = f"[{clock:%H:%M}]"
                clock += dt.timedelta(minutes=R.randint(1, 3))
                return s
            lines = [f"{stamp()} {agent} (agent): Hi, you're through to card services. How can I help?"]
            for j, b in enumerate(body):
                lines.append(f"{stamp()} {name.split()[0]}: {b}")
                if j == 1:
                    if agent_open and chance(0.5):
                        lines.append(f"{stamp()} {agent} (agent): Thanks. I can see the account, opened on {fd(open_date, dstyle)}. Carry on.")
                        stated_open.add(k)
                    else:
                        lines.append(f"{stamp()} {agent} (agent): Thanks. I can see the account. Carry on.")
                elif j == 3:
                    lines.append(f"{stamp()} {agent} (agent): " + pick(["Understood, I'm adding that to the notes.",
                                 "Sorry you've had this trouble. Anything else I should know?", "OK, noted. Please go on."]))
            lines.append(f"{stamp()} {agent} (agent): I've logged that for the disputes team.")
            return f"Live chat transcript, {hd}\nCustomer: {name}\n\n" + "\n".join(lines)
        if ch == "web_form":
            ref = ""
            if chance(0.8):
                case_ref_stated = True
                ref = f"\n[Confirmation shown after submitting: your dispute case reference is {case_ref}]"
            return ("Online dispute form\n"
                    f"Submitted: {fd(d, 'iso')} {R.randint(0, 23):02d}:{R.randint(0, 59):02d}\nFull name: {name}\nCard: {mask}\n"
                    f"Contact email: {email_addr}\nNumber of transactions disputed: {len(txns)}\n"
                    "What happened?\n" + "\n".join(body) + ref)
        if ch == "mobile_app":
            novel = True
            return (f"[Secure message sent from the {bank} app, transcribed from a screenshot]\n"
                    f"{hd} . {R.randint(7, 22):02d}:{R.randint(0, 59):02d}\nFrom: {name}\nTopic: Something's wrong with a payment\n\n"
                    + "\n".join(body) + "\n\n[Sent from iPhone]")
        if ch == "branch":
            case_ref_stated = True
            acct = ""
            if agent_open:
                acct = f"Account opened: {fd(open_date, dstyle)}" + (f" | First deposit: {fd(dep_date, dstyle)}" if agent_dep else "") + "\n"
                stated_open.add(k)
                if agent_dep:
                    stated_dep.add(k)
            return (f"BRANCH VISIT RECORD\nBranch: {pick(UK_CITIES if uk else [c[0] for c in US_CITIES]).title()} | Date: {hd} | Staff: {pick(AGENTS)}\n"
                    f"Customer: {name} (photo ID seen)\n{acct}Case ref raised: {case_ref}\n\nCustomer's account of events:\n"
                    + "\n".join(body))
        raise ValueError(ch)

    def contact_date_str(c):
        return fd(c["date"], dstyle)

    def render_receipt(rt):
        nonlocal novel
        rn = rt["merchant"][0]
        if rt["issue"] == "cancelled_recurring":
            cd = max(rt["date"] - dt.timedelta(days=R.randint(3, 20)), open_date + dt.timedelta(days=1))
            # v3.3 (F457): the confirmation names the plan as a monthly one, as real cancellation emails do
            txt = (f"From: {rn} <no-reply@{rn.lower().replace(' ', '')}.example.net>\nSubject: Your cancellation is confirmed\n\n"
                   f"Hi {name.split()[0]}, we're sorry to see you go. Your monthly plan was cancelled on {fd(cd, dstyle)}. "
                   "You will not be charged again.\nCancellation number: CNX-" + str(R.randint(100000, 999999)))
            return ("Cancellation confirmation", fd(cd, dstyle), rn, txt)
        novel_r = chance(0.4)
        names = items_for(rt["merchant"])
        parts = split_amt(rt["amount"], R.randint(1, min(4, len(names))))
        items = list(zip(R.sample(names, len(parts)), parts))
        lines = "\n".join(f"{nm:<16}{money(p):>10}" for nm, p in items)
        pos_r = rt["ttype"] == "point_of_sale"
        where = (f"{pick(UK_CITIES).title()}" if uk else f"{pick(US_CITIES)[0].title()}") \
            if pos_r else f"{rn.lower().replace(' ', '')}.example.com"
        if pos_r:
            # v3.3: the shop's town is the one on the statement line (the pick above only keeps the RNG stream)
            where = rt["town"]
        meth = rt.get("pos_method") or pick(["contactless", "chip"])
        rt["pos_method"] = meth
        # v3.3: a receipt for a repeated charge is the receipt for the one real purchase, dated on the original charge
        rd = rt.get("orig_date", rt["date"]) if rt["issue"] == "duplicate" else rt["date"]
        title = "Receipt" if pos_r else "Order receipt"
        pay_line = f"Card {mask}  {('CONTACTLESS' if meth == 'contactless' else 'CHIP AND PIN') if pos_r else 'CARD NOT PRESENT'}\n"
        auth = R.randint(100000, 999999)
        auth_line = f"AUTH CODE {auth}   "
        # v3.3: the proof of a payment made another way shows that method, not a card payment
        if rt["issue"] == "paid_by_other_means":
            said = rt.get("sent", "")
            if "bank transfer" in said:
                title, pay_line = "Paid invoice", "PAID IN FULL BY BANK TRANSFER\n"
            elif "gift voucher" in said:
                pay_line = "PAID BY GIFT VOUCHER\n"
            else:
                pay_line = "PAID CASH\n"
            auth_line = ""
        foot = pick(["Keep this receipt for returns within 28 days.", "Thank you for your custom.",
                     "Returns accepted with proof of purchase."])
        # v3.3: return wording only on a receipt for goods
        if rt["merchant"][3] != "goods" and "eturns" in foot:
            foot = "Thank you for your custom."
        txt = (f"{rn.upper()}\n{where}\n{title}   {fd(rd, dstyle)}\n"
               f"{lines}\nTOTAL {money(rt['amount'], sym)}\n"
               f"{pay_line}"
               f"{auth_line}{'VAT included where applicable' if uk else 'Sales tax included'}\n"
               + foot + "\n")
        if novel_r:
            novel = True
            txt = "[Photo of a crumpled paper receipt, transcribed; some characters faint]\n" + ocr(txt, 0.08, [money(rt["amount"], sym), mask, fd(rd, dstyle), rn.upper()])
            noise.append("ocr_receipt")
        return ("Receipt", fd(rd, dstyle), rn, txt)

    out_docs = []
    doc_txn: dict[int, int] = {}
    for k, (typ, obj) in enumerate(docs, 1):
        if typ == "contact":
            c, body = texts[k]
            src = {"phone": "card services call centre", "chat": "web chat", "email": "customer email",
                   "letter": "customer letter (post)" , "web_form": "online banking", "mobile_app": "mobile app",
                   "branch": "branch"}[c["ch"]]
            if c["ch"] == "letter" and "FAX" in (txt := render_contact(k, c, body)):
                src = "customer letter (fax)"
            else:
                txt = render_contact(k, c, body)
            out_docs.append((CHANNEL_DOC[c["ch"]], contact_date_str(c), src, txt))
        elif typ == "statement":
            out_docs.append(("Statement extract" if layout not in ("app",) else "App screenshot transcription",
                             fd(stmt_date, dstyle) if has_stmt_date else fd(stmt_date + dt.timedelta(days=R.randint(3, 9)), dstyle),
                             "issuer statement" if layout != "app" else "customer screenshot", stmt_text))
        elif typ == "dup_statement":
            out_docs.append(("Statement extract (second copy attached)", fd(stmt_date, dstyle), "issuer statement",
                             "[Duplicate attachment: identical to the statement extract above.]\n" + stmt_text))
        elif typ == "pending":
            pt = txns[R.randrange(len(txns))]
            pend_amt = round(pt["amount"] + pick([5.0, 12.5, -3.25, 20.0]), 2)
            if pend_amt <= 0:
                pend_amt = pt["amount"] + 1
            pt["pending_amt"] = pend_amt
            pti = txns.index(pt)
            consistency.append({"field": f"transactions[{pti}].amount", "documents": sorted([stmt_k, k]),
                                "authoritative_document": stmt_k,
                                "rule": "a pending authorisation is superseded by the posted statement line"})
            pdate = pt["date"]
            txt = (f"Pending transactions (authorisations not yet posted). Amounts may change when the merchant settles.\n"
                   + table(["Auth date", "Merchant", "Amount", "Status"],
                           [[fd(pdate, dstyle), pt["stmt_desc"], money(pend_amt, sym), "PENDING"],
                            [fd(pdate + dt.timedelta(days=1), dstyle), pick(FILLER_MERCH), money(round(R.uniform(5, 60), 2), sym), "PENDING"]])
                   + "\n[Screen captured by customer before the statement was issued]")
            out_docs.append(("Pending transactions screen", fd(pdate + dt.timedelta(days=1), dstyle), "online banking", txt))
            noise.append("superseded_document")
        elif typ in ("merchant", "merchant_old"):
            # v3.2 (F458): the merchant thread runs complaint -> (earlier reply) -> reply, all after the purchase
            mkind = mtx["merchant"][3]
            q_sent = kmap.setdefault("q_sent", mtx["date"] + dt.timedelta(days=R.randint(2, 9)))
            md = q_sent + dt.timedelta(days=R.randint(3, 6)) + (dt.timedelta(days=6) if superseded_kind == "merchant" else dt.timedelta(0))
            if typ == "merchant_old":
                md = q_sent + dt.timedelta(days=R.randint(1, 3))
            msender = f"support@{mname.lower().replace(' ', '')}.example.com"
            if typ == "merchant_old":
                txt = (f"From: {mname} Customer Care <{msender}>\nTo: {name}\nDate: {fd(md, dstyle)}\n\n"
                       + pick([f"We have reviewed your request about reference {R.randint(10000, 99999)}. Unfortunately we are unable to offer a refund at this time.",
                               f"Thank you for contacting {mname}. Our records show the charge is correct, so no refund is due."])
                       + "\n\nRegards,\nCustomer Care")
                out_docs.append(("Merchant reply", fd(md, dstyle), mname, txt))
                kmap["merchant_old_k"] = k
                kmap["merchant_old_date"] = md
                continue
            if "merchant_old_date" in kmap and md <= kmap["merchant_old_date"]:
                md = kmap["merchant_old_date"] + dt.timedelta(days=2)
            if mresp == "accepted":
                core = pick([f"We are sorry for the trouble. We have issued a full refund of {sym}{money(refund)} to your card. Please allow 5-10 days.",
                             f"Good news: a refund of {sym}{money(refund)} has been approved and sent back to the card you used.",
                             f"We agree the charge was in error and will refund {sym}{money(refund)}."])
            elif mresp == "accepted_partial":
                rest = "The remainder covers the items you kept." if mkind == "goods" else \
                    "The remainder covers the part of the service that was provided."
                core = pick([f"As a goodwill gesture we will refund {sym}{money(refund)} of the {sym}{money(mtx['amount'])} you paid.",
                             f"We can offer a partial refund of {sym}{money(refund)}. {rest}"])
            elif mresp == "agreed_customer":
                core = {"goods": pick([f"We confirm that your return was received and a refund of {sym}{money(refund)} has been approved. It can take 5-10 working days to reach your card.",
                                       f"Following the return of your items, we will refund {sym}{money(refund)} to the card you used. We are sorry it has taken longer than expected."]),
                        "travel": f"We confirm your booking was cancelled and a refund of {sym}{money(refund)} has been approved. It can take 5-10 working days to reach your card.",
                        "tickets": f"As the event was cancelled, a refund of {sym}{money(refund)} has been approved to the card you used. We are sorry for the delay."
                        }[mkind]
            else:
                core = pick({"goods": ["We have looked into this and the charge is valid. Our courier confirmed delivery, so we cannot refund it.",
                                       "Our terms state that this purchase is non-refundable, so we must decline your request."],
                             "food": ["We have checked the till records and the charge is correct, so we must decline your request."],
                             "sub": ["The charge was taken under the terms of your plan before any cancellation took effect, so we must decline a refund."]}
                            .get(mkind, ["After review, we are declining the refund. The service was provided as booked.",
                                         "Our terms state that this booking is non-refundable, so we must decline your request."]))
            pre = ""
            if superseded_kind == "merchant":
                pre = pick(["This email replaces our earlier reply, which was sent in error.\n\n",
                            "Further to our previous message, we have reconsidered your case.\n\n"])
            order_no = R.randint(100000, 999999)
            names = items_for(mtx["merchant"])
            parts = split_amt(mtx["amount"], R.randint(1, min(3, len(names))))
            inames = R.sample(names, len(parts))
            olines = "\n".join(f"  {nm:<16}{sym}{money(p):>10}" for nm, p in zip(inames, parts))
            oblock = (f"Your {'order' if mtx['ttype'] == 'not_point_of_sale' else 'purchase'} details\n"
                      f"  Reference: {order_no}\n  Date: {fd(mtx['date'], dstyle)}\n{olines}\n"
                      f"  Total charged: {sym}{money(mtx['amount'])}\n")
            policy = pick(["Refunds are returned to the original payment method only. We cannot pay refunds in cash or by bank transfer.",
                           "Please keep this email for your records. Our full terms are available from the help section of our website."]
                          + (["Returns must be unused and in their original packaging, with proof of purchase."] if mkind == "goods" else []))
            quoted = (f"\n\n----- Original message -----\nFrom: {name}\nSent: {fd(q_sent, dstyle)}\n"
                      + pick(["Hello, I am writing about my recent purchase. Please could you look into it and reply to this email address.",
                              "Hi, there is a problem with the charge on my card for this purchase. Can someone get back to me?",
                              "Hello, I have tried your chat service twice. Please could someone look at my account."]))
            txt = (f"From: {mname} <{msender}>\nTo: {name}\nDate: {fd(md, pick([dstyle, 'iso']))}\n"
                   f"Subject: Re: your {pick(['order', 'booking', 'account', 'purchase'])} on {fd(mtx['date'], dstyle)}\n\n"
                   f"Dear {name.split()[0]},\n\n{pre}{core}\n\n{oblock}\n{policy}\n\n"
                   + pick(["If you have questions, reply to this email.", "Kind regards, the customer team.",
                           "We value your custom.", "Ref: CS-" + str(R.randint(10000, 99999))]) + quoted)
            if chance(0.4):
                txt = f"(Forwarded by {name} to the bank)\n\n" + txt
                noise.append("forwarded_chain")
            out_docs.append(("Merchant reply", fd(md, dstyle), mname, txt))
            if superseded_kind == "merchant":
                consistency.append({"field": f"transactions[{merch_t}].merchant_response",
                                    "documents": sorted([kmap["merchant_old_k"], k]), "authoritative_document": k,
                                    "rule": "the later merchant reply replaces the earlier one"})
                noise.append("superseded_document")
            kmap["merchant_k"] = k
            doc_txn[k] = merch_t
        elif typ in ("receipt", "receipt_extra"):
            if typ == "receipt":
                rt = txns[pick(receipt_pool)]
                out_docs.append(render_receipt(rt))
            else:
                rt = txns[extra_rt]
                out_docs.append(side_rng(81_2026_33 * 1000 + idx, render_receipt, rt))
            doc_txn[k] = txns.index(rt)
        elif typ == "merchant_extra":
            def render_merch_extra(t):
                mn = t["merchant"][0]
                sk_ = min(kk for kk in contact_ks if t["sent"] in texts[kk][1])
                hi = docs[sk_ - 1][1]["date"] - dt.timedelta(days=1)
                lo = t["date"] + dt.timedelta(days=1)
                rd = max(lo, hi - dt.timedelta(days=R.randint(0, 3)))
                amt = f"{sym}{money(t['amount'])}"
                if t["stance"] == "declined":
                    core = (f"We have reviewed your request about the charge of {amt} on {fd(t['date'], dstyle)}. "
                            "The charge is correct under our terms, so we must decline a refund.")
                else:
                    core = (f"We have reviewed your request about the charge of {amt} on {fd(t['date'], dstyle)}. "
                            f"A refund of {sym}{money(t['offer_amt'])} has been approved. It can take 5-10 working days to reach your card.")
                txt = (f"From: {mn} <customer.care@{mn.lower().replace(' ', '')}.example.net>\nTo: {name}\n"
                       f"Date: {fd(rd, dstyle)}\nSubject: Re: your request\n\nDear {name.split()[0]},\n\n{core}\n\n"
                       "Kind regards, the customer team.\n")
                return ("Merchant reply", fd(rd, dstyle), mn, txt)
            out_docs.append(side_rng(81_2026_33 * 1000 + 500 + idx, render_merch_extra, txns[extra_mt]))
            kmap["merchant_extra_k"] = k
            doc_txn[k] = extra_mt
        elif typ == "ack":
            ad = min(c["date"] for c in contacts) + dt.timedelta(days=R.randint(1, 3))
            case_ref_stated = True
            nt = len(txns)
            txt = (f"{bank}\nCard Disputes Team\n\n{fd(ad, dstyle)}\n\nDear {pick(['Mr', 'Ms', 'Mx'])} {name.split()[1]},\n\n"
                   f"Your reference: {case_ref}\n\n"
                   f"Thank you for telling us about {'the payment' if nt == 1 else f'the {nt} payments'} you do not agree with on your card ending {last4}. "
                   "We have opened a dispute case and a member of the team will review it.\n\n"
                   "What happens next\n"
                   "- We may ask you for more information, such as receipts or emails from the merchant. Please keep any correspondence.\n"
                   "- We will write to you again when we have an update. Please quote your reference if you contact us.\n"
                   "- If you notice any other payments you do not recognise, tell us straight away.\n\n"
                   "This letter does not mean the dispute has been decided.\n\nYours sincerely,\nCard Disputes Team")
            out_docs.append(("Acknowledgement letter from the bank", fd(ad, dstyle), "issuer disputes team", txt))

    # notice date
    cont_first_k = None
    first_c = min(contacts, key=lambda c: c["date"])
    for k in contact_ks:
        if texts[k][0] is first_c:
            cont_first_k = k
    if earlier_call:
        notice_val, notice_src, chan_val = earlier_call.isoformat(), contact_ks[-1], "phone"
    else:
        notice_val, notice_src, chan_val = first_c["date"].isoformat(), cont_first_k, first_c["ch"]

    # amount correction consistency
    if correction:
        ti, wrong = correction
        consistency.append({"field": f"transactions[{ti}].amount", "documents": sorted({contact_ks[0], stmt_k}),
                            "authoritative_document": stmt_k,
                            "rule": "the statement extract wins over an amount stated by the cardholder"})
        noise.append("amount_corrected_in_later_contact")

    # transactions gold
    tx_gold = []
    for ti, t in enumerate(txns):
        mr, rf, mr_src, rf_src = U, U, None, None
        if t["issue"] == "refund_not_credited":
            # the cardholder reports that the merchant agreed to refund; lowest contact that says so
            ck = min(k for k in contact_ks if t["agree_text"] in " ".join(texts[k][1]))
            mr, mr_src = "accepted", ck
            if t["agree_stated"]:
                rf, rf_src = a2(t["agree_amt"]), ck
        if merch_doc and ti == merch_t:
            # a merchant email wins over what the cardholder says the merchant did
            mk = kmap["merchant_k"]
            if rf != U and refund is not None and a2(refund) != rf:
                consistency.append({"field": f"transactions[{ti}].refund_amount", "documents": sorted([rf_src, mk]),
                                    "authoritative_document": mk,
                                    "rule": "a merchant email wins over what the cardholder says the merchant did"})
                noise.append("refund_amount_conflict")
            mr, mr_src = mresp_val, mk
            rf, rf_src = (a2(refund), mk) if refund is not None else (U, None)
        elif no_reply_claim and ti == merch_t:
            mr, mr_src = "no_response", contact_ks[0]
        elif t.get("stance"):
            sk = min(k for k in contact_ks if t["sent"] in texts[k][1])
            if t["stance"] == "declined":
                mr, mr_src = "declined", sk
            elif t["stance"] == "no_reply":
                mr, mr_src = "no_response", sk
            else:
                mr, mr_src = "accepted", sk
                rf, rf_src = a2(t["offer_amt"]), sk
            if extra_mt == ti:
                # v3.3: the attached merchant email states the same response; a merchant email is the source
                mr_src = kmap["merchant_extra_k"]
                if rf != U:
                    rf_src = kmap["merchant_extra_k"]
        # transaction type: only an explicit statement of the channel counts (a merchant domain or a
        # descriptor does not establish card presence); lowest document that states it
        cues_pos = ["in-store purchase", "at the counter", "chip and PIN", "tapped my card", "CONTACTLESS", "CHIP AND PIN",
                    "at the reception desk", "at the till"]
        cues_np = ["online order", "through their website", "card-on-file", "CARD NOT PRESENT", "membership", "subscription",
                   "renewal", "booked online", "booked it online", "ordered it online", "over the phone",
                   "Monthly plan", "monthly plan"]
        # v3.3 (F457): a statement description that names the charge as recurring, a subscription, a
        # membership or an online sale states the channel (a domain alone still does not)
        desc_np = t["ttype"] == "not_point_of_sale" and RECUR_DESC.search(t["stmt_desc"]) is not None
        cands = []
        for k, (typ, _o) in enumerate(docs, 1):
            txt = out_docs[k - 1][3]
            if typ in ("statement", "dup_statement", "pending"):
                if (has_type and typ != "pending") or (desc_np and (typ != "pending" or t["stmt_desc"] in txt)):
                    cands.append(k)
                continue
            if typ == "contact":
                # only the cardholder's own account of this transaction
                seg = " ".join(b for b in texts[k][1] if b == t["sent"])
            elif typ in ("receipt", "receipt_extra", "merchant", "merchant_extra") and doc_txn.get(k) == ti:
                seg = txt
            else:
                continue
            if any(c in seg for c in (cues_pos if t["ttype"] == "point_of_sale" else cues_np)):
                cands.append(k)
            if any(c in seg for c in (cues_np if t["ttype"] == "point_of_sale" else cues_pos)):
                raise AssertionError("contradictory transaction type cue")
        tt_val, tt_src = (t["ttype"], min(cands)) if cands else (U, None)
        tx_gold.append({
            "transaction_date": V(t["date"].isoformat(), stmt_k),
            "posting_date": V(t["post"].isoformat() if has_post else U, stmt_k),
            "amount": V(a2(t["amount"]), stmt_k),
            "currency": V(cur, stmt_k),
            "merchant_as_on_statement": V(t["stmt_desc"], stmt_k),
            "transaction_type": {"value": tt_val, "source_document": tt_src},
            "claimed_issue": V(t["issue"], min(k for k in contact_ks if any(t["merchant"][0] in s or t["stmt_desc"].split()[0].title() in s for s in texts[k][1])) if any(any(t["merchant"][0] in s or t["stmt_desc"].split()[0].title() in s for s in texts[k][1]) for k in contact_ks) else contact_ks[0]),
            "merchant_response": {"value": mr, "source_document": mr_src},
            "refund_amount": {"value": rf, "source_document": rf_src},
        })
    # currency: statement shows symbol or column; make sure the code is recoverable
    case_ref_val = case_ref if case_ref_stated else U
    case_ref_src = None
    texts_full = [d[3] for d in out_docs]
    if case_ref_stated:
        case_ref_src = min(k for k, t in enumerate(texts_full, 1) if case_ref in t)
    if cur not in out_docs[stmt_k - 1][3]:
        # add currency code to the statement extract header line
        i = stmt_k - 1
        t = out_docs[i]
        out_docs[i] = (t[0], t[1], t[2], t[3].replace("\n", f"\nCurrency: {cur}\n", 1))
    if rail_val != U and rail_src == stmt_k and rail not in out_docs[stmt_k - 1][3].lower():
        rail_val, rail_src = U, None
    target = {
        "cardholder_name": V(name, stmt_k),
        "card_last4": V(last4, stmt_k),
        "card_rail": {"value": rail_val, "source_document": rail_src},
        "statement_date": V(stmt_date_val, stmt_k),
        "account_opening_date": V(open_date.isoformat(), min(stated_open)) if stated_open else V(U, None),
        "first_deposit_date": V(dep_date.isoformat(), min(stated_dep)) if stated_dep else V(U, None),
        "notice_channel": V(chan_val, notice_src),
        "notice_date": V(notice_val, notice_src),
        "case_reference": {"value": case_ref_val, "source_document": case_ref_src},
        "transactions": tx_gold,
        "consistency": consistency,
    }
    n = len(out_docs)
    packet = "\n\n".join(header(k, n, *d[:3]) + "\n" + d[3] for k, d in enumerate(out_docs, 1))
    renderer = {"classic": "statement_table", "uk_bank": "statement_table", "type_col": "statement_table",
                "app": "app_screenshot", "sheet": "spreadsheet_paste"}[layout]
    if any(c["ch"] == "letter" for c in contacts) and "FAX COVER" in packet:
        renderer = "fax_ocr"
    if novel:
        pass
    return {"subtask": "dispute", "renderer": renderer, "difficulty": diff, "input": packet, "target": target,
            "meta": {"locale": loc, "channels": sorted({c["ch"] for c in contacts}), "documents": n,
                     "novel_layout": novel, "noise": sorted(set(noise)),
                     "superseded": superseded_kind is not None, "not_human_gold": True}}


# ================================================================= SETTLEMENT
BANKS = ["QZXB", "VLMR", "TRYQ", "KWPN", "ZBLE", "HXRA", "MFTO", "PLQV", "YNDR", "GQSE"]
CSDS = [("CSDXGB2L", "GB"), ("CSDQDEFF", "DE"), ("CSDZFRPP", "FR"), ("CSDYBEBB", "BE"), ("CSDWUS33", "US")]
SECURITIES = ["Halden Energy 4.125% 2031", "Corvane Holdings ord shares", "Tessaly Rail 2.75% 2029",
              "Brightmoor plc ord", "Ostrava Utilities 3.5% 2033", "Kelpie Logistics AG", "Novaro Foods SA",
              "Calloway Water 5% 2030", "Pentland Insurance ord", "Ilsworth Mining plc"]
REASONS = {
    "unmatched": ["CMIS", "DDAT", "DQUA", "DMON", "DEPT", "ICAG", "DSEC"],
    "pending": ["LACK", "CLAC", "MONY", "CYCL", "FUTU", "LINK", "PRCY"],
    "failed": ["LACK", "CLAC", "MONY", "BYIY"],
    "partially_settled": ["LACK", "CLAC"],
}
REASON_NARR = {
    "CMIS": "counterparty instruction not found", "DDAT": "settlement date differs from counterparty",
    "DQUA": "quantity differs from counterparty", "DMON": "settlement amount differs", "DEPT": "place of settlement differs",
    "ICAG": "agent details incorrect", "DSEC": "security code differs", "LACK": "insufficient securities in account",
    "CLAC": "counterparty short of securities", "MONY": "insufficient cash", "CYCL": "awaiting next settlement cycle",
    "FUTU": "awaiting intended settlement date", "LINK": "linked transaction pending", "PRCY": "counterparty on hold",
    "BYIY": "buy-in procedure started", "PART": "partial settlement",
}
STATUS_MT = {"acknowledged": ("IPRC", "PACK"), "matched": ("MTCH", "MACH"), "unmatched": ("MTCH", "NMAT"),
             "pending": ("SETT", "PEND"), "failed": ("SETT", "PENF"), "partially_settled": ("SETT", "PEND"),
             "cancelled": ("CPRC", "CAND")}


def isin() -> str:
    pre = pick(["XS", "US", "GB", "DE", "FR"])
    body = "".join(R.choice("0123456789") for _ in range(9)) if pre in ("XS", "US") else \
        "".join(R.choice("0123456789ABCDEFGHJK") for _ in range(9))
    return pre + body + str(R.randint(0, 9))


def bic() -> str:
    return pick(BANKS) + pick(["GB", "DE", "FR", "NL", "LU", "US", "IE"]) + pick(["2L", "FF", "PP", "22", "33", "2X"]) + pick(["", "", "XXX"])


def settlement_item(idx: int, diff: str) -> dict:
    loc = pick(["UK", "EU", "US"])
    cur = {"UK": pick(["GBP", "EUR"]), "EU": "EUR", "US": "USD"}[loc]
    noise: list[str] = []
    novel = False
    consistency = []
    ref = pick([f"INS-{R.randint(100000, 999999)}", f"CLT/2026/{R.randint(10000, 99999)}", f"TRD{R.randint(1000, 9999)}-{pick('ABCDE')}{R.randint(10, 99)}"])
    safe = pick([f"SAFE-{R.randint(10000, 99999)}", f"{R.randint(100, 999)}-{R.randint(10000, 99999)}-C", f"CUST{R.randint(10000, 99999)}"])
    sec_isin = isin()
    sec_name = pick(SECURITIES)
    bond = "%" in sec_name
    qty = R.choice([50000, 100000, 250000, 400000, 1000000, 2500000]) if bond else R.randint(5, 400) * 100
    price = R.uniform(0.92, 1.08) if bond else R.uniform(4, 180)
    cash = round(qty * price, 2)
    stype = pick(["DVP", "RVP", "DVP", "RVP", "DFP", "RFP"]) if chance(0.15) else pick(["DVP", "RVP"])
    if stype in ("DFP", "RFP"):
        cash_val = U
    else:
        cash_val = a2(cash)
    trade = dt.date(2026, R.randint(1, 11), R.randint(1, 26))
    isd = trade + dt.timedelta(days=pick([1, 2, 2, 3]))
    cpty = bic()
    pset = pick(CSDS)[0]

    # scenario
    partial = chance(0.26)
    cancel_resend = diff in ("adversarial", "ambiguous") and chance(0.45)
    duplicate = diff in ("noisy", "adversarial") and chance(0.55)
    desk_chat = chance(0.40)
    scen = []
    t0 = dt.datetime.combine(isd - dt.timedelta(days=pick([1, 2])), dt.time(R.randint(7, 16), R.randint(0, 59), R.randint(0, 59)))
    def nxt(t, hours=(1, 20)):
        return t + dt.timedelta(hours=R.randint(*hours), minutes=R.randint(0, 59), seconds=R.randint(0, 59))
    t = t0
    path = []
    if chance(0.2):
        path.append(("acknowledged", []))
    if chance(0.3):
        path.append(("unmatched", R.sample(REASONS["unmatched"], R.choice([1, 1, 2]))))
    path.append(("matched", []))
    last = pick(["pending", "failed", "settled", "pending", "settled"])
    if partial:
        path.append(("pending", R.sample(REASONS["pending"][:3], R.choice([1, 2]))))
        path.append(("partially_settled", ["PART"] + R.sample(REASONS["partially_settled"], 1)))
        if chance(0.35):
            path.append(("settled", []))
    else:
        if last in ("pending", "failed"):
            path.append((last, R.sample(REASONS[last], R.choice([1, 1, 2, 3]))))
            if chance(0.3):
                path.append(("failed" if last == "pending" else "pending", R.sample(REASONS["failed"], R.choice([1, 2]))))
        elif last == "settled":
            if chance(0.4):
                path.append(("pending", R.sample(REASONS["pending"], R.choice([1, 2]))))
            path.append(("settled", []))
    while len(path) > 6:
        path.pop(1)
    # ensure 2..6 advices
    if len(path) < 2:
        path.insert(0, ("acknowledged", []))
    timeline = []
    for st, rs in path:
        t = nxt(t, (1, 9))
        timeline.append({"status": st, "reasons": rs, "ts": t})
    settled_q = remaining_q = settled_c = remaining_c = None
    for e in timeline:
        if e["status"] == "partially_settled":
            sq = int(qty * pick([0.4, 0.5, 0.6, 0.25, 0.75]) // 100 * 100) if not bond else int(qty * pick([0.4, 0.5, 0.6]))
            e["sq"], e["rq"] = sq, qty - sq
            if cash_val != U:
                e["sc"] = round(cash * sq / qty, 2)
                e["rc"] = round(cash - e["sc"], 2)
        if e["status"] == "settled":
            e["sq"], e["rq"] = qty, 0
            if cash_val != U:
                e["sc"], e["rc"] = cash, 0.0
    old_ref = None
    if cancel_resend:
        old_ref = ref
        ref = ref + pick(["-R", "B", "/2", "-RS"])
        noise.append("cancelled_and_resent_instruction")

    # build documents
    docs = []  # (kind, payload)
    docs.append(("instruction", {"ref": ref}))
    if cancel_resend:
        docs.insert(0, ("instruction_old", None))
    old_qty = qty + pick([10000, 5000, -5000, 100]) if not bond else qty + 50000
    for e in timeline:
        e["fmt"] = pick(["mt", "xml"])
        docs.append(("advice", e))
    if cancel_resend:
        ct = t0 - dt.timedelta(hours=R.randint(1, 5))
        docs.insert(1, ("old_advice", {"status": "unmatched", "reasons": ["DQUA"], "ts": ct - dt.timedelta(hours=2), "fmt": "mt"}))
        docs.insert(2, ("old_advice", {"status": "cancelled", "reasons": [], "ts": ct, "fmt": pick(["mt", "xml"])}))
    if duplicate:
        adv = [d for d in docs if d[0] == "advice"]
        dupof = pick(adv)[1]
        docs.append(("dup_advice", dupof))
    if desk_chat:
        docs.append(("chat", None))
    # out-of-order: shuffle advices but keep instruction first-ish
    if diff in ("noisy", "adversarial", "ambiguous") or chance(0.3):
        head = [d for d in docs if d[0] in ("instruction", "instruction_old")]
        rest = [d for d in docs if d[0] not in ("instruction", "instruction_old")]
        R.shuffle(rest)
        docs = head + rest
        noise.append("out_of_order_messages")
    # cap at 8 docs total (2-6 advices plus instruction and chat)
    while len(docs) > 8:
        for j in range(len(docs) - 1, -1, -1):
            if docs[j][0] == "chat":
                docs.pop(j)
                desk_chat = False
                break
        else:
            break
    seme_of = {}
    for e in timeline:
        e["seme"] = f"{pick(['ST', 'SA', 'CS'])}{R.randint(100000, 999999)}"

    n = len(docs)
    k_of_adv = {}
    out_docs = []
    dstyle = pick(["iso", "dash", "short"])
    instr_layout = pick(["kv", "table", "email", "oms", "csv"])
    if instr_layout in ("oms", "csv"):
        novel = True
    chat_wrong = desk_chat and chance(0.5)

    def sdate(d):
        return fd(d, dstyle)

    def mt548(e, rela, dup=False):
        q, s = STATUS_MT.get(e["status"], ("SETT", "PEND"))
        lines = [":16R:GENL", f":20C::SEME//{e.get('seme', 'X' + str(R.randint(1000, 9999)))}", ":23G:INST" if not dup else ":23G:INST",
                 f":98A::PREP//{fd(e['ts'].date(), 'compact')}", ":16R:LINK", f":20C::RELA//{rela}", ":16S:LINK"]
        if e["status"] == "settled":
            lines += [":16R:STAT", ":25D::SETT//SETT", ":16S:STAT"]
        else:
            if e["status"] in ("pending", "failed", "partially_settled") and chance(0.25):
                lines += [":16R:STAT", ":25D::MTCH//MACH", ":16S:STAT"]
            lines += [":16R:STAT", f":25D::{q}//{s}"]
            for rc in e["reasons"]:
                lines += [":16R:REAS", f":24B::{s}//{rc}"] + ([f":70D::REAS//{REASON_NARR[rc].upper()}"] if chance(0.4) else []) + [":16S:REAS"]
            lines += [":16S:STAT"]
        lines += [":16S:GENL", ":16R:TRADDET", f":98A::SETT//{fd(isd, 'compact')}", f":98A::TRAD//{fd(trade, 'compact')}",
                  f":35B:ISIN {sec_isin}", f"/{sec_name.upper()[:30]}", ":16S:TRADDET",
                  f":36B::SETT//{'FAMT' if bond else 'UNIT'}/{qty if e.get('old') is None else old_qty},"]
        if "sq" in e and e["status"] == "partially_settled":
            lines += [f":36B::PSTT//{'FAMT' if bond else 'UNIT'}/{e['sq']},", f":36B::RSTT//{'FAMT' if bond else 'UNIT'}/{e['rq']},"]
            if "sc" in e:
                lines += [f":19A::PSTT//{cur}{a2(e['sc']).replace('.', ',')}", f":19A::RSTT//{cur}{a2(e['rc']).replace('.', ',')}"]
        if e["status"] == "settled" and "sq" in e:
            lines += [f":36B::ESTT//{'FAMT' if bond else 'UNIT'}/{e['sq']},", f":36B::RSTT//{'FAMT' if bond else 'UNIT'}/0,"]
            if "sc" in e:
                lines += [f":19A::ESTT//{cur}{a2(e['sc']).replace('.', ',')}", f":19A::RSTT//{cur}0,00"]
        lines += [":16R:SETDET", f":22F::SETR//TRAD", ":16R:SETPRTY", f":95P::PSET//{pset}", ":16S:SETPRTY",
                  ":16R:SETPRTY", f":95P::{'REAG' if stype in ('DVP', 'DFP') else 'DEAG'}//{cpty}", ":16S:SETPRTY"]
        if cash_val != U:
            lines += [":16R:AMT", f":19A::SETT//{cur}{a2(cash).replace('.', ',')}", ":16S:AMT"]
        lines += [":16S:SETDET"]
        gw = f"Gateway receipt time: {fd(e['ts'].date(), dstyle)} {e['ts'].strftime('%H:%M:%S')} UTC"
        title = "MT548-style status advice" + (" (PDE: possible duplicate emission)" if dup else "")
        return f"{title}\nSender: {pick(BANKS)}GB2LXXX   Receiver: {pick(BANKS)}LU22XXX\n{gw}\n" + "\n".join(lines)

    def sese(e, rela, dup=False):
        ts = e["ts"].strftime("%Y-%m-%dT%H:%M:%S")
        st = e["status"]
        if st == "settled":
            stat = "    <SttlmSts><Sttld/></SttlmSts>"
        elif st == "acknowledged":
            stat = "    <PrcgSts><AckdAccptd><NoSpcfdRsn>NORE</NoSpcfdRsn></AckdAccptd></PrcgSts>"
        elif st == "matched":
            stat = "    <MtchgSts><Mtchd><NoSpcfdRsn>NORE</NoSpcfdRsn></Mtchd></MtchgSts>"
        elif st == "cancelled":
            stat = "    <CxlSts><Canc><NoSpcfdRsn>NORE</NoSpcfdRsn></Canc></CxlSts>"
        else:
            tag = {"unmatched": "MtchgSts><Umtchd", "pending": "SttlmSts><Pdg", "failed": "SttlmSts><Flng",
                   "partially_settled": "SttlmSts><Pdg"}[st]
            open_t = "<" + tag.replace("><", "><") + ">"
            inner = "".join(f"<Rsn><Cd><Cd>{rc}</Cd></Cd><AddtlRsnInf>{REASON_NARR[rc]}</AddtlRsnInf></Rsn>" for rc in e["reasons"])
            a, b = tag.split("><")
            stat = f"    <{a}><{b}>{inner}</{b}></{a}>"
            if st in ("pending", "failed", "partially_settled") and chance(0.4):
                stat = "    <MtchgSts><Mtchd><NoSpcfdRsn>NORE</NoSpcfdRsn></Mtchd></MtchgSts>\n" + stat
        qtag = "FaceAmt" if bond else "Unit"
        extra = ""
        if "sq" in e and st == "partially_settled":
            extra = (f"\n    <PrtlSttlm><SttldQty><{qtag}>{e['sq']}</{qtag}></SttldQty><RmngQty><{qtag}>{e['rq']}</{qtag}></RmngQty>"
                     + (f"<SttldAmt Ccy=\"{cur}\">{a2(e['sc'])}</SttldAmt><RmngAmt Ccy=\"{cur}\">{a2(e['rc'])}</RmngAmt>" if "sc" in e else "")
                     + "</PrtlSttlm>")
        if st == "settled" and "sq" in e:
            extra = f"\n    <SttldQty><{qtag}>{e['sq']}</{qtag}></SttldQty><RmngQty><{qtag}>0</{qtag}></RmngQty>" + (f"<SttldAmt Ccy=\"{cur}\">{a2(e['sc'])}</SttldAmt><RmngAmt Ccy=\"{cur}\">0.00</RmngAmt>" if "sc" in e else "")
        amt = f"\n      <SttlmAmt><Amt Ccy=\"{cur}\">{a2(cash)}</Amt></SttlmAmt>" if cash_val != U else ""
        q = qty if e.get("old") is None else old_qty
        return (f"sese.024-style status advice{' (copy, possible duplicate)' if dup else ''}\n"
                f"<AppHdr><BizMsgIdr>{e.get('seme', 'X')}</BizMsgIdr><CreDt>{ts}Z</CreDt></AppHdr>\n"
                f"<SctiesSttlmTxStsAdvc>\n  <TxId><AcctOwnrTxId>{rela}</AcctOwnrTxId></TxId>\n{stat}{extra}\n"
                f"  <TxDtls>\n      <FinInstrmId><ISIN>{sec_isin}</ISIN></FinInstrmId>\n"
                f"      <SttlmQty><Qty><{qtag}>{q}</{qtag}></Qty></SttlmQty>{amt}\n"
                f"      <TradDt>{trade.isoformat()}</TradDt><SttlmDt>{isd.isoformat()}</SttlmDt>\n"
                f"      <SfkpgAcct><Id>{safe}</Id></SfkpgAcct>\n"
                f"      <PlcOfSttlm><Id><AnyBIC>{pset}</AnyBIC></Id></PlcOfSttlm>\n"
                f"      <CtrPty><AnyBIC>{cpty}</AnyBIC></CtrPty>\n  </TxDtls>\n</SctiesSttlmTxStsAdvc>")

    stype_word = {"DVP": "Deliver against payment", "RVP": "Receive against payment", "DFP": "Deliver free of payment",
                  "RFP": "Receive free of payment"}

    def instruction_text(r, q, old=False):
        fields = [("Our reference", r), ("Safekeeping account", safe), ("Type", f"{stype_word[stype]} ({stype})"),
                  ("ISIN", sec_isin), ("Security", sec_name), (f"{'Nominal' if bond else 'Quantity'}", f"{q:,}"),
                  ("Trade date", sdate(trade)), ("Intended settlement date", sdate(isd)),
                  ("Settlement amount", f"{cur} {money(cash)}" if cash_val != U else "n/a (free of payment)"),
                  ("Counterparty agent BIC", cpty), ("Place of settlement", pset)]
        note = ("\nSTATUS: CANCELLED by instructing party. Replaced by a corrected instruction." if old else "")
        if old:
            pass
        if instr_layout == "kv":
            return "SETTLEMENT INSTRUCTION SUMMARY\n" + "\n".join(f"{a}: {b}" for a, b in fields) + note
        if instr_layout == "table":
            return "Instruction as booked in the settlement system\n" + table(["Field", "Value"], [[a, b] for a, b in fields]) + note
        if instr_layout == "email":
            who = f"{pick(FIRST)} {pick(LAST)}"
            return (f"From: {who} <{who.split()[0].lower()}@{pick(['fundco', 'alderam', 'westgatecap'])}.example.com>\n"
                    f"To: settlements@custodian.example.net\nSubject: {'Cancel and replace ' if old else ''}instruction {r}\n\n"
                    f"Please {('deliver' if stype[0] == 'D' else 'receive')} as follows:\n" + "\n".join(f"  {a}: {b}" for a, b in fields)
                    + note + f"\n\nThanks,\n{who}\nOperations, 555-01{R.randint(10, 99)} ext 4")
        if instr_layout == "oms":
            return ("[Screenshot transcription: order management system, 'Allocation detail' window]\n"
                    + "  ".join(f"[{a}] {b}" for a, b in fields[:6]) + "\n" + "  ".join(f"[{a}] {b}" for a, b in fields[6:])
                    + note + "\n[Buttons: Amend | Cancel | Release]")
        return ("CSV export from the trade blotter (header row first)\n"
                + ",".join(a.lower().replace(" ", "_") for a, _ in fields) + "\n"
                + ",".join(f'"{b}"' if "," in b else b for _, b in fields) + note)

    for k, (kind, p) in enumerate(docs, 1):
        if kind == "instruction":
            out_docs.append(("Instruction summary" if not cancel_resend else "Instruction summary (re-sent)", sdate(trade),
                             "client instruction", instruction_text(ref, qty)))
            instr_k = k
        elif kind == "instruction_old":
            out_docs.append(("Instruction summary (original)", sdate(trade), "client instruction",
                             instruction_text(old_ref, old_qty, old=True)))
            old_k = k
        elif kind in ("advice", "old_advice", "dup_advice"):
            e = dict(p)
            rela = ref
            if kind == "old_advice":
                e["old"] = True
                e["seme"] = f"OX{R.randint(100000, 999999)}"
                rela = old_ref
            if kind == "dup_advice":
                noise.append("duplicate_advice")
            fmt = e["fmt"]
            txt = mt548(e, rela, kind == "dup_advice") if fmt == "mt" else sese(e, rela, kind == "dup_advice")
            if kind == "advice":
                k_of_adv[id(p)] = k
            elif kind == "dup_advice":
                k_of_adv.setdefault(("dup", id(p)), k)
            out_docs.append(("Status advice" if fmt == "mt" else "Status advice (XML)", fd(e["ts"].date(), dstyle),
                             f"{'custodian network' if fmt == 'mt' else 'CSD gateway'}", txt))
        elif kind == "chat":
            who1, who2 = f"{pick(FIRST)} {pick(LAST)}", f"{pick(FIRST)} {pick(LAST)}"
            wrong_isd = isd + dt.timedelta(days=1)
            lines = [f"[{R.randint(7, 9):02d}:{R.randint(10, 59)}] {who1} (Settlements): morning, any news on {ref}? {pick(['client is chasing', 'it is on the fails report', 'treasury asking about the cash'])}",
                     f"[{R.randint(10, 11)}:{R.randint(10, 59)}] {who2} (Desk): {pick(['cpty says they are short, expecting stock later', 'we are on it, agent confirmed they have our side', 'looks like a cash issue at their end'])}",
                     f"[{R.randint(11, 12)}:{R.randint(10, 59)}] {who1} (Settlements): " + (f"ok. just to confirm ISD is {sdate(wrong_isd)}?" if chat_wrong else pick(["ok, will check the next advice", "thanks, will watch the partial", "noted"])),
                     f"[{R.randint(12, 13)}:{R.randint(10, 59)}] {who2} (Desk): " + (pick(["yes I think so", "think so, will double check"]) if chat_wrong else pick(["cheers", "ping me if it fails again", "👍"]))]
            out_docs.append(("Desk chat", fd(isd, dstyle), "internal chat", "\n".join(lines)))
            if chat_wrong:
                consistency.append({"field": "intended_settlement_date", "documents": sorted([instr_k if 'instr_k' in dir() else 1, k]),
                                    "authoritative_document": None, "rule": "the instruction summary wins over desk chat"})
                chat_k = k
    # fix chat consistency instr_k
    for c in consistency:
        if c["field"] == "intended_settlement_date":
            c["documents"] = sorted({instr_k, chat_k})
            c["authoritative_document"] = instr_k
    if cancel_resend:
        consistency.append({"field": "instruction_reference", "documents": sorted([old_k, instr_k]),
                            "authoritative_document": instr_k, "rule": "a cancelled instruction is replaced by its re-sent instruction"})
        consistency.append({"field": "quantity", "documents": sorted([old_k, instr_k]),
                            "authoritative_document": instr_k, "rule": "a cancelled instruction is replaced by its re-sent instruction"})
        noise.append("superseded_document")

    tl_gold = []
    for e in sorted(timeline, key=lambda x: x["ts"]):
        k = k_of_adv[id(e)]
        dk = k_of_adv.get(("dup", id(e)))
        if dk is not None and dk < k:
            k = dk
        tl_gold.append({"status": e["status"], "reason_codes": list(e["reasons"]),
                        "timestamp": e["ts"].strftime("%Y-%m-%dT%H:%M:%S"), "source_document": k})
    latest = tl_gold[-1]
    sq = rq = sc = rc = U
    sqk = None
    for e in sorted(timeline, key=lambda x: x["ts"]):
        if "sq" in e:
            sq, rq = str(e["sq"]), str(e["rq"])
            sc = a2(e["sc"]) if "sc" in e else U
            rc = a2(e["rc"]) if "rc" in e else U
            sqk = k_of_adv[id(e)]
            dk = k_of_adv.get(("dup", id(e)))
            if dk is not None and dk < sqk:
                sqk = dk
    target = {
        "instruction_reference": V(ref, instr_k),
        "safekeeping_account": V(safe, instr_k),
        "isin": V(sec_isin, instr_k),
        "settlement_type": V(stype, instr_k),
        "quantity": V(str(qty), instr_k),
        "settlement_amount": V(cash_val, instr_k),
        "currency": V(cur if cash_val != U else U, instr_k),
        "trade_date": V(trade.isoformat(), instr_k),
        "intended_settlement_date": V(isd.isoformat(), instr_k),
        "counterparty_bic": V(cpty, instr_k),
        "place_of_settlement": V(pset, instr_k),
        "status_timeline": tl_gold,
        "latest_status": {"value": latest["status"], "source_document": latest["source_document"]},
        "settled_quantity": {"value": sq, "source_document": sqk if sq != U else None},
        "remaining_quantity": {"value": rq, "source_document": sqk if rq != U else None},
        "settled_amount": {"value": sc, "source_document": sqk if sc != U else None},
        "remaining_amount": {"value": rc, "source_document": sqk if rc != U else None},
        "consistency": consistency,
    }
    packet = "\n\n".join(header(k, n, *d[:3]) + "\n" + d[3] for k, d in enumerate(out_docs, 1))
    renderer = {"kv": "swift_xml_mix", "table": "swift_xml_mix", "email": "email_plus_messages", "oms": "oms_screenshot",
                "csv": "blotter_csv"}[instr_layout]
    return {"subtask": "settlement", "renderer": renderer, "difficulty": diff, "input": packet, "target": target,
            "meta": {"locale": loc, "channels": sorted({"swift" if p.get("fmt") == "mt" else "xml" for kd, p in docs if kd in ("advice",)} | ({"chat"} if desk_chat else set()) | {instr_layout}),
                     "documents": n, "novel_layout": novel, "noise": sorted(set(noise)), "superseded": cancel_resend,
                     "partial": partial, "not_human_gold": True}}


# ================================================================= DESCRIPTORS
D_MERCH = [("BLUE HERON CAFE", "Blue Heron Cafe", "food"), ("GREENLEAF SUPPLY CO", "Greenleaf Supply Co", "retail"),
           ("KESTREL FITNESS", "Kestrel Fitness", "gym"), ("SALTMARSH OUTFITTERS", "Saltmarsh Outfitters", "retail"),
           ("LUMEN STREAMING", "Lumen Streaming", "sub"), ("COPPERPOT KITCHENWARE", "Copperpot Kitchenware", "retail"),
           ("TALLGRASS INN", "Tallgrass Inn", "hotel"), ("FERNHILL GARDEN CENTRE", "Fernhill Garden Centre", "retail"),
           ("MOSSGATE PHARMACY", "Mossgate Pharmacy", "retail"), ("PINECREST SOFTWARE", "Pinecrest Software", "sub"),
           ("DRIFTWOOD BOOKS", "Driftwood Books", "retail"), ("RIVERSTONE TACOS", "Riverstone Tacos", "food"),
           ("HOLLOWAY BREWING", "Holloway Brewing", "food"), ("ORCHARD LANE FLORIST", "Orchard Lane Florist", "retail"),
           ("NIMBUS CLOUD BACKUP", "Nimbus Cloud Backup", "sub"), ("CEDAR & SAGE DELI", "Cedar & Sage Deli", "food"),
           ("WAVECREST MOBILE", "Wavecrest Mobile", "sub"), ("PEBBLE BEACH SURF", "Pebble Beach Surf", "retail"),
           ("MARIGOLD NOODLE BAR", "Marigold Noodle Bar", "food"), ("BRAMBLEWOOD CRAFTS", "Bramblewood Crafts", "retail")]


def descriptor_item(idx: int, diff: str) -> dict:
    variant = ["payfac", "marketplace", "truncated", "phone_mid", "foreign", "plain_store", "recurring", "online_url",
               "atm", "payfac_city", "foreign_uk", "log_line", "table"][idx % 13]
    raw, disp, kind = pick(D_MERCH)
    agg = "none"
    city = state = country = phone = url = store = U
    channel = U
    dtype = "direct"
    novel = False
    loc = "US"
    noise = []
    uc, ust, uac = pick(US_CITIES)
    ph = f"{uac}-555-01{R.randint(10, 99)}"
    if variant == "payfac":
        agg = pick(["SQ", "TST", "SP"]) if kind == "food" else pick(["SQ", "SP"])
        if agg == "TST" and kind != "food":
            agg = "SQ"
        line = f"{agg} *{raw} {uc} {ust}"
        city, state, country, channel, dtype = uc.title(), ust, "US", "in_store", "aggregated"
    elif variant == "payfac_city":
        agg = pick(["SQ", "PAYFAC"])
        line = f"{agg}*{raw} {ph} {ust}"
        phone, state, country, channel, dtype = ph, ust, "US", U, "aggregated"
    elif variant == "marketplace":
        agg = pick(["PAYPAL", "MKTPLC", "SHOPLY"])
        line = f"{agg} *{raw[:15].rstrip()} {ph} {ust}"
        disp = raw[:15].rstrip().title()
        phone, state, country, dtype = ph, ust, "US", "aggregated"
        channel = U
    elif variant == "truncated":
        cut = raw[:pick([12, 14, 16])].rstrip()
        line = f"{cut} {uc} {ust}"
        disp = cut.title()
        city, state, country, channel = uc.title(), ust, "US", "in_store"
        noise.append("truncated_name")
    elif variant == "phone_mid":
        line = f"{raw} {ph} {uc} {ust}"
        phone, city, state, country, channel = ph, uc.title(), ust, "US", "in_store"
    elif variant == "plain_store":
        sn = f"{R.randint(1, 9999):04d}" if chance(0.5) else str(R.randint(10, 999))
        line = pick([f"{raw} #{sn} {uc} {ust}", f"{raw} STORE {sn} {uc} {ust}"])
        store, city, state, country, channel = sn, uc.title(), ust, "US", "in_store"
    elif variant == "recurring":
        word = pick(["RECURRING", "SUBSCR", "MEMBERSHIP"])
        dom = raw.split()[0].lower() + ".example.com"
        line = pick([f"{raw} {word} {dom.upper()}", f"{raw} {word} {ph} {ust}"])
        if dom.upper() in line:
            url = dom
        else:
            phone, state, country = ph, ust, "US"
        channel = "recurring"
    elif variant == "online_url":
        dom = raw.replace(" ", "").replace("&", "")[:14].lower() + ".example.net"
        line = pick([f"WWW.{dom.upper()} {ust}", f"{raw} {dom.upper()} {ph}"])
        if line.startswith("WWW."):
            url = "www." + dom
            state, country = ust, "US"
        else:
            url, phone = dom, ph
        channel = "online"
    elif variant == "atm":
        sn = str(R.randint(100, 9999))
        line = f"ATM WITHDRAWAL #{sn} {pick(['HARBOURSTONE BANK', 'MERIDIAN FED', 'LAKESHORE CU'])} {uc} {ust} AUTH {R.randint(100000, 999999)}"
        disp = " ".join(line.split()[3:-4 if False else None]).title()
        nm = line.split(f"#{sn} ")[1].split(f" {uc}")[0]
        disp = nm.title()
        store, city, state, country, channel, dtype = sn, uc.title(), ust, "US", "in_store", "atm"
    elif variant in ("foreign", "foreign_uk"):
        ec, e3, e2, ecur = pick(EU_CITIES)
        amt = round(R.uniform(4, 300), 2)
        if variant == "foreign":
            line = f"{raw} {ec} {e3} {ecur} {a2(amt)} @ {R.uniform(0.8, 1.3):.4f}"
        else:
            loc = "UK"
            line = pick([f"{raw} {ec} {e3}   {a2(amt)} {ecur}  NON-STERLING TRANSACTION FEE APPLIES",
                         f"{raw} {ec} {e3} FX {ecur} {a2(amt)}"])
        city, country, channel = ec.title(), e2, "in_store"
        noise.append("foreign_currency")
    elif variant == "log_line":
        novel = True
        agg = pick(["SQ", "SP"])
        line = (f"2026-{R.randint(1, 11):02d}-{R.randint(10, 28)}T{R.randint(10, 23)}:{R.randint(10, 59)}:{R.randint(10, 59)}Z AUTH APPROVED "
                f"desc=\"{agg} *{raw} {uc} {ust}\" REF {R.randint(100000, 999999)} TRACE {R.randint(10000, 99999)}")
        city, state, country, channel, dtype = uc.title(), ust, "US", "in_store", "aggregated"
    else:  # table
        novel = True
        loc = "UK"
        uk = pick(UK_CITIES)
        sn = str(R.randint(10, 999))
        rows = [["03 Jun", "PAYMENT RECEIVED - THANK YOU", "", "250.00"],
                ["04 Jun", f"{raw} {sn} {uk} GBR", f"{R.uniform(3, 90):.2f}", ""],
                ["05 Jun", "INTEREST CHARGED", "1.12", ""]]
        R.shuffle(rows)
        line = "[Statement lines pasted from online banking]\n" + table(["Date", "Description", "Paid out", "Paid in"], rows)
        city, country, channel = uk.title(), "GB", "in_store"
    target = {"merchant_name": disp if variant != "atm" else disp, "aggregator": agg, "city": city, "state": state,
              "country": country, "phone": phone, "url": url, "store_number": store, "channel": channel,
              "descriptor_type": dtype}
    if variant == "table":
        target["store_number"] = U  # number without # or STORE is not a store number under the prompt rule
    if diff == "noisy" and variant not in ("table", "log_line"):
        line = line.replace(" ", "  ", 1)
        noise.append("extra_spacing")
    if diff == "adversarial" and variant in ("plain_store", "phone_mid", "payfac") and chance(0.7):
        line = line + f" REF {R.randint(10000, 99999)}"
        noise.append("ref_number")
    return {"subtask": "descriptor", "renderer": variant, "difficulty": diff, "input": line, "target": target,
            "meta": {"locale": loc, "channels": ["statement_line" if variant != "log_line" else "auth_log"], "documents": 1,
                     "novel_layout": novel, "noise": noise, "superseded": False, "not_human_gold": True}}


# ================================================================= checks
def leaves(v):
    if isinstance(v, dict):
        for x in v.values():
            yield from leaves(x)
    elif isinstance(v, list):
        for x in v:
            yield from leaves(x)
    else:
        yield v


HDR = re.compile(r"^=== Document (\d+) of (\d+): .+ ===$", re.M)


def recover_fail(item) -> list[str]:
    text = item["input"]
    norm = re.sub(r"\s+", " ", text)
    fails = []

    def ok(val: str) -> bool:
        if val in ("UNKNOWN", "none") or val is None:
            return True
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
            return any(f in text for f in date_forms(dt.date.fromisoformat(val)))
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", val):
            d = dt.date.fromisoformat(val[:10])
            return val in text or (any(f in text for f in date_forms(d)) and val[11:] in text)
        if re.fullmatch(r"\d+\.\d{2}", val):
            x = float(val)
            return any(f in text for f in (val, f"{x:,.2f}", val.replace(".", ",")))
        if re.fullmatch(r"\d+", val):
            return val in text or f"{int(val):,}" in text
        if val in text or val in norm:
            return True
        if val.upper() in norm.upper():
            return True
        # a statement description that wraps onto a continuation line
        for i, ch in enumerate(val):
            if ch == " " and val[:i] in text and val[i + 1:] in text:
                return True
        return False
    enums = {"debit", "credit", "point_of_sale", "not_point_of_sale", "phone", "chat", "email", "letter", "web_form",
             "mobile_app", "branch", "accepted", "declined", "no_response", "online", "in_store", "recurring", "direct",
             "aggregated", "atm", "acknowledged", "matched", "unmatched", "pending", "failed", "partially_settled",
             "settled", "cancelled", "DVP", "RVP", "DFP", "RFP"} | set(ISSUE_TEXT)
    tgt = dict(item["target"])
    if item["subtask"] == "descriptor" and tgt["country"] != U:
        # country is normalised by the prompt rule (a US state code means US, GBR means GB, FRA means FR ...)
        derived_ok = tgt["state"] != U or re.search(r"\b[A-Z]{3}\b", text)
        if not derived_ok:
            fails.append("country:" + tgt["country"])
        tgt.pop("country")
    for v in leaves(tgt):
        if isinstance(v, str) and v not in enums and not v.startswith(("transactions[", "the ", "a ")) and v not in (
                "amount", "merchant_response", "intended_settlement_date", "instruction_reference", "quantity"):
            if not ok(v):
                fails.append(v)
    return fails


def check_all(items):
    res = {"schema_failures": 0, "recoverability_failures": 0, "header_failures": 0, "source_document_out_of_range": 0,
           "duplicate_inputs": 0, "pan_like_digit_runs": 0, "bad_phones": 0, "bad_email_domains": 0,
           "taxonomy_codes": "n/a: a-extract has no coding subtask, so no target carries a taxonomy code"}
    details = []
    seen = set()
    for it in items:
        v = jsonschema.Draft202012Validator(SCHEMAS[it["subtask"]])
        errs = list(v.iter_errors(it["target"]))
        if errs:
            res["schema_failures"] += 1
            details.append((it["id"], "schema", errs[0].message[:200]))
        f = recover_fail(it)
        if f:
            res["recoverability_failures"] += 1
            details.append((it["id"], "recover", f[:4]))
        hs = HDR.findall(it["input"])
        if it["subtask"] != "descriptor":
            n = len(hs)
            if not hs or any(int(b) != n for _, b in hs) or [int(a) for a, _ in hs] != list(range(1, n + 1)):
                res["header_failures"] += 1
                details.append((it["id"], "header", n))
            srcs = []
            def walk(x):
                if isinstance(x, dict):
                    for kk, vv in x.items():
                        if kk in ("source_document", "authoritative_document") and vv is not None:
                            srcs.append(vv)
                        elif kk == "documents":
                            srcs.extend(vv)
                        else:
                            walk(vv)
                elif isinstance(x, list):
                    for y in x:
                        walk(y)
            walk(it["target"])
            if any(not (1 <= s <= n) for s in srcs):
                res["source_document_out_of_range"] += 1
                details.append((it["id"], "srcrange", srcs))
        if it["input"] in seen:
            res["duplicate_inputs"] += 1
        seen.add(it["input"])
        if re.search(r"(?<!\d)\d{13,19}(?!\d)", it["input"]):
            res["pan_like_digit_runs"] += 1
            details.append((it["id"], "pan", re.search(r"\d{13,19}", it["input"]).group()))
        for m in re.finditer(r"555[- ]?(\d{4})", it["input"]):
            if not m.group(1).startswith("01"):
                res["bad_phones"] += 1
        for m in re.finditer(r"@([A-Za-z0-9.-]+)", it["input"]):
            if not re.search(r"(^|\.)example\.(com|org|net)$", m.group(1)):
                res["bad_email_domains"] += 1
                details.append((it["id"], "email", m.group(1)))
    return res, details


def main():
    global R
    # v3.1: settlement and descriptor items must stay byte-identical to v3.0. The frozen v3.0 script
    # (author_v30.py, commit 4704025) is replayed for disputes only to reach the same RNG state.
    import author_v30 as v30
    v30_diffs = v30.diff_plan(34)
    for i in range(34):
        v30.dispute_item(i, v30_diffs[i])
    items = []
    plan = [("dispute", 34, dispute_item), ("settlement", 33, settlement_item), ("descriptor", 33, descriptor_item)]
    for sub, cnt, fn in plan:
        diffs = diff_plan(cnt)
        if sub == "dispute":
            assert diffs == v30_diffs
            R = random.Random(81_2026_31)
            # v3.1 composition quotas per spec: merchant reply ~60%, receipt or cancellation ~40%,
            # superseded document ~15% (non-clean cases only), long busy-month packets ~15% for the p90 tail
            q = random.Random(31)
            idx_all = list(range(cnt))
            PLAN31["merchant"] = set(q.sample(idx_all, 20))
            PLAN31["receipt"] = set(q.sample(idx_all, 14))
            PLAN31["superseded"] = set(q.sample([i for i in idx_all if diffs[i] != "clean"], 5))
            PLAN31["long"] = set(q.sample(idx_all, 5))
            # v3.3 (F459): the 3.1 receipt quota lost cases to the six-document cap and to fraud-only cases;
            # cancelled-plan disputes now attach their cancellation confirmation, and the lowest-index
            # eligible case without one (a purchase the cardholder made, under six documents) attaches a
            # receipt, so the realised share is 14 of 34
            PLAN31["receipt33"] = {9}
        for i in range(cnt):
            it = fn(i, diffs[i])
            items.append(it)
        if sub == "dispute":
            R = random.Random()
            R.setstate(v30.R.getstate())
    for i, it in enumerate(items):
        it["id"] = f"{PACK}-sealed3-{i:04d}"
    res, details = check_all(items)
    # tokens
    tok_in = HERE / "_tok_in.json"
    tok_in.write_text(json.dumps([it["input"] for it in items]), encoding="utf-8")
    code = ("import json,sys,tiktoken;e=tiktoken.get_encoding('o200k_harmony');"
            "t=json.load(open(sys.argv[1],encoding='utf-8'));print(json.dumps([len(e.encode(x)) for x in t]))")
    out = subprocess.run([str(ROOT / ".venv-measure" / "Scripts" / "python.exe"), "-c", code, str(tok_in)],
                         capture_output=True, text=True, check=True)
    toks = json.loads(out.stdout)
    tok_in.unlink()
    stats = {}
    for sub, _, _ in plan:
        sel = [(it, t) for it, t in zip(items, toks) if it["subtask"] == sub]
        ts = sorted(t for _, t in sel)
        lv = [x for it, _ in sel for x in leaves(it["target"])]
        p90 = ts[max(0, min(len(ts) - 1, round(0.9 * (len(ts) - 1))))]
        st = {"n": len(sel), "tokens_median": statistics.median(ts), "tokens_p90": p90, "tokens_max": max(ts),
              "documents_mean": round(statistics.mean(it["meta"]["documents"] for it, _ in sel), 2),
              "documents_min": min(it["meta"]["documents"] for it, _ in sel),
              "documents_max": max(it["meta"]["documents"] for it, _ in sel),
              "unknown_share_of_leaves": round(sum(1 for x in lv if x == U) / len(lv), 3),
              "novel_layout_share": round(sum(it["meta"]["novel_layout"] for it, _ in sel) / len(sel), 2),
              "superseded_share": round(sum(it["meta"]["superseded"] for it, _ in sel) / len(sel), 2),
              "multi_label_share": "n/a (extraction subtask, no code key)",
              "difficulty": {d: sum(1 for it, _ in sel if it["difficulty"] == d) for d in DIFFS},
              "locale": {l: sum(1 for it, _ in sel if it["meta"]["locale"] == l) for l in ("US", "UK", "EU")},
              "renderer": {}}
        for it, _ in sel:
            st["renderer"][it["renderer"]] = st["renderer"].get(it["renderer"], 0) + 1
        if sub == "dispute":
            tl = [len(it["target"]["transactions"]) for it, _ in sel]
            st["transactions_per_case_mean"] = round(statistics.mean(tl), 2)
            st["transactions_per_case_range"] = [min(tl), max(tl)]
            st["merchant_reply_share"] = round(sum("Merchant reply" in it["input"] for it, _ in sel) / len(sel), 2)
            st["receipt_or_cancellation_share"] = round(sum(("=== Document" in it["input"]) and (": Receipt," in it["input"] or "Cancellation confirmation" in it["input"]) for it, _ in sel) / len(sel), 2)
            st["receipt_or_cancellation_cases"] = sum((": Receipt," in it["input"] or "Cancellation confirmation" in it["input"]) for it, _ in sel)
            st["amount_correction_share"] = round(sum("amount_corrected_in_later_contact" in it["meta"]["noise"] for it, _ in sel) / len(sel), 2)
            st["multi_issue_case_share"] = round(sum(len({t["claimed_issue"]["value"] for t in it["target"]["transactions"]}) > 1 for it, _ in sel) / len(sel), 2)
            st["cases_with_consistency_entries"] = sum(bool(it["target"]["consistency"]) for it, _ in sel)
        if sub == "settlement":
            tl = [len(it["target"]["status_timeline"]) for it, _ in sel]
            st["timeline_len_mean"] = round(statistics.mean(tl), 2)
            st["timeline_len_range"] = [min(tl), max(tl)]
            st["partial_share"] = round(sum(it["meta"]["partial"] for it, _ in sel) / len(sel), 2)
            st["multi_reason_case_share"] = round(sum(any(len(e["reason_codes"]) > 1 for e in it["target"]["status_timeline"]) for it, _ in sel) / len(sel), 2)
            st["desk_chat_share"] = round(sum("Desk chat" in it["input"] for it, _ in sel) / len(sel), 2)
            st["duplicate_advice_share"] = round(sum("duplicate_advice" in it["meta"]["noise"] for it, _ in sel) / len(sel), 2)
            st["out_of_order_share"] = round(sum("out_of_order_messages" in it["meta"]["noise"] for it, _ in sel) / len(sel), 2)
            st["cases_with_consistency_entries"] = sum(bool(it["target"]["consistency"]) for it, _ in sel)
        stats[sub] = st
    tab = []
    for it in items:
        txt = it["input"]
        rows = 0
        intab = False
        for ln in txt.splitlines():
            if re.match(r"^-+(?:-\+-+)+$", ln.strip()):
                intab = True
            elif intab and " | " in ln:
                rows += 1
            else:
                intab = False
        tab.append(rows)
    stats["dispute"]["table_rows_median"] = statistics.median(r for it, r in zip(items, tab) if it["subtask"] == "dispute")
    overall_novel = round(sum(it["meta"]["novel_layout"] for it in items) / len(items), 2)
    checks = {"items": len(items), "validation": res, "details": [list(map(str, d)) for d in details][:50],
              "token_method": "tiktoken 0.12.0 o200k_harmony (exact), user text only",
              "overall_novel_layout_share": overall_novel, "per_subtask": stats,
              "all_items_at_most_12000_tokens": max(toks) <= 12000}
    with open(HERE / "src.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"id": it["id"], "subtask": it["subtask"], "renderer": it["renderer"],
                                "difficulty": it["difficulty"], "input": it["input"], "target": it["target"],
                                "meta": it["meta"]}, ensure_ascii=False) + "\n")
    with open(HERE / "sealed.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"messages": [{"role": "system", "content": PROMPTS[it["subtask"]]},
                                             {"role": "user", "content": it["input"]},
                                             {"role": "assistant", "content": json.dumps(it["target"], ensure_ascii=False)}]},
                               ensure_ascii=False) + "\n")
    with open(HERE / "sealed.meta.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"id": it["id"], "subtask": it["subtask"], "difficulty": it["difficulty"],
                                "renderer": it["renderer"], "target": it["target"], "meta": it["meta"]},
                               ensure_ascii=False) + "\n")
    (HERE / "checks.json").write_text(json.dumps(checks, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(checks, indent=1, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main()
