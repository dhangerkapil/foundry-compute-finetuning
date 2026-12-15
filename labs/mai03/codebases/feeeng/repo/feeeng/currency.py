"""Billing currencies, minor units and money rounding (SPEC section 2)."""
from decimal import Decimal, ROUND_HALF_UP

# ISO 4217 minor units of the currencies the engine bills in (SPEC 2.1)
MINOR_UNITS = {"EUR": 2, "USD": 2, "GBP": 2, "CHF": 2, "SGD": 2, "JPY": 0, "KWD": 3}


def minor_units(currency):
    """Minor units of a currency code, or None when the engine does not bill in it."""
    code = currency.strip().upper()
    return MINOR_UNITS.get(code)


def round_money(amount, currency):
    """Round once, half away from zero, to the currency's minor units (SPEC 2.2)."""
    places = minor_units(currency)
    if places is None:
        return None
    return Decimal(amount).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def money(amount, currency):
    """A rounded amount as a decimal string, or None for an unknown currency."""
    value = round_money(amount, currency)
    if value is None:
        return None
    return str(value)


def add_lines(lines, currency):
    """Total of lines that are already rounded (SPEC 2.3). The sum is exact, so nothing is re-rounded."""
    total = Decimal(0)
    for line in lines:
        total += Decimal(line)
    return money(total, currency)
