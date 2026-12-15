"""One item's fee and pass-through charge (SPEC 4.2, 4.4 and 4.5)."""
from decimal import Decimal
from feeeng.currency import money
from feeeng.products import product
from feeeng.tiers import bps_amount, banded_amount, marginal_amount


def ad_valorem(card, amount):
    """The amount-based part of a fee for a rate card entry, unrounded; None for an unknown method."""
    method = card["method"]
    if method == "flat":
        return Decimal(0)
    if method == "flat_bps":
        return bps_amount(amount, card["bps"])
    if method == "banded":
        return banded_amount(amount, card["tiers"])
    if method == "marginal":
        return marginal_amount(amount, card["tiers"])
    return None


def raw_fee(card, amount):
    """Ad valorem part plus the flat fee, then the item minimum, then the item maximum (SPEC 4.4). Unrounded."""
    value = ad_valorem(card, amount)
    if value is None:
        return None
    if card["flat"] is not None:
        value = value + Decimal(card["flat"])
    floor = card["item_min"]
    if floor is not None and value < Decimal(floor):
        value = Decimal(floor)
    cap = card["item_max"]
    if cap is not None and value > Decimal(cap):
        value = Decimal(cap)
    return value


def item_fee(code, amount, currency):
    """{"fee", "pass_through"} for one item, each rounded once; None for an unknown product or currency (SPEC 4.5)."""
    card = product(code)
    if card is None or money(0, currency) is None:
        return None
    value = raw_fee(card, Decimal(amount))
    if value is None:
        return None
    passed = Decimal(0)
    if card["pass_through"] is not None:
        passed = Decimal(card["pass_through"])
    return {"fee": money(value, currency), "pass_through": money(passed, currency)}
