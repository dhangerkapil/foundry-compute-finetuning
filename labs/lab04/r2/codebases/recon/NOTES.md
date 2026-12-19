# recon: cash reconciliation matcher (T79 codebase)

A small library that matches bank statement lines against cash ledger
entries: currency rounding, FX quote conventions and cross rates, reference
normalisation, tolerances, value-date windows, and one-to-one and
one-to-many matching. It is original workshop code and a **workshop teaching
contract**, not a complete reconciliation standard or financial advice.
The rules in `repo/SPEC.md` are simplified on purpose. Rates, references
and amounts in the tests are synthetic.

## Contents

| Path | Purpose |
|---|---|
| `repo/SPEC.md` | Specification; the hidden tests are written from it |
| `repo/recon/currency.py` | ISO 4217 minor units, half-even and half-up rounding, minor-unit conversion |
| `repo/recon/fx.py` | Market base-currency priority, quote decimals, inversion, cross rates, conversion |
| `repo/recon/normalise.py` | Reference normalisation and end-to-end id extraction |
| `repo/recon/tolerance.py` | Absolute and basis-point tolerances, business-day windows |
| `repo/recon/matcher.py` | Statement-to-ledger matching with MATCHED, MATCHED_TOLERANCE, PARTIAL and UNMATCHED |
| `tests.json` | 50 hidden tests |
| `bugs.json` | 16 seeded incident classes (4 touch two files), each with an operations-style ticket; 12 have near-miss fixes |

## Where the conventions come from

- Minor units (JPY and KRW 0, BHD and KWD 3, most others 2) follow the ISO
  4217 currency code list ([ISO 4217](https://www.iso.org/iso-4217-currency-codes.html),
  maintained by [SIX](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html)).
  Confirm the current list before any real use.
- Half-even ("banker's") and half-up rounding behave as in Python's
  `decimal` module ([decimal documentation](https://docs.python.org/3/library/decimal.html)).
- The 35-character end-to-end id limit follows the ISO 20022 `EndToEndId`
  element (Max35Text) used in payment messages such as pacs.008 and in
  camt.053 statements ([ISO 20022 message definitions](https://www.iso20022.org/iso-20022-message-definitions)).
  The `/EREF/` narrative marker mirrors structured statement narratives
  seen in MT940-style files; the exact marker set is a workshop choice.
- The base-currency priority order EUR, GBP, AUD, NZD, USD, CAD, CHF, JPY
  and the 3-decimal quoting of JPY pairs are common interbank conventions.
  UNVERIFIED: no single public primary source was checked for this release.
- The 5 basis-point FX tolerance, the per-currency absolute tolerances, the
  1-business-day window and the 6-character numeric-reference rule are
  workshop parameters, not market standards.

## Limitations

- No holiday calendar: business days are Monday to Friday only (SPEC 5.3).
- PARTIAL matching sums every remaining candidate; it does not search
  subsets.
- Rates are mid rates from one table; there is no bid/ask, value-date or
  forward-points handling.
- Expected values in `tests.json` were derived from SPEC.md. The FX numbers
  were computed by a separate formula-only script (not the library), and
  the reference implementation agrees with every test in both the bounded
  grader interpreter and plain CPython.
