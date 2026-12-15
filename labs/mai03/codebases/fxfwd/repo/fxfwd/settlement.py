"""Quote amounts and cash settlement of FX forwards (SPEC sections 2 and 7)."""
from decimal import Decimal, ROUND_HALF_UP
from fxfwd.conventions import MINOR_UNITS
from fxfwd.dates import parse_pair


def money(amount, currency):
    """Round once, half away from zero, to the currency's minor units (SPEC 2.3)."""
    places = MINOR_UNITS[currency]
    return str(amount.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def quote_amount(pair, base_amount, rate):
    currencies = parse_pair(pair)
    if currencies is None:
        return None
    return money(Decimal(base_amount) * Decimal(rate), currencies[1])


def gain(direction, notional, contract_rate, fixing_rate):
    """Unrounded quote-currency result of one trade, or None for an unknown direction (SPEC 7.2, 7.3)."""
    if direction != "BUY" and direction != "SELL":
        return None
    difference = Decimal(fixing_rate) - Decimal(contract_rate)
    if direction == "SELL":
        difference = -difference
    return Decimal(notional) * difference


def settlement_amount(pair, direction, notional, contract_rate, fixing_rate):
    currencies = parse_pair(pair)
    amount = gain(direction, notional, contract_rate, fixing_rate)
    if currencies is None or amount is None:
        return None
    return money(amount, currencies[1])


def settlement_in_base(pair, direction, notional, contract_rate, fixing_rate):
    """The unrounded quote result divided by the fixing rate, rounded in the base currency (SPEC 7.4)."""
    currencies = parse_pair(pair)
    amount = gain(direction, notional, contract_rate, fixing_rate)
    if currencies is None or amount is None:
        return None
    return money(amount / Decimal(fixing_rate), currencies[0])


def net_settlement(pair, trades, fixing_rate):
    """Sum the unrounded results of every trade, then round once (SPEC 7.5)."""
    currencies = parse_pair(pair)
    if currencies is None:
        return None
    total = Decimal(0)
    for trade in trades:
        amount = gain(trade["direction"], trade["notional"], trade["rate"], fixing_rate)
        if amount is None:
            return None
        total = total + amount
    return money(total, currencies[1])
