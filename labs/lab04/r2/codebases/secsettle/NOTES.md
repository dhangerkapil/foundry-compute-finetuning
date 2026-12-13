# secsettle: sources and limitations

`secsettle` is an original workshop codebase: a securities reference-data and
settlement-date library of the kind a trade-booking service calls. No
third-party code is used. `repo/SPEC.md` is the contract; `tests.json` (50
hidden tests) is written from it. `bugs.json` holds 16 seeded incident
classes, 4 of which span two files, with 12 near-miss fixes across 9 of them.

## Conventions and public sources

| Convention | Where | Source |
|---|---|---|
| US move to T+1 for most broker-dealer transactions, compliance date 28 May 2024 | SPEC 5.3 | [SEC press release 2023-29](https://www.sec.gov/newsroom/press-releases/2023-29) |
| Canadian move to T+1 on 27 May 2024 | SPEC 5.3 | UNVERIFIED in this session: [Canadian Capital Markets Association](https://www.ccma-acmc.ca/) |
| ISIN structure and check digit (ISO 6166) | SPEC 2.2 | [ISIN organisation](https://www.isin.org/isin/) |
| CUSIP structure, check digit, CUSIP-based ISINs | SPEC 2.3, 2.6 | [CUSIP Global Services identifiers](https://www.cusip.com/identifiers.html) |
| SEDOL weights, vowel rule, `GB00` ISIN prefix | SPEC 2.4, 2.6 | [London Stock Exchange](https://www.londonstockexchange.com/); the exact weight table is UNVERIFIED against LSEG documentation in this session |
| UK bank holidays (England and Wales) | calendars `UK` | [GOV.UK bank holidays](https://www.gov.uk/bank-holidays) |
| Federal Reserve holidays (basis of the `US` table) | calendars `US` | [Federal Reserve holidays observed](https://www.federalreserve.gov/aboutthefed/k8.htm) |
| SIFMA bond-market close recommendations (Good Friday) | calendars `US` | UNVERIFIED in this session: [SIFMA holiday schedule](https://www.sifma.org/resources/general/holiday-schedule/) |
| TARGET closing days (New Year, Good Friday, Easter Monday, 1 May, 25 and 26 December) | calendars `TARGET` | UNVERIFIED link in this session: [ECB TARGET services](https://www.ecb.europa.eu/paym/target/html/index.en.html) |
| Tokyo Stock Exchange close moved to 15:30 on 5 November 2024 | SPEC 5.4 | UNVERIFIED in this session: [Japan Exchange Group](https://www.jpx.co.jp/english/) |
| FX spot: T+2 with USD/CAD T+1; USD holidays block the value date but not the intermediate day; crosses need a good USD value date | SPEC 6 | Market practice as commonly documented; UNVERIFIED against a primary source in this session |

## Limitations

- **Holiday tables are workshop tables.** Check every table against the
  official calendars before any real use. The `US` table is Federal Reserve
  holidays plus Good Friday, a SIFMA-style simplification; SIFMA's actual
  recommendations (including early closes and any Good Friday exceptions) can
  differ. The `CA` table covers 2025 only. The `JP` 2026 rows are partial
  (January to May, 3 November and 31 December); no hidden test depends on a
  missing 2026 Japanese holiday.
- Dates outside a table are treated as holiday-free (SPEC 3.1). The T+1
  cutover tests in May 2024 therefore use dates with no holiday in the
  relevant market.
- Times are local and pre-converted; the library does no time-zone or
  daylight-saving conversion.
- The FX spot rule is a simplified teaching contract. It omits currencies with
  other spot conventions, end-of-month value-date rules and the special
  handling some desks apply when T+1 is a USD holiday for T+1 pairs.
- Identifier fixtures are well-known public identifiers (for example
  US0378331005, 594918104, 0263494, DE000BAY0017, JP3633400001, 56501R106)
  used only to check check-digit arithmetic. No holdings or recommendations are
  implied. `GB00B0YBKJ77` and `ABC*@#125` are computed from the rules, not looked
  up.
- The test suite is a small specification check (50 cases), not exhaustive
  coverage. Tests that call only check-digit or cycle functions have no
  calendar dependence.

## Validation (maintainer)

Run `.venv/Scripts/python.exe labs/lab04/r2/repo_grader.py --check-codebase labs/lab04/r2/codebases/secsettle`.
At authoring time it reported `ok: true`: the reference passes 50 of 50
tests, every bug fails at least one test, every near-miss fix fails at least
one test, and all 16 bugs applied together still load. A separate CPython
run of the same files gave the same pass and fail counts.
