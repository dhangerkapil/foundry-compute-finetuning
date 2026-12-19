"""Payment validation entry point (SPEC 8)."""
from datetime import date
from payval.iban import check_iban, SEPA_COUNTRIES
from payval.bic import check_bic, reachable
from payval.currency import check_amount, format_amount, to_minor
from payval.calendars import calendars_for, adjust_following
from payval.cutoff import earliest_execution, local_receipt


def execution_date(payment, names):
    """SPEC 8.3: value date and date reason codes."""
    receipt_day = local_receipt(payment["currency"], payment["received_utc"])[:10]
    earliest = earliest_execution(payment["currency"], payment["received_utc"], names)
    requested = payment.get("requested_date")
    if not requested:
        return {"date": earliest.isoformat(), "codes": []}
    if requested < receipt_day:
        return {"date": None, "codes": ["DT01"]}
    wanted = adjust_following(date.fromisoformat(requested), names)
    if wanted < earliest:
        wanted = earliest
    return {"date": wanted.isoformat(), "codes": []}


def validate_payment(payment):
    """SPEC 8: {"codes", "value_date", "amount", "amount_minor"}."""
    codes = []
    currency = payment["currency"]
    iban = check_iban(payment["creditor_iban"])
    if not iban["ok"]:
        codes.append("AC01")
    bic = check_bic(payment["creditor_bic"])
    if not bic["ok"]:
        codes.append("RC01")
    elif iban["ok"] and currency == "EUR" and iban["country"] in SEPA_COUNTRIES:
        if not reachable(bic["country"], iban["country"]):
            codes.append("RC01")
    amount_codes = check_amount(payment["amount"], currency)
    codes.extend(amount_codes)
    currencies = [currency]
    if payment.get("debit_currency"):
        currencies.append(payment["debit_currency"])
    when = execution_date(payment, calendars_for(currencies))
    codes.extend(when["codes"])
    result = {"codes": sorted(set(codes)), "value_date": None, "amount": None, "amount_minor": None}
    if not amount_codes:
        result["amount"] = format_amount(payment["amount"], currency)
        result["amount_minor"] = to_minor(payment["amount"], currency)
    if not result["codes"]:
        result["value_date"] = when["date"]
    return result
