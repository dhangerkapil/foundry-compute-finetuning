"""One client's monthly invoice: waivers, rebates, tax and totals (SPEC section 6)."""
from decimal import Decimal
from feeeng.billing import monthly_lines
from feeeng.currency import add_lines, money, round_money
from feeeng.products import tax_rate

FIELDS = ("charge", "waiver", "rebate", "net", "tax", "pass_through")


def invoice(items, month, currency, client, country, waivers, rebate_pct):
    """Invoice lines in billing order, totals of the rounded lines and the amount due (SPEC 6.1 to 6.5)."""
    rate_text = tax_rate(country)
    if rate_text is None:
        return {"ok": False, "errors": ["UNKNOWN_COUNTRY"]}
    if money(0, currency) is None:
        return {"ok": False, "errors": ["UNKNOWN_CURRENCY"]}
    currency = currency.strip().upper()
    rate = Decimal(rate_text) / Decimal(100)
    pct = Decimal(rebate_pct) / Decimal(100)
    billed = monthly_lines(items, month, currency)
    rows = []
    for line in billed["lines"]:
        if line["client"] != client:
            continue
        charge = Decimal(line["fees"]) + Decimal(line["minimum_top_up"]) - Decimal(line["cap_reduction"])
        waived = min(Decimal(waivers.get(line["product"], "0")), charge)
        after = charge - waived
        rebate = round_money(after * pct, currency)
        net = after - rebate
        tax = Decimal(0)
        if line["taxable"]:
            tax = round_money(net * rate, currency)
        rows.append({"product": line["product"], "items": line["items"], "charge": money(charge, currency),
                     "waiver": money(waived, currency), "rebate": money(rebate, currency),
                     "net": money(net, currency), "tax": money(tax, currency), "pass_through": line["pass_through"]})
    totals = {}
    for field in FIELDS:
        totals[field] = add_lines([row[field] for row in rows], currency)
    due = Decimal(totals["net"]) + Decimal(totals["tax"]) + Decimal(totals["pass_through"])
    errors = [error for error in billed["errors"] if error["client"] == client]
    return {"ok": True, "client": client, "month": month, "currency": currency, "lines": rows,
            "totals": totals, "amount_due": money(due, currency), "errors": errors}
