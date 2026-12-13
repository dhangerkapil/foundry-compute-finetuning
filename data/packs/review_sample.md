# Review sample

10 items per pack drawn with seed 20261210 for review round 6. Verdicts are in data/REVIEW.md.

## a-code-test-0117 (dispute, adversarial, call_note)

```text
CALL NOTE | agent: Noor (ext 937) | caller: Esme Fixtureson | April 2, 2026 10:28
- Caller verified (security questions).
- Cust says: Sorry to bother you, but something is wrong with a payment.
- The problem is this: the concert was cancelled and no refund.
- Please open a dispute on my behalf.
- Txn confirmed with caller: Charge of $24.37 from Ashgrove-Test Tickets on March 10, 2026 (card ending 7612)
- Caller mentioned an older case from September 2, 2025 (ref DSP-2026-304943, closed) about: The tip was changed after I signed. Not part of this dispute.
- Dispute form sent.
```

Gold: `{"code": "DSP-GS-02"}`

Meta: `{"workflow": "3A", "difficulty": "adversarial", "renderer": "call_note", "linked_codes": {"dispute_category": "DSP-GS-02"}, "distractor_code": "DSP-AC-01", "regulation": "Reg Z", "rail": "both"}`

## a-code-train-0975 (settlement_break, clean, swift)

```text
Received sese.024:
<SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>TRD85688556</AcctOwnrTxId></TxId>
  <FinInstrmId><ISIN>ZZEFEWPZ9B06</ISIN></FinInstrmId>
  <SttlmSts><Pdg><Rsn><Cd><Prtry>NARR</Prtry></Cd><AddtlRsnInf>Agent comment - held under pledge, not available.</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TradDt>2026-10-01</TradDt>
  <IntndSttlmDt>2026-10-05</IntndSttlmDt>
</SctiesSttlmTxStsAdvc>
Analyst: Custodian reports the instruction below as pending.
```

Gold: `{"code": "SBR-SEC-04"}`

Meta: `{"workflow": "3B", "difficulty": "clean", "renderer": "swift", "linked_codes": {"settlement_break_reason": "SBR-SEC-04"}, "typical_desk": "Treasury"}`

## a-code-train-0930 (mcc, ambiguous, email)

```text
From: mara71@example.com
To: mcc-review@example.com
Cc: ops-queue@example.com
Date: 2026-01-22
Subject: Merchant onboarding note

Please review the MCC for this newly onboarded merchant.

Descriptor: TESTWOOD & DEMOWORTH GADGET FIX
Location: Demo Falls, MN
Expected average ticket: $28.00
Main line of business: TV and audio repairs. Some air conditioning repairs as an add-on.

Thank you,
Mara
```

Gold: `{"code": "7622"}`

Meta: `{"workflow": "3A", "difficulty": "ambiguous", "renderer": "email", "linked_codes": {"mcc": "7622"}, "distractor_code": "7623"}`

## a-code-train-0341 (mcc, clean, form)

```text
MERCHANT ONBOARDING FORM
Application ID: ONB-310648
DBA / descriptor: AGGR*MOTORING ASSOCIATION BY STUBBINGTON
Address: 8488 Example Street, Placeholder Springs, CO 00010
Contact phone: (303) 555-0133
Average ticket: $198.00
Business description: Roadside assistance plans.
```

Gold: `{"code": "8675"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "renderer": "form", "linked_codes": {"mcc": "8675"}}`

## a-code-train-0308 (mcc, noisy, call_note)

```text
CALL NOTE | agent: agent 663 | caller: Femi Quillfeather | March 13, 2026 09:02
- Caller asked what a charge on the statement is.
- Descriptor shown: DEVOTIONAL SUPPLIES BY DEMOWORTH (Notrealton NC), amount USD 12.58, March 2, 2026.
- CARDHOOLDER SAYS THE MERCHANT'S WEBSITE (WWW.DEVOTIONALSUPPLIES48.EXAMPLE.COM) OFFERS DEVOTIONAL GIFTSS.
- Caller satisfied; no dispute raised.
```

Gold: `{"code": "5973"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "renderer": "call_note", "linked_codes": {"mcc": "5973"}}`

## a-code-train-0449 (dispute, noisy, chat)

```text
CHAT TRANSCRIPT
[15:11] Agent: Hi, thanks for contacting us. How can I help?
[15:12] Noor: I have a problem with a recnt transaction.
[15:13] Noor: I'll keep it sort - machine said transaction complete but no bills.
[15:14] Noor: Coould you look into it and get bacck to me?
[15:18] Agent: Thanks, I'll get that logged.
```

Gold: `{"code": "DSP-AC-02"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "renderer": "chat", "linked_codes": {"dispute_category": "DSP-AC-02"}, "regulation": "Reg E", "rail": "debit"}`

## a-code-test-0031 (mcc, noisy, auth_log)

```text
AUTH_TS: 2026-08-11T18:15:24Z
MERCH_DESC: THE PHOTO STUDIO AT MOCKBURG GROUP #6604
MERCH_CITY: MOCKBURG
MERCH_ST: PA
AMT: USD 64.22
ENTRY: MOTO
TERM_ID: T996736
RESP: 00
ANALYST_NOTE: merchant file: portrait photography.
```

Gold: `{"code": "7221"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "renderer": "auth_log", "linked_codes": {"mcc": "7221"}}`

## a-code-train-0078 (mcc, clean, auth_log)

```text
AUTH_TS: 2026-02-11T11:22:05Z
MERCH_DESC: SP *DOLLAR STORE BY PSEUDON LLC
MERCH_CITY: PLACEHOLDER SPRINGS
MERCH_ST: CO
AMT: $2.89
ENTRY: CTLS
TERM_ID: T576129
RESP: 00
ANALYST_NOTE: Merchant file: variety goods.
```

Gold: `{"code": "5331"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "renderer": "auth_log", "linked_codes": {"mcc": "5331"}}`

## a-code-train-0646 (mcc, clean, auth_log)

```text
AUTH_TS | 2026-03-04T18:40:21Z
MERCH_DESC | TST*QUILLFEATHER'S OPTOMETRISTS
MERCH_CITY | FIXTURE CITY
MERCH_ST | AZ
AMT | USD 2170.77
ENTRY | CHIP
TERM_ID | T827194
RESP | 00
ANALYST_NOTE | Cardholder recalls the purchase was eye care treatment.
```

Gold: `{"code": "8042"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "renderer": "auth_log", "linked_codes": {"mcc": "8042"}}`

## a-code-train-0279 (mcc, clean, raw_line)

```text
Line: 07/20 CARPENTRY BY SPECIMEN #4238 SYNTHFIELD IL USD 226.82
Receipt line items point to custom carpentry work.
```

Gold: `{"code": "1750"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "renderer": "raw_line", "linked_codes": {"mcc": "1750"}}`

## a-extract-train-0133 (descriptor, missing, table)

```text
Date       | Description                   | Amount
-----------+-------------------------------+-------
07/13/2026 | XPY*PROXLEY COLLISION REPAIRS | 502.21
```

Gold: `{"merchant_name": "Proxley Collision Repairs", "aggregator": "XPY", "city": "UNKNOWN", "state": "UNKNOWN", "country": "UNKNOWN", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "UNKNOWN", "descriptor_type": "aggregated"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "7531"}, "amount": "502.21", "locale": "US", "variant": "name_only"}`

## a-extract-train-0319 (dispute, adversarial, email)

```text
=== Cardholder narrative ===
From: farah90@example.com
To: card.disputes@example.com
Date: May 17, 2026
Subject: Disputed charge Draftwell Garden Center

Hello,

I am writing about my debit card ending in 1187.

On April 18, 2026 I paid Draftwell Garden Center USD 417.72. What arrived is a different model and size from the one listed on the website.

I have a screenshot of the listing I ordered from.

It is still in its original packaging and I can send it back.

To be clear, this is not about the Dummer Bistro charge, which is mine. Your case reference 9012-7578 was quoted on my last call.

Please refund the charge.

> On April 1, 2026, Testwood Savings Bank Customer Services wrote:
> Your account statement is ready. Opening balance USD 1858.57.
> Reference 2055.

Regards,
Farah Ashgrove-Test

=== Transaction record ===
Opening balance: $277.40
Statement date: 05/02/2026
Transaction date | Posting date | Card                | Card type | Merchant                    | Amount   | Currency | Auth code
-----------------+--------------+---------------------+-----------+-----------------------------+----------+----------+----------
03/30/2026       | 03/31/2026   | XXXX-XXXX-XXXX-1187 | Debit     | FAKENHAM-LOWE GARDEN CENTER | 99.60    | USD      | 178122   
04/16/2026       | 04/17/2026   | XXXX-XXXX-XXXX-1187 | Debit     | QUILLFEATHER ELECTRONICS    | 1,663.32 | USD      | 478569   
04/18/2026       | 04/20/2026   | XXXX-XXXX-XXXX-1187 | Debit     | DRAFTWELL GARDEN CENTER     | 417.72   | USD      | 719105

=== Merchant response ===
From: support@draftwellgardencenter.example.com
To: farah90@example.com
Date: May 16, 2026
Subject: Re: your order with Draftwell Garden Center

We have reviewed your request and are unable to offer a refund. Our records show the order was fulfilled in line with our terms.
```

Gold: `{"cardholder_name": "Farah Ashgrove-Test", "card_last4": "1187", "transaction_date": "2026-04-18", "posting_date": "2026-04-20", "amount": "417.72", "currency": "USD", "merchant_name": "Draftwell Garden Center", "notice_date": "2026-05-17", "card_rail": "debit", "claimed_issue": "not_as_described", "merchant_response": "declined", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-GS-03"}, "regulation": "Card network rules", "reg_ref": "", "notice_date": "2026-05-17", "statement_date": "2026-05-02", "statement_deadline": "UNKNOWN", "transaction_date": "2026-04-18", "card_rail": "debit", "locale": "US", "narrative_style": "email", "variant": "adversarial"}`

## a-extract-test-0297 (descriptor, clean, table)

```text
Date       | Description                               | Amount
-----------+-------------------------------------------+-------
03/27/2026 | SP*SAMPLEFIELD HARVEST UNION SAMPLETON OH | 367.03
```

Gold: `{"merchant_name": "Samplefield Harvest Union", "aggregator": "SP", "city": "Sampleton", "state": "OH", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "aggregated"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "0763"}, "amount": "367.03", "locale": "US", "variant": "clean"}`

## a-extract-train-0496 (dispute, clean, call_note)

```text
=== Cardholder narrative ===
CALL NOTE | agent: Xia (desk 66) | caller: Kemi Mockridge | September 10, 2026
- Caller is asking about their debit card ending in 7418.
- Caller said: "On August 19, 2026 I tried to take out cash at Fakenham-Lowe Credit Union ATM. My account was debited 300.00 USD but no cash came out. I kept the receipt the machine printed. Please put the money back into my account."

=== Transaction record ===
Transaction date: 08/19/2026
Posting date: 08/20/2026
Card: XXXX-XXXX-XXXX-7418
Card type: Debit
Merchant: FAKENHAM-LOWE CREDIT UNION ATM
Amount: 300.00
Currency: USD
Auth code: 770318
```

Gold: `{"cardholder_name": "Kemi Mockridge", "card_last4": "7418", "transaction_date": "2026-08-19", "posting_date": "2026-08-20", "amount": "300.00", "currency": "USD", "merchant_name": "Fakenham-Lowe Credit Union ATM", "notice_date": "2026-09-10", "card_rail": "debit", "claimed_issue": "atm_cash_not_dispensed", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-AC-02"}, "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(v)", "notice_date": "2026-09-10", "statement_date": "2026-09-17", "statement_deadline": "2026-11-16", "transaction_date": "2026-08-19", "card_rail": "debit", "locale": "US", "narrative_style": "call_note", "variant": "clean"}`

## a-extract-train-0010 (descriptor, clean, form)

```text
Raw descriptor: QUILLFEATHER SPRAY SHOP QUILLFEATHERSPRAYSHOP.EXAMPLE DEMO FALLS MN
Amount: 700.32
Date: 2026-07-20
```

Gold: `{"merchant_name": "Quillfeather Spray Shop", "aggregator": "none", "city": "Demo Falls", "state": "MN", "country": "US", "phone": "UNKNOWN", "url": "quillfeathersprayshop.example", "store_number": "UNKNOWN", "channel": "online", "descriptor_type": "direct"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "7535"}, "amount": "700.32", "locale": "US", "variant": "clean"}`

## a-extract-val-0099 (dispute, missing, letter)

```text
=== Cardholder narrative ===
Pia Specimen
473 Stub Close
Synthfield, IL 00083

Testwood Savings Bank
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my credit card ending in 6007.

Draftwell Auto Repair charged me twice for one purchase. I only bought once; the second charge of 1,617.81 USD on 2026-04-19 is the duplicate I am disputing.

Both charges show the same merchant and the same amount.

Please refund the duplicate charge.

Sincerely,
Pia Specimen

=== Transaction record ===
Transaction date | Posting date | Card                | Card type | Merchant              | Amount   | Currency | Auth code
-----------------+--------------+---------------------+-----------+-----------------------+----------+----------+----------
2026-04-19       | 2026-04-20   | XXXX-XXXX-XXXX-6007 | Credit    | DRAFTWELL AUTO REPAIR | 1,617.81 | USD      | 151265   
2026-04-19       | 2026-04-20   | XXXX-XXXX-XXXX-6007 | Credit    | DRAFTWELL AUTO REPAIR | 1,617.81 | USD      | 913564
```

Gold: `{"cardholder_name": "Pia Specimen", "card_last4": "6007", "transaction_date": "2026-04-19", "posting_date": "2026-04-20", "amount": "1617.81", "currency": "USD", "merchant_name": "Draftwell Auto Repair", "notice_date": "UNKNOWN", "card_rail": "credit", "claimed_issue": "duplicate", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-AP-01"}, "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "notice_date": "2026-04-26", "statement_date": "2026-04-23", "statement_deadline": "2026-06-22", "transaction_date": "2026-04-19", "card_rail": "credit", "locale": "US", "narrative_style": "letter", "variant": "notice"}`

## a-extract-test-0039 (dispute, adversarial, letter)

```text
=== Cardholder narrative ===
Elio Samplefield
5621 Test Court
Sampleton, OH 00077

September 15, 2026

Example Bank
Card Disputes
PO Box 0001

Dear Sir or Madam,

I am writing about my debit card ending in 2409.

Please send me the receipt or sales slip for the $571.61 charge from Draftwell Auto Repair on September 1, 2026, so I can check whether it is right.

I would like a copy of the sales record for this charge.

To be clear, this is not about the Specimen Garden Center charge, which is mine. Your case reference 3285-6629 was quoted on my last call.

Please look into it and let me know.

> On August 13, 2026, Example Bank Customer Services wrote:
> Your account statement is ready. Opening balance $1,284.58.
> Reference 7514.

Sincerely,
Elio Samplefield

=== Transaction record ===
Opening balance: $739.82
Statement date: 09/12/2026
Transaction date | Posting date | Card                | Card type | Merchant              | Amount | Currency | Auth code
-----------------+--------------+---------------------+-----------+-----------------------+--------+----------+----------
08/18/2026       | 08/19/2026   | XXXX-XXXX-XXXX-2409 | Debit     | NULLBERG PET SUPPLY   | 132.77 | USD      | 962357   
08/19/2026       | 08/20/2026   | XXXX-XXXX-XXXX-2409 | Debit     | NULLBERG FURNITURE    | 897.27 | USD      | 170552   
08/25/2026       | 08/26/2026   | XXXX-XXXX-XXXX-2409 | Debit     | MOCKFORD AUTO REPAIR  | 713.39 | USD      | 260200   
09/01/2026       | 09/01/2026   | XXXX-XXXX-XXXX-2409 | Debit     | DRAFTWELL AUTO REPAIR | 571.61 | USD      | 889243
```

Gold: `{"cardholder_name": "Elio Samplefield", "card_last4": "2409", "transaction_date": "2026-09-01", "posting_date": "2026-09-01", "amount": "571.61", "currency": "USD", "merchant_name": "Draftwell Auto Repair", "notice_date": "2026-09-15", "card_rail": "debit", "claimed_issue": "other", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-ST-03"}, "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(vii)", "notice_date": "2026-09-15", "statement_date": "2026-09-12", "statement_deadline": "2026-11-11", "transaction_date": "2026-09-01", "card_rail": "debit", "locale": "US", "narrative_style": "letter", "variant": "adversarial"}`

## a-extract-train-0366 (settlement, clean, swift)

```text
Message: MT548 (synthetic training sample)
{1:F01JOHMZZJ3XXXX0000000000}{2:O548KOGWZZN0XXXXN}{4:
:16R:GENL
:20C::SEME//OPS92940191
:23G:INST
:16R:LINK
:20C::RELA//ORD-913135
:16S:LINK
:16R:STAT
:25D::SETT//PENF
:16R:REAS
:24B::PENF//NARR
:70D::REAS//Securities tied up in the voluntary event
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZEHNJASLU83
:36B::SETT//FAMT/3120000,
:19A::SETT//USD3147768,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20261005
:98A::TRAD//20261002
:16R:SETPRTY
:95P::REAG//ARCKZZT8
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//YRLJZZI2
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"message_type": "MT548", "sender_reference": "OPS92940191", "related_reference": "ORD-913135", "isin": "ZZEHNJASLU83", "quantity": "3120000", "settlement_date": "2026-10-05", "trade_date": "2026-10-02", "counterparty_bic": "ARCKZZT8", "place_of_settlement": "YRLJZZI2", "status": "failed", "reason_text": "Securities tied up in the voluntary event", "settlement_amount": "3147768.00", "currency": "USD"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-CAH-01"}, "expected_pset": "YRLJZZI2", "expected_counterparty_bic": "ARCKZZT8", "expected_quantity": "3120000", "market": "US", "variant": "clean"}`

## a-extract-train-0833 (settlement, ambiguous, swift)

```text
Message: MT548 (synthetic training sample)
{1:F01KCLNZZM6XXXX0000000000}{2:O548YVDMZZI6XXXXN}{4:
:16R:GENL
:20C::SEME//CST10032770
:23G:INST
:16R:LINK
:20C::RELA//INS-401309
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PENF
:16R:REAS
:24B::PENF//NARR
:70D::REAS//ISIN changed after the merger, instruction uses the old one
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZYRQ24JS4E9
:36B::SETT//UNIT/400,
:19A::SETT//USD64016,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260730
:98A::TRAD//20260729
:16R:SETPRTY
:95P::REAG//BOSPZZE5
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//GCGHZZN1
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"message_type": "MT548", "sender_reference": "CST10032770", "related_reference": "INS-401309", "isin": "ZZYRQ24JS4E9", "quantity": "400", "settlement_date": "2026-07-30", "trade_date": "2026-07-29", "counterparty_bic": "BOSPZZE5", "place_of_settlement": "GCGHZZN1", "status": "failed", "reason_text": "ISIN changed after the merger, instruction uses the old one", "settlement_amount": "64016.00", "currency": "USD"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-CAH-04"}, "expected_pset": "GCGHZZN1", "expected_counterparty_bic": "BOSPZZE5", "expected_quantity": "400", "market": "US", "variant": "two_status"}`

## a-extract-test-0253 (descriptor, clean, form)

```text
Raw descriptor: DUMMER SPECIALTY CONTRACTORS NOTREALTON NC
Amount: 4,983.00
Date: 2026-06-29
```

Gold: `{"merchant_name": "Dummer Specialty Contractors", "aggregator": "none", "city": "Notrealton", "state": "NC", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "direct"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "1799"}, "amount": "4983.00", "locale": "US", "variant": "clean"}`

## b-code-test-0242 (lob, clean, form)

```text
Ref: SUB-2026-218533
Broker: Demo Insurance Agency
Summary: Quote request for a family farm with 900 acres; wants protection for the wheat and corn acreage against yield loss. Annual revenue about $3,320,000; 18 employees.
```

Gold: `{"code": "LOB-CR"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-code-train-0583 (complaint_us, ambiguous, email)

```text
From: elio.proxley@example.org
To: complaints@example.com
Date: 07/26/2026
Subject: Complaint - CMP-2026-956303

To whom it may concern, I have an issue with a money transfer. Two things have gone wrong. First, there was the agent hung up on me. Second, I can't add money from my bank. I called on 07/08/2026 and was told someone would call back. Nobody did. Your team already fixed the second one. The first one is still not fixed.

- 
Elio Proxley
```

Gold: `{"code": "CFPB-MT-010"}`

Meta: `{"workflow": "3C", "difficulty": "ambiguous"}`

## b-code-train-0221 (complaint_uk, ambiguous, call_note)

```text
CALL NOTE | agent: team B | caller: Cleo Pseudon | 2026-10-23
- Filing this because nobody on the firm's help line could help with the buildings and contents policy.
- Two things have gone wrong.
- First, they've applied an exclusion cust was never told about.
- Second, the renewal was processed even though cust cancelled.
- The amount involved is 36,820.90 GBP.
- The first problem is the one cust wants put right.
- The other was dealt with already.
```

Gold: `{"code": "FCA-BC-01"}`

Meta: `{"workflow": "3C", "difficulty": "ambiguous"}`

## b-code-train-0729 (lob, clean, form)

```text
Application received May 28, 2026. Applicant: Xia Templeby (personal client). Cover requested: lifetime cover for a puppy. Requested limit $10,000.
```

Gold: `{"code": "LOB-PET"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-code-train-0156 (lob, missing, form)

```text
Agent call 2026-07-07: Elio Fakenham-Lowe, a returning customer wants a quote, no details yet.
```

Gold: `{"code": "UNKNOWN"}`

Meta: `{"workflow": "3D", "difficulty": "missing"}`

## b-code-val-0012 (lob, ambiguous, form)

```text
Ref: SUB-2026-263658
Broker: Sample Risk Partners
Summary: Renewal summary - insured: a boutique hotel. Policy covers third-party bodily injury and property damage from operations. Expiring premium $30,129.41; renewal date 10/14/2026. Vehicles owned by the business and driven by staff is placed elsewhere and renews later; please quote third-party bodily injury and property damage from operations now.
```

Gold: `{"code": "LOB-GL"}`

Meta: `{"workflow": "3D", "difficulty": "ambiguous"}`

## b-code-val-0094 (peril, ambiguous, call_note)

```text
CALL NOTE | FNOL-2026-294969 | handler: adjuster J. Testwell | caller: insured (policyholder)
Policyholder phoned to report a loss on May 1, 2026: the parts supplier knocked out by the storm. Claim is for income while closed, about $43,000. Caller first thought it was a grid outage shutting the factory, but now says it was the above.
```

Gold: `{"code": "PRL-BIT-02"}`

Meta: `{"workflow": "3D", "difficulty": "ambiguous"}`

## b-code-train-0252 (lob, clean, form)

```text
Policy summary. Named insured: Jun Pseudon, an individual. Coverage: the house, garage and personal liability. Limit $750,000, deductible $100.
```

Gold: `{"code": "LOB-HO"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-code-val-0005 (peril, clean, call_note)

```text
CALL NOTE | CLM-2026-721059 | handler: adjuster J. Testwell | caller: insured
Caller reports doors sticking and walls cracking as the ground moves on 01/22/2026. Claim is for contents of unit 4. Caller estimates $25,000. Advised to keep photos and receipts.
```

Gold: `{"code": "PRL-ERT-02"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-code-train-0064 (complaint_us, ambiguous, letter)

```text
Jun Dummer
5402 Stub Close
Exampleport WA 00004

2026-05-24

Complaints Team
Example Financial Inc.

Dear Sir or Madam,

To whom it may concern, I have an issue with the home loan. Two things have gone wrong. First, the monitoring fee was added to my escrow. Second, they started foreclosure while I was applying for help. I called on 2026-05-10 and was told someone would call back. Nobody did. Your team already fixed the first one. The second one is still not fixed.

Thanks,
Jun Dummer
```

Gold: `{"code": "CFPB-MTG-002"}`

Meta: `{"workflow": "3C", "difficulty": "ambiguous"}`

## b-extract-train-0500 (complaint, ambiguous, email)

```text
From: Esme Testwood <esme28@example.net>
To: complaints@example.com
Date: 06/20/2026
Subject: Complaint - please read

This is a formal complaint about my mortgage (account ending 4273). In short, my payment sent on 06/11/2026 was not applied to my loan for 3 weeks.

On top of that, my escrow account was charged for a tax bill that was already paid. I am disputing USD 1950.13. My loan balance is 109,902.22 USD, which is not what I am disputing. I first called you about this on 06/13/2026. Please apply my payment correctly and fix my account. If that is not possible, I expect compensation for the trouble.

Regards,
Esme Testwood
```

Gold: `{"customer_name": "Esme Testwood", "account_last4": "4273", "product": "mortgage", "date_of_complaint": "2026-06-20", "amount_disputed": "1950.13", "desired_outcome": "fix_servicing", "issues": [{"issue": "servicing_delay", "evidence": "my payment sent on 06/11/2026 was not applied to my loan for 3 weeks"}, {"issue": "billing_error", "evidence": "my escrow account was charged for a tax bill that was already paid"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "ambiguous", "linked_codes": {"cfpb_code": "CFPB-MTG-001"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": true, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "US"}`

## b-extract-train-0110 (kyc_loan, clean, form)

```text
LOAN APPLICATION AND KYC PACKET
Application ref: TEST-AP-485348
[page 1] APPLICANT DETAILS
Full name: Otto Specimen
Date of birth: 17 Sep 1963
ID document: Driving licence
ID number: TEST-ID-GSXUD0
Address: 183 Fixture Way
Town/City: Fixturby
Postcode: ZZ99 4LP

[page 2] EMPLOYMENT AND INCOME
Employer: Testwood Engineering Ltd
Annual gross income: GBP 69000.00

[page 3] LOAN REQUEST
Loan amount requested: GBP 8000.00
Purpose of loan: Consolidate credit cards
```

Gold: `{"applicant_name": "Otto Specimen", "date_of_birth": "1963-09-17", "id_document_type": "drivers_license", "id_document_number": "TEST-ID-GSXUD0", "address_line1": "183 Fixture Way", "city": "Fixturby", "postcode_or_zip": "ZZ99 4LP", "employer": "Testwood Engineering Ltd", "annual_income": "69000.00", "loan_amount_requested": "8000.00", "loan_purpose": "debt_consolidation"}`

Meta: `{"workflow": "3C", "subtask": "kyc_loan", "difficulty": "clean", "linked_codes": {}, "jurisdiction": "UK"}`

## b-extract-test-0252 (complaint, clean, letter)

```text
Ines Specimen
4558 Mock Boulevard
Testville TX 00023

05/03/2026

Customer Relations
Example National Bank

Dear Sir or Madam,

I need to raise a complaint regarding my credit card (account ending 4900). Specifically, a late fee was added even though my payment arrived on time.

Also, I spent 3 hours on hold and was disconnected twice. This comes to $25.50 in total. I am asking you to waive this fee. I will file a complaint with the CFPB if this is not fixed.

Sincerely,
Ines Specimen
```

Gold: `{"customer_name": "Ines Specimen", "account_last4": "4900", "product": "credit card", "date_of_complaint": "2026-05-03", "amount_disputed": "25.50", "desired_outcome": "waive_fees", "issues": [{"issue": "fees_charged", "evidence": "a late fee was added even though my payment arrived on time"}, {"issue": "poor_service", "evidence": "I spent 3 hours on hold and was disconnected twice"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "clean", "linked_codes": {"cfpb_code": "CFPB-CC-005"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": true}, "jurisdiction": "US"}`

## b-extract-train-0253 (submission, noisy, email)

```text
From: elio52@example.net
To: submissions@example.com
Date: 2026-06-21
Subject: Submission - Nullberg Bakery LLC - Cyber

[page 1]
Hi team,


Please find attached our submision for Nullberg Bakery LLC, Cyber.
Line of businss: Cyber
Annual revenue: $11,950,000.00; about 21,000 customer records held.
Proposed effetive date: 2026-08-10
Requested limit: $3,000,000.00 per claim.
Largest single looss: 2024-2025 rnsomware incident, 186,184.80 USD paid.

Thanks,
Elio Demoworth
Notrealton Insurance Services
(303) 555-0199

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                               | Occupancy | Employees
----+---------------------------------------+-----------+----------
1   | 7733 Fixture Way, Mockburg, PA 00028  | Retail    | 38       
2   | 6322 Demo Drive, Synthfield, IL 00079 | Retail    | 28       
3   | 1510 Stub Close, Mockburg, PA 00059   | Retail    | 37       

[page 3]
LOS RUN (5 years, valed 2026-06-17)
Policy year | Claims | Paid        | Reserved  
------------+--------+-------------+-----------
2021-2022   | 0      | $0.00       | $0.00     
2022-2023   | 0      | $0.00       | $0.00     
2023-2024   | 0      | $0.00       | $0.00     
2024-2025   | 2      | $188,160.40 | $1,827.74 
2025-2026   | 1      | $1,616.93   | $12,381.15
```

Gold: `{"insured_name": "Nullberg Bakery LLC", "broker_name": "Notrealton Insurance Services", "effective_date": "2026-08-10", "line_of_business": "Cyber", "total_insured_value": "UNKNOWN", "number_of_locations": "3", "loss_years_reported": "5", "total_paid_losses": "189777.33", "largest_single_loss": "186184.80", "requested_limit": "3000000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "noisy", "linked_codes": {"lob": "LOB-CY"}}`

## b-extract-train-0592 (fnol, adversarial, form)

```text
FIRST NOTICE OF LOSS - ONLINE FORM
Insured: Pia Nullberg
Policy number: HO-4506333
Agent phone: (404) 555-0158
Callback number: (404) 555-0131
Injuries: No injuries
Prior loss: 08/14/2023 (closed)
Claim reference: HO-4190802
Description: the electrical panel bursting into flames
Loss location: 9578 Placeholder Avenue, Stubbsville, GA 00064
Date of loss: 08/14/2026
Estimated damage: $4,200
Time of loss: 1:40 AM
```

Gold: `{"policy_number": "HO-4506333", "insured_name": "Pia Nullberg", "date_of_loss": "2026-08-14", "time_of_loss": "01:40", "loss_location": "9578 Placeholder Avenue, Stubbsville, GA 00064", "loss_description": "the electrical panel bursting into flames", "police_report_number": "UNKNOWN", "injuries": "no", "estimated_amount": "4200.00", "contact_phone": "(404) 555-0131", "page_ref": "UNKNOWN"}`

Meta: `{"workflow": "3D", "subtask": "fnol", "difficulty": "adversarial", "linked_codes": {"peril": "PRL-FIR-02", "lob": "LOB-RN"}}`

## b-extract-train-0331 (kyc_loan, clean, form)

```text
LOAN APPLICATION AND KYC PACKET
Application ref: TEST-AP-960697
[page 1] APPLICANT DETAILS
Full name: Kit Quillfeather
Date of birth: October 28, 1962
ID document: PASSPORT
ID number: TEST-ID-6LKY36
Address: 1658 Test Court
Town/City: Synthfield
State: IL
ZIP: 00001

[page 2] EMPLOYMENT AND INCOME
Employer: Mockridge Logistics
Annual gross income: 153,000.00 USD

[page 3] LOAN REQUEST
Loan amount requested: 40,000.00 USD
Purpose of loan: Kitchen renovation
```

Gold: `{"applicant_name": "Kit Quillfeather", "date_of_birth": "1962-10-28", "id_document_type": "passport", "id_document_number": "TEST-ID-6LKY36", "address_line1": "1658 Test Court", "city": "Synthfield", "postcode_or_zip": "00001", "employer": "Mockridge Logistics", "annual_income": "153000.00", "loan_amount_requested": "40000.00", "loan_purpose": "home_improvement"}`

Meta: `{"workflow": "3C", "subtask": "kyc_loan", "difficulty": "clean", "linked_codes": {}, "jurisdiction": "US"}`

## b-extract-train-0562 (complaint, clean, email)

```text
From: Bea Specimen <bea.specimen@example.com>
To: complaints@example.com
Date: 03/15/2026
Subject: Formal complaint

I am writing to complain about my collection account (account ending 4830). To be clear, a collector keeps calling me at work after I asked them to stop.

On top of that, I spent 9 hours on hold and was disconnected twice. I want these calls to stop.

Regards,
Bea Specimen
```

Gold: `{"customer_name": "Bea Specimen", "account_last4": "4830", "product": "collection account", "date_of_complaint": "2026-03-15", "amount_disputed": "UNKNOWN", "desired_outcome": "stop_contact", "issues": [{"issue": "collection_contact", "evidence": "a collector keeps calling me at work after I asked them to stop"}, {"issue": "poor_service", "evidence": "I spent 9 hours on hold and was disconnected twice"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "clean", "linked_codes": {"cfpb_code": "CFPB-DC-005"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "US"}`

## b-extract-test-0135 (submission, adversarial, email)

```text
From: gale.sandboxer@example.com
To: submissions@example.com
Date: 2026-02-08
Subject: Submission - Exampleton Printing Co. - Business owners policy

Hi team,

Please find attached our submission for Exampleton Printing Co., Business owners policy.
Line of business: Business owners policy
Proposed effective date: 2026-03-30
We need quotes by 2026-03-09.
Requesting liability limits of $500,000.00 per occurrence / $1,000,000.00 aggregate.
Largest single loss: 2024-2025 slip and fall, 135,245.97 USD paid.
For full disclosure, the insured had a $38,803.82 loss (theft of equipment) in 2019, before the loss-run period; it is closed.

SCHEDULE OF LOCATIONS
Loc | Address                                           | Occupancy | Construction | TIV        
----+---------------------------------------------------+-----------+--------------+------------
1   | 2821 Dummy Terrace, Placeholder Springs, CO 00034 | Office    | Frame        | $590,000.00
    | TOTAL                                             |           |              | $590,000.00

LOSS RUN (3 years, valued 2026-01-21)
Policy year | Claims | Paid        | Reserved 
------------+--------+-------------+----------
2023-2024   | 2      | $11,874.60  | $0.00    
2024-2025   | 2      | $143,442.65 | $0.00    
2025-2026   | 1      | $10,391.77  | $5,466.75

Thanks,
Gale Sandboxer
Fakenham-Lowe Risk Partners
9866 Mock Boulevard, Demo Falls, MN 00049
(612) 555-0187
```

Gold: `{"insured_name": "Exampleton Printing Co.", "broker_name": "Fakenham-Lowe Risk Partners", "effective_date": "2026-03-30", "line_of_business": "Business owners policy", "total_insured_value": "590000.00", "number_of_locations": "1", "loss_years_reported": "3", "total_paid_losses": "165709.02", "largest_single_loss": "135245.97", "requested_limit": "500000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "adversarial", "linked_codes": {"lob": "LOB-BOP"}}`

## b-extract-train-0398 (submission, ambiguous, email)

```text
From: jory.proxley@example.org
To: submissions@example.com
Date: 07/06/2026
Subject: Submission - Demoworth Logistics Inc. - Workers compensation

Hi team,

Please find attached our submission for Demoworth Logistics Inc., Workers compensation.
Line of business: Workers compensation
Proposed effective date: 08/25/2026
We need quotes by 07/31/2026.
Requesting employers liability limits of $500,000.00 each accident.
Largest single loss: 2025-2026 forklift injury to an employee, 115,573.53 USD paid.

SCHEDULE OF LOCATIONS
Loc | Address                                 | Occupancy    | Employees
----+-----------------------------------------+--------------+----------
1   | 1622 Example Street, Mockburg, PA 00060 | Distribution | 33       

LOSS RUN (4 years, valued 06/22/2026)
Policy year | Claims | Paid        | Reserved  | Incurred   
------------+--------+-------------+-----------+------------
2022-2023   | 1      | $8,729.69   | $1,780.77 | $10,510.46 
2023-2024   | 4      | $16,109.46  | $0.00     | $16,109.46 
2024-2025   | 1      | $4,400.56   | $0.00     | $4,400.56  
2025-2026   | 1      | $115,573.53 | $0.00     | $115,573.53

Thanks,
Jory Proxley
Mockford Risk Partners
(614) 555-0156
```

Gold: `{"insured_name": "Demoworth Logistics Inc.", "broker_name": "Mockford Risk Partners", "effective_date": "2026-08-25", "line_of_business": "Workers compensation", "total_insured_value": "UNKNOWN", "number_of_locations": "1", "loss_years_reported": "4", "total_paid_losses": "144813.24", "largest_single_loss": "115573.53", "requested_limit": "500000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "ambiguous", "linked_codes": {"lob": "LOB-WC"}}`

## b-extract-train-0401 (fnol, clean, call_note)

```text
CALL NOTE | agent: Femi Nullberg | caller: Xia Specimen | February 23, 2026
- Policy number PA-9402668.
- Insured Xia Specimen reporting the loss.
- Loss occurred on February 20, 2026.
- Time of loss approx. 10:40pm.
- Location of loss: 3735 Trial Parkway, Notrealton, NC 00023.
- Caller reports someone hitting my parked car and driving off.
- Police report filed, report number PD-886733.
- Nobody was hurt.
- Caller estimates damage at about $24,000.
- Best callback number (919) 555-0185.
```

Gold: `{"policy_number": "PA-9402668", "insured_name": "Xia Specimen", "date_of_loss": "2026-02-20", "time_of_loss": "22:40", "loss_location": "3735 Trial Parkway, Notrealton, NC 00023", "loss_description": "someone hitting my parked car and driving off", "police_report_number": "PD-886733", "injuries": "no", "estimated_amount": "24000.00", "contact_phone": "(919) 555-0185", "page_ref": "UNKNOWN"}`

Meta: `{"workflow": "3D", "subtask": "fnol", "difficulty": "clean", "linked_codes": {"peril": "PRL-VEH-04", "lob": "LOB-PA"}}`
