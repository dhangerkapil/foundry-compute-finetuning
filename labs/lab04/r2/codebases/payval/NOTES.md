# payval: notes, sources and limitations

payval is an original workshop codebase: a small outgoing-payment validation
library of the kind a bank's payments engineering team maintains. It checks
the creditor IBAN and BIC, the currency and amount, the settlement calendar
and the cut-off, and returns ISO 20022 external reason codes. No third-party
code is copied.

## What is modelled

| Area | Module | Convention |
|---|---|---|
| IBAN | `payval/iban.py` | Electronic and print format, country length table, reserved check digits 00/01/99, ISO 7064 MOD 97-10 with A=10 to Z=35 |
| BIC | `payval/bic.py` | ISO 9362 structure, 8 to 11 character normalisation with `XXX`, test BICs (location second character `0`), SEPA reachability with accepted BIC countries |
| Currency | `payval/currency.py` | ISO 4217 minor units including zero-decimal (JPY, KRW, CLP) and three-decimal (BHD, KWD, TND) currencies; fraction digits as written; channel limits |
| Calendars | `payval/calendars.py` | TARGET2, Fedwire and England and Wales holidays for 2025 and 2026; joint calendars; following roll |
| Cut-off | `payval/cutoff.py` | Local market cut-offs with UTC offsets and the 2025 and 2026 summer-time switch instants for Europe and New York |
| Orchestration | `payval/validate.py` | Reason codes, past-date check in market local time, value date |

Hidden tests: 50, written from `repo/SPEC.md`. Bug sites: 16, of which 4
touch two files. Every bug fails at least one hidden test, every listed near
miss fails at least one hidden test, and all bug sites apply together and
still load (checked with `labs/lab04/r2/repo_grader.py --check-codebase` and
cross-checked with CPython).

## Sources

These links were not fetched in this session. Link status is UNVERIFIED
unless a date is given.

- IBAN structure, country lengths and MOD 97-10:
  [SWIFT IBAN standard](https://www.swift.com/standards/data-standards/iban), UNVERIFIED.
- BIC structure:
  [SWIFT BIC standard](https://www.swift.com/standards/data-standards/bic-business-identifier-code), UNVERIFIED.
- ISO 20022 external reason codes (AC01, AM01, AM02, AM03, AM12, DT01, RC01):
  [ISO 20022 external code sets](https://www.iso20022.org/catalogue-messages/additional-content-messages/external-code-sets), UNVERIFIED.
- ISO 4217 minor units:
  [SIX currency-code maintenance](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html),
  HTTP 200 checked by the repository on 11 December 2026 (see `data/packs/mai-code-repair/README.md`).
- TARGET2 closing days:
  [ECB TARGET2 calendar](https://www.ecb.europa.eu/paym/target/target2/profuse/calendar/html/index.en.html), UNVERIFIED.
- Fedwire holidays:
  [Federal Reserve Financial Services holiday schedules](https://www.frbservices.org/about/holiday-schedules), UNVERIFIED.
- UK bank holidays:
  [GOV.UK bank holidays](https://www.gov.uk/bank-holidays), UNVERIFIED.
- Time zones and summer time:
  [IANA time zone database](https://www.iana.org/time-zones), UNVERIFIED.

## Limitations

- The holiday tables are written from the published rules for 2025 and 2026.
  They must be checked against the official calendars before any real use.
- The cut-off times, channel limits and the BIC country alias table are
  internal workshop policy, not scheme rules. The alias table is a workshop
  simplification of SEPA reachability.
- Currencies other than EUR, USD and GBP use weekends only. A real engine
  needs the local market calendar for every currency.
- UTC offsets are a fixed table for 2025 and 2026, not a time zone database.
- The specification is a teaching contract, not a complete implementation of
  any scheme rulebook, and not financial advice.
