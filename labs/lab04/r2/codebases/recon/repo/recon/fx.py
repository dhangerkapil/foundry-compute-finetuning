"""FX quote conventions, cross rates and conversion (SPEC section 3)."""
from decimal import Decimal, ROUND_HALF_EVEN
from recon.currency import quantize_amount

BASE_PRIORITY = ["EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY"]
JPY_QUOTE_DECIMALS = 3
DEFAULT_QUOTE_DECIMALS = 5
INVERSE_DECIMALS = 8


def priority_index(code):
    """Position in the base priority list; unlisted currencies rank last."""
    index = 0
    for listed in BASE_PRIORITY:
        if listed == code:
            return index
        index += 1
    return len(BASE_PRIORITY)


def market_pair(first, second):
    """[base, quote] in market convention (SPEC 3.1)."""
    a, b = priority_index(first), priority_index(second)
    if a < b:
        return [first, second]
    if b < a:
        return [second, first]
    if first <= second:
        return [first, second]
    return [second, first]


def quote_decimals(first, second):
    """Decimal places of a quoted rate for this pair (SPEC 3.2)."""
    if "JPY" in (first, second):
        return JPY_QUOTE_DECIMALS
    return DEFAULT_QUOTE_DECIMALS


def round_rate(value, decimals):
    return value.quantize(Decimal("1").scaleb(-decimals), rounding=ROUND_HALF_EVEN)


def invert_rate(rate, decimals):
    """1 / rate, rounded half to even to the given places (SPEC 3.3)."""
    return str(round_rate(Decimal("1") / Decimal(rate), decimals))


def usd_per_unit(code, rates):
    """USD value of one unit of code, from the USD market quote table (SPEC 3.3)."""
    if code == "USD":
        return Decimal("1")
    quote = rates.get(code)
    if quote is None:
        return None
    base = market_pair(code, "USD")[0]
    if base == code:
        return Decimal(quote)
    return Decimal(invert_rate(quote, INVERSE_DECIMALS))


def cross_rate(source, target, rates):
    """Market-pair rate (quote units per base unit), triangulated through USD (SPEC 3.4)."""
    if source == target:
        return "1"
    pair = market_pair(source, target)
    a = usd_per_unit(pair[0], rates)
    b = usd_per_unit(pair[1], rates)
    if a is None or b is None:
        return None
    return str(round_rate(a / b, quote_decimals(pair[0], pair[1])))


def convert(amount, source, target, rates):
    """Convert at the rounded market-pair rate; round once at the end (SPEC 3.5)."""
    if source == target:
        return quantize_amount(amount, target, "HALF_EVEN")
    rate = cross_rate(source, target, rates)
    if rate is None:
        return None
    if market_pair(source, target)[0] == source:
        raw = Decimal(amount) * Decimal(rate)
    else:
        raw = Decimal(amount) / Decimal(rate)
    return quantize_amount(str(raw), target, "HALF_EVEN")
