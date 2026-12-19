"""Holiday calendars (SPEC section 3). Saturday and Sunday are never business days."""
from datetime import date, timedelta
from fxfwd.conventions import CURRENCY_CALENDARS

HOLIDAYS = {
    "TARGET2": {
        "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-01", "2025-12-25", "2025-12-26",
        "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-01", "2026-12-25", "2026-12-26",
    },
    "USNY": {
        "2025-01-01", "2025-01-20", "2025-02-17", "2025-05-26", "2025-06-19", "2025-07-04",
        "2025-09-01", "2025-10-13", "2025-11-11", "2025-11-27", "2025-12-25",
        "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25", "2026-06-19", "2026-09-07",
        "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25",
    },
    "GBLO": {
        "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-05", "2025-05-26", "2025-08-25",
        "2025-12-25", "2025-12-26",
        "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-04", "2026-05-25", "2026-08-31",
        "2026-12-25", "2026-12-28",
    },
    "CATO": {
        "2025-01-01", "2025-02-17", "2025-04-18", "2025-05-19", "2025-07-01", "2025-08-04",
        "2025-09-01", "2025-10-13", "2025-11-11", "2025-12-25", "2025-12-26",
        "2026-01-01", "2026-02-16", "2026-04-03", "2026-05-18", "2026-07-01", "2026-08-03",
        "2026-09-07", "2026-10-12", "2026-11-11", "2026-12-25", "2026-12-28",
    },
    "JPTO": {
        "2025-01-01", "2025-01-02", "2025-01-03", "2025-01-13", "2025-02-11", "2025-02-24",
        "2025-03-20", "2025-04-29", "2025-05-05", "2025-05-06", "2025-07-21", "2025-08-11",
        "2025-09-15", "2025-09-23", "2025-10-13", "2025-11-03", "2025-11-24", "2025-12-31",
        "2026-01-01", "2026-01-02", "2026-01-12", "2026-02-11", "2026-02-23", "2026-03-20",
        "2026-04-29", "2026-05-04", "2026-05-05", "2026-05-06", "2026-07-20", "2026-08-11",
        "2026-09-21", "2026-09-22", "2026-09-23", "2026-10-12", "2026-11-03", "2026-11-23",
        "2026-12-31",
    },
}


def to_date(value):
    if isinstance(value, str):
        return date.fromisoformat(value)
    return value


def is_business_day(day, calendar_names):
    """A joint calendar: the day must be open in every named calendar (SPEC 3.3)."""
    day = to_date(day)
    if day.weekday() >= 5:
        return False
    for name in calendar_names:
        if day.isoformat() in HOLIDAYS[name]:
            return False
    return True


def calendars_for(currencies, include_usd):
    """Calendars of the currencies in order without duplicates, then USNY when asked (SPEC 3.3)."""
    names = []
    for currency in currencies:
        name = CURRENCY_CALENDARS[currency]
        if name not in names:
            names.append(name)
    if include_usd and "USNY" not in names:
        names.append("USNY")
    return names


def roll_forward(day, calendar_names):
    while not is_business_day(day, calendar_names):
        day = day + timedelta(days=1)
    return day


def roll_backward(day, calendar_names):
    while not is_business_day(day, calendar_names):
        day = day - timedelta(days=1)
    return day


def next_business_day(day, calendar_names):
    """The first business day strictly after day."""
    return roll_forward(to_date(day) + timedelta(days=1), calendar_names)
