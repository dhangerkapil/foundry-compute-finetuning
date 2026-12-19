# Review sample, round 3 (generator 1.7.1)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 9. Verdicts are in data/REVIEW.md.

## a-extract-r3train-0952 (settlement, layout kv, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, May 12, 2026, Settlement system export ===
Our reference: STL72184984
Instruction status: LIVE
Executing broker: Mockridge Markets
Settlement type: RECEIVE FREE - RFP
ISIN: ZZWV80Z54JT4
Security: EXAMPLETON HOLDINGS COM
Quantity: 169161 UNITS
Settlement amount: n/a (free of payment)
Trade date: 05/11/2026
Intended settlement date: 05/12/2026
Safekeeping account: SK20896083
Counterparty delivering agent: XERCZZN2XXX
Place of settlement (PSET): CSDUZZN2XXX
Our custodian: Global Custody Example
Front office trade ID: FO-6334333
Book: EQ-CASH-01
Instruction entered by: FR23
Matching: Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 2026-05-12, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3634071810</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-12T01:23:24Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL72184984</AcctOwnrTxId><AcctSvcrTxId>GC3634071810</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZWV80Z54JT4</ISIN></FinInstrmId>
   <SttlmQty><Unit>169161</Unit></SttlmQty>
   <SttlmDt>2026-05-12</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: Custodian email, May 12, 2026, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref STL72184984

Fwd for review.

---------- Forwarded message ----------
From: settlements@global.example
Date: May 12, 2026

> <AppHdr><BizMsgIdr>GC7343459317</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-12T03:04:58Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>STL72184984</AcctOwnrTxId><AcctSvcrTxId>GC3634071810</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZWV80Z54JT4</ISIN></FinInstrmId>
>    <SttlmQty><Unit>169161</Unit></SttlmQty>
>    <SttlmDt>2026-05-12</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 4 of 4: MT548-style status advice, 2026-05-12, Global Custody Example via SWIFT ===
RCVD 2026-05-12 09:31:54 INPUT QUEUE CUSTODY-IN
{1:F01OGFUZZI1XXXX0000000000}{2:O548JCBLZZN6XXXXN}{4:
:16R:GENL
:20C::SEME//GC1852442698
:23G:INST
:98C::PREP//20260512092759
:16R:LINK
:20C::RELA//STL72184984
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//LATE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWV80Z54JT4
:36B::SETT//UNIT/169161,
:98A::SETT//20260512
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL72184984", "source_document": 1}, "safekeeping_account": {"value": "SK20896083", "source_document": 1}, "isin": {"value": "ZZWV80Z54JT4", "source_document": 1}, "settlement_type": {"value": "RFP", "source_document": 1}, "quantity": {"value": "169161", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-05-11", "source_document": 1}, "intended_settlement_date": {"value": "2026-05-12", "source_document": 1}, "counterparty_bic": {"value": "XERCZZN2XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN2XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-05-12T01:23:24", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-05-12T03:04:58", "source_document": 3}, {"status": "pending", "reason_codes": ["LATE"], "timestamp": "2026-05-12T09:31:54", "source_document": 4}], "latest_status": {"value": "pending", "source_document": 4}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1988 (dispute, layout contacts_first/trans_post, noise duplicate_attachment, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 6: Email, May 2, 2026, Cardholder ===
From: Lena Proxley <lena.proxley@example.com>
To: disputes@bank.example
Date: May 2, 2026
Subject: Please help - wrong charges

Hello,

I see in-store purchases at Roadmark Fuel for $65.64 that I did not make. I still have the card; it must have been cloned.

The card has been in my wallet the whole time. The set of bed linen from Brightloom Home Goods on April 16, 2026 is not what the listing described: the material is not what the listing said.

I have photos of what arrived next to the listing. I offered to send it back at my own cost. I returned my purchase (Voltmere Tech for $235.28) under the return policy, and I have not been credited.

I ordered it online. I can send the courier's drop-off receipt for the return. This is on my debit card.

I would rather sort this out by email if possible. Do I need to do anything else at this point? I am traveling for work next week but can be reached by email.

Thanks,
Lena Proxley

=== Document 2 of 6: Web dispute form, May 13, 2026, Cardholder ===
Submitted: May 13, 2026
Name: Lena Proxley
Contact phone: (612) 555-0161
What happened: I am following up because the charges are still on my account.
Anything else: Please let me know what else you need from me.

=== Document 3 of 6: Statement extract, 04/24/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Lena Proxley
Card number: XXXX-XXXX-XXXX-9939
Statement date: 04/24/2026
Statement period: 03/26/2026 to 04/24/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
03/28/2026 | 03/28/2026 | FIELDSTONE MARKET #7097 MN   | 85.20       
03/29/2026 | 03/30/2026 | TIDEWATER APPARE DEMO FALLS  | 142.19      
           |            | MN                           |             
03/29/2026 | 03/30/2026 | ROADMARK FUEL DEMO FALLS MN  | 65.64       
03/30/2026 | 03/31/2026 | SALTGRASS KITCHE DEMO FALLS  | 112.91      
           |            | MN                           |             
03/30/2026 | 04/01/2026 | FIELDSTONE MARKET #7097 MN   | 115.88      
04/01/2026 | 04/02/2026 | LANTERN STREET DINER DEMO    | 112.26      
           |            | FALLS MN                     |             
04/01/2026 | 04/02/2026 | LANTERN STREET DINER DEMO    | 114.90      
           |            | FALLS MN                     |             
04/01/2026 | 04/02/2026 | PAYPAL *PINECREST FITNE      | 17.99       
           |            | 555-0167 MN                  |             
04/03/2026 | 04/04/2026 | HEARTH AND HARVEST FOODS     | 219.84      
           |            | DEMO FALLS MN                |             
04/06/2026 | 04/07/2026 | FERNHILL GARDEN CENTER DEMO  | 417.90      
           |            | FALLS MN                     |             
04/07/2026 | 04/08/2026 | PRAIRIE GAS AND GO DEMO      | 60.53       
           |            | FALLS MN                     |             
04/07/2026 | 04/09/2026 | PRAIRIE GAS AND GO DEMO      | 89.15       
           |            | FALLS MN                     |             
04/08/2026 | 04/09/2026 | HARBORSIDE HOME INSURANCE    | 38.25       
           |            | 555-0184 MN                  |             
04/09/2026 | 04/10/2026 | QUILLMARK OFFICE DEMO FALLS  | 190.40      
           |            | MN                           |             
04/09/2026 | 04/11/2026 | HARBORVIEW BISTRO DEMO       | 234.82      
           |            | FALLS MN                     |             
04/09/2026 | 04/11/2026 | PRAIRIE GAS AND GO DEMO      | 47.72       
           |            | FALLS MN                     |             
04/10/2026 | 04/12/2026 | SALTGRASS KITCHE DEMO FALLS  | 114.98      
           |            | MN                           |             
04/11/2026 | 04/12/2026 | CORNER BASKET GROCERY DEMO   | 152.24      
           |            | FALLS MN                     |             
04/13/2026 | 04/14/2026 | HEARTH AND HARVEST FOODS     | 171.51      
           |            | DEMO FALLS MN                |             
04/14/2026 | 04/14/2026 | CORNER BASKET GROCERY DEMO   | 108.63      
           |            | FALLS MN                     |             
04/14/2026 | 04/14/2026 | PRAIRIE GAS AND GO DEMO      | 57.66       
           |            | FALLS MN                     |             
04/14/2026 | 04/14/2026 | PRAIRIE GAS AND GO DEMO      | 24.41       
           |            | FALLS MN                     |             
04/13/2026 | 04/15/2026 | CORNER BASKET GROCERY DEMO   | 140.30      
           |            | FALLS MN                     |             
04/13/2026 | 04/15/2026 | HEARTH AND HARVEST FOODS     | 141.43      
           |            | DEMO FALLS MN                |             
04/15/2026 | 04/15/2026 | BRIGHTCELL MOB               | 65.00       
           |            | WWW.BRIGHTCELL.EXAMPLE       |             
04/15/2026 | 04/15/2026 | PRAIRIE GAS AND GO DEMO      | 95.62       
           |            | FALLS MN                     |             
04/14/2026 | 04/16/2026 | FIELDSTONE MARKET #7097 MN   | 185.76      
04/15/2026 | 04/16/2026 | HEARTH AND HARVEST FOODS     | 58.67       
           |            | DEMO FALLS MN                |             
04/16/2026 | 04/16/2026 | CORNER BASKET GROCERY DEMO   | 107.51      
           |            | FALLS MN                     |             
04/16/2026 | 04/16/2026 | PRAIRIE GAS AND GO DEMO      | 102.21      
           |            | FALLS MN                     |             
04/16/2026 | 04/16/2026 | SP BRIGHTLOOM HOME GOODS     | 137.05      
           |            | brightloom.example MN        |             
04/15/2026 | 04/17/2026 | HEARTH AND HARVEST FOODS     | 215.49      
           |            | DEMO FALLS MN                |             
04/17/2026 | 04/17/2026 | FIELDSTONE MARKET #7097 MN   | 149.31      
04/17/2026 | 04/17/2026 | PRAIRIE GAS AND GO DEMO      | 92.15       
           |            | FALLS MN                     |             
04/17/2026 | 04/18/2026 | HARBORVIEW BISTRO DEMO       | 142.91      
           |            | FALLS MN                     |             
04/18/2026 | 04/18/2026 | PRAIRIE GAS AND GO DEMO      | 106.28      
           |            | FALLS MN                     |             
04/17/2026 | 04/19/2026 | HEARTH AND HARVEST FOODS     | 13.18       
           |            | DEMO FALLS MN                |             
04/18/2026 | 04/19/2026 | PRAIRIE GAS AND GO DEMO      | 30.70       
           |            | FALLS MN                     |             
04/19/2026 | 04/19/2026 | MARLOW SHOE CO DEMO FALLS MN | 164.41      
04/19/2026 | 04/20/2026 | CLOUDNEST STORA              | 17.99       
           |            | WWW.CLOUDNEST.EXAMPLE        |             
04/19/2026 | 04/20/2026 | PRAIRIE GAS AND GO DEMO      | 33.87       
           |            | FALLS MN                     |             
04/19/2026 | 04/21/2026 | PRAIRIE GAS AND GO DEMO      | 46.67       
           |            | FALLS MN                     |             
04/19/2026 | 04/21/2026 | PAYPAL *VOLTMERE TECH        | 235.28      
           |            | voltmere.example MN          |             
04/21/2026 | 04/21/2026 | ORCHARD TABLE DEMO FALLS MN  | 199.86      
04/21/2026 | 04/21/2026 | SQ *JUNIPER NOODLE BAR DEMO  | 59.17       
           |            | FALLS MN                     |             
04/20/2026 | 04/22/2026 | HEARTH AND HARVEST FOODS     | 144.27      
           |            | DEMO FALLS MN                |             
04/22/2026 | 04/22/2026 | PRAIRIE GAS AND GO DEMO      | 87.97       
           |            | FALLS MN                     |             
04/22/2026 | 04/22/2026 | PRAIRIE GAS AND GO DEMO      | 47.32       
           |            | FALLS MN                     |             
04/21/2026 | 04/23/2026 | PRAIRIE GAS AND GO DEMO      | 63.28       
           |            | FALLS MN                     |             
04/22/2026 | 04/23/2026 | HEARTH AND HARVEST FOODS     | 188.87      
           |            | DEMO FALLS MN                |             
04/22/2026 | 04/23/2026 | PRAIRIE GAS AND GO DEMO      | 94.81       
           |            | FALLS MN                     |

=== Document 4 of 6: Merchant reply, 2026-05-10, Voltmere Tech ===
From: care@voltmere.example
To: lena.proxley@example.com
Date: 2026-05-10
Subject: Your request

Dear Lena Proxley,

Thank you for contacting Voltmere Tech customer care about your payment of $235.28 on April 19, 2026.
We have looked into this and agree that a refund is due.
We have agreed to refund $235.28 to your card. Your card issuer may take a few days to post it.
Any questions, just reply to this email with your order reference.

Order reference: ORD-908866

Kind regards,
Voltmere Tech Customer Care

=== Document 5 of 6: Order confirmation, April 16, 2026, Attachment ===
Brightloom Home Goods
Date: April 16, 2026
Total: 137.05 USD
Thank you for your purchase

=== Document 6 of 6: Order confirmation (second copy), April 16, 2026, Attachment ===
Brightloom Home Goods
Date: April 16, 2026
Total: 137.05 USD
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Lena Proxley", "source_document": 3}, "card_last4": {"value": "9939", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-04-24", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "email", "source_document": 1}, "notice_date": {"value": "2026-05-02", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-03-29", "source_document": 3}, "posting_date": {"value": "2026-03-30", "source_document": 3}, "amount": {"value": "65.64", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "ROADMARK FUEL DEMO FALLS MN", "source_document": 3}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-16", "source_document": 3}, "posting_date": {"value": "2026-04-16", "source_document": 3}, "amount": {"value": "137.05", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SP BRIGHTLOOM HOME GOODS brightloom.example MN", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-19", "source_document": 3}, "posting_date": {"value": "2026-04-21", "source_document": 3}, "amount": {"value": "235.28", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *VOLTMERE TECH voltmere.example MN", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "refund_not_credited", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "235.28", "source_document": 4}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-03", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-06-23", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-05-15", "resolve_by": "2026-07-31"}, {"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-RC-02", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-1827 (descriptor, layout table, noise fx_line)

```text
Date        | Description                                                             | Amount  
------------+-------------------------------------------------------------------------+---------
20 Sep 2026 | TESTWOOD TRADE CONSUMABLE testwoodtradeconsumables.example PROEFWIJK NL | 1,054.24
            | 1,005.71 EUR @ 1.04825                                                  |         
```

Gold: `{"merchant_name": "Testwood Trade Consumable", "aggregator": "none", "city": "Proefwijk", "state": "UNKNOWN", "country": "NL", "phone": "UNKNOWN", "url": "testwoodtradeconsumables.example", "store_number": "UNKNOWN", "channel": "online", "descriptor_type": "direct"}`

## a-extract-r3val-0031 (settlement, layout screen, noise correction, mixed_date_formats, out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 18 Feb 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE................... BO59352253
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
FUND / CLIENT................... Mockford Pension Fund
EXECUTING BROKER................ Placeholt Execution
SETTLEMENT TYPE................. RECEIVE AGAINST PAYMENT - RVP
ISIN............................ ZZT3R4CMFFA3
SECURITY........................ STUBBINGTON MEDIA CL A
QUANTITY........................ 52,805 UNITS
SETTLEMENT AMOUNT............... 16,950,405.00
CURRENCY........................ EUR
INTENDED SETTLEMENT DATE........ 20.02.2026
SAFEKEEPING ACCOUNT............. SK99351212
COUNTERPARTY DELIVERING AGENT... PDFFZZJ9XXX
PLACE OF SETTLEMENT (PSET)...... CSDEZZD2
FRONT OFFICE TRADE ID........... FO-9245381
BOOK............................ EQ-LONG-ONLY
INSTRUCTION ENTERED BY.......... RA85
MATCHING........................ Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 18 Feb 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-02-18 20:08:51 UTC
{1:F01FRZYZZP4XXXX0000000000}{2:O548CLDQZZD4XXXXN}{4:
:16R:GENL
:20C::SEME//GC3701299104
:23G:INST
:16R:LINK
:20C::RELA//BO59352253
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZT3R4CMFFA3
:36B::SETT//UNIT/52805,
:98A::SETT//20260220
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 18.02.2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC8580071922</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-18T15:51:43Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO59352253</AcctOwnrTxId><AcctSvcrTxId>GC8580071922</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZT3R4CMFFA3</ISIN></FinInstrmId>
   <SttlmQty><Unit>52805</Unit></SttlmQty>
   <SttlmDt>2026-02-20</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: Desk chat, 18 Feb 2026, Settlements desk chat ===
[20:08] Bea Ashgrove-Test: got a query from the client team on BO59352253
[20:11] Avery Nullberg: wasn't this one for 23 Feb 2026?
[20:18] Avery Nullberg: checked the system, the instruction is right, ignore my blotter
[20:19] Bea Ashgrove-Test: custodian shows it unmatched at the CSD: Placeholt Execution hasn't instructed yet
[20:23] Avery Nullberg: chased Placeholt Execution, they expect to fix it today
[20:26] Bea Ashgrove-Test: cc'ing the client team

=== Document 5 of 5: sese.024-style status advice, 2026-02-18, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7430134298</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-18T19:46:07Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO59352253</AcctOwnrTxId><AcctSvcrTxId>GC8580071922</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>CHASED COUNTERPARTY, NO RESPONSE</AddtlRsnInf></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZT3R4CMFFA3</ISIN></FinInstrmId>
   <SttlmQty><Unit>52805</Unit></SttlmQty>
   <SttlmDt>2026-02-20</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "BO59352253", "source_document": 1}, "safekeeping_account": {"value": "SK99351212", "source_document": 1}, "isin": {"value": "ZZT3R4CMFFA3", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "52805", "source_document": 1}, "settlement_amount": {"value": "16950405.00", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-02-20", "source_document": 1}, "counterparty_bic": {"value": "PDFFZZJ9XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-02-18T15:51:43", "source_document": 3}, {"status": "unmatched", "reason_codes": ["CMIS", "NARR"], "timestamp": "2026-02-18T19:46:07", "source_document": 5}, {"status": "matched", "reason_codes": [], "timestamp": "2026-02-18T20:08:51", "source_document": 2}], "latest_status": {"value": "matched", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "intended_settlement_date", "documents": [1, 4], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-0431 (descriptor, layout table, noise fx_line, head_office)

```text
Date       | Description                                       | Amount
-----------+---------------------------------------------------+-------
2026-08-17 | DEMOWORTH TYPE & PRINT BEISPIELSTADT DEU          | 571.52
           | Original amount 498.53 EUR, exchange rate 1.14642 |       
Merchant head office: Fixture City AZ
```

Gold: `{"merchant_name": "Demoworth Type & Print", "aggregator": "none", "city": "Beispielstadt", "state": "UNKNOWN", "country": "DE", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "direct"}`

## a-extract-r3train-1734 (settlement, layout screen, noise correction, duplicate_advice, forwarded, out_of_order)

```text
=== Document 1 of 7: Settlement instruction summary, 2026-02-11, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE.................. STL86774284
INSTRUCTION STATUS............. LIVE - AWAITING SETTLEMENT
FUND / CLIENT.................. Examplegate Asset Management
EXECUTING BROKER............... Placeholt Execution
SETTLEMENT TYPE................ DVP
ISIN........................... ZZ4ZAD9VOIT7
SECURITY....................... NOTREAL CAPITAL 1.75% 2031
QUANTITY....................... 205,000 FAMT
SETTLEMENT AMOUNT.............. 176,740.81
CURRENCY....................... USD
TRADE DATE..................... 2026-02-11
INTENDED SETTLEMENT DATE....... 2026-02-12
SAFEKEEPING ACCOUNT............ 23736499
COUNTERPARTY RECEIVING AGENT... SZBIZZA0001
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
FRONT OFFICE TRADE ID.......... OMS-6336498
BOOK........................... MULTI-ASSET-03
INSTRUCTION ENTERED BY......... EH29
MATCHING....................... Required (CSD matching)

=== Document 2 of 7: Custodian email, 2026-02-11, Sub-custodian Example client service ===
From: client.service@sub-custodian.example
Subject: Status advice for your ref STL86774284

Our settlements team sent the status below on your instruction.

---------- Forwarded message ----------
From: settlements@sub-custodian.example
Date: 2026-02-11

> <AppHdr><BizMsgIdr>S1759856132</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-11T20:13:15Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>STL86774284</AcctOwnrTxId><AcctSvcrTxId>S1759856132</AcctSvcrTxId></TxId>
>   <PrcgSts><AckdAccptd/></PrcgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZ4ZAD9VOIT7</ISIN></FinInstrmId>
>    <SttlmQty><FaceAmt>205000</FaceAmt></SttlmQty>
>    <SttlmDt>2026-02-12</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 3 of 7: MT548-style status advice, 2026-02-12, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-02-12 10:30:14
{1:F01WGCBZZY9XXXX0000000000}{2:O548IZRWZZL3XXXXN}{4:
:16R:GENL
:20C::SEME//S8919671311
:23G:INST
:98C::PREP//20260212102754
:16R:LINK
:20C::RELA//STL86774284
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16R:REAS
:24B::PEND//LACK
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ4ZAD9VOIT7
:36B::SETT//FAMT/205000,
:36B::PSTA//FAMT/149000,
:36B::RSTA//FAMT/56000,
:19A::PSTA//USD128460,39
:19A::RSTA//USD48280,42
:98A::SETT//20260212
:16S:SETTRAN
-}

=== Document 4 of 7: MT548-style status advice, 2026-02-12, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-02-12 09:38:41
{1:F01WGCBZZY9XXXX0000000000}{2:O548IZRWZZL3XXXXN}{4:
:16R:GENL
:20C::SEME//S1521998483
:23G:INST
:16R:LINK
:20C::RELA//STL86774284
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//BLOC
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ4ZAD9VOIT7
:36B::SETT//FAMT/205000,
:98A::SETT//20260212
:16S:SETTRAN
-}

=== Document 5 of 7: MT548-style status advice, 2026-02-11, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-02-11 22:31:02
{1:F01WGCBZZY9XXXX0000000000}{2:O548IZRWZZL3XXXXN}{4:
:16R:GENL
:20C::SEME//S3025595754
:23G:INST
:16R:LINK
:20C::RELA//STL86774284
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ4ZAD9VOIT7
:36B::SETT//FAMT/205000,
:98A::SETT//20260212
:16S:SETTRAN
-}

=== Document 6 of 7: Desk chat, 2026-02-12, Settlements desk chat ===
[10:48] Ivo Testwood: picking up STL86774284 (NOTREAL CAPITAL 1.75% 2031), shout if someone already has it
[10:51] Mara Stubbington: has anyone called the custodian?
[10:59] Nia Quillfeather: I spoke to them earlier, they're looking
[11:02] Ivo Testwood: wasn't this one for 13 Feb 2026?
[11:09] Ivo Testwood: the confirm matches the system, not the blotter
[11:14] Nia Quillfeather: custodian shows it partially settled, the rest is still pending: only part could settle and we're short the position to deliver
[11:23] Ivo Testwood: stock loan desk is recalling to cover the shortfall
[11:29] Nia Quillfeather: thanks, I'll put a note on the break

=== Document 7 of 7: MT548-style status advice, 2026-02-11, Sub-custodian Example via SWIFT (re-delivered) ===
Gateway receipt time: 2026-02-11 22:58:00
{1:F01WGCBZZY9XXXX0000000000}{2:O548IZRWZZL3XXXXN}{4:
:16R:GENL
:20C::SEME//S3025595754
:23G:INST
:16R:LINK
:20C::RELA//STL86774284
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ4ZAD9VOIT7
:36B::SETT//FAMT/205000,
:98A::SETT//20260212
:16S:SETTRAN
-}{5:{PDE:}}
```

Gold: `{"instruction_reference": {"value": "STL86774284", "source_document": 1}, "safekeeping_account": {"value": "23736499", "source_document": 1}, "isin": {"value": "ZZ4ZAD9VOIT7", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "205000", "source_document": 1}, "settlement_amount": {"value": "176740.81", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-02-11", "source_document": 1}, "intended_settlement_date": {"value": "2026-02-12", "source_document": 1}, "counterparty_bic": {"value": "SZBIZZA0001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-02-11T20:13:15", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-02-11T22:31:02", "source_document": 5}, {"status": "pending", "reason_codes": ["BLOC"], "timestamp": "2026-02-12T09:38:41", "source_document": 4}, {"status": "partially_settled", "reason_codes": ["PART", "LACK"], "timestamp": "2026-02-12T10:30:14", "source_document": 3}], "latest_status": {"value": "partially_settled", "source_document": 3}, "settled_quantity": {"value": "149000", "source_document": 3}, "remaining_quantity": {"value": "56000", "source_document": 3}, "settled_amount": {"value": "128460.39", "source_document": 3}, "remaining_amount": {"value": "48280.42", "source_document": 3}, "consistency": [{"field": "intended_settlement_date", "documents": [1, 6], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-1916 (settlement, layout table, noise correction, mixed_date_formats)

```text
=== Document 1 of 6: Settlement instruction summary, 01/20/2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | BO38501214
Instruction status           | LIVE - AWAITING SETTLEMENT
Executing broker             | Example Securities
Settlement type              | DELIVER AGAINST PAYMENT - DVP
ISIN                         | ZZ58PHVNGBV6
Security                     | NOTREAL CAPITAL 1.75% 2033
Quantity                     | 4493000 FAMT
Settlement amount            | 4,033,543.71
Currency                     | USD
Trade date                   | 2026-01-20
Intended settlement date     | 2026-01-21
Safekeeping account          | SK11501472
Counterparty receiving agent | NGLOZZA6001
Place of settlement (PSET)   | CSDUZZN1
Front office trade ID        | OMS-9384040
Book                         | MULTI-ASSET-03
Instruction entered by       | AR54
Matching                     | Required (CSD matching)

=== Document 2 of 6: sese.024-style status advice, 01/20/2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4549712264</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-20T23:21:21Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO38501214</AcctOwnrTxId><AcctSvcrTxId>GC4549712264</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ58PHVNGBV6</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4493000</FaceAmt></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: sese.024-style status advice, January 21, 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4619160287</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-21T01:13:25Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO38501214</AcctOwnrTxId><AcctSvcrTxId>GC4549712264</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ58PHVNGBV6</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4493000</FaceAmt></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">4033543.71</Amt></SttlmAmt>
   <TradDt>2026-01-20</TradDt>
   <SttlmDt>2026-01-21</SttlmDt>
   <SfkpgAcct>SK11501472</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>NGLOZZA6001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 6: sese.024-style status advice, 01/21/2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC1000246937</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-21T05:15:27Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO38501214</AcctOwnrTxId><AcctSvcrTxId>GC4549712264</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>BLOC</Cd></Cd></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ58PHVNGBV6</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4493000</FaceAmt></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 6: sese.024-style status advice, January 21, 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC8734821538</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-21T17:50:10Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO38501214</AcctOwnrTxId><AcctSvcrTxId>GC4549712264</AcctSvcrTxId></TxId>
  <SttlmSts><Flng><Rsn><Cd><Cd>BLOC</Cd></Cd></Rsn></Flng></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ58PHVNGBV6</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4493000</FaceAmt></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 6: Desk chat, 2026-01-21, Settlements desk chat ===
[18:42] Hana Specimen: BO38501214 for Example Securities, anyone have context?
[18:49] Hana Specimen: has the client been told?
[18:53] Hana Specimen: not yet, waiting until we know more
[19:00] Hana Specimen: isn't it 4,510,000 nominal? that's what I have on my blotter
[19:01] Vik Testwood: no - go with what's in the settlement system
[19:03] Cleo Fakenham-Lowe: custodian shows it failing, missed ISD: the position is blocked at the custodian
[19:04] Cleo Fakenham-Lowe: will raise it on the 3pm fails call
[19:12] Vik Testwood: noted, will update the break log
```

Gold: `{"instruction_reference": {"value": "BO38501214", "source_document": 1}, "safekeeping_account": {"value": "SK11501472", "source_document": 1}, "isin": {"value": "ZZ58PHVNGBV6", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "4493000", "source_document": 1}, "settlement_amount": {"value": "4033543.71", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-01-20", "source_document": 1}, "intended_settlement_date": {"value": "2026-01-21", "source_document": 1}, "counterparty_bic": {"value": "NGLOZZA6001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-01-20T23:21:21", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-01-21T01:13:25", "source_document": 3}, {"status": "pending", "reason_codes": ["BLOC"], "timestamp": "2026-01-21T05:15:27", "source_document": 4}, {"status": "failed", "reason_codes": ["BLOC"], "timestamp": "2026-01-21T17:50:10", "source_document": 5}], "latest_status": {"value": "failed", "source_document": 5}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "quantity", "documents": [1, 6], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-0639 (dispute, layout contacts_first/trans_post, noise forwarded, mixed_date_formats, superseded_document, wrapped_table)

```text
=== Document 1 of 6: Secure app message, Oct 6, 2026, Cardholder ===
Secure message from Ines Pseudon via mobile app, 10/06/2026
Topic: Dispute a transaction

The pair of headphones I bought from Northfield Electronics for $76.23 never showed up. A second order, a laptop from Northfield Electronics for $1,700.17 on Sep 7, 2026, has not come either. The tracking page still says label created. This is on my credit card. Please let me know what else you need from me.

=== Document 2 of 6: Secure app message, October 13, 2026, Cardholder ===
Secure message from Ines Pseudon via mobile app, October 13, 2026
Topic: Dispute a transaction

I am following up because the charges are still on my account. This is on my credit card. Do I need to do anything else at this point?

=== Document 3 of 6: Statement extract, 2026-09-23, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Ines Pseudon
Account reference: 23628012
Closing date: 2026-09-23
Statement period: 2026-08-24 to 2026-09-23
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
2026-08-25 | 2026-08-25 | CORNER BASKET GROCERY        | 86.88       
           |            | TESTVILLE TX                 |             
2026-08-26 | 2026-08-26 | FIELDSTONE MARKET #3864 TX   | 127.59      
2026-08-26 | 2026-08-27 | FERNHILL GARDEN CENTER       | 390.58      
           |            | TESTVILLE TX                 |             
2026-08-28 | 2026-08-28 | CORNER BASKET GROCERY        | 79.95       
           |            | TESTVILLE TX                 |             
2026-08-28 | 2026-08-29 | HEARTH AND HARV TESTVILLE TX | 121.95      
2026-08-28 | 2026-08-30 | COPPERLEAF GRILL TESTVILLE   | 120.47      
           |            | TX                           |             
2026-08-30 | 2026-08-30 | COPPERLEAF GRILL TESTVILLE   | 148.42      
           |            | TX                           |             
2026-08-30 | 2026-08-31 | PAYPAL *NORTHFIELD           | 76.23       
           |            | ELECTRONICS 555-0116 TX      |             
2026-08-31 | 2026-09-01 | COPPERLEAF GRILL TESTVILLE   | 126.88      
           |            | TX                           |             
2026-09-01 | 2026-09-01 | CORNER BASKET GROCERY        | 217.37      
           |            | TESTVILLE TX                 |             
2026-09-01 | 2026-09-01 | FIBERWAVE BROADBAND          | 39.99       
           |            | 555-0183 TX                  |             
2026-08-31 | 2026-09-02 | ORCHARD TABLE TESTVILLE TX   | 136.67      
2026-09-01 | 2026-09-02 | PRAIRIE GAS AND GO           | 89.72       
           |            | TESTVILLE TX                 |             
2026-09-02 | 2026-09-02 | KEYSTONE AUTO INSURANCE      | 148.90      
           |            | 555-0122 TX                  |             
2026-09-01 | 2026-09-03 | ROADMARK FUEL #7135 TX       | 86.11       
2026-09-04 | 2026-09-04 | FIELDSTONE MARKET #3864 TX   | 214.86      
2026-09-04 | 2026-09-05 | FIELDSTONE MARKET #3864 TX   | 210.56      
2026-09-04 | 2026-09-05 | ORCHARD TABLE TESTVILLE TX   | 107.28      
2026-09-05 | 2026-09-05 | ROADMARK FUEL #7135 TX       | 29.48       
2026-09-04 | 2026-09-06 | HEARTH AND HARV TESTVILLE TX | 149.14      
2026-09-05 | 2026-09-06 | ROADMARK FUEL #7135 TX       | 47.45       
2026-09-06 | 2026-09-06 | PAYMENT - THANK YOU          | 1,064.85 CR 
2026-09-06 | 2026-09-06 | PRAIRIE GAS AND GO           | 24.32       
           |            | TESTVILLE TX                 |             
2026-09-05 | 2026-09-07 | SQ *TIDEWATER APPARE         | 397.41      
           |            | TESTVILLE TX                 |             
2026-09-07 | 2026-09-08 | PAYPAL *NORTHFIELD           | 1,700.17    
           |            | ELECTRONICS 555-0116 TX      |             
2026-09-08 | 2026-09-08 | CORNER BASKET GROCERY        | 168.93      
           |            | TESTVILLE TX                 |             
2026-09-08 | 2026-09-09 | CORNER BASKET GROCERY        | 62.20       
           |            | TESTVILLE TX                 |             
2026-09-08 | 2026-09-09 | FERNHILL GARDEN CENTER       | 89.19       
           |            | TESTVILLE TX                 |             
2026-09-09 | 2026-09-11 | COPPERLEAF GRILL TESTVILLE   | 123.58      
           |            | TX                           |             
2026-09-09 | 2026-09-11 | HARBORVIEW BISTRO TESTVILLE  | 76.60       
           |            | TX                           |             
2026-09-09 | 2026-09-11 | ROADMARK FUEL #7135 TX       | 84.27       
2026-09-09 | 2026-09-11 | SQ *BRIGHTLOOM HOME GOODS    | 191.84      
           |            | TESTVILLE TX                 |             
2026-09-10 | 2026-09-11 | LANTERN STREET TESTVILLE TX  | 229.57      
2026-09-10 | 2026-09-12 | CORNER BASKET GROCERY        | 152.26      
           |            | TESTVILLE TX                 |             
2026-09-12 | 2026-09-12 | LANTERN STREET TESTVILLE TX  | 108.44      
2026-09-12 | 2026-09-13 | BRIGHTCELL MOBIL             | 65.00       
           |            | WWW.BRIGHTCELL.EXAMPLE       |             
2026-09-12 | 2026-09-13 | MARLOW SHOE CO TESTVILLE TX  | 430.57      
2026-09-12 | 2026-09-13 | SQ *TIDEWATER APPARE         | 123.03      
           |            | TESTVILLE TX                 |             
2026-09-12 | 2026-09-14 | HARBORVIEW BISTRO TESTVILLE  | 78.47       
           |            | TX                           |             
2026-09-13 | 2026-09-15 | HEARTH AND HARV TESTVILLE TX | 197.58      
2026-09-15 | 2026-09-15 | FIELDSTONE MARKET #3864 TX   | 150.56      
2026-09-14 | 2026-09-16 | PRAIRIE GAS AND GO           | 74.60       
           |            | TESTVILLE TX                 |             
2026-09-16 | 2026-09-16 | COPPERLEAF GRILL TESTVILLE   | 88.77       
           |            | TX                           |             
2026-09-15 | 2026-09-17 | FERNHILL GARDEN CENTER       | 283.42      
           |            | TESTVILLE TX                 |             
2026-09-18 | 2026-09-18 | MARLOW SHOE CO TESTVILLE TX  | 96.93       
2026-09-20 | 2026-09-20 | ROADMARK FUEL #7135 TX       | 23.03

=== Document 4 of 6: Merchant reply, 2026-10-06, Cardholder email (forwarding Northfield Electronics) ===
From: Ines Pseudon <ines12@example.net>
To: disputes@bank.example
Date: 2026-10-06
Subject: Fwd: dispute

Please see their reply below for my case.

---------- Forwarded message ----------
> From: care@northfield.example
> To: ines12@example.net
> Date: 10/05/2026
> Subject: Your request
>
> Dear Ines Pseudon,
>
> Thank you for contacting Northfield Electronics customer care about your payment of $1,700.17 on 2026-09-07.
> After review, we are unable to offer a refund for this purchase.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Please quote your order reference if you contact us again.
>
> Order reference: ORD-252880
>
> Kind regards,
> Northfield Electronics Customer Care

=== Document 5 of 6: Merchant reply, 10/11/2026, Cardholder email (forwarding Northfield Electronics) ===
From: Ines Pseudon <ines12@example.net>
To: disputes@bank.example
Date: 10/11/2026
Subject: Fwd: dispute

Forwarding the reply I got from them.

---------- Forwarded message ----------
> From: care@northfield.example
> To: ines12@example.net
> Date: Oct 10, 2026
> Subject: Your request
>
> Dear Ines Pseudon,
>
> Thank you for contacting Northfield Electronics customer care about your payment of $1,700.17 on Sep 7, 2026.
> This email replaces our message of 10/05/2026.
> We have reviewed your request and must decline it under our terms.
> Our records show the order was dispatched to the address given at checkout.
> If you have any further questions, reply to this email and keep the order reference in the subject line.
>
> Order reference: ORD-252880
>
> Kind regards,
> Northfield Electronics Customer Care

=== Document 6 of 6: Order confirmation, Aug 30, 2026, Attachment ===
Northfield Electronics
Date: Aug 30, 2026
Total: $76.23
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Ines Pseudon", "source_document": 3}, "card_last4": {"value": "UNKNOWN", "source_document": null}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-09-23", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "mobile_app", "source_document": 1}, "notice_date": {"value": "2026-10-06", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-08-30", "source_document": 3}, "posting_date": {"value": "2026-08-31", "source_document": 3}, "amount": {"value": "76.23", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *NORTHFIELD ELECTRONICS 555-0116 TX", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-09-07", "source_document": 3}, "posting_date": {"value": "2026-09-08", "source_document": 3}, "amount": {"value": "1700.17", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *NORTHFIELD ELECTRONICS 555-0116 TX", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 5}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-22", "notice_timely": "yes", "acknowledge_by": "2026-11-05", "resolve_by": "2027-01-04"}, {"code": "DSP-GS-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-22", "notice_timely": "yes", "acknowledge_by": "2026-11-05", "resolve_by": "2027-01-04"}]}`

## a-extract-r3train-0336 (dispute, layout contacts_first/trans_post, noise none)

```text
=== Document 1 of 3: Web dispute form, 23/06/2026, Cardholder ===
Submitted: 2026-06-23
Name: Gale Ashgrove-Test
Contact phone: 07700 900984
What happened: I was charged twice by Meridian Car Rental. I only made one purchase, so the second charge is the wrong one. I booked on their website. It looks like their system processed my card twice. The second one posted shortly after the first. This is on my debit card.
Anything else: I tried to sort this out myself first but I am getting nowhere.

=== Document 2 of 3: Statement extract, 23/06/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Gale Ashgrove-Test
Card number: XXXX-XXXX-XXXX-0154
Closing date: 23/06/2026
Statement period: 24/05/2026 to 23/06/2026
All amounts in GBP.

Trans date | Post date  | Description                              | Amount (GBP)
-----------+------------+------------------------------------------+-------------
25/05/2026 | 26/05/2026 | ROADMARK FUEL SAMPLEHAM GB               | 63.57       
28/05/2026 | 29/05/2026 | PINECREST FITNE pinecrest.example GB     | 14.99       
29/05/2026 | 29/05/2026 | FIELDSTONE MARKET SAMPLEHAM GB           | 161.08      
29/05/2026 | 29/05/2026 | HARBOURSIDE HOM WWW.HARBOURSIDE.EXAMPLE  | 19.80       
29/05/2026 | 29/05/2026 | HEARTH AND HARVEST FOODS #7823 GB        | 211.94      
28/05/2026 | 30/05/2026 | MOORSIDE FUEL SAMPLEHAM GB               | 26.36       
30/05/2026 | 30/05/2026 | SQ *FERNHILL GARDEN CENTRE SAMPLEHAM GB  | 105.64      
29/05/2026 | 31/05/2026 | CORNER BASKET GROCERY #2794 GB           | 66.51       
30/05/2026 | 31/05/2026 | SALTGRASS KITCHEN SAMPLEHAM GB           | 19.12       
31/05/2026 | 31/05/2026 | CORNER BASKET GROCERY #2794 GB           | 19.70       
01/06/2026 | 03/06/2026 | HEARTH AND HARVEST FOODS #7823 GB        | 154.34      
02/06/2026 | 03/06/2026 | SQ *MARLOW SHOE CO SAMPLEHAM GB          | 226.77      
04/06/2026 | 05/06/2026 | HEARTH AND HARVEST FOODS #7823 GB        | 170.26      
04/06/2026 | 06/06/2026 | MOORSIDE FUEL SAMPLEHAM GB               | 45.72       
05/06/2026 | 06/06/2026 | SQ *HARBORVIEW BISTRO SAMPLEHAM GB       | 100.11      
06/06/2026 | 06/06/2026 | COPPERLEAF GRILL #6876 GB                | 222.48      
07/06/2026 | 07/06/2026 | FIELDSTONE MARKET SAMPLEHAM GB           | 50.33       
08/06/2026 | 08/06/2026 | MERIDIAN CAR RENTAL 555-0149 GB          | 1,800.98    
07/06/2026 | 09/06/2026 | HEARTH AND HARVEST FOODS #7823 GB        | 134.86      
08/06/2026 | 09/06/2026 | MERIDIAN CAR RENTAL 555-0149 GB          | 1,800.98    
11/06/2026 | 11/06/2026 | FIELDSTONE MARKET SAMPLEHAM GB           | 190.85      
10/06/2026 | 12/06/2026 | NORTHWAVE MOBILE WWW.NORTHWAVE.EXAMPLE   | 22.50       
11/06/2026 | 13/06/2026 | SQ *QUILLMARK OFFICE SUPPLY SAMPLEHAM GB | 383.25      
12/06/2026 | 13/06/2026 | ROADMARK FUEL SAMPLEHAM GB               | 20.24       
12/06/2026 | 13/06/2026 | TST* LANTERN STREET DINER SAMPLEHAM GB   | 213.51      
14/06/2026 | 14/06/2026 | CORNER BASKET GROCERY #2794 GB           | 165.89      
14/06/2026 | 16/06/2026 | HEARTH AND HARVEST FOODS #7823 GB        | 208.90      
15/06/2026 | 16/06/2026 | ORCHARD TABLE CAFE SAMPLEHAM GB          | 52.78       
15/06/2026 | 17/06/2026 | ORCHARD TABLE CAFE SAMPLEHAM GB          | 222.76      
15/06/2026 | 17/06/2026 | TST* LANTERN STREET DINER SAMPLEHAM GB   | 197.46      
17/06/2026 | 17/06/2026 | HEARTH AND HARVEST FOODS #7823 GB        | 99.24       
17/06/2026 | 17/06/2026 | SQ *FERNHILL GARDEN CENTRE SAMPLEHAM GB  | 217.42      
18/06/2026 | 18/06/2026 | COPPERLEAF GRILL #6876 GB                | 24.35       
20/06/2026 | 20/06/2026 | FIELDSTONE MARKET SAMPLEHAM GB           | 116.48      
20/06/2026 | 20/06/2026 | FIELDSTONE MARKET SAMPLEHAM GB           | 78.75       
20/06/2026 | 20/06/2026 | ROADMARK FUEL SAMPLEHAM GB               | 103.35      
19/06/2026 | 21/06/2026 | CORNER BASKET GROCERY #2794 GB           | 186.99      
20/06/2026 | 21/06/2026 | MOORSIDE FUEL SAMPLEHAM GB               | 43.94       
20/06/2026 | 22/06/2026 | CORNER BASKET GROCERY #2794 GB           | 182.63      
20/06/2026 | 22/06/2026 | ORCHARD TABLE CAFE SAMPLEHAM GB          | 92.72

=== Document 3 of 3: Pending transactions screen, 2026-06-08, Mobile app ===
Pending transactions (screenshot)
2026-06-08  MERIDIAN CAR RENTAL 555-0149 GB  1800.98  PENDING
```

Gold: `{"cardholder_name": {"value": "Gale Ashgrove-Test", "source_document": 2}, "card_last4": {"value": "0154", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-06-23", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 1}, "notice_date": {"value": "2026-06-23", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-06-08", "source_document": 2}, "posting_date": {"value": "2026-06-09", "source_document": 2}, "amount": {"value": "1800.98", "source_document": 2}, "currency": {"value": "GBP", "source_document": 2}, "merchant_as_on_statement": {"value": "MERIDIAN CAR RENTAL 555-0149 GB", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-1418 (descriptor, layout table, noise mixed_order, ocr)

```text
Date       | Description                                                | Amount
-----------+------------------------------------------------------------+-------
2026-05-26 | SP*SPECIMEN NETWORK SVCS NOTREALTON NC SUBSCR 919-555-0123 | 144.74
```

Gold: `{"merchant_name": "Specimen Network Svcs", "aggregator": "SP", "city": "Notrealton", "state": "NC", "country": "US", "phone": "919-555-0123", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "recurring", "descriptor_type": "aggregated"}`
