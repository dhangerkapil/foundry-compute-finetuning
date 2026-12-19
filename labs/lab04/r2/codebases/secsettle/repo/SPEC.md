# Settlement and reference data service: internal specification

Owner: Securities Operations Engineering. This specification is the contract
the hidden test suite is written from. The library is used by the trade
booking service to validate identifiers and to compute settlement dates.

## 1. Scope and conventions

1.1 All dates are ISO 8601 strings (`YYYY-MM-DD`) at the service boundary and
`date` objects inside the library.

1.2 Times are local market times in `HH:MM` 24-hour form. The library never
converts time zones; each market's cut-off is already its local time.

1.3 Errors are data, never exceptions. Validators return a list of reason
strings. An empty list means valid.

1.4 Markets are ISO 3166 alpha-2 codes for the trading venue: `US`, `GB`,
`DE`, `FR`, `NL`, `JP`, `CA`. Currencies are ISO 4217 alpha-3 codes.

## 2. Security identifiers

2.1 `normalise(value)` removes spaces and hyphens and upper-cases the result.
`char_value(ch)` is the digit value for `0`-`9` and `A`=10 ... `Z`=35 for
letters.

2.2 ISIN (12 characters: 2-letter country prefix, 9-character NSIN, 1 check
digit). The check digit is computed over the first 11 characters: expand every
letter to its two-digit value, then apply the Luhn algorithm **from the right**,
doubling the rightmost digit of the expanded string first. Doubled values above
9 have 9 subtracted. The check digit is `(10 - total mod 10) mod 10`.

2.3 CUSIP (9 characters: 8-character body, 1 check digit). Each body character
has a value: digits their own value, `A`=10 ... `Z`=35, `*`=36, `@`=37, `#`=38.
Characters at odd positions (the 2nd, 4th, 6th and 8th, counting the first as
position 0) are doubled. Each resulting value contributes the sum of its two
decimal digits. The check digit is `(10 - total mod 10) mod 10`.

2.4 SEDOL (7 characters: 6-character body, 1 check digit). The body weights are
`1, 3, 1, 7, 3, 9` applied left to right over `char_value`. The check digit is
`(10 - total mod 10) mod 10`. Vowels (`A`, `E`, `I`, `O`, `U`) never appear in
a SEDOL body; a body containing one in any position is a `FORMAT` failure.

2.5 `validate_identifier(id_type, value)` normalises the value and returns the
reason list for `ISIN`, `CUSIP` or `SEDOL`, in this precedence order:

- `LENGTH` when the length is wrong (12, 9 and 7 respectively);
- `COUNTRY` when an ISIN's first two characters are not both letters;
- `FORMAT` for a non-alphanumeric body, a non-digit check position, or a
  SEDOL body vowel (a CUSIP body may also contain `*`, `@` or `#`);
- `CHECK_DIGIT` when the computed check digit differs.

An unknown `id_type` returns `["UNKNOWN_TYPE"]`. Exactly one reason is
returned; the first failing rule wins.

2.6 `to_isin(id_type, value, country)` returns the 12-character ISIN:

- an `ISIN` input returns itself, normalised;
- a `CUSIP` is prefixed with the country code and given a fresh ISIN check
  digit, but only for `US` and `CA`; any other country returns `None`;
- a `SEDOL` is prefixed with `GB00` and given a fresh ISIN check digit,
  whatever the country;
- any other type returns `None`.

The input is assumed already validated by 2.5.

## 3. Calendars

3.1 `HOLIDAYS` holds settlement holidays by calendar code: `US` (SIFMA-style
US settlement holidays), `UK`, `TARGET` (the euro payment calendar), `JP` and
`CA`. The `US`, `UK`, `TARGET` and `JP` tables cover 2025 and 2026; the `CA`
table covers 2025. A date outside a table is treated as having no holidays in
that calendar. See NOTES.md for sources and limits.

3.2 `MARKET_CALENDAR` maps a securities market to one calendar code:
`US`->`US`, `GB`->`UK`, `DE`/`FR`/`NL`->`TARGET`, `JP`->`JP`, `CA`->`CA`.

3.3 `CURRENCY_CALENDAR` maps a currency to its settlement calendar:
`USD`->`US`, `EUR`->`TARGET`, `GBP`->`UK`, `JPY`->`JP`, `CAD`->`CA`.

3.4 `is_business_day(day, calendars)` is a **joint** calendar test: the day
must be Monday to Friday and must not be a holiday in **any** calendar in the
list. An empty list means weekends only.

## 4. Date arithmetic

4.1 `add_business_days(start, n, calendars)` moves forward `n` business days.
The start date is never counted, even when it is itself a business day:
adding 1 business day to a Friday that is followed by a normal Monday gives
that Monday. Adding 0 returns the start date unchanged.

4.2 `effective_trade_date(trade_date, booked_time, cutoff, calendars)` applies
the late-trade rule: a trade booked **at or after** the cut-off belongs to the
next business day. A trade booked on a day that is not a business day belongs
to the next business day (the following convention), whatever the time. The
cut-off comparison uses minutes after midnight. The result is a `date`.

4.3 `settles_next_month(trade_day, settle_day)` is true when settlement falls
in a different calendar month or year from the effective trade date. This flags
month-end funding for the treasury report.

## 5. Securities settlement cycles

5.1 `settlement_cycle(asset_class, market, trade_date)` returns the number of
business days from the effective trade date (an ISO string) to settlement, or
`None` when the asset class or market is not supported.

5.2 Supported combinations and their current cycles:

| Asset class | US | CA | GB | DE | FR | NL | JP |
|---|---|---|---|---|---|---|---|
| `EQUITY` | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| `CORP_BOND` | 1 | - | 2 | 2 | 2 | - | - |
| `GOVT_BOND` | 1 | - | 1 | 2 | 2 | - | - |

5.3 The US and Canadian moves to T+1 apply to `EQUITY` and `CORP_BOND` from
the first trade date on the shortened cycle: `2024-05-28` for `US` and
`2024-05-27` for `CA`. A trade dated strictly before that date settles on the
legacy T+2 cycle. US government bonds were already T+1 and are not affected by
the move. No other market has a start date.

5.4 Market closes used as the late-trade cut-off: `US` and `CA` 16:00, `GB`
16:30, `DE`/`FR`/`NL` 17:30, `JP` 15:30.

## 6. FX spot value dates

6.1 `fx_spot_lag(base, quote)` is 1 business day when the pair is `USD`
against a T+1 currency (`CAD`, in either direction) and 2 business days
otherwise.

6.2 `fx_spot_date(pair, trade_day)` computes the spot value date for the
6-character pair:

- the **value date** must be a business day in the calendars of both
  currencies **and** in the `US` calendar, including for crosses such as
  `EURGBP`;
- for a T+2 pair, the **intermediate** business day (T+1) must be a business
  day only in the non-USD currencies' calendars. A US holiday does not block
  the intermediate day; it only blocks the value date.

So for a T+2 pair, step forward one business day on the non-USD calendars,
then one more business day on the non-USD calendars plus `US`. For a T+1 pair,
step forward one business day on the non-USD calendars plus `US`.

6.3 The FX trade date rolls at 17:00 New York time and over weekends only: the
library applies 4.2 with an empty calendar list, so a currency holiday does not
change the FX trade date.

## 7. Booking

7.1 `book_security_trade(trade)` takes a dict with `market`, `id_type`,
`identifier`, `asset_class`, `trade_date` and `booked_time`.

- An unsupported market returns `{"status": "REJECTED", "errors":
  ["UNSUPPORTED_MARKET"]}` and nothing else.
- Identifier reasons from 2.5 are prefixed with `IDENTIFIER_`, for example
  `IDENTIFIER_CHECK_DIGIT`.
- When the identifier is valid but 2.6 cannot build an ISIN, the error is
  `NO_ISIN`.
- An unsupported asset class or market combination adds
  `UNSUPPORTED_ASSET_CLASS`.
- Any error gives `{"status": "REJECTED", "errors": [...]}` with the errors in
  the order above and no other keys.
- Otherwise the result is `{"status": "BOOKED", "isin": ..., "trade_date":
  ..., "settlement_date": ..., "cycle": ..., "settles_next_month": ...,
  "errors": []}`, where `trade_date` is the effective trade date from 4.2 using
  the market close of 5.4 and the market calendar of 3.2, and
  `settlement_date` is the 5.1 cycle in business days later on that same
  calendar. The cycle is chosen using the **effective** trade date, not the
  booked date.

7.2 `book_fx_trade(trade)` takes a dict with `pair`, `trade_date` and
`booked_time`.

- A pair that is not 6 characters, has the same currency twice, or names a
  currency outside 3.3 returns `{"status": "REJECTED", "errors":
  ["UNSUPPORTED_PAIR"]}`.
- Otherwise the result is `{"status": "BOOKED", "trade_date": ...,
  "value_date": ..., "lag": ..., "settles_next_month": ..., "errors": []}`
  with the effective trade date from 6.3 and the value date from 6.2.
