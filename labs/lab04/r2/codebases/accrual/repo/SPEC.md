# Accrual engine specification (internal, revision 4)

This library computes accrued interest, coupon schedules and deposit interest
for the fixed income desk. It is a workshop teaching contract, not a complete
market standard. Every rule below is testable.

## 1. Scope and types

1.1 Dates travel as ISO 8601 strings (`"2025-03-31"`) at the public boundary.
1.2 Amounts and rates travel as decimal strings (`"1000000"`, `"3.875"`).
    Rates are percentages: `"3.875"` means 3.875 per cent a year.
1.3 Day count fractions are returned as floats; money is returned as a decimal
    string already rounded to the currency's minor units.
1.4 An unknown convention or basis returns `None`. The library never raises.

## 2. Currencies

2.1 `MINOR_UNITS` gives the ISO 4217 minor units used for rounding:
    EUR 2, USD 2, GBP 2, CHF 2, JPY 0. JPY is a zero-decimal currency, so a
    JPY amount is rounded to whole yen.
2.2 Money is rounded once, at the end of a calculation, half away from zero
    (`ROUND_HALF_UP` on a positive magnitude; -0.005 rounds to -0.01).
    Never round an intermediate day count fraction or factor.

## 3. Calendars

3.1 Saturday and Sunday are never business days.
3.2 `CURRENCY_CALENDARS` maps a currency to its settlement calendars:
    EUR to `TARGET2`, USD to `USNY`, GBP to `GBLO`.
3.3 A joint calendar is open only when every named calendar is open.
3.4 `calendars_for(currency, extra_centres)` returns the currency's calendars
    followed by any extra payment centres, in order and without duplicates.
3.5 Published dates in scope are 2025 and 2026 only. Examples: TARGET2 is
    closed on 1 May; USNY is open on 1 May but closed on Thanksgiving
    (27 November 2025); GBLO is closed on the late summer bank holiday
    (25 August 2025) and on 28 December 2026 (Boxing Day substitute).

## 4. Business day conventions

4.1 `adjust(day, convention, calendars)` takes and returns an ISO date.
    - `UNADJUSTED` returns the day unchanged, even on a weekend or holiday.
    - `FOLLOWING` moves forward to the next business day.
    - `PRECEDING` moves back to the previous business day.
    - `MODIFIED_FOLLOWING` moves forward, but if that crosses into the next
      calendar month it moves back from the original day instead.
    - `MODIFIED_PRECEDING` moves back, but if that crosses into the previous
      calendar month it moves forward from the original day instead.
4.2 An unknown convention returns `None`.
4.3 Worked example: 31 May 2025 is a Saturday. Under `MODIFIED_FOLLOWING`
    with TARGET2 the result is 30 May 2025, because 2 June is a new month.
    Under `FOLLOWING` the result is 2 June 2025.

## 5. Schedules

5.1 `coupon_schedule(effective, maturity, frequency, convention, calendars,
    eom)` rolls backward from maturity in whole months (12 / frequency).
    Any irregular period is therefore the first one, a front stub.
5.2 Every roll date is maturity moved back by a whole number of steps, never
    the previous roll date moved back again, clamped to the length of the
    target month. A 30 August 2026 maturity rolls to 28 February 2026 and
    30 August 2025. When `eom` is true and maturity is the last day of its
    month, every roll date is the last day of its month: a 28 February 2026
    maturity rolls to 31 August 2025.
5.3 Each period reports `accrual_start`, `accrual_end`, `payment_date` and
    `stub`. The accrual dates are unadjusted. The payment date is the period
    end adjusted by the convention and calendars.
5.4 A period is a stub when its start is not the regular roll date, that is
    not maturity rolled back under rule 5.2 by one more step than its end.
5.5 Accrual always uses the unadjusted dates, never the payment dates.

## 6. Day count fractions

6.1 `BASIS_ALIASES` normalises the trade feed's names. `A360` and `ACT/360`
    are the same basis; `BOND BASIS` is `30/360 US`; `EUROBOND BASIS` is
    `30E/360`. Matching is case insensitive after trimming.
6.2 `year_fraction(basis, start, end, ...)` returns a float, or `None` for an
    unknown basis.
6.3 `ACT/360` is actual days over 360; `ACT/365F` is actual days over 365.
    Actual days are end minus start, so a same-day period is zero and
    1 January to 1 February 2025 is 31 days.
6.4 `ACT/ACT ISDA` splits the period at each 1 January and divides each part
    by the length of its own calendar year, 366 in a leap year. A period from
    15 December 2024 to 15 January 2025 is 17/366 + 14/365.
6.5 `30/360 US` (bond basis): with D1 and D2 the day numbers,
    the fraction is (360 (Y2 - Y1) + 30 (M2 - M1) + (D2 - D1)) / 360, after:
    - if `eom` and both dates are the last day of February, D2 becomes 30;
    - if `eom` and the start is the last day of February, D1 becomes 30;
    - if D2 is 31 and D1 is 30 or 31, D2 becomes 30;
    - if D1 is 31, D1 becomes 30.
    The February rules apply only when `eom` is set for the trade.
6.6 `30E/360` (Eurobond basis) is the same formula with D1 and D2 each capped
    at 30, with no February rule. 28 February to 31 August 2025 is therefore
    182/360 under 30E/360 and, with `eom`, 180/360 under 30/360 US.
6.7 `30E/360 ISDA` sets D1 to 30 when the start is the last day of its month,
    and D2 to 30 when the end is the last day of its month, except when that
    end date is the termination date and falls in February.
6.8 `ACT/ACT ICMA` divides actual days by the frequency times the actual
    length of the notional regular period that contains them. Notional
    periods are rolled back from the period end by 12 / frequency months
    under rule 5.2, so a long or short first coupon is measured against the
    notional periods it spans, not against its own actual length.

## 7. Interest

7.1 `accrued_interest(...)` finds the period with
    `accrual_start <= settlement < accrual_end`, computes the day count
    fraction from the unadjusted period start to settlement, multiplies by
    notional and the coupon rate in per cent, and rounds once. It returns the
    period start, period end, the stub flag and the accrued amount. A
    settlement outside every period returns `None`. For `ACT/ACT ICMA` the
    containing period is the reference period.
7.2 `simple_interest(principal, annual_rate, start, end, basis, currency)` is
    principal times the rate times the day count fraction. A negative rate
    gives a negative amount; there is no zero floor.
7.3 `compounded_in_arrears(principal, fixings, start, end, index, currency)`
    compounds the overnight fixing of each business day over the days until
    the next business day, with no lookback and no observation shift. The
    weight of a fixing is the number of calendar days to the next business
    day, so a Friday fixing carries three days over a normal weekend. The
    day basis comes from `RATE_DAY_BASIS`: ESTR 360, SOFR 360, SONIA 365.
    The interest is principal times (compounded factor - 1), rounded once.
