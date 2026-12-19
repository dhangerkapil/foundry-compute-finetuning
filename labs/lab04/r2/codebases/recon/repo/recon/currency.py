"""Currency metadata and minor-unit arithmetic (SPEC section 2)."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

MINOR_UNITS = {
    "JPY": 0, "KRW": 0, "CLP": 0,
    "USD": 2, "EUR": 2, "GBP": 2, "CHF": 2, "CAD": 2, "AUD": 2, "NZD": 2, "SEK": 2,
    "BHD": 3, "KWD": 3, "TND": 3,
}
MODES = {"HALF_EVEN": ROUND_HALF_EVEN, "HALF_UP": ROUND_HALF_UP}


def minor_units(code):
    """Number of decimal places for an ISO 4217 code, or -1 when unknown."""
    if code in MINOR_UNITS:
        return MINOR_UNITS[code]
    return -1


def exponent(code):
    """The quantize exponent for a currency, or None when unknown."""
    places = minor_units(code)
    if places < 0:
        return None
    return Decimal("1").scaleb(-places)


def normalise_zero(value, step):
    """Remove a negative zero so string output is stable."""
    if value == 0:
        return Decimal("0").quantize(step)
    return value


def quantize_amount(amount, code, mode):
    """Round a decimal string to the currency's minor units. None when unknown."""
    step = exponent(code)
    if step is None or mode not in MODES:
        return None
    value = Decimal(amount).quantize(step, rounding=MODES[mode])
    return str(normalise_zero(value, step))


def to_minor(amount, code):
    """Whole minor units, rounding half to even first. None when unknown."""
    rounded = quantize_amount(amount, code, "HALF_EVEN")
    if rounded is None:
        return None
    return int(Decimal(rounded).scaleb(minor_units(code)))


def from_minor(units, code):
    """Decimal string for a whole number of minor units. None when unknown."""
    places = minor_units(code)
    if places < 0:
        return None
    step = exponent(code)
    value = Decimal(units).scaleb(-places).quantize(step, rounding=ROUND_HALF_EVEN)
    return str(normalise_zero(value, step))
