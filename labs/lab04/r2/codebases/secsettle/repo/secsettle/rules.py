"""Settlement cycles by asset class and market, and FX spot dates (SPEC 5 and 6)."""
from secsettle.calendars import CURRENCY_CALENDAR
from secsettle.dates import add_business_days

# First trade date settled on the shortened cycle, by market.
T1_START = {"US": "2024-05-28", "CA": "2024-05-27"}
T1_MOVE_CLASSES = ["EQUITY", "CORP_BOND"]
LEGACY_CYCLE = 2

SETTLEMENT_CYCLES = {
    "EQUITY": {"US": 1, "CA": 1, "GB": 2, "DE": 2, "FR": 2, "NL": 2, "JP": 2},
    "CORP_BOND": {"US": 1, "GB": 2, "DE": 2, "FR": 2},
    "GOVT_BOND": {"US": 1, "GB": 1, "DE": 2, "FR": 2},
}

# Local market close used as the late-trade cut-off.
MARKET_CLOSE = {
    "US": "16:00",
    "CA": "16:00",
    "GB": "16:30",
    "DE": "17:30",
    "FR": "17:30",
    "NL": "17:30",
    "JP": "15:30",
}

# FX trade date rolls at 17:00 New York time.
FX_CUTOFF = "17:00"
FX_SPOT_LAG = 2
T1_FX_CURRENCIES = ["CAD"]


def settlement_cycle(asset_class, market, trade_date):
    """Business days from trade date to settlement, or None if unsupported (SPEC 5)."""
    cycles = SETTLEMENT_CYCLES.get(asset_class)
    if cycles is None or market not in cycles:
        return None
    start = T1_START.get(market)
    if start is not None and asset_class in T1_MOVE_CLASSES and trade_date < start:
        return LEGACY_CYCLE
    return cycles[market]


def fx_spot_lag(base, quote):
    """T+1 for USD against a T+1 currency, otherwise T+2 (SPEC 6.1)."""
    if base == "USD" and quote in T1_FX_CURRENCIES:
        return 1
    if quote == "USD" and base in T1_FX_CURRENCIES:
        return 1
    return FX_SPOT_LAG


def fx_spot_date(pair, trade_day):
    """Spot value date for "CCY1CCY2" traded on trade_day (SPEC 6.2)."""
    base, quote = pair[:3], pair[3:]
    lag = fx_spot_lag(base, quote)
    non_usd = [CURRENCY_CALENDAR[c] for c in (base, quote) if c != "USD"]
    spot_calendars = non_usd + ["US"]
    day = add_business_days(trade_day, lag - 1, non_usd)
    return add_business_days(day, 1, spot_calendars)
