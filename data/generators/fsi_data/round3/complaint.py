"""Round-3 complaint files (the round-3 build specification (not published) section 3): Labs 1B, 2B and 3C.

One complaint file is a packet of 2 to 5 documents: the customer's first
contact, then follow-ups (emails or letters that may quote the earlier
message, correct a value or change the remedy asked for), call notes, the
firm's holding reply and internal case notes (which are not contacts).

Subtasks
- ("b-extract", "complaint"): the record in data/schemas/round3/b-extract.complaint.schema.json.
- ("b-code", "complaint_us"): CFPB product-and-issue code per issue, in the
  order first raised (multi-label when the file raises more than one issue).
- ("b-code", "complaint_uk"): FCA PS25/19 slice code per issue, the primary
  root cause first (the issue the customer calls the main problem, otherwise
  the first raised), then the others in the order first raised.

Gold comes from code: every quote, amount, date and reference is inserted
verbatim and protected from noise. Noise never touches gold.
"""
from __future__ import annotations

import datetime as _dt
import json
import random
import re

from .. import UNKNOWN
from ..common import (fmt_amount, fmt_date, is_business_day, load_taxonomy, money_str, next_business_day, person,
                      phone_us, uk_address, us_address, email as email_addr)
from .packet import Doc, assemble, date_style, grounded, phone_for_state, scanned, split_documents, sv

WORKFLOW = "3C"
_BASE = _dt.date(2026, 1, 12)

# ------------------------------------------------------------------ taxonomies

_CFPB = load_taxonomy("cfpb_product_issue")["labels"]
_FCA = load_taxonomy("fca_ps25_19_slice")["labels"]
CFPB_CODES = [lab["code"] for lab in _CFPB]
FCA_CODES = [lab["code"] for lab in _FCA]
_BY_CODE = {lab["code"]: lab for lab in _CFPB + _FCA}


def _by_parent(labels: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for lab in labels:
        out.setdefault(lab["parent"], []).append(lab)
    return out


_CFPB_PARENTS = _by_parent(_CFPB)
_PARENT_KIND = {
    "Credit card": "card", "Checking or savings account": "account", "Mortgage": "loan", "Student loan": "loan",
    "Vehicle loan or lease": "loan", "Payday loan, title loan, personal loan, or advance loan": "loan",
    "Money transfer, virtual currency, or money service": "transfer", "Debt collection": "none",
    "Credit reporting or other personal consumer reports": "none", "Prepaid card": "card",
    "Debt or credit management": "none", "Personal Current Account": "account", "Debit cards/cash cards": "card",
    "Buildings and Contents Insurance": "policy", "E-money (issuing/ distributing/redeeming)": "account",
    "Credit transfer - FPS": "transfer", "Motor Insurance": "policy", "Overdrafts": "account",
    "Money remittance": "transfer", "Pet Insurance": "policy", "Packaged accounts": "account",
    "Travel Insurance": "policy", "ATM withdrawals": "card", "Card Protection Insurance": "policy",
    "Gadget (including Mobile Phone) Insurance": "policy", "Credit transfer - International": "transfer",
}
_FCA_PARENTS = _by_parent(_FCA)
_FCA_INSURANCE = sorted(p for p in _FCA_PARENTS if "Insurance" in p)
_FCA_BANKING = sorted(p for p in _FCA_PARENTS if "Insurance" not in p)

# How customers name each product family (code subtasks).
_CFPB_PRODUCT_WORDS = {
    "Credit card": ["credit card", "Rewards credit card", "store credit card"],
    "Checking or savings account": ["checking account", "savings account", "Everyday Checking account"],
    "Mortgage": ["mortgage", "home loan"],
    "Student loan": ["student loan", "federal student loan"],
    "Vehicle loan or lease": ["car loan", "auto lease", "auto loan"],
    "Payday loan, title loan, personal loan, or advance loan": ["personal loan", "payday loan", "installment loan"],
    "Money transfer, virtual currency, or money service": ["money transfer app account", "wire transfer"],
    "Debt collection": ["collection account", "old debt"],
    "Credit reporting or other personal consumer reports": ["credit report", "consumer report"],
    "Prepaid card": ["prepaid card", "reloadable prepaid card"],
    # Every DCM issue is about a debt relief firm (settling debts, its fees and contact), so no "credit repair".
    "Debt or credit management": ["debt settlement program", "debt relief program"],
}
_FCA_PRODUCT_WORDS = {
    "Personal Current Account": ["current account", "Classic current account"],
    "Debit cards/cash cards": ["debit card", "Visa debit card"],
    "Buildings and Contents Insurance": ["home insurance", "buildings and contents policy"],
    "E-money (issuing/ distributing/redeeming)": ["e-money account", "prepaid money app"],
    "Credit transfer - FPS": ["Faster Payment", "online bank transfer"],
    "Motor Insurance": ["car insurance", "motor policy"],
    "Overdrafts": ["arranged overdraft", "overdraft"],
    "Money remittance": ["money remittance service", "remittance account"],
    "Pet Insurance": ["pet insurance", "pet policy"],
    "Packaged accounts": ["packaged account", "Premier packaged account"],
    "Travel Insurance": ["travel insurance", "annual travel policy"],
    "ATM withdrawals": ["debit card cash withdrawal", "cash machine withdrawal"],
    "Card Protection Insurance": ["card protection cover", "card protection policy"],
    "Gadget (including Mobile Phone) Insurance": ["gadget insurance", "mobile phone insurance"],
    "Credit transfer - International": ["international transfer", "overseas payment"],
}

# ------------------------------------------------------------ extract issues

_EXTRACT_PRODUCTS = {
    "US": [("Cashback credit card", "card"), ("Travel Rewards credit card", "card"), ("Everyday Checking account", "account"),
           ("Premier Savings account", "account"), ("Secured credit card", "card"), ("student credit card", "card"),
           ("prepaid debit card", "card"), ("personal loan", "loan")],
    "UK": [("Cashback credit card", "card"), ("Classic current account", "account"), ("Premier current account", "account"),
           ("Everyday Saver account", "account"), ("Platinum credit card", "card"), ("packaged bank account", "account"),
           ("basic bank account", "account"), ("personal loan", "loan")],
}
# Identifier and wording per product kind.
_ID_TEXT = {"card": ["The card number ends in {x}.", "(card ending {x})"],
            "account": ["My account number ends {x}.", "(account ending {x})"],
            "loan": ["My loan account number ends {x}.", "(loan account ending {x})"],
            "transfer": ["The payment went from my account ending {x}."],
            "policy": ["My policy number ends {x}."]}
_ID_NOUN = {"card": "my card number", "account": "my account number", "loan": "my loan account number",
            "transfer": "my account number", "policy": "my policy number"}
_WHERE = {"card": "statement", "account": "online banking", "loan": "loan statement", "transfer": "online banking",
          "policy": "policy documents", "none": "credit report"}
_WHERE_PARENT = {"Debt or credit management": "bank statement", "Debt collection": "mail",
                 "Money transfer, virtual currency, or money service": "app"}


# How the customer found out, by the first issue (review round 14, reviewer M: a credit file
# default "noticed on my statement"). None: they knew at once, so no "first noticed" line.
_SEEN_BY_ISSUE = {
    "credit_reporting_error": ["when I checked my credit report", "when an application for credit was turned down"],
    "collection_contact": ["when the first call from your collections team came", "when your first letter arrived"],
    "account_closure": ["when my card was declined and I could not log in", "when I tried to pay a bill"],
    "servicing_delay": ["when I checked and nothing had happened", "when the money had still not arrived"],
    "poor_service": None,
}
_SEEN_BY_WORDS = [
    (re.compile(r"scam|tricked|fake|fraudster|posing as|disappeared", re.I), None),
    (re.compile(r"report|bureau|inquiry|credit file|credit check|hard pull|pulled my credit|ran my credit", re.I),
     ["when I checked my credit report", "when an application for credit was turned down"]),
    (re.compile(r"collect|call me|calling|called my|texts|messaged me|threaten|arrested|garnish", re.I),
     ["when the calls started", "when the first letter arrived"]),
    (re.compile(r"\bclaim\b|insurer|cover|policy|excess|premium|renewal", re.I), None),
    (re.compile(r"closed|frozen|froze|blocked|locked|suspended|shut|declined at|keeps getting declined", re.I),
     ["when my card was declined", "when I tried to use my account"]),
    (re.compile(r"\bapp\b|log in|crash|website|online", re.I), ["when I tried to use the app"]),
    (re.compile(r"application|applied|approved|never came|never arrived|activate|waiting", re.I), None),
]


def _noticed_line(rng: random.Random, iss: dict, where: str, when: str) -> str | None:
    """The "I first noticed the problem" sentence, worded to fit how this issue comes to light."""
    if iss.get("issue"):
        how = _SEEN_BY_ISSUE.get(iss["issue"], [f"when I checked my {where}"])
        if iss["issue"] == "servicing_delay":
            # Money "not arriving" only when the delay is about money (review round 15, 1676).
            how = ["when the money had still not arrived"] if iss.get("amount") is not None else \
                ["when I checked and nothing had happened"]
    else:
        words = _issue_words(iss)
        # A statement shows money taken; other problems (a freeze PIN, an underpaid claim) are not
        # found on one (review round 15: 0279, 2265).
        how = next((h for pat, h in _SEEN_BY_WORDS if pat.search(words)),
                   [f"when I checked my {where}"] if _MONEY_TAKEN.search(words) else None)
    if how is None:
        return None
    h = rng.choice(how)
    return rng.choice([f"I first noticed the problem on {when} {h}.", f"I saw that something was wrong on {when}, {h}."])


def _tmpl_fits(tmpl: str, kind: str) -> bool:
    t = tmpl.lower()
    if "full balance" in t:  # a grace-period line: credit cards only, never a loan (review round 15, 1943)
        return kind == "card"
    if "overdraft" in t or "monthly account fees" in t or "transfer of" in t:
        return kind == "account"
    if "credited to my account" in t or "late fee" in t or "returned payment fee" in t or "due date" in t:
        return kind in ("card", "loan")
    if "interest" in t:
        return kind in ("card", "loan")
    if "card" in t or "subscription" in t or "statement shows" in t or "statement lists" in t or "{merchant}" in t:
        return kind in ("card", "account")
    if "closed" in t:
        return kind in ("card", "account")
    return True
_MERCHANTS = ["Brightline Furnishings", "Quayside Electronics", "Northfield Fitness", "Oakmere Travel",
              "Pinecrest Pharmacy", "Riverside Streaming", "Copperleaf Outdoor", "Lantern Bay Cafe",
              "Meadowgate Pet Supplies", "Silverbirch Telecom"]

# (template, amount range or None). {amt} is the issue amount, {merchant}, {date}.
_ISSUES = {
    "unauthorized_transaction": [
        ("There is a payment of {amt} to {merchant} on my account that I did not make.", (18, 2400)),
        ("Someone used my card for a {amt} purchase at {merchant} and it was not me.", (18, 2400)),
        ("I never authorised the {amt} transaction to {merchant} that appeared on {date}.", (18, 2400)),
        ("A card payment I do not recognise has gone out to {merchant}.", None),
        ("There is a card payment of {amt} to {merchant} that I did not make or agree to.", (18, 2400)),
    ],
    "billing_error": [
        ("My statement shows {merchant} charged me {amt} twice for one purchase.", (12, 1800)),
        ("I was charged {amt} for a subscription to {merchant} that I cancelled before the renewal date.", (8, 240)),
        ("The interest of {amt} on my last statement is wrong because I paid the full balance by the due date.",
         (6, 190)),
        ("My statement lists a charge from {merchant} that is higher than the receipt I was given.", None),
        ("{merchant} has billed me twice, {amt} each time, for the same order.", (12, 1800)),
    ],
    "fees_charged": [
        ("You charged me a late fee of {amt} even though my payment was made on time.", (12, 45)),
        ("An overdraft fee of {amt} was taken from my account although I had enough money in it.", (8, 39)),
        ("I was charged a foreign transaction fee of {amt} on a card that is advertised as having no such fees.",
         (3, 95)),
        ("A returned payment fee of {amt} was added when the payment never bounced.", (12, 40)),
        ("You keep adding monthly account fees that I was told would be waived.", None),
        ("There is a late fee of {amt} on my account but I paid before the due date.", (12, 45)),
    ],
    "servicing_delay": [
        ("The transfer of {amt} I asked for on {date} still has not arrived.", (50, 9000)),
        ("I sent a payment of {amt} on {date} and it has still not been credited to my account.", (40, 3500)),
        ("My request to change my payment due date has been pending for more than a month.", None),
        ("The replacement card I was promised three weeks ago has still not been sent.", None),
        ("I asked for copies of my old statements a month ago and they have still not come.", None),
    ],
    "credit_reporting_error": [
        ("My credit report now shows a late payment from you that never happened.", None),
        ("You reported my account as in default to the credit reference agencies although it is up to date.", None),
        ("Your report to the credit reference agencies still shows an account I closed last year as open.", None),
        ("A search by you shows on my credit file although I never applied for anything with you.", None),
    ],
    "collection_contact": [
        ("Your collections team has called me several times a day about a debt of {amt} that I do not owe.",
         (90, 6500)),
        ("I keep receiving letters about an overdue amount of {amt} even though I paid it.", (40, 3000)),
        ("A collector phoned my workplace after I asked in writing not to be contacted there.", None),
        ("Your agents keep phoning me late in the evening about a balance of {amt} that was settled.", (40, 3000)),
    ],
    "account_closure": [
        ("You closed my account without any warning and I cannot get to my money.", None),
        ("My account was closed on {date} and nobody has told me why.", None),
        ("I was told my account would stay open while the review was done, but it was closed anyway.", None),
        ("You blocked my account and then closed it, and I still have not been told why.", None),
    ],
    "poor_service": [
        ("The adviser I spoke to was rude and ended the call while I was still talking.", None),
        ("I have been passed between departments five times and nobody will take ownership.", None),
        ("Nobody has replied to the last two messages I sent through your app.", None),
        ("I was promised a call back three times and nobody ever called.", None),
    ],
}
_REMEDY_FOR = {
    "unauthorized_transaction": ["reverse_charge", "refund"],
    "billing_error": ["refund", "reverse_charge"],
    "fees_charged": ["waive_fees", "refund"],
    "servicing_delay": ["fix_servicing"],
    "credit_reporting_error": ["correct_credit_report"],
    "collection_contact": ["stop_contact"],
    "account_closure": ["reopen_account"],
    "poor_service": ["apology_compensation"],
}
_REMEDY_TEXT = {
    "refund": ["I want a full refund.", "Please refund the money to my account.",
               "I expect the money to be paid back to me."],
    "reverse_charge": ["Please reverse the charge.", "I want this charge taken off my account.",
                       "Please remove the transaction and credit it back."],
    "waive_fees": ["Please waive these fees.", "I want the fees cancelled.", "Please remove the fees you added."],
    "fix_servicing": ["I need you to sort out my account so this stops happening.",
                      "Please fix this and tell me when it is done.", "Please process my request properly.",
                      "Please sort this out now and confirm when it is done."],
    "correct_credit_report": ["Please correct my credit file.", "I want the wrong entry removed from my credit report.",
                              "Please tell the agencies to fix my record."],
    "stop_contact": ["I want the calls to stop.", "Please stop contacting me about this.",
                     "Do not contact me again about this debt."],
    "reopen_account": ["I want my account reopened.", "Please reopen my account straight away.",
                       "I would like my account restored."],
    "apology_compensation": ["I expect an apology and compensation for the trouble.",
                             "I want an apology and some compensation for my time.",
                             "I would like compensation for the stress this has caused.",
                             "An apology would be a start, and I think some compensation for my time is fair.",
                             "I am asking for an apology and a payment for the time this has cost me."],
}
_REMEDY_ANY = sorted(_REMEDY_TEXT)
# Code items: the remedy is not gold, so it can be one the extract schema does not list.
_REMEDY_TEXT_CODE = dict(_REMEDY_TEXT, **{
    "release_payment": ["Please release the payment straight away.", "I want the money sent on to where it should go."],
    "reconsider_claim": ["Please look at my claim again and pay it.", "I want my claim reconsidered."],
    "explain_decision": ["Please explain your decision to me in writing.",
                         "I want a proper explanation of why this happened."],
})
# How a customer names each remedy when changing what they ask for.
_REMEDY_NP = {"refund": "a full refund", "reverse_charge": "the charge reversed", "waive_fees": "the fees cancelled",
              "fix_servicing": "my request dealt with properly", "correct_credit_report": "my credit file corrected",
              "stop_contact": "the calls and letters stopped", "reopen_account": "my account reopened",
              "apology_compensation": "an apology and compensation for my time",
              "release_payment": "the payment released", "reconsider_claim": "my claim looked at again",
              "explain_decision": "a written explanation of your decision"}
_REMEDY_GERUND = {"refund": "asking for a full refund", "reverse_charge": "asking you to reverse the charge",
                  "waive_fees": "asking you to cancel the fees", "fix_servicing": "asking you to deal with my request",
                  "correct_credit_report": "asking you to correct my credit file",
                  "stop_contact": "asking you to stop the calls and letters", "reopen_account": "asking you to reopen my account",
                  "apology_compensation": "asking for an apology and compensation",
                  "release_payment": "asking you to release the payment", "reconsider_claim": "asking you to look at my claim again",
                  "explain_decision": "asking for a written explanation of your decision"}
# Code items: the remedy that fits an issue, from the words the customer uses (first match wins).
_REMEDY_CUES = [
    ("correct_credit_report", re.compile(r"on my (credit )?report|my report (still )?shows|credit file|bureau|"
                                         r"inquiry|reference agenc|reported", re.I)),
    ("stop_contact", re.compile(r"collect|calling me|keep (calling|texting|getting)|texts? I didn't|emailed my work|"
                                r"contacted my|phoned my|opt out", re.I)),
    ("reopen_account", re.compile(r"\bclosed\b|closure|frozen|blocked", re.I)),
    ("reconsider_claim", re.compile(r"\bclaim\b|\bcover(ed)?\b|insurer|excess", re.I)),
    ("refund", re.compile(r"charg|\bfees?\b|interest|billed|debited|withdrew|took my payment|took the fee|refund|"
                          r"higher than", re.I)),
    # A balance transfer promotion is not a held payment (review round 19, b-code-r3train-1162:
    # "I now want the payment released" on a card file with no held payment).
    ("release_payment", re.compile(r"(?<!balance )transfer|pending|remittance|advance|received the money|got the money|"
                                   r"\bheld\b|funds weren't", re.I)),
    ("explain_decision", re.compile(r"denied|refused|declined|rejected|won't tell|no reason|won't say", re.I)),
]
# Money taken from the customer: the only case where a refund request fits.
_MONEY_TAKEN = re.compile(r"charg|\bfees?\b|interest|billed|debited|withdrew|took my payment|took the fee|refund|"
                          r"payment of|transaction|purchase|higher than|went out", re.I)
_MONEY_ISSUES = {"unauthorized_transaction", "billing_error", "fees_charged"}
_MONEY_REMEDIES = {"refund", "reverse_charge", "waive_fees"}
# A decision by the firm that a customer can ask to have explained.
_DECISION = re.compile(r"denied|refused|refusing|declined|rejected|sided with|verified|closed (my|the|your|it)|they closed|"
                       r"froze|frozen|blocked|suspended|locked|shut|cut my|was cut|lowered|reduced|turned down|"
                       r"payment is valid|keep saying|say(s)? I must|item is accurate|applied an exclusion|payout|"
                       r"valuation|won't (offer|pay|cover|refund|reimburse|recognize|recognise|help|unblock|give|let|"
                       r"tell|say|honou?r|work with)", re.I)
_PROMISE_ONLY = re.compile(r"promis|advertis|mailer|\boffer\b|\bthe ad\b|marketing|bonus|quoted|than they said", re.I)
_TOOK = re.compile(r"charg|\btook\b|taken|debit|withdr|pulled|drained", re.I)


def _issue_words(iss: dict) -> str:
    return " ".join(x for x in (iss.get("clause"), iss.get("detail")) if x)


def _remedies_fitting(iss: dict) -> list[str]:
    """Remedies a customer could ask for about one issue (extract: the schema code; code: the words used)."""
    if iss.get("issue"):
        return list(_REMEDY_FOR[iss["issue"]])
    words = _issue_words(iss)
    out = [r for r, pat in _REMEDY_CUES if pat.search(words)]
    # Review round 15: "I can't make a claim through the app" asked for the claim to be reconsidered,
    # and "an account I closed in good standing" asked for the account to be reopened.
    if "reconsider_claim" in out and not _CLAIM_DECIDED.search(words):
        out.remove("reconsider_claim")
        if _CANT_USE.search(words) and "fix_servicing" not in out:
            out.append("fix_servicing")
    if "reopen_account" in out and _CUSTOMER_CLOSED.search(words):
        out.remove("reopen_account")
    return out


_CLAIM_DECIDED = re.compile(r"denied|refused|declined|rejected|won't (pay|cover)|not covered|paid|pay(out)?\b|settle|"
                            r"offer|valuation|excess|exclusion|underpaid|nowhere near|too low|less than", re.I)
_CANT_USE = re.compile(r"can't|cannot|won't let|doesn't work|not working|app|website|online|log in", re.I)
_CUSTOMER_CLOSED = re.compile(r"\bI closed\b|account I closed|I asked to close|closed in good standing|I had closed", re.I)


def _money_taken(issues: list[dict]) -> bool:
    for iss in issues:
        if iss.get("issue"):
            if iss["issue"] in _MONEY_ISSUES:
                return True
        elif _MONEY_TAKEN.search(_issue_words(iss)):
            return True
    return False


_CUSTOMER_KINDS = ("email", "letter", "web_form", "chat", "social_media", "follow_up")
_FIRM_KINDS = ("holding_reply", "case_note")
_HELD_OR_BLOCKED = re.compile(dict(_REMEDY_CUES)["release_payment"].pattern + "|"
                              + dict(_REMEDY_CUES)["reopen_account"].pattern, re.I)


def _money_effect_fits(iss: dict) -> bool:
    """True when the issue took money or kept the customer from it (so borrowing or a late rent payment follows)."""
    if iss.get("issue"):
        return iss["issue"] in _MONEY_ISSUES or iss["issue"] == "account_closure" or (
            iss["issue"] == "servicing_delay" and iss.get("amount") is not None)
    words = _issue_words(iss)
    # A broken promise (a bonus never credited, "the mailer promised no annual fee") took no money.
    if _PROMISE_ONLY.search(words) and not _TOOK.search(words):
        return False
    return bool(_MONEY_TAKEN.search(words) or _HELD_OR_BLOCKED.search(words))


# What each consequence needs from the issue (review round 15: "borrow money from a friend" after a
# fraudulent credit card charge, "ask a relative to help me with the paperwork" after a credit file
# error, "cancel a planned trip" over 171.50). (words the issue must use, minimum amount, card allowed)
_EFFECT_NEEDS = {
    "move money from my savings to cover my bills": (None, 100, False),
    "delay paying my rent": (None, 300, False),
    "borrow money from a friend": (None, 150, False),
    "pay a late fee to another company": (None, 40, False),
    "cancel a planned trip": (r"closed|closure|frozen|blocked|declined|froze|cannot get to my money|can't access", 600, True),
    "ask a relative to help me with the paperwork": (r"claim|form|application|applied|paperwork|documents|letters?\b", None, True),
    "chase you by phone and email several times": (r"repl|waiting|still|pending|nobody|never|delay|not been|not arrived|"
                                                   r"no answer|passed between|ownership|hasn't|haven't|weeks", None, True),
}


def _effect_fits(eff: str, iss: dict, pkind: str) -> bool:
    need = _EFFECT_NEEDS.get(eff)
    if need is None:
        return True
    words, low, card_ok = need
    text = f"{iss.get('sentence', '')} {_issue_words(iss)}"
    if pkind == "card" and not card_ok:  # a card charge raises the balance owed; it takes no cash
        return False
    if words and not re.search(words, text, re.I):
        return False
    amt = iss.get("amount")
    if low is not None and amt is not None and amt < low:
        return False
    return True


# Product-specific note lines, kept only when an issue in the file is about what the line checks.
_NOTE_IF = {
    "Requested statements for the last three months.": r"charg|statement|transaction|\bfees?\b|payment|purchase|"
                                                        r"interest|debit|balance|overdraft",
    "Checked recent transactions with the customer.": r"charg|transaction|payment|purchase|\bfees?\b|debit|withdr|"
                                                      r"\bcard\b|cash",
    "Asked the payments team for the transfer trace.": r"transfer|payment|sent|arriv|receiv|money|funds|remittance",
    "Checked the payment details with the customer.": r"transfer|payment|sent|arriv|receiv|money|funds|remittance",
    "Requested the loan payment history from servicing.": r"loan|payment|repay|balance|interest|late|debit",
    "Checked the loan balance and payment history with the customer.": r"loan|payment|repay|balance|interest|late",
}


def _note_fits(line: str, words: str) -> bool:
    pat = _NOTE_IF.get(line)
    return pat is None or re.search(pat, words, re.I) is not None


def _pick_remedy(rng: random.Random, issues: list[dict], exclude: str | None = None) -> str | None:
    """A remedy that fits the issues raised so far; a refund only when money was taken."""
    money = _money_taken(issues)
    code = not issues[0].get("issue")
    fits: list[str] = []
    for iss in issues[:1] if exclude is None else issues:
        fits += [r for r in _remedies_fitting(iss) if r not in fits and (money or r not in _MONEY_REMEDIES)]
    if exclude is not None or not fits or (code and rng.random() < 0.2):
        # "Please explain your decision" only when the firm made one (review round 14).
        decided = code and any(_DECISION.search(_issue_words(iss)) for iss in issues)
        fits += [r for r in (["apology_compensation", "explain_decision"] if decided else ["apology_compensation"])
                 if r not in fits]
    fits = [r for r in fits if r != exclude]
    return rng.choice(fits) if fits else None


# Titles only where the first name clearly reads one way; otherwise the firm writes the full name.
_NAME_TITLE = {**{n: "Mr" for n in ("Arlo", "Bram", "Cyrus", "Elio", "Gus", "Hugo", "Ivo", "Luca", "Milo", "Otto",
                                     "Vik", "Yusuf")},
               **{n: "Ms" for n in ("Bea", "Cleo", "Esme", "Farah", "Hana", "Ines", "Lena", "Mara", "Nia", "Pia",
                                     "Rhea", "Tova", "Uma", "Xia", "Zora")}}

_US_SPELL = [("authorised", "authorized"), ("recognise", "recognize"), ("credit reference agencies", "credit bureaus"),
             ("cash machine", "ATM"), ("adviser", "representative"), ("Cancelled", "Canceled"),
             ("cancelled", "canceled"), ("working days", "business days"), ("usual timescale", "usual time frame")]

_TONE = [
    "I have been a loyal customer for {years} years and I am honestly disgusted by how this has been handled.",
    "This is not the first time I have had to chase this and frankly I am running out of patience.",
    "I am really stressed about this and it has kept me up at night.",
    "I cannot believe a company of your size treats people like this.",
    "I work long shifts and I do not have time to keep calling your helpline.",
    "If this is not sorted out I will take it further.",
    "I would appreciate a proper answer this time rather than a standard letter.",
    "Please read this properly before replying.",
    "Honestly, I expected better from you.",
    "I am fed up with having to explain this again and again.",
    "I have better things to do than argue about this.",
    "I want this put right, and quickly.",
]
# Tone lines that only fit a message after the first one.
_CHASE_TONE = re.compile(r"chase|this time|before replying|again and again", re.I)
# Live chat (review round 15: "I am writing about ..." typed into a chat, and "I understand. Please go
# on." three or four times word for word). Letter phrases never go into a chat.
_LETTER_ONLY = {
    "Please read this properly before replying.",
    "I would appreciate a proper answer this time rather than a standard letter.",
    "Please reply in writing.", "I would like a written reply to this message.",
    "I have set out everything below as clearly as I can.",
    "I have attached nothing because your website would not let me upload files.",
    "I am writing this on my lunch break, so please excuse any mistakes.",
}
_CHAT_GREET = ["Hello, you are chatting with {a}. How can I help?", "Hi, I'm {a}. What can I help you with today?",
               "Welcome to {firm} chat, my name is {a}. How can I help?", "Hi there, {a} here. How can I help today?"]
_CHAT_ID_ASK = ["Before we start, can I take your full name and {pc}, please?",
                "Can I just take your name and the {pc} on the account?",
                "To check it's you, can you give me your full name and {pc}?"]
_CHAT_ID_OK = ["Thanks, that's all fine. Go ahead.", "Thank you, I've found your details. What's happened?",
               "Thanks for that. How can I help?"]
_CHAT_ACK = ["I'm sorry to hear that.", "OK, I've noted that.", "Can you tell me a bit more?", "I see. Go on.",
             "Thanks, I'm just looking at your account now.", "Right, I'm adding that to my notes.",
             "That's frustrating, I understand.", "OK. Anything else?", "Bear with me a moment."]
_CHAT_CLOSE = ["Thank you, I have passed this to our complaints team.",
               "I've raised this as a complaint for you. The complaints team will be in touch.",
               "I've logged all of that and sent it to our complaints team. You'll hear from them soon.",
               "Thanks for explaining. I've passed this to the team that handles complaints.",
               "OK, I've put this through as a complaint. Is there anything else I can help with today?"]
_CHAT_OPEN = [("I am writing about my ", ["Hi, it's about my ", "Hi. I have a problem with my ",
                                          "Hello, I need help with my "]),
              ("This is about my ", ["Hi, this is about my ", "Hi, it's about my "]),
              ("I am writing about a ", ["Hi, it's about a "]), ("I am writing about an ", ["Hi, it's about an "])]


def _chat_line(rng: random.Random, line: str, product: str) -> str:
    """A customer line as typed in a live chat: chat openers instead of letter openers."""
    for head, alts in _CHAT_OPEN:
        if line.startswith(head):
            return rng.choice(alts) + line[len(head):]
    if line.startswith("My ") and line.endswith(" is helping me write this."):
        return line.replace(" is helping me write this.", " is helping me with this chat.")
    return line


_BACKGROUND = [
    "I have held this account since {year} and never had a problem before.",
    "I noticed this when I checked my online banking at the weekend.",
    "My partner and I share the household bills, so this has caused real problems for us.",
    "I only found out when a direct debit for my rent nearly failed.",
    "I tried the chat in your app first but it just sent me round in circles.",
    "I have attached nothing because your website would not let me upload files.",
    "My balance is now {balance}, which is not what it should be.",
    "I had to borrow money from family to cover my bills this month.",
]
_NARRATIVE = [
    "I first noticed this on {d1} when I looked at my statement.",
    "I have checked my online banking every day since and nothing has changed.",
    "I have kept copies of my statements and screenshots from the app.",
    "My {relative} is helping me write this because I find these things hard to explain.",
    "I use this account for my wages and all my household bills.",
    "I have always kept my account in good order.",
    "I spoke to someone on {d1} who said they would look into it.",
    "I am writing this on my lunch break, so please excuse any mistakes.",
    "I would like a written reply to this message.",
    "My address and phone number have not changed.",
    "I have read the terms and conditions on your website.",
    "I tried to sort this out myself before making a complaint.",
    "I can provide more details if you need them.",
    "Please reply by email, as I work shifts and often cannot take calls.",
    "I have set out everything below as clearly as I can.",
    "I have not had any letter from you explaining what happened.",
    "I am not good with computers, so I have asked for help to send this.",
    "I have been a customer for a long time and I would like to stay one if this is sorted out.",
    "I looked at the help pages on your website but they did not cover my situation.",
    "I have also written down the times and dates of each call I made.",
    "I have not been able to plan my budget for this month because of this.",
    "If you need to call me, the best time is after six in the evening.",
    "I am happy to send copies of anything you need to see.",
    "Everything I have said here can be checked against your own records.",
]
_ELABORATE = [
    "I am certain about this because I checked my records carefully.",
    "I have never had a problem like this before.",
    "I only realised when I went through my statement line by line.",
    "You can see it clearly on my statement.",
    "I have the paperwork to show this.",
    "I raised this when I first saw it.",
]
_HOLDING_EXTRA = [
    "We are sorry to hear about the problems you have described.",
    "A member of our customer relations team, {staff}, is now handling your complaint.",
    "We may need to contact you for more information, and we may ask to see copies of letters or {papers} you hold.",
    "If you need us to write to you in a different way, for example in large print, please let us know.",
    "You can call us on {phone} between 8am and 8pm, Monday to Saturday.",
    "Please keep this {medium}, as you may need the reference if you contact us again.",
    "We aim to resolve complaints as quickly as we can and will keep you updated on our progress.",
    "If anything changes in the meantime, please tell us.",
]
_CALL_EXTRA = [
    "Explained the complaints process and what happens next.",
    "Customer was upset during the call; offered a call back at a better time.",
    "Customer asked for written confirmation of the complaint.",
    "Call duration {mins} minutes.",
    "Advised that the customer relations team is reviewing the complaint.",
    "Confirmed contact preferences: email.",
    "Customer asked how long the review will take; explained we will write with an update.",
]
_CALL_EXTRA_KIND = {"account": ["Checked recent transactions with the customer."],
                    "card": ["Checked recent transactions with the customer."],
                    "transfer": ["Checked the payment details with the customer."],
                    "policy": ["Confirmed the policy number and cover dates with the customer."],
                    "loan": ["Checked the loan balance and payment history with the customer."]}
_CASE_EXTRA_KIND = {"account": ["Requested statements for the last three months."],
                    "card": ["Requested statements for the last three months."],
                    "transfer": ["Asked the payments team for the transfer trace."],
                    "policy": ["Requested the policy file and the sales call recording."],
                    "loan": ["Requested the loan payment history from servicing."]}
_RECORD = {"account": "account history", "card": "card account history", "transfer": "payment history",
           "loan": "loan account history", "policy": "policy and claims history"}
_CASE_EXTRA = [
    "Checked the {record}; awaiting team leader review.",
    "Vulnerability check completed; no support needs recorded.",
    "Reviewed the call recordings from the last month.",
    "Next update to the customer due in five working days.",
    "Allocated to the investigations queue.",
]
_SAID = ["it would be sorted within five working days", "it was a system error that would be fixed",
         "there was nothing they could do", "I would need to put my complaint in writing",
         "someone would call me back the same day", "it was being looked into", "I should wait for my next statement"]
_EFFECTS = ["move money from my savings to cover my bills", "delay paying my rent", "borrow money from a friend",
            "spend most of a day on the phone", "cancel a planned trip", "pay a late fee to another company"]
# Effects that do not depend on money being taken or held back (insurance policies,
# products with no balance).
_EFFECTS_SERVICE = ["spend most of a day on the phone", "take time off work to sort it out",
                    "chase you by phone and email several times", "ask a relative to help me with the paperwork"]
_ARREARS = re.compile(r"foreclos|hardship|struggl|behind on|arrears|missed (a )?payment|late fee|repossess", re.I)
_JOBLESS = re.compile(r"lost my job|unemployed|out of work|laid off|get back on my feet", re.I)
_AT_WORK = re.compile(r"\bwork\b|lunch break|my leave", re.I)
# Lines the staff "said" that only fit products with a statement.
_SAID_STATEMENT = {"I should wait for my next statement"}
_OTHER_ACCOUNT = re.compile(r"account I (closed|didn't (ask for|request))|opened in my name|report|inquiry|"
                            r"credit check|application was denied|closed account shows", re.I)
_SERVICE_FAIL = re.compile(r"as promised|call after call|again on every call|call me back|never called", re.I)
_SYSTEM_FAULT = re.compile(r"charg|\bfees?\b|debit|payment|transfer|declin|error|twice|\bapp\b|online|log in|"
                           r"balance|interest|statement|card (was )?(blocked|stopped)|not working|outage", re.I)
# Wordings of stock lines that recurred across files (review round 17: "sorted within five working
# days", "spend most of a day on the phone", "upset during the call" in many files). The first
# entry is the original; _vary picks one, so the meaning and every fit rule stay the same.
_PHRASE_VARIANTS = {
    "it would be sorted within five working days": [
        "it would be put right within a week", "it would be fixed in three to five working days",
        "the problem would be cleared up by the end of the week", "it would all be dealt with in a few days",
        "someone would sort it out within ten working days"],
    "spend most of a day on the phone": [
        "spend hours on hold over several days", "spend a whole afternoon on the phone to you",
        "use a morning off work waiting on hold", "make call after call to get through to anyone",
        "spend my lunch breaks for a week on hold", "explain the whole thing again on every call",
        "wait on hold for over an hour more than once", "keep calling back because nobody rang me as promised"],
    "take time off work to sort it out": [
        "take an unpaid afternoon off work to deal with it", "use a day of my leave to sort it out",
        "leave work early twice to deal with this"],
    "Customer was upset during the call; offered a call back at a better time.": [
        "Customer distressed; offered a call back at a time that suits them.",
        "Customer frustrated at having to call again; call back offered.",
        "Customer became upset; agreed to call back the next day."],
    "Explained the complaints process and what happens next.": [
        "Talked the customer through the complaints process.",
        "Explained next steps and how the complaint will be handled."],
    "Customer asked for written confirmation of the complaint.": [
        "Customer wants confirmation of the complaint in writing.",
        "Customer asked us to confirm the complaint by email."],
}


def _vary(rng: random.Random, text: str) -> str:
    opts = _PHRASE_VARIANTS.get(text)
    return rng.choice([text] + opts) if opts else text
_FILLER = {
    "account": ["I use this account for my wages and my household bills.", "My salary is paid into this account."],
    "card": ["I use this card for most of my day-to-day spending.", "I have had this card for several years."],
    "loan": ["I have never missed a repayment on this loan.", "I took the loan out to consolidate older debts."],
    "policy": ["I have renewed this policy every year without a claim until now."],
    "transfer": ["I make payments like this every month without any trouble."],
    "other": [],
    "any": ["I have kept copies of everything, including screenshots.", "I can send copies of anything you need.",
            "Please reply in writing.", "Everything I have said can be checked against your own records.",
            "If you need to call me, the best time is after six in the evening.",
            "I have been a customer for many years.", "You can reach me on my mobile most afternoons.",
            "I would rather deal with this by email if possible.", "My contact details are the same as on your file.",
            "I am away for a few days next week but will check my email.",
            "I made notes of every conversation I had about this."],
}
# Each stock line has its own wordings, so one sentence is not repeated word for word across
# files (review round 16: the same contact and copies lines in most follow-ups).
_FILLER_VARIANTS = {
    "I have kept copies of everything, including screenshots.": [
        "I took screenshots at the time and still have them.",
        "I saved the emails and screenshots, so I can show you what happened.",
        "I still have the screenshots from when this happened."],
    "I can send copies of anything you need.": [
        "Tell me what you need from me and I will send it.",
        "If you need documents from me, let me know which ones.",
        "I am happy to send you whatever paperwork helps."],
    "Everything I have said can be checked against your own records.": [
        "Your own records will show what I have described.",
        "You should be able to see all of this on your system.",
        "All of this should be on your records already."],
    "If you need to call me, the best time is after six in the evening.": [
        "Evenings are the easiest time to reach me by phone.",
        "I am at work during the day, so please call after 6 if you need to.",
        "Please ring me after work if you need to speak to me."],
    "You can reach me on my mobile most afternoons.": [
        "My mobile is the best number for me.",
        "Please use my mobile number if you need to call.",
        "I usually pick up my mobile in the afternoon."],
    "I would rather deal with this by email if possible.": [
        "Email is easier for me than phone calls.",
        "Please reply by email rather than calling.",
        "Please send any reply to my email address."],
    "My contact details are the same as on your file.": [
        "My address and phone number have not changed.",
        "You have my current contact details on file."],
    "I am away for a few days next week but will check my email.": [
        "I am travelling next week but I will be checking my email.",
        "I will be out of town for a few days next week, but email still reaches me.",
        "Next week is busy for me, so email is the surest way to reach me.",
        "I may be slow to answer the phone next week; email is best."],
    # Every wording keeps "many years", so the tenure filter still drops it for short relationships.
    "I have been a customer for many years.": [
        "I have been with you for many years.",
        "I have used your services for many years without a problem.",
        "I have stayed with you for many years."],
    "I made notes of every conversation I had about this.": [
        "I wrote down the date of each call and who I spoke to.",
        "I have a note of every call, with dates.",
        "I kept a log of my calls to you."],
}
_FOLLOW_UP_OPEN = ["I am following up because this is still not sorted out.",
                   "I am writing again because nothing has changed.",
                   "This is a follow-up, as the problem is still there.",
                   "Nothing has been fixed yet, so I am getting in touch again.",
                   "I still have not had this put right, so I am writing again.",
                   "I am getting back to you because the problem has not gone away.",
                   "Sorry to write again, but this is still not fixed.",
                   "Nobody has come back to me with an answer yet, so here I am again."]
# Marks the issue just raised as the main reason (review round 16, 0389: "The main reason for my
# complaint is that a hard pull ..." repeated the issue as a broken slot fill).
_MAIN_REASON = ["This is the main reason for my complaint.", "That is the main reason I am complaining.",
                "Of everything here, this is the main reason I am unhappy.",
                "Please treat this as the main reason for my complaint.",
                "This is the main reason I got in touch."]
# US files use US wording (review round 16: "rang your helpline", "sorted", "adviser" and
# "direct debit" in US files). Applied to the whole US file, after gold is fixed; every mapping
# is idempotent and leaves gold strings unchanged (check() confirms grounding).
_US_WORDS = [(r"\bI rang your helpline\b", "I called your customer service line"), (r"\brang\b", "called"),
             (r"\brung\b", "called"), (r"\bring me\b", "call me"), (r"\bhelpline\b", "customer service line"),
             (r"\bsorted out\b", "resolved"), (r"\bsorted\b", "resolved"),
             (r"\badvisers\b", "representatives"), (r"\badviser\b", "representative"),
             (r"\bdirect debit\b", "autopay"), (r"\bcurrent account\b", "checking account"),
             (r"\brepayments\b", "payments"), (r"\brepayment\b", "payment"), (r"\bneighbour\b", "neighbor"),
             (r"\bcheques?\b", "check"), (r"\bpostcode\b", "ZIP code"), (r"\bfortnight\b", "two weeks"),
             (r"\bwhilst\b", "while"), (r"\bapologis", "apologiz"), (r"\borganis", "organiz"),
             (r"\brecognis", "recogniz"), (r"\brealis", "realiz"), (r"\bcolour", "color"), (r"\bfavour", "favor"),
             (r"\bcentre\b", "center"), (r"\benquiry\b", "inquiry"), (r"\benquiries\b", "inquiries"),
             (r"\bprogramme\b", "program"), (r"\blicence\b", "license"), (r"\bbehaviour", "behavior"),
             (r"\btravelling\b", "traveling"), (r"\bcancelled\b", "canceled"), (r"\bmy mobile\b", "my cell phone"),
             (r"\bmobile number\b", "cell number"),
             # Review round 20 (0040, 2348): British impact wording in US files.
             (r"\bon the phone to you\b", "on the phone with you"), (r"\ba day of my leave\b", "a vacation day"),
             # Review round 22 (0849): a UK vulnerability note in a US case file.
             (r"\bVulnerability check completed; no support needs recorded\b",
              "Asked about accommodation needs; none requested")]
_US_WORDS_RE = [(re.compile(a, re.I), b) for a, b in _US_WORDS]


def _us_words(text: str) -> str:
    def sub(b):
        return lambda m: b[0].upper() + b[1:] if m.group(0)[0].isupper() else b
    for rx, b in _US_WORDS_RE:
        text = rx.sub(sub(b), text)
    return text


_RELATIVES = ["daughter", "son", "partner", "sister", "brother", "neighbour"]
_FOOTER = ("This email and any attachments are confidential and intended only for the named recipient. "
           "If you have received it in error, please tell the sender and delete it.")
_FIRMS = {"US": ["Exampleford Bank", "Demoridge Card Services", "Sampleton National Bank"],
          "UK": ["Exampleford Bank plc", "Demoshire Building Society", "Sampleton Bank UK"]}
# Firms that sell each product family; a file with more than one product goes to a bank.
_US_BANKS = ["Exampleford Bank", "Sampleton National Bank"]
_UK_BANKS = ["Exampleford Bank plc", "Demoshire Building Society", "Sampleton Bank UK"]
_FIRMS_BY_PARENT = {
    "Credit card": _US_BANKS + ["Demoridge Card Services"], "Prepaid card": ["Demoridge Card Services", "Exampleford Bank"],
    "Checking or savings account": _US_BANKS + ["Demoridge Savings Bank"],
    "Mortgage": ["Exampleford Home Lending", "Sampleton Mortgage Company", "Exampleford Bank"],
    "Student loan": ["Demoridge Student Loan Servicing", "Sampleton Education Finance"],
    "Vehicle loan or lease": ["Exampleford Auto Finance", "Sampleton Motor Credit"],
    "Payday loan, title loan, personal loan, or advance loan": ["Demoridge Lending", "Sampleton Consumer Finance"],
    "Money transfer, virtual currency, or money service": ["Exampleford Money Transfer", "Demoridge Pay"],
    "Debt collection": ["Sampleton Recovery Services", "Demoridge Collections"],
    "Credit reporting or other personal consumer reports": ["Exampleford Credit Information Services",
                                                            "Sampleton Consumer Reporting"],
    "Debt or credit management": ["Demoridge Debt Relief", "Sampleton Credit Solutions"],
    "E-money (issuing/ distributing/redeeming)": ["Demoshire Payments Ltd", "Sampleton Money Ltd"],
    "Money remittance": ["Sampleton Money Transfer Ltd", "Demoshire Payments Ltd"],
}
_UK_INSURERS = ["Exampleford Insurance Ltd", "Sampleton General Insurance plc", "Demoshire Insurance Services"]


def _firm_for(rng: random.Random, locale: str, parents: list[str], pkind: str) -> str:
    """A firm that sells the products in the file (no card company running student loans)."""
    if not parents:  # extract items: cards, bank accounts and personal loans
        return rng.choice(_FIRMS[locale] if pkind == "card" else (_US_BANKS if locale == "US" else _UK_BANKS))
    if len(set(parents)) > 1:
        return rng.choice(_US_BANKS if locale == "US" else _UK_BANKS)
    main = parents[0]
    if main in _FIRMS_BY_PARENT:
        return rng.choice(_FIRMS_BY_PARENT[main])
    if "Insurance" in main:
        return rng.choice(_UK_INSURERS)
    return rng.choice(_UK_BANKS)


# Longest plausible customer relationship, in years, per product family (review round 14: "a loyal
# customer for 21 years" of a debt relief firm that has just taken its enrolment fee). 0: no
# relationship at all (a collector, a credit bureau), so no tenure line.
_TENURE_MAX = {
    "Debt or credit management": 0, "Debt collection": 0, "Credit reporting or other personal consumer reports": 0,
    "Payday loan, title loan, personal loan, or advance loan": 3, "Vehicle loan or lease": 5, "Prepaid card": 5,
    "Money transfer, virtual currency, or money service": 7, "Student loan": 12, "Mortgage": 25, "Credit card": 18,
    "Checking or savings account": 30, "E-money (issuing/ distributing/redeeming)": 6, "Money remittance": 8,
    "Credit transfer - FPS": 25, "Credit transfer - International": 25, "Overdrafts": 25,
    "Personal Current Account": 30, "Debit cards/cash cards": 25, "ATM withdrawals": 25, "Packaged accounts": 20,
}
_TENURE_PRODUCT = {"personal loan": 4, "Secured credit card": 3, "student credit card": 4, "prepaid debit card": 5}
# Cues that say the relationship has only just started (an application, an enrolment, a new card).
_NEW_RELATIONSHIP = re.compile(r"application|applied|\bapproved\b|enrol|enroll|sign-up|signed up|new account bonus|"
                               r"never came|never arrived|won't activate|can't activate|my new|preapproved|mailer|"
                               r"promo|the ad\b|advertis|marketing|account switch|never funded|never sent the money|"
                               r"money never came|identity verification|verify|dealer|in my name|didn't apply|"
                               r"I never opened|didn't ask for|didn't request", re.I)
# Filler and tone lines that state or imply a long relationship.
_TENURE_LINE = re.compile(r"loyal customer|several years|many years|long time|since \{year\}|renewed this policy every year|"
                          r"never missed a repayment|without any trouble|always kept my account", re.I)


def _tenure_max(parents: list[str], product: str, issues: list[dict]) -> int:
    """Years the customer can have been with the firm for this product and these issues."""
    caps = [_TENURE_MAX.get(p, 15 if "Insurance" in p else 25) for p in parents]
    caps.append(_TENURE_PRODUCT.get(product, 30))
    words = " ".join(_issue_words(iss) + " " + iss.get("sentence", "") for iss in issues)
    if _NEW_RELATIONSHIP.search(words):
        caps.append(1)
    return min(caps)


def _loc_text(text: str, locale: str) -> str:
    if locale == "US":
        for a, b in _US_SPELL:
            text = text.replace(a, b)
    return text


def _money(value: float, locale: str, rng: random.Random) -> str:
    cur = "USD" if locale == "US" else "GBP"
    return fmt_amount(value, cur, 0 if rng.random() < 0.85 else 1)


def _fdate(rng: random.Random, d: _dt.date, locale: str) -> str:
    # Customers and complaint handlers write dates the local way, never as ISO (no "21 Feb 2026" in a US file).
    return fmt_date(d, rng.choice(["uk", "short"] if locale == "UK" else ["us", "long"]))


def _sentence_case(s: str) -> str:
    return s[0].upper() + s[1:]


# -------------------------------------------------------------- the case model

def _issue_count(rng: random.Random) -> int:
    return rng.choices([1, 2, 3, 4, 5], weights=[32, 31, 23, 11, 3])[0]


def _extract_issues(rng: random.Random, locale: str, merchant: str, k: int, pkind: str) -> list[dict]:
    fit = {kind: [t for t in _ISSUES[kind] if _tmpl_fits(t[0], pkind)] for kind in sorted(_ISSUES)}
    kinds = rng.sample([kd for kd in sorted(fit) if fit[kd]], k)
    out = []
    for kind in kinds:
        tmpl, rangev = rng.choice(fit[kind])
        amt = round(rng.uniform(*rangev), 2) if rangev else None
        out.append({"issue": kind, "tmpl": tmpl, "amount": amt, "merchant": rng.choice(_MERCHANTS) if
                    rng.random() < 0.4 else merchant})
    return out


def _cue_sentence(rng: random.Random, cue: str, first: bool = False) -> str:
    cue = cue.strip().rstrip(".")
    frame = "{C}." if first else rng.choice(["{C}.", "{C}.", "{C}.", "On top of that, {c}.", "Also, {c}."])
    keep_case = cue.startswith(("I ", "I'", "I’"))
    return frame.replace("{C}", _sentence_case(cue)).replace("{c}", cue if keep_case else cue[0].lower() + cue[1:])


def _clause(cue: str) -> str:
    cue = cue.strip().rstrip(".")
    return cue if cue.startswith(("I ", "I'", "I\u2019")) else cue[0].lower() + cue[1:]


# Second products a customer plausibly raises in the same file (named in the packet).
_RELATED = {
    "Credit card": ["Credit reporting or other personal consumer reports", "Debt collection"],
    "Checking or savings account": ["Credit card", "Money transfer, virtual currency, or money service"],
    "Mortgage": ["Credit reporting or other personal consumer reports"],
    "Student loan": ["Credit reporting or other personal consumer reports", "Debt collection"],
    "Vehicle loan or lease": ["Debt collection", "Credit reporting or other personal consumer reports"],
    "Payday loan, title loan, personal loan, or advance loan": ["Debt collection"],
    "Personal Current Account": ["Debit cards/cash cards", "Overdrafts", "Credit transfer - FPS"],
    "Debit cards/cash cards": ["Personal Current Account", "ATM withdrawals"],
    "Overdrafts": ["Personal Current Account"],
    "Packaged accounts": ["Personal Current Account", "Travel Insurance"],
    "Credit transfer - FPS": ["Personal Current Account"],
}


# Cue stances that cannot sit together about one product (review round 14: "I didn't apply for
# this card" beside a promised limit and an uncredited sign-up bonus). A text in the first class
# rules out any other text of the same product in the second class; the first class wins when a
# text matches both ("they approved an application despite the alert" is not the customer's own).
_EXCLUDE = [
    ("not_mine", re.compile(r"didn't apply for this|never applied|card I never had|account I never opened|didn't ask for|"
                            r"didn't request|never contacted|loan I never|loan I didn't take|in my name|despite my freeze|"
                            r"even though my credit was frozen|with my credit frozen|freeze didn't stop|despite the alert|"
                            r"opened credit even|fraudster opened", re.I),
     re.compile(r"my application|application was|\bapproved\b|preapproved|promised|mailer|bonus|promo|\boffer|"
                r"advertis|rewards|limit than|switched to|I asked to close|wasn't told about|my new card|card never came|"
                r"paid on time|my payment|autopay|minimum|hardship|lower payments|payment plan|interest rate|"
                r"annual fee|terms|travel|same order|same purchase|item never arrived|signed up for a trial|"
                r"I signed up", re.I)),
    ("debt_denied", re.compile(r"debt isn't mine|isn't mine|I didn't take|never took", re.I),
     re.compile(r"paid this off|I already paid|the amount they want is wrong|amount I owed|about my debt", re.I)),
    ("paid_off", re.compile(r"paid off|payoff", re.I),
     re.compile(r"can't keep up|can't afford|can't make the minimum|lost my job|hardship|more time|lower payment|"
                r"payment plan|rolling the loan over|defer a payment", re.I)),
    ("no_card", re.compile(r"card never came|card never arrived|prepaid card never arrived|won't activate|"
                           r"can't activate|still waiting for my new debit card", re.I),
     re.compile(r"keeps getting declined|stopped working|at the till|at stores|charged twice|same purchase|same order|"
                r"withdraw my own cash|charge on my", re.I)),
    # Review round 17: one account state per product. A declined application means there is no
    # account to close, log in to or send money from; a closed account has no working app.
    # Review round 20 (0081): a refused current account application beside an emptied account,
    # standing orders and fees on that account.
    ("declined", re.compile(r"application was declined|declined my application|refused my application", re.I),
     re.compile(r"closed my account|account is terminated|after closure|shut my wallet|kept my balance|log in|"
                r"top up|send money|balance won't load|account is locked|verify again|emptied my account|scammed|"
                r"payments were not mine|took a fee|updated my address|sorted in a few|banking app", re.I)),
    # One transfer is held for one reason (review round 20, 1985: held for identity checks, then
    # "pending for hours" because the system was down).
    ("held_for_checks", re.compile(r"while they verified|more ID before releasing", re.I),
     re.compile(r"system was down|pending for hours|IT problem", re.I)),
    ("closed", re.compile(r"closed my account|account is terminated|after closure|shut my wallet", re.I),
     re.compile(r"log in|top up|send money|balance won't load|account is locked|verify again|keeps freezing", re.I)),
    # An income share agreement is not a loan: no servicer, forgiveness, deferment, school or credit pull.
    ("isa", re.compile(r"income share|my agreement ends|counting income they shouldn't|pause payments while I'm unemployed",
                       re.I),
     re.compile(r"\bloans?\b|forgiv|income-driven|repayment plan|forbearance|deferment|default|servicer|disburs|"
                r"semester|cosigner|transcript|school|ran my credit|checked my credit|lower payment|\bcount\b", re.I)),
    # One claim has one outcome: refused (for one stated reason) or settled with an offer or part payment.
    ("claim_refused", re.compile(r"refused my claim|rejected my \w+ claim", re.I),
     re.compile(r"offer won't|only paid for part|paid for part", re.I)),
    ("refused_nondisclosure", re.compile(r"didn't disclose", re.I), re.compile(r"wear and tear", re.I)),
    ("cancelled_policy", re.compile(r"even though I cancelled", re.I),
     re.compile(r"claim|offer won't|paid for part|stolen items|extension|listed building|filled in the form", re.I)),
]

# Student loan wording by label (review round 17: income share wording and a credit pull on a
# "federal student loan"). An income share agreement is its own product; credit pulls, quoted
# rates, cosigners and school lenders belong to private loans.
_SL_ISA = {"CFPB-SL-008"}
_SL_PRIVATE = {"CFPB-SL-004", "CFPB-SL-006", "CFPB-SL-009"}


def _student_product(rng: random.Random, codes: set[str]) -> str:
    if codes & _SL_ISA:
        return "income share agreement"
    if codes & _SL_PRIVATE:
        return rng.choice(["student loan", "private student loan"])
    return rng.choice(["student loan", "federal student loan"])


def _clashes(text: str, others: list[str]) -> bool:
    """True when text cannot be said in the same complaint as any of others (same product)."""
    for _, first, second in _EXCLUDE:
        a = bool(first.search(text))
        b = not a and bool(second.search(text))
        for o in others:
            oa = bool(first.search(o))
            ob = not oa and bool(second.search(o))
            if (a and ob) or (b and oa):
                return True
    return False


def _code_issues(rng: random.Random, locale: str, k: int) -> tuple[list[dict], str, str]:
    """Labels for a code item; redrawn until no two cues about one product contradict each other."""
    for _ in range(60):
        got = _code_issues_once(rng, locale, k)
        if got is not None:
            return got
    raise AssertionError("no consistent issue set")


def _code_issues_once(rng: random.Random, locale: str, k: int) -> tuple[list[dict], str, str] | None:
    """Labels for a code item: one product, and a second one only when the customer names it."""
    parents = _CFPB_PARENTS if locale == "US" else _FCA_PARENTS
    words_of = _CFPB_PRODUCT_WORDS if locale == "US" else _FCA_PRODUCT_WORDS
    if locale == "US":
        main = rng.choice(sorted(parents))
    else:
        group = _FCA_BANKING if rng.random() < 0.6 else _FCA_INSURANCE
        roomy = [p for p in group if len(parents[p]) >= min(k, 3) or p in _RELATED]
        main = rng.choice(roomy or group)
    labs = rng.sample(sorted(parents[main], key=lambda x: x["code"]), min(k, len(parents[main])))
    prods = [main] * len(labs)
    if len(labs) < k or (len(labs) > 1 and rng.random() < 0.15):
        rel = [p for p in _RELATED.get(main, []) if p in parents]
        if rel:
            other = rng.choice(rel)
            extra = rng.sample(sorted(parents[other], key=lambda x: x["code"]), min(max(1, k - len(labs)), len(parents[other])))
            labs += extra
            prods += [other] * len(extra)
    product = (_student_product(rng, {lab["code"] for lab in labs}) if main == "Student loan"
               else rng.choice(words_of[main]))
    out = []
    said: dict[str, list[str]] = {}  # cues and details used so far, per product
    for n, (lab, par) in enumerate(zip(labs, prods)):
        mine = said.setdefault(par, [])
        # "Pending for hours" cannot describe a payment the customer already called about days before
        # (review round 21, 1770).
        fits = [x for x in lab["cues"] if not _clashes(x, mine) and "pending for hours" not in x]
        if not fits:
            return None
        cue = rng.choice(fits)
        mine.append(cue)
        other_word = None if par == main else rng.choice(words_of[par])
        # One cue per code (review round 20, draw 10: a second cue of the same code tells a different
        # story, "only gave back half" beside "won't refund me", "discharged" beside "paid off").
        detail = None
        out.append({"code": lab["code"], "sentence": _loc_text(_cue_sentence(rng, cue, n == 0), locale), "amount": None,
                    "issue": None, "clause": _loc_text(_clause(cue), locale), "other_product": other_word,
                    "detail": detail, "parent": par, "main_parent": main})
    return _fit_product(out, product, main)


# One product story per file (review round 19, b-code reviewer AE): a store card has no balance
# transfer, sign-up bonus or rewards, and a lease is not a loan (0269: an "auto lease" with a
# "paid off auto loan", a dealer rate change and a denied preapproval).
_GENERAL_CARD = re.compile(r"balance transfer|sign-up bonus|bonus|promo|rewards|points", re.I)
_LOAN_ONLY = re.compile(r"\bloan\b|interest rate|preapprov|paid off|payoff|financing|my car payment|"
                        r"repossess|took the car|took my car|car was taken|sold my car|title", re.I)
_LEASE_ONLY = re.compile(r"\blease\b", re.I)
_NOT_SAVINGS = re.compile(r"\bcard\b|debit|overdraft|\bchecks?\b|ATM|recurring charge|reordered|NSF|"
                          r"returned the payment|report|bureau|alert|freeze|identity service", re.I)


def _fit_product(out: list[dict], product: str, main: str) -> tuple[list[dict], str, str] | None:
    words = " ".join(f"{iss['clause']} {iss.get('detail') or ''}" for iss in out if iss["parent"] == main)
    if product == "store credit card" and _GENERAL_CARD.search(words):
        product = "credit card"
    if "savings" in product.lower() and _NOT_SAVINGS.search(words):
        product = "checking account"   # review round 21 (2061): a card payment posted twice on a savings account
    if main == "Vehicle loan or lease":
        lease, loan = bool(_LEASE_ONLY.search(words)), bool(_LOAN_ONLY.search(words))
        if lease and loan:
            return None   # redraw: a lease story and a loan story in one file
        if lease:
            product = "auto lease"
        elif product == "auto lease" and loan:
            product = "auto loan"
    return out, product, _PARENT_KIND[main]


def _channel_of(kind: str) -> str:
    return {"email": "email", "letter": "letter", "web_form": "web_form", "chat": "chat",
            "social_media": "social_media", "call_note": "phone", "holding_reply": None, "case_note": None}[kind]


def _plan_docs(rng: random.Random) -> list[str]:
    """Document kinds in order; the first is always a customer-authored first contact."""
    first = rng.choices(["email", "letter", "web_form", "chat", "social_media"], weights=[34, 22, 20, 14, 10])[0]
    n = rng.choices([2, 3, 4, 5], weights=[12, 30, 33, 25])[0]
    later = []
    for _ in range(n - 1):
        later.append(rng.choices(["follow_up", "call_note", "holding_reply", "case_note"],
                                 weights=[38, 26, 24, 12])[0])
    if later.count("holding_reply") > 1:
        later = [x if x != "holding_reply" or i == later.index("holding_reply") else "follow_up"
                 for i, x in enumerate(later)]
    return [first] + later


def _make(rng: random.Random, mode: str) -> dict:
    """Build one complaint file. mode: "extract", "us" or "uk"."""
    locale = {"us": "US", "uk": "UK"}.get(mode) or ("US" if rng.random() < 0.55 else "UK")
    cust = person(rng)
    # The firm writes "Mr/Ms <surname>" only when the first name reads one way, else the full name.
    title = _NAME_TITLE.get(cust["first"])
    if title and locale == "US":
        title += "."
    last4 = f"{rng.randint(0, 9999):04d}"
    merchant = rng.choice(_MERCHANTS)
    k = _issue_count(rng)
    if mode == "extract":
        product, pkind = rng.choice(_EXTRACT_PRODUCTS[locale])
        issues = _extract_issues(rng, locale, merchant, k, pkind)
    else:
        issues, product, pkind = _code_issues(rng, locale, k)
    firm = _firm_for(rng, locale, [iss["parent"] for iss in issues if iss.get("parent")], pkind)
    if product == "income share agreement" and len({iss.get("parent") for iss in issues}) == 1:
        firm = "Sampleton Education Finance"  # an ISA provider, not a loan servicer
    elif product == "federal student loan" and len({iss.get("parent") for iss in issues}) == 1:
        firm = "Demoridge Student Loan Servicing"
    dear = f"Dear {title} {cust['last']}," if title and rng.random() < 0.7 else f"Dear {cust['full']},"
    cust_email = email_addr(rng, cust)
    home = us_address(rng) if locale == "US" else uk_address(rng)
    # One number per customer, with an area code of the customer's state (review round 14).
    cust_phone = phone_for_state(rng, home["state"]) if locale == "US" else f"07700 900{rng.randint(100, 999)}"
    relative = rng.choice(_RELATIVES)
    kinds = _plan_docs(rng)
    n = len(kinds)
    noise: list[str] = []

    # Dates: first contact, then each later document a few days on.
    d0 = _BASE + _dt.timedelta(days=rng.randint(0, 300))
    event = d0 - _dt.timedelta(days=rng.randint(8, 40))
    noticed = event + _dt.timedelta(days=rng.randint(0, 4))
    early_call = noticed + _dt.timedelta(days=rng.randint(1, max(1, (d0 - noticed).days - 1)))
    dates = [d0]
    for i in range(1, n):
        # The post room logs a letter within a few business days, and nothing chases or answers it
        # before then (review round 22, b-code 0849 and 0275: a chaser before the post-room log).
        nxt = dates[-1] + _dt.timedelta(days=rng.randint(5, 11) if kinds[i - 1] == "letter" else rng.randint(1, 9))
        # The firm writes and files notes on business days only (review round 19, b-code reviewer
        # AE: a holding reply on a Sunday, a case note on Easter Sunday); customers write any day.
        if kinds[i] in _FIRM_KINDS:
            nxt = next_business_day(nxt, locale)
        dates.append(nxt)

    # Which document first raises each issue: most in the first contact, some later
    # (only in customer follow-ups or call notes).
    raise_docs = [i for i, kd in enumerate(kinds) if i > 0 and kd in ("follow_up", "call_note")]
    for j, iss in enumerate(issues):
        iss["doc"] = 0 if (j == 0 or not raise_docs or rng.random() < 0.72) else rng.choice(raise_docs)
        if mode == "extract":
            amt_txt = _money(iss["amount"], locale, rng) if iss["amount"] is not None else ""
            back = rng.randint(0, 3)
            # The closure ends the account, so it is the latest event (review round 22, 0127).
            ev_d = event if iss["issue"] == "account_closure" else event - _dt.timedelta(days=back)
            ev_date = _fdate(rng, ev_d, locale)
            iss["date"] = ev_d
            iss["sentence"] = _loc_text(iss["tmpl"].format(amt=amt_txt, merchant=iss["merchant"], date=ev_date), locale)
            iss["amount_doc"] = iss["doc"] if iss["amount"] is not None else None
            iss["amount_text"] = amt_txt
    # Order issues by document, keeping order within a document.
    issues.sort(key=lambda x: x["doc"])

    # Primary cause (UK code subtask): stated by the customer in some multi-issue files.
    primary = 0
    primary_stmt = None
    if len(issues) > 1 and rng.random() < 0.55:
        primary = rng.randrange(len(issues))
        primary_stmt = primary
    # Remedy: one that fits the first issue, and a refund only when money was taken.
    remedy = _pick_remedy(rng, [iss for iss in issues if iss["doc"] == 0])
    remedy_doc: int | None = 0
    if rng.random() < 0.08:
        remedy, remedy_doc = UNKNOWN, None
    cust_followups = [i for i, kd in enumerate(kinds) if kd == "follow_up"]
    remedy_change = None
    if remedy != UNKNOWN and cust_followups and rng.random() < 0.3:
        fdoc = rng.choice(cust_followups)
        new = _pick_remedy(rng, [iss for iss in issues if iss["doc"] <= fdoc], exclude=remedy)
        if new:
            remedy_change = (fdoc, remedy, new)

    # Account number: stated in the first contact mostly, sometimes later (a customer
    # follow-up or a call note), sometimes never.
    last4_doc: int | None = 0
    later_last4 = [i for i, kd in enumerate(kinds) if kd in ("follow_up", "call_note")]
    roll = rng.random()
    if roll < 0.09 or pkind == "none":
        last4_doc = None
    elif roll < 0.2 and later_last4:
        last4_doc = rng.choice(later_last4)
    # Corrections (customer_correction_wins): an amount, else the account number.
    correction = None
    if cust_followups and rng.random() < 0.3:
        later_fu = [i for i in cust_followups]
        amt_issues = [j for j, iss in enumerate(issues) if mode == "extract" and iss.get("amount") is not None
                      and any(f > iss["doc"] for f in later_fu)]
        if amt_issues:
            j = rng.choice(amt_issues)
            fdoc = rng.choice([f for f in later_fu if f > issues[j]["doc"]])
            old = issues[j]["amount"]
            new = round(old + rng.choice([-1, 1]) * rng.uniform(1, max(2, old * 0.3)), 2)
            if new <= 0 or money_str(new) == money_str(old):
                new = round(old + 10, 2)
            correction = ("amount", j, fdoc, old, new)
        elif last4_doc is not None and kinds[last4_doc] != "call_note" and any(f > last4_doc for f in later_fu):
            fdoc = rng.choice([f for f in later_fu if f > last4_doc])
            wrong = last4[:2] + last4[3] + last4[2] if last4[2] != last4[3] else last4[:3] + str((int(last4[3]) + 1) % 10)
            correction = ("last4", None, fdoc, wrong, last4)
    if correction:
        noise.append("correction")
    if remedy_change:
        noise.append("changed_request")

    # Firm reference: given in the holding reply, a call note or a case note.
    ref = (f"CMP-{d0.year}-{rng.randint(100000, 999999)}" if locale == "US"
           else f"CR/{rng.randint(1000000, 9999999)}")
    ref_docs = [i for i, kd in enumerate(kinds) if kd in ("holding_reply", "case_note") or
                (kd == "call_note" and rng.random() < 0.5)]
    ref_doc = ref_docs[0] if ref_docs else None

    # Product: usually in the first contact. Only an extraction file may leave it out: a coding file
    # without it can leave the code's product family unsupported by the packet (F528, b-code 0269).
    # The draw is kept for code files so every other file stays as built.
    product_doc: int | None = 0
    if rng.random() < 0.04 and mode == "extract":
        product_doc = None
    # Set when the first email's subject names the product, which states it even when the
    # body leaves it out (F527, b-extract 0269).
    subject_names_product = False

    staff = person(rng)
    # One name per role in a file: the handler shares neither name with the customer (review round 16).
    while staff["last"] == cust["last"] or staff["first"] == cust["first"]:
        staff = person(rng)
    # Where the customer saw the problem: a debt relief fee shows on a bank statement, not a credit report.
    main_parent = issues[0].get("main_parent")
    where = _WHERE_PARENT.get(main_parent, _WHERE[pkind])
    tenure = _tenure_max([main_parent] if main_parent else [], product, issues)
    years = rng.randint(min(3, tenure), max(min(3, tenure), tenure)) if tenure >= 5 else 0
    balance_val = round(rng.uniform(40, 5200), 2)
    tone_heavy = rng.random() < 0.35
    verbosity = rng.choices([1, 2, 4, 5, 8], weights=[6, 16, 30, 28, 20])[0]
    firm_phone = phone_us(rng) if locale == "US" else f"0808 157 0{rng.randint(100, 999)}"

    said_pool = [x for x in _SAID if pkind in ("account", "card", "loan") or x not in _SAID_STATEMENT]
    # "A system error that would be fixed" fits a charge, payment or service fault, not a mis-sale
    # or a decision (review round 22, b-code 2192: said of duplicate card protection cover).
    if not any(_SYSTEM_FAULT.search(f"{iss.get('sentence', '')} {_issue_words(iss)}") for iss in issues):
        said_pool = [x for x in said_pool if "system error" not in x]
    # An extraction file with no poor_service issue carries no service failure the gold would have to
    # code: no broken callback promise, no "call after call" (review round 22, b-extract 0127, debatable gold).
    no_service = mode == "extract" and not any(iss.get("issue") == "poor_service" for iss in issues)
    if no_service:
        said_pool = [x for x in said_pool if "call me back" not in x]
    said =[_loc_text(_vary(rng, x), locale) for x in rng.sample(said_pool, len(said_pool))]
    # Money effects (borrowing, a late rent payment) only follow an issue that took or held back money.
    money_effects = rng.sample(_EFFECTS, len(_EFFECTS)) if pkind in ("account", "card", "loan", "transfer") else []
    service_effects = rng.sample(_EFFECTS_SERVICE, len(_EFFECTS_SERVICE))
    # One impact line per file, and none about time off work for a customer who has lost their job
    # (review round 20: three stacked impact lines in 0435; "lost my job" then "take time off work" in 0573).
    effect_used: list[str] = []
    jobless = any(_JOBLESS.search(_issue_words(iss) + " " + iss.get("sentence", "")) for iss in issues)
    if jobless:
        service_effects = [e for e in service_effects if not _AT_WORK.search(e)]
    filler =[_loc_text(x, locale) for x in rng.sample(_FILLER[pkind if pkind in _FILLER else "other"] + _FILLER["any"],
                                                        len(_FILLER[pkind if pkind in _FILLER else "other"] + _FILLER["any"]))]
    filler = [rng.choice([x] + [_loc_text(v, locale) for v in _FILLER_VARIANTS[x]]) if x in _FILLER_VARIANTS else x
              for x in filler]
    # "Never missed a repayment" cannot sit beside arrears or foreclosure (review round 16, 1419).
    if any(_ARREARS.search(_issue_words(iss)) for iss in issues):
        filler = [x for x in filler if "never missed" not in x]
    if jobless:
        filler = [x for x in filler if not _AT_WORK.search(x)]
    # A savings account takes no salary or bills (review round 21, b-extract 1276: the print showed none).
    # Every issue about other accounts or reports: the letter does not name an everyday account the
    # salary goes into (review round 22, b-code 0849: two report stories on an open checking account).
    other_accounts = mode != "extract" and pkind == "account" and all(
        _OTHER_ACCOUNT.search(f"{iss.get('sentence', '')} {_issue_words(iss)}") for iss in issues)
    if "sav" in product.lower() or other_accounts:
        filler = [x for x in filler if not re.search(r"salary|wages", x, re.I)]
    tone =rng.sample(_TONE, len(_TONE))
    if tenure < 5:  # a new, short or no relationship: nothing about years with the firm
        filler = [x for x in filler if not _TENURE_LINE.search(x)]
    if years < 5:
        tone = [x for x in tone if "{years}" not in x]
    said_used = [0]
    cust_docs = [m for m, kd2 in enumerate(kinds) if kd2 in ("email", "letter", "web_form", "social_media", "follow_up")]
    helper_doc = rng.choice(cust_docs) if cust_docs and rng.random() < 0.2 else None

    def narrative(k: int) -> list[str]:
        picks = rng.sample(_NARRATIVE, min(k, len(_NARRATIVE)))
        return [_loc_text(x.format(d1=_fdate(rng, d0 - _dt.timedelta(days=rng.randint(1, 20)), locale),
                                   relative=rng.choice(_RELATIVES)), locale) for x in picks]

    def paragraphs(sentences: list[str]) -> str:
        out, cur = [], []
        for x in sentences:
            cur.append(x)
            if len(cur) >= rng.randint(2, 4):
                out.append(" ".join(cur))
                cur = []
        if cur:
            out.append(" ".join(cur))
        return "\n\n".join(out)
    if tone_heavy:
        noise.append("tone")

    docs: list[Doc] = []
    contacts: list[dict] = []
    used_notes: set[str] = set()
    file_words = " ".join(f"{iss.get('sentence', '')} {iss.get('detail') or ''}" for iss in issues)

    for i, kd in enumerate(kinds):
        d = dates[i]
        body_date = _fdate(rng, d, locale)
        here = [j for j, iss in enumerate(issues) if iss["doc"] == i]
        lines: list[str] = []
        protect: list[str] = []
        if kd in ("email", "letter", "web_form", "chat", "social_media", "follow_up"):
            # Customer-authored text.
            if i > 0:
                # "My complaint of <date>" is the first contact; "no answer since" the last message the customer sent.
                prev = max(m for m in range(i) if kinds[m] in _CUSTOMER_KINDS)
                lines.append(rng.choice([
                    f"I am writing again about my complaint of {_fdate(rng, dates[0], locale)}.",
                    f"I have had no proper answer since {_fdate(rng, dates[prev], locale)}, so I am writing again.",
                    rng.choice(_FOLLOW_UP_OPEN)]))
            if product_doc == i:
                art = "an" if product[0].lower() in "aeiou" else "a"
                if pkind == "transfer":
                    lines.append(f"I am writing about {art} {product} I made with {firm}.")
                elif pkind == "none":
                    lines.append(f"I am writing about my {product}.")
                elif other_accounts:
                    lines.append(rng.choice([f"I am writing about accounts and reports in my name with {firm}.",
                                             f"This is about how {firm} has handled accounts in my name."]))
                else:
                    lines.append(rng.choice([f"I am writing about my {product}.",
                                             f"This is about my {product} with {firm}."]))
                protect.append(product)
            if last4_doc == i:
                wrong_first = correction and correction[0] == "last4"
                shown = correction[3] if wrong_first else last4
                lines.append(rng.choice(_ID_TEXT.get(pkind, _ID_TEXT["account"])).format(x=shown))
                protect.append(shown)
            if i == 0:
                seen_line = _noticed_line(rng, issues[0], where, _fdate(rng, noticed, locale))
                if seen_line:
                    lines.append(seen_line)
                if rng.random() < 0.6 and (d0 - noticed).days >= 2:
                    lines.append(rng.choice(["I phoned you on {d} and was told {s}.", "When I called on {d}, I was told {s}.",
                                             "I rang your helpline on {d}. They said {s}."]).format(
                        d=_fdate(rng, early_call, locale), s=said.pop()))
                    said_used[0] += 1
            for j in here:
                iss = issues[j]
                if iss.get("other_product"):
                    o = iss["other_product"]
                    art = "an" if o[0].lower() in "aeiou" else "a"
                    lines.append(f"I also have {art} {o} with you, and there is a problem with that as well.")
                s = iss["sentence"]
                lines.append(s)
                protect.append(s)
                if iss.get("detail"):
                    lines.append(iss["detail"])
                if mode != "extract" and primary_stmt == j:
                    main_line = rng.choice(_MAIN_REASON)
                    lines.append(main_line)
                    protect.append(main_line)
                if said and said_used[0] < 2 and rng.random() < 0.35:
                    # Customers word this their own way (review round 14: one frame in four of five files).
                    # At most two answers per file, the second from a later contact, so one call is never
                    # reported three ways (review round 15).
                    frames = (["When I raised this, your staff said {}.", "I was told {}.",
                               "Your adviser said {}.", "On the phone they said {}.",
                               "The answer I got was that {}."] if said_used[0] == 0 else
                              ["When I called again, someone else said {}.", "The next time I called, I was told {}.",
                               "A different person then told me {}."])
                    lines.append(rng.choice(frames).format(said.pop()))
                    said_used[0] += 1
                effects = [e for e in (money_effects if _money_effect_fits(iss) else []) if _effect_fits(e, iss, pkind)]
                effects = effects or [e for e in service_effects if _effect_fits(e, iss, pkind)]
                if effects and not effect_used and rng.random() < 0.4:
                    eff = effects.pop()
                    for pool_ in (money_effects, service_effects):
                        if eff in pool_:
                            pool_.remove(eff)
                    eff_text = _vary(rng, eff)
                    if (jobless and _AT_WORK.search(eff_text)) or (no_service and _SERVICE_FAIL.search(eff_text)):
                        eff_text = eff
                    effect_used.append(eff)
                    lines.append(rng.choice(["Because of this I had to {}.", "As a result I had to {}.",
                                             "I ended up having to {}.", "It meant I had to {}."]).format(eff_text))
            if correction and correction[2] == i:
                if correction[0] == "amount":
                    j = correction[1]
                    newtxt = _money(correction[4], locale, rng)
                    oldtxt = _money(correction[3], locale, rng)
                    s = rng.choice([f"Correction to my earlier message: the amount was {newtxt}, not {oldtxt}.",
                                    f"Sorry, I gave the wrong figure before. It was {newtxt}, not {oldtxt}."])
                    lines.append(s)
                    protect += [newtxt, oldtxt]
                else:
                    s = (f"Sorry, I gave the wrong number before: {_ID_NOUN.get(pkind, 'my account number')} "
                         f"actually ends in {last4}, not {correction[3]}.")
                    lines.append(s)
                    protect += [last4, correction[3]]
            if helper_doc == i:
                lines.append(f"My {relative} is helping me write this.")
            # "Please reply in writing" belongs in a letter, chasing lines in a later message (review round 15).
            for _ in range(rng.randint(0, 2) if kd != "chat" else 0):
                if filler:
                    x = filler.pop()
                    if kd == "letter" or x not in _LETTER_ONLY:
                        lines.append(x)
            if tone_heavy and tone:
                x = tone.pop()
                if i > 0 or not _CHASE_TONE.search(x):
                    lines.append(x.format(years=years))
            if remedy != UNKNOWN:
                if i == 0 and remedy_doc == 0:
                    first_rem = remedy_change[1] if remedy_change else remedy
                    # "Process my request" only when the customer made one (review round 15, 1676).
                    texts = [t for t in _REMEDY_TEXT_CODE[first_rem]
                             if (pkind in ("account", "card", "loan") or "account" not in t)
                             and ("request" not in t or re.search(r"request|asked for|applied", file_words, re.I))]
                    lines.append(_loc_text(rng.choice(texts or _REMEDY_TEXT_CODE[first_rem]), locale))
                elif remedy_change and remedy_change[0] == i:
                    # The change names the new request, not only that it changed.
                    # Reads as one grammatical sentence whatever the pair ("not my credit file corrected"
                    # was a review-round-14 finding).
                    old_ger, new_np = _REMEDY_GERUND[remedy_change[1]], _REMEDY_NP[remedy_change[2]]
                    lines.append(rng.choice([
                        f"Having thought about it, I have changed what I am asking for: rather than {old_ger}, "
                        f"I now want {new_np}.",
                        f"I am changing my request. Instead of {old_ger}, I now want {new_np}."]))
            body_txt = " ".join(lines) if kd in ("web_form", "social_media") else paragraphs(lines)
            signature = cust["full"]
            protect.append(signature)
            if kd == "chat":
                t0 = f"{rng.randint(8, 20):02d}:{rng.randint(0, 59):02d}"
                agent = person(rng)["first"]
                while agent in (cust["first"], staff["first"]):
                    agent = person(rng)["first"]
                # A live chat, not a letter typed into a box: chat openers, no letter phrases, and agent
                # turns that differ per file and never repeat (review round 15: one script everywhere).
                said_lines = [_chat_line(rng, ln, product) for ln in lines if ln not in _LETTER_ONLY]
                said_lines = [ln for ln in said_lines if ln]
                greet = rng.choice(_CHAT_GREET).format(a=agent, firm=firm)
                chat_lines = [f"Chat started {body_date} {t0}", f"{agent} ({firm}): {greet}"]
                if rng.random() < 0.45:
                    chat_lines.append(f"{agent} ({firm}): " + rng.choice(_CHAT_ID_ASK).format(pc="ZIP code" if locale == "US" else "postcode"))
                    chat_lines.append(f"Customer ({cust['full']}): " + rng.choice(["Sure, ", "Yes, ", ""])
                                      + f"{cust['full']}, {home['zip'] if locale == 'US' else home['postcode']}")
                    chat_lines.append(f"{agent} ({firm}): " + rng.choice(_CHAT_ID_OK))
                acks = rng.sample(_CHAT_ACK, len(_CHAT_ACK))
                p_ack = rng.uniform(0.2, 0.6)
                if not said_lines:
                    said_lines = ["Hi"]
                for m, ln in enumerate(said_lines):
                    chat_lines.append(f"Customer ({cust['full']}): {ln}")
                    if 0 < m < len(said_lines) - 1 and acks and rng.random() < p_ack:
                        chat_lines.append(f"{agent} ({firm}): {acks.pop()}")
                chat_lines.append(f"{agent} ({firm}): " + rng.choice(_CHAT_CLOSE))
                body = "\n".join(chat_lines)
                docs.append(Doc("Chat transcript", _fdate(rng, d, locale), f"{firm} web chat", body))
                contacts.append({"date": d.isoformat(), "channel": "chat", "party": "customer", "source_document": i + 1})
            elif kd == "web_form":
                t0 = f"{rng.randint(7, 22):02d}:{rng.randint(0, 59):02d}"
                body = (f"Online complaint form\nSubmitted: {body_date} {t0}\nName: {cust['full']}\n"
                        f"Email: {cust_email}\nProduct: {product if product_doc == i else 'Other'}\n"
                        f"Describe your complaint: {body_txt}\n")
                docs.append(Doc("Web form", _fdate(rng, d, locale), "Complaints web form", body))
                contacts.append({"date": d.isoformat(), "channel": "web_form", "party": "customer",
                                 "source_document": i + 1})
            elif kd == "social_media":
                handle = "@" + (cust["first"] + cust["last"][:3]).lower() + str(rng.randint(1, 99))
                body = (f"Direct message to @{firm.split()[0]}Help from {handle}, sent {body_date}\n{body_txt}\n"
                        f"- {cust['full']}")
                docs.append(Doc("Social media message", _fdate(rng, d, locale), "Social media team", body))
                contacts.append({"date": d.isoformat(), "channel": "social_media", "party": "customer",
                                 "source_document": i + 1})
            elif kd == "letter" or (kd == "follow_up" and rng.random() < 0.25):
                addr = home
                addr_lines = [cust["full"], addr["line1"],
                              f"{addr['city']}, {addr['state']} {addr['zip']}" if locale == "US"
                              else f"{addr['city']} {addr['postcode']}"]
                undated = rng.random() < 0.07
                sal = "Dear Sir or Madam," if rng.random() < 0.6 else "To whom it may concern,"
                sign = rng.choice(["Yours faithfully,", "Kind regards,", "Regards,"] if locale == "UK"
                                  else ["Sincerely,", "Regards,", "Thank you,"])
                parts = ["\n".join(addr_lines)] + ([] if undated else [body_date]) + \
                    [f"Complaints Department\n{firm}", sal, body_txt, f"{sign}\n{cust['full']}"]
                body = "\n\n".join(parts)
                scan_d = next_business_day(d + _dt.timedelta(days=rng.randint(1, 2)), locale)
                if rng.random() < 0.45:
                    body = scanned(rng, body, protect + ([body_date] if not undated else []))
                    noise.append("ocr")
                docs.append(Doc("Letter (scanned)", _fdate(rng, scan_d, locale), "Post room", body))
                contacts.append({"date": UNKNOWN if undated else d.isoformat(), "channel": "letter",
                                 "party": "customer", "source_document": i + 1})
            else:
                quoted = ""
                prev_emails = [m for m in range(i) if docs[m].doc_type.startswith("Email")]
                if prev_emails and rng.random() < 0.75:
                    m = prev_emails[-1]
                    prev = docs[m].body.strip().splitlines()
                    who = cust["full"] if docs[m].doc_type == "Email" else "Customer Relations"
                    quoted = "\n\n" + f"On {_fdate(rng, dates[m], locale)}, {who} wrote:\n" + \
                        "\n".join(("> " + ln) if ln.strip() else ">" for ln in prev)
                    noise.append("quoted_thread")
                addr = cust_email
                # "Re: Your complaint" answers a firm message that is in the file (review round 15, 0243).
                firm_wrote = any(kinds[m] == "holding_reply" for m in range(i))
                subj = (rng.choice(["Still not resolved", "Re: my complaint", "Follow-up"]
                                   + (["Re: Your complaint"] if firm_wrote else ["Complaint - still waiting"]))
                        if i > 0 else rng.choice(["Complaint", "Formal complaint", f"Problem with my {product}",
                                                  "Complaint about my account"]))
                if i == 0 and subj == f"Problem with my {product}":
                    subject_names_product = True
                signoff = rng.choice(["Regards,", "Thanks,", "Kind regards,", "Best,"])
                phone_line = ""
                if rng.random() < 0.4:
                    phone_line = "\n" + cust_phone
                body = (f"From: {cust['full']} <{addr}>\nTo: complaints@{firm.split()[0].lower()}.example.com\n"
                        f"Date: {body_date}\nSubject: {subj}\n\n{body_txt}\n\n{signoff}\n{cust['full']}{phone_line}{quoted}")
                docs.append(Doc("Email", _fdate(rng, d, locale), "Complaints mailbox", body))
                contacts.append({"date": d.isoformat(), "channel": "email", "party": "customer",
                                 "source_document": i + 1})
        elif kd == "call_note":
            inbound = rng.random() < 0.65
            # The firm calls out on business days only; a customer may call any day.
            inbound = inbound or not is_business_day(d, locale)
            t0 = f"{rng.randint(8, 19):02d}:{rng.randint(0, 59):02d}"
            name_variant = rng.choice(([f"{title} {cust['last']}"] if title else [])
                                      + [f"{cust['first'][0]}. {cust['last']}", cust["full"].upper()])
            if name_variant != cust["full"]:
                noise.append("name_variant")
            again = sum(kinds[m] == "call_note" for m in range(i))
            opening = (["Customer called in.", "Customer called again about the open complaint.",
                        "Customer phoned to chase the complaint.", "Customer called for an update."] if inbound else
                       ["Outbound call to customer about the open complaint.", "Called the customer back as promised.",
                        "Outbound call to update the customer.", "Returned the customer's call."])[min(again, 3)]
            cl = [opening, "Identity verified."]
            if last4_doc == i:
                cl.append(f"Account ending {last4} confirmed.")
                if correction and correction[0] == "last4":
                    raise AssertionError("call-note account number cannot be corrected")
            for j in here:
                cl.append(f'Customer states: "{issues[j]["sentence"]}"')
            if primary_stmt is not None and issues[primary_stmt]["doc"] == i and here:
                main_s = issues[primary_stmt]["sentence"].rstrip(".")
                cl.append(f'Customer says the main reason for the complaint is: "{main_s}."')
            if ref_doc == i:
                cl.append(f"Complaint logged under reference {ref}.")
            # Each note line appears once per file: two notes never repeat each other.
            pool = [x for x in _CALL_EXTRA + _CALL_EXTRA_KIND.get(pkind, [])
                    if x not in used_notes and _note_fits(x, file_words)]
            for x in rng.sample(pool, min(len(pool), rng.randint(1, 4))):
                used_notes.add(x)
                line = _vary(rng, x).format(mins=rng.randint(6, 48))
                if not inbound:   # the firm made this call (review round 19, b-code-r3train-0269)
                    line = line.replace("frustrated at having to call again", "frustrated at waiting for a call back")
                cl.append(line)
            if rng.random() < 0.5 and "timescale" not in used_notes:
                used_notes.add("timescale")
                cl.append(_loc_text("Advised customer we will write within the usual timescale.", locale))
            body = (f"CALL NOTE | {'inbound' if inbound else 'outbound'} | agent: {staff['full']} | "
                    f"caller: {name_variant} | {body_date} {t0}\n" + "\n".join(f"- {ln}" for ln in cl))
            docs.append(Doc("Call note", _fdate(rng, d + _dt.timedelta(days=rng.randint(0, 1)), locale),
                            "Contact centre system" if locale == "UK" else "Call center system", body))
            contacts.append({"date": d.isoformat(), "channel": "phone", "party": "customer" if inbound else "firm",
                             "source_document": i + 1})
        elif kd == "holding_reply":
            via_email = rng.random() < 0.45
            medium = "email" if via_email else "letter"
            about = {"policy": "policy", "loan": "loan", "card": "card", "transfer": "payment"}.get(pkind, "account")
            # The reply always gives the reference it asks the customer to quote (an earlier
            # note may have stated it first; that note stays the source).
            rl = [f"Thank you for contacting us on {_fdate(rng, dates[0], locale)} about your {rng.choice([about, 'complaint', 'concerns'])}.",
                  f"We have logged your complaint under reference {ref}." if ref_doc == i else
                  f"We have passed your complaint to our customer relations team under reference {ref}.",
                  "We are looking into the points you raised and will write to you again once our review is complete.",
                  "If you have any more information, please reply quoting your reference."]
            extra = [_loc_text(x.format(staff=staff["full"], phone=firm_phone, medium=medium,
                                        papers="policy documents" if pkind == "policy" else "statements"), locale)
                     for x in rng.sample(_HOLDING_EXTRA, rng.randint(2, 5))]
            rl = rl[:2] + extra[:1] + rl[2:] + extra[1:]
            if locale == "UK" and rng.random() < 0.5:
                rl.append(f"We have {'attached' if via_email else 'enclosed'} a leaflet that explains how we handle "
                          "complaints.")
            sig = f"{staff['full']}\nCustomer Relations\n{firm}"
            if via_email:
                body = (f"From: Customer Relations <customer.relations@{firm.split()[0].lower()}.example.com>\n"
                        f"To: {cust_email}\nDate: {body_date}\nSubject: Your complaint\n\n{dear}\n\n"
                        + paragraphs(rl) + f"\n\nYours sincerely,\n{sig}\n\n{_FOOTER}")
                docs.append(Doc("Email (outbound)", _fdate(rng, d, locale), "Customer relations", body))
                contacts.append({"date": d.isoformat(), "channel": "email", "party": "firm", "source_document": i + 1})
            else:
                body = f"{firm}\nCustomer Relations\n\n{body_date}\n\n{dear}\n\n" + paragraphs(rl) + f"\n\nYours sincerely,\n{sig}"
                docs.append(Doc("Holding reply letter (copy)", _fdate(rng, d + _dt.timedelta(days=rng.randint(0, 2)), locale),
                                "Correspondence system", body))
                contacts.append({"date": d.isoformat(), "channel": "letter", "party": "firm", "source_document": i + 1})
        else:  # internal case note: not a contact
            nl = [f"Case note added {body_date} by {staff['full']} (complaints handler).",
                  "Internal note, not customer facing."]
            if ref_doc == i:
                nl.append(f"Complaint reference {ref}.")
            pool = [x for x in _CASE_EXTRA + _CASE_EXTRA_KIND.get(pkind, [])
                    if x not in used_notes and _note_fits(x, file_words)]
            picks = rng.sample(pool, min(len(pool), rng.randint(2, 4)))
            used_notes.update(picks)
            nl += [_loc_text(x.format(record=_RECORD.get(pkind, "case history")), locale) for x in picks]
            docs.append(Doc("Case note (internal)", _fdate(rng, d, locale), "Case management system", "\n".join(nl)))

    # Remedy source document under latest_customer_statement_wins.
    consistency = []
    if remedy == UNKNOWN:
        out_remedy = sv(UNKNOWN, None)
    elif remedy_change:
        out_remedy = sv(remedy_change[2], remedy_change[0] + 1)
        consistency.append({"field": "desired_outcome", "documents": sorted({1, remedy_change[0] + 1}),
                            "authoritative_document": remedy_change[0] + 1, "rule": "latest_customer_statement_wins"})
    else:
        out_remedy = sv(remedy, 1)

    if last4_doc is None:
        out_last4 = sv(UNKNOWN, None)
    elif correction and correction[0] == "last4":
        out_last4 = sv(last4, correction[2] + 1)
        consistency.append({"field": "account_last4", "documents": sorted({last4_doc + 1, correction[2] + 1}),
                            "authoritative_document": correction[2] + 1, "rule": "customer_correction_wins"})
    else:
        out_last4 = sv(last4, last4_doc + 1)

    out_issues = []
    for j, iss in enumerate(issues):
        if mode != "extract":
            break
        amt = money_str(iss["amount"]) if iss["amount"] is not None else UNKNOWN
        amt_doc = iss["doc"] + 1 if iss["amount"] is not None else None
        if correction and correction[0] == "amount" and correction[1] == j:
            amt = money_str(correction[4])
            consistency.append({"field": f"issues[{j}].amount", "documents": sorted({iss["doc"] + 1, correction[2] + 1}),
                                "authoritative_document": correction[2] + 1, "rule": "customer_correction_wins"})
            amt_doc = correction[2] + 1
        out_issues.append({"issue": iss["issue"], "evidence_quote": iss["sentence"], "amount": amt,
                           "amount_source_document": amt_doc, "source_document": iss["doc"] + 1})

    # The handler's activity print for the period that holds the problem (not a contact). It shows a
    # disputed charge only at its final gold amount, after the customer has stated it, so it changes
    # no gold field (review round 15: prints stopped just before the disputed item).
    # A customer who closed the account themselves gets no live-account print (review round 15, 0727).
    closed_by_customer = any(_CUSTOMER_CLOSED.search(f"{iss.get('sentence', '')} {_issue_words(iss)}") for iss in issues)
    # A prepaid card has loads and an available balance, not an amount owed, and a card that never
    # arrived has no activity, so prepaid complaints get no card print (review round 16, 1987).
    # US code items: the prepaid system prints loads and the available balance instead (review round 20:
    # prepaid files had no account record), except when there is no card, no activity or an overdraft.
    prepaid = "prepaid" in product.lower()
    issue_words = " ".join(f"{iss.get('sentence', '')} {_issue_words(iss)}" for iss in issues)
    prepaid_print = prepaid and mode == "us" and not _PREPAID_NO_PRINT.search(issue_words)
    if (_ACTIVITY and len(docs) < 5 and pkind in _ACTIVITY_SOURCE and not closed_by_customer
            and (not prepaid or prepaid_print)):
        avoid = {money_str(iss["amount"]) for iss in issues if iss.get("amount") is not None}
        if correction and correction[0] == "amount":
            avoid.add(money_str(correction[4]))
        disputed = []
        for j, iss in enumerate(out_issues if mode == "extract" else []):
            desc = _disputed_row(issues[j], pkind)
            if desc and iss["amount"] != UNKNOWN:
                disputed += [(issues[j]["date"], desc, -float(iss["amount"]))] * (2 if "twice" in issues[j]["tmpl"] else 1)
        # Code items: a charge the customer complains about shows on the print (review round 15, 0727:
        # an identity service charge complained of, absent from the extract).
        for iss in (issues if mode != "extract" else []):
            row = _code_charge_row(rng, iss, pkind, locale, event)
            if row and row[1] not in {r[1] for r in disputed}:   # one row per charge type (review round 21)
                disputed.append(row)
        raised = max((dates[iss["doc"]] for iss in issues if iss.get("doc") is not None), default=event)
        closed = [iss.get("date") or event for iss in issues
                  if iss.get("issue") == "account_closure" or _FIRM_CLOSED.search(iss.get("sentence", ""))]
        docs.append(_activity_extract(rng, locale, pkind, home, event, dates[-1], avoid, product, disputed, raised,
                                      issue_words if prepaid_print else
                                      _overdraft_words(issues) if mode != "extract" else "",
                                      stop=min(closed) if closed else None))
        kinds = kinds + ["activity_extract"]
    # A collector prints its account summary for the complaint file, as a bank prints the account
    # history (review round 19: US collection files were the shortest, with no account record).
    if (mode == "us" and len(docs) < 5 and issues and all(iss.get("parent") == "Debt collection" for iss in issues)
            and not _NO_SUMMARY.search(assemble(docs))):
        docs.append(_collection_summary(rng, assemble(docs), product, event, dates[-1]))
        kinds = kinds + ["collection_summary"]
    if (mode == "us" and len(docs) < 5 and issues
            and all(iss.get("parent") == "Debt or credit management" for iss in issues)):
        docs.append(_program_record(rng, assemble(docs), event, dates[-1]))
        kinds = kinds + ["program_record"]
    text = assemble(docs)
    if "lease" in product.lower():   # a lease account, not a loan account (review round 19, 0269)
        text = text.replace("loan account", "lease account").replace("loan statement", "lease statement")
    if locale == "US":
        text = _us_words(text)
        for iss in issues:
            iss["sentence"] = _us_words(iss["sentence"])
            if iss.get("detail"):
                iss["detail"] = _us_words(iss["detail"])
    meta = {"workflow": WORKFLOW, "locale": locale, "noise_ops": sorted(set(noise)), "layout": kinds[0],
            "doc_kinds": kinds, "issue_count": len(issues)}
    if mode == "extract":
        # UNKNOWN only when no document states the product: a subject that names it is document 1.
        if product_doc is None and subject_names_product:
            product_doc = 0
        target = {
            "complainant_name": sv(cust["full"], 1),
            "account_last4": out_last4,
            "product": sv(product, product_doc + 1) if product_doc is not None else sv(UNKNOWN, None),
            "firm_reference": sv(ref, ref_doc + 1) if ref_doc is not None else sv(UNKNOWN, None),
            "desired_outcome": out_remedy,
            "issues": out_issues,
            "contacts": contacts,
            "consistency": consistency,
        }
        meta["gold_class"] = issues[0]["issue"]
        renderer = "packet"
    else:
        codes = [iss["code"] for iss in issues]
        if mode == "uk" and primary:
            codes = [codes[primary]] + [c for x, c in enumerate(codes) if x != primary]
        target = {"code": codes}
        meta["gold_class"] = codes[0].rsplit("-", 1)[0]
        meta["issue_sentences"] = [iss["sentence"] for iss in issues]
        meta["issue_details"] = [iss.get("detail") or "" for iss in issues]
        meta["primary_stated"] = primary_stmt is not None
        meta["primary_index"] = primary if mode == "uk" else 0
        meta["codes_first_raised"] = [iss["code"] for iss in issues]
        renderer = "packet"
    return {"text": text, "target": target, "renderer": renderer, "meta": meta}


# ------------------------------------------------------- activity extract
# Complaint handlers print the account history before they investigate. The print covers the
# weeks (or, for loans and policies, the months) before the problem, holds only ordinary
# activity, and never states the account number, product name, reference, an issue amount or
# a contact, so it changes no gold field and raises no issue.
_ACTIVITY = True
# Prepaid code items with no print: no card, a closed account, no activity (inactivity) or an overdraft.
_PREPAID_NO_PRINT = re.compile(r"never arrived|can't activate|after closing|inactivity|"
                               r"went negative|overdraft", re.I)
# A stopped or declining prepaid card shows no purchases after the problem began.
_FIRM_CLOSED = re.compile(r"closed my (account|card)|closed the account without|account was closed|"
                          r"shut (the|my) (account|wallet)|closed it anyway|account is terminated", re.I)
_STUCK = re.compile(r"stuck in my overdraft|for years|hardship|get back on my feet|struggl|lost my job", re.I)
_PREPAID_STOPPED = re.compile(r"declined|locked|can't access|won't work", re.I)
_ACTIVITY_SOURCE = {"card": "Card account system", "account": "Core banking system", "loan": "Loan servicing system",
                    "transfer": "Payments platform", "policy": "Policy administration system"}
_SHOPS = {
    "US": [("Harbor Fresh Market", 18, 160), ("Ridgeway Fuel", 25, 75), ("Corner Pharmacy", 6, 60),
           ("Maple Street Diner", 12, 55), ("Summit Hardware", 9, 140), ("Lakeview Grocery", 20, 180),
           ("Brookside Pet Food", 15, 70), ("Elm Avenue Bakery", 5, 30)],
    "UK": [("Harbour Fresh Market", 12, 110), ("Ridgeway Fuel", 30, 80), ("Corner Pharmacy", 4, 40),
           ("Maple Street Cafe", 5, 25), ("Summit DIY", 8, 95), ("Lakeview Grocers", 15, 130),
           ("Brookside Pet Supplies", 10, 50), ("Elm Road Bakery", 3, 15)],
}
_STORE_CARD_SHOPS = {"US": ["Brightline Department Store", "Harborview Home Store", "Copperfield Outfitters"],
                     "UK": ["Brightline Department Store", "Harbourview Home Store", "Copperfield Outfitters"]}
_BILLS = {"US": [("ACH Bluewater Utilities", 60, 190), ("ACH Northline Mobile", 35, 95), ("ACH Rent - Oakridge Apartments", 900, 2100)],
          "UK": [("DD Bluewater Energy", 45, 160), ("DD Northline Mobile", 12, 45), ("SO Rent - Oakridge Lettings", 650, 1500),
                 ("DD Council Tax", 110, 220)]}


_DISPUTED_DESC = [("authorised the", "Card purchase {M}"), ("used my card", "Card purchase {M}"),
                  ("payment of", "Card payment {M}"), ("twice", "Card purchase {M}"),
                  ("subscription", "{M} subscription renewal"), ("interest of", "Purchase interest charged"),
                  ("late fee", "Late payment fee"), ("overdraft fee", "Overdraft fee"),
                  ("foreign transaction fee", "Foreign transaction fee"), ("returned payment fee", "Returned payment fee")]


_COMPANY_DEBIT = re.compile(r"keeps? debiting|automatic withdrawal|pulled (the )?payment twice|recurring charge", re.I)
_ABROAD = re.compile(r"wire|international|overseas|remittance|exchange rate|conversion|currency|\brate\b", re.I)
_PREMIUM_RANGE = [("card protection", (2.5, 4.5)), ("gadget", (5, 14)), ("mobile phone", (5, 14)),
                  ("travel", (4, 12)), ("pet", (14, 55)), ("home", (16, 45)), ("buildings", (16, 45)),
                  ("car ", (45, 120)), ("motor", (45, 120))]


def _disputed_row(iss: dict, pkind: str) -> str | None:
    """How the activity print names a disputed charge the customer states with an amount."""
    if pkind not in ("card", "account") or iss.get("amount") is None or "tmpl" not in iss:
        return None
    low = iss["tmpl"].lower()
    for key, desc in _DISPUTED_DESC:
        if key in low:
            return desc.replace("{M}", iss["merchant"])
    return None


# Code items: how the print names a charge the customer complains about (words, US name, UK name,
# amount range). First match wins; no match, no row.
_CODE_CHARGES = [
    (r"identity (theft )?(protection|service|monitoring)|credit monitoring", "Identity protection service fee",
     "Identity protection service fee", (9, 25)),
    (r"overdraft", "Overdraft fee", "Overdraft interest", (15, 35)),
    (r"monthly (maintenance |account )?fee|maintenance fee|account fee|service fee", "Monthly maintenance fee",
     "Monthly account fee", (5, 16)),
    (r"annual fee", "Annual membership fee", "Annual card fee", (95, 250)),
    (r"late (payment )?fee|late charge", "Late payment fee", "Late payment fee", (29, 41)),
    (r"foreign (transaction )?fee|non-sterling", "Foreign transaction fee", "Non-sterling transaction fee", (2, 40)),
    (r"insufficient funds|\bnsf\b|returned (item|payment)", "Returned item fee", "Returned payment fee", (25, 35)),
    (r"\batm\b|cash machine", "ATM fee", "Cash machine fee", (2, 5)),
    (r"\binterest\b", "Purchase interest charge", "Interest charged", (6, 90)),
]


def _overdraft_words(issues: list[dict]) -> str:
    """Words that make an account print overdrawn: an overdraft product or an overdraft cue."""
    words = " ".join(f"{iss.get('sentence', '')} {_issue_words(iss)}" for iss in issues)
    return words + (" overdraft" if any(iss.get("parent") == "Overdrafts" for iss in issues) else "")


def _code_charge_row(rng: random.Random, iss: dict, pkind: str, locale: str,
                     event: _dt.date) -> tuple[_dt.date, str, float] | None:
    if pkind not in ("card", "account"):
        return None
    words = f"{iss.get('sentence', '')} {_issue_words(iss)}"
    if pkind == "account" and (iss.get("parent") == "Overdrafts" or re.search(r"overdraft|overdrawn", words, re.I)):
        v = round(rng.uniform(4, 38) if locale == "UK" else rng.uniform(15, 35), 2)
        return (event - _dt.timedelta(days=rng.randint(0, 3)), "Overdraft fee" if locale == "US" else "Overdraft interest", -v)
    # An identity or monitoring service the customer never agreed to is billed to the account even
    # when the customer does not say "charged" (one cue per code since review round 20).
    if not re.search(r"charg|\bfees?\b|interest|billed|debited|took|identity (theft )?(protection|service)|"
                     r"credit monitoring", words, re.I):
        return None
    for pat, us_name, uk_name, (lo, hi) in _CODE_CHARGES:
        if re.search(pat, words, re.I):
            if pkind == "account" and ("annual" in us_name.lower() or "interest" in us_name.lower()):
                return None
            v = 12.00 if (locale == "UK" and "Late" in uk_name) else round(rng.uniform(lo, hi), 2)
            return (event - _dt.timedelta(days=rng.randint(0, 3)), us_name if locale == "US" else uk_name, -v)
    return None


def _activity_extract(rng: random.Random, locale: str, pkind: str, home: dict, event: _dt.date,
                      last: _dt.date, avoid: set[str], product: str = "",
                      disputed: list[tuple[_dt.date, str, float]] | None = None,
                      through: _dt.date | None = None, words: str = "", stop: _dt.date | None = None) -> Doc:
    style = "us" if locale == "US" else "uk"
    cur = "USD" if locale == "US" else "GBP"
    place = f"{home['city']} {home['state']}" if locale == "US" else home["city"].upper()

    def amt(lo: float, hi: float) -> float:
        v = round(rng.uniform(lo, hi), 2)
        return v + 0.37 if money_str(v) in avoid else v

    # The period holds the problem, as an investigator prints it (review round 15).
    # The firm prints on a business day (review round 19, b-code reviewer AE: prints dated on a
    # Saturday and a Sunday).
    printed = next_business_day(last + _dt.timedelta(days=rng.randint(0, 2)), locale)
    # It runs at least to the last message that raises a problem (review round 20: prints ending
    # 07/05 for a payment raised on 13 May, and 03/31 for April declines).
    end = min(max(event + _dt.timedelta(days=rng.randint(3, 10)), through or event), printed)
    if stop:   # an account the firm closed has no activity after the closure (review round 22, b-extract 0127)
        end = min(end, stop)
    low_name = product.lower()
    lease = pkind == "loan" and "lease" in low_name
    # A store card is used only at its store (review round 19: a store card at pharmacies and fuel).
    shops = ([(rng.choice(_STORE_CARD_SHOPS[locale]), 15, 240)] if "store" in low_name and pkind == "card"
             else _SHOPS[locale])
    saver = "saver" in low_name or "savings" in low_name
    packaged = "packaged" in low_name
    prepaid = pkind == "card" and "prepaid" in low_name
    owed = pkind == "card" and not prepaid   # a credit card prints the amount owed
    overdrawn = pkind == "account" and not saver and bool(re.search(r"overdraft|overdrawn", words, re.I))
    basic = "basic" in low_name
    # A mortgage pays principal, interest and escrow on a large balance (review round 16, 0389 and
    # 1419: a "home loan" printed as a $6,000 instalment loan with no escrow).
    mortgage = pkind == "loan" and ("mortgage" in low_name or "home loan" in low_name)
    rows: list[tuple[_dt.date, str, float]] = list(disputed or [])  # (date, description, signed amount)
    if pkind in ("loan", "policy"):
        start = end - _dt.timedelta(days=330)
        # Monthly premiums at the product's market level (review round 22, b-code 2192: card
        # protection at 59.09 a month, where UK cover costs tens of pounds a year).
        pay = ((amt(950, 3400) if mortgage else amt(140, 620)) if pkind == "loan"
               else amt(*next((r for k, r in _PREMIUM_RANGE if k in low_name), (9, 65))))
        paid_by = ("Scheduled payment received (incl. escrow) - autopay" if mortgage
                   else "Scheduled payment received - ACH autopay" if locale == "US"
                   else "Scheduled repayment received - direct debit")
        day = rng.randint(1, 28)
        d = _dt.date(start.year, start.month, day)
        while d <= end:
            if d >= start:
                if pkind == "loan":
                    # Interest on the reducing balance, then the repayment (review round 15, 1943: the same
                    # interest every month on a falling balance). The amount is set when the print runs.
                    rows.append((d, "Interest charged", 0.0))
                # direct debits and ACH collect on business days only (review round 19)
                rows.append((next_business_day(d, locale), paid_by if pkind == "loan"
                             else "Monthly premium collected - direct debit", -pay if pkind == "loan" else pay))
            d = _dt.date(d.year + (d.month == 12), d.month % 12 + 1, day)
    else:
        start = min(end - _dt.timedelta(days=rng.randint(45, 62)), event - _dt.timedelta(days=10))
        span = (end - start).days
        for _ in range(0 if saver else rng.randint(13, 20)):
            name, lo, hi = rng.choice(shops)
            when = start + _dt.timedelta(days=rng.randint(0, span))
            if prepaid and _PREPAID_STOPPED.search(words) and when > event:
                when = event - _dt.timedelta(days=rng.randint(1, 9))
            if (when.month, when.day) in ((12, 25), (1, 1)):  # shops are shut (review round 15, 0153)
                when -= _dt.timedelta(days=1)
            rows.append((when, f"Card purchase {name} {place}", -amt(lo, hi)))
        if prepaid:
            # A prepaid card is loaded, not paid off: payroll loads, or cash reloads at a store with a
            # reload fee when the customer raises one.
            cash = bool(re.search(r"reload", words, re.I)) or rng.random() < 0.4
            step, load = (rng.randint(6, 10), 0.0) if cash else (14, amt(380, 950))
            for k in range(max(1, (span - 2) // step + 1)):
                d = start + _dt.timedelta(days=min(span, 2 + step * k))
                if cash:
                    rows.append((d, "Cash reload - retail reload network", amt(60, 300)))
                    if re.search(r"reload fee|free reloads", words, re.I):
                        rows.append((d, "Reload fee", -3.95))
                else:
                    rows.append((next_business_day(d, locale), "Direct deposit load - Westbrook Logistics payroll", load))
            if re.search(r"check my balance", words, re.I):
                for _ in range(rng.randint(2, 4)):
                    rows.append((start + _dt.timedelta(days=rng.randint(0, span)), "ATM balance inquiry fee", -0.50))
            if re.search(r"no fees|there are fees", words, re.I):
                for k in range(max(1, (span - 1) // 30 + 1)):
                    rows.append((start + _dt.timedelta(days=min(span, 1 + 30 * k)), "Monthly plan fee", -5.95))
        elif pkind == "card":
            # Recurring rows follow the printed period (review round 20, 2348: no salary in its last month).
            for k in range(max(1, (span - 20) // 28 + 1)):
                rows.append((start + _dt.timedelta(days=min(span, 20 + 28 * k)), "Payment received - thank you",
                             amt(150, 900)))
        elif saver:
            # A savings account: transfers to and from the customer's own current account, and interest.
            for _ in range(rng.randint(8, 14)):
                inward = rng.random() < 0.6
                rows.append((start + _dt.timedelta(days=rng.randint(0, span)),
                             "Transfer from current account" if inward else "Transfer to current account",
                             amt(50, 600) if inward else -amt(40, 400)))
            for k in range(max(1, (span - 27) // 30 + 1)):
                rows.append((start + _dt.timedelta(days=min(span, 27 + 30 * k)), "Interest paid", amt(1, 14)))
        else:
            # Bills recur monthly and one employer pays the same salary each time (review round 15, 0727:
            # rent in one month only, two different salaries from one payroll).
            # Bills keep their day of the month; only a weekend or holiday moves them (review round 22).
            for name, lo, hi in rng.sample(_BILLS[locale], 2):
                off, bill = rng.randint(0, min(span, 27)), amt(lo, hi)
                first_due = start + _dt.timedelta(days=off)
                dom = min(first_due.day, 28)
                y, m = first_due.year, first_due.month
                while True:
                    due = _dt.date(y, m, dom)
                    if due > end:
                        break
                    if due >= start:
                        rows.append((next_business_day(due, locale), name, -bill))
                    y, m = y + (m == 12), m % 12 + 1
            salary = amt(700, 1500) if basic else amt(1400, 3600)
            pay_step = 14 if locale == "US" else 28
            for k in range(max(1, (span - 3) // pay_step + 1)):
                rows.append((next_business_day(start + _dt.timedelta(days=min(span, 3 + pay_step * k)), locale),
                             "Salary - Westbrook Logistics payroll", salary))
            if packaged:
                # One fixed fee, the one the customer complains about when there is one (review round 22).
                charged = [(d_, v_) for d_, desc_, v_ in rows if desc_ == "Monthly account fee"]
                fee = -charged[0][1] if charged else amt(13, 26)
                for k in range(max(1, (span - 1) // 30 + 1)):
                    on = start + _dt.timedelta(days=min(span, 1 + 30 * k))
                    if not any(abs((on - d_).days) < 20 for d_, _ in charged):
                        rows.append((on, "Monthly account fee", -fee))
            # A company debit the customer complains about shows on the print, monthly on its day and
            # twice where the customer says so (review round 22, b-code 0275: the debits could not be found).
            if pkind == "account" and _COMPANY_DEBIT.search(words):
                lender = bool(re.search(r"lender", words, re.I))
                payee = "Quickline Lending payment" if lender else f"{rng.choice(_MERCHANTS)} membership"
                payee = f"ACH {payee}" if locale == "US" else f"Direct debit {payee}"
                bill = amt(60, 240) if lender else amt(12, 60)
                dom = min((start + _dt.timedelta(days=rng.randint(0, 27))).day, 28)
                y, m = start.year, start.month
                while _dt.date(y, m, dom) <= end:
                    due = next_business_day(_dt.date(y, m, dom), locale)
                    if start <= due <= end:
                        rows += [(due, payee, -bill)] * (2 if re.search(r"twice", words, re.I) else 1)
                    y, m = y + (m == 12), m % 12 + 1
            if pkind == "transfer":
                # The payment complained about, on the day it was sent, with its fee and currency where it
                # went abroad (review round 22, b-code 1780: an exchange-rate complaint with no wire on the print).
                payee = person(rng)["full"]
                sent = next_business_day(event, locale)
                sent = sent if start <= sent <= end else start + _dt.timedelta(days=rng.randint(0, span))
                if _ABROAD.search(f"{low_name} {words}"):
                    fx = rng.choice(["EUR", "MXN", "INR", "PHP"] if locale == "US" else ["EUR", "INR", "PLN", "NGN"])
                    rows.append((sent, f"{'International wire' if locale == 'US' else 'International payment'} to "
                                       f"{payee} ({fx})", -amt(250, 2400)))
                    rows.append((sent, "Wire transfer fee" if locale == "US" else "International payment fee",
                                 -(amt(15, 45) if locale == "US" else amt(5, 25))))
                else:
                    rows.append((sent, f"{'Transfer' if locale == 'US' else 'Faster Payment'} to {payee}", -amt(20, 300)))
    # an item moved to the next business day can fall after the period printed
    rows = [r for r in rows if r[0] <= end or r in (disputed or [])]
    rows.sort(key=lambda r: r[0])
    if owed:
        bal = round(rng.uniform(300, 1800), 2)
    elif pkind == "loan":
        pays = [-v for _, desc, v in rows if desc.startswith("Scheduled")]
        bal = round(pays[0] * (rng.uniform(150, 260) if mortgage else rng.uniform(14, 40)), 2) if pays else 0.0
        monthly_rate = rng.uniform(0.065, 0.19) / 12
        if mortgage and bal:   # interest takes 40 to 70% of the payment: about 1.8 to 5.6% a year
            monthly_rate = pays[0] * rng.uniform(0.4, 0.7) / bal
    else:
        # Never overdrawn: the print must not suggest an overdraft the customer did not raise.
        run = low = 0.0
        sums = []
        for _, _, v in rows:
            run += v
            low = min(low, run)
            sums.append(run)
        low_row, high = (min(sums), max(sums)) if sums else (0.0, 0.0)
        if overdrawn and _STUCK.search(words):   # a customer stuck in the overdraft never gets back into credit
            bal = round(-high - rng.uniform(50, 600), 2)
        elif overdrawn:   # the account goes overdrawn for part of the period
            bal = round(-low_row - rng.uniform(150, 900), 2)
        else:
            bal = round(max(rng.uniform(20, 250) if prepaid else rng.uniform(150, 700) if basic else rng.uniform(1500, 4200),
                            -low + (rng.uniform(15, 120) if prepaid else rng.uniform(150, 600))), 2)
    lines = [f"{'Date':<11} {'Description':<52} {'Amount':>10} {'Balance':>11}" if pkind != "policy"
             else f"{'Date':<11} {'Description':<52} {'Amount':>10} {'Status':>8}"]
    for d, desc, v in rows:
        if owed:
            if v > 0:  # a payment never exceeds what is owed
                v = min(v, round(bal * 0.7, 2))
                v = round(v - 0.11, 2) if money_str(v) in avoid else v
            bal = round(bal - v, 2)
            v = -v  # card prints sign items by the amount owed: charges plus, payments minus (review round 15)
        elif pkind == "loan":
            if desc == "Interest charged":
                v = round(bal * monthly_rate, 2)
                v = round(v + 0.01, 2) if money_str(v) in avoid else v
            bal = round(bal + v, 2)
        elif pkind != "policy":
            bal = round(bal + v, 2)
        tail = f"{bal:>11,.2f}" if pkind != "policy" else f"{'Paid':>8}"
        if lease:   # a lease charges rent, not interest (review round 19, b-code-r3train-0269)
            desc = "Rent charge" if desc == "Interest charged" else desc.replace("Scheduled payment", "Lease payment")
        lines.append(f"{fmt_date(d, style):<11} {desc[:52]:<52} {v:>10,.2f} {tail}")
    head = {"card": "PREPAID CARD ACTIVITY" if prepaid else "CARD ACCOUNT ACTIVITY", "account": "ACCOUNT ACTIVITY",
            "loan": "LEASE PAYMENT HISTORY" if lease else "LOAN PAYMENT HISTORY",
            "transfer": "ACCOUNT ACTIVITY", "policy": "PREMIUM COLLECTION HISTORY"}[pkind]
    body = (f"{head} - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)\n"
            f"Period: {fmt_date(start, style)} to {fmt_date(end, style)}    Currency: {cur}\n"
            f"Printed: {fmt_date(printed, style)} by complaints investigation\n\n" + "\n".join(lines) +
            "\n\nPosted items only; pending and declined items are not shown. "
            + ("Balance is the available balance after each item." if prepaid else
               "Balance is the amount owed after each item." if pkind in ("card", "loan") else
               "Balance is the end-of-day balance." if pkind != "policy" else "Collections by direct debit."))
    return Doc("Activity extract (internal)", fmt_date(printed, style),
               "Prepaid card system" if prepaid else _ACTIVITY_SOURCE[pkind], body)


# ------------------------------------------------------- collection summary
# A US collector's account summary: the client, the debt as placed and the Regulation F
# itemization (12 CFR 1006.34(c)(2)), with the letters and checks on file. It names no customer
# contact, call or credit report, and is left out where the customer says money was taken
# (a garnishment shows as a payment), so it raises no issue and changes no code.
_NO_SUMMARY = re.compile(r"garnish|levy|levied|froze my|frozen|took money|taken from my", re.I)
_NO_LETTERS = re.compile(r"letter|writing|written|notice|validat|\bmail", re.I)
_DEBT_TYPES = [  # (cue, debt type, clients, amount range, itemization date kind)
    (re.compile(r"medical|hospital|doctor|clinic", re.I), "Medical services",
     ["Riverside Medical Group", "Lakeshore Hospital Billing"], (180, 2400), "last statement date"),
    (re.compile(r"\bphone\b|mobile|wireless|\bcell\b", re.I), "Telecommunications",
     ["Northline Mobile", "Crestwave Wireless"], (90, 650), "last statement date"),
    (re.compile(r"credit card|\bcard\b", re.I), "Credit card",
     ["Crestline Card Services", "Harborview Bank Card"], (900, 6500), "charge-off date"),
    (re.compile(r"\brent\b|apartment|landlord|\blease\b", re.I), "Residential rent",
     ["Oakridge Apartments", "Maple Court Residences"], (600, 4200), "last statement date"),
    (re.compile(r"payday|personal loan|\bloan\b", re.I), "Personal loan",
     ["Westmark Lending", "Summit Personal Finance"], (700, 5000), "charge-off date"),
    (re.compile(r"utility|electric|gas bill|water bill", re.I), "Utility services",
     ["Bluewater Utilities", "Ridgeline Power"], (120, 900), "last statement date"),
]


def _collection_summary(rng: random.Random, so_far: str, product: str, event: _dt.date, last: _dt.date) -> Doc:
    style = "us"
    named = [t for t in _DEBT_TYPES if t[0].search(so_far)]
    _, dtype, clients, (lo, hi), item_kind = named[0] if named else rng.choice(
        [t for t in _DEBT_TYPES if t[1] in ("Medical services", "Telecommunications", "Utility services")])
    client = rng.choice(clients)
    # The dates follow what the customer says about the debt's age (review round 20, 0040: "paid this
    # off years ago" beside a last payment the year before).
    old = "old" in product.lower() or bool(re.search(r"years ago|years old|old debt", so_far, re.I))
    placed = next_business_day(event - _dt.timedelta(days=rng.randint(40, 160)))
    item_d = placed - _dt.timedelta(days=rng.randint(30, 200) + (rng.randint(900, 1800) if old else 0))
    opened = item_d - _dt.timedelta(days=rng.randint(240, 1400))
    last_pay = item_d - _dt.timedelta(days=rng.randint(30, 150) if item_kind == "charge-off date" else rng.randint(0, 60))
    amount = round(rng.uniform(lo, hi), 2)
    if money_str(amount) in so_far:
        amount = round(amount + 0.37, 2)
    printed = next_business_day(last + _dt.timedelta(days=rng.randint(0, 2)))
    rows = [(placed, "Account placed by client; placement file loaded")]
    rows.append((next_business_day(placed + _dt.timedelta(days=1)), "Address confirmed by skip trace"))
    if not re.search(r"discharg|bankrupt", so_far, re.I):
        rows.append((next_business_day(placed + _dt.timedelta(days=1)), "Bankruptcy and deceased scrub - no match"))
    if old:
        rows.append((next_business_day(placed + _dt.timedelta(days=2)),
                     "Statute of limitations reviewed for the consumer's state"))
    if not _NO_LETTERS.search(so_far):
        d = next_business_day(placed + _dt.timedelta(days=rng.randint(2, 4)))
        rows.append((d, "Validation notice mailed (first-class mail)"))
        d2 = next_business_day(d + _dt.timedelta(days=rng.randint(35, 45)))
        while d2 < event:
            rows.append((d2, rng.choice(["Reminder letter mailed", "Payment plan offer letter mailed"])))
            d2 = next_business_day(d2 + _dt.timedelta(days=rng.randint(28, 40)))
    rows.sort(key=lambda r: r[0])
    item_lines = [("Amount owed on itemization date", amount), ("Interest charged since itemization", 0.0),
                  ("Fees charged since itemization", 0.0), ("Payments and credits since itemization", 0.0),
                  ("Current amount of the debt", amount)]
    body = (f"COLLECTION ACCOUNT SUMMARY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)\n"
            f"Printed: {fmt_date(printed, style)} by complaints investigation    Currency: USD\n"
            f"Client: {client} (client {rng.randint(1100, 8999)})    Debt type: {dtype}\n\n"
            f"Client account details (from the placement file)\n"
            f"Account opened with client: {fmt_date(opened, style)}\n"
            f"Last payment to client: {fmt_date(last_pay, style)}\n"
            f"Itemization date: {fmt_date(item_d, style)} ({item_kind})\n"
            f"Placed with agency: {fmt_date(placed, style)}\n\n"
            f"{'Itemization':<44} {'Amount':>10}\n" +
            "\n".join(f"{k:<44} {v:>10,.2f}" for k, v in item_lines) +
            f"\n\n{'Date':<11} Account history\n" +
            "\n".join(f"{fmt_date(d, style):<11} {e}" for d, e in rows) +
            "\n\nCalls and messages are logged separately and are not shown.")
    return Doc("Collection account summary (internal)", fmt_date(printed, style), "Collections system", body)


# A debt relief company prints the client's program record for the complaint file (review round 20:
# US debt relief files had no account record and were the shortest). The client saves into a
# dedicated account while the company negotiates; a settlement fee may be charged only after a debt
# is settled (FTC Telemarketing Sales Rule, 16 CFR 310.4(a)(5)). So the record shows no settled debt,
# and fees or extra drafts only when the customer says they were taken.
_DCM_CREDITORS = ["Exampleford Bank credit card", "Demoridge Card Services credit card",
                  "Sampleton National Bank credit card", "Harborview Home Store card", "Copperfield Outfitters card",
                  "Northline Personal Loans", "Bluewater Medical Group", "Crestwave Consumer Finance"]


def _program_record(rng: random.Random, so_far: str, event: _dt.date, last: _dt.date) -> Doc:
    style = "us"
    printed = next_business_day(last + _dt.timedelta(days=rng.randint(0, 2)))
    enrolled = next_business_day(event - _dt.timedelta(days=rng.randint(150, 420)))
    debts = [(name, round(rng.uniform(900, 9800), 2)) for name in rng.sample(_DCM_CREDITORS, rng.randint(3, 6))]
    total = round(sum(v for _, v in debts), 2)
    draft = round(max(total * rng.uniform(0.018, 0.03), rng.uniform(150, 260)), 2)
    enroll_left = round(total * rng.uniform(0.03, 0.05), 2) if re.search(r"enrollment fee", so_far, re.I) else 0.0
    day = rng.randint(1, 28)
    cancelled = next_business_day(event - _dt.timedelta(days=rng.randint(10, 30))) \
        if re.search(r"after I canceled", so_far, re.I) else None
    no_contact = bool(re.search(r"never contacted|settled nothing|stopped doing anything", so_far, re.I))
    rows: list[tuple[_dt.date, str, float]] = []
    d = enrolled + _dt.timedelta(days=rng.randint(10, 25))
    d = _dt.date(d.year, d.month, day) if d.day <= day else _dt.date(d.year + (d.month == 12), d.month % 12 + 1, day)
    first = True
    after_cancel = 0
    while d <= printed:
        on = next_business_day(d)
        if cancelled and on > cancelled:
            after_cancel += 1
            if after_cancel > 1:
                break
        rows.append((on, "Client deposit - scheduled draft", draft))
        if enroll_left > 0:   # taken in instalments from the deposits, so the account never goes negative
            part = min(enroll_left, round(draft * 0.5, 2))
            enroll_left = round(enroll_left - part, 2)
            rows.append((on, "Program enrollment fee (instalment)", -part))
        elif re.search(r"charged me before|fees were much higher", so_far, re.I):
            rows.append((on, "Program fee", -round(draft * rng.uniform(0.35, 0.6), 2)))
        if re.search(r"monthly fee", so_far, re.I):
            rows.append((on, "Monthly service fee", -49.00))
        rows.append((on, "Dedicated account maintenance fee", -9.85))
        first = False
        d = _dt.date(d.year + (d.month == 12), d.month % 12 + 1, day)
    if re.search(r"withdrawals I didn't|larger amount", so_far, re.I) and rows:
        extra = next_business_day(max(enrolled, event - _dt.timedelta(days=rng.randint(5, 20))))
        rows.append((extra, "Client deposit - unscheduled draft", round(draft * rng.uniform(0.8, 1.6), 2)))
    rows.sort(key=lambda r: r[0])
    bal, lines = 0.0, []
    for on, desc, v in rows:
        bal = round(bal + v, 2)
        lines.append(f"{fmt_date(on, style):<11} {desc:<44} {v:>10,.2f} {bal:>11,.2f}")
    contact = [None if no_contact or rng.random() < 0.4
               else next_business_day(enrolled + _dt.timedelta(days=rng.randint(60, max(61, (event - enrolled).days))))
               for _ in debts]
    status = f"Cancelled by client on {fmt_date(cancelled, style)}" if cancelled else "Active"
    body = (f"DEBT RELIEF PROGRAM RECORD - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)\n"
            f"Printed: {fmt_date(printed, style)} by complaints investigation    Currency: USD\n"
            f"Program: debt settlement    Enrolled: {fmt_date(enrolled, style)}    Status: {status}\n"
            f"Scheduled deposit: {draft:,.2f} on day {day} of each month\n\n"
            f"{'Enrolled debt':<38} {'Enrolled balance':>16}  {'Status':<12} Last creditor contact\n" +
            "\n".join(f"{n:<38} {v:>16,.2f}  {'Not settled':<12} {fmt_date(c, style) if c else 'none'}"
                      for (n, v), c in zip(debts, contact)) +
            f"\n{'Total enrolled':<38} {total:>16,.2f}\n\n"
            f"{'Date':<11} {'Dedicated account activity':<44} {'Amount':>10} {'Balance':>11}\n" + "\n".join(lines) +
            "\n\nCreditor calls and client contacts are logged separately and are not shown.")
    return Doc("Debt relief program record (internal)", fmt_date(printed, style), "Program management system", body)


def gen_extract(rng: random.Random) -> dict:
    return _make(rng, "extract")


def gen_us(rng: random.Random) -> dict:
    return _make(rng, "us")


def gen_uk(rng: random.Random) -> dict:
    return _make(rng, "uk")


GENERATORS = {
    ("b-extract", "complaint"): gen_extract,
    ("b-code", "complaint_us"): gen_us,
    ("b-code", "complaint_uk"): gen_uk,
}

# ----------------------------------------------------------------------- checks

_DMY = re.compile(r"\b(\d{2})/(\d{2})/(\d{4})\b")


def _locale_problems(text: str, locale: str) -> list[str]:
    out = []
    if locale == "US" and ("£" in text or "GBP" in text):
        out.append("US file shows GBP")
    if locale == "UK" and ("$" in text or "USD" in text):
        out.append("UK file shows USD")
    for a, b, y in _DMY.findall(text):
        first, second = int(a), int(b)
        month = first if locale == "US" else second
        day = second if locale == "US" else first
        try:
            _dt.date(int(y), month, day)
        except ValueError:
            out.append(f"date {a}/{b}/{y} is not a valid {locale} date")
    return out


def _unquoted(doc_text: str) -> str:
    return "\n".join(ln for ln in doc_text.splitlines() if not ln.lstrip().startswith(">"))


# How a customer states the product (F527): the forms _make writes, for checking UNKNOWN products.
_PRODUCT_STATED = ["Problem with my {p}", "writing about my {p}", "This is about my {p}", "it's about my {p}",
                   "problem with my {p}", "help with my {p}", "Product: {p}"]
# Names of a family beyond the code-item product words: what _student_product and _fit_product
# write, and the opener of a file about accounts and reports in the customer's name (F528).
_FAMILY_EXTRA = {"Student loan": ["income share agreement", "private student loan"],
                 "Checking or savings account": ["checking account", "accounts and reports in my name",
                                                 "accounts in my name"],
                 "Credit card": ["credit card"]}


def _ocr_canon(s: str) -> str:
    """One form for a phrase and its scanned copy: folds the common.ocr_noise swaps, stray marks and breaks."""
    s = s.lower().replace("rn", "m")
    s = s.translate(str.maketrans({"0": "o", "1": "l", "5": "s", "|": "i", "8": "b", "e": "c",
                                   ",": None, ".": None, "'": None, "`": None}))
    return re.sub(r"\s+", " ", s)


def _family_stated(text: str, code: str) -> bool:
    """True when the packet names the product family of a code (F528)."""
    parent = _BY_CODE[code]["parent"]
    words = (_CFPB_PRODUCT_WORDS.get(parent) or _FCA_PRODUCT_WORDS.get(parent, [])) + _FAMILY_EXTRA.get(parent, [])
    low = _ocr_canon(text)
    return any(_ocr_canon(w) in low for w in words)


def check(pack: str, subtask: str, item: dict) -> list[str]:
    text, target, meta = item["text"], item["target"], item["meta"]
    out = _locale_problems(text, meta["locale"])
    docs = split_documents(text)
    n = len(docs)
    if not 2 <= n <= 5:
        out.append(f"{n} documents, expected 2 to 5")
    if pack == "b-code":
        codes = target["code"]
        allowed = CFPB_CODES if subtask == "complaint_us" else FCA_CODES
        if len(set(codes)) != len(codes):
            out.append("duplicate codes")
        out += [f"code {c} not in taxonomy" for c in codes if c not in allowed]
        for s in meta["issue_sentences"]:
            if s not in text:
                out.append(f"issue sentence not in packet: {s[:50]}")
        if not _family_stated(text, meta["codes_first_raised"][0]):
            out.append(f"product family of {meta['codes_first_raised'][0]} not stated in the packet")
        return out
    if target["product"]["value"] == UNKNOWN:
        names = {p for prods in _EXTRACT_PRODUCTS.values() for p, _ in prods}
        if any(f.format(p=p) in text for p in names for f in _PRODUCT_STATED):
            out.append("product: UNKNOWN but a document states it")
    for key in ("complainant_name", "account_last4", "product", "firm_reference"):
        p = grounded(target[key]["value"], target[key]["source_document"], text)
        if p:
            out.append(f"{key}: {p}")
    if target["complainant_name"]["value"] == UNKNOWN:
        out.append("complainant_name UNKNOWN")
    for j, iss in enumerate(target["issues"]):
        k = iss["source_document"]
        if not 1 <= k <= n:
            out.append(f"issues[{j}] source_document {k} out of range")
            continue
        if iss["evidence_quote"] not in _unquoted(docs[k - 1]):
            out.append(f"issues[{j}] evidence quote not verbatim in document {k}")
        if any(iss["evidence_quote"] in _unquoted(docs[m]) for m in range(k - 1)):
            out.append(f"issues[{j}] raised before document {k}")
        if not iss["evidence_quote"].rstrip().endswith((".", "!", "?")):
            out.append(f"issues[{j}] evidence quote is not a sentence")
        p = grounded(iss["amount"], iss["amount_source_document"], text, "amount")
        if p:
            out.append(f"issues[{j}].amount: {p}")
    if len({i["issue"] for i in target["issues"]}) != len(target["issues"]):
        out.append("repeated issue code")
    srcs = [c["source_document"] for c in target["contacts"]]
    if srcs != sorted(set(srcs)):
        out.append("contacts not in document order")
    for c in target["contacts"]:
        if c["date"] != UNKNOWN:
            p = grounded(c["date"], c["source_document"], text, "date")
            if p:
                out.append(f"contact date: {p}")
        if "Case note (internal)" in docs[c["source_document"] - 1].splitlines()[0]:
            out.append("internal case note listed as a contact")
    for c in target["consistency"]:
        if c["authoritative_document"] not in c["documents"] or any(not 1 <= d <= n for d in c["documents"]):
            out.append(f"consistency entry {c['field']} references bad documents")
    return out


# ---------------------------------------------------- code prompts and schemas

def _code_prompt(subtask: str) -> str:
    us = subtask == "complaint_us"
    labels = _CFPB if us else _FCA
    head = (
        "Task: read a US consumer complaint file sent to a bank, card issuer, lender or other financial company "
        "and return the CFPB product-and-issue code for every distinct issue the customer raises."
        if us else
        "Task: read a UK customer complaint file sent to a bank, payment firm or insurer and return the FCA "
        "complaints-reporting code (product and issue) for every distinct issue the customer raises, with the "
        "primary root cause first."
    )
    rules = [
        "The user message is a packet of documents. Each document starts with a header line "
        "\"=== Document k of n: <type>, <date>, <source> ===\". Read the whole packet: an issue can first be raised "
        "in a follow-up message or a call note, not only in the first contact.",
        "Code each distinct issue once. Text quoted from an earlier message (lines starting with \">\") does not raise "
        "an issue again. The firm's replies and internal case notes do not raise issues.",
        "Work out the product from how the customer describes the account or service, even when the product name "
        "is not used. One file can involve more than one product.",
        "When two labels for the product both fit an issue, choose the more specific one; a label whose name starts "
        "with Other is only for problems no other label covers.",
    ]
    if us:
        rules.append("List the codes in the order the issues are first raised in the packet.")
    else:
        rules.append("Put the primary root cause first: the issue the customer says is the main reason for the "
                     "complaint, or, when the customer does not say, the first issue raised. List the other codes "
                     "after it in the order first raised.")
    rules.append("Return only one JSON object that matches the JSON schema at the end. No other text, no markdown.")
    lines = [head, "", "Rules:"] + [f"- {r}" for r in rules] + ["", "Allowed codes:"]
    for lab in labels:
        lines.append(f"{lab['code']}: {lab['parent']} > {lab['name']}")
    lines += ["", "JSON schema:", json.dumps(code_schema(subtask), separators=(",", ":"))]
    return "\n".join(lines) + "\n"


def code_schema(subtask: str) -> dict:
    codes = CFPB_CODES if subtask == "complaint_us" else FCA_CODES
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object",
            "properties": {"code": {"type": "array", "minItems": 1, "maxItems": 6, "uniqueItems": True,
                                    "items": {"type": "string", "enum": codes}}},
            "required": ["code"], "additionalProperties": False}


def write_code_files() -> None:
    """Write the b-code complaint prompts and schemas (python -m fsi_data.round3.complaint)."""
    from ..common import PROMPT_DIR, SCHEMA_DIR
    for sub in ("complaint_us", "complaint_uk"):
        (PROMPT_DIR / "round3" / f"b-code.{sub}.system.txt").write_text(_code_prompt(sub), encoding="utf-8",
                                                                          newline="\n")
        (SCHEMA_DIR / "round3" / f"b-code.{sub}.schema.json").write_text(
            json.dumps(code_schema(sub), indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write_code_files()
