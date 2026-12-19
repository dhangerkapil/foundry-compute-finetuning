"""Accrued interest on bonds and interest on deposits (SPEC section 7)."""
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from accrual.bdc import roll_forward
from accrual.calendars import to_date, calendars_for
from accrual.conventions import MINOR_UNITS, RATE_DAY_BASIS
from accrual.daycount import fraction, days_between
from accrual.schedule import coupon_schedule


def round_amount(amount, currency):
    """Round half away from zero to the currency's minor units (SPEC 2.2)."""
    places = MINOR_UNITS[currency]
    return amount.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def money(amount, currency):
    return str(round_amount(amount, currency))


def payment_dates(effective, maturity, frequency, convention, currency, eom):
    names = calendars_for(currency)
    periods = coupon_schedule(effective, maturity, frequency, convention, names, eom)
    return [period["payment_date"] for period in periods]


def accrued_interest(notional, coupon_rate, basis, settlement, effective, maturity, frequency, currency, convention, eom):
    """Accrued from the unadjusted start of the current period to settlement (SPEC 7.1)."""
    settlement = to_date(settlement)
    periods = coupon_schedule(effective, maturity, frequency, convention, calendars_for(currency), eom)
    for period in periods:
        start = to_date(period["accrual_start"])
        end = to_date(period["accrual_end"])
        if start <= settlement < end:
            value = fraction(basis, start, settlement, eom, maturity, start, end, frequency)
            amount = Decimal(notional) * Decimal(coupon_rate) / Decimal(100) * value
            return {
                "period_start": start.isoformat(),
                "period_end": end.isoformat(),
                "stub": period["stub"],
                "accrued": money(amount, currency),
            }
    return None


def simple_interest(principal, annual_rate, start, end, basis, currency):
    """Simple interest; negative rates give negative interest, no floor (SPEC 7.2)."""
    rate = Decimal(annual_rate) / Decimal(100)
    amount = Decimal(principal) * rate * fraction(basis, start, end)
    return money(amount, currency)


def compounded_in_arrears(principal, fixings, start, end, index, currency):
    """Overnight rate compounded in arrears, no lookback (SPEC 7.3)."""
    start = to_date(start)
    end = to_date(end)
    names = calendars_for(currency)
    basis = Decimal(RATE_DAY_BASIS[index])
    factor = Decimal(1)
    day = start
    while day < end:
        following = roll_forward(day + timedelta(days=1), names)
        if following > end:
            following = end
        weight = days_between(day, following)
        rate = Decimal(fixings[day.isoformat()]) / Decimal(100)
        factor = factor * (Decimal(1) + rate * Decimal(weight) / basis)
        day = following
    return money(Decimal(principal) * (factor - Decimal(1)), currency)
