# a-code: observed examples

Available record-level wins: 70; regressions: 9; unchanged: 241. No examples are invented.

## Win: a-code-test-0003 (test)

Input:
```text
MERCHANT ONBOARDING FORM
Application ID: ONB-177401
DBA / descriptor: ZZPAY*SAMPLEFIELD INTRODUCTIONS AGENCY INC
Address: 104 Synthetic Road, Stubbsville, GA 00033
Contact phone: (404) 555-0166
Average ticket: 88.00 USD
Business description: We bought the business and kept its old name, but we no longer offer dating memberships. Our business is personal advice services.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;8999&quot;} | {&quot;code&quot;: &quot;7277&quot;} | {&quot;code&quot;: &quot;7277&quot;} |

## Win: a-code-test-0012 (test)

Input:
```text
CALL NOTE | agent: agent 397 | caller: Nia Trialby | September 3, 2026 15:53
- New merchant called to confirm its category before going live.
- Merchant descriptor: PFX*EXAMPLEPORT CALL CENTER SALES (Exampleport WA).
- MERCHANT SAYS IT IS MAINLY GOODS SOLD BY OUTBOUND CALLLS.
- Call closed.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;UNKNOWN&quot;} | {&quot;code&quot;: &quot;5966&quot;} | {&quot;code&quot;: &quot;5966&quot;} |

## Win: a-code-test-0013 (test)

Input:
```text
From: dee.fictor@example.org
To: mcc-review@example.com
Date: August 21, 2026
Subject: MCC review

Please review the MCC for this newly onboarded merchant.

Descriptor: MKTPL*NOTREAL & DUMMER COPY SHOP
Location: Synthfield, IL
Expected average ticket: 4.00 USD
Website (www.copyshop24.example.com) lsts photocopies and prints.

Best,
Dee
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;5046&quot;} | {&quot;code&quot;: &quot;7338&quot;} | {&quot;code&quot;: &quot;7338&quot;} |

## Win: a-code-test-0014 (test)

Input:
```text
MERCHANT ONBOARDING FORM
Application ID: ONB-972472
DBA / descriptor: PFX*FOOTWEAR WHOLESALE FIXTURE CITY
Address: 3418 Fixture Way, Fixture City, AZ 00074
Contact phone: (602) 555-0136
Average ticket: $376.00
Business description: Only a small share of revenue is commercial clothing; the bulk (81%) comes from safety and work boots.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;5661&quot;} | {&quot;code&quot;: &quot;5139&quot;} | {&quot;code&quot;: &quot;5139&quot;} |

## Win: a-code-test-0023 (test)

Input:
```text
From: esme17@example.net
To: mcc-review@example.com
Date: 01/07/2026
Subject: New merchant - category?

Please review the MCC for this newly onboarded merchant.

Descriptor: PP-ZZ*PSEUDON'S PERSONAL SHOPPER INC
Location: Placeholder Springs, CO
Expected average ticket: $1,838.00
Business description: buying on behalf of clients.

Best,
Esme
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;7399&quot;} | {&quot;code&quot;: &quot;7278&quot;} | {&quot;code&quot;: &quot;7278&quot;} |

## Regression or unchanged: a-code-test-0072 (test)

Input:
```text
Ines Notreal
1888 Example Street
Testville, TX 00018

2026-09-07

Card Disputes Team
PO Box 0100
Sampleton, OH 00011

Dear Disputes Team,

I would like to raise a dispute. Earlier there was another issue ("description is a string of letters and numbers"), but that was sorted out. What I need help with now: can you send me the receipt for this charge. Could you look into it and get back to me?

2026-08-20 | Demoworth Learning | USD 108.37 | card ending 8825

Sincerely,
Ines Notreal
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;DSP-ST-03&quot;} | {&quot;code&quot;: &quot;DSP-ST-05&quot;} | {&quot;code&quot;: &quot;DSP-ST-03&quot;} |

## Regression or unchanged: a-code-test-0106 (test)

Input:
```text
AUTH_TS: 2026-07-17T14:07:55Z
MERCH_DESC: SP *MOCKBURG OFFICE SUPPLIES INC
MERCH_CITY: MOCKBURG
MERCH_ST: PA
AMT: $18.43
ENTRY: CTLS
TERM_ID: T833061
RESP: 00
ANALYST_NOTE: Acquirer file lists the business as office supplies and paper.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;5111&quot;} |  | {&quot;code&quot;: &quot;5111&quot;} |
