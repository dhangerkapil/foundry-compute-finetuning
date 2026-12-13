# Review sample, round 3 (generator 1.2.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 3. Verdicts are in data/REVIEW.md.

## a-extract-r3train-1311 (dispute, layout contacts_first/trans_post, noise duplicate_attachment, mixed_date_formats, ocr)

```text
=== Document 1 of 5: Web dispute form, 08/08/2026, Cardholder ===
Submitted: 08/08/2026
Name: Esme Testwood
Contact phone: (312) 555-0168
What happened: I was charged twice by Fernhill Garden Centre for 283.37 USD. I only made one purchase, so the second charge is the wrong one. Both charges are for exactly the same amount. I think the payment went through twice. This is on my credit card.
Anything else: I would appreciate it if someone could look into this quickly.

=== Document 2 of 5: Transaction history export, 08/21/2026, Card system ===
Online transaction history (export) - Rewards Mastercard Credit Card
Cardholder: Esme Testwood
Card number: XXXX-XXXX-XXXX-7805
Showing transactions 07/14/2026 to 08/12/2026. Printed 08/21/2026.
All amounts in USD.

Trans date | Post date  | Description                                      | Amount (USD)
-----------+------------+--------------------------------------------------+-------------
07/16/2026 | 07/16/2026 | SQ *TIDEWATER APPAREL STUBBSVILLE GA             | 239.25      
07/16/2026 | 07/17/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA          | 162.73      
07/17/2026 | 07/17/2026 | SQ *FERNHILL GARDEN CENTRE STUBBSVILLE GA        | 283.37      
07/17/2026 | 07/18/2026 | KETTLEBELL ONLINE COACHING STUBBSVILLE GA        | 45.96       
07/18/2026 | 07/18/2026 | SQ *BRIGHTLOOM HOME GOODS #7102 GA               | 300.48      
07/19/2026 | 07/19/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 59.48       
07/17/2026 | 07/20/2026 | SQ *FERNHILL GARDEN CENTRE STUBBSVILLE GA        | 283.37      
07/19/2026 | 07/21/2026 | SQ *BRIGHTLOOM HOME GOODS #7102 GA               | 26.68       
07/20/2026 | 07/21/2026 | SQ *CEDAR AND PINE O STUBBSVILLE GA              | 366.06      
07/21/2026 | 07/21/2026 | FOREIGN TRANSACTION FEE                          | 3.91        
07/20/2026 | 07/22/2026 | KETTLEBELL ONLINE COACHING STUBBSVILLE GA        | 25.63       
07/20/2026 | 07/22/2026 | READWISE DIGITA STUBBSVILLE GA                   | 69.74       
07/22/2026 | 07/22/2026 | PAYMENT - THANK YOU                              | 484.50 CR   
07/23/2026 | 07/23/2026 | PAYPAL *CEDARLINE STREAMING cedarline.example GA | 87.24       
07/26/2026 | 07/27/2026 | QUILLMARK OFFICE SUPPLY STUBBSVILLE GA           | 303.68      
07/28/2026 | 07/28/2026 | TST* ORCHARD TABLE STUBBSVILLE GA                | 92.51       
07/29/2026 | 07/29/2026 | CORNER BASKET GROCERY #4797 GA                   | 142.05      
07/29/2026 | 07/29/2026 | FIELDSTONE MARK #5462 GA                         | 214.39      
07/29/2026 | 07/29/2026 | LANTERN STREET DINER STUBBSVILLE GA              | 232.75      
07/28/2026 | 07/30/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 39.02       
07/30/2026 | 07/30/2026 | PINECREST FITNESS STUBBSVILLE GA                 | 30.77       
07/30/2026 | 07/30/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 25.67       
07/29/2026 | 07/31/2026 | KETTLEBELL ONLINE COACHING STUBBSVILLE GA        | 25.11       
07/30/2026 | 08/01/2026 | KETTLEBELL ONLINE COACHING STUBBSVILLE GA        | 72.86       
07/31/2026 | 08/01/2026 | HARBORVIEW BISTR STUBBSVILLE GA                  | 92.11       
08/01/2026 | 08/01/2026 | LANTERN STREET DINER STUBBSVILLE GA              | 235.73      
08/03/2026 | 08/03/2026 | SQ *BRIGHTLOOM HOME GOODS #7102 GA               | 165.50      
08/03/2026 | 08/05/2026 | LANTERN STREET DINER STUBBSVILLE GA              | 20.68       
08/06/2026 | 08/08/2026 | CORNER BASKET GROCERY #4797 GA                   | 96.16       
08/07/2026 | 08/08/2026 | FIELDSTONE MARK #5462 GA                         | 86.74       
08/07/2026 | 08/08/2026 | HARBORVIEW BISTR STUBBSVILLE GA                  | 232.83      
08/09/2026 | 08/09/2026 | FIELDSTONE MARK #5462 GA                         | 157.47      
08/10/2026 | 08/10/2026 | ROADMARK FUEL STUBBSVILLE GA                     | 39.33       
08/09/2026 | 08/11/2026 | SQ *BRIGHTLOOM HOME GOODS #7102 GA               | 202.78

=== Document 3 of 5: Merchant reply, 2026-08-17, Fernhill Garden Centre ===
From: care@fernhill.example
To: etestwood@example.com
Date: 2026-08-17
Subject: Your request

Dear Esme Testwood,

Thank you for contacting Fernhill Garden Centre customer care about your payment of $283.37 on 17 Jul 2026.
After review, we are unable to offer a refund for this purchase.
Our till records show the payment was completed in store and a receipt was issued at the time.
If you have any further questions, reply to this email and keep the receipt number in the subject line.

Receipt number: 7215-888

Kind regards,
Fernhill Garden Centre Customer Care

=== Document 4 of 5: Receipt, 17 Jul 2026, Attachment ===
Fernhill Garden Centre
Date: 17 Jul 2026
Total: $283.37
Thank you for your pu'rchase

=== Document 5 of 5: Receipt (second copy), 17 Jul 2026, Attachment ===
Fernhill Garden Centre
Date: 17 Jul 2026
Total: $283.37
Thank you for your pu'rchase
```

Gold: `{"cardholder_name": {"value": "Esme Testwood", "source_document": 2}, "card_last4": {"value": "7805", "source_document": 2}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "UNKNOWN", "source_document": null}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 1}, "notice_date": {"value": "2026-08-08", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-07-17", "source_document": 2}, "posting_date": {"value": "2026-07-20", "source_document": 2}, "amount": {"value": "283.37", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *FERNHILL GARDEN CENTRE STUBBSVILLE GA", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 3}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-09-07", "resolve_by": "2026-11-06"}]}`

## a-extract-r3train-0172 (settlement, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 6: Settlement instruction summary, June 25, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE.................. SI20400612
INSTRUCTION STATUS............. LIVE
FUND / CLIENT.................. Mockford Pension Fund
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ DVP
ISIN........................... ZZQ1PLLJR6R5
SECURITY....................... STUBBINGTON MEDIA ORD
QUANTITY....................... 93000 UNITS
SETTLEMENT AMOUNT.............. 34,493,700.00
CURRENCY....................... USD
TRADE DATE..................... 2026-06-25
INTENDED SETTLEMENT DATE....... 2026-06-26
SAFEKEEPING ACCOUNT............ SAFE-60490602
COUNTERPARTY RECEIVING AGENT... XWYJZZV8001
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1

=== Document 2 of 6: MT548-style status advice, 06/25/2026, Custodian Bank Example via SWIFT ===
RCVD 2026-06-25 17:05:35 INPUT QUEUE CUSTODY-IN
{1:F01YSVUZZT5XXXX0000000000}{2:O548KARIZZI8XXXXN}{4:
:16R:GENL
:20C::SEME//GC3452647933
:23G:INST
:16R:LINK
:20C::RELA//SI20400612
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQ1PLLJR6R5
:36B::SETT//UNIT/93000,
:98A::SETT//20260626
:16S:SETTRAN
-}

=== Document 3 of 6: sese.024-style status advice, 06/25/2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S3286693419</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-25T21:29:40Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI20400612</AcctOwnrTxId><AcctSvcrTxId>S3286693419</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQ1PLLJR6R5</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <SttlmDt>2026-06-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 6: sese.024-style status advice, June 25, 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC1003669781</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-25T22:34:35Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI20400612</AcctOwnrTxId><AcctSvcrTxId>GC1003669781</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQ1PLLJR6R5</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <SttlmDt>2026-06-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 6: MT548-style status advice, June 26, 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-06-26 05:51:00 UTC
{1:F01YSVUZZT5XXXX0000000000}{2:O548KARIZZI8XXXXN}{4:
:16R:GENL
:20C::SEME//CST1361346797
:23G:INST
:16R:LINK
:20C::RELA//SI20400612
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//BLOC
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQ1PLLJR6R5
:36B::SETT//UNIT/93000,
:98A::SETT//20260626
:16S:SETTRAN
-}

=== Document 6 of 6: MT548-style status advice, June 26, 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-06-26 09:04:26 UTC
{1:F01YSVUZZT5XXXX0000000000}{2:O548KARIZZI8XXXXN}{4:
:16R:GENL
:20C::SEME//S3989634367
:23G:INST
:98C::PREP//20260626090155
:16R:LINK
:20C::RELA//SI20400612
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQ1PLLJR6R5
:36B::SETT//UNIT/93000,
:36B::PSTA//UNIT/93000,
:36B::RSTA//UNIT/0,
:19A::PSTA//USD34493700,00
:19A::RSTA//USD0,00
:98A::SETT//20260626
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "SI20400612", "source_document": 1}, "safekeeping_account": {"value": "SAFE-60490602", "source_document": 1}, "isin": {"value": "ZZQ1PLLJR6R5", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "93000", "source_document": 1}, "settlement_amount": {"value": "34493700.00", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-06-25", "source_document": 1}, "intended_settlement_date": {"value": "2026-06-26", "source_document": 1}, "counterparty_bic": {"value": "XWYJZZV8001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-06-25T17:05:35", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DEPT"], "timestamp": "2026-06-25T21:29:40", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-06-25T22:34:35", "source_document": 4}, {"status": "pending", "reason_codes": ["BLOC"], "timestamp": "2026-06-26T05:51:00", "source_document": 5}, {"status": "settled", "reason_codes": [], "timestamp": "2026-06-26T09:04:26", "source_document": 6}], "latest_status": {"value": "settled", "source_document": 6}, "settled_quantity": {"value": "93000", "source_document": 6}, "remaining_quantity": {"value": "0", "source_document": 6}, "settled_amount": {"value": "34493700.00", "source_document": 6}, "remaining_amount": {"value": "0.00", "source_document": 6}, "consistency": []}`

## a-extract-r3train-0812 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 6: Chat transcript, 10/13/2026, Contact centre ===
Chat session started 2026-10-13 11:00
[11:01] Agent (Elena): Hi, thanks for contacting us. How can I help today?
[11:02] Kemi: Hi, I need to dispute something on my card.
[11:02] Agent (Elena): I can help with that. Can you confirm your full name and the first line of your address?
[11:03] Kemi: Kemi Notreal, 5169 Example Street.
[11:03] Agent (Elena): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[11:04] Kemi: I was charged twice by Voltmere Tech for USD 1128.59 on 2026-07-30. I only made one purchase, so the second charge is the wrong one.
[11:06] Kemi: I think the payment went through twice.
[11:08] Kemi: I was charged the wrong amount at Marlow Shoe Co. The bill I agreed was $247.27, and the posted amount is higher.
[11:09] Agent (Elena): I am sorry this happened. I have added it.
[11:10] Kemi: I only noticed the difference when it posted.
[11:12] Kemi: I kept the receipt, which shows the correct total.
[11:14] Kemi: I see in-store purchases at Cedar & Pine Outfitters for $396.50 on August 4, 2026 that I did not make.
[11:15] Agent (Elena): Thanks, I have noted that on the case.
[11:16] Kemi: My card never left my possession, so I think it was copied at a card reader.
[11:18] Kemi: A friend said card skimmers were found at petrol stations near me.
[11:20] Kemi: I contacted Marlow Shoe Co about this and they never replied.
[11:21] Kemi: This is on my debit card.
[11:22] Kemi: I am travelling for work next week but can be reached by email.
[11:24] Kemi: This has caused me a lot of stress and I would like it resolved.
[11:25] Agent (Elena): I can see the account. Account opened November 6, 2022.
[11:27] Agent (Elena): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 6: Web dispute form, October 18, 2026, Cardholder ===
Submitted: 18 Oct 2026
Name: Kemi Notreal
Contact phone: (919) 555-0159
What happened: I am writing again about the charges I reported. Following up as promised.
Anything else: Can you confirm you have received this and tell me what happens next?

=== Document 3 of 6: Statement extract, 08/26/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Kemi Notreal
Card number: XXXX-XXXX-XXXX-2449
Statement date: 08/26/2026
Statement period: 07/26/2026 to 08/26/2026
All amounts in USD.

Trans date | Post date  | Description                                | Amount (USD)
-----------+------------+--------------------------------------------+-------------
07/27/2026 | 07/28/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC     | 19.17       
07/29/2026 | 07/29/2026 | KETTLEBELL ONL kettlebell.example NC       | 83.82       
07/28/2026 | 07/30/2026 | BRIGHTLOOM HOME G NOTREALTON NC            | 31.42       
07/30/2026 | 07/30/2026 | KETTLEBELL ONL kettlebell.example NC       | 40.89       
07/30/2026 | 07/30/2026 | PRAIRIE GAS AND GO NOTREALTON NC           | 54.42       
07/30/2026 | 07/30/2026 | VOLTMERE TECH #8111 NC                     | 1,128.59    
07/30/2026 | 07/31/2026 | PAYPAL *PINECREST FITNESS CLUB 555-0172 NC | 48.39       
07/30/2026 | 07/31/2026 | SQ *QUILLMARK OFFICE SUPPLY #8528 NC       | 347.79      
07/30/2026 | 07/31/2026 | VOLTMERE TECH #8111 NC                     | 1,128.59    
07/31/2026 | 07/31/2026 | PRAIRIE GAS AND GO NOTREALTON NC           | 87.32       
07/31/2026 | 08/02/2026 | TIDEWATER APPAR NOTREALTON NC              | 388.81      
07/30/2026 | 08/03/2026 | MARLOW SHOE CO #3074 NC                    | 252.27      
08/03/2026 | 08/04/2026 | ORCHARD TABLE C NOTREALTON NC              | 90.42       
08/04/2026 | 08/05/2026 | ROADMARK FUEL NOTREALTON NC                | 38.32       
08/04/2026 | 08/05/2026 | CEDAR AND PINE OUTFITTERS NOTREALTON NC    | 396.50      
08/05/2026 | 08/05/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC     | 156.11      
08/07/2026 | 08/07/2026 | PRAIRIE GAS AND GO NOTREALTON NC           | 65.03       
08/07/2026 | 08/08/2026 | SQ *QUILLMARK OFFICE SUPPLY #8528 NC       | 131.86      
08/09/2026 | 08/11/2026 | PAYPAL *PINECREST FITNESS CLUB 555-0172 NC | 21.20       
08/10/2026 | 08/11/2026 | CEDARLINE STREAMING cedarline.example NC   | 25.48       
08/12/2026 | 08/13/2026 | PAYPAL *PINECREST FITNESS CLUB 555-0172 NC | 61.13       
08/13/2026 | 08/15/2026 | ORCHARD TABLE C NOTREALTON NC              | 43.21       
08/16/2026 | 08/17/2026 | READWISE DIGITAL MAGAZINES 555-0100 NC     | 74.45       
08/16/2026 | 08/18/2026 | SQ *QUILLMARK OFFICE SUPPLY #8528 NC       | 292.59      
08/17/2026 | 08/19/2026 | PRAIRIE GAS AND GO NOTREALTON NC           | 41.83       
08/17/2026 | 08/19/2026 | TST* COPPERLEAF GRILL NOTREALTON NC        | 95.02       
08/21/2026 | 08/22/2026 | ROADMARK FUEL NOTREALTON NC                | 46.15       
08/21/2026 | 08/23/2026 | ROADMARK FUEL NOTREALTON NC                | 102.83

=== Document 4 of 6: Merchant reply, 2026-10-11, Voltmere Tech ===
From: care@voltmere.example
To: kemi3@example.com
Date: 2026-10-11
Subject: Your request

Dear Kemi Notreal,

Thank you for contacting Voltmere Tech customer care about your payment of 1,128.59 USD on July 30, 2026.
We can see the payment was taken twice and have cancelled the second one.
We have agreed to refund 564.29 USD to your card. Please allow 5 to 10 business days for it to appear.
If you have any further questions, reply to this email and keep the receipt number in the subject line.

Receipt number: 9864-896

Kind regards,
Voltmere Tech Customer Care

=== Document 5 of 6: Card status screen, October 14, 2026, Attachment ===
Card XXXX-XXXX-XXXX-2449 status: BLOCKED
Block reason: suspected fraud
Blocked on: 13 Oct 2026
Replacement card ordered.

=== Document 6 of 6: Bank acknowledgement letter, October 17, 2026, First Example Bank ===
Dear Kemi Notreal,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Kemi Notreal", "source_document": 3}, "card_last4": {"value": "2449", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-08-26", "source_document": 3}, "account_opening_date": {"value": "2022-11-06", "source_document": 1}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "chat", "source_document": 1}, "notice_date": {"value": "2026-10-13", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-07-30", "source_document": 3}, "posting_date": {"value": "2026-07-31", "source_document": 3}, "amount": {"value": "1128.59", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "VOLTMERE TECH #8111 NC", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "564.29", "source_document": 4}}, {"transaction_date": {"value": "2026-07-30", "source_document": 3}, "posting_date": {"value": "2026-08-03", "source_document": 3}, "amount": {"value": "252.27", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "MARLOW SHOE CO #3074 NC", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "wrong_amount", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-08-04", "source_document": 3}, "posting_date": {"value": "2026-08-05", "source_document": 3}, "amount": {"value": "396.50", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "CEDAR AND PINE OUTFITTERS NOTREALTON NC", "source_document": 3}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-10-25", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-10-27", "resolve_by": "2026-11-27"}, {"code": "DSP-AC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-10-25", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-10-27", "resolve_by": "2026-11-27"}, {"code": "DSP-FR-03", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-25", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-10-27", "resolve_by": "2027-01-11"}]}`

## a-extract-r3train-1193 (dispute, layout contacts_first/trans_post, noise correction, forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 6: Chat transcript, 08/08/2026, Contact centre ===
Chat session started August 8, 2026 09:00
[09:01] Agent (Marcus): Hi, thanks for contacting us. How can I help today?
[09:02] Dee: Hi, I need to dispute something on my card.
[09:02] Agent (Marcus): I can help with that. Can you confirm your full name and the first line of your address?
[09:03] Dee: Dee Exampleton, 3215 Demo Drive.
[09:03] Agent (Marcus): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[09:04] Dee: The games console from Pixelgrove Store for $1,317.57 arrived damaged: it switches off after a few minutes. I refused it and sent it back.
[09:05] Dee: The garden bench from Fernhill Garden Centre for 407.59 USD arrived damaged: two slats were split. I refused it and sent it back.
[09:06] Dee: The laptop from Northfield Electronics for $223.78 arrived damaged: the screen was cracked. I refused it and sent it back.
[09:08] Agent (Marcus): Got it. I can see that charge on your account.
[09:09] Dee: The pair of headphones from Northfield Electronics for USD 1665.57 on 27 May 2026 arrived damaged: the left side makes no sound. I refused it and sent it back.
[09:11] Dee: They were all online orders.
[09:13] Dee: The courier's box was crushed on one side.
[09:14] Agent (Marcus): I am sorry this happened. I have added it.
[09:15] Dee: I took photos before I sent it back.
[09:17] Dee: I asked Pixelgrove Store for my money back and they refused.
[09:18] Dee: If you need me to fill in a form, please send it to me.
[09:19] Dee: I am travelling for work next week but can be reached by email.
[09:23] Agent (Marcus): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 6: Branch visit note, August 15, 2026, Branch ===
BRANCH VISIT NOTE, 15 Aug 2026, banker Marcus T.
Customer Dee Exampleton visited the branch and asked to dispute card transactions.
Customer says: I am writing again about the charges I reported.
Customer says: Following up as promised.
Customer says: Correction to my earlier message: the Pixelgrove Store charge is $1,217.57, not $1,317.57.
ID checked. Customer given dispute leaflet.

=== Document 3 of 6: Statement extract, 06/10/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Dee Exampleton
Card number: XXXX-XXXX-XXXX-6511
Closing date: 06/10/2026
Statement period: 05/11/2026 to 06/10/2026
All amounts in USD.

Trans date | Post date  | Description                                        | Amount (USD)
-----------+------------+----------------------------------------------------+-------------
05/12/2026 | 05/13/2026 | PAYPAL *KETTLEBELL ONLINE COACHING NOTREALTON NC   | 18.00       
05/12/2026 | 05/14/2026 | SP PIXELGROVE STORE NOTREALTON NC                  | 1,217.57    
05/14/2026 | 05/15/2026 | PAYPAL *CLOUDNEST STORAGE 555-0138 NC              | 18.78       
05/17/2026 | 05/18/2026 | PAYPAL *FERNHILL GARDEN CENTRE fernhill.example NC | 407.59      
05/18/2026 | 05/20/2026 | PRAIRIE GAS AND GO NOTREALTON NC                   | 94.10       
05/19/2026 | 05/21/2026 | CORNER BASKET GROCERY NOTREALTON NC                | 113.44      
05/19/2026 | 05/21/2026 | QUILLMARK OFFICE SUPPLY NOTREALTON NC              | 247.52      
05/21/2026 | 05/22/2026 | PRAIRIE GAS AND GO NOTREALTON NC                   | 77.21       
05/24/2026 | 05/25/2026 | SQ *MARLOW SHOE CO NOTREALTON NC                   | 180.03      
05/27/2026 | 05/28/2026 | FIELDSTONE MARKET NOTREALTON NC                    | 64.31       
05/27/2026 | 05/28/2026 | PAYPAL *READWISE DIGITAL MAGAZINES NOTREALTON NC   | 50.65       
05/28/2026 | 05/28/2026 | SP NORTHFIELD ELECT 555-0198 NC                    | 223.78      
05/28/2026 | 05/30/2026 | BRIGHTLOOM HOME G NOTREALTON NC                    | 206.35      
05/27/2026 | 06/01/2026 | SP NORTHFIELD ELECT 555-0198 NC                    | 1,665.57    
06/02/2026 | 06/02/2026 | CEDARLINE STREAM NOTREALTON NC                     | 42.67       
06/02/2026 | 06/03/2026 | FIELDSTONE MARKET NOTREALTON NC                    | 62.16       
06/04/2026 | 06/06/2026 | HEARTH AND HARVES NOTREALTON NC                    | 176.86      
06/05/2026 | 06/06/2026 | SQ *COPPERLEAF GRILL NOTREALTON NC                 | 77.75       
06/06/2026 | 06/06/2026 | HARBORVIEW BISTR NOTREALTON NC                     | 98.59       
06/07/2026 | 06/07/2026 | ROADMARK FUEL #5065 NC                             | 34.77       
06/07/2026 | 06/09/2026 | PRAIRIE GAS AND GO NOTREALTON NC                   | 55.19

=== Document 4 of 6: Merchant reply, 2026-08-09, Northfield Electronics ===
FYI, see below.

---------- Forwarded message ----------
From: Dee Exampleton <dee67@example.net>
Date: 2026-08-10

> From: care@northfield.example
> To: dee67@example.net
> Date: 2026-08-09
> Subject: Your request
>
> Dear Dee Exampleton,
>
> Thank you for contacting Northfield Electronics customer care about your payment of $1,665.57 on 27 May 2026.
> After review we can offer a partial refund.
> We have agreed to refund $832.78 to your card. Please allow 5 to 10 business days for it to appear.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-159659
>
> Kind regards,
> Northfield Electronics Customer Care

=== Document 5 of 6: Merchant reply, August 15, 2026, Northfield Electronics ===
FYI, see below.

---------- Forwarded message ----------
From: Dee Exampleton <dee67@example.net>
Date: 08/16/2026

> From: care@northfield.example
> To: dee67@example.net
> Date: August 15, 2026
> Subject: Your request
>
> Dear Dee Exampleton,
>
> Thank you for contacting Northfield Electronics customer care about your payment of $1,665.57 on 05/27/2026.
> This email replaces our message of 9 Aug 2026.
> We have looked into this and agree that a refund is due.
> We have agreed to refund $1,665.57 to your card. Please allow 5 to 10 business days for it to appear.
> If you have any further questions, reply to this email and keep the order reference in the subject line.
>
> Order reference: ORD-349097
>
> Kind regards,
> Northfield Electronics Customer Care

=== Document 6 of 6: Bank acknowledgement letter, 12 Aug 2026, First Example Bank ===
Dear Dee Exampleton,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Dee Exampleton", "source_document": 3}, "card_last4": {"value": "6511", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 3}, "statement_date": {"value": "2026-06-10", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "chat", "source_document": 1}, "notice_date": {"value": "2026-08-08", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-05-12", "source_document": 3}, "posting_date": {"value": "2026-05-14", "source_document": 3}, "amount": {"value": "1217.57", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SP PIXELGROVE STORE NOTREALTON NC", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-17", "source_document": 3}, "posting_date": {"value": "2026-05-18", "source_document": 3}, "amount": {"value": "407.59", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *FERNHILL GARDEN CENTRE fernhill.example NC", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-28", "source_document": 3}, "posting_date": {"value": "2026-05-28", "source_document": 3}, "amount": {"value": "223.78", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SP NORTHFIELD ELECT 555-0198 NC", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-27", "source_document": 3}, "posting_date": {"value": "2026-06-01", "source_document": 3}, "amount": {"value": "1665.57", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SP NORTHFIELD ELECT 555-0198 NC", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "1665.57", "source_document": 5}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}, {"field": "transactions[3].refund_amount", "documents": [4, 5], "authoritative_document": 5, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-2258 (settlement, layout kv, noise cancel_resend, correction)

```text
=== Document 1 of 9: Settlement instruction summary, 04/13/2026, Settlement system export ===
Our reference: BO37649737
Instruction status: CANCELLED
Executing broker: Placeholt Execution
Settlement type: RECEIVE AGAINST PAYMENT - RVP
ISIN: ZZKFFQWVZ3R1
Security: FICTOR MINING ORD SHS
Quantity: 4,200 UNITS
Settlement amount: 527,120.00
Currency: USD
Trade date: 04/13/2026
Intended settlement date: 04/14/2026
Safekeeping account: SAFE-10134529
Counterparty delivering agent: NWZHZZR7
Place of settlement (PSET): CSDUZZN2XXX
Our custodian: Sub-custodian Example

=== Document 2 of 9: sese.024-style status advice, 04/13/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S8505023046</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-13T05:45:57Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO37649737</AcctOwnrTxId><AcctSvcrTxId>S8505023046</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DQUA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZKFFQWVZ3R1</ISIN></FinInstrmId>
   <SttlmQty><Unit>4200</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">527120.00</Amt></SttlmAmt>
   <TradDt>2026-04-13</TradDt>
   <SttlmDt>2026-04-14</SttlmDt>
   <SfkpgAcct>SAFE-10134529</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>NWZHZZR7</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 9: sese.024-style status advice, 04/13/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST7101413177</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-13T06:55:57Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO37649737</AcctOwnrTxId><AcctSvcrTxId>CST7101413177</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZKFFQWVZ3R1</ISIN></FinInstrmId>
   <SttlmQty><Unit>4200</Unit></SttlmQty>
   <SttlmDt>2026-04-14</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 9: Settlement instruction summary, 04/13/2026, Settlement system export ===
Our reference: SI59402561
Instruction status: LIVE - AWAITING SETTLEMENT
Replaces: BO37649737 (cancelled)
Executing broker: Placeholt Execution
Settlement type: RVP
ISIN: ZZKFFQWVZ3R1
Security: FICTOR MINING ORD SHS
Quantity: 4,400 UNITS
Settlement amount: 527,120.00
Currency: USD
Trade date: 04/13/2026
Intended settlement date: 04/14/2026
Safekeeping account: SAFE-10134529
Counterparty delivering agent: NWZHZZR7
Place of settlement (PSET): CSDUZZN2XXX
Our custodian: Sub-custodian Example

=== Document 5 of 9: sese.024-style status advice, 04/13/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3110889124</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-13T14:38:57Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI59402561</AcctOwnrTxId><AcctSvcrTxId>GC3110889124</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZKFFQWVZ3R1</ISIN></FinInstrmId>
   <SttlmQty><Unit>4400</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">527120.00</Amt></SttlmAmt>
   <TradDt>2026-04-13</TradDt>
   <SttlmDt>2026-04-14</SttlmDt>
   <SfkpgAcct>SAFE-10134529</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>NWZHZZR7</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 9: sese.024-style status advice, 04/13/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S9932711871</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-13T16:02:35Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI59402561</AcctOwnrTxId><AcctSvcrTxId>S9932711871</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDAT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZKFFQWVZ3R1</ISIN></FinInstrmId>
   <SttlmQty><Unit>4400</Unit></SttlmQty>
   <SttlmDt>2026-04-14</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 9: MT548-style status advice, 04/13/2026, Sub-custodian Example via SWIFT ===
RCVD 2026-04-13 16:10:22 INPUT QUEUE CUSTODY-IN
{1:F01DNVZZZA3XXXX0000000000}{2:O548GRJNZZH5XXXXN}{4:
:16R:GENL
:20C::SEME//GC1358998123
:23G:INST
:98C::PREP//20260413160811
:16R:LINK
:20C::RELA//SI59402561
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZKFFQWVZ3R1
FICTOR MINING ORD SHS
:36B::SETT//UNIT/4400,
:19A::SETT//USD527120,00
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260414
:98A::TRAD//20260413
:16R:SETPRTY
:95P::DEAG//NWZHZZR7
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN2XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SAFE-10134529
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 8 of 9: Desk chat, 04/13/2026, Settlements desk chat ===
[16:22] Dee Dummer: custodian pinged us about SI59402561
[16:23] Avery Nullberg: I thought ISD was 15 Apr 2026, trader told me that this morning
[16:30] Dee Dummer: no - go with what's in the settlement system
[16:38] Avery Nullberg: custodian shows it matched, should go on ISD
[16:39] Vik Synthby: nothing to do until ISD
[16:42] Vik Synthby: cc'ing the client team

=== Document 9 of 9: MT548-style status advice, 04/14/2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-04-14 09:47:31
{1:F01DNVZZZA3XXXX0000000000}{2:O548GRJNZZH5XXXXN}{4:
:16R:GENL
:20C::SEME//GC5976812644
:23G:INST
:16R:LINK
:20C::RELA//SI59402561
:16S:LINK
:16R:STAT
:25D::SETT//SETT
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZKFFQWVZ3R1
:36B::SETT//UNIT/4400,
:36B::PSTA//UNIT/4400,
:36B::RSTA//UNIT/0,
:19A::PSTA//USD527120,00
:19A::RSTA//USD0,00
:98A::SETT//20260414
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "SI59402561", "source_document": 4}, "safekeeping_account": {"value": "SAFE-10134529", "source_document": 4}, "isin": {"value": "ZZKFFQWVZ3R1", "source_document": 4}, "settlement_type": {"value": "RVP", "source_document": 4}, "quantity": {"value": "4400", "source_document": 4}, "settlement_amount": {"value": "527120.00", "source_document": 4}, "currency": {"value": "USD", "source_document": 4}, "trade_date": {"value": "2026-04-13", "source_document": 4}, "intended_settlement_date": {"value": "2026-04-14", "source_document": 4}, "counterparty_bic": {"value": "NWZHZZR7", "source_document": 4}, "place_of_settlement": {"value": "CSDUZZN2XXX", "source_document": 4}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-04-13T14:38:57", "source_document": 5}, {"status": "unmatched", "reason_codes": ["DDAT"], "timestamp": "2026-04-13T16:02:35", "source_document": 6}, {"status": "matched", "reason_codes": [], "timestamp": "2026-04-13T16:10:22", "source_document": 7}, {"status": "settled", "reason_codes": [], "timestamp": "2026-04-14T09:47:31", "source_document": 9}], "latest_status": {"value": "settled", "source_document": 9}, "settled_quantity": {"value": "4400", "source_document": 9}, "remaining_quantity": {"value": "0", "source_document": 9}, "settled_amount": {"value": "527120.00", "source_document": 9}, "remaining_amount": {"value": "0.00", "source_document": 9}, "consistency": [{"field": "instruction_reference", "documents": [1, 2, 3, 4], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "quantity", "documents": [1, 2, 3, 4], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "intended_settlement_date", "documents": [4, 8], "authoritative_document": 4, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3val-0088 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 4: Branch visit note, 2026-07-29, Branch ===
BRANCH VISIT NOTE, July 29, 2026, banker Priya S.
Customer Gale Templeby visited the branch and asked to dispute card transactions.
Customer says: I was charged twice by Tidewater Apparel on 07/06/2026, Brightwire Audio for 1,707.45 USD on July 9, 2026, Tidewater Apparel for $222.34 and Circuitry Outlet for 1,682.79 USD. I only made one purchase each time, so the second charge in each case is wrong.
Customer says: I think the payment went through twice.
Customer says: Both charges are for exactly the same amount.
Customer says: Tidewater Apparel refused to give me a refund.
Customer says: This is on my credit card.
Account opened February 29, 2020.
Case reference CS-2026614-106 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 4: Transaction history export, 2026-08-20, Card system ===
Online transaction history (export) - Rewards Mastercard Credit Card
Cardholder: Gale Templeby
Card number: XXXX-XXXX-XXXX-3592
Showing transactions 2026-07-01 to 2026-08-01. Printed 2026-08-20.
All amounts in USD.

Trans date | Post date  | Description                                      | Amount (USD)
-----------+------------+--------------------------------------------------+-------------
2026-07-02 | 2026-07-03 | HARBORVIEW BISTRO NOTREALTON NC                  | 205.65      
2026-07-02 | 2026-07-03 | ROADMARK FUEL NOTREALTON NC                      | 89.75       
2026-07-03 | 2026-07-03 | TST* ORCHARD TABLE CA NOTREALTON NC              | 236.83      
2026-07-02 | 2026-07-04 | SQ *QUILLMARK OFFICE SUPPLY NOTREALTON NC        | 439.81      
2026-07-04 | 2026-07-04 | PRAIRIE GAS AND NOTREALTON NC                    | 31.02       
2026-07-03 | 2026-07-05 | CEDARLINE STREAMING cedarline.example NC         | 86.23       
2026-07-04 | 2026-07-05 | SQ *LANTERN STREET D NOTREALTON NC               | 51.53       
2026-07-05 | 2026-07-05 | CORNER BASKET GROCERY #5995 NC                   | 94.13       
2026-07-06 | 2026-07-06 | CEDAR AND PINE OUTFITTERS NOTREALTON NC          | 337.73      
2026-07-06 | 2026-07-06 | SQ *TIDEWATER APPAREL #5552 NC                   | 380.34      
2026-07-05 | 2026-07-07 | COPPERLEAF GRILL #1835 NC                        | 29.49       
2026-07-06 | 2026-07-07 | SQ *TIDEWATER APPAREL #5552 NC                   | 380.34      
2026-07-07 | 2026-07-07 | ROADMARK FUEL NOTREALTON NC                      | 78.97       
2026-07-06 | 2026-07-08 | SQ *LANTERN STREET D NOTREALTON NC               | 191.92      
2026-07-06 | 2026-07-08 | SQ *LANTERN STREET D NOTREALTON NC               | 129.02      
2026-07-07 | 2026-07-08 | ROADMARK FUEL NOTREALTON NC                      | 55.43       
2026-07-09 | 2026-07-09 | PAYPAL *BRIGHTWIRE AUDIO 555-0105 NC             | 1,707.45    
2026-07-09 | 2026-07-10 | PRAIRIE GAS AND NOTREALTON NC                    | 29.18       
2026-07-09 | 2026-07-10 | PAYPAL *BRIGHTWIRE AUDIO 555-0105 NC             | 1,707.45    
2026-07-10 | 2026-07-10 | COPPERLEAF GRILL #1835 NC                        | 144.37      
2026-07-10 | 2026-07-10 | HEARTH AND HARVES NOTREALTON NC                  | 210.78      
2026-07-09 | 2026-07-11 | COPPERLEAF GRILL #1835 NC                        | 217.10      
2026-07-10 | 2026-07-11 | FERNHILL GARDEN CENTRE NOTREALTON NC             | 128.48      
2026-07-10 | 2026-07-12 | TST* ORCHARD TABLE CA NOTREALTON NC              | 200.23      
2026-07-11 | 2026-07-13 | CORNER BASKET GROCERY #5995 NC                   | 52.48       
2026-07-12 | 2026-07-13 | SQ *TIDEWATER APPAREL #5552 NC                   | 222.34      
2026-07-12 | 2026-07-14 | SQ *TIDEWATER APPAREL #5552 NC                   | 222.34      
2026-07-13 | 2026-07-14 | HARBORVIEW BISTRO NOTREALTON NC                  | 65.58       
2026-07-14 | 2026-07-15 | FIELDSTONE MARKE NOTREALTON NC                   | 79.27       
2026-07-15 | 2026-07-15 | PAYMENT - THANK YOU                              | 278.75 CR   
2026-07-15 | 2026-07-15 | SQ *QUILLMARK OFFICE SUPPLY NOTREALTON NC        | 190.18      
2026-07-15 | 2026-07-16 | FIELDSTONE MARKE NOTREALTON NC                   | 31.34       
2026-07-16 | 2026-07-16 | CEDAR AND PINE OUTFITTERS NOTREALTON NC          | 182.62      
2026-07-17 | 2026-07-17 | COPPERLEAF GRILL #1835 NC                        | 95.21       
2026-07-18 | 2026-07-19 | FIELDSTONE MARKE NOTREALTON NC                   | 60.67       
2026-07-19 | 2026-07-19 | BRIGHTLOOM HOME G #8913 NC                       | 62.57       
2026-07-18 | 2026-07-20 | SQ *QUILLMARK OFFICE SUPPLY NOTREALTON NC        | 250.48      
2026-07-19 | 2026-07-20 | CORNER BASKET GROCERY #5995 NC                   | 95.97       
2026-07-19 | 2026-07-20 | HARBORVIEW BISTRO NOTREALTON NC                  | 231.29      
2026-07-19 | 2026-07-21 | BRIGHTLOOM HOME G #8913 NC                       | 219.37      
2026-07-19 | 2026-07-21 | COPPERLEAF GRILL #1835 NC                        | 102.04      
2026-07-20 | 2026-07-22 | CEDAR AND PINE OUTFITTERS NOTREALTON NC          | 71.14       
2026-07-20 | 2026-07-22 | PRAIRIE GAS AND NOTREALTON NC                    | 107.49      
2026-07-22 | 2026-07-22 | CEDAR AND PINE OUTFITTERS NOTREALTON NC          | 130.88      
2026-07-22 | 2026-07-22 | HEARTH AND HARVES NOTREALTON NC                  | 138.57      
2026-07-22 | 2026-07-24 | PAYPAL *READWISE DIGITAL MAGAZINES NOTREALTON NC | 65.49       
2026-07-22 | 2026-07-24 | ROADMARK FUEL NOTREALTON NC                      | 64.21       
2026-07-24 | 2026-07-26 | COPPERLEAF GRILL #1835 NC                        | 236.77      
2026-07-26 | 2026-07-26 | BRIGHTLOOM HOME G #8913 NC                       | 278.10      
2026-07-26 | 2026-07-27 | CIRCUITRY OUTLET #1435 NC                        | 1,682.79    
2026-07-26 | 2026-07-28 | SQ *QUILLMARK OFFICE SUPPLY NOTREALTON NC        | 292.00      
2026-07-26 | 2026-07-28 | CIRCUITRY OUTLET #1435 NC                        | 1,682.79    
2026-07-28 | 2026-07-28 | ROADMARK FUEL NOTREALTON NC                      | 65.64       
2026-07-28 | 2026-07-29 | CORNER BASKET GROCERY #5995 NC                   | 172.65      
2026-07-28 | 2026-07-30 | SQ *QUILLMARK OFFICE SUPPLY NOTREALTON NC        | 231.51

=== Document 3 of 4: Order confirmation, 2026-07-09, Cardholder upload ===
Brightwire Audio
Date: 2026-07-09
Total: USD 1707.45
Thank you for your purchase

=== Document 4 of 4: Bank acknowledgement letter, 08/01/2026, First Example Bank ===
Dear Gale Templeby,

We have received your dispute and are looking into it.
Your case reference is CS-2026614-106.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Gale Templeby", "source_document": 2}, "card_last4": {"value": "3592", "source_document": 2}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "UNKNOWN", "source_document": null}, "account_opening_date": {"value": "2020-02-29", "source_document": 1}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-07-29", "source_document": 1}, "case_reference": {"value": "CS-2026614-106", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-07-06", "source_document": 2}, "posting_date": {"value": "2026-07-07", "source_document": 2}, "amount": {"value": "380.34", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *TIDEWATER APPAREL #5552 NC", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-09", "source_document": 2}, "posting_date": {"value": "2026-07-10", "source_document": 2}, "amount": {"value": "1707.45", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "PAYPAL *BRIGHTWIRE AUDIO 555-0105 NC", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-12", "source_document": 2}, "posting_date": {"value": "2026-07-14", "source_document": 2}, "amount": {"value": "222.34", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *TIDEWATER APPAREL #5552 NC", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-26", "source_document": 2}, "posting_date": {"value": "2026-07-28", "source_document": 2}, "amount": {"value": "1682.79", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "CIRCUITRY OUTLET #1435 NC", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-08-28", "resolve_by": "2026-10-27"}, {"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-08-28", "resolve_by": "2026-10-27"}, {"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-08-28", "resolve_by": "2026-10-27"}, {"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-08-28", "resolve_by": "2026-10-27"}]}`

## a-extract-r3train-1815 (settlement, layout kv, noise mixed_date_formats, out_of_order)

```text
=== Document 1 of 3: Settlement instruction summary, 15.04.2026, Settlement system export ===
Our reference: STL17152357
Instruction status: SENT
Executing broker: Placeholt Execution
Settlement type: Receive vs payment (RVP)
ISIN: ZZPT46H2TJ25
Security: QUILLFEATHER PHARMA ORD SHS
Quantity: 83809 UNITS
Settlement amount: 27,465,047.39
Currency: EUR
Trade date: 2026-04-15
Intended settlement date: 2026-04-17
Safekeeping account: SK67509843
Counterparty delivering agent: KBLTZZF0
Place of settlement (PSET): ICSDZZB1XXX

=== Document 2 of 3: MT548-style status advice, 15 Apr 2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-04-15 20:20:05 UTC
{1:F01KFDZZZB8XXXX0000000000}{2:O548UOCVZZP9XXXXN}{4:
:16R:GENL
:20C::SEME//S4763705380
:23G:INST
:98C::PREP//20260415201905
:16R:LINK
:20C::RELA//STL17152357
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPT46H2TJ25
:36B::SETT//UNIT/83809,
:98A::SETT//20260417
:16S:SETTRAN
-}

=== Document 3 of 3: MT548-style status advice, 15.04.2026, Sub-custodian Example via SWIFT ===
RCVD 2026-04-15 17:02:44 INPUT QUEUE CUSTODY-IN
{1:F01KFDZZZB8XXXX0000000000}{2:O548UOCVZZP9XXXXN}{4:
:16R:GENL
:20C::SEME//S5102657596
:23G:INST
:98C::PREP//20260415170211
:16R:LINK
:20C::RELA//STL17152357
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPT46H2TJ25
:36B::SETT//UNIT/83809,
:98A::SETT//20260417
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL17152357", "source_document": 1}, "safekeeping_account": {"value": "SK67509843", "source_document": 1}, "isin": {"value": "ZZPT46H2TJ25", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "83809", "source_document": 1}, "settlement_amount": {"value": "27465047.39", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-04-15", "source_document": 1}, "intended_settlement_date": {"value": "2026-04-17", "source_document": 1}, "counterparty_bic": {"value": "KBLTZZF0", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-04-15T17:02:44", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-04-15T20:20:05", "source_document": 2}], "latest_status": {"value": "matched", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1288 (settlement, layout screen, noise mixed_date_formats, out_of_order)

```text
=== Document 1 of 3: Settlement instruction summary, 04/06/2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE.................. STL43291352
INSTRUCTION STATUS............. SENT
FUND / CLIENT.................. Examplegate Asset Management
EXECUTING BROKER............... Placeholt Execution
SETTLEMENT TYPE................ DELIVER AGAINST PAYMENT - DVP
ISIN........................... ZZG8ZUE3N6A3
SECURITY....................... MOCKRIDGE INDUSTRIAL ORD SHS
QUANTITY....................... 29874 UNITS
SETTLEMENT AMOUNT.............. 2,955,136.08
CURRENCY....................... USD
TRADE DATE..................... 04/06/2026
INTENDED SETTLEMENT DATE....... 04/07/2026
SAFEKEEPING ACCOUNT............ SK78587397
COUNTERPARTY RECEIVING AGENT... RABNZZN9
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
OUR CUSTODIAN.................. Sub-custodian Example

=== Document 2 of 3: MT548-style status advice, 2026-04-06, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-04-06 22:04:47
{1:F01SHFRZZO2XXXX0000000000}{2:O548UPOYZZW9XXXXN}{4:
:16R:GENL
:20C::SEME//S3767553115
:23G:INST
:16R:LINK
:20C::RELA//STL43291352
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZG8ZUE3N6A3
MOCKRIDGE INDUSTRIAL ORD SHS
:36B::SETT//UNIT/29874,
:19A::SETT//USD2955136,08
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260407
:98A::TRAD//20260406
:16R:SETPRTY
:95P::REAG//RABNZZN9
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK78587397
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 3: sese.024-style status advice, 2026-04-06, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S5412933367</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-06T20:58:24Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL43291352</AcctOwnrTxId><AcctSvcrTxId>S5412933367</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZG8ZUE3N6A3</ISIN></FinInstrmId>
   <SttlmQty><Unit>29874</Unit></SttlmQty>
   <SttlmDt>2026-04-07</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "STL43291352", "source_document": 1}, "safekeeping_account": {"value": "SK78587397", "source_document": 1}, "isin": {"value": "ZZG8ZUE3N6A3", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "29874", "source_document": 1}, "settlement_amount": {"value": "2955136.08", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-04-06", "source_document": 1}, "intended_settlement_date": {"value": "2026-04-07", "source_document": 1}, "counterparty_bic": {"value": "RABNZZN9", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-04-06T20:58:24", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-04-06T22:04:47", "source_document": 2}], "latest_status": {"value": "matched", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1064 (settlement, layout table, noise cancel_resend, forwarded, mixed_date_formats, out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 8 Jun 2026, Settlement system export ===
Field                         | Value
------------------------------+------------------------------
Our reference                 | SI56241576
Instruction status            | CANCELLED
Fund / client                 | Draftwell Capital Partners
Executing broker              | Placeholt Execution
Settlement type               | RECEIVE AGAINST PAYMENT - RVP
ISIN                          | ZZ2LRISILV75
Security                      | FICTOR MINING ORD SHS
Quantity                      | 28,889 UNITS
Settlement amount             | 4,408,172.51
Currency                      | EUR
Trade date                    | 8 Jun 2026
Intended settlement date      | 11 Jun 2026
Safekeeping account           | SAFE-10548102
Counterparty delivering agent | VJJOZZF2XXX
Place of settlement (PSET)    | CSDEZZD2

=== Document 2 of 5: MT548-style status advice, 10 Jun 2026, Global Custody Example via SWIFT ===
RCVD 2026-06-10 06:58:24 INPUT QUEUE CUSTODY-IN
{1:F01OGWCZZJ5XXXX0000000000}{2:O548PTSSZZR9XXXXN}{4:
:16R:GENL
:20C::SEME//GC2465896581
:23G:INST
:16R:LINK
:20C::RELA//INS32681037
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CYCL
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ2LRISILV75
FICTOR MINING ORD SHS
:36B::SETT//UNIT/28889,
:19A::SETT//EUR4408172,51
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260610
:98A::TRAD//20260608
:16R:SETPRTY
:95P::DEAG//VJJOZZF2XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZD2
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SAFE-10548102
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 5: Settlement instruction summary, 08.06.2026, Settlement system export ===
Field                         | Value
------------------------------+------------------------------
Our reference                 | INS32681037
Instruction status            | LIVE
Replaces                      | SI56241576 (cancelled)
Fund / client                 | Draftwell Capital Partners
Executing broker              | Placeholt Execution
Settlement type               | RECEIVE AGAINST PAYMENT - RVP
ISIN                          | ZZ2LRISILV75
Security                      | FICTOR MINING ORD SHS
Quantity                      | 28889 UNITS
Settlement amount             | 4,408,172.51
Currency                      | EUR
Trade date                    | 8 Jun 2026
Intended settlement date      | 10 Jun 2026
Safekeeping account           | SAFE-10548102
Counterparty delivering agent | VJJOZZF2XXX
Place of settlement (PSET)    | CSDEZZD2

=== Document 4 of 5: MT548-style status advice, 8 Jun 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-06-08 06:59:46 UTC
{1:F01OGWCZZJ5XXXX0000000000}{2:O548PTSSZZR9XXXXN}{4:
:16R:GENL
:20C::SEME//CST9283755264
:23G:INST
:16R:LINK
:20C::RELA//SI56241576
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ2LRISILV75
:36B::SETT//UNIT/28889,
:98A::SETT//20260611
:16S:SETTRAN
-}

=== Document 5 of 5: Custodian email, 2026-06-08, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref INS32681037

Forwarding for the case file.

---------- Forwarded message ----------
From: settlements@global.example
Date: 2026-06-08

> <AppHdr><BizMsgIdr>S3971109540</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-08T18:34:46Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>INS32681037</AcctOwnrTxId><AcctSvcrTxId>S3971109540</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZ2LRISILV75</ISIN></FinInstrmId>
>    <SttlmQty><Unit>28889</Unit></SttlmQty>
>    <SttlmDt>2026-06-10</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>
```

Gold: `{"instruction_reference": {"value": "INS32681037", "source_document": 3}, "safekeeping_account": {"value": "SAFE-10548102", "source_document": 3}, "isin": {"value": "ZZ2LRISILV75", "source_document": 3}, "settlement_type": {"value": "RVP", "source_document": 3}, "quantity": {"value": "28889", "source_document": 3}, "settlement_amount": {"value": "4408172.51", "source_document": 3}, "currency": {"value": "EUR", "source_document": 3}, "trade_date": {"value": "2026-06-08", "source_document": 3}, "intended_settlement_date": {"value": "2026-06-10", "source_document": 3}, "counterparty_bic": {"value": "VJJOZZF2XXX", "source_document": 3}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 3}, "status_timeline": [{"status": "matched", "reason_codes": [], "timestamp": "2026-06-08T18:34:46", "source_document": 5}, {"status": "pending", "reason_codes": ["CYCL"], "timestamp": "2026-06-10T06:58:24", "source_document": 2}], "latest_status": {"value": "pending", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "instruction_reference", "documents": [1, 3, 4], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "intended_settlement_date", "documents": [1, 3, 4], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`

## a-extract-r3train-1312 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats, ocr, wrapped_table)

```text
=== Document 1 of 4: Letter, 2026-06-03, Cardholder ===
Nia Notreal
2894 Demo Drive
Exampleport WA 00093

June 3, 2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I paid Ridgeway Auto Repair for $249.73 on 05/13/2026 for a booking that never happened. They kept the car for a week and then said the repair had not been done. The booking reference was BK-589499. I paid in cash at Juniper Noodle Bar for $208.52 on 2026-05-16, but they also charged my card. The cashier said the card payment had failed, so I paid cash. I have the cash receipt with the shop's stamp. This is on my debit card.

If you need me to fill in a form, please send it to me. I have been a customer for years and this is the first time I have had to do this. I tried to sort this out myself first but I am getting nowhere.

Yours faithfully,
Nia Notreal

=== Document 2 of 4: Statement extract, 06/01/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Nia Notreal
Card number: XXXX-XXXX-XXXX-9136
Statement date: 06/01/2026
Statement period: 05/02/2026 to 06/01/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                  | Amount (USD)
-----------+------------+------------+------------------------------+-------------
05/03/2026 | 05/03/2026 | 6742519631 | SALTGRASS KITCHEN            | 37.89       
           |            |            | EXAMPLEPORT WA               |             
05/04/2026 | 05/03/2026 | 1645541158 | KETTLEBELL ONLINE 555-0184   | 80.25       
           |            |            | WA                           |             
05/07/2026 | 05/06/2026 | 9278755086 | HARBORVIEW BISTRO            | 121.45      
           |            |            | EXAMPLEPORT WA               |             
05/08/2026 | 05/06/2026 | 7720260639 | SQ *CEDAR AND PINE           | 139.48      
           |            |            | OUTFITTERS EXAMPLEPORT WA    |             
05/09/2026 | 05/09/2026 | 4448945468 | FIELDSTONE MARKET            | 58.73       
           |            |            | EXAMPLEPORT WA               |             
05/13/2026 | 05/13/2026 | 3310461161 | SQ *TIDEWATER APPAREL        | 383.24      
           |            |            | EXAMPLEPORT WA               |             
05/14/2026 | 05/13/2026 | 9251660715 | SQ *RIDGEWAY AUTO REPAIR     | 249.73      
           |            |            | #649 WA                      |             
05/15/2026 | 05/15/2026 | 5451436446 | PRAIRIE GAS AND #9820 WA     | 77.90       
05/16/2026 | 05/15/2026 | 1003320993 | PAYPAL *CEDARLINE STREAMING  | 18.86       
           |            |            | cedarline.example WA         |             
05/18/2026 | 05/16/2026 | 5094995895 | JUNIPER NOODLE BAR           | 208.52      
           |            |            | EXAMPLEPORT WA               |             
05/20/2026 | 05/18/2026 | 9143989732 | ORCHARD TABLE EXAMPLEPORT WA | 207.41      
05/20/2026 | 05/19/2026 | 9187136996 | ORCHARD TABLE EXAMPLEPORT WA | 101.27      
05/26/2026 | 05/26/2026 | 3910027835 | PRAIRIE GAS AND #9820 WA     | 91.67       
05/27/2026 | 05/26/2026 | 4651517662 | ROADMARK FUEL EXAMPLEPORT WA | 26.80

=== Document 3 of 4: Merchant reply, 2026-06-04, Juniper Noodle Bar ===
From: care@juniper.example
To: nia.notreal@example.org
Date: 2026-06-04
Subject: Your request

Dear Nia Notreal,

Thank you for contacting Juniper Noodle Bar customer care about your payment of 208.52 USD on 05/16/2026.
We have reviewed your request and must decline it under our terms.
Our till records show the payment was completed in store and a receipt was issued at the time.
If you have any further questions, reply to this email and keep the receipt number in the subject line.

Receipt number: 2058-783

Kind regards,
Juniper Noodle Bar Customer Care

=== Document 4 of 4: Order confirmation, 2026-05-13, Cardholder upload ===
Ridgeway Auto Repair
Date: 2026-05-13
Total: $249.73
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Nia Notreal", "source_document": 2}, "card_last4": {"value": "9136", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-06-01", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "letter", "source_document": 1}, "notice_date": {"value": "2026-06-03", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-05-13", "source_document": 2}, "posting_date": {"value": "2026-05-14", "source_document": 2}, "amount": {"value": "249.73", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *RIDGEWAY AUTO REPAIR #649 WA", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-16", "source_document": 2}, "posting_date": {"value": "2026-05-18", "source_document": 2}, "amount": {"value": "208.52", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "JUNIPER NOODLE BAR EXAMPLEPORT WA", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "paid_by_other_means", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 3}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-AP-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-07-31", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-06-17", "resolve_by": "2026-07-18"}]}`
