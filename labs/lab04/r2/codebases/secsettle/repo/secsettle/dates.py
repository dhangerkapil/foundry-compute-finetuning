"""Business-day arithmetic, late-trade cut-off and month-end flags (SPEC 4)."""
from datetime import date, timedelta
from secsettle.calendars import is_business_day


def minutes(hhmm):
    """Convert local time "HH:MM" to minutes after midnight."""
    hours, mins = hhmm.split(":")
    return int(hours) * 60 + int(mins)


def roll_forward(day, calendars):
    """Following convention: the first business day on or after day."""
    while not is_business_day(day, calendars):
        day = day + timedelta(days=1)
    return day


def add_business_days(start, n, calendars):
    """Move forward n business days; start itself is never counted (SPEC 4.1)."""
    day = start
    remaining = n
    while remaining > 0:
        day += timedelta(days=1)
        if is_business_day(day, calendars):
            remaining -= 1
    return day


def effective_trade_date(trade_date, booked_time, cutoff, calendars):
    """Trade date after the late-trade rule (SPEC 4.2).

    A trade booked at or after the cut-off belongs to the next business day.
    A trade booked on a non-business day belongs to the next business day.
    """
    day = date.fromisoformat(trade_date)
    if not is_business_day(day, calendars):
        return roll_forward(day, calendars)
    if minutes(booked_time) >= minutes(cutoff):
        return add_business_days(day, 1, calendars)
    return day


def settles_next_month(trade_day, settle_day):
    """True when settlement falls in a later calendar month than the trade (SPEC 4.3)."""
    return (settle_day.year, settle_day.month) != (trade_day.year, trade_day.month)
