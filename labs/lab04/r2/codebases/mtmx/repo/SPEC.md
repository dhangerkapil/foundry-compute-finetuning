# MT103 to pacs.008 translator: internal specification

Owner: Payments Engineering, cross-border team. The translator converts a
customer credit transfer received as an MT103 (block 4 text) into a pacs.008
document for the ISO 20022 network, and formats party and remittance text for
the reverse (MX to MT) direction. The hidden test suite is written from this
document. This is a workshop simplification, not the official CBPR+ rules.

## 1. Block 4 parsing (`mtmx.fields.parse_block4`)

1.1 Input is block 4 text. Lines are separated by CRLF or LF. Blank lines and
a line holding only `-` are ignored. Trailing spaces on a line are removed.

1.2 A line `:<tag>:<value>` starts a field. Any other line continues the
previous field; continuation lines are kept, joined to the field value with
`\n`.

1.3 Field 71F is repeatable. Its value is always a list of strings, one per
occurrence, in message order. Every other field is a single string; if it
occurs twice, the last occurrence wins.

1.4 Mandatory fields: 20, 23B, 32A and 71A, plus one of 50K or 50F and one of
59 or 59F. A missing field gives the error `MISSING <tag>` (for the party
fields, `MISSING 50` or `MISSING 59`). 71A must be OUR, BEN or SHA, else
`INVALID 71A`.

1.5 Result: `{"ok": bool, "fields": {...}, "errors": [...]}`, errors sorted.

## 2. Dates and amounts

2.1 `mtmx.fields.value_date("YYMMDD")` returns an ISO date. YY 00 to 79 is
20YY and 80 to 99 is 19YY. An impossible calendar date (month 13, 31 April,
29 February outside a Gregorian leap year) returns None.

2.2 `mtmx.amounts.mt_amount(text, ccy)` converts an MT amount (comma decimal
separator, exactly one comma, at most 15 characters including the comma, for
example `1234,5` or `1000,`) to an MX decimal string with exactly the
currency's minor units: `1234,5` EUR is `1234.50`. Leading zeros of the whole
part are removed. Trailing zeros beyond the minor units are allowed and
dropped; any other extra decimal digit makes the amount invalid (None).

2.3 Minor units (ISO 4217): JPY 0, KRW 0, BHD 3, KWD 3, OMR 3; EUR, USD, GBP,
CHF and every other currency 2. A zero-decimal amount has no decimal point:
`1000,` JPY is `1000`.

2.4 `mtmx.amounts.mt_rate(text)` converts field 36 (comma decimal, at most 12
characters) to a decimal string with trailing fractional zeros removed and no
trailing point: `0,912300` is `0.9123`, `2,` is `2`. Invalid gives None.

## 3. Parties and accounts

3.1 `mtmx.fields.party(value, structured)`. If the first line starts with `/`,
the rest of that line is the account. For option F (`structured` true), lines
`1/` are the name (joined with one space) and lines `2/` and `3/` are address
lines, prefixes removed. Otherwise the first remaining line is the name and
the remaining lines are address lines. Result `{"account", "name", "address"}`
with account None when absent.

3.2 An account is an IBAN when it is 15 to 34 characters, two uppercase
letters, two digits, then letters or digits only. An IBAN maps to
`{"Id": {"IBAN": acct}}`; anything else to `{"Id": {"Othr": {"Id": acct}}}`.

## 4. Mapping (`mtmx.mapping.translate(text, msg_id, created)`)

4.1 Output `{"ok": True, "document": {"GrpHdr": {...}, "CdtTrfTxInf": [tx]}}`
or `{"ok": False, "errors": [...]}` with errors sorted. GrpHdr is MsgId,
CreDtTm, NbOfTxs `"1"` and SttlmInf `{"SttlmMtd": "INDA"}`. 23B must be CRED,
else `UNSUPPORTED 23B`.

4.2 PmtId: InstrId is field 20. EndToEndId is the reference after `/ROC/` on
any line of field 70, trimmed and cut to 35 characters; `NOTPROVIDED` when
there is none.

4.3 IntrBkSttlmAmt `{"Ccy", "value"}` and IntrBkSttlmDt come from 32A
(`INVALID 32A DATE`, `INVALID 32A AMOUNT`). InstdAmt comes from 33B and is
present only when 33B is present (`INVALID 33B`).

4.4 Field 36 (XchgRate) is mandatory when 33B is present with a currency
different from 32A (`MISSING 36`), and not allowed otherwise
(`36 NOT ALLOWED`).

4.5 ChrgBr: OUR is DEBT, BEN is CRED, SHA is SHAR.

4.6 ChrgsInf lists one entry per 71F, in order, `{"Amt": {...}, "Tp": "CRED"}`
(charges deducted by an agent), then one for 71G, `{"Amt": {...}, "Tp":
"DEBT"}` (receiver's charges paid by the debtor). Each amount uses its own
currency (first three characters). 71F is allowed only with BEN or SHA
(`71F NOT ALLOWED`); 71G only with OUR (`71G NOT ALLOWED`). An invalid amount
gives `INVALID 71F` or `INVALID 71G`. ChrgsInf is omitted when empty.

4.7 Dbtr from 50K or 50F, Cdtr from 59 or 59F: `{"Nm": name}` plus
`{"PstlAdr": {"AdrLine": [...]}}` only when there are address lines. DbtrAcct
and CdtrAcct only when the party has an account. Nm longer than 140 characters
is cut to 139 characters plus `+`.

4.8 DbtrAgt and CdtrAgt `{"FinInstnId": {"BICFI": bic}}` come from 52A and
57A (the BIC is the last line of the field) and are omitted when absent.

4.9 RmtInf `{"Ustrd": text}`: field 70 lines, without any `/ROC/` line, joined
by rule 5.4 and cut to 140 characters by the 4.7 rule. RmtInf is omitted
when the result is empty. Optional elements are never emitted empty.

## 5. MX to MT text rules (`mtmx.truncation`, `mtmx.charset`)

5.1 SWIFT X character set: letters, digits, space and `/ - ? : ( ) . , ' +`.
`charset.to_x(text)` first transliterates (Ä AE, Ö OE, Ü UE, ä ae, ö oe, ü ue,
ß ss, accented e a c n o letters to the base letter, Ø O, ø o, Å A, å a,
`&` to `+`, `_` to `-`, `"` to `'`), then turns every other character into `.`,
then collapses runs of spaces and trims.

5.2 `wrap(text)` splits text into lines of at most 35 characters, breaking at
the last space that keeps the line within 35 characters (the space is
dropped); a word longer than 35 is cut hard.

5.3 A line may not start with `:` or `-`; that first character becomes `.`.
`party_lines(name, address)` converts the name and each address line with
5.1, wraps each with 5.2, applies this rule, and keeps at most 4 lines;
`remittance_lines(text)` does the same for remittance text. When lines are
dropped, the fourth line ends with the truncation indicator `+`: appended if
the line is shorter than 35 characters, otherwise replacing its 35th
character.

5.4 `join_lines(lines)` (MT to MX): a line of exactly 35 characters continues
on the next line without a space; shorter lines are followed by one space.
