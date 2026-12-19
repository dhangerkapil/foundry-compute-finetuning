"""Coupon schedule generation (SPEC section 5)."""
from datetime import date
from accrual.bdc import adjust_date
from accrual.calendars import to_date


def days_in_month(year, month):
    if month == 12:
        return 31
    return (date(year, month + 1, 1) - date(year, month, 1)).days


def is_month_end(day):
    return day.day == days_in_month(day.year, day.month)


def add_months(day, months, eom):
    """Move by whole months, clamping to month end; with eom, month end stays month end."""
    index = day.year * 12 + (day.month - 1) + months
    year, month = divmod(index, 12)
    month += 1
    last = days_in_month(year, month)
    if eom and is_month_end(day):
        return date(year, month, last)
    return date(year, month, min(day.day, last))


def coupon_schedule(effective, maturity, frequency, convention, calendar_names, eom):
    """Roll backward from maturity; any short stub is the first period (SPEC 5.1)."""
    effective = to_date(effective)
    maturity = to_date(maturity)
    step = 12 // frequency
    dates = [maturity]
    count = 1
    while True:
        candidate = add_months(maturity, -step * count, eom)
        if candidate <= effective:
            break
        dates.insert(0, candidate)
        count += 1
    dates.insert(0, effective)
    adjusted = [adjust_date(d, convention, calendar_names) for d in dates]
    periods = []
    for index in range(len(dates) - 1):
        start = dates[index]
        end = dates[index + 1]
        regular_start = add_months(maturity, -step * (len(dates) - 1 - index), eom)
        periods.append({
            "accrual_start": start.isoformat(),
            "accrual_end": end.isoformat(),
            "payment_date": adjusted[index + 1].isoformat(),
            "stub": start != regular_start,
        })
    return periods
