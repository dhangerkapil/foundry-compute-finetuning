# Review sample, round 3 (generator 1.5.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 6. Verdicts are in data/REVIEW.md.

## a-extract-r3train-1451 (settlement, layout screen, noise mixed_date_formats, out_of_order)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-03-30, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. INS47819920
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Sampleton Brokers
SETTLEMENT TYPE................ DELIVER FREE - DFP
ISIN........................... ZZV3JHK00UQ9
SECURITY....................... QUILLFEATHER PHARMA ORD
QUANTITY....................... 94,019 UNITS
SETTLEMENT AMOUNT.............. n/a (free of payment)
TRADE DATE..................... 2026-03-30
INTENDED SETTLEMENT DATE....... 2026-04-01
SAFEKEEPING ACCOUNT............ SK67945584
COUNTERPARTY RECEIVING AGENT... VEWFZZF3
PLACE OF SETTLEMENT (PSET)..... ICSDZZB1XXX
FRONT OFFICE TRADE ID.......... TRD-4437128
BOOK........................... CLIENT-SEG-07
INSTRUCTION ENTERED BY......... PE49
MATCHING....................... Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 30/03/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4352605999</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-30T14:49:32Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS47819920</AcctOwnrTxId><AcctSvcrTxId>GC4352605999</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZV3JHK00UQ9</ISIN></FinInstrmId>
   <SttlmQty><Unit>94019</Unit></SttlmQty>
   <SttlmDt>2026-04-01</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 2026-04-01, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-04-01 06:27:48 UTC
{1:F01PECGZZG3XXXX0000000000}{2:O548OPRUZZF6XXXXN}{4:
:16R:GENL
:20C::SEME//GC2999955407
:23G:INST
:98C::PREP//20260401062438
:16R:LINK
:20C::RELA//INS47819920
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16R:REAS
:24B::PEND//NARR
:70D::REAS//CPTY ADVISES SETTLEMENT EXPECTED NEXT BUSINESS DAY
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZV3JHK00UQ9
:36B::SETT//UNIT/94019,
:36B::PSTA//UNIT/73600,
:36B::RSTA//UNIT/20419,
:98A::SETT//20260401
:16S:SETTRAN
-}

=== Document 4 of 4: sese.024-style status advice, 2026-03-30, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC8776383827</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-30T20:55:17Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS47819920</AcctOwnrTxId><AcctSvcrTxId>GC8776383827</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZV3JHK00UQ9</ISIN></FinInstrmId>
   <SttlmQty><Unit>94019</Unit></SttlmQty>
   <SttlmDt>2026-04-01</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "INS47819920", "source_document": 1}, "safekeeping_account": {"value": "SK67945584", "source_document": 1}, "isin": {"value": "ZZV3JHK00UQ9", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "94019", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-03-30", "source_document": 1}, "intended_settlement_date": {"value": "2026-04-01", "source_document": 1}, "counterparty_bic": {"value": "VEWFZZF3", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-03-30T14:49:32", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-03-30T20:55:17", "source_document": 4}, {"status": "partially_settled", "reason_codes": ["PART", "NARR"], "timestamp": "2026-04-01T06:27:48", "source_document": 3}], "latest_status": {"value": "partially_settled", "source_document": 3}, "settled_quantity": {"value": "73600", "source_document": 3}, "remaining_quantity": {"value": "20419", "source_document": 3}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1225 (settlement, layout table, noise none)

```text
=== Document 1 of 4: Settlement instruction summary, June 30, 2026, Settlement system export ===
Field                         | Value
------------------------------+----------------------------
Our reference                 | STL26887751
Instruction status            | SENT
Fund / client                 | Testwood Wealth
Executing broker              | Placeholt Execution
Settlement type               | RVP
ISIN                          | ZZ76978XEIG4
Security                      | QUILLFEATHER PHARMA ORD SHS
Quantity                      | 92,000 UNITS
Settlement amount             | 31,802,560.00
Currency                      | USD
Intended settlement date      | 2026-06-30
Safekeeping account           | SK69906849
Counterparty delivering agent | BUFBZZA3001
Place of settlement (PSET)    | CSDUZZN1

=== Document 2 of 4: MT548-style status advice, June 30, 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-06-30 03:50:21
{1:F01LZGGZZD6XXXX0000000000}{2:O548WTDQZZR5XXXXN}{4:
:16R:GENL
:20C::SEME//S4811675094
:23G:INST
:16R:LINK
:20C::RELA//STL26887751
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ76978XEIG4
:36B::SETT//UNIT/92000,
:98A::SETT//20260630
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, June 30, 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-06-30 06:59:13
{1:F01LZGGZZD6XXXX0000000000}{2:O548WTDQZZR5XXXXN}{4:
:16R:GENL
:20C::SEME//S3412928055
:23G:INST
:16R:LINK
:20C::RELA//STL26887751
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//SAFE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ76978XEIG4
:36B::SETT//UNIT/92000,
:98A::SETT//20260630
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, June 30, 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-06-30 12:40:47
{1:F01LZGGZZD6XXXX0000000000}{2:O548WTDQZZR5XXXXN}{4:
:16R:GENL
:20C::SEME//S7500430600
:23G:INST
:98C::PREP//20260630124021
:16R:LINK
:20C::RELA//STL26887751
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//MONY
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ76978XEIG4
:36B::SETT//UNIT/92000,
:98A::SETT//20260630
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL26887751", "source_document": 1}, "safekeeping_account": {"value": "SK69906849", "source_document": 1}, "isin": {"value": "ZZ76978XEIG4", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "92000", "source_document": 1}, "settlement_amount": {"value": "31802560.00", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-06-30", "source_document": 1}, "counterparty_bic": {"value": "BUFBZZA3001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-06-30T03:50:21", "source_document": 2}, {"status": "unmatched", "reason_codes": ["SAFE"], "timestamp": "2026-06-30T06:59:13", "source_document": 3}, {"status": "pending", "reason_codes": ["MONY"], "timestamp": "2026-06-30T12:40:47", "source_document": 4}], "latest_status": {"value": "pending", "source_document": 4}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1258 (descriptor, layout form, noise mixed_order)

```text
Raw descriptor: QPAY*TEMPLEBY SMOKE SHOP SYNTHFIELD IL
Amount: 129.88
Date: 2026-04-11
```

Gold: `{"merchant_name": "Templeby Smoke Shop", "aggregator": "QPAY", "city": "Synthfield", "state": "IL", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "aggregated"}`

## a-extract-r3train-0412 (descriptor, layout form, noise none)

```text
Raw descriptor: SYNTHBY FOOTWEAR STORE example.com/synthbyfootwearstore
Amount: 318.99
Date: 2026-08-15
```

Gold: `{"merchant_name": "Synthby Footwear Store", "aggregator": "none", "city": "UNKNOWN", "state": "UNKNOWN", "country": "UNKNOWN", "phone": "UNKNOWN", "url": "example.com/synthbyfootwearstore", "store_number": "UNKNOWN", "channel": "online", "descriptor_type": "direct"}`

## a-extract-r3train-1654 (descriptor, layout form, noise truncated)

```text
Raw descriptor: TRIALBY DESIGN & SURVE example.com/trialbydesignsurvey DEMO FALLS MN
Amount: 1,097.38
Date: 2026-05-27
```

Gold: `{"merchant_name": "Trialby Design & Surve", "aggregator": "none", "city": "Demo Falls", "state": "MN", "country": "US", "phone": "UNKNOWN", "url": "example.com/trialbydesignsurvey", "store_number": "UNKNOWN", "channel": "online", "descriptor_type": "direct"}`

## a-extract-r3train-0074 (descriptor, layout table, noise none)

```text
Date       | Description                                                                   | Amount
-----------+-------------------------------------------------------------------------------+-------
06/02/2026 | DRAFTWELL MAIL & RETAIL RECURRING draftwellmailretail.example 512-555-0147 GA | 760.04
```

Gold: `{"merchant_name": "Draftwell Mail & Retail", "aggregator": "none", "city": "UNKNOWN", "state": "GA", "country": "US", "phone": "512-555-0147", "url": "draftwellmailretail.example", "store_number": "UNKNOWN", "channel": "recurring", "descriptor_type": "direct"}`

## a-extract-r3train-1461 (dispute, layout contacts_first/posted_only, noise correction, mixed_date_formats)

```text
=== Document 1 of 6: Web dispute form, July 15, 2026, Cardholder ===
Submitted: 15 Jul 2026
Name: Otto Trialby
Contact phone: (312) 555-0175
What happened: The filing cabinet I bought from Quillmark Office Supply for $115.93 never turned up. I ordered it online. The order number was ORD-581382 and delivery was promised within a week. I asked Quillmark Office Supply for my money back and they refused. This is on my credit card.
Anything else: Can you confirm you have received this and tell me what happens next?

=== Document 2 of 6: Web dispute form, 27 Jul 2026, Cardholder ===
Submitted: 2026-07-27
Name: Otto Trialby
Contact phone: (217) 555-0112
What happened: I am writing again about the charge I reported. I have not heard anything yet, so I am chasing this. Correction to my earlier message: the Quillmark Office Supply charge is 116.93 USD, not 115.93 USD.
Anything else: I keep my receipts, so I can send anything you need.

=== Document 3 of 6: Call note, 2026-08-03, Contact centre ===
CALL NOTE | agent: Sam O. | caller: Otto Trialby | 2026-08-03
- Caller verified via security questions as Otto Trialby.
- Caller states: I am getting in touch again about the charge I reported.
- Following up as promised.
- Explained provisional credit process. Caller understood.
- Call duration 24 min. Wrap code: DISPUTE-INTAKE.

=== Document 4 of 6: Statement extract, 2026-05-05, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Otto Trialby
Card number: XXXX-XXXX-XXXX-1933
Closing date: 2026-05-05
Statement period: 2026-04-05 to 2026-05-05
All amounts in USD.

Posted     | Description                                  | Amount (USD)
-----------+----------------------------------------------+-------------
2026-04-06 | FIELDSTONE MARKET #4623 IL                   | 50.70       
2026-04-06 | HEARTH AND HARVEST FOODS SYNTHFIELD IL       | 182.78      
2026-04-09 | QUILLMARK OFFICE SUPPLY 555-0141 IL          | 116.93      
2026-04-09 | CEDARLINE STREAMING cedarline.example IL     | 29.99       
2026-04-11 | PAYMENT - THANK YOU                          | 403.22 CR   
2026-04-15 | PRAIRIE GAS AND GO SYNTHFIELD IL             | 25.84       
2026-04-15 | TIDEWATER APPAREL #8928 IL                   | 307.77      
2026-04-18 | CORNER BASKET G SYNTHFIELD IL                | 168.51      
2026-04-20 | NORTHWAVE WIRELESS 555-0101 IL               | 50.00       
2026-04-20 | TST* JUNIPER NOODLE BAR #5517 IL             | 156.39      
2026-04-21 | CORNER BASKET G SYNTHFIELD IL                | 133.27      
2026-04-21 | PRAIRIE GAS AND GO SYNTHFIELD IL             | 51.58       
2026-04-22 | HEARTH AND HARVEST FOODS SYNTHFIELD IL       | 169.77      
2026-04-23 | CORNER BASKET G SYNTHFIELD IL                | 33.97       
2026-04-23 | FIELDSTONE MARKET #4623 IL                   | 159.65      
2026-04-23 | SQ *FERNHILL GARDEN CE SYNTHFIELD IL         | 361.50      
2026-04-24 | PRAIRIE GAS AND GO SYNTHFIELD IL             | 108.71      
2026-04-24 | PRAIRIE GAS AND GO SYNTHFIELD IL             | 107.98      
2026-04-25 | SQ *SALTGRASS KITCHEN SYNTHFIELD IL          | 83.32       
2026-04-26 | CORNER BASKET G SYNTHFIELD IL                | 90.64       
2026-04-27 | TST* LANTERN STREET DINER #5804 IL           | 177.20      
2026-04-28 | ROADMARK FUEL #5368 IL                       | 73.02       
2026-04-29 | PRAIRIE GAS AND GO SYNTHFIELD IL             | 24.62       
2026-04-30 | KEYSTONE AUTO INSURANCE WWW.KEYSTONE.EXAMPLE | 112.75      
2026-04-30 | TST* HARBORVIEW BISTR SYNTHFIELD IL          | 20.88       
2026-05-02 | SQ *FERNHILL GARDEN CE SYNTHFIELD IL         | 197.29      
2026-05-02 | MARLOW SHOE CO SYNTHFIELD IL                 | 207.67      
2026-05-02 | SQ *FERNHILL GARDEN CE SYNTHFIELD IL         | 331.50

=== Document 5 of 6: Merchant reply, 07/24/2026, Quillmark Office Supply ===
From: care@quillmark.example
To: otrialby@example.net
Date: 07/24/2026
Subject: Your request

Dear Otto Trialby,

Thank you for contacting Quillmark Office Supply customer care about your payment of 116.93 USD on 6 Apr 2026.
We cannot refund the full amount, but as a goodwill gesture we can offer a partial refund.
We have agreed to refund $50.00 to your card. Please allow 5 to 10 business days for it to appear.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-690780

Kind regards,
Quillmark Office Supply Customer Care

=== Document 6 of 6: Order confirmation, 2026-04-06, Cardholder upload ===
Quillmark Office Supply
Date: 2026-04-06
Total: $116.93
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Otto Trialby", "source_document": 4}, "card_last4": {"value": "1933", "source_document": 4}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-05-05", "source_document": 4}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 1}, "notice_date": {"value": "2026-07-15", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-04-06", "source_document": 5}, "posting_date": {"value": "2026-04-09", "source_document": 4}, "amount": {"value": "116.93", "source_document": 4}, "currency": {"value": "USD", "source_document": 4}, "merchant_as_on_statement": {"value": "QUILLMARK OFFICE SUPPLY 555-0141 IL", "source_document": 4}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 5}, "refund_amount": {"value": "50.00", "source_document": 5}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 4], "authoritative_document": 4, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}, {"field": "transactions[0].merchant_response", "documents": [1, 5], "authoritative_document": 5, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-07-04", "notice_timely": "no", "acknowledge_by": "2026-08-14", "resolve_by": "2026-10-13"}]}`

## a-extract-r3val-0155 (settlement, layout kv, noise duplicate_advice, mixed_date_formats, out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 25.06.2026, Settlement system export ===
Our reference: STL89164821
Instruction status: LIVE
Executing broker: Placeholt Execution
Settlement type: RECEIVE AGAINST PAYMENT - RVP
ISIN: ZZE41AJ54DS7
Security: DEMOWORTH RETAIL ORD
Quantity: 39,500 UNITS
Settlement amount: 4,042,430.00
Currency: EUR
Trade date: 25.06.2026
Intended settlement date: 29.06.2026
Safekeeping account: 39633102
Counterparty delivering agent: FTVFZZE1001
Place of settlement (PSET): ICSDZZB1XXX

=== Document 2 of 5: MT548-style status advice, 25.06.2026, Sub-custodian Example via SWIFT ===
RCVD 2026-06-25 23:19:27 INPUT QUEUE CUSTODY-IN
{1:F01SUALZZO8XXXX0000000000}{2:O548XLMEZZB9XXXXN}{4:
:16R:GENL
:20C::SEME//S4115338132
:23G:INST
:98C::PREP//20260625231904
:16R:LINK
:20C::RELA//STL89164821
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16R:REAS
:24B::CAND//NARR
:70D::REAS//CHASED COUNTERPARTY, NO RESPONSE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZE41AJ54DS7
:36B::SETT//UNIT/39500,
:98A::SETT//20260629
:16S:SETTRAN
-}

=== Document 3 of 5: MT548-style status advice, 25.06.2026, Sub-custodian Example via SWIFT (re-delivered) ===
RCVD 2026-06-25 23:59:59 INPUT QUEUE CUSTODY-IN
{1:F01SUALZZO8XXXX0000000000}{2:O548XLMEZZB9XXXXN}{4:
:16R:GENL
:20C::SEME//S4115338132
:23G:INST
:98C::PREP//20260625231904
:16R:LINK
:20C::RELA//STL89164821
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16R:REAS
:24B::CAND//NARR
:70D::REAS//CHASED COUNTERPARTY, NO RESPONSE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZE41AJ54DS7
:36B::SETT//UNIT/39500,
:98A::SETT//20260629
:16S:SETTRAN
-}{5:{PDE:}}

=== Document 4 of 5: MT548-style status advice, 25.06.2026, Sub-custodian Example via SWIFT ===
RCVD 2026-06-25 16:59:41 INPUT QUEUE CUSTODY-IN
{1:F01SUALZZO8XXXX0000000000}{2:O548XLMEZZB9XXXXN}{4:
:16R:GENL
:20C::SEME//S5482579513
:23G:INST
:16R:LINK
:20C::RELA//STL89164821
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DEPT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZE41AJ54DS7
DEMOWORTH RETAIL ORD
:36B::SETT//UNIT/39500,
:19A::SETT//EUR4042430,00
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260629
:98A::TRAD//20260625
:16R:SETPRTY
:95P::DEAG//FTVFZZE1001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//39633102
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 5 of 5: MT548-style status advice, 25 Jun 2026, Sub-custodian Example via SWIFT ===
RCVD 2026-06-25 16:08:24 INPUT QUEUE CUSTODY-IN
{1:F01SUALZZO8XXXX0000000000}{2:O548XLMEZZB9XXXXN}{4:
:16R:GENL
:20C::SEME//S3693079275
:23G:INST
:16R:LINK
:20C::RELA//STL89164821
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZE41AJ54DS7
DEMOWORTH RETAIL ORD
:36B::SETT//UNIT/39500,
:19A::SETT//EUR4042430,00
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260629
:98A::TRAD//20260625
:16R:SETPRTY
:95P::DEAG//FTVFZZE1001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//39633102
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL89164821", "source_document": 1}, "safekeeping_account": {"value": "39633102", "source_document": 1}, "isin": {"value": "ZZE41AJ54DS7", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "39500", "source_document": 1}, "settlement_amount": {"value": "4042430.00", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-06-25", "source_document": 1}, "intended_settlement_date": {"value": "2026-06-29", "source_document": 1}, "counterparty_bic": {"value": "FTVFZZE1001", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-06-25T16:08:24", "source_document": 5}, {"status": "unmatched", "reason_codes": ["DEPT"], "timestamp": "2026-06-25T16:59:41", "source_document": 4}, {"status": "cancelled", "reason_codes": ["CANI", "NARR"], "timestamp": "2026-06-25T23:19:27", "source_document": 2}], "latest_status": {"value": "cancelled", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0998 (dispute, layout statement_first/posted_only, noise duplicate_attachment, mixed_date_formats)

```text
=== Document 1 of 4: Statement extract, 03/18/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Jun Proxley
Card number: XXXX-XXXX-XXXX-3887
Closing date: 03/18/2026
Statement period: 02/16/2026 to 03/18/2026
All amounts in USD.

Posted     | Description                                          | Amount (USD)
-----------+------------------------------------------------------+-------------
02/17/2026 | MARLOW SHOE CO STUBBSVILLE GA                        | 74.84       
02/19/2026 | ROADMARK FUEL STUBBSVILLE GA                         | 81.69       
02/21/2026 | FIELDSTONE MARKET STUBBSVILLE GA                     | 182.26      
02/23/2026 | BRIGHTLOOM HOME GOODS STUBBSVILLE GA                 | 256.05      
02/24/2026 | TIDEWATER APPAR STUBBSVILLE GA                       | 227.81      
02/26/2026 | PAYPAL *PINECREST FITNESS CLUB 555-0178 GA           | 7.99        
02/26/2026 | ROADMARK FUEL STUBBSVILLE GA                         | 54.28       
02/27/2026 | TIDEWATER APPAR STUBBSVILLE GA                       | 238.06      
02/28/2026 | ROADMARK FUEL STUBBSVILLE GA                         | 67.97       
03/01/2026 | SQ *QUILLMARK OFFICE SUPPLY STUBBSVILLE GA           | 53.64       
03/02/2026 | MERIDIAN CAR RENTAL meridian.example GA              | 193.90      
03/03/2026 | COPPERLEAF GRILL STUBBSVILLE GA                      | 215.04      
03/05/2026 | SQ *JUNIPER NOODLE BAR STUBBSVILLE GA                | 31.42       
03/05/2026 | FERNHILL GARDEN STUBBSVILLE GA                       | 71.07       
03/05/2026 | NORTHWAVE WIRELES 555-0133 GA                        | 50.00       
03/06/2026 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 153.94      
03/06/2026 | KEYSTONE AUTO INSURANCE keystone.example GA          | 112.75      
03/07/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA              | 23.82       
03/09/2026 | FIELDSTONE MARKET STUBBSVILLE GA                     | 103.93      
03/12/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA              | 102.24      
03/12/2026 | PRAIRIE GAS AND STUBBSVILLE GA                       | 105.59      
03/13/2026 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 86.66       
03/13/2026 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 30.03       
03/16/2026 | FIBREWAVE BROADBAND fibrewave.example GA             | 29.99       
03/17/2026 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 16.35       
03/17/2026 | PAYPAL *CLOUDNEST STORAGE PLAN WWW.CLOUDNEST.EXAMPLE | 17.99

=== Document 2 of 4: Secure app message, 17 Mar 2026, Cardholder ===
Secure message from Jun Proxley via mobile app, 03/17/2026
Topic: Dispute a transaction

Meridian Car Rental confirmed a refund of $193.90 for my purchase, but it has not appeared on my account. It still has not appeared. This is on my debit card. This has caused me a lot of stress and I would like it resolved.

=== Document 3 of 4: Refund confirmation, 03/06/2026, Cardholder upload ===
Meridian Car Rental refund notice
Refund amount: $193.90
Refund reference: RF3875334
Issued to card: XXXX-XXXX-XXXX-3887

=== Document 4 of 4: Refund confirmation (second copy), 03/06/2026, Attachment ===
Meridian Car Rental refund notice
Refund amount: $193.90
Refund reference: RF3875334
Issued to card: XXXX-XXXX-XXXX-3887
```

Gold: `{"cardholder_name": {"value": "Jun Proxley", "source_document": 1}, "card_last4": {"value": "3887", "source_document": 1}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-03-18", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "mobile_app", "source_document": 2}, "notice_date": {"value": "2026-03-17", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-03-02", "source_document": 1}, "amount": {"value": "193.90", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "MERIDIAN CAR RENTAL meridian.example GA", "source_document": 1}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "refund_not_credited", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 3}, "refund_amount": {"value": "193.90", "source_document": 3}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-RC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-05-17", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-03-31", "resolve_by": "2026-05-01"}]}`

## a-extract-r3train-1991 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Branch visit note, August 23, 2026, Branch ===
BRANCH VISIT NOTE, 2026-08-23, banker Tomas K.
Customer Femi Nullberg visited the branch and asked to dispute card transactions.
Customer says: The camera from Pixelgrove Store on 24 Jun 2026 arrived damaged: the battery door was broken off. I sent it straight back.
Customer says: It was an online order on their website.
Customer says: The courier's box was crushed on one side.
Customer says: I returned my purchase (Circuitry Outlet) under the return policy, and I have not been credited.
Customer says: I ordered it online.
Customer says: I can send the courier's drop-off receipt for the return.
Customer says: The return was well within their 30-day window.
Customer says: A charge from Fernhill Garden Centre is not mine.
Customer says: Nobody else has the card. I can only think the number was taken in a data breach.
Customer says: I have never shopped with Fernhill Garden Centre and I have no account with them.
Customer says: I contacted Pixelgrove Store about this and they never replied.
Customer says: I contacted Circuitry Outlet about this and they never replied.
Customer says: This is on my debit card.
Account opened 30 Jul 2023.
Case reference CS-2026863-226 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 3: Web dispute form, August 25, 2026, Cardholder ===
Submitted: 08/25/2026
Name: Femi Nullberg
Contact phone: (713) 555-0109
What happened: I am writing again about the charges I reported. I have not heard anything yet, so I am chasing this. This is on my debit card.
Anything else: How long does this usually take?

=== Document 3 of 3: Statement extract, 2026-07-14, Card system ===
Statement extract - Debit Mastercard
Cardholder: Femi Nullberg
Card number: XXXX-XXXX-XXXX-3910
Statement date: 2026-07-14
Statement period: 2026-06-13 to 2026-07-14
All amounts in USD.

Posted     | Description                 | Amount (USD)
-----------+-----------------------------+-------------
2026-06-15 | PRAIRIE GAS AND GO          | 24.87       
           | TESTVILLE TX                |             
2026-06-16 | HEARTH AND HARVEST          | 156.13      
           | TESTVILLE TX                |             
2026-06-17 | SQ *JUNIPER NOODLE B        | 54.38       
           | TESTVILLE TX                |             
2026-06-20 | FIELDSTONE MARKET TESTVILLE | 205.67      
           | TX                          |             
2026-06-20 | SALTGRASS KITCHEN TESTVILLE | 174.30      
           | TX                          |             
2026-06-21 | NORTHWAVE WIRELESS 555-0130 | 50.00       
           | TX                          |             
2026-06-23 | CORNER BASKET GROCERY       | 167.77      
           | TESTVILLE TX                |             
2026-06-23 | SQ *JUNIPER NOODLE B        | 154.97      
           | TESTVILLE TX                |             
2026-06-25 | CORNER BASKET GROCERY       | 218.94      
           | TESTVILLE TX                |             
2026-06-26 | PAYPAL *PIXELGROVE STORE    | 482.28      
           | pixelgrove.example TX       |             
2026-06-27 | PRAIRIE GAS AND GO          | 51.62       
           | TESTVILLE TX                |             
2026-06-29 | BRIGHTCELL MOBILE           | 35.00       
           | brightcell.example TX       |             
2026-07-01 | CORNER BASKET GROCERY       | 30.85       
           | TESTVILLE TX                |             
2026-07-02 | PAYPAL *CIRCUITRY OUTLET    | 229.79      
           | circuitry.example TX        |             
2026-07-03 | SQ *BRIGHTLOOM HOME GOODS   | 58.45       
           | TESTVILLE TX                |             
2026-07-03 | ROADMARK FUEL TESTVILLE TX  | 29.54       
2026-07-06 | HARBOURSIDE HOME INSURANCE  | 61.80       
           | 555-0134 TX                 |             
2026-07-07 | HEARTH AND HARVEST          | 102.98      
           | TESTVILLE TX                |             
2026-07-08 | FIELDSTONE MARKET TESTVILLE | 25.82       
           | TX                          |             
2026-07-08 | FIELDSTONE MARKET TESTVILLE | 104.82      
           | TX                          |             
2026-07-08 | SQ *ORCHARD TABLE CAFE      | 60.86       
           | TESTVILLE TX                |             
2026-07-09 | SALTGRASS KITCHEN TESTVILLE | 177.40      
           | TX                          |             
2026-07-10 | CORNER BASKET GROCERY       | 216.85      
           | TESTVILLE TX                |             
2026-07-10 | HEARTH AND HARVEST          | 86.27       
           | TESTVILLE TX                |             
2026-07-10 | CORNER BASKET GROCERY       | 101.19      
           | TESTVILLE TX                |             
2026-07-13 | FERNHILL GARDEN CENTRE      | 439.11      
           | 555-0148 TX                 |             
2026-07-14 | PAPER STATEMENT FEE         | 2.00
```

Gold: `{"cardholder_name": {"value": "Femi Nullberg", "source_document": 3}, "card_last4": {"value": "3910", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-07-14", "source_document": 3}, "account_opening_date": {"value": "2023-07-30", "source_document": 1}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-08-23", "source_document": 1}, "case_reference": {"value": "CS-2026863-226", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-06-24", "source_document": 1}, "posting_date": {"value": "2026-06-26", "source_document": 3}, "amount": {"value": "482.28", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *PIXELGROVE STORE pixelgrove.example TX", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-07-02", "source_document": 3}, "amount": {"value": "229.79", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *CIRCUITRY OUTLET circuitry.example TX", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "refund_not_credited", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-07-13", "source_document": 3}, "amount": {"value": "439.11", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "FERNHILL GARDEN CENTRE 555-0148 TX", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-RC-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-12", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-09-04", "resolve_by": "2026-10-07"}]}`
