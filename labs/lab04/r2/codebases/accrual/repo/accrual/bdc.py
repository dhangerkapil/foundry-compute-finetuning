"""Business day conventions (SPEC section 4)."""
from datetime import timedelta
from accrual.calendars import is_business_day, to_date


def roll_forward(day, calendar_names):
    while not is_business_day(day, calendar_names):
        day = day + timedelta(days=1)
    return day


def roll_backward(day, calendar_names):
    while not is_business_day(day, calendar_names):
        day = day - timedelta(days=1)
    return day


def adjust_date(day, convention, calendar_names):
    day = to_date(day)
    if convention == "UNADJUSTED":
        return day
    if convention == "FOLLOWING":
        return roll_forward(day, calendar_names)
    if convention == "PRECEDING":
        return roll_backward(day, calendar_names)
    if convention == "MODIFIED_FOLLOWING":
        rolled = roll_forward(day, calendar_names)
        if rolled.month != day.month:
            rolled = roll_backward(day, calendar_names)
        return rolled
    if convention == "MODIFIED_PRECEDING":
        rolled = roll_backward(day, calendar_names)
        if rolled.month != day.month:
            rolled = roll_forward(day, calendar_names)
        return rolled
    return None


def adjust(day, convention, calendar_names):
    """ISO date in, ISO date out. An unknown convention returns None (SPEC 4.2)."""
    result = adjust_date(day, convention, calendar_names)
    if result is None:
        return None
    return result.isoformat()
