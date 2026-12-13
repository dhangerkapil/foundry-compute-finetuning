# Review sample, round 3 (generator 1.7.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 8. Verdicts are in data/REVIEW.md.

## a-extract-r3train-1338 (dispute, layout contacts_first/post_trans_ref, noise duplicate_attachment, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Call note, 15/05/2026, Contact centre ===
CALL NOTE | agent: Priya S. | caller: Elio Samplefield | 2026-05-15
- Caller verified via security questions as Elio Samplefield.
- Caller states: I was charged the wrong amount at Cedar & Pine Outfitters for 114.87 GBP on 5 Apr 2026. The bill I agreed was £109.87, and the posted amount is higher.
- I can send the receipt, which shows the correct total.
- This is on my debit card.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 16 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 4: Statement extract, 16/04/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Elio Samplefield
Card number: XXXX-XXXX-XXXX-9968
Closing date: 16/04/2026
Statement period: 16/03/2026 to 16/04/2026
All amounts in GBP.

Posted     | Trans      | Reference  | Description                  | Amount (GBP)
-----------+------------+------------+------------------------------+-------------
18/03/2026 | 17/03/2026 | 8704530920 | HARBOURSIDE HOME INSURANCE   | 23.60       
           |            |            | 555-0146 GB                  |             
18/03/2026 | 18/03/2026 | 9450925189 | ROADMARK FUEL EXAMPLEFORD GB | 102.48      
20/03/2026 | 19/03/2026 | 4432427719 | SALTGRASS KITCHEN            | 59.74       
           |            |            | EXAMPLEFORD GB               |             
21/03/2026 | 20/03/2026 | 8409061699 | CORNER BASKET GROCERY #9585  | 39.34       
           |            |            | GB                           |             
23/03/2026 | 23/03/2026 | 8464877048 | READWISE DIGITAL MAGAZINES   | 29.99       
           |            |            | readwise.example GB          |             
25/03/2026 | 23/03/2026 | 6882810336 | FIELDSTONE MARKET            | 44.98       
           |            |            | EXAMPLEFORD GB               |             
25/03/2026 | 23/03/2026 | 6564416923 | HEARTH AND HARVEST FOODS     | 101.98      
           |            |            | #7446 GB                     |             
26/03/2026 | 25/03/2026 | 8470088237 | HEARTH AND HARVEST FOODS     | 127.96      
           |            |            | #7446 GB                     |             
26/03/2026 | 26/03/2026 | 9115277642 | FIELDSTONE MARKET            | 87.56       
           |            |            | EXAMPLEFORD GB               |             
26/03/2026 | 26/03/2026 | 5256654358 | TIDEWATER APPAREL            | 122.85      
           |            |            | EXAMPLEFORD GB               |             
29/03/2026 | 27/03/2026 | 5075245285 | QUILLMARK OFFICE SUPPLY      | 152.71      
           |            |            | EXAMPLEFORD GB               |             
29/03/2026 | 28/03/2026 | 5306144380 | TIDEWATER APPAREL            | 114.41      
           |            |            | EXAMPLEFORD GB               |             
30/03/2026 | 28/03/2026 | 1736392498 | FIELDSTONE MARKET            | 64.15       
           |            |            | EXAMPLEFORD GB               |             
31/03/2026 | 29/03/2026 | 6674813517 | SQ *LANTERN STREET DINER     | 197.32      
           |            |            | EXAMPLEFORD GB               |             
31/03/2026 | 30/03/2026 | 1456547431 | CORNER BASKET GROCERY #9585  | 63.27       
           |            |            | GB                           |             
31/03/2026 | 31/03/2026 | 1308061163 | ROADMARK FUEL EXAMPLEFORD GB | 44.76       
01/04/2026 | 01/04/2026 | 3483380499 | HEARTH AND HARVEST FOODS     | 99.40       
           |            |            | #7446 GB                     |             
02/04/2026 | 31/03/2026 | 1817338756 | FIBREWAVE BROADBAN           | 32.00       
           |            |            | WWW.FIBREWAVE.EXAMPLE        |             
02/04/2026 | 31/03/2026 | 5292290921 | MOORSIDE FUEL #938 GB        | 101.63      
03/04/2026 | 01/04/2026 | 1678666880 | CORNER BASKET GROCERY #9585  | 192.69      
           |            |            | GB                           |             
03/04/2026 | 01/04/2026 | 9796069867 | HEARTH AND HARVEST FOODS     | 155.43      
           |            |            | #7446 GB                     |             
03/04/2026 | 01/04/2026 | 4319222765 | JUNIPER NOODLE B             | 114.07      
           |            |            | EXAMPLEFORD GB               |             
03/04/2026 | 03/04/2026 | 3751087600 | HEARTH AND HARVEST FOODS     | 25.71       
           |            |            | #7446 GB                     |             
04/04/2026 | 04/04/2026 | 6129804136 | TST* COPPERLEAF GRILL        | 181.04      
           |            |            | EXAMPLEFORD GB               |             
06/04/2026 | 04/04/2026 | 2964510990 | SQ *LANTERN STREET DINER     | 116.59      
           |            |            | EXAMPLEFORD GB               |             
06/04/2026 | 05/04/2026 | 3373367709 | HEARTH AND HARVEST FOODS     | 113.01      
           |            |            | #7446 GB                     |             
07/04/2026 | 05/04/2026 | 9871137599 | SP CEDAR AND PINE            | 114.87      
           |            |            | OUTFITTERS 555-0140 GB       |             
07/04/2026 | 06/04/2026 | 7373598998 | HEARTH AND HARVEST FOODS     | 144.99      
           |            |            | #7446 GB                     |             
08/04/2026 | 07/04/2026 | 4969820916 | TST* COPPERLEAF GRILL        | 82.07       
           |            |            | EXAMPLEFORD GB               |             
08/04/2026 | 08/04/2026 | 1362404183 | HARBORVIEW BISTRO            | 140.02      
           |            |            | EXAMPLEFORD GB               |             
08/04/2026 | 08/04/2026 | 1207761177 | MOORSIDE FUEL #938 GB        | 35.16       
09/04/2026 | 07/04/2026 | 2960669337 | MOORSIDE FUEL #938 GB        | 20.24       
09/04/2026 | 07/04/2026 | 3825971946 | SQ *FERNHILL GARDEN CENTRE   | 128.72      
           |            |            | EXAMPLEFORD GB               |             
09/04/2026 | 08/04/2026 | 2445613747 | HEARTH AND HARVEST FOODS     | 42.97       
           |            |            | #7446 GB                     |             
09/04/2026 | 09/04/2026 | 6564571470 | SQ *ORCHARD TABLE C          | 198.05      
           |            |            | EXAMPLEFORD GB               |             
10/04/2026 | 08/04/2026 | 7045768088 | FIELDSTONE MARKET            | 30.00       
           |            |            | EXAMPLEFORD GB               |             
10/04/2026 | 08/04/2026 | 8609960829 | JUNIPER NOODLE B             | 48.17       
           |            |            | EXAMPLEFORD GB               |             
10/04/2026 | 09/04/2026 | 9163115785 | SQ *LANTERN STREET DINER     | 179.09      
           |            |            | EXAMPLEFORD GB               |             
10/04/2026 | 10/04/2026 | 3457418716 | MOORSIDE FUEL #938 GB        | 77.37       
11/04/2026 | 10/04/2026 | 7721886670 | PAYPAL *CEDARLINE STREAMING  | 29.99       
           |            |            | WWW.CEDARLINE.EXAMPLE        |             
11/04/2026 | 11/04/2026 | 8467548485 | HEARTH AND HARVEST FOODS     | 209.37      
           |            |            | #7446 GB                     |             
11/04/2026 | 11/04/2026 | 3519630612 | ROADMARK FUEL EXAMPLEFORD GB | 94.55       
12/04/2026 | 10/04/2026 | 1122330777 | FIELDSTONE MARKET            | 127.05      
           |            |            | EXAMPLEFORD GB               |             
12/04/2026 | 11/04/2026 | 1613913822 | BRIGHTCELL MOBILE            | 25.00       
           |            |            | brightcell.example GB        |             
12/04/2026 | 11/04/2026 | 8032925790 | QUILLMARK OFFICE SUPPLY      | 308.67      
           |            |            | EXAMPLEFORD GB               |             
12/04/2026 | 11/04/2026 | 1049179207 | ROADMARK FUEL EXAMPLEFORD GB | 22.91       
12/04/2026 | 12/04/2026 | 4234441129 | HEARTH AND HARVEST FOODS     | 43.22       
           |            |            | #7446 GB                     |             
12/04/2026 | 12/04/2026 | 1505127828 | ROADMARK FUEL EXAMPLEFORD GB | 84.37       
13/04/2026 | 12/04/2026 | 2418332506 | ROADMARK FUEL EXAMPLEFORD GB | 31.48

=== Document 3 of 4: Order confirmation, 5 Apr 2026, Attachment ===
Cedar & Pine Outfitters
Date: 5 Apr 2026
Total: GBP 109.87
Entry mode: Online
Thank you for your purchase

=== Document 4 of 4: Order confirmation (second copy), 5 Apr 2026, Attachment ===
Cedar & Pine Outfitters
Date: 5 Apr 2026
Total: GBP 109.87
Entry mode: Online
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Elio Samplefield", "source_document": 2}, "card_last4": {"value": "9968", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-04-16", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 1}, "notice_date": {"value": "2026-05-15", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-04-05", "source_document": 2}, "posting_date": {"value": "2026-04-07", "source_document": 2}, "amount": {"value": "114.87", "source_document": 2}, "currency": {"value": "GBP", "source_document": 2}, "merchant_as_on_statement": {"value": "SP CEDAR AND PINE OUTFITTERS 555-0140 GB", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 3}, "claimed_issue": {"value": "wrong_amount", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [2, 3, 4], "authoritative_document": 2, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-0492 (settlement, layout table, noise out_of_order)

```text
=== Document 1 of 3: Settlement instruction summary, 25.05.2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | SI79208928
Instruction status           | SENT
Executing broker             | Placeholt Execution
Settlement type              | DELIVER FREE - DFP
ISIN                         | ZZG07P89L512
Security                     | QUILLFEATHER PHARMA 3.5% 2037
Quantity                     | 841,000 FAMT
Settlement amount            | n/a (free of payment)
Trade date                   | 2026-05-25
Intended settlement date     | 2026-05-27
Safekeeping account          | SAFE-14012167
Counterparty receiving agent | ATNTZZP6
Place of settlement (PSET)   | ICSDZZB1XXX
Our custodian                | Sub-custodian Example
Front office trade ID        | OMS-4780805
Book                         | FI-CREDIT-01
Instruction entered by       | DG37
Matching                     | Required (CSD matching)

=== Document 2 of 3: MT548-style status advice, 27.05.2026, Sub-custodian Example via SWIFT ===
RCVD 2026-05-27 06:12:33 INPUT QUEUE CUSTODY-IN
{1:F01HGUIZZQ4XXXX0000000000}{2:O548ZEZIZZS5XXXXN}{4:
:16R:GENL
:20C::SEME//GC6328848860
:23G:INST
:98C::PREP//20260527060936
:16R:LINK
:20C::RELA//SI79208928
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
:35B:ISIN ZZG07P89L512
:36B::SETT//FAMT/841000,
:36B::PSTA//FAMT/312000,
:36B::RSTA//FAMT/529000,
:98A::SETT//20260527
:16S:SETTRAN
-}

=== Document 3 of 3: sese.024-style status advice, 25.05.2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7156584259</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-25T16:10:35Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI79208928</AcctOwnrTxId><AcctSvcrTxId>GC7156584259</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZG07P89L512</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>841000</FaceAmt></SttlmQty>
   <TradDt>2026-05-25</TradDt>
   <SttlmDt>2026-05-27</SttlmDt>
   <SfkpgAcct>SAFE-14012167</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>ICSDZZB1XXX</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>ATNTZZP6</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "SI79208928", "source_document": 1}, "safekeeping_account": {"value": "SAFE-14012167", "source_document": 1}, "isin": {"value": "ZZG07P89L512", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "841000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-05-25", "source_document": 1}, "intended_settlement_date": {"value": "2026-05-27", "source_document": 1}, "counterparty_bic": {"value": "ATNTZZP6", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-05-25T16:10:35", "source_document": 3}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-05-27T06:12:33", "source_document": 2}], "latest_status": {"value": "partially_settled", "source_document": 2}, "settled_quantity": {"value": "312000", "source_document": 2}, "remaining_quantity": {"value": "529000", "source_document": 2}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1402 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 5: Call note, 08/08/2026, Contact center ===
CALL NOTE | agent: Tomas K. | caller: Gale Ashgrove-Test | August 8, 2026
- Caller verified via security questions as Gale Ashgrove-Test.
- Caller states: my teenage son used my card on their website without my permission to pay Pinecrest Fitness Club for $22.99 on Jun 16, 2026 and Cloudnest Storage Plan for $15.49. I did not authorize these payments.
- He has admitted it and I have taken the card back.
- I tried to withdraw cash at ATMs several times (Cornercash Atm on Jun 28, 2026 and First Example Bank for $180.00). Each time my account was debited but no cash came out.
- There was nobody else at the machine.
- The screen said the transaction could not be completed.
- Case reference CS-2026909-727 given to the customer.
- Advised caller of the dispute process and that we may contact the merchant.
- Call duration 19 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 5: Web dispute form, 08/11/2026, Cardholder ===
Submitted: August 11, 2026
Name: Gale Ashgrove-Test
Contact phone: (512) 555-0142
What happened: I was charged twice by Orchard Table Cafe for $126.67 on June 17, 2026. I only made one purchase, so the second charge is the wrong one. Both charges are for exactly the same amount. I think the payment went through twice. I need to add to my dispute.
Anything else: I would appreciate it if someone could look into this quickly.

=== Document 3 of 5: Statement extract, 2026-07-12, Card system ===
Statement extract - Debit Mastercard
Cardholder: Gale Ashgrove-Test
Card number: XXXX-XXXX-XXXX-3923
Statement date: 2026-07-12
Statement period: 2026-06-11 to 2026-07-12
All amounts in USD.

Trans date | Post date  | Description                                  | Amount (USD)
-----------+------------+----------------------------------------------+-------------
2026-06-12 | 2026-06-14 | ROADMARK FUEL TESTVILLE TX                   | 76.97       
2026-06-14 | 2026-06-16 | HEARTH AND HARVEST FOODS TESTVILLE TX        | 77.27       
2026-06-14 | 2026-06-16 | CLOUDNEST STORAGE PLAN WWW.CLOUDNEST.EXAMPLE | 15.49       
2026-06-16 | 2026-06-17 | PRAIRIE GAS AND GO TESTVILLE TX              | 28.02       
2026-06-16 | 2026-06-17 | PINECREST FITN pinecrest.example TX          | 22.99       
2026-06-17 | 2026-06-17 | ORCHARD TABLE CAFE WWW.ORCHARD.EXAMPLE       | 126.67      
2026-06-17 | 2026-06-18 | ORCHARD TABLE CAFE WWW.ORCHARD.EXAMPLE       | 126.67      
2026-06-18 | 2026-06-19 | HEARTH AND HARVEST FOODS TESTVILLE TX        | 177.17      
2026-06-19 | 2026-06-20 | CORNER BASKET GROCERY TESTVILLE TX           | 172.54      
2026-06-19 | 2026-06-20 | CORNER BASKET GROCERY TESTVILLE TX           | 57.45       
2026-06-21 | 2026-06-21 | PRAIRIE GAS AND GO TESTVILLE TX              | 102.83      
2026-06-21 | 2026-06-21 | SQ *HARBORVIEW BISTR TESTVILLE TX            | 82.34       
2026-06-22 | 2026-06-23 | READWISE DIGIT WWW.READWISE.EXAMPLE          | 49.00       
2026-06-22 | 2026-06-23 | ROADMARK FUEL TESTVILLE TX                   | 80.58       
2026-06-23 | 2026-06-23 | CEDAR AND PINE OUT TESTVILLE TX              | 258.86      
2026-06-23 | 2026-06-24 | FIELDSTONE MARKET TESTVILLE TX               | 177.77      
2026-06-23 | 2026-06-24 | ATM WITHDRAWAL FIRST EXAMPLE BANK TESTVILLE  | 180.00      
2026-06-24 | 2026-06-24 | CORNER BASKET GROCERY TESTVILLE TX           | 102.58      
2026-06-24 | 2026-06-26 | HEARTH AND HARVEST FOODS TESTVILLE TX        | 76.87       
2026-06-25 | 2026-06-27 | KEYSTONE AUTO INSURANCE 555-0183 TX          | 86.40       
2026-06-25 | 2026-06-27 | PRAIRIE GAS AND GO TESTVILLE TX              | 95.22       
2026-06-26 | 2026-06-27 | SQ *HARBORVIEW BISTR TESTVILLE TX            | 224.80      
2026-06-26 | 2026-06-28 | ROADMARK FUEL TESTVILLE TX                   | 57.39       
2026-06-27 | 2026-06-29 | SQ *MARLOW SHOE CO TESTVILLE TX              | 425.43      
2026-06-27 | 2026-06-29 | TST* SALTGRASS KITCH #4141 TX                | 234.55      
2026-06-29 | 2026-06-29 | CORNER BASKET GROCERY TESTVILLE TX           | 211.52      
2026-06-28 | 2026-06-30 | ATM WITHDRAWAL CORNERCASH ATM TESTVILLE      | 80.00       
2026-07-01 | 2026-07-02 | CORNER BASKET GROCERY TESTVILLE TX           | 74.44       
2026-07-01 | 2026-07-02 | SQ *TIDEWATER APPARE TESTVILLE TX            | 141.33      
2026-07-02 | 2026-07-02 | FIELDSTONE MARKET TESTVILLE TX               | 70.55       
2026-07-02 | 2026-07-02 | PRAIRIE GAS AND GO TESTVILLE TX              | 29.92       
2026-07-01 | 2026-07-03 | NORTHWAVE WIRELESS WWW.NORTHWAVE.EXAMPLE     | 50.00       
2026-07-01 | 2026-07-03 | SQ *TIDEWATER APPARE TESTVILLE TX            | 301.01      
2026-07-02 | 2026-07-03 | FIBERWAVE BROADBAND fiberwave.example TX     | 54.99       
2026-07-02 | 2026-07-04 | ROADMARK FUEL TESTVILLE TX                   | 80.70       
2026-07-04 | 2026-07-04 | FERNHILL GARDEN CENTER #9156 TX              | 222.73      
2026-07-04 | 2026-07-04 | SQ *COPPERLEAF GRILL TESTVILLE TX            | 152.11      
2026-07-05 | 2026-07-05 | HEARTH AND HARVEST FOODS TESTVILLE TX        | 41.83       
2026-07-04 | 2026-07-06 | FIELDSTONE MARKET TESTVILLE TX               | 176.58      
2026-07-04 | 2026-07-06 | PRAIRIE GAS AND GO TESTVILLE TX              | 48.04       
2026-07-07 | 2026-07-07 | FIELDSTONE MARKET TESTVILLE TX               | 133.28      
2026-07-07 | 2026-07-08 | ROADMARK FUEL TESTVILLE TX                   | 35.35       
2026-07-08 | 2026-07-08 | SQ *LANTERN STREET DINER TESTVILLE TX        | 64.76

=== Document 4 of 5: Merchant reply, Aug 20, 2026, Orchard Table Cafe ===
From: care@orchard.example
To: gale63@example.net
Date: Aug 20, 2026
Subject: Your request

Dear Gale Ashgrove-Test,

Thank you for contacting Orchard Table Cafe customer care about your payment of $126.67 on June 17, 2026.
We can see the payment was taken twice and have cancelled the second one.
We have agreed to refund 126.67 USD to your card. It can take up to 10 business days to show on your account.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-721452

Kind regards,
Orchard Table Cafe Customer Care

=== Document 5 of 5: Pending transactions screen, 06/16/2026, Mobile app ===
Pending transactions (screenshot)
2026-06-16  PINECREST FITN pinecrest.example TX  22.99  PENDING
```

Gold: `{"cardholder_name": {"value": "Gale Ashgrove-Test", "source_document": 3}, "card_last4": {"value": "3923", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 3}, "statement_date": {"value": "2026-07-12", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 1}, "notice_date": {"value": "2026-08-08", "source_document": 1}, "case_reference": {"value": "CS-2026909-727", "source_document": 1}, "transactions": [{"transaction_date": {"value": "2026-06-14", "source_document": 3}, "posting_date": {"value": "2026-06-16", "source_document": 3}, "amount": {"value": "15.49", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "CLOUDNEST STORAGE PLAN WWW.CLOUDNEST.EXAMPLE", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-06-16", "source_document": 3}, "posting_date": {"value": "2026-06-17", "source_document": 3}, "amount": {"value": "22.99", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "PINECREST FITN pinecrest.example TX", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-06-17", "source_document": 3}, "posting_date": {"value": "2026-06-18", "source_document": 3}, "amount": {"value": "126.67", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "ORCHARD TABLE CAFE WWW.ORCHARD.EXAMPLE", "source_document": 3}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "duplicate", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "126.67", "source_document": 4}}, {"transaction_date": {"value": "2026-06-23", "source_document": 3}, "posting_date": {"value": "2026-06-24", "source_document": 3}, "amount": {"value": "180.00", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "ATM WITHDRAWAL FIRST EXAMPLE BANK TESTVILLE", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "atm_cash_not_dispensed", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-06-28", "source_document": 3}, "posting_date": {"value": "2026-06-30", "source_document": 3}, "amount": {"value": "80.00", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "ATM WITHDRAWAL CORNERCASH ATM TESTVILLE", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "atm_cash_not_dispensed", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-05", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-10", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-21", "resolve_by": "2026-09-22"}, {"code": "DSP-FR-05", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-09-10", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-21", "resolve_by": "2026-09-22"}, {"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-09-10", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-08-21", "resolve_by": "2026-09-22"}, {"code": "DSP-AC-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(v)", "statement_deadline": "2026-09-10", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-21", "resolve_by": "2026-09-22"}, {"code": "DSP-AC-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(v)", "statement_deadline": "2026-09-10", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-08-21", "resolve_by": "2026-09-22"}]}`

## a-extract-r3train-1985 (settlement, layout kv, noise correction, duplicate_advice, mixed_date_formats, out_of_order)

```text
=== Document 1 of 7: Settlement instruction summary, 06/08/2026, Settlement system export ===
Our reference: BO52299979
Instruction status: SENT
Executing broker: Sampleton Brokers
Settlement type: DFP
ISIN: ZZ9323MNZSM6
Security: TEMPLEBY UTILITIES ORD SHS
Quantity: 140,160 UNITS
Settlement amount: n/a (free of payment)
Trade date: 06/08/2026
Intended settlement date: 06/09/2026
Safekeeping account: SAFE-15175956
Counterparty receiving agent: WAABZZR3
Place of settlement (PSET): CSDUZZN1
Our custodian: Global Custody Example
Front office trade ID: OMS-9004121
Book: EQ-CASH-01
Instruction entered by: TE96
Matching: Required (CSD matching)

=== Document 2 of 7: sese.024-style status advice, 06/09/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S2033991550</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-09T18:06:55Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO52299979</AcctOwnrTxId><AcctSvcrTxId>S2033991550</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Flng><Rsn><Cd><Cd>LATE</Cd></Cd></Rsn></Flng></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ9323MNZSM6</ISIN></FinInstrmId>
   <SttlmQty><Unit>140160</Unit></SttlmQty>
   <SttlmDt>2026-06-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 7: Desk chat, 2026-06-08, Settlements desk chat ===
[21:10] Hugo Mockford: picking up BO52299979 (TEMPLEBY UTILITIES ORD SHS), shout if someone already has it
[21:16] Jory Quillfeather: isn't it 140,960 shares? that's what I have on my blotter
[21:25] Hana Placeholt: I'd trust the instruction, the blotter wasn't updated
[21:28] Hana Placeholt: custodian shows it acknowledged, no match yet
[21:30] Jory Quillfeather: nothing to do until ISD
[21:31] Hugo Mockford: cc'ing the client team

=== Document 4 of 7: sese.024-style status advice, 06/09/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S3039567310</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-09T08:50:48Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO52299979</AcctOwnrTxId><AcctSvcrTxId>S3039567310</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>LACK</Cd></Cd></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZ9323MNZSM6</ISIN></FinInstrmId>
   <SttlmQty><Unit>140160</Unit></SttlmQty>
   <TradDt>2026-06-08</TradDt>
   <SttlmDt>2026-06-09</SttlmDt>
   <SfkpgAcct>SAFE-15175956</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>WAABZZR3</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 7: sese.024-style status advice, 2026-06-08, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S5010486096</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-08T20:44:12Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO52299979</AcctOwnrTxId><AcctSvcrTxId>S5010486096</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ9323MNZSM6</ISIN></FinInstrmId>
   <SttlmQty><Unit>140160</Unit></SttlmQty>
   <SttlmDt>2026-06-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 7: sese.024-style status advice, 2026-06-08, Global Custody Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-06-08 21:56:47 UTC
<AppHdr><BizMsgIdr>S5010486096</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-08T20:44:12Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO52299979</AcctOwnrTxId><AcctSvcrTxId>S5010486096</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ9323MNZSM6</ISIN></FinInstrmId>
   <SttlmQty><Unit>140160</Unit></SttlmQty>
   <SttlmDt>2026-06-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 7: MT548-style status advice, 2026-06-09, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-06-09 01:37:02
{1:F01SUTGZZK6XXXX0000000000}{2:O548LBENZZH2XXXXN}{4:
:16R:GENL
:20C::SEME//S6334241505
:23G:INST
:16R:LINK
:20C::RELA//BO52299979
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ9323MNZSM6
:36B::SETT//UNIT/140160,
:98A::SETT//20260609
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "BO52299979", "source_document": 1}, "safekeeping_account": {"value": "SAFE-15175956", "source_document": 1}, "isin": {"value": "ZZ9323MNZSM6", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "140160", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-06-08", "source_document": 1}, "intended_settlement_date": {"value": "2026-06-09", "source_document": 1}, "counterparty_bic": {"value": "WAABZZR3", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-06-08T20:44:12", "source_document": 5}, {"status": "matched", "reason_codes": [], "timestamp": "2026-06-09T01:37:02", "source_document": 7}, {"status": "pending", "reason_codes": ["LACK"], "timestamp": "2026-06-09T08:50:48", "source_document": 4}, {"status": "failed", "reason_codes": ["LATE"], "timestamp": "2026-06-09T18:06:55", "source_document": 2}], "latest_status": {"value": "failed", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "quantity", "documents": [1, 3], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3train-0594 (descriptor, layout table, noise ocr)

```text
Date       | Description                                       | Amount
-----------+---------------------------------------------------+-------
06/27/2026 | QPAY*NOTREAL MOVIE RENTALS PLACEHOLDER SPRINGS CO | 786.77
```

Gold: `{"merchant_name": "Notreal Movie Rentals", "aggregator": "QPAY", "city": "Placeholder Springs", "state": "CO", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "aggregated"}`

## a-extract-r3train-0599 (dispute, layout contacts_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 3: Email, 05/10/2026, Cardholder ===
From: Wren Exampleton <wren.exampleton@example.org>
To: disputes@bank.example
Date: 2026-05-10
Subject: Disputed charges

Hello,

I was charged twice by Northfield Electronics for $197.59. I only made one purchase, so the second charge is the wrong one. I paid in person with chip and PIN. Both charges are for exactly the same amount. I think the payment went through twice. I do not recognize the charge from Circuitry Outlet for $481.16. Nobody else has the card, so these must be online orders. I can only think the number was taken in a data breach. Circuitry Outlet is not a company I have ever dealt with. I asked Northfield Electronics for my money back and they refused.

I would appreciate it if someone could look into this quickly. Do I need to do anything else at this point? I can be reached on my phone during the day if anything is unclear. I need this money back before my next bill is due.

Thanks,
Wren Exampleton

=== Document 2 of 3: Statement extract, 2026-03-24, Card system ===
Statement extract - Debit Mastercard
Cardholder: Wren Exampleton
Card number: XXXX-XXXX-XXXX-7046
Closing date: 2026-03-24
Statement period: 2026-02-23 to 2026-03-24
All amounts in USD.

Posted     | Description                                          | Amount (USD)
-----------+------------------------------------------------------+-------------
2026-02-24 | CLOUDNEST STORAGE cloudnest.example GA               | 15.49       
2026-02-25 | PAYPAL *PINECREST FITNESS CLUB WWW.PINECREST.EXAMPLE | 49.00       
2026-02-25 | TST* LANTERN STREET DINER #9417 GA                   | 213.25      
2026-02-26 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 12.48       
2026-02-26 | ROADMARK FUEL STUBBSVILLE GA                         | 56.41       
2026-03-01 | FIELDSTONE MARKET STUBBSVILLE GA                     | 130.29      
2026-03-01 | HEARTH AND HAR STUBBSVILLE GA                        | 81.99       
2026-03-02 | FIELDSTONE MARKET STUBBSVILLE GA                     | 91.02       
2026-03-04 | BRIGHTCELL MOBILE 555-0187 GA                        | 65.00       
2026-03-05 | CEDAR AND PINE OUTFITTERS STUBBSVILLE GA             | 118.68      
2026-03-05 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 78.62       
2026-03-05 | PRAIRIE GAS AND STUBBSVILLE GA                       | 34.37       
2026-03-07 | FIBERWAVE BROADBAND fiberwave.example GA             | 39.99       
2026-03-07 | HEARTH AND HAR STUBBSVILLE GA                        | 98.89       
2026-03-07 | QUILLMARK OFFICE S STUBBSVILLE GA                    | 383.38      
2026-03-08 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 149.09      
2026-03-08 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 132.09      
2026-03-08 | BRIGHTLOOM HOME GOODS STUBBSVILLE GA                 | 230.09      
2026-03-08 | HARBORVIEW BISTRO STUBBSVILLE GA                     | 57.15       
2026-03-09 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 63.90       
2026-03-09 | JUNIPER NOODLE STUBBSVILLE GA                        | 139.47      
2026-03-09 | NORTHFIELD ELECTRONICS #7244 GA                      | 197.59      
2026-03-10 | NORTHFIELD ELECTRONICS #7244 GA                      | 197.59      
2026-03-10 | CEDAR AND PINE OUTFITTERS STUBBSVILLE GA             | 144.23      
2026-03-12 | HEARTH AND HAR STUBBSVILLE GA                        | 142.65      
2026-03-13 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 49.03       
2026-03-13 | SQ *TIDEWATER APPAREL STUBBSVILLE GA                 | 209.64      
2026-03-14 | HEARTH AND HAR STUBBSVILLE GA                        | 199.53      
2026-03-14 | NORTHWAVE WIREL WWW.NORTHWAVE.EXAMPLE                | 72.50       
2026-03-16 | CIRCUITRY OUTLET circuitry.example GA                | 481.16      
2026-03-17 | ROADMARK FUEL STUBBSVILLE GA                         | 57.61       
2026-03-18 | FIELDSTONE MARKET STUBBSVILLE GA                     | 186.14      
2026-03-18 | QUILLMARK OFFICE S STUBBSVILLE GA                    | 349.68      
2026-03-20 | TST* LANTERN STREET DINER #9417 GA                   | 43.48       
2026-03-20 | SQ *TIDEWATER APPAREL STUBBSVILLE GA                 | 396.72      
2026-03-21 | PRAIRIE GAS AND STUBBSVILLE GA                       | 86.52       
2026-03-22 | CORNER BASKET GROCERY STUBBSVILLE GA                 | 153.48      
2026-03-22 | HEARTH AND HAR STUBBSVILLE GA                        | 31.64       
2026-03-22 | ROADMARK FUEL STUBBSVILLE GA                         | 109.83      
2026-03-22 | PRAIRIE GAS AND STUBBSVILLE GA                       | 71.81       
2026-03-23 | ORCHARD TABLE CAFE STUBBSVILLE GA                    | 130.06

=== Document 3 of 3: Pending transactions screen, 2026-03-14, Mobile app ===
Pending transactions (screenshot)
2026-03-14  CIRCUITRY OUTLET circuitry.example GA  481.16  PENDING
```

Gold: `{"cardholder_name": {"value": "Wren Exampleton", "source_document": 2}, "card_last4": {"value": "7046", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 2}, "statement_date": {"value": "2026-03-24", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "email", "source_document": 1}, "notice_date": {"value": "2026-05-10", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-03-10", "source_document": 2}, "amount": {"value": "197.59", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "NORTHFIELD ELECTRONICS #7244 GA", "source_document": 2}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "duplicate", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-03-16", "source_document": 2}, "amount": {"value": "481.16", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "CIRCUITRY OUTLET circuitry.example GA", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-05-23", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-05-22", "resolve_by": "2026-08-08"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-05-23", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-05-22", "resolve_by": "2026-06-24"}]}`

## a-extract-r3train-0295 (settlement, layout screen, noise cancel_resend, correction, mixed_date_formats)

```text
=== Document 1 of 9: Settlement instruction summary, 20.02.2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  SAMPLEFIELD INVESTMENTS
============================================================
OUR REFERENCE................... BO75541422
INSTRUCTION STATUS.............. CANCELLED
FUND / CLIENT................... Samplefield Investments
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RECEIVE AGAINST PAYMENT - RVP
ISIN............................ ZZFA9GEFMNF9
SECURITY........................ QUILLFEATHER PHARMA ORD
QUANTITY........................ 236,329 UNITS
SETTLEMENT AMOUNT............... 84,745,216.11
CURRENCY........................ EUR
TRADE DATE...................... 2026-02-20
INTENDED SETTLEMENT DATE........ 2026-02-24
SAFEKEEPING ACCOUNT............. 36493643
COUNTERPARTY DELIVERING AGENT... YGJOZZH8
PLACE OF SETTLEMENT (PSET)...... CSDEZZF1
FRONT OFFICE TRADE ID........... FO-9045759
BOOK............................ CLIENT-SEG-07
INSTRUCTION ENTERED BY.......... NR94
MATCHING........................ Required (CSD matching)

=== Document 2 of 9: MT548-style status advice, 2026-02-20, Custodian Bank Example via SWIFT ===
RCVD 2026-02-20 10:05:00 INPUT QUEUE CUSTODY-IN
{1:F01RRMDZZJ9XXXX0000000000}{2:O548FRQSZZR7XXXXN}{4:
:16R:GENL
:20C::SEME//S2251825681
:23G:INST
:16R:LINK
:20C::RELA//BO75541422
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANI
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZFA9GEFMNF9
:36B::SETT//UNIT/236329,
:98A::SETT//20260224
:16S:SETTRAN
-}

=== Document 3 of 9: Settlement instruction summary, 2026-02-20, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  SAMPLEFIELD INVESTMENTS
============================================================
OUR REFERENCE................... BO30038221
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
REPLACES........................ BO75541422 (cancelled)
FUND / CLIENT................... Samplefield Investments
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RECEIVE AGAINST PAYMENT - RVP
ISIN............................ ZZFA9GEFMNF9
SECURITY........................ QUILLFEATHER PHARMA ORD
QUANTITY........................ 236,329 UNITS
SETTLEMENT AMOUNT............... 84,745,216.11
CURRENCY........................ EUR
TRADE DATE...................... 2026-02-20
INTENDED SETTLEMENT DATE........ 2026-02-24
SAFEKEEPING ACCOUNT............. 36493643
COUNTERPARTY DELIVERING AGENT... YGJOZZH8
PLACE OF SETTLEMENT (PSET)...... CSDEZZD2
FRONT OFFICE TRADE ID........... FO-9045759
BOOK............................ CLIENT-SEG-07
INSTRUCTION ENTERED BY.......... NR94 (amendment)
MATCHING........................ Required (CSD matching)

=== Document 4 of 9: sese.024-style status advice, 2026-02-20, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S6696173493</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-20T13:56:29Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO30038221</AcctOwnrTxId><AcctSvcrTxId>S6696173493</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZFA9GEFMNF9</ISIN></FinInstrmId>
   <SttlmQty><Unit>236329</Unit></SttlmQty>
   <SttlmDt>2026-02-24</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 9: sese.024-style status advice, 2026-02-20, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S4127241233</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-20T16:57:21Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO30038221</AcctOwnrTxId><AcctSvcrTxId>S4127241233</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZFA9GEFMNF9</ISIN></FinInstrmId>
   <SttlmQty><Unit>236329</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">84745216.11</Amt></SttlmAmt>
   <TradDt>2026-02-20</TradDt>
   <SttlmDt>2026-02-24</SttlmDt>
   <SfkpgAcct>36493643</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZD2</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>YGJOZZH8</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 9: sese.024-style status advice, 20 Feb 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S6958334625</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-20T19:38:25Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO30038221</AcctOwnrTxId><AcctSvcrTxId>S6958334625</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZFA9GEFMNF9</ISIN></FinInstrmId>
   <SttlmQty><Unit>236329</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">84745216.11</Amt></SttlmAmt>
   <TradDt>2026-02-20</TradDt>
   <SttlmDt>2026-02-24</SttlmDt>
   <SfkpgAcct>36493643</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZD2</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>YGJOZZH8</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 9: Desk chat, 2026-02-20, Settlements desk chat ===
[19:46] Ines Fakenham-Lowe: who owns BO30038221? came in on the overnight file
[19:48] Ines Fakenham-Lowe: isn't it 237,929 shares? that's what I have on my blotter
[19:49] Ines Fakenham-Lowe: checked the system, the instruction is right, ignore my blotter
[19:54] Arlo Templeby: custodian shows it matched, should go on ISD
[19:58] Xia Fixtureson: nothing to do until ISD
[20:07] Xia Fixtureson: understood, I'll let the client team know

=== Document 8 of 9: sese.024-style status advice, 24 Feb 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S6172733866</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-24T09:26:07Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO30038221</AcctOwnrTxId><AcctSvcrTxId>S6172733866</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>CLAC</Cd></Cd></Rsn><Rsn><Cd><Cd>BLOC</Cd></Cd></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZFA9GEFMNF9</ISIN></FinInstrmId>
   <SttlmQty><Unit>236329</Unit></SttlmQty>
   <SttlmDt>2026-02-24</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 9 of 9: sese.024-style status advice, 24 Feb 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S5651332779</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-24T13:24:15Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO30038221</AcctOwnrTxId><AcctSvcrTxId>S5651332779</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Sttld/></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZFA9GEFMNF9</ISIN></FinInstrmId>
   <SttlmQty><Unit>236329</Unit></SttlmQty>
   <SttlmDt>2026-02-24</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "BO30038221", "source_document": 3}, "safekeeping_account": {"value": "36493643", "source_document": 3}, "isin": {"value": "ZZFA9GEFMNF9", "source_document": 3}, "settlement_type": {"value": "RVP", "source_document": 3}, "quantity": {"value": "236329", "source_document": 3}, "settlement_amount": {"value": "84745216.11", "source_document": 3}, "currency": {"value": "EUR", "source_document": 3}, "trade_date": {"value": "2026-02-20", "source_document": 3}, "intended_settlement_date": {"value": "2026-02-24", "source_document": 3}, "counterparty_bic": {"value": "YGJOZZH8", "source_document": 3}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 3}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-02-20T13:56:29", "source_document": 4}, {"status": "unmatched", "reason_codes": ["DEPT"], "timestamp": "2026-02-20T16:57:21", "source_document": 5}, {"status": "matched", "reason_codes": [], "timestamp": "2026-02-20T19:38:25", "source_document": 6}, {"status": "pending", "reason_codes": ["CLAC", "BLOC"], "timestamp": "2026-02-24T09:26:07", "source_document": 8}, {"status": "settled", "reason_codes": [], "timestamp": "2026-02-24T13:24:15", "source_document": 9}], "latest_status": {"value": "settled", "source_document": 9}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "instruction_reference", "documents": [1, 2, 3], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "quantity", "documents": [3, 7], "authoritative_document": 3, "rule": "The instruction summary wins over desk chat."}, {"field": "place_of_settlement", "documents": [1, 3], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`

## a-extract-r3train-0541 (dispute, layout statement_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 5: Statement extract, 17/02/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Vik Exampleton
Card number: XXXX-XXXX-XXXX-3562
Closing date: 17/02/2026
Statement period: 19/01/2026 to 17/02/2026
All amounts in GBP.

Trans date | Post date  | Description                                  | Amount (GBP)
-----------+------------+----------------------------------------------+-------------
21/01/2026 | 21/01/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 106.43      
20/01/2026 | 22/01/2026 | CORNER BASKET GROCERY SAMPLEHAM GB           | 181.96      
21/01/2026 | 22/01/2026 | SALTGRASS KITCH SAMPLEHAM GB                 | 190.23      
21/01/2026 | 23/01/2026 | CORNER BASKET GROCERY SAMPLEHAM GB           | 78.03       
23/01/2026 | 23/01/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 14.19       
23/01/2026 | 25/01/2026 | CORNER BASKET GROCERY SAMPLEHAM GB           | 99.26       
25/01/2026 | 27/01/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 161.62      
25/01/2026 | 27/01/2026 | MOORSIDE FUEL SAMPLEHAM GB                   | 26.79       
28/01/2026 | 29/01/2026 | FIELDSTONE MARKET SAMPLEHAM GB               | 199.07      
29/01/2026 | 29/01/2026 | CEDARLINE STREA cedarline.example GB         | 15.49       
28/01/2026 | 30/01/2026 | QUILLMARK OFFICE SUPPLY SAMPLEHAM GB         | 445.97      
29/01/2026 | 30/01/2026 | FIELDSTONE MARKET SAMPLEHAM GB               | 152.73      
30/01/2026 | 30/01/2026 | MOORSIDE FUEL SAMPLEHAM GB                   | 87.39       
31/01/2026 | 01/02/2026 | SALTGRASS KITCH SAMPLEHAM GB                 | 85.74       
31/01/2026 | 01/02/2026 | SQ *FERNHILL GARDEN C SAMPLEHAM GB           | 35.44       
04/02/2026 | 04/02/2026 | FIBREWAVE BROADBAND fibrewave.example GB     | 24.99       
03/02/2026 | 05/02/2026 | CEDAR AND PINE OUTFITTERS cedar.example GB   | 76.24       
04/02/2026 | 06/02/2026 | TIDEWATER APPAREL SAMPLEHAM GB               | 293.63      
07/02/2026 | 07/02/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 66.43       
07/02/2026 | 09/02/2026 | KEYSTONE MOTOR INSURANCE keystone.example GB | 74.90       
08/02/2026 | 09/02/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 112.28      
08/02/2026 | 09/02/2026 | LANTERN STREET DINER #1204 GB                | 93.96       
11/02/2026 | 12/02/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 165.74      
11/02/2026 | 12/02/2026 | SQ *FERNHILL GARDEN C SAMPLEHAM GB           | 53.34       
12/02/2026 | 12/02/2026 | SQ *ORCHARD TABLE CAFE SAMPLEHAM GB          | 59.87       
13/02/2026 | 15/02/2026 | MOORSIDE FUEL SAMPLEHAM GB                   | 106.34      
14/02/2026 | 15/02/2026 | COPPERLEAF GRILL #1013 GB                    | 72.89       
15/02/2026 | 15/02/2026 | HEARTH AND HAR SAMPLEHAM GB                  | 154.40      
15/02/2026 | 15/02/2026 | ROADMARK FUEL SAMPLEHAM GB                   | 108.19

=== Document 2 of 5: Letter, 07/04/2026, Cardholder ===
Vik Exampleton
166 Trial Parkway
Sampleham  ZZ99 8HB

2026-04-07

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I was charged the wrong amount at Cedar & Pine Outfitters for 76.24 GBP. The bill I agreed was £63.74, and the posted amount is higher. I only noticed the difference when it posted. I can send the receipt, which shows the correct total. I already phoned you about this on 29/03/2026 but nothing has happened. This is on my debit card.

Please let me know what else you need from me. I keep my receipts, so I can send anything you need.

Yours faithfully,
Vik Exampleton

=== Document 3 of 5: Secure app message, 12/04/2026, Cardholder ===
Secure message from Vik Exampleton via mobile app, 12 Apr 2026
Topic: Dispute a transaction

I am chasing this up as I have had no update. I tried to sort this out myself first but I am getting nowhere.

=== Document 4 of 5: Merchant reply, 2026-04-19, Cedar & Pine Outfitters ===
From: care@cedar.example
To: vexampleton@example.com
Date: 2026-04-19
Subject: Your request

Dear Vik Exampleton,

Thank you for contacting Cedar & Pine Outfitters customer care about your payment of GBP 76.24 on 03/02/2026.
We have checked the bill against the till record and agree you were charged more than the agreed total.
We have agreed to refund GBP 12.50 to your card. Your card issuer may take a few days to post it.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-566127

Kind regards,
Cedar & Pine Outfitters Customer Care

=== Document 5 of 5: Order confirmation, 03/02/2026, Cardholder upload ===
Cedar & Pine Outfitters
Date: 03/02/2026
Total: 63.74 GBP
Entry mode: Online
Thank you for your purchase
```

Gold: `{"cardholder_name": {"value": "Vik Exampleton", "source_document": 1}, "card_last4": {"value": "3562", "source_document": 1}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-02-17", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-03-29", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-02-03", "source_document": 1}, "posting_date": {"value": "2026-02-05", "source_document": 1}, "amount": {"value": "76.24", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "merchant_as_on_statement": {"value": "CEDAR AND PINE OUTFITTERS cedar.example GB", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 5}, "claimed_issue": {"value": "wrong_amount", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "12.50", "source_document": 4}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 5], "authoritative_document": 1, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3val-0160 (descriptor, layout table, noise auth_ref, mixed_order, statement_rows)

```text
Date        | Description                                             | Amount  
------------+---------------------------------------------------------+---------
9 Sep 2026  | PREVIOUS BALANCE                                        | 2,671.73
26 Sep 2026 | PAYMENT - THANK YOU                                     | -330.71 
29 Sep 2026 | SAMPLEFIELD SKILLS TRAINING STUBBSVILLE GA REF 23419408 | 149.61  
1 Oct 2026  | INTEREST CHARGE PURCHASES                               | 11.61   
```

Gold: `{"merchant_name": "Samplefield Skills Training", "aggregator": "none", "city": "Stubbsville", "state": "GA", "country": "US", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "in_store", "descriptor_type": "direct"}`

## a-extract-r3train-0193 (settlement, layout table, noise duplicate_advice)

```text
=== Document 1 of 8: Settlement instruction summary, 2026-03-06, Settlement system export ===
Field                        | Value
-----------------------------+-----------------------------
Our reference                | SI42851712
Instruction status           | LIVE
Fund / client                | Mockford Pension Fund
Executing broker             | Sampleton Brokers
Settlement type              | Deliver vs payment (DVP)
ISIN                         | ZZV22Y1QSD44
Security                     | DEMOWORTH RETAIL 4.125% 2033
Quantity                     | 17642000 FAMT
Settlement amount            | 19,283,689.29
Currency                     | GBP
Trade date                   | 06/03/2026
Intended settlement date     | 10/03/2026
Counterparty receiving agent | CJZTZZM5
Place of settlement (PSET)   | ICSDZZB1XXX
Our custodian                | Custodian Bank Example
Front office trade ID        | FO-8175177
Book                         | FI-CREDIT-IG-02
Instruction entered by       | PL97
Matching                     | Required (CSD matching)

=== Document 2 of 8: MT548-style status advice, 2026-03-06, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-03-06 16:14:01 UTC
{1:F01XEASZZK1XXXX0000000000}{2:O548BVPAZZR1XXXXN}{4:
:16R:GENL
:20C::SEME//GC3400592550
:23G:INST
:98C::PREP//20260306161329
:16R:LINK
:20C::RELA//SI42851712
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZV22Y1QSD44
:36B::SETT//FAMT/17642000,
:98A::SETT//20260310
:16S:SETTRAN
-}

=== Document 3 of 8: MT548-style status advice, 2026-03-06, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-03-06 17:21:00 UTC
{1:F01XEASZZK1XXXX0000000000}{2:O548BVPAZZR1XXXXN}{4:
:16R:GENL
:20C::SEME//GC3274276046
:23G:INST
:16R:LINK
:20C::RELA//SI42851712
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DCUR
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZV22Y1QSD44
:36B::SETT//FAMT/17642000,
:98A::SETT//20260310
:16S:SETTRAN
-}

=== Document 4 of 8: sese.024-style status advice, 2026-03-06, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3041971493</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-06T21:43:12Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI42851712</AcctOwnrTxId><AcctSvcrTxId>GC3041971493</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZV22Y1QSD44</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>17642000</FaceAmt></SttlmQty>
   <SttlmDt>2026-03-10</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 8: Desk chat, 2026-03-06, Settlements desk chat ===
[22:30] Lena Mockridge: picking up SI42851712 (DEMOWORTH RETAIL 4.125% 2033), shout if someone already has it
[22:39] Otto Ashgrove-Test: custodian shows it matched, should go on ISD
[22:47] Lena Mockridge: nothing to do until ISD
[22:52] Otto Ashgrove-Test: understood, I'll let the client team know

=== Document 6 of 8: MT548-style status advice, 2026-03-10, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-03-10 05:44:06 UTC
{1:F01XEASZZK1XXXX0000000000}{2:O548BVPAZZR1XXXXN}{4:
:16R:GENL
:20C::SEME//GC4269380618
:23G:INST
:98C::PREP//20260310054223
:16R:LINK
:20C::RELA//SI42851712
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CMON
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZV22Y1QSD44
:36B::SETT//FAMT/17642000,
:98A::SETT//20260310
:16S:SETTRAN
-}

=== Document 7 of 8: sese.024-style status advice, 2026-03-10, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC4873516350</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-10T07:53:01Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI42851712</AcctOwnrTxId><AcctSvcrTxId>GC4873516350</AcctSvcrTxId></TxId>
  <SttlmSts><Sttld/></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>17642000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>0</FaceAmt></RmngQty>
   <SttldAmt Ccy="GBP">19283689.29</SttldAmt>
   <RmngAmt Ccy="GBP">0.00</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZV22Y1QSD44</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>17642000</FaceAmt></SttlmQty>
   <SttlmDt>2026-03-10</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 8 of 8: sese.024-style status advice, 2026-03-10, Custodian Bank Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-03-10 09:17:04 UTC
<AppHdr><BizMsgIdr>GC4873516350</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-10T07:53:01Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI42851712</AcctOwnrTxId><AcctSvcrTxId>GC4873516350</AcctSvcrTxId></TxId>
  <SttlmSts><Sttld/></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>17642000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>0</FaceAmt></RmngQty>
   <SttldAmt Ccy="GBP">19283689.29</SttldAmt>
   <RmngAmt Ccy="GBP">0.00</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZV22Y1QSD44</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>17642000</FaceAmt></SttlmQty>
   <SttlmDt>2026-03-10</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "SI42851712", "source_document": 1}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZV22Y1QSD44", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "17642000", "source_document": 1}, "settlement_amount": {"value": "19283689.29", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "2026-03-06", "source_document": 1}, "intended_settlement_date": {"value": "2026-03-10", "source_document": 1}, "counterparty_bic": {"value": "CJZTZZM5", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-03-06T16:14:01", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DCUR"], "timestamp": "2026-03-06T17:21:00", "source_document": 3}, {"status": "matched", "reason_codes": [], "timestamp": "2026-03-06T21:43:12", "source_document": 4}, {"status": "pending", "reason_codes": ["CMON"], "timestamp": "2026-03-10T05:44:06", "source_document": 6}, {"status": "settled", "reason_codes": [], "timestamp": "2026-03-10T07:53:01", "source_document": 7}], "latest_status": {"value": "settled", "source_document": 7}, "settled_quantity": {"value": "17642000", "source_document": 7}, "remaining_quantity": {"value": "0", "source_document": 7}, "settled_amount": {"value": "19283689.29", "source_document": 7}, "remaining_amount": {"value": "0.00", "source_document": 7}, "consistency": []}`
