# Review sample, round 3 (generator 1.7.3)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 10. Verdicts are in data/REVIEW.md.

## a-extract-r3train-1346 (dispute, layout statement_first/post_trans_ref, noise duplicate_attachment, mixed_date_formats)

```text
=== Document 1 of 6: Statement extract, 2026-04-22, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Avery Fixtureson
Card number: XXXX-XXXX-XXXX-7985
Statement date: 2026-04-22
Statement period: 2026-03-24 to 2026-04-22
All amounts in USD.

Posted     | Trans      | Reference  | Description                                       | Amount (USD)
-----------+------------+------------+---------------------------------------------------+-------------
2026-03-25 | 2026-03-25 | 7166122858 | LANTERN STREET SYNTHFIELD IL                      | 35.40       
2026-03-26 | 2026-03-25 | 1084786394 | SQ *SALTGRASS KITCHEN SYNTHFIELD IL               | 164.83      
2026-03-26 | 2026-03-26 | 3597452840 | COPPERLEAF GRILL SYNTHFIELD IL                    | 209.24      
2026-03-26 | 2026-03-26 | 1253254285 | ROADMARK FUEL SYNTHFIELD IL                       | 53.49       
2026-03-30 | 2026-03-30 | 5071687676 | PRAIRIE GAS AND SYNTHFIELD IL                     | 56.27       
2026-03-31 | 2026-03-30 | 2864964988 | HARBORVIEW BISTRO SYNTHFIELD IL                   | 117.62      
2026-03-31 | 2026-03-31 | 9700725511 | CEDAR AND PINE OUTFITTERS SYNTHFIELD IL           | 396.07      
2026-03-31 | 2026-03-31 | 5214272801 | LATE PAYMENT FEE                                  | 30.00       
2026-04-01 | 2026-03-30 | 4837566289 | SQ *QUILLMARK OFFICE SUPPLY SYNTHFIELD IL         | 274.17      
2026-04-02 | 2026-04-02 | 1587738258 | CORNER BASKET GR SYNTHFIELD IL                    | 31.70       
2026-04-02 | 2026-04-02 | 3244720304 | HEARTH AND HARVEST FOODS SYNTHFIELD IL            | 182.56      
2026-04-02 | 2026-04-02 | 2797206656 | PRAIRIE GAS AND SYNTHFIELD IL                     | 72.85       
2026-04-02 | 2026-04-02 | 3780004388 | GREENLEAF LAWN CA SYNTHFIELD IL                   | 1,135.34    
2026-04-03 | 2026-04-01 | 2715384184 | PAYPAL *CEDARLINE STREAMING WWW.CEDARLINE.EXAMPLE | 12.99       
2026-04-06 | 2026-04-06 | 2934572630 | PAYMENT - THANK YOU                               | 636.75 CR   
2026-04-07 | 2026-04-05 | 6587141293 | HEARTH AND HARVEST FOODS SYNTHFIELD IL            | 87.13       
2026-04-07 | 2026-04-07 | 8135825905 | TIDEWATER APPAREL SYNTHFIELD IL                   | 394.08      
2026-04-08 | 2026-04-07 | 6289830463 | HEARTH AND HARVEST FOODS SYNTHFIELD IL            | 87.33       
2026-04-08 | 2026-04-08 | 2111737133 | HEARTH AND HARVEST FOODS SYNTHFIELD IL            | 107.97      
2026-04-08 | 2026-04-08 | 6896679213 | HEARTH AND HARVEST FOODS SYNTHFIELD IL            | 35.45       
2026-04-12 | 2026-04-10 | 7744964158 | HARBORSIDE HOME INSURANCE 555-0136 IL             | 52.10       
2026-04-13 | 2026-04-12 | 8303902884 | COPPERLEAF GRILL SYNTHFIELD IL                    | 195.83      
2026-04-13 | 2026-04-13 | 2040665731 | ORCHARD TABLE CAFE SYNTHFIELD IL                  | 208.46      
2026-04-13 | 2026-04-13 | 9807822061 | PRAIRIE GAS AND SYNTHFIELD IL                     | 62.36       
2026-04-14 | 2026-04-13 | 3596973322 | JUNIPER NOODLE BAR SYNTHFIELD IL                  | 63.60       
2026-04-16 | 2026-04-15 | 1062019133 | HEARTH AND HARVEST FOODS SYNTHFIELD IL            | 157.75      
2026-04-16 | 2026-04-16 | 6208217350 | ROADMARK FUEL SYNTHFIELD IL                       | 81.01       
2026-04-18 | 2026-04-17 | 5340113179 | FIELDSTONE MARK SYNTHFIELD IL                     | 159.31      
2026-04-19 | 2026-04-18 | 5333391118 | ORCHARD TABLE CAFE SYNTHFIELD IL                  | 197.83      
2026-04-21 | 2026-04-19 | 4505833792 | BRIGHTLOOM HOME GOODS #4887 IL                    | 225.94

=== Document 2 of 6: Branch visit note, May 26, 2026, Branch ===
BRANCH VISIT NOTE, 2026-05-26, banker Priya S.
Customer Avery Fixtureson visited the branch and asked to dispute card transactions.
Customer says: I was charged the wrong amount at Greenleaf Lawn Care for $1,135.34. The bill I agreed was $1,125.34, but more was posted.
Customer says: I paid on their card reader.
Customer says: I kept the receipt, which shows the correct total.
Customer says: I only noticed the difference when it posted.
Account opened 02/26/2023.
Case reference CS-2026435-443 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 3 of 6: Secure app message, June 2, 2026, Cardholder ===
Secure message from Avery Fixtureson via mobile app, 2026-06-02
Topic: Dispute a transaction

I am chasing this up as I have had no update. I need this money back before my next bill is due.

=== Document 4 of 6: Branch visit note, June 11, 2026, Branch ===
BRANCH VISIT NOTE, June 11, 2026, banker Marcus T.
Avery Fixtureson visited today about card payments they want to dispute.
Customer says: Following up as promised.
ID checked. Customer given dispute leaflet.

=== Document 5 of 6: Receipt, 04/02/2026, Attachment ===
Greenleaf Lawn Care
Date: 04/02/2026
Total: 1,125.34 USD
Thank you for your booking

=== Document 6 of 6: Receipt (second copy), 04/02/2026, Attachment ===
Greenleaf Lawn Care
Date: 04/02/2026
Total: 1,125.34 USD
Thank you for your booking
```

Gold: `{"cardholder_name": {"value": "Avery Fixtureson", "source_document": 1}, "card_last4": {"value": "7985", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-04-22", "source_document": 1}, "account_opening_date": {"value": "2023-02-26", "source_document": 2}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 2}, "notice_date": {"value": "2026-05-26", "source_document": 2}, "case_reference": {"value": "CS-2026435-443", "source_document": 2}, "transactions": [{"transaction_date": {"value": "2026-04-02", "source_document": 1}, "posting_date": {"value": "2026-04-02", "source_document": 1}, "amount": {"value": "1135.34", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "GREENLEAF LAWN CA SYNTHFIELD IL", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "wrong_amount", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 5], "authoritative_document": 1, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(2)", "statement_deadline": "2026-06-21", "notice_timely": "yes", "acknowledge_by": "2026-06-25", "resolve_by": "2026-08-24"}]}`

## a-extract-r3train-2217 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Letter, Oct 24, 2026, Cardholder ===
Ivo Exampleton
4235 Dummy Terrace
Mockburg PA 00045

Oct 24, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

I see in-store purchases at Brightwire Audio for $111.63 on 07/29/2026 that I did not make. I still have the card; it must have been cloned.

I was at work all that day, nowhere near the store. I paid in cash at Brightloom Home Goods on 08/09/2026 and Quillmark Office Supply, but each of them also charged my card. The cashier said the card payment had failed, so I paid cash.

I can send you the cash receipt from the register. I signed up for a free trial and it turned into a paid plan without my agreement: Cedarline Streaming for $7.99 on 08/19/2026 and Readwise Digital Magazines for $7.99.

I never logged in after the first day. Nothing on the sign-up page said the trial would turn into a paid plan. I emailed Quillmark Office Supply first, but they never replied.

I asked Brightloom Home Goods for my money back and they refused.

Can you confirm you have received this and tell me what happens next? This has caused me a lot of stress and I would like it resolved. I need this money back before my next bill is due.

Sincerely,
Ivo Exampleton

=== Document 2 of 4: Statement extract, 08/25/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Ivo Exampleton
Card number: XXXX-XXXX-XXXX-5915
Statement date: 08/25/2026
Statement period: 07/27/2026 to 08/25/2026
All amounts in USD.

Posted     | Description                  | Amount (USD)
-----------+------------------------------+-------------
07/31/2026 | HEARTH AND HAR MOCKBURG PA   | 81.73       
07/31/2026 | HEARTH AND HAR MOCKBURG PA   | 72.59       
08/02/2026 | CLOUDNEST STORAG             | 12.99       
           | cloudnest.example PA         |             
08/02/2026 | ORCHARD TABLE CAFE #6595 PA  | 30.47       
08/02/2026 | HEARTH AND HAR MOCKBURG PA   | 168.07      
08/03/2026 | BRIGHTWIRE AUDIO MOCKBURG PA | 111.63      
08/03/2026 | TST* LANTERN STREET DINER    | 135.13      
           | #4308 PA                     |             
08/04/2026 | TIDEWATER APPAREL MOCKBURG   | 272.74      
           | PA                           |             
08/05/2026 | TST* LANTERN STREET DINER    | 95.33       
           | #4308 PA                     |             
08/08/2026 | FIELDSTONE MARKET #820 PA    | 155.79      
08/09/2026 | ROADMARK FUEL MOCKBURG PA    | 76.29       
08/10/2026 | QUILLMARK OFFICE SUPPLY      | 206.24      
           | MOCKBURG PA                  |             
08/11/2026 | FERNHILL GARDEN CENTER       | 397.48      
           | MOCKBURG PA                  |             
08/11/2026 | HEARTH AND HAR MOCKBURG PA   | 54.86       
08/11/2026 | PRAIRIE GAS AND GO MOCKBURG  | 67.93       
           | PA                           |             
08/11/2026 | TST* SALTGRASS KITCHEN       | 171.86      
           | #6785 PA                     |             
08/11/2026 | CORNER BASKET MOCKBURG PA    | 75.01       
08/12/2026 | SQ *BRIGHTLOOM HOME GOODS    | 57.22       
           | MOCKBURG PA                  |             
08/12/2026 | TST* LANTERN STREET DINER    | 116.38      
           | #4308 PA                     |             
08/13/2026 | CORNER BASKET MOCKBURG PA    | 125.21      
08/15/2026 | COPPERLEAF GRILL MOCKBURG PA | 84.18       
08/15/2026 | FIELDSTONE MARKET #820 PA    | 76.24       
08/16/2026 | FIELDSTONE MARKET #820 PA    | 209.05      
08/17/2026 | FIELDSTONE MARKET #820 PA    | 84.20       
08/18/2026 | CEDAR AND PINE OUTFITTERS    | 112.86      
           | #2308 PA                     |             
08/18/2026 | READWISE DIGITAL M           | 7.99        
           | WWW.READWISE.EXAMPLE         |             
08/19/2026 | FIBERWAVE BROADBAND          | 54.99       
           | 555-0177 PA                  |             
08/19/2026 | TIDEWATER APPAREL MOCKBURG   | 332.15      
           | PA                           |             
08/20/2026 | PAYPAL *CEDARLINE STREAMIN   | 7.99        
           | 555-0169 PA                  |             
08/22/2026 | FIELDSTONE MARKET #820 PA    | 60.27       
08/22/2026 | CORNER BASKET MOCKBURG PA    | 168.33      
08/24/2026 | FIELDSTONE MARKET #820 PA    | 138.73      
08/25/2026 | PAPER STATEMENT FEE          | 3.00

=== Document 3 of 4: Merchant reply, 11/03/2026, Brightloom Home Goods ===
From: care@brightloom.example
To: ivo38@example.org
Date: 11/03/2026
Subject: Your request

Dear Ivo Exampleton,

Thank you for contacting Brightloom Home Goods customer care about your payment of $57.22 on 08/09/2026.
We are sorry for the trouble this has caused.
We have agreed to refund $57.22 to your card.
Please do not reply to this address; use the contact form on our website quoting your receipt number.

Receipt number: 4146-661

Kind regards,
Brightloom Home Goods Customer Care

=== Document 4 of 4: Order confirmation, August 18, 2026, Attachment ===
Readwise Digital Magazines
Date: August 18, 2026
Total: $7.99
Placed on our website
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Ivo Exampleton", "source_document": 2}, "card_last4": {"value": "5915", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 2}, "statement_date": {"value": "2026-08-25", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "letter", "source_document": 1}, "notice_date": {"value": "2026-10-24", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-07-29", "source_document": 1}, "posting_date": {"value": "2026-08-03", "source_document": 2}, "amount": {"value": "111.63", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "BRIGHTWIRE AUDIO MOCKBURG PA", "source_document": 2}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-08-10", "source_document": 2}, "amount": {"value": "206.24", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "QUILLMARK OFFICE SUPPLY MOCKBURG PA", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "paid_by_other_means", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-08-09", "source_document": 1}, "posting_date": {"value": "2026-08-12", "source_document": 2}, "amount": {"value": "57.22", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *BRIGHTLOOM HOME GOODS MOCKBURG PA", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "paid_by_other_means", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 3}, "refund_amount": {"value": "57.22", "source_document": 3}}, {"transaction_date": {"value": "2026-08-18", "source_document": 4}, "posting_date": {"value": "2026-08-18", "source_document": 2}, "amount": {"value": "7.99", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "READWISE DIGITAL M WWW.READWISE.EXAMPLE", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-08-19", "source_document": 1}, "posting_date": {"value": "2026-08-20", "source_document": 2}, "amount": {"value": "7.99", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *CEDARLINE STREAMIN 555-0169 PA", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[2].merchant_response", "documents": [1, 3], "authoritative_document": 3, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-03", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-24", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-11-06", "resolve_by": "2027-01-22"}, {"code": "DSP-AP-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-10-24", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-11-06", "resolve_by": "2026-12-08"}, {"code": "DSP-AP-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-10-24", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-11-06", "resolve_by": "2026-12-08"}, {"code": "DSP-GS-07", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-07", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-1599 (descriptor, layout table, noise ocr)

```text
Date       | Description                            | Amount
-----------+----------------------------------------+-------
8 Jan 2026 | XPY *FICTOR MEMBERS CLUB NOTREALTON NC | 42.07 
```

Gold: `{"merchant_name": "Fictor Members Club", "aggregator": "XPY", "city": "Notrealton", "state": "NC", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "aggregated"}`

## a-extract-r3train-2376 (settlement, layout table, noise mixed_date_formats)

```text
=== Document 1 of 3: Settlement instruction summary, July 6, 2026, Settlement system export ===
Field                         | Value
------------------------------+---------------------------
Our reference                 | INS13592339
Instruction status            | LIVE - AWAITING SETTLEMENT
Executing broker              | Example Securities
Settlement type               | RECEIVE FREE - RFP
ISIN                          | ZZ2ZZ7ER3CL7
Security                      | FICTOR MINING CL A
Quantity                      | 14300 UNITS
Settlement amount             | n/a (free of payment)
Trade date                    | 07/06/2026
Intended settlement date      | 07/07/2026
Safekeeping account           | 85765098
Counterparty delivering agent | QWNGZZY2001
Place of settlement (PSET)    | CSDUZZN2XXX
Our custodian                 | Custodian Bank Example
Front office trade ID         | OMS-8717915
Book                          | EQ-LONG-ONLY
Instruction entered by        | TJ61
Matching                      | Required (CSD matching)

=== Document 2 of 3: MT548-style status advice, 07/06/2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-07-06 19:07:03 UTC
{1:F01YBBQZZS2XXXX0000000000}{2:O548CYNRZZN3XXXXN}{4:
:16R:GENL
:20C::SEME//S8289430102
:23G:INST
:16R:LINK
:20C::RELA//INS13592339
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ2ZZ7ER3CL7
:36B::SETT//UNIT/14300,
:98A::SETT//20260707
:16S:SETTRAN
-}

=== Document 3 of 3: MT548-style status advice, July 7, 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-07-07 09:33:40 UTC
{1:F01YBBQZZS2XXXX0000000000}{2:O548CYNRZZN3XXXXN}{4:
:16R:GENL
:20C::SEME//S2056730931
:23G:INST
:16R:LINK
:20C::RELA//INS13592339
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
:35B:ISIN ZZ2ZZ7ER3CL7
:36B::SETT//UNIT/14300,
:98A::SETT//20260707
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "INS13592339", "source_document": 1}, "safekeeping_account": {"value": "85765098", "source_document": 1}, "isin": {"value": "ZZ2ZZ7ER3CL7", "source_document": 1}, "settlement_type": {"value": "RFP", "source_document": 1}, "quantity": {"value": "14300", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-07-06", "source_document": 1}, "intended_settlement_date": {"value": "2026-07-07", "source_document": 1}, "counterparty_bic": {"value": "QWNGZZY2001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN2XXX", "source_document": 1}, "status_timeline": [{"status": "matched", "reason_codes": [], "timestamp": "2026-07-06T19:07:03", "source_document": 2}, {"status": "pending", "reason_codes": ["CLAC"], "timestamp": "2026-07-07T09:33:40", "source_document": 3}], "latest_status": {"value": "pending", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0924 (settlement, layout table, noise out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 10/08/2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | STL46777514
Instruction status           | LIVE - AWAITING SETTLEMENT
Fund / client                | Testwood Wealth
Executing broker             | Placeholt Execution
Settlement type              | Deliver free of payment (DFP)
ISIN                         | ZZH356DNGJG2
Security                     | EXAMPLETON HOLDINGS ORD
Quantity                     | 58000 UNITS
Settlement amount            | n/a (free of payment)
Intended settlement date     | 12/08/2026
Safekeeping account          | SK79891418
Counterparty receiving agent | PBPXZZQ9XXX
Place of settlement (PSET)   | CSDGZZL1
Our custodian                | Custodian Bank Example
Front office trade ID        | FO-2005826
Book                         | EQ-CASH-01
Instruction entered by       | SA33
Matching                     | Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 10/08/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-10 13:04:12
{1:F01QZDTZZO6XXXX0000000000}{2:O548UVEVZZH2XXXXN}{4:
:16R:GENL
:20C::SEME//CST8662497978
:23G:INST
:98C::PREP//20260810130309
:16R:LINK
:20C::RELA//STL46777514
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZH356DNGJG2
:36B::SETT//UNIT/58000,
:98A::SETT//20260812
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 10/08/2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST8592476676</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-10T16:43:32Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL46777514</AcctOwnrTxId><AcctSvcrTxId>CST8592476676</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DSEC</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZH356DNGJG2</ISIN></FinInstrmId>
   <SttlmQty><Unit>58000</Unit></SttlmQty>
   <SttlmDt>2026-08-12</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: MT548-style status advice, 12/08/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-12 08:29:33
{1:F01QZDTZZO6XXXX0000000000}{2:O548UVEVZZH2XXXXN}{4:
:16R:GENL
:20C::SEME//CST1781356683
:23G:INST
:16R:LINK
:20C::RELA//STL46777514
:16S:LINK
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZH356DNGJG2
:36B::SETT//UNIT/58000,
:98A::SETT//20260812
:16S:SETTRAN
-}

=== Document 5 of 5: MT548-style status advice, 10/08/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-10 19:33:11
{1:F01QZDTZZO6XXXX0000000000}{2:O548UVEVZZH2XXXXN}{4:
:16R:GENL
:20C::SEME//CST2515019355
:23G:INST
:98C::PREP//20260810192936
:16R:LINK
:20C::RELA//STL46777514
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZH356DNGJG2
:36B::SETT//UNIT/58000,
:98A::SETT//20260812
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL46777514", "source_document": 1}, "safekeeping_account": {"value": "SK79891418", "source_document": 1}, "isin": {"value": "ZZH356DNGJG2", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "58000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-08-12", "source_document": 1}, "counterparty_bic": {"value": "PBPXZZQ9XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDGZZL1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-08-10T13:04:12", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DSEC"], "timestamp": "2026-08-10T16:43:32", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-08-10T19:33:11", "source_document": 5}, {"status": "settled", "reason_codes": [], "timestamp": "2026-08-12T08:29:33", "source_document": 4}], "latest_status": {"value": "settled", "source_document": 4}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1641 (descriptor, layout form, noise ocr)

```text
Raw descriptor: SPECIMEN LAWN & GARDEN CA SUBSCR 919-555-0100 EXAMPLEPORT WA
Amount: 7.69
Date: 2026-02-27
```

Gold: `{"merchant_name": "Specimen Lawn & Garden Ca", "aggregator": "none", "city": "Exampleport", "state": "WA", "country": "US", "phone": "919-555-0100", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "recurring", "descriptor_type": "direct"}`

## a-extract-r3train-0861 (dispute, layout statement_first/posted_only, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 5: Statement extract, 2026-03-24, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Jory Exampleton
Card number: XXXX-XXXX-XXXX-2401
Closing date: 2026-03-24
Statement period: 2026-02-21 to 2026-03-24
All amounts in USD.

Posted     | Description                 | Amount (USD)
-----------+-----------------------------+-------------
2026-02-23 | FIELDSTONE MARKET DEMO      | 84.95       
           | FALLS MN                    |             
2026-02-23 | HARBORVIEW BISTRO DEMO      | 142.54      
           | FALLS MN                    |             
2026-02-23 | QUILLMARK OFFICE SUPPLY     | 144.15      
           | DEMO FALLS MN               |             
2026-02-24 | SQ *MARLOW SHOE CO DEMO     | 224.51      
           | FALLS MN                    |             
2026-02-24 | FIELDSTONE MARKET DEMO      | 109.24      
           | FALLS MN                    |             
2026-02-25 | HEARTH AND HARVEST FOODS    | 104.55      
           | DEMO FALLS MN               |             
2026-02-25 | QUILLMARK OFFICE SUPPLY     | 313.56      
           | DEMO FALLS MN               |             
2026-02-26 | SQ *MARLOW SHOE CO DEMO     | 305.40      
           | FALLS MN                    |             
2026-02-28 | CORNER BASKET GROCERY DEMO  | 40.68       
           | FALLS MN                    |             
2026-02-28 | CORNER BASKET GROCERY DEMO  | 79.45       
           | FALLS MN                    |             
2026-02-28 | SALTGRASS KITCHEN DEMO      | 156.22      
           | FALLS MN                    |             
2026-02-28 | SQ *MARLOW SHOE CO DEMO     | 326.24      
           | FALLS MN                    |             
2026-03-01 | QUILLMARK OFFICE SUPPLY     | 184.36      
           | DEMO FALLS MN               |             
2026-03-01 | ROADMARK FUEL DEMO FALLS MN | 74.26       
2026-03-02 | SQ *BRIGHTLOOM HOM DEMO     | 399.75      
           | FALLS MN                    |             
2026-03-02 | HEARTH AND HARVEST FOODS    | 178.21      
           | DEMO FALLS MN               |             
2026-03-02 | KETTLEBELL ONLINE COACHING  | 29.99       
           | kettlebell.example MN       |             
2026-03-02 | PINECREST FITNESS           | 14.99       
           | WWW.PINECREST.EXAMPLE       |             
2026-03-02 | TST* LANTERN STREET DI      | 84.48       
           | #8041 MN                    |             
2026-03-03 | CORNER BASKET GROCERY DEMO  | 143.17      
           | FALLS MN                    |             
2026-03-03 | ROADMARK FUEL DEMO FALLS MN | 69.94       
2026-03-03 | PRAIRIE GAS AND GO DEMO     | 23.67       
           | FALLS MN                    |             
2026-03-04 | SQ *MARLOW SHOE CO DEMO     | 135.02      
           | FALLS MN                    |             
2026-03-04 | HEARTH AND HARVEST FOODS    | 197.06      
           | DEMO FALLS MN               |             
2026-03-04 | JUNIPER NOODLE BAR #7371 MN | 113.35      
2026-03-04 | TST* LANTERN STREET DI      | 157.38      
           | #8041 MN                    |             
2026-03-05 | CORNER BASKET GROCERY DEMO  | 44.03       
           | FALLS MN                    |             
2026-03-05 | PAYMENT - THANK YOU         | 331.98 CR   
2026-03-06 | HEARTH AND HARVEST FOODS    | 138.35      
           | DEMO FALLS MN               |             
2026-03-06 | HEARTH AND HARVEST FOODS    | 62.58       
           | DEMO FALLS MN               |             
2026-03-06 | SQ *MARLOW SHOE CO DEMO     | 150.68      
           | FALLS MN                    |             
2026-03-06 | SQ *COPPERLEAF GRILL DEMO   | 96.29       
           | FALLS MN                    |             
2026-03-07 | PRAIRIE GAS AND GO DEMO     | 97.91       
           | FALLS MN                    |             
2026-03-09 | CEDAR AND PINE OUTFITTERS   | 111.47      
           | WWW.CEDAR.EXAMPLE           |             
2026-03-11 | VOLTMERE TECH DEMO FALLS MN | 564.45      
2026-03-13 | LATE PAYMENT FEE            | 32.00       
2026-03-15 | HARBORSIDE HOME INSURANCE   | 52.10       
           | 555-0136 MN                 |

=== Document 2 of 5: Call note, 03/12/2026, Contact center ===
CALL NOTE | agent: Sam O. | caller: Jory Exampleton | March 12, 2026
- Caller verified via security questions as Jory Exampleton.
- Caller states: the rain jacket from Cedar & Pine Outfitters for 111.47 USD on 03/08/2026 arrived damaged: the seams had split. I refused it and sent it back.
- I ordered it online.
- I took photos before I sent it back.
- The courier's box was crushed on one side.
- I emailed Cedar & Pine Outfitters first, but they never replied.
- Case reference CS-2026481-746 given to the customer.
- Explained provisional credit process. Caller understood.
- Call duration 7 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 5: Letter, 03/23/2026, Cardholder ===
Jory Exampleton
6387 Placeholder Avenue
Demo Falls MN 00063

03/23/2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

After my wallet was stolen, someone used my card in store at Voltmere Tech for $564.45. I did not make this purchase.

My driver's license was in the wallet too. Please cancel the card if that has not happened already.

I need to add to my dispute. This is on my credit card.

The best way to reach me is my cell phone, any time after 5pm. I am happy to answer any questions, just let me know. Please let me know what else you need from me.

Sincerely,
Jory Exampleton

=== Document 4 of 5: Merchant reply, March 17, 2026, Cedar & Pine Outfitters ===
From: care@cedar.example
To: jexampleton@example.org
Date: March 17, 2026
Subject: Your request

Dear Jory Exampleton,

Thank you for contacting Cedar & Pine Outfitters customer care about your payment of $111.47 on March 8, 2026.
We have looked into this and agree that a refund is due.
We have agreed to refund 111.47 USD to your card. Please allow 5 to 10 business days for it to appear.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-107753

Kind regards,
Cedar & Pine Outfitters Customer Care

=== Document 5 of 5: Order confirmation, March 8, 2026, Attachment ===
Cedar & Pine Outfitters
Date: March 8, 2026
Total: USD 111.47
Order placed online
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Jory Exampleton", "source_document": 1}, "card_last4": {"value": "2401", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-03-24", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-03-12", "source_document": 2}, "case_reference": {"value": "CS-2026481-746", "source_document": 2}, "transactions": [{"transaction_date": {"value": "2026-03-08", "source_document": 2}, "posting_date": {"value": "2026-03-09", "source_document": 1}, "amount": {"value": "111.47", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "CEDAR AND PINE OUTFITTERS WWW.CEDAR.EXAMPLE", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_as_described", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "111.47", "source_document": 4}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-03-11", "source_document": 1}, "amount": {"value": "564.45", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "VOLTMERE TECH DEMO FALLS MN", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 3}, "claimed_issue": {"value": "not_recognized", "source_document": 3}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].merchant_response", "documents": [2, 4], "authoritative_document": 4, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-05", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-05-23", "notice_timely": "yes", "acknowledge_by": "2026-04-11", "resolve_by": "2026-06-10"}, {"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-05-23", "notice_timely": "yes", "acknowledge_by": "2026-04-11", "resolve_by": "2026-06-10"}]}`

## a-extract-r3train-0463 (dispute, layout statement_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 3: Statement extract, 08/17/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Sami Proxley
Card number: XXXX-XXXX-XXXX-7967
Statement date: 08/17/2026
Statement period: 07/17/2026 to 08/17/2026
All amounts in USD.

Posted     | Description                                              | Amount (USD)
-----------+----------------------------------------------------------+-------------
07/19/2026 | CORNER BASKET G NOTREALTON NC                            | 175.93      
07/19/2026 | FIELDSTONE MARKET NOTREALTON NC                          | 201.95      
07/20/2026 | ROADMARK FUEL NOTREALTON NC                              | 86.37       
07/20/2026 | PAYMENT - THANK YOU                                      | 1,216.40 CR 
07/22/2026 | ROADMARK FUEL NOTREALTON NC                              | 106.79      
07/23/2026 | PRAIRIE GAS AND GO #2348 NC                              | 21.35       
07/24/2026 | PAYPAL *KETTLEBELL ONLINE COACHING kettlebell.example NC | 17.99       
07/26/2026 | NORTHWAVE WIRELESS northwave.example NC                  | 40.00       
07/27/2026 | SP NORTHFIELD ELECTRO northfield.example NC              | 66.30       
07/27/2026 | CORNER BASKET G NOTREALTON NC                            | 167.75      
07/28/2026 | TIDEWATER APPAREL NOTREALTON NC                          | 91.69       
07/29/2026 | CEDAR AND PINE NOTREALTON NC                             | 228.52      
07/30/2026 | FIELDSTONE MARKET NOTREALTON NC                          | 67.49       
07/30/2026 | ROADMARK FUEL NOTREALTON NC                              | 105.29      
07/30/2026 | TST* HARBORVIEW BISTRO NOTREALTON NC                     | 109.88      
07/31/2026 | CORNER BASKET G NOTREALTON NC                            | 28.48       
08/02/2026 | JUNIPER NOODLE BA NOTREALTON NC                          | 140.57      
08/03/2026 | HEARTH AND HARVEST FOODS #5980 NC                        | 191.46      
08/05/2026 | ROADMARK FUEL NOTREALTON NC                              | 87.47       
08/05/2026 | TST* HARBORVIEW BISTRO NOTREALTON NC                     | 134.11      
08/05/2026 | TST* LANTERN STREET NOTREALTON NC                        | 217.95      
08/06/2026 | PAYPAL *READWISE DIGITAL MAGAZINES 555-0113 NC           | 7.99        
08/07/2026 | FERNHILL GARDEN CENTER #6427 NC                          | 95.07       
08/08/2026 | HEARTH AND HARVEST FOODS #5980 NC                        | 33.85       
08/09/2026 | CORNER BASKET G NOTREALTON NC                            | 163.48      
08/09/2026 | FIELDSTONE MARKET NOTREALTON NC                          | 53.10       
08/09/2026 | ROADMARK FUEL NOTREALTON NC                              | 49.45       
08/09/2026 | KEYSTONE AUTO INSURANCE WWW.KEYSTONE.EXAMPLE             | 86.40       
08/10/2026 | ORCHARD TABLE CAFE NOTREALTON NC                         | 86.50       
08/11/2026 | ROADMARK FUEL NOTREALTON NC                              | 107.68      
08/12/2026 | HEARTH AND HARVEST FOODS #5980 NC                        | 12.35       
08/12/2026 | FIELDSTONE MARKET NOTREALTON NC                          | 58.94       
08/13/2026 | LUMEN COACH LINES NOTREALTON NC                          | 271.01      
08/14/2026 | FERNHILL GARDEN CENTER #6427 NC                          | 395.19

=== Document 2 of 3: Web dispute form, October 7, 2026, Cardholder ===
Submitted: October 7, 2026
Name: Sami Proxley
Contact phone: (336) 555-0195
What happened: Lumen Coach Lines confirmed a refund of 271.01 USD for my purchase, but it has not appeared on my account. It still has not appeared. I already phoned you about this on September 28, 2026 but nothing has happened.
Anything else: Will the money be put back while you look into it?

=== Document 3 of 3: Branch visit note, 2026-10-14, Branch ===
BRANCH VISIT NOTE, 10/14/2026, banker Dana R.
Sami Proxley came into the branch to dispute card transactions.
Customer says: A charge from Northfield Electronics is not mine.
Customer says: My card is still in my wallet; it looks like my card details were used on a website.
Customer says: Please block the card number and send me a new card.
Customer says: I only noticed when I went through my statement.
Customer says: I have found more charges I need to dispute.
ID checked. Customer given dispute leaflet.
```

Gold: `{"cardholder_name": {"value": "Sami Proxley", "source_document": 1}, "card_last4": {"value": "7967", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-08-17", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-09-28", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-07-27", "source_document": 1}, "amount": {"value": "66.30", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SP NORTHFIELD ELECTRO northfield.example NC", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 3}, "claimed_issue": {"value": "not_recognized", "source_document": 3}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-08-13", "source_document": 1}, "amount": {"value": "271.01", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "LUMEN COACH LINES NOTREALTON NC", "source_document": 1}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "refund_not_credited", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 2}, "refund_amount": {"value": "271.01", "source_document": 2}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-10-16", "notice_timely": "yes", "acknowledge_by": "2026-10-28", "resolve_by": "2026-12-27"}, {"code": "DSP-RC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(4)", "statement_deadline": "2026-10-16", "notice_timely": "yes", "acknowledge_by": "2026-10-28", "resolve_by": "2026-12-27"}]}`

## a-extract-r3train-0461 (dispute, layout contacts_first/trans_post, noise correction, mixed_date_formats)

```text
=== Document 1 of 6: Letter, 2026-11-08, Cardholder ===
Luca Samplefield
9024 Synthetic Road
Synthfield IL 00026

November 8, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

I paid Circuitry Outlet for 283.16 USD for a monitor that never arrived. It was an online order on their website. The tracking page still says label created.

I signed up for a free trial and it turned into a paid plan without my agreement: Pinecrest Fitness Club on September 22, 2026. I never logged in after the first day. This is on my debit card.

I can be reached on my phone during the day if anything is unclear. Is there a form I need to fill in, or is this enough? The best way to reach me is my cell phone, any time after 5pm.

Sincerely,
Luca Samplefield

=== Document 2 of 6: Branch visit note, Nov 14, 2026, Branch ===
BRANCH VISIT NOTE, 2026-11-14, banker Grace L.
Walk-in: Luca Samplefield wants to dispute charges on their card.
Customer says: I am contacting you again about my dispute because nothing has changed.
Customer says: Correction to my earlier message: the Circuitry Outlet charge is 284.06 USD, not 283.16 USD.
ID checked. Customer given dispute leaflet.

=== Document 3 of 6: Letter, November 28, 2026, Cardholder ===
Luca Samplefield
9024 Synthetic Road
Synthfield IL 00026

November 28, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

Following up as promised.

I need this money back before my next bill is due. I am traveling for work next week but can be reached by email. I would rather sort this out by email if possible.

Sincerely,
Luca Samplefield

=== Document 4 of 6: Statement extract, 10/14/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Luca Samplefield
Card number: XXXX-XXXX-XXXX-0092
Statement date: 10/14/2026
Statement period: 09/14/2026 to 10/14/2026
All amounts in USD.

Trans date | Post date  | Description                             | Amount (USD)
-----------+------------+-----------------------------------------+-------------
09/15/2026 | 09/16/2026 | TST* COPPERLEAF GRILL #2781 IL          | 238.35      
09/15/2026 | 09/17/2026 | CIRCUITRY OUTLET 555-0141 IL            | 284.06      
09/16/2026 | 09/18/2026 | TST* COPPERLEAF GRILL #2781 IL          | 192.62      
09/17/2026 | 09/18/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 173.16      
09/17/2026 | 09/18/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 60.28       
09/18/2026 | 09/19/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 107.45      
09/18/2026 | 09/20/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 186.68      
09/19/2026 | 09/20/2026 | TST* COPPERLEAF GRILL #2781 IL          | 82.01       
09/20/2026 | 09/20/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 49.15       
09/20/2026 | 09/20/2026 | TST* COPPERLEAF GRILL #2781 IL          | 211.74      
09/19/2026 | 09/21/2026 | CEDAR AND PINE OUTFITTERS SYNTHFIELD IL | 269.01      
09/21/2026 | 09/23/2026 | CORNER BASKET G SYNTHFIELD IL           | 204.89      
09/21/2026 | 09/23/2026 | ROADMARK FUEL SYNTHFIELD IL             | 109.24      
09/22/2026 | 09/23/2026 | PINECREST FITNESS 555-0181 IL           | 14.99       
09/22/2026 | 09/24/2026 | CORNER BASKET G SYNTHFIELD IL           | 58.79       
09/22/2026 | 09/24/2026 | ROADMARK FUEL SYNTHFIELD IL             | 52.46       
09/23/2026 | 09/24/2026 | TST* LANTERN STREET DINER SYNTHFIELD IL | 53.85       
09/23/2026 | 09/25/2026 | ROADMARK FUEL SYNTHFIELD IL             | 109.53      
09/26/2026 | 09/26/2026 | CORNER BASKET G SYNTHFIELD IL           | 211.53      
09/26/2026 | 09/28/2026 | CORNER BASKET G SYNTHFIELD IL           | 123.74      
09/26/2026 | 09/28/2026 | JUNIPER NOODLE BAR #8740 IL             | 216.52      
09/27/2026 | 09/28/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 35.82       
09/27/2026 | 09/29/2026 | NORTHWAVE WIRELESS northwave.example IL | 50.00       
09/29/2026 | 09/29/2026 | FERNHILL GARDEN CE SYNTHFIELD IL        | 233.40      
09/29/2026 | 09/30/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 160.21      
10/01/2026 | 10/01/2026 | SALTGRASS KITCHEN SYNTHFIELD IL         | 82.77       
10/01/2026 | 10/02/2026 | BRIGHTCELL MOB WWW.BRIGHTCELL.EXAMPLE   | 55.00       
10/02/2026 | 10/03/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 70.04       
10/04/2026 | 10/05/2026 | CORNER BASKET G SYNTHFIELD IL           | 214.67      
10/05/2026 | 10/05/2026 | FIELDSTONE MARKET SYNTHFIELD IL         | 34.05       
10/04/2026 | 10/06/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 206.24      
10/06/2026 | 10/06/2026 | CORNER BASKET G SYNTHFIELD IL           | 88.98       
10/06/2026 | 10/06/2026 | CORNER BASKET G SYNTHFIELD IL           | 200.45      
10/05/2026 | 10/07/2026 | TST* ORCHARD TABLE CAFE SYNTHFIELD IL   | 199.37      
10/07/2026 | 10/07/2026 | HARBORVIEW BIS SYNTHFIELD IL            | 43.86       
10/07/2026 | 10/07/2026 | QUILLMARK OFFICE SUPPLY SYNTHFIELD IL   | 273.04      
10/08/2026 | 10/08/2026 | HARBORVIEW BIS SYNTHFIELD IL            | 185.02      
10/07/2026 | 10/09/2026 | ROADMARK FUEL SYNTHFIELD IL             | 88.62       
10/08/2026 | 10/09/2026 | ROADMARK FUEL SYNTHFIELD IL             | 97.01       
10/08/2026 | 10/10/2026 | HARBORVIEW BIS SYNTHFIELD IL            | 89.36       
10/08/2026 | 10/10/2026 | HEARTH AND HARVEST FOODS SYNTHFIELD IL  | 60.16       
10/08/2026 | 10/10/2026 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 23.47       
10/10/2026 | 10/10/2026 | JUNIPER NOODLE BAR #8740 IL             | 157.57      
10/10/2026 | 10/10/2026 | JUNIPER NOODLE BAR #8740 IL             | 217.78      
10/11/2026 | 10/11/2026 | CORNER BASKET G SYNTHFIELD IL           | 84.78       
10/10/2026 | 10/12/2026 | QUILLMARK OFFICE SUPPLY SYNTHFIELD IL   | 151.20      
10/11/2026 | 10/12/2026 | ROADMARK FUEL SYNTHFIELD IL             | 39.81       
10/14/2026 | 10/14/2026 | MONTHLY MAINTENANCE FEE                 | 5.00

=== Document 5 of 6: Merchant reply, November 13, 2026, Pinecrest Fitness Club ===
From: care@pinecrest.example
To: luca.samplefield@example.com
Date: November 13, 2026
Subject: Your request

Dear Luca Samplefield,

Thank you for contacting Pinecrest Fitness Club customer care about your payment of $14.99 on Sep 22, 2026.
After review we can offer a partial refund.
We have agreed to refund USD 7.00 to your card. The refund was processed today.
Please quote your order reference if you contact us again.

Order reference: ORD-437652

Kind regards,
Pinecrest Fitness Club Customer Care

=== Document 6 of 6: Bank acknowledgement letter, November 9, 2026, First Example Bank ===
Dear Luca Samplefield,

We have received your dispute and are looking into it.
Your case reference is CS-2026938-768.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Luca Samplefield", "source_document": 4}, "card_last4": {"value": "0092", "source_document": 4}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-10-14", "source_document": 4}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "letter", "source_document": 1}, "notice_date": {"value": "2026-11-08", "source_document": 1}, "case_reference": {"value": "CS-2026938-768", "source_document": 6}, "transactions": [{"transaction_date": {"value": "2026-09-15", "source_document": 4}, "posting_date": {"value": "2026-09-17", "source_document": 4}, "amount": {"value": "284.06", "source_document": 4}, "currency": {"value": "USD", "source_document": 4}, "merchant_as_on_statement": {"value": "CIRCUITRY OUTLET 555-0141 IL", "source_document": 4}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-09-22", "source_document": 4}, "posting_date": {"value": "2026-09-23", "source_document": 4}, "amount": {"value": "14.99", "source_document": 4}, "currency": {"value": "USD", "source_document": 4}, "merchant_as_on_statement": {"value": "PINECREST FITNESS 555-0181 IL", "source_document": 4}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 5}, "refund_amount": {"value": "7.00", "source_document": 5}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 4], "authoritative_document": 4, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-07", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-0175 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 5: Branch visit note, February 21, 2026, Branch ===
BRANCH VISIT NOTE, 02/21/2026, banker Grace L.
Customer Xia Mockridge attended the branch to raise a card dispute.
Customer says: I paid Evergreen Event Tickets for a booking that never happened.
Customer says: The event was cancelled and I have had no refund for the tickets.
Customer says: I booked on their website.
Customer says: The booking reference was BK-956146.
Customer says: I do not recognize the charge from Meridian Car Rental for $902.75.
Customer says: The card has not left my possession, so someone must have used my details to buy online.
Customer says: I only noticed when I went through my statement.
Customer says: Please block the card number and send me a new card.
Account opened December 6, 2019.
Case reference CS-2026175-958 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 5: Call note, February 27, 2026, Contact center ===
CALL NOTE | agent: Dana R. | caller: Xia Mockridge | 02/27/2026
- Caller verified via security questions as Xia Mockridge.
- Caller states: I paid Meridian Car Rental for $267.40 for a booking that never happened.
- There was no car for me at the desk when I arrived.
- The booking reference was BK-796004.
- I paid Marlow Shoe Co for $88.20 once, yet the same charge shows twice on my account. Please remove the duplicate.
- I ordered it online.
- I only authorized one payment.
- A charge from Pixelgrove Store on 01/25/2026 is not mine.
- Nobody else has the card, so these must be online orders. I can only think the number was taken in a data breach.
- I had never heard of Pixelgrove Store until I saw the charge.
- I have found more charges I need to dispute.
- This is on my credit card.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 13 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 5: Statement extract, 01/31/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Xia Mockridge
Card number: XXXX-XXXX-XXXX-8706
Statement date: 01/31/2026
Statement period: 01/01/2026 to 01/31/2026
All amounts in USD.

Posted     | Description                  | Amount (USD)
-----------+------------------------------+-------------
01/03/2026 | FIELDSTONE MARKET MOCKBURG   | 27.82       
           | PA                           |             
01/04/2026 | FERNHILL GARDEN CENTER       | 338.08      
           | MOCKBURG PA                  |             
01/04/2026 | ROADMARK FUEL MOCKBURG PA    | 20.11       
01/05/2026 | COPPERLEAF GRILL MOCKBURG PA | 111.10      
01/05/2026 | HEARTH AND HARVEST FOODS     | 199.40      
           | MOCKBURG PA                  |             
01/06/2026 | COPPERLEAF GRILL MOCKBURG PA | 199.73      
01/06/2026 | FIBERWAVE BROADBA            | 54.99       
           | WWW.FIBERWAVE.EXAMPLE        |             
01/07/2026 | COPPERLEAF GRILL MOCKBURG PA | 231.54      
01/07/2026 | FIELDSTONE MARKET MOCKBURG   | 216.42      
           | PA                           |             
01/07/2026 | SQ *SALTGRASS KITCH          | 72.84       
           | MOCKBURG PA                  |             
01/08/2026 | HEARTH AND HARVEST FOODS     | 51.45       
           | MOCKBURG PA                  |             
01/09/2026 | KETTLEBELL ONLINE COACHING   | 29.99       
           | 555-0162 PA                  |             
01/11/2026 | CORNER BASKET GROCERY        | 218.67      
           | MOCKBURG PA                  |             
01/12/2026 | PRAIRIE GAS AND GO #4515 PA  | 65.17       
01/12/2026 | PRAIRIE GAS AND GO #4515 PA  | 85.79       
01/12/2026 | SQ *SALTGRASS KITCH          | 121.34      
           | MOCKBURG PA                  |             
01/12/2026 | EVERGREEN EVENT TICKETS      | 1,020.84    
           | evergreen.example PA         |             
01/13/2026 | CORNER BASKET GROCERY        | 59.54       
           | MOCKBURG PA                  |             
01/13/2026 | ORCHARD TABLE CAFE MOCKBURG  | 173.87      
           | PA                           |             
01/13/2026 | HEARTH AND HARVEST FOODS     | 202.96      
           | MOCKBURG PA                  |             
01/14/2026 | PRAIRIE GAS AND GO #4515 PA  | 97.21       
01/14/2026 | SQ *LANTERN STREET DINER     | 94.24       
           | #1054 PA                     |             
01/15/2026 | CORNER BASKET GROCERY        | 133.08      
           | MOCKBURG PA                  |             
01/16/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 187.12      
           | #4060 PA                     |             
01/17/2026 | HEARTH AND HARVEST FOODS     | 40.82       
           | MOCKBURG PA                  |             
01/17/2026 | FIELDSTONE MARKET MOCKBURG   | 114.52      
           | PA                           |             
01/18/2026 | CEDAR AND PINE OUTFITTERS    | 310.77      
           | MOCKBURG PA                  |             
01/18/2026 | HEARTH AND HARVEST FOODS     | 130.67      
           | MOCKBURG PA                  |             
01/19/2026 | COPPERLEAF GRILL MOCKBURG PA | 105.71      
01/19/2026 | HARBORSIDE HOME INSURANCE    | 52.10       
           | 555-0102 PA                  |             
01/19/2026 | SQ *BRIGHTLOOM HOME GOODS    | 199.44      
           | #2380 PA                     |             
01/20/2026 | MERIDIAN CAR RENTA MOCKBURG  | 267.40      
           | PA                           |             
01/20/2026 | MARLOW SHOE CO               | 88.20       
           | marlow.example PA            |             
01/20/2026 | PAYMENT - THANK YOU          | 799.06 CR   
01/21/2026 | MARLOW SHOE CO               | 88.20       
           | marlow.example PA            |             
01/21/2026 | HARBORVIEW BISTRO MOCKBURG   | 174.39      
           | PA                           |             
01/22/2026 | FIELDSTONE MARKET MOCKBURG   | 94.12       
           | PA                           |             
01/22/2026 | PRAIRIE GAS AND GO #4515 PA  | 78.45       
01/22/2026 | SQ *BRIGHTLOOM HOME GOODS    | 37.13       
           | #2380 PA                     |             
01/24/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 80.01       
           | #4060 PA                     |             
01/24/2026 | CORNER BASKET GROCERY        | 47.72       
           | MOCKBURG PA                  |             
01/26/2026 | SQ *BRIGHTLOOM HOME GOODS    | 44.77       
           | #2380 PA                     |             
01/26/2026 | MERIDIAN CAR RENTA MOCKBURG  | 902.75      
           | PA                           |             
01/26/2026 | FIELDSTONE MARKET MOCKBURG   | 41.29       
           | PA                           |             
01/26/2026 | ROADMARK FUEL MOCKBURG PA    | 81.88       
01/26/2026 | PIXELGROVE STORE 555-0185 PA | 905.00      
01/27/2026 | JUNIPER NOODLE BAR MOCKBURG  | 170.62      
           | PA                           |             
01/27/2026 | CORNER BASKET GROCERY        | 18.74       
           | MOCKBURG PA                  |             
01/28/2026 | SQ *SALTGRASS KITCH          | 235.22      
           | MOCKBURG PA                  |             
01/28/2026 | FIELDSTONE MARKET MOCKBURG   | 184.30      
           | PA                           |             
01/29/2026 | CORNER BASKET GROCERY        | 214.36      
           | MOCKBURG PA                  |             
01/30/2026 | FIELDSTONE MARKET MOCKBURG   | 193.94      
           | PA                           |             
01/30/2026 | ROADMARK FUEL MOCKBURG PA    | 93.43

=== Document 4 of 5: Merchant reply, February 27, 2026, Evergreen Event Tickets ===
From: care@evergreen.example
To: xia28@example.com
Date: February 27, 2026
Subject: Your request

Dear Xia Mockridge,

Thank you for contacting Evergreen Event Tickets customer care about your payment of $1,020.84 on Jan 12, 2026.
We are sorry for the trouble this has caused.
We have agreed to refund $1,020.84 to your card.
Please quote your order reference if you contact us again.

Order reference: ORD-831979

Kind regards,
Evergreen Event Tickets Customer Care

=== Document 5 of 5: Card status screen, February 22, 2026, Attachment ===
Card XXXX-XXXX-XXXX-8706 status: BLOCKED
Block reason: suspected fraud
Blocked on: 2026-02-21
Replacement card ordered.
```

Gold: `{"cardholder_name": {"value": "Xia Mockridge", "source_document": 3}, "card_last4": {"value": "8706", "source_document": 3}, "card_rail": {"value": "credit", "source_document": 2}, "statement_date": {"value": "2026-01-31", "source_document": 3}, "account_opening_date": {"value": "2019-12-06", "source_document": 1}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-02-21", "source_document": 1}, "case_reference": {"value": "CS-2026175-958", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-01-12", "source_document": 4}, "posting_date": {"value": "2026-01-12", "source_document": 3}, "amount": {"value": "1020.84", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "EVERGREEN EVENT TICKETS evergreen.example PA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "1020.84", "source_document": 4}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-01-20", "source_document": 3}, "amount": {"value": "267.40", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "MERIDIAN CAR RENTA MOCKBURG PA", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-01-21", "source_document": 3}, "amount": {"value": "88.20", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "MARLOW SHOE CO marlow.example PA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "duplicate", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-01-26", "source_document": 3}, "amount": {"value": "902.75", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "MERIDIAN CAR RENTA MOCKBURG PA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-01-25", "source_document": 2}, "posting_date": {"value": "2026-01-26", "source_document": 3}, "amount": {"value": "905.00", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PIXELGROVE STORE 555-0185 PA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-04-01", "notice_timely": "yes", "acknowledge_by": "2026-03-23", "resolve_by": "2026-05-22"}, {"code": "DSP-GS-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-04-01", "notice_timely": "yes", "acknowledge_by": "2026-03-23", "resolve_by": "2026-05-22"}, {"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-04-01", "notice_timely": "yes", "acknowledge_by": "2026-03-23", "resolve_by": "2026-05-22"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-04-01", "notice_timely": "yes", "acknowledge_by": "2026-03-23", "resolve_by": "2026-05-22"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-04-01", "notice_timely": "yes", "acknowledge_by": "2026-03-23", "resolve_by": "2026-05-22"}]}`
