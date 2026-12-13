"""Holiday calendars (SPEC section 3). Saturday and Sunday are never business days."""
from datetime import date
from accrual.conventions import CURRENCY_CALENDARS

HOLIDAYS = {
    "TARGET2": {
        "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-01", "2025-12-25", "2025-12-26",
        "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-01", "2026-12-25", "2026-12-26",
    },
    "USNY": {
        "2025-01-01", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19",
        "2025-07-04", "2025-09-01", "2025-10-13", "2025-11-11", "2025-11-27", "2025-12-25",
        "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19",
        "2026-07-03", "2026-09-07", "2026-10-12", "2026-11-11", "2026-11-26", "2026-12-25",
    },
    "GBLO": {
        "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-05", "2025-05-26", "2025-08-25",
        "2025-12-25", "2025-12-26",
        "2026-01-01", "2026-04-03", "2026-04-06", "2026-05-04", "2026-05-25", "2026-08-31",
        "2026-12-25", "2026-12-28",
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


def calendars_for(currency, extra_centres=None):
    """Calendars for a currency plus any extra payment centres, without duplicates."""
    names = list(CURRENCY_CALENDARS[currency])
    for name in extra_centres or []:
        if name not in names:
            names.append(name)
    return names
