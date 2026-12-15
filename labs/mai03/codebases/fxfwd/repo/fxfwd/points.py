"""Forward points, outright rates and broken-date interpolation (SPEC section 6)."""
from decimal import Decimal, ROUND_HALF_UP
from fxfwd.conventions import PIP_FACTOR, DEFAULT_PIP_FACTOR, OUTRIGHT_DECIMALS
from fxfwd.calendars import to_date
from fxfwd.dates import parse_pair, parse_tenor, spot_date, value_date


def round_half_up(value, places):
    return value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def pip_factor(pair):
    """100 when the quote currency is JPY, otherwise 10000 (SPEC 6.1)."""
    currencies = parse_pair(pair)
    if currencies is None:
        return None
    return PIP_FACTOR.get(currencies[1], DEFAULT_PIP_FACTOR)


def outright(pair, spot_rate, points):
    """Spot plus signed points over the pip factor, rounded by pip factor (SPEC 6.2)."""
    factor = pip_factor(pair)
    if factor is None:
        return None
    rate = Decimal(spot_rate) + Decimal(points) / Decimal(factor)
    return str(round_half_up(rate, OUTRIGHT_DECIMALS[factor]))


def points_between(pair, spot_rate, outright_rate):
    factor = pip_factor(pair)
    if factor is None:
        return None
    return str(round_half_up((Decimal(outright_rate) - Decimal(spot_rate)) * Decimal(factor), 2))


def forward_side(points):
    value = Decimal(points)
    if value > 0:
        return "PREMIUM"
    if value < 0:
        return "DISCOUNT"
    return "PAR"


def is_number(text):
    body = text
    if body[:1] == "+" or body[:1] == "-":
        body = body[1:]
    if body == "" or body.count(".") > 1:
        return False
    digits = body.replace(".", "")
    return digits != "" and digits.isdigit()


def parse_points(quote):
    """Two-way points quote; unsigned quotes with bid above ask are negative (SPEC 6.5)."""
    if not isinstance(quote, str) or quote.count("/") != 1:
        return {"ok": False, "errors": ["FORMAT"]}
    parts = quote.split("/")
    bid_text = parts[0].strip()
    ask_text = parts[1].strip()
    if not is_number(bid_text) or not is_number(ask_text):
        return {"ok": False, "errors": ["FORMAT"]}
    bid = Decimal(bid_text)
    ask = Decimal(ask_text)
    signed = bid_text[0] in "+-" or ask_text[0] in "+-"
    if not signed and bid > ask:
        bid = -bid
        ask = -ask
    if bid > ask:
        return {"ok": False, "errors": ["CROSSED"]}
    return {"ok": True, "bid": str(bid), "ask": str(ask)}


def interpolate_points(pair, trade_date, target_date, curve):
    """Linear in calendar days from spot, from 0 points at spot, no extrapolation (SPEC 6.6)."""
    spot = spot_date(pair, trade_date)
    if spot is None:
        return None
    spot = to_date(spot)
    pillars = []
    for item in curve:
        parsed = parse_tenor(item[0])
        if parsed is None or parsed[0] not in ["W", "M"]:
            return None
        pillar = to_date(value_date(pair, trade_date, item[0]))
        pillars.append([(pillar - spot).days, Decimal(item[1])])
    pillars.sort()
    days = (to_date(target_date) - spot).days
    if days < 0 or not pillars or days > pillars[-1][0]:
        return None
    previous = [0, Decimal(0)]
    for pillar in pillars:
        if days <= pillar[0]:
            span = pillar[0] - previous[0]
            if span == 0:
                return str(round_half_up(pillar[1], 2))
            value = previous[1] + (pillar[1] - previous[1]) * Decimal(days - previous[0]) / Decimal(span)
            return str(round_half_up(value, 2))
        previous = pillar
    return None


def broken_date_outright(pair, trade_date, target_date, spot_rate, curve):
    points = interpolate_points(pair, trade_date, target_date, curve)
    if points is None:
        return None
    return outright(pair, spot_rate, points)
