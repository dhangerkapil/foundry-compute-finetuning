# Lab 3A paired examples: `base` against `tuned`

Examples are chosen by rule from the paired runs, realistic cases first. They illustrate the measured results; they are not a separate metric.

- Before: run `base` (measured), extract `fsi-lab01-base-mc6b`, code `fsi-lab01-base-mc6b`. untuned gpt-oss-20b v10, Managed Compute, T6 window. Hosting = this lab's busy GPU time on the shared A100 (union of call start to call end) x USD 3.95 per GPU-hour, a marginal share; the full deployment lifetime is in evidence/SPEND.md (T6).
- After: run `tuned` (measured), extract `fsi-lab01-a-extract-6a01`, code `fsi-lab02-a-code-6a01`. tuned gpt-oss-20b (training base v11): extract ftjob-4d63dc794f604600bcf5871f126ac20a, code ftjob-19daead453bb447cb7eb132a94034f49; Global Standard; served version UNREPORTED

## Wins: wrong ticket before, correct after

### `a-extract-realistic-0004` (realistic)

```text
=== Cardholder narrative ===
[scan p.1]
Bea Exampleton
4410 Sample Lane
Sampleton, OH 00017

July 10, 2026

Card Services - Disputes
Mock National Bank

Dear Sir/Madarn,

I arn disputing a charge on rny credit card ending 6603 from Proxley Hardware for $1,149.00 dated 06/24/2026. The generator was sold as new but arrived used, with a cracked housing and sorneone e1se's fuel still in it. I wrote to Proxley Hardware on July 1 and they have not answered.

Sincerely,
Bea Exampleton

=== Transaction record ===
STATEMENT EXTRACT                       Statement date 07/03/2026
Previous balance        [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-GS-05 | DSP-GS-03 | DSP-GS-03 |
| Fields wrong | currency=UNKNOWN; merchant_name=Proxley Hardware Sampleton Oh | posting_date=2026-07-03 | posting_date=2026-06-26; currency=USD; merchant_name=Proxley Hardware |
| Queue | reg-z-billing-error | reg-z-billing-error | reg-z-billing-error |
| Flags | none | none | none |
| Handled as | review: under 30 straight-through cases, so every case is reviewed | review: under 30 straight-through cases, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0007` (test)

```text
=== Cardholder narrative ===
Rhea Fictor
8979 Stub Close
Stubbsville, GA 00020

June 27, 2026

Sample Federal Credit Union
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my credit card ending in 5194.

I cancelled my membership with Notreal Streaming on May 16, 2026, but they still took 20.17 USD on May 30, 2026.

I have the cancellation confirmation email.

I have not used the service since I cancelled.

Please refund the charge.

Sincerely,
Rhea Fictor

=== Transaction record ===
Transaction date: 05/30/2026
Card: XXXX-XXXX-XXXX-5194
Card type: Credit
Merchant: NOTREAL STR [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-GS-06 | DSP-GS-06 | DSP-GS-06 |
| Fields wrong | merchant_response=no_response | none | merchant_response=UNKNOWN |
| Queue | reg-z-billing-error | reg-z-billing-error | reg-z-billing-error |
| Flags | none | none | none |
| Handled as | review: gate missed 95% precision on this split, so every case is reviewed | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0016` (test)

```text
=== Cardholder narrative ===
Jory Synthby
70 Test Court
Demo Falls, MN 00053

2026-06-09

Example Bank
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my credit card ending in 1011.

I paid Demoworth Outfitters $264.30 on 2026-04-26 for an order that never arrived, and the delivery date has long passed.

Nothing was left with a neighbor or at the front desk.

The tracking page has not updated in weeks.

Demoworth Outfitters emailed me on 2026-05-21 to say they had processed a refund, but it has still not reached my account.

Please refund the charge.

Sincerely,
Jory Synthby
 [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-RC-01 | DSP-GS-01 | DSP-GS-01 |
| Fields wrong | none | none | none |
| Queue | intake-exception | reg-z-billing-error | reg-z-billing-error |
| Flags | none | none | none |
| Handled as | review: code DSP-RC-01 conflicts with claimed issue not_received | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0017` (test)

```text
=== Cardholder narrative ===
From: ines.notreal@example.org
To: card.disputes@example.com
Date: 05/04/2026
Subject: Disputed charge Templeby Bistro

Hello,

I am writing about my credit card ending in 2777.

I paid Templeby Bistro for this purchase by bank transfer, yet my card was also charrged USD 15.07 on 03/24/2026.

I only gave my card details to hold the booking.

The merchant's invoice shows it as paid in full.

Templeby Bistro emailed me on 04/17/2026 to say they had processed a refund, but it has stil not reached my account.

Please refund the charge.

Regards,
Ines Notreal

=== Trans [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-RC-01 | DSP-AP-02 | DSP-AP-02 |
| Fields wrong | claimed_issue=not_recognized | none | claimed_issue=paid_by_other_means |
| Queue | intake-exception | reg-z-billing-error | reg-z-billing-error |
| Flags | FRAUD_REVIEW | none | none |
| Handled as | review: code DSP-RC-01 conflicts with claimed issue not_recognized; flags FRAUD_REVIEW | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |

### `a-extract-test-0037` (test)

```text
=== Cardholder narrative ===
CALL NOTE | agent: Farah (desk 10) | caller: Otto Specimen | September 27, 2026
- Caller is asking about their debit card ending in 0312.
- Caller said: "On August 25, 2026 I paid Pseudon Furniture $2,157.94. What arrived is a different model and size from the one listed on the website. I have a screenshot of the listing I ordered from. It is still in its original packaging and I can send it back. Please refund the charge."

=== Transaction record ===
Transaction date: 08/25/2026
Posting date: 08/25/2026
Card: XXXX-XXXX-XXXX-0312
Card type: Debit
Merchant: PSEUDON  [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-GS-03 | DSP-GS-03 | DSP-GS-03 |
| Fields wrong | merchant_response=no_response | none | merchant_response=UNKNOWN |
| Queue | network-dispute | network-dispute | network-dispute |
| Flags | none | none | none |
| Handled as | review: gate missed 95% precision on this split, so every case is reviewed | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | no | yes | |


## Regressed or unchanged: correct before and wrong after, then wrong in both

### `a-extract-test-0025` (test)

```text
=== Cardholder narrative ===
CALL NOTE | agent: Hana (desk 68) | caller: Jory Proxley | October 18, 2026
- Caller is asking about their debit card ending in 5116.
- Caller said: "Testwood Pet Supply charged me twice for one purchase. I only bought once; the second charge of USD 242.96 on August 31, 2026 is the duplicate I am disputing. I have the receipt for the single purchase I made. Testwood Pet Supply emailed me on September 28, 2026 to say they had processed a refund, but it has still not reached my account. I first phoned your card team about this on October 3, 2026 but the call dropped. [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-AP-01 | DSP-RC-01 | DSP-AP-01 |
| Fields wrong | none | none | none |
| Queue | reg-e-error-resolution | intake-exception | reg-e-error-resolution |
| Flags | none | none | none |
| Handled as | review: gate missed 95% precision on this split, so every case is reviewed | review: code DSP-RC-01 conflicts with claimed issue duplicate | |
| Ticket correct | yes | no | |

### `a-extract-test-0067` (test)

```text
=== Cardholder narrative ===
CALL NOTE | agent: Lena (dek 44) | callerr: Elio Templeby | 2026-09-04
- Caller is asking about thir credit carrd endinng in 5471.
- Caller said: "Notreal Fitness Club charged me twice for one purchase. I only bought oncce; the second charge of £61.51 on 2026-08-05 is the duplicate I am disputing. Both charges show the same merchant and the same amount. Please refund the duplcate charge"

=== Transaction record ===
TXN DT     | PST DT     | CARD                | CARD TYPE | MRCH                 | AMT   | CCY | AUTH  
-----------+------------+---------------------+- [...]
```

| | Before (`base`) | After (`tuned`) | Gold |
|---|---|---|---|
| Code | DSP-AP-01 | DSP-AP-01 | DSP-AP-01 |
| Fields wrong | merchant_response=no_response | merchant_name=NOTREAL FITNESS CLUB | merchant_name=Notreal Fitness Club; merchant_response=UNKNOWN |
| Queue | network-dispute | network-dispute | network-dispute |
| Flags | none | none | none |
| Handled as | review: gate missed 95% precision on this split, so every case is reviewed | review: gate missed 95% precision on this split, so every case is reviewed | |
| Ticket correct | yes | no | |

## Sources

- Workshop plan, section 7: the evidence pack and examples.md (internal build note omitted)
- [Before scorecard](base/scorecard.md) and [after scorecard](tuned/scorecard.md)
