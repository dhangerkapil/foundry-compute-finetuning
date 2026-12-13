# Review sample, round 3 (generator 1.6.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 7. Verdicts are in data/REVIEW.md.

## a-code-r3train-1028 (dispute, layout contacts_first/trans_post, noise duplicate_attachment, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 5: Letter, 16 May 2026, Cardholder ===
Sami Testwood
21 Demo Drive
Fixturby  ZZ99 1NA

2026-05-16

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I was charged the wrong amount at Cedar & Pine Outfitters for £241.79 on 11/03/2026. The bill I agreed was £231.79, and the posted amount is higher. I was charged the wrong amount at Tidewater Apparel for £263.60. The bill I agreed was £251.10, and the posted amount is higher. I kept the receipt, which shows the correct total. I emailed Cedar & Pine Outfitters first, but they never replied. This is on my credit card.

Can you confirm you have received this and tell me what happens next? Thank you for looking into this for me. Will the money be put back while you look into it? Honestly I am frustrated, because I only noticed this when I was going through my statement.

Yours faithfully,
Sami Testwood

=== Document 2 of 5: Web dispute form, 22 May 2026, Cardholder ===
Submitted: 22/05/2026
Name: Sami Testwood
Contact phone: 07700 900682
What happened: I am writing again about the charges I reported. I have not heard anything yet, so I am chasing this. This is on my credit card.
Anything else: Could someone please get back to me on this, as it is a fair amount of money.

=== Document 3 of 5: Transaction history export, 22/04/2026, Card system ===
Online transaction history (export) - Rewards Mastercard Credit Card
Cardholder: Sami Testwood
Card number: XXXX-XXXX-XXXX-4806
Showing transactions 07/03/2026 to 06/04/2026. Printed 22/04/2026.
All amounts in GBP.

Trans date | Post date  | Description                 | Amount (GBP)
-----------+------------+-----------------------------+-------------
09/03/2026 | 10/03/2026 | SQ *BRIGHTLOOM HOME GOODS   | 180.61      
           |            | FIXTURBY GB                 |             
10/03/2026 | 11/03/2026 | ROADMARK FUEL FIXTURBY GB   | 92.68       
12/03/2026 | 12/03/2026 | PAYMENT - THANK YOU         | 950.35 CR   
12/03/2026 | 12/03/2026 | SQ *COPPERLEAF GRILL        | 37.63       
           |            | FIXTURBY GB                 |             
12/03/2026 | 13/03/2026 | CORNER BASKET GROCERY #5796 | 125.50      
           |            | GB                          |             
13/03/2026 | 15/03/2026 | CORNER BASKET GROCERY #5796 | 51.02       
           |            | GB                          |             
11/03/2026 | 16/03/2026 | SQ *CEDAR AND PINE          | 241.79      
           |            | OUTFITTERS #5667 GB         |             
15/03/2026 | 16/03/2026 | ROADMARK FUEL FIXTURBY GB   | 33.35       
17/03/2026 | 17/03/2026 | FIELDSTONE MARKET #1331 GB  | 152.72      
17/03/2026 | 17/03/2026 | SQ *COPPERLEAF GRILL        | 236.55      
           |            | FIXTURBY GB                 |             
16/03/2026 | 18/03/2026 | CORNER BASKET GROCERY #5796 | 184.72      
           |            | GB                          |             
17/03/2026 | 19/03/2026 | BRIGHTCELL MOBILE 555-0110  | 12.00       
           |            | GB                          |             
19/03/2026 | 19/03/2026 | FIELDSTONE MARKET #1331 GB  | 54.42       
18/03/2026 | 20/03/2026 | MOORSIDE FUEL FIXTURBY GB   | 85.65       
19/03/2026 | 20/03/2026 | CORNER BASKET GROCERY #5796 | 219.31      
           |            | GB                          |             
19/03/2026 | 20/03/2026 | SQ *COPPERLEAF GRILL        | 18.89       
           |            | FIXTURBY GB                 |             
19/03/2026 | 20/03/2026 | SQ *ORCHARD TABLE CAFE      | 237.88      
           |            | FIXTURBY GB                 |             
19/03/2026 | 21/03/2026 | CORNER BASKET GROCERY #5796 | 28.06       
           |            | GB                          |             
22/03/2026 | 22/03/2026 | SQ *FERNHILL GARDEN CENTRE  | 310.29      
           |            | FIXTURBY GB                 |             
21/03/2026 | 23/03/2026 | CORNER BASKET GROCERY #5796 | 37.62       
           |            | GB                          |             
21/03/2026 | 23/03/2026 | TIDEWATER APPAREL           | 263.60      
           |            | WWW.TIDEWATER.EXAMPLE       |             
24/03/2026 | 24/03/2026 | READWISE DIGITAL M          | 7.99        
           |            | WWW.READWISE.EXAMPLE        |             
23/03/2026 | 25/03/2026 | NORTHWAVE MOBILE            | 22.50       
           |            | northwave.example GB        |             
29/03/2026 | 29/03/2026 | SQ *BRIGHTLOOM HOME GOODS   | 350.84      
           |            | FIXTURBY GB                 |             
31/03/2026 | 31/03/2026 | TST* HARBORVIEW BISTR       | 92.13       
           |            | FIXTURBY GB                 |             
31/03/2026 | 01/04/2026 | HEARTH AND HARVEST FOODS    | 61.34       
           |            | FIXTURBY GB                 |             
31/03/2026 | 01/04/2026 | HEARTH AND HARVEST FOODS    | 108.93      
           |            | FIXTURBY GB                 |             
02/04/2026 | 02/04/2026 | MARLOW SHOE CO FIXTURBY GB  | 260.50      
02/04/2026 | 02/04/2026 | MOORSIDE FUEL FIXTURBY GB   | 100.47      
01/04/2026 | 03/04/2026 | SQ *FERNHILL GARDEN CENTRE  | 350.05      
           |            | FIXTURBY GB                 |             
02/04/2026 | 03/04/2026 | CORNER BASKET GROCERY #5796 | 70.56       
           |            | GB                          |             
03/04/2026 | 04/04/2026 | HEARTH AND HARVEST FOODS    | 189.62      
           |            | FIXTURBY GB                 |             
03/04/2026 | 05/04/2026 | CORNER BASKET GROCERY #5796 | 140.79      
           |            | GB                          |

=== Document 4 of 5: Receipt, 11/03/2026, Cardholder upload ===
Cedar & Pine Outfitters
Date: 11/03/2026
Total: 231.79 GBP
Entry mode: Contactless
Thank you for your purchase

=== Document 5 of 5: Receipt (second copy), 11/03/2026, Attachment ===
Cedar & Pine Outfitters
Date: 11/03/2026
Total: 231.79 GBP
Entry mode: Contactless
Thank you for your purchase
```

Gold: `{"code": ["DSP-AC-01"], "transaction_codes": ["DSP-AC-01", "DSP-AC-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-AC-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-0983 (settlement_break, layout screen, noise correction)

```text
=== Document 1 of 5: Settlement instruction summary, 06/05/2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE.................. SI89387451
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ Deliver vs payment (DVP)
ISIN........................... ZZ5Y34PL2V74
SECURITY....................... SANDBOXER LOGISTICS ORD SHS
QUANTITY....................... 16,000 UNITS
SETTLEMENT AMOUNT.............. 3,987,840.00
CURRENCY....................... USD
TRADE DATE..................... 2026-06-04
INTENDED SETTLEMENT DATE....... 2026-06-05
SAFEKEEPING ACCOUNT............ SAFE-64537660
COUNTERPARTY RECEIVING AGENT... INGOZZY9XXX
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
FRONT OFFICE TRADE ID.......... OMS-3753128
BOOK........................... EQ-CASH-01
INSTRUCTION ENTERED BY......... KD85
MATCHING....................... Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 06/05/2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-06-05 02:13:08 UTC
{1:F01WWROZZF6XXXX0000000000}{2:O548KFOJZZD7XXXXN}{4:
:16R:GENL
:20C::SEME//GC4324369935
:23G:INST
:16R:LINK
:20C::RELA//SI89387451
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ5Y34PL2V74
:36B::SETT//UNIT/16000,
:98A::SETT//20260605
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 06/05/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC6229299191</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-05T05:25:23Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI89387451</AcctOwnrTxId><AcctSvcrTxId>GC6229299191</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ5Y34PL2V74</ISIN></FinInstrmId>
   <SttlmQty><Unit>16000</Unit></SttlmQty>
   <SttlmDt>2026-06-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: MT548-style status advice, 06/05/2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-06-05 11:35:56 UTC
{1:F01WWROZZF6XXXX0000000000}{2:O548KFOJZZD7XXXXN}{4:
:16R:GENL
:20C::SEME//GC1917805776
:23G:INST
:98C::PREP//20260605113349
:16R:LINK
:20C::RELA//SI89387451
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ5Y34PL2V74
:36B::SETT//UNIT/16000,
:98A::SETT//20260605
:16S:SETTRAN
-}

=== Document 5 of 5: Desk chat, 06/05/2026, Settlements desk chat ===
[12:25] Jory Dummer: can someone pick up SI89387451? it's been open since yesterday
[12:28] Jory Dummer: consideration should be 3,988,493.26 USD per the trader
[12:30] Cyrus Exampleton: no - go with what's in the settlement system
[12:39] Jory Dummer: last advice we have: the counterparty still hasn't instructed
[12:44] Gale Stubbington: chased Mockridge Markets again
[12:52] Cyrus Exampleton: noted, will update the break log
```

Gold: `{"code": ["SBR-CPM-01"]}`

## a-code-r3train-1485 (settlement_break, layout table, noise none)

```text
=== Document 1 of 4: Settlement instruction summary, 06/04/2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------
Our reference                | SI63870935
Instruction status           | SENT
Executing broker             | Example Securities
Settlement type              | DFP
ISIN                         | ZZ6AT0M0M3M7
Security                     | DEMOWORTH RETAIL CL A
Quantity                     | 20800 UNITS
Settlement amount            | n/a (free of payment)
Trade date                   | 2026-06-04
Intended settlement date     | 2026-06-05
Safekeeping account          | SAFE-98599794
Counterparty receiving agent | MWUYZZE2001
Place of settlement (PSET)   | CSDUZZN1
Front office trade ID        | OMS-1733698
Book                         | CLIENT-SEG-07
Instruction entered by       | LL28
Matching                     | Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 06/05/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2817697482</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-06-05T00:22:42Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI63870935</AcctOwnrTxId><AcctSvcrTxId>CST2817697482</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ6AT0M0M3M7</ISIN></FinInstrmId>
   <SttlmQty><Unit>20800</Unit></SttlmQty>
   <SttlmDt>2026-06-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 06/05/2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-06-05 06:19:31
{1:F01KYKZZZQ5XXXX0000000000}{2:O548JWMXZZO7XXXXN}{4:
:16R:GENL
:20C::SEME//CST8372303178
:23G:INST
:16R:LINK
:20C::RELA//SI63870935
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ6AT0M0M3M7
DEMOWORTH RETAIL CL A
:36B::SETT//UNIT/20800,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20260605
:98A::TRAD//20260604
:16R:SETPRTY
:95P::REAG//MWUYZZE2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SAFE-98599794
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, 06/05/2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-06-05 08:23:54
{1:F01KYKZZZQ5XXXX0000000000}{2:O548JWMXZZO7XXXXN}{4:
:16R:GENL
:20C::SEME//CST5854148324
:23G:INST
:98C::PREP//20260605082018
:16R:LINK
:20C::RELA//SI63870935
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//POSITION IN TRANSIT BETWEEN DEPOSITORIES, REALIGNMENT NOT COMPLETE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ6AT0M0M3M7
DEMOWORTH RETAIL CL A
:36B::SETT//UNIT/20800,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20260605
:98A::TRAD//20260604
:16R:SETPRTY
:95P::REAG//MWUYZZE2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SAFE-98599794
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-SEC-06"]}`

## a-code-r3train-2177 (dispute, layout statement_first/trans_post, noise forwarded, mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Transaction history export, 04/10/2026, Card system ===
Online transaction history (export) - Rewards Mastercard Credit Card
Cardholder: Bea Fakenham-Lowe
Card number: XXXX-XXXX-XXXX-5934
Showing transactions 02/09/2026 to 02/10/2026. Printed 04/10/2026.
All amounts in GBP.

Trans date | Post date  | Description                 | Amount (GBP)
-----------+------------+-----------------------------+-------------
03/09/2026 | 03/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 170.02      
           |            | GB                          |             
03/09/2026 | 04/09/2026 | QUILLMARK OFFIC #4218 GB    | 281.32      
03/09/2026 | 05/09/2026 | CEDAR AND PINE OUT          | 433.27      
           |            | SAMPLEHAM GB                |             
05/09/2026 | 05/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 59.16       
07/09/2026 | 09/09/2026 | BRIGHTLOOM HOME GOODS       | 175.10      
           |            | SAMPLEHAM GB                |             
07/09/2026 | 09/09/2026 | HEARTH AND HARVE #7678 GB   | 115.26      
08/09/2026 | 09/09/2026 | BRIGHTLOOM HOME GOODS       | 268.93      
           |            | SAMPLEHAM GB                |             
09/09/2026 | 09/09/2026 | HEARTH AND HARVE #7678 GB   | 102.18      
09/09/2026 | 09/09/2026 | PAYMENT - THANK YOU         | 176.40 CR   
08/09/2026 | 10/09/2026 | HARBOURSIDE HOME INSURANCE  | 14.25       
           |            | 555-0125 GB                 |             
09/09/2026 | 10/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 28.93       
           |            | GB                          |             
11/09/2026 | 11/09/2026 | TIDEWATER APPAREL SAMPLEHAM | 179.64      
           |            | GB                          |             
11/09/2026 | 13/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 58.08       
           |            | GB                          |             
12/09/2026 | 13/09/2026 | HEARTH AND HARVE #7678 GB   | 67.50       
13/09/2026 | 14/09/2026 | LANTERN STREET DINER        | 119.42      
           |            | SAMPLEHAM GB                |             
14/09/2026 | 14/09/2026 | BRIGHTLOOM HOME GOODS       | 313.46      
           |            | SAMPLEHAM GB                |             
14/09/2026 | 14/09/2026 | CORNER BASKET GROCERY       | 176.56      
           |            | SAMPLEHAM GB                |             
14/09/2026 | 14/09/2026 | HEARTH AND HARVE #7678 GB   | 71.61       
14/09/2026 | 16/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 101.50      
15/09/2026 | 16/09/2026 | COPPERLEAF GRILL SAMPLEHAM  | 174.37      
           |            | GB                          |             
15/09/2026 | 16/09/2026 | HEARTH AND HARVE #7678 GB   | 26.46       
16/09/2026 | 16/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 54.49       
16/09/2026 | 18/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 94.15       
           |            | GB                          |             
18/09/2026 | 18/09/2026 | HEARTH AND HARVE #7678 GB   | 197.32      
18/09/2026 | 19/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 209.17      
           |            | GB                          |             
18/09/2026 | 20/09/2026 | HARBORVIEW BISTRO SAMPLEHAM | 109.39      
           |            | GB                          |             
19/09/2026 | 20/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 130.91      
           |            | GB                          |             
19/09/2026 | 21/09/2026 | SALTGRASS KITCHEN SAMPLEHAM | 168.88      
           |            | GB                          |             
20/09/2026 | 21/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 95.26       
21/09/2026 | 22/09/2026 | CORNER BASKET GROCERY       | 35.75       
           |            | SAMPLEHAM GB                |             
21/09/2026 | 23/09/2026 | FIBREWAVE BROADBAN          | 32.00       
           |            | WWW.FIBREWAVE.EXAMPLE       |             
22/09/2026 | 23/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 67.26       
           |            | GB                          |             
22/09/2026 | 23/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 37.83       
23/09/2026 | 23/09/2026 | COPPERLEAF GRILL SAMPLEHAM  | 120.48      
           |            | GB                          |             
23/09/2026 | 23/09/2026 | HARBORVIEW BISTRO SAMPLEHAM | 104.64      
           |            | GB                          |             
22/09/2026 | 24/09/2026 | TST* ORCHARD TABLE CAFE     | 143.90      
           |            | SAMPLEHAM GB                |             
24/09/2026 | 24/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 107.69      
24/09/2026 | 24/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 56.61       
24/09/2026 | 25/09/2026 | CORNER BASKET GROCERY       | 101.58      
           |            | SAMPLEHAM GB                |             
24/09/2026 | 26/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 72.55       
26/09/2026 | 27/09/2026 | FERNHILL GARDEN CENTRE      | 86.70       
           |            | SAMPLEHAM GB                |             
26/09/2026 | 27/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 72.19       
           |            | GB                          |             
26/09/2026 | 28/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 52.78       
           |            | GB                          |             
26/09/2026 | 28/09/2026 | MOORSIDE FUEL SAMPLEHAM GB  | 34.31       
27/09/2026 | 28/09/2026 | COPPERLEAF GRILL SAMPLEHAM  | 134.13      
           |            | GB                          |             
27/09/2026 | 28/09/2026 | MARLOW SHOE CO              | 71.74       
           |            | WWW.MARLOW.EXAMPLE          |             
29/09/2026 | 29/09/2026 | CEDAR AND PINE OUT          | 391.04      
           |            | SAMPLEHAM GB                |             
29/09/2026 | 29/09/2026 | FIELDSTONE MARKET SAMPLEHAM | 166.42      
           |            | GB                          |             
29/09/2026 | 30/09/2026 | BRIGHTLOOM HOME GOODS       | 202.02      
           |            | SAMPLEHAM GB                |             
29/09/2026 | 01/10/2026 | TIDEWATER APPAREL SAMPLEHAM | 116.15      
           |            | GB                          |

=== Document 2 of 4: Call note, 16 Nov 2026, Contact centre ===
CALL NOTE | agent: Marcus T. | caller: Bea Fakenham-Lowe | 16/11/2026
- Caller verified via security questions as Bea Fakenham-Lowe.
- Caller states: the goods from Marlow Shoe Co for £71.74 are fake copies, not the genuine branded items I paid for.
- The stitching and labels are obviously fake.
- I compared it with a genuine one in a shop.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 6 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 4: Merchant reply, 26/11/2026, Cardholder email (forwarding Marlow Shoe Co) ===
From: Bea Fakenham-Lowe <bea.fakenhamlowe@example.net>
To: disputes@bank.example
Date: 26/11/2026
Subject: Fwd: dispute

This is what they sent me, see below.

---------- Forwarded message ----------
> From: care@marlow.example
> To: bea.fakenhamlowe@example.net
> Date: 2026-11-25
> Subject: Your request
>
> Dear Bea Fakenham-Lowe,
>
> Thank you for contacting Marlow Shoe Co customer care about your payment of £71.74 on 27/09/2026.
> We have reviewed your request and must decline it under our terms.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Any questions, just reply to this email with your order reference.
>
> Order reference: ORD-950109
>
> Kind regards,
> Marlow Shoe Co Customer Care

=== Document 4 of 4: Pending transactions screen, 27 Sep 2026, Mobile app ===
Pending transactions (screenshot)
2026-09-27  MARLOW SHOE CO WWW.MARLOW.EXAMPLE  71.74  PENDING
```

Gold: `{"code": ["DSP-GS-04"], "transaction_codes": ["DSP-GS-04"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-04", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-2258 (settlement_break, layout screen, noise duplicate_advice)

```text
=== Document 1 of 5: Settlement instruction summary, 11 Aug 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE................... BO70283170
INSTRUCTION STATUS.............. LIVE
EXECUTING BROKER................ Example Securities
SETTLEMENT TYPE................. Receive vs payment (RVP)
ISIN............................ ZZX72WUYECX8
SECURITY........................ PROXLEY FOODS 1.75% 2032
QUANTITY........................ 4846000 FAMT
SETTLEMENT AMOUNT............... 4,829,096.98
CURRENCY........................ EUR
TRADE DATE...................... 2026-08-11
INTENDED SETTLEMENT DATE........ 2026-08-13
SAFEKEEPING ACCOUNT............. SK69596409
COUNTERPARTY DELIVERING AGENT... EWPKZZY3001
PLACE OF SETTLEMENT (PSET)...... CSDEZZF1
FRONT OFFICE TRADE ID........... FO-8506283
BOOK............................ FI-CREDIT-IG-02
INSTRUCTION ENTERED BY.......... JA45
MATCHING........................ Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 11 Aug 2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-11 15:40:51
{1:F01VTXCZZW6XXXX0000000000}{2:O548DYDVZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//GC4651970987
:23G:INST
:98C::PREP//20260811153846
:16R:LINK
:20C::RELA//BO70283170
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZX72WUYECX8
:36B::SETT//FAMT/4846000,
:98A::SETT//20260813
:16S:SETTRAN
-}

=== Document 3 of 5: MT548-style status advice, 11 Aug 2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-11 18:09:41
{1:F01VTXCZZW6XXXX0000000000}{2:O548DYDVZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//GC2940959641
:23G:INST
:16R:LINK
:20C::RELA//BO70283170
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//CPTY INSTRUCTED AMENDED TRADE TERMS, YOUR INSTRUCTION SHOWS ORIGINAL TERMS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZX72WUYECX8
PROXLEY FOODS 1.75% 2032
:36B::SETT//FAMT/4846000,
:19A::SETT//EUR4829096,98
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260813
:98A::TRAD//20260811
:16R:SETPRTY
:95P::DEAG//EWPKZZY3001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZF1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK69596409
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 5: MT548-style status advice, 11 Aug 2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-11 20:49:17
{1:F01VTXCZZW6XXXX0000000000}{2:O548DYDVZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//GC5552637323
:23G:INST
:16R:LINK
:20C::RELA//BO70283170
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//CPTY INSTRUCTED AMENDED TRADE TERMS, YOUR INSTRUCTION SHOWS ORIGINAL TERMS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZX72WUYECX8
:36B::SETT//FAMT/4846000,
:98A::SETT//20260813
:16S:SETTRAN
-}

=== Document 5 of 5: MT548-style status advice, 11 Aug 2026, Custodian Bank Example via SWIFT (re-delivered) ===
Gateway receipt time: 2026-08-11 21:08:48
{1:F01VTXCZZW6XXXX0000000000}{2:O548DYDVZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//GC5552637323
:23G:INST
:16R:LINK
:20C::RELA//BO70283170
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//CPTY INSTRUCTED AMENDED TRADE TERMS, YOUR INSTRUCTION SHOWS ORIGINAL TERMS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZX72WUYECX8
:36B::SETT//FAMT/4846000,
:98A::SETT//20260813
:16S:SETTRAN
-}{5:{PDE:}}
```

Gold: `{"code": ["SBR-OPS-05"]}`

## a-code-r3train-2226 (settlement_break, layout screen, noise duplicate_advice)

```text
=== Document 1 of 6: Settlement instruction summary, 20 May 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. INS39351866
INSTRUCTION STATUS............. LIVE
FUND / CLIENT.................. Testwood Wealth
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ DELIVER AGAINST PAYMENT - DVP
ISIN........................... ZZ5NPGIU1PW5
SECURITY....................... TEMPLEBY UTILITIES ORD
QUANTITY....................... 23,000 UNITS
SETTLEMENT AMOUNT.............. 5,313,690.00
CURRENCY....................... EUR
TRADE DATE..................... 20.05.2026
INTENDED SETTLEMENT DATE....... 22.05.2026
SAFEKEEPING ACCOUNT............ SK37217013
COUNTERPARTY RECEIVING AGENT... RCVBZZR2
PLACE OF SETTLEMENT (PSET)..... CSDEZZF1
OUR CUSTODIAN.................. Custodian Bank Example
FRONT OFFICE TRADE ID.......... OMS-2642945
BOOK........................... EQ-LONG-ONLY
INSTRUCTION ENTERED BY......... CF17
MATCHING....................... Required (CSD matching)

=== Document 2 of 6: sese.024-style status advice, 20 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S1029378753</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-20T16:59:35Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS39351866</AcctOwnrTxId><AcctSvcrTxId>S1029378753</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ5NPGIU1PW5</ISIN></FinInstrmId>
   <SttlmQty><Unit>23000</Unit></SttlmQty>
   <SttlmDt>2026-05-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: sese.024-style status advice, 20 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S9146779215</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-20T23:30:38Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS39351866</AcctOwnrTxId><AcctSvcrTxId>S9146779215</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDAT</Cd></Cd><AddtlRsnInf>ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR</AddtlRsnInf></Rsn><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ5NPGIU1PW5</ISIN></FinInstrmId>
   <SttlmQty><Unit>23000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">5313690.00</Amt></SttlmAmt>
   <TradDt>2026-05-20</TradDt>
   <SttlmDt>2026-05-22</SttlmDt>
   <SfkpgAcct>SK37217013</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZF1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>RCVBZZR2</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 6: MT548-style status advice, 21 May 2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-05-21 01:54:00
{1:F01LCBFZZJ2XXXX0000000000}{2:O548MEULZZS3XXXXN}{4:
:16R:GENL
:20C::SEME//S5934082596
:23G:INST
:16R:LINK
:20C::RELA//INS39351866
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DDAT
:70D::REAS//ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR
:16S:REAS
:16R:REAS
:24B::NMAT//DDEA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ5NPGIU1PW5
TEMPLEBY UTILITIES ORD
:36B::SETT//UNIT/23000,
:19A::SETT//EUR5313690,00
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260522
:98A::TRAD//20260520
:16R:SETPRTY
:95P::REAG//RCVBZZR2
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDEZZF1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK37217013
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 5 of 6: sese.024-style status advice, 21 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S3722324231</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-21T02:52:53Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS39351866</AcctOwnrTxId><AcctSvcrTxId>S3722324231</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDAT</Cd></Cd><AddtlRsnInf>ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR</AddtlRsnInf></Rsn><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ5NPGIU1PW5</ISIN></FinInstrmId>
   <SttlmQty><Unit>23000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">5313690.00</Amt></SttlmAmt>
   <TradDt>2026-05-20</TradDt>
   <SttlmDt>2026-05-22</SttlmDt>
   <SfkpgAcct>SK37217013</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZF1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>RCVBZZR2</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 6: sese.024-style status advice, 21 May 2026, Custodian Bank Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-05-21 04:14:33 UTC
<AppHdr><BizMsgIdr>S3722324231</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-21T02:52:53Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS39351866</AcctOwnrTxId><AcctSvcrTxId>S3722324231</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDAT</Cd></Cd><AddtlRsnInf>ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR</AddtlRsnInf></Rsn><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ5NPGIU1PW5</ISIN></FinInstrmId>
   <SttlmQty><Unit>23000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">5313690.00</Amt></SttlmAmt>
   <TradDt>2026-05-20</TradDt>
   <SttlmDt>2026-05-22</SttlmDt>
   <SfkpgAcct>SK37217013</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZF1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>RCVBZZR2</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-STA-04", "SBR-TDM-04"]}`

## a-code-r3train-1294 (mcc, layout three_docs, noise agent_suggested_code, aggregator_prefix, processing_history, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 2026-02-20, Acquirer onboarding portal ===
Legal name: Notreal Holdings LLC
Doing business as (DBA): Sandboxer & Testwood Music Records
Business address: 3633 Dummy Terrace, Fixture City, AZ
Ownership type: LLC
Years in business: 30
Principal: Hugo Notreal
Phone: (602) 555-0191
Email: info@sandboxertestwoodmusicrecords.example
Description of business: Vinyl records and CDs.
Average ticket: $22.28
Projected annual card volume: $96,000
Sales channels: card present 100%, card not present 0%
MCC suggested by sales agent (not verified): 5732

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Feb 2025 | 406         | $8,879.28  | 2           | 1      
Mar 2025 | 395         | $9,042.42  | 2           | 4      
Apr 2025 | 366         | $8,014.07  | 1           | 9      
May 2025 | 217         | $5,081.37  | 0           | 5      
Jun 2025 | 403         | $9,237.87  | 0           | 1      
Jul 2025 | 498         | $9,891.76  | 1           | 9      
Aug 2025 | 454         | $11,339.62 | 1           | 6      
Sep 2025 | 488         | $11,348.02 | 2           | 8      
Oct 2025 | 487         | $9,987.67  | 0           | 2      
Nov 2025 | 242         | $6,173.36  | 0           | 2      
Dec 2025 | 333         | $6,868.58  | 0           | 5      
Jan 2026 | 410         | $10,428.42 | 0           | 8      

Underwriter notes:
- Deposits from card sales go to the account named on the application.
- Chargeback ratio on prior statements below 0.5%.

=== Document 2 of 3: Catalogue excerpt, 2026-02-04, Merchant upload (PDF) ===
Sandboxer & Testwood Music Records: vinyl records and CDs, from a team that has worked in Fixture City since 1996.

Selected lines (current catalogue):
- Recorded music. Ask us for a quote on larger orders.
- Vinyl records and CDs, typical order $18

Customer reviews (from our site):
"Clear about what vinyl records and CDs would cost before we paid." - K. W.
"Took longer than promised, but the recorded music was right in the end." - W. A.
"Friendly staff, and they got the recorded music right first time." - R. T., Fixture City

Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, 2026-02-20, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                             | Amount | Entry       
-----------+----------------------------------------+--------+-------------
2026-02-04 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 12.70  | MAG         
2026-02-04 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 10.31  | CTLS        
2026-02-05 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 28.32  | MAG         
2026-02-09 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 19.64  | TOKEN-WALLET
2026-02-12 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 17.89  | CHIP        
2026-02-13 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 21.63  | CHIP        
2026-02-19 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 32.45  | CHIP        
2026-02-19 | SP *SANDBOXER & TESTWO FIXTURE CITY AZ | 17.70  | CHIP
```

Gold: `{"code": ["5735"]}`

## a-code-r3train-0008 (mcc, layout three_docs, noise none)

```text
=== Document 1 of 3: Merchant application summary, 08/11/2026, ISO sales agent upload ===
Legal name: Ashgrove-Test Inc.
Doing business as (DBA): Wash & Shine Exampleport
Business address: 5584 Mock Boulevard, Exampleport, WA
Ownership type: Corporation
Years in business: 27
Principal: Cyrus Ashgrove-Test
Phone: (206) 555-0128
Email: info@washshineexampleport.example
Description of business: Car washing.
Average ticket: $10.52
Projected annual card volume: $235,000
Sales channels: card present 80%, card not present 20%

=== Document 2 of 3: Website excerpt, 07/18/2026, www.washshineexampleport.example ===
We are Wash & Shine Exampleport, a small business based in Exampleport, WA. Most of what we do is car washing.

Services and prices:
- Valeting, typical price $10
- Car washing: $5 and up

Free parking at the rear of the building.
Appointments recommended; walk-ins welcome when we can fit you in.

=== Document 3 of 3: Sample transaction descriptors, 08/11/2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                            | Amount | Entry       
-----------+---------------------------------------+--------+-------------
2026-07-31 | WASH & SHINE EXAMPLEPO EXAMPLEPORT WA | 16.84  | CNP-ECOM    
2026-08-02 | WASH & SHINE EXAMPLEPO EXAMPLEPORT WA | 11.23  | CHIP        
2026-08-02 | WASH & SHINE EXAMPLEPO EXAMPLEPORT WA | 8.88   | TOKEN-WALLET
```

Gold: `{"code": ["7542"]}`

## a-code-r3val-0123 (mcc, layout three_docs, noise processing_history)

```text
=== Document 1 of 3: Merchant application summary, 2026-03-04, ISO sales agent upload ===
Legal name: Testwood LLC
Doing business as (DBA): Fixtureson & Synthby Manufactured Housing
Business address: 975 Placeholder Avenue, Synthfield, IL
Ownership type: LLC
Years in business: 3
Principal: Femi Testwood
Phone: (312) 555-0149
Email: info@fixturesonsynthbymanufacturedhousing.example
Description of business: Manufactured home sales.
Average ticket: $1,880.46
Projected annual card volume: $739,000
Sales channels: card present 70%, card not present 30%

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Mar 2025 | 22          | $43,019.07 | 2           | 0      
Apr 2025 | 29          | $48,783.85 | 1           | 0      
May 2025 | 28          | $55,534.21 | 1           | 1      
Jun 2025 | 32          | $65,748.11 | 0           | 1      
Jul 2025 | 37          | $60,740.20 | 0           | 1      
Aug 2025 | 28          | $56,785.75 | 1           | 1      
Sep 2025 | 42          | $89,760.28 | 0           | 1      
Oct 2025 | 45          | $93,765.49 | 2           | 1      
Nov 2025 | 36          | $77,564.79 | 0           | 0      
Dec 2025 | 43          | $91,940.72 | 1           | 1      
Jan 2026 | 27          | $44,370.42 | 0           | 1      
Feb 2026 | 32          | $60,396.71 | 0           | 1

=== Document 2 of 3: Catalogue excerpt, 2026-02-05, Merchant upload (PDF) ===
Fixtureson & Synthby Manufactured Housing: manufactured home sales, from a team that has worked in Synthfield since 2023.

Selected lines (current catalogue):
- Mobile home purchase
- Manufactured home sales (from $640)

Frequently asked questions:
Do you offer gift vouchers? Yes, in any amount.
Do you deliver? Yes, locally. Ask us about anything further out.

Terms:
Returns: contact us within 30 days with proof of purchase.
Sales tax is added at checkout where it applies.

Opening hours: Mon-Fri 9:00-18:00, Sat 10:00-16:00.
We accept all major cards and contactless payments.

=== Document 3 of 3: Sample transaction descriptors, 2026-03-04, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                              | Amount   | Entry       
-----------+-----------------------------------------+----------+-------------
2026-01-04 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,260.44 | CTLS        
2026-01-05 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,099.79 | CHIP        
2026-01-11 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,291.99 | TOKEN-WALLET
2026-01-12 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,230.34 | MOTO        
2026-01-15 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,663.56 | CNP-ECOM    
2026-01-15 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,628.67 | CTLS        
2026-01-20 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 3,461.60 | CNP-ECOM    
2026-02-08 | FIXTURESON & SYNTHBY MANU SYNTHFIELD IL | 1,106.59 | CTLS
```

Gold: `{"code": ["5271"]}`

## a-code-r3train-0128 (dispute, layout statement_first/post_trans_ref, noise mixed_date_formats)

```text
=== Document 1 of 4: Transaction history export, 02/06/2026, Card system ===
Online transaction history (export) - Visa Platinum Credit Card
Cardholder: Mara Notreal
Card number: XXXX-XXXX-XXXX-8373
Showing transactions 12/24/2025 to 01/23/2026. Printed 02/06/2026.
All amounts in USD.

Posted     | Trans      | Reference  | Description                              | Amount (USD)
-----------+------------+------------+------------------------------------------+-------------
12/27/2025 | 12/26/2025 | 2464824550 | BRIGHTCELL MOBILE WWW.BRIGHTCELL.EXAMPLE | 35.00       
12/27/2025 | 12/27/2025 | 7715161439 | PAYMENT - THANK YOU                      | 437.79 CR   
12/29/2025 | 12/28/2025 | 7362765743 | BRIGHTLOOM HOME GOODS SAMPLETON OH       | 74.63       
12/30/2025 | 12/30/2025 | 3108862309 | FIBERWAVE BROADBAN fiberwave.example OH  | 39.99       
01/02/2026 | 12/31/2025 | 2029588693 | CORNER BASKET GROCERY SAMPLETON OH       | 92.42       
01/02/2026 | 01/02/2026 | 1930913959 | CORNER BASKET GROCERY SAMPLETON OH       | 137.63      
01/03/2026 | 01/01/2026 | 9348370354 | CORNER BASKET GROCERY SAMPLETON OH       | 188.77      
01/03/2026 | 01/02/2026 | 5712666728 | MARLOW SHOE CO SAMPLETON OH              | 325.30      
01/05/2026 | 01/03/2026 | 3753688107 | ORCHARD TABLE CAFE SAMPLETON OH          | 149.17      
01/05/2026 | 01/04/2026 | 9436769165 | FIELDSTONE MARKET SAMPLETON OH           | 130.85      
01/05/2026 | 01/04/2026 | 4757410395 | HEARTH AND HARVEST FOODS SAMPLETON OH    | 204.53      
01/05/2026 | 01/05/2026 | 3517436734 | SQ *JUNIPER NOODLE BAR SAMPLETON OH      | 110.03      
01/06/2026 | 01/04/2026 | 1782409712 | PAYPAL *CEDARLINE STREAMING 555-0147 OH  | 9.99        
01/09/2026 | 01/08/2026 | 9730338054 | HEARTH AND HARVEST FOODS SAMPLETON OH    | 145.62      
01/09/2026 | 01/09/2026 | 8979586761 | CORNER BASKET GROCERY SAMPLETON OH       | 99.93       
01/11/2026 | 01/09/2026 | 6349719378 | CORNER BASKET GROCERY SAMPLETON OH       | 192.29      
01/11/2026 | 01/09/2026 | 3592809203 | FIELDSTONE MARKET SAMPLETON OH           | 47.30       
01/11/2026 | 01/11/2026 | 6916217993 | HEARTH AND HARVEST FOODS SAMPLETON OH    | 99.06       
01/12/2026 | 01/09/2026 | 2056526206 | TIDEWATER APPAREL WWW.TIDEWATER.EXAMPLE  | 68.21       
01/13/2026 | 01/11/2026 | 4367200433 | BRIGHTLOOM HOME GOODS SAMPLETON OH       | 149.52      
01/17/2026 | 01/16/2026 | 3283609660 | FIELDSTONE MARKET SAMPLETON OH           | 170.80      
01/17/2026 | 01/16/2026 | 2698965719 | HARBORSIDE HOME I WWW.HARBORSIDE.EXAMPLE | 61.80       
01/18/2026 | 01/17/2026 | 7684607535 | TST* HARBORVIEW BISTRO SAMPLETON OH      | 29.99       
01/19/2026 | 01/17/2026 | 3474595916 | SQ *JUNIPER NOODLE BAR SAMPLETON OH      | 169.46      
01/19/2026 | 01/18/2026 | 9249191692 | CORNER BASKET GROCERY SAMPLETON OH       | 187.35      
01/19/2026 | 01/18/2026 | 5044808472 | HEARTH AND HARVEST FOODS SAMPLETON OH    | 71.17       
01/20/2026 | 01/20/2026 | 2854787354 | ROADMARK FUEL SAMPLETON OH               | 87.62

=== Document 2 of 4: Chat transcript, January 16, 2026, Contact center ===
Chat transcript (2026-01-16)
Customer signed in to online banking before the chat.
13:01 Grace L.: Hi Mara, I'm Grace. What can I help you with today?
13:02 Mara: hi i need help with charges on my card
13:03 Grace L.: You're already verified through the app.
13:03 Grace L.: Can you give me the details of the charges, the merchant and what happened?
13:04 Mara: The pair of jeans from Tidewater Apparel for 68.21 USD on January 9, 2026 is not what the listing described: it is a cheaper version of the one in the photos.
13:06 Mara: I ordered it online.
13:07 Grace L.: Thanks for explaining.
13:09 Mara: I have photos of what arrived next to the listing.
13:10 Mara: I offered to send it back at my own cost.
13:11 Grace L.: Understood, I've added that.
13:13 Mara: I contacted Tidewater Apparel about this and they never replied.
13:15 Mara: I am traveling for work next week but can be reached by email.
13:16 Grace L.: I am sorry this happened. I have added it.
13:17 Mara: I would rather sort this out by email if possible.
13:18 Grace L.: Bear with me a moment while I look at the account.
13:19 Grace L.: Your case reference is CS-2026557-299.
13:21 Grace L.: I've opened the dispute now. You'll hear from our disputes team in writing.
13:22 Mara: Cheers.
Transcript saved to case.

=== Document 3 of 4: Secure app message, 24 Jan 2026, Cardholder ===
Secure message from Mara Notreal via mobile app, 01/24/2026
Topic: Dispute a transaction

I am writing again about the charge I reported. I have not heard anything yet, so I am chasing this. The best way to reach me is my mobile, any time after 5pm.

=== Document 4 of 4: Order confirmation, 2026-01-09, Attachment ===
Tidewater Apparel
Date: 2026-01-09
Total: $68.21
Thank you for your purchase
```

Gold: `{"code": ["DSP-GS-03"], "transaction_codes": ["DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-02-15", "resolve_by": "2026-04-16"}]}`
