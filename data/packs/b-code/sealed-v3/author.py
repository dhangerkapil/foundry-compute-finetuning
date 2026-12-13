"""Author script for the b-code sealed-v3 set (task T81).

Deterministic (fixed seed). Composes each packet from hand-written fragments and
computes the gold labels in code from the same facts. Run with the repo venv:
    .venv\\Scripts\\python.exe data\\packs\\b-code\\sealed-v3\\author.py
Token counts are computed by calling .venv-measure (tiktoken, o200k_harmony).
"""
import datetime as dt
import json
import random
import re
import statistics
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PACK = "b-code"
R = random.Random(81_2026)


def tax(name):
    d = json.loads((ROOT / "data" / "taxonomies" / f"{name}.json").read_text(encoding="utf-8"))
    return {l["code"]: l for l in d["labels"]}


CFPB = tax("cfpb_product_issue")
FCA = tax("fca_ps25_19_slice")
LOB = tax("lines_of_business")
PRL = tax("perils")

# ---------------------------------------------------------------- common helpers
FIRST = ["Maria", "James", "Aisha", "Daniel", "Priya", "Kevin", "Lucia", "Marcus", "Hannah", "Tomasz",
         "Grace", "Omar", "Elena", "Victor", "Nadia", "Samuel", "Chloe", "Rafael", "Ingrid", "Devon",
         "Yusuf", "Bethany", "Kwame", "Rosa", "Felix", "Imani", "Callum", "Sinead", "Arjun", "Leah"]
LAST = ["Okafor", "Delgado", "Whitcombe", "Nakamura", "Brennan", "Haddad", "Lindqvist", "Moreau", "Patel",
        "Fairweather", "Kowalski", "Abernethy", "Quintero", "Osei", "Vance", "Ramdin", "Halloran", "Petrov",
        "Achebe", "Thornbury", "Castellano", "Mbeki", "Sorensen", "Duval", "Ferreira", "Ashworth", "Iqbal"]
DOMAINS = ["example.com", "example.org", "example.net"]


def person():
    return f"{R.choice(FIRST)} {R.choice(LAST)}"


def email_of(name, domain=None):
    f, l = name.lower().split(" ", 1)
    style = R.randint(0, 3)
    local = [f"{f}.{l}", f"{f[0]}{l}", f"{f}{R.randint(10, 99)}", f"{l}.{f[0]}"][style]
    return f"{local.replace(' ', '')}@{domain or R.choice(DOMAINS)}"


def phone(uk=False):
    tail = f"555-01{R.randint(0, 99):02d}"
    if uk:
        return R.choice([f"+44 20 {tail}", f"0161 {tail}", tail])
    return R.choice([f"({R.choice(['312', '415', '614', '206', '713', '919'])}) {tail}", f"1-800-{tail}", tail])


def fmt_date(d, uk=False, style=None):
    if style is None:
        style = R.randint(0, 5)
    if uk:
        opts = [d.strftime("%d/%m/%Y"), f"{d.day} {d.strftime('%B %Y')}", f"{d.day} {d.strftime('%b')} {d.year}",
                d.strftime("%Y-%m-%d"), d.strftime("%d.%m.%Y"), f"{d.strftime('%A')} {d.day} {d.strftime('%B')}"]
    else:
        opts = [d.strftime("%m/%d/%Y"), f"{d.strftime('%B')} {d.day}, {d.year}", d.strftime("%Y-%m-%d"),
                f"{d.strftime('%b')} {d.day} {d.year}", f"{d.month}/{d.day}/{d.strftime('%y')}",
                f"{d.strftime('%a')} {d.strftime('%b')} {d.day}, {d.year}"]
    return opts[style % len(opts)]


def money(x, uk=False, cents=None):
    sym = "£" if uk else "$"
    if cents is None:
        cents = (x != int(x))
    return f"{sym}{x:,.2f}" if cents else f"{sym}{int(x):,}"


def rand_amount(lo, hi):
    v = R.uniform(lo, hi)
    return round(v, 2) if R.random() < 0.6 else float(int(v))


OCR_MAP = {"l": "1", "O": "0", "rn": "m", "e": "c", "S": "5", "I": "l", "a": "o", "h": "b"}


def ocr(text, rate=0.03, protect=()):
    """Light OCR noise on prose. Protected substrings are left untouched."""
    out = []
    for line in text.split("\n"):
        if any(p and p in line for p in protect) or line.startswith("==="):
            out.append(line)
            continue
        words = line.split(" ")
        for i, w in enumerate(words):
            if len(w) > 3 and R.random() < rate:
                k = R.choice(list(OCR_MAP))
                if k in w:
                    words[i] = w.replace(k, OCR_MAP[k], 1)
        out.append(" ".join(words))
    return "\n".join(out)


TABLE_RULE = re.compile(r"^-+(?:-\+-+)+$")


def table(headers, rows, broken=False, wrap_col=None, wrap_at=34):
    cols = [str(h) for h in headers]
    srows = [[str(c) for c in r] for r in rows]
    widths = [max(len(cols[i]), *(len(r[i]) for r in srows)) if srows else len(cols[i]) for i in range(len(cols))]
    if wrap_col is not None:
        widths[wrap_col] = min(widths[wrap_col], wrap_at)
    lines = [" | ".join(cols[i].ljust(widths[i]) for i in range(len(cols))).rstrip(),
             "-+-".join("-" * widths[i] for i in range(len(cols)))]
    for r in srows:
        cont = None
        cells = list(r)
        if wrap_col is not None and len(cells[wrap_col]) > widths[wrap_col]:
            cut = cells[wrap_col].rfind(" ", 0, widths[wrap_col])
            cut = cut if cut > 0 else widths[wrap_col]
            cont = cells[wrap_col][cut:].strip()
            cells[wrap_col] = cells[wrap_col][:cut]
        if broken and R.random() < 0.35:
            lines.append(" | ".join(c.strip() for c in cells))
        else:
            lines.append(" | ".join(cells[i].ljust(widths[i]) for i in range(len(cells))).rstrip())
        if cont:
            pad = sum(widths[:wrap_col]) + 3 * wrap_col
            lines.append(" " * pad + cont)
    return "\n".join(lines)


def header(k, n, typ, date_s, source):
    return f"=== Document {k} of {n}: {typ}, {date_s}, {source} ==="


def pick(seq, k=1):
    return R.sample(seq, k) if k > 1 else R.choice(seq)


def sents(pool, k):
    return " ".join(R.sample(pool, min(k, len(pool))))

# ---------------------------------------------------------------- complaints: root causes and scenario banks
ROOT_CAUSES = {
    "charges_and_pricing": "a fee, interest rate, price or exchange rate that works as the firm designed it, but the customer says it is too high, unfair or unexpected",
    "processing_error": "the firm made a mistake when carrying out an instruction or a transaction: wrong amount, duplicate entry, payment applied to the wrong place, an instruction it did not follow",
    "delay": "something the firm had to do took too long: a payment, refund, transfer, claim, switch or application",
    "fraud_or_scam": "an unauthorised transaction, identity theft, account takeover, or a scam that tricked the customer into paying",
    "information_and_disclosure": "misleading, missing or unclear information, advertising, sales or terms (including mis-selling)",
    "data_accuracy": "wrong information held or reported about the customer, such as a credit report entry",
    "privacy_and_data_use": "the customer's data or credit file was used or shared without a valid reason or consent",
    "access_restriction": "the customer could not use or get a product: account blocked, closed or frozen, card declined, application refused",
    "collections_conduct": "how a debt is pursued: contact tactics, threats, repossession, or chasing a debt not owed",
    "affordability_support": "the customer is in financial difficulty and complains about the help (or lack of help) the firm gives",
    "decision_outcome": "the firm's decision on a claim, dispute or investigation, which the customer says is wrong",
    "service_quality": "poor customer service: no reply, cannot get through, rude staff, lost paperwork, conflicting answers",
}

# (code, root cause, short phrase, text). {amt} marks an issue amount; {m} a merchant or third party; {d} a date.
US_BANK = [
    ("CFPB-CC-001", "processing_error", "the duplicate {m} charge", "The {m} purchase posted twice on my statement. I bought one item and I am billed {amt} for each copy of it."),
    ("CFPB-CC-001", "decision_outcome", "the {m} charge you refused to take off", "I disputed the {amt} charge from {m} because the order never arrived, and you closed the dispute in the merchant's favour without reading the tracking proof I uploaded."),
    ("CFPB-CC-005", "charges_and_pricing", "the annual fee", "My annual fee jumped to {amt} this year. Nothing about the card changed and I think it is unfair for what I get."),
    ("CFPB-CC-005", "processing_error", "the late fee", "You charged me a late fee of {amt} even though my payment went in on {d}, two days before the due date. The payment shows as received on time and the fee is still there."),
    ("CFPB-CC-008", "processing_error", "the payment you put on the wrong card", "My payment of {amt} was applied to my old card account, the one I closed last year, so the open card now shows a missed payment."),
    ("CFPB-CC-008", "delay", "the payment that took a week to post", "I paid {amt} online on {d} and it did not post for seven days, so interest kept running the whole time."),
    ("CFPB-CC-010", "access_restriction", "the card being declined", "My card was declined at {m} three times on {d}. I had plenty of available credit and nobody can tell me why."),
    ("CFPB-CC-007", "access_restriction", "you closing my card", "You closed my card account on {d} without any warning. I had held it for eleven years and never missed a payment."),
    ("CFPB-CC-009", "information_and_disclosure", "the 0% balance transfer offer", "Your advert said 0% on balance transfers for 18 months. I moved {amt} across and I was charged interest after six months."),
    ("CFPB-CC-011", "affordability_support", "the hardship plan you refused", "I asked for a hardship plan after I lost my job and was told I do not qualify, with no explanation of what would qualify."),
    ("CFPB-CC-002", "data_accuracy", "the late payment you reported", "The card account is reporting a 30-day late payment for {d} to the credit bureaus. I did not miss that payment."),
    ("CFPB-CR-001", "data_accuracy", "the collection account on my credit report that is not mine", "My credit report shows a collection account for {amt} that does not belong to me. I have never had an account with {m}."),
    ("CFPB-CR-003", "decision_outcome", "the bureau's dispute result", "I disputed the error in writing on {d}. The bureau answered 'verified' within five days and never asked me for a single document."),
    ("CFPB-CR-002", "privacy_and_data_use", "the hard inquiry I never agreed to", "There is a hard inquiry from {m} on my file dated {d}. I never applied for anything with them and never gave permission."),
    ("CFPB-CR-004", "processing_error", "the security freeze that did not work", "I placed a security freeze online on {d} and a lender was still able to pull my file the following week."),
    ("CFPB-CSA-001", "delay", "the hold on my check deposit", "A check deposit of {amt} has been on hold for nine business days. The branch keeps saying 'tomorrow'."),
    ("CFPB-CSA-003", "processing_error", "{m} still debiting my account", "{m} keeps taking {amt} out of my checking account every month even though I told the bank on {d} that I revoked the authorization."),
    ("CFPB-CSA-004", "charges_and_pricing", "the overdraft fees", "I was hit with overdraft fees totalling {amt} in a single day because of the way you order transactions."),
    ("CFPB-CSA-002", "access_restriction", "you closing my savings account", "You closed my savings account and are holding the balance of {amt}. I have waited weeks for the closing check."),
    ("CFPB-CSA-005", "access_restriction", "the refused account application", "I tried to open a checking account on {d} and was refused because of an old screening record that was already corrected."),
    ("CFPB-DC-001", "collections_conduct", "the debt they say I owe", "A collector called {m} says I owe {amt} on a medical bill I paid in full last year. I have the receipt."),
    ("CFPB-DC-005", "collections_conduct", "the calls to my work", "They call my work number three times a day, even after I told them on {d} to stop calling me there."),
    ("CFPB-DC-003", "collections_conduct", "the threat to sue me", "Their letter says they will sue and garnish my wages within ten days unless I pay {amt}."),
    ("CFPB-DC-002", "information_and_disclosure", "the missing debt notice", "I never received any written notice about this debt before {m} started calling me."),
    ("CFPB-MT-002", "fraud_or_scam", "the scam payment", "I was tricked into sending {amt} through the app to someone pretending to be from my power company."),
    ("CFPB-MT-003", "fraud_or_scam", "the transfers I did not make", "Two transfers totalling {amt} left my wallet on {d}. I did not send them and I still have my phone."),
    ("CFPB-MT-005", "delay", "the transfer that arrived late", "I sent {amt} to my mother on {d} and was promised same-day delivery. It took six days to arrive."),
    ("CFPB-MT-016", "charges_and_pricing", "the exchange rate", "The rate applied to my transfer was much worse than the one on the confirmation screen. I lost about {amt} on the conversion."),
    ("CFPB-MT-004", "access_restriction", "my frozen wallet balance", "My wallet has been frozen since {d} with {amt} in it, and I cannot move or withdraw any of it."),
    ("CFPB-MTG-001", "processing_error", "the escrow shortage", "My escrow payment went up because the servicer paid the county tax bill twice. Now they say I owe a shortage of {amt}."),
    ("CFPB-MTG-002", "affordability_support", "the loan modification", "I applied for a loan modification three times since {d} and every time I am told the file is incomplete."),
    ("CFPB-MTG-003", "delay", "the refinance delay", "My refinance has dragged on so long that the rate lock expired, and the new rate will cost me about {amt} more."),
    ("CFPB-PL-001", "information_and_disclosure", "the origination fee nobody mentioned", "An origination fee of {amt} came out of my loan proceeds and nobody mentioned it before I signed."),
    ("CFPB-PL-010", "processing_error", "the withdrawals I cannot stop", "I cancelled the automatic payments on {d} and the lender still pulled {amt} from my bank account."),
    ("CFPB-SL-001", "service_quality", "the servicer's conflicting answers", "Every time I call the student loan servicer I get a different answer about how many qualifying payments I have made."),
    ("CFPB-SL-002", "affordability_support", "the repayment plan", "I asked to move to an income-driven plan on {d} because I cannot afford the payment, and nothing has happened."),
    ("CFPB-VL-001", "processing_error", "the extra payment applied to interest", "I paid an extra {amt} to reduce the principal and it was applied to future interest instead."),
    ("CFPB-VL-002", "collections_conduct", "the repossession", "My car was repossessed on {d} while I was on a deferment the lender had approved in writing."),
    ("CFPB-VL-003", "charges_and_pricing", "the lease-end damage bill", "At lease end they billed me {amt} for excess wear on scratches that were there when I took the car."),
    ("CFPB-PP-004", "charges_and_pricing", "the inactivity fees on my prepaid card", "The prepaid card took {amt} in inactivity fees while I was in hospital."),
    ("CFPB-PP-001", "access_restriction", "the prepaid card that stopped working", "My prepaid card stopped working on {d} with {amt} loaded on it."),
]

UK_BANK = [
    ("FCA-PCA-03", "charges_and_pricing", "the monthly account fee", "You started charging a monthly fee of {amt} on my current account and I do not use any of the extras it pays for."),
    ("FCA-PCA-04", "processing_error", "the standing order you did not cancel", "I asked you to cancel my standing order to my old landlord on {d}. It went out again for {amt}."),
    ("FCA-PCA-05", "delay", "the account switch delay", "My current account switch was meant to finish on {d}. It took three weeks and two direct debits bounced."),
    ("FCA-PCA-01", "access_restriction", "my blocked account", "My current account was blocked on {d} with {amt} in it and I could not pay my rent."),
    ("FCA-PCA-06", "service_quality", "nobody calling me back", "I have been promised a call back four times and nobody has rung me."),
    ("FCA-PCA-07", "fraud_or_scam", "the payments I did not make", "There are payments of {amt} out of my current account that I did not make."),
    ("FCA-OD-02", "charges_and_pricing", "the overdraft interest", "The overdraft interest this month was {amt}, which is far more than I was told to expect."),
    ("FCA-OD-03", "affordability_support", "the help with my overdraft", "I told you on {d} that I was in financial difficulty and asked for help with the overdraft. You just sent another demand."),
    ("FCA-DCC-02", "decision_outcome", "the disputed card payment with {m}", "I disputed a debit card payment of {amt} to {m} for goods that never came, and you rejected it."),
    ("FCA-DCC-03", "fraud_or_scam", "the fraud on my debit card", "Someone used my debit card details for {amt} of online shopping on {d}. The card never left my purse."),
    ("FCA-DCC-04", "access_restriction", "my card being blocked abroad", "My debit card was blocked on {d} while I was abroad even though I had told you about the trip."),
    ("FCA-DCC-06", "processing_error", "the subscription I cancelled", "I cancelled the {m} subscription and you let them take another {amt} from my card."),
    ("FCA-FPS-01", "fraud_or_scam", "the scam payment", "I was tricked into paying {amt} by bank transfer to someone posing as a builder, and you refused to reimburse me."),
    ("FCA-FPS-03", "delay", "the payment held for checks", "A payment of {amt} to my solicitor was held for checks for four days and I nearly lost the house purchase."),
    ("FCA-MOT-01", "delay", "how slow my car claim is", "My motor claim has been open since {d} and nobody has inspected the car."),
    ("FCA-MOT-02", "decision_outcome", "the write-off valuation", "You valued my written-off car at {amt}, which is well below what similar cars sell for."),
    ("FCA-TRV-01", "decision_outcome", "the declined travel claim", "My travel claim for {amt} of cancelled flights was declined because of an exclusion nobody pointed out."),
    ("FCA-PET-01", "delay", "the slow vet bill claim", "My pet insurance claim for {amt} of vet fees has been 'with an assessor' since {d}."),
    ("FCA-BC-01", "decision_outcome", "the turned-down leak claim", "You turned down my home insurance claim for {amt} of water damage, saying it was gradual."),
    ("FCA-PKG-01", "information_and_disclosure", "the packaged account I was sold", "I was sold a packaged account at {amt} a month for travel cover I could never use because of my age."),
    ("FCA-EM-01", "access_restriction", "the app locking me out", "The e-money app has locked me out since {d} and I cannot reach my balance of {amt}."),
    ("FCA-MR-01", "charges_and_pricing", "the remittance exchange rate", "The money transfer service showed one rate and paid my family less; the difference was {amt}."),
    ("FCA-ATM-01", "charges_and_pricing", "the cash machine fee", "I was charged {amt} for taking cash out of a machine that said it was free."),
]


def product_of(code):
    l = CFPB.get(code) or FCA.get(code)
    return l["parent"] if code.startswith("CFPB") else l["product"]


def group_of(code):
    return code.split("-")[1]


US_MERCHANTS = {"retail": ["Brightline Outfitters", "Corvid Home Goods", "Pinecrest Electronics", "Halcyon Furniture",
                           "Tallgrass Auto Parts", "Kestrel Travel"],
                "subs": ["Summit Fitness Club", "Northwind Streaming", "Bayou Utility Services"],
                "lender": ["Meridian Lending", "Fastlane Auto Credit", "Brookhaven Finance"]}
UK_MERCHANTS = {"retail": ["Fenwick & Shaw Interiors", "Harrowgate Tyres", "Marlow Holidays", "Brindle Pet Supplies",
                           "Ashgrove Builders"],
                "subs": ["Cobble Lane Gym", "Thistle Mobile", "Kingfisher Streaming"]}
M_KIND = {"CFPB-CR-001": "lender", "CFPB-CR-002": "lender", "CFPB-CSA-003": "subs", "FCA-DCC-06": "subs"}
# v3.1: one complaint file goes to one firm, so every issue in it comes from one product family that firm offers.
US_FAMILY = {"CC": "card", "CR": "bureau", "CSA": "bank", "DC": "collector", "MT": "transfer", "MTG": "mortgage",
             "PL": "loan", "SL": "student", "VL": "auto", "PP": "prepaid"}
UK_FAMILY = {"PCA": "bank", "OD": "bank", "DCC": "bank", "FPS": "bank", "PKG": "bank", "ATM": "bank",
             "MOT": "insurer", "TRV": "insurer", "PET": "insurer", "BC": "insurer", "EM": "emoney", "MR": "remit"}
US_FIRMS = {"card": ["Northgate Card Services", "Bluepine Bank", "Lakeshore Financial"],
            "bureau": ["Unity Credit Reporting Co.", "Keystone Consumer Reports Inc."],
            "bank": ["Bluepine Bank", "Cedar Ridge Credit Union", "Lakeshore Financial"],
            "collector": ["Ridgeview Recovery LLC", "Stonegate Collections Inc."],
            "transfer": ["Clearwire Money Transfer", "Swiftleaf Pay"],
            "mortgage": ["Atlas Home Lending", "Harbor Point Servicing"],
            "loan": ["Quickfund Personal Loans", "Meridian Lending"],
            "student": ["Evergreen Student Servicing"], "auto": ["Granite State Auto Finance"],
            "prepaid": ["Pocketwise Prepaid Inc."]}
UK_FIRMS = {"bank": ["Harbourside Bank plc", "Pennant Building Society", "Albion Current Accounts"],
            "insurer": ["Wexford & Hale Insurance", "Rowan Mutual Insurance"],
            "emoney": ["Lanyard Payments Ltd", "Pocketleaf E-Money Ltd"], "remit": ["Northbrook Money Ltd"]}


def family_of(code, uk):
    return (UK_FAMILY if uk else US_FAMILY)[group_of(code)]

# v3.1: tone, background and impact text is neutral. It states feelings, context and consequences only.
# It never describes a service failure (hold times, missed call backs, no reply, conflicting answers),
# because that would be a separate issue the gold does not contain (finding F456).
TONE_US = [
    "Honestly I am at the end of my rope with this.", "I have been a loyal customer for years and I expected better.",
    "I work two jobs, so I would really appreciate this being settled quickly.", "I am writing this on my lunch break so forgive the typos.",
    "My wife thinks I should just let it go, but it is the principle.", "If this is not sorted I will take it to the regulator.",
    "I am not trying to be difficult, I just want what is fair.", "Frankly the whole thing has been upsetting.",
    "I am very frustrated and a little embarrassed to be writing this.", "I hope we can put this right without any more fuss.",
    "This has been stressful for my whole family.", "I am trying to stay calm about it, but it is hard.",
]
TONE_UK = [
    "I am honestly fed up with this.", "I have banked with you for over fifteen years.",
    "I am not trying to be awkward, I just want it sorted.", "I will go to the Financial Ombudsman if this is not put right.",
    "It has caused me a great deal of stress.", "I am trying to stay calm, but it is hard.",
    "I hope we can put this right without any more fuss.", "I am frankly upset about the whole thing.",
    "It has been worrying for the whole family.", "I would just like it put right and confirmed in writing.",
]
BACKGROUND_US = [
    "For context, I have had my accounts with you since college and I set most things up on autopay.",
    "I moved apartments in the summer and updated my address online at the time.",
    "I check my statements every month, which is how I spotted this.", "My son helped me look through the online banking.",
    "I am a nurse and work nights, so the best time to reach me is mid-morning.",
    "I keep a spreadsheet of every bill I pay, so I know exactly what went out.",
    "I am on a fixed income since I retired, so every dollar matters.",
    "I have never had to complain to a bank before, so bear with me if this is not the right format.",
]
BACKGROUND_UK = [
    "For background, I opened the account when I started my first job.", "I moved house in the summer and updated my address online.",
    "I check my statements every month, which is how I noticed.", "My daughter helped me go through the online banking.",
    "I am retired and on a fixed pension, so every pound matters.",
    "I keep a spreadsheet of every bill, so I know what went out.",
    "I have never had to complain before, so forgive me if this is not the usual format.",
]
STORY_US = [
    "I had to move money from my savings to cover the gap this left, which we had set aside for the car.",
    "I wrote down the dates and amounts in a notebook, so I can give you the exact details if you need them.",
    "I have kept copies of everything I have sent, with the dates.",
    "My partner and I went through our records together to make sure we had the facts right before writing.",
    "Our budget for the month is thrown off because of this, and we had to put off a family trip.",
    "I set aside a whole evening to go through every statement line by line.",
    "I am happy to provide any documents you need.",
    "I appreciate that mistakes happen, but this one has had a real effect on us.",
    "I am putting everything in one place so it is easier for whoever reviews this.",
    "I have tried to set out the facts as clearly as I can.",
    "It has kept me awake at night, and I do not want to keep worrying about it.",
    "I have printed the relevant statement pages and highlighted the entries I mean.",
]
STORY_UK = [
    "I had to move money from my savings to cover the gap this left.",
    "I have written down the dates and amounts, so I can give you the exact details if you need them.",
    "I have kept copies of everything I have sent, with the dates.",
    "My partner and I went through our paperwork together to make sure we had the facts right.",
    "Our budget for the month has been thrown off, and I had to borrow from my sister to cover the bills.",
    "I spent an evening going through every statement line by line.",
    "I am happy to send any documents you need.",
    "I appreciate that mistakes happen, but this one has had a real effect on me.",
    "I am putting everything in one place so it is easier for whoever reviews it.",
    "I have tried to set out the facts as clearly as I can.",
    "It has kept me awake at night, and I would like it settled.",
    "I have printed the statement pages and highlighted the entries I mean.",
]
REMEDY = ["What I would like: {s} put right, any money taken in error refunded, and a written explanation.",
          "To put this right, please deal with {s} and confirm the outcome to me in writing.",
          "I am asking you to correct {s}, refund anything I have lost because of it, and tell me what you have done.",
          "Please investigate {s} properly and send me your answer by email."]
ISSUE_DETAIL = ["I have checked {s} against my own records twice and I am sure I am right.",
                "I honestly do not understand how {s} happened.",
                "On {s}, I have screenshots and can send them if you tell me where.",
                "This business with {s} has knocked my confidence in the whole account.",
                "I would like a written explanation of {s}, so I have a record of it.",
                "If {s} was a mistake, just say so and put it right.",
                "Sorting out {s} has taken up far too much of my time.",
                "Please look at {s} again carefully before you reply."]
EXPLICIT_MAIN = ["My main complaint is {s}.", "Above everything else, I want {s} sorted out.",
                 "To be clear, the biggest problem for me is {s}.", "If you only fix one thing, fix {s}.",
                 "The thing I most want put right is {s}."]
FOLLOW_REMENTION = ["I also still want {s} looked at.", "And {s} is still not resolved.",
                    "Please do not forget {s} as well.", "Just to remind you, {s} is still outstanding."]
FOLLOW_NEW = ["There is something else I should have raised before.", "There is another problem as well.",
              "I also need to add something I did not mention before.", "On top of all that, there is another issue."]
WITHDRAW = ["Please ignore what I said about {s}; that was sorted on {d} and I am happy with it.",
            "You can take {s} off my list. Someone fixed it on {d}.",
            "Update: {s} is no longer a problem, it was put right on {d}.",
            "Scratch the part about {s}, it was resolved on {d}."]

# ---------------------------------------------------------------- complaints: packet builder
def fill(s, iss, uk):
    return s.format(amt=money(iss["amt"], uk) if iss.get("amt") is not None else "", m=iss["m"], d=iss["d_s"])


def make_issue(entry, uk, base, firm):
    code, cause, short, text = entry
    # v3.2: every issue event is at least 25 days before first contact, so stated durations fit.
    d = base - dt.timedelta(days=R.randint(25, 75))
    pools = UK_MERCHANTS if uk else US_MERCHANTS
    m = firm if group_of(code) == "DC" else R.choice(pools[M_KIND.get(code, "retail")])
    iss = {"code": code, "cause": cause, "m": m, "d": d,
           "d_s": fmt_date(d, uk), "amt": rand_amount(18, 2400) if "{amt}" in text else None}
    iss["short"] = fill(short, iss, uk)
    iss["text"] = fill(text, iss, uk)
    return iss


def cust_email(ctx, body, subject, quoted=None):
    uk = ctx["uk"]
    greet = R.choice(["Hello,", "Hi,", "To whom it may concern,", "Dear Sir or Madam," if uk else "Dear Customer Care,", "Hi there,"])
    sign = R.choice(["Thanks,", "Regards,", "Kind regards," if uk else "Sincerely,", "Thank you,", "-"])
    lines = [f"From: {ctx['name']} <{ctx['email']}>", f"To: {ctx['firm_email']}", f"Subject: {subject}", "", greet, ""]
    lines += [p for p in body] + ["", sign, ctx["name"]]
    if R.random() < 0.5:
        lines.append(f"Tel: {ctx['phone']}")
    if quoted:
        lines += ["", "-----Original Message-----"] + ["> " + q for q in quoted]
    return "\n".join(lines)


def cust_form(ctx, body, _s):
    uk = ctx["uk"]
    fields = [("Full name", ctx["name"]), ("Email", ctx["email"]), ("Phone", ctx["phone"]),
              ("Product", R.choice(["(not selected)", "Other", "See description"])),
              ("Account reference", f"ending {ctx['acct']}"),
              ("Preferred contact", R.choice(["Email", "Phone", "Post" if uk else "Mail"])),
              ("Describe your complaint", " ".join(body)),
              ("What would put this right?", R.choice(["A refund and an apology.", "Fix it and confirm in writing.",
                                                       "Compensation for my time.", "Just sort it out."]))]
    style = R.randint(0, 1)
    if style == 0:
        return "ONLINE COMPLAINT FORM - submission receipt\n" + "\n".join(f"{k}: {v}" for k, v in fields)
    return "Web form export\n" + "\n".join(f"[{k}]\n{v}" for k, v in fields)


def cust_letter(ctx, body, _s):
    uk = ctx["uk"]
    lines = [ctx["name"], ctx["addr"], ctx["town"],
             "", ctx["firm"], "Customer Relations", "", R.choice(["Dear Sir or Madam,", "To the complaints team,", "Dear Customer Relations,"]), ""]
    lines += body + ["", R.choice(["Yours faithfully," if uk else "Sincerely,", "Yours sincerely,", "Respectfully,"]), ctx["name"]]
    return "\n".join(lines)


def split_sents(body):
    out = []
    for p in body:
        out += [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]
    return out


def cust_chat(ctx, body, _s):
    agent = R.choice(FIRST)
    t = dt.datetime(2026, 1, 1, R.randint(8, 19), R.randint(0, 59))
    lines = ["Live chat transcript", f"[{t:%H:%M}] {agent} (agent): Hi, you are chatting with {agent}. How can I help today?"]
    for s in split_sents(body):
        t += dt.timedelta(minutes=R.randint(0, 3), seconds=R.randint(5, 50))
        lines.append(f"[{t:%H:%M}] {ctx['name'].split()[0]}: {s}")
        if R.random() < 0.3:
            lines.append(f"[{t:%H:%M}] {agent} (agent): {R.choice(['I see.', 'Thanks for explaining.', 'Let me note that down.', 'I am sorry to hear that.', 'Okay, one moment.'])}")
    lines.append(f"[{t:%H:%M}] {agent} (agent): I have logged all of this as a complaint for the team to review.")
    return "\n".join(lines)


def cust_sms(ctx, body, _s):
    # v3.3 (F458 item 6): the draws are unchanged (same random stream), but the sampled minutes are sorted and
    # de-duplicated so the thread runs forward through one day instead of jumping back and forth.
    msgs = []
    for s in split_sents(body):
        who, mins = R.choice(['Me', ctx['name'].split()[0]]), R.randint(7, 22) * 60
        mins += R.randint(0, 59)
        msgs.append([who, mins, s, R.random() < 0.25])
    times = sorted(m[1] for m in msgs)
    for k in range(1, len(times)):
        times[k] = max(times[k], times[k - 1] + 1)
    if times and times[-1] > 1439:
        times = [t - (times[-1] - 1439) for t in times]
    lines = ["Secure message thread (mobile app), exported as text"]
    for (who, _, s, bot), mins in zip(msgs, times):
        lines.append(f"> {who} {mins // 60:02d}:{mins % 60:02d}  {s}")
        if bot:
            lines.append(f"< {ctx['firm'].split()[0]} bot  Thanks, a colleague will reply within 2 working days.")
    return "\n".join(lines)


def cust_app(ctx, body, _s):
    lines = ["[Screenshot transcription - customer photo of the app 'Help' screen, typed by the mailroom]",
             f"Status bar: {R.randint(7, 22)}:{R.randint(10, 59)}  4G  {R.randint(10, 99)}%",
             "Header: < Back    Help centre    (?)", "Tile: 'Tell us what went wrong'", "Text box content:"]
    lines += ["  " + s for s in split_sents(body)]
    lines += ["Button: [ Send ]   Link: 'View my messages (2)'", "[end of screenshot]"]
    return "\n".join(lines)


def cust_fax(ctx, body, _s):
    lines = ["FAX COVER SHEET", f"To: {ctx['firm']} Complaints   Fax: {phone(ctx['uk'])}",
             f"From: {ctx['name']}   Pages: {R.randint(2, 4)} incl. cover", "Re: my complaint",
             "-- page 2: handwritten letter, transcribed by scanning team ([?] = unclear word) --"]
    sl = split_sents(body)
    for s in sl:
        if R.random() < 0.15 and "$" not in s and "£" not in s:
            w = s.split(" ")
            j = R.randrange(len(w))
            if len(w[j]) > 4 and not any(ch.isdigit() for ch in w[j]):
                w[j] = w[j] + " [?]"
            s = " ".join(w)
        lines.append(s)
    lines.append("(signed) " + ctx["name"])
    return "\n".join(lines)


def firm_voice(s):
    """Turn a customer's short phrase into the firm's voice for its own notes and letters."""
    s = re.sub(r"\byou (did|put|refused|reported|closing|valued|turned|started|charged|let)\b", r"we \1", s)
    s = s.replace("we closing", "us closing")
    s = re.sub(r"\bI\b", "you", s)
    s = re.sub(r"\bmy\b", "your", s)
    s = re.sub(r"\bme\b", "you", s)
    return s.replace("that is not mine", "that is not yours").replace("you was", "you were")


def firm_call_note(ctx, segs, logged):
    agent = f"{R.choice(FIRST)} {R.choice(LAST)[0]}."
    lines = [R.choice(["CALL NOTE", "Inbound call - case notes", "Telephony wrap-up note"]),
             f"Agent: {agent}  Caller: {ctx['name']} (ID&V passed)  Duration: {R.randint(6, 41)} min"]
    for s in segs:
        lines.append("Cust advises: " + s)
    if logged:
        lines.append("Issues logged on case:")
        lines += [f"  {i + 1}) {s}" for i, s in enumerate(logged)]
        lines.append(R.choice(["Account checks: viewed recent transactions and statements for the period the customer describes.",
                               "Account checks: reviewed account history and previous case notes; details match what cust described.",
                               "Account checks: pulled the last three statements and the contact history for the case file."]))
        lines.append(f"Explained next steps for {R.choice(logged)}. " + R.choice(["Cust understands it goes to the complaints team.",
                                                                                   "Cust asked for everything in writing.",
                                                                                   "Cust will send copies of supporting documents by email."]))
    lines.append(R.choice(["Checked account notes: previous contacts on file, no resolution recorded.",
                           "Reviewed statements on screen with customer. Cust upset, raised voice at times, calmed down.",
                           "Offered to escalate; cust agreed. Explained complaints timescales."]))
    lines.append(R.choice(["Advised complaint registered, ref sent by email.", "Cust frustrated. Apologised for the inconvenience.",
                           "Next action: case to complaints handler. Cust wants written response.",
                           "Explained process; cust declined callback slot, prefers email."]))
    return "\n".join(lines)


def firm_holding(ctx, shorts, raised_s):
    uk = ctx["uk"]
    lines = [f"From: {ctx['firm']} Customer Relations <{ctx['firm_email']}>", f"To: {ctx['email']}",
             f"Subject: Your complaint reference {ctx['ref']}", "",
             f"Dear {R.choice(['Mr', 'Ms', 'Mx'])} {ctx['name'].split()[1]},", "",
             f"Thank you for contacting us on {raised_s}. We are sorry you have had reason to complain."]
    if shorts:
        lines.append("We understand that you are unhappy about:")
        lines += [f"  - {s}" for s in shorts]
    lines.append(R.choice([
        "We are still looking into this and will write to you again once our investigation is complete.",
        "Our investigation is ongoing. We will contact you as soon as we have an answer for you.",
        "A member of our complaints team has been assigned and is reviewing your account records."]))
    lines.append(R.choice(["Your complaint has been passed to a case handler who will look at your account records and any notes from your calls with us.",
                           "We will review your account history, the transactions you mention and the notes of any calls you have had with us.",
                           "We are reviewing the information you sent us, along with our own records for your account."]))
    lines.append(R.choice(["We aim to resolve complaints as quickly as we can. Some complaints need us to gather information from other teams or third parties, which can take longer.",
                           "To help us, please keep any letters, statements or emails that relate to your complaint. We may ask you for copies.",
                           "If your circumstances have changed, or you need extra support when dealing with us, please let us know and we will make adjustments."]))
    if uk:
        lines.append("If you are not happy with our final response, or we have not sent one within eight weeks, you may be able to refer your complaint to the Financial Ombudsman Service.")
    else:
        lines.append("You may also contact us at " + phone() + " during business hours.")
    lines += ["", "Yours sincerely" if uk else "Sincerely,", f"{ctx['handler']}, Complaints Team"]
    return "\n".join(lines)


def firm_ticket(ctx, segs, logged):
    rows = []
    t = dt.datetime(2026, 1, 1, 9, 0)
    rows.append([f"{t:%H:%M}", "system", "-", f"Case {ctx['ref']} opened"])
    for s in segs:
        t += dt.timedelta(minutes=R.randint(3, 50))
        rows.append([f"{t:%H:%M}", R.choice(["phone", "email", "chat"]), R.choice(FIRST), s])
    for s in logged:
        t += dt.timedelta(minutes=R.randint(1, 9))
        rows.append([f"{t:%H:%M}", "case", "triage", f"Issue tagged: {s}"])
    return ("Ticketing system export (CSV converted to fixed width)\n" +
            table(["Time", "Channel", "User", "Entry"], rows, broken=R.random() < 0.4, wrap_col=3, wrap_at=60))


def firm_crm(ctx, segs, logged):
    lines = ["<caseExport system=\"CRM\">", f"  <caseRef>{ctx['ref']}</caseRef>", f"  <customer>{ctx['name']}</customer>",
             f"  <channel>{R.choice(['phone', 'branch', 'social'])}</channel>", "  <notes>"]
    lines += [f"    <note>{s}</note>" for s in segs]
    lines.append("  </notes>")
    if logged:
        lines += ["  <tags>"] + [f"    <tag>{s}</tag>" for s in logged] + ["  </tags>"]
    lines.append("</caseExport>")
    return "\n".join(lines)


CUST_R = {"email": cust_email, "web_form": cust_form, "letter": cust_letter, "chat": cust_chat,
          "sms_thread": cust_sms, "app_screenshot": cust_app, "fax_handwritten": cust_fax}
FIRM_R = {"call_note": firm_call_note, "ticket_export": firm_ticket, "crm_xml": firm_crm}
NOVEL = {"sms_thread", "app_screenshot", "fax_handwritten", "ticket_export", "crm_xml", "spreadsheet_paste",
         "fax_loss_run", "portal_export", "chat_paste"}
TYPE_NAME = {"email": "customer email", "web_form": "web complaint form", "letter": "customer letter", "chat": "chat transcript",
             "sms_thread": "secure message thread", "app_screenshot": "app screenshot transcription",
             "fax_handwritten": "fax with handwritten letter", "call_note": "call note", "ticket_export": "ticket export",
             "crm_xml": "CRM case export", "holding_reply": "firm holding reply"}


def build_complaint(uk, novel, long=None):
    bank = UK_BANK if uk else US_BANK
    # v3.2: about a third of complainants write long files: more issues across more contacts (the realistic long tail).
    if long is None:
        long = R.random() < 0.4
    k = R.choices([2, 3, 4], [25, 40, 35])[0] if long else R.choices([1, 2, 3, 4], [24, 34, 28, 14])[0]
    base = dt.date(2026, R.randint(8, 11), R.randint(1, 28))
    first = R.choice(bank)
    fam = family_of(first[0], uk)
    firm = R.choice((UK_FIRMS if uk else US_FIRMS)[fam])
    family = [e for e in bank if family_of(e[0], uk) == fam]
    chosen = [first]
    while len(chosen) < k:
        left = [e for e in family if e[0] not in {c[0] for c in chosen}]
        if not left:
            break
        same = [e for e in left if group_of(e[0]) == group_of(first[0])]
        chosen.append(R.choice(same if (same and R.random() < 0.7) else left))
    k = len(chosen)
    issues = [make_issue(e, uk, base, firm) for e in chosen]
    dkind = R.choices(["none", "past_mention", "quoted"], [70, 17, 13])[0]
    distractor = None
    cand = [e for e in family if e[0] not in {c[0] for c in chosen}]
    if dkind != "none" and cand:
        distractor = make_issue(R.choice(cand), uk, base, firm)
    elif dkind != "none":
        dkind = "none"
    n = R.choices([4, 5], [25, 75])[0] if long else R.choices([2, 3, 4, 5], [8, 24, 36, 32])[0]
    # document plan
    cust_types = ["email", "web_form", "letter", "chat"]
    novel_cust = ["sms_thread", "app_screenshot", "fax_handwritten"]
    plan = []
    t0 = R.choice(novel_cust) if (novel and R.random() < 0.5) else R.choice(cust_types)
    plan.append(("cust", t0))
    for _ in range(1, n):
        role = R.choices(["cust", "firm", "hold"], [60, 25, 15] if long else [45, 35, 20])[0]
        if role == "cust":
            plan.append(("cust", R.choice(["email", "email", "chat", "web_form", "letter"] + (novel_cust if novel else []))))
        elif role == "firm":
            plan.append(("firm", R.choice(["call_note", "call_note"] + (["ticket_export", "crm_xml"] if novel else []))))
        else:
            plan.append(("hold", "holding_reply"))
    if novel and not any(t in NOVEL for _, t in plan):
        j = R.randrange(1, n)
        plan[j] = ("firm", R.choice(["ticket_export", "crm_xml"]))
    if dkind == "quoted":
        j = R.randrange(1, n)
        plan[j] = ("cust", "email")
    # only the customer's own messages raise issues (call notes and firm replies do not)
    raising = [i for i, (r, _) in enumerate(plan) if r == "cust"]
    # assign issues to raising docs (first issue always in doc 0)
    assign = {0: [0]}
    for j in range(1, k):
        d = 0 if R.random() < 0.55 else R.choice(raising)
        assign.setdefault(d, []).append(j)
    for d in assign:
        R.shuffle(assign[d])
    order = [j for d in sorted(assign) for j in assign[d]]
    # extras
    corr = None
    with_amt = [j for j in range(k) if issues[j]["amt"] is not None]
    if with_amt and R.random() < 0.14:
        cj = R.choice(with_amt)
        later = [i for i in raising if i > min(d for d in assign if cj in assign[d])]
        if later:
            corr = (cj, R.choice(later), round(issues[cj]["amt"] * R.choice([0.4, 0.7, 1.6, 2.5]), 2))
    explicit = None
    if k > 1 and R.random() < 0.42:
        explicit = (R.randrange(k), R.choice([i for i, (r, _) in enumerate(plan) if r == "cust"] or [0]))
    # gold
    eff = {j: (corr[2] if corr and corr[0] == j else issues[j]["amt"]) for j in range(k)}
    primary = explicit[0] if explicit else order[0]
    gold_order = [primary] + [j for j in order if j != primary]
    return dict(uk=uk, firm=firm, long=long, issues=issues, chosen=chosen, distractor=distractor, dkind=dkind, n=n, plan=plan,
                assign=assign, order=order, corr=corr, explicit=explicit, primary=primary, gold_order=gold_order,
                base=base, novel=novel)

SUBJECTS = ["Complaint", "Formal complaint", "Re: my account", "Still waiting!!", "Problem with my account - please read",
             "Fw: complaint", "Follow up on my complaint", "Not happy", "Re: Re: case update", "Urgent - complaint"]
OPENERS = ["I am writing to make a formal complaint.", "I need to raise a complaint about my account.",
           "I want to complain about how my account has been handled.", "Something has gone wrong and I need it fixed.",
           "I would like to log a complaint, please."]


def render_complaint(c):
    uk, issues, plan, n = c["uk"], c["issues"], c["plan"], c["n"]
    firm = c["firm"]
    slug = re.sub(r"[^a-z]", "", firm.lower())[:14]
    name = person()
    ctx = dict(uk=uk, firm=firm, name=name, email=email_of(name), phone=phone(uk),
               firm_email=f"complaints@{slug}.{R.choice(DOMAINS)}", ref=f"{R.choice(['CMP', 'CR', 'CASE'])}-{R.randint(100000, 999999)}",
               acct=R.randint(1000, 9999), handler=person(),
               addr=f"{R.randint(2, 280)} {R.choice(['Maple', 'Station', 'Church', 'Mill', 'Oak', 'High'])} {R.choice(['Street', 'Road', 'Lane', 'Avenue'])}",
               town=R.choice(["Leeds LS6", "Bristol BS3", "Norwich NR2"] if uk else ["Columbus, OH", "Tacoma, WA", "Raleigh, NC"]))
    tone, back = (TONE_UK, BACKGROUND_UK) if uk else (TONE_US, BACKGROUND_US)
    raise_doc = {j: d for d, js in c["assign"].items() for j in js}
    raising = [i for i, (r, _) in enumerate(plan) if r == "cust"]
    exp_doc = None
    if c["explicit"]:
        lo = max(c["explicit"][1], raise_doc[c["explicit"][0]])
        exp_doc = min(i for i in raising if i >= lo)
    dis, dkind = c["distractor"], c["dkind"]
    wd_doc = None
    q_doc = next((i for i, (r, t) in enumerate(plan) if i > 0 and t == "email"), None) if dkind == "quoted" else None
    dates = [c["base"]]
    for _ in range(1, n):
        dates.append(dates[-1] + dt.timedelta(days=R.randint(1, 9)))
    date_style = R.randint(0, 5)
    docs, noise = [], set()
    active = []
    for i, (role, typ) in enumerate(plan):
        new = [issues[j] for j in c["assign"].get(i, [])]
        segs = []
        if role == "cust":
            if i == 0:
                segs.append(R.choice(OPENERS))
                segs.append(R.choice(back))
            elif new:
                segs.append(R.choice(FOLLOW_NEW))
            for iss in new:
                segs.append(iss["text"])
                segs += [x.format(s=iss["short"], S=iss["short"][0].upper() + iss["short"][1:]) for x in R.sample(ISSUE_DETAIL, R.randint(3, 4) if c["long"] else R.randint(1, 3))]
            if i == 0 and dkind == "past_mention":
                segs.append(R.choice(["When you sorted out {s} for me back in {d}, it was handled quickly, so I know you can do better than this.",
                                      "This is not like {s} in {d}, which your team fixed within a day and which I was happy with.",
                                      "I had {s} with you in {d} and that was resolved properly, which is why this is so disappointing."]).format(
                    s=dis["short"], d=(c["base"] - dt.timedelta(days=R.randint(300, 500))).strftime("%B %Y")))
                noise.add("past_resolved_mention")
            if i > 0 and c["long"]:
                # v3.2: long files recount the contact history. Every date is an earlier document's own date.
                seen_kind = {"cust": "I contacted you by {t}", "firm": "I spoke to one of your staff",
                             "hold": "you sent me a holding letter"}
                hist = [seen_kind[plan[j][0]].format(t={"email": "email", "web_form": "your website form", "letter": "letter",
                                                         "chat": "live chat", "sms_thread": "secure message",
                                                         "app_screenshot": "the app", "fax_handwritten": "fax"}.get(plan[j][1], "email"))
                        + f" on {fmt_date(dates[j], uk)}" for j in range(i)]
                segs.append("So far: " + "; ".join(hist) + ". " + R.choice([
                    "I have kept a copy of what I sent each time.",
                    "I am setting this out so whoever picks it up has the full picture.",
                    "I have a note of each of these with the date."]))
            if i > 0:
                for iss in active:
                    if R.random() < 0.35:
                        segs.append(R.choice(FOLLOW_REMENTION).format(s=iss["short"]))
            if i == wd_doc:
                segs.append(R.choice(WITHDRAW).format(s=dis["short"], d=fmt_date(dates[i] - dt.timedelta(days=1), uk)))
                noise.add("withdrawn_issue")
            if c["corr"] and c["corr"][1] == i:
                cj = issues[c["corr"][0]]
                segs.append(f"Correction to what I said before: {cj['short']} was {money(c['corr'][2], uk)}, not {money(cj['amt'], uk)}.")
                noise.add("amount_correction")
            if exp_doc == i:
                segs.append(R.choice(EXPLICIT_MAIN).format(s=issues[c["explicit"][0]]["short"]))
            known = active + new
            if known and (i == 0 or new) and R.random() < 0.6:
                segs.append("Key dates as I have them: " + "; ".join(f"{x['d_s']}, {x['short']}" for x in sorted(known, key=lambda x: x["d"])) + ".")
            story = STORY_UK if uk else STORY_US
            if not any(x["amt"] is not None for x in issues):
                story = [x for x in story if not any(w in x for w in ("money", "budget", "borrow"))]
            segs += R.sample(story, R.randint(6, 9) if c["long"] else R.randint(3, 6))
            if new:
                rem = REMEDY if new[0]["amt"] is not None else REMEDY[1::2]
                segs.append(R.choice(rem).format(s=new[0]["short"]))
            segs += R.sample(tone, R.randint(4, 6) if c["long"] else R.randint(2, 5))
            if i == q_doc:
                segs.append(f"(I have left my old email from last year below. That older problem, {dis['short']}, was sorted out back then, so I am not raising it again.)")
                quoted = [f"On {fmt_date(dates[0] - dt.timedelta(days=R.randint(200, 330)), uk)}, {name} wrote:", dis["text"],
                          R.choice(tone)]
                noise.add("quoted_thread")
                body = [" ".join(segs[:2])] + [" ".join(segs[2:])]
                text = cust_email(ctx, body, R.choice(SUBJECTS), quoted=quoted)
            else:
                cut = R.randint(1, max(1, len(segs) - 1))
                body = [" ".join(segs[:cut]), " ".join(segs[cut:])] if len(segs) > 2 else [" ".join(segs)]
                text = CUST_R[typ](ctx, body, R.choice(SUBJECTS))
            src = name if typ != "web_form" else f"{firm} website"
        elif role == "firm":
            for iss in new:
                segs.append(iss["text"])
            if c["corr"] and c["corr"][1] == i:
                cj = issues[c["corr"][0]]
                segs.append(f"Customer corrects the amount for {cj['short']}: {money(c['corr'][2], uk)}, not {money(cj['amt'], uk)}.")
                noise.add("amount_correction")
            if exp_doc == i:
                segs.append(f"Customer says the main concern is {issues[c['explicit'][0]]['short']}.")
            if not segs:
                segs.append(R.choice(["Customer chasing for an update.", "Customer called to check progress.",
                                      "Customer asked for an expected timescale."]))
            logged = [firm_voice(x["short"]) for x in active + new]
            text = FIRM_R[typ](ctx, segs, logged if R.random() < 0.7 else [])
            src = firm
        else:
            shown = [firm_voice(x["short"]) for x in active]
            if R.random() < 0.3 and len(shown) > 1:
                shown = shown[:-1]
                noise.add("holding_reply_incomplete")
            text = firm_holding(ctx, shown, fmt_date(dates[0], uk))
            src = firm
        active += new
        if typ in ("fax_handwritten", "app_screenshot"):
            text = ocr(text, 0.03, protect=("$", "£", "Correction", "main", "biggest", "most want", "put right", "fix"))
            noise.add("ocr")
        docs.append(header(i + 1, n, TYPE_NAME[typ], fmt_date(dates[i], uk, date_style if R.random() < 0.7 else None), src) + "\n" + text)
    if R.random() < 0.15:
        noise.add("mixed_date_formats")
    codes_order = [issues[j]["code"] for j in c["order"]]
    if uk:
        target = {"code": [issues[c["primary"]]["code"]] + [x for x in codes_order if x != issues[c["primary"]]["code"]]}
    else:
        target = {"code": codes_order}
    types = [t for _, t in plan]
    amts = [i["amt"] for i in issues if i["amt"] is not None]
    multi_doc = len([d for d in c["assign"] if c["assign"][d]]) > 1
    if dkind != "none" or c["corr"]:
        diff = "adversarial"
    elif (c["explicit"] and c["explicit"][0] != c["order"][0]) or multi_doc:
        diff = "ambiguous"
    elif (not amts and len(issues) > 1) or "holding_reply_incomplete" in noise:
        diff = "missing"
    elif "ocr" in noise or any(t in NOVEL for t in types):
        diff = "noisy"
    else:
        diff = "clean"
    meta = {"locale": "UK" if uk else "US", "channels": types, "documents": n,
            "novel_layout": any(t in NOVEL for t in types), "noise": sorted(noise),
            "superseded": dkind == "quoted" or c["corr"] is not None, "not_human_gold": True,
            "primary_rule": ("explicit" if c["explicit"] else "first_raised") if uk else "n/a (US: order first raised)",
            "primary_root_cause": issues[c["primary"]]["cause"],
            "root_causes": [issues[j]["cause"] for j in c["order"]],
            "distractor": dkind, "issue_count": len(issues),
            "evidence": [issues[j]["text"] for j in c["order"]]}
    return "\n\n".join(docs), target, diff, types[0], meta

# ---------------------------------------------------------------- peril: descriptions and profiles
# Loss-run style descriptions. Each one is written so a careful reader can tell the cause.
PDESC = {
    "PRL-WTR-01": ["Burst supply pipe in 2nd fl restroom, water to tenant space below", "Pipe joint failed in ceiling void - water dmg to stock", "Copper line split behind wall, flooded office suite"],
    "PRL-WTR-02": ["Ice machine supply line failed overnight, kitchen floor and basement", "Dishwasher leak under counter, subfloor damage", "Washing machine hose in guest laundry let go"],
    "PRL-WTR-03": ["Roof membrane leak over aisle 4 during heavy rain", "Water through roof at flashing, ceiling tiles and racking", "Leak through flat roof over server closet"],
    "PRL-WTR-04": ["Sewer backup through floor drains in basement", "Municipal drain backed up into lower level", "Floor drain backup after main line blockage"],
    "PRL-WTR-06": ["Slow leak under shower pan over months, rot found at renovation", "Long-term seepage from corroded fitting found behind cabinets"],
    "PRL-WTR-07": ["Sprinkler head knocked by forklift, discharge onto stock", "Fire sprinkler line leaked at coupling, water to inventory"],
    "PRL-FIR-01": ["Grease fire on fry line spread to hood and ductwork", "Kitchen fire started at range, smoke throughout dining room", "Cooking fire in prep kitchen, hood suppression activated"],
    "PRL-FIR-02": ["Fire started in electrical panel in back office", "Faulty wiring in ceiling caused fire in unit 3", "Overheated extension lead ignited, fire in storeroom"],
    "PRL-FIR-04": ["Fire set deliberately at rear loading door, under police investigation", "Suspicious fire in dumpster enclosure spread to building, arson suspected"],
    "PRL-FIR-05": ["Chimney fire in lobby fireplace flue", "Fire from space heater placed too close to boxes"],
    "PRL-FIR-07": ["Explosion of dust collector in milling area", "Gas build-up ignited in boiler room, blast damage"],
    "PRL-WTH-01": ["Straight-line wind tore off roof panels", "High winds blew down sign and damaged facade", "Wind damage to rooftop HVAC units and siding"],
    "PRL-WTH-02": ["Named storm wind damage to roof and windows", "Hurricane winds stripped roofing at both buildings"],
    "PRL-WTH-03": ["Tornado touched down, damage to warehouse and yard", "Tornado damage to east wall and parked trailers"],
    "PRL-WTH-04": ["Hail damage to metal roof and skylights", "Hailstorm dented roof deck and broke skylights", "Hail to rooftop units and gutters"],
    "PRL-WTH-05": ["Lightning strike to roof, damage to parapet", "Direct lightning strike on rooftop antenna mast"],
    "PRL-WTH-06": ["Snow load collapsed canopy over loading dock", "Weight of ice and snow caved in carport roof"],
    "PRL-WTH-08": ["Pipes froze in unheated stairwell during cold snap and split", "Frozen sprinkler branch line in vacant unit burst on thaw"],
    "PRL-CRM-01": ["Break-in through rear door, safe and laptops taken", "Burglars forced roller shutter overnight, stock stolen", "Forced entry via skylight, cash register emptied"],
    "PRL-CRM-02": ["Tools missing from unlocked site container, no sign of entry", "Stock found missing at audit, no forced entry", "Copper wire stolen from open yard"],
    "PRL-CRM-03": ["Armed holdup at front counter, cash taken", "Staff member threatened and cash bag taken at night deposit"],
    "PRL-CRM-04": ["Bookkeeper diverted funds over 14 months", "Warehouse employee stole and resold stock"],
    "PRL-CRM-05": ["Fake supplier email changed bank details, payment sent to fraudster", "CEO impersonation call, staff wired funds"],
    "PRL-CRM-06": ["Vandals smashed windows and sprayed graffiti", "Malicious damage to front glazing over weekend"],
    "PRL-CYB-01": ["Ransomware encrypted file server, business down 4 days", "Ransomware attack on booking system, restore from backup"],
    "PRL-CYB-02": ["Customer records exposed after database misconfiguration, notification costs", "Theft of client data by intruder, notifications sent"],
    "PRL-CYB-03": ["Partner mailbox compromised, phishing sent to clients", "Email account takeover, attacker sent invoices from staff mailbox"],
    "PRL-EQB-01": ["Compressor seized on main chiller", "Gearbox failure on production line conveyor", "Bearing failure in CNC spindle"],
    "PRL-EQB-02": ["Short circuit in switchgear, no fire", "Electrical breakdown of main transformer"],
    "PRL-EQB-04": ["Power surge from utility damaged control boards", "Utility voltage spike fried servers and PLCs"],
    "PRL-EQB-05": ["Walk-in cooler compressor failed, food spoiled", "Freezer breakdown overnight, frozen stock lost"],
    "PRL-LIA-01": ["Customer slipped on wet floor near entrance", "Visitor tripped on raised mat in lobby, broken wrist", "Guest fell on icy walkway"],
    "PRL-LIA-02": ["Claimant injured by defective product sold", "Allergic reaction alleged from mislabelled product"],
    "PRL-LIA-03": ["Client alleges error in design drawings", "Missed filing deadline, client alleges loss", "Alleged negligent advice on project scope"],
    "PRL-LIA-04": ["Crew damaged neighbour's fence and driveway during job", "Water line struck while excavating at customer site", "Workers cracked client's countertop during install"],
    "PRL-LIA-05": ["Guest bitten by resident dog on premises", "Claimant bitten by guard dog in yard"],
    "PRL-VEH-01": ["Insured vehicle rear-ended third party at light", "Box truck struck rear of car in traffic", "Rear-end collision in stop-and-go traffic"],
    "PRL-VEH-02": ["Intersection collision, other party ran red", "T-bone at intersection, liability disputed", "Side impact turning left across traffic"],
    "PRL-VEH-03": ["Van left road on wet curve, hit guardrail", "Driver lost control on ice, single vehicle"],
    "PRL-VEH-04": ["Parked van hit by unknown vehicle overnight", "Truck damaged while parked at customer dock"],
    "PRL-VEH-05": ["Deer strike on rural route", "Struck deer at dusk, front end damage"],
    "PRL-VEH-06": ["Windshield cracked by road debris", "Glass breakage - windshield replaced"],
    "PRL-VEH-08": ["Pickup stolen from yard", "Company car stolen from driver's home driveway"],
    "PRL-VEH-09": ["Tools stolen from locked van", "Break-in to truck cab, laptop and tools taken"],
    "PRL-WKC-01": ["Employee fell from ladder, fractured ankle", "Laceration to hand on slicer", "Back injury lifting pallet, sudden onset"],
    "PRL-WKC-02": ["Carpal tunnel claim, repetitive work over years", "Hearing loss claim from long-term noise exposure", "Gradual shoulder strain from repetitive lifting"],
    "PRL-MAR-01": ["Container seawater ingress, cargo wet", "Rain wetted cargo during transhipment"],
    "PRL-MAR-02": ["Shortage on delivery, 12 cartons missing", "Container emptied in transit, seal swapped"],
    "PRL-MAR-03": ["Reefer setpoint failure, produce spoiled in transit", "Temperature excursion in reefer, pharma rejected"],
    "PRL-MAR-05": ["Vessel grounding, cargo damaged", "Collision in port, containers lost overboard"],
    "PRL-MAR-06": ["Truck carrying goods overturned on interstate", "Rail car derailment, cargo crushed"],
    "PRL-OTH-01": ["Delivery truck backed into storefront", "Car drove into building front"],
    "PRL-OTH-02": ["Tree limb fell on roof in calm weather", "Crane load dropped onto roof"],
    "PRL-OTH-04": ["Employee knocked over display, accidental damage", "Forklift hit racking, racking damaged"],
    "PRL-FLD-01": ["River overtopped banks, ground floor flooded", "River flood after upstream dam release"],
    "PRL-FLD-03": ["Surface water from flash storm entered lower level", "Heavy rain overwhelmed street drains, water in at door"],
    "PRL-ERT-01": ["Earthquake cracked foundation and walls", "Earthquake damage to racking and stock"],
    "PRL-BIT-01": ["Civil authority closed street after fire next door, lost income", "Police cordon blocked access for 6 days"],
    "PRL-BIT-03": ["Off-site utility outage, power down 3 days", "Grid failure off premises, operations stopped"],
}

# profile: name, business, perils with (weight, low, high incurred)
PROFILES = [
    ("restaurant group", "restaurants", {"PRL-FIR-01": (3, 40000, 420000), "PRL-WTR-02": (3, 4000, 60000), "PRL-WTR-04": (2, 5000, 70000),
                                         "PRL-CRM-01": (2, 3000, 30000), "PRL-LIA-01": (4, 2000, 85000), "PRL-WKC-01": (5, 1000, 45000),
                                         "PRL-EQB-05": (2, 2000, 25000), "PRL-VEH-04": (1, 1500, 9000), "PRL-BIT-03": (1, 6000, 40000)}),
    ("distribution warehouse", "warehousing", {"PRL-WTH-04": (2, 30000, 600000), "PRL-WTH-01": (2, 10000, 180000), "PRL-CRM-02": (2, 3000, 60000),
                                               "PRL-VEH-01": (3, 4000, 90000), "PRL-VEH-02": (2, 6000, 140000), "PRL-WKC-01": (5, 1000, 60000),
                                               "PRL-WKC-02": (2, 8000, 70000), "PRL-OTH-04": (2, 2000, 30000), "PRL-WTR-07": (1, 15000, 120000)}),
    ("office landlord", "commercial real estate", {"PRL-WTR-01": (4, 5000, 160000), "PRL-WTR-03": (3, 3000, 80000), "PRL-WTH-08": (2, 6000, 95000),
                                                   "PRL-LIA-01": (4, 2000, 120000), "PRL-CRM-06": (2, 1000, 15000), "PRL-FIR-02": (1, 30000, 400000),
                                                   "PRL-WTH-06": (1, 20000, 150000), "PRL-WTR-06": (1, 4000, 30000), "PRL-OTH-01": (1, 8000, 60000)}),
    ("manufacturer", "light manufacturing", {"PRL-EQB-01": (3, 10000, 250000), "PRL-EQB-02": (2, 8000, 120000), "PRL-FIR-07": (1, 80000, 900000),
                                             "PRL-WKC-01": (5, 1000, 90000), "PRL-WKC-02": (3, 6000, 80000), "PRL-LIA-02": (2, 10000, 300000),
                                             "PRL-EQB-04": (2, 5000, 60000), "PRL-CYB-01": (1, 20000, 350000), "PRL-WTH-05": (1, 5000, 50000)}),
    ("contractor", "general contracting", {"PRL-LIA-04": (4, 3000, 140000), "PRL-VEH-02": (2, 5000, 90000), "PRL-VEH-03": (2, 4000, 60000),
                                           "PRL-WKC-01": (5, 1000, 120000), "PRL-CRM-02": (2, 2000, 25000), "PRL-VEH-09": (2, 1500, 12000),
                                           "PRL-VEH-06": (2, 300, 1800), "PRL-VEH-05": (1, 2000, 9000)}),
    ("regional trucking firm", "trucking", {"PRL-VEH-01": (4, 5000, 160000), "PRL-VEH-02": (3, 8000, 250000), "PRL-VEH-03": (2, 6000, 120000),
                                            "PRL-VEH-05": (2, 2000, 12000), "PRL-MAR-02": (2, 3000, 70000), "PRL-MAR-03": (2, 8000, 90000),
                                            "PRL-MAR-06": (1, 20000, 200000), "PRL-VEH-08": (1, 15000, 80000), "PRL-WKC-01": (3, 2000, 70000)}),
    ("professional services firm", "accounting and consulting", {"PRL-LIA-03": (3, 20000, 450000), "PRL-CYB-03": (2, 8000, 90000), "PRL-CRM-05": (2, 15000, 240000),
                                                                 "PRL-CYB-02": (1, 30000, 300000), "PRL-WTR-02": (1, 3000, 25000), "PRL-LIA-01": (1, 2000, 30000)}),
    ("hotel operator", "hospitality", {"PRL-WTR-01": (3, 5000, 150000), "PRL-WTR-02": (2, 3000, 40000), "PRL-LIA-01": (4, 2000, 140000),
                                       "PRL-FIR-01": (1, 20000, 300000), "PRL-CRM-02": (2, 1000, 15000), "PRL-WTH-02": (1, 50000, 700000),
                                       "PRL-FLD-03": (1, 10000, 120000), "PRL-LIA-05": (1, 3000, 40000), "PRL-WKC-01": (3, 1000, 50000)}),
    ("food importer", "import and distribution", {"PRL-MAR-01": (3, 5000, 120000), "PRL-MAR-02": (2, 4000, 60000), "PRL-MAR-03": (3, 8000, 150000),
                                                  "PRL-MAR-05": (1, 40000, 400000), "PRL-MAR-06": (2, 10000, 90000), "PRL-EQB-05": (2, 5000, 60000),
                                                  "PRL-WKC-01": (2, 1000, 40000)}),
    ("retail chain", "retail", {"PRL-CRM-01": (3, 4000, 70000), "PRL-CRM-03": (1, 1000, 20000), "PRL-CRM-04": (1, 20000, 180000),
                                "PRL-LIA-01": (4, 1500, 90000), "PRL-OTH-01": (1, 10000, 80000), "PRL-FLD-01": (1, 60000, 500000),
                                "PRL-ERT-01": (1, 40000, 350000), "PRL-BIT-01": (1, 8000, 60000), "PRL-OTH-02": (1, 5000, 50000), "PRL-FIR-04": (1, 30000, 250000),
                                "PRL-FIR-05": (1, 5000, 40000), "PRL-WTH-03": (1, 50000, 400000)}),
]
LINE_OF = {"WTR": "PROP", "FIR": "PROP", "WTH": "PROP", "CRM": "CRIME", "CYB": "CYBER", "EQB": "PROP", "LIA": "GL",
           "VEH": "AUTO", "WKC": "WC", "MAR": "CARGO", "OTH": "PROP", "FLD": "PROP", "ERT": "PROP", "BIT": "PROP"}
CARRIERS = ["Granitefold Mutual", "Harborline Casualty", "Pinewhistle Indemnity", "Westmarsh Specialty", "Summitvale Assurance Co.",
            "Brackwater Insurance", "Lone Fir Casualty"]
CITIES = [("Columbus", "OH"), ("Tacoma", "WA"), ("Raleigh", "NC"), ("Boise", "ID"), ("Fresno", "CA"), ("Tulsa", "OK"),
          ("Savannah", "GA"), ("Omaha", "NE"), ("Albany", "NY"), ("Mesa", "AZ")]
STREETS = ["Industrial Pkwy", "Commerce Dr", "Main St", "Harbor Blvd", "Mill Rd", "Riverside Ave", "Depot St", "Airport Rd"]

def claim_fmt(carrier_idx, year, seq, line):
    style = carrier_idx % 5
    yy = year % 100
    return [f"{line[:2]}-{yy}-{seq:05d}", f"C{yy}{seq:06d}", f"{line}/{yy}/{seq:04d}", f"{yy}-{line}-{seq:04d}", f"CLM {yy}{seq:05d}"][style]


VAGUE = {"WTR": "Water damage - see large loss report", "FIR": "Fire loss - see narrative", "WTH": "Storm damage - see adjuster summary",
         "CRM": "Theft - details in large loss memo", "VEH": "Auto accident - see narrative", "LIA": "BI claim - see large loss report",
         "WKC": "Injury - see large loss report", "MAR": "Cargo claim - see survey summary", "EQB": "Equipment loss - see narrative"}
NARR = {
    "PRL-WTR-01": "the cause was a burst domestic water supply pipe in the ceiling void",
    "PRL-WTR-02": "the water came from a failed supply hose on the ice machine",
    "PRL-WTR-03": "rain came in through a failed roof membrane",
    "PRL-WTR-04": "the municipal sewer backed up through the floor drains",
    "PRL-WTH-08": "pipes in an unheated stairwell froze during the cold snap and split",
    "PRL-FIR-01": "the fire started on the fry line and spread into the hood",
    "PRL-FIR-02": "the fire started from faulty wiring in a distribution panel",
    "PRL-FIR-04": "the fire marshal found accelerant at two points of origin and treats it as deliberate",
    "PRL-WTH-04": "the roof and skylights were damaged by hail during the storm",
    "PRL-WTH-01": "straight-line winds lifted the roof panels; there was no hail",
    "PRL-WTH-02": "the damage happened during the named storm, from wind",
    "PRL-CRM-01": "thieves forced the rear door and took the safe",
    "PRL-CRM-04": "an employee had been diverting funds for over a year",
    "PRL-VEH-01": "our driver ran into the back of a stopped car",
    "PRL-VEH-02": "the other driver ran a red light and hit our truck on the side",
    "PRL-LIA-01": "a customer slipped on a wet floor near the entrance",
    "PRL-LIA-03": "the client alleges an error in our design drawings",
    "PRL-WKC-01": "an employee fell from a ladder and broke an ankle",
    "PRL-WKC-02": "the claim is for hearing loss after years of noise exposure",
    "PRL-MAR-03": "the reefer unit failed to hold its set temperature and the cargo spoiled",
    "PRL-MAR-01": "seawater got into the container through a damaged door seal",
    "PRL-EQB-01": "the chiller compressor seized; there was no fire or power surge",
    "PRL-EQB-04": "a voltage spike from the utility damaged the control boards",
}


LARGE = {"next": None}


def build_peril(novel, diff="clean", locale="US"):
    prof_name, business, pmap = R.choice(PROFILES)
    perils = list(pmap)
    # v3.2: about a fifth of accounts are large: long loss histories with two carriers and a big schedule.
    large = LARGE["next"] if LARGE["next"] is not None else R.random() < 0.22
    m = R.randint(26, 40) if large else R.choices([R.randint(3, 6), R.randint(7, 12), R.randint(13, 22), R.randint(23, 40)], [16, 36, 30, 18])[0]
    if diff == "missing" and not large and R.random() < 0.4:
        m = 0
    single = R.random() < 0.12
    if single:
        perils = [R.choice(perils)]
    weights = [pmap[p][0] for p in perils]
    insured = f"{R.choice(['Blue Heron', 'Cascade', 'Ironwood', 'Redstone', 'Silverlake', 'Twin Oaks', 'Northfield', 'Copperline', 'Bellwether'])} {R.choice(['Holdings', 'Group', 'Partners', 'Enterprises', 'Co.', 'LLC'])}"
    two = m >= 7 and (large or R.random() < 0.45)
    carriers = R.sample(CARRIERS, 2 if two else 1)
    # v3.2: one shared timeline. Receipt, valuation and the experience window come first; every loss sits inside it.
    cx = sub_ctx({"locale": locale})
    yrs = 5 if R.random() < 0.6 else 3
    val = cx["recv"] - dt.timedelta(days=R.randint(3, 25))
    win_start = dt.date(cx["eff"].year - yrs, cx["eff"].month, 1)
    span = (val - dt.timedelta(days=10) - win_start).days
    rows = []
    used = set()
    for i in range(m):
        p = R.choices(perils, weights)[0]
        lo, hi = pmap[p][1], pmap[p][2]
        inc = round(R.uniform(lo, hi) * (R.random() ** 1.3) + lo * 0.3, -2)
        while inc in used:
            inc += 100
        used.add(inc)
        d = win_start + dt.timedelta(days=R.randint(0, span))
        age = (val - d).days
        if age < 90:
            status = "Open"
        elif age < 400:
            status = R.choice(["Open", "Closed", "Closed"]) if inc > 5000 else "Closed"
        else:
            status = R.choice(["Closed", "Closed", "Closed", "Reopened"]) if inc > 5000 else "Closed"
        paid = inc if status == "Closed" else round(inc * R.uniform(0.1, 0.8), -2)
        line = LINE_OF[p.split("-")[1]]
        cidx = 0 if not two else (0 if line in ("PROP", "CRIME", "CYBER") else 1)
        rows.append(dict(peril=p, inc=inc, paid=paid, res=round(inc - paid, -2) if inc - paid > 0 else 0.0, status=status,
                         date=d, line=line, carrier=cidx, desc=R.choice(PDESC[p])))
    if two and len({r["carrier"] for r in rows}) < 2:
        rows[-1]["carrier"] = 1 - rows[-1]["carrier"]
    for r in rows:
        r["paid"] = r["inc"] - r["res"]
    seqs = {}
    for r in sorted(rows, key=lambda x: x["date"]):
        s = seqs.setdefault(r["carrier"], R.randint(120, 4000))
        seqs[r["carrier"]] += R.randint(3, 400)
        r["claim"] = claim_fmt(CARRIERS.index(carriers[r["carrier"]]), r["date"].year, s, r["line"])
    # vague rows explained by a large-loss narrative document
    vague_rows = []
    if diff == "ambiguous":
        cands = [r for r in rows if r["peril"] in NARR and r["peril"].split("-")[1] in VAGUE]
        if cands:
            for r in R.sample(cands, min(len(cands), R.randint(1, 2))):
                r["desc"] = VAGUE[r["peril"].split("-")[1]]
                vague_rows.append(r)
    superseded = diff == "adversarial" and R.random() < 0.6
    dup = diff == "adversarial" and not superseded
    thousands = two and diff in ("noisy", "adversarial") and R.random() < 0.7
    has_sov = large or R.random() < 0.75
    has_prior = R.random() < 0.45
    # document plan
    plan = [("email", None)]
    if has_sov:
        plan.append(("sov", None))
    if superseded:
        plan.append(("loss_run_old", 0))
    plan.append(("loss_run", 0))
    if two:
        plan.append(("loss_run", 1))
    if dup:
        plan.append(("loss_run_dup", 0))
    if vague_rows:
        plan.append(("narrative", None))
    elif has_prior and len(plan) < 5:
        plan.append(("prior", None))
    while len(plan) > 5:
        drop = next((i for i, (t, _) in enumerate(plan) if t == "prior"), None)
        if drop is None:
            drop = next(i for i, (t, _) in enumerate(plan) if t == "sov")
        plan.pop(drop)
    while len(plan) < 3:
        plan.insert(1, ("sov", None) if not any(t == "sov" for t, _ in plan) else ("prior", None))
    return dict(prof=prof_name, business=business, insured=insured, rows=rows, carriers=carriers, two=two,
                superseded=superseded, dup=dup, thousands=thousands, plan=plan, vague=vague_rows, novel=novel, single=single,
                locale=locale, cur={"US": "USD", "UK": "GBP", "EU": "EUR"}[locale], diff=diff,
                cx=cx, yrs=yrs, val=val, win_start=win_start, large=large)


def amt_cell(v, thousands):
    return f"{v / 1000:,.1f}" if thousands else f"{v:,.0f}"


def loss_run_doc(pk, cidx, val_date, rows, layout, old=False):
    thousands = pk["thousands"] and cidx == 1
    carrier = pk["carriers"][cidx]
    unit = f"{pk['cur']} 000s" if thousands else pk["cur"]
    uk = pk["locale"] != "US"
    if layout == "fax_loss_run":
        head = [f"FAX  from {carrier} Claims  to broker  p.1/2", f"LOSS HISTORY - {pk['insured']}", f"Valued as of {fmt_date(val_date, uk, style=R.randint(0, 3))}  (amounts in {unit})"]
    elif layout == "portal_export":
        head = [f"{carrier} agent portal > Reports > Loss run > Export (.txt)", f"Account: {pk['insured']}", f"Valuation date: {val_date.isoformat()}  Currency: {unit}"]
    elif layout == "spreadsheet_paste":
        head = [f"[pasted from spreadsheet 'loss_run_{carrier.split()[0].lower()}.xlsx', sheet 'Claims']", f"Insured: {pk['insured']}  |  val. {fmt_date(val_date, uk, style=4)}  |  {unit}"]
    else:
        head = [f"{carrier} - Loss Run Report", f"Named insured: {pk['insured']}", f"Valuation date: {fmt_date(val_date, uk, style=R.randint(0, 3))}", f"All amounts in {unit}"]
    lines = list(head)
    srt = sorted(rows, key=lambda r: r["date"])
    trows = []
    yr = None
    sub = [0, 0, 0]
    with_sub = R.random() < 0.4
    for r in srt:
        if with_sub and yr is not None and r["date"].year != yr:
            trows.append([f"Subtotal {yr}", "", "", "", amt_cell(sub[0], thousands), amt_cell(sub[1], thousands), amt_cell(sub[2], thousands), ""])
            sub = [0, 0, 0]
        yr = r["date"].year
        paid, res = (r["paid"], r["res"])
        if old:
            res = round(res * R.uniform(0.6, 1.4), -2) if res else res
            paid = round(paid * R.uniform(0.5, 1.0), -2)
        inc = paid + res
        sub = [sub[0] + paid, sub[1] + res, sub[2] + inc]
        st = r["status"] if not old else ("Open" if r["status"] == "Reopened" or (val_date - r["date"]).days < 120 else r["status"])
        trows.append([r["claim"], fmt_date(r["date"], uk, style=0 if layout != "spreadsheet_paste" else 3), r["line"], r["desc"],
                      amt_cell(paid, thousands), amt_cell(res, thousands), amt_cell(inc, thousands), st])
    if with_sub and yr is not None:
        trows.append([f"Subtotal {yr}", "", "", "", amt_cell(sub[0], thousands), amt_cell(sub[1], thousands), amt_cell(sub[2], thousands), ""])
    hdr = ["Claim No", "Loss Date", "Line", "Description", "Paid", "Reserve", "Incurred", "Status"]
    if layout == "spreadsheet_paste":
        hdr = ["CLAIM_NO", "DOL", "LOB", "CAUSE_DESC", "PAID", "OS_RES", "TOT_INC", "STAT"]
    lines.append(table(hdr, trows, broken=layout in ("fax_loss_run", "spreadsheet_paste") or R.random() < 0.2,
                       wrap_col=3 if (R.random() < 0.5 and layout != "fax_loss_run") else None, wrap_at=R.randint(28, 40)))
    lines.append(R.choice(["Totals reflect claims reported to date. Subject to change.", "Report generated automatically. Expense included in paid.",
                           "Loss information is provided for underwriting purposes only.", "* Incurred = paid plus outstanding reserve."]))
    text = "\n".join(lines)
    if layout == "fax_loss_run":
        text = ocr(text, 0.04, protect=tuple(r["claim"] for r in rows) + ("Valued",))
    return text


# ---------------------------------------------------------------- submissions: shared documents (peril and LOB)
BROKERS_US = ["Fairlight Risk Partners", "Copperfield Brokerage", "Tidewater Insurance Services", "Marlstone Risk Advisors",
              "Kettlebrook Insurance Group"]
BROKERS_UK = ["Ashby & Crane Brokers Ltd", "Wrenfield Risk Solutions Ltd", "Hollin Marsh Insurance Brokers"]
BROKERS_EU = ["Van Rooden Assurantiemakelaars B.V.", "Kessler & Brandt Versicherungsmakler GmbH", "Delorme Courtage SARL"]
UNDERWRITERS = ["Northwall Underwriting", "Ferncastle Specialty", "Orchard Gate Insurance Co.", "Bluemarsh Commercial"]
CITIES_UK = [("Leeds", "LS11"), ("Bristol", "BS2"), ("Derby", "DE24"), ("Norwich", "NR6"), ("Cardiff", "CF10"), ("Hull", "HU7")]
CITIES_EU = [("Rotterdam", "NL"), ("Hamburg", "DE"), ("Lyon", "FR"), ("Antwerp", "BE"), ("Bilbao", "ES"), ("Gdansk", "PL")]
OCCUP = {"restaurants": ["Restaurant", "Restaurant - bar", "Central kitchen", "Office (admin)"],
         "warehousing": ["Warehouse", "Distribution center", "Cold storage", "Office"],
         "commercial real estate": ["Office building", "Mixed use - retail/office", "Parking structure", "Office building"],
         "light manufacturing": ["Manufacturing", "Machine shop", "Warehouse", "Office"],
         "general contracting": ["Contractor yard", "Office", "Equipment storage"],
         "trucking": ["Truck terminal", "Maintenance garage", "Office", "Yard"],
         "accounting and consulting": ["Office", "Office suite", "Records storage"],
         "hospitality": ["Hotel", "Hotel - limited service", "Conference center"],
         "import and distribution": ["Warehouse", "Cold storage", "Office", "Bonded warehouse"],
         "retail": ["Retail store", "Retail - strip center unit", "Warehouse", "Office"]}
CONSTR = ["Frame", "Joisted masonry", "Non-combustible", "Masonry non-combustible", "Modified fire resistive", "Fire resistive"]
DISTRACT = [("PRL-FLD-01", "The sites are outside the mapped flood zone and none has ever flooded."),
            ("PRL-ERT-01", "The client asks whether earthquake cover can be added, although it has never had an earthquake loss."),
            ("PRL-CYB-01", "They also asked about ransomware protection after a competitor was hit last spring."),
            ("PRL-FIR-03", "Wildfire defensible space was cleared around the yard this year as a precaution."),
            ("PRL-WTH-03", "Storm shelters were added in 2024; no tornado has ever touched the property."),
            ("PRL-CRM-01", "A new alarm and CCTV system went in after break-ins at neighbouring units (none at the insured's premises)."),
            ("PRL-WTR-04", "Backflow valves were fitted last year as a precaution; there has never been a sewer backup."),
            ("PRL-FIR-01", "The kitchen hood suppression system was serviced in March; inspection report available on request.")]
LOSS_LAYOUTS = ["fax_loss_run", "portal_export", "spreadsheet_paste"]


def sub_ctx(pk):
    loc = pk["locale"]
    broker = R.choice({"US": BROKERS_US, "UK": BROKERS_UK, "EU": BROKERS_EU}[loc])
    bname = person()
    uw = R.choice(UNDERWRITERS)
    slug = re.sub(r"[^a-z]", "", broker.lower())[:12]
    uslug = re.sub(r"[^a-z]", "", uw.lower())[:12]
    eff = dt.date(2027, R.randint(1, 4), 1)
    recv = eff - dt.timedelta(days=R.randint(35, 75))
    return dict(broker=broker, bname=bname, bemail=email_of(bname, f"{slug}.{R.choice(DOMAINS)}"),
                uw=uw, uwname=person(), uwemail=f"submissions@{uslug}.{R.choice(DOMAINS)}", eff=eff, recv=recv,
                uk=loc != "US", sym={"US": "$", "UK": "£", "EU": "€"}[loc])


def locations(pk, n):
    loc = pk["locale"]
    occ = OCCUP[pk["business"]]
    rows = []
    for i in range(n):
        if loc == "US":
            c, st = R.choice(CITIES)
            addr, city = f"{R.randint(100, 9800)} {R.choice(STREETS)}", f"{c}, {st}"
        elif loc == "UK":
            c, pc = R.choice(CITIES_UK)
            addr, city = f"Unit {R.randint(1, 40)}, {R.choice(['Riverside', 'Canal', 'Station', 'Brunswick', 'Ferry'])} {R.choice(['Way', 'Road', 'Park'])}", f"{c} {pc} {R.randint(1, 9)}{R.choice('ABDEFGHJ')}{R.choice('LNPQRSTUW')}"
        else:
            c, cc = R.choice(CITIES_EU)
            addr, city = f"{R.choice(['Havenstraat', 'Industriestrasse', 'Rue du Port', 'Kade', 'Calle Muelle'])} {R.randint(1, 180)}", f"{c} ({cc})"
        o = R.choice(occ)
        stories = 1 if o in ("Contractor yard", "Yard", "Equipment storage", "Truck terminal", "Maintenance garage") else R.randint(1, 6)
        # v3.2: construction fits the building. Frame only up to three stories; taller buildings are masonry or fire resistive.
        con = R.choice(CONSTR[:4] if stories <= 3 else CONSTR[3:])
        bldg = round(R.uniform(0.6, 18) * 1e6, -3)
        cont = round(bldg * R.uniform(0.1, 0.8), -3)
        bi = round(R.uniform(0.1, 3.5) * 1e6, -3) if R.random() < 0.8 else 0.0
        rows.append(dict(no=i + 1, addr=addr, city=city, occ=o, con=con,
                         yr=R.randint(1958, 2021), st=stories, spr=R.choice(["Y", "Y", "N", "Partial"]), b=bldg, c=cont, bi=bi))
    return rows


def sov_doc(pk, cx, locs, thousands, broken, novel):
    unit = f"{pk['cur']} 000s" if thousands else pk["cur"]
    f = (lambda v: f"{v / 1000:,.0f}") if thousands else (lambda v: f"{v:,.0f}")
    trows = []
    tot = [0, 0, 0]
    for r in locs:
        trows.append([str(r["no"]), r["addr"], r["city"], r["occ"], r["con"], str(r["yr"]), str(r["st"]), r["spr"],
                      f(r["b"]), f(r["c"]), f(r["bi"])])
        tot = [tot[0] + r["b"], tot[1] + r["c"], tot[2] + r["bi"]]
    trows.append(["", "TOTAL", "", "", "", "", "", "", f(tot[0]), f(tot[1]), f(tot[2])])
    hdr = ["Loc", "Address", "City", "Occupancy", "Construction", "Yr Blt", "Stories", "Sprk", "Building", "Contents", "BI/EE"]
    head = [f"STATEMENT OF VALUES - {pk['insured']}", f"Prepared by {cx['broker']} for policy effective {fmt_date(cx['eff'], cx['uk'], style=0)}",
            f"Values in {unit}. TIV = building + contents + business income."]
    if novel:
        head = [f"[pasted from workbook 'SOV_{pk['insured'].split()[0]}.xlsx', tab 'Locations', cells A1:K{len(locs) + 2}]"] + head[1:]
    return "\n".join(head) + "\n" + table(hdr, trows, broken=broken, wrap_col=1 if R.random() < 0.3 else None, wrap_at=22)


# v3.3 (F458 item 5): limits follow the line of business. The row still makes one 7-way draw, so the random
# stream (and every other fact in the pack) is unchanged; the draw picks among that line's own limit forms.
LIMITS_BY_LINE = [
    (("Property", "Building and Contents", "Commercial Property"),
     ["Blanket per SOV", "Blanket per SOV, 10,000 AOP deductible", "Blanket per SOV, 25,000 AOP deductible"]),
    (("General Liability", "CGL", "Commercial General Liability"),
     ["1,000,000 each occurrence / 2,000,000 aggregate", "1,000,000 / 2,000,000", "2,000,000 each occurrence / 4,000,000 aggregate"]),
    (("Workers Compensation", "WC/EL", "Workers' Comp"),
     ["Statutory / EL 1,000,000 / 1,000,000 / 1,000,000", "Statutory / EL 500,000 / 500,000 / 500,000"]),
    (("Umbrella", "Excess Liability"),
     ["5,000,000 xs primary", "10,000,000 each occurrence / aggregate", "5,000,000 each occurrence / aggregate"]),
    (("Business Auto", "Commercial Auto", "Fleet Auto"), ["1,000,000 CSL"]),
    (("Equipment Floater", "Contractors Equipment", "Inland Marine"),
     ["Per equipment schedule, 250,000 any one item", "500,000 any one loss, scheduled equipment"]),
    (("Ocean Cargo", "Marine Cargo"), ["500,000 any one conveyance", "1,000,000 any one vessel or conveyance"]),
    (("Cyber", "Cyber Liability"), ["1,000,000 aggregate", "2,000,000 aggregate"]),
    (("Professional Liability", "E&O (Professional Liability)"),
     ["1,000,000 each claim / 2,000,000 aggregate", "2,000,000 each claim / aggregate"]),
    (("Business Owners Policy", "BOP"), ["Building and BPP per SOV; liability 1,000,000 / 2,000,000"]),
    (("Crime",), ["250,000 per occurrence", "500,000 per loss"]),
]


LIMIT_DRAW_V32 = ["1,000,000 / 2,000,000", "Blanket per SOV", "5,000,000 xs primary", "Statutory / 1,000,000", "1,000,000 CSL",
                  "250,000 per occurrence", "2,000,000 aggregate"]
# v3.2 draws that already fit the line are kept as they were, so only the mismatched rows change.
LIMIT_KEEP = {"Property": {"Blanket per SOV"}, "General Liability": {"1,000,000 / 2,000,000"}, "CGL": {"1,000,000 / 2,000,000"},
              "Umbrella": {"5,000,000 xs primary"}, "Business Auto": {"1,000,000 CSL"}, "Cyber": {"2,000,000 aggregate"},
              "Professional Liability": {"2,000,000 aggregate"}, "Crime": {"250,000 per occurrence"},
              "Equipment Floater": {"250,000 per occurrence"}}


def limit_for(name):
    k = R.choice(range(7))
    if LIMIT_DRAW_V32[k] in LIMIT_KEEP.get(name, ()):
        return LIMIT_DRAW_V32[k]
    forms = next(f for names, f in LIMITS_BY_LINE if name in names)
    return forms[k % len(forms)]


def prior_doc(pk, cx, lines_prior, extra_note=None):
    trows = []
    for name, carrier in lines_prior:
        lim = limit_for(name)
        prem = R.randint(4, 180) * 1000 + R.choice([0, 250, 500, 750])
        trows.append([name, carrier, f"{fmt_date(cx['eff'] - dt.timedelta(days=365), cx['uk'], style=0)} - {fmt_date(cx['eff'], cx['uk'], style=0)}", lim, f"{cx['sym']}{prem:,}"])
    out = [f"PRIOR / EXPIRING COVERAGE SUMMARY - {pk['insured']}", table(["Line", "Carrier", "Term", "Limits", "Premium"], trows)]
    notes = ["Notes:", "- " + R.choice(["Exclusions on expiring property form: flood and earth movement.",
                                        "Expiring property excludes flood; earthquake sublimited.",
                                        "Mold and terrorism excluded on expiring forms."])]
    if extra_note:
        notes.append("- " + extra_note)
    return "\n".join(out + notes)


def narrative_doc(pk, cx):
    lines = [R.choice(["LARGE LOSS REPORT", "Large loss narratives (claims over threshold)", "Adjuster summaries - large losses"]),
             f"Insured: {pk['insured']}", ""]
    for r in pk["vague"]:
        lines += [f"Claim {r['claim']} (loss date {fmt_date(r['date'], cx['uk'], style=0)}):",
                  f"  Adjuster summary: {NARR[r['peril']][0].upper() + NARR[r['peril']][1:]}. "
                  + R.choice(["Repairs complete.", "Subrogation being reviewed."] if r["status"] == "Closed" else
                             ["Subrogation being reviewed.", "Reserve reflects contractor estimate.", "Contents claim still being documented."]), ""]
    return "\n".join(lines).rstrip()


def submission_dates(cx, k):
    out = [cx["recv"]]
    for _ in range(1, k):
        out.append(out[-1] + dt.timedelta(days=R.choice([0, 0, 0, 1, 2])))
    return out


def render_loss_docs(pk, cx, plan, rec_dates, layout):
    """Render every loss-run style document in plan order. Returns dict index -> (type, source, text)."""
    val = pk["val"]
    old_val = val - dt.timedelta(days=R.randint(120, 240))
    out, cache = {}, {}
    for i, (t, cidx) in enumerate(plan):
        if t in ("loss_run", "loss_run_old"):
            rows = [r for r in pk["rows"] if r["carrier"] == cidx]
            old = t == "loss_run_old"
            if old:
                rows = [r for r in rows if r["date"] < old_val]
            lay = layout if cidx == 0 else R.choice(["standard"] + LOSS_LAYOUTS)
            txt = loss_run_doc(pk, cidx, old_val if old else val, rows, lay, old=old)
            if not rows:
                txt += "\n*** No claims reported for the experience period ***"
            if not old:
                cache[cidx] = txt
            typ = "loss run (earlier valuation)" if old and R.random() < 0.5 else "loss run"
            out[i] = (typ, pk["carriers"][cidx], txt, lay)
        elif t == "loss_run_dup":
            out[i] = ("loss run", f"{cx['broker']} (re-sent attachment)", None, "dup")
    for i, v in out.items():
        if v[3] == "dup":
            out[i] = (v[0], v[1], cache[0], "dup")
    return out


def broker_email_head(cx, subject, to_name=None):
    return [f"From: {cx['bname']} <{cx['bemail']}>", f"To: {cx['uwemail']}", f"Subject: {subject}", "",
            f"Hi {to_name or cx['uwname'].split()[0]},", ""]


# ---------------------------------------------------------------- peril packets
OPS = {
    "restaurants": "The group runs full-service restaurants with a central prep kitchen. Annual revenue is about {rev} and headcount is around {hc}, most of them part-time. Two new sites opened in the last three years and one under-performing site was sold.",
    "warehousing": "The insured runs third-party distribution for regional retailers from owned and leased buildings, with a small owned fleet for local deliveries. Annual revenue is about {rev} and headcount is around {hc}. Racking was inspected by an outside engineer last year.",
    "commercial real estate": "The portfolio is multi-tenant office and mixed-use space, managed in-house with outside janitorial and security contractors. Rent roll is about {rev} a year and occupancy is above 90%. Capital works in the last five years covered roofs, lifts and HVAC.",
    "light manufacturing": "The insured machines and assembles components for industrial customers, mostly on two shifts. Annual revenue is about {rev} and headcount is around {hc}. Around a fifth of sales are exported.",
    "general contracting": "The insured is a commercial general contractor working mainly on tenant fit-outs and small new builds, with most trades subcontracted under written agreements. Annual revenue is about {rev} and headcount is around {hc}.",
    "trucking": "The insured runs regional dry van and refrigerated freight from its own terminals, with drivers on company payroll. Annual revenue is about {rev} and headcount is around {hc}. Telematics and dash cameras are fitted across the fleet.",
    "accounting and consulting": "The firm provides audit, tax and advisory services to mid-sized companies from several offices. Annual fee income is about {rev} and headcount is around {hc}. Client data sits on a managed cloud platform with multi-factor sign-in.",
    "hospitality": "The insured operates limited-service and full-service hotels with meeting space, under a franchise brand. Annual revenue is about {rev} and headcount is around {hc}. Two properties were refurbished in the last three years.",
    "import and distribution": "The insured imports packaged and chilled foods and distributes them to wholesalers and grocery chains. Annual revenue is about {rev} and headcount is around {hc}. Most inbound freight moves by sea in reefer and dry containers.",
    "retail": "The insured runs a chain of stores with a central warehouse and an online shop. Annual revenue is about {rev} and headcount is around {hc}. Store refits are planned at three locations next year.",
}


def ops_para(pk, cx):
    rev = f"{cx['sym']}{R.randint(8, 240)}m"
    return OPS[pk["business"]].format(rev=rev, hc=R.randint(40, 900))


def loss_comment(pk, cx):
    rows = [r for r in pk["rows"] if r not in pk.get("vague", [])]
    if not rows:
        return []
    big = sorted(rows, key=lambda r: -r["inc"])[:R.randint(1, min(3, len(rows)))]
    out = ["Comments on the loss history:"]
    for r in big:
        st = {"Open": "still open", "Closed": "closed", "Reopened": "reopened for a supplementary payment"}[r["status"]]
        out.append(f"- Claim {r['claim']} ({fmt_date(r['date'], cx['uk'], style=0)}): {r['desc'][0].lower() + r['desc'][1:]}. "
                   f"It is {st}. " + R.choice(["The insured has since changed its procedures.", "Remedial work is complete.",
                                                "The adjuster's report is available on request.", "Nothing similar has happened since."]))
    return out


def peril_email(pk, cx, plan, distract):
    yrs = {5: "five", 3: "three"}[pk["yrs"]]
    att = {"sov": "statement of values", "loss_run": "currently valued loss runs", "prior": "expiring coverage summary",
           "narrative": "large loss narratives", "loss_run_old": "the earlier loss run valuation", "loss_run_dup": None}
    atts = sorted({att[t] for t, _ in plan[1:] if att.get(t)})
    lines = broker_email_head(cx, f"New submission - {pk['insured']} - eff {fmt_date(cx['eff'], cx['uk'], style=0)}")
    lines.append(f"Please find attached our submission for {pk['insured']}, a {pk['prof']} in {pk['business']}. "
                 f"They have been with the incumbent for {R.randint(3, 9)} years and are marketing the account on price and service.")
    lines += ["", ops_para(pk, cx)]
    lines.append(R.choice(["We are asking for a full renewal quote on the package.", "Looking for terms on the main lines; details in the attachments.",
                           "Please let us know if you need anything else before quoting."]))
    lines.append("")
    lines.append("Attached: " + ", ".join(atts) + ".")
    lines.append(f"Loss runs cover the last {yrs} policy years.")
    if pk.get("to_follow"):
        lines.append(f"The {pk['to_follow']} loss runs are still with the client and will follow under separate cover.")
    for _, txt in distract:
        lines.append(txt)
    lc = loss_comment(pk, cx)
    if lc:
        lines += [""] + lc + [""]
    lines.append(R.choice(["Risk management is strong; the insured has a full-time safety manager.",
                           "Ownership has been stable for over twenty years.",
                           "All locations had loss control visits in the past 18 months with no critical recommendations."]))
    lines += ["", R.choice(["Thanks,", "Best regards,", "Many thanks,", "Kind regards,"]), cx["bname"], cx["broker"],
              phone(cx["uk"])]
    return "\n".join(lines)


def build_peril_item(diff, locale, novel):
    pk = build_peril(novel, diff, locale)
    cx = pk["cx"]
    plan = list(pk["plan"])
    gold = sorted({r["peril"] for r in pk["rows"]})
    pk["to_follow"] = None
    if diff == "missing" and pk["rows"]:
        pk["to_follow"] = R.choice(["umbrella", "inland marine", "crime"])
    distract = []
    if diff == "adversarial" or (diff == "noisy" and R.random() < 0.3):
        distract = [d for d in DISTRACT if d[0] not in gold and (d[0] != "PRL-FIR-01" or pk["business"] in ("restaurants", "hospitality"))]
        distract = R.sample(distract, min(len(distract), R.randint(1, 2)))
    layout = R.choice(LOSS_LAYOUTS) if novel else "standard"
    n = len(plan)
    rec = submission_dates(cx, n)
    ld = render_loss_docs(pk, cx, plan, rec, layout)
    locs = locations(pk, R.randint(50, 70) if pk["large"] else (R.randint(16, 48) if R.random() < 0.8 else R.randint(50, 70)))
    docs, noise, types = [], set(), []
    for i, (t, cidx) in enumerate(plan):
        if t == "email":
            typ, src, txt = "broker covering email", cx["broker"], peril_email(pk, cx, plan, distract)
        elif t == "sov":
            th = R.random() < 0.3
            typ, src, txt = "schedule of values", cx["broker"], sov_doc(pk, cx, locs, th, diff == "noisy" or R.random() < 0.2, novel and R.random() < 0.5)
            if th:
                noise.add("values_in_thousands")
        elif t == "prior":
            prior_lines = [("Property", pk["carriers"][0]), ("General Liability", pk["carriers"][0]),
                           ("Workers Compensation", R.choice(CARRIERS)), ("Umbrella", R.choice(CARRIERS))]
            typ, src, txt = "prior coverage summary", cx["broker"], prior_doc(pk, cx, prior_lines)
        elif t == "narrative":
            typ, src, txt = "large loss report", pk["carriers"][0], narrative_doc(pk, cx)
            noise.add("cause_in_separate_report")
        else:
            typ, src, txt, lay = ld[i]
            if lay == "dup":
                noise.add("duplicate_attachment")
            if t == "loss_run_old":
                noise.add("superseded_valuation")
            if lay in LOSS_LAYOUTS:
                types.append(lay)
            if pk["thousands"] and cidx == 1:
                noise.add("values_in_thousands")
        types.append(t)
        docs.append(header(i + 1, n, typ, fmt_date(rec[i], cx["uk"], style=R.choice([0, 1, 2])), src) + "\n" + txt)
    if distract:
        noise.add("non_claim_causes_in_email")
    if any("Subtotal" in d for d in docs):
        noise.add("subtotal_rows")
    renderer = layout if layout != "standard" else "loss_run_table"
    meta = {"locale": locale, "channels": types, "documents": n, "novel_layout": layout != "standard" or any(x in NOVEL for x in types),
            "noise": sorted(noise), "superseded": pk["superseded"], "not_human_gold": True, "loss_rows": len(pk["rows"]), "business": pk["business"], "policy_years": pk["yrs"], "effective": cx["eff"].isoformat(), "valuation": pk["val"].isoformat(), "row_facts": [[r["claim"], r["peril"], r["line"], r["date"].isoformat(), r["status"]] for r in pk["rows"]],
            "carriers": len(pk["carriers"]), "vague_rows": len(pk["vague"]), "location_rows": len(locs) if any(t == "sov" for t, _ in plan) else 0,
            "evidence": [r["desc"] for r in pk["rows"] if r not in pk["vague"]] + [NARR[r["peril"]] for r in pk["vague"]]}
    # derived difficulty must match the plan; caller retries otherwise
    ok = {"ambiguous": bool(pk["vague"]), "adversarial": pk["superseded"] or pk["dup"],
          "missing": (not pk["rows"]) or bool(pk["to_follow"]), "noisy": True, "clean": not pk["vague"]}[diff]
    return ("\n\n".join(docs), {"code": gold}, renderer, meta), ok


# ---------------------------------------------------------------- LOB packets
LOB_NAMES = {"LOB-CP": ["Property", "Building and Contents", "Commercial Property"],
             "LOB-GL": ["CGL", "General Liability", "Commercial General Liability"],
             "LOB-UMB": ["Umbrella", "Excess Liability"],
             "LOB-WC": ["WC/EL", "Workers Compensation", "Workers' Comp"],
             "LOB-CA": ["Business Auto", "Commercial Auto", "Fleet Auto"],
             "LOB-IM": ["Equipment Floater", "Contractors Equipment", "Inland Marine"],
             "LOB-OM": ["Ocean Cargo", "Marine Cargo"],
             "LOB-CY": ["Cyber", "Cyber Liability"],
             "LOB-PL": ["Professional Liability", "E&O (Professional Liability)"],
             "LOB-BOP": ["Business Owners Policy", "BOP"]}
LOB_BY_BUSINESS = {"restaurants": ["LOB-CP", "LOB-GL", "LOB-WC", "LOB-UMB", "LOB-CA"],
                   "warehousing": ["LOB-CP", "LOB-GL", "LOB-CA", "LOB-WC", "LOB-UMB", "LOB-IM"],
                   "commercial real estate": ["LOB-CP", "LOB-GL", "LOB-UMB"],
                   "light manufacturing": ["LOB-CP", "LOB-GL", "LOB-WC", "LOB-UMB", "LOB-CY", "LOB-IM"],
                   "general contracting": ["LOB-GL", "LOB-CA", "LOB-WC", "LOB-IM", "LOB-UMB"],
                   "trucking": ["LOB-CA", "LOB-WC", "LOB-GL", "LOB-UMB", "LOB-IM"],
                   "accounting and consulting": ["LOB-PL", "LOB-CY", "LOB-BOP", "LOB-GL"],
                   "hospitality": ["LOB-CP", "LOB-GL", "LOB-UMB", "LOB-WC"],
                   "import and distribution": ["LOB-OM", "LOB-CP", "LOB-WC", "LOB-GL"],
                   "retail": ["LOB-CP", "LOB-GL", "LOB-BOP", "LOB-UMB", "LOB-WC"]}


def lob_name(code):
    return R.choice(LOB_NAMES[code])


def lob_request_block(req, style):
    names = [lob_name(c) for c in req]
    if style == "bullets":
        return ["Lines to quote:"] + [f"  - {x}" for x in names]
    if style == "prose":
        if len(names) == 1:
            return [f"We are only looking for terms on {names[0]} this time."]
        return [f"We would like you to quote {', '.join(names[:-1])} and {names[-1]}."]
    return [f"Coverage requested: {' / '.join(names)}"]


def lob_checkbox_form(pk, cx, req, others):
    lines = [f"{cx['broker']} - broker portal submission form (printed)", f"Applicant: {pk['insured']}",
             f"Proposed effective date: {fmt_date(cx['eff'], cx['uk'], style=0)}", f"Producer: {cx['bname']}  {cx['bemail']}",
             "Coverages requested (tick all that apply):"]
    allc = sorted(set(req) | set(others))
    R.shuffle(allc)
    for c in allc:
        lines.append(f"  [{'X' if c in req else ' '}] {LOB_NAMES[c][0]}")
    lines += ["Nature of business: " + pk["business"], "Years in business: " + str(R.randint(4, 40)),
              "Comments: " + R.choice(["Please see attached SOV and loss runs.", "Renewal of expiring program, see summary.", "Incumbent non-renewing."])]
    return "\n".join(lines)


def build_lob_item(diff, locale, novel, multi=None):
    pk = build_peril(novel and R.random() < 0.5, "clean" if diff in ("missing", "ambiguous") else diff, locale)
    cx = pk["cx"]
    cand = list(LOB_BY_BUSINESS[pk["business"]])
    if multi is None:
        multi = R.random() < 0.42
    req = R.sample(cand, R.randint(2, min(4, len(cand)))) if multi else [R.choice(cand)]
    others = [c for c in cand if c not in req]
    stay = R.sample(others, min(len(others), R.randint(1, 2))) if (diff in ("ambiguous", "adversarial") and others) else []
    follow = None
    if diff == "adversarial":
        if others and R.random() < 0.5:
            add = R.choice([c for c in others if c not in stay] or others)
            follow = ("add", add)
        elif len(req) > 1 or others:
            if len(req) == 1:
                extra = R.choice(others)
                req = req + [extra]
                others.remove(extra)
                if extra in stay:
                    stay.remove(extra)
            follow = ("drop", R.choice(req))
    final = set(req)
    if follow and follow[0] == "add":
        final.add(follow[1])
    if follow and follow[0] == "drop":
        final.discard(follow[1])
    gold = sorted(final)
    form = novel and R.random() < 0.5
    style = "prose" if diff == "ambiguous" else R.choice(["bullets", "prose", "line"])
    # plan
    plan = [("email", None)]
    if diff != "missing" or R.random() < 0.3:
        plan.append(("sov", None))
    plan.append(("loss_run", 0))
    if pk["two"]:
        plan.append(("loss_run", 1))
    if diff != "missing":
        plan.append(("prior", None))
    if pk["superseded"] and len(plan) < 5:
        plan.insert(2, ("loss_run_old", 0))
    if follow:
        while len(plan) > 4:
            drop = [i for i in range(len(plan) - 1, 0, -1) if plan[i][0] in ("prior", "sov", "loss_run_old")]
            plan.pop(drop[0] if drop else len(plan) - 1)
        plan.append(("follow", None))
    while len(plan) > 5:
        plan.pop(next(i for i in range(len(plan) - 1, 0, -1) if plan[i][0] in ("prior", "sov", "loss_run_old")))
    while len(plan) < 3:
        plan.insert(1, ("prior", None) if not any(t == "prior" for t, _ in plan) else ("sov", None))
    n = len(plan)
    rec = submission_dates(cx, n)
    if follow:
        rec[-1] = rec[-2] + dt.timedelta(days=R.randint(1, 6))
    pk["plan"] = plan
    layout = R.choice(LOSS_LAYOUTS) if (novel and not form) else "standard"
    ld = render_loss_docs(pk, cx, plan, rec, layout)
    locs = locations(pk, R.randint(50, 70) if pk["large"] else (R.randint(16, 46) if R.random() < 0.8 else R.randint(50, 70)))
    docs, noise, types = [], set(), []
    for i, (t, cidx) in enumerate(plan):
        if t == "email" and form:
            typ, src, txt = "broker portal submission form", f"{cx['broker']} portal", lob_checkbox_form(pk, cx, req, others)
            types.append("portal_form")
        elif t == "email":
            lines = broker_email_head(cx, R.choice([f"Submission: {pk['insured']}", f"{pk['insured']} - renewal marketing",
                                                    f"RFQ {pk['insured']} eff. {fmt_date(cx['eff'], cx['uk'], style=0)}"]))
            lines.append(f"Attached is our submission for {pk['insured']} ({pk['business']}), effective {fmt_date(cx['eff'], cx['uk'], style=1)}.")
            lines += [ops_para(pk, cx), ""]
            lines += lob_request_block(req, style)
            for c in stay:
                lines.append(R.choice([f"{lob_name(c)} stays with the incumbent, so no need to quote it.",
                                       f"Please do not quote {lob_name(c)}; it is placed elsewhere on a multi-year deal.",
                                       f"{lob_name(c)} is not part of this request (renewed mid-term with the current carrier)."]))
            if diff == "missing":
                lines.append(R.choice(["The schedule of values is being updated by the client and will follow.",
                                       "Expiring policy summary to follow once the client finds it."]))
            lines.append(R.choice(["Loss runs attached are currently valued.", "Loss runs attached; let me know if you need older years.",
                                   "Loss runs for all lines are attached for completeness."]))
            lc = loss_comment(pk, cx)
            if lc and R.random() < 0.7:
                lines += [""] + lc
            lines += ["", R.choice(["Thanks,", "Best,", "Kind regards,"]), cx["bname"], cx["broker"], phone(cx["uk"])]
            typ, src, txt = "broker covering email", cx["broker"], "\n".join(lines)
            types.append("email")
        elif t == "follow":
            c = follow[1]
            body = (R.choice([f"One change: the client now also wants a quote for {lob_name(c)}.",
                              f"Please add {lob_name(c)} to the request; the client asked for it this morning."])
                    if follow[0] == "add" else
                    R.choice([f"Update: please take {lob_name(c)} off the request. The client renewed it with the incumbent yesterday.",
                              f"Change of plan, {lob_name(c)} is no longer needed. Everything else stands."]))
            lines = broker_email_head(cx, "RE: " + R.choice(["Submission update", f"{pk['insured']} submission - change"])) + [body, "",
                     "Thanks,", cx["bname"], "", f"> On {fmt_date(rec[0], cx['uk'], style=1)}, {cx['bname']} wrote:",
                     f"> Attached is our submission for {pk['insured']}."]
            typ, src, txt = "broker follow-up email", cx["broker"], "\n".join(lines)
            types.append("follow_up_email")
            noise.add("request_changed_in_follow_up")
        elif t == "sov":
            th = R.random() < 0.3
            typ, src, txt = "schedule of values", cx["broker"], sov_doc(pk, cx, locs, th, diff == "noisy" or R.random() < 0.2, novel and R.random() < 0.4)
            types.append("sov")
            if th:
                noise.add("values_in_thousands")
        elif t == "prior":
            prior = [(LOB_NAMES[c][0], R.choice(CARRIERS)) for c in cand] + [("Crime", R.choice(CARRIERS))] * (R.random() < 0.4)
            typ, src, txt = "prior coverage summary", cx["broker"], prior_doc(pk, cx, prior)
            types.append("prior")
        else:
            typ, src, txt, lay = ld[i]
            types.append(lay if lay in LOSS_LAYOUTS else t)
            if t == "loss_run_old":
                noise.add("superseded_valuation")
        docs.append(header(i + 1, n, typ, fmt_date(rec[i], cx["uk"], style=R.choice([0, 1, 2])), src) + "\n" + txt)
    if stay:
        noise.add("lines_placed_elsewhere")
    if any("Subtotal" in d for d in docs):
        noise.add("subtotal_rows")
    renderer = "portal_form" if form else (layout if layout != "standard" else "broker_email")
    meta = {"locale": locale, "channels": types, "documents": n, "novel_layout": form or any(x in NOVEL for x in types),
            "noise": sorted(noise), "superseded": bool(follow) or pk["superseded"], "not_human_gold": True,
            "requested_initial": sorted(req), "follow_up": list(follow) if follow else None, "not_requested_mentioned": sorted(stay),
            "loss_rows": len(pk["rows"]), "business": pk["business"], "policy_years": pk["yrs"], "effective": cx["eff"].isoformat(), "valuation": pk["val"].isoformat(), "row_facts": [[r["claim"], r["peril"], r["line"], r["date"].isoformat(), r["status"]] for r in pk["rows"]], "location_rows": len(locs) if any(t == "sov" for t, _ in plan) else 0}
    ok = bool(gold) and (diff != "adversarial" or bool(follow))
    return ("\n\n".join(docs), {"code": gold}, renderer, meta), ok


# ---------------------------------------------------------------- composition, checks and writer
DIFFS = ["clean", "noisy", "ambiguous", "missing", "adversarial"]


def diff_plan(n):
    base = {"clean": 0.30, "noisy": 0.22, "ambiguous": 0.16, "missing": 0.16, "adversarial": 0.16}
    out = []
    for d, p in base.items():
        out += [d] * round(p * n)
    while len(out) < n:
        out.append("clean")
    out = out[:n]
    R.shuffle(out)
    return out


def complaint_item(uk, diff, novel, long=None):
    last = None
    for _ in range(300):
        c = build_complaint(uk, novel, long)
        text, target, d, rend, meta = render_complaint(c)
        last = (text, target, rend, meta, d)
        if d == diff:
            break
    text, target, rend, meta, d = last
    return {"subtask": "complaint_uk" if uk else "complaint_us", "renderer": rend, "difficulty": d, "input": text,
            "target": target, "meta": meta}


def sub_item(fn, sub, diff, locale, novel):
    last = None
    for _ in range(200):
        (text, target, rend, meta), ok = fn(diff, locale, novel)
        last = (text, target, rend, meta)
        if ok:
            break
    text, target, rend, meta = last
    return {"subtask": sub, "renderer": rend, "difficulty": diff, "input": text, "target": target, "meta": meta}


SCHEMAS = {s: json.loads((ROOT / "data" / "schemas" / "round3" / f"{PACK}.{s}.schema.json").read_text(encoding="utf-8"))
           for s in ("complaint_us", "complaint_uk", "lob", "peril")}
PROMPTS = {s: (ROOT / "data" / "prompts" / "round3" / f"{PACK}.{s}.system.txt").read_text(encoding="utf-8")
           for s in ("complaint_us", "complaint_uk", "lob", "peril")}
TAXO = {"complaint_us": CFPB, "complaint_uk": FCA, "lob": LOB, "peril": PRL}
HDR = re.compile(r"^=== Document (\d+) of (\d+): ([^,\n]+), ([^\n]+), ([^\n]+) ===$", re.M)


def words_present(ev, text):
    ws = [w for w in re.findall(r"[A-Za-z]{4,}", ev)]
    if not ws:
        return True
    low = text.lower()
    return sum(w.lower() in low for w in ws) / len(ws) >= 0.8


def recover_fail(it):
    t, m, f = it["input"], it["meta"], []
    sub = it["subtask"]
    if sub.startswith("complaint"):
        for ev in m["evidence"]:
            if not words_present(ev, t):
                f.append(ev[:60])
    elif sub == "peril":
        for ev in m["evidence"]:
            if not words_present(ev, t):
                f.append(ev[:60])
        if m["loss_rows"] == 0 and it["target"]["code"]:
            f.append("rows=0 but codes")
    else:
        if not it["target"]["code"]:
            f.append("empty lob")
    return f


def check_all(items):
    res = {"schema_failures": 0, "taxonomy_code_failures": 0, "recoverability_failures": 0, "header_failures": 0,
           "duplicate_inputs": 0, "pan_like_digit_runs": 0, "bad_phones": 0, "bad_email_domains": 0, "over_12000_tokens": 0}
    details, seen = [], set()
    for it in items:
        errs = list(jsonschema.Draft202012Validator(SCHEMAS[it["subtask"]]).iter_errors(it["target"]))
        if errs:
            res["schema_failures"] += 1
            details.append((it["id"], "schema", errs[0].message[:200]))
        if any(c not in TAXO[it["subtask"]] for c in it["target"]["code"]):
            res["taxonomy_code_failures"] += 1
            details.append((it["id"], "taxonomy", it["target"]["code"]))
        fl = recover_fail(it)
        if fl:
            res["recoverability_failures"] += 1
            details.append((it["id"], "recover", fl[:3]))
        hs = HDR.findall(it["input"])
        n = len(hs)
        all_hdr = [ln for ln in it["input"].splitlines() if ln.startswith("=== Document")]
        if (not hs or len(all_hdr) != n or any(int(b) != n for _, b, *_ in hs) or [int(a) for a, *_ in hs] != list(range(1, n + 1))
                or n != it["meta"]["documents"] or not it["input"].startswith("=== Document 1 of")):
            res["header_failures"] += 1
            details.append((it["id"], "header", n))
        if it["input"] in seen:
            res["duplicate_inputs"] += 1
        seen.add(it["input"])
        if re.search(r"(?<!\d)\d{13,19}(?!\d)", it["input"]):
            res["pan_like_digit_runs"] += 1
        for mm in re.finditer(r"555[- ]?(\d{4})", it["input"]):
            if not mm.group(1).startswith("01"):
                res["bad_phones"] += 1
        for mm in re.finditer(r"@([A-Za-z0-9.-]+)", it["input"]):
            if not re.search(r"(^|\.)example\.(com|org|net)$", mm.group(1)):
                res["bad_email_domains"] += 1
                details.append((it["id"], "email", mm.group(1)))
    return res, details


def main():
    import jsonschema as _js
    globals()["jsonschema"] = _js
    items = []
    loc_cycle = {"peril": ["US"] * 13 + ["UK"] * 7 + ["EU"] * 5, "lob": ["US"] * 13 + ["UK"] * 6 + ["EU"] * 6}
    lob_multi = [i < 11 for i in range(25)]
    R.shuffle(lob_multi)
    for sub in ("complaint_us", "complaint_uk", "peril", "lob"):
        diffs = diff_plan(25)
        novel = [i < 11 for i in range(25)]
        R.shuffle(novel)
        # v3.2: the long tail is assigned, not left to chance: 10 of 25 long complaint files, 5 of 25 large accounts.
        tail = [i < (10 if sub.startswith("complaint") else 5) for i in range(25)]
        R.shuffle(tail)
        locs = loc_cycle.get(sub, [])[:]
        R.shuffle(locs)
        for i in range(25):
            if sub.startswith("complaint"):
                items.append(complaint_item(sub == "complaint_uk", diffs[i], (novel[i] and diffs[i] != "clean") or diffs[i] == "noisy", tail[i]))
            elif sub == "peril":
                LARGE["next"] = tail[i]
                items.append(sub_item(build_peril_item, "peril", diffs[i], locs[i], novel[i]))
            else:
                LARGE["next"] = tail[i]
                items.append(sub_item(lambda d, l, nv, m=lob_multi[i]: build_lob_item(d, l, nv, m), "lob", diffs[i], locs[i], novel[i]))
    for i, it in enumerate(items):
        it["id"] = f"{PACK}-sealed3-{i:04d}"
    # exact tokens
    tok_in = HERE / "_tok_in.json"
    tok_in.write_text(json.dumps([it["input"] for it in items]), encoding="utf-8")
    code = ("import json,sys,tiktoken;e=tiktoken.get_encoding('o200k_harmony');"
            "t=json.load(open(sys.argv[1],encoding='utf-8'));print(json.dumps([len(e.encode(x)) for x in t]))")
    out = subprocess.run([str(ROOT / ".venv-measure" / "Scripts" / "python.exe"), "-c", code, str(tok_in)],
                         capture_output=True, text=True, check=True)
    toks = json.loads(out.stdout)
    tok_in.unlink()
    for it, t in zip(items, toks):
        it["meta"]["tokens"] = t
    res, details = check_all(items)
    res["over_12000_tokens"] = sum(t > 12000 for t in toks)
    stats = {}
    for sub in ("complaint_us", "complaint_uk", "peril", "lob"):
        sel = [it for it in items if it["subtask"] == sub]
        ts = sorted(it["meta"]["tokens"] for it in sel)
        p90 = ts[max(0, min(len(ts) - 1, round(0.9 * (len(ts) - 1))))]
        nl = [len(it["target"]["code"]) for it in sel]
        st = {"n": len(sel), "tokens_median": statistics.median(ts), "tokens_p90": p90, "tokens_max": max(ts), "tokens_min": min(ts),
              "documents_mean": round(statistics.mean(it["meta"]["documents"] for it in sel), 2),
              "documents_min": min(it["meta"]["documents"] for it in sel),
              "documents_max": max(it["meta"]["documents"] for it in sel),
              "labels_per_case_mean": round(statistics.mean(nl), 2), "labels_per_case_range": [min(nl), max(nl)],
              "multi_label_share": round(sum(x > 1 for x in nl) / len(sel), 2),
              "distinct_codes_used": len({c for it in sel for c in it["target"]["code"]}),
              "novel_layout_share": round(sum(it["meta"]["novel_layout"] for it in sel) / len(sel), 2),
              "superseded_share": round(sum(it["meta"]["superseded"] for it in sel) / len(sel), 2),
              "difficulty": {d: sum(1 for it in sel if it["difficulty"] == d) for d in DIFFS},
              "locale": {l: sum(1 for it in sel if it["meta"]["locale"] == l) for l in ("US", "UK", "EU")},
              "renderer": {}, "noise": {}}
        for it in sel:
            st["renderer"][it["renderer"]] = st["renderer"].get(it["renderer"], 0) + 1
            for x in it["meta"]["noise"]:
                st["noise"][x] = st["noise"].get(x, 0) + 1
        if sub.startswith("complaint"):
            st["issues_per_case_mean"] = st["labels_per_case_mean"]
            st["primary_root_cause"] = {}
            for it in sel:
                k = it["meta"]["primary_root_cause"]
                st["primary_root_cause"][k] = st["primary_root_cause"].get(k, 0) + 1
            if sub == "complaint_uk":
                st["primary_explicit_share"] = round(sum(it["meta"]["primary_rule"] == "explicit" for it in sel) / len(sel), 2)
        else:
            lr = [it["meta"]["loss_rows"] for it in sel]
            st["loss_rows_median"] = statistics.median(lr)
            st["loss_rows_range"] = [min(lr), max(lr)]
            sv = [it["meta"]["location_rows"] for it in sel if it["meta"]["location_rows"]]
            st["sov_location_rows_median"] = statistics.median(sv) if sv else 0
        stats[sub] = st
    checks = {"items": len(items), "validation": res, "details": [list(map(str, d)) for d in details][:50],
              "token_method": "tiktoken o200k_harmony via .venv-measure (exact), user text only",
              "overall_novel_layout_share": round(sum(it["meta"]["novel_layout"] for it in items) / len(items), 2),
              "per_subtask": stats, "all_items_at_most_12000_tokens": max(toks) <= 12000}
    for it in items:
        it["meta"].pop("evidence", None)
    with open(HERE / "src.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps({"id": it["id"], "subtask": it["subtask"], "renderer": it["renderer"],
                                "difficulty": it["difficulty"], "input": it["input"]}, ensure_ascii=False) + "\n")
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
    print(json.dumps(checks, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
