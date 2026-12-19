"""Amount tolerances and value-date windows (SPEC section 5)."""
from datetime import date, timedelta
from decimal import Decimal
from math import ceil
from recon.currency import to_minor

ABS_TOLERANCE_MINOR = {"JPY": 1, "KRW": 10, "BHD": 5, "KWD": 5}
DEFAULT_ABS_TOLERANCE_MINOR = 2
FX_TOLERANCE_BPS = 5


def absolute_tolerance(code):
    """Absolute tolerance in minor units of the statement currency (SPEC 5.1)."""
    return ABS_TOLERANCE_MINOR.get(code, DEFAULT_ABS_TOLERANCE_MINOR)


def tolerance_minor(statement_amount, code, fx_converted):
    """Allowed difference in minor units (SPEC 5.2)."""
    allowed = absolute_tolerance(code)
    if not fx_converted:
        return allowed
    units = abs(to_minor(statement_amount, code))
    relative = ceil(Decimal(units) * FX_TOLERANCE_BPS / 10000)
    return max(allowed, int(relative))


def within_tolerance(statement_amount, other_amount, code, fx_converted):
    """True when the two amounts differ by no more than the tolerance."""
    difference = abs(to_minor(statement_amount, code) - to_minor(other_amount, code))
    return difference <= tolerance_minor(statement_amount, code, fx_converted)


def business_days_between(first, second):
    """Weekdays after the earlier date up to and including the later one (SPEC 5.3)."""
    a = date.fromisoformat(first)
    b = date.fromisoformat(second)
    if b < a:
        a, b = b, a
    count = 0
    day = a + timedelta(days=1)
    while day <= b:
        if day.weekday() < 5:
            count += 1
        day = day + timedelta(days=1)
    return count


def dates_within_window(first, second, window):
    return business_days_between(first, second) <= window
