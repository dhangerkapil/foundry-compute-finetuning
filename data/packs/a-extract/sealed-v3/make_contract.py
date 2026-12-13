"""Writes the round-3 schemas and system prompts for a-extract (public contract, no item content)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SD = ROOT / "data" / "schemas" / "round3"
PD = ROOT / "data" / "prompts" / "round3"
SD.mkdir(parents=True, exist_ok=True)
PD.mkdir(parents=True, exist_ok=True)

DATE = "^(?:\\d{4}-\\d{2}-\\d{2}|UNKNOWN)$"
AMT = "^(?:\\d+\\.\\d{2}|UNKNOWN)$"


def val(schema_value):
    return {"type": "object", "properties": {"value": schema_value,
                                             "source_document": {"type": ["integer", "null"], "minimum": 1}},
            "required": ["value", "source_document"], "additionalProperties": False}


def enum(*xs):
    return {"type": "string", "enum": list(xs) + ["UNKNOWN"]}


CONSISTENCY = {"type": "array", "items": {"type": "object", "properties": {
    "field": {"type": "string"},
    "documents": {"type": "array", "items": {"type": "integer", "minimum": 1}, "minItems": 2},
    "authoritative_document": {"type": "integer", "minimum": 1},
    "rule": {"type": "string"}},
    "required": ["field", "documents", "authoritative_document", "rule"], "additionalProperties": False}}


def obj(props):
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


ISSUES = ["not_recognized", "not_received", "not_as_described", "duplicate", "refund_not_credited", "wrong_amount",
          "cancelled_recurring", "atm_cash_not_dispensed", "paid_by_other_means", "other"]
txn = obj({
    "transaction_date": val({"type": "string", "pattern": DATE}),
    "posting_date": val({"type": "string", "pattern": DATE}),
    "amount": val({"type": "string", "pattern": AMT}),
    "currency": val({"type": "string", "pattern": "^(?:[A-Z]{3}|UNKNOWN)$"}),
    "merchant_as_on_statement": val({"type": "string"}),
    "transaction_type": val(enum("point_of_sale", "not_point_of_sale")),
    "claimed_issue": val(enum(*ISSUES)),
    "merchant_response": val(enum("accepted", "declined", "no_response")),
    "refund_amount": val({"type": "string", "pattern": AMT}),
})
dispute = obj({
    "cardholder_name": val({"type": "string"}),
    "card_last4": val({"type": "string", "pattern": "^(?:\\d{4}|UNKNOWN)$"}),
    "card_rail": val(enum("debit", "credit")),
    "statement_date": val({"type": "string", "pattern": DATE}),
    "account_opening_date": val({"type": "string", "pattern": DATE}),
    "first_deposit_date": val({"type": "string", "pattern": DATE}),
    "notice_channel": val(enum("phone", "chat", "email", "letter", "web_form", "mobile_app", "branch")),
    "notice_date": val({"type": "string", "pattern": DATE}),
    "case_reference": val({"type": "string"}),
    "transactions": {"type": "array", "items": txn, "minItems": 1, "maxItems": 5},
    "consistency": CONSISTENCY,
})

STATUSES = ["acknowledged", "matched", "unmatched", "pending", "failed", "partially_settled", "settled", "cancelled"]
settlement = obj({
    "instruction_reference": val({"type": "string"}),
    "safekeeping_account": val({"type": "string"}),
    "isin": val({"type": "string", "pattern": "^(?:[A-Z]{2}[A-Z0-9]{9}\\d|UNKNOWN)$"}),
    "settlement_type": val(enum("DVP", "RVP", "DFP", "RFP")),
    "quantity": val({"type": "string", "pattern": "^(?:\\d+|UNKNOWN)$"}),
    "settlement_amount": val({"type": "string", "pattern": AMT}),
    "currency": val({"type": "string", "pattern": "^(?:[A-Z]{3}|UNKNOWN)$"}),
    "trade_date": val({"type": "string", "pattern": DATE}),
    "intended_settlement_date": val({"type": "string", "pattern": DATE}),
    "counterparty_bic": val({"type": "string", "pattern": "^(?:[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?|UNKNOWN)$"}),
    "place_of_settlement": val({"type": "string", "pattern": "^(?:[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?|UNKNOWN)$"}),
    "status_timeline": {"type": "array", "minItems": 1, "items": obj({
        "status": {"type": "string", "enum": STATUSES},
        "reason_codes": {"type": "array", "items": {"type": "string", "pattern": "^[A-Z]{4}$"}, "maxItems": 3},
        "timestamp": {"type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}$"},
        "source_document": {"type": "integer", "minimum": 1}})},
    "latest_status": val(enum(*STATUSES)),
    "settled_quantity": val({"type": "string", "pattern": "^(?:\\d+|UNKNOWN)$"}),
    "remaining_quantity": val({"type": "string", "pattern": "^(?:\\d+|UNKNOWN)$"}),
    "settled_amount": val({"type": "string", "pattern": AMT}),
    "remaining_amount": val({"type": "string", "pattern": AMT}),
    "consistency": CONSISTENCY,
})

for name, s in (("dispute", dispute), ("settlement", settlement)):
    s = {"$schema": "https://json-schema.org/draft/2020-12/schema", **s}
    (SD / f"a-extract.{name}.schema.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")
desc = json.loads((ROOT / "data" / "schemas" / "a-extract.descriptor.schema.json").read_text(encoding="utf-8"))
(SD / "a-extract.descriptor.schema.json").write_text(json.dumps(desc, indent=1) + "\n", encoding="utf-8")

COMMON = """
Packet format: the input is an ordered list of documents. Each starts with a header line "=== Document k of n: <type>, <date>, <source> ===". source_document is the number k of the document a value is taken from.

Value format: every extracted value is an object {"value": ..., "source_document": k}. When the packet does not state the fact, value is the string "UNKNOWN" and source_document is null. Never guess or infer a value that is not written.
When the same value appears in several documents and no rule below names an authoritative document, source_document is the lowest k that states it.

Consistency: list every real conflict between documents as {"field", "documents", "authoritative_document", "rule"}. field is the output path of the value (for example "transactions[0].amount" with 0-based list positions), documents lists every k that states a conflicting or replaced value plus the authoritative one, in ascending order, authoritative_document is the k whose value you output, and rule is a short plain sentence naming the rule you applied. Use an empty list when there is no conflict. Do not list documents that merely repeat the same value.

Rules:
- Return only one JSON object that matches the schema below. No other text, no markdown.
- Dates are YYYY-MM-DD. Amounts have two decimals and no currency symbol or thousands separator, for example 1234.50.
- Copy names and references exactly as written in the document.
"""

dispute_prompt = """You read a card dispute packet for a bank's disputes team: one to three cardholder contacts (call notes, chats, emails, letters, web forms, app messages or branch notes), a statement extract table, and in some cases a merchant reply, a receipt, a cancellation confirmation or a pending-transactions screen. Extract the facts only. Do not decide which regulation applies, any deadline, or whether the notice was on time.

Fields:
- cardholder_name, card_last4 (4 digits from the masked card number only, never from case or reference numbers): from the statement extract when it shows them.
- card_rail: debit or credit, as stated (for example "Visa Debit" or "my credit card").
- statement_date: the statement or closing date printed on the statement extract. A period end or a screenshot date is not a statement date.
- account_opening_date and first_deposit_date: only when a document states them.
- notice_channel and notice_date: the channel (phone, chat, email, letter, web_form, mobile_app or branch) and the date of the cardholder's earliest contact with the bank about these transactions. A dated contact counts, and so does an earlier phone call the cardholder says they made (then notice_channel is phone and source_document is the document that says so). Messages from the bank or the merchant, and contacts with the merchant, are never notice.
- case_reference: the bank's dispute case reference when one is written.
- transactions: one entry per disputed transaction (1 to 5), in the order they appear in the statement extract. Ignore rows the cardholder does not dispute, payments, credits and fees. For a duplicate charge, the disputed transaction is the repeat charge the cardholder names. For each: transaction_date, posting_date, amount, currency (ISO 4217), merchant_as_on_statement (the description text exactly as printed on the statement line; if it wraps onto a continuation line, join the parts with one space), transaction_type (point_of_sale for a card-present purchase at a merchant terminal, such as in store, chip, contactless or tapped; not_point_of_sale for online, card-not-present, phone order, recurring or subscription charges; UNKNOWN when nothing in the packet says which), claimed_issue (what the cardholder says happened: not_recognized, not_received, not_as_described, duplicate, refund_not_credited, wrong_amount, cancelled_recurring, atm_cash_not_dispensed, paid_by_other_means or other), merchant_response (accepted if the merchant agreed to refund all or part, declined if it refused, no_response if the cardholder says the merchant never replied) and refund_amount (the amount the merchant refunded or agreed to refund).

Authority rules (tie-breaks):
- The posted statement extract wins for transaction dates, posting dates, amounts and descriptions over the cardholder's own figures and over a pending-transactions screen.
- A later merchant reply that replaces an earlier one wins; a merchant email wins over what the cardholder says the merchant did.
- The latest non-superseded document wins when a document says it replaces another. A second copy of the same attachment adds nothing.
- Report each such conflict in consistency.
""" + COMMON

settlement_prompt = """You read a securities settlement packet for one instruction: the instruction summary, two to six status advices (MT548-style SWIFT tag blocks and sese.024-style XML, possibly out of order, possibly with a duplicate copy), and in some cases a desk chat. Extract the facts and build the status timeline.

Fields:
- Instruction fields, from the live instruction summary: instruction_reference (the instructing party's own reference, which advices quote as RELA or AcctOwnrTxId), safekeeping_account, isin, settlement_type (DVP deliver against payment, RVP receive against payment, DFP deliver free, RFP receive free), quantity (units, or face amount for bonds, as plain digits), settlement_amount and currency (UNKNOWN for free-of-payment instructions), trade_date, intended_settlement_date, counterparty_bic (the counterparty's delivering or receiving agent, never a message sender or receiver), place_of_settlement (the PSET BIC).
- status_timeline: one entry per distinct status advice for the live instruction, sorted by the advice's own creation or receipt timestamp (not by document order). Each entry has status, reason_codes (the four-letter reason codes in the advice, in the order written, [] when there are none), timestamp (YYYY-MM-DDTHH:MM:SS from the advice: CreDt in XML, or the gateway receipt time for SWIFT-style advices) and source_document.
- Status codes: PACK or an accepted processing status = acknowledged; MACH or Mtchd = matched; NMAT or Umtchd = unmatched; PEND or Pdg = pending; PENF or Flng = failed; SETT//SETT or Sttld = settled; CAND or Canc = cancelled. A pending advice whose reason codes include PART and that states a settled and a remaining quantity is partially_settled. When an advice carries both a matching status and a settlement status, the settlement status is the status of that entry.
- latest_status: the status of the last timeline entry.
- settled_quantity, remaining_quantity, settled_amount, remaining_amount: as stated in the latest advice in the timeline that states them (a partial-settlement advice or a settlement confirmation); UNKNOWN when no advice states them.

Authority rules (tie-breaks):
- A cancelled instruction is replaced by its re-sent instruction: instruction fields come from the re-sent one, and advices about the cancelled reference are left out of the timeline.
- A duplicate advice (same sender reference and content) appears once in the timeline, with the lower document number.
- The instruction summary wins over desk chat; desk chat never creates a timeline entry.
- Report each conflict between documents in consistency.
""" + COMMON

(PD / "a-extract.dispute.system.txt").write_text(dispute_prompt + "`nJSON schema:`n" + json.dumps(dispute, separators=(",", ":")), encoding="utf-8")
(PD / "a-extract.settlement.system.txt").write_text(settlement_prompt + "`nJSON schema:`n" + json.dumps(settlement, separators=(",", ":")), encoding="utf-8")
(PD / "a-extract.descriptor.system.txt").write_bytes((ROOT / "data" / "prompts" / "a-extract.descriptor.system.txt").read_bytes())
print("ok")
