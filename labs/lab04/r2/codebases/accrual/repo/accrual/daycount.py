"""Day count fractions (SPEC section 6). Internal fractions are Decimal."""
from datetime import date
from decimal import Decimal
from accrual.calendars import to_date
from accrual.conventions import BASIS_ALIASES
from accrual.schedule import add_months, days_in_month


def days_between(start, end):
    return (end - start).days


def days_in_year(year):
    return 366 if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0 else 365


def is_last_of_february(day):
    return day.month == 2 and day.day == days_in_month(day.year, 2)


def thirty_360(y1, m1, d1, y2, m2, d2):
    return Decimal(360 * (y2 - y1) + 30 * (m2 - m1) + (d2 - d1)) / Decimal(360)


def act_360(start, end):
    return Decimal(days_between(start, end)) / Decimal(360)


def act_365f(start, end):
    return Decimal(days_between(start, end)) / Decimal(365)


def act_act_isda(start, end):
    """Days in each calendar year over that year's length (SPEC 6.4)."""
    if start.year == end.year:
        return Decimal(days_between(start, end)) / Decimal(days_in_year(start.year))
    total = Decimal(days_between(start, date(start.year + 1, 1, 1))) / Decimal(days_in_year(start.year))
    total += Decimal(end.year - start.year - 1)
    total += Decimal(days_between(date(end.year, 1, 1), end)) / Decimal(days_in_year(end.year))
    return total


def thirty_360_us(start, end, eom):
    """30/360 US (bond basis) with the February end-of-month rules (SPEC 6.5)."""
    d1 = start.day
    d2 = end.day
    if eom and is_last_of_february(start) and is_last_of_february(end):
        d2 = 30
    if eom and is_last_of_february(start):
        d1 = 30
    if d2 == 31 and d1 >= 30:
        d2 = 30
    if d1 == 31:
        d1 = 30
    return thirty_360(start.year, start.month, d1, end.year, end.month, d2)


def thirty_e_360(start, end):
    d1 = min(start.day, 30)
    d2 = min(end.day, 30)
    return thirty_360(start.year, start.month, d1, end.year, end.month, d2)


def thirty_e_360_isda(start, end, termination):
    """30E/360 ISDA: month end becomes 30, except a February termination date (SPEC 6.7)."""
    d1 = 30 if start.day == days_in_month(start.year, start.month) else start.day
    d2 = end.day
    if d2 == days_in_month(end.year, end.month) and not (end == termination and end.month == 2):
        d2 = 30
    return thirty_360(start.year, start.month, d1, end.year, end.month, d2)


def act_act_icma(start, end, period_start, period_end, frequency, eom):
    """ACT/ACT ICMA over notional regular periods rolled back from period_end (SPEC 6.8)."""
    step = 12 // frequency
    total = Decimal(0)
    count = 0
    notional_end = period_end
    while notional_end > period_start:
        count += 1
        notional_start = add_months(period_end, -step * count, eom)
        overlap_start = max(start, notional_start, period_start)
        overlap_end = min(end, notional_end)
        if overlap_end > overlap_start:
            days = days_between(overlap_start, overlap_end)
            total += Decimal(days) / (Decimal(frequency) * Decimal(days_between(notional_start, notional_end)))
        notional_end = notional_start
    return total


def fraction(basis, start, end, eom=False, termination=None, period_start=None, period_end=None, frequency=None):
    name = BASIS_ALIASES.get(basis.strip().upper())
    start = to_date(start)
    end = to_date(end)
    if name == "ACT/360":
        return act_360(start, end)
    if name == "ACT/365F":
        return act_365f(start, end)
    if name == "ACT/ACT ISDA":
        return act_act_isda(start, end)
    if name == "30/360 US":
        return thirty_360_us(start, end, eom)
    if name == "30E/360":
        return thirty_e_360(start, end)
    if name == "30E/360 ISDA":
        return thirty_e_360_isda(start, end, to_date(termination))
    if name == "ACT/ACT ICMA":
        return act_act_icma(start, end, to_date(period_start), to_date(period_end), frequency, eom)
    return None


def year_fraction(basis, start, end, eom=False, termination=None, period_start=None, period_end=None, frequency=None):
    """Public entry point: a float, or None for an unknown basis (SPEC 6.2)."""
    value = fraction(basis, start, end, eom, termination, period_start, period_end, frequency)
    if value is None:
        return None
    return float(value)
