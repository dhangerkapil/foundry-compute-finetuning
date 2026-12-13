"""ISO 4217 minor units, amount syntax, precision and limits (SPEC 4)."""
from decimal import Decimal

MINOR_UNITS = {
    "BHD": 3, "CHF": 2, "CLP": 0, "EUR": 2, "GBP": 2, "HUF": 2, "JPY": 0,
    "KRW": 0, "KWD": 3, "NOK": 2, "PLN": 2, "SAR": 2, "SEK": 2, "TND": 3,
    "USD": 2,
}
# SPEC 4.5: channel limits in major units (internal policy, not a scheme limit).
LIMITS = {"EUR": "50000000", "USD": "50000000", "GBP": "40000000", "JPY": "5000000000"}
DEFAULT_LIMIT = "10000000"


def minor_units(currency):
    return MINOR_UNITS.get(currency)


def parse_amount(text):
    """SPEC 4.2: digits, optionally one '.' and fraction digits; no sign or grouping."""
    if not isinstance(text, str):
        return None
    value = text.strip()
    whole, dot, fraction = value.partition(".")
    if whole == "" or not whole.isdigit():
        return None
    if dot and (fraction == "" or not fraction.isdigit()):
        return None
    return Decimal(value)


def fraction_digits(text):
    whole, dot, fraction = text.strip().partition(".")
    return len(fraction)


def check_amount(text, currency):
    """SPEC 4: reason codes for an instructed amount, [] when valid."""
    units = minor_units(currency)
    if units is None:
        return ["AM03"]
    amount = parse_amount(text)
    if amount is None:
        return ["AM12"]
    if fraction_digits(text) > units:
        return ["AM12"]
    if amount == 0:
        return ["AM01"]
    if amount > Decimal(LIMITS.get(currency, DEFAULT_LIMIT)):
        return ["AM02"]
    return []


def format_amount(text, currency):
    """SPEC 4.6: exactly minor-units fraction digits."""
    step = Decimal(1).scaleb(-minor_units(currency))
    return str(parse_amount(text).quantize(step))


def to_minor(text, currency):
    """SPEC 4.6: integer amount in minor units."""
    return int(parse_amount(text).scaleb(minor_units(currency)))
