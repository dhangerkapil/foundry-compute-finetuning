# FX forward library specification (internal, revision 3)

This library computes spot and forward value dates, forward outright rates
from points, and cash settlement amounts for the FX operations desk. It is a
workshop teaching contract, not a complete market standard. Every rule below
is testable.

## 1. Scope and types

1.1 Dates travel as ISO 8601 strings (`"2025-03-31"`) at the public boundary.
1.2 Rates, points and amounts travel as decimal strings (`"1.08525"`,
    `"-12.5"`, `"1000000"`). Results are decimal strings too.
1.3 An unknown currency pair, tenor or direction returns `None`. The library
    never raises. Quote parsers return `{"ok": False, "errors": [...]}`.

## 2. Currency pairs and currencies

2.1 A pair names the base currency, then the quote currency: `EURUSD` means
    the price of 1 EUR in USD. `"EUR/USD"`, `"eurusd"` and `" EURUSD "` are
    the same pair. `parse_pair` returns `[base, quote]`, or `None` when the
    text is not two different currencies the desk books.
2.2 Currencies booked: EUR, USD, GBP, CAD, JPY. `MINOR_UNITS` gives their
    ISO 4217 minor units: EUR 2, USD 2, GBP 2, CAD 2, JPY 0. JPY is a
    zero-decimal currency, so a JPY amount is a whole number of yen.
2.3 Money is rounded once, at the end of a calculation, half away from zero
    (`ROUND_HALF_UP` on the magnitude: 2.505 becomes 2.51 and -2.505 becomes
    -2.51). Never round an intermediate amount.

## 3. Calendars

3.1 Saturday and Sunday are never business days.
3.2 `CURRENCY_CALENDARS` maps each currency to its settlement calendar:
    EUR `TARGET2`, USD `USNY`, GBP `GBLO`, CAD `CATO`, JPY `JPTO`.
    `USNY` is the USD settlement calendar and follows the Federal Reserve
    Banks' holiday schedule: it is open on Good Friday, and when a US
    holiday falls on a Saturday it is open on the Friday before.
3.3 A joint calendar is open only when every named calendar is open.
    `calendars_for(currencies, include_usd)` returns the calendars of the
    currencies in order and without duplicates, followed by `USNY` when
    `include_usd` is true and it is not already in the list.
3.4 Published dates in scope are 2025 and 2026 only. Examples: USNY is closed
    on 4 July 2025, 27 November 2025 (Thanksgiving) and 20 January 2025,
    and open on Friday 3 July 2026 (4 July 2026 is a Saturday);
    CATO is closed on 1 July 2025 (Canada Day); JPTO is closed on 5 and
    6 May 2025; GBLO is closed on 26 May 2025; TARGET2 is closed on 25 and
    26 December.

## 4. Spot date

4.1 The spot lag is 2 business days, except for the pairs in `T1_PAIRS`
    (USD and CAD, in either order), which settle spot 1 business day after
    the trade date. `spot_lag(pair)` returns 1 or 2.
4.2 From the trade date, move forward one day at a time and count a day
    only when it is a business day on the calendars of the pair's non-USD
    currencies. For a pair with no USD leg (a cross, for example EURGBP),
    both currencies' calendars apply. A USD holiday does not stop the count.
    Spot is the day on which the count reaches the spot lag.
4.3 The spot date must also be a business day on the joint calendar of both
    currencies and USNY, crosses included. If it is not, it moves forward to
    the next day that is.
4.4 Worked examples. EURUSD traded on Thursday 3 July 2025 counts Friday
    4 July (a US holiday, still a TARGET2 business day) and Monday 7 July:
    spot is 7 July. EURUSD traded on Tuesday 25 November 2025 counts 26 and
    27 November, and 27 November is Thanksgiving, so spot is 28 November.
    A Friday trade with no holidays settles spot on Tuesday.
4.5 `spot_date(pair, trade_date)` returns the ISO spot date.

## 5. Forward value dates

5.1 `value_date(pair, trade_date, tenor)` returns the ISO value date. Tenor
    codes are case insensitive after trimming:
    - `ON`: the first joint business day after the trade date;
    - `TN` and `SP`: the spot date;
    - `SN`: the first joint business day after the spot date;
    - `nW` (n weeks): spot plus 7n calendar days, then moved forward to the
      next joint business day if needed;
    - `nM` (n months) and `nY` (12n months): rule 5.2.
    Here "joint" means both currencies and USNY (rule 4.3).
5.2 Month tenors are counted from the spot date, never from the trade date.
    - End of month: when spot is the last business day of its month on the
      joint calendar, the value date is the last joint business day of the
      target month.
    - Otherwise add the months to the spot date, keeping the day of month
      but capping it at the target month's length (30 January plus one
      month is 28 February 2025), then apply modified following: move
      forward to a joint business day, unless that crosses into the next
      calendar month, in which case move back instead.
5.3 Worked examples (EURUSD). Spot Friday 30 May 2025 is the last business
    day of May, so 2M is Thursday 31 July 2025. Spot Wednesday 30 July 2025
    plus 1M is Saturday 30 August; Monday 1 September is a new month, so the
    value date is Friday 29 August.
5.4 An unknown tenor, or a count below 1, returns `None`.

## 6. Points and outright rates

6.1 Forward points are quoted in pips. `pip_factor(pair)` is 100 when the
    quote currency is JPY (1 pip is 0.01) and 10000 otherwise (1 pip is
    0.0001).
6.2 `outright(pair, spot_rate, points)` is spot plus points divided by the
    pip factor. Points are signed: negative points give an outright below
    spot. The outright is rounded half up to 6 decimals when the pip factor
    is 10000 and to 4 decimals when it is 100 (`OUTRIGHT_DECIMALS`).
6.3 `points_between(pair, spot_rate, outright_rate)` is the outright minus
    spot, times the pip factor, rounded half up to 2 decimals.
6.4 `forward_side(points)` is `PREMIUM` for positive points (the base
    currency is worth more forward), `DISCOUNT` for negative points and
    `PAR` for zero.
6.5 `parse_points(quote)` reads a two-way points quote `"bid/ask"`.
    - Signed quotes keep their signs: `"-12.5/-11.0"`.
    - Market screens often show points without signs. When neither side has
      a sign and the bid is above the ask, both sides are negative (the
      points are subtracted): `"12.5/11.0"` means -12.5 bid and -11.0 ask.
      An unsigned quote with the bid below the ask is positive.
    - After that, a bid above the ask is `CROSSED`. Anything that is not two
      decimal numbers separated by one `/` is `FORMAT`.
    - Success is `{"ok": True, "bid": ..., "ask": ...}` with the points as
      decimal strings (`"-12.5"`).
6.6 `interpolate_points(pair, trade_date, target_date, curve)` gives the
    points for a broken date. `curve` is a list of `[tenor, points]` pairs
    using week, month or year tenors only; any other tenor returns `None`.
    Each pillar sits at its value date (rule 5.1). Points are linear in
    calendar days from the spot date between the two pillars around the
    target. Between spot and the first pillar, interpolate from 0 points at
    spot. A target on a pillar takes that pillar's points. A target before
    spot or after the last pillar returns `None` (no extrapolation). The
    result is rounded half up to 2 decimals.
6.7 `broken_date_outright(pair, trade_date, target_date, spot_rate, curve)`
    is `outright` of the interpolated, rounded points.

## 7. Cash settlement

7.1 `quote_amount(pair, base_amount, rate)` is the base amount times the
    rate, in the quote currency, rounded under rule 2.3.
7.2 A cash-settled forward has a direction from the desk's side for the base
    currency: `BUY` or `SELL`. A `BUY` gains when the fixing rate is above
    the contract rate; a `SELL` gains when it is below.
7.3 `settlement_amount(pair, direction, notional, contract_rate,
    fixing_rate)` is the base notional times (fixing minus contract) for a
    BUY, and the negative of that for a SELL, in the quote currency, rounded
    once. A loss is negative.
7.4 `settlement_in_base(pair, direction, notional, contract_rate,
    fixing_rate)` converts the unrounded rule 7.3 amount into the base
    currency by dividing by the fixing rate, then rounds once to the base
    currency's minor units.
7.5 `net_settlement(pair, trades, fixing_rate)` nets several trades on one
    fixing. Each trade is `{"direction", "notional", "rate"}`. The unrounded
    rule 7.3 amounts are added and the total is rounded once.
