# Review sample, round 3 (generator 1.7.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 8. Verdicts are in data/REVIEW.md.

## a-code-r3train-1814 (mcc, layout three_docs, noise ocr)

```text
=== Document 1 of 3: Merchant application summary, 04/02/2026, Underwriting queue ===
Legal name: Sandboxer Holdings LLC
Doing business as (DBA): Sampleton Airfield
Business address: 1888 Test Court, 5ampleton, OH
Ownership type: LLC
Years i.n business: 31
Principal: Dee Sandboxer
Phone: (216) 555-0127
Email: info@sampletonairfield.example
Description of business: Aircraft parking and handling.
Average ticket: $33.67
Projected annual card volume: $571,000
Sales channe1s: c.ard present 95%, card not present 5%

=== Document 2 of 3: Website excerpt, 03/28/2026, www.sampletonairfield.example ===
Sampleton Airfield opened in 1995. We focus on aircraft parking and handling and keep our prices clear.

What we offer:
- Airport fees and services (from $9)
- Aircraft parking and handling. Ask us for a quote.

Terms:
We keep card details on file only with written consent.
Quotes are valid for 30 days.
Cancellations: tell us at least 48 hours before the booked date for a full refund.
Sales tax is added at checkout where it applies.

Follow us for seasonal offers.
Gift cards available in store and online.

=== Document 3 of 3: Sample transaction descriptors, 04/02/2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                      | Amount | Entry
-----------+---------------------------------+--------+------
2026-02-27 | SAMPLETON AIRFIELD SAMPLETON OH | 30.19  | CTLS 
2026-02-27 | SAMPLETON AIRFIELD SAMPLETON OH | 31.51  | CTLS 
2026-03-05 | SAMPLETON AIRFIELD SAMPLETON OH | 25.23  | CTLS 
2026-03-08 | SAMPLETON AIRFIELD SAMPLETON OH | 24.86  | CHIP 
2026-03-20 | SAMPLETON AIRFIELD SAMPLETON OH | 35.45  | CHIP
```

Gold: `{"code": ["4582"]}`

## a-code-r3train-0636 (dispute, layout contacts_first/trans_post, noise duplicate_attachment, mixed_date_formats)

```text
=== Document 1 of 4: Call note, 2026-03-25, Contact centre ===
CALL NOTE | agent: Dana R. | caller: Rhea Samplefield | 2026-03-25
- Caller verified via security questions as Rhea Samplefield.
- Caller states: I was charged twice by Northfield Electronics for £751.17 on 22 Jan 2026. I only made one purchase, so the second charge is the wrong one.
- Both charges are for exactly the same amount.
- I think the payment went through twice.
- This is on my credit card.
- Case reference CS-2026064-590 given to the customer.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 17 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 4: Statement extract, 13/02/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Rhea Samplefield
Card number: XXXX-XXXX-XXXX-1591
Statement date: 13/02/2026
Statement period: 14/01/2026 to 13/02/2026
All amounts in GBP.

Trans date | Post date  | Description                                       | Amount (GBP)
-----------+------------+---------------------------------------------------+-------------
15/01/2026 | 17/01/2026 | CEDAR AND PINE OU EXAMPLEFORD GB                  | 209.71      
16/01/2026 | 17/01/2026 | HEARTH AND HARVEST FOODS EXAMPLEFORD GB           | 213.82      
17/01/2026 | 18/01/2026 | ORCHARD TABLE CAFE #4328 GB                       | 123.95      
18/01/2026 | 19/01/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 215.89      
19/01/2026 | 19/01/2026 | MOORSIDE FUEL EXAMPLEFORD GB                      | 88.84       
19/01/2026 | 20/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 67.39       
19/01/2026 | 20/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 150.10      
19/01/2026 | 21/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 125.55      
20/01/2026 | 21/01/2026 | SQ *TIDEWATER APPAREL #3310 GB                    | 274.05      
21/01/2026 | 22/01/2026 | HARBORVIEW BISTRO #9296 GB                        | 52.08       
22/01/2026 | 22/01/2026 | NORTHFIELD ELECTRONICS 555-0184 GB                | 751.17      
22/01/2026 | 23/01/2026 | SQ *TIDEWATER APPAREL #3310 GB                    | 82.02       
22/01/2026 | 23/01/2026 | NORTHFIELD ELECTRONICS 555-0184 GB                | 751.17      
22/01/2026 | 24/01/2026 | SQ *FERNHILL GARDEN CENTRE EXAMPLEFORD GB         | 106.99      
23/01/2026 | 24/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 109.60      
23/01/2026 | 24/01/2026 | PAYPAL *KETTLEBELL ONLINE kettlebell.example GB   | 39.00       
25/01/2026 | 25/01/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 51.30       
25/01/2026 | 26/01/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 46.16       
25/01/2026 | 26/01/2026 | SQ *TIDEWATER APPAREL #3310 GB                    | 443.43      
26/01/2026 | 27/01/2026 | MARLOW SHOE CO #8021 GB                           | 138.86      
26/01/2026 | 27/01/2026 | ORCHARD TABLE CAFE #4328 GB                       | 91.11       
27/01/2026 | 27/01/2026 | COPPERLEAF GRILL EXAMPLEFORD GB                   | 128.16      
27/01/2026 | 27/01/2026 | JUNIPER NOODLE BAR EXAMPLEFORD GB                 | 188.02      
27/01/2026 | 27/01/2026 | PAYMENT - THANK YOU                               | 562.31 CR   
27/01/2026 | 29/01/2026 | JUNIPER NOODLE BAR EXAMPLEFORD GB                 | 31.80       
29/01/2026 | 30/01/2026 | MOORSIDE FUEL EXAMPLEFORD GB                      | 91.88       
29/01/2026 | 31/01/2026 | ROADMARK FUEL EXAMPLEFORD GB                      | 23.01       
30/01/2026 | 31/01/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 48.22       
31/01/2026 | 01/02/2026 | READWISE DIGITAL MAGAZINES readwise.example GB    | 15.49       
31/01/2026 | 02/02/2026 | HARBOURSIDE HOME INSURANCE harbourside.example GB | 19.80       
01/02/2026 | 03/02/2026 | MOORSIDE FUEL EXAMPLEFORD GB                      | 46.44       
03/02/2026 | 05/02/2026 | SQ *BRIGHTLOOM HOME GOODS #4879 GB                | 331.66      
06/02/2026 | 06/02/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 135.63      
06/02/2026 | 06/02/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 50.78       
05/02/2026 | 07/02/2026 | LANTERN STREET DINER EXAMPLEFORD GB               | 22.18       
06/02/2026 | 07/02/2026 | FIELDSTONE MARKET EXAMPLEFORD GB                  | 122.58      
08/02/2026 | 09/02/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 35.56       
09/02/2026 | 09/02/2026 | MOORSIDE FUEL EXAMPLEFORD GB                      | 106.31      
09/02/2026 | 10/02/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 155.44      
10/02/2026 | 12/02/2026 | CORNER BASKET GROCERY EXAMPLEFORD GB              | 212.90

=== Document 3 of 4: Order confirmation, 2026-01-22, Cardholder upload ===
Northfield Electronics
Date: 2026-01-22
Total: £751.17
Thank you for your purchase

=== Document 4 of 4: Order confirmation (second copy), 2026-01-22, Attachment ===
Northfield Electronics
Date: 2026-01-22
Total: £751.17
Thank you for your purchase
```

Gold: `{"code": ["DSP-AP-01"], "transaction_codes": ["DSP-AP-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1478 (settlement_break, layout screen, noise duplicate_advice, mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-10-13, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  DRAFTWELL CAPITAL PARTNERS
============================================================
OUR REFERENCE.................. SI23337779
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Sampleton Brokers
SETTLEMENT TYPE................ DELIVER AGAINST PAYMENT - DVP
ISIN........................... ZZTVNXQVDUA8
SECURITY....................... EXAMPLETON HOLDINGS 3.5% 2039
QUANTITY....................... 19,591,000 FAMT
SETTLEMENT AMOUNT.............. 20,412,306.03
CURRENCY....................... GBP
TRADE DATE..................... 13/10/2026
INTENDED SETTLEMENT DATE....... 15/10/2026
SAFEKEEPING ACCOUNT............ 13762477
COUNTERPARTY RECEIVING AGENT... DATEZZV2
PLACE OF SETTLEMENT (PSET)..... ICSDZZB1XXX
FRONT OFFICE TRADE ID.......... TRD-6209978
BOOK........................... FI-CREDIT-01
INSTRUCTION ENTERED BY......... AB52
MATCHING....................... Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 13 Oct 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-10-13 17:38:28 UTC
{1:F01EBYCZZF7XXXX0000000000}{2:O548QMOIZZF9XXXXN}{4:
:16R:GENL
:20C::SEME//GC7537420706
:23G:INST
:16R:LINK
:20C::RELA//SI23337779
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTVNXQVDUA8
EXAMPLETON HOLDINGS 3.5% 2039
:36B::SETT//FAMT/19591000,
:19A::SETT//GBP20412306,03
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20261015
:98A::TRAD//20261013
:16R:SETPRTY
:95P::REAG//DATEZZV2
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//13762477
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 2026-10-13, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3339724611</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-13T21:40:30Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI23337779</AcctOwnrTxId><AcctSvcrTxId>GC3339724611</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DQUA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZTVNXQVDUA8</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>19591000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-15</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: sese.024-style status advice, 2026-10-13, Custodian Bank Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-10-13 22:33:34 UTC
<AppHdr><BizMsgIdr>GC3339724611</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-13T21:40:30Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI23337779</AcctOwnrTxId><AcctSvcrTxId>GC3339724611</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DQUA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZTVNXQVDUA8</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>19591000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-15</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: MT548-style status advice, 14 Oct 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-10-14 01:15:03 UTC
{1:F01EBYCZZF7XXXX0000000000}{2:O548QMOIZZF9XXXXN}{4:
:16R:GENL
:20C::SEME//GC9052169078
:23G:INST
:16R:LINK
:20C::RELA//SI23337779
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZTVNXQVDUA8
EXAMPLETON HOLDINGS 3.5% 2039
:36B::SETT//FAMT/19591000,
:19A::SETT//GBP20412306,03
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20261015
:98A::TRAD//20261013
:16R:SETPRTY
:95P::REAG//DATEZZV2
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//13762477
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-TDM-01"]}`

## a-code-r3train-0591 (dispute, layout contacts_first/trans_post, noise forwarded, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Branch visit note, 12/08/2026, Branch ===
BRANCH VISIT NOTE, December 8, 2026, banker Elena V.
Customer Dee Placeholt attended the branch to raise a card dispute.
Customer says: There are charges from Bayside Suites Hotel and Quillmark Office Supply for $147.74 that I did not make.
Customer says: Nobody else has the card, so these must be online orders. I can only think the number was taken in a data breach.
Customer says: This is on my credit card.
Case reference CS-2026963-284 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 4: Statement extract, 2026-09-23, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Dee Placeholt
Card number: XXXX-XXXX-XXXX-8770
Statement date: 2026-09-23
Statement period: 2026-08-24 to 2026-09-23
All amounts in USD.

Trans date | Post date  | Description                 | Amount (USD)
-----------+------------+-----------------------------+-------------
2026-08-26 | 2026-08-26 | JUNIPER NOODLE BAR          | 143.01      
           |            | PLACEHOLDER CO              |             
2026-08-26 | 2026-08-26 | SQ *ORCHARD TABLE CAFE      | 220.00      
           |            | #3029 CO                    |             
2026-08-25 | 2026-08-27 | HEARTH AND HARVEST FOODS    | 185.72      
           |            | PLACEHOLDER SPRINGS CO      |             
2026-08-28 | 2026-08-28 | SQ *LANTERN STREET DINER    | 90.50       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-08-27 | 2026-08-29 | FIELDSTONE MARKE            | 97.62       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-08-27 | 2026-08-29 | MARLOW SHOE CO PLACEHOLDER  | 322.80      
           |            | SPRINGS CO                  |             
2026-08-30 | 2026-08-31 | JUNIPER NOODLE BAR          | 41.40       
           |            | PLACEHOLDER CO              |             
2026-08-30 | 2026-08-31 | BAYSIDE SUITES HOTEL        | 332.20      
           |            | WWW.BAYSIDE.EXAMPLE         |             
2026-08-31 | 2026-08-31 | HEARTH AND HARVEST FOODS    | 20.44       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-01 | 2026-09-03 | HEARTH AND HARVEST FOODS    | 38.74       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-02 | 2026-09-03 | COPPERLEAF GRILL            | 78.51       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-02 | 2026-09-03 | CORNER BASKET GROCERY       | 112.63      
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-02 | 2026-09-03 | SQ *SALTGRASS KITCHEN #732  | 226.09      
           |            | CO                          |             
2026-09-04 | 2026-09-05 | PAYPAL *CEDARLINE STREAMING | 22.99       
           |            | WWW.CEDARLINE.EXAMPLE       |             
2026-09-05 | 2026-09-05 | CORNER BASKET GROCERY       | 120.20      
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-05 | 2026-09-06 | CEDAR AND PINE OUTFITTERS   | 407.98      
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-06 | 2026-09-07 | NORTHWAVE WIRELESS          | 40.00       
           |            | WWW.NORTHWAVE.EXAMPLE       |             
2026-09-07 | 2026-09-07 | PAYMENT - THANK YOU         | 241.08 CR   
2026-09-08 | 2026-09-09 | SQ *SALTGRASS KITCHEN #732  | 178.69      
           |            | CO                          |             
2026-09-10 | 2026-09-11 | FIELDSTONE MARKE            | 24.81       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-11 | 2026-09-12 | MARLOW SHOE CO PLACEHOLDER  | 206.17      
           |            | SPRINGS CO                  |             
2026-09-11 | 2026-09-13 | HEARTH AND HARVEST FOODS    | 100.73      
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-11 | 2026-09-13 | HEARTH AND HARVEST FOODS    | 219.50      
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-13 | 2026-09-15 | PRAIRIE GAS AND GO          | 61.59       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-14 | 2026-09-16 | FIELDSTONE MARKE            | 29.23       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-16 | 2026-09-17 | FIELDSTONE MARKE            | 75.05       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-16 | 2026-09-18 | MARLOW SHOE CO PLACEHOLDER  | 361.22      
           |            | SPRINGS CO                  |             
2026-09-17 | 2026-09-19 | MARLOW SHOE CO PLACEHOLDER  | 72.13       
           |            | SPRINGS CO                  |             
2026-09-19 | 2026-09-19 | HEARTH AND HARVEST FOODS    | 35.01       
           |            | PLACEHOLDER SPRINGS CO      |             
2026-09-18 | 2026-09-20 | FIBERWAVE BROADBA           | 54.99       
           |            | WWW.FIBERWAVE.EXAMPLE       |             
2026-09-16 | 2026-09-21 | SP QUILLMARK OFFICE SUPPLY  | 147.74      
           |            | 555-0125 CO                 |             
2026-09-20 | 2026-09-21 | TIDEWATER APPA PLACEHOLDER  | 297.01      
           |            | CO                          |             
2026-09-20 | 2026-09-22 | SQ *ORCHARD TABLE CAFE      | 162.76      
           |            | #3029 CO                    |             
2026-09-23 | 2026-09-23 | PURCHASE INTEREST CHARGE    | 30.44

=== Document 3 of 4: Bank letter, Dec 13, 2026, Cardholder email ===
From: Dee Placeholt <dee87@example.com>
To: disputes@bank.example
Date: Dec 13, 2026
Subject: Re: your dispute

Got this, thank you. Copy below for reference.

---------- Original message ----------
> Dear Dee Placeholt,
>
> We have received your dispute and are investigating it.
> Your case reference is CS-2026963-284.
> Please quote it whenever you contact us.
> We may ask you to confirm details of the transactions in writing.
>
> Card Disputes Team, First Example Bank

=== Document 4 of 4: Pending transactions screen, 09/16/2026, Mobile app ===
Pending transactions (screenshot)
2026-09-16  SP QUILLMARK OFFICE SUPPLY 555-0125 CO  147.74  PENDING
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01", "DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-11-22", "notice_timely": "no", "acknowledge_by": "2027-01-07", "resolve_by": "2027-03-08"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-11-22", "notice_timely": "no", "acknowledge_by": "2027-01-07", "resolve_by": "2027-03-08"}]}`

## a-code-r3train-1156 (dispute, layout contacts_first/trans_post, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 4: Branch visit note, 2026-03-28, Branch ===
BRANCH VISIT NOTE, 2026-03-28, banker Grace L.
Walk-in: Wren Dummer wants to dispute charges on their card.
Customer says: I paid Pixelgrove Store for $330.40 on 02/03/2026 for a games console that never arrived.
Customer says: The same happened with Pixelgrove Store: the games console never came.
Customer says: The tracking page still says label created.
Customer says: I emailed Pixelgrove Store first, but they never replied.
Customer says: This is on my debit card.
Case reference CS-2026268-122 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 4: Statement extract, 02/25/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Wren Dummer
Card number: XXXX-XXXX-XXXX-1761
Statement date: 02/25/2026
Statement period: 01/26/2026 to 02/25/2026
All amounts in USD.

Trans date | Post date  | Description                              | Amount (USD)
-----------+------------+------------------------------------------+-------------
01/27/2026 | 01/29/2026 | FIELDSTONE MARKET STUBBSVILLE GA         | 22.71       
01/28/2026 | 01/30/2026 | BRIGHTLOOM HOME #9439 GA                 | 427.20      
01/28/2026 | 01/30/2026 | TST* ORCHARD TABLE CAFE STUBBSVILLE GA   | 231.62      
01/28/2026 | 01/30/2026 | TST* SALTGRASS KITCHEN STUBBSVILLE GA    | 71.36       
01/29/2026 | 01/30/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 102.22      
01/30/2026 | 01/30/2026 | LANTERN STREET STUBBSVILLE GA            | 222.83      
01/30/2026 | 01/30/2026 | PRAIRIE GAS AND G #9866 GA               | 33.78       
01/29/2026 | 01/31/2026 | BRIGHTCELL MOBILE WWW.BRIGHTCELL.EXAMPLE | 45.00       
01/31/2026 | 01/31/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 210.44      
01/31/2026 | 01/31/2026 | QUILLMARK OFFICE STUBBSVILLE GA          | 256.57      
02/02/2026 | 02/02/2026 | ROADMARK FUEL STUBBSVILLE GA             | 110.00      
02/03/2026 | 02/04/2026 | PAYPAL *PIXELGROVE STORE 555-0170 GA     | 330.40      
02/04/2026 | 02/05/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 12.13       
02/05/2026 | 02/05/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 50.01       
02/05/2026 | 02/05/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 83.11       
02/04/2026 | 02/06/2026 | SQ *JUNIPER NOODLE BAR STUBBSVILLE GA    | 34.31       
02/05/2026 | 02/07/2026 | PRAIRIE GAS AND G #9866 GA               | 96.98       
02/05/2026 | 02/07/2026 | TST* SALTGRASS KITCHEN STUBBSVILLE GA    | 182.82      
02/06/2026 | 02/08/2026 | ROADMARK FUEL STUBBSVILLE GA             | 96.64       
02/08/2026 | 02/10/2026 | SQ *HARBORVIEW BIS STUBBSVILLE GA        | 231.53      
02/10/2026 | 02/10/2026 | BRIGHTLOOM HOME #9439 GA                 | 434.44      
02/10/2026 | 02/10/2026 | ROADMARK FUEL STUBBSVILLE GA             | 21.33       
02/09/2026 | 02/11/2026 | FIELDSTONE MARKET STUBBSVILLE GA         | 196.30      
02/10/2026 | 02/11/2026 | HARBORSIDE HOME WWW.HARBORSIDE.EXAMPLE   | 61.80       
02/11/2026 | 02/12/2026 | COPPERLEAF GRILL #1038 GA                | 101.77      
02/11/2026 | 02/12/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 190.85      
02/11/2026 | 02/12/2026 | ROADMARK FUEL STUBBSVILLE GA             | 30.00       
02/12/2026 | 02/13/2026 | FERNHILL GARDEN CENTER STUBBSVILLE GA    | 405.19      
02/12/2026 | 02/13/2026 | PRAIRIE GAS AND G #9866 GA               | 65.63       
02/14/2026 | 02/14/2026 | FIELDSTONE MARKET STUBBSVILLE GA         | 181.04      
02/13/2026 | 02/15/2026 | NORTHWAVE WIRELESS 555-0166 GA           | 72.50       
02/13/2026 | 02/15/2026 | TST* SALTGRASS KITCHEN STUBBSVILLE GA    | 153.82      
02/14/2026 | 02/15/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 156.66      
02/15/2026 | 02/15/2026 | CEDAR AND PINE STUBBSVILLE GA            | 331.96      
02/15/2026 | 02/15/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 85.41       
02/15/2026 | 02/16/2026 | FIELDSTONE MARKET STUBBSVILLE GA         | 211.39      
02/16/2026 | 02/16/2026 | FIELDSTONE MARKET STUBBSVILLE GA         | 174.40      
02/13/2026 | 02/17/2026 | PAYPAL *PIXELGROVE STORE 555-0170 GA     | 305.10      
02/16/2026 | 02/17/2026 | ROADMARK FUEL STUBBSVILLE GA             | 44.01       
02/16/2026 | 02/18/2026 | CEDAR AND PINE STUBBSVILLE GA            | 446.64      
02/19/2026 | 02/19/2026 | LANTERN STREET STUBBSVILLE GA            | 180.06      
02/19/2026 | 02/19/2026 | SQ *MARLOW SHOE CO STUBBSVILLE GA        | 422.74      
02/19/2026 | 02/20/2026 | PINECREST FITNESS CLUB 555-0155 GA       | 7.99        
02/19/2026 | 02/20/2026 | PRAIRIE GAS AND G #9866 GA               | 92.96       
02/20/2026 | 02/20/2026 | LANTERN STREET STUBBSVILLE GA            | 179.65      
02/22/2026 | 02/22/2026 | HEARTH AND HARVEST FOODS STUBBSVILLE GA  | 39.01

=== Document 3 of 4: Merchant reply, 04/07/2026, Cardholder email (forwarding Pixelgrove Store) ===
From: Wren Dummer <wren.dummer@example.com>
To: disputes@bank.example
Date: 04/07/2026
Subject: Fwd: dispute

This is what they sent me, see below.

---------- Forwarded message ----------
> From: care@pixelgrove.example
> To: wren.dummer@example.com
> Date: 04/06/2026
> Subject: Your request
>
> Dear Wren Dummer,
>
> Thank you for contacting Pixelgrove Store customer care about your payment of 330.40 USD on 02/03/2026.
> Our courier shows part of the order as delivered, so we can refund the items that did not arrive.
> We have agreed to refund USD 183.00 to your card. You should see it on your account within about a week.
> If you have any further questions, reply to this email and keep the order reference in the subject line.
>
> Order reference: ORD-661069
>
> Kind regards,
> Pixelgrove Store Customer Care

=== Document 4 of 4: Bank acknowledgement letter, Apr 1, 2026, First Example Bank ===
Dear Wren Dummer,

We have received your dispute and are looking into it.
Your case reference is CS-2026268-122.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-GS-01"], "transaction_codes": ["DSP-GS-01", "DSP-GS-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-0367 (dispute, layout statement_first/post_trans_ref, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Statement extract, 08/13/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Ivo Trialby
Card number: XXXX-XXXX-XXXX-3113
Statement date: 08/13/2026
Statement period: 07/14/2026 to 08/13/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                  | Amount (USD)
-----------+------------+------------+------------------------------+-------------
07/16/2026 | 07/16/2026 | 3889893400 | HEARTH AND HARVEST FOODS     | 171.25      
           |            |            | #6502 GA                     |             
07/18/2026 | 07/16/2026 | 5917318657 | HEARTH AND HARVEST FOODS     | 136.25      
           |            |            | #6502 GA                     |             
07/18/2026 | 07/17/2026 | 6705526315 | CEDAR AND PINE OUTFITTERS    | 264.13      
           |            |            | STUBBSVILLE GA               |             
07/18/2026 | 07/17/2026 | 3481437519 | PRAIRIE GAS AND GO #3750 GA  | 34.87       
07/19/2026 | 07/18/2026 | 4967505183 | HEARTH AND HARVEST FOODS     | 109.99      
           |            |            | #6502 GA                     |             
07/19/2026 | 07/19/2026 | 9595331701 | CORNER BASKET GROCERY        | 22.23       
           |            |            | STUBBSVILLE GA               |             
07/20/2026 | 07/20/2026 | 9617995368 | CEDAR AND PINE OUTFITTERS    | 339.06      
           |            |            | STUBBSVILLE GA               |             
07/21/2026 | 07/19/2026 | 1367719653 | FIELDSTONE MARKET            | 39.87       
           |            |            | STUBBSVILLE GA               |             
07/21/2026 | 07/21/2026 | 2038208105 | CEDAR AND PINE OUTFITTERS    | 427.43      
           |            |            | STUBBSVILLE GA               |             
07/21/2026 | 07/21/2026 | 9586340185 | ROADMARK FUEL STUBBSVILLE GA | 101.71      
07/22/2026 | 07/20/2026 | 9115013515 | JUNIPER NOODLE BAR           | 92.02       
           |            |            | STUBBSVILLE GA               |             
07/22/2026 | 07/20/2026 | 7020391265 | ROADMARK FUEL STUBBSVILLE GA | 69.05       
07/23/2026 | 07/21/2026 | 7853841803 | PRAIRIE GAS AND GO #3750 GA  | 66.25       
07/23/2026 | 07/22/2026 | 2869462698 | JUNIPER NOODLE BAR           | 210.25      
           |            |            | STUBBSVILLE GA               |             
07/23/2026 | 07/23/2026 | 1713440452 | MARLOW SHOE CO STUBBSVILLE   | 177.34      
           |            |            | GA                           |             
07/23/2026 | 07/23/2026 | 9717457288 | PRAIRIE GAS AND GO #3750 GA  | 87.46       
07/24/2026 | 07/23/2026 | 9900468183 | QUILLMARK OFFICE SUPPLY      | 183.77      
           |            |            | STUBBSVILLE GA               |             
07/25/2026 | 07/23/2026 | 3595596817 | ROADMARK FUEL STUBBSVILLE GA | 96.65       
07/25/2026 | 07/24/2026 | 4352668706 | FIBERWAVE BROADBAND          | 39.99       
           |            |            | WWW.FIBERWAVE.EXAMPLE        |             
07/26/2026 | 07/24/2026 | 9752694199 | ORCHARD TABLE CAFE #9366 GA  | 59.81       
07/27/2026 | 07/23/2026 | 8627849298 | PAYPAL *TIDEWATER APPAREL    | 57.65       
           |            |            | tidewater.example GA         |             
07/28/2026 | 07/26/2026 | 9199452847 | CORNER BASKET GROCERY        | 40.57       
           |            |            | STUBBSVILLE GA               |             
07/28/2026 | 07/26/2026 | 1565829004 | PRAIRIE GAS AND GO #3750 GA  | 100.80      
07/28/2026 | 07/28/2026 | 7405967876 | CEDAR AND PINE OUTFITTERS    | 76.61       
           |            |            | STUBBSVILLE GA               |             
07/29/2026 | 07/29/2026 | 9986539567 | SP VOLTMERE TECH             | 311.70      
           |            |            | voltmere.example GA          |             
07/31/2026 | 07/29/2026 | 6957083492 | HEARTH AND HARVEST FOODS     | 57.02       
           |            |            | #6502 GA                     |             
08/01/2026 | 07/30/2026 | 6313872204 | ROADMARK FUEL STUBBSVILLE GA | 105.62      
08/01/2026 | 08/01/2026 | 8211813069 | SQ *LANTERN STREET DINER     | 202.19      
           |            |            | STUBBSVILLE GA               |             
08/02/2026 | 07/31/2026 | 6500797814 | HARBORSIDE HOME INSURANCE    | 38.25       
           |            |            | 555-0151 GA                  |             
08/02/2026 | 07/31/2026 | 5199094082 | SQ *LANTERN STREET DINER     | 127.89      
           |            |            | STUBBSVILLE GA               |             
08/03/2026 | 08/02/2026 | 3401375446 | SALTGRASS KITCHEN            | 104.22      
           |            |            | STUBBSVILLE GA               |             
08/06/2026 | 08/05/2026 | 9396039067 | PRAIRIE GAS AND GO #3750 GA  | 26.06       
08/06/2026 | 08/06/2026 | 5783908958 | JUNIPER NOODLE BAR           | 196.71      
           |            |            | STUBBSVILLE GA               |             
08/07/2026 | 08/05/2026 | 2352132938 | CORNER BASKET GROCERY        | 117.74      
           |            |            | STUBBSVILLE GA               |             
08/07/2026 | 08/05/2026 | 5227305748 | JUNIPER NOODLE BAR           | 83.65       
           |            |            | STUBBSVILLE GA               |             
08/07/2026 | 08/06/2026 | 2785833293 | ROADMARK FUEL STUBBSVILLE GA | 44.20       
08/07/2026 | 08/07/2026 | 2707767191 | SQ *FERNHILL GARDEN C #8014  | 316.12      
           |            |            | GA                           |             
08/12/2026 | 08/10/2026 | 4707143021 | CEDAR AND PINE OUTFITTERS    | 442.15      
           |            |            | STUBBSVILLE GA               |

=== Document 2 of 3: Branch visit note, Sep 14, 2026, Branch ===
BRANCH VISIT NOTE, 2026-09-14, banker Grace L.
Customer Ivo Trialby visited the branch and asked to dispute card transactions.
Customer says: The pair of jeans from Tidewater Apparel for $57.65 on 07/23/2026 is not what the listing described: it is a different size and color from the listing.
Customer says: I have a similar problem with the smart speaker from Voltmere Tech for $311.70: it is an older model than the one listed.
Customer says: I offered to send it back at my own cost.
Customer says: I have photos of what arrived next to the listing.
Customer says: I asked Tidewater Apparel for my money back and they refused.
ID checked. Customer given dispute leaflet.

=== Document 3 of 3: Email, Sep 26, 2026, Cardholder ===
From: Ivo Trialby <itrialby@example.com>
To: disputes@bank.example
Date: Sep 26, 2026
Subject: Card charge problem

Hello,

I am following up because the charge is still on my account.

Please let me know what else you need from me. I am traveling for work next week but can be reached by email. I just want this put right as soon as possible.

Thanks,
Ivo Trialby
```

Gold: `{"code": ["DSP-GS-03"], "transaction_codes": ["DSP-GS-03", "DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1222 (dispute, layout contacts_first/trans_post, noise correction, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Call note, September 17, 2026, Contact center ===
CALL NOTE | agent: Elena V. | caller: Xia Samplefield | Sep 17, 2026
- Caller verified via security questions as Xia Samplefield.
- Caller states: I do not recognize the charges from Cedar & Pine Outfitters for 137.75 USD on July 22, 2026, Tidewater Apparel for 127.68 USD and Fernhill Garden Center.
- I've still got the card, so it must have been used over the internet or by phone.
- Can you stop the card and issue a new number?
- This is on my debit card.
- Case reference CS-2026408-887 given to the customer.
- Explained provisional credit process. Caller understood.
- Call duration 6 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 4: Branch visit note, 09/24/2026, Branch ===
BRANCH VISIT NOTE, 09/24/2026, banker Grace L.
Xia Samplefield came into the branch to dispute card transactions.
Customer says: I am following up because the charge is still on my account.
Customer says: Correction to my earlier message: the Tidewater Apparel charge is $128.68, not $127.68.
ID checked. Customer given dispute leaflet.

=== Document 3 of 4: Statement extract, 08/19/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Xia Samplefield
Account reference: 86903199
Closing date: 08/19/2026
Statement period: 07/21/2026 to 08/19/2026
All amounts in USD.

Trans date | Post date  | Description                 | Amount (USD)
-----------+------------+-----------------------------+-------------
07/22/2026 | 07/23/2026 | PAYPAL *TIDEWATER APPAREL   | 128.68      
           |            | tidewater.example OH        |             
07/22/2026 | 07/23/2026 | SP CEDAR AND PINE           | 137.75      
           |            | cedar.example OH            |             
07/23/2026 | 07/23/2026 | COPPERLEAF GRILL SAMPLETON  | 118.42      
           |            | OH                          |             
07/24/2026 | 07/25/2026 | ROADMARK FUEL SAMPLETON OH  | 91.51       
07/25/2026 | 07/25/2026 | FIELDSTONE MARKET SAMPLETON | 69.37       
           |            | OH                          |             
07/25/2026 | 07/25/2026 | SQ *BRIGHTLOOM HOME GOODS   | 98.56       
           |            | SAMPLETON OH                |             
07/24/2026 | 07/26/2026 | CORNER BASKET GROCERY       | 153.94      
           |            | SAMPLETON OH                |             
07/27/2026 | 07/27/2026 | COPPERLEAF GRILL SAMPLETON  | 203.22      
           |            | OH                          |             
07/27/2026 | 07/29/2026 | HEARTH AND HARVEST FOODS    | 172.01      
           |            | #7177 OH                    |             
07/31/2026 | 07/31/2026 | COPPERLEAF GRILL SAMPLETON  | 164.57      
           |            | OH                          |             
07/30/2026 | 08/01/2026 | ROADMARK FUEL SAMPLETON OH  | 97.55       
08/03/2026 | 08/04/2026 | HEARTH AND HARVEST FOODS    | 142.76      
           |            | #7177 OH                    |             
08/04/2026 | 08/04/2026 | PRAIRIE GAS AN #222 OH      | 84.21       
08/04/2026 | 08/06/2026 | HEARTH AND HARVEST FOODS    | 130.63      
           |            | #7177 OH                    |             
08/05/2026 | 08/07/2026 | JUNIPER NOODLE BAR          | 88.19       
           |            | SAMPLETON OH                |             
08/06/2026 | 08/07/2026 | FIELDSTONE MARKET SAMPLETON | 29.08       
           |            | OH                          |             
08/07/2026 | 08/07/2026 | SQ *QUILLMARK OFFICE SUPPLY | 24.30       
           |            | SAMPLETON OH                |             
08/08/2026 | 08/09/2026 | HARBORVIEW BISTRO SAMPLETON | 93.43       
           |            | OH                          |             
08/09/2026 | 08/10/2026 | COPPERLEAF GRILL SAMPLETON  | 128.73      
           |            | OH                          |             
08/09/2026 | 08/10/2026 | CORNER BASKET GROCERY       | 187.86      
           |            | SAMPLETON OH                |             
08/09/2026 | 08/10/2026 | FIELDSTONE MARKET SAMPLETON | 212.76      
           |            | OH                          |             
08/09/2026 | 08/10/2026 | READWISE DIGITAL MAGAZINES  | 49.00       
           |            | readwise.example OH         |             
08/10/2026 | 08/11/2026 | SP FERNHILL GARDEN 555-0142 | 215.33      
           |            | OH                          |             
08/11/2026 | 08/11/2026 | SQ *ORCHARD TABLE CAFE      | 224.75      
           |            | SAMPLETON OH                |             
08/11/2026 | 08/13/2026 | PRAIRIE GAS AN #222 OH      | 40.25       
08/12/2026 | 08/14/2026 | SQ *QUILLMARK OFFICE SUPPLY | 83.28       
           |            | SAMPLETON OH                |             
08/13/2026 | 08/14/2026 | FIBERWAVE BROADB            | 54.99       
           |            | fiberwave.example OH        |             
08/14/2026 | 08/16/2026 | FIELDSTONE MARKET SAMPLETON | 40.91       
           |            | OH                          |             
08/16/2026 | 08/16/2026 | PRAIRIE GAS AN #222 OH      | 50.22       
08/17/2026 | 08/18/2026 | CORNER BASKET GROCERY       | 212.19      
           |            | SAMPLETON OH                |

=== Document 4 of 4: Card status screen, 09/17/2026, Attachment ===
Card XXXX-XXXX-XXXX-4054 status: BLOCKED
Block reason: suspected fraud
Blocked on: September 17, 2026
Replacement card ordered.
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01", "DSP-FR-01", "DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-18", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-10-01", "resolve_by": "2026-11-01"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-18", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-10-01", "resolve_by": "2026-11-01"}, {"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-18", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-10-01", "resolve_by": "2026-11-01"}]}`

## a-code-r3train-0719 (settlement_break, layout screen, noise cancel_resend, duplicate_advice, out_of_order)

```text
=== Document 1 of 8: Settlement instruction summary, 21 Aug 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE................... BO66064255
INSTRUCTION STATUS.............. CANCELLED
FUND / CLIENT................... Mockford Pension Fund
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RVP
ISIN............................ ZZR0HAZHY2X1
SECURITY........................ FICTOR MINING 1.75% 2033
QUANTITY........................ 6,220,000 FAMT
SETTLEMENT AMOUNT............... 6,154,102.44
CURRENCY........................ GBP
TRADE DATE...................... 21 Aug 2026
INTENDED SETTLEMENT DATE........ 25 Aug 2026
SAFEKEEPING ACCOUNT............. 41570884
COUNTERPARTY DELIVERING AGENT... XFOKZZU2001
PLACE OF SETTLEMENT (PSET)...... CSDGZZL1
FRONT OFFICE TRADE ID........... OMS-5032089
BOOK............................ FI-CREDIT-01
INSTRUCTION ENTERED BY.......... EM85
MATCHING........................ Required (CSD matching)

=== Document 2 of 8: sese.024-style status advice, 21 Aug 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5512115395</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-21T16:54:00Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO66064255</AcctOwnrTxId><AcctSvcrTxId>GC5512115395</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZR0HAZHY2X1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>6220000</FaceAmt></SttlmQty>
   <SttlmDt>2026-08-25</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 8: sese.024-style status advice, 21 Aug 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC1777553463</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-21T15:46:00Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO66064255</AcctOwnrTxId><AcctSvcrTxId>GC1777553463</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DMON</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZR0HAZHY2X1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>6220000</FaceAmt></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">6154102.44</Amt></SttlmAmt>
   <TradDt>2026-08-21</TradDt>
   <SttlmDt>2026-08-25</SttlmDt>
   <SfkpgAcct>41570884</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>XFOKZZU2001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 8: Settlement instruction summary, 21 Aug 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE................... BO48184833
INSTRUCTION STATUS.............. LIVE
REPLACES........................ BO66064255 (cancelled)
FUND / CLIENT................... Mockford Pension Fund
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RVP
ISIN............................ ZZR0HAZHY2X1
SECURITY........................ FICTOR MINING 1.75% 2033
QUANTITY........................ 6,220,000 FAMT
SETTLEMENT AMOUNT............... 6,151,693.39
CURRENCY........................ GBP
TRADE DATE...................... 21 Aug 2026
INTENDED SETTLEMENT DATE........ 25 Aug 2026
SAFEKEEPING ACCOUNT............. 41570884
COUNTERPARTY DELIVERING AGENT... XFOKZZU2001
PLACE OF SETTLEMENT (PSET)...... CSDGZZL1
FRONT OFFICE TRADE ID........... OMS-5032089
BOOK............................ FI-CREDIT-01
INSTRUCTION ENTERED BY.......... EM85 (amendment)
MATCHING........................ Required (CSD matching)

=== Document 5 of 8: sese.024-style status advice, 24 Aug 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7620831824</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-24T02:36:13Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO48184833</AcctOwnrTxId><AcctSvcrTxId>GC7620831824</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZR0HAZHY2X1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>6220000</FaceAmt></SttlmQty>
   <SttlmDt>2026-08-25</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 8: MT548-style status advice, 21 Aug 2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-08-21 21:59:10
{1:F01OOBQZZL6XXXX0000000000}{2:O548NVYTZZL3XXXXN}{4:
:16R:GENL
:20C::SEME//GC7015948114
:23G:INST
:16R:LINK
:20C::RELA//BO48184833
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DDEA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZR0HAZHY2X1
:36B::SETT//FAMT/6220000,
:98A::SETT//20260825
:16S:SETTRAN
-}

=== Document 7 of 8: sese.024-style status advice, 24 Aug 2026, Global Custody Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-08-24 03:02:52 UTC
<AppHdr><BizMsgIdr>GC7620831824</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-24T02:36:13Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO48184833</AcctOwnrTxId><AcctSvcrTxId>GC7620831824</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZR0HAZHY2X1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>6220000</FaceAmt></SttlmQty>
   <SttlmDt>2026-08-25</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 8 of 8: MT548-style status advice, 21 Aug 2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-08-21 18:29:26
{1:F01OOBQZZL6XXXX0000000000}{2:O548NVYTZZL3XXXXN}{4:
:16R:GENL
:20C::SEME//GC7145870589
:23G:INST
:98C::PREP//20260821182826
:16R:LINK
:20C::RELA//BO48184833
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DDEA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZR0HAZHY2X1
:36B::SETT//FAMT/6220000,
:98A::SETT//20260825
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-TDM-04"]}`

## a-code-r3train-1126 (dispute, layout statement_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 3: Statement extract, 02/22/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Esme Templeby
Card number: XXXX-XXXX-XXXX-6956
Closing date: 02/22/2026
Statement period: 01/24/2026 to 02/22/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
01/25/2026 | 01/25/2026 | HEARTH AND HARVES #6053 OH   | 174.14      
01/25/2026 | 01/26/2026 | CEDAR AND PINE OUTFITTERS    | 45.02       
           |            | SAMPLETON OH                 |             
01/25/2026 | 01/26/2026 | PAYPAL *PINECREST FITNE      | 14.99       
           |            | pinecrest.example OH         |             
01/27/2026 | 01/27/2026 | SKYREACH AIR #3271 OH        | 1,405.02    
01/27/2026 | 01/28/2026 | SKYREACH AIR #3271 OH        | 1,405.02    
01/28/2026 | 01/28/2026 | HARBORSIDE HOME INSURANCE    | 38.25       
           |            | harborside.example OH        |             
01/28/2026 | 01/28/2026 | HEARTH AND HARVES #6053 OH   | 215.72      
01/28/2026 | 01/28/2026 | LANTERN STREET DINER #5518   | 229.62      
           |            | OH                           |             
01/28/2026 | 01/28/2026 | LATE PAYMENT FEE             | 32.00       
01/27/2026 | 01/29/2026 | JUNIPER NOODLE BAR           | 26.53       
           |            | SAMPLETON OH                 |             
01/29/2026 | 01/29/2026 | ORCHARD TABLE C SAMPLETON OH | 193.72      
01/28/2026 | 01/30/2026 | SQ *COPPERLEAF GRILL #3674   | 165.10      
           |            | OH                           |             
01/30/2026 | 02/01/2026 | ROADMARK FUEL SAMPLETON OH   | 97.03       
01/31/2026 | 02/01/2026 | CORNER BASKET GROCERY        | 64.07       
           |            | SAMPLETON OH                 |             
02/02/2026 | 02/02/2026 | CEDAR AND PINE OUTFITTERS    | 240.87      
           |            | SAMPLETON OH                 |             
02/02/2026 | 02/02/2026 | FIELDSTONE MARKET SAMPLETON  | 57.12       
           |            | OH                           |             
02/02/2026 | 02/02/2026 | ROADMARK FUEL SAMPLETON OH   | 57.50       
02/03/2026 | 02/03/2026 | HEARTH AND HARVES #6053 OH   | 119.46      
02/03/2026 | 02/03/2026 | PAYPAL *CEDARLINE STREAM     | 15.49       
           |            | WWW.CEDARLINE.EXAMPLE        |             
02/05/2026 | 02/05/2026 | JUNIPER NOODLE BAR           | 78.14       
           |            | SAMPLETON OH                 |             
02/05/2026 | 02/06/2026 | CORNER BASKET GROCERY        | 17.57       
           |            | SAMPLETON OH                 |             
02/06/2026 | 02/06/2026 | HEARTH AND HARVES #6053 OH   | 166.06      
02/05/2026 | 02/07/2026 | PRAIRIE GAS AND GO           | 82.76       
           |            | SAMPLETON OH                 |             
02/06/2026 | 02/08/2026 | FIELDSTONE MARKET SAMPLETON  | 21.23       
           |            | OH                           |             
02/07/2026 | 02/08/2026 | HEARTH AND HARVES #6053 OH   | 113.76      
02/07/2026 | 02/08/2026 | LANTERN STREET DINER #5518   | 226.41      
           |            | OH                           |             
02/07/2026 | 02/09/2026 | ORCHARD TABLE C SAMPLETON OH | 66.28       
02/07/2026 | 02/09/2026 | PRAIRIE GAS AND GO           | 71.10       
           |            | SAMPLETON OH                 |             
02/10/2026 | 02/11/2026 | LANTERN STREET DINER #5518   | 113.14      
           |            | OH                           |             
02/11/2026 | 02/11/2026 | PRAIRIE GAS AND GO           | 40.87       
           |            | SAMPLETON OH                 |             
02/11/2026 | 02/13/2026 | CEDAR AND PINE OUTFITTERS    | 88.32       
           |            | SAMPLETON OH                 |             
02/13/2026 | 02/13/2026 | CORNER BASKET GROCERY        | 218.76      
           |            | SAMPLETON OH                 |             
02/13/2026 | 02/13/2026 | PAYMENT - THANK YOU          | 187.39 CR   
02/14/2026 | 02/15/2026 | FERNHILL GARDEN C SAMPLETON  | 414.80      
           |            | OH                           |             
02/16/2026 | 02/16/2026 | CORNER BASKET GROCERY        | 38.16       
           |            | SAMPLETON OH                 |             
02/17/2026 | 02/17/2026 | HEARTH AND HARVES #6053 OH   | 105.79      
02/17/2026 | 02/18/2026 | PRAIRIE GAS AND GO           | 88.06       
           |            | SAMPLETON OH                 |             
02/19/2026 | 02/19/2026 | HEARTH AND HARVES #6053 OH   | 173.46

=== Document 2 of 3: Letter, 2026-04-25, Cardholder ===
Esme Templeby
2308 Placeholder Avenue
Sampleton OH 00040

04/25/2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

I was charged twice by Skyreach Air. I only made one purchase, so the second charge is the wrong one. I think the payment went through twice.

Please let me know what else you need from me. I just want this put right as soon as possible. I have been a customer for years and this is the first time I have had to do this.

Sincerely,
Esme Templeby

=== Document 3 of 3: Letter, 2026-05-09, Cardholder ===
Esme Templeby
2308 Placeholder Avenue
Sampleton OH 00040

May 9, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

Just following up on the dispute I raised before. This is on my credit card.

This has caused me a lot of stress and I would like it resolved. I tried to sort this out myself first but I am getting nowhere. I need this money back before my next bill is due.

Sincerely,
Esme Templeby
```

Gold: `{"code": ["DSP-AP-01"], "transaction_codes": ["DSP-AP-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-04-23", "notice_timely": "no", "acknowledge_by": "2026-05-25", "resolve_by": "2026-07-24"}]}`

## a-code-r3train-1913 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Letter, 05/16/2026, Cardholder ===
Kit Trialby
5682 Dummy Terrace
Notrealton NC 00040

May 16, 2026

Card Disputes Department
First Example Bank
PO Box 0100

To whom it may concern,

I paid Silverline Moving Co for $69.95 for a booking that never happened. The movers never showed up on the booked day. I paid at the counter with my card. The booking reference was BK-972669. I was charged twice by Juniper Noodle Bar for $113.33. I only made one purchase, so the second charge is the wrong one. I ordered it online. I think the payment went through twice. The goods from Cedar & Pine Outfitters (two charges: $110.38 on Apr 29, 2026 and $163.42) are fake copies, not the genuine branded items I paid for. The logos are printed on, not sewn like the real ones. The stitching and labels are obviously fake. I emailed Silverline Moving Co first, but they never replied. This is on my debit card.

I keep my receipts, so I can send anything you need. How long does this usually take? Do I need to do anything else at this point? Please keep me updated, I would prefer email to letters.

Sincerely,
Kit Trialby

=== Document 2 of 5: Statement extract, 05/12/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Kit Trialby
Card number: XXXX-XXXX-XXXX-4780
Statement date: 05/12/2026
Statement period: 04/13/2026 to 05/12/2026
All amounts in USD.

Posted     | Description                                             | Amount (USD)
-----------+---------------------------------------------------------+-------------
04/14/2026 | QUILLMARK OFFI NOTREALTON NC                            | 313.03      
04/16/2026 | CORNER BASKET #9981 NC                                  | 219.83      
04/17/2026 | MARLOW SHOE CO #6633 NC                                 | 265.39      
04/18/2026 | FIELDSTONE MARKET #596 NC                               | 164.56      
04/19/2026 | QUILLMARK OFFI NOTREALTON NC                            | 34.52       
04/20/2026 | BRIGHTLOOM HOME GOODS NOTREALTON NC                     | 58.48       
04/21/2026 | HARBORVIEW BISTRO #102 NC                               | 157.59      
04/22/2026 | SQ *LANTERN STREET DINER NOTREALTON NC                  | 103.51      
04/22/2026 | PRAIRIE GAS AND GO NOTREALTON NC                        | 53.65       
04/23/2026 | FIELDSTONE MARKET #596 NC                               | 81.22       
04/25/2026 | PAYPAL *READWISE DIGITAL MAGAZINES WWW.READWISE.EXAMPLE | 29.99       
04/25/2026 | ROADMARK FUEL NOTREALTON NC                             | 39.07       
04/26/2026 | FIELDSTONE MARKET #596 NC                               | 129.58      
04/26/2026 | TST* ORCHARD TABLE CAFE #6877 NC                        | 154.14      
04/26/2026 | FIBERWAVE BROADBAND 555-0139 NC                         | 54.99       
04/26/2026 | FIELDSTONE MARKET #596 NC                               | 198.37      
04/27/2026 | HARBORSIDE HOME INSURANCE harborside.example NC         | 61.80       
04/27/2026 | HARBORVIEW BISTRO #102 NC                               | 38.65       
04/27/2026 | SQ *SILVERLINE MOVING CO NOTREALTON NC                  | 69.95       
04/27/2026 | TST* JUNIPER NOODLE BAR 555-0151 NC                     | 113.33      
04/28/2026 | TST* JUNIPER NOODLE BAR 555-0151 NC                     | 113.33      
04/29/2026 | SP CEDAR AND PINE OUTFITTERS 555-0159 NC                | 110.38      
04/30/2026 | FIELDSTONE MARKET #596 NC                               | 134.78      
05/01/2026 | PRAIRIE GAS AND GO NOTREALTON NC                        | 39.21       
05/03/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                  | 79.76       
05/04/2026 | SP CEDAR AND PINE OUTFITTERS 555-0159 NC                | 163.42      
05/04/2026 | PRAIRIE GAS AND GO NOTREALTON NC                        | 28.56       
05/06/2026 | TST* ORCHARD TABLE CAFE #6877 NC                        | 188.56      
05/07/2026 | BRIGHTCELL MOBILE WWW.BRIGHTCELL.EXAMPLE                | 65.00       
05/09/2026 | ROADMARK FUEL NOTREALTON NC                             | 73.26       
05/09/2026 | COPPERLEAF GRILL NOTREALTON NC                          | 150.07      
05/09/2026 | SALTGRASS KITCHEN NOTREALTON NC                         | 104.46      
05/11/2026 | HEARTH AND HARVEST FOODS NOTREALTON NC                  | 122.14      
05/12/2026 | MONTHLY MAINTENANCE FEE                                 | 12.00

=== Document 3 of 5: Merchant reply, May 22, 2026, Cedar & Pine Outfitters ===
From: care@cedar.example
To: kit.trialby@example.net
Date: May 22, 2026
Subject: Your request

Dear Kit Trialby,

Thank you for contacting Cedar & Pine Outfitters customer care about your payment of 110.38 USD on Apr 29, 2026.
After review we can offer a partial refund.
We have agreed to refund $61.00 to your card. Please allow 5 to 10 business days for it to appear.
Our customer care team can help with anything else; please have your order reference ready.

Order reference: ORD-205401

Kind regards,
Cedar & Pine Outfitters Customer Care

=== Document 4 of 5: Merchant reply, May 26, 2026, Cedar & Pine Outfitters ===
From: care@cedar.example
To: kit.trialby@example.net
Date: May 26, 2026
Subject: Your request

Dear Kit Trialby,

Thank you for contacting Cedar & Pine Outfitters customer care about your payment of $110.38 on April 29, 2026.
This email replaces our message of 2026-05-22.
We are sorry for the trouble this has caused.
We have agreed to refund 110.38 USD to your card. The refund was processed today.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-205401

Kind regards,
Cedar & Pine Outfitters Customer Care

=== Document 5 of 5: Bank acknowledgement letter, 2026-05-17, First Example Bank ===
Dear Kit Trialby,

We have received your dispute and are looking into it.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-GS-04", "DSP-GS-02", "DSP-AP-01"], "transaction_codes": ["DSP-GS-02", "DSP-AP-01", "DSP-GS-04", "DSP-GS-04"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-07-11", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-06-01", "resolve_by": "2026-06-30"}, {"code": "DSP-GS-04", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-04", "regulation": "Card network rules", "reg_ref": ""}]}`
