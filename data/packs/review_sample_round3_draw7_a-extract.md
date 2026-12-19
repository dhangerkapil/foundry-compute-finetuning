# Review sample, round 3 (generator 1.6.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 7. Verdicts are in data/REVIEW.md.

## a-extract-r3train-2124 (dispute, layout contacts_first/post_trans_ref, noise forwarded, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Call note, 16 Oct 2026, Contact center ===
CALL NOTE | agent: Marcus T. | caller: Arlo Ashgrove-Test | 2026-10-16
- Caller verified via security questions as Arlo Ashgrove-Test.
- Account opened 02/12/2021.
- Caller states: the goods from Brightloom Home Goods for 39.76 USD and Fernhill Garden Center for 337.21 USD on 09/01/2026 are fake copies, not the genuine branded items I paid for.
- I compared it with a genuine one in a store.
- The stitching and labels are obviously fake.
- I was charged the wrong amount at Cedar & Pine Outfitters for 115.53 USD. The bill I agreed was $95.53, but more was posted.
- I can send the receipt, which shows the correct total.
- I returned my purchase (Northfield Electronics) under the return policy, and I have not been credited.
- I placed the order by phone.
- The return was well within their 30-day window.
- I can send the courier's drop-off receipt for the return.
- I emailed Northfield Electronics first, but they never replied.
- Case reference CS-2026432-245 given to the customer.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 21 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 3: Statement extract, 2026-09-22, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Arlo Ashgrove-Test
Card number: XXXX-XXXX-XXXX-4486
Statement date: 2026-09-22
Statement period: 2026-08-24 to 2026-09-22
All amounts in USD.

Posted     | Trans      | Reference  | Description                 | Amount (USD)
-----------+------------+------------+-----------------------------+-------------
2026-08-26 | 2026-08-25 | 3319157610 | PAYPAL *BRIGHTLOOM HOME     | 39.76       
           |            |            | GOODS brightloom.example AZ |             
2026-08-26 | 2026-08-26 | 7369629559 | PAYPAL *PINECREST FITNESS   | 29.99       
           |            |            | CLUB pinecrest.example AZ   |             
2026-08-27 | 2026-08-25 | 3247283178 | CORNER BASKET GROCERY       | 213.87      
           |            |            | FIXTURE CIT AZ              |             
2026-08-27 | 2026-08-27 | 4711947256 | PRAIRIE GAS AND GO FIXTURE  | 73.73       
           |            |            | CIT AZ                      |             
2026-08-29 | 2026-08-29 | 8316689607 | CORNER BASKET GROCERY       | 156.83      
           |            |            | FIXTURE CIT AZ              |             
2026-08-30 | 2026-08-28 | 2141847727 | LANTERN STREET DINER        | 136.57      
           |            |            | FIXTURE CITY AZ             |             
2026-08-30 | 2026-08-30 | 9660292565 | PAYMENT - THANK YOU         | 1,217.35 CR 
2026-08-31 | 2026-08-30 | 6815858429 | SALTGRASS KITCHEN FIXTURE   | 108.77      
           |            |            | CITY AZ                     |             
2026-09-01 | 2026-08-30 | 5891798786 | FIELDSTONE MARKET #5533 AZ  | 81.16       
2026-09-03 | 2026-09-01 | 9412302399 | PAYPAL *FERNHILL GARDEN     | 337.21      
           |            |            | CENTER 555-0113 AZ          |             
2026-09-03 | 2026-09-02 | 4019029527 | TST* ORCHARD TABLE CAFE     | 216.82      
           |            |            | FIXTURE CIT AZ              |             
2026-09-03 | 2026-09-03 | 3420584888 | SQ *TIDEWATER APPAREL       | 162.64      
           |            |            | FIXTURE CITY AZ             |             
2026-09-04 | 2026-09-02 | 1463332464 | FIELDSTONE MARKET #5533 AZ  | 53.27       
2026-09-06 | 2026-09-04 | 1580611267 | ROADMARK FUEL FIXTURE CITY  | 101.91      
           |            |            | AZ                          |             
2026-09-07 | 2026-09-05 | 3930982365 | MARLOW SHOE CO FIXTURE CITY | 218.02      
           |            |            | AZ                          |             
2026-09-07 | 2026-09-06 | 2985740043 | CORNER BASKET GROCERY       | 163.51      
           |            |            | FIXTURE CIT AZ              |             
2026-09-08 | 2026-09-04 | 4989597986 | CEDAR AND PINE OU 555-0126  | 115.53      
           |            |            | AZ                          |             
2026-09-08 | 2026-09-06 | 2334104776 | CORNER BASKET GROCERY       | 98.17       
           |            |            | FIXTURE CIT AZ              |             
2026-09-08 | 2026-09-06 | 6570016047 | PRAIRIE GAS AND GO FIXTURE  | 22.66       
           |            |            | CIT AZ                      |             
2026-09-09 | 2026-09-08 | 5443985639 | HEARTH AND HARVEST FOODS    | 174.31      
           |            |            | FIXTURE CITY AZ             |             
2026-09-09 | 2026-09-09 | 5897503732 | HARBORVIEW BIST FIXTURE CIT | 176.02      
           |            |            | AZ                          |             
2026-09-10 | 2026-09-10 | 7794982154 | SALTGRASS KITCHEN FIXTURE   | 210.89      
           |            |            | CITY AZ                     |             
2026-09-10 | 2026-09-10 | 9526606236 | NORTHFIELD ELECTRONICS      | 1,663.64    
           |            |            | WWW.NORTHFIELD.EXAMPLE      |             
2026-09-11 | 2026-09-09 | 6749921106 | HEARTH AND HARVEST FOODS    | 204.19      
           |            |            | FIXTURE CITY AZ             |             
2026-09-12 | 2026-09-11 | 7697618257 | SQ *TIDEWATER APPAREL       | 50.87       
           |            |            | FIXTURE CITY AZ             |             
2026-09-12 | 2026-09-12 | 2592140066 | SALTGRASS KITCHEN FIXTURE   | 238.64      
           |            |            | CITY AZ                     |             
2026-09-13 | 2026-09-12 | 4070024211 | QUILLMARK OFFICE S #7837 AZ | 155.72      
2026-09-14 | 2026-09-12 | 9178206882 | QUILLMARK OFFICE S #7837 AZ | 197.50      
2026-09-16 | 2026-09-14 | 7442613977 | FIELDSTONE MARKET #5533 AZ  | 154.22      
2026-09-16 | 2026-09-16 | 9771211617 | HARBORVIEW BIST FIXTURE CIT | 185.53      
           |            |            | AZ                          |             
2026-09-17 | 2026-09-15 | 8268329002 | CORNER BASKET GROCERY       | 167.88      
           |            |            | FIXTURE CIT AZ              |             
2026-09-17 | 2026-09-15 | 6542761663 | HEARTH AND HARVEST FOODS    | 56.81       
           |            |            | FIXTURE CITY AZ             |             
2026-09-17 | 2026-09-15 | 3602066686 | QUILLMARK OFFICE S #7837 AZ | 396.72      
2026-09-18 | 2026-09-18 | 5109980491 | NORTHWAVE WIREL 555-0124 AZ | 40.00       
2026-09-19 | 2026-09-18 | 1313694859 | CORNER BASKET GROCERY       | 163.25      
           |            |            | FIXTURE CIT AZ              |             
2026-09-19 | 2026-09-19 | 6828256610 | ROADMARK FUEL FIXTURE CITY  | 71.47       
           |            |            | AZ                          |             
2026-09-20 | 2026-09-20 | 9616851237 | MARLOW SHOE CO FIXTURE CITY | 411.37      
           |            |            | AZ                          |

=== Document 3 of 3: Merchant reply, 2026-10-22, Cardholder email (forwarding Cedar & Pine Outfitters) ===
From: Arlo Ashgrove-Test <aashgrovetest@example.com>
To: disputes@bank.example
Date: 2026-10-22
Subject: Fwd: dispute

Please see their reply below for my case.

---------- Forwarded message ----------
> From: care@cedar.example
> To: aashgrovetest@example.com
> Date: October 21, 2026
> Subject: Your request
>
> Dear Arlo Ashgrove-Test,
>
> Thank you for contacting Cedar & Pine Outfitters customer care about your payment of $115.53 on 2026-09-04.
> You are right that the amount charged was higher than the bill you agreed.
> We have agreed to refund USD 20.00 to your card. The refund was processed today.
> Any questions, just reply to this email with your order reference.
>
> Order reference: ORD-675795
>
> Kind regards,
> Cedar & Pine Outfitters Customer Care
```

Gold: `{"cardholder_name": {"value": "Arlo Ashgrove-Test", "source_document": 2}, "card_last4": {"value": "4486", "source_document": 2}, "card_rail": {"value": "credit", "source_document": 2}, "statement_date": {"value": "2026-09-22", "source_document": 2}, "account_opening_date": {"value": "2021-02-12", "source_document": 1}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 1}, "notice_date": {"value": "2026-10-16", "source_document": 1}, "case_reference": {"value": "CS-2026432-245", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-08-25", "source_document": 2}, "posting_date": {"value": "2026-08-26", "source_document": 2}, "amount": {"value": "39.76", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *BRIGHTLOOM HOME GOODS brightloom.example AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-09-01", "source_document": 2}, "posting_date": {"value": "2026-09-03", "source_document": 2}, "amount": {"value": "337.21", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *FERNHILL GARDEN CENTER 555-0113 AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-09-04", "source_document": 2}, "posting_date": {"value": "2026-09-08", "source_document": 2}, "amount": {"value": "115.53", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "CEDAR AND PINE OU 555-0126 AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "wrong_amount", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 3}, "refund_amount": {"value": "20.00", "source_document": 3}}, {"transaction_date": {"value": "2026-09-10", "source_document": 2}, "posting_date": {"value": "2026-09-10", "source_document": 2}, "amount": {"value": "1663.64", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "NORTHFIELD ELECTRONICS WWW.NORTHFIELD.EXAMPLE", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "refund_not_credited", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-04", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-21", "notice_timely": "yes", "acknowledge_by": "2026-11-15", "resolve_by": "2027-01-14"}, {"code": "DSP-GS-04", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-21", "notice_timely": "yes", "acknowledge_by": "2026-11-15", "resolve_by": "2027-01-14"}, {"code": "DSP-AC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(2)", "statement_deadline": "2026-11-21", "notice_timely": "yes", "acknowledge_by": "2026-11-15", "resolve_by": "2027-01-14"}, {"code": "DSP-RC-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-21", "notice_timely": "yes", "acknowledge_by": "2026-11-15", "resolve_by": "2027-01-14"}]}`

## a-extract-r3train-1897 (dispute, layout statement_first/trans_post, noise forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Statement extract, 07/02/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Vik Templeby
Card number: XXXX-XXXX-XXXX-4692
Statement date: 07/02/2026
Statement period: 06/01/2026 to 07/02/2026
All amounts in USD.

Trans date | Post date  | Description                           | Amount (USD)
-----------+------------+---------------------------------------+-------------
06/02/2026 | 06/04/2026 | CORNER BASKET DEMO FALLS MN           | 218.56      
06/04/2026 | 06/04/2026 | JUNIPER NOODLE DEMO FALLS MN          | 143.88      
06/04/2026 | 06/04/2026 | PRAIRIE GAS AND GO DEMO FALLS MN      | 69.22       
06/03/2026 | 06/05/2026 | HEARTH AND HARVEST FOODS #978 MN      | 97.80       
06/04/2026 | 06/05/2026 | ROADMARK FUEL DEMO FALLS MN           | 38.15       
06/05/2026 | 06/05/2026 | CORNER BASKET DEMO FALLS MN           | 210.32      
06/06/2026 | 06/08/2026 | ROADMARK FUEL DEMO FALLS MN           | 31.32       
06/07/2026 | 06/09/2026 | QUILLMARK OFFICE SUPPLY DEMO FALLS MN | 217.84      
06/10/2026 | 06/10/2026 | CEDAR AND PINE OUT DEMO FALLS MN      | 89.22       
06/09/2026 | 06/11/2026 | CORNER BASKET DEMO FALLS MN           | 60.88       
06/11/2026 | 06/11/2026 | NORTHWAVE WIRELESS 555-0103 MN        | 72.50       
06/11/2026 | 06/12/2026 | HEARTH AND HARVEST FOODS #978 MN      | 189.97      
06/12/2026 | 06/12/2026 | HEARTH AND HARVEST FOODS #978 MN      | 81.79       
06/13/2026 | 06/15/2026 | LANTERN STREET DINER DEMO FALLS MN    | 96.50       
06/16/2026 | 06/17/2026 | LANTERN STREET DINER DEMO FALLS MN    | 176.99      
06/16/2026 | 06/18/2026 | CORNER BASKET DEMO FALLS MN           | 34.58       
06/17/2026 | 06/18/2026 | SQ *TIDEWATER APPARE DEMO FALLS MN    | 241.99      
06/19/2026 | 06/19/2026 | SQ *ORCHARD TABLE CAFE DEMO FALLS MN  | 220.39      
06/18/2026 | 06/20/2026 | TST* SALTGRASS KITCHEN #7891 MN       | 151.75      
06/19/2026 | 06/20/2026 | JUNIPER NOODLE DEMO FALLS MN          | 177.27      
06/20/2026 | 06/21/2026 | HEARTH AND HARVEST FOODS #978 MN      | 146.41      
06/20/2026 | 06/21/2026 | HEARTH AND HARVEST FOODS #978 MN      | 150.46      
06/21/2026 | 06/22/2026 | CEDAR AND PINE OUT DEMO FALLS MN      | 263.05      
06/22/2026 | 06/22/2026 | PRAIRIE GAS AND GO DEMO FALLS MN      | 45.84       
06/22/2026 | 06/23/2026 | HEARTH AND HARVEST FOODS #978 MN      | 25.88       
06/23/2026 | 06/23/2026 | SQ *FERNHILL GARDEN CE DEMO FALLS MN  | 157.47      
06/24/2026 | 06/24/2026 | CORNER BASKET DEMO FALLS MN           | 127.33      
06/24/2026 | 06/25/2026 | MARLOW SHOE CO DEMO FALLS MN          | 115.52      
06/25/2026 | 06/27/2026 | PRAIRIE GAS AND GO DEMO FALLS MN      | 105.77      
06/27/2026 | 06/27/2026 | PRAIRIE GAS AND GO DEMO FALLS MN      | 66.90       
06/28/2026 | 06/28/2026 | CORNER BASKET DEMO FALLS MN           | 188.59      
06/26/2026 | 06/29/2026 | SP PIXELGROVE STORE 555-0111 MN       | 1,263.12

=== Document 2 of 5: Branch visit note, July 31, 2026, Branch ===
BRANCH VISIT NOTE, 2026-07-31, banker Tomas K.
Walk-in: Vik Templeby wants to dispute charges on their card.
Customer says: The camera from Pixelgrove Store for $1,263.12 arrived damaged: the lens would not extend. I sent it straight back.
Customer says: I ordered it online.
Customer says: The courier's box was crushed on one side.
Customer says: I already phoned you about this on July 23, 2026 but nothing has happened.
Customer says: This is on my debit card.
Case reference CS-2026358-462 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 3 of 5: Merchant reply, 8 Aug 2026, Cardholder email (forwarding Pixelgrove Store) ===
From: Vik Templeby <vik.templeby@example.org>
To: disputes@bank.example
Date: 8 Aug 2026
Subject: Fwd: dispute

This is what they sent me, see below.

---------- Forwarded message ----------
> From: care@pixelgrove.example
> To: vik.templeby@example.org
> Date: August 7, 2026
> Subject: Your request
>
> Dear Vik Templeby,
>
> Thank you for contacting Pixelgrove Store customer care about your payment of $1,263.12 on 2026-06-26.
> After review, we are unable to offer a refund for this purchase.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Any questions, just reply to this email with your order reference.
>
> Order reference: ORD-508796
>
> Kind regards,
> Pixelgrove Store Customer Care

=== Document 4 of 5: Merchant reply, 11 Aug 2026, Pixelgrove Store ===
From: care@pixelgrove.example
To: vik.templeby@example.org
Date: 11 Aug 2026
Subject: Your request

Dear Vik Templeby,

Thank you for contacting Pixelgrove Store customer care about your payment of 1,263.12 USD on 2026-06-26.
This email replaces our message of 08/07/2026.
We are sorry for the trouble this has caused.
We have agreed to refund USD 1263.12 to your card.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-508796

Kind regards,
Pixelgrove Store Customer Care

=== Document 5 of 5: Order confirmation, 2026-06-26, Cardholder upload ===
Pixelgrove Store
Date: 2026-06-26
Total: USD 1263.12
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Vik Templeby", "source_document": 1}, "card_last4": {"value": "4692", "source_document": 1}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-07-02", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-07-23", "source_document": 2}, "case_reference": {"value": "CS-2026358-462", "source_document": 2}, "transactions": [{"transaction_date": {"value": "2026-06-26", "source_document": 1}, "posting_date": {"value": "2026-06-29", "source_document": 1}, "amount": {"value": "1263.12", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SP PIXELGROVE STORE 555-0111 MN", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_as_described", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "1263.12", "source_document": 4}}], "consistency": [{"field": "transactions[0].merchant_response", "documents": [3, 4], "authoritative_document": 4, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-1810 (descriptor, layout form, noise auth_ref, fx_line)

```text
Raw descriptor: TESTWOOD SOFTWARE DISTRIBUTORS REF 69994825 SHIRABESHI JPN
Amount: 872.85
Foreign currency: FOREIGN AMT 120,393 JPY RATE 0.00725
Date: 2026-05-09
```

Gold: `{"merchant_name": "Testwood Software Distributors", "aggregator": "none", "city": "Shirabeshi", "state": "UNKNOWN", "country": "JP", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "direct"}`

## a-extract-r3train-0980 (settlement, layout kv, noise correction, forwarded, mixed_date_formats, out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 22.07.2026, Settlement system export ===
Our reference: STL73197238
Instruction status: SENT
Executing broker: Example Securities
Settlement type: DVP
ISIN: ZZ3ZF260ZSY7
Security: TEMPLEBY UTILITIES ORD SHS
Quantity: 182,807 UNITS
Settlement amount: 58,523,832.98
Currency: EUR
Trade date: 22 Jul 2026
Intended settlement date: 24 Jul 2026
Counterparty receiving agent: KOYSZZY5XXX
Place of settlement (PSET): CSDEZZD2
Front office trade ID: FO-7802734
Book: MULTI-ASSET-03
Instruction entered by: MB27
Matching: Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 22.07.2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-07-22 14:41:47 UTC
{1:F01GUULZZC7XXXX0000000000}{2:O548VUWRZZJ4XXXXN}{4:
:16R:GENL
:20C::SEME//S8811337180
:23G:INST
:98C::PREP//20260722144031
:16R:LINK
:20C::RELA//STL73197238
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DEPT
:16S:REAS
:16R:REAS
:24B::NMAT//DMON
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ3ZF260ZSY7
:36B::SETT//UNIT/182807,
:98A::SETT//20260724
:16S:SETTRAN
-}

=== Document 3 of 5: Desk chat, 2026-07-22, Settlements desk chat ===
[14:57] Elio Specimen: can someone pick up STL73197238? it's been open since yesterday
[15:00] Esme Pseudon: is the trader aware?
[15:04] Elio Specimen: yes, I let FO know
[15:05] Esme Pseudon: isn't it 183,607 shares? that's what I have on my blotter
[15:06] Esme Pseudon: no - go with what's in the settlement system
[15:13] Elio Specimen: custodian shows it unmatched at the CSD: Example Securities instructed at the other CSD and consideration is out of tolerance with Example Securities
[15:16] Esme Pseudon: asked Example Securities to compare against our instruction
[15:25] Elio Specimen: noted, will update the break log

=== Document 4 of 5: MT548-style status advice, 24 Jul 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-07-24 06:00:54 UTC
{1:F01GUULZZC7XXXX0000000000}{2:O548VUWRZZJ4XXXXN}{4:
:16R:GENL
:20C::SEME//S6040295063
:23G:INST
:16R:LINK
:20C::RELA//STL73197238
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ3ZF260ZSY7
TEMPLEBY UTILITIES ORD SHS
:36B::SETT//UNIT/182807,
:36B::PSTA//UNIT/107200,
:36B::RSTA//UNIT/75607,
:19A::SETT//EUR58523832,98
:19A::PSTA//EUR34319008,00
:19A::RSTA//EUR24204824,98
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260724
:98A::TRAD//20260722
:16R:SETPRTY
:95P::REAG//KOYSZZY5XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZD2
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 5 of 5: Custodian email, 2026-07-22, Custodian Bank Example client service ===
From: client.service@custodian.example
Subject: Status advice for your ref STL73197238

FYI, see below.

---------- Forwarded message ----------
From: settlements@custodian.example
Date: 2026-07-22

> <AppHdr><BizMsgIdr>S6538722382</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-22T20:03:21Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>STL73197238</AcctOwnrTxId><AcctSvcrTxId>S6538722382</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZ3ZF260ZSY7</ISIN></FinInstrmId>
>    <SttlmQty><Unit>182807</Unit></SttlmQty>
>    <SttlmDt>2026-07-24</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>
```

Gold: `{"instruction_reference": {"value": "STL73197238", "source_document": 1}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZ3ZF260ZSY7", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "182807", "source_document": 1}, "settlement_amount": {"value": "58523832.98", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-07-22", "source_document": 1}, "intended_settlement_date": {"value": "2026-07-24", "source_document": 1}, "counterparty_bic": {"value": "KOYSZZY5XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["DEPT", "DMON"], "timestamp": "2026-07-22T14:41:47", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-07-22T20:03:21", "source_document": 5}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-07-24T06:00:54", "source_document": 4}], "latest_status": {"value": "partially_settled", "source_document": 4}, "settled_quantity": {"value": "107200", "source_document": 4}, "remaining_quantity": {"value": "75607", "source_document": 4}, "settled_amount": {"value": "34319008.00", "source_document": 4}, "remaining_amount": {"value": "24204824.98", "source_document": 4}, "consistency": [{"field": "quantity", "documents": [1, 3], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-1308 (settlement, layout kv, noise correction, forwarded, mixed_date_formats)

```text
=== Document 1 of 7: Settlement instruction summary, 24 Mar 2026, Settlement system export ===
Our reference: INS74000107
Instruction status: LIVE - AWAITING SETTLEMENT
Executing broker: Sampleton Brokers
Settlement type: Receive free of payment (RFP)
ISIN: ZZKMLU48MHY3
Security: PLACEHOLT ENERGY 5.0% 2037
Quantity: 18269000 FAMT
Settlement amount: n/a (free of payment)
Trade date: 24 Mar 2026
Intended settlement date: 26 Mar 2026
Safekeeping account: 79308237
Counterparty delivering agent: KBLVZZA9XXX
Place of settlement (PSET): CSDGZZL1
Our custodian: Sub-custodian Example
Front office trade ID: OMS-6222679
Book: FI-CREDIT-IG-02
Instruction entered by: JW61
Matching: Required (CSD matching)

=== Document 2 of 7: sese.024-style status advice, 24/03/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC9235644720</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-24T20:56:46Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS74000107</AcctOwnrTxId><AcctSvcrTxId>GC9235644720</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZKMLU48MHY3</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>18269000</FaceAmt></SttlmQty>
   <SttlmDt>2026-03-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 7: sese.024-style status advice, 25 Mar 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC9498849593</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-25T01:21:05Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS74000107</AcctOwnrTxId><AcctSvcrTxId>GC9498849593</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn><Rsn><Cd><Cd>DSEC</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZKMLU48MHY3</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>18269000</FaceAmt></SttlmQty>
   <SttlmDt>2026-03-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 7: sese.024-style status advice, 25/03/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC2754567347</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-25T04:16:45Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS74000107</AcctOwnrTxId><AcctSvcrTxId>GC2754567347</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZKMLU48MHY3</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>18269000</FaceAmt></SttlmQty>
   <SttlmDt>2026-03-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 7: Custodian email, 2026-03-26, Sub-custodian Example client service ===
From: client.service@sub-custodian.example
Subject: Status advice for your ref INS74000107

Please see the customer's email below.

---------- Forwarded message ----------
From: settlements@sub-custodian.example
Date: 2026-03-26

> <AppHdr><BizMsgIdr>GC5706730547</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-26T06:44:25Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>INS74000107</AcctOwnrTxId><AcctSvcrTxId>GC5706730547</AcctSvcrTxId></TxId>
>   <SttlmSts><Pdg><Rsn><Cd><Cd>FUTU</Cd></Cd></Rsn></Pdg></SttlmSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZKMLU48MHY3</ISIN></FinInstrmId>
>    <SttlmQty><FaceAmt>18269000</FaceAmt></SttlmQty>
>    <SttlmDt>2026-03-26</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 6 of 7: Desk chat, 26 Mar 2026, Settlements desk chat ===
[07:32] Avery Fixtureson: can someone pick up INS74000107? it's been open since yesterday
[07:40] Rhea Fictor: I thought ISD was 27 Mar 2026, trader told me that this morning
[07:49] Avery Fixtureson: no - go with what's in the settlement system
[07:55] Rhea Fictor: custodian shows it pending at the CSD: it's just waiting for ISD
[07:59] Avery Fixtureson: chased the custodian for an update
[08:08] Rhea Fictor: ok thanks

=== Document 7 of 7: MT548-style status advice, 2026-03-26, Sub-custodian Example via SWIFT ===
RCVD 2026-03-26 12:03:49 INPUT QUEUE CUSTODY-IN
{1:F01HTOXZZP4XXXX0000000000}{2:O548MEWCZZT2XXXXN}{4:
:16R:GENL
:20C::SEME//GC1115628250
:23G:INST
:16R:LINK
:20C::RELA//INS74000107
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZKMLU48MHY3
PLACEHOLT ENERGY 5.0% 2037
:36B::SETT//FAMT/18269000,
:36B::PSTA//FAMT/7696000,
:36B::RSTA//FAMT/10573000,
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//FREE
:98A::SETT//20260326
:98A::TRAD//20260324
:16R:SETPRTY
:95P::DEAG//KBLVZZA9XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDGZZL1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//79308237
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "INS74000107", "source_document": 1}, "safekeeping_account": {"value": "79308237", "source_document": 1}, "isin": {"value": "ZZKMLU48MHY3", "source_document": 1}, "settlement_type": {"value": "RFP", "source_document": 1}, "quantity": {"value": "18269000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-03-24", "source_document": 1}, "intended_settlement_date": {"value": "2026-03-26", "source_document": 1}, "counterparty_bic": {"value": "KBLVZZA9XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDGZZL1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-03-24T20:56:46", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DEPT", "CMIS", "DSEC"], "timestamp": "2026-03-25T01:21:05", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-03-25T04:16:45", "source_document": 4}, {"status": "pending", "reason_codes": ["FUTU"], "timestamp": "2026-03-26T06:44:25", "source_document": 5}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-03-26T12:03:49", "source_document": 7}], "latest_status": {"value": "partially_settled", "source_document": 7}, "settled_quantity": {"value": "7696000", "source_document": 7}, "remaining_quantity": {"value": "10573000", "source_document": 7}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "intended_settlement_date", "documents": [1, 6], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-1852 (dispute, layout contacts_first/trans_post, noise correction, mixed_date_formats)

```text
=== Document 1 of 4: Call note, July 16, 2026, Contact center ===
CALL NOTE | agent: Grace L. | caller: Hana Specimen | July 16, 2026
- Caller verified via security questions as Hana Specimen.
- Caller states: I see in-store purchases at Brightloom Home Goods for $45.49 that I did not make.
- My card never left my possession, so I think it was copied at a card reader.
- A friend said card skimmers were found at fuel stations near me.
- I was charged twice by Lantern Street Diner (two charges: $160.36 and $37.04). I only made one purchase each time, so the second charge in each case is wrong.
- My wallet was stolen and the thief used my card in person at Voltmere Tech for $791.89.
- I did not make this purchase.
- My driving license was in the wallet too.
- I have not used the card since it was stolen.
- This is on my debit card.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 19 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 4: Letter, 2026-07-30, Cardholder ===
Hana Specimen
2804 Sample Lane
Sampleton OH 00022

30 Jul 2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I am writing again about the charges I reported. I am contacting you again about my dispute because nothing has changed. Correction to my earlier message: the Brightloom Home Goods charge is $44.49, not $45.49. This is on my debit card.

I am traveling for work next week but can be reached by email. Please let me know what else you need from me. Will the money be put back while you look into it?

Yours faithfully,
Hana Specimen

=== Document 3 of 4: Statement extract, 07/17/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Hana Specimen
Card number: XXXX-XXXX-XXXX-8395
Statement date: 07/17/2026
Statement period: 06/17/2026 to 07/17/2026
All amounts in USD.

Trans date | Post date  | Description                            | Amount (USD)
-----------+------------+----------------------------------------+-------------
06/19/2026 | 06/20/2026 | CEDAR AND PINE OUTFITTERS SAMPLETON OH | 273.35      
06/19/2026 | 06/20/2026 | FIELDSTONE MARKET SAMPLETON OH         | 48.64       
06/19/2026 | 06/20/2026 | HEARTH AND HAR SAMPLETON OH            | 40.37       
06/19/2026 | 06/21/2026 | FERNHILL GARDEN C SAMPLETON OH         | 231.13      
06/19/2026 | 06/21/2026 | HEARTH AND HAR SAMPLETON OH            | 199.48      
06/21/2026 | 06/21/2026 | HEARTH AND HAR SAMPLETON OH            | 86.00       
06/21/2026 | 06/21/2026 | TST* ORCHARD TABLE #3691 OH            | 119.91      
06/22/2026 | 06/22/2026 | SQ *BRIGHTLOOM HOME GOODS SAMPLETON OH | 44.49       
06/22/2026 | 06/24/2026 | BRIGHTCELL MOBI brightcell.example OH  | 65.00       
06/23/2026 | 06/24/2026 | HEARTH AND HAR SAMPLETON OH            | 107.56      
06/23/2026 | 06/25/2026 | CORNER BASKET GROCERY SAMPLETON OH     | 15.46       
06/25/2026 | 06/25/2026 | CORNER BASKET GROCERY SAMPLETON OH     | 172.28      
06/26/2026 | 06/26/2026 | CORNER BASKET GROCERY SAMPLETON OH     | 104.52      
06/26/2026 | 06/26/2026 | FIBERWAVE BROADBAND 555-0144 OH        | 39.99       
06/26/2026 | 06/27/2026 | FIELDSTONE MARKET SAMPLETON OH         | 78.65       
06/27/2026 | 06/27/2026 | CEDAR AND PINE OUTFITTERS SAMPLETON OH | 360.73      
06/28/2026 | 06/28/2026 | CORNER BASKET GROCERY SAMPLETON OH     | 133.64      
06/27/2026 | 06/29/2026 | FERNHILL GARDEN C SAMPLETON OH         | 134.92      
06/27/2026 | 06/29/2026 | PRAIRIE GAS AND GO SAMPLETON OH        | 64.97       
06/28/2026 | 06/29/2026 | CORNER BASKET GROCERY SAMPLETON OH     | 102.08      
06/28/2026 | 06/29/2026 | ROADMARK FUEL SAMPLETON OH             | 68.57       
06/29/2026 | 06/29/2026 | PRAIRIE GAS AND GO SAMPLETON OH        | 57.76       
06/29/2026 | 06/30/2026 | CORNER BASKET GROCERY SAMPLETON OH     | 31.17       
06/30/2026 | 06/30/2026 | CEDARLINE STREAMING 555-0157 OH        | 39.00       
06/30/2026 | 06/30/2026 | FERNHILL GARDEN C SAMPLETON OH         | 162.44      
06/30/2026 | 06/30/2026 | FIELDSTONE MARKET SAMPLETON OH         | 17.07       
06/30/2026 | 07/01/2026 | FIELDSTONE MARKET SAMPLETON OH         | 186.07      
07/01/2026 | 07/02/2026 | COPPERLEAF GRILL SAMPLETON OH          | 73.72       
07/01/2026 | 07/02/2026 | ROADMARK FUEL SAMPLETON OH             | 79.69       
07/03/2026 | 07/03/2026 | ROADMARK FUEL SAMPLETON OH             | 39.29       
07/03/2026 | 07/04/2026 | FIELDSTONE MARKET SAMPLETON OH         | 136.43      
07/04/2026 | 07/04/2026 | COPPERLEAF GRILL SAMPLETON OH          | 149.07      
07/03/2026 | 07/05/2026 | KEYSTONE AUTO IN 555-0113 OH           | 148.90      
07/04/2026 | 07/05/2026 | MARLOW SHOE CO SAMPLETON OH            | 129.17      
07/05/2026 | 07/05/2026 | FIELDSTONE MARKET SAMPLETON OH         | 194.66      
07/06/2026 | 07/06/2026 | QUILLMARK OFFI SAMPLETON OH            | 429.25      
07/05/2026 | 07/07/2026 | HEARTH AND HAR SAMPLETON OH            | 120.83      
07/07/2026 | 07/07/2026 | PRAIRIE GAS AND GO SAMPLETON OH        | 38.16       
07/07/2026 | 07/07/2026 | SQ *LANTERN STREET DINER SAMPLETON OH  | 160.36      
07/07/2026 | 07/08/2026 | SQ *LANTERN STREET DINER SAMPLETON OH  | 160.36      
07/08/2026 | 07/09/2026 | PRAIRIE GAS AND GO SAMPLETON OH        | 106.71      
07/09/2026 | 07/09/2026 | HEARTH AND HAR SAMPLETON OH            | 13.03       
07/09/2026 | 07/10/2026 | QUILLMARK OFFI SAMPLETON OH            | 389.32      
07/10/2026 | 07/10/2026 | FIELDSTONE MARKET SAMPLETON OH         | 134.21      
07/10/2026 | 07/10/2026 | PRAIRIE GAS AND GO SAMPLETON OH        | 55.93       
07/10/2026 | 07/10/2026 | SQ *LANTERN STREET DINER SAMPLETON OH  | 37.04       
07/10/2026 | 07/13/2026 | SQ *LANTERN STREET DINER SAMPLETON OH  | 37.04       
07/11/2026 | 07/13/2026 | VOLTMERE TECH SAMPLETON OH             | 791.89      
07/17/2026 | 07/17/2026 | MONTHLY MAINTENANCE FEE                | 15.00

=== Document 4 of 4: Bank acknowledgement letter, July 18, 2026, First Example Bank ===
Dear Hana Specimen,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Hana Specimen", "source_document": 3}, "card_last4": {"value": "8395", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-07-17", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 1}, "notice_date": {"value": "2026-07-16", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-06-22", "source_document": 3}, "posting_date": {"value": "2026-06-22", "source_document": 3}, "amount": {"value": "44.49", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SQ *BRIGHTLOOM HOME GOODS SAMPLETON OH", "source_document": 3}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-07", "source_document": 3}, "posting_date": {"value": "2026-07-08", "source_document": 3}, "amount": {"value": "160.36", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SQ *LANTERN STREET DINER SAMPLETON OH", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-10", "source_document": 3}, "posting_date": {"value": "2026-07-13", "source_document": 3}, "amount": {"value": "37.04", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SQ *LANTERN STREET DINER SAMPLETON OH", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-11", "source_document": 3}, "posting_date": {"value": "2026-07-13", "source_document": 3}, "amount": {"value": "791.89", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "VOLTMERE TECH SAMPLETON OH", "source_document": 3}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-03", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-15", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-07-30", "resolve_by": "2026-10-14"}, {"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-09-15", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-07-30", "resolve_by": "2026-08-30"}, {"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-09-15", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-07-30", "resolve_by": "2026-08-30"}, {"code": "DSP-FR-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-15", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-07-30", "resolve_by": "2026-10-14"}]}`

## a-extract-r3train-2330 (settlement, layout screen, noise cancel_resend, mixed_date_formats, out_of_order)

```text
=== Document 1 of 6: Settlement instruction summary, 13.03.2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE................... SI62042747
INSTRUCTION STATUS.............. CANCELLED
EXECUTING BROKER................ Example Securities
SETTLEMENT TYPE................. Receive free of payment (RFP)
ISIN............................ ZZULJBCRA0Z2
SECURITY........................ TEMPLEBY UTILITIES CL A
QUANTITY........................ 28300 UNITS
SETTLEMENT AMOUNT............... n/a (free of payment)
TRADE DATE...................... 13.03.2026
INTENDED SETTLEMENT DATE........ 17.03.2026
SAFEKEEPING ACCOUNT............. 19475047
COUNTERPARTY DELIVERING AGENT... QHRSZZE3XXX
PLACE OF SETTLEMENT (PSET)...... CSDEZZF1
FRONT OFFICE TRADE ID........... FO-8539548
BOOK............................ MULTI-ASSET-03
INSTRUCTION ENTERED BY.......... DF76
MATCHING........................ Required (CSD matching)

=== Document 2 of 6: sese.024-style status advice, 2026-03-13, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST6270848091</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-13T15:38:00Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI62042747</AcctOwnrTxId><AcctSvcrTxId>CST6270848091</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZULJBCRA0Z2</ISIN></FinInstrmId>
   <SttlmQty><Unit>28300</Unit></SttlmQty>
   <TradDt>2026-03-13</TradDt>
   <SttlmDt>2026-03-17</SttlmDt>
   <SfkpgAcct>19475047</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZF1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>QHRSZZE3XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: MT548-style status advice, 17 Mar 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-03-17 06:12:14 UTC
{1:F01KHMGZZR4XXXX0000000000}{2:O548NEDTZZX0XXXXN}{4:
:16R:GENL
:20C::SEME//CST1248761784
:23G:INST
:16R:LINK
:20C::RELA//SI52780785
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CLAC
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZULJBCRA0Z2
:36B::SETT//UNIT/28300,
:98A::SETT//20260317
:16S:SETTRAN
-}

=== Document 4 of 6: Settlement instruction summary, 13.03.2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE................... SI52780785
INSTRUCTION STATUS.............. SENT
REPLACES........................ SI62042747 (cancelled)
EXECUTING BROKER................ Example Securities
SETTLEMENT TYPE................. Receive free of payment (RFP)
ISIN............................ ZZULJBCRA0Z2
SECURITY........................ TEMPLEBY UTILITIES CL A
QUANTITY........................ 28300 UNITS
SETTLEMENT AMOUNT............... n/a (free of payment)
TRADE DATE...................... 13.03.2026
INTENDED SETTLEMENT DATE........ 17.03.2026
SAFEKEEPING ACCOUNT............. 19475047
COUNTERPARTY DELIVERING AGENT... EXJHZZC1
PLACE OF SETTLEMENT (PSET)...... CSDEZZF1
FRONT OFFICE TRADE ID........... FO-8539548
BOOK............................ MULTI-ASSET-03
INSTRUCTION ENTERED BY.......... DF76 (amendment)
MATCHING........................ Required (CSD matching)

=== Document 5 of 6: MT548-style status advice, 13 Mar 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-03-13 16:45:00 UTC
{1:F01KHMGZZR4XXXX0000000000}{2:O548NEDTZZX0XXXXN}{4:
:16R:GENL
:20C::SEME//CST2156331533
:23G:INST
:16R:LINK
:20C::RELA//SI62042747
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZULJBCRA0Z2
:36B::SETT//UNIT/28300,
:98A::SETT//20260317
:16S:SETTRAN
-}

=== Document 6 of 6: sese.024-style status advice, 13.03.2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST6960222931</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-13T18:17:56Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI52780785</AcctOwnrTxId><AcctSvcrTxId>CST6960222931</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZULJBCRA0Z2</ISIN></FinInstrmId>
   <SttlmQty><Unit>28300</Unit></SttlmQty>
   <SttlmDt>2026-03-17</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "SI52780785", "source_document": 4}, "safekeeping_account": {"value": "19475047", "source_document": 4}, "isin": {"value": "ZZULJBCRA0Z2", "source_document": 4}, "settlement_type": {"value": "RFP", "source_document": 4}, "quantity": {"value": "28300", "source_document": 4}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-03-13", "source_document": 4}, "intended_settlement_date": {"value": "2026-03-17", "source_document": 4}, "counterparty_bic": {"value": "EXJHZZC1", "source_document": 4}, "place_of_settlement": {"value": "CSDEZZF1", "source_document": 4}, "status_timeline": [{"status": "matched", "reason_codes": [], "timestamp": "2026-03-13T18:17:56", "source_document": 6}, {"status": "pending", "reason_codes": ["CLAC"], "timestamp": "2026-03-17T06:12:14", "source_document": 3}], "latest_status": {"value": "pending", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "instruction_reference", "documents": [1, 2, 4, 5], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "counterparty_bic", "documents": [1, 2, 4], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`

## a-extract-r3train-1265 (settlement, layout screen, noise correction)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-10-12, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. INS62947960
INSTRUCTION STATUS............. SENT
EXECUTING BROKER............... Placeholt Execution
SETTLEMENT TYPE................ DVP
ISIN........................... ZZOUTGGCE2K9
SECURITY....................... FICTOR MINING ORD
QUANTITY....................... 222412 UNITS
SETTLEMENT AMOUNT.............. 79,196,464.96
CURRENCY....................... USD
TRADE DATE..................... October 12, 2026
INTENDED SETTLEMENT DATE....... October 13, 2026
SAFEKEEPING ACCOUNT............ SAFE-35434339
COUNTERPARTY RECEIVING AGENT... VHSSZZH1
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
FRONT OFFICE TRADE ID.......... OMS-8927067
BOOK........................... EQ-LONG-ONLY
INSTRUCTION ENTERED BY......... EE22
MATCHING....................... Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 2026-10-13, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC9865764857</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-13T00:36:08Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS62947960</AcctOwnrTxId><AcctSvcrTxId>GC9865764857</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZOUTGGCE2K9</ISIN></FinInstrmId>
   <SttlmQty><Unit>222412</Unit></SttlmQty>
   <SttlmDt>2026-10-13</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 2026-10-13, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-10-13 07:48:13
{1:F01WRHVZZY9XXXX0000000000}{2:O548XJERZZT8XXXXN}{4:
:16R:GENL
:20C::SEME//GC3964113430
:23G:INST
:98C::PREP//20261013074449
:16R:LINK
:20C::RELA//INS62947960
:16S:LINK
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZOUTGGCE2K9
:36B::SETT//UNIT/222412,
:36B::PSTA//UNIT/222412,
:36B::RSTA//UNIT/0,
:19A::PSTA//USD79196464,96
:19A::RSTA//USD0,00
:98A::SETT//20261013
:16S:SETTRAN
-}

=== Document 4 of 4: Desk chat, 2026-10-13, Settlements desk chat ===
[08:28] Noor Synthby: got a query from the client team on INS62947960
[08:30] Dana Notreal: I thought ISD was 14 Oct 2026, trader told me that this morning
[08:32] Dana Notreal: hmm, will check with FO
[08:33] Dana Notreal: custodian shows it settled
[08:36] Zora Pseudon: closing the break
[08:45] Zora Pseudon: cc'ing the client team
```

Gold: `{"instruction_reference": {"value": "INS62947960", "source_document": 1}, "safekeeping_account": {"value": "SAFE-35434339", "source_document": 1}, "isin": {"value": "ZZOUTGGCE2K9", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "222412", "source_document": 1}, "settlement_amount": {"value": "79196464.96", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-10-12", "source_document": 1}, "intended_settlement_date": {"value": "2026-10-13", "source_document": 1}, "counterparty_bic": {"value": "VHSSZZH1", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-10-13T00:36:08", "source_document": 2}, {"status": "settled", "reason_codes": [], "timestamp": "2026-10-13T07:48:13", "source_document": 3}], "latest_status": {"value": "settled", "source_document": 3}, "settled_quantity": {"value": "222412", "source_document": 3}, "remaining_quantity": {"value": "0", "source_document": 3}, "settled_amount": {"value": "79196464.96", "source_document": 3}, "remaining_amount": {"value": "0.00", "source_document": 3}, "consistency": [{"field": "intended_settlement_date", "documents": [1, 4], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-0439 (dispute, layout statement_first/post_trans_ref, noise duplicate_attachment, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 6: Statement extract, 2026-06-08, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Kemi Sandboxer
Card number: XXXX-XXXX-XXXX-5070
Statement date: 2026-06-08
Statement period: 2026-05-09 to 2026-06-08
All amounts in USD.

Posted     | Trans      | Reference  | Description                  | Amount (USD)
-----------+------------+------------+------------------------------+-------------
2026-05-12 | 2026-05-11 | 8312332413 | CORNER BASKET GROC #116 WA   | 158.43      
2026-05-12 | 2026-05-11 | 5796917034 | LANTERN STREET DINER #1506   | 238.85      
           |            |            | WA                           |             
2026-05-12 | 2026-05-12 | 5829624442 | JUNIPER NOODLE BAR           | 107.34      
           |            |            | EXAMPLEPORT WA               |             
2026-05-13 | 2026-05-13 | 3464079400 | TST* COPPERLEAF GRILL        | 102.44      
           |            |            | EXAMPLEPORT WA               |             
2026-05-15 | 2026-05-13 | 8054517547 | CORNER BASKET GROC #116 WA   | 179.01      
2026-05-15 | 2026-05-15 | 9954104905 | HARBORVIEW BISTRO #821 WA    | 158.36      
2026-05-16 | 2026-05-14 | 9416989590 | CORNER BASKET GROC #116 WA   | 200.76      
2026-05-17 | 2026-05-15 | 7296147775 | HEARTH AND HARVEST FOODS     | 55.93       
           |            |            | EXAMPLEPORT WA               |             
2026-05-17 | 2026-05-15 | 2889325406 | ROADMARK FUEL EXAMPLEPORT WA | 105.91      
2026-05-17 | 2026-05-16 | 7407441978 | ROADMARK FUEL EXAMPLEPORT WA | 23.37       
2026-05-18 | 2026-05-17 | 3267911803 | HEARTH AND HARVEST FOODS     | 120.05      
           |            |            | EXAMPLEPORT WA               |             
2026-05-19 | 2026-05-18 | 1132544685 | FIELDSTONE MARKET            | 106.97      
           |            |            | EXAMPLEPORT WA               |             
2026-05-21 | 2026-05-19 | 6561751732 | CEDAR AND PINE OUTFITTERS    | 380.59      
           |            |            | #8818 WA                     |             
2026-05-21 | 2026-05-19 | 3626757613 | CORNER BASKET GROC #116 WA   | 27.20       
2026-05-21 | 2026-05-21 | 5152071511 | CORNER BASKET GROC #116 WA   | 86.72       
2026-05-22 | 2026-05-20 | 9467687179 | HEARTH AND HARVEST FOODS     | 135.30      
           |            |            | EXAMPLEPORT WA               |             
2026-05-22 | 2026-05-20 | 4805319825 | PRAIRIE GAS AND GO           | 58.80       
           |            |            | EXAMPLEPORT WA               |             
2026-05-24 | 2026-05-22 | 4601932550 | CORNER BASKET GROC #116 WA   | 44.57       
2026-05-24 | 2026-05-22 | 5368976245 | HEARTH AND HARVEST FOODS     | 192.14      
           |            |            | EXAMPLEPORT WA               |             
2026-05-24 | 2026-05-22 | 6519196338 | TST* SALTGRASS KITCHEN       | 196.99      
           |            |            | EXAMPLEPORT WA               |             
2026-05-24 | 2026-05-24 | 1262796686 | PAYMENT - THANK YOU          | 865.95 CR   
2026-05-25 | 2026-05-24 | 6473513825 | CORNER BASKET GROC #116 WA   | 48.22       
2026-05-25 | 2026-05-24 | 4033219215 | HEARTH AND HARVEST FOODS     | 153.62      
           |            |            | EXAMPLEPORT WA               |             
2026-05-26 | 2026-05-25 | 2217049238 | TST* ORCHARD TABLE CAFE      | 110.29      
           |            |            | EXAMPLEPORT WA               |             
2026-05-28 | 2026-05-27 | 1188657547 | BRIGHTCELL MOBILE            | 35.00       
           |            |            | WWW.BRIGHTCELL.EXAMPLE       |             
2026-05-28 | 2026-05-27 | 3071968506 | FERNHILL GARDEN CENTER       | 51.26       
           |            |            | #5082 WA                     |             
2026-05-29 | 2026-05-28 | 3017800956 | PRAIRIE GAS AND GO           | 89.60       
           |            |            | EXAMPLEPORT WA               |             
2026-05-30 | 2026-05-28 | 9855382378 | PRAIRIE GAS AND GO           | 63.82       
           |            |            | EXAMPLEPORT WA               |             
2026-05-30 | 2026-05-30 | 9487947330 | TIDEWATER APPAR EXAMPLEPORT  | 79.34       
           |            |            | WA                           |             
2026-05-31 | 2026-05-30 | 8128056287 | MARLOW SHOE CO EXAMPLEPORT   | 80.65       
           |            |            | WA                           |             
2026-06-01 | 2026-05-30 | 1524109989 | ROADMARK FUEL EXAMPLEPORT WA | 70.68       
2026-06-01 | 2026-05-31 | 1319931820 | CORNER BASKET GROC #116 WA   | 66.78       
2026-06-01 | 2026-06-01 | 6094375314 | FIBERWAVE BROADBAND          | 39.99       
           |            |            | 555-0148 WA                  |             
2026-06-02 | 2026-05-31 | 2491990794 | TST* COPPERLEAF GRILL        | 26.47       
           |            |            | EXAMPLEPORT WA               |             
2026-06-02 | 2026-06-02 | 3572672688 | PRAIRIE GAS AND GO           | 87.82       
           |            |            | EXAMPLEPORT WA               |             
2026-06-05 | 2026-06-04 | 9418408668 | ROADMARK FUEL EXAMPLEPORT WA | 54.08       
2026-06-05 | 2026-06-05 | 8058168894 | HEARTH AND HARVEST FOODS     | 48.50       
           |            |            | EXAMPLEPORT WA               |

=== Document 2 of 6: Email, 06/02/2026, Cardholder ===
From: Kemi Sandboxer <kemi87@example.org>
To: disputes@bank.example
Date: 2026-06-02
Subject: Please help - wrong charges

Hello,

I was charged the wrong amount at Orchard Table Cafe for $110.29 on 25 May 2026. The bill I agreed was $97.79, and the posted amount is higher. I paid at the counter with my card. I only noticed the difference when it posted. This is on my credit card.

This has caused me a lot of stress and I would like it resolved. Thank you for looking into this for me. The best way to reach me is my mobile, any time after 5pm. Please let me know what else you need from me.

Thanks,
Kemi Sandboxer

=== Document 3 of 6: Merchant reply, 6 Jun 2026, Orchard Table Cafe ===
From: care@orchard.example
To: kemi87@example.org
Date: 6 Jun 2026
Subject: Your request

Dear Kemi Sandboxer,

Thank you for contacting Orchard Table Cafe customer care about your payment of 110.29 USD on May 25, 2026.
We have checked the bill against the register record and agree you were charged more than the agreed total.
We have agreed to refund $12.50 to your card. You should see it on your account within about a week.
Our customer care team can help with anything else; please have your receipt number ready.

Receipt number: 7480-315

Kind regards,
Orchard Table Cafe Customer Care

=== Document 4 of 6: Receipt, 2026-05-25, Cardholder upload ===
Orchard Table Cafe
Date: 2026-05-25
Total: 97.79 USD
Thank you for your purchase

=== Document 5 of 6: Receipt (second copy), 2026-05-25, Attachment ===
Orchard Table Cafe
Date: 2026-05-25
Total: 97.79 USD
Thank you for your purchase

=== Document 6 of 6: Pending transactions screen, 25 May 2026, Mobile app ===
Pending transactions (screenshot)
2026-05-25  TST* ORCHARD TABLE CAFE EXAMPLEPORT WA  94.79  PENDING
```

Gold: `{"cardholder_name": {"value": "Kemi Sandboxer", "source_document": 1}, "card_last4": {"value": "5070", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-06-08", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "email", "source_document": 2}, "notice_date": {"value": "2026-06-02", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-05-25", "source_document": 1}, "posting_date": {"value": "2026-05-26", "source_document": 1}, "amount": {"value": "110.29", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "TST* ORCHARD TABLE CAFE EXAMPLEPORT WA", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "wrong_amount", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 3}, "refund_amount": {"value": "12.50", "source_document": 3}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 4, 5, 6], "authoritative_document": 1, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(2)", "statement_deadline": "2026-08-07", "notice_timely": "yes", "acknowledge_by": "2026-07-02", "resolve_by": "2026-08-31"}]}`

## a-extract-r3train-0958 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 3: Web dispute form, 2026-08-14, Cardholder ===
Submitted: 2026-08-14
Name: Xia Ashgrove-Test
Contact phone: (216) 555-0126
What happened: Charges from Cedar & Pine Outfitters, Voltmere Tech for $128.70 on 20 Jul 2026, Circuitry Outlet for $245.56 on 24 Jul 2026 and Marlow Shoe Co for $74.78 on 27 Jul 2026 are not mine. My card is still in my wallet; it looks like my card details were used on a website. Can you stop the card and issue a new number? Please block the card number and send me a new card. This is on my debit card.
Anything else: Thank you for looking into this for me.

=== Document 2 of 3: Statement extract, 07/31/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Xia Ashgrove-Test
Card number: XXXX-XXXX-XXXX-3786
Statement date: 07/31/2026
Statement period: 07/02/2026 to 07/31/2026
All amounts in USD.

Trans date | Post date  | Description                                         | Amount (USD)
-----------+------------+-----------------------------------------------------+-------------
07/04/2026 | 07/04/2026 | QUILLMARK OFFICE SAMPLETON OH                       | 429.20      
07/03/2026 | 07/06/2026 | PAYPAL *CEDAR AND PINE OU cedar.example OH          | 149.68      
07/04/2026 | 07/06/2026 | FERNHILL GARDEN SAMPLETON OH                        | 157.34      
07/06/2026 | 07/07/2026 | ROADMARK FUEL SAMPLETON OH                          | 21.33       
07/08/2026 | 07/08/2026 | KEYSTONE AUTO INSURANCE keystone.example OH         | 86.40       
07/07/2026 | 07/09/2026 | TST* ORCHARD TABLE CAFE SAMPLETON OH                | 176.29      
07/10/2026 | 07/10/2026 | CORNER BASKET GROCERY SAMPLETON OH                  | 98.93       
07/11/2026 | 07/11/2026 | HARBORSIDE HOME INSURANCE 555-0191 OH               | 52.10       
07/11/2026 | 07/12/2026 | HEARTH AND HARV #9747 OH                            | 168.80      
07/13/2026 | 07/14/2026 | PRAIRIE GAS AND GO #1083 OH                         | 88.04       
07/14/2026 | 07/15/2026 | QUILLMARK OFFICE SAMPLETON OH                       | 90.39       
07/15/2026 | 07/15/2026 | PRAIRIE GAS AND GO #1083 OH                         | 28.45       
07/15/2026 | 07/15/2026 | ROADMARK FUEL SAMPLETON OH                          | 35.60       
07/14/2026 | 07/16/2026 | CORNER BASKET GROCERY SAMPLETON OH                  | 64.88       
07/14/2026 | 07/16/2026 | FIELDSTONE MARKET SAMPLETON OH                      | 119.00      
07/15/2026 | 07/17/2026 | BRIGHTCELL MOBILE 555-0131 OH                       | 65.00       
07/16/2026 | 07/18/2026 | FIELDSTONE MARKET SAMPLETON OH                      | 101.14      
07/16/2026 | 07/18/2026 | PRAIRIE GAS AND GO #1083 OH                         | 87.38       
07/16/2026 | 07/18/2026 | SQ *SALTGRASS KITCHE SAMPLETON OH                   | 184.26      
07/16/2026 | 07/18/2026 | SQ *TIDEWATER APPAREL SAMPLETON OH                  | 109.29      
07/17/2026 | 07/18/2026 | FIELDSTONE MARKET SAMPLETON OH                      | 42.23       
07/18/2026 | 07/18/2026 | READWISE DIGITAL MAGAZINES 555-0156 OH              | 29.99       
07/19/2026 | 07/19/2026 | ROADMARK FUEL SAMPLETON OH                          | 68.31       
07/20/2026 | 07/21/2026 | CORNER BASKET GROCERY SAMPLETON OH                  | 67.06       
07/20/2026 | 07/21/2026 | PAYPAL *VOLTMERE TECH WWW.VOLTMERE.EXAMPLE          | 128.70      
07/24/2026 | 07/25/2026 | CORNER BASKET GROCERY SAMPLETON OH                  | 94.49       
07/25/2026 | 07/26/2026 | PAYPAL *CLOUDNEST STORAGE PLAN cloudnest.example OH | 14.99       
07/26/2026 | 07/26/2026 | CORNER BASKET GROCERY SAMPLETON OH                  | 19.07       
07/24/2026 | 07/27/2026 | PAYPAL *CIRCUITRY OUTLET circuitry.example OH       | 245.56      
07/28/2026 | 07/28/2026 | PRAIRIE GAS AND GO #1083 OH                         | 97.57       
07/27/2026 | 07/29/2026 | PAYPAL *MARLOW SHOE CO marlow.example OH            | 74.78       
07/28/2026 | 07/29/2026 | SQ *BRIGHTLOOM HOME GO SAMPLETON OH                 | 422.15      
07/29/2026 | 07/29/2026 | HEARTH AND HARV #9747 OH                            | 83.54

=== Document 3 of 3: Bank acknowledgement letter, 2026-08-15, First Example Bank ===
Dear Xia Ashgrove-Test,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Xia Ashgrove-Test", "source_document": 2}, "card_last4": {"value": "3786", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-07-31", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 1}, "notice_date": {"value": "2026-08-14", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-07-03", "source_document": 2}, "posting_date": {"value": "2026-07-06", "source_document": 2}, "amount": {"value": "149.68", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *CEDAR AND PINE OU cedar.example OH", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-20", "source_document": 2}, "posting_date": {"value": "2026-07-21", "source_document": 2}, "amount": {"value": "128.70", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *VOLTMERE TECH WWW.VOLTMERE.EXAMPLE", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-24", "source_document": 2}, "posting_date": {"value": "2026-07-27", "source_document": 2}, "amount": {"value": "245.56", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *CIRCUITRY OUTLET circuitry.example OH", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-27", "source_document": 2}, "posting_date": {"value": "2026-07-29", "source_document": 2}, "amount": {"value": "74.78", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *MARLOW SHOE CO marlow.example OH", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-29", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-28", "resolve_by": "2026-09-28"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-29", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-28", "resolve_by": "2026-09-28"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-29", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-28", "resolve_by": "2026-09-28"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-29", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-28", "resolve_by": "2026-09-28"}]}`
