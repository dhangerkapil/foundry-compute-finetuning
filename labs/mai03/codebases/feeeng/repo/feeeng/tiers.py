"""Tier tables: marginal (tiered) and banded (volume) pricing in basis points (SPEC section 3)."""
from decimal import Decimal, ROUND_HALF_UP
from feeeng.currency import money

BPS_PER_UNIT = Decimal(10000)


def bps_amount(amount, bps):
    """Ad valorem charge: the amount times a rate in basis points (SPEC 1.2). Unrounded."""
    return Decimal(amount) * Decimal(bps) / BPS_PER_UNIT


def tier_index(amount, tiers):
    """Zero-based index of the tier an amount reaches; boundaries are inclusive (SPEC 3.2, 3.3)."""
    value = Decimal(amount)
    for index, tier in enumerate(tiers):
        if tier["up_to"] is None or value <= Decimal(tier["up_to"]):
            return index
    return len(tiers) - 1


def banded_amount(amount, tiers):
    """The whole amount at the rate of the tier it reaches (SPEC 3.5). Unrounded."""
    tier = tiers[tier_index(amount, tiers)]
    return bps_amount(amount, tier["bps"])


def marginal_amount(amount, tiers):
    """Each slice of the amount at its own tier's rate (SPEC 3.4). Unrounded."""
    value = Decimal(amount)
    total = Decimal(0)
    lower = Decimal(0)
    for tier in tiers:
        if tier["up_to"] is None:
            upper = value
        else:
            upper = min(value, Decimal(tier["up_to"]))
        if upper > lower:
            total += bps_amount(upper - lower, tier["bps"])
        if tier["up_to"] is None or value <= Decimal(tier["up_to"]):
            return total
        lower = Decimal(tier["up_to"])
    return total


def banded_fee(amount, tiers, currency):
    """Banded charge rounded once (SPEC 3.6)."""
    return money(banded_amount(amount, tiers), currency)


def marginal_fee(amount, tiers, currency):
    """Marginal charge rounded once (SPEC 3.6)."""
    return money(marginal_amount(amount, tiers), currency)


def effective_bps(amount, tiers):
    """The marginal charge as an average rate in basis points, four places, half up (SPEC 3.7)."""
    value = Decimal(amount)
    if value <= 0:
        return "0.0000"
    rate = marginal_amount(value, tiers) * BPS_PER_UNIT / value
    return str(rate.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
