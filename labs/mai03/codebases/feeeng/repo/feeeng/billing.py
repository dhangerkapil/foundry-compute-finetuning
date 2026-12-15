"""Monthly billing lines by client and product (SPEC section 5)."""
from datetime import date
from decimal import Decimal
from feeeng.charges import item_fee, raw_fee
from feeeng.currency import add_lines, money
from feeeng.products import product

EXCLUDED_STATUSES = ("REJECTED", "RETURNED")


def in_month(day, month):
    """Whether an ISO date falls in a billing month written YYYY-MM (SPEC 1.4, 5.2)."""
    value = date.fromisoformat(day)
    year, number = month.split("-")
    return value.year == int(year) and value.month == int(number)


def price_group(group, currency):
    """Fees, monthly minimum top-up, cap reduction and pass-through for one client and product (SPEC 5.4 to 5.6)."""
    card = product(group["product"])
    passed = []
    if card["aggregate"]:
        total = Decimal(0)
        for item in group["items"]:
            total += Decimal(item["amount"])
            passed.append(item.get("pass_through") or "0")
        fees = money(raw_fee(card, total), currency)
    else:
        lines = []
        for item in group["items"]:
            charge = item_fee(group["product"], item["amount"], currency)
            lines.append(charge["fee"])
            passed.append(charge["pass_through"])
            passed.append(item.get("pass_through") or "0")
        fees = add_lines(lines, currency)
    value = Decimal(fees)
    top_up = Decimal(0)
    floor = card["monthly_min"]
    if floor is not None and value < Decimal(floor):
        top_up = Decimal(floor) - value
    reduction = Decimal(0)
    cap = card["monthly_max"]
    if cap is not None and value > Decimal(cap):
        reduction = value - Decimal(cap)
    return {"client": group["client"], "product": group["product"], "items": len(group["items"]),
            "fees": fees, "minimum_top_up": money(top_up, currency), "cap_reduction": money(reduction, currency),
            "pass_through": add_lines(passed, currency), "taxable": card["taxable"]}


def monthly_lines(items, month, currency):
    """Billing lines for one month, sorted by client then product, and the items that cannot be billed (SPEC 5)."""
    currency = currency.strip().upper()
    groups = {}
    errors = []
    for item in items:
        status = item["status"].strip().upper()
        if status in EXCLUDED_STATUSES:
            continue
        if not in_month(item["value_date"], month):
            continue
        code = item["product"].strip().upper()
        if product(code) is None:
            errors.append({"id": item["id"], "client": item["client"], "code": "UNKNOWN_PRODUCT"})
            continue
        if item["currency"].strip().upper() != currency:
            errors.append({"id": item["id"], "client": item["client"], "code": "CURRENCY_MISMATCH"})
            continue
        key = item["client"] + "|" + code
        group = groups.setdefault(key, {"client": item["client"], "product": code, "items": []})
        group["items"].append(item)
    lines = []
    for key in sorted(groups.keys()):
        lines.append(price_group(groups[key], currency))
    return {"lines": lines, "errors": errors}
