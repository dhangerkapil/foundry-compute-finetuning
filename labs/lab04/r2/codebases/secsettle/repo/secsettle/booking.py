"""Trade booking: identifier, effective trade date and settlement date (SPEC 7)."""
from secsettle.identifiers import validate_identifier, to_isin
from secsettle.calendars import MARKET_CALENDAR, CURRENCY_CALENDAR
from secsettle.dates import effective_trade_date, add_business_days, settles_next_month
from secsettle.rules import settlement_cycle, fx_spot_date, fx_spot_lag, MARKET_CLOSE, FX_CUTOFF


def book_security_trade(trade):
    """Book a securities trade dict; see SPEC 7.1 for fields and outputs."""
    market = trade["market"]
    if market not in MARKET_CALENDAR:
        return {"status": "REJECTED", "errors": ["UNSUPPORTED_MARKET"]}
    calendars = [MARKET_CALENDAR[market]]
    errors = []
    reasons = validate_identifier(trade["id_type"], trade["identifier"])
    for reason in reasons:
        errors.append("IDENTIFIER_" + reason)
    isin = None
    if not reasons:
        isin = to_isin(trade["id_type"], trade["identifier"], market)
        if isin is None:
            errors.append("NO_ISIN")
    cutoff = MARKET_CLOSE[market]
    trade_day = effective_trade_date(trade["trade_date"], trade["booked_time"], cutoff, calendars)
    cycle = settlement_cycle(trade["asset_class"], market, trade_day.isoformat())
    if cycle is None:
        errors.append("UNSUPPORTED_ASSET_CLASS")
    if errors:
        return {"status": "REJECTED", "errors": errors}
    settle = add_business_days(trade_day, cycle, calendars)
    return {"status": "BOOKED", "isin": isin, "trade_date": trade_day.isoformat(),
            "settlement_date": settle.isoformat(), "cycle": cycle,
            "settles_next_month": settles_next_month(trade_day, settle), "errors": []}


def book_fx_trade(trade):
    """Book an FX spot trade dict; see SPEC 7.2."""
    pair = trade["pair"].upper()
    base, quote = pair[:3], pair[3:]
    if len(pair) != 6 or base == quote or base not in CURRENCY_CALENDAR or quote not in CURRENCY_CALENDAR:
        return {"status": "REJECTED", "errors": ["UNSUPPORTED_PAIR"]}
    trade_day = effective_trade_date(trade["trade_date"], trade["booked_time"], FX_CUTOFF, [])
    value_day = fx_spot_date(pair, trade_day)
    return {"status": "BOOKED", "trade_date": trade_day.isoformat(),
            "value_date": value_day.isoformat(), "lag": fx_spot_lag(base, quote),
            "settles_next_month": settles_next_month(trade_day, value_day), "errors": []}
