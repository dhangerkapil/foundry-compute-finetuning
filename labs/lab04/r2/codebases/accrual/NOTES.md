# Accrual engine codebase: sources and limitations

This is an original workshop codebase. It is a teaching contract written for
the T79 code-repair tasks, not a complete implementation of any market
standard, and not financial advice. No third-party code is copied. The hidden
tests in `tests.json` are written from `repo/SPEC.md`; their expected values
were computed from the reference and spot-checked by hand against the SPEC
rules (for example 17/366 + 14/365, 76/360, 115/362 + 78/368).

## Public sources for the conventions

- Day count fractions (ACT/360, ACT/365F, ACT/ACT ISDA, 30/360, 30E/360,
  30E/360 ISDA) and business day conventions follow the definitions in the
  [2006 ISDA Definitions](https://www.isda.org/book/2006-isda-definitions/)
  (section 4.16 and section 4.12). The full text is a paid publication, so
  the exact clause numbers are UNVERIFIED here.
- 30/360 US end-of-month February rules follow the bond-basis rules in the
  SIFMA (formerly SIA) Standard Securities Calculation Methods, published by
  [SIFMA](https://www.sifma.org/). The specific rule text is UNVERIFIED here
  (paid publication).
- ACT/ACT ICMA with notional periods for irregular coupons follows ICMA
  Rule 251 ([ICMA](https://www.icmagroup.org/)). UNVERIFIED against the
  current rule book text.
- Compounding in arrears of overnight rates follows the public description of
  SOFR and ESTR compounded averages: [New York Fed SOFR averages and index](https://www.newyorkfed.org/markets/reference-rates/sofr-averages-and-index)
  and [ECB euro short-term rate](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/euro_short-term_rate/html/index.en.html).
- ISO 4217 minor units (JPY zero-decimal): [SIX currency-code maintenance](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html).
- Holidays: [ECB TARGET2 closing days](https://www.ecb.europa.eu/paym/target/target2/profuse/calendar/html/index.en.html),
  [UK bank holidays](https://www.gov.uk/bank-holidays) and the
  [SIFMA holiday schedule](https://www.sifma.org/resources/general/holiday-schedule/).
  The 2025 and 2026 dates in `calendars.py` were written from knowledge of
  those calendars and are UNVERIFIED against the live pages. SIFMA Good
  Friday recommendations vary by year (full or early close); this codebase
  treats Good Friday as a full USNY closure.

## Simplifications (deliberate)

- Calendars cover 2025 and 2026 only. `USNY` is a bond-market style
  calendar, not the Federal Reserve calendar.
- Schedules support a short front stub only; long stubs appear only through
  `year_fraction` with an explicit period.
- Compounding has no lookback, lockout or observation shift; the first
  accrual day is assumed to be a business day.
- Interest is rounded once, half away from zero, to the currency minor units.
- Errors are returned as `None`, never raised (the grader's Python subset has
  no exceptions).

## Validation (this folder)

- Reference passes 53 of 53 hidden tests, under CPython and under the
  bounded interpreter (`repo_grader.py --check-codebase`, `"ok": true`).
- 15 bug sites, 4 of them touching two files; every bug fails at least one
  test, every near miss (17 in total) fails at least one test, and all bug
  sites applied together still load.
