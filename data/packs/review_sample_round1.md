# Review sample

10 items per pack drawn with seed 20261210. Verdicts are in data/REVIEW.md.

## a-code-train-0461 (settlement_break, adversarial, email)

```text
From: qfictor@example.net
To: settlements@example.com
Cc: ops-queue@example.com
Date: April 29, 2026
Subject: Settlement status update

Please see the pending settlement below. Investigation so far: broker failing to deliver. Cause: they do not have the bonds. Chasing cpty.

Our ref: TRD10749213
ISIN: ZZ4BUMG6KOJ0
Quantity: 16,800
ISD: 27/09/2026
Settlement amount: EUR 8878932.07
Type: DVP

Kind regards,
Quin Fictor
Asset Servicing

For reference, last week's break on TRD39994863 was: They instructed in USD, we have EUR (closed).
```

Gold: `{"code": "SBR-CPM-02"}`

Meta: `{"workflow": "3B", "difficulty": "adversarial", "linked_codes": {"settlement_break_reason": "SBR-CPM-02"}, "distractor_code": "SBR-TDM-03", "typical_desk": "Settlements"}`

## a-code-train-0775 (mcc, ambiguous, call_note)

```text
CALL NOTE | agent: agent 769 | caller: Farah Draftwell | 2026-08-20 12:20
- Merchant called support about how its sales are categorised.
- Descriptor shown: ZZPAY*THE PAVING CO & JOINERY AT STUBBSVILLE (Mockburg PA), amount $850.94, August 20, 2026.
- Roughly 66% of card volume is foundation pouring, the remaining 34% is custom carpentry work.
- Sent to MCC review.
```

Gold: `{"code": "1771"}`

Meta: `{"workflow": "3A", "difficulty": "ambiguous", "linked_codes": {"mcc": "1771"}, "distractor_code": "1750"}`

## a-code-train-0899 (mcc, clean, form)

```text
MERCHANT ONBOARDING FORM
Application ID: ONB-432833
DBA / descriptor: SPECIMEN'S SHOW TICKETS LLC
Address: 2007 Placeholder Avenue, Placeholder Springs, CO 00070
Contact phone: (617) 555-0199
Average ticket: USD 1745.86
Business description: Per the acquirer file the merchant does theatre tickets.
```

Gold: `{"code": "7922"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "linked_codes": {"mcc": "7922"}}`

## a-code-train-0256 (mcc, ambiguous, table)

```text
Monthly statement, card XXXX-XXXX-XXXX-6079
Post date   | Description                                      | Location      | Amount    
------------+--------------------------------------------------+---------------+-----------
23 Oct 2026 | PP-ZZ*STUBBSVILLE POLICY SERVICES & ANTIQUES LLC | Notrealton NC | 736.78 USD
Context: Primary business: insurance sold by mail or phone (about 70% of sales). Secondary: collectible antiques.
```

Gold: `{"code": "5960"}`

Meta: `{"workflow": "3A", "difficulty": "ambiguous", "linked_codes": {"mcc": "5960"}, "distractor_code": "5932"}`

## a-code-train-0516 (mcc, noisy, ocr)

```text
AUTH_TS | 2026-03-11T10:45:38Z
MERCH_DESC | PFX*NOTREAL METAL SUPPLY INC
MERCH_CITY | STUBB.SVILLE
MERCH_ST | GA
AMT | USD 1876.1`5
ENTRY | CNP-ECOM
TERM_ID | T241778
RESP | APPR0VED
ANALYST_NOTE | PER THE ACQUIRER FILE THE MRCH DOES CUT METAL PRODUCTS.
```

Gold: `{"code": "5051"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "linked_codes": {"mcc": "5051"}}`

## a-code-train-0577 (mcc, adversarial, form)

```text
AUTH_TS=2026-01-29T11:55:41Z
MERCH_DESC=WELLBEING COUNSELLING BOOKSHOP BY DRAFTWELL #7580
MERCH_CITY=PLACEHOLDER SPRINGS
MERCH_ST=CO
AMT=1,365.93 USD
ENTRY=MAG
TERM_ID=T573068
RESP=APPROVED
ANALYST_NOTE=Despite the name, the merchant does not do counselling sessions; it is books.
```

Gold: `{"code": "5942"}`

Meta: `{"workflow": "3A", "difficulty": "adversarial", "linked_codes": {"mcc": "5942"}, "distractor_code": "7277"}`

## a-code-test-0248 (dispute, missing, email)

```text
From: kemi89@example.org
To: disputes@example.com
Date: 12 Feb 2026
Subject: Please help

Something isn't right with my account this month, please check.

Transaction: 16 Oct 2026 SPECIMEN ONLINE MARKET $1,673.13 card XXXX-XXXX-XXXX-2047

Cheers,
Kemi Ashgrove-Test
(201) 555-0129
```

Gold: `{"code": "UNKNOWN"}`

Meta: `{"workflow": "3A", "difficulty": "missing", "linked_codes": {"dispute_category": "UNKNOWN"}}`

## a-code-train-0263 (mcc, noisy, ocr)

```text
MRCH ONBOARDING FORM
App1ication ID: ONB-919634
DBA / descriptor: MKTPL*MEDIA BUYERS BY NULLBERG
Address: 1089 Placeholder Avenue, Demo Falls, MN 00064
Contact phone: (808) 555-0118
Average ticket: USD 2063.23
```

Gold: `{"code": "7311"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "linked_codes": {"mcc": "7311"}}`

## a-code-train-0411 (dispute, noisy, email)

```text
From: bram.proxley@example.org
To: disputes@example.com
Date: 17/08/2026
Subject: Charge query

Following up on my stmt this month. The reason I'm disputing it: unauthorised internet transaction. pls investigate and refund me.

Regards,
Bram Proxley
(201) 555-0118
```

Gold: `{"code": "DSP-FR-01"}`

Meta: `{"workflow": "3A", "difficulty": "noisy", "linked_codes": {"dispute_category": "DSP-FR-01"}, "regulation": "Reg E and Reg Z", "rail": "both"}`

## a-code-train-0990 (dispute, clean, email)

```text
From: esme11@example.com
To: disputes@example.com
Cc: ops-queue@example.com
Date: February 24, 2026
Subject: Refund request

I am contacting you about the transaction below. The reason I'm disputing it: a payment I made last week does not appear. Can you reverse this charge?

Card XXXX-XXXX-XXXX-6760 - Exampleton Home Goods - $828.32 - posted 2026-03-27

Thanks,
Esme Specimen
(415) 555-0113
```

Gold: `{"code": "DSP-ST-01"}`

Meta: `{"workflow": "3A", "difficulty": "clean", "linked_codes": {"dispute_category": "DSP-ST-01"}, "regulation": "Reg E", "rail": "debit"}`

## a-extract-test-0070 (settlement, noisy, email)

```text
From: settlement.ops@custodian.example.com
To: middle.office@example.org
Date: 09/15/2026
Subject: Settlement breaak ZZVH2DST6360 our ref CST45063295

Hello team,

Please see the setttlement break below (our ref CST45063295, your ref INS-777772).

ISIN: ZZVH2DST6360
Quantity: 120 units
Trade date: 09/14/2026
Settlement date: 09/15/2026
Settlement amountt: USD 11,970.00
Counterparty (REAG): YRBCZZR3XXX
Place of settlemennt (PSET): LZVDZZH5XXX

Status: pending settlemen.
Reason: Cpty cash shortfall

Please chck yor instruction and amend or confirm.

Settlements Operations
Custodian Ops Desk, BIC OSBCZZF3XXX
```

Gold: `{"message_type": "email", "sender_reference": "CST45063295", "related_reference": "INS-777772", "isin": "ZZVH2DST6360", "quantity": "120", "settlement_date": "2026-09-15", "trade_date": "2026-09-14", "counterparty_bic": "YRBCZZR3XXX", "place_of_settlement": "LZVDZZH5XXX", "status": "pending", "reason_text": "Cpty cash shortfall", "settlement_amount": "11970.00", "currency": "USD"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-CPM-03"}, "expected_pset": "LZVDZZH5XXX", "expected_counterparty_bic": "FVZUZZG4XXX", "expected_quantity": "120", "variant": "noisy"}`

## a-extract-train-0163 (dispute, missing, email)

```text
=== Cardholder narrative ===
From: wsandboxer@example.com
To: card.disputes@example.com
Date: 15 Aug 2026
Subject: Disputed charge Placeholt Streaming

Hello,

I am writing about my credit card ending in 9883.

I returned my purchase to Placeholt Streaming (charged $2,379.76 on 3 Aug 2026). They confirmed a refund of $1,234.40 but it has never been credited to my account.

You applied my payment after the cutoff.

Please refund the charge.

Regards,
Wren Sandboxer

=== Transaction record ===
Transaction date | Card                | Card type | Merchant              | Amount   | Currency | Auth code
-----------------+---------------------+-----------+-----------------------+----------+----------+----------
07/09/2026       | XXXX-XXXX-XXXX-9883 | Credit    | TESTWOOD FITNESS CLUB | 423.31   | USD      | 630287   
08/03/2026       | XXXX-XXXX-XXXX-9883 | Credit    | PLACEHOLT STREAMING   | 2,379.76 | USD      | 156385
```

Gold: `{"cardholder_name": "Wren Sandboxer", "card_last4": "9883", "transaction_date": "2026-08-03", "posting_date": "UNKNOWN", "amount": "2379.76", "currency": "USD", "merchant_name": "Placeholt Streaming", "notice_date": "2026-08-15", "card_rail": "credit", "claimed_issue": "refund_not_credited", "merchant_response": "accepted", "refund_amount": "1234.40"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-RC-04"}, "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(4)", "notice_date": "2026-08-15", "statement_date": "2026-08-30", "transaction_date": "2026-08-03", "card_rail": "credit", "variant": "posting"}`

## a-extract-train-0678 (settlement, ambiguous, swift)

```text
Message: MT548 (synthetic training sample)
{1:F01PQUUZZA0XXXX0000000000}{2:O548NSWOZZR9XXXXN}{4:
:16R:GENL
:20C::SEME//SR23947870
:23G:INST
:16R:LINK
:20C::RELA//CLI-415667
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//They changed settlement agent last month
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ0Z6Y11RUC9
:36B::SETT//UNIT/2380,
:19A::SETT//USD69496,00
:98A::SETT//20260615
:98A::ESET//20260616
:98A::TRAD//20260611
:16R:SETPRTY
:95P::REAG//RKDAZZR9
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//TKDPZZY7001
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"message_type": "MT548", "sender_reference": "SR23947870", "related_reference": "CLI-415667", "isin": "ZZ0Z6Y11RUC9", "quantity": "2380", "settlement_date": "2026-06-15", "trade_date": "2026-06-11", "counterparty_bic": "RKDAZZR9", "place_of_settlement": "TKDPZZY7001", "status": "unmatched", "reason_text": "They changed settlement agent last month", "settlement_amount": "69496.00", "currency": "USD"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-SSI-02"}, "expected_pset": "LPJNZZR1XXX", "expected_counterparty_bic": "HOWHZZO3XXX", "expected_quantity": "2380", "variant": "eset"}`

## a-extract-train-0235 (dispute, clean, email)

```text
=== Cardholder narrative ===
From: sami65@example.com
To: card.disputes@example.com
Cc: ops-queue@example.com
Date: 05/15/2026
Subject: Disputed charge Nullberg Pet Supply

Hello,

I am writing about my credit card ending in 1316.

I do not recognise a charge from Nullberg Pet Supply for USD 1690.98 on 03/22/2026. I still have my card and I did not make or authorise this purchase.

Someone changed my email and phone on the account then transferred money out.

Account details changed without me, funds gone.

Please refund the charge.

Regards,
Sami Mockford

=== Transaction record ===
Transaction date: 2026-03-22
Posting date: 2026-03-23
Card: XXXX-XXXX-XXXX-1316
Card type: Credit
Merchant: NULLBERG PET SUPPLY
Amount: 1,690.98
Currency: USD
Auth code: 813536
```

Gold: `{"cardholder_name": "Sami Mockford", "card_last4": "1316", "transaction_date": "2026-03-22", "posting_date": "2026-03-23", "amount": "1690.98", "currency": "USD", "merchant_name": "Nullberg Pet Supply", "notice_date": "2026-05-15", "card_rail": "credit", "claimed_issue": "not_recognized", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-FR-04"}, "regulation": "Reg E and Reg Z", "reg_ref": "12 CFR 1005.11(a)(1)(i); 12 CFR 1026.13(a)(1)", "notice_date": "2026-05-15", "statement_date": "2026-04-14", "transaction_date": "2026-03-22", "card_rail": "credit", "variant": "clean"}`

## a-extract-train-0505 (dispute, missing, call_note)

```text
=== Cardholder narrative ===
CALL NOTE | agent: Rhea (desk 85) | caller: Rhea Proxley | 2026-08-08
- Caller is asking about their debit card.
- I do not recognise a charge from Fictor Books for USD 1879.65 on 2026-06-21. I still have my card and I did not make or authorise this purchase.
- A company I have never dealt with took a direct debit.
- Money pulled from my account by a firm I do not know.
- Please refund the charge.

=== Transaction record ===
Transaction date: 21 Jun 2026
Posting date: 23 Jun 2026
Card: on file
Card type: Debit
Merchant: FICTOR BOOKS
Amount: 1,879.65
Currency: USD
Auth code: 125756
```

Gold: `{"cardholder_name": "Rhea Proxley", "card_last4": "UNKNOWN", "transaction_date": "2026-06-21", "posting_date": "2026-06-23", "amount": "1879.65", "currency": "USD", "merchant_name": "Fictor Books", "notice_date": "2026-08-08", "card_rail": "debit", "claimed_issue": "not_recognized", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-FR-06"}, "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "notice_date": "2026-08-08", "statement_date": "2026-06-27", "transaction_date": "2026-06-21", "card_rail": "debit", "variant": "last4"}`

## a-extract-train-0107 (settlement, clean, swift)

```text
Message: MT548 (synthetic training sample)
{1:F01QJJDZZJ1XXXX0000000000}{2:O548VGNRZZH5XXXXN}{4:
:16R:GENL
:20C::SEME//OPS78651669
:23G:INST
:16R:LINK
:20C::RELA//ORD-503807
:16S:LINK
:16R:STAT
:25D::SETT//PENF
:16R:REAS
:24B::PENF//NARR
:70D::REAS//Back-to-back trade, incoming leg not settled
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ7UG8UPAGH7
:36B::SETT//UNIT/20000,
:19A::SETT//EUR2957000,00
:98A::SETT//20260121
:98A::TRAD//20260116
:16R:SETPRTY
:95P::DEAG//EUQQZZX1XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//PUBUZZO6001
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"message_type": "MT548", "sender_reference": "OPS78651669", "related_reference": "ORD-503807", "isin": "ZZ7UG8UPAGH7", "quantity": "20000", "settlement_date": "2026-01-21", "trade_date": "2026-01-16", "counterparty_bic": "EUQQZZX1XXX", "place_of_settlement": "PUBUZZO6001", "status": "failed", "reason_text": "Back-to-back trade, incoming leg not settled", "settlement_amount": "2957000.00", "currency": "EUR"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-SEC-02"}, "expected_pset": "PUBUZZO6001", "expected_counterparty_bic": "EUQQZZX1XXX", "expected_quantity": "20000", "variant": "clean"}`

## a-extract-test-0179 (dispute, clean, email)

```text
=== Cardholder narrative ===
From: gale45@example.com
To: card.disputes@example.com
Date: 12 Sep 2026
Subject: Disputed charge Fictor Pet Supply

Hello,

I am writing about my debit card ending in 5293.

I am disputing a charge of 227.02 USD from Fictor Pet Supply on 20 Jul 2026 because the transaction is not correct.

A payment I made last week does not appear.

Please refund the charge.

Regards,
Gale Notreal

=== Transaction record ===
Transaction date: 20 Jul 2026
Posting date: 22 Jul 2026
Card: XXXX-XXXX-XXXX-5293
Card type: Debit
Merchant: FICTOR PET SUPPLY
Amount: 227.02
Currency: USD
Auth code: 687106

=== Merchant response ===
From: support@fictorpetsupply.example.com
To: gale72@example.net
Date: 3 Sep 2026
Subject: Re: your order with Fictor Pet Supply

We have reviewed your request and processed a refund of 112.97 USD to the card ending 5293. Please allow 5 to 10 business days.
```

Gold: `{"cardholder_name": "Gale Notreal", "card_last4": "5293", "transaction_date": "2026-07-20", "posting_date": "2026-07-22", "amount": "227.02", "currency": "USD", "merchant_name": "Fictor Pet Supply", "notice_date": "2026-09-12", "card_rail": "debit", "claimed_issue": "other", "merchant_response": "accepted", "refund_amount": "112.97"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-ST-01"}, "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(iii)", "notice_date": "2026-09-12", "statement_date": "2026-08-13", "transaction_date": "2026-07-20", "card_rail": "debit", "variant": "clean"}`

## a-extract-val-0017 (settlement, missing, swift)

```text
<Document xmlns="urn:example:synthetic:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>CLI-633224</AcctOwnrTxId><AcctSvcrTxId>SR57915568</AcctSvcrTxId></TxId>
  <SttlmSts><Sts>PENF</Sts><Rsn><AddtlRsnInf>Lack of securities on our account</AddtlRsnInf></Rsn></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQ90ZUH9RK5</ISIN></FinInstrmId>
   <SttlmQty><Qty><Unit>740</Unit></Qty></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">123942.60</Amt></SttlmAmt>
   <SttlmDt>2026-10-06</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>GSWEZZT5001</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>XLTIZZB2XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"message_type": "sese.024", "sender_reference": "SR57915568", "related_reference": "CLI-633224", "isin": "ZZQ90ZUH9RK5", "quantity": "740", "settlement_date": "2026-10-06", "trade_date": "UNKNOWN", "counterparty_bic": "XLTIZZB2XXX", "place_of_settlement": "GSWEZZT5001", "status": "failed", "reason_text": "Lack of securities on our account", "settlement_amount": "123942.60", "currency": "GBP"}`

Meta: `{"workflow": "3B", "linked_codes": {"break_reason": "SBR-SEC-01"}, "expected_pset": "GSWEZZT5001", "expected_counterparty_bic": "XLTIZZB2XXX", "expected_quantity": "740", "variant": "no_trade"}`

## a-extract-train-0794 (dispute, missing, email)

```text
=== Cardholder narrative ===
From: qdraftwell@example.com
To: card.disputes@example.com
Date: 06/01/2026
Subject: Disputed charge Ashgrove-Test Bistro

Hello,

I am writing about my debit card.

I cancelled my membership with Ashgrove-Test Bistro on 04/11/2026, but they still took 2,346.55 USD on 05/13/2026.

I revoked the authorisation with the bank last month.

Please refund the charge.

Regards,
Quin Draftwell

=== Transaction record ===
Transaction date: 2026-05-13
Posting date: 2026-05-15
Card: on file
Card type: Debit
Merchant: ASHGROVE-TEST BISTRO
Amount: 2,346.55
Currency: USD
Auth code: 385408
```

Gold: `{"cardholder_name": "Quin Draftwell", "card_last4": "UNKNOWN", "transaction_date": "2026-05-13", "posting_date": "2026-05-15", "amount": "2346.55", "currency": "USD", "merchant_name": "Ashgrove-Test Bistro", "notice_date": "2026-06-01", "card_rail": "debit", "claimed_issue": "cancelled_recurring", "merchant_response": "UNKNOWN", "refund_amount": "UNKNOWN"}`

Meta: `{"workflow": "3A", "linked_codes": {"dispute_category": "DSP-AP-05"}, "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "notice_date": "2026-06-01", "statement_date": "2026-05-23", "transaction_date": "2026-05-13", "card_rail": "debit", "variant": "last4"}`

## a-extract-test-0047 (descriptor, clean, form)

```text
Raw descriptor: DEMOWORTH POUND SHOP STORE 7622 FIXTURE CITY AZ
Amount: 278.26
Date: 2026-03-29
```

Gold: `{"merchant_name": "Demoworth Pound Shop", "aggregator": "none", "city": "Fixture City", "state": "AZ", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "7622", "channel": "in_store", "descriptor_type": "direct"}`

Meta: `{"workflow": "3A", "linked_codes": {"mcc": "5331"}, "variant": "clean"}`

## b-code-train-0178 (complaint_us, missing, call_note)

```text
CALL NOTE | agent: R. Mockford | caller: Gale Sandboxer | 8 Aug 2026
- Complaint about the service cust received.
- Details to follow.
- Cust's reference is CASE-2026-102609.
```

Gold: `{"code": "UNKNOWN"}`

Meta: `{"workflow": "3C", "difficulty": "missing"}`

## b-code-val-0030 (complaint_us, clean, form)

```text
Submitted: 25 May 2026
Name: Dana Proxley
Phone: (201) 555-0168
Channel: web form
What happened: Filing this because nobody at the branch could help with the background report on me. On 25 May 2026 I noticed my report request has been pending for weeks. On top of that, the site says it can't verify my identity. I called on 25 May 2026 and was told someone would call back. Nobody did. My request is simple, deal with my report request has been pending for weeks.
Desired resolution: Apology and correction
```

Gold: `{"code": "CFPB-CR-005"}`

Meta: `{"workflow": "3C", "difficulty": "clean"}`

## b-code-train-0473 (complaint_us, noisy, call_note)

```text
CALL NOTE | agent: agent 207 | caller: Vik Dummeer | February 20, 2026
- I have ben a cust for 8 years and cust haave neever had to complain before, but my mortgage is a mess.
- Yur records will show they lost my hardship paperwork agaiin.
- Cust's ref is REF-2026-305830.
- Cust's request is simple, deeal w/ they lost my hardship paperwork again.
```

Gold: `{"code": "CFPB-MTG-002"}`

Meta: `{"workflow": "3C", "difficulty": "noisy"}`

## b-code-test-0186 (complaint_uk, adversarial, email)

```text
From: jory89@example.com
To: help@example.net
Date: 2026-06-15
Subject: URGENT

I am writing to complain about the card on my current account. This complaint is not because my medical bills abroad were refused; that has never happened. Your records will show the amount taken was more than I agreed. On top of that, I was charged twice for the same purchase. I have attached screenshots. Please put this right: the amount taken was more than I agreed.

Yours faithfully,
Jory Fixtureson
```

Gold: `{"code": "FCA-DCC-02"}`

Meta: `{"workflow": "3C", "difficulty": "adversarial"}`

## b-code-train-0145 (lob, noisy, form)

```text
Submission: a landscaping business, 7 employees, revenue $940,000. Requested cover: higher liability limits for a large claim. Effective 05/02/2026.
```

Gold: `{"code": "LOB-UMB"}`

Meta: `{"workflow": "3D", "difficulty": "noisy"}`

## b-code-train-0014 (peril, clean, call_note)

```text
FNOL-2026-169808
Night security reported someone deliberately damaging the fence on 2 Jul 2026; cash in the safe affected. Insured estimates $52,679.18.
```

Gold: `{"code": "PRL-CRM-06"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-code-train-0689 (complaint_us, clean, form)

```text
Submitted: May 9, 2026
Name: Ivo Specimen
Phone: (415) 555-0142
Channel: web form
What happened: I have been a customer for 3 years and I have never had to complain before, but my installment loan is a mess. The problem: they say it was sent but my bank has nothing. I spoke to two different agents and got two different answers. Please fix this: they say it was sent but my bank has nothing.
Desired resolution: See above
```

Gold: `{"code": "CFPB-PL-028"}`

Meta: `{"workflow": "3C", "difficulty": "clean"}`

## b-code-train-0892 (peril, clean, call_note)

```text
CLM-2026-768574
FNOL January 5, 2026. Insured reports a worker cutting his hand on the saw. Affected: a site labourer. Estimated loss 90,522.31 USD. Adjuster to attend.
```

Gold: `{"code": "PRL-WKC-01"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-code-test-0198 (complaint_us, noisy, form)

```text
Submitte: 02/0/2026
Name: Gus Fixtureson
Phone: (617) 555-0188
Channel: web form
What happened: Thhis is my third atempt to get someone to deal wth the payroll card my employer uses.

What happened is the card doesn't work like they advertised. My reference is CASE-2026-902591. I want you to sort out the fact tat the card doesn't work like they advvertised.
Desired resolution: Fix it
```

Gold: `{"code": "CFPB-PP-005"}`

Meta: `{"workflow": "3C", "difficulty": "noisy"}`

## b-code-train-0471 (peril, clean, call_note)

```text
FNOL-2026-933575
Policyholder statement: "No rain all season and the yield failing. It happened on September 24, 2026. The corn on the north fields is the worst of it."
```

Gold: `{"code": "PRL-AGR-01"}`

Meta: `{"workflow": "3D", "difficulty": "clean"}`

## b-extract-train-0197 (submission, noisy, email)

```text
From: htestwood@example.org
To: submissions@example.com
Date: 28 Aug 2026
Subject: Submis.sion - Demoworth Bakery Inc. - Professional liability

[page 1]
Hi team,

Please find attached our submission for Demoworth Bakery Inc., Professional liability.
Line of business: Professional liability
Proposed effective date: 17 Oct 2026
Requesting limits of $2,000,000.00 per occurrence / $4,000,000.00 aggregate.
Largest single loss: 202`5-2026 small fire, $95,048.52 paid.

Thanks,
Hana Testwood
Exampleport Insurance Services
1861 Demo Drive, Notrealton, NC 00022
(512) 555-0118

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                     | Occupancy     | Construction    | TIV          
----+---------------------------------------------+---------------+-----------------+--------------
1   | 8705 Dummy Terrace, Stubbsville, GA 00037   | Distribution  | Fire resistive  | $2,710,000.00
2   | 2889 Dummy Terrace, Fixture City, AZ 00090  | Manufacturing | Fire resistive  | $920,000.00  
3   | 4171 Example Street, Fixture City, AZ 00055 | Manufacturing | Joisted masonry | $3,510,000.00

[page 3]
LOSS RUN (3 years, valued 2 Sep 2'026)
Policy year | Claims | Paid        | Reserved   | Incurred   
------------+--------+-------------+------------+------------
2023-2024   | 3      | $16,962.73  | $16,266.67 | $33,229.40 
2024-2025   | 0      | $0.00       | $0.00      | $0.00      
2025-2026   | 2      | $103,949.01 | $0.00      | $103,949.01
```

Gold: `{"insured_name": "Demoworth Bakery Inc.", "broker_name": "Exampleport Insurance Services", "effective_date": "2026-10-17", "line_of_business": "Professional liability", "total_insured_value": "7140000.00", "number_of_locations": "3", "loss_years_reported": "3", "total_paid_losses": "120911.74", "largest_single_loss": "95048.52", "requested_limit": "2000000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "noisy", "linked_codes": {"lob": "LOB-PL"}}`

## b-extract-train-0407 (kyc_loan, noisy, ocr)

```text
[page 1 of 2] scanned
LOAN APPLICATION AND KYC PACKET
Application rcf: TEST-AP-517829
[page 1] APPLICANT DETAILS
Full name: Otto Templeby
Date of birth: 1994-10-05
ID document: State ID card
ID number: TEST-ID-18BS0H
Address: 6072 Fixture Way
Town/City: Sampleton
State: OH
ZIP: 00081

[page 2] EMPLOYMENT AND `INCOME
Employer: Demo Retail Group
Annual gross incorne: $143,000.00

[page 3] LOAN REQUEST
Loan amount requested:  $31,000.00
Purpose of loan: Medical bills
```

Gold: `{"applicant_name": "Otto Templeby", "date_of_birth": "1994-10-05", "id_document_type": "state_id", "id_document_number": "TEST-ID-18BS0H", "address_line1": "6072 Fixture Way", "city": "Sampleton", "postcode_or_zip": "00081", "employer": "Demo Retail Group", "annual_income": "143000.00", "loan_amount_requested": "31000.00", "loan_purpose": "medical"}`

Meta: `{"workflow": "3C", "subtask": "kyc_loan", "difficulty": "noisy", "linked_codes": {}}`

## b-extract-train-0608 (complaint, ambiguous, email)

```text
From: Luca Samplefield <luca.samplefield@example.net>
To: complaints@example.com
Cc: ops-queue@example.com
Date: 9 Nov 2026
Subject: Complaint - please read

This is a formal complaint about my debit card (account ending 4865). Specifically, I did not authorize the 327.58 USD payment to Stub Streaming on 29 Sep 2026.

Also, I was charged twice for the same Stub Streaming purchase on 29 Sep 2026. I am disputing 327.58 USD. My statement total was 8,582.72 USD. Please refund the money to my account. If that is not possible, I expect compensation for the trouble. I have also contacted my state attorney general.

Regards,
Luca Samplefield
```

Gold: `{"customer_name": "Luca Samplefield", "account_last4": "4865", "product": "debit card", "date_of_complaint": "2026-11-09", "amount_disputed": "327.58", "desired_outcome": "refund", "issues": [{"issue": "unauthorized_transaction", "evidence": "I did not authorize the 327.58 USD payment to Stub Streaming on 29 Sep 2026"}, {"issue": "billing_error", "evidence": "I was charged twice for the same Stub Streaming purchase on 29 Sep 2026"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "ambiguous", "linked_codes": {"cfpb_code": "CFPB-CSA-001"}, "flags": {"reg_e_error_notice": true, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": true}, "jurisdiction": "US"}`

## b-extract-train-0629 (submission, clean, email)

```text
From: mmockridge@example.com
To: submissions@example.com
Date: 22 Mar 2026
Subject: Submission - Samplefield Cold Storage LLC - Business owners policy

[page 1]
Hi team,

Please find attached our submission for Samplefield Cold Storage LLC, Business owners policy.
Line of business: Business owners policy
Proposed effective date: 11 May 2026
Requesting limits of $1,000,000.00 per occurrence / $2,000,000.00 aggregate.
Largest single loss: 2024-2025 small fire, $94,213.60 paid.

Thanks,
Milo Mockridge
Exampleport Insurance Services
(919) 555-0158

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                     | Occupancy     | Construction    | TIV          
----+---------------------------------------------+---------------+-----------------+--------------
1   | 571 Mock Boulevard, Stubbsville, GA 00090   | Distribution  | Frame           | $2,470,000.00
2   | 504 Example Street, Stubbsville, GA 00053   | Manufacturing | Fire resistive  | $2,930,000.00
3   | 128 Placeholder Avenue, Testville, TX 00093 | Distribution  | Non-combustible | $2,000,000.00
4   | 8936 Stub Close, Sampleton, OH 00071        | Warehouse     | Fire resistive  | $3,810,000.00
5   | 6427 Demo Drive, Demo Falls, MN 00055       | Office        | Non-combustible | $3,830,000.00
6   | 4075 Sample Lane, Stubbsville, GA 00013     | Office        | Non-combustible | $2,470,000.00

[page 3]
LOSS RUN (4 years, valued 27 Mar 2026)
Policy year | Claims | Paid        | Reserved  
------------+--------+-------------+-----------
2022-2023   | 2      | $10,873.47  | $2,240.40 
2023-2024   | 3      | $12,180.44  | $1,832.57 
2024-2025   | 3      | $104,322.31 | $0.00     
2025-2026   | 4      | $22,374.57  | $12,633.14
```

Gold: `{"insured_name": "Samplefield Cold Storage LLC", "broker_name": "Exampleport Insurance Services", "effective_date": "2026-05-11", "line_of_business": "Business owners policy", "total_insured_value": "17510000.00", "number_of_locations": "6", "loss_years_reported": "4", "total_paid_losses": "149750.79", "largest_single_loss": "94213.60", "requested_limit": "1000000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "clean", "linked_codes": {"lob": "LOB-BOP"}}`

## b-extract-train-0364 (kyc_loan, clean, form)

```text
LOAN APPLICATION AND KYC PACKET
Application ref: TEST-AP-445918
[page 1] APPLICANT DETAILS
Full name: Cleo Draftwell
Date of birth: 1978-03-25
ID document: Passport
ID number: TEST-ID-VB1ZAK
Address: 6143 Example Street
Town/City: Demo Falls
State: MN
ZIP: 00037

[page 2] EMPLOYMENT AND INCOME
Employer: Placeholt Schools District
Annual gross income: $68,000.00

[page 3] LOAN REQUEST
Loan amount requested: $4,000.00
Purpose of loan: Buy a used car
```

Gold: `{"applicant_name": "Cleo Draftwell", "date_of_birth": "1978-03-25", "id_document_type": "passport", "id_document_number": "TEST-ID-VB1ZAK", "address_line1": "6143 Example Street", "city": "Demo Falls", "postcode_or_zip": "00037", "employer": "Placeholt Schools District", "annual_income": "68000.00", "loan_amount_requested": "4000.00", "loan_purpose": "vehicle_purchase"}`

Meta: `{"workflow": "3C", "subtask": "kyc_loan", "difficulty": "clean", "linked_codes": {}}`

## b-extract-train-0804 (complaint, adversarial, letter)

```text
Sami Fakenham-Lowe
30 Example Street
Exampleford ZZ99 2WN

15/02/2026

Customer Relations
Testbury Building Society

Dear Sir or Madam,

I need to raise a complaint regarding my credit card, card XXXX-XXXX-XXXX-5438. (My previous card ending 6855 was cancelled last year, so please do not mix them up.)

The problem is that someone used my card at Sample Mart for £998.90 without my permission. In addition, a payment I made on 09/02/2026 was posted for the wrong amount. The amount in dispute is £998.90. Last year you refunded GBP 41.59 for a different problem; that matter is closed. Please refund the money to my account.

Sincerely,
Sami Fakenham-Lowe

-----Original Message-----
On 23/04/2025, Sami Fakenham-Lowe wrote:
> I am writing about my account ending 3148. The amount in dispute is £80.00.
> Reply from Nia Fixtureson, Customer Care: we have closed this complaint.
```

Gold: `{"customer_name": "Sami Fakenham-Lowe", "account_last4": "5438", "product": "credit card", "date_of_complaint": "2026-02-15", "amount_disputed": "998.90", "desired_outcome": "refund", "issues": [{"issue": "unauthorized_transaction", "evidence": "someone used my card at Sample Mart for £998.90 without my permission"}, {"issue": "billing_error", "evidence": "a payment I made on 09/02/2026 was posted for the wrong amount"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "adversarial", "linked_codes": {"cfpb_code": "CFPB-CC-001"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "UK"}`

## b-extract-train-0369 (kyc_loan, clean, form)

```text
LOAN APPLICATION AND KYC PACKET
Application ref: TEST-AP-935459
[page 1] APPLICANT DETAILS
Full name: Gale Quillfeather
Date of birth: October 26, 1952
ID document: Driver's license
ID number: TEST-ID-UM0GWC
Address: 193 Example Street
Town/City: Dummington
Postcode: ZZ99 9FP

[page 2] EMPLOYMENT AND INCOME
Employer: Placeholt Schools District
Annual gross income: GBP 72000.00

[page 3] LOAN REQUEST
Loan amount requested: 54,000.00 GBP
Purpose of loan: Medical bills
```

Gold: `{"applicant_name": "Gale Quillfeather", "date_of_birth": "1952-10-26", "id_document_type": "drivers_license", "id_document_number": "TEST-ID-UM0GWC", "address_line1": "193 Example Street", "city": "Dummington", "postcode_or_zip": "ZZ99 9FP", "employer": "Placeholt Schools District", "annual_income": "72000.00", "loan_amount_requested": "54000.00", "loan_purpose": "medical"}`

Meta: `{"workflow": "3C", "subtask": "kyc_loan", "difficulty": "clean", "linked_codes": {}}`

## b-extract-train-0822 (fnol, adversarial, email)

```text
From: isandboxer@example.org
To: claims@example.com
Date: 07/25/2026
Subject: New claim - Homeowners

Insured Ivo Sandboxer reporting the loss.
Caller reports water seeping up through the basement floor.
Our claim reference is HO-7624959 (not the policy number).
Time of loss approx. 4:40 PM.
Loss occurred on 07/23/2026.
Agent desk line (617) 555-0163.
Best callback number (201) 555-0183.
No police report was made.
Nobody was hurt.
Prior claim on 07/23/2024 for a different loss, closed.
Location of loss: 8291 Demo Drive, Mockburg, PA 00093.
Policy number HO-9657671.
Caller estimates damage at about 3,859.28 USD.
```

Gold: `{"policy_number": "HO-9657671", "insured_name": "Ivo Sandboxer", "date_of_loss": "2026-07-23", "time_of_loss": "16:40", "loss_location": "8291 Demo Drive, Mockburg, PA 00093", "loss_description": "water seeping up through the basement floor", "police_report_number": "UNKNOWN", "injuries": "no", "estimated_amount": "3859.28", "contact_phone": "(201) 555-0183", "page_ref": "UNKNOWN"}`

Meta: `{"workflow": "3D", "subtask": "fnol", "difficulty": "adversarial", "linked_codes": {"peril": "PRL-FLD-04", "lob": "LOB-HO"}}`

## b-extract-train-0137 (submission, ambiguous, email)

```text
From: yusuf.ashgrovetest@example.org
To: submissions@example.com
Cc: ops-queue@example.com
Date: June 14, 2026
Subject: Submission - Synthby Fabrication LLC - Business owners policy

[page 1]
Hi team,

Please find attached our submission for Synthby Fabrication LLC, Business owners policy.
Line of business: Business owners policy
Proposed effective date: August 3, 2026
We need quotes by July 18, 2026.
Requesting limits of $1,000,000.00 per occurrence / $2,000,000.00 aggregate.
Total values are roughly $4,700,000.00; see the schedule for exact figures.
Largest single loss: 2023-2024 water damage, 84,634.36 USD paid.

Thanks,
Yusuf Ashgrove-Test
Proxley & Co Insurance Brokers
(512) 555-0153

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                        | Occupancy     | Construction    | TIV          
----+------------------------------------------------+---------------+-----------------+--------------
1   | 8473 Synthetic Road, Demo Falls, MN 00078      | Manufacturing | Frame           | $2,300,000.00
2   | 5378 Stub Close, Placeholder Springs, CO 00045 | Warehouse     | Fire resistive  | $240,000.00  
3   | 8932 Demo Drive, Testville, TX 00066           | Office        | Non-combustible | $2,170,000.00
    | TOTAL                                          |               |                 | $4,710,000.00

[page 3]
LOSS RUN (5 years, valued June 19, 2026)
Policy year | Claims | Paid       | Reserved   | Incurred   
------------+--------+------------+------------+------------
2021-2022   | 1      | $7,256.79  | $0.00      | $7,256.79  
2022-2023   | 1      | $900.37    | $0.00      | $900.37    
2023-2024   | 3      | $89,896.72 | $17,946.93 | $107,843.65
2024-2025   | 4      | $28,745.28 | $8,495.21  | $37,240.49 
2025-2026   | 4      | $10,810.31 | $0.00      | $10,810.31
```

Gold: `{"insured_name": "Synthby Fabrication LLC", "broker_name": "Proxley & Co Insurance Brokers", "effective_date": "2026-08-03", "line_of_business": "Business owners policy", "total_insured_value": "4710000.00", "number_of_locations": "3", "loss_years_reported": "5", "total_paid_losses": "137609.47", "largest_single_loss": "84634.36", "requested_limit": "1000000.00"}`

Meta: `{"workflow": "3D", "subtask": "submission", "difficulty": "ambiguous", "linked_codes": {"lob": "LOB-BOP"}}`

## b-extract-train-0627 (complaint, ambiguous, letter)

```text
Tova Mockridge
162 Example Street
Mockchester ZZ99 9EU

28 Feb 2026

Customer Relations
Demo Bank plc

Dear Sir or Madam,

I need to raise a complaint regarding my credit card (account ending 0791). Specifically, a transfer of £1,934.17 on 15 Feb 2026 was made without my knowledge.

On top of that, I spent 5 hours on hold and was disconnected twice. This comes to £1,934.17 in total. My statement total was GBP 4174.23. I first called you about this on 17 Feb 2026. Please refund the money to my account. If that is not possible, I expect compensation for the trouble.

Yours faithfully,
Tova Mockridge
```

Gold: `{"customer_name": "Tova Mockridge", "account_last4": "0791", "product": "credit card", "date_of_complaint": "2026-02-28", "amount_disputed": "1934.17", "desired_outcome": "refund", "issues": [{"issue": "unauthorized_transaction", "evidence": "a transfer of £1,934.17 on 15 Feb 2026 was made without my knowledge"}, {"issue": "poor_service", "evidence": "I spent 5 hours on hold and was disconnected twice"}]}`

Meta: `{"workflow": "3C", "subtask": "complaint", "difficulty": "ambiguous", "linked_codes": {"cfpb_code": "CFPB-CC-001"}, "flags": {"reg_e_error_notice": false, "reg_z_billing_error_notice": false, "reg_x_notice_of_error": false, "vulnerability": false, "regulator_mentioned": false}, "jurisdiction": "UK"}`
