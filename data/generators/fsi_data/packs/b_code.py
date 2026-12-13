"""Pack b-code: code complaints (CFPB product and issue, FCA product and cause),
claim notes (peril) and submissions (line of business).

Labels come from data/taxonomies/. Gold is always {"code": "<code or UNKNOWN>"}.
UNKNOWN appears only in the ``missing`` difficulty.

The FCA slice (complaint_uk) is included only when its taxonomy file exists and
has labels; otherwise its share moves to complaint_us.
"""

from __future__ import annotations

import datetime as _dt
import random
import re

from .. import UNKNOWN
from .. import common

PACK = "b-code"
KIND = "code"
TRAIN_SIZE = 1000

_ALL_TAXONOMY = {
    "complaint_us": "cfpb_product_issue",
    "complaint_uk": "fca_ps25_19_slice",
    "peril": "perils",
    "lob": "lines_of_business",
}


def _load(stem: str) -> list[dict]:
    try:
        return list(common.load_taxonomy(stem).get("labels") or [])
    except (OSError, ValueError, KeyError):
        return []


_LABELS = {sub: _load(stem) for sub, stem in sorted(_ALL_TAXONOMY.items())}
_UK_OK = bool(_LABELS["complaint_uk"])

if _UK_OK:
    SUBTASKS = {"complaint_us": 0.40, "complaint_uk": 0.10, "peril": 0.30, "lob": 0.20}
else:
    SUBTASKS = {"complaint_us": 0.50, "peril": 0.30, "lob": 0.20}

WORKFLOW = {sub: ("3C" if sub.startswith("complaint") else "3D") for sub in SUBTASKS}
TAXONOMY = {sub: _ALL_TAXONOMY[sub] for sub in SUBTASKS}

_ALL_SWEEP = {
    "complaint_us": [10, 50, 150, "full"],
    "complaint_uk": [10, "full"],
    "peril": [10, 50, "full"],
    "lob": ["full"],
}
SWEEP = {
    sub: [s for s in _ALL_SWEEP[sub] if s == "full" or s < len(_LABELS[sub])]
    for sub in SUBTASKS
}

_UNK = "Return UNKNOWN when the text does not give enough information to choose a code."

TASK_TEXT = {
    "complaint_us": (
        "You read a US consumer complaint (email, letter, web form or call note) and return the one "
        "CFPB code for the product and issue pair it describes. The product matters as much as the issue: "
        "work it out from how the customer describes the account or service (for example a card, a home "
        "loan, a checking account or a debt collector), even when the product name is not used. When the "
        "complaint mentions more than one issue, code the issue the customer asks the firm to fix now; "
        "background, resolved or older problems, quoted earlier complaints and things the customer says "
        "did not happen do not count. When two labels for the product both fit, choose the more specific one; a "
        "catch-all label (a name that starts with Other) is only for problems no other label covers. For money "
        "transfers, Unauthorized transactions or other transaction problem is only for transfers the customer did "
        "not authorize; any other failed, stuck or reversed transfer is Other transaction problem. " + _UNK
    ),
    "complaint_uk": (
        "You read a UK customer complaint (email, letter, web form or call note) and return the one code "
        "from the FCA complaints slice for the product and cause it describes. Identify the product from "
        "how the customer describes it, then the cause of the complaint. When more than one cause is "
        "mentioned, code the cause the customer asks the firm to put right now; background, resolved or "
        "older complaints, quoted earlier letters and causes the customer says do not apply do not count. "
        + _UNK
    ),
    "peril": (
        "You read an insurance claim note or first notice of loss (FNOL) summary and return the one peril "
        "code for the cause of loss. Code the proximate cause, the first event in the chain that caused "
        "the loss, not the resulting damage (for example a storm that brings down a tree onto the roof is "
        "coded as the storm). Ignore perils the note says did not happen, perils from earlier claims, and "
        "possibilities the adjuster has ruled out. " + _UNK
    ),
    "lob": (
        "You read a short insurance submission or policy summary and return the one line of business code "
        "for the cover being requested or described. When the text mentions several covers, code the one "
        "the submission asks to quote, bind or renew now; cover the insured already holds elsewhere, cover "
        "it says it does not need, and covers mentioned only for context do not count. " + _UNK
    ),
}

# ------------------------------------------------------------------ shared bits

_US_PRODUCT_WORDS = [
    ("credit report", ["my credit report", "my credit file", "the report one of the bureaus keeps on me",
                       "my credit history", "the reporting agency's file on me"]),
    ("consumer report", ["my consumer report", "the background report on me"]),
    ("debt collection", ["a debt collector", "the collection agency", "this collections account",
                         "the company chasing me over an old debt", "the collector that keeps calling"]),
    ("credit card", ["my credit card", "the card account", "my card with you", "the rewards card",
                     "my store credit card"]),
    ("prepaid", ["the prepaid card", "a reloadable debit card", "the gift card I bought",
                 "the payroll card my employer uses"]),
    ("checking", ["my checking account", "the joint checking account", "my everyday bank account"]),
    ("savings", ["my savings account", "the savings account", "our savings account"]),
    ("bank account", ["my bank account", "the account I have with you"]),
    ("mortgage", ["the home loan", "my mortgage", "the loan on our house", "our home mortgage",
                  "the mortgage on my condo"]),
    ("money transfer", ["a money transfer", "the wire I sent", "the transfer through the payment app",
                        "the money I sent overseas"]),
    ("virtual currency", ["my crypto wallet", "the digital currency account"]),
    ("money service", ["the money order", "the check cashing store"]),
    ("vehicle", ["my car loan", "the auto lease", "the auto loan", "the financing on my car"]),
    ("student loan", ["my student loan", "the loan for my degree", "my education loans",
                      "the student loan servicer"]),
    ("payday", ["a payday loan", "the short-term loan", "the cash advance loan"]),
    ("title loan", ["the title loan on my car"]),
    ("personal loan", ["the personal loan", "my installment loan", "my personal line of credit"]),
    ("advance loan", ["the earned wage advance", "the advance loan"]),
    ("consumer loan", ["my installment loan", "the personal loan"]),
    ("debt or credit management", ["the debt settlement company", "the debt relief program",
                                   "the credit counseling plan"]),
    ("credit repair", ["the credit repair company"]),
]

_UK_PRODUCT_WORDS = [
    ("current account", ["my current account", "my joint current account", "my everyday bank account"]),
    ("packaged", ["my packaged account", "the paid-for current account with the travel cover"]),
    ("overdraft", ["my overdraft", "the arranged overdraft on my account"]),
    ("atm", ["the cash machine", "a cash withdrawal"]),
    ("debit card", ["my debit card", "the card on my current account"]),
    ("e-money", ["my e-money account", "the payments app wallet"]),
    ("fps", ["a faster payment", "the bank transfer I made online"]),
    ("international", ["an international transfer", "the payment I sent abroad"]),
    ("remittance", ["the remittance service", "the money I sent home through the transfer shop"]),
    ("motor", ["my car insurance", "the motor policy"]),
    ("buildings", ["my home insurance", "the buildings and contents policy"]),
    ("travel", ["my travel insurance", "the holiday cover"]),
    ("pet insurance", ["my pet insurance", "the policy for my dog"]),
    ("gadget", ["my phone insurance", "the gadget cover"]),
    ("card protection", ["the card protection cover", "the card loss insurance"]),
    ("mortgage", ["the mortgage", "our home loan"]),
    ("credit card", ["my credit card", "the card account"]),
    ("savings", ["my savings account", "the easy access saver"]),
    ("pension", ["my pension", "the pension pot"]),
    ("investment", ["my investment account", "the stocks and shares ISA"]),
]


def _product_phrases(label: dict, uk: bool) -> list[str]:
    product = str(label.get("product") or label.get("parent") or "").strip()
    low = product.lower()
    out: list[str] = []
    for key, words in (_UK_PRODUCT_WORDS if uk else _US_PRODUCT_WORDS):
        if key in low:
            out.extend(w for w in words if w not in out)
    if not out:
        out = [f"my {low}" if low else "my account"]
    return out


_LIMIT_CUE = re.compile(r"\blimit\b|available credit", re.I)
_SEND_CUE = re.compile(r"\btransfer|\bsent\b|\bsend\b|\bwire\b|my family|pickup|\binstant", re.I)
_NOT_SENT = ("the money order", "the check cashing store", "my crypto wallet", "the digital currency account")


def _prod_fits(prod: str, cue: str) -> bool:
    """A product phrase that the cue can be about: a credit limit needs a line of credit or a card, a
    transfer that never arrived needs a transfer product, a loan is not a lease."""
    low, p = cue.lower(), prod.lower()
    if _LIMIT_CUE.search(low) and re.search(r"payday|short-term|cash advance|title loan|installment|"
                                            r"the personal loan|student|mortgage|home loan", p):
        return False
    if _SEND_CUE.search(low) and prod in _NOT_SENT:
        return False
    if ("loan" in low and "lease" in p) or ("lease" in low and "loan" in p):
        return False
    return True


# Taxonomy cues that read as bare fragments in a claim note or a referral, or that leave the
# label open (a collision that does not say another vehicle was involved).
_CUE_REWRITE = {
    "getting t-boned at the junction": "another car t-boning the insured car at the junction",
    "a collision at the roundabout": "a collision with another car at the roundabout",
    "a sideswipe while changing lanes": "another car sideswiping the insured car while changing lanes",
    "being hit from behind at the lights": "another car hitting the insured car from behind at the lights",
    "getting rear-ended in traffic": "the insured car rear-ended by another car in traffic",
    "loss of income when the systems are down from an attack": "business interruption cover for network downtime after an attack",
}


def _cues(label: dict, us: bool = False) -> list[str]:
    cues = [_CUE_REWRITE.get(str(c).strip().rstrip("."), str(c).strip().rstrip("."))
            for c in (label.get("cues") or []) if str(c).strip()]
    if not cues:
        name = str(label.get("issue") or label.get("name") or label.get("code")).strip()
        cues = [name[0].lower() + name[1:] if name else label["code"]]
    if us:
        cues = [_us(c) for c in cues]
        # Do not paste the label itself: drop cues that repeat its name or its initials ("a BOP for ...").
        name = str(label.get("name") or "")
        initials = "".join(w[0] for w in re.findall(r"[A-Za-z]+", name)).upper()
        keep = [c for c in cues if name.lower() not in c.lower()
                and not (len(initials) > 1 and re.search(r"\b" + initials + r"\b", c))]
        cues = keep or cues
    return cues


# The peril and line-of-business taxonomies mix UK and US wording; claim notes and
# submissions here are US documents, so their cues are rendered with US phrasing.
_UK_TO_US = [
    ("lorry", "truck"), ("bonnet", "hood"), ("windscreen", "windshield"), ("tyres", "tires"), ("tyre", "tire"),
    ("jewellery", "jewelry"), ("jeweller", "jeweler"), ("neighbouring", "neighboring"), ("neighbour", "neighbor"),
    ("motorway", "highway"), ("holiday", "vacation"), ("car park", "parking lot"), ("satnav", "GPS unit"),
    ("labourer", "laborer"), ("mouldy", "moldy"), ("mould", "mold"), ("tumour", "tumor"),
    ("travelling", "traveling"), ("unlabelled", "unlabeled"), ("spilt", "spilled"), ("enquiry", "inquiry"),
    ("cooker", "stove"), ("log burner", "wood stove"), ("wood burner", "wood stove"),
    ("the brigade", "the fire department"), ("loft", "attic"), ("the council", "the city"),
    ("junction", "intersection"), ("roundabout", "traffic circle"), ("a shunt", "a bump"), ("jemmied", "pried open"),
    ("kitchen porter", "kitchen worker"), ("postman", "mail carrier"), ("paving slab", "paving stone"),
    ("extension lead", "extension cord"), ("wing mirrors", "side mirrors"), ("bushfire", "wildfire"),
    ("lift motor", "elevator motor"), ("rented flat", "rented apartment"), ("the bins", "the trash cans"),
    ("lamp post", "light pole"), ("professional indemnity for", "errors and omissions cover for"),
    ("public liability", "premises liability"), ("plant hire company", "equipment rental company"),
    ("the home and auto policies", "the property and auto policies"),
]
_UK_TO_US_RE = [(re.compile(r"\b" + re.escape(a) + r"\b", re.I), b) for a, b in _UK_TO_US]
# Words that mark a document as UK English (checked in US documents) and the reverse.
_UK_ONLY = re.compile(r"\b(?:lorry|bonnet|windscreen|tyres?|jewellery|jeweller|neighbour\w*|motorway|holiday|"
                      r"car park|satnav|labourer|mould\w*|tumour|travelling|unlabelled|spilt|enquiry|cooker|"
                      r"log burner|wood burner|kitchen porter|postman|paving slab|extension lead|bushfire|"
                      r"plant hire|professional indemnity|public liability|petrol|colour|kerb|cheque|postcode|"
                      r"ring me back|current account|plc)\b", re.I)
_US_ONLY = re.compile(r"\b(?:checking account|zip code|vacation|apartment|color|neighbor\w*|jewelry|tires?|"
                      r"parking lot|check cashing|Inc\.|gas station|sidewalk|cell phone)(?!\w)", re.I)


def _us(text: str) -> str:
    for pat, rep in _UK_TO_US_RE:
        text = pat.sub(lambda m, r=rep: (r[:1].upper() + r[1:]) if m.group(0)[:1].isupper() else r, text)
    return text


# F19: light variation so a cue string is not always the whole complaint sentence.
_WE = [(r"\bI'm\b", "we're"), (r"\bI've\b", "we've"), (r"\bI'd\b", "we'd"), (r"\bI was\b", "we were"),
       (r"\bI am\b", "we are"), (r"\bI\b", "we"), (r"\bmy\b", "our"), (r"\bMy\b", "Our"), (r"\bme\b", "us"),
       (r"\bmyself\b", "ourselves")]
_THEY = ["your staff", "your team", "the people I dealt with", "your company"]


def _vary(rng: random.Random, cue: str, joint: bool) -> str:
    """The cue in a joint customer's voice ("we", "our") or with a named subject for "they"."""
    out = cue
    if joint and re.search(r"\b(?:I|I'm|I've|I'd|my|me)\b", out):
        for pat, rep in _WE:
            out = re.sub(pat, rep, out)
    if re.match(r"they\b(?!['’])", out) and rng.random() < 0.5:
        subj = rng.choice(_THEY)
        out = subj + out[4:]
        if subj == "your company":
            out = re.sub(r"^your company (keep|say|do|have|are|were)\b",
                         lambda m: "your company " + {"keep": "keeps", "say": "says", "do": "does", "have": "has",
                                                      "are": "is", "were": "was"}[m.group(1)], out)
    return out


def _sibling(rng: random.Random, labels: list[dict], label: dict, same_parent: bool = True) -> dict:
    key = "product" if label.get("product") else "parent"
    pool = [x for x in labels if x["code"] != label["code"]
            and (not same_parent or x.get(key) == label.get(key))]
    if not pool:
        pool = [x for x in labels if x["code"] != label["code"]]
    return rng.choice(pool) if pool else label


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


_ABBREV = [(" account", " acct"), (" please", " pls"), ("Please ", "Pls "), (" because", " bc"),
           (" received", " rcvd"), (" insured", " ins'd"), (" approximately", " approx"),
           (" number", " no."), (" with ", " w/ "), (" without ", " w/o "), (" information", " info"),
           (" reference", " ref"), (" customer", " cust"), (" property", " prop")]


def _noisy(rng: random.Random, text: str, protect: list[str], ocr: bool = False) -> str:
    """Abbreviations plus typing noise, or OCR noise for a scanned page (ocr=True); always changes
    the text. Cues, amounts and dates are protected so the label and the realism checks still hold."""
    orig = text
    for a, b in _ABBREV:
        # Keep the label cues intact so the gold code stays recoverable.
        if rng.random() < 0.5 and not any(a.strip().lower() in p.lower() for p in protect):
            text = text.replace(a, b)
    for _ in range(4):
        if ocr:
            text = common.ocr_noise(rng, text, rate=0.02, protect=protect)
        else:
            text = common.typo_noise(rng, text, rate=0.012, protect=protect)
        if text != orig:
            return text
    low = common.lower_except(text, protect)
    return low if low != text else text.replace(". ", " .. ", 1)


_PRON = ("i", "i'm", "i've", "i'd", "they", "they're", "they've", "someone", "nobody", "we", "it",
         "it's", "he", "she", "the agent", "my", "our")
_FINITE = re.compile(r"\b(?:was|were|is|are|has|have|had|keeps|kept|won't|wouldn't|can't|didn't|doesn't|"
                     r"don't|isn't|hasn't|haven't|took|said|says|charged|sold|lost|told|refused|"
                     r"never|still|added|closed|pulled|blocked|sent|got|went|made)\b", re.I)


def _is_clause(cue: str) -> bool:
    low = cue.lower()
    first = low.split(" ", 1)[0]
    if first in _PRON or any(low.startswith(t) for t in _THEY):
        return True
    words = low.split()
    if first in ("there's", "there", "nobody", "everyone") or low.startswith("no one") or first.endswith("ing"):
        return True
    if first in ("a", "an", "no", "every", "extra", "two", "three"):
        # "a hard inquiry I never authorized" is a noun phrase; "a payment was missed" is not.
        return any(w in ("was", "were", "is", "are", "has", "have", "keeps", "shows", "drained")
                   or (len(w) > 3 and w.endswith("ed") and w != "closed") for w in words[1:4])
    return bool(_FINITE.search(low)) or any("n't" in w or (len(w) > 3 and w.endswith("ed")) for w in words[1:])


def _clause(cue: str) -> str:
    """The cue as a clause: 'they lost my form' stays; 'a hard inquiry' becomes 'there was a hard inquiry'."""
    return cue if _is_clause(cue) else f"there was {cue}"


_THIRD = [(r"\bI am\b", "cust is"), (r"\bI'm\b", "cust is"), (r"\bI have\b", "cust has"),
          (r"\bI've\b", "cust has"), (r"\bI don't\b", "cust doesn't"), (r"\bI do\b", "cust does"),
          (r"\bI (want|need|know|expect|think|feel|live|hope|use|pay|owe)\b", r"cust \1s"),
          (r"\bI\b", "cust"), (r"\bme\b", "cust"), (r"\bmyself\b", "themselves"),
          (r"^My\b", "Cust's"), (r"\bMy\b", "Their"), (r"\bmy\b", "their"),
          (r"\bYour\b", "The firm's"), (r"\byour\b", "the firm's"), (r"\bYou\b", "The firm"), (r"\byou\b", "the firm"),
          (r"\bWe\b", "They"), (r"\bwe\b", "they"), (r"\bOur\b", "Their"), (r"\bour\b", "their")]


def _third_person(line: str) -> str:
    for pat, rep in _THIRD:
        line = re.sub(pat, rep, line)
    return _cap(line)


def _fmt(rng: random.Random, d, uk: bool = False, style: str | None = None) -> str:
    """US documents use MM/DD/YYYY, 'March 3, 2026' or ISO; UK documents DD/MM/YYYY, '3 March 2026',
    '3 Mar 2026' or ISO. Pass style to keep one date style per document."""
    style = style or rng.choice(["uk", "uklong", "short", "iso"] if uk else ["us", "long", "iso"])
    return f"{d.day} {d.strftime('%B')} {d.year}" if style == "uklong" else common.fmt_date(d, style)


def _date(rng: random.Random, uk: bool = False) -> str:
    return _fmt(rng, common.date_between(rng), uk)


# ------------------------------------------------------------------ complaints

_C_OPEN = [
    "I am writing to complain about {prod}.",
    "I need to raise a problem with {prod}.",
    "This is my third attempt to get someone to deal with {prod}.",
    "I have been a customer for {years} years and I have never had to complain before, but {prod} is a mess.",
    "Filing this because nobody {where} could help with {prod}.",
    "Re: {prod}.",
    "Hello, I'm hoping someone can finally look at {prod}.",
    "To whom it may concern, I have an issue with {prod}.",
    "Quick summary of my issue with {prod}.",
    "I want to formally complain about how {prod} has been handled.",
]
# Clause cues ("they lost my paperwork") and noun-phrase cues ("a hard inquiry I never
# authorized") need different frames to read as sentences.
_C_ISSUE_CLAUSE = [
    "The problem: {cue}.",
    "What happened is that {cue}.",
    "Basically, {cue}.",
    "In short, {cue}, and I have the paperwork to show it.",
    "On {date} I found out that {cue}.",
    "It comes down to this: {cue}.",
    "Your records will show that {cue}.",
    "As far as I can tell, {cue}.",
    "{cue_cap}, and nobody has explained why.",
    "I was told it would be sorted out, but {cue}.",
]
_C_ISSUE_NP = [
    "The problem: {cue}.",
    "The issue is {cue}.",
    "Since {date} the issue has been {cue}.",
    "On {date} I noticed {cue}.",
    "It comes down to this: {cue}.",
    "What I am complaining about is {cue}.",
    "{cue_cap} is the reason for this complaint.",
    "I want to raise {cue}, which nobody has explained.",
]
_C_ASK_GENERIC_US = [
    "Please fix this and confirm it in writing.",
    "I want this corrected and a written explanation.",
    "Please look into it and put it right.",
    "I expect this to be resolved and any fees refunded.",
    "My request is simple: fix this.",
]
_C_ASK_GENERIC_UK = [
    "Please put this right and confirm in writing.",
    "I would like this resolved and an explanation.",
    "Please investigate and sort this out.",
    "I expect this to be corrected and any charges refunded.",
]
_C_DETAIL = [
    "The amount involved is {amt}.",
    "This has cost me about {amt} so far.",
    "I called on {cdate} and was told someone would call back. Nobody did.",
    "My reference is {ref}.",
    "I have attached screenshots.",
    "I spoke to two different agents and got two different answers.",
    "",
]
# Ambiguous items point at the current issue by position, not by repeating it.
_C_PICK = [
    "The {other} problem was fixed last week, so this complaint is about the {nth} one.",
    "The {nth} problem is the one I want put right. The other was dealt with already.",
    "Your team already fixed the {other} one. The {nth} one is still not fixed.",
]
# {cue} below is always a clause (see _clause).
_C_BG = [
    "Earlier this year there was also a problem where {cue}, but that was sorted out and is not why I am writing.",
    "I know that {cue} as well, but that is not what I am asking you to fix.",
    "Separately, {cue}, though I have accepted that part.",
]
_C_NEG = [
    "To be clear, I am not saying that {cue}.",
    "Your agent kept assuming that {cue}, which is wrong.",
    "The last person I spoke to wrote down that {cue}. That is not what happened.",
]
_C_QUOTE = [
    "Below is my old complaint from last year, which was closed:\n> {old}\nThat one is finished. The new problem is different.",
    "--- Previous message ({date2}) ---\n> {old}\n--- end ---\nThat matter was settled. Today's issue is new.",
]
_C_MISSING = [
    "I am really unhappy with the way I have been treated. Please call me back as soon as possible.",
    "Please see the attached letter for details of my complaint. I expect a response within the usual time.",
    "I have a problem and I want to talk to a manager. I have been waiting for weeks.",
    "Your company has messed things up again. I will explain on the phone.",
    "Complaint about the service I received. Details to follow.",
    "I tried to explain on the phone but got cut off. Ring me back please.",
]
_US_SIGN = ["Thanks,", "Regards,", "Sincerely,", "Thank you,", "Frustrated customer,", "- "]
_UK_SIGN = ["Kind regards,", "Yours faithfully,", "Yours sincerely,", "Many thanks,", "Regards,", "Cheers,"]


# Plausible amount ranges (low, high) per product, in the document currency.
_US_AMT = {
    "Credit reporting or other personal consumer reports": (50, 15000), "Debt collection": (50, 15000),
    "Credit card": (15, 8000), "Checking or savings account": (10, 6000),
    "Money transfer, virtual currency, or money service": (20, 8000), "Mortgage": (100, 25000),
    "Vehicle loan or lease": (100, 12000), "Student loan": (50, 20000),
    "Payday loan, title loan, personal loan, or advance loan": (50, 3000), "Prepaid card": (5, 1000),
    "Debt or credit management": (100, 6000),
}
_UK_AMT = {
    "Personal Current Account": (10, 3000), "Debit cards/cash cards": (5, 2500),
    "Buildings and Contents Insurance": (200, 40000), "E-money (issuing/ distributing/redeeming)": (5, 2500),
    "Credit transfer - FPS": (20, 15000), "Motor Insurance": (100, 15000), "Overdrafts": (5, 1500),
    "Money remittance": (20, 3000), "Pet Insurance": (50, 6000), "Packaged accounts": (10, 600),
    "Travel Insurance": (50, 6000), "ATM withdrawals": (10, 500), "Card Protection Insurance": (10, 150),
    "Gadget (including Mobile Phone) Insurance": (30, 1500), "Credit transfer - International": (50, 15000),
}
_UNKNOWN_AMT = (5, 25000)
# Products a customer can take to a branch; others get a help line or app chat instead.
_BRANCH = {"Checking or savings account", "Credit card", "Mortgage", "Vehicle loan or lease",
           "Personal Current Account", "Packaged accounts", "Overdrafts", "Debit cards/cash cards", "ATM withdrawals"}
# Wording that only fits a written document, so a call note never uses it.
_CALL_BAD = re.compile(r"\b(?:am|is|are|i'm)\s+writing\b|\bwriting to\b|\battach(?:ed|ment)?\b|\benclos(?:ed|ure)\b|"
                       r"\bthis (?:letter|email)\b|\bon the phone\b|\bin writing\b|\bwritten\b|^Re:|"
                       r"\bto whom it may concern\b", re.I)


# Issues that deny being the account holder; they never pair with another current issue.
_DENY = re.compile(r"\b(?:never applied|didn't apply|did not apply|never opened|never had|not mine|isn't mine|"
                   r"identity theft|someone opened|I never signed up|never authori[sz]ed)\b", re.I)


def _parent(label: dict) -> str:
    return str(label.get("product") or label.get("parent") or "")


def _fit(s: str, channel: str):
    """A template line adjusted to the channel, or None when it cannot fit."""
    if channel == "call_note":
        return None if _CALL_BAD.search(s) else s
    if channel == "letter":
        return s.replace("I have attached screenshots", "I have enclosed copies of the screenshots") \
                .replace("the attached letter", "the enclosed letter")
    if channel == "form":
        return s.replace("I have attached screenshots", "I have uploaded screenshots") \
                .replace("Please see the attached letter", "Please see the letter I uploaded")
    return s


def _pick(rng: random.Random, options: list[str], channel: str) -> str:
    ok = [x for x in (_fit(o, channel) for o in options) if x is not None]
    return rng.choice(ok) if ok else ""


def _complaint(rng: random.Random, subtask: str, difficulty: str) -> dict:
    uk = subtask == "complaint_uk"
    labels = _LABELS[subtask]
    if not labels:
        raise RuntimeError(f"taxonomy {_ALL_TAXONOMY[subtask]} has no labels")
    label = rng.choice(labels)
    code = label["code"]
    product = _parent(label)
    channel = rng.choice(["email", "letter", "form", "call_note"])
    # A call note is in the agent's words, so it never carries the customer's "we" and "our".
    # The sentences around the cue are first person singular, so a joint "we" voice would
    # switch voice mid-document; one voice only (the draw is kept so other values stay put).
    if channel != "call_note":
        rng.random()
    joint = False
    cue = _vary(rng, rng.choice(_cues(label)), joint)
    phrases = _product_phrases(label, uk)
    prod = rng.choice([x for x in phrases if _prod_fits(x, cue)] or phrases)
    p = common.person(rng)
    doc_d = common.date_between(rng, days=300)
    dstyle = rng.choice(["uk", "uklong", "short", "iso"] if uk else ["us", "long", "iso"])
    date = _fmt(rng, doc_d, uk, dstyle)
    # Events in the body happen before the document date, so a call nobody returned is never the same day.
    ev_d = doc_d - _dt.timedelta(days=rng.randint(3, 45))
    lo, hi = (_UK_AMT if uk else _US_AMT).get(product, _UNKNOWN_AMT) if difficulty != "missing" else (25, 3000)
    amt = common.fmt_amount(common.amount(rng, lo, hi), "GBP" if uk else "USD", rng.choice([0, 0, 1]))
    ref = common.case_ref(rng, rng.choice(["CMP", "REF", "CASE"]))
    where = "at the branch" if product in _BRANCH else rng.choice(["on your help line", "in the app chat"])
    fill = {"prod": prod, "years": rng.randint(2, 30), "date": _fmt(rng, ev_d, uk, dstyle),
            "cdate": _fmt(rng, ev_d, uk, dstyle), "amt": amt, "ref": ref, "where": where}
    stamps = sorted({fill["date"], fill["cdate"], date, amt})

    parts: list[str] = []
    protect = [prod, cue]
    if difficulty == "missing":
        code = UNKNOWN
        parts.append(_pick(rng, _C_MISSING, channel))
        if rng.random() < 0.5:
            parts.append(rng.choice(["My reference is {ref}.", "I called on {cdate}."]).format(**fill))
        protect = []
    else:
        parts.append(_pick(rng, _C_OPEN, channel).format(**fill))
        if difficulty == "ambiguous":
            # Two current issues must be able to co-occur: an account the customer says they never
            # opened does not also have a missing sign-up bonus.
            for _ in range(12):
                other = _sibling(rng, labels, label)
                ocue = _vary(rng, rng.choice(_cues(other)), joint)
                if not (_DENY.search(cue) or _DENY.search(ocue)) and _prod_fits(prod, ocue):
                    break
            protect.append(ocue)
            first_is_gold = rng.random() < 0.5
            first, second = (cue, ocue) if first_is_gold else (ocue, cue)
            parts.append(f"Two things have gone wrong. First, {_clause(first)}. Second, {_clause(second)}.")
            parts.append(_pick(rng, _C_DETAIL, channel).format(**fill))
            parts.append(rng.choice(_C_PICK).format(nth="first" if first_is_gold else "second",
                                                     other="second" if first_is_gold else "first"))
        else:
            frames = _C_ISSUE_CLAUSE if _is_clause(cue) else _C_ISSUE_NP
            parts.append(rng.choice(frames).format(cue=cue, cue_cap=_cap(cue),
                                                   **{k: v for k, v in fill.items() if k != "prod"}))
            if rng.random() < 0.5:
                extra = [c for c in _cues(label) if c != cue and _prod_fits(prod, c)]
                if extra:
                    ex = _vary(rng, rng.choice(extra), joint)
                    protect.append(ex)
                    parts.append(f"On top of that, {_clause(ex)}.")
            parts.append(_pick(rng, _C_DETAIL, channel).format(**fill))
            if difficulty == "adversarial":
                # A quoted old message does not fit a call note.
                mode = rng.randint(0, 1 if channel == "call_note" else 2)
                # Denials and background use a sibling issue on the same product so they read
                # naturally; a quoted old complaint may be about another product.
                other = _sibling(rng, labels, label, same_parent=mode != 2 or rng.random() < 0.5)
                ocue = _vary(rng, rng.choice(_cues(other)), joint)
                protect.append(ocue)
                if mode == 0:
                    parts.insert(1, rng.choice(_C_NEG).format(cue=_clause(ocue)))
                elif mode == 1:
                    parts.insert(1, _pick(rng, _C_BG, channel).format(cue=_clause(ocue)))
                else:
                    oprod = rng.choice(_product_phrases(other, uk))
                    old = f"I am complaining about {oprod} because {_clause(ocue)}."
                    parts.insert(1, rng.choice(_C_QUOTE).format(old=old, date2=_fmt(
                        rng, doc_d - _dt.timedelta(days=rng.randint(60, 300)), uk, dstyle)))
            if rng.random() < 0.6:
                parts.append(_pick(rng, _C_ASK_GENERIC_UK if uk else _C_ASK_GENERIC_US, channel))
    body = " ".join(x for x in parts if x)
    if not uk:
        body = body.replace("Ring me back please", "Call me back please")
    if rng.random() < 0.35:
        body = body.replace(". ", ".\n\n", rng.randint(1, 2))

    sign = rng.choice(_UK_SIGN if uk else _US_SIGN)
    if channel == "email":
        subj = rng.choice(["Complaint", "Formal complaint", "Still not fixed", "Re: my account",
                           "Need help", "URGENT", "Complaint - " + ref])
        text = common.render_email(rng, common.email(rng, p), rng.choice(["complaints@example.com",
                                   "customer.care@example.org", "help@example.net"]), subj,
                                   f"{body}\n\n{sign}\n{p['full']}", date)
        # A customer never copies the firm's internal queue.
        text = text.replace("Cc: ops-queue@example.com\n", "")
        renderer = "email"
    elif channel == "letter":
        addr = common.uk_address(rng) if uk else common.us_address(rng)
        last = addr["postcode"] if uk else f"{addr['state']} {addr['zip']}"
        text = common.render_letter(rng, [p["full"], addr["line1"], f"{addr['city']} {last}"],
                                    ["Complaints Team", "Example Financial" + (" plc" if uk else " Inc.")],
                                    date, rng.choice(["Dear Sir or Madam,", "Dear Complaints Team,", "To whom it may concern,"]),
                                    body, sign.rstrip(" -") or "Regards,", p["full"])
        renderer = "letter"
    elif channel == "form":
        text = common.render_kv([("Submitted", date), ("Name", p["full"]),
                                 ("Phone", common.phone_us(rng) if not uk else "07700 900" + f"{rng.randint(0, 999):03d}"),
                                 ("Channel", "web form"), ("What happened", body),
                                 ("Desired resolution", rng.choice(
                                     (["Refund"] if re.search(r"[$£]\d|\bfees?\b|\bcharged?\b", body, re.I) else [])
                                     + ["Fix it", "Apology and correction", "Compensation", "See above"]))])
        renderer = "form"
    else:
        sentences = [s.strip() for s in body.replace("\n", " ").split(". ") if s.strip()]
        lines = [s if s.endswith((".", "?", "!")) else s + "." for s in sentences]
        lines = [_third_person(l) for l in lines]
        protect = protect + [_third_person(x)[:1].lower() + _third_person(x)[1:] for x in protect]
        text = common.render_call_note(rng, rng.choice(["agent 14", "R. Mockford", "team B", "agent 207"]),
                                       p["full"], date, lines)
        renderer = "call_note"
    if difficulty == "noisy":
        # OCR noise only on a scanned letter; typed channels get typing noise.
        scan = renderer == "letter" and rng.random() < 0.5
        text = _noisy(rng, text, protect + stamps, ocr=scan)
        renderer = "ocr" if scan else renderer
    return {"input": text, "target": {"code": code}, "renderer": renderer,
            "meta": {"workflow": WORKFLOW.get(subtask, "3C"), "difficulty": difficulty}}


# ------------------------------------------------------------------ perils

_P_OBJ_PROPERTY = ["the roof", "the warehouse", "the ground floor", "stock in the basement", "the kitchen",
                   "the office fit-out", "the boundary wall", "the rear extension", "contents of unit 4"]
# Objects by peril group (code prefix), so a pet or travel claim does not mention a roof.
_P_OBJ = {
    "AGR": ["the wheat crop", "120 acres of soybeans", "the orchard", "the corn on the north fields"],
    "BIT": ["lost business income", "two weeks of trading income", "income while closed"],
    "CRM": ["stock and tools", "cash in the safe", "the shop's stock", "company funds"],
    "CYB": ["the insured's network", "customer records", "the file server", "the email system"],
    "EQB": ["machinery on the shop floor", "the main compressor", "the walk-in freezer", "the boiler"],
    "LIA": ["a third party", "a customer", "a visitor to the site", "the neighboring property"],
    "MAR": ["the cargo", "a container of goods", "the shipment", "goods in transit"],
    "PET": ["the insured's dog", "the insured's cat", "the family pet"],
    "TRV": ["the insured's trip", "the booked vacation", "the insured's luggage"],
    "WKC": ["an employee", "a warehouse worker", "a site laborer", "an office employee"],
}
# The insured vehicle, by type, so a claim never mixes a car and a pickup.
_P_VEH_OBJ = {"car": ["the insured's car", "the insured vehicle"], "van": ["the delivery van", "the insured's van"],
              "truck": ["the pickup truck", "the insured's truck"]}
# Crime labels need their own affected items: vandalism does not empty a safe.
_P_OBJ_CODE = {
    "PRL-CRM-01": ["laptops and tools", "stock from the store room", "the office equipment"],
    "PRL-CRM-02": ["tools from the shed", "the cash box", "stock from the yard"],
    "PRL-CRM-03": ["the day's takings", "cash from the till", "the insured's bag and phone"],
    "PRL-CRM-04": ["company funds", "stock over several months", "the petty cash"],
    "PRL-CRM-05": ["the supplier payment", "company funds", "the invoice payment"],
    "PRL-CRM-06": ["the shop front", "the boundary fence", "the front windows", "the signage"],
    "PRL-CRM-07": ["the missing item", "a piece of jewelry", "the camera equipment"],
    "PRL-OTH-04": ["the TV", "the carpet", "the sofa", "the laptop"],
    "PRL-EQB-01": ["machinery on the shop floor", "the main compressor", "the production line"],
    "PRL-EQB-02": ["the control panel", "the switchgear", "the production line controls"],
    "PRL-EQB-03": ["the boiler and the plant room", "the plant room"],
    "PRL-EQB-04": ["the servers and machines", "the office equipment", "machinery on the shop floor"],
    "PRL-EQB-05": ["the walk-in freezer and its stock", "the chilled stock", "the food stock"],
    "PRL-TRV-01": ["the insured's trip", "the booked vacation"],
    "PRL-TRV-02": ["the insured's luggage", "the suitcase and its contents"],
    "PRL-TRV-03": ["medical costs abroad", "the hospital bill abroad"],
}
# Plausible claimed amount (USD) per peril group, with overrides for small-ticket perils.
_P_AMT = {"AGR": (5000, 400000), "BIT": (5000, 250000), "CRM": (300, 60000), "CYB": (5000, 250000),
          "EQB": (1500, 150000), "ERT": (3000, 250000), "FIR": (1500, 250000), "FLD": (3000, 250000),
          "LIA": (1000, 250000), "MAR": (2000, 250000), "OTH": (500, 60000), "PET": (150, 9000),
          "TRV": (100, 25000), "VEH": (300, 25000), "WKC": (500, 150000), "WTH": (1000, 250000),
          "WTR": (800, 120000)}
_P_AMT_CODE = {"PRL-VEH-06": (100, 1500), "PRL-VEH-07": (200, 8000), "PRL-VEH-08": (3000, 45000),
               "PRL-VEH-09": (300, 10000), "PRL-OTH-04": (100, 6000), "PRL-TRV-02": (100, 4000),
               "PRL-CRM-03": (100, 25000), "PRL-CRM-07": (100, 15000), "PRL-CRM-06": (200, 30000),
               "PRL-CRM-04": (1000, 150000), "PRL-CRM-05": (2000, 250000), "PRL-WTR-06": (800, 40000)}
_P_AMT_UNKNOWN = (800, 40000)
_STRUCT = re.compile(r"\b(barn|roof|house|warehouse|garage|shed|chimney|carport|ceiling|basement|kitchen|fence|"
                     r"skylights|siding|awning|cellar|shop front|garage|driveway)\b", re.I)
_SMALL = re.compile(r"\b(?:small|minor|slight|tiny)\b", re.I)
_SMALL_CAP = 25000
# The insured's own vehicle as written in a vehicle cue ("my car", "the van taken"); other
# vehicles ("the car in front", "the truck behind") do not count.
_VEH_OWN = re.compile(r"\b(?:my|our|the insured's)\s+(?:parked\s+)?(car|van|truck)\b|\bthe (?:parked |delivery )?(van)\b|"
                      r"\bthe insured vehicle\b|\bthe pickup (truck)\b", re.I)


def _veh_type(text: str) -> str | None:
    for m in _VEH_OWN.finditer(text):
        t = m.group(1) or m.group(2) or m.group(3)
        if t:
            return t.lower()
    low = text.lower()
    if re.search(r"\bcar\b", low) and not re.search(r"\bother car\b|\bcar in front\b|\ba car running\b", low):
        return "car"
    return None


# Peril cues are noun or gerund phrases, so every frame treats them as one.
# Claim-system notes. "site" frames need a physical loss site an adjuster can visit; "night"
# frames need commercial premises with night security.
_P_FORM = [
    ("FNOL {date}. Insured reports {cue}. Affected: {obj}. Estimated loss {amt}.", "any"),
    ("FNOL {date}. Insured reports {cue}. Affected: {obj}. Estimated loss {amt}. Adjuster to attend.", "site"),
    ("Claim note: loss on {date} caused by {cue}. {obj_cap} is the main item claimed. Reserve set at {amt}.", "any"),
    ("Loss summary - {cue}, reported {date}. Items affected: {obj}. Initial estimate {amt}.", "any"),
    ("Broker notification: our client reports {cue} on {date}, affecting {obj}. Please open a claim.", "any"),
    ("Adjuster site visit {date}. Findings: {cue}. {obj_cap} assessed; estimate received for {amt}.", "site"),
    ("Policyholder statement: \"{cue_cap}. It happened on {date}. {obj_cap} is the worst of it.\"", "site"),
    ("Desk review. Cause per insured: {cue}. Date of loss {date}. Claimed {amt} for {obj}.", "any"),
    ("Night security reported {cue} on {date}; {obj} affected. Insured estimates {amt}.", "night"),
]
# Call notes are in the handler's words and fit who called; callers give round estimates.
_P_CALL = {
    "insured": [
        "Insured called on {date}: {cue}. Main item claimed: {obj}. Rough estimate {ramt}.",
        "Caller reports {cue} on {date}. Claim is for {obj}. Caller estimates {ramt}. Advised to keep photos and receipts.",
        "Policyholder phoned to report a loss on {date}: {cue}. Claim is for {obj}, about {ramt}.",
    ],
    "broker": [
        "Broker called for the insured: {cue} on {date}, affecting {obj}. Estimate {ramt}. Claim set up.",
        "Broker reports a loss for the client on {date}: {cue}. Main item: {obj}. Estimated at {ramt}.",
    ],
}
_P_MISSING = [
    "FNOL {date}. Insured called to report a loss. Cause not yet known; adjuster to attend. Claimed {amt}.",
    "Claim opened {date}. Photos to follow. Insured unsure what happened. Affected: {obj}.",
    "Broker emailed on {date}: client has a claim, details to follow. Please acknowledge.",
    "Loss reported {date}, {obj} affected. Cause under investigation; no statement yet.",
]
_P_MISSING_CALL = {
    "insured": ["Insured called on {date} to report a loss to {obj}. Not sure yet what caused it; will call back.",
                "Caller says something happened to {obj} on {date} but could not say what. Call back required."],
    "broker": ["Broker called on {date}: client has a claim for {obj}, details to follow."],
}
_P_SITE_GROUPS = {"AGR", "EQB", "ERT", "FIR", "FLD", "OTH", "WTH", "WTR"}
_P_NIGHT_GROUPS = {"EQB", "FIR", "WTR"}
_P_HOMELY = re.compile(r"\b(?:house|home|bedroom|we|my|our|evacuated|subdivision)\b", re.I)
_STREET = re.compile(r"\bstreet\b|on the way home|mugging", re.I)
_PET = re.compile(r"\b(dog|puppy|cat)\b", re.I)
# Consequences that can follow the first event in the same peril family (ambiguous items).
_P_FOLLOWS = {
    "PRL-WTH-01": ("PRL-WTH-09",), "PRL-WTH-02": ("PRL-WTH-09",), "PRL-WTH-03": ("PRL-WTH-09",),
    "PRL-WTH-04": ("PRL-WTH-09",), "PRL-WTH-06": ("PRL-WTH-07",),
    "PRL-EQB-01": ("PRL-EQB-05",), "PRL-EQB-02": ("PRL-EQB-05",), "PRL-EQB-04": ("PRL-EQB-02", "PRL-EQB-05"),
    "PRL-CYB-01": ("PRL-CYB-02",), "PRL-CYB-03": ("PRL-CYB-02",),
    "PRL-MAR-05": ("PRL-MAR-01", "PRL-MAR-04"), "PRL-TRV-03": ("PRL-TRV-01",),
    "PRL-OTH-02": ("PRL-OTH-03",), "PRL-VEH-05": ("PRL-VEH-06",), "PRL-VEH-08": ("PRL-VEH-07", "PRL-VEH-09"),
}
# Secondary cues that contradict a first event ("no flames here", "on a calm day").
_P_NOT_AFTER = re.compile(r"no flames|next door|neighbo|with no storm|not an attack|no hack|on a calm day|"
                          r"with no fire|on its own|for months|for a while|after every", re.I)
_WINTER = {11, 12, 1, 2, 3}
_ALL_MONTHS = set(range(1, 13))
# Months a peril can happen in (US): by code, then by the first matching cue rule.
_SEASON_CODE = {"PRL-WTH-06": _WINTER, "PRL-WTH-07": _WINTER, "PRL-WTH-08": _WINTER,
                "PRL-WTH-02": set(range(6, 12)), "PRL-FLD-02": set(range(6, 12)), "PRL-WTH-03": set(range(3, 9)),
                "PRL-WTH-04": set(range(4, 10)), "PRL-AGR-01": set(range(4, 10)), "PRL-AGR-02": set(range(3, 8)),
                "PRL-AGR-03": {3, 4, 5, 9, 10, 11}, "PRL-FIR-03": set(range(6, 12)),
                "PRL-FIR-05": {10, 11, 12, 1, 2, 3}}
_SEASON_CUE = [
    (re.compile(r"late frost|blossom|young plants", re.I), {3, 4, 5}),
    (re.compile(r"early freeze|before harvest", re.I), {9, 10, 11}),
    (re.compile(r"skiing", re.I), {12, 1, 2, 3}),
    (re.compile(r"dry summer", re.I), {8, 9, 10, 11}),
    (re.compile(r"hurricane|tropical storm|named storm|storm surge|tidal surge", re.I), set(range(6, 12))),
    (re.compile(r"wildfire|bushfire|brush fire|forest fire", re.I), set(range(6, 12))),
    (re.compile(r"tornado|twister|funnel cloud", re.I), set(range(3, 9))),
    (re.compile(r"\bhail", re.I), set(range(4, 10))),
    (re.compile(r"drought|dry spell|no rain all season|in the heat|dry conditions", re.I), set(range(4, 10))),
    (re.compile(r"\bic[ey]\b|\bicy\b|icicle|\bsnow|frozen|freez|frost|cold snap|meltwater", re.I), _WINTER),
]


def _peril_months(code: str, cues: list[str]) -> set[int]:
    months = set(_SEASON_CODE.get(code, _ALL_MONTHS))
    for cue in cues:
        for pat, allowed in _SEASON_CUE:
            if pat.search(cue):
                months &= allowed
                break
    return months


def _setting(code: str, cue: str) -> str:
    """Where the loss happens, so two cues in one item can share a scene: a street robbery is not
    a theft from a shed, and a payment fraud has no graffiti."""
    group = code.split("-")[1] if code.count("-") >= 2 else ""
    if code == "PRL-CRM-03":
        return "street" if _STREET.search(cue) else "premises"
    if code in ("PRL-CRM-05", "PRL-CRM-07") or group in ("LIA", "WKC"):
        return code
    if group == "VEH":
        return "parked" if code in ("PRL-VEH-04", "PRL-VEH-07", "PRL-VEH-08", "PRL-VEH-09") else "road"
    return "premises" if group == "CRM" else group


def _compatible(code: str, cue: str, ocode: str, ocue: str, veh: str | None) -> bool:
    if veh is not None and _veh_type(ocue) not in (None, veh):
        return False
    a, b = _PET.search(cue), _PET.search(ocue)
    if a and b and a.group(1).lower().replace("puppy", "dog") != b.group(1).lower().replace("puppy", "dog"):
        return False
    return bool(_peril_months(code, [cue, ocue]))


def _peril_amount(code: str, text_cues: list[str]) -> tuple[float, float]:
    group = code.split("-")[1] if code.count("-") >= 2 else ""
    lo, hi = _P_AMT_CODE.get(code) or _P_AMT.get(group) or _P_AMT_UNKNOWN
    if code == "PRL-CRM-03" and any(_STREET.search(c) for c in text_cues):
        lo, hi = 100, 2500
    if any(_SMALL.search(c) for c in text_cues):
        hi = min(hi, _SMALL_CAP)
        lo = min(lo, hi / 4)
    return lo, hi


def _peril_obj(rng: random.Random, code: str, group: str, cue: str) -> str:
    if code == "PRL-CRM-03":
        return rng.choice(["the insured's bag and phone", "the insured's phone", "a wallet and phone"]
                          if _STREET.search(cue) else ["the day's takings", "cash from the till"])
    if group == "PET":
        m = _PET.search(cue)
        return "the insured's " + m.group(1).lower().replace("puppy", "dog") if m else "the family pet"
    obj = rng.choice(_P_OBJ_CODE.get(code) or _P_OBJ.get(group, _P_OBJ_PROPERTY))
    # When the cue names the damaged structure, that structure is the item claimed.
    hit = _STRUCT.search(cue)
    if hit and code not in _P_OBJ_CODE and group not in _P_OBJ:
        obj = "the " + hit.group(1).lower()
    return obj


def _peril(rng: random.Random, difficulty: str) -> dict:
    labels = _LABELS["peril"]
    if not labels:
        raise RuntimeError("taxonomy perils has no labels")
    label = rng.choice(labels)
    code = label["code"]
    cue = rng.choice(_cues(label, us=True))
    group = code.split("-")[1] if code.count("-") >= 2 else ""
    veh = None
    if group == "VEH":
        veh = _veh_type(cue) or rng.choice(["car", "car", "van", "truck"])
        obj = rng.choice(_P_VEH_OBJ[veh])
    else:
        obj = _peril_obj(rng, code, group, cue)
    ocue, follows = "", False
    if difficulty in ("ambiguous", "adversarial"):
        # The other cue must fit the same scene, season, vehicle and animal; an ambiguous item
        # prefers a consequence that can follow the first event.
        by_code = {lab["code"]: lab for lab in labels}
        if difficulty == "ambiguous" and code in _P_FOLLOWS:
            pool = [(c, x) for c in _P_FOLLOWS[code] for x in _cues(by_code[c], us=True)
                    if not _P_NOT_AFTER.search(x) and _compatible(code, cue, c, x, veh)]
            if pool:
                ocue, follows = rng.choice(pool)[1], True
        if not ocue:
            pool = [(lab["code"], x) for lab in labels if lab["code"] != code and _parent(lab) == _parent(label)
                    for x in _cues(lab, us=True)
                    if _setting(lab["code"], x) == _setting(code, cue) and _compatible(code, cue, lab["code"], x, veh)]
            if pool:
                ocue = rng.choice(pool)[1]
    months = _peril_months(code if difficulty != "missing" else "", [cue, ocue] if difficulty != "missing" else [])
    loss_d = common.date_between(rng)
    for _ in range(400):
        if loss_d.month in months:
            break
        loss_d = common.date_between(rng)
    lo, hi = _peril_amount(code if difficulty != "missing" else "", [cue, ocue])
    raw = common.amount(rng, lo, hi)
    # First-notice estimates and reserves are round figures, never to the cent.
    est = min(max(round(raw, -3 if raw >= 10000 else -2 if raw >= 1000 else -1), lo), hi)
    amt = common.fmt_amount(est, "USD", rng.choice([0, 1]))
    ramt = "$" + f"{max(100.0, round(raw, -3 if raw >= 20000 else -2)):,.0f}"
    fill = {"date": _fmt(rng, loss_d), "obj": obj, "obj_cap": _cap(obj), "amt": amt, "ramt": ramt, "cue": cue,
            "cue_cap": _cap(cue)}
    claim = common.case_ref(rng, rng.choice(["CLM", "FNOL", "CL"]))
    call = rng.random() >= 0.4
    caller = rng.choice(["insured", "insured", "broker"])
    if code == "PRL-CRM-03" or _setting(code, cue) == "street":
        caller = "insured"
    protect = [cue, amt, ramt, fill["date"]]
    if difficulty == "missing":
        code = UNKNOWN
        text = rng.choice(_P_MISSING_CALL[caller] if call else _P_MISSING).format(**fill)
        protect = [amt, ramt, fill["date"]]
    elif call:
        text = rng.choice(_P_CALL[caller]).format(**fill)
    else:
        site = group in _P_SITE_GROUPS or _setting(code, cue) == "premises"
        night = (group in _P_NIGHT_GROUPS or code in ("PRL-CRM-01", "PRL-CRM-06", "PRL-OTH-01", "PRL-OTH-02",
                                                      "PRL-OTH-03")) and code != "PRL-FIR-03" \
            and not _P_HOMELY.search(cue) and not _P_HOMELY.search(ocue)
        frames = [t for t, need in _P_FORM if need == "any" or (need == "site" and site)
                  or (need == "night" and night)]
        text = rng.choice(frames).format(**fill)
    if difficulty != "missing" and ocue:
        protect.append(ocue)
        yr = rng.randint(2019, 2024)
        who = "Caller" if call else "Insured"
        if difficulty == "ambiguous" and follows:
            text += " " + rng.choice([
                f"This then led to {ocue}, which caused most of the cost.",
                f"The resulting damage looks like {ocue}, but that followed from the first event.",
                f"Secondary loss: {ocue}, a consequence of the above.",
            ])
        elif difficulty == "ambiguous":
            text += " " + rng.choice([
                f"{who} first thought it was {ocue}, but now says it was the above.",
                f"{who} first suspected {ocue}; the cause above was confirmed later.",
            ])
        elif call:
            text += " " + rng.choice([
                f"Caller confirms it was not {ocue}.",
                f"Caller mentions a prior claim in {yr} for {ocue}; not related.",
                f"Caller first said {ocue} but corrected this.",
            ])
        else:
            # A ruled-out cause from the same peril family is the one an adjuster would check.
            text = rng.choice([
                f"Insured confirms the loss was not caused by {ocue}. ",
                f"Adjuster ruled out {ocue}. ",
                f"Note: prior claim in {yr} was for {ocue}; not relevant here. ",
                f"Initial report said {ocue}, but that was wrong and has been corrected. ",
            ]) + text
    if call:
        # A call note carries call-note markers: who called, who took it and when.
        text = (f"CALL NOTE | {claim} | handler: {rng.choice(['claims desk', 'adjuster J. Testwell', 'FNOL team'])} "
                f"| caller: {caller if caller == 'broker' else rng.choice(['insured', 'insured (policyholder)'])}\n{text}")
        renderer = "call_note"
    else:
        status = "New" if "open a claim" in text or difficulty == "missing" else rng.choice(["Open", "Under review"])
        text = common.render_kv([("Claim", claim), ("Status", status), ("Notes", text)])
        renderer = "form"
    if difficulty == "noisy":
        text = _noisy(rng, text, protect)
    return {"input": text, "target": {"code": code}, "renderer": renderer,
            "meta": {"workflow": WORKFLOW["peril"], "difficulty": difficulty}}


# ------------------------------------------------------------------ lines of business

# Employee range per business, so a three-chair dental practice never has 400 staff.
_BIZ_SIZE = {
    "a family-run bakery": (3, 25), "a regional trucking firm": (20, 400), "a dental practice with 3 chairs": (4, 15),
    "a software consultancy": (5, 150), "a cold-storage warehouse": (10, 150), "a 60-seat restaurant": (10, 45),
    "a roofing contractor": (5, 80), "a hardware store": (4, 30), "a commercial landlord with 4 buildings": (2, 20),
    "a commercial landlord with 3 buildings": (2, 15), "a craft brewery": (6, 60), "a veterinary clinic": (5, 40),
    "a small plastics manufacturer": (15, 200), "a landscaping business": (4, 60), "an accounting firm": (3, 80),
    "a boutique hotel": (12, 80), "a used-car dealer": (4, 40), "a florist with one shop": (2, 8),
    "a small gift shop": (2, 10), "a parcel delivery company": (10, 250), "a general contractor": (8, 150),
    "a family farm with 900 acres": (2, 20), "an arable farming partnership": (2, 25),
    "a grain and soybean farm": (2, 25), "an apple orchard": (3, 40), "an online retailer": (5, 120),
    "an equipment rental company": (6, 90), "an independent jeweler": (2, 15), "a furniture importer": (5, 80),
    "a specialty food importer": (4, 60), "a commercial fishing operator": (3, 40),
    "an architecture practice": (4, 60), "a financial planning firm": (3, 50), "a management consultancy": (5, 150),
    "a graphic design studio": (2, 25), "a physical therapy clinic": (4, 30), "a bookkeeping and tax practice": (2, 20),
    "a roadside recovery firm": (4, 50), "an HVAC service company": (6, 90),
    "a regional distribution warehouse": (20, 250), "a small insurance agency office": (3, 20),
}
_RETAIL = ["a family-run bakery", "a hardware store", "a florist with one shop", "a small gift shop"]
_IMPORTERS = ["a furniture importer", "a specialty food importer"]
# Businesses that plausibly buy each commercial or specialty line.
_BIZ_BY_CODE = {
    "LOB-BOP": _RETAIL,
    "LOB-CA": ["a regional trucking firm", "a landscaping business", "a parcel delivery company",
               "a roofing contractor"],
    "LOB-CP": ["a cold-storage warehouse", "a small plastics manufacturer",
               "a commercial landlord with 4 buildings", "a craft brewery"],
    "LOB-GL": ["a 60-seat restaurant", "a roofing contractor", "a hardware store", "a boutique hotel"],
    "LOB-UMB": ["a regional trucking firm", "a commercial landlord with 4 buildings", "a boutique hotel",
                "a general contractor"],
    "LOB-WC": ["a small plastics manufacturer", "a landscaping business", "a roofing contractor",
               "a cold-storage warehouse"],
    "LOB-CR": ["a family farm with 900 acres", "an arable farming partnership", "a grain and soybean farm"],
    "LOB-CY": ["a software consultancy", "an accounting firm", "a dental practice with 3 chairs",
               "an online retailer"],
    "LOB-IM": ["a roofing contractor", "an equipment rental company", "a general contractor"],
    "LOB-OM": _IMPORTERS,
    "LOB-PL": ["a software consultancy", "an accounting firm", "an architecture practice",
               "a financial planning firm"],
}
# A cue that names a particular kind of firm overrides the line default (key: text in the cue).
_BIZ_BY_CUE = {
    "malpractice cover for the clinic": ["a dental practice with 3 chairs", "a veterinary clinic",
                                         "a physical therapy clinic"],
    "negligence claims against the accountants": ["an accounting firm", "a bookkeeping and tax practice"],
    "errors and omissions for the consultancy": ["a software consultancy", "a management consultancy"],
    "for the design work": ["an architecture practice", "a graphic design studio"],
    "our advice caused a client": ["a financial planning firm", "a management consultancy", "an accounting firm"],
    "the orchard crop": ["an apple orchard"],
    "hull and machinery on the workboat": ["a commercial fishing operator"],
    "stock on display and in transit": ["an independent jeweler"],
    "contractors' tools": ["a roofing contractor", "a general contractor"],
    "goods in transit by road": ["a parcel delivery company"] + _IMPORTERS,
    "mobile equipment like the excavator": ["a general contractor", "an equipment rental company"],
    "builder's risk": ["a general contractor", "a roofing contractor"],
    "cover for an office": ["an accounting firm", "a small insurance agency office"],
    "for a small shop": _RETAIL,
    "low-hazard retail risk": _RETAIL,
    "liability for the shop": _RETAIL,
    "for the warehouse staff": ["a cold-storage warehouse", "a regional distribution warehouse"],
    "for the crew": ["a roofing contractor", "a landscaping business", "a general contractor"],
    "our work damaged a client's property": ["a roofing contractor", "a landscaping business", "a general contractor"],
    "customers visiting the premises": ["a 60-seat restaurant", "a hardware store", "a boutique hotel"],
    "products and completed operations": ["a small plastics manufacturer", "a craft brewery", "a roofing contractor"],
    "company cars and a tow truck": ["a roadside recovery firm", "a used-car dealer"],
    "the delivery vans": ["a parcel delivery company", "a family-run bakery"],
    "box trucks": ["a regional trucking firm", "a parcel delivery company"],
    "the service trucks": ["a landscaping business", "a roofing contractor", "an HVAC service company"],
    "the warehouse building": ["a cold-storage warehouse", "a furniture importer"],
    "at the factory": ["a small plastics manufacturer", "a craft brewery"],
    "three commercial buildings": ["a commercial landlord with 3 buildings"],
    "imported containers": _IMPORTERS,
    "overseas suppliers": _IMPORTERS,
    "on board ship": _IMPORTERS,
    "warehouse to warehouse": _IMPORTERS,
}
# Annual premium (USD) per line.
_L_PREM = {"LOB-PET": (150, 1200), "LOB-TRV": (40, 600), "LOB-RN": (100, 450), "LOB-HO": (700, 6000),
           "LOB-PA": (500, 4000), "LOB-BOP": (600, 6000), "LOB-CA": (3000, 150000), "LOB-CP": (2000, 90000),
           "LOB-GL": (800, 40000), "LOB-UMB": (2000, 60000), "LOB-WC": (1500, 120000), "LOB-CR": (3000, 80000),
           "LOB-CY": (1000, 30000), "LOB-IM": (500, 20000), "LOB-OM": (2000, 60000), "LOB-PL": (1000, 40000)}
_REV_PER_EMP = (60000, 250000)


def _biz_options(code: str, cue: str) -> list[str]:
    for key, opts in _BIZ_BY_CUE.items():
        if key in cue:
            return opts
    return _BIZ_BY_CODE.get(code, [])


def _allowed_biz(code: str, labels: list[dict]) -> set[str]:
    out = set(_BIZ_BY_CODE.get(code, []))
    for lab in labels:
        if lab["code"] == code:
            for c in _cues(lab, us=True):
                out.update(_biz_options(code, c))
    return out


_L_TEMPL = [
    "Submission: {biz}, {emp} employees, revenue {rev}. Requested cover: {cue}. Effective {date}.",
    "New business request from broker. Insured is {biz}. They need cover for {cue}. Limit requested {lim}.",
    "Renewal summary - insured: {biz}. Policy covers {cue}. Expiring premium {prem}; renewal date {date}.",
    "Please quote: {biz} ({emp} staff). Main exposure is {cue}. Target inception {date}.",
    "Policy summary. Named insured runs {biz}. Coverage: {cue}. Limit {lim}, deductible {ded}.",
    "Broker note {date}: client is {biz} looking to place {cue}. Prior carrier non-renewed.",
    "Underwriting referral. Risk: {biz}. Cover sought: {cue}. Loss history clean for {yrs} years.",
    "Quote request for {biz}; wants protection for {cue}. Annual revenue about {rev}; {emp} employees.",
    "Application received {date}. Applicant: {biz}. Purpose of cover: {cue}. Requested limit {lim}.",
]
_L_TEMPL_PERSONAL = [
    "Application received {date}. Applicant: {biz}. Cover requested: {cue}. Requested limit {lim}.",
    "Please quote: {biz}. Wants cover for {cue}. Target start date {date}.",
    "Renewal summary - policyholder: {biz}. Policy covers {cue}. Expiring premium {prem}; renewal date {date}.",
    "Agent note {date}: {biz} is looking to place {cue}. No claims in the last {yrs} years.",
    "Policy summary. Named insured: {biz}. Coverage: {cue}. Limit {lim}, deductible {ded}.",
]
_L_MISSING_PERSONAL = [
    "Application received {date} from {biz}. Documents to follow. Please acknowledge.",
    "New inquiry from {biz}. Agent will confirm what cover is needed.",
    "Agent call {date}: {biz} wants a quote, no details yet.",
]
_L_PERSONAL_LIM = {"LOB-PET": [5, 10, 15], "LOB-TRV": [10, 50, 100], "LOB-RN": [25, 50, 100],
                   "LOB-HO": [300, 500, 750], "LOB-PA": [100, 300, 500]}
_L_MISSING = [
    "Submission received from broker on {date} for {biz}. Documents to follow. Please acknowledge.",
    "New inquiry: {biz}, {emp} employees. Broker will confirm what cover is needed.",
    "Renewal file for {biz} opened {date}. Schedule not attached.",
    "Broker call {date}: client is {biz}, wants a quote, no details yet.",
]


def _lob(rng: random.Random, difficulty: str) -> dict:
    labels = _LABELS["lob"]
    if not labels:
        raise RuntimeError("taxonomy lines_of_business has no labels")
    label = rng.choice(labels)
    code = label["code"]
    cue = rng.choice(_cues(label, us=True))
    personal = "personal" in str(label.get("parent", "")).lower()
    if personal:
        p = common.person(rng)
        biz = rng.choice([f"{p['full']}, an individual", f"{p['full']} (personal client)",
                          f"{p['full']} for the {p['last']} household", f"{p['full']}, a returning customer"])
        lims = _L_PERSONAL_LIM.get(code, [100, 300, 500])
        deds = [100, 250, 500, 1000]
        emp = 1
    else:
        biz = rng.choice(_biz_options(code, cue) or _RETAIL)
        lims = [5000, 10000, 25000] if code == "LOB-UMB" else [250, 500, 1000, 2000, 5000]
        deds = [500, 1000, 2500, 5000, 10000]
        emp = rng.randint(*_BIZ_SIZE.get(biz, (2, 60)))
    prem = common.amount(rng, *_L_PREM.get(code, (500, 20000)))
    rev = max(50000.0, round(emp * rng.uniform(*_REV_PER_EMP), -4))
    fill = {"biz": biz, "emp": emp, "date": _date(rng),
            "rev": common.fmt_amount(rev, "USD", 0).replace(".00", ""),
            "lim": common.fmt_amount(rng.choice(lims) * 1000.0, "USD", 0).replace(".00", ""),
            "ded": common.fmt_amount(rng.choice(deds) * 1.0, "USD", 0).replace(".00", ""),
            "prem": common.fmt_amount(prem, "USD", 0),
            "yrs": rng.randint(2, 10), "cue": cue}
    stamps = [fill["date"], fill["rev"], fill["lim"], fill["ded"], fill["prem"], biz,
              f"{emp} employees", f"({emp} staff)"]
    protect = [cue] + stamps
    if difficulty == "missing":
        code = UNKNOWN
        text = rng.choice(_L_MISSING_PERSONAL if personal else _L_MISSING).format(**fill)
        protect = stamps
    else:
        text = rng.choice(_L_TEMPL_PERSONAL if personal else _L_TEMPL).format(**fill)
        if difficulty in ("ambiguous", "adversarial"):
            # The other cover must also make sense for this insured.
            ocue = ""
            for _ in range(12):
                other = _sibling(rng, labels, label, same_parent=True)
                cand = rng.choice(_cues(other, us=True))
                if personal or not any(k in cand for k in _BIZ_BY_CUE) or biz in _biz_options(other["code"], cand):
                    ocue = cand
                    break
            if ocue:
                protect.append(ocue)
                if difficulty == "ambiguous":
                    text += " " + rng.choice([
                        f"They already hold cover for {ocue} with another carrier; this request is only for {cue}.",
                        f"Also mentioned {ocue}, but the quote is for {cue} only.",
                        f"{_cap(ocue)} is placed elsewhere and renews later; please quote {cue} now.",
                    ])
                else:
                    text = rng.choice([
                        f"Insured does not need cover for {ocue}. ",
                        f"Not a request for {ocue}. ",
                        f"Previous submission (declined {rng.randint(2021, 2025)}) was for {ocue}. ",
                    ]) + text
    if rng.random() < 0.4:
        text = common.render_kv([("Ref", common.case_ref(rng, "SUB")), ("Broker", rng.choice(
            ["Example Brokers LLC", "Sample Risk Partners", "Demo Insurance Agency"])), ("Summary", text)])
    renderer = "form"
    if difficulty == "noisy":
        text = _noisy(rng, text, protect)
    return {"input": text, "target": {"code": code}, "renderer": renderer,
            "meta": {"workflow": WORKFLOW["lob"], "difficulty": difficulty}}


# ------------------------------------------------------------------ entry points

def generate_one(rng: random.Random, subtask: str, difficulty: str) -> dict:
    """Return {"input", "target", "renderer", "meta"} for one item."""
    if subtask not in SUBTASKS:
        raise ValueError(f"unknown subtask {subtask!r}")
    if difficulty not in common.DIFFICULTIES:
        raise ValueError(f"unknown difficulty {difficulty!r}")
    if subtask.startswith("complaint"):
        return _complaint(rng, subtask, difficulty)
    if subtask == "peril":
        return _peril(rng, difficulty)
    return _lob(rng, difficulty)


def realistic() -> list[dict]:
    """Twenty agent-written stand-ins (not human gold) from realistic/b-code.jsonl."""
    rows = common.read_jsonl(common.REALISTIC_DIR / f"{PACK}.jsonl")
    return [r for r in rows if r.get("subtask") in SUBTASKS]


# ------------------------------------------------------------------ plausibility checks

_AMT_RE = re.compile(r"(?:[$£]\s?|\b(?:USD|GBP)\s)(\d[\d,]*(?:\.\d+)?)|\b(\d[\d,]*(?:\.\d+)?)\s(?:USD|GBP)\b")
_SLASH_DATE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b")
_MON = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*"
_DAY_FIRST = re.compile(r"\b\d{1,2}\s+" + _MON + r"\.?\s+\d{4}\b")
_MONTH_FIRST = re.compile(r"\b" + _MON + r"\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}\b")
_NOT_CALLER = re.compile(r"\bcaller (?:reports|says|states|advised)\b", re.I)
_CALL_WRITTEN = re.compile(r"\b(?:am|is|are)\s+writing\b|\bwriting to\b|\battach(?:ed|ment)?\b|\benclos(?:ed|ure)\b",
                           re.I)
_HEAD_DATE = re.compile(r"^Date: (.+)$|^Submitted: (.+)$|^CALL NOTE \|.*\| ([^|\n]+)$", re.M)
_LABEL_CODES = {sub: {x["code"] for x in labels} for sub, labels in _LABELS.items()}
_LABEL_BY_CODE = {x["code"]: x for labels in _LABELS.values() for x in labels}
_PERIL_CUES_US = [c for lab in _LABELS["peril"] for c in _cues(lab, us=True)]


def _amounts(text: str) -> list[float]:
    out = []
    for m in _AMT_RE.finditer(text):
        raw = (m.group(1) or m.group(2) or "").replace(",", "")
        try:
            out.append(float(raw))
        except ValueError:
            pass
    return out


def _check_locale(uk: bool, text: str) -> list[str]:
    probs = []
    if uk:
        if "$" in text or re.search(r"\bUSD\b", text):
            probs.append("UK document uses USD")
        if any(int(m.group(2)) > 12 for m in _SLASH_DATE.finditer(text)):
            probs.append("UK document uses a MM/DD date")
        if _MONTH_FIRST.search(text):
            probs.append("UK document uses a month-first date")
        m = _US_ONLY.search(text)
        if m:
            probs.append(f"UK document uses US wording: {m.group(0)!r}")
    else:
        if "£" in text or re.search(r"\bGBP\b", text):
            probs.append("US document uses GBP")
        if any(int(m.group(1)) > 12 for m in _SLASH_DATE.finditer(text)):
            probs.append("US document uses a DD/MM date")
        if _DAY_FIRST.search(text):
            probs.append("US document uses a day-first date")
        m = _UK_ONLY.search(text)
        if m:
            probs.append(f"US document uses UK wording: {m.group(0)!r}")
    return probs


def _check_complaint(subtask: str, text: str, label, renderer: str) -> list[str]:
    probs = []
    uk = subtask == "complaint_uk"
    if text.startswith("CALL NOTE |") or renderer == "call_note":
        if _CALL_WRITTEN.search(text.split("\n", 1)[1] if "\n" in text else ""):
            probs.append("call note uses written-document wording")
    elif _NOT_CALLER.search(text) or re.search(r"\bCust\b", text):
        probs.append("written document uses call-note wording")
    # A callback that never came cannot be promised on the day the complaint was made.
    m = re.search(r"called on (.+?) and was told someone would call back", text)
    head = _HEAD_DATE.search(text)
    if m and head and m.group(1).strip() == (head.group(1) or head.group(2) or head.group(3) or "").strip():
        probs.append("missed callback dated the same day as the complaint")
    amts = _amounts(text)
    if amts:
        lo, hi = (_UK_AMT if uk else _US_AMT).get(_parent(label), _UNKNOWN_AMT) if label else _UNKNOWN_AMT
        if not lo <= max(amts) <= hi:
            probs.append(f"amount {max(amts):,.2f} outside {lo}-{hi} for {_parent(label) if label else 'unknown product'}")
    if not uk:
        if label and _parent(label) == "Debt collection" and re.search(r"\b\d+\s+days?\s+late\b", text, re.I):
            probs.append("debt already in collections described as days late")
        own = {m.group(1).lower() for m in re.finditer(r"\b(?:my|our)\s+(?:\w+\s+)?(car|truck|van|motorcycle)\b",
                                                       text, re.I)}
        if len(own) > 1:
            probs.append(f"vehicle type inconsistent: {sorted(own)}")
    return probs


_ISO_D = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_LONG_D = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)"
                     r" \d{1,2}, \d{4}\b")
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]


def _loss_month(text: str) -> int | None:
    m = _ISO_D.search(text)
    if m:
        return int(m.group(2))
    m = _SLASH_DATE.search(text)
    if m:
        return int(m.group(1))
    m = _LONG_D.search(text)
    return _MONTHS.index(m.group(1)) + 1 if m else None


def _check_peril(code: str, text: str, label) -> list[str]:
    probs = []
    amts = _amounts(text)
    cues = [c for c in _PERIL_CUES_US if c in text]
    month = _loss_month(text)
    if label and month is not None and month not in _peril_months(code, cues):
        probs.append(f"loss month {month} is out of season for {code}")
    if text.startswith("CALL NOTE |") and re.search(r"\b(?:Adjuster site visit|Night security|Desk review|"
                                                    r"Broker notification|Policyholder statement)\b", text):
        probs.append("call note uses a claim-file frame")
    if "caller: broker" in text and re.search(r"\b(?:Insured called|Policyholder phoned|Caller reports)\b", text):
        probs.append("broker call written as the insured's call")
    if amts:
        lo, hi = _peril_amount(code if label else "", cues)
        if not lo <= max(amts) <= hi:
            probs.append(f"claimed amount {max(amts):,.2f} outside {lo:.0f}-{hi:.0f} for {code}")
    if code.startswith("PRL-VEH-"):
        own = set()
        for m in re.finditer(r"\bthe insured's (car|van|truck)\b|\bthe delivery (van)\b|\bthe pickup (truck)\b|"
                             r"\bmy (?:parked\s+)?(car|van|truck)\b", text, re.I):
            own.add(next(g for g in m.groups() if g).lower())
        if len(own) > 1:
            probs.append(f"insured vehicle type inconsistent: {sorted(own)}")
    return probs


def _check_lob(code: str, text: str, label) -> list[str]:
    probs = []
    biz = next((b for b in sorted(_BIZ_SIZE, key=len, reverse=True) if b in text), None)
    if biz and label and "personal" not in str(label.get("parent", "")).lower():
        allowed = _allowed_biz(code, _LABELS["lob"])
        if allowed and biz not in allowed:
            probs.append(f"{biz!r} does not fit line {code}")
    emp_m = re.search(r"\b(\d+) employees\b|\((\d+) staff\)", text)
    emp = int(emp_m.group(1) or emp_m.group(2)) if emp_m else None
    if biz and emp is not None:
        lo, hi = _BIZ_SIZE[biz]
        if not lo <= emp <= hi:
            probs.append(f"{emp} employees is implausible for {biz}")
    rev_m = re.search(r"revenue (?:about )?\$([\d,]+)", text)
    if rev_m and emp:
        per = float(rev_m.group(1).replace(",", "")) / emp
        if not 20000 <= per <= 600000:
            probs.append(f"revenue per employee {per:,.0f} is implausible")
    prem_m = re.search(r"premium \$([\d,]+(?:\.\d+)?)", text)
    if prem_m and code in _L_PREM:
        lo, hi = _L_PREM[code]
        val = float(prem_m.group(1).replace(",", ""))
        if not lo * 0.9 <= val <= hi * 1.1:
            probs.append(f"premium {val:,.0f} outside {lo}-{hi} for {code}")
    return probs


def check_item(subtask: str, text: str, target: dict, meta: dict) -> list[str]:
    """Plausibility and gold-consistency problems in one item (empty list when fine): gold and linked
    codes exist, amounts fit the product, peril or line, the wording fits the channel, locale (dates,
    currency, spelling) is not mixed, and vehicles and firm types are coherent."""
    if subtask not in _LABEL_CODES:
        return [f"unknown subtask {subtask!r}"]
    probs: list[str] = []
    meta = meta or {}
    code = str((target or {}).get("code", ""))
    if code != UNKNOWN and code not in _LABEL_CODES[subtask]:
        probs.append(f"gold code {code} is not in taxonomy {_ALL_TAXONOMY[subtask]}")
    for key, val in sorted((meta.get("linked_codes") or {}).items()):
        if val != UNKNOWN and val not in _LABEL_BY_CODE:
            probs.append(f"linked code {key}={val} is not in the b-code taxonomies")
    label = _LABEL_BY_CODE.get(code)
    probs += _check_locale(subtask == "complaint_uk", text)
    if subtask.startswith("complaint"):
        probs += _check_complaint(subtask, text, label, str(meta.get("renderer") or ""))
    elif subtask == "peril":
        probs += _check_peril(code, text, label)
    else:
        probs += _check_lob(code, text, label)
    return probs
