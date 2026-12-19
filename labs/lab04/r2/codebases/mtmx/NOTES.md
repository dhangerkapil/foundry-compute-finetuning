# mtmx: sources and limitations

`mtmx` is an original workshop codebase: a small MT103 to pacs.008 translator
of the kind a cross-border payments team maintains during the ISO 20022
migration. No third-party code is used. Expected test values come from the
reference code and were checked by hand against `repo/SPEC.md` for the date,
amount, rate, wrapping and truncation cases.

## Public sources for the conventions

- ISO 20022 message definitions, including pacs.008 element names such as
  `IntrBkSttlmAmt`, `InstdAmt`, `XchgRate`, `ChrgBr` and `ChrgsInf`:
  [ISO 20022 catalogue](https://www.iso20022.org/iso-20022-message-definitions)
  (link UNVERIFIED in this session; the repository recorded HTTP 403 for it on
  11 December 2026).
- Swift's ISO 20022 programme, the context for MT to MX coexistence:
  [Swift ISO 20022](https://www.swift.com/standards/iso-20022) (UNVERIFIED in
  this session).
- ISO 4217 minor units (JPY and KRW 0, BHD, KWD and OMR 3):
  [SIX currency-code maintenance](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html),
  checked by the repository on 11 December 2026.

## Workshop simplifications (not the official rules)

- The field formats, the `/ROC/` end-to-end rule, the X character set, the
  transliteration table, the line-start rule and the `+` truncation indicator
  follow the general shape of the published MT and CBPR+ practice, but the
  exact rules here are a teaching contract written in `SPEC.md`. Do not use
  them as the official Swift or CBPR+ translation rules.
- ChrgsInf entries use a simplified `Tp` code and omit the charging agent.
- Only block 4 is parsed; headers, UETR and field 72 are out of scope.
- The century window for YYMMDD dates is a stated convention, not a standard.

## Validation

`repo_grader.py --check-codebase labs/lab04/r2/codebases/mtmx` reports
`ok: true`: the reference passes all 48 hidden tests, each of the 15 seeded
defects fails at least one test, and each recorded near miss fails at least
one. Four defects touch two files. Five defects have no near miss
(JPY minor units, InstdAmt presence, wrap boundary, line-start dash, IBAN
detection) because no plausible wrong fix was found that the suite should
distinguish beyond the defect itself.
