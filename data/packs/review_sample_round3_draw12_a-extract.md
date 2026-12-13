# Review sample, round 3 (generator 1.7.5)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 12. Verdicts are in data/REVIEW.md.

## a-extract-r3train-0664 (settlement, layout kv, noise mixed_date_formats, out_of_order)

```text
=== Document 1 of 4: Settlement instruction summary, 23/07/2026, Settlement system export ===
Our reference: BO89198057
Instruction status: LIVE - AWAITING SETTLEMENT
Fund / client: Mockford Pension Fund
Executing broker: Sampleton Brokers
Settlement type: Deliver vs payment (DVP)
ISIN: ZZMVUXZ20WE7
Security: MOCKRIDGE INDUSTRIAL ORD
Quantity: 247,176 UNITS
Settlement amount: 35,432,679.60
Currency: GBP
Trade date: 23 Jul 2026
Intended settlement date: 27 Jul 2026
Safekeeping account: 16437305
Counterparty receiving agent: SJNTZZQ1001
Place of settlement (PSET): CSDGZZL1
Front office trade ID: FO-3213371
Book: EQ-CASH-01
Instruction entered by: RK75
Matching: Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 23/07/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S2498479015</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-23T17:12:01Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO89198057</AcctOwnrTxId><AcctSvcrTxId>S2498479015</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DCUR</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZMVUXZ20WE7</ISIN></FinInstrmId>
   <SttlmQty><Unit>247176</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">35432679.60</Amt></SttlmAmt>
   <TradDt>2026-07-23</TradDt>
   <SttlmDt>2026-07-27</SttlmDt>
   <SfkpgAcct>16437305</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>SJNTZZQ1001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: sese.024-style status advice, 2026-07-23, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S2390467122</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-23T16:26:17Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO89198057</AcctOwnrTxId><AcctSvcrTxId>S2498479015</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DCUR</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZMVUXZ20WE7</ISIN></FinInstrmId>
   <SttlmQty><Unit>247176</Unit></SttlmQty>
   <SttlmDt>2026-07-27</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 4: MT548-style status advice, 23 Jul 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-07-23 22:02:32 UTC
{1:F01WWEIZZS5XXXX0000000000}{2:O548BIYXZZT7XXXXN}{4:
:16R:GENL
:20C::SEME//S4758814072
:23G:INST
:16R:LINK
:20C::RELA//BO89198057
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DCUR
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMVUXZ20WE7
:36B::SETT//UNIT/247176,
:98A::SETT//20260727
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "BO89198057", "source_document": 1}, "safekeeping_account": {"value": "16437305", "source_document": 1}, "isin": {"value": "ZZMVUXZ20WE7", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "247176", "source_document": 1}, "settlement_amount": {"value": "35432679.60", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "2026-07-23", "source_document": 1}, "intended_settlement_date": {"value": "2026-07-27", "source_document": 1}, "counterparty_bic": {"value": "SJNTZZQ1001", "source_document": 1}, "place_of_settlement": {"value": "CSDGZZL1", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["DCUR"], "timestamp": "2026-07-23T16:26:17", "source_document": 3}, {"status": "unmatched", "reason_codes": ["DCUR"], "timestamp": "2026-07-23T17:12:01", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DCUR"], "timestamp": "2026-07-23T22:02:32", "source_document": 4}], "latest_status": {"value": "unmatched", "source_document": 4}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0535 (dispute, layout statement_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 5: Statement extract, 04/08/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Yusuf Samplefield
Card number: XXXX-XXXX-XXXX-1054
Statement date: 04/08/2026
Statement period: 03/10/2026 to 04/08/2026
All amounts in USD.

Trans date | Post date  | Description                                      | Amount (USD)
-----------+------------+--------------------------------------------------+-------------
03/11/2026 | 03/12/2026 | CORNER BASKET GROCERY NOTREALTON NC              | 16.19       
03/11/2026 | 03/13/2026 | SALTGRASS KITCHEN NOTREALTON NC                  | 214.04      
03/11/2026 | 03/13/2026 | TST* JUNIPER NOODLE BAR NOTREALTON NC            | 22.95       
03/13/2026 | 03/13/2026 | TST* JUNIPER NOODLE BAR NOTREALTON NC            | 81.22       
03/12/2026 | 03/14/2026 | FIELDSTONE MARKET #4356 NC                       | 217.41      
03/14/2026 | 03/15/2026 | FIELDSTONE MARKET #4356 NC                       | 115.26      
03/14/2026 | 03/16/2026 | SQ *ORCHARD TABLE C #4466 NC                     | 54.86       
03/15/2026 | 03/16/2026 | ROADMARK FUEL NOTREALTON NC                      | 92.81       
03/15/2026 | 03/16/2026 | NORTHFIELD ELECT NOTREALTON NC                   | 206.68      
03/18/2026 | 03/18/2026 | SQ *QUILLMARK OFFICE SUPPLY #2630 NC             | 308.55      
03/19/2026 | 03/19/2026 | CORNER BASKET GROCERY NOTREALTON NC              | 183.01      
03/19/2026 | 03/19/2026 | SQ *FERNHILL GARDEN CENTER NOTREALTON NC         | 435.50      
03/20/2026 | 03/22/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC           | 55.20       
03/21/2026 | 03/22/2026 | ROADMARK FUEL NOTREALTON NC                      | 84.98       
03/22/2026 | 03/23/2026 | SALTGRASS KITCHEN NOTREALTON NC                  | 135.65      
03/23/2026 | 03/23/2026 | BRIGHTCELL MOBILE brightcell.example NC          | 55.00       
03/23/2026 | 03/23/2026 | FIELDSTONE MARKET #4356 NC                       | 69.01       
03/23/2026 | 03/24/2026 | MARLOW SHOE CO #8198 NC                          | 152.82      
03/24/2026 | 03/24/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC           | 53.38       
03/24/2026 | 03/25/2026 | ROADMARK FUEL NOTREALTON NC                      | 66.41       
03/24/2026 | 03/26/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC           | 47.65       
03/25/2026 | 03/27/2026 | ROADMARK FUEL NOTREALTON NC                      | 81.91       
03/27/2026 | 03/27/2026 | PAYMENT - THANK YOU                              | 839.93 CR   
03/26/2026 | 03/28/2026 | MARLOW SHOE CO #8198 NC                          | 356.34      
03/26/2026 | 03/28/2026 | SQ *QUILLMARK OFFICE SUPPLY #2630 NC             | 138.78      
03/27/2026 | 03/28/2026 | FIELDSTONE MARKET #4356 NC                       | 18.35       
03/27/2026 | 03/28/2026 | FIELDSTONE MARKET #4356 NC                       | 199.59      
03/28/2026 | 03/29/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC           | 37.82       
03/30/2026 | 03/31/2026 | MARLOW SHOE CO #8198 NC                          | 442.98      
03/31/2026 | 03/31/2026 | BRIGHTLOOM HOME GO #2700 NC                      | 393.41      
04/01/2026 | 04/01/2026 | CORNER BASKET GROCERY NOTREALTON NC              | 174.37      
04/01/2026 | 04/02/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC           | 26.52       
04/02/2026 | 04/02/2026 | COPPERLEAF GRILL NOTREALTON NC                   | 18.08       
04/01/2026 | 04/03/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC           | 52.19       
04/02/2026 | 04/03/2026 | CORNER BASKET GROCERY NOTREALTON NC              | 46.07       
04/05/2026 | 04/05/2026 | HARBORSIDE HOME INSURANCE WWW.HARBORSIDE.EXAMPLE | 38.25       
04/05/2026 | 04/06/2026 | PRAIRIE GAS AND GO #2416 NC                      | 40.75

=== Document 2 of 5: Call note, 2026-04-09, Contact center ===
CALL NOTE | agent: Marcus T. | caller: Yusuf Samplefield | 2026-04-09
- Caller verified via security questions as Yusuf Samplefield.
- Caller states: my teenage son used my card in the store without my permission to pay Northfield Electronics for $206.68. I did not authorize it.
- I want it reversed; I never agreed to it.
- He has admitted it and I have taken the card back.
- Case reference CS-2026775-189 given to the customer.
- Explained provisional credit process. Caller understood.
- Call duration 9 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 5: Branch visit note, 04/22/2026, Branch ===
BRANCH VISIT NOTE, April 22, 2026, banker Sam O.
Yusuf Samplefield came into the branch to dispute card transactions.
Customer says: I paid in cash at Copperleaf Grill, but they also charged my card.
Customer says: I can send you the cash receipt from the register.
Customer says: The cashier said the card payment had failed, so I paid cash.
Customer says: After my wallet was stolen, someone used my card in store at Prairie Gas & Go for $40.75.
Customer says: I did not make this purchase.
Customer says: Please cancel the card if that has not happened already.
Customer says: I only realized the wallet was gone when I got home.
Customer says: I have found more charges I need to dispute.
Customer says: This is on my credit card.
ID checked. Customer given dispute leaflet.

=== Document 4 of 5: Secure app message, 2026-05-06, Cardholder ===
Secure message from Yusuf Samplefield via mobile app, May 6, 2026
Topic: Dispute a transaction

I have not heard anything yet, so I am chasing this. This is on my credit card. Please keep me updated, I would prefer email to letters.

=== Document 5 of 5: Merchant reply, 04/10/2026, Northfield Electronics ===
From: care@northfield.example
To: yusuf3@example.org
Date: 04/10/2026
Subject: Your request

Dear Yusuf Samplefield,

Thank you for contacting Northfield Electronics customer care about your payment of $206.68 on 03/15/2026.
We have reviewed your request and must decline it under our terms.
Our staff confirmed the sale in store was completed as agreed.
If you have any further questions, reply to this email and keep the receipt number in the subject line.

Receipt number: 2828-916

Kind regards,
Northfield Electronics Customer Care
```

Gold: `{"cardholder_name": {"value": "Yusuf Samplefield", "source_document": 1}, "card_last4": {"value": "1054", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-04-08", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-04-09", "source_document": 2}, "case_reference": {"value": "CS-2026775-189", "source_document": 2}, "transactions": [{"transaction_date": {"value": "2026-03-15", "source_document": 1}, "posting_date": {"value": "2026-03-16", "source_document": 1}, "amount": {"value": "206.68", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "NORTHFIELD ELECT NOTREALTON NC", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "other", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 5}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-02", "source_document": 1}, "posting_date": {"value": "2026-04-02", "source_document": 1}, "amount": {"value": "18.08", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "COPPERLEAF GRILL NOTREALTON NC", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 3}, "claimed_issue": {"value": "paid_by_other_means", "source_document": 3}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-05", "source_document": 1}, "posting_date": {"value": "2026-04-06", "source_document": 1}, "amount": {"value": "40.75", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "PRAIRIE GAS AND GO #2416 NC", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 3}, "claimed_issue": {"value": "not_recognized", "source_document": 3}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-05", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-06-07", "notice_timely": "yes", "acknowledge_by": "2026-05-09", "resolve_by": "2026-07-08"}, {"code": "DSP-AP-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-06-07", "notice_timely": "yes", "acknowledge_by": "2026-05-09", "resolve_by": "2026-07-08"}, {"code": "DSP-FR-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-06-07", "notice_timely": "yes", "acknowledge_by": "2026-05-09", "resolve_by": "2026-07-08"}]}`

## a-extract-r3train-0091 (descriptor, layout form, noise none)

```text
Raw descriptor: PAYFAC*EXAMPLETON COVER D EXAMPLETONCOVERDIRECT.EXAMPLE
Amount: 4.24
Date: 2026-01-13
```

Gold: `{"merchant_name": "Exampleton Cover D", "aggregator": "PAYFAC", "city": "UNKNOWN", "state": "UNKNOWN", "country": "UNKNOWN", "phone": "UNKNOWN", "url": "exampletoncoverdirect.example", "store_number": "UNKNOWN", "channel": "online", "descriptor_type": "aggregated"}`

## a-extract-r3train-0404 (dispute, layout contacts_first/trans_post, noise correction, mixed_date_formats)

```text
=== Document 1 of 4: Secure app message, 06/13/2026, Cardholder ===
Secure message from Gale Exampleton via mobile app, 2026-06-13
Topic: Dispute a transaction

There are charges from Lumen Coach Lines for 1,125.89 USD on 03/27/2026, Bayside Suites Hotel (two charges: 387.18 USD on 04/09/2026 and 1,629.90 USD) and Brightwire Audio that I did not make. The card has not left my possession, so someone must have used my details to buy online. The only places I use this card online are a couple of stores I know. Please keep me updated, I would prefer email to letters.

=== Document 2 of 4: Chat transcript, 06/25/2026, Contact center ===
Live chat transcript | 06/25/2026 | queue: Card disputes
12:01 Marcus (Card Services): Good afternoon, thanks for waiting. How can I help?
12:02 Customer: hi, it's about my existing dispute
12:03 Marcus (Card Services): Before we go on, can you confirm your full name and the first line of your address?
12:05 Customer: Gale Exampleton, 4557 Sample Lane.
12:06 Marcus (Card Services): Great, thanks for confirming.
12:06 Marcus (Card Services): Go ahead and tell me about the transactions.
12:08 Customer: I have not heard anything yet, so I am chasing this.
12:10 Customer: Correction to my earlier message: the Lumen Coach Lines charge is $1,126.79, not $1,125.89.
12:12 Customer: This is on my debit card.
12:14 Customer: Will the money be put back while you look into it?
12:15 Marcus (Card Services): Understood, I've added that.
12:16 Customer: Is there a form I need to fill in, or is this enough?
12:17 Marcus (Card Services): One moment please, I'm just checking.
12:19 Marcus (Card Services): I have raised a dispute for you. You will get an update by email.
Chat ended by customer.

=== Document 3 of 4: Statement extract, 04/21/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Gale Exampleton
Account reference: 43136288
Statement date: 04/21/2026
Statement period: 03/23/2026 to 04/21/2026
All amounts in USD.

Trans date | Post date  | Description                                  | Amount (USD)
-----------+------------+----------------------------------------------+-------------
03/24/2026 | 03/25/2026 | NORTHWAVE WIRELESS northwave.example MN      | 50.00       
03/25/2026 | 03/25/2026 | TIDEWATER APPAREL DEMO FALLS MN              | 280.58      
03/26/2026 | 03/28/2026 | LANTERN STREET DEMO FALLS MN                 | 62.49       
03/27/2026 | 03/28/2026 | LANTERN STREET DEMO FALLS MN                 | 204.12      
03/27/2026 | 03/29/2026 | SQ *QUILLMARK OFFICE DEMO FALLS MN           | 31.97       
03/27/2026 | 03/30/2026 | LUMEN COACH LINES 555-0107 MN                | 1,126.79    
03/30/2026 | 03/30/2026 | LANTERN STREET DEMO FALLS MN                 | 81.48       
03/31/2026 | 03/31/2026 | PRAIRIE GAS AND GO DEMO FALLS MN             | 101.17      
03/30/2026 | 04/01/2026 | CEDAR AND PINE O DEMO FALLS MN               | 323.67      
04/03/2026 | 04/03/2026 | FIELDSTONE MAR #7967 MN                      | 31.05       
04/03/2026 | 04/04/2026 | CORNER BASKET GROCERY DEMO FALLS MN          | 139.30      
04/03/2026 | 04/04/2026 | ROADMARK FUEL DEMO FALLS MN                  | 57.88       
04/04/2026 | 04/06/2026 | BRIGHTLOOM HOME GOODS DEMO FALLS MN          | 219.77      
04/08/2026 | 04/10/2026 | SQ *COPPERLEAF GRILL DEMO FALLS MN           | 144.61      
04/09/2026 | 04/10/2026 | BAYSIDE SUITES HOT WWW.BAYSIDE.EXAMPLE       | 387.18      
04/10/2026 | 04/10/2026 | HEARTH AND HARVEST FOODS DEMO FALLS MN       | 106.86      
04/10/2026 | 04/11/2026 | FIELDSTONE MAR #7967 MN                      | 217.08      
04/11/2026 | 04/11/2026 | FIELDSTONE MAR #7967 MN                      | 151.47      
04/11/2026 | 04/12/2026 | FIELDSTONE MAR #7967 MN                      | 76.57       
04/11/2026 | 04/12/2026 | FIELDSTONE MAR #7967 MN                      | 138.63      
04/11/2026 | 04/12/2026 | KEYSTONE AUTO INSURANCE WWW.KEYSTONE.EXAMPLE | 148.90      
04/11/2026 | 04/12/2026 | MARLOW SHOE CO #6287 MN                      | 410.47      
04/12/2026 | 04/13/2026 | MARLOW SHOE CO #6287 MN                      | 118.93      
04/13/2026 | 04/13/2026 | FERNHILL GARDE DEMO FALLS MN                 | 414.07      
04/12/2026 | 04/14/2026 | PRAIRIE GAS AND GO DEMO FALLS MN             | 100.98      
04/15/2026 | 04/15/2026 | MARLOW SHOE CO #6287 MN                      | 409.36      
04/14/2026 | 04/16/2026 | SQ *ORCHARD TABLE CAF #1589 MN               | 24.52       
04/15/2026 | 04/16/2026 | BRIGHTWIRE AUDIO brightwire.example MN       | 728.61      
04/15/2026 | 04/17/2026 | CORNER BASKET GROCERY DEMO FALLS MN          | 111.29      
04/16/2026 | 04/17/2026 | HEARTH AND HARVEST FOODS DEMO FALLS MN       | 49.62       
04/16/2026 | 04/18/2026 | LANTERN STREET DEMO FALLS MN                 | 217.77      
04/18/2026 | 04/18/2026 | JUNIPER NOODLE BAR DEMO FALLS MN             | 238.31      
04/18/2026 | 04/18/2026 | PRAIRIE GAS AND GO DEMO FALLS MN             | 32.45       
04/18/2026 | 04/18/2026 | SALTGRASS KITCHEN DEMO FALLS MN              | 78.09       
04/19/2026 | 04/19/2026 | CORNER BASKET GROCERY DEMO FALLS MN          | 186.16      
04/17/2026 | 04/20/2026 | BAYSIDE SUITES HOT WWW.BAYSIDE.EXAMPLE       | 1,629.90

=== Document 4 of 4: Bank letter, Jun 15, 2026, First Example Bank ===
Dear Gale Exampleton,

We have received your dispute and are investigating it.
Your case reference is CS-2026562-900.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Gale Exampleton", "source_document": 3}, "card_last4": {"value": "UNKNOWN", "source_document": null}, "card_rail": {"value": "debit", "source_document": 2}, "statement_date": {"value": "2026-04-21", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "mobile_app", "source_document": 1}, "notice_date": {"value": "2026-06-13", "source_document": 1}, "case_reference": {"value": "CS-2026562-900", "source_document": 4}, "transactions": [{"transaction_date": {"value": "2026-03-27", "source_document": 3}, "posting_date": {"value": "2026-03-30", "source_document": 3}, "amount": {"value": "1126.79", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "LUMEN COACH LINES 555-0107 MN", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-09", "source_document": 3}, "posting_date": {"value": "2026-04-10", "source_document": 3}, "amount": {"value": "387.18", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "BAYSIDE SUITES HOT WWW.BAYSIDE.EXAMPLE", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-15", "source_document": 3}, "posting_date": {"value": "2026-04-16", "source_document": 3}, "amount": {"value": "728.61", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "BRIGHTWIRE AUDIO brightwire.example MN", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-04-17", "source_document": 3}, "posting_date": {"value": "2026-04-20", "source_document": 3}, "amount": {"value": "1629.90", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "BAYSIDE SUITES HOT WWW.BAYSIDE.EXAMPLE", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-06-20", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-06-29", "resolve_by": "2026-07-28"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-06-20", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-06-29", "resolve_by": "2026-07-28"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-06-20", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-06-29", "resolve_by": "2026-07-28"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-06-20", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-06-29", "resolve_by": "2026-07-28"}]}`

## a-extract-r3val-0110 (dispute, layout contacts_first/post_trans_ref, noise correction, mixed_date_formats)

```text
=== Document 1 of 3: Branch visit note, February 11, 2026, Branch ===
BRANCH VISIT NOTE, February 11, 2026, banker Priya S.
Avery Fixtureson visited today about card payments they want to dispute.
Customer says: I cancelled my Cloudnest Storage Plan and Pinecrest Fitness Club subscriptions, but I was still charged: Cloudnest Storage Plan for 48.10 USD and Pinecrest Fitness Club for 7.99 USD.
Customer says: I have not used the account since I cancelled.
Customer says: I cancelled through their website and got a confirmation email.
Customer says: I emailed Pinecrest Fitness Club first, but they never replied.
Customer says: This is on my debit card.
Case reference CS-2026885-712 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 3: Email, February 15, 2026, Cardholder ===
From: Avery Fixtureson <avery.fixtureson@example.net>
To: disputes@bank.example
Date: 02/15/2026
Subject: Disputed charges

Hello,

Following up as promised. Correction to my earlier message: the Cloudnest Storage Plan charge is $49.00, not $48.10. This is on my debit card.

Please keep me updated, I would prefer email to letters. Do I need to do anything else at this point?

Thanks,
Avery Fixtureson

=== Document 3 of 3: Statement extract, 02/17/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Avery Fixtureson
Card number: XXXX-XXXX-XXXX-7453
Statement date: 02/17/2026
Statement period: 01/18/2026 to 02/17/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                                     | Amount (USD)
-----------+------------+------------+-------------------------------------------------+-------------
01/21/2026 | 01/20/2026 | 2926560719 | PRAIRIE GAS AND G SAMPLETON OH                  | 40.82       
01/21/2026 | 01/20/2026 | 5790678724 | PAYPAL *CLOUDNEST STORAGE PLAN 555-0182 OH      | 49.00       
01/22/2026 | 01/20/2026 | 9843844236 | PAYPAL *KETTLEBELL ONLINE COACHING 555-0197 OH  | 15.49       
01/22/2026 | 01/21/2026 | 8964379173 | KEYSTONE AUTO INSURANCE WWW.KEYSTONE.EXAMPLE    | 112.75      
01/23/2026 | 01/22/2026 | 1032086773 | FERNHILL GARDEN CENTER SAMPLETON OH             | 204.18      
01/24/2026 | 01/22/2026 | 4634729380 | CORNER BASKET GROCERY #1369 OH                  | 30.23       
01/24/2026 | 01/24/2026 | 9588005899 | SQ *LANTERN STREET DINER SAMPLETON OH           | 61.18       
01/26/2026 | 01/24/2026 | 8713867940 | SQ *QUILLMARK OFFICE SAMPLETON OH               | 344.22      
01/31/2026 | 01/31/2026 | 3420621828 | JUNIPER NOODLE B SAMPLETON OH                   | 224.88      
02/02/2026 | 01/31/2026 | 7430220410 | CEDAR AND PINE OUTFITTERS SAMPLETON OH          | 193.72      
02/02/2026 | 02/01/2026 | 1422407153 | CORNER BASKET GROCERY #1369 OH                  | 177.38      
02/04/2026 | 02/04/2026 | 9682252731 | ROADMARK FUEL #3934 OH                          | 75.79       
02/05/2026 | 02/04/2026 | 1028319681 | FERNHILL GARDEN CENTER SAMPLETON OH             | 137.31      
02/05/2026 | 02/04/2026 | 7288994652 | FIELDSTONE MARKET SAMPLETON OH                  | 82.34       
02/05/2026 | 02/04/2026 | 6585485944 | HEARTH AND HARVEST FOODS #3439 OH               | 156.94      
02/05/2026 | 02/04/2026 | 4487783924 | PRAIRIE GAS AND G SAMPLETON OH                  | 89.05       
02/07/2026 | 02/06/2026 | 3545816921 | FIELDSTONE MARKET SAMPLETON OH                  | 175.69      
02/08/2026 | 02/06/2026 | 2053791316 | PRAIRIE GAS AND G SAMPLETON OH                  | 40.29       
02/09/2026 | 02/09/2026 | 7512605048 | BRIGHTLOOM HOME GOODS SAMPLETON OH              | 80.76       
02/09/2026 | 02/09/2026 | 5597147783 | PRAIRIE GAS AND G SAMPLETON OH                  | 62.99       
02/09/2026 | 02/09/2026 | 9966376381 | PAYPAL *PINECREST FITNESS WWW.PINECREST.EXAMPLE | 7.99        
02/10/2026 | 02/10/2026 | 9740818629 | FIELDSTONE MARKET SAMPLETON OH                  | 140.26      
02/11/2026 | 02/09/2026 | 2663893644 | ROADMARK FUEL #3934 OH                          | 38.18       
02/11/2026 | 02/10/2026 | 8312702103 | PRAIRIE GAS AND G SAMPLETON OH                  | 39.68       
02/12/2026 | 02/11/2026 | 8755191475 | FIELDSTONE MARKET SAMPLETON OH                  | 145.22      
02/12/2026 | 02/11/2026 | 1591723836 | SALTGRASS KITCHEN SAMPLETON OH                  | 160.64      
02/13/2026 | 02/11/2026 | 8117677522 | HEARTH AND HARVEST FOODS #3439 OH               | 16.77       
02/14/2026 | 02/13/2026 | 2485935130 | SALTGRASS KITCHEN SAMPLETON OH                  | 95.33       
02/14/2026 | 02/14/2026 | 3979633194 | CORNER BASKET GROCERY #1369 OH                  | 150.49      
02/14/2026 | 02/14/2026 | 9253872448 | FIBERWAVE BROADBAND fiberwave.example OH        | 54.99       
02/14/2026 | 02/14/2026 | 2056117580 | TIDEWATER APPAR SAMPLETON OH                    | 136.82      
02/16/2026 | 02/14/2026 | 3550215895 | CORNER BASKET GROCERY #1369 OH                  | 40.68
```

Gold: `{"cardholder_name": {"value": "Avery Fixtureson", "source_document": 3}, "card_last4": {"value": "7453", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-02-17", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-02-11", "source_document": 1}, "case_reference": {"value": "CS-2026885-712", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-01-20", "source_document": 3}, "posting_date": {"value": "2026-01-21", "source_document": 3}, "amount": {"value": "49.00", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *CLOUDNEST STORAGE PLAN 555-0182 OH", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "cancelled_recurring", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-02-09", "source_document": 3}, "posting_date": {"value": "2026-02-09", "source_document": 3}, "amount": {"value": "7.99", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PAYPAL *PINECREST FITNESS WWW.PINECREST.EXAMPLE", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "cancelled_recurring", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-2248 (settlement, layout kv, noise duplicate_advice, forwarded, mixed_date_formats, out_of_order)

```text
=== Document 1 of 6: Settlement instruction summary, 03.06.2026, Settlement system export ===
Our reference: INS37298000
Instruction status: SENT
Executing broker: Placeholt Execution
Settlement type: Deliver vs payment (DVP)
ISIN: ZZAIUZZZGNN8
Security: DEMOWORTH RETAIL 1.75% 2035
Quantity: 4,228,000 FAMT
Settlement amount: 4,302,712.60
Currency: EUR
Trade date: 3 Jun 2026
Intended settlement date: 5 Jun 2026
Safekeeping account: SAFE-67249863
Counterparty receiving agent: SGCPZZS4
Place of settlement (PSET): CSDEZZD2
Front office trade ID: OMS-2225594
Book: FI-CREDIT-IG-02
Instruction entered by: BC95
Matching: Required (CSD matching)

=== Document 2 of 6: MT548-style status advice, 03.06.2026, Global Custody Example via SWIFT ===
RCVD 2026-06-03 17:31:04 INPUT QUEUE CUSTODY-IN
{1:F01HLSOZZR5XXXX0000000000}{2:O548NGAUZZV7XXXXN}{4:
:16R:GENL
:20C::SEME//CST9019151762
:23G:INST
:98C::PREP//20260603172711
:16R:LINK
:20C::RELA//INS37298000
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZAIUZZZGNN8
DEMOWORTH RETAIL 1.75% 2035
:36B::SETT//FAMT/4228000,
:19A::SETT//EUR4302712,60
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260605
:98A::TRAD//20260603
:16R:SETPRTY
:95P::REAG//SGCPZZS4
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZD2
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SAFE-67249863
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 6: sese.024-style status advice, 03.06.2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2322114199</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-03T14:44:02Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS37298000</AcctOwnrTxId><AcctSvcrTxId>CST2322114199</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZAIUZZZGNN8</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4228000</FaceAmt></SttlmQty>
   <SttlmDt>2026-06-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 6: sese.024-style status advice, 2026-06-05, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST8789725900</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-05T12:08:18Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS37298000</AcctOwnrTxId><AcctSvcrTxId>CST2322114199</AcctSvcrTxId></TxId>
  <SttlmSts><Sttld/></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>4228000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>0</FaceAmt></RmngQty>
   <SttldAmt Ccy="EUR">4302712.60</SttldAmt>
   <RmngAmt Ccy="EUR">0.00</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZAIUZZZGNN8</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4228000</FaceAmt></SttlmQty>
   <SttlmDt>2026-06-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 6: sese.024-style status advice, 2026-06-05, Global Custody Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-06-05 12:27:47 UTC
<AppHdr><BizMsgIdr>CST8789725900</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-05T12:08:18Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS37298000</AcctOwnrTxId><AcctSvcrTxId>CST2322114199</AcctSvcrTxId></TxId>
  <SttlmSts><Sttld/></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>4228000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>0</FaceAmt></RmngQty>
   <SttldAmt Ccy="EUR">4302712.60</SttldAmt>
   <RmngAmt Ccy="EUR">0.00</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZAIUZZZGNN8</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>4228000</FaceAmt></SttlmQty>
   <SttlmDt>2026-06-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 6: Custodian email, 5 Jun 2026, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref INS37298000

FYI, see below.

---------- Forwarded message ----------
From: settlements@global.example
Date: 5 Jun 2026

> <AppHdr><BizMsgIdr>CST4573884022</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-05T08:14:18Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>INS37298000</AcctOwnrTxId><AcctSvcrTxId>CST2322114199</AcctSvcrTxId></TxId>
>   <SttlmSts><Pdg><Rsn><Cd><Cd>PART</Cd></Cd></Rsn></Pdg></SttlmSts>
>   <PrtlSttlm>
>    <SttldQty><FaceAmt>3592000</FaceAmt></SttldQty>
>    <RmngQty><FaceAmt>636000</FaceAmt></RmngQty>
>    <SttldAmt Ccy="EUR">3655473.90</SttldAmt>
>    <RmngAmt Ccy="EUR">647238.70</RmngAmt>
>   </PrtlSttlm>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZAIUZZZGNN8</ISIN></FinInstrmId>
>    <SttlmQty><FaceAmt>4228000</FaceAmt></SttlmQty>
>    <SttlmDt>2026-06-05</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>
```

Gold: `{"instruction_reference": {"value": "INS37298000", "source_document": 1}, "safekeeping_account": {"value": "SAFE-67249863", "source_document": 1}, "isin": {"value": "ZZAIUZZZGNN8", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "4228000", "source_document": 1}, "settlement_amount": {"value": "4302712.60", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-06-03", "source_document": 1}, "intended_settlement_date": {"value": "2026-06-05", "source_document": 1}, "counterparty_bic": {"value": "SGCPZZS4", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-06-03T14:44:02", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-06-03T17:31:04", "source_document": 2}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-06-05T08:14:18", "source_document": 6}, {"status": "settled", "reason_codes": [], "timestamp": "2026-06-05T12:08:18", "source_document": 4}], "latest_status": {"value": "settled", "source_document": 4}, "settled_quantity": {"value": "4228000", "source_document": 4}, "remaining_quantity": {"value": "0", "source_document": 4}, "settled_amount": {"value": "4302712.60", "source_document": 4}, "remaining_amount": {"value": "0.00", "source_document": 4}, "consistency": []}`

## a-extract-r3train-1218 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, ocr)

```text
=== Document 1 of 4: Web dispute form, May 19, 2026, Cardholder ===
Submitted: 05/19/2026
Name: Yusuf Fakenham-Lowe
Contact phone: (214) 555-0140
What happened: I was charged the wrong amount at Orchard Table Cafe. The bill I agreed was $100.18, and the posted amount is higher. I kept the receipt, which shows the correct total. I emailed Orchard Table Cafe first, but they never replied.
Anything else: Could someone please get back to me on this, as it is a fair amount of money.

=== Document 2 of 4: Statement extract, 2026-05-12, Card system ===
Statement extract - Debit Mastercard
Cardholder: Yusuf Fakenham-Lowe
Card number: XXXX-XXXX-XXXX-7054
Closing date: 2026-05-12
Statement period: 2026-04-12 to 2026-05-12
All amounts in USD.

Trans date | Post date  | Description                                          | Amount (USD)
-----------+------------+------------------------------------------------------+-------------
2026-04-13 | 2026-04-13 | HEARTH AND HARVEST FOODS #1299 TX                    | 134.38      
2026-04-14 | 2026-04-14 | HARBORVIEW BISTRO TESTVILLE TX                       | 133.48      
2026-04-14 | 2026-04-15 | NORTHWAVE WIRELESS northwave.example TX              | 72.50       
2026-04-14 | 2026-04-15 | READWISE DIGITAL MAGAZINES readwise.example TX       | 15.49       
2026-04-15 | 2026-04-15 | CORNER BASKET G TESTVILLE TX                         | 86.94       
2026-04-15 | 2026-04-16 | TST* JUNIPER NOODLE BAR TESTVILLE TX                 | 227.52      
2026-04-16 | 2026-04-16 | FIELDSTONE MARKET TESTVILLE TX                       | 156.08      
2026-04-15 | 2026-04-17 | HARBORVIEW BISTRO TESTVILLE TX                       | 21.46       
2026-04-16 | 2026-04-18 | PRAIRIE GAS AND GO TESTVILLE TX                      | 97.29       
2026-04-17 | 2026-04-19 | CORNER BASKET G TESTVILLE TX                         | 178.21      
2026-04-17 | 2026-04-19 | FIELDSTONE MARKET TESTVILLE TX                       | 219.55      
2026-04-19 | 2026-04-19 | HEARTH AND HARVEST FOODS #1299 TX                    | 167.47      
2026-04-19 | 2026-04-20 | CORNER BASKET G TESTVILLE TX                         | 152.52      
2026-04-19 | 2026-04-20 | PAYPAL *PINECREST FITNESS CLUB WWW.PINECREST.EXAMPLE | 39.00       
2026-04-20 | 2026-04-20 | TIDEWATER APPAREL TESTVILLE TX                       | 210.48      
2026-04-19 | 2026-04-21 | SQ *BRIGHTLOOM HOME GOODS #3510 TX                   | 38.29       
2026-04-20 | 2026-04-21 | ORCHARD TABLE CAFE #7754 TX                          | 112.68      
2026-04-21 | 2026-04-22 | LANTERN STREET DI TESTVILLE TX                       | 159.04      
2026-04-23 | 2026-04-23 | CORNER BASKET G TESTVILLE TX                         | 219.55      
2026-04-22 | 2026-04-24 | CORNER BASKET G TESTVILLE TX                         | 80.94       
2026-04-24 | 2026-04-25 | HEARTH AND HARVEST FOODS #1299 TX                    | 201.30      
2026-04-25 | 2026-04-27 | HEARTH AND HARVEST FOODS #1299 TX                    | 201.23      
2026-04-28 | 2026-04-28 | HEARTH AND HARVEST FOODS #1299 TX                    | 164.48      
2026-04-27 | 2026-04-29 | FIELDSTONE MARKET TESTVILLE TX                       | 166.97      
2026-04-27 | 2026-04-29 | SALTGRASS KITCHEN TESTVILLE TX                       | 100.18      
2026-04-28 | 2026-04-29 | FERNHILL GARDE TESTVILLE TX                          | 321.81      
2026-04-28 | 2026-04-29 | HEARTH AND HARVEST FOODS #1299 TX                    | 29.57       
2026-04-30 | 2026-05-02 | FIELDSTONE MARKET TESTVILLE TX                       | 145.38      
2026-05-01 | 2026-05-02 | SQ *QUILLMARK OFFICE SUPPLY #1235 TX                 | 438.41      
2026-05-01 | 2026-05-03 | HEARTH AND HARVEST FOODS #1299 TX                    | 210.41      
2026-05-01 | 2026-05-03 | PRAIRIE GAS AND GO TESTVILLE TX                      | 63.02       
2026-05-04 | 2026-05-04 | FIELDSTONE MARKET TESTVILLE TX                       | 188.62      
2026-05-03 | 2026-05-05 | PRAIRIE GAS AND GO TESTVILLE TX                      | 55.12       
2026-05-05 | 2026-05-05 | FIELDSTONE MARKET TESTVILLE TX                       | 122.11      
2026-05-08 | 2026-05-10 | FIELDSTONE MARKET TESTVILLE TX                       | 52.61

=== Document 3 of 4: Receipt, 2026-04-20, Scanned attachment ===
Orchard Table Cafe
Date: 2026-04-20
Total: 100.18 USD
Thank you fo'r your purchase

=== Document 4 of 4: Bank acknowledgement letter, May 22, 2026, First Example Bank ===
Dear Yusuf Fakenham-Lowe,

We have received your dispute and are looking into it.
Your case reference is CS-2026638-275.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"cardholder_name": {"value": "Yusuf Fakenham-Lowe", "source_document": 2}, "card_last4": {"value": "7054", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 2}, "statement_date": {"value": "2026-05-12", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "web_form", "source_document": 1}, "notice_date": {"value": "2026-05-19", "source_document": 1}, "case_reference": {"value": "CS-2026638-275", "source_document": 4}, "transactions": [{"transaction_date": {"value": "2026-04-20", "source_document": 2}, "posting_date": {"value": "2026-04-21", "source_document": 2}, "amount": {"value": "112.68", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "ORCHARD TABLE CAFE #7754 TX", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "wrong_amount", "source_document": 1}, "merchant_response": {"value": "no_response", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [2, 3], "authoritative_document": 2, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-07-11", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-06-03", "resolve_by": "2026-07-03"}]}`

## a-extract-r3val-0057 (settlement, layout screen, noise out_of_order)

```text
=== Document 1 of 3: Settlement instruction summary, April 16, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE.................. STL98350283
INSTRUCTION STATUS............. LIVE
FUND / CLIENT.................. Mockford Pension Fund
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ DELIVER AGAINST PAYMENT - DVP
ISIN........................... ZZA98HV2LHJ9
SECURITY....................... TEMPLEBY UTILITIES ORD
QUANTITY....................... 20,200 UNITS
SETTLEMENT AMOUNT.............. 1,126,958.00
CURRENCY....................... USD
TRADE DATE..................... 2026-04-15
INTENDED SETTLEMENT DATE....... 2026-04-16
COUNTERPARTY RECEIVING AGENT... QVDWZZN8001
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
OUR CUSTODIAN.................. Custodian Bank Example
FRONT OFFICE TRADE ID.......... OMS-1823622
BOOK........................... CLIENT-SEG-07
INSTRUCTION ENTERED BY......... HS96
MATCHING....................... Required (CSD matching)

=== Document 2 of 3: sese.024-style status advice, April 16, 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7883663643</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-16T09:27:56Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL98350283</AcctOwnrTxId><AcctSvcrTxId>GC7883663643</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DQUA</Cd></Cd></Rsn><Rsn><Cd><Cd>DDAT</Cd></Cd></Rsn><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZA98HV2LHJ9</ISIN></FinInstrmId>
   <SttlmQty><Unit>20200</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">1126958.00</Amt></SttlmAmt>
   <TradDt>2026-04-15</TradDt>
   <SttlmDt>2026-04-16</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>QVDWZZN8001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 3: sese.024-style status advice, April 16, 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC1025153077</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-16T03:24:55Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL98350283</AcctOwnrTxId><AcctSvcrTxId>GC7883663643</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZA98HV2LHJ9</ISIN></FinInstrmId>
   <SttlmQty><Unit>20200</Unit></SttlmQty>
   <SttlmDt>2026-04-16</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "STL98350283", "source_document": 1}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZA98HV2LHJ9", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "20200", "source_document": 1}, "settlement_amount": {"value": "1126958.00", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-04-15", "source_document": 1}, "intended_settlement_date": {"value": "2026-04-16", "source_document": 1}, "counterparty_bic": {"value": "QVDWZZN8001", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-04-16T03:24:55", "source_document": 3}, {"status": "unmatched", "reason_codes": ["DQUA", "DDAT", "SAFE"], "timestamp": "2026-04-16T09:27:56", "source_document": 2}], "latest_status": {"value": "unmatched", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0815 (settlement, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 3: Settlement instruction summary, 04.05.2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE.................. SI35965298
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Example Securities
SETTLEMENT TYPE................ DFP
ISIN........................... ZZRHVMQ9B599
SECURITY....................... QUILLFEATHER PHARMA COM
QUANTITY....................... 221,559 UNITS
SETTLEMENT AMOUNT.............. n/a (free of payment)
INTENDED SETTLEMENT DATE....... 2026-05-06
SAFEKEEPING ACCOUNT............ 10177282
COUNTERPARTY RECEIVING AGENT... VUKOZZN2
PLACE OF SETTLEMENT (PSET)..... CSDEZZF1
FRONT OFFICE TRADE ID.......... OMS-2867582
BOOK........................... CLIENT-SEG-07
INSTRUCTION ENTERED BY......... FM82
MATCHING....................... Required (CSD matching)

=== Document 2 of 3: MT548-style status advice, 04.05.2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-05-04 15:18:39 UTC
{1:F01XITWZZS0XXXX0000000000}{2:O548ELLHZZM4XXXXN}{4:
:16R:GENL
:20C::SEME//GC1062437725
:23G:INST
:16R:LINK
:20C::RELA//SI35965298
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZRHVMQ9B599
:36B::SETT//UNIT/221559,
:98A::SETT//20260506
:16S:SETTRAN
-}

=== Document 3 of 3: sese.024-style status advice, 4 May 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7254783048</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-04T19:59:16Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI35965298</AcctOwnrTxId><AcctSvcrTxId>GC7254783048</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZRHVMQ9B599</ISIN></FinInstrmId>
   <SttlmQty><Unit>221559</Unit></SttlmQty>
   <SttlmDt>2026-05-06</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "SI35965298", "source_document": 1}, "safekeeping_account": {"value": "10177282", "source_document": 1}, "isin": {"value": "ZZRHVMQ9B599", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "221559", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "UNKNOWN", "source_document": null}, "intended_settlement_date": {"value": "2026-05-06", "source_document": 1}, "counterparty_bic": {"value": "VUKOZZN2", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZF1", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["DQUA"], "timestamp": "2026-05-04T15:18:39", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-05-04T19:59:16", "source_document": 3}], "latest_status": {"value": "matched", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0130 (descriptor, layout table, noise none)

```text
Date       | Description                         | Amount
-----------+-------------------------------------+-------
2026-07-24 | BAZR *TEMPLEBY ART SUPS MOCKBURG PA | 40.61 
```

Gold: `{"merchant_name": "Templeby Art Sups", "aggregator": "BAZR", "city": "Mockburg", "state": "PA", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "aggregated"}`
