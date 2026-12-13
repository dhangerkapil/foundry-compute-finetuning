"""Author the b-extract sealed-v3 set (task T81). Deterministic: fixed seed.

Run with the repo .venv:  .venv\\Scripts\\python.exe data\\packs\\b-extract\\sealed-v3\\author.py
Writes src.jsonl, sealed.jsonl, sealed.meta.jsonl and the round-3 schemas and prompts.
Validation lives in check.py next to this file.
"""
import json
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PACK = "b-extract"
R = random.Random(81_2026_1211)

# ----------------------------------------------------------------- pools
FIRST_US = ["Marcus", "Dana", "Priya", "Tomasz", "Leah", "Andre", "Rosalind", "Kenji", "Yolanda", "Brett",
            "Ifeoma", "Caleb", "Marisol", "Devon", "Harriet", "Wendell", "Sunita", "Gareth", "Noor", "Felix",
            "Imani", "Ezra", "Colleen", "Raul", "Bianca", "Theo", "Lorna", "Desmond"]
FIRST_UK = ["Aisling", "Callum", "Bethan", "Rhys", "Siobhan", "Oliver", "Niamh", "Hamish", "Imogen", "Tariq",
            "Fiona", "Euan", "Poppy", "Declan", "Saoirse", "Kwame", "Elspeth", "Rupert", "Anwen", "Joel",
            "Morag", "Idris", "Harriet", "Lowri"]
LAST = ["Okafor", "Lindqvist", "Marchetti", "Halloran", "Brennan-Watts", "Szymanski", "Delacroix", "Pemberton",
        "Achterberg", "Nakamura", "Quillfeather", "Ravensworth", "Tembo", "Castellano", "Fairbairn", "Holloway",
        "Ibarra", "Kowalczyk", "Lachance", "Mbeki-Rowe", "Oyelaran", "Pradhan", "Sandoval", "Thistlewood",
        "Varga", "Whitcombe", "Yardley", "Zielinski", "Abernethy", "Grantham", "Dunmore", "Esterhuizen",
        "Fenwick", "Gallagher-Ross", "Hartigan", "Iwu", "Jessop", "Kilbride", "Lomax", "Moorcroft"]
MIDDLE = ["Anne", "James", "Marie", "Lee", "Rose", "Edward", "Grace", "Paul", "Louise", "Thomas"]
NICK = {"Katherine": "Kate", "Jonathan": "Jon", "Rosalind": "Ros", "Theodore": "Theo", "Margaret": "Maggie",
        "Bianca": "Bee", "Desmond": "Des", "Elspeth": "Elsie", "Rupert": "Rupe", "Wendell": "Wen",
        "Harriet": "Hattie", "Colleen": "Coll", "Gareth": "Gaz", "Siobhan": "Shiv", "Callum": "Cal",
        "Imogen": "Immy", "Oliver": "Ollie", "Rhys": "Rhys", "Marcus": "Marc", "Priya": "Pri"}
STREETS = ["Larkspur Lane", "Harbor View Drive", "Quarry Road", "Elm Terrace", "Station Approach", "Mill Race Close",
           "Cedar Hollow Way", "Foundry Street", "Kingfisher Court", "Orchard Rise", "Beacon Hill Road", "Tannery Row",
           "Wexford Avenue", "Copper Beech Drive", "Ropewalk Lane", "Signal Box Road", "Granary Wharf", "Pinfold Street",
           "Bramble Crescent", "Lantern Way", "Ironbridge Parkway", "Saltmarsh Road", "Wheelwright Close", "Ferry Lane"]
US_CITIES = [("Dayton", "OH", "45402"), ("Fort Wayne", "IN", "46802"), ("Spokane", "WA", "99201"),
             ("Chattanooga", "TN", "37402"), ("Boise", "ID", "83702"), ("Lancaster", "PA", "17602"),
             ("Tulsa", "OK", "74103"), ("Savannah", "GA", "31401"), ("Rochester", "MN", "55902"),
             ("Fresno", "CA", "93721"), ("Reno", "NV", "89501"), ("Burlington", "VT", "05401"),
             ("Wichita", "KS", "67202"), ("Albany", "NY", "12207"), ("Mobile", "AL", "36602")]
UK_CITIES = [("Leeds", "LS2 7HY"), ("Bristol", "BS1 6QF"), ("Norwich", "NR2 4SX"), ("Derby", "DE1 2RT"),
             ("Swansea", "SA1 3LU"), ("Aberdeen", "AB10 1XG"), ("Exeter", "EX1 1QA"), ("Preston", "PR1 2HE"),
             ("Ipswich", "IP1 3QJ"), ("Carlisle", "CA3 8LP"), ("Bath", "BA1 5LS"), ("Wrexham", "LL11 1AY")]
EU_CITIES = [("Ghent", "9000", "BE"), ("Utrecht", "3511 AB", "NL"), ("Cork", "T12 X2C4", "IE"), ("Lyon", "69002", "FR")]

US_BANKS = [("Northgate Federal Bank", "northgatebank.example.com"), ("Cobalt Ridge Credit Union", "cobaltridge.example.org"),
            ("Harborline Bank", "harborline.example.com"), ("Prairie Mutual Bank", "prairiemutual.example.net")]
UK_BANKS = [("Kestrel & Vale Bank", "kestrelvale.example.co.uk"), ("Thamesmead Building Society", "thamesmeadbs.example.org"),
            ("Albion Northern Bank", "albionnorthern.example.com"), ("Greystone Bank plc", "greystone.example.net")]
MERCHANTS = ["BrightPath Fitness", "Lumen Home Goods", "Corvid Travel Ltd", "Saltbox Grocers", "Petal & Pine Florists",
             "TrueNorth Electronics", "Vantage Streaming", "Quayside Fuel", "Ember Kitchen Co", "Halcyon Hotels",
             "Moss Lane Garage", "Orbit Mobile", "Juniper Pharmacy", "Ridgeway Outdoor"]

# ----------------------------------------------------------------- formatting
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def fd(d, style):
    m = MONTHS[d.month - 1]
    return {
        "iso": d.isoformat(),
        "us": f"{d.month:02d}/{d.day:02d}/{d.year}",
        "us_long": f"{m} {d.day}, {d.year}",
        "us_abbr": f"{m[:3]} {d.day}, {d.year}",
        "uk": f"{d.day:02d}/{d.month:02d}/{d.year}",
        "uk_long": f"{d.day} {m} {d.year}",
        "abbr": f"{d.day:02d}-{m[:3]}-{d.year}",
        "dots": f"{d.day:02d}.{d.month:02d}.{d.year}",
        "compact": f"{d.year}{d.month:02d}{d.day:02d}",
    }[style]


ALL_DATE_STYLES = ["iso", "us", "us_long", "us_abbr", "uk", "uk_long", "abbr", "dots", "compact"]


def date_style(locale, numeric_ok=True):
    pool = {"US": ["iso", "us", "us_long", "us_abbr", "abbr"],
            "UK": ["iso", "uk", "uk_long", "abbr"],
            "EU": ["iso", "dots", "uk_long", "abbr"]}[locale]
    return R.choice(pool)


def fdl(d, locale, style=None):
    """Locale date; numeric day/month formats only when unambiguous (day > 12 or day == month)."""
    style = style or date_style(locale)
    if style in ("us", "uk", "dots") and d.day <= 12 and d.day != d.month:
        style = "us_long" if locale == "US" else "uk_long"
    return fd(d, style)


CUR = {"US": ("$", "USD"), "UK": ("£", "GBP"), "EU": ("€", "EUR")}


def money(x, locale, style=None):
    sym, code = CUR[locale]
    style = style or R.choice(["sym", "sym", "code", "plain"])
    if locale == "EU" and style != "sym":
        s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"EUR {s}"
    if style == "sym":
        return f"{sym}{x:,.2f}"
    if style == "code":
        return f"{code} {x:,.2f}"
    return f"{x:,.2f}"


def g2(x):
    return f"{x:.2f}"


def phone(locale, rng=None):
    rng = rng or R
    n = rng.randint(0, 99)
    if locale == "US":
        area = rng.choice(["312", "614", "208", "405", "509", "802"])
        return rng.choice([f"{area}-555-01{n:02d}", f"({area}) 555-01{n:02d}"])
    if locale == "UK":
        return rng.choice([f"+44 20 555-01{n:02d}", f"0161 555-01{n:02d}"])
    return f"+32 9 555-01{n:02d}"


def person(locale):
    first = R.choice(FIRST_US if locale != "UK" else FIRST_UK)
    return first, R.choice(LAST)


def rand_date(start=date(2026, 1, 5), end=date(2026, 11, 20)):
    return start + timedelta(days=R.randint(0, (end - start).days))


def V(value, k):
    return {"value": value, "source_document": (k if value != "UNKNOWN" else None)}


def packet(docs):
    n = len(docs)
    out = []
    for k, d in enumerate(docs, 1):
        out.append(f"=== Document {k} of {n}: {d['type']}, {d['date']}, {d['source']} ===\n{d['body'].strip()}\n")
    return "\n".join(out)


def table(headers, rows, broken=0.0, right=()):
    cols = len(headers)
    w = [max(len(str(r[i])) for r in [headers] + rows) for i in range(cols)]

    def line(r, brk=False):
        if brk:
            return " | ".join(str(c) for c in r)
        return " | ".join((str(c).rjust(w[i]) if i in right else str(c).ljust(w[i])) for i, c in enumerate(r)).rstrip()

    out = [line(headers), "-+-".join("-" * x for x in w)]
    for r in rows:
        out.append(line(r, R.random() < broken))
    return "\n".join(out)


def ocr(s, rate=0.08):
    sub = {"l": "1", "o": "0", "e": "c", "S": "5", "I": "l", "m": "rn", "B": "8"}
    out = []
    for word in s.split(" "):
        if len(word) > 3 and word.isalpha() and R.random() < rate:
            ch = [c for c in sub if c in word]
            if ch:
                c = R.choice(ch)
                word = word.replace(c, sub[c], 1)
        out.append(word)
    return " ".join(out)


def pick_n(pool, n):
    return R.sample(pool, n)


# ================================================================= COMPLAINT
ISSUES = {
    "billing_error": [
        ("I was charged {amt} twice for the same order at {merchant}.", True, "charge"),
        ("My statement shows {amt} for a purchase at {merchant} that I returned and was told had been refunded.", True, "charge"),
        ("The interest on my last statement came to {amt}, which is nothing like the promotional rate I signed up for.", True, "interest charge"),
        ("You collected {amt} as my monthly payment when the agreed amount is much lower.", True, "payment"),
        ("A charge of {amt} from {merchant} appears on my statement for a subscription I cancelled in writing.", True, "charge"),
    ],
    "fees_charged": [
        ("You charged me a late fee of {amt} even though my payment went in on time.", True, "fee"),
        ("An overdraft fee of {amt} was applied while my salary was already showing as pending.", True, "fee"),
        ("There is a {amt} annual fee that your adviser told me would be waived for the first year.", True, "fee"),
        ("I was charged {amt} in foreign transaction fees on a card you sold to me as having no foreign fees.", True, "fee"),
        ("A returned payment fee of {amt} was added because of your own system outage.", True, "fee"),
    ],
    "unauthorized_transaction": [
        ("There is a payment of {amt} to {merchant} that I did not make.", True, "payment"),
        ("Someone used my card details to spend {amt} at {merchant} while the card was in my wallet.", True, "transaction"),
        ("A transfer of {amt} left my account to a payee I have never heard of.", True, "transfer"),
        ("I did not authorise the {amt} payment to {merchant} and I have never shopped there.", True, "payment"),
    ],
    "poor_service": [
        ("I have been on hold for over an hour three times and nobody ever calls me back.", False, None),
        ("The adviser in your branch was dismissive and told me to stop complaining.", False, None),
        ("Your chat agent closed the conversation twice without answering my question.", False, None),
        ("Every person I speak to gives me a different answer and none of them write anything down.", False, None),
    ],
    "servicing_delay": [
        ("My payment of {amt} was received weeks ago but still has not been applied to the loan.", True, "payment"),
        ("I asked for my overpayment of {amt} to be processed three weeks ago and nothing has happened.", True, "overpayment"),
        ("The refund of {amt} you promised on the phone has still not arrived.", True, "refund"),
        ("My request to change the payment date has been sitting with your team for over a month.", False, None),
    ],
    "credit_reporting_error": [
        ("My credit file shows a missed payment that I did not miss.", False, None),
        ("You reported the account to the credit agencies as in default even though it is up to date.", False, None),
        ("The credit report still lists this account as open with you although you closed it in the spring.", False, None),
    ],
    "collection_contact": [
        ("Your collections team has called me six times this week about a debt of {amt} that is not mine.", True, "debt"),
        ("I keep getting letters from a debt collector acting for you about {amt} that I already paid.", True, "debt"),
        ("Your agents phoned me at work after I asked them in writing not to.", False, None),
    ],
    "account_closure": [
        ("You closed my account without any warning and my direct debits bounced.", False, None),
        ("I received a letter saying my account is being closed and nobody can tell me why.", False, None),
        ("You shut my card down overnight with no explanation while I was abroad.", False, None),
    ],
}
AMT_RANGE = {"billing_error": (18, 1400), "fees_charged": (12, 95), "unauthorized_transaction": (25, 2600),
             "servicing_delay": (80, 4500), "collection_contact": (150, 3200)}
# v3.1 (F458): product family each issue sentence fits, aligned with ISSUES templates.
CR, DB, CU, LN, SV = "credit", "debit", "current", "loan", "savings"
COMPAT = {
    "billing_error": [{CR, DB, CU}, {CR, DB, CU}, {CR}, {CR, LN}, {CR, DB, CU}],
    "fees_charged": [{CR, LN}, {CU}, {CR}, {CR, DB}, {CR, LN}],
    "unauthorized_transaction": [{CR, DB, CU}, {CR, DB, CU}, {CU, SV}, {CR, DB, CU}],
    "poor_service": [{CR, DB, CU, LN, SV}] * 4,
    "servicing_delay": [{LN}, {LN}, {CR, DB, CU, LN}, {CR, LN}],
    "credit_reporting_error": [{CR, LN, CU}, {CR, LN}, {CR, CU, LN, SV}],
    "collection_contact": [{CR, LN, CU}, {CR, LN, CU}, {CR, LN, CU}],
    "account_closure": [{CU, DB}, {CU, DB, SV, CR}, {CR, DB, CU}],
}
PRODUCT_FAMILY = {"Cashback credit card": CR, "checking account": CU, "auto loan": LN, "personal loan": LN, "Platinum Travel card": CR,
                  "savings account": SV, "debit card": DB, "home equity line of credit": LN, "secured credit card": CR,
                  "current account": CU, "credit card": CR, "Gold Rewards credit card": CR, "packaged bank account": CU,
                  "instant access savings account": SV, "car finance agreement": LN, "overdraft": CU}
OUTCOMES = {
    "refund": ["Please refund the money to my account.", "I want that money paid back to me."],
    "reverse_charge": ["Please reverse the charge.", "I want the transaction taken off my account."],
    "waive_fees": ["Please waive the fees.", "I expect the fees to be removed."],
    "apology_compensation": ["I want an apology and compensation for my time.", "I expect a proper apology and some compensation."],
    "correct_credit_report": ["Please correct my credit file.", "I want the credit agencies told the truth so my file is fixed."],
    "stop_contact": ["Stop contacting me about this.", "I want the calls and letters to stop."],
    "fix_servicing": ["Please sort out my account so payments are applied properly.", "I want the account serviced properly from now on."],
    "reopen_account": ["Please reopen my account.", "I want my account reinstated."],
}
OUTCOME_FOR = {"billing_error": ["refund", "reverse_charge"], "fees_charged": ["waive_fees", "refund"],
               "unauthorized_transaction": ["refund", "reverse_charge"], "poor_service": ["apology_compensation"],
               "servicing_delay": ["fix_servicing", "refund"], "credit_reporting_error": ["correct_credit_report"],
               "collection_contact": ["stop_contact"], "account_closure": ["reopen_account"]}
# v3.1: tone filler is emotion and context only. No line may describe a service failure (F456).
TONE = [
    "I have been a loyal customer for more than ten years and I am frankly appalled.",
    "Honestly I cannot believe a bank of your size operates like this.",
    "I have screenshots of everything so please do not tell me this did not happen.",
    "My partner thinks I should just go to the ombudsman straight away, but I am giving you one chance.",
    "The stress of all this is keeping me awake at night.",
    "I have already told my friends and family to move their money elsewhere.",
    "I am putting everything in writing so there is a clear record.",
    "I would like someone senior to look at this.",
    "I am at the end of my tether with this.",
    "If this is how you treat long-standing customers I dread to think how you treat new ones.",
    "I have kept every receipt and statement in a folder since this started.",
    "I am not someone who complains lightly.",
    "I budget carefully every month and this has thrown everything out.",
    "I am really disappointed, because until now I have always recommended you.",
]
# Neutral background a customer gives about themselves; no new issue, no amounts.
BACKGROUND = [
    "I opened the {product} in {year} and until this year I never had a reason to contact you.",
    "I manage the household money and check every statement line by line when it arrives.",
    "I mainly use online banking and I keep copies of the statements as PDFs.",
    "My circumstances have not changed and my contact details on your system are correct.",
    "I am writing this on behalf of myself only; nobody else has access to the {product}.",
    "I have set out each point separately below so that nothing is missed.",
]
# Issue-specific detail that adds context to an issue already raised. No new issue, no amounts.
DETAIL = {
    "billing_error": ["I have checked the order confirmation and the receipt, and they do not match what you have taken.",
                      "The figure on the statement simply does not match the paperwork I have.",
                      "I can send you the confirmation emails if that would help."],
    "fees_charged": ["I do not remember that charge being explained when I took out the {product}.",
                     "I have read the terms again and I cannot see how the charge applies here.",
                     "I have screenshots showing the timing, which I can send if needed."],
    "unauthorized_transaction": ["I still have the card and I have never shared my security details with anyone.",
                                 "I have not lent the card or my phone to anyone in my household.",
                                 "I only noticed it when I looked at my online banking."],
    "poor_service": ["Each time I have to explain everything again from the start.",
                     "I would like the recordings of those contacts to be listened to."],
    "servicing_delay": ["I have the confirmation from my side showing when it was sent.",
                        "Each time I am told it is with the right team and will be done soon."],
    "credit_reporting_error": ["I found this when I checked my credit file online before applying for a mortgage.",
                               "I have a printout of the credit file that I can send you."],
    "collection_contact": ["I have kept a list of the dates and times of every call.",
                           "The letters are addressed to me but the details are not mine."],
    "account_closure": ["I relied on that account for my bills and wages.",
                        "The letter I received gives no reason at all."],
}
FIRM_FILL = [
    "We are sorry to hear about your experience and we understand how frustrating this must be.",
    "A member of our complaints team will review your account history and the calls you have made to us.",
    "If we need anything further from you we will contact you using the details on your account.",
    "In the meantime you do not need to do anything else.",
    "We have added a note to your account so that colleagues can see the complaint is being looked at.",
    "Please keep this letter for your records.",
]
PRODUCTS = {"US": ["Cashback credit card", "checking account", "auto loan", "personal loan", "Platinum Travel card",
                   "savings account", "debit card", "home equity line of credit", "secured credit card"],
            "UK": ["current account", "credit card", "personal loan", "Gold Rewards credit card", "packaged bank account",
                   "instant access savings account", "debit card", "car finance agreement", "overdraft"]}


def complaint_item(idx, plan):
    loc = plan["locale"]
    first, last = person(loc)
    name = f"{first} {last}"
    bank, bdom = R.choice(US_BANKS if loc == "US" else UK_BANKS)
    product = R.choice(PRODUCTS[loc])
    fam = PRODUCT_FAMILY[product]
    last4 = f"{R.randint(1000, 9999)}"
    n_iss = plan["n_issues"]
    usable = {c: [t for t, ok in zip(ISSUES[c], COMPAT[c]) if fam in ok] for c in ISSUES}
    usable = {c: v for c, v in usable.items() if v}
    while len(usable) < n_iss:
        product = R.choice(PRODUCTS[loc])
        fam = PRODUCT_FAMILY[product]
        usable = {c: [t for t, ok in zip(ISSUES[c], COMPAT[c]) if fam in ok] for c in ISSUES}
        usable = {c: v for c, v in usable.items() if v}
    issue_codes = R.sample(sorted(usable), n_iss)
    issues = []
    for code in issue_codes:
        tpl, has_amt, noun = R.choice(usable[code])
        merch = R.choice(MERCHANTS)
        amt = round(R.uniform(*AMT_RANGE[code]), 2) if has_amt else None
        if has_amt and R.random() < 0.3:
            amt = float(int(amt))
        issues.append({"code": code, "tpl": tpl, "amt": amt, "noun": noun, "merchant": merch})
    for it in issues:
        it["sentence"] = it["tpl"].format(amt=money(it["amt"], loc) if it["amt"] is not None else "", merchant=it["merchant"])

    n_docs = plan["n_docs"]
    # document plan: first contact + others in time order
    others_pool = ["firm_reply", "call_note", "followup", "internal_note"]
    others = []
    while len(others) < n_docs - 1:
        c = R.choice(others_pool + ["followup", "call_note"])
        if c in ("firm_reply", "internal_note") and c in others:
            continue
        others.append(c)
    # keep firm reply after first contact, sort lightly
    seq = ["first"] + others
    cust_docs = [i for i, s in enumerate(seq) if s in ("first", "call_note", "followup")]
    # assign issues to customer docs: first doc gets at least one
    raise_at = {}
    for j, it in enumerate(issues):
        raise_at[j] = 0 if j == 0 or len(cust_docs) == 1 else R.choice(cust_docs)
    # dates
    d0 = rand_date()
    dates = [d0]
    for _ in seq[1:]:
        # a scanned letter is logged on receipt 2 to 5 days later, so the next contact comes after that
        lo = 6 if len(dates) == 1 and plan["first_channel"] == "letter" else 1
        dates.append(dates[-1] + timedelta(days=R.randint(lo, lo + 8)))
    first_channel = plan["first_channel"]
    novel = first_channel in ("ticket_export", "social_dm") or plan.get("novel_extra", False)
    noise = []
    consistency = []
    superseded = False

    # last4 handling
    last4_state = R.random()
    last4_given = last4_state > 0.15
    last4_wrong = None
    if last4_given and plan.get("correct_last4") and "followup" in seq:
        last4_wrong = last4[:2] + last4[3] + last4[2] if last4[2] != last4[3] else last4[:3] + str((int(last4[3]) + 1) % 10)
    # amount correction
    amt_fix = None
    fix_doc = None
    amt_issues = [j for j, it in enumerate(issues) if it["amt"] is not None and raise_at[j] == 0]
    if plan.get("correct_amount") and amt_issues and "followup" in seq:
        j = R.choice(amt_issues)
        new = round(issues[j]["amt"] + R.choice([-1, 1]) * round(R.uniform(5, 60), 2), 2)
        if new <= 0:
            new = round(issues[j]["amt"] + 10.0, 2)
        amt_fix = (j, new)
    outcome_code = R.choice(OUTCOME_FOR[issues[0]["code"]]) if R.random() > 0.12 else None
    outcome_change = None
    if outcome_code and plan.get("change_outcome") and "followup" in seq:
        alts = [o for o in OUTCOMES if o != outcome_code and o in sum((OUTCOME_FOR[i["code"]] for i in issues), [])] or ["apology_compensation"]
        alts = [o for o in alts if o != outcome_code] or ["apology_compensation"]
        outcome_change = R.choice(alts)
    ref = f"CMP-{R.randint(100000, 999999)}"
    agent = f"{R.choice(FIRST_US + FIRST_UK)} {R.choice(LAST)[0]}."
    email = f"{first.lower()}.{last.lower().replace('-', '')}@{R.choice(['mail', 'post', 'inbox'])}.example.net"

    docs = []
    contacts = []
    ref_doc = None
    outcome_doc = None
    gold_outcome = "UNKNOWN"
    last4_doc = None
    gold_last4 = "UNKNOWN"
    product_doc = None
    last_followup = max([i for i, s in enumerate(seq) if s == "followup"], default=None)

    def tone(n):
        return " ".join(R.sample(TONE, n))

    def background():
        return " ".join(R.sample(BACKGROUND, 3)).format(product=product, year=R.randint(2009, 2022))

    ack_lines = ([f"We received your complaint on {fdl(dates[0], loc)} and it has been logged under the reference shown above.",
                  "We aim to send you a final response within eight weeks of receiving your complaint. If we cannot, we will write to explain why and tell you when we expect to respond.",
                  "If you are not happy with our final response, or we have not sent one within eight weeks, you may be able to refer your complaint to the Financial Ombudsman Service, free of charge. A leaflet explaining how is enclosed."]
                 if loc == "UK" else
                 [f"We received your complaint on {fdl(dates[0], loc)} and it has been logged under the case number shown above.",
                  "We are reviewing each point you raised and will send you a written response as soon as our review is complete.",
                  "You also have the right to submit a complaint to the Consumer Financial Protection Bureau at any time."])

    def stmt(js, d):
        rows = []
        for j in js:
            it = issues[j]
            if it["amt"] is None or it["code"] not in ("billing_error", "fees_charged", "unauthorized_transaction") or (amt_fix and amt_fix[0] == j):
                continue
            t = it["tpl"]
            if it["code"] == "fees_charged":
                desc_ = next(v for kk, v in [("late", "LATE PAYMENT FEE"), ("overdraft", "UNARRANGED OVERDRAFT FEE"), ("annual", "ANNUAL CARD FEE"),
                                             ("foreign", "FOREIGN TRANSACTION FEE"), ("returned", "RETURNED PAYMENT FEE")] if kk in t)
            elif "interest" in t:
                desc_ = "INTEREST CHARGED"
            elif "monthly payment" in t:
                desc_ = "PAYMENT COLLECTED DIRECT DEBIT"
            elif "transfer" in t:
                desc_ = "TRANSFER OUT REF 00" + str(R.randint(1000, 9999))
            else:
                desc_ = it["merchant"].upper()
            td = d - timedelta(days=R.randint(3, 25))
            rows.append([fdl(td, loc, "iso"), desc_, money(it["amt"], loc, "plain")])
            if "twice" in t:
                rows.append([fdl(td, loc, "iso"), desc_, money(it["amt"], loc, "plain")])
        if not rows:
            return ""
        return ("\n\nThe statement lines I am disputing, copied from my online banking:\n"
                + table(["Date", "Description", "Amount"], rows, right=(2,)))

    for i, kind in enumerate(seq):
        k = i + 1
        d = dates[i]
        my_issues = [j for j in raise_at if raise_at[j] == i]
        sents = [issues[j]["sentence"] + " " + " ".join(R.sample(DETAIL[issues[j]["code"]], 2)).format(product=product) for j in my_issues]
        if kind == "first":
            out_line = R.choice(OUTCOMES[outcome_code]) if outcome_code else ""
            l4 = last4_wrong or last4
            acct_line = R.choice([f"The card ends in {l4}.", f"Account ending {l4}.", f"(account number ending {l4})",
                                  f"My {product} ends {l4}."]) if last4_given else ""
            if first_channel == "email":
                body = (f"From: {name} <{email}>\nTo: complaints@{bdom}\nSubject: {R.choice(['Formal complaint', 'COMPLAINT - please read', 'Problems with my account', 'Not happy at all'])}\n"
                        f"Date: {fdl(d, loc)}\n\n{R.choice(['Dear Sir or Madam,', 'Hello,', 'To whom it may concern,', 'Hi,'])}\n\n"
                        f"I am writing to complain about my {product}. {acct_line} {background()} {tone(2)}\n\n" + "\n\n".join(sents) +
                        f"\n\n{tone(R.randint(1, 3))} {out_line}\n\n{R.choice(['Regards,', 'Yours faithfully,', 'Thanks,'])}\n{name}")
                ch, src, hdr_d = "email", "customer email", d
            elif first_channel == "letter":
                c = R.choice(US_CITIES) if loc == "US" else R.choice(UK_CITIES)
                addr = f"{R.randint(2, 240)} {R.choice(STREETS)}\n{c[0]}" + (f", {c[1]} {c[2]}" if loc == "US" else f"\n{c[1]}")
                body = (f"[scanned letter, page 1 of 1]\n{name}\n{addr}\n\n{fdl(d, loc, R.choice(['us_long', 'uk_long', 'abbr']))}\n\n"
                        f"Complaints Department\n{bank}\n\nDear Sir or Madam,\n\nRe: my {product} {acct_line}\n\n"
                        + ocr(background() + " " + tone(2)) + "\n\n" + "\n\n".join(sents) + f"\n\n{ocr(tone(1))} {out_line}\n\nYours faithfully,\n\n{name}")
                ch, src = "letter", "post room scan"
                hdr_d = d + timedelta(days=R.randint(2, 5))
                noise.append("ocr")
            elif first_channel == "web_form":
                body = (f"Online complaint form\nFull name: {name}\nEmail: {email}\nProduct: {product}\n"
                        f"Card or account ending: {l4 if last4_given else ''}\nDate submitted: {fdl(d, loc)}\n"
                        f"What went wrong?\n{background()} {' '.join(sents)} {tone(2)}\nWhat would you like us to do?\n{out_line or 'Not sure'}")
                ch, src, hdr_d = "web_form", "website", d
            elif first_channel == "chat":
                lines = [f"Chat transcript, {fdl(d, loc)}", f"[09:{R.randint(10, 50)}] Bot: Hi, what can we help with today?",
                         f"[09:{R.randint(10, 50)}] {name}: complaint about my {product}. {acct_line}", f"[09:{R.randint(10, 50)}] {name}: {background()}"]
                for s in sents:
                    lines.append(f"[09:{R.randint(10, 59)}] {name}: {s}")
                lines.append(f"[10:0{R.randint(0, 9)}] Agent {agent}: I am sorry to hear that. Can you tell me more?")
                lines.append(f"[10:1{R.randint(0, 9)}] {name}: {tone(2)} {out_line}")
                body = "\n".join(lines)
                ch, src, hdr_d = "chat", "web chat", d
            elif first_channel == "ticket_export":
                body = (f"TICKET EXPORT v3 | queue=COMPLAINTS | ticket_id=T{R.randint(400000, 499999)} | status=NEW\n"
                        f"created_at={fd(d, 'iso')}T{R.randint(8, 18):02d}:{R.randint(0, 59):02d}:00Z\nchannel=email_to_case\n"
                        f"requester.name={name}\nrequester.email={email}\nproduct_field={product}\n"
                        f"account_last4={l4 if last4_given else 'null'}\ndescription<<<\n{' '.join(sents)}\n{tone(2)}\n{out_line}\n>>>\ntags=[complaint,unreviewed]")
                ch, src, hdr_d = "email", "case management export", d
            else:  # social_dm
                body = (f"[Screenshot transcription: direct message thread with @{bdom.split('.')[0]}_help]\n"
                        f"{name} ({fdl(d, loc)}, {R.randint(1, 11)}:{R.randint(10, 59)} pm):\n" + "\n".join(f"  {s}" for s in sents) +
                        f"\n  This is about my {product}. {acct_line} {tone(1)}\n  {out_line}\n[image attached: blurred statement, unreadable]\n"
                        f"@{bdom.split('.')[0]}_help: Sorry to hear this {first}, please keep this chat open and we will pick it up.")
                ch, src, hdr_d = "social_media", "social media team", d
            if first_channel in ("email", "letter", "web_form", "ticket_export"):
                body += stmt(my_issues, d)
            contacts.append({"date": d.isoformat(), "channel": ch, "party": "customer", "source_document": k})
            product_doc = k
            if last4_given:
                gold_last4, last4_doc = last4, k
            if outcome_code:
                gold_outcome, outcome_doc = outcome_code, k
            docs.append({"type": {"email": "customer email", "letter": "customer letter", "web_form": "web complaint form",
                                  "chat": "chat transcript", "ticket_export": "ticket export", "social_dm": "social media screenshot"}[first_channel],
                         "date": fdl(hdr_d, loc), "source": src, "body": body})
        elif kind == "firm_reply":
            body = (f"{R.choice(['From', 'Sender'])}: {bank} Complaints <complaints@{bdom}>\nTo: {email}\n"
                    f"{'Our reference' if loc == 'UK' else 'Case number'}: {ref}\n\nDear {R.choice(['Mr', 'Ms', 'Mx'])} {last},\n\n"
                    f"Thank you for contacting us on {fdl(dates[0], loc)} about your {product}. " + " ".join(R.sample(FIRM_FILL, 4)) + "\n\n" + "\n\n".join(ack_lines) +
                    f"\n\nWhat happens next: a complaint handler will review your account records, any call recordings and the points you have raised. "
                    f"If we need more information we will contact you by email. You do not need to do anything further at this stage.\n\nPlease quote {ref} if you contact us.\n\nYours sincerely,\n{agent}\nCustomer Resolution Team")
            ref_doc = ref_doc or k
            contacts.append({"date": d.isoformat(), "channel": "email", "party": "firm", "source_document": k})
            docs.append({"type": "firm holding reply", "date": fdl(d, loc), "source": f"{bank} complaints team", "body": body})
        elif kind == "call_note":
            q = "\n".join(f'  Cust quote: "{s}"' for s in sents)
            t = f"{R.randint(8, 17):02d}:{R.randint(0, 59):02d}"
            body = (f"CALL NOTE (inbound)\nAgent: {agent}\nCall date: {fdl(d, loc)} {t}\nCaller: {name}, ID&V passed"
                    + (f", {product} ending {last4}" if last4_given and not last4_wrong else "") + "\n"
                    f"Reason for call: customer following up on complaint raised {fdl(dates[0], loc)}.\nSummary: customer upset, talked over agent several times. Read back the points already on file.\n" + (q + "\n" if q else "  No new points raised.\n") +
                    f"Agent action: {R.choice(['apologised, logged', 'escalated to team leader', 'advised of complaint process', 'offered call back'])}.\nTranscript excerpt:\n  Agent: Thank you for holding. Can I take the first line of your address and your date of birth?\n  Caller: Yes, it is the same as on file.\n  Agent: Thank you, you are through security. I can see the complaint on your account.\n  Caller: I want to make sure everything I said in writing is being looked at.\n  Agent: It is all on the file and the complaints team will reply in writing.\nVulnerability check: asked, none disclosed. Customer confirmed preferred contact is email.\nNext step: complaint handler to review call recording and statements.\n"
                    + (f"Complaint ref given: {ref}\n" if ref_doc is None and R.random() < 0.5 else ""))
            if "Complaint ref given" in body:
                ref_doc = k
            contacts.append({"date": d.isoformat(), "channel": "phone", "party": "customer", "source_document": k})
            if last4_given and last4_doc is None:
                gold_last4, last4_doc = last4, k
            docs.append({"type": "call note", "date": fdl(d, loc), "source": "contact centre", "body": body})
        elif kind == "internal_note":
            body = (f"Internal case note (not sent to customer)\nAuthor: {agent}\nLogged: {fdl(d, loc)}\n"
                    f"Complaint reference {ref} opened. Customer {name}. Reviewed statements, awaiting response from card operations. "
                    f"Do not close until all points in the customer's messages are answered.\nChecklist: [x] acknowledgement logged  [x] statements pulled  [ ] call recordings requested  [ ] response drafted\nRoot cause review to be completed at closure.")
            ref_doc = ref_doc or k
            docs.append({"type": "internal case note", "date": fdl(d, loc), "source": "complaints system", "body": body})
        else:  # followup
            prev = docs[0]["body"] if first_channel in ("email", "ticket_export", "web_form") else next((x["body"] for x in reversed(docs) if x["type"] == "firm holding reply"), "")
            quoted_from = name if first_channel in ("email", "ticket_export", "web_form") else f"{bank} Complaints"
            qlines = "\n".join("> " + ln for ln in prev.splitlines()[:R.randint(18, 40)])
            parts = [f"{R.choice(['Following up on my complaint.', 'Adding to my complaint.', 'Second email about this.', 'Writing again about my complaint.'])} {tone(1)}", f"I first contacted you about this on {fdl(dates[0], loc)}" + (f" and you gave me the reference {ref}." if ref_doc is not None and ref_doc < k else ".")]
            if last4_wrong and i == last_followup:
                parts.append(f"Sorry, I gave the wrong number before: the card actually ends {last4}, not {last4_wrong}.")
                gold_last4, last4_doc = last4, k
                consistency.append({"field": "account_last4", "documents": [1, k], "authoritative_document": k, "rule": "customer_correction_wins"})
                superseded = True
                noise.append("customer_correction")
            if amt_fix and i == last_followup:
                j, new = amt_fix
                parts.append(f"Correction to what I said earlier: the {issues[j]['noun']} was actually {money(new, loc)}, not {money(issues[j]['amt'], loc)}.")
            parts += sents
            if outcome_change and i == last_followup:
                parts.append(R.choice(OUTCOMES[outcome_change]))
            body = (f"From: {name} <{email}>\nTo: complaints@{bdom}\nSubject: RE: {R.choice(['my complaint', 'Formal complaint', 'still no answer'])}"
                    + (f" [{ref}]" if ref_doc is not None and ref_doc < k else "") +
                    f"\nSent: {fdl(d, loc)}\n\n" + "\n\n".join(parts) + f"\n\n{tone(R.randint(1, 2))}\n                    {name}\n\n" +
                    (f"On {fdl(dates[0], loc)}, {quoted_from} wrote:\n{qlines}" if qlines else ""))
            noise.append("quoted_thread")
            contacts.append({"date": d.isoformat(), "channel": "email", "party": "customer", "source_document": k})
            docs.append({"type": "customer follow-up email", "date": fdl(d, loc), "source": "customer email", "body": body})

    # finalise gold
    gold_issues = []
    order = sorted(range(len(issues)), key=lambda j: (raise_at[j], j))
    for j in order:
        it = issues[j]
        k = raise_at[j] + 1
        amt = g2(it["amt"]) if it["amt"] is not None else "UNKNOWN"
        ask = k if it["amt"] is not None else None
        if amt_fix and amt_fix[0] == j:
            amt = g2(amt_fix[1])
            ask = last_followup + 1
        gold_issues.append({"issue": it["code"], "evidence_quote": it["sentence"], "amount": amt, "amount_source_document": ask,
                            "source_document": k})
    if amt_fix:
        pos = [g["issue"] for g in gold_issues].index(issues[amt_fix[0]]["code"])
        consistency.append({"field": f"issues[{pos}].amount", "documents": [raise_at[amt_fix[0]] + 1, last_followup + 1],
                            "authoritative_document": last_followup + 1, "rule": "customer_correction_wins"})
        superseded = True
        noise.append("customer_correction")
    if outcome_change:
        consistency.append({"field": "desired_outcome", "documents": [outcome_doc, last_followup + 1],
                            "authoritative_document": last_followup + 1, "rule": "latest_customer_statement_wins"})
        gold_outcome, outcome_doc = outcome_change, last_followup + 1
    if outcome_change is not None and outcome_code is None:
        pass
    consistency.sort(key=lambda c: c["field"])
    target = {
        "complainant_name": V(name, 1),
        "account_last4": V(gold_last4, last4_doc),
        "product": V(product, product_doc),
        "firm_reference": V(ref if ref_doc else "UNKNOWN", ref_doc),
        "desired_outcome": V(gold_outcome, outcome_doc),
        "issues": gold_issues,
        "contacts": contacts,
        "consistency": consistency,
    }
    if first_channel == "chat":
        pass
    channels = sorted({c["channel"] for c in contacts} | ({"internal_note"} if "internal_note" in seq else set()))
    return {"input": packet(docs), "target": target, "renderer": first_channel, "novel": novel,
            "channels": channels, "noise": sorted(set(noise + (["tone_heavy"]))), "superseded": superseded, "n_docs": len(docs)}

# ================================================================= FNOL
AUTO_DESC = ["rear-ended while stopped at a red light", "hit a deer crossing the road", "side-swiped while parked on the street",
             "windscreen cracked by stone from lorry", "car stolen from outside the house", "reversed into a bollard in a car park",
             "collision with a cyclist at a roundabout", "hail dented the bonnet and roof"]
PROP_DESC = ["burst pipe in upstairs bathroom", "kitchen fire started by a pan", "storm damage to roof tiles",
             "break-in through the rear patio door", "tree fell onto the garage", "washing machine hose leak flooded kitchen",
             "lightning strike damaged electrics", "sewer back-up into basement"]
POLICE_DESC = {"rear-ended while stopped at a red light", "car stolen from outside the house", "collision with a cyclist at a roundabout",
               "break-in through the rear patio door", "side-swiped while parked on the street"}
AUTO_DESC_US = ["rear-ended while stopped at a red light", "hit a deer crossing the road", "side-swiped while parked on the street",
                "windshield cracked by a stone from a truck", "car stolen from the driveway", "backed into a bollard in a parking lot",
                "collision with a cyclist at an intersection", "hail dented the hood and roof"]
POLICE_DESC |= {"car stolen from the driveway", "collision with a cyclist at an intersection"}
# v3.1 (F458): every follow-up line, photo caption, estimate line and prior loss is drawn from the pool for the loss type.
COLLISION = {"rear-ended while stopped at a red light", "side-swiped while parked on the street", "collision with a cyclist at a roundabout",
             "collision with a cyclist at an intersection", "reversed into a bollard in a car park", "backed into a bollard in a parking lot",
             "hit a deer crossing the road"}
THEFT = {"car stolen from outside the house", "car stolen from the driveway", "break-in through the rear patio door"}
WATER = {"burst pipe in upstairs bathroom", "washing machine hose leak flooded kitchen", "sewer back-up into basement"}
FOLLOW_AUTO = ["Photos to follow.", "Let me know if you need anything else.", "When will someone look at the car?",
               "The car is at the garage now.", "I have arranged a hire car for now and kept the receipt."]
FOLLOW_PROP = ["Photos to follow.", "Let me know if you need anything else.", "When will someone come out?",
               "We have a dehumidifier running.", "We have moved the damaged items into a spare room for now."]
CAPTIONS = {"auto": ["overview of vehicle", "close-up of damage", "number plate", "dashboard mileage", "damage to wing and door",
                     "scene of incident", "other vehicle plate (blurred)", "road markings at scene"],
            "auto_theft": ["empty parking space", "broken glass on ground", "spare key", "dashcam still from neighbour", "V5 / title document"],
            "auto_glass": ["overview of vehicle", "crack across windscreen", "chip point close-up", "dashboard mileage"],
            "property": ["overview of room", "close-up of damage", "damaged contents", "serial plate", "meter reading", "outside of property"],
            "water": ["ceiling stain", "wet flooring", "source of leak", "damaged contents", "moisture meter reading"],
            "fire": ["smoke damage to ceiling", "burnt cabinet", "damaged contents", "fire service sticker"],
            "storm": ["roof from street", "missing tiles", "debris in garden", "water stain in loft"],
            "break_in": ["forced patio door", "damaged lock", "ransacked room", "missing items list"]}
EST_AUTO = ["Labour", "Parts", "Paint and materials", "Glass", "Wheel alignment", "Diagnostic scan", "Towing"]
EST_PROP = ["Labour", "Drying equipment hire", "Plastering", "Electrician call-out", "Disposal", "Flooring", "Decorating", "Roofing materials"]
PRIOR_AUTO = ["windscreen chip", "minor parking scrape", "wing mirror knocked off"]
PRIOR_PROP = ["minor water leak", "garden fence blown down", "broken window"]
THIRD = {"rear-ended while stopped at a red light", "side-swiped while parked on the street", "collision with a cyclist at a roundabout",
         "collision with a cyclist at an intersection"}


def caption_pool(lob, desc):
    if lob == "auto":
        if desc in THEFT:
            return CAPTIONS["auto_theft"]
        if "windscreen" in desc or "windshield" in desc:
            return CAPTIONS["auto_glass"]
        return CAPTIONS["auto"]
    if desc in WATER:
        return CAPTIONS["water"]
    if "fire" in desc or "lightning" in desc:
        return CAPTIONS["fire"]
    if "storm" in desc or "tree" in desc:
        return CAPTIONS["storm"]
    if desc in THEFT:
        return CAPTIONS["break_in"]
    return CAPTIONS["property"]


INSURERS_US = [("Bluestem Mutual Insurance", "bluestem.example.com"), ("Granite Shore Insurance Co", "graniteshore.example.org")]
INSURERS_UK = [("Merrow & Finch Insurance", "merrowfinch.example.co.uk"), ("Heathland General", "heathland.example.com")]


def tfmt(h, m, style):
    if style == "24":
        return f"{h:02d}:{m:02d}"
    if style == "uk_dot":
        hh = h % 12 or 12
        return f"{hh}.{m:02d}{'am' if h < 12 else 'pm'}"
    hh = h % 12 or 12
    return f"{hh}:{m:02d} {'am' if h < 12 else 'pm'}"


def other_last(last, insured_last):
    """A different person never shares the policyholder's surname (deterministic, no RNG draw)."""
    return last if last != insured_last else LAST[(LAST.index(last) + 7) % len(LAST)]


def fnol_item(idx, plan):
    # v3.3: new choices use a per-case RNG so the shared stream R, and every later case, stays byte-identical
    RF = random.Random(81_2026_1212 * 100 + idx)
    loc = plan["locale"]
    lob = R.choice(["auto", "property"])
    first, last = person(loc)
    name = f"{first} {last}"
    ins, idom = R.choice(INSURERS_US if loc == "US" else INSURERS_UK)
    if loc == "US":
        pol = f"PAU-{R.randint(1000000, 9999999)}" if lob == "auto" else f"HO3-{R.choice(['OH', 'WA', 'TN', 'PA'])}-{R.randint(100000, 999999)}"
        city = R.choice(US_CITIES)
        town = f"{city[0]}, {city[1]} {city[2]}"
    else:
        pol = f"MTR/{R.randint(10000000, 99999999)}" if lob == "auto" else f"HHC-{R.randint(100000, 999999)}-{R.randint(10, 99)}"
        city = R.choice(UK_CITIES)
        town = f"{city[0]} {city[1]}"
    old_pol = pol[:-3] + f"{R.randint(100, 999)}"
    claim_no = f"CLM-2026-{R.randint(100000, 999999)}"
    desc = R.choice((AUTO_DESC_US if loc == "US" else AUTO_DESC) if lob == "auto" else PROP_DESC)
    home = f"{R.randint(3, 199)} {R.choice(STREETS)}"
    if lob == "auto" and R.random() < 0.6:
        s1, s2 = R.sample(STREETS, 2)
        loss_loc = f"junction of {s1} and {s2}, {city[0]}"
    else:
        loss_loc = f"{home}, {town}"
    dol = rand_date()
    has_time = R.random() > 0.15
    h, m = R.randint(0, 23), R.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    tstyle = R.choice(["24", "12", "uk_dot"] if loc == "UK" else ["24", "12", "12"])
    police = None
    if desc in POLICE_DESC and R.random() < 0.85:
        police = f"{dol.year}-{R.randint(100000, 999999)}" if loc == "US" else f"CR/{R.randint(10000, 99999)}/{str(dol.year)[2:]}"
    inj = "no" if R.random() < 0.55 else ("yes" if R.random() < 0.5 else "UNKNOWN")
    if inj == "yes" and (lob == "property" or desc not in THIRD):
        inj = "no"
    vehicle = f"{R.choice(['2019', '2021', '2017', '2022'])} {R.choice(['Ford Focus', 'Toyota Corolla', 'Honda Civic', 'Kia Sportage', 'VW Golf', 'Nissan Qashqai'])}"
    if lob == "auto":
        subject = f"Vehicle: {vehicle}, driveable: {R.choice(['yes', 'no', 'not sure'])}"
        if desc in THIRD:
            tf, tl = person(loc)
            tl = other_last(tl, last)
            tp_ins = R.choice(['Kestrel Motor', 'Pinewood Auto Insurance', 'Lockside Insurance'])
            tp_veh = f"{R.choice(['grey', 'blue', 'white', 'black'])} {R.choice(['Ford Transit', 'Audi A3', 'Tesla Model 3', 'Vauxhall Corsa', 'Jeep Cherokee'])}"
            subject += f"\nThird party: {tf} {tl}, phone {phone(loc)}, insurer {tp_ins}, vehicle {tp_veh}"
        actions = R.choice(["Vehicle recovered to insured's home.", "Vehicle taken to the insured's usual garage.", "Insured asked about a courtesy car; explained cover."])
    else:
        subject = f"Property: {R.choice(['two-storey semi-detached house', 'detached house', 'end-terrace house', 'ground-floor flat'])}, occupied: yes"
        actions = R.choice(["Insured has isolated the water and electrics as advised." if desc in WATER else "Insured has made the area safe.",
                            "Emergency contractor attended to make safe.", "Insured advised to keep damaged items for inspection."])
    extra = f"{subject}\nEmergency action: {actions}"
    est0 = round(R.uniform(400, 18000), -1) if R.random() > 0.2 else None
    ph = phone(loc)
    agent_ph = phone(loc)
    n_docs = plan["n_docs"]
    report_d = dol + timedelta(days=R.randint(0, 3))
    first_kind = plan["first_channel"]
    kinds = [first_kind]
    pool = (["ack_email", "adjuster_note", "insured_followup", "photo_index", "estimate"] + (["police"] if police else [])
            + (["witness"] if desc in THIRD or desc in THEFT or desc in POLICE_DESC else []) + (["tp_letter"] if lob == "auto" and desc in THIRD else []))
    for extra_k in ("police", "tp_letter", "witness"):
        if n_docs == 4 and len(kinds) < n_docs - 1 and extra_k in pool and R.random() < 0.7:
            kinds.append(extra_k)
    while len(kinds) < n_docs:
        c = R.choice(pool)
        if c not in kinds:
            kinds.append(c)
    if "adjuster_note" not in kinds and len(kinds) >= 2:
        kinds[kinds.index("photo_index") if "photo_index" in kinds else -1] = "adjuster_note"
    if police and "police" not in kinds and n_docs >= 3 and R.random() < 0.7:
        kinds[-1] = "police"
    order = {first_kind: 0, "ack_email": 1, "adjuster_note": 1.5, "insured_followup": 2, "photo_index": 3, "witness": 3.5, "tp_letter": 3.7, "estimate": 4, "police": 5}
    kinds = [kinds[0]] + sorted(kinds[1:], key=lambda c: order[c])
    dates = [report_d]
    for _ in kinds[1:]:
        dates.append(dates[-1] + timedelta(days=R.randint(0, 6)))
    noise, consistency = [], []
    superseded = False
    corr_time = plan.get("correct_time") and has_time and "insured_followup" in kinds
    corr_phone = plan.get("correct_phone") and "insured_followup" in kinds
    typo_police = police and "police" in kinds and "insured_followup" in kinds and plan.get("typo_police")
    h_wrong = (h + R.choice([-2, -1, 1, 2])) % 24
    ph2 = phone(loc)
    # one timeline: the first report comes after the loss (the stated time and any corrected time), later documents after that
    loss_min = h * 60 + m
    said_min = max(loss_min, h_wrong * 60 + m) if corr_time else loss_min
    if has_time and first_kind == "call_note" and dates[0] == dol and said_min >= 21 * 60 + 30:
        dates_drawn = list(dates)
        dates = [x + timedelta(days=1) for x in dates]
    else:
        dates_drawn = dates
    excess = None
    broker_ph = phone(loc, RF)
    while broker_ph[-4:] == agent_ph[-4:]:
        broker_ph = phone(loc, RF)
    mail_dom = None

    def _exc(v):
        nonlocal excess
        excess = excess or v
        return excess

    def _dom(v):
        nonlocal mail_dom
        mail_dom = mail_dom or v
        return mail_dom
    gold = {}
    docs = []
    t_said = tfmt(h_wrong if corr_time else h, m, tstyle)
    when_unknown = R.choice(["Not sure of the time, sometime overnight.", "Time unknown, insured was away.", "Discovered in the morning; time not known."])
    lapsed_line = f"(old policy {old_pol} lapsed last year, do not use)" if R.random() < 0.3 else ""
    prior = f"Prior loss {fdl(dol - timedelta(days=R.randint(400, 1500)), loc)}: {R.choice(PRIOR_AUTO if lob == "auto" else PRIOR_PROP)}, settled." if R.random() < 0.4 else ""
    novel = first_kind in ("fax_handwritten", "app_screenshot", "voicemail")
    for i, kind in enumerate(kinds):
        k = i + 1
        d = dates[i]
        if i == 0:
            inj_line = {"yes": R.choice(["Injuries: yes, driver of other car taken to hospital as a precaution", "Injuries: yes - insured has whiplash"]),
                        "no": R.choice(["Injuries: none", "Injuries: no", "No one hurt."]), "UNKNOWN": ""}[inj]
            est_line = (f"Insured's rough estimate: {money(est0, loc)}" if est0 else "Estimate: not yet known")
            tline = (f"Time of loss: {t_said}" if has_time else when_unknown)
            if kind == "call_note":
                handler = R.choice(FIRST_US)
                recv_d = fdl(d, loc)
                ch_, cm_ = R.randint(8, 19), R.randint(0, 59)
                if has_time and d == dol and ch_ * 60 + cm_ <= said_min:
                    call_min = min(said_min + RF.randint(20, 150), 23 * 60 + 59)
                    ch_, cm_ = divmod(call_min, 60)
                body = (f"FNOL CALL NOTE\nHandler: {handler} (ext {agent_ph})\nCall received: {recv_d} {ch_:02d}:{cm_:02d}\n"
                        f"Caller: {name} (policyholder)\nPolicy no: {pol} {lapsed_line}\nDate of loss: {fdl(dol, loc)}\n{tline}\n"
                        f"Location: {loss_loc}\nWhat happened: {desc}\n{inj_line}\n{est_line}\n{extra}\nCallback number: {ph}\n"
                        f"Cover check: policy in force on date of loss. Excess as per schedule. Fraud indicators: none noted.\n"
                        f"Notes: caller {R.choice(['calm', 'very upset', 'in a hurry', 'had to pause to deal with children'])}. {prior}")
                ch, typ, src = "phone", "call note", "claims contact centre"
            elif kind == "web_form":
                body = (f"Report a claim - online form\nPolicy number: {pol}\nPolicyholder name: {name}\nWhen did it happen? {fdl(dol, loc)}\n"
                        f"What time? {t_said if has_time else 'unknown'}\nWhere did it happen? {loss_loc}\nBrief description: {desc}\n"
                        f"Was anyone injured? {dict(yes='Yes', no='No', UNKNOWN='Prefer to discuss')[inj]}\nEstimated cost: {money(est0, loc) if est0 else ''}\n"
                        f"Best phone number: {ph}\nAnything else? {extra}\n{prior}\nSubmitted {fdl(d, loc)}")
                ch, typ, src = "web_form", "web claim form", "insurer website"
            elif kind == "broker_email":
                body = (f"From: claims desk <claims@{R.choice(['harrowbrokers', 'pikeandco', 'lanternrisk'])}.example.com>\nTo: newclaims@{idom}\n"
                        f"Subject: New claim - {name} - {pol}\n\nHi team,\n\nPlease set up a claim for our client {name}, policy {pol}. {lapsed_line}\n"
                        f"Loss date {fdl(dol, loc)}{', ' + t_said if has_time else ''}. {'' if has_time else when_unknown}\nLocation: {loss_loc}.\n"
                        f"Client describes it as: {desc}.\n{inj_line}\n{est_line}\n{extra}\nClient can be reached on {ph}. Our office line is {broker_ph}.\n{prior}\n\nThanks")
                ch, typ, src = "email", "broker notification email", "broker"
            elif kind == "fax_handwritten":
                body = (f"FAX COVER SHEET\nTo: Claims intake   Fax: {agent_ph}\nFrom: {name}   Pages: 2\n{ocr('Message: please see handwritten notes attached, sorry for the scrawl')}\n"
                        f"[page 2: handwritten note, transcribed]\nPolicy {pol}\nhappened {fdl(dol, loc)} {('at ' + t_said) if has_time else '- dont know time'}\n"
                        f"where: {loss_loc}\nwhat: {desc}\n{inj_line.lower()}\n{('cost maybe ' + money(est0, loc)) if est0 else ''}\nring me {ph}\n[illegible line crossed out]")
                ch, typ, src = "fax", "fax with handwritten note", "fax server"
                noise.append("ocr")
            elif kind == "app_screenshot":
                body = (f"[Mobile app screenshot transcription]\n< Back      Claim draft      Submit\nPolicy  {pol}\nName  {name}\n"
                        f"Date of incident  {fdl(dol, loc)}\nTime  {t_said if has_time else '--:--'}\nLocation  {loss_loc}\nTell us what happened  {desc}\n"
                        f"Injuries?  {dict(yes='Yes', no='No', UNKNOWN='--')[inj]}\nEstimated cost  {money(est0, loc) if est0 else '--'}\nPhotos  4 attached\nPhone  {ph}\nSubmitted {fdl(d, loc)}  [battery 12%]")
                ch, typ, src = "mobile_app", "mobile app claim screenshot", "app upload"
            else:  # voicemail
                body = (f"Voicemail transcript (automatic, confidence 0.81)\nLeft: {fdl(d, loc)}\n\"Hi this is {name}, policy {pol}, um, "
                        f"I need to report a claim, it was {fdl(dol, loc)}{(' about ' + t_said) if has_time else ''}, at {loss_loc}, "
                        f"basically {desc}. {('Nobody was hurt.' if inj == 'no' else 'My passenger hurt her neck.' if inj == 'yes' else '')} "
                        f"{('I think it will be around ' + money(est0, loc) + '.') if est0 else ''} Call me back on {ph}, thanks, bye.\"")
                ch, typ, src = "phone", "voicemail transcript", "IVR"
            gold.update(policy_number=V(pol, k), insured_name=V(name, k), date_of_loss=V(dol.isoformat(), k),
                        time_of_loss=V(f"{h:02d}:{m:02d}" if has_time and not corr_time else ("UNKNOWN"), k),
                        loss_location=V(loss_loc, k), loss_description=V(desc, k), injuries=V(inj, k if inj != "UNKNOWN" else None),
                        estimated_amount=V(g2(est0) if est0 else "UNKNOWN", k), contact_phone=V(ph, k),
                        police_report_number=V("UNKNOWN", None), claim_number=V("UNKNOWN", None))
            if inj == "UNKNOWN":
                gold["injuries"] = V("UNKNOWN", None)
            docs.append({"type": typ, "date": fdl(d, loc), "source": src, "body": body})
            if lapsed_line:
                noise.append("lapsed_policy_distractor")
            if prior:
                noise.append("prior_loss_distractor")
        elif kind == "ack_email":
            body = (f"From: {ins} <claims@{idom}>\nTo: {first.lower()}.{last.lower()}@{_dom(R.choice(['mail', 'home']))}.example.net\n"
                    f"Subject: Your claim {claim_no}\n\nDear {name},\n\nThank you for reporting your loss on {fdl(dates[0], loc)}. Your claim number is {claim_no}. "
                    f"Please quote it on all correspondence. A claims handler will contact you within two working days. "
                    f"If you need us sooner call {agent_ph}.\n\nPolicy schedule excerpt\nInsured: {name}\nCover: {'comprehensive motor' if lob == 'auto' else 'buildings and contents'}\nPeriod: 12 months, renewed annually\nCompulsory excess: {money(_exc(float(R.choice([100, 250, 500, 1000]))), loc)}\n\nWhat happens next:\n1. Your handler will confirm what your policy covers and any excess that applies.\n"
                    f"2. Please send photos of the damage and keep any damaged items until we say you can dispose of them.\n"
                    f"3. If repairs are urgent to prevent further damage, you may arrange them and keep the invoices.\n"
                    f"4. {'We may ask for the police reference if the incident was reported.' if lob == 'auto' else 'We may send a loss adjuster to inspect the property.'}\n\n"
                    f"How to send documents: reply to this email with attachments, or upload them in the app under My claims. Please keep each file under 10 MB.\n\n"
                    f"This email is about the claim only. It does not confirm that the claim is covered.\n\n{ins} Claims")
            gold["claim_number"] = V(claim_no, k)
            docs.append({"type": "insurer acknowledgement email", "date": fdl(d, loc), "source": ins, "body": body})
        elif kind == "insured_followup":
            parts = []
            if corr_time:
                parts.append(f"One correction: I said {t_said} when I called but it was actually {tfmt(h, m, tstyle)}, I checked my phone.")
                gold["time_of_loss"] = V(f"{h:02d}:{m:02d}", k)
                consistency.append({"field": "time_of_loss", "documents": [1, k], "authoritative_document": k, "rule": "insured_correction_wins"})
            if corr_phone:
                parts.append(f"Also please use my new mobile {ph2} from now on, the old number is going to be cut off.")
                gold["contact_phone"] = V(ph2, k)
                consistency.append({"field": "contact_phone", "documents": [1, k], "authoritative_document": k, "rule": "insured_correction_wins"})
            if typo_police:
                bad = police[:-2] + police[-1] + police[-2] if police[-1] != police[-2] else police[:-1] + str((int(police[-1]) + 1) % 10)
                parts.append(f"The police gave me reference {bad}.")
            elif police and R.random() < 0.5:
                parts.append(f"The police reference is {police}.")
                if gold["police_report_number"]["value"] == "UNKNOWN":
                    gold["police_report_number"] = V(police, k)
            parts.append(R.choice(FOLLOW_AUTO if lob == "auto" else FOLLOW_PROP))
            subj = f"Re: claim {claim_no}" if gold["claim_number"]["value"] != "UNKNOWN" else "Re: my claim"
            body = (f"From: {name} <{first.lower()}.{last.lower()}@{mail_dom or 'mail'}.example.net>\nSubject: {subj}\nDate: {fdl(d, loc)}\n\nHello,\n\n" + " ".join(parts) +
                    f"\n\n{first}\n\n> From: {ins}\n> Thank you for reporting your loss. A claims handler will contact you.")
            noise.append("quoted_thread")
            docs.append({"type": "insured follow-up email", "date": fdl(d, loc), "source": "policyholder", "body": body})
        elif kind == "adjuster_note":
            adj = f"{R.choice(FIRST_US + FIRST_UK)} {other_last(R.choice(LAST), last)}"
            body = (f"CLAIM FILE NOTE - first contact\nAdjuster: {adj}\nNote date: {fdl(d, loc)}\nPolicy: {pol}\n\n"
                    f"Spoke to the policyholder and went through the first notice. Date of loss {fdl(dol, loc)} confirmed. Circumstances as first reported: {desc}. Location confirmed as {loss_loc}.\n"
                    f"Policyholder confirmed they are the named insured and that the {'vehicle' if lob == 'auto' else 'property'} is used for private purposes only. No business use declared.\n"
                    f"Cover: {'comprehensive motor' if lob == 'auto' else 'buildings and contents'}; policy in force on the date of loss; premium paid by monthly instalments and up to date. "
                    f"Excess (deductible) {money(_exc(float(R.choice([100, 250, 500, 1000]))), loc)} applies.\n"
                    + ("Liability: under review; third-party insurer to be contacted.\n" if desc in THIRD else "")
                    + ("Police involvement noted; reference to be checked against the police record.\n" if police else "")
                    + (f"Next steps: {'arrange inspection at an approved repairer' if lob == 'auto' else 'arrange a site visit by a loss adjuster and a drying assessment' if desc in WATER else 'arrange a site visit by a loss adjuster'}; "
                       "ask the policyholder for photos and any invoices for emergency work.\n"
                       "Checks completed: identity and address confirmed against the policy record; policyholder confirmed no other insurance covers this loss; "
                       "claims history search run; sanctions screening clear.\n"
                       "Contact preference: email for written updates, phone for inspection appointments. Policyholder given the claims line opening hours and told to expect a call from the inspection team.\n"
                       f"Questions put to the policyholder: {'who was driving, whether the vehicle is driveable, and where it is now' if lob == 'auto' else 'whether the property is habitable, whether anyone else lives there, and whether contents are affected'}. Answers recorded in the call log.\n"
                       "Reserve set on system. Customer advised the claim is not yet accepted and that cover is subject to the policy terms.\n"
                       f"Diary: follow up in {R.choice([3, 5, 7])} working days."))
            docs.append({"type": "adjuster file note", "date": fdl(d, loc), "source": f"{ins} claims", "body": body})
        elif kind == "photo_index":
            rows = []
            for p in range(R.randint(3, 9)):
                ts = dol + timedelta(days=R.randint(0, min(2, (dates_drawn[i] - dol).days)))
                img = f"IMG_{R.randint(1000, 9999)}.jpg"
                th_, tm_ = R.randint(6, 22), R.randint(0, 59)
                if has_time and ts == dol and th_ * 60 + tm_ <= loss_min:
                    ph_min = loss_min + RF.randint(10, 120)
                    if ph_min > 23 * 60 + 59 and ts < d:
                        ts, ph_min = ts + timedelta(days=1), RF.randint(7 * 60, 10 * 60)
                    th_, tm_ = divmod(min(ph_min, 23 * 60 + 59), 60)
                rows.append([img, f"{fd(ts, 'iso')} {th_:02d}:{tm_:02d}",
                             R.choice(caption_pool(lob, desc))])
            body = f"Photo index uploaded by policyholder\nClaim: {claim_no if gold['claim_number']['value'] != 'UNKNOWN' else 'pending'}\n\n" + table(["File", "Taken", "Caption"], rows, broken=0.15) + "\n\nTimestamps are camera times and may be wrong."
            if gold["claim_number"]["value"] == "UNKNOWN" and False:
                pass
            docs.append({"type": "photo index", "date": fdl(d, loc), "source": "document upload", "body": body})
        elif kind == "estimate":
            items = []
            total = 0.0
            for lbl in R.sample(EST_AUTO if lob == "auto" else EST_PROP, R.randint(3, 6)):
                v = round(R.uniform(80, 4200), 2)
                total += v
                items.append([lbl, money(v, loc, "plain")])
            total = round(total, 2)
            body = (f"{R.choice(['Garage estimate', 'Bodyshop repair estimate'] if lob == 'auto' else ['Contractor quotation', 'Building repair estimate'])} for {name}\nRef: Q-{R.randint(1000, 9999)}\nDate: {fdl(d, loc)}\n\n"
                    + table(["Item", "Amount"], items, right=(1,)) + f"\n\nTOTAL ESTIMATE: {money(total, loc)}\nValid 30 days.")
            if est0:
                consistency.append({"field": "estimated_amount", "documents": [1, k], "authoritative_document": k, "rule": "latest_estimate_wins"})
            gold["estimated_amount"] = V(g2(total), k)
            docs.append({"type": "repair estimate", "date": fdl(d, loc), "source": "repairer", "body": body})
        elif kind == "witness":
            wf, wl = person(loc)
            wl = other_last(wl, last)
            part = "around " + ("the early hours" if h < 6 else "the morning" if h < 12 else "the afternoon" if h < 18 else "the evening") if has_time and not corr_time else "that day"
            act = (R.choice(["walking along the " + ("sidewalk" if loc == "US" else "pavement") + " on the same side", "waiting at the bus stop opposite",
                             "driving two cars behind", "loading shopping into my own car nearby"]) if lob == "auto"
                   else R.choice(["at home next door", "walking past on my way to work", "coming back from the shops", "putting the bins out across the road"]))
            body = (f"WITNESS STATEMENT\nName: {wf} {wl}\nAddress: {R.randint(2, 240)} {R.choice(STREETS)}, {city[0]}\nPhone: {phone(loc)}\nDate of statement: {fdl(d, loc)}\n"
                    f"Relationship to the policyholder: {R.choice(['none', 'neighbour', 'none, a passer-by'])}\n\n"
                    f"On {fdl(dol, loc)}, {part}, I was {act} near {loss_loc}. "
                    + (f"I saw the incident myself ({desc}). I saw the {tp_veh} involved and the drivers spoke and exchanged details afterwards. "
                       if lob == "auto" and desc in THIRD else f"I noticed what turned out to be the following: {desc}. ")
                    + R.choice(["I did not see anyone hurt. ", "I stayed until things were calm and then left. ", "I gave my details because I was asked to. "])
                    + R.choice(["The light was good and I had a clear view. ", "It was getting dark but the street lights were on. ", "It was raining lightly at the time. "])
                    + f"\n\nI have not been asked to say anything by either party. I am willing to be contacted by the insurer if they need more detail.\n"
                    f"This statement is true to the best of my knowledge and belief.\n\nSigned: {wf} {wl}")
            docs.append({"type": "witness statement", "date": fdl(d, loc), "source": "witness", "body": body})
        elif kind == "tp_letter":
            tref = f"TP/{R.randint(100000, 999999)}"
            body = (f"{tp_ins}\nThird-party claims team\n{fdl(d, loc)}\nOur ref: {tref}\n\nDear {name},\n\n"
                    f"Incident on {fdl(dol, loc)} at {loss_loc}\n\nWe insure {tf} {tl}, the driver of the {tp_veh} involved in the incident above. "
                    f"Our policyholder has reported the incident to us and told us that you were involved. "
                    + R.choice(["Our policyholder's account is that the collision was not their fault. ", "Liability is not yet agreed and we are still gathering information. ",
                                "We are reviewing the circumstances and will write again once we have the dashcam footage. "])
                    + "\n\nPlease pass this letter to your own insurer straight away and ask them to contact us quoting our reference. "
                    "If you are not insured, or you do not intend to claim on your policy, please let us know within 21 days.\n\n"
                    "Please do not admit liability or agree any payment directly with our policyholder. We will deal with your insurer.\n\n"
                    f"Yours sincerely,\n{R.choice(FIRST_US + FIRST_UK)} {other_last(R.choice(LAST), last)}\nThird-party claims handler, {tp_ins}\n{phone(loc)}")
            docs.append({"type": "third-party insurer letter", "date": fdl(d, loc), "source": tp_ins, "body": body})
        else:  # police
            narr = ""
            if R.random() < (1.0 if n_docs == 4 else 0.6):
                if lob == "auto" and desc in THIRD:
                    narr = ("\n\nNarrative: officer attended at the location above after a call from a member of the public. Two parties present. "
                            f"Party 1: {name}, the reporting driver. Party 2: driver of a {tp_veh}. Both parties gave accounts which are recorded on the incident log. "
                            f"Road surface {R.choice(['dry', 'wet', 'damp'])}; lighting {R.choice(['daylight', 'street lighting', 'dark, unlit'])}; no defects noted at the scene. "
                            "Breath tests were not required. Details were exchanged between the parties in the presence of the officer. No further police action.")
                elif desc in THEFT:
                    narr = ("\n\nNarrative: the reporting person states they discovered the loss on returning to the location above. "
                            f"Point of entry or method: {R.choice(['not established', 'forced lock', 'insecure door or window'])}. "
                            f"No witnesses identified at the time of report. Area canvass {R.choice(['not carried out', 'carried out, nothing of note'])}. "
                            "Crime prevention advice given. The reporting person was told the matter will be reviewed and they will be contacted if new information is found.")
                else:
                    narr = ("\n\nNarrative: report taken by telephone. The reporting person gave an account consistent with the summary above. "
                            "No offences disclosed. Reference issued at the request of the reporting person for their insurer.")
            body = (f"{'Incident report reference' if loc == 'US' else 'Police crime reference confirmation'}\n"
                    f"{'Report No' if loc == 'US' else 'Crime ref'}: {police}\nReported by: {name}\nIncident date: {fdl(dol, loc)}\n"
                    f"Location: {loss_loc}\nOfficer: {'Ofc.' if loc == 'US' else 'PC'} {other_last(R.choice(LAST), last)} {R.randint(100, 9999)}\n"
                    f"Summary as recorded: caller reported {desc} at the location above. {'No arrests at time of report.' if desc in THEFT else 'Details exchanged at the scene.' if desc in THIRD else 'Logged for insurance purposes.'}"
                    f"{narr}\n"
                    f"{ocr('This reference confirms a report was made. It is not a finding of fault.')}")
            gold["police_report_number"] = V(police, k)
            if typo_police:
                consistency.append({"field": "police_report_number", "documents": [kinds.index('insured_followup') + 1, k], "authoritative_document": k, "rule": "source_of_record_wins"})
            docs.append({"type": "police report reference", "date": fdl(d, loc), "source": "police", "body": body})
    if consistency:
        superseded = True
        noise.append("correction_or_update")
    consistency.sort(key=lambda c: c["field"])
    keys = ["policy_number", "claim_number", "insured_name", "date_of_loss", "time_of_loss", "loss_location", "loss_description",
            "police_report_number", "injuries", "estimated_amount", "contact_phone"]
    target = {kk: gold[kk] for kk in keys}
    target["consistency"] = consistency
    chans = sorted({first_kind if first_kind != "fax_handwritten" else "fax"} | ({"email"} if any(c in kinds for c in ("ack_email", "insured_followup")) else set()))
    return {"input": packet(docs), "target": target, "renderer": first_kind, "novel": novel, "channels": chans,
            "noise": sorted(set(noise)), "superseded": superseded, "n_docs": len(docs)}


# ================================================================= SUBMISSION
CONSTR_US = ["Frame", "Joisted masonry", "Non-combustible", "Masonry non-combustible", "Modified fire resistive", "Fire resistive"]
CONSTR_UK = ["Brick/slate roof", "Steel frame, clad", "Concrete frame", "Timber frame", "Brick, flat felt roof"]
OCCUP = ["Warehouse", "Office", "Light manufacturing", "Retail store", "Restaurant", "Cold storage", "Distribution center",
         "Showroom", "Machine shop", "Garage/workshop", "Laboratory", "Data room"]
CAUSES = ["Water damage - burst pipe", "Fire - electrical", "Theft of stock", "Wind/hail roof damage", "Slip and fall - customer",
          "Vehicle impact to building", "Vandalism", "Sprinkler leakage", "Flood - surface water", "Equipment breakdown",
          "Smoke damage from neighbouring unit", "Burglary - forced entry", "Roof collapse - snow load", "Product liability - injury"]
BROKERS = [("Lanternstone Risk Partners", "lanternstone.example.com"), ("Harrow & Pike Brokers", "harrowpike.example.co.uk"),
           ("Meridian Placement LLC", "meridianplace.example.net"), ("Calder Specialty Brokerage", "calderspecialty.example.org")]
CARRIERS = ["Ironwood Mutual", "Bastion General", "Northfield Specialty", "Corvane Insurance", "Tidewater Indemnity"]
INSUREDS = ["Halloran Tooling", "Brightwater Cold Chain", "Pemberton Office Furniture", "Saltmarsh Foods", "Varga Precision Components",
            "Kilbride Logistics", "Moorcroft Garden Centres", "Ravensworth Print Works", "Oyelaran Medical Supplies", "Thistlewood Brewing",
            "Castellano Tile & Stone", "Fenwick Auto Group", "Lomax Packaging", "Grantham Seed Co", "Quillfeather Paper Mills"]


def sub_item(idx, plan):
    loc = plan["locale"]
    sym, code = CUR[loc]
    insured = R.choice(INSUREDS) + (" LLC" if loc == "US" else " Ltd")
    broker, bdom = R.choice(BROKERS)
    bfirst, blast = person(loc)
    eff = rand_date(date(2027, 1, 1), date(2027, 6, 30))
    lob = R.choice(["Commercial property", "Property and business interruption", "Commercial package (property and general liability)",
                    "Property and equipment breakdown"])
    limit = R.choice([5_000_000, 10_000_000, 25_000_000, 2_500_000]) if R.random() > 0.2 else None
    nloc = plan["n_locations"]
    thousands_sov = plan.get("thousands") == "sov"
    thousands_loss = plan.get("thousands") == "loss"
    locs = []
    for j in range(nloc):
        if loc == "US":
            c = R.choice(US_CITIES)
            addr = f"{R.randint(10, 9800)} {R.choice(STREETS)}, {c[0]}, {c[1]} {c[2]}"
        else:
            c = R.choice(UK_CITIES)
            addr = f"Unit {R.randint(1, 40)}, {R.choice(STREETS)}, {c[0]} {c[1]}"
        mult = 1000 if thousands_sov else 1
        bld = R.randint(300, 9000) * 1000 if thousands_sov else R.randint(250_000, 9_000_000) // 500 * 500
        cnt = R.randint(50, 3000) * 1000 if thousands_sov else R.randint(20_000, 3_000_000) // 100 * 100
        bi = (R.randint(0, 2000) * 1000 if thousands_sov else R.randint(0, 1_500_000) // 1000 * 1000) if R.random() > 0.2 else 0
        yb = R.randint(1948, 2021) if R.random() > 0.1 else None
        st = R.randint(1, 6) if R.random() > 0.08 else None
        sp = R.choice(["yes", "yes", "no", "partial"]) if R.random() > 0.08 else None
        locs.append(dict(no=(f"{j + 1}" if R.random() < 0.7 or j else f"{j + 1}"), addr=addr,
                         con=R.choice(CONSTR_US if loc == "US" else CONSTR_UK), occ=R.choice(OCCUP), yb=yb, st=st, sp=sp,
                         bld=float(bld), cnt=float(cnt), bi=float(bi)))
    loc_prefix = R.choice(["", "L-", "Loc "])
    for j, L in enumerate(locs):
        L["no"] = f"{loc_prefix}{j + 1:02d}" if loc_prefix == "L-" else f"{loc_prefix}{j + 1}"
    spw = {"yes": ["Y", "Yes", "Full"], "no": ["N", "No", "None"], "partial": ["Partial", "P"]}
    for L in locs:
        sqft = R.randint(30, 900) * 100
        L["area"] = (f"{sqft:,}" if loc == "US" else f"{round(sqft * 0.0929):,}") if R.random() > 0.1 else ""
        L["pc"] = str(R.choice([2, 3, 3, 4, 4, 5, 6, 8])) if R.random() > 0.1 else ""
        L["spw"] = R.choice(spw[L["sp"]]) if L["sp"] else R.choice(["", "unk", "?"])
    # losses
    years = plan["loss_years"]
    nl = plan["n_losses"]
    losses = []
    val_new = eff - timedelta(days=R.randint(30, 90))
    for _ in range(nl):
        dl = val_new - timedelta(days=R.randint(3, 365 * years - 5 - (eff - val_new).days))
        status = R.choice(["closed", "closed", "closed", "open", "reopened"])
        paid = round(R.uniform(500, 250_000), 2) if R.random() > 0.1 else 0.0
        if thousands_loss:
            paid = float(round(paid, -3))
        res = 0.0 if status == "closed" else (round(R.uniform(1000, 120_000), 2) if not thousands_loss else float(R.randint(1, 120) * 1000))
        losses.append(dict(date=dl, cause=R.choice(CAUSES), paid=paid, res=res, status=status, claim=f"{R.choice(['C', 'CL', 'X'])}{R.randint(100000, 999999)}",
                           locno=R.choice(locs)["no"], rep=min(dl + timedelta(days=R.randint(0, 21)), val_new)))
    losses.sort(key=lambda x: x["date"])
    # split losses between prior carrier and current carrier
    split = eff - timedelta(days=365 * R.randint(1, max(1, years - 1)))
    c_old, c_new = R.sample(CARRIERS, 2)
    val_old = split + timedelta(days=R.randint(10, 60)) if plan.get("diff_valuation", True) else val_new
    two_runs = R.random() < 0.7
    sup_run = plan.get("superseded_run")
    noise, consistency = [], []
    superseded = False

    def fm(x, thousands):
        if thousands:
            return f"{x / 1000:,.0f}"
        return R.choice([f"{x:,.2f}", f"{x:,.0f}" if x == int(x) else f"{x:,.2f}", f"{sym}{x:,.2f}"])

    docs = []
    # doc: broker covering email
    lim_txt = (f"We are looking for a limit of {sym}{limit:,.0f} per occurrence" + (f" with a {sym}{limit * 2:,.0f} aggregate." if R.random() < 0.5 else ".")) if limit else "Limit to be discussed once you have reviewed the values."
    att = ["schedule of values", "loss runs", "prior coverage summary"]
    rough_tiv = sum(L["bld"] + L["cnt"] + L["bi"] for L in locs)
    email_body = (f"From: {bfirst} {blast} <{bfirst.lower()}.{blast.lower().replace('-', '')}@{bdom}>\nTo: submissions@{R.choice(['ironwoodmutual', 'bastiongeneral', 'northfieldspec'])}.example.com\n"
                  f"Subject: New business submission - {insured} - eff {fdl(eff, loc)}\n\n{R.choice(['Hi all,', 'Good morning,', 'Dear Underwriting team,'])}\n\n"
                  f"Please find attached the {', '.join(att)} for {insured}, a {R.choice(['family-owned', 'private-equity backed', 'long-established', 'growing'])} "
                  f"business with {nloc} locations. Line of business: {lob}. Proposed effective date {fdl(eff, loc)}. {lim_txt}\n\n"
                  f"The total insured value is roughly {sym}{round(rough_tiv, -5) / 1e6:.1f}m; please rely on the schedule for exact numbers. "
                  + ("Note the schedule values are shown in thousands. " if thousands_sov else "")
                  + R.choice(["The client has invested heavily in sprinkler upgrades over the last three years. ",
                              "Two of the older sites are scheduled for roof replacement next spring. ",
                              "Risk management is strong and they have a full-time facilities manager. ",
                              "Please note quotes are needed by the end of next week. "])
                  + "\n\n" + R.choice(["Operations: the insured runs a single shift Monday to Friday with seasonal overtime before the holidays.",
                                       "Operations: two shifts, five days a week; the main site also holds finished goods for three regional customers.",
                                       "Operations: mostly daytime trading, with deliveries received early in the morning."])
                  + " " + R.choice(["All sites have monitored intruder alarms and the larger buildings have central station fire alarms.",
                                    "Housekeeping was rated good at the last insurer survey and hot work is under a permit system.",
                                    "Electrical installations are inspected every five years and the last thermographic survey found no issues."])
                  + ("\n\nLoss commentary: " + (f"the largest paid claim was the {max(losses, key=lambda x: x['paid'])['cause'].lower()} on {fdl(max(losses, key=lambda x: x['paid'])['date'], loc)}. "
                                                 if losses else "the client has no losses in the period. ")
                     + R.choice(["Corrective actions are in place for every material loss.", "The client is happy to discuss any of the claims on a call.",
                                 "Open claims are being handled by the carrier and the reserves shown are the carrier's."]))
                  + "\n\nCoverage requested: " + R.choice(["replacement cost on buildings and contents, 12 months BI indemnity period, flood and earthquake sublimits as expiring.",
                                                           "blanket limit across all locations, agreed value on stock, 18 months BI, equipment breakdown included.",
                                                           "all risks wording as expiring, no coinsurance, ordinance or law cover on the older buildings."])
                  + "\n\n" + R.choice(["Happy to arrange a site visit.", "Let me know if you need COPE details beyond the SOV.", "Thanks in advance for a quick look."])
                  + f"\n\nKind regards,\n{bfirst} {blast}\n{broker}\n{phone(loc)}")
    d_email = val_new + timedelta(days=R.randint(3, 20))
    docs.append({"type": "broker covering email", "date": fdl(d_email, loc), "source": broker, "body": email_body})
    sov_k = None
    # doc: SOV
    xh = ["Sq ft", "PC"] if loc == "US" else ["Floor area (m2)"]
    hdr = ["Loc", "Address", "Construction", "Occupancy", "Yr built", "Stories"] + xh + ["Sprinklered", "Building", "Contents", "BI/EE"]
    rv = tuple(range(len(hdr) - 3, len(hdr)))
    blank = [""] * len(xh)
    rows = []
    group_every = R.choice([0, 0, 4, 5, 6]) if nloc >= 8 else 0
    sub_rows = 0
    acc = [0.0, 0.0, 0.0]
    for j, L in enumerate(locs):
        rows.append([L["no"], L["addr"], L["con"], L["occ"], str(L["yb"]) if L["yb"] else R.choice(["", "unk"]),
                     str(L["st"]) if L["st"] else ""] + [L["area"], L["pc"]][:len(xh)] + [L["spw"], fm(L["bld"], thousands_sov), fm(L["cnt"], thousands_sov), fm(L["bi"], thousands_sov)])
        acc = [acc[0] + L["bld"], acc[1] + L["cnt"], acc[2] + L["bi"]]
        if group_every and (j + 1) % group_every == 0 and j + 1 < nloc:
            rows.append(["", "Subtotal", "", "", "", ""] + blank + ["", fm(acc[0], thousands_sov), fm(acc[1], thousands_sov), fm(acc[2], thousands_sov)])
            acc = [0.0, 0.0, 0.0]
            sub_rows += 1
    tb, tc, tbi = sum(L["bld"] for L in locs), sum(L["cnt"] for L in locs), sum(L["bi"] for L in locs)
    rows.append(["", "TOTAL", "", "", "", ""] + blank + ["", fm(tb, thousands_sov), fm(tc, thousands_sov), fm(tbi, thousands_sov)])
    if sub_rows:
        noise.append("subtotal_rows")
    broken = 0.25 if plan.get("broken") else 0.0
    if broken:
        noise.append("broken_alignment")
    sov_layout = plan.get("sov_layout", "table")
    unit = f"({code} 000s)" if thousands_sov else f"({code})"
    if sov_layout == "csv_paste":
        lines = [f"Statement of values {unit} - pasted from client spreadsheet", table(hdr, rows[:1], right=rv).splitlines()[1]]
        lines = [f"Statement of values {unit} - pasted from client spreadsheet", " | ".join(hdr), "-+-".join("-" * len(h) for h in hdr)]
        lines += [" | ".join(r) for r in rows]
        sov_body = "\n".join(lines)
    else:
        sov_body = f"{insured}\nSCHEDULE OF VALUES {unit}\nAs of {fdl(d_email - timedelta(days=R.randint(1, 20)), loc)}\n\n" + table(hdr, rows, broken=broken, right=rv)
    if thousands_sov:
        noise.append("values_in_thousands")
    sov_doc = {"type": "schedule of values", "date": fdl(d_email, loc), "source": f"{broker} (client spreadsheet)", "body": sov_body}

    def loss_doc(carrier, rows_l, val, period, thousands):
        if not rows_l:
            return {"type": "loss run", "date": fdl(val, loc), "source": carrier,
                    "body": f"{carrier} LOSS RUN\nInsured: {insured}\nPolicy periods: {period}\nValued as of {fdl(val, loc)}\n\nNo losses reported for the periods shown."}
        hdr_l = ["Claim no", "Date of loss", "Reported", "Loc", "Cause / description", "Paid", "Reserve", "Status"]
        tr = [[x["claim"], fdl(x["date"], loc), fdl(min(x["rep"], val), loc), x["locno"], x["cause"], fm(x["paid"], thousands), fm(x["res"], thousands),
               x["status"].capitalize() if R.random() < 0.7 else x["status"].upper()] for x in rows_l]
        unit_l = f" Amounts in {code} thousands." if thousands else f" Amounts in {code}."
        tot = sum(x["paid"] for x in rows_l)
        return {"type": "loss run", "date": fdl(val, loc), "source": carrier,
                "body": f"{carrier} LOSS RUN\nInsured: {insured}\nPolicy periods: {period}\nValuation date: {fdl(val, loc)}.{unit_l}\n\n"
                        + table(hdr_l, tr, broken=broken / 2, right=(5, 6)) + f"\n\nTotal paid this report: {fm(tot, thousands)}\nNotes: reserves are case reserves set by the claims adjuster and exclude IBNR. Recoveries are not netted from paid amounts. Claims closed without payment show zero paid. Loc refers to the location number on the insured's schedule.\nEnd of report"}
    old_rows = [x for x in losses if two_runs and x["date"] < split]
    new_rows = [x for x in losses if not (two_runs and x["date"] < split)]
    period_old = f"{fd(split - timedelta(days=365 * (years - 1)), 'iso')} to {fd(split, 'iso')}"
    period_new = f"{fd(split if two_runs else eff - timedelta(days=365 * years), 'iso')} to {fd(eff, 'iso')}"
    run_docs = []
    if two_runs:
        run_docs.append(("old", loss_doc(c_old, old_rows, val_old, period_old, thousands_loss)))
        if val_old != val_new:
            noise.append("different_valuation_dates")
    stale_rows = None
    stale_val = val_new - timedelta(days=R.randint(90, 200))
    if sup_run and any(x["date"] < stale_val for x in new_rows):
        # an earlier valuation lists only losses known at its date, with lower paid and higher case reserve
        stale_rows = [dict(x) for x in new_rows if x["date"] < stale_val]
        changed = []
        for x in stale_rows:
            if x["status"] != "closed" or R.random() < 0.3 or (x is stale_rows[-1] and not changed):
                sp_ = round(x["paid"] * R.uniform(0.3, 0.8), 2) if not thousands_loss else float(round(x["paid"] * 0.5, -3))
                x["res"] = round(x["res"] + (x["paid"] - sp_), 2)
                x["paid"] = sp_
                x["status"] = "open"
                changed.append(x["claim"])
        stale_doc = loss_doc(c_new, stale_rows, stale_val, period_new, thousands_loss)
        stale_doc["type"] = "loss run (earlier valuation)"
        run_docs.append(("stale", stale_doc))
        superseded = True
        noise.append("superseded_loss_run")
    run_docs.append(("new", loss_doc(c_new, new_rows, val_new, period_new, thousands_loss)))
    if thousands_loss:
        noise.append("values_in_thousands")
    # prior coverage
    pc_rows = []
    for y in range(years):
        ys = eff.year - years + y
        pc_rows.append([f"{ys}-{ys + 1}", c_old if (two_runs and date(ys + 1, eff.month, min(eff.day, 28)) <= split) else c_new,
                        f"{sym}{R.choice([2, 5, 10, 25])},000,000", f"{sym}{R.randint(18, 240) * 1000:,}", f"{sym}{R.choice([1, 5, 10, 25])},000"])
    pc_body = (f"Prior coverage summary prepared by {broker}\n\n" + table(["Policy year", "Carrier", "Limit", "Premium", "Deductible"], pc_rows) +
               "\n\nExpiring terms: all risks wording, replacement cost, 12 months BI indemnity. Flood and earthquake sublimited; terrorism excluded unless purchased.\nNo non-renewals or cancellations in the period. Claims notified to the carriers shown in the loss runs. " + R.choice(["Premiums shown exclude taxes.", "Deductibles are per occurrence.", "Figures from carrier invoices."]))
    pc_doc = {"type": "prior coverage summary", "date": fdl(d_email, loc), "source": broker, "body": pc_body}
    # assemble
    ordering = [("sov", sov_doc)] + run_docs
    if len(ordering) + 2 <= 5:
        ordering.append(("pc", pc_doc))
    all_docs = [("email", docs[0])] + ordering
    if plan.get("duplicate") and len(all_docs) < 5:
        all_docs.append(("dup", dict(run_docs[-1][1], type="loss run (duplicate attachment)")))
        noise.append("duplicated_attachment")
    corr = plan.get("correction") and len(all_docs) < 5
    if corr:
        j = R.randrange(nloc)
        old_v = locs[j]["bld"]
        new_v = old_v + R.choice([-1, 1]) * (R.randint(1, 9) * (100_000 if not thousands_sov else 100_000))
        if new_v <= 0:
            new_v = old_v + 200_000
        corr_body = (f"From: {bfirst} {blast} <{bfirst.lower()}.{blast.lower().replace('-', '')}@{bdom}>\nSubject: RE: New business submission - {insured}\n\n"
                     f"Quick correction from the client: location {locs[j]['no']} building value should be {sym}{new_v:,.0f}, not {sym}{old_v:,.0f} as shown on the SOV. "
                     f"Everything else stands.\n\n{bfirst}")
        all_docs.append(("corr", {"type": "broker follow-up email", "date": fdl(d_email + timedelta(days=R.randint(1, 6)), loc), "source": broker, "body": corr_body}))
        noise.append("broker_correction")
        superseded = True
    kmap = {}
    final = []
    for tag, dd in all_docs:
        final.append(dd)
        kmap.setdefault(tag, len(final))
        if tag in ("old", "stale", "new"):
            kmap[tag] = len(final)
    sov_k = kmap["sov"]
    loc_rows = []
    for L in locs:
        loc_rows.append({"location_number": L["no"], "address": L["addr"], "construction": L["con"], "occupancy": L["occ"],
                         "year_built": str(L["yb"]) if L["yb"] else "UNKNOWN", "stories": str(L["st"]) if L["st"] else "UNKNOWN",
                         "sprinklered": L["sp"] or "UNKNOWN", "building_value": g2(L["bld"]), "contents_value": g2(L["cnt"]),
                         "business_income_value": g2(L["bi"]), "source_document": sov_k})
    if corr:
        loc_rows[j]["building_value"] = g2(float(new_v))
        consistency.append({"field": f"locations[{j}].building_value", "documents": [sov_k, kmap["corr"]], "authoritative_document": kmap["corr"], "rule": "latest_correction_wins"})
    loss_rows = []
    for x in losses:
        is_old = two_runs and x["date"] < split
        k = kmap["old"] if is_old else kmap["new"]
        loss_rows.append({"date_of_loss": x["date"].isoformat(), "cause": x["cause"], "paid": g2(x["paid"]), "reserved": g2(x["res"]),
                          "status": x["status"], "valuation_date": (val_old if is_old else val_new).isoformat(), "source_document": k})
    if stale_rows:
        by_claim = {s["claim"]: s for s in stale_rows}
        for pos, x in enumerate(losses):
            s = by_claim.get(x["claim"])
            if not s:
                continue
            for fld, key in (("paid", "paid"), ("reserved", "res"), ("status", "status")):
                if x[key] != s[key]:
                    consistency.append({"field": f"losses[{pos}].{fld}", "documents": [kmap["stale"], kmap["new"]], "authoritative_document": kmap["new"], "rule": "latest_valuation_wins"})
    totals = {"location_count": str(len(locs)), "total_building": g2(tb), "total_contents": g2(tc), "total_business_income": g2(tbi),
              "total_insured_value": g2(sum(float(r["building_value"]) + float(r["contents_value"]) + float(r["business_income_value"]) for r in loc_rows)),
              "loss_count": str(len(losses)), "total_paid": g2(sum(x["paid"] for x in losses)), "total_reserved": g2(sum(x["res"] for x in losses)),
              "total_incurred": g2(sum(x["paid"] + x["res"] for x in losses))}
    totals["total_building"] = g2(sum(float(r["building_value"]) for r in loc_rows))
    consistency.sort(key=lambda c: (c["field"].split("[")[0], int(c["field"].split("[")[1].split("]")[0]) if "[" in c["field"] else 0))
    target = {"insured_name": V(insured, 1), "broker_name": V(broker, 1), "effective_date": V(eff.isoformat(), 1),
              "line_of_business": V(lob, 1), "requested_limit": V(g2(float(limit)) if limit else "UNKNOWN", 1),
              "locations": loc_rows, "losses": loss_rows, "totals": totals, "consistency": consistency}
    novel = sov_layout == "csv_paste" or plan.get("novel_extra", False)
    return {"input": packet(final), "target": target, "renderer": "sov_" + sov_layout, "novel": novel,
            "channels": sorted({"email", "table"}), "noise": sorted(set(noise)), "superseded": superseded, "n_docs": len(final)}


# ================================================================= KYC / LOAN
EMPLOYERS = ["Harborline Logistics", "Quarry Road Dental Group", "Brightwater Cold Chain", "Northfield County Schools", "Ember Kitchen Co",
             "Ravensworth Print Works", "Tidewater Health System", "Lantern Way Software", "Copper Beech Care Homes", "Saltmarsh Foods"]
PURPOSES = {"home_improvement": ["kitchen renovation", "Home improvement - new roof"], "debt_consolidation": ["consolidate credit cards", "Debt consolidation"],
            "vehicle_purchase": ["purchase of used vehicle", "Vehicle purchase"], "business": ["working capital for the business", "Equipment purchase for business"],
            "education": ["tuition fees", "Education"], "medical": ["dental surgery costs", "Medical expenses"], "other": ["wedding costs", "Other - relocation"]}
FREQ_WORD = {"biweekly": ["Bi-weekly", "Biweekly", "Every 2 weeks"], "semi_monthly": ["Semi-monthly", "Twice monthly"],
             "monthly": ["Monthly", "Monthly"], "weekly": ["Weekly", "Weekly"]}
FREQ_DAYS = {"biweekly": 14, "semi_monthly": 15, "monthly": 30, "weekly": 7}
FREQ_PER_YEAR = {"biweekly": 26, "semi_monthly": 24, "monthly": 12, "weekly": 52}


def pay_dates(end, freq, anchor=None):
    """(previous, latest) pay dates on the applicant's one pay schedule, latest on or before `end`.
    Weekly pays every Friday; biweekly pays every second Friday counted from the applicant's `anchor` Friday."""
    if freq in ("weekly", "biweekly"):
        cur = end - timedelta(days=(end.weekday() - 4) % 7)
        if freq == "biweekly" and (cur - anchor).days % 14:
            cur -= timedelta(days=7)
        return cur - timedelta(days=FREQ_DAYS[freq]), cur

    def mlast(y, m):
        return (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1))

    def back(y, m):
        return (y - 1, 12) if m == 1 else (y, m - 1)
    if freq == "monthly":
        cur = date(end.year, end.month, 28) if end.day >= 28 else date(*back(end.year, end.month), 28)
        return date(*back(cur.year, cur.month), 28), cur
    if end.day == mlast(end.year, end.month).day:
        cur = end
    elif end.day >= 15:
        cur = date(end.year, end.month, 15)
    else:
        cur = mlast(*back(end.year, end.month))
    prev = date(cur.year, cur.month, 15) if cur.day != 15 else mlast(*back(cur.year, cur.month))
    return prev, cur


DEDUCTIONS = [("Income tax", 0.15), ("Social security / NI", 0.03), ("Retirement", 0.05)]


def stub_figures(per, segments, other_ytd):
    """Current and YTD deductions and net pay from the same figures the stub shows.
    segments: (rate, periods) pairs paid so far this year; net = gross - listed deductions, to the cent."""
    cur = [round(per * r, 2) for _, r in DEDUCTIONS]
    ytd_reg = round(sum(rate * n for rate, n in segments), 2)
    ytd_ded = [round(sum(round(rate * r, 2) * n for rate, n in segments) + round(other_ytd * r, 2), 2) for _, r in DEDUCTIONS]
    return {"ytd": ytd_reg, "ded": cur, "ded_ytd": ytd_ded, "net": round(per - sum(cur), 2)}


def period_no(d, freq):
    if freq in ("weekly", "biweekly"):
        return (d.timetuple().tm_yday - 1) // FREQ_DAYS[freq] + 1
    if freq == "monthly":
        return d.month
    return (d.month - 1) * 2 + (1 if d.day == 15 else 2)


def kyc_item(idx, plan):
    loc = plan["locale"]
    entity = plan["entity"]
    n_app = plan["n_applicants"]
    app_date = rand_date(date(2026, 3, 1), date(2026, 11, 10))
    note_date = app_date + timedelta(days=R.randint(20, 60)) if R.random() > 0.3 else None
    apps = []
    for a in range(n_app):
        first, last = person(loc)
        if a == 1 and R.random() < 0.5:
            last = apps[0]["last"]
        mid = R.choice(MIDDLE)
        dob = date(R.randint(1958, 2001), R.randint(1, 12), R.randint(1, 28))
        if loc == "US":
            c = R.choice(US_CITIES)
            city, pc = c[0], c[2]
            idt = R.choice(["drivers_license", "drivers_license", "state_id", "passport"])
        elif loc == "UK":
            c = R.choice(UK_CITIES)
            city, pc = c[0], c[1]
            idt = R.choice(["passport", "drivers_license", "residence_permit"])
        else:
            c = R.choice(EU_CITIES)
            city, pc = c[0], c[1]
            idt = R.choice(["national_id_card", "passport", "residence_permit"])
        addr1 = f"{R.randint(2, 480)} {R.choice(STREETS)}" if a == 0 or R.random() < 0.5 else None
        freq = R.choice(["biweekly", "semi_monthly", "monthly", "weekly"] if loc == "US" else ["monthly", "monthly", "weekly"])
        salary = float(R.randint(32, 185) * 1000)
        apps.append(dict(first=first, last=last, mid=mid, dob=dob, city=city, pc=pc, idt=idt, addr1=addr1,
                         idno="TEST-ID-" + "".join(R.choice("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(6)),
                         employer=R.choice(EMPLOYERS) if R.random() > 0.15 else None, freq=freq, salary=salary,
                         per=round(salary / FREQ_PER_YEAR[freq], 2), emp_id=f"E{R.randint(10000, 99999)}",
                         tax=(R.choice(["Single", "Married filing jointly", "Head of household"]) if loc == "US" else R.choice(["1257L", "1257L", "BR"]) if loc == "UK"
                              else R.choice(["standard rate", "tax table 1"])),
                         acct=R.randint(1000, 9999), ot_ytd=round(R.uniform(0, 900), 2), hol_ytd=round(R.uniform(0, 1500), 2), bon_ytd=round(R.uniform(0, 3000), 2)))
    if n_app == 2 and apps[1]["addr1"] is None:
        apps[1].update(addr1=apps[0]["addr1"], city=apps[0]["city"], pc=apps[0]["pc"])
    # v3.3: one pay schedule per applicant; a per-case RNG keeps the shared stream R unchanged
    RK = random.Random(81_2026_1212 * 100 + idx)
    for a in apps:
        a["anchor"] = date(2026, 1, 2) + timedelta(days=7 * RK.randint(0, 1))
    purpose = R.choice(list(PURPOSES)) if not entity else "business"
    amount = float(R.randint(5, 400) * 1000) if not entity else float(R.randint(50, 2000) * 1000)
    biz = R.choice(INSUREDS) + (" LLC" if loc == "US" else " Ltd" if loc == "UK" else " BV") if entity else None
    noise, consistency, docs_gold, income = [], [], [], []
    superseded = False
    novel = plan.get("app_layout") in ("los_export", "two_column") or plan.get("novel_extra", False)
    name_var = plan.get("name_variant")
    stale = plan.get("stale_stub")
    docs = []

    def full(a):
        return f"{a['first']} {a['last']}"

    # ---------- application summary
    k_app = 1
    ad = app_date
    layout = plan.get("app_layout", "form")
    pw = R.choice(PURPOSES[purpose])
    purpose_stated = entity or R.random() > 0.2
    if not purpose_stated:
        pw = R.choice(["", "see notes", "TBC"])
    app_name = [full(a) for a in apps]
    if name_var:
        a0 = apps[0]
        app_name[0] = (f"{NICK.get(a0['first'], a0['first'][0] + '.')} {a0['last']}" if a0['first'] in NICK else f"{a0['first'][0]}. {a0['last']}")
    if layout == "form":
        lines = [f"LOAN APPLICATION SUMMARY", f"Application date: {fdl(ad, loc)}", f"Amount requested: {money(amount, loc)}", f"Purpose: {pw}"]
        if entity:
            lines.append(f"Borrowing entity: {biz}")
        if note_date:
            lines.append(f"Expected note date: {fdl(note_date, loc)}")
        for i, a in enumerate(apps):
            lines += [f"-- Applicant {i + 1} --", f"Name: {app_name[i]}", f"Date of birth: {fdl(a['dob'], loc)}",
                      f"Address: {a['addr1']}, {a['city']} {a['pc']}", f"Employer: {a['employer'] or 'Self-employed / not stated'}",
                      f"Stated annual income: {money(a['salary'], loc)}"]
        body = "\n".join(lines)
    elif layout == "two_column":
        hdr = ["Field", "Applicant 1"] + (["Applicant 2"] if n_app == 2 else [])
        rows = [["Name"] + app_name, ["DOB"] + [fdl(a["dob"], loc) for a in apps], ["Street"] + [a["addr1"] for a in apps],
                ["City"] + [a["city"] for a in apps], ["Postcode/ZIP"] + [a["pc"] for a in apps],
                ["Employer"] + [a["employer"] or "-" for a in apps], ["Annual income"] + [money(a["salary"], loc) for a in apps]]
        body = (f"Application summary (branch system print)\nDate: {fdl(ad, loc)}\nLoan: {money(amount, loc)} for {pw}\n"
                + (f"Borrower: {biz}\n" if entity else "") + (f"Note date: {fdl(note_date, loc)}\n" if note_date else "") + "\n" + table(hdr, rows))
    else:  # los_export
        lines = [f"LOS_EXPORT_BEGIN app_id=A{R.randint(1000000, 9999999)}", f"APP.DATE={fd(ad, 'iso')}", f"APP.AMOUNT={amount:.2f}",
                 f"APP.CCY={CUR[loc][1]}", f"APP.PURPOSE_TEXT={pw}"]
        if entity:
            lines.append(f"APP.ENTITY.LEGAL_NAME={biz}")
        if note_date:
            lines.append(f"APP.NOTE_DATE={fd(note_date, 'iso')}")
        for i, a in enumerate(apps):
            p = f"BORROWER[{i}]"
            lines += [f"{p}.NAME={app_name[i]}", f"{p}.DOB={fd(a['dob'], 'iso')}", f"{p}.ADDR1={a['addr1']}", f"{p}.CITY={a['city']}",
                      f"{p}.POSTAL={a['pc']}", f"{p}.EMPLOYER={a['employer'] or ''}", f"{p}.INCOME_ANNUAL={a['salary']:.2f}"]
        lines.append("LOS_EXPORT_END")
        body = "\n".join(lines)
    rent = money(float(R.randint(6, 28) * 100), loc)
    fin = table(["Assets and liabilities (as declared)", "Amount"],
                [["Savings and current accounts", money(float(R.randint(2, 90) * 500), loc, "plain")],
                 ["Vehicle", money(float(R.randint(0, 30) * 1000), loc, "plain")],
                 ["Credit card balances", money(float(R.randint(0, 40) * 100), loc, "plain")],
                 ["Other loans", money(float(R.randint(0, 25) * 1000), loc, "plain")]], right=(1,))
    body += (f"\n\nHousing: {R.choice(['renting', 'owner with mortgage', 'living with family'])}, monthly housing cost {rent}\n"
             f"Dependants: {R.randint(0, 3)}\n\n{fin}\n\nDeclarations: applicant(s) confirm the information is true and complete; consent given for credit reference and identity checks; "
             f"not a politically exposed person; no bankruptcy in the last six years.\nChannel: {R.choice(['branch', 'online', 'broker introduced', 'telephone'])}")
    docs.append({"type": "application summary", "date": fdl(ad, loc), "source": "loan origination system", "body": body})
    docs_gold.append({"source_document": 1, "type": "application_summary", "date": ad.isoformat()})
    for i, a in enumerate(apps):
        income.append({"applicant": i + 1, "payer": a["employer"] or "UNKNOWN", "amount": g2(a["salary"]), "frequency": "annual",
                       "basis": "gross", "source_document": 1})
    # plan the other docs
    others = []
    for i, a in enumerate(apps):
        if i == 0 or R.random() < 0.6:
            others.append(("id", i))
    if apps[0]["employer"]:
        others += [("stub", 0, "a"), ("stub", 0, "b")]
    if n_app == 2 and apps[1]["employer"] and R.random() < 0.5:
        others.append(("stub", 1, "a"))
    others.append(("bank", 0))
    if apps[0]["employer"] and R.random() < 0.6:
        others.append(("letter", 0))
    if entity:
        others.append(("bo",))
        if plan.get("biz_statement"):
            others.append(("bank", 0, "business"))
    if R.random() < 0.35:
        others.insert(0, ("cover",))
    if plan.get("duplicate"):
        others.append(("dup",))
    for victim in [("stub", 1, "a"), ("letter", 0), ("cover",), ("dup",), ("bank", 0, "business")]:
        if len(others) > 7 and victim in others:
            others.remove(victim)
    if len(others) < 3:
        others.insert(0, ("cover",))
    upload = ad + timedelta(days=R.randint(1, 5))
    pay_cache = {}

    def payinfo(i):
        # shared payroll facts per applicant: consecutive pay dates on the frequency grid and YTD that grows by the period pay
        if i in pay_cache:
            return pay_cache[i]
        a = apps[i]
        prev_b, cur_b = pay_dates(ad - timedelta(days=R.randint(3, 20)), a["freq"], a["anchor"])
        n_b = period_no(cur_b, a["freq"])
        per = a["per"]
        if stale and i == 0:
            _, sd = pay_dates(ad - timedelta(days=R.randint(150, 230)), a["freq"], a["anchor"])
            sp_ = round(per * R.uniform(0.88, 0.97), 2)
            n_s = period_no(sd, a["freq"])
            seg_b = [(sp_, n_s), (per, n_b - n_s)] if sd.year == cur_b.year else [(per, n_b)]
            info_a = (sd, sp_, [(sp_, n_s)], n_s)
        else:
            seg_b = [(per, n_b)]
            n_a = period_no(prev_b, a["freq"])
            info_a = (prev_b, per, [(per, n_a)], n_a)
        pay_cache[i] = {"a": info_a, "b": (cur_b, per, seg_b, n_b)}
        return pay_cache[i]
    id_k = {}
    last_stub_doc = None
    for spec in others:
        k = len(docs) + 1
        kind = spec[0]
        if kind == "cover":
            cd = upload
            body = (f"From: {R.choice(FIRST_US)} {R.choice(LAST)} <lending@{R.choice(['northgatebank', 'kestrelvale'])}.example.com>\nDate: {fdl(cd, loc)}\n"
                    f"Subject: Packet for {app_name[0]}\n\nUnderwriting, the full packet is attached in the order received. "
                    + R.choice(["One pay stub looks old, please check.", "ID scan is poor quality, sorry.", "Customer is keen to close quickly.", "Bank statement is an extract only."])
                    + "\n\nChecklist completed at branch:\n- identity seen in person: " + R.choice(["yes", "no, uploaded by customer"]) + "\n- proof of address: on file\n- income evidence: attached\n- sanctions screening: run, no match\n\nPlease call me if anything is missing.")
            docs.append({"type": "cover note", "date": fdl(cd, loc), "source": "loan officer", "body": body})
            docs_gold.append({"source_document": k, "type": "cover_note", "date": cd.isoformat()})
        elif kind == "id":
            a = apps[spec[1]]
            issued = a["dob"].replace(year=min(2025, a["dob"].year + R.randint(20, 40)))
            if issued > ad:
                issued = ad - timedelta(days=R.randint(200, 2000))
            expires = issued.replace(year=issued.year + 10)
            nm = f"{a['first']} {a['mid']} {a['last']}"
            idlabel = {"drivers_license": "DRIVER LICENSE", "state_id": "STATE IDENTIFICATION CARD", "passport": "PASSPORT",
                       "residence_permit": "RESIDENCE PERMIT", "national_id_card": "IDENTITY CARD"}[a["idt"]]
            if a["idt"] == "drivers_license":
                xline = "\n" + ocr(f"Class {'C' if loc == 'US' else 'B'}  restrictions NONE  endorsements NONE" + ("  donor Y" if loc == "US" and R.random() < 0.5 else ""), 0.3)
            elif a["idt"] == "passport":
                xline = "\n" + ocr(f"Type P   Code {dict(US='USA', UK='GBR').get(loc, R.choice(['BEL', 'NLD', 'IRL', 'FRA']))}   Sex {R.choice(['M', 'F'])}", 0.3)
            elif a["idt"] == "residence_permit":
                xline = "\n" + ocr(f"Permit type: {R.choice(['Leave to remain', 'Settled status', 'Temporary residence'])}   Remarks: {R.choice(['NONE', 'Work permitted'])}", 0.3)
            else:
                xline = ""
            addr_line = "" if a["idt"] in ("passport", "residence_permit") else f"{ocr('Address', 0.5)}: {a['addr1']}, {a['city']} {a['pc']}\n"
            body = (f"[scan, front side, OCR text]\n{ocr(idlabel + ' - ISSUING AUTHORITY COPY', 0.3)}\n{ocr('Document No', 0.5)}: {a['idno']}\n"
                    f"{ocr('Name', 0.5)}: {nm}\n{ocr('Date of Birth', 0.5)}: {fd(a['dob'], 'abbr' if loc != 'US' else 'us_abbr')}\n"
                    f"{addr_line}{ocr('Issued', 0.5)}: {fd(issued, 'iso')}   {ocr('Expires', 0.5)}: {fd(expires, 'iso')}"
                    f"{xline}\n[photo area] [signature area, illegible]")
            noise.append("ocr")
            docs.append({"type": "identity document scan", "date": fdl(upload, loc), "source": "document upload", "body": body})
            docs_gold.append({"source_document": k, "type": "identity_document", "date": issued.isoformat()})
            id_k[spec[1]] = k
        elif kind == "stub":
            a = apps[spec[1]]
            pi = payinfo(spec[1])
            pay_d, per, segs, n_p = pi[spec[2]] if not (spec[1] == 1) else pi["b"]
            if spec[2] == "a" and stale and spec[1] == 0:
                noise.append("stale_pay_stub")
            stub_name = full(a) if not (name_var and spec[1] == 0 and R.random() < 0.6) else f"{a['last'].upper()}, {a['first'].upper()} {a['mid'][0]}"
            oth = (0.0, 0.0, 0.0) if n_p == 1 else (a["ot_ytd"], a["hol_ytd"], a["bon_ytd"])
            sf = stub_figures(per, segs, sum(oth))
            ytd = sf["ytd"]
            rows = [["Regular", money(per, loc, "plain"), money(ytd, loc, "plain")], ["Overtime", "0.00", money(oth[0], loc, "plain")],
                    ["Holiday pay", "0.00", money(oth[1], loc, "plain")], ["Bonus", "0.00", money(oth[2], loc, "plain")]]
            ded = [[lbl, money(c, loc, "plain"), money(y, loc, "plain")] for (lbl, _), c, y in zip(DEDUCTIONS, sf["ded"], sf["ded_ytd"])]
            tax_lbl = {"US": "Filing status", "UK": "Tax code", "EU": "Tax basis"}[loc]
            body = (f"{a['employer']}\n{'EARNINGS STATEMENT' if loc == 'US' else 'PAYSLIP'}\nEmployee: {stub_name}\nPay date: {fdl(pay_d, loc)}\n"
                    f"Pay frequency: {R.choice(FREQ_WORD[a['freq']])}\nGross pay this period: {money(per, loc)}\n\n"
                    + table(["Earnings", "Current", "YTD"], rows, right=(1, 2)) + "\n\n" + table(["Deductions", "Current", "YTD"], ded, right=(1, 2))
                    + f"\n\nNet pay: {money(sf["net"], loc)}\nEmployee ID: {a['emp_id']}   {tax_lbl}: {a['tax']}\nPaid by bank transfer to account ending {a['acct']}.")
            docs.append({"type": "pay stub", "date": fdl(upload, loc), "source": "applicant upload", "body": body})
            docs_gold.append({"source_document": k, "type": "pay_stub", "date": pay_d.isoformat()})
            income.append({"applicant": spec[1] + 1, "payer": a["employer"], "amount": g2(per), "frequency": a["freq"], "basis": "gross", "source_document": k})
            last_stub_doc = k
        elif kind == "bank":
            a = apps[0]
            biz_acct = len(spec) > 2 and spec[2] == "business"
            months = 2 if (plan.get("long_statement") and not biz_acct) else 1
            end = ad - timedelta(days=R.randint(5, 25))
            start = end - timedelta(days=30 * months)
            bal = round(R.uniform(800, 25000), 2) if not biz_acct else round(R.uniform(20000, 250000), 2)
            rows = []
            pad = 0
            if a["employer"] and not biz_acct:
                # payroll credits fall on the applicant's pay dates, net of deductions as on the pay stubs
                _, pdte = pay_dates(end, a["freq"], a["anchor"])
                amt_net = stub_figures(a["per"], [], 0.0)["net"]
                while pdte >= start:
                    amt = amt_net
                    bal += amt
                    rows.append((pdte, f"PAYROLL {a['employer'].upper()[:18]}", "", money(amt, loc, "plain")))
                    pdte = pay_dates(pdte - timedelta(days=1), a["freq"], a["anchor"])[1]
                if a["freq"] == "biweekly":
                    # v3.2 rendered a credit every Friday here; one R draw per dropped row (made where its table drew) keeps later cases on the same stream
                    pad = sum((start + timedelta(days=x)).weekday() == 4 for x in range((end - start).days + 1)) - len(rows)
            for t in range(R.randint(24, 40) * months):
                td = start + timedelta(days=R.randint(0, 30 * months))
                if biz_acct and R.random() < 0.3:
                    amt = round(R.uniform(800, 30000), 2)
                    bal += amt
                    rows.append((td, f"{R.choice(['BACS', 'ACH', 'FPS'])} {R.choice(INSUREDS).upper()[:16]} INV {R.randint(1000, 9999)}", "", money(amt, loc, "plain")))
                else:
                    amt = round(R.uniform(4, 900) if not biz_acct else R.uniform(50, 12000), 2)
                    bal -= amt
                    desc_b = (R.choice(MERCHANTS).upper()[:20] + R.choice([" CARD", " DD", " POS", ""])) if not biz_acct else R.choice(
                        ["SUPPLIER PAYMENT", "PAYROLL RUN", "RENT", "UTILITIES DD", "CARD SETTLEMENT FEE", "VAT/SALES TAX", "LEASE PAYMENT"])
                    rows.append((td, desc_b, money(amt, loc, "plain"), ""))
            rows.sort()
            trs = [[fd(r[0], "iso" if loc != "US" else "us_abbr"), r[1], r[2], r[3]] for r in rows]
            noise_lines = "\nThis extract shows transactions only for the period stated. Pending items are not shown. Opening balance carried forward from the previous period."
            holder = (biz.upper() if biz_acct else full(a).upper()) if R.random() < 0.5 else (biz if biz_acct else full(a))
            head = f"{'Business account statement' if biz_acct else 'Statement extract'}\nAccount holder: {holder}\nAccount: ****{R.randint(1000, 9999) if biz_acct else a['acct']}\nPeriod: {fdl(start, loc)} to {fdl(end, loc)}\n\n"
            tbl = table(["Date", "Description", "Debit", "Credit"], trs, broken=0.1, right=(2, 3))
            for _ in range(pad):
                R.random()
            body = head + tbl + f"\n\nClosing balance {money(bal, loc)}" + noise_lines
            docs.append({"type": "bank statement extract", "date": fdl(upload, loc), "source": "applicant upload", "body": body})
            docs_gold.append({"source_document": k, "type": "bank_statement", "date": end.isoformat()})
        elif kind == "letter":
            a = apps[0]
            dated = R.random() > 0.3
            ld = ad - timedelta(days=R.randint(2, 40))
            body = ((f"{fdl(ld, loc)}\n\n" if dated else "") + f"To whom it may concern,\n\nThis letter confirms that {full(a)} has been employed by {a['employer']} "
                    f"since {R.choice(MONTHS)} {R.randint(2008, 2023)} as a {R.choice(['senior technician', 'nurse', 'account manager', 'teacher', 'software engineer', 'warehouse supervisor'])}. "
                    f"Current annual base salary is {money(a['salary'], loc)}. {R.choice(['Employment is permanent and full time.', 'There are no plans to change their role.', 'Bonus is discretionary and not included.'])} "
                    f"Salary is paid {R.choice(['by bank transfer', 'through our payroll provider'])} and the employee is not on probation or under notice. This letter is provided at the employee's request for a loan application and gives no other assurance.\n\n"
                    f"{R.choice(FIRST_US)} {R.choice(LAST)}\nHR {R.choice(['Manager', 'Business Partner', 'Officer'])}, {a['employer']}\n{phone(loc)}")
            docs.append({"type": "employer letter", "date": fdl(upload, loc), "source": "employer", "body": body})
            docs_gold.append({"source_document": k, "type": "employer_letter", "date": ld.isoformat() if dated else "UNKNOWN"})
            income.append({"applicant": 1, "payer": a["employer"], "amount": g2(a["salary"]), "frequency": "annual", "basis": "gross", "source_document": k})
        elif kind == "bo":
            n_own = plan["n_owners"]
            owners = []
            pcts = []
            remaining = 100.0
            for o in range(n_own):
                if o < len(apps) and R.random() < 0.8:
                    nm = full(apps[o])
                else:
                    f_, l_ = person(loc)
                    nm = f"{f_} {l_}"
                p = R.choice([10, 12.5, 15, 20, 24, 25, 30, 33.3, 40, 50, 51, 60])
                p = min(p, remaining - 5 * (n_own - o - 1)) if remaining > 5 * (n_own - o) else 5
                remaining -= p
                pstr = (f"{p:g}" if R.random() > 0.08 else None)
                ctrl = R.choice(["yes", "no"]) if R.random() > 0.12 else None
                owners.append({"name": nm, "pct": pstr, "ctrl": ctrl})
            if not any(o["ctrl"] == "yes" for o in owners) and owners[0]["ctrl"] is not None:
                owners[0]["ctrl"] = "yes"
            bd = ad - timedelta(days=R.randint(0, 20))
            dated = R.random() > 0.25
            rows = [[o["name"], o["pct"] + "%" if o["pct"] else "not stated", {"yes": "Y", "no": "N", None: ""}[o["ctrl"]],
                     R.choice(["Managing member", "Director", "Investor", "CFO", "Silent partner"])] for o in owners]
            body = (f"Company registry extract (summary)\nName: {biz}\nRegistration no: {R.randint(10000000, 99999999)}\nIncorporated: {fd(date(R.randint(1995, 2020), R.randint(1, 12), R.randint(1, 28)), 'iso')}\nStatus: active\nRegistered office: {R.randint(2, 300)} {R.choice(STREETS)}\nNature of business: {R.choice(OCCUP).lower()} operations\n\n"
                    f"Beneficial ownership certification - {biz}\n" + (f"Certified on {fdl(bd, loc)}\n" if dated else "") +
                    "Individuals owning an equity interest and the control person, as stated by the entity:\n\n" + table(["Name", "Ownership %", "Control person", "Title"], rows)
                    + "\n\nCertified by the entity's authorised signer.")
            docs.append({"type": "beneficial ownership table", "date": fdl(upload, loc), "source": biz, "body": body})
            docs_gold.append({"source_document": k, "type": "beneficial_ownership_table", "date": bd.isoformat() if dated else "UNKNOWN"})
            bo_gold = [{"name": o["name"], "ownership_percent": o["pct"] or "UNKNOWN", "control_person": o["ctrl"] or "UNKNOWN", "source_document": k} for o in owners]
        elif kind == "dup":
            src_k = len(docs)
            src_doc = docs[src_k - 1]
            docs.append(dict(src_doc))
            dg = dict(docs_gold[src_k - 1], source_document=k)
            docs_gold.append(dg)
            noise.append("duplicated_attachment")
    if not entity:
        bo_gold = []
    # applicants gold
    gold_apps = []
    for i, a in enumerate(apps):
        nm_full = f"{a['first']} {a['mid']} {a['last']}" if i in id_k else full(a)
        name_k = id_k.get(i, 1)
        if i == 0 and name_var and i not in id_k:
            nm_full, name_k = app_name[0], 1
        ga = {"full_name": V(nm_full, name_k), "date_of_birth": V(a["dob"].isoformat(), 1),
              "id_document_type": V(a["idt"] if i in id_k else "UNKNOWN", id_k.get(i)),
              "id_document_number": V(a["idno"] if i in id_k else "UNKNOWN", id_k.get(i)),
              "address_line1": V(a["addr1"], 1), "city": V(a["city"], 1), "postcode_or_zip": V(a["pc"], 1),
              "employer": V(a["employer"] or "UNKNOWN", 1)}
        gold_apps.append(ga)
        if i in id_k and name_var and i == 0:
            consistency.append({"field": f"applicants[{i}].full_name", "documents": [1, id_k[i]], "authoritative_document": id_k[i], "rule": "identity_document_wins"})
            if name_var and i == 0:
                noise.append("name_variant")
    if name_var and not consistency:
        noise.append("name_variant")
    if stale:
        superseded = True
    target = {"business_name": V(biz or "UNKNOWN", 1 if biz else None), "loan_amount_requested": V(g2(amount), 1),
              "loan_purpose": V(purpose if purpose_stated else "UNKNOWN", 1 if purpose_stated else None), "note_date": V(note_date.isoformat() if note_date else "UNKNOWN", 1 if note_date else None),
              "applicants": gold_apps, "beneficial_owners": bo_gold, "income": income, "documents": docs_gold, "consistency": consistency}
    chans = sorted({"form", "ocr_scan", "table"} | ({"email"} if any(o[0] == "cover" for o in others) else set()) | ({"letter"} if any(o[0] == "letter" for o in others) else set()))
    return {"input": packet(docs), "target": target, "renderer": "app_" + layout, "novel": novel, "channels": chans,
            "noise": sorted(set(noise)), "superseded": superseded, "n_docs": len(docs)}


# ================================================================= schemas and prompts
def sv(pattern=None, enum=None):
    val = {"type": "string"}
    if pattern:
        val["pattern"] = pattern
    if enum:
        val["enum"] = enum + ["UNKNOWN"]
    return {"type": "object", "properties": {"value": val, "source_document": {"type": ["integer", "null"], "minimum": 1}},
            "required": ["value", "source_document"], "additionalProperties": False}


DATE = r"^(?:\d{4}-\d{2}-\d{2}|UNKNOWN)$"
AMT = r"^(?:\d+\.\d{2}|UNKNOWN)$"
DOCN = {"type": "integer", "minimum": 1}


def obj(props, required=None):
    return {"type": "object", "properties": props, "required": required or list(props), "additionalProperties": False}


def consistency(rules):
    return {"type": "array", "items": obj({"field": {"type": "string"}, "documents": {"type": "array", "items": DOCN, "minItems": 2, "uniqueItems": True},
                                           "authoritative_document": DOCN, "rule": {"type": "string", "enum": rules}})}


ISSUE_CODES = sorted(ISSUES)
SCHEMAS = {
    "complaint": obj({
        "complainant_name": sv(), "account_last4": sv(r"^(?:\d{4}|UNKNOWN)$"), "product": sv(), "firm_reference": sv(),
        "desired_outcome": sv(enum=sorted(OUTCOMES)),
        "issues": {"type": "array", "minItems": 1, "maxItems": 6, "items": obj({
            "issue": {"type": "string", "enum": ISSUE_CODES}, "evidence_quote": {"type": "string", "minLength": 1},
            "amount": {"type": "string", "pattern": AMT}, "amount_source_document": {"type": ["integer", "null"], "minimum": 1},
            "source_document": DOCN})},
        "contacts": {"type": "array", "minItems": 1, "items": obj({
            "date": {"type": "string", "pattern": DATE}, "channel": {"type": "string", "enum": ["chat", "email", "letter", "phone", "social_media", "web_form"]},
            "party": {"type": "string", "enum": ["customer", "firm"]}, "source_document": DOCN})},
        "consistency": consistency(["customer_correction_wins", "latest_customer_statement_wins"])}),
    "fnol": obj({
        "policy_number": sv(), "claim_number": sv(), "insured_name": sv(), "date_of_loss": sv(DATE),
        "time_of_loss": sv(r"^(?:([01]\d|2[0-3]):[0-5]\d|UNKNOWN)$"), "loss_location": sv(), "loss_description": sv(),
        "police_report_number": sv(), "injuries": sv(enum=["no", "yes"]), "estimated_amount": sv(AMT), "contact_phone": sv(),
        "consistency": consistency(["insured_correction_wins", "latest_estimate_wins", "source_of_record_wins"])}),
    "submission": obj({
        "insured_name": sv(), "broker_name": sv(), "effective_date": sv(DATE), "line_of_business": sv(), "requested_limit": sv(AMT),
        "locations": {"type": "array", "minItems": 1, "maxItems": 60, "items": obj({
            "location_number": {"type": "string"}, "address": {"type": "string"}, "construction": {"type": "string"},
            "occupancy": {"type": "string"}, "year_built": {"type": "string", "pattern": r"^(?:\d{4}|UNKNOWN)$"},
            "stories": {"type": "string", "pattern": r"^(?:\d+|UNKNOWN)$"},
            "sprinklered": {"type": "string", "enum": ["yes", "no", "partial", "UNKNOWN"]},
            "building_value": {"type": "string", "pattern": AMT}, "contents_value": {"type": "string", "pattern": AMT},
            "business_income_value": {"type": "string", "pattern": AMT}, "source_document": DOCN})},
        "losses": {"type": "array", "maxItems": 60, "items": obj({
            "date_of_loss": {"type": "string", "pattern": DATE}, "cause": {"type": "string"}, "paid": {"type": "string", "pattern": AMT},
            "reserved": {"type": "string", "pattern": AMT}, "status": {"type": "string", "enum": ["closed", "open", "reopened", "UNKNOWN"]},
            "valuation_date": {"type": "string", "pattern": DATE}, "source_document": DOCN})},
        "totals": obj({k: {"type": "string", "pattern": (r"^\d+$" if k.endswith("count") else r"^\d+\.\d{2}$")} for k in
                       ["location_count", "total_building", "total_contents", "total_business_income", "total_insured_value",
                        "loss_count", "total_paid", "total_reserved", "total_incurred"]}),
        "consistency": consistency(["latest_correction_wins", "latest_valuation_wins"])}),
    "kyc_loan": obj({
        "business_name": sv(), "loan_amount_requested": sv(AMT), "loan_purpose": sv(enum=sorted(PURPOSES)), "note_date": sv(DATE),
        "applicants": {"type": "array", "minItems": 1, "maxItems": 2, "items": obj({
            "full_name": sv(), "date_of_birth": sv(DATE),
            "id_document_type": sv(enum=["drivers_license", "national_id_card", "passport", "residence_permit", "state_id"]),
            "id_document_number": sv(r"^(?:TEST-ID-[A-Z0-9]{6}|UNKNOWN)$"), "address_line1": sv(), "city": sv(), "postcode_or_zip": sv(),
            "employer": sv()})},
        "beneficial_owners": {"type": "array", "maxItems": 4, "items": obj({
            "name": {"type": "string"}, "ownership_percent": {"type": "string", "pattern": r"^(?:\d+(?:\.\d+)?|UNKNOWN)$"},
            "control_person": {"type": "string", "enum": ["yes", "no", "UNKNOWN"]}, "source_document": DOCN})},
        "income": {"type": "array", "minItems": 1, "items": obj({
            "applicant": {"type": "integer", "minimum": 1, "maximum": 2}, "payer": {"type": "string"}, "amount": {"type": "string", "pattern": AMT},
            "frequency": {"type": "string", "enum": ["annual", "monthly", "semi_monthly", "biweekly", "weekly"]},
            "basis": {"type": "string", "enum": ["gross", "net"]}, "source_document": DOCN})},
        "documents": {"type": "array", "minItems": 1, "items": obj({
            "source_document": DOCN, "type": {"type": "string", "enum": ["application_summary", "identity_document", "pay_stub", "bank_statement",
                                                                        "employer_letter", "beneficial_ownership_table", "cover_note"]},
            "date": {"type": "string", "pattern": DATE}})},
        "consistency": consistency(["identity_document_wins"])}),
}
for s in SCHEMAS.values():
    s["$schema"] = "https://json-schema.org/draft/2020-12/schema"

COMMON = """The user message is a packet of documents. Each document starts with a header line "=== Document k of n: <type>, <date>, <source> ===". The header date is when the document was received, logged or uploaded; it is not a fact about the case unless the task says so.

General rules:
- Return only one JSON object that matches the JSON schema at the end. No other text, no markdown.
- Wrapped values are objects {"value": ..., "source_document": k}. source_document is the number k of the document the value is taken from: the earliest document that states the final value, or, when a later document corrects or overrides it, the document that wins under the rules below. When the value is "UNKNOWN", source_document is null.
- Use the string "UNKNOWN" only when no document in the packet states the fact. Never guess or infer a value that is not written.
- Dates are YYYY-MM-DD whatever format the document uses. Amounts have two decimals, no currency symbol and no thousands separator, for example 1234.50.
- Copy names, references, addresses and quoted text exactly as written in the document.
- consistency lists real conflicts between documents about a value you output: field (the output path, for example "account_last4" or "issues[1].amount" with 0-based list positions), documents (every document number involved, ascending), authoritative_document (the one whose value you output) and rule (from the schema enum). Formatting differences (case, date or number format) are not conflicts. Return an empty list when there are none.
- Do not compute regulatory outcomes, deadlines, thresholds, ages or flags. Those are calculated later by code.
"""

TASKS = {
    "complaint": """Task: read a complaint file sent to a bank or card issuer (US or UK) and extract the complaint record.

Fields:
- complainant_name: the customer who complains (not bank staff), as written in their own message.
- account_last4: last four digits of the card or account the complaint is about.
- product: the product as the customer names it, short (for example "Cashback credit card").
- firm_reference: the complaint or case reference the firm gave (for example in a holding reply, call note or case note).
- desired_outcome: the remedy the customer asks for. If the customer later asks for something different, the latest customer statement wins. One of the schema codes.
- issues: one object per distinct issue the customer raises across the whole file, in the order first raised. issue is one of the schema codes; evidence_quote is one sentence copied character for character from the document where the issue is first raised (source_document); amount is the money the customer ties to that issue (a charge, fee, payment, transfer, refund or debt), or UNKNOWN when the issue has no amount; balances are not issue amounts; amount_source_document is the document the amount is taken from (null when UNKNOWN). Text quoted from an earlier message (lines starting with ">") does not raise an issue again.
- contacts: one entry per document that records a contact between the customer and the firm, in document order: date (the date the contact was made or the letter was written, not the date it was scanned or logged), channel, party (who made the contact) and source_document. Internal case notes are not contacts.

Conflict rules: a customer's explicit correction of a value they gave earlier wins (customer_correction_wins); a changed request for a remedy wins (latest_customer_statement_wins).""",
    "fnol": """Task: read a first notice of loss packet for a property or auto claim (call notes, web or app forms, broker emails, faxes, voicemail transcripts, follow-up emails, photo indexes, repair estimates and police references) and extract the claim record.

Fields:
- policy_number: the number labelled as the policy; lapsed or old policy numbers, claim numbers and quote references are not it.
- claim_number: the claim number the insurer assigned, when given.
- insured_name: the policyholder.
- date_of_loss and time_of_loss: when the loss happened, not when it was reported or when photos were taken. time_of_loss is 24-hour HH:MM.
- loss_location: where the loss happened, copied as written.
- loss_description: the short phrase describing what happened, copied exactly from the first notice.
- police_report_number: the police or incident reference.
- injuries: yes or no as stated, else UNKNOWN.
- estimated_amount: the most recent estimate of the loss in the packet (a repairer's or contractor's total counts).
- contact_phone: the insured's callback number as written, not a handler's, broker's or fax number.
Prior losses mentioned for history are ignored.

Conflict rules: the insured's explicit correction wins (insured_correction_wins); a later estimate replaces an earlier one (latest_estimate_wins); a police or incident reference document wins over a number repeated elsewhere (source_of_record_wins).""",
    "submission": """Task: read a commercial property submission packet (broker covering email, schedule of values, one or more loss runs, prior coverage summary, sometimes a follow-up email or a duplicate attachment) and extract the submission.

Fields:
- insured_name, broker_name (the brokerage firm), effective_date (proposed inception), line_of_business (as written), requested_limit (per-occurrence limit when an aggregate is also given).
- locations: one row per location in the schedule of values, in schedule order. Subtotal and total lines are not locations. location_number, address, construction and occupancy are copied as written; year_built and stories as digits; sprinklered is yes (Y, Yes, Full), no (N, No, None), partial (P, Partial) or UNKNOWN when blank or unknown; building_value, contents_value and business_income_value (BI or BI/EE) in full currency units. source_document is the schedule's document number.
- losses: one row per claim listed in the loss runs, ordered by date of loss. A duplicate attachment or an earlier valuation of the same loss run adds no rows. cause as written; paid and reserved in full currency units; status closed, open or reopened; valuation_date is the valuation date of the loss run the row comes from; source_document is that loss run.
- totals: computed from your rows: location_count, total_building, total_contents, total_business_income, total_insured_value (building plus contents plus business income over all locations), loss_count, total_paid, total_reserved, total_incurred (paid plus reserved). Do not copy a total printed in a document if it disagrees with the rows.

Normalisation: when a document says values are in thousands (for example "USD 000s"), multiply by 1,000 and output full currency units (1,250 in thousands becomes 1250000.00).

Conflict rules: a broker's explicit correction of a schedule value wins (latest_correction_wins); for the same loss run valued on two dates, the later valuation wins (latest_valuation_wins). Use field paths such as "locations[3].building_value" or "losses[2].paid".""",
    "kyc_loan": """Task: read a KYC and loan application packet (application summary, identity document scans with OCR errors, pay stubs or payslips, a bank statement extract, an employer letter, for business borrowers a beneficial ownership table, sometimes a cover note or a duplicate attachment) and extract the facts. Do not judge or flag anything.

Fields:
- business_name: the borrowing entity's legal name, when the borrower is a business.
- loan_amount_requested, loan_purpose (schema code; wedding, relocation and similar personal costs are other), note_date (the expected or actual note date, when stated).
- applicants: the individual applicants or guarantors on the application, in application order (at most 2). full_name is the name as printed on that person's identity document when the packet has one, otherwise as on the application; date_of_birth, address_line1, city, postcode_or_zip and employer come from the application; id_document_type and id_document_number come from that person's identity document (UNKNOWN when the packet has none).
- beneficial_owners: rows of the beneficial ownership table as stated: name, ownership_percent (number only, as written, for example "33.3"), control_person (yes or no as stated, UNKNOWN when blank). Empty list when there is no table.
- income: one row per income figure as stated on each document: the application's stated annual income per applicant, the gross pay for the period on each pay stub (frequency from the stub), and the annual salary in an employer letter. applicant is 1 or 2; payer is the employer as written. Bank statement deposits and year-to-date figures are not income rows. A duplicate attachment adds no rows.
- documents: one entry per document in order: source_document, type, and date as written inside the document (application date, pay date, statement period end date, identity document issue date, letter or certification date, cover note date). Use UNKNOWN when the document itself is undated; never use the header date.

Conflict rules: when the application uses a different form of a person's name (a nickname or initial) from the identity document, the identity document wins (identity_document_wins). A name that only adds or omits a middle name, or changes case or order, is not a conflict.""",
}


def prompt_text(sub):
    return TASKS[sub] + "\n\n" + COMMON + "\nJSON schema:\n" + json.dumps(SCHEMAS[sub], separators=(",", ":"))


# ================================================================= plans and main
def shuffled(xs):
    xs = list(xs)
    R.shuffle(xs)
    return xs


def plans():
    out = []
    # complaint 30
    ni = shuffled([1] * 9 + [2] * 11 + [3] * 7 + [4] * 3)
    nd = shuffled([2] * 5 + [3] * 10 + [4] * 10 + [5] * 5)
    fc = shuffled(["email"] * 9 + ["letter"] * 5 + ["web_form"] * 4 + ["chat"] * 4 + ["ticket_export"] * 4 + ["social_dm"] * 4)
    lc = shuffled(["US"] * 16 + ["UK"] * 14)
    for i in range(30):
        out.append(("complaint", dict(locale=lc[i], n_issues=ni[i], n_docs=max(nd[i], 2), first_channel=fc[i],
                                      correct_amount=i % 5 == 1, correct_last4=i % 11 == 3, change_outcome=i % 9 == 4)))
    # fnol 25
    nd = shuffled([2] * 5 + [3] * 10 + [4] * 10)
    fc = shuffled(["call_note"] * 7 + ["web_form"] * 5 + ["broker_email"] * 5 + ["fax_handwritten"] * 3 + ["app_screenshot"] * 3 + ["voicemail"] * 2)
    lc = shuffled(["US"] * 14 + ["UK"] * 11)
    for i in range(25):
        out.append(("fnol", dict(locale=lc[i], n_docs=nd[i], first_channel=fc[i], correct_time=i % 6 == 2,
                                 correct_phone=i % 8 == 5, typo_police=i % 4 == 0)))
    # submission 25
    nl = shuffled([5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 40])
    nloss = shuffled([0, 0, 1, 2, 3, 4, 4, 5, 6, 6, 7, 8, 9, 10, 11, 12, 13, 15, 17, 19, 21, 24, 26, 28, 30])
    th = shuffled(["sov"] * 4 + ["loss"] * 3 + [None] * 18)
    lay = shuffled(["csv_paste"] * 7 + ["table"] * 18)
    lc = shuffled(["US"] * 17 + ["UK"] * 8)
    # keep every complete case under the 12,000-token ceiling: the largest schedules carry shorter loss histories
    for i in range(25):
        if nl[i] >= 36 and nloss[i] > 10:
            j = next(j for j in range(25) if nl[j] <= 20 and nloss[j] <= 10)
            nloss[i], nloss[j] = nloss[j], nloss[i]
    for i in range(25):
        out.append(("submission", dict(locale=lc[i], n_locations=nl[i], n_losses=nloss[i], loss_years=R.choice([3, 4, 5, 5]),
                                       thousands=th[i], superseded_run=i % 6 == 1, correction=i % 8 == 3, duplicate=i % 9 == 6,
                                       broken=i % 3 == 0, sov_layout=lay[i], n_docs=5)))
    # kyc 20
    ent = shuffled([True] * 8 + [False] * 12)
    lay = shuffled(["form"] * 10 + ["two_column"] * 5 + ["los_export"] * 5)
    lc = shuffled(["US"] * 10 + ["UK"] * 6 + ["EU"] * 4)
    for i in range(20):
        out.append(("kyc_loan", dict(locale=lc[i], entity=ent[i], n_applicants=2 if i % 3 == 0 or (ent[i] and i % 2 == 0) else 1, app_layout=lay[i],
                                     name_variant=i % 4 == 1, stale_stub=i % 5 == 2, duplicate=i % 7 == 3, n_owners=R.randint(1, 4),
                                     biz_statement=ent[i] and i % 4 != 3, long_statement=i % 4 == 0)))
    return out


GEN = {"complaint": complaint_item, "fnol": fnol_item, "submission": sub_item, "kyc_loan": kyc_item}


def unknown_count(t):
    if isinstance(t, dict):
        return sum(unknown_count(v) for v in t.values())
    if isinstance(t, list):
        return sum(unknown_count(v) for v in t)
    return 1 if t == "UNKNOWN" else 0


def difficulty(res):
    t = res["target"]
    if t.get("consistency"):
        return "adversarial"
    if unknown_count(t) >= 3:
        return "missing"
    if {"ocr", "broken_alignment", "values_in_thousands"} & set(res["noise"]):
        return "noisy"
    if {"lapsed_policy_distractor", "prior_loss_distractor", "subtotal_rows", "different_valuation_dates", "quoted_thread", "duplicated_attachment"} & set(res["noise"]):
        return "ambiguous"
    return "clean"


def main():
    for sub in SCHEMAS:
        (ROOT / "data" / "schemas" / "round3" / f"{PACK}.{sub}.schema.json").write_text(json.dumps(SCHEMAS[sub], indent=1) + "\n", encoding="utf-8")
        (ROOT / "data" / "prompts" / "round3" / f"{PACK}.{sub}.system.txt").write_text(prompt_text(sub), encoding="utf-8")
    src, chat, meta = [], [], []
    seen = set()
    for i, (sub, plan) in enumerate(plans()):
        res = GEN[sub](i, plan)
        while res["input"] in seen:
            res = GEN[sub](i, plan)
        seen.add(res["input"])
        iid = f"{PACK}-sealed3-{i:04d}"
        m = {"locale": plan["locale"], "channels": res["channels"], "documents": res["n_docs"], "novel_layout": bool(res["novel"]),
             "noise": res["noise"], "superseded": bool(res["superseded"]), "not_human_gold": True}
        diff = difficulty(res)
        src.append({"id": iid, "subtask": sub, "renderer": res["renderer"], "difficulty": diff, "input": res["input"], "target": res["target"], "meta": m})
        sysmsg = (ROOT / "data" / "prompts" / "round3" / f"{PACK}.{sub}.system.txt").read_text(encoding="utf-8")
        chat.append({"messages": [{"role": "system", "content": sysmsg}, {"role": "user", "content": res["input"]},
                                  {"role": "assistant", "content": json.dumps(res["target"], ensure_ascii=False)}]})
        meta.append({"id": iid, "subtask": sub, "difficulty": diff, "renderer": res["renderer"], "target": res["target"], "meta": m})
    for name, rows in (("src.jsonl", src), ("sealed.jsonl", chat), ("sealed.meta.jsonl", meta)):
        with open(HERE / name, "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", len(src), "items")


if __name__ == "__main__":
    main()
