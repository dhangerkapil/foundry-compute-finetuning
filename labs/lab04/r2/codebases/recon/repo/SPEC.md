# Cash reconciliation matcher: specification

Internal library that matches bank statement lines (for example from a camt.053
statement or an MT940 file) against cash ledger entries. Amounts travel as
decimal strings and dates as ISO 8601 strings. Errors are data, never
exceptions: unknown currencies give `None` or `-1`.

## 1. Data

1.1 A statement line is `{"id", "date", "amount", "currency", "reference",
"narrative"}`. `narrative` is optional. Debits are negative, credits positive.

1.2 A ledger entry is `{"id", "date", "amount", "currency", "reference"}`,
signed the same way.

1.3 A rate table maps each non-USD currency to its market quote against USD,
in market convention (section 3.1). Example: `{"EUR": "1.08500", "JPY":
"157.123"}` means EUR/USD = 1.08500 and USD/JPY = 157.123.

## 2. Currencies (recon.currency)

2.1 Minor units follow ISO 4217: JPY, KRW and CLP have 0 decimals; BHD, KWD
and TND have 3; USD, EUR, GBP, CHF, CAD, AUD, NZD and SEK have 2.
`minor_units(code)` returns -1 for any other code.

2.2 `quantize_amount(amount, code, mode)` rounds to the currency's minor units.
`mode` is `"HALF_EVEN"` (banker's rounding, used for every conversion and for
matching) or `"HALF_UP"` (ties away from zero, used only for client-facing
fee quotes). Unknown currency or mode returns `None`. A zero result never
carries a minus sign.

2.3 `to_minor(amount, code)` returns whole minor units after half-even
rounding. `from_minor(units, code)` returns the decimal string with exactly
the currency's decimals.

## 3. FX (recon.fx)

3.1 Market convention: the base currency is the one earlier in the priority
list EUR, GBP, AUD, NZD, USD, CAD, CHF, JPY. Unlisted currencies rank after
all listed ones; between two unlisted currencies the alphabetically earlier is
the base. `market_pair(a, b)` returns `[base, quote]`.

3.2 Quoted rates have 3 decimal places when either currency of the market pair
is JPY and 5 otherwise (`quote_decimals`).

3.3 Inversion: `invert_rate(rate, decimals)` is 1 / rate, rounded half-even to
`decimals`. When the rate table quotes USD as the base (for example USD/JPY,
USD/CHF, USD/KRW), the USD value of one unit is the inverted quote rounded to
8 decimal places. When the currency is the base (EUR/USD, GBP/USD, AUD/USD,
NZD/USD), the quote is used as it is.

3.4 Cross rates: `cross_rate(source, target, rates)` returns the rate of the
market pair of the two currencies (3.1), in quote units per one base unit:
usd_per_unit(base) / usd_per_unit(quote), rounded half-even to the pair's
quote decimals (3.2). The direction of the request does not change the pair:
`cross_rate("JPY", "GBP", ...)` returns the GBP/JPY rate. It is `"1"` when
source equals target and `None` when a rate is missing.

3.5 Conversion: `convert(amount, source, target, rates)` uses the rounded
market-pair rate from 3.4. When the source is the base currency it multiplies
by the rate; when the source is the quote currency it divides by the rate.
The result is rounded once, half-even, to the target currency's minor units.
There is no intermediate USD amount and no rounding at the USD leg.

## 4. References (recon.normalise)

4.1 Normalisation upper-cases and removes spaces, hyphens, slashes, dots and
underscores.

4.2 Then at most one known prefix is removed, checked in this order: INVOICE,
REF:, INV, REF, PMT. A prefix is removed only when something follows it.

4.3 Then, if the remainder is all digits, leading zeros are removed while the
reference is longer than 6 characters. Alphanumeric references keep their
zeros. Example: `INV-0000123456` becomes `123456`; `000123` stays `000123`;
`REF 0A120` becomes `0A120`.

4.4 `extract_e2e(narrative)` finds the earliest of the markers `/EREF/`,
`E2E:` and `ENDTOENDID:` (case-insensitive), skips spaces after it and returns
the following run of letters, digits and hyphens, upper-cased and cut to 35
characters (the ISO 20022 EndToEndId length). No marker or an empty run gives
`None`.

4.5 `reference_matches(a, b)` is true when both normalise to the same
non-empty value.

## 5. Tolerances and windows (recon.tolerance)

5.1 Absolute tolerance in minor units of the statement currency: JPY 1,
KRW 10, BHD 5, KWD 5, every other currency 2.

5.2 For FX-converted items only, a relative tolerance of 5 basis points of the
statement amount (in minor units, absolute value) is computed and rounded up
to a whole minor unit. The allowed difference is the larger of the absolute
and relative tolerances. Same-currency items use the absolute tolerance only.

5.3 `business_days_between(a, b)` counts Monday-to-Friday days after the
earlier date, up to and including the later date. Order does not matter.
Weekends never count. There is no holiday calendar in this release.

5.4 `dates_within_window(a, b, window)` is true when that count is at most
`window`.

## 6. Matching (recon.matcher)

6.1 `reconcile(statement, ledger, rates)` processes statement lines in
ascending (date, id) order and returns one result per line in that order:
`{"statement_id", "status", "ledger_ids", "difference"}`. A ledger entry is
used by at most one statement line.

6.2 The line reference is the end-to-end id from the narrative when one is
present (4.4), otherwise the `reference` field.

6.3 Candidates are unused ledger entries with the same sign as the line, a
matching reference (4.5) and a value date within 1 business day (5.3).
Candidates are considered in ascending (date, id) order. Each candidate is
converted to the statement currency (3.5) and compared in minor units.

6.4 Status, first rule that applies:

- `MATCHED`: the first candidate whose converted amount equals the line.
- `MATCHED_TOLERANCE`: the first candidate within tolerance (5.2); it is
  FX-converted when its currency differs from the line's.
- `PARTIAL`: two or more candidates whose converted amounts, each rounded to
  minor units first and then summed, are within tolerance of the line; all
  candidates are used, and `ledger_ids` is sorted.
- `UNMATCHED`: otherwise, with empty `ledger_ids`.

6.5 `difference` is the line amount minus the matched total, in the statement
currency's minor units, as a decimal string (`"0.00"` for an exact USD match;
the full line amount when unmatched).
