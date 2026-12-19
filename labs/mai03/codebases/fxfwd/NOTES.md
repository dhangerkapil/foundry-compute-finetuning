# FX forward library codebase: sources and limitations

This is an original workshop codebase for the T92 optimizer split. It is a
teaching contract written in the T79 repository code-repair format
([FORMAT.md](../../../lab04/r2/FORMAT.md)), not a complete implementation of
any market standard, and not financial advice. No third-party code is copied.
The hidden tests in `tests.json` are written from `repo/SPEC.md`. Their
expected values were worked out by hand from the SPEC rules and the holiday
lists first, then checked against the reference (all 50 agreed on the first
run).

## Public sources for the conventions

- Spot settles two business days after the trade date, and USD/CAD is one of
  the pairs that settle one business day after it:
  [Foreign exchange spot (Wikipedia)](https://en.wikipedia.org/wiki/Foreign_exchange_spot),
  fetched 15 December 2026. That page does not describe holiday handling.
  The holiday rules in SPEC 4.2 and 4.3 (a USD holiday does not stop the
  count, but spot must be a USD business day, crosses included) follow common
  dealer practice and are UNVERIFIED against a primary source here.
- A pip is one unit of the fourth decimal place, and one unit of the second
  decimal place for the yen:
  [Percentage in point (Wikipedia)](https://en.wikipedia.org/wiki/Percentage_in_point),
  fetched 15 December 2026.
- Forward rates carry a premium or discount reflecting the interest rate
  differential:
  [Forward exchange rate (Wikipedia)](https://en.wikipedia.org/wiki/Forward_exchange_rate),
  fetched 15 December 2026. The quoting conventions in SPEC 6.5 (unsigned
  two-way points with the bid above the offer are subtracted) and the
  end-of-month and modified-following rules for month tenors in SPEC 5.2 are
  standard dealer conventions, UNVERIFIED against a primary source here.
- ISO 4217 minor units (JPY 0; EUR, USD, GBP and CAD 2):
  [ISO 4217 (Wikipedia)](https://en.wikipedia.org/wiki/ISO_4217), fetched
  15 December 2026.
- Holidays:
  - GBLO: [UK bank holidays](https://www.gov.uk/bank-holidays). The 2025 and
    2026 England and Wales dates were checked against that page on
    15 December 2026.
  - JPTO: the 2026 national holidays were checked against the
    [Cabinet Office holiday list](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html)
    on 15 December 2026. The 2025 dates are UNVERIFIED (the page no longer
    lists 2025). 2 January, 3 January and 31 December are bank closures, not
    national holidays; they are included because banks do not settle.
  - CATO: the 2026 federal dates were checked against the
    [Canada Revenue Agency public holidays page](https://www.canada.ca/en/revenue-agency/services/tax/public-holidays.html)
    on 15 December 2026. Family Day, the 2025 dates and the 28 December 2026
    Boxing Day substitute are UNVERIFIED.
  - USNY: USD settles through Fedwire, so USNY follows the
    [Federal Reserve Financial Services holiday schedule](https://www.frbservices.org/about/holiday-schedules/),
    not the SIFMA bond-market schedule. The 2026 dates were checked against
    that page on 15 December 2026. It does not list Good Friday, and it says
    that for holidays falling on Saturday the Reserve Banks are open the
    preceding Friday, so Good Friday and Friday 3 July 2026 are USNY business
    days. An earlier revision followed SIFMA and closed 18 April 2025,
    3 April 2026 and 3 July 2026; those dates were removed (review finding,
    15 December 2026). The 2025 dates are UNVERIFIED (the page no longer
    lists 2025).
  - TARGET2: the closing days follow the
    [ECB TARGET calendar](https://www.ecb.europa.eu/paym/target/target2/profuse/calendar/html/index.en.html).
    That page is a PDF that could not be read here, so the dates are
    UNVERIFIED against it.

## Simplifications (deliberate)

- Calendars cover 2025 and 2026 only, five currencies only.
- `T1_PAIRS` holds USD/CAD only; the other public T+1 pairs (USD/TRY,
  USD/PHP, USD/RUB) are outside the desk's currency list.
- Week tenors move forward to a business day (following), month and year
  tenors use the end-of-month rule and modified following.
- Interpolated points are rounded to 2 decimals before they are added to
  spot.
- Errors are returned as `None` or as `{"ok": False, "errors": [...]}`, never
  raised (the grader's Python subset has no exceptions).

## Validation (this folder)

- `repo_grader.check_codebase`: the reference passes 50 of 50 hidden tests
  under the bounded interpreter, `"ok": true`.
- 16 bug sites, 4 of them touching two files; every bug fails at least one
  test, every near miss (18 in total) fails at least one test, and all bug
  sites applied together still load.
