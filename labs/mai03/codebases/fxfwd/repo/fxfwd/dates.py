"""Currency pairs, spot dates and forward value dates (SPEC sections 2, 4 and 5)."""
from datetime import date, timedelta
from fxfwd.conventions import CURRENCY_CALENDARS, SPOT_LAG, T1_PAIRS, DAY_TENORS, MONTHS_PER_YEAR
from fxfwd.calendars import to_date, is_business_day, calendars_for, roll_forward, roll_backward, next_business_day


def parse_pair(pair):
    """'EUR/USD', 'eurusd' or ' EURUSD ' give ['EUR', 'USD']; None otherwise (SPEC 2.1)."""
    if not isinstance(pair, str):
        return None
    text = pair.strip().upper().replace("/", "")
    if len(text) != 6:
        return None
    base = text[:3]
    quote = text[3:]
    if base == quote or base not in CURRENCY_CALENDARS or quote not in CURRENCY_CALENDARS:
        return None
    return [base, quote]


def spot_lag(pair):
    """1 business day for T1_PAIRS in either order, otherwise SPOT_LAG (SPEC 4.1)."""
    currencies = parse_pair(pair)
    if currencies is None:
        return None
    joined = [currencies[0] + currencies[1], currencies[1] + currencies[0]]
    if joined[0] in T1_PAIRS or joined[1] in T1_PAIRS:
        return 1
    return SPOT_LAG


def spot_of(currencies, lag, trade):
    """Count non-USD business days, then land on a joint day with USNY (SPEC 4.2, 4.3)."""
    counting = calendars_for([c for c in currencies if c != "USD"], False)
    settle = calendars_for(currencies, True)
    day = trade
    counted = 0
    while counted < lag:
        day = day + timedelta(days=1)
        if is_business_day(day, counting):
            counted += 1
    return roll_forward(day, settle)


def spot_date(pair, trade_date):
    currencies = parse_pair(pair)
    if currencies is None:
        return None
    return spot_of(currencies, spot_lag(pair), to_date(trade_date)).isoformat()


def month_length(year, month):
    if month == 12:
        return 31
    return (date(year, month + 1, 1) - timedelta(days=1)).day


def add_months(day, months):
    """Same day of month, capped at the target month's length (SPEC 5.2)."""
    total = day.month - 1 + months
    year = day.year + total // 12
    month = total % 12 + 1
    return date(year, month, min(day.day, month_length(year, month)))


def last_business_day(year, month, calendar_names):
    return roll_backward(date(year, month, month_length(year, month)), calendar_names)


def modified_following(day, calendar_names):
    rolled = roll_forward(day, calendar_names)
    if rolled.month != day.month:
        rolled = roll_backward(day, calendar_names)
    return rolled


def parse_tenor(tenor):
    """['ON', 0] style day tenors, ['W', n] for weeks, ['M', n] for months and years; None otherwise."""
    if not isinstance(tenor, str):
        return None
    text = tenor.strip().upper()
    if text in DAY_TENORS:
        return [text, 0]
    if len(text) < 2 or not text[:-1].isdigit():
        return None
    count = int(text[:-1])
    unit = text[-1]
    if count < 1:
        return None
    if unit == "W":
        return ["W", count]
    if unit == "M":
        return ["M", count]
    if unit == "Y":
        return ["M", MONTHS_PER_YEAR * count]
    return None


def value_date(pair, trade_date, tenor):
    """Value date of a tenor; month tenors count from spot (SPEC 5.1, 5.2)."""
    currencies = parse_pair(pair)
    parsed = parse_tenor(tenor)
    if currencies is None or parsed is None:
        return None
    trade = to_date(trade_date)
    names = calendars_for(currencies, True)
    spot = spot_of(currencies, spot_lag(pair), trade)
    unit = parsed[0]
    count = parsed[1]
    if unit == "ON":
        result = next_business_day(trade, names)
    elif unit == "TN" or unit == "SP":
        result = spot
    elif unit == "SN":
        result = next_business_day(spot, names)
    elif unit == "W":
        result = roll_forward(spot + timedelta(days=7 * count), names)
    elif spot == last_business_day(spot.year, spot.month, names):
        target = add_months(spot, count)
        result = last_business_day(target.year, target.month, names)
    else:
        result = modified_following(add_months(spot, count), names)
    return result.isoformat()
