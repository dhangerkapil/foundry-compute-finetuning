# Review sample, round 3 (generator 1.4.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 5. Verdicts are in data/REVIEW.md.

## a-extract-r3val-0208 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 4: Branch visit note, 08/18/2026, Branch ===
BRANCH VISIT NOTE, 18 Aug 2026, banker Marcus T.
Customer Xia Fakenham-Lowe visited the branch and asked to dispute card transactions.
Customer says: There is a charge from Fernhill Garden Centre for 276.45 USD that I did not make.
Customer says: I still have my card, so someone must have used the card number online.
Customer says: Please block the card number and send me a new card.
Customer says: This is on my debit card.
Case reference CS-2026744-385 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 4: Chat transcript, 09/01/2026, Contact centre ===
Chat transcript (September 1, 2026)
Pre-chat: customer authenticated in the app. Topic: Dispute a card transaction.
(17:01) Grace: Hi Xia, I'm Grace. What can I help you with today?
(17:02) Xia: hi, it's about my existing dispute
(17:03) Grace: You're already verified through the app. Can you give me the details of the charges, the merchant and what happened?
(17:04) Xia: There are charges from Fernhill Garden Centre for $172.55 on July 7, 2026 and Skyreach Air (three charges, one of them $1,362.04 on July 14, 2026) that I did not make.
(17:05) Xia: I still have my card, so someone must have used the card number online.
(17:07) Xia: I have not shared my card details with anyone and I have not lost my card.
(17:08) Grace: Thanks. Anything else?
(17:09) Xia: I have found more charges I need to dispute.
(17:10) Xia: This is on my debit card.
(17:12) Xia: If you need me to fill in a form, please send it to me.
(17:14) Xia: This has caused me a lot of stress and I would like it resolved.
(17:16) Grace: I have raised a dispute for you. You will get an update by email.

=== Document 3 of 4: Transaction history export, 2026-08-08, Card system ===
Online transaction history (export) - Debit Mastercard
Cardholder: Xia Fakenham-Lowe
Card number: XXXX-XXXX-XXXX-3244
Showing transactions 2026-07-01 to 2026-07-31. Printed 2026-08-08.
All amounts in USD.

Trans date | Post date  | Description                                  | Amount (USD)
-----------+------------+----------------------------------------------+-------------
2026-07-03 | 2026-07-03 | TST* LANTERN STREET DINER SAMPLETON OH       | 199.55      
2026-07-03 | 2026-07-05 | SQ *ORCHARD TABLE SAMPLETON OH               | 126.99      
2026-07-04 | 2026-07-05 | HEARTH AND HARVEST FOODS SAMPLETON OH        | 141.35      
2026-07-04 | 2026-07-05 | ROADMARK FUEL #1047 OH                       | 49.45       
2026-07-06 | 2026-07-06 | COPPERLEAF GRILL SAMPLETON OH                | 71.12       
2026-07-05 | 2026-07-07 | HARBOURSIDE HOME INSURANCE SAMPLETON OH      | 52.10       
2026-07-07 | 2026-07-07 | HEARTH AND HARVEST FOODS SAMPLETON OH        | 29.45       
2026-07-07 | 2026-07-07 | PRAIRIE GAS AN SAMPLETON OH                  | 106.33      
2026-07-07 | 2026-07-07 | FERNHILL GARDEN C 555-0195 OH                | 172.55      
2026-07-06 | 2026-07-08 | HEARTH AND HARVEST FOODS SAMPLETON OH        | 193.68      
2026-07-07 | 2026-07-08 | FIELDSTONE MARKET #5444 OH                   | 172.91      
2026-07-07 | 2026-07-09 | SQ *BRIGHTLOOM HOME GOODS SAMPLETON OH       | 169.57      
2026-07-08 | 2026-07-09 | COPPERLEAF GRILL SAMPLETON OH                | 137.54      
2026-07-09 | 2026-07-10 | FIELDSTONE MARKET #5444 OH                   | 172.49      
2026-07-11 | 2026-07-12 | QUILLMARK OFFICE S #4473 OH                  | 201.47      
2026-07-12 | 2026-07-12 | PAYPAL *READWISE DIGITAL readwise.example OH | 7.99        
2026-07-11 | 2026-07-13 | SKYREACH AIR skyreach.example OH             | 546.73      
2026-07-13 | 2026-07-15 | SQ *MARLOW SHOE CO SAMPLETON OH              | 337.89      
2026-07-14 | 2026-07-15 | SKYREACH AIR skyreach.example OH             | 1,362.04    
2026-07-13 | 2026-07-16 | SKYREACH AIR skyreach.example OH             | 166.74      
2026-07-15 | 2026-07-16 | PRAIRIE GAS AN SAMPLETON OH                  | 93.37       
2026-07-17 | 2026-07-18 | PRAIRIE GAS AN SAMPLETON OH                  | 25.01       
2026-07-17 | 2026-07-18 | SQ *ORCHARD TABLE SAMPLETON OH               | 133.99      
2026-07-17 | 2026-07-19 | FIELDSTONE MARKET #5444 OH                   | 27.80       
2026-07-18 | 2026-07-19 | TST* SALTGRASS KITCHEN #3641 OH              | 139.53      
2026-07-16 | 2026-07-20 | FERNHILL GARDEN C 555-0195 OH                | 276.45      
2026-07-19 | 2026-07-21 | HEARTH AND HARVEST FOODS SAMPLETON OH        | 49.77       
2026-07-22 | 2026-07-23 | SQ *BRIGHTLOOM HOME GOODS SAMPLETON OH       | 143.79      
2026-07-23 | 2026-07-24 | FIELDSTONE MARKET #5444 OH                   | 108.02      
2026-07-24 | 2026-07-24 | FIELDSTONE MARKET #5444 OH                   | 134.87      
2026-07-23 | 2026-07-25 | COPPERLEAF GRILL SAMPLETON OH                | 239.74      
2026-07-23 | 2026-07-25 | SQ *CEDAR AND PINE OUTFITTERS SAMPLETON OH   | 317.26      
2026-07-26 | 2026-07-27 | HEARTH AND HARVEST FOODS SAMPLETON OH        | 40.06       
2026-07-27 | 2026-07-29 | HARBORVIEW BIST #3604 OH                     | 89.20       
2026-07-28 | 2026-07-30 | FIELDSTONE MARKET #5444 OH                   | 213.37      
2026-07-28 | 2026-07-30 | QUILLMARK OFFICE S #4473 OH                  | 415.29

=== Document 4 of 4: Bank letter, 23 Aug 2026, First Example Bank ===
Dear Xia Fakenham-Lowe,

We have received your dispute and are investigating it.
Your case reference is CS-2026744-385.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Xia Fakenham-Lowe", "source_document": 3}, "card_last4": {"value": "3244", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "UNKNOWN", "source_document": null}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-08-18", "source_document": 1}, "case_reference": {"value": "CS-2026744-385", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-07-07", "source_document": 3}, "posting_date": {"value": "2026-07-07", "source_document": 3}, "amount": {"value": "172.55", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "FERNHILL GARDEN C 555-0195 OH", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-11", "source_document": 3}, "posting_date": {"value": "2026-07-13", "source_document": 3}, "amount": {"value": "546.73", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SKYREACH AIR skyreach.example OH", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-14", "source_document": 3}, "posting_date": {"value": "2026-07-15", "source_document": 3}, "amount": {"value": "1362.04", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SKYREACH AIR skyreach.example OH", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-13", "source_document": 3}, "posting_date": {"value": "2026-07-16", "source_document": 3}, "amount": {"value": "166.74", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SKYREACH AIR skyreach.example OH", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-16", "source_document": 3}, "posting_date": {"value": "2026-07-20", "source_document": 3}, "amount": {"value": "276.45", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "FERNHILL GARDEN C 555-0195 OH", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-01", "resolve_by": "2026-10-02"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-01", "resolve_by": "2026-10-02"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-01", "resolve_by": "2026-10-02"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-01", "resolve_by": "2026-10-02"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-01", "resolve_by": "2026-10-02"}]}`

## a-extract-r3train-0877 (settlement, layout kv, noise mixed_date_formats)

```text
=== Document 1 of 3: Settlement instruction summary, 2026-08-10, Settlement system export ===
Our reference: SI64568504
Instruction status: LIVE
Executing broker: Placeholt Execution
Settlement type: DVP
ISIN: ZZEGJUXM5WD7
Security: FICTOR MINING COM
Quantity: 52000 UNITS
Settlement amount: 5,726,240.00
Currency: EUR
Trade date: 10 Aug 2026
Intended settlement date: 12 Aug 2026
Safekeeping account: 26594679
Counterparty receiving agent: MRAQZZC1
Place of settlement (PSET): ICSDZZB1XXX
Our custodian: Custodian Bank Example
Front office trade ID: OMS-6848146
Book: MULTI-ASSET-03
Instruction entered by: JB98
Matching: Required (CSD matching)

=== Document 2 of 3: sese.024-style status advice, 10.08.2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST7098159312</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-10T23:44:01Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI64568504</AcctOwnrTxId><AcctSvcrTxId>CST7098159312</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZEGJUXM5WD7</ISIN></FinInstrmId>
   <SttlmQty><Unit>52000</Unit></SttlmQty>
   <SttlmDt>2026-08-12</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 3: MT548-style status advice, 12 Aug 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-08-12 07:29:12 UTC
{1:F01TMTRZZU8XXXX0000000000}{2:O548NTSLZZJ9XXXXN}{4:
:16R:GENL
:20C::SEME//CST6931238370
:23G:INST
:16R:LINK
:20C::RELA//SI64568504
:16S:LINK
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZEGJUXM5WD7
:36B::SETT//UNIT/52000,
:98A::SETT//20260812
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "SI64568504", "source_document": 1}, "safekeeping_account": {"value": "26594679", "source_document": 1}, "isin": {"value": "ZZEGJUXM5WD7", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "52000", "source_document": 1}, "settlement_amount": {"value": "5726240.00", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-08-10", "source_document": 1}, "intended_settlement_date": {"value": "2026-08-12", "source_document": 1}, "counterparty_bic": {"value": "MRAQZZC1", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-08-10T23:44:01", "source_document": 2}, {"status": "settled", "reason_codes": [], "timestamp": "2026-08-12T07:29:12", "source_document": 3}], "latest_status": {"value": "settled", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0959 (dispute, layout statement_first/post_trans_ref, noise forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Statement extract, 2026-08-13, Card system ===
Statement extract - Visa Debit
Cardholder: Pia Templeby
Card number: XXXX-XXXX-XXXX-9269
Statement date: 2026-08-13
Statement period: 2026-07-15 to 2026-08-13
All amounts in USD.

Posted     | Trans      | Reference  | Description                                | Amount (USD)
-----------+------------+------------+--------------------------------------------+-------------
2026-07-17 | 2026-07-16 | 9076393516 | CORNER BASKET GRO SAMPLETON OH             | 103.19      
2026-07-17 | 2026-07-16 | 8270950708 | CORNER BASKET GRO SAMPLETON OH             | 35.01       
2026-07-19 | 2026-07-18 | 8965816152 | HARBOURSIDE HOME INSURANCE 555-0164 OH     | 61.80       
2026-07-20 | 2026-07-18 | 9177545254 | SQ *CEDAR AND PINE OUTFITTERS SAMPLETON OH | 301.85      
2026-07-21 | 2026-07-20 | 5545186832 | HEARTH AND HARVES SAMPLETON OH             | 110.32      
2026-07-22 | 2026-07-22 | 9495353438 | QUILLMARK OFFIC SAMPLETON OH               | 67.00       
2026-07-22 | 2026-07-22 | 3126119103 | TST* JUNIPER NOODLE BAR #2155 OH           | 128.45      
2026-07-23 | 2026-07-20 | 8825996346 | SP NORTHFIELD ELECTR northfield.example OH | 750.16      
2026-07-23 | 2026-07-22 | 2848156666 | PAYPAL *TIDEWATER APPAREL SAMPLETON OH     | 50.87       
2026-07-24 | 2026-07-23 | 4211556713 | CORNER BASKET GRO SAMPLETON OH             | 81.85       
2026-07-24 | 2026-07-24 | 1313502205 | CORNER BASKET GRO SAMPLETON OH             | 55.40       
2026-07-24 | 2026-07-24 | 8391613078 | PRAIRIE GAS AND GO #5111 OH                | 22.35       
2026-07-25 | 2026-07-23 | 6192791633 | PRAIRIE GAS AND GO #5111 OH                | 75.58       
2026-07-25 | 2026-07-24 | 2934148627 | HEARTH AND HARVES SAMPLETON OH             | 204.40      
2026-07-26 | 2026-07-24 | 7747580682 | SQ *FERNHILL GARDEN CENTRE #7335 OH        | 74.13       
2026-07-28 | 2026-07-26 | 9884201573 | TST* SALTGRASS KITCHEN SAMPLETON OH        | 30.31       
2026-07-28 | 2026-07-27 | 5767508922 | CORNER BASKET GRO SAMPLETON OH             | 155.45      
2026-07-29 | 2026-07-29 | 4991342260 | CORNER BASKET GRO SAMPLETON OH             | 141.72      
2026-07-30 | 2026-07-28 | 9644274217 | HEARTH AND HARVES SAMPLETON OH             | 46.92       
2026-07-30 | 2026-07-29 | 1387966580 | ROADMARK FUEL #6919 OH                     | 78.43       
2026-07-31 | 2026-07-31 | 3797914280 | PRAIRIE GAS AND GO #5111 OH                | 27.47       
2026-08-01 | 2026-07-30 | 6302666335 | SQ *LANTERN STREET DINER SAMPLETON OH      | 153.47      
2026-08-02 | 2026-07-31 | 4527032961 | FIELDSTONE MAR #5653 OH                    | 209.94      
2026-08-02 | 2026-07-31 | 9606632949 | QUILLMARK OFFIC SAMPLETON OH               | 367.50      
2026-08-02 | 2026-08-01 | 3673698839 | CORNER BASKET GRO SAMPLETON OH             | 189.41      
2026-08-02 | 2026-08-01 | 2729378003 | CORNER BASKET GRO SAMPLETON OH             | 165.32      
2026-08-02 | 2026-08-02 | 2885967331 | FIELDSTONE MAR #5653 OH                    | 219.32      
2026-08-03 | 2026-08-01 | 3977378356 | CORNER BASKET GRO SAMPLETON OH             | 82.62       
2026-08-03 | 2026-08-01 | 1260166779 | FIBREWAVE BROADBAND SAMPLETON OH           | 39.99       
2026-08-03 | 2026-08-02 | 3456668685 | HEARTH AND HARVES SAMPLETON OH             | 61.75       
2026-08-03 | 2026-08-02 | 5160769183 | SQ *CEDAR AND PINE OUTFITTERS SAMPLETON OH | 212.10      
2026-08-04 | 2026-08-03 | 5416290231 | PAYPAL *READWISE DIGITAL SAMPLETON OH      | 22.99       
2026-08-05 | 2026-08-04 | 5373906820 | PAYPAL *CEDARLINE STREA 555-0162 OH        | 9.99        
2026-08-05 | 2026-08-04 | 5225320482 | SQ *FERNHILL GARDEN CENTRE #7335 OH        | 153.45      
2026-08-07 | 2026-08-06 | 4252662331 | CORNER BASKET GRO SAMPLETON OH             | 68.60       
2026-08-07 | 2026-08-06 | 4261716924 | SQ *ORCHARD TABLE CAFE SAMPLETON OH        | 228.91      
2026-08-07 | 2026-08-07 | 1644346124 | CORNER BASKET GRO SAMPLETON OH             | 121.75      
2026-08-08 | 2026-08-07 | 6198624096 | FIELDSTONE MAR #5653 OH                    | 110.58      
2026-08-10 | 2026-08-08 | 9907403847 | BRIGHTCELL MOBILE SAMPLETON OH             | 55.00       
2026-08-10 | 2026-08-10 | 8372018037 | CORNER BASKET GRO SAMPLETON OH             | 158.25      
2026-08-11 | 2026-08-10 | 2610801668 | HEARTH AND HARVES SAMPLETON OH             | 100.29

=== Document 2 of 5: Secure app message, 4 Sep 2026, Cardholder ===
Secure message from Pia Templeby via mobile app, 09/04/2026
Topic: Dispute a transaction

The laptop I bought from Northfield Electronics for $750.16 never turned up. I ordered it online. The tracking page still says label created. The order number was ORD-291550 and delivery was promised within a week. My teenage son used my card on their website without my permission to pay Tidewater Apparel. I did not authorise it. He has admitted it and I have taken the card back. I would appreciate it if someone could look into this quickly.

=== Document 3 of 5: Merchant reply, 27 Aug 2026, Northfield Electronics ===
Please see the customer's email below.

---------- Forwarded message ----------
From: Pia Templeby <pia25@example.net>
Date: 2026-08-28

> From: care@northfield.example
> To: pia25@example.net
> Date: 27 Aug 2026
> Subject: Your request
>
> Dear Pia Templeby,
>
> Thank you for contacting Northfield Electronics customer care about your payment of USD 750.16 on 2026-07-20.
> We have reviewed your request and must decline it under our terms.
> Our records show the order was processed in line with the terms you accepted at checkout.
> If you have any further questions, reply to this email and keep the order reference in the subject line.
>
> Order reference: ORD-318425
>
> Kind regards,
> Northfield Electronics Customer Care

=== Document 4 of 5: Merchant reply, 2026-08-29, Northfield Electronics ===
Forwarding for the case file.

---------- Forwarded message ----------
From: Pia Templeby <pia25@example.net>
Date: 2026-08-30

> From: care@northfield.example
> To: pia25@example.net
> Date: 2026-08-29
> Subject: Your request
>
> Dear Pia Templeby,
>
> Thank you for contacting Northfield Electronics customer care about your payment of $750.16 on 07/20/2026.
> This email replaces our message of 27 Aug 2026.
> After review, we are unable to offer a refund for this purchase.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-318425
>
> Kind regards,
> Northfield Electronics Customer Care

=== Document 5 of 5: Order confirmation, 07/20/2026, Attachment ===
Northfield Electronics
Date: 07/20/2026
Total: $750.16
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Pia Templeby", "source_document": 1}, "card_last4": {"value": "9269", "source_document": 1}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-08-13", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "mobile_app", "source_document": 2}, "notice_date": {"value": "2026-09-04", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-07-20", "source_document": 1}, "posting_date": {"value": "2026-07-23", "source_document": 1}, "amount": {"value": "750.16", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SP NORTHFIELD ELECTR northfield.example OH", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_received", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 4}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-22", "source_document": 1}, "posting_date": {"value": "2026-07-23", "source_document": 1}, "amount": {"value": "50.87", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "PAYPAL *TIDEWATER APPAREL SAMPLETON OH", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "other", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-05", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-12", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-21", "resolve_by": "2026-10-19"}]}`

## a-extract-r3val-0271 (dispute, layout statement_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 6: Statement extract, 2026-09-05, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Arlo Samplefield
Card number: XXXX-XXXX-XXXX-9236
Statement date: 2026-09-05
Statement period: 2026-08-07 to 2026-09-05
All amounts in USD.

Posted     | Description                             | Amount (USD)
-----------+-----------------------------------------+-------------
2026-08-10 | HEARTH AND HARVEST FOODS #1719 PA       | 28.92       
2026-08-10 | CORNER BASKET MOCKBURG PA               | 34.82       
2026-08-12 | HEARTH AND HARVEST FOODS #1719 PA       | 131.00      
2026-08-13 | SQ *COPPERLEAF GRILL MOCKBURG PA        | 176.07      
2026-08-13 | PRAIRIE GAS AND GO MOCKBURG PA          | 70.47       
2026-08-13 | FIELDSTONE MARKET MOCKBURG PA           | 189.62      
2026-08-14 | BRIGHTWIRE AUDIO MOCKBURG PA            | 478.07      
2026-08-15 | HEARTH AND HARVEST FOODS #1719 PA       | 58.43       
2026-08-16 | FIELDSTONE MARKET MOCKBURG PA           | 143.06      
2026-08-17 | HARBORVIEW BISTRO MOCKBURG PA           | 99.77       
2026-08-17 | HEARTH AND HARVEST FOODS #1719 PA       | 90.63       
2026-08-18 | FIELDSTONE MARKET MOCKBURG PA           | 36.29       
2026-08-18 | MARLOW SHOE CO MOCKBURG PA              | 287.08      
2026-08-19 | PAYMENT - THANK YOU                     | 627.39 CR   
2026-08-20 | HEARTH AND HARVEST FOODS #1719 PA       | 78.08       
2026-08-21 | SQ *BRIGHTLOOM HOME GOODS MOCKBURG PA   | 177.41      
2026-08-21 | ROADMARK FUEL MOCKBURG PA               | 36.74       
2026-08-22 | CLOUDNEST STORAGE MOCKBURG PA           | 12.99       
2026-08-22 | HARBORVIEW BISTRO MOCKBURG PA           | 95.27       
2026-08-24 | ROADMARK FUEL MOCKBURG PA               | 88.83       
2026-08-24 | FIELDSTONE MARKET MOCKBURG PA           | 30.05       
2026-08-25 | HEARTH AND HARVEST FOODS #1719 PA       | 206.39      
2026-08-25 | VOLTMERE TECH MOCKBURG PA               | 858.84      
2026-08-27 | FIELDSTONE MARKET MOCKBURG PA           | 168.99      
2026-08-27 | FIBREWAVE BROADBAND 555-0145 PA         | 54.99       
2026-08-27 | HEARTH AND HARVEST FOODS #1719 PA       | 44.36       
2026-08-28 | ROADMARK FUEL MOCKBURG PA               | 104.60      
2026-08-28 | HARBORVIEW BISTRO MOCKBURG PA           | 175.28      
2026-08-29 | PAYPAL *CEDARLINE STREAMING 555-0177 PA | 7.99        
2026-08-30 | FIELDSTONE MARKET MOCKBURG PA           | 133.57      
2026-08-30 | FIELDSTONE MARKET MOCKBURG PA           | 48.79       
2026-08-31 | ROADMARK FUEL MOCKBURG PA               | 103.40      
2026-08-31 | HARBORVIEW BISTRO MOCKBURG PA           | 171.98      
2026-09-01 | ROADMARK FUEL MOCKBURG PA               | 55.89       
2026-09-03 | ROADMARK FUEL MOCKBURG PA               | 22.55       
2026-09-03 | HEARTH AND HARVEST FOODS #1719 PA       | 114.56      
2026-09-03 | TST* ORCHARD TABLE CAFE MOCKBURG PA     | 93.81

=== Document 2 of 6: Web dispute form, 26 Sep 2026, Cardholder ===
Submitted: 09/26/2026
Name: Arlo Samplefield
Contact phone: (808) 555-0131
What happened: My wallet was stolen and the thief used my card in person at Corner Basket Grocery, Brightwire Audio for $478.07 and Voltmere Tech for $858.84 on 08/23/2026. I did not make any of these purchases. I last used the card myself the day before it was stolen. Please cancel the card if that has not happened already. This is on my credit card.
Anything else: My budget is tight this month, so this matters to me.

=== Document 3 of 6: Chat transcript, 28 Sep 2026, Contact centre ===
Chat transcript (2026-09-28)
10:01 Dana: Hi Arlo, I'm Dana. What can I help you with today?
10:02 Arlo: hi, it's about my existing dispute
10:03 Dana: Before we go on, can you confirm your full name and the first line of your address?
10:04 Arlo: Arlo Samplefield, 1931 Synthetic Road.
10:05 Dana: Thanks, I've verified the account. Go ahead and tell me about the transactions.
10:06 Arlo: I am getting in touch again about the charges I reported.
10:07 Arlo: I have not heard anything yet, so I am chasing this.
10:09 Dana: I have raised a dispute for you. You will get an update by email.
10:10 Arlo: Thank you, bye.

=== Document 4 of 6: Email, 8 Oct 2026, Cardholder ===
From: Arlo Samplefield <arlo59@example.com>
To: disputes@bank.example
Date: 8 Oct 2026
Subject: Dispute

Hello,

I am writing again about the charges I reported. Following up as promised. This is on my credit card.

Please let me know what else you need from me. I would appreciate it if someone could look into this quickly.

Thanks,
Arlo Samplefield

=== Document 5 of 6: Bank letter, 2026-10-02, First Example Bank ===
Dear Arlo Samplefield,

We have received your dispute and are investigating it.
Your case reference is CS-2026279-549.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 6 of 6: Pending transactions screen, August 10, 2026, Mobile app ===
Pending transactions (screenshot)
2026-08-10  CORNER BASKET MOCKBURG PA  34.82  PENDING
```

Gold: `{"cardholder_name": {"value": "Arlo Samplefield", "source_document": 1}, "card_last4": {"value": "9236", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-09-05", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 2}, "notice_date": {"value": "2026-09-26", "source_document": 2}, "case_reference": {"value": "CS-2026279-549", "source_document": 5}, "transactions": [{"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-08-10", "source_document": 1}, "amount": {"value": "34.82", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "CORNER BASKET MOCKBURG PA", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-08-14", "source_document": 1}, "amount": {"value": "478.07", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "BRIGHTWIRE AUDIO MOCKBURG PA", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-08-23", "source_document": 2}, "posting_date": {"value": "2026-08-25", "source_document": 1}, "amount": {"value": "858.84", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "VOLTMERE TECH MOCKBURG PA", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-11-04", "notice_timely": "yes", "acknowledge_by": "2026-10-26", "resolve_by": "2026-12-25"}, {"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-11-04", "notice_timely": "yes", "acknowledge_by": "2026-10-26", "resolve_by": "2026-12-25"}, {"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-11-04", "notice_timely": "yes", "acknowledge_by": "2026-10-26", "resolve_by": "2026-12-25"}]}`

## a-extract-r3train-0966 (settlement, layout kv, noise none)

```text
=== Document 1 of 5: Settlement instruction summary, 2 Feb 2026, Settlement system export ===
Our reference: INS83111584
Instruction status: LIVE - AWAITING SETTLEMENT
Fund / client: Draftwell Capital Partners
Executing broker: Mockridge Markets
Settlement type: RVP
ISIN: ZZJMP48ESXI7
Security: PROXLEY FOODS 1.75% 2029
Quantity: 3698000 FAMT
Settlement amount: 3,908,287.13
Currency: EUR
Trade date: 2026-02-02
Intended settlement date: 2026-02-04
Safekeeping account: 77811728
Counterparty delivering agent: YCLXZZT1XXX
Place of settlement (PSET): ICSDZZB1XXX
Front office trade ID: OMS-3105400
Book: FI-GOVT-02
Instruction entered by: PE97
Matching: Required (CSD matching)

=== Document 2 of 5: sese.024-style status advice, 2 Feb 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3830868835</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-02T11:47:45Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS83111584</AcctOwnrTxId><AcctSvcrTxId>CST3830868835</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJMP48ESXI7</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>3698000</FaceAmt></SttlmQty>
   <SttlmDt>2026-02-04</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 5: MT548-style status advice, 2 Feb 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-02-02 14:02:01 UTC
{1:F01FDATZZN5XXXX0000000000}{2:O548VFIUZZI4XXXXN}{4:
:16R:GENL
:20C::SEME//CST2467127540
:23G:INST
:16R:LINK
:20C::RELA//INS83111584
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DCUR
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJMP48ESXI7
PROXLEY FOODS 1.75% 2029
:36B::SETT//FAMT/3698000,
:19A::SETT//EUR3908287,13
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260204
:98A::TRAD//20260202
:16R:SETPRTY
:95P::DEAG//YCLXZZT1XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//77811728
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 5: sese.024-style status advice, 2 Feb 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST5800125106</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-02T16:37:16Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS83111584</AcctOwnrTxId><AcctSvcrTxId>CST5800125106</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJMP48ESXI7</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>3698000</FaceAmt></SttlmQty>
   <SttlmDt>2026-02-04</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: MT548-style status advice, 4 Feb 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-02-04 08:48:00 UTC
{1:F01FDATZZN5XXXX0000000000}{2:O548VFIUZZI4XXXXN}{4:
:16R:GENL
:20C::SEME//CST7040821234
:23G:INST
:98C::PREP//20260204084614
:16R:LINK
:20C::RELA//INS83111584
:16S:LINK
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJMP48ESXI7
:36B::SETT//FAMT/3698000,
:36B::PSTA//FAMT/3698000,
:36B::RSTA//FAMT/0,
:19A::PSTA//EUR3908287,13
:19A::RSTA//EUR0,00
:98A::SETT//20260204
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "INS83111584", "source_document": 1}, "safekeeping_account": {"value": "77811728", "source_document": 1}, "isin": {"value": "ZZJMP48ESXI7", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "3698000", "source_document": 1}, "settlement_amount": {"value": "3908287.13", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-02-02", "source_document": 1}, "intended_settlement_date": {"value": "2026-02-04", "source_document": 1}, "counterparty_bic": {"value": "YCLXZZT1XXX", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-02-02T11:47:45", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DCUR"], "timestamp": "2026-02-02T14:02:01", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-02-02T16:37:16", "source_document": 4}, {"status": "settled", "reason_codes": [], "timestamp": "2026-02-04T08:48:00", "source_document": 5}], "latest_status": {"value": "settled", "source_document": 5}, "settled_quantity": {"value": "3698000", "source_document": 5}, "remaining_quantity": {"value": "0", "source_document": 5}, "settled_amount": {"value": "3908287.13", "source_document": 5}, "remaining_amount": {"value": "0.00", "source_document": 5}, "consistency": []}`

## a-extract-r3train-2160 (dispute, layout statement_first/trans_post, noise mixed_date_formats, superseded_document, wrapped_table)

```text
=== Document 1 of 6: Statement extract, 10/20/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Hana Proxley
Card number: XXXX-XXXX-XXXX-5376
Statement date: 10/20/2026
Statement period: 09/19/2026 to 10/20/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
09/20/2026 | 09/21/2026 | HARBORVIEW BIS #4600 OH      | 181.10      
09/20/2026 | 09/21/2026 | ROADMARK FUEL SAMPLETON OH   | 79.92       
09/20/2026 | 09/23/2026 | PRAIRIE GAS AND GO #7934 OH  | 26.43       
09/21/2026 | 09/23/2026 | CORNER BASKET GROCERY        | 12.87       
           |            | SAMPLETON OH                 |             
09/22/2026 | 09/23/2026 | FIELDSTONE MARKET #3961 OH   | 39.24       
09/22/2026 | 09/24/2026 | HEARTH AND HARVEST FOODS     | 164.21      
           |            | SAMPLETON OH                 |             
09/23/2026 | 09/24/2026 | ROADMARK FUEL SAMPLETON OH   | 63.41       
09/23/2026 | 09/24/2026 | TIDEWATER APPA #9745 OH      | 319.04      
09/23/2026 | 09/24/2026 | BRIGHTLOOM HOME G SAMPLETON  | 125.70      
           |            | OH                           |             
09/25/2026 | 09/25/2026 | BRIGHTCELL MOBIL 555-0114 OH | 45.00       
09/25/2026 | 09/25/2026 | CORNER BASKET GROCERY        | 131.57      
           |            | SAMPLETON OH                 |             
09/25/2026 | 09/25/2026 | PAYPAL *CLOUDNEST STORAGE    | 39.00       
           |            | PLAN 555-0116 OH             |             
09/25/2026 | 09/25/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 44.65       
           |            | SAMPLETON OH                 |             
09/24/2026 | 09/26/2026 | MARLOW SHOE CO SAMPLETON OH  | 420.75      
09/25/2026 | 09/27/2026 | FIELDSTONE MARKET #3961 OH   | 65.60       
09/27/2026 | 09/27/2026 | ORCHARD TABLE CAFE           | 105.81      
           |            | SAMPLETON OH                 |             
09/26/2026 | 09/28/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 142.46      
           |            | SAMPLETON OH                 |             
09/27/2026 | 09/28/2026 | TIDEWATER APPA #9745 OH      | 76.98       
09/27/2026 | 09/28/2026 | TST* SALTGRASS KITCHEN       | 77.07       
           |            | SAMPLETON OH                 |             
09/28/2026 | 09/28/2026 | HARBORVIEW BIS #4600 OH      | 44.33       
09/30/2026 | 09/30/2026 | MARLOW SHOE CO SAMPLETON OH  | 84.95       
09/29/2026 | 10/01/2026 | CORNER BASKET GROCERY        | 82.36       
           |            | SAMPLETON OH                 |             
10/01/2026 | 10/01/2026 | MONTHLY MAINTENANCE FEE      | 5.65        
10/01/2026 | 10/02/2026 | ROADMARK FUEL SAMPLETON OH   | 106.26      
10/02/2026 | 10/04/2026 | CORNER BASKET GROCERY        | 83.51       
           |            | SAMPLETON OH                 |             
10/03/2026 | 10/04/2026 | PAYPAL *PINECREST FITNESS    | 39.00       
           |            | CLUB SAMPLETON OH            |             
10/03/2026 | 10/05/2026 | MERIDIAN CAR REN SAMPLETON   | 725.70      
           |            | OH                           |             
10/05/2026 | 10/05/2026 | FERNHILL GARDEN CENTRE       | 391.03      
           |            | SAMPLETON OH                 |             
10/03/2026 | 10/06/2026 | MERIDIAN CAR REN SAMPLETON   | 725.70      
           |            | OH                           |             
10/04/2026 | 10/06/2026 | ORCHARD TABLE CAFE           | 107.15      
           |            | SAMPLETON OH                 |             
10/06/2026 | 10/06/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 395.86      
           |            | SAMPLETON OH                 |             
10/06/2026 | 10/06/2026 | SKYREACH AIR SAMPLETON OH    | 1,306.14    
10/09/2026 | 10/09/2026 | KEYSTONE AUTO INSURANCE      | 148.90      
           |            | keystone.example OH          |             
10/08/2026 | 10/10/2026 | ROADMARK FUEL SAMPLETON OH   | 59.79       
10/10/2026 | 10/12/2026 | SQ *LANTERN STREET DIN       | 74.42       
           |            | SAMPLETON OH                 |             
10/11/2026 | 10/13/2026 | ROADMARK FUEL SAMPLETON OH   | 84.79       
10/13/2026 | 10/13/2026 | FIELDSTONE MARKET #3961 OH   | 209.89      
10/13/2026 | 10/14/2026 | CEDAR AND PINE OUTFITTERS    | 91.76       
           |            | #9945 OH                     |             
10/13/2026 | 10/14/2026 | FIELDSTONE MARKET #3961 OH   | 139.63      
10/13/2026 | 10/14/2026 | HEARTH AND HARVEST FOODS     | 219.48      
           |            | SAMPLETON OH                 |             
10/14/2026 | 10/14/2026 | TST* SALTGRASS KITCHEN       | 109.82      
           |            | SAMPLETON OH                 |             
10/16/2026 | 10/16/2026 | FIELDSTONE MARKET #3961 OH   | 19.51       
10/16/2026 | 10/16/2026 | HARBOURSIDE HOME INSURANCE   | 61.80       
           |            | 555-0142 OH                  |             
10/16/2026 | 10/17/2026 | SQ *QUILLMARK OFFICE SUPPLY  | 341.85      
           |            | SAMPLETON OH                 |

=== Document 2 of 6: Secure app message, December 2, 2026, Cardholder ===
Secure message from Hana Proxley via mobile app, 12/02/2026
Topic: Dispute a transaction

My wallet was stolen and the thief used my card in person at Prairie Gas & Go for 26.43 USD. I did not make this purchase. I reported the theft to the police and have a crime reference. I paid Brightloom Home Goods for 125.70 USD for a table lamp that never arrived. I placed the order by phone. The tracking page still says label created. I was charged twice by Meridian Car Rental for 725.70 USD on 3 Oct 2026. I only made one purchase, so the second charge is the wrong one. I paid at the till by tapping my card. I think the payment went through twice. Both charges are for exactly the same amount. I paid Skyreach Air for a booking that never happened. The flight was cancelled and they did not rebook me. The booking reference was BK-738341. I was charged the wrong amount at Lantern Street Diner for 74.42 USD on 10 Oct 2026. The bill I agreed was $64.42, but more was posted. I paid at the counter with my card. I kept the receipt, which shows the correct total. I already phoned you about this on 28 Nov 2026 but nothing has happened. I asked Brightloom Home Goods for my money back and they refused. This is on my debit card. Can you confirm you have received this and tell me what happens next?

=== Document 3 of 6: Secure app message, 14 Dec 2026, Cardholder ===
Secure message from Hana Proxley via mobile app, 14 Dec 2026
Topic: Dispute a transaction

I am writing again about the charges I reported. I have not heard anything yet, so I am chasing this. This is on my debit card. I am travelling for work next week but can be reached by email.

=== Document 4 of 6: Merchant reply, 30 Nov 2026, Lantern Street Diner ===
From: care@lantern.example
To: hana.proxley@example.com
Date: 30 Nov 2026
Subject: Your request

Dear Hana Proxley,

Thank you for contacting Lantern Street Diner customer care about your payment of $74.42 on 10 Oct 2026.
You are right that the amount charged was higher than the bill you agreed.
We have agreed to refund $14.00 to your card. Please allow 5 to 10 business days for it to appear.
If you have any further questions, reply to this email and keep the receipt number in the subject line.

Receipt number: 2071-279

Kind regards,
Lantern Street Diner Customer Care

=== Document 5 of 6: Merchant reply, 6 Dec 2026, Lantern Street Diner ===
From: care@lantern.example
To: hana.proxley@example.com
Date: 6 Dec 2026
Subject: Your request

Dear Hana Proxley,

Thank you for contacting Lantern Street Diner customer care about your payment of $74.42 on 10/10/2026.
This email replaces our message of 11/30/2026.
We are sorry for the trouble this has caused.
We have agreed to refund USD 74.42 to your card. Please allow 5 to 10 business days for it to appear.
Please do not reply to this address; use the contact form on our website quoting your receipt number.

Receipt number: 2071-279

Kind regards,
Lantern Street Diner Customer Care

=== Document 6 of 6: Bank acknowledgement letter, December 4, 2026, First Example Bank ===
Dear Hana Proxley,

We have received your dispute and are looking into it.
Your case reference is CS-2026482-183.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Hana Proxley", "source_document": 1}, "card_last4": {"value": "5376", "source_document": 1}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-10-20", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-11-28", "source_document": 2}, "case_reference": {"value": "CS-2026482-183", "source_document": 6}, "transactions": [{"transaction_date": {"value": "2026-09-20", "source_document": 1}, "posting_date": {"value": "2026-09-23", "source_document": 1}, "amount": {"value": "26.43", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "PRAIRIE GAS AND GO #7934 OH", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-09-23", "source_document": 1}, "posting_date": {"value": "2026-09-24", "source_document": 1}, "amount": {"value": "125.70", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "BRIGHTLOOM HOME G SAMPLETON OH", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_received", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 2}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-10-03", "source_document": 1}, "posting_date": {"value": "2026-10-06", "source_document": 1}, "amount": {"value": "725.70", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "MERIDIAN CAR REN SAMPLETON OH", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "duplicate", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-10-06", "source_document": 1}, "posting_date": {"value": "2026-10-06", "source_document": 1}, "amount": {"value": "1306.14", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SKYREACH AIR SAMPLETON OH", "source_document": 1}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-10-10", "source_document": 1}, "posting_date": {"value": "2026-10-12", "source_document": 1}, "amount": {"value": "74.42", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SQ *LANTERN STREET DIN SAMPLETON OH", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "wrong_amount", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 5}, "refund_amount": {"value": "74.42", "source_document": 5}}], "consistency": [{"field": "transactions[4].refund_amount", "documents": [4, 5], "authoritative_document": 5, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-12-19", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-12-11", "resolve_by": "2027-02-26"}, {"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-12-19", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-12-11", "resolve_by": "2027-02-26"}, {"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-AC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-12-19", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-12-11", "resolve_by": "2027-02-26"}]}`

## a-extract-r3train-1100 (settlement, layout screen, noise correction)

```text
=== Document 1 of 4: Settlement instruction summary, 17 Jul 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE................... BO30067206
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
EXECUTING BROKER................ Placeholt Execution
SETTLEMENT TYPE................. RECEIVE AGAINST PAYMENT - RVP
ISIN............................ ZZ5I0VDKQX53
SECURITY........................ STUBBINGTON MEDIA 1.75% 2031
QUANTITY........................ 5,552,000 FAMT
SETTLEMENT AMOUNT............... 4,863,713.33
CURRENCY........................ EUR
TRADE DATE...................... 17 Jul 2026
INTENDED SETTLEMENT DATE........ 21 Jul 2026
SAFEKEEPING ACCOUNT............. 93383039
COUNTERPARTY DELIVERING AGENT... WEGVZZC3001
PLACE OF SETTLEMENT (PSET)...... CSDEZZD2
FRONT OFFICE TRADE ID........... OMS-2261977
BOOK............................ FI-RATES-04
INSTRUCTION ENTERED BY.......... AJ41
MATCHING........................ Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 17 Jul 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S1381276058</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-17T20:24:29Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO30067206</AcctOwnrTxId><AcctSvcrTxId>S1381276058</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ5I0VDKQX53</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>5552000</FaceAmt></SttlmQty>
   <SttlmDt>2026-07-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 17 Jul 2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-07-17 23:23:36
{1:F01KMAYZZW2XXXX0000000000}{2:O548QLQTZZF3XXXXN}{4:
:16R:GENL
:20C::SEME//S5302693300
:23G:INST
:98C::PREP//20260717232255
:16R:LINK
:20C::RELA//BO30067206
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ5I0VDKQX53
STUBBINGTON MEDIA 1.75% 2031
:36B::SETT//FAMT/5552000,
:19A::SETT//EUR4863713,33
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260721
:98A::TRAD//20260717
:16R:SETPRTY
:95P::DEAG//WEGVZZC3001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZD2
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//93383039
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 4: Desk chat, 17 Jul 2026, Settlements desk chat ===
[23:56] Hana Sandboxer: BO30067206 is sitting in my queue, STUBBINGTON MEDIA 1.75% 2031. any history on it?
[00:03] Ivo Fictor: I thought ISD was 22 Jul 2026, trader told me that this morning
[00:04] Tova Demoworth: hmm, will check with FO
[00:13] Ivo Fictor: custodian shows it matched, should go on ISD
[00:18] Hana Sandboxer: will check again after the night cycle
[00:25] Ivo Fictor: noted, will update the break log
```

Gold: `{"instruction_reference": {"value": "BO30067206", "source_document": 1}, "safekeeping_account": {"value": "93383039", "source_document": 1}, "isin": {"value": "ZZ5I0VDKQX53", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "5552000", "source_document": 1}, "settlement_amount": {"value": "4863713.33", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-07-17", "source_document": 1}, "intended_settlement_date": {"value": "2026-07-21", "source_document": 1}, "counterparty_bic": {"value": "WEGVZZC3001", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-07-17T20:24:29", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-07-17T23:23:36", "source_document": 3}], "latest_status": {"value": "matched", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "intended_settlement_date", "documents": [1, 4], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-0391 (settlement, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 3: Settlement instruction summary, 2026-08-24, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE................... SI59540051
INSTRUCTION STATUS.............. SENT
FUND / CLIENT................... Testwood Wealth
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RECEIVE AGAINST PAYMENT - RVP
ISIN............................ ZZFJWZFU35R3
SECURITY........................ NOTREAL CAPITAL ORD
QUANTITY........................ 40,500 UNITS
SETTLEMENT AMOUNT............... 10,286,595.00
CURRENCY........................ USD
TRADE DATE...................... 08/24/2026
INTENDED SETTLEMENT DATE........ 08/25/2026
SAFEKEEPING ACCOUNT............. SK81908044
COUNTERPARTY DELIVERING AGENT... TXWWZZU3001
PLACE OF SETTLEMENT (PSET)...... CSDUZZN2XXX
OUR CUSTODIAN................... Custodian Bank Example
FRONT OFFICE TRADE ID........... TRD-6880990
BOOK............................ FI-GOVT-02
INSTRUCTION ENTERED BY.......... AL39
MATCHING........................ Required (CSD matching)

=== Document 2 of 3: MT548-style status advice, 2026-08-25, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-25 00:37:12
{1:F01BZKYZZM3XXXX0000000000}{2:O548HZPMZZI2XXXXN}{4:
:16R:GENL
:20C::SEME//CST8870641072
:23G:INST
:16R:LINK
:20C::RELA//SI59540051
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZFJWZFU35R3
:36B::SETT//UNIT/40500,
:98A::SETT//20260825
:16S:SETTRAN
-}

=== Document 3 of 3: MT548-style status advice, 08/25/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-25 02:36:47
{1:F01BZKYZZM3XXXX0000000000}{2:O548HZPMZZI2XXXXN}{4:
:16R:GENL
:20C::SEME//CST2622463676
:23G:INST
:16R:LINK
:20C::RELA//SI59540051
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZFJWZFU35R3
:36B::SETT//UNIT/40500,
:98A::SETT//20260825
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "SI59540051", "source_document": 1}, "safekeeping_account": {"value": "SK81908044", "source_document": 1}, "isin": {"value": "ZZFJWZFU35R3", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "40500", "source_document": 1}, "settlement_amount": {"value": "10286595.00", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-08-24", "source_document": 1}, "intended_settlement_date": {"value": "2026-08-25", "source_document": 1}, "counterparty_bic": {"value": "TXWWZZU3001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN2XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-08-25T00:37:12", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DQUA"], "timestamp": "2026-08-25T02:36:47", "source_document": 3}], "latest_status": {"value": "unmatched", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3val-0016 (dispute, layout statement_first/posted_only, noise correction, forwarded, mixed_date_formats, ocr, superseded_document)

```text
=== Document 1 of 6: Statement extract, 05/06/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Jun Ashgrove-Test
Card number: XXXX-XXXX-XXXX-1443
Closing date: 05/06/2026
Statement period: 04/05/2026 to 05/06/2026
All amounts in USD.

Posted     | Description                                              | Amount (USD)
-----------+----------------------------------------------------------+-------------
04/08/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                   | 81.84       
04/08/2026 | FIELDSTONE MARKET NOTREALTON NC                          | 81.30       
04/09/2026 | CORNER BASKET GROCERY #4527 NC                           | 83.47       
04/11/2026 | FERNHILL GARDE NOTREALTON NC                             | 411.63      
04/11/2026 | FERNHILL GARDE NOTREALTON NC                             | 407.99      
04/13/2026 | ROADMARK FUEL NOTREALTON NC                              | 27.12       
04/13/2026 | PRAIRIE GAS AND NOTREALTON NC                            | 64.42       
04/14/2026 | COPPERLEAF GRILL NOTREALTON NC                           | 216.92      
04/14/2026 | PAYMENT - THANK YOU                                      | 232.79 CR   
04/16/2026 | FIELDSTONE MARKET NOTREALTON NC                          | 125.44      
04/16/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                   | 186.33      
04/17/2026 | PAYPAL *KETTLEBELL ONLINE COACHING kettlebell.example NC | 12.99       
04/20/2026 | SQ *MARLOW SHOE CO NOTREALTON NC                         | 226.98      
04/21/2026 | FERNHILL GARDE NOTREALTON NC                             | 267.40      
04/21/2026 | SQ *JUNIPER NOODLE BAR #6692 NC                          | 79.85       
04/21/2026 | LANTERN STREET DINER NOTREALTON NC                       | 82.24       
04/22/2026 | ROADMARK FUEL NOTREALTON NC                              | 25.36       
04/22/2026 | PRAIRIE GAS AND NOTREALTON NC                            | 93.34       
04/22/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                   | 177.66      
04/23/2026 | KEYSTONE AUTO INSURANCE NOTREALTON NC                    | 131.20      
04/24/2026 | BRIGHTCELL MOBI NOTREALTON NC                            | 65.00       
04/24/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                   | 71.52       
04/25/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                   | 49.87       
04/26/2026 | HARBORVIEW BIST #2628 NC                                 | 120.78      
04/29/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                   | 218.64      
05/01/2026 | HARBORVIEW BIST #2628 NC                                 | 42.36

=== Document 2 of 6: Secure app message, 05/03/2026, Cardholder ===
Secure message from Jun Ashgrove-Test via mobile app, 3 May 2026
Topic: Dispute a transaction

I used the pair of boots from Marlow Shoe Co for $216.98 on April 15, 2026, but the quality was poor and I am unhappy with it. I paid at the till by tapping my card. Other customers have posted similar complaints. I already phoned you about this on April 24, 2026 but nothing has happened. My budget is tight this month, so this matters to me.

=== Document 3 of 6: Email, 05/09/2026, Cardholder ===
From: Jun Ashgrove-Test <jun10@example.com>
To: disputes@bank.example
Date: May 9, 2026
Subject: Dispute

Hello,

I am writing again about the charge I reported. I am following up on my earlier contact. Correction to my earlier message: the Marlow Shoe Co charge is $226.98, not $216.98. This is on my credit card.

If you need me to fill in a form, please send it to me. Can you confirm you have received this and tell me what happens next?

Thanks,
Jun Ashgrove-Test

=== Document 4 of 6: Merchant reply, 3 May 2026, Marlow Shoe Co ===
Please see the customer's email below.

---------- Forwarded message ----------
From: Jun Ashgrove-Test <jun10@example.com>
Date: 2026-05-04

> From: care@marlow.example
> To: jun10@example.com
> Date: 3 May 2026
> Subject: Your request
>
> Dear Jun Ashgrove-Test,
>
> Thank you for contacting Marlow Shoe Co customer care about your payment of $226.98 on 15 Apr 2026.
> After review we can offer a partial refund.
> We have agreed to refund USD 80.00 to your card. Please allow 5 to 10 business days for it to appear.
> If you have any further questions, reply to this email and keep the receipt number in the subject line.
>
> Receipt number: 7610-684
>
> Kind regards,
> Marlow Shoe Co Customer Care

=== Document 5 of 6: Merchant reply, May 8, 2026, Marlow Shoe Co ===
From: care@marlow.example
To: jun10@example.com
Date: May 8, 2026
Subject: Your request

Dear Jun Ashgrove-Test,

Thank you for contacting Marlow Shoe Co customer care about your payment of USD 226.98 on April 15, 2026.
This email replaces our message of May 3, 2026.
We have looked into this and agree that a refund is due.
We have agreed to refund $226.98 to your card. Please allow 5 to 10 business days for it to appear.
If you have any further questions, reply to this email and keep the receipt number in the subject line.

Receipt number: 7610-684

Kind regards,
Marlow Shoe Co Customer Care

=== Document 6 of 6: Receipt, April 15, 2026, Cardholder upload ===
Marlow Shoe Co
Date: April 15, 2026
Total: 226.98 USD
Entry mode: Contactless
Thank yo`u for your purchase
```

Gold: `{"cardholder_name": {"value": "Jun Ashgrove-Test", "source_document": 1}, "card_last4": {"value": "1443", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-05-06", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-04-24", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-04-15", "source_document": 2}, "posting_date": {"value": "2026-04-20", "source_document": 1}, "amount": {"value": "226.98", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SQ *MARLOW SHOE CO NOTREALTON NC", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_as_described", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 5}, "refund_amount": {"value": "226.98", "source_document": 5}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 2], "authoritative_document": 1, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}, {"field": "transactions[0].refund_amount", "documents": [4, 5], "authoritative_document": 5, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-08", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.12(c)", "statement_deadline": "NOT_APPLICABLE", "notice_timely": "NOT_APPLICABLE"}]}`

## a-extract-r3train-1368 (descriptor, layout form, noise none)

```text
Raw descriptor: ATM WITHDRAWAL NULLBERG TRUST #7957 DEMO FALLS MN
Amount: 20.00
Date: 2026-09-28
```

Gold: `{"merchant_name": "Nullberg Trust", "aggregator": "none", "city": "Demo Falls", "state": "MN", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "7957", "channel": "in_store", "descriptor_type": "atm"}`
