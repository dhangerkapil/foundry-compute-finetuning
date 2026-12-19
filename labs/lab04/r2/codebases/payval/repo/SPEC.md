# payval: outgoing payment validation (internal specification v3.2)

payval validates an outgoing customer credit transfer before it is released to
the payment engine. It returns ISO 20022 external reason codes and, when the
payment is clean, the value date and the amount in its canonical form.

## 1. Inputs and outputs

1.1 A payment is a mapping with `creditor_iban`, `creditor_bic`, `currency`
(ISO 4217 alpha code of the credited amount), `amount` (decimal text),
`received_utc` (`YYYY-MM-DDTHH:MM`, UTC), optional `requested_date`
(`YYYY-MM-DD`, the requested execution date) and optional `debit_currency`.

1.2 Reason codes used: `AC01` incorrect account number, `RC01` bank identifier
incorrect, `AM01` zero amount, `AM02` not allowed amount, `AM03` not allowed
currency, `AM12` invalid amount, `DT01` invalid date.

## 2. IBAN

2.1 Input may be in print format (groups separated by spaces) and in lower or
upper case. The electronic format removes every space and upper-cases letters.
Print format is the electronic format in groups of four from the left,
separated by one space; the last group may be shorter.

2.2 After normalisation an IBAN is alphanumeric, starts with two letters (the
country) and two digits (the check digits). Otherwise the error is `FORMAT`.

2.3 The country must be in the length table and the IBAN must have exactly that
country's length, otherwise `COUNTRY` or `LENGTH`. Lengths: AT 20, BE 16,
CH 21, DE 22, ES 24, FI 18, FR 27, GB 22, IE 22, IT 27, LU 20, MC 27, MT 31,
NL 18, NO 15, PL 28, PT 25, SA 24, SE 24.

2.4 Check digits `00`, `01` and `99` are never valid (error `CHECKSUM`), even
when the remainder test below would pass. Otherwise move the first four
characters to the end, replace each letter by two digits (A = 10, B = 11, ...,
Z = 35) and the resulting number modulo 97 must be 1 (ISO 7064 MOD 97-10),
else `CHECKSUM`.

2.5 `check_iban` returns `{"ok", "iban", "country", "error"}` where `iban` is
the electronic format and `country` its first two characters.

## 3. BIC

3.1 A BIC has 8 or 11 alphanumeric characters (input is trimmed and
upper-cased): 4 letters institution (else `INSTITUTION`), 2 letters country
(else `COUNTRY`), 2 characters location, optional 3 characters branch. Wrong
length or non-alphanumeric gives `LENGTH`. A location whose second character
is `0` is a test BIC and is rejected with `TEST_BIC`.

3.2 `bic11` is the 11-character form: an 8-character BIC gets branch `XXX`.
`primary_office` is true when the branch of `bic11` is `XXX`.

3.3 SEPA reachability: for EUR payments to an IBAN of a SEPA country, the BIC
country must be the IBAN country or one of its accepted BIC countries:
GB accepts JE, GG and IM; FR accepts GF, GP, MQ, RE and YT. Otherwise the
payment gets `RC01`. The rule applies to EUR payments only.

## 4. Currency and amount

4.1 Supported currencies and ISO 4217 minor units: BHD 3, CHF 2, CLP 0,
EUR 2, GBP 2, HUF 2, JPY 0, KRW 0, KWD 3, NOK 2, PLN 2, SAR 2, SEK 2, TND 3,
USD 2. Any other currency gives `AM03` and no further amount checks.

4.2 Amount syntax: digits, optionally a `.` followed by at least one digit.
No sign, no grouping separators, no exponent. Invalid syntax gives `AM12`.

4.3 The number of fraction digits as written must not exceed the minor units,
even when the extra digits are zeros (JPY `1500.00` is invalid). `AM12`.

4.4 A zero amount gives `AM01`.

4.5 Channel limit in major units, inclusive: EUR 50,000,000, USD 50,000,000,
GBP 40,000,000, JPY 5,000,000,000, any other currency 10,000,000. Above the
limit gives `AM02`.

4.6 `format_amount` writes exactly the minor-unit number of fraction digits
(no point for zero-decimal currencies). `to_minor` gives the integer amount in
minor units (KWD 1.250 is 1250).

## 5. Reason code order

5.1 Codes are reported once each, sorted alphabetically.

## 6. Calendars

6.1 TARGET2 (EUR) is closed on 1 January, Good Friday, Easter Monday, 1 May,
25 and 26 December. Easter Sunday is 20 April 2025 and 5 April 2026.

6.2 Fedwire (USD) follows the Federal Reserve Bank holiday schedule: New Year,
Martin Luther King Jr. Day, Presidents Day, Memorial Day, Juneteenth,
Independence Day, Labor Day, Columbus Day, Veterans Day, Thanksgiving and
Christmas. A holiday on a Sunday is observed on the Monday. A holiday on a
Saturday is not moved: Fedwire is open on the Friday before (for example
Friday 3 July 2026).

6.3 UK (GBP) uses England and Wales bank holidays. A holiday on a weekend is
replaced by the next weekday not already a holiday (Boxing Day 2026 is
observed on Monday 28 December).

6.4 Currency calendars: EUR TARGET2, USD Fedwire, GBP UK. Other currencies
use weekends only. A payment with a `debit_currency` uses the joint calendar
of both currencies.

6.5 Saturdays and Sundays are never business days. A day is a business day of
a joint calendar only when it is a business day of every calendar in it.

6.6 Following roll: a date that is not a business day moves to the next
business day. Rolls cross month and year ends normally.

6.7 Tables cover 2025 and 2026 only.

## 7. Cut-off

7.1 Internal cut-offs, in local market time: EUR 16:00 Frankfurt
(Europe/Berlin), GBP 15:30 London, USD 17:00 New York. Other currencies
12:00 UTC.

7.2 Offsets from UTC: Europe/Berlin +60 minutes, +120 in summer time;
Europe/London 0, +60 in summer time; New York -300, -240 in summer time.
European summer time runs from 01:00 UTC on the last Sunday of March to
01:00 UTC on the last Sunday of October. New York summer time runs from
07:00 UTC on the second Sunday of March to 06:00 UTC on the first Sunday of
November. A switch applies from its instant.

7.3 The receipt time is converted to local market time of the currency's
cut-off; the local date is the receipt day.

7.4 A payment received on a local business day strictly before the cut-off
can execute that day. A payment received at or after the cut-off, or on a
non-business day, executes on the next business day.

## 8. Validation result

8.1 `validate_payment` returns `{"codes", "value_date", "amount",
"amount_minor"}`.

8.2 `AC01` when the IBAN check fails, `RC01` when the BIC check or SEPA
reachability fails, the amount codes of section 4, and `DT01` from 8.3.

8.3 Without a requested date the value date is the earliest execution date
(7.4). A requested date before the local receipt day gives `DT01`. Otherwise
the requested date is rolled following (6.6) and, if it is still before the
earliest execution date, the earliest execution date is used.

8.4 `amount` and `amount_minor` are filled when the amount has no reason code.
`value_date` is filled only when there are no reason codes at all.
