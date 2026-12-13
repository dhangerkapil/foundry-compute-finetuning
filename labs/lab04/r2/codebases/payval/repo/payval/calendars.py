"""Settlement calendars for 2025 and 2026, and business-day rolls (SPEC 6)."""
from datetime import date, timedelta

# SPEC 6.1: TARGET2 closing days. Weekends are closed as well.
TARGET2_HOLIDAYS = [
    "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-01", "2025-12-25", "2025-12-26",
    "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-01", "2026-12-25", "2026-12-26",
]
# SPEC 6.2: Fedwire Funds Service closing days (Federal Reserve Bank holidays).
FEDWIRE_HOLIDAYS = [
    "2025-01-01", "2025-01-20", "2025-02-17", "2025-05-26", "2025-06-19",
    "2025-07-04", "2025-09-01", "2025-10-13", "2025-11-11", "2025-11-27", "2025-12-25",
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25", "2026-06-19",
    "2026-09-07", "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25",
]
# SPEC 6.3: CHAPS / England and Wales bank holidays, with substitute days.
UK_HOLIDAYS = [
    "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-05", "2025-05-26",
    "2025-08-25", "2025-12-25", "2025-12-26",
    "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-04", "2026-05-25",
    "2026-08-31", "2026-12-25", "2026-12-28",
]
CALENDARS = {"TARGET2": TARGET2_HOLIDAYS, "FEDWIRE": FEDWIRE_HOLIDAYS, "UK": UK_HOLIDAYS}
# SPEC 6.4: the settlement calendar of each supported currency.
CURRENCY_CALENDAR = {"EUR": "TARGET2", "USD": "FEDWIRE", "GBP": "UK"}
COVERED_YEARS = [2025, 2026]


def holidays(name):
    return CALENDARS.get(name, [])


def is_weekend(day):
    return day.weekday() >= 5


def is_business_day(day, names):
    """SPEC 6.5: a joint calendar is open only when every named calendar is open."""
    if is_weekend(day):
        return False
    stamp = day.isoformat()
    for name in names:
        if stamp in holidays(name):
            return False
    return True


def covered(day):
    return day.year in COVERED_YEARS


def next_business_day(day, names):
    """SPEC 6.6: the first business day strictly after day."""
    moved = day + timedelta(days=1)
    steps = 0
    while not is_business_day(moved, names) and steps < 20:
        moved = moved + timedelta(days=1)
        steps = steps + 1
    return moved


def adjust_following(day, names):
    """SPEC 6.6: day itself when it is a business day, else the next business day."""
    if is_business_day(day, names):
        return day
    return next_business_day(day, names)


def add_business_days(day, count, names):
    """SPEC 6.7: T+n, counting only business days of the joint calendar."""
    moved = adjust_following(day, names)
    steps = 0
    while steps < count:
        moved = next_business_day(moved, names)
        steps = steps + 1
    return moved


def calendars_for(currencies):
    """SPEC 6.4: the joint calendar names of one or two currencies, sorted."""
    names = []
    for currency in currencies:
        name = CURRENCY_CALENDAR.get(currency)
        if name is not None and name not in names:
            names.append(name)
    return sorted(names)


def business_day_report(day_text, names):
    day = date.fromisoformat(day_text)
    return {"date": day_text, "business_day": is_business_day(day, names),
            "covered": covered(day), "adjusted": adjust_following(day, names).isoformat()}
