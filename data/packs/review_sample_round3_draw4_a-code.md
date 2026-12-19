# Review sample, round 3 (generator 1.3.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 4. Verdicts are in data/REVIEW.md.

## a-code-r3train-1247 (settlement_break, layout screen, noise mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, 29.07.2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  SAMPLEFIELD INVESTMENTS
============================================================
OUR REFERENCE.................. STL92832381
INSTRUCTION STATUS............. SENT
FUND / CLIENT.................. Samplefield Investments
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ Deliver free of payment (DFP)
ISIN........................... ZZ6Y4A0WDGH4
SECURITY....................... PLACEHOLT ENERGY 1.75% 2030
QUANTITY....................... 1,917,000 FAMT
SETTLEMENT AMOUNT.............. n/a (free of payment)
TRADE DATE..................... 29.07.2026
INTENDED SETTLEMENT DATE....... 31.07.2026
COUNTERPARTY RECEIVING AGENT... ABNZZZN0001
PLACE OF SETTLEMENT (PSET)..... CSDEZZF1

=== Document 2 of 4: MT548-style status advice, 29 Jul 2026, Custodian Bank Example via SWIFT ===
RCVD 2026-07-29 23:05:07 INPUT QUEUE CUSTODY-IN
{1:F01WLCOZZO2XXXX0000000000}{2:O548ZPIFZZS1XXXXN}{4:
:16R:GENL
:20C::SEME//S2544234209
:23G:INST
:98C::PREP//20260729230342
:16R:LINK
:20C::RELA//STL92832381
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ6Y4A0WDGH4
:36B::SETT//FAMT/1917000,
:98A::SETT//20260731
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, 2026-07-31, Custodian Bank Example via SWIFT ===
RCVD 2026-07-31 05:59:45 INPUT QUEUE CUSTODY-IN
{1:F01WLCOZZO2XXXX0000000000}{2:O548ZPIFZZS1XXXXN}{4:
:16R:GENL
:20C::SEME//S5000383545
:23G:INST
:16R:LINK
:20C::RELA//STL92832381
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//AWAITING INCOMING DELIVERY ON LINKED PURCHASE, CHAIN FAIL
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ6Y4A0WDGH4
:36B::SETT//FAMT/1917000,
:98A::SETT//20260731
:16S:SETTRAN
-}

=== Document 4 of 4: sese.024-style status advice, 31 Jul 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S4413871239</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-31T08:13:31Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL92832381</AcctOwnrTxId><AcctSvcrTxId>S4413871239</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>AWAITING INCOMING DELIVERY ON LINKED PURCHASE, CHAIN FAIL</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZ6Y4A0WDGH4</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>1917000</FaceAmt></SttlmQty>
   <TradDt>2026-07-29</TradDt>
   <SttlmDt>2026-07-31</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZF1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>ABNZZZN0001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-SEC-02"]}`

## a-code-r3train-1004 (mcc, layout three_docs, noise misleading_name, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 10/05/2026, Underwriting queue ===
Legal name: Fictor Enterprises Inc.
Doing business as (DBA): Mockridge Puncture Fix
Business address: 268 Sample Lane, Fixture City, AZ
Ownership type: S corporation
Years in business: 17
Principal: Otto Fictor
Phone: (415) 555-0155
Email: info@mockridgepuncturefix.example
Description of business: Vehicle respray.
Average ticket: $513.23
Projected annual card volume: $1,875,000
Sales channels: card present 90%, card not present 10%

Underwriter notes:
- Deposits from card sales go to the account named on the application.

=== Document 2 of 3: Website excerpt, 09/23/2026, www.mockridgepuncturefix.example ===
We are Mockridge Puncture Fix, a small AZ business. Most of what we do is vehicle respray.

Our products and services:
- Car paint jobs. Ask us for a quote.
- Popular: vehicle respray

Frequently asked questions:
Can I get a quote first? Yes, send us the details and we will come back within one working day.
Do you deliver? Yes, locally. Ask us about anything further out.
What payment methods do you accept? All major cards, contactless and bank transfer.
Is there parking? Yes, free parking at the rear of the building.

Free parking at the rear of the building.
Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, 10/05/2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                             | Amount   | Entry       
-----------+----------------------------------------+----------+-------------
2026-08-20 | MOCKRIDGE PUNCTURE FIX FIXTURE CITY AZ | 869.24   | CTLS        
2026-08-22 | MOCKRIDGE PUNCTURE FIX FIXTURE CITY AZ | 1,225.36 | MAG         
2026-08-22 | MOCKRIDGE PUNCTURE FIX FIXTURE CITY AZ | 147.02   | CTLS        
2026-08-29 | MOCKRIDGE PUNCTURE FIX FIXTURE CITY AZ | 1,970.47 | CTLS        
2026-09-01 | MOCKRIDGE PUNCTURE FIX FIXTURE CITY AZ | 305.02   | TOKEN-WALLET
2026-09-05 | MOCKRIDGE PUNCTURE FIX FIXTURE CITY AZ | 893.27   | CNP-ECOM
```

Gold: `{"code": ["7535"]}`

## a-code-r3train-1888 (dispute, layout statement_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 4: Statement extract, 27/07/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Elio Fixtureson
Card number: XXXX-XXXX-XXXX-9163
Closing date: 27/07/2026
Statement period: 27/06/2026 to 27/07/2026
All amounts in GBP.

Posted     | Description                                    | Amount (GBP)
-----------+------------------------------------------------+-------------
30/06/2026 | PAYMENT - THANK YOU                            | 331.99 CR   
30/06/2026 | ROADMARK FUEL MOCKCHESTER GB                   | 76.98       
01/07/2026 | COPPERLEAF GRILL MOCKCHESTER GB                | 33.32       
02/07/2026 | PAYPAL *READWISE DIGITAL M MOCKCHESTER GB      | 79.79       
02/07/2026 | HARBORVIEW BISTRO MOCKCHESTER GB               | 135.33      
04/07/2026 | ORCHARD TABLE CAFE MOCKCHESTER GB              | 39.10       
12/07/2026 | FIELDSTONE MARKET MOCKCHESTER GB               | 210.89      
12/07/2026 | SQ *FERNHILL GARDEN MOCKCHESTER GB             | 207.34      
15/07/2026 | ROADMARK FUEL MOCKCHESTER GB                   | 65.94       
17/07/2026 | PAYPAL *PIXELGROVE STORE pixelgrove.example GB | 542.46      
20/07/2026 | CEDAR AND PINE OUTFITTERS MOCKCHESTER GB       | 53.96       
20/07/2026 | ORCHARD TABLE CAFE MOCKCHESTER GB              | 231.80      
21/07/2026 | PAYPAL *READWISE DIGITAL M MOCKCHESTER GB      | 53.51       
21/07/2026 | ORCHARD TABLE CAFE MOCKCHESTER GB              | 202.00      
23/07/2026 | ORCHARD TABLE CAFE MOCKCHESTER GB              | 208.04      
23/07/2026 | PAYPAL *READWISE DIGITAL M MOCKCHESTER GB      | 9.82        
23/07/2026 | PRAIRIE GAS AND GO MOCKCHESTER GB              | 83.40

=== Document 2 of 4: Secure app message, 30 Aug 2026, Cardholder ===
Secure message from Elio Fixtureson via mobile app, 30/08/2026
Topic: Dispute a transaction

The games console I ordered from Pixelgrove Store on 17 Jul 2026 does not match the listing; it has half the storage the listing stated. I ordered it online. I have photos of what arrived next to the listing. I offered to send it back at my own cost. I already phoned you about this on 2026-08-25 but nothing has happened. This is on my credit card. I tried to sort this out myself first but I am getting nowhere.

=== Document 3 of 4: Chat transcript, 1 Sep 2026, Contact centre ===
Chat session started 2026-09-01 08:00
[08:01] Agent (Sam): Hi, thanks for contacting us. How can I help today?
[08:02] Elio: Hi, I need to dispute something on my card.
[08:02] Agent (Sam): I can help with that. Can you confirm your full name and the first line of your address?
[08:03] Elio: Elio Fixtureson, 105 Test Court.
[08:03] Agent (Sam): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[08:04] Elio: I am getting in touch again about the charge I reported.
[08:05] Elio: Following up as promised.
[08:07] Elio: My budget is tight this month, so this matters to me.
[08:09] Agent (Sam): Got it. I can see that charge on your account.
[08:10] Elio: I keep my receipts, so I can send anything you need.
[08:13] Agent (Sam): I have raised a dispute for you. You will get an update by email.

=== Document 4 of 4: Bank acknowledgement letter, 1 Sep 2026, First Example Bank ===
Dear Elio Fixtureson,

We have received your dispute and are looking into it.
Your case reference is CS-2026853-762.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-GS-03"], "transaction_codes": ["DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1690 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats)

```text
=== Document 1 of 4: Chat transcript, 04/22/2026, Contact centre ===
Chat session started 04/22/2026 11:00
[11:01] Agent (Sam): Hi, thanks for contacting us. How can I help today?
[11:02] Xia: Hi, I need to dispute something on my card.
[11:02] Agent (Sam): I can help with that. Can you confirm your full name and the first line of your address?
[11:03] Xia: Xia Placeholt, 4097 Mock Boulevard.
[11:03] Agent (Sam): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[11:04] Xia: There is a charge from Marlow Shoe Co on 16 Jan 2026 that I did not make.
[11:06] Xia: My card is still in my wallet; it looks like my card details were used on a website.
[11:08] Xia: I only noticed when I went through my statement.
[11:09] Agent (Sam): Got it. I can see that charge on your account.
[11:10] Xia: I cancelled my Cedarline Streaming subscription, but I was still charged: Cedarline Streaming.
[11:11] Xia: I have not used the account since I cancelled.
[11:12] Xia: I cancelled through their website and got a confirmation email.
[11:14] Agent (Sam): Thanks, I have noted that on the case.
[11:15] Xia: I would appreciate it if someone could look into this quickly.
[11:17] Xia: If you need me to fill in a form, please send it to me.
[11:21] Agent (Sam): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 4: Statement extract, 02/07/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Xia Placeholt
Card number: XXXX-XXXX-XXXX-7554
Closing date: 02/07/2026
Statement period: 01/08/2026 to 02/07/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                                        | Amount (USD)
-----------+------------+------------+----------------------------------------------------+-------------
01/09/2026 | 01/09/2026 | 4839601142 | CORNER BASKET GR FIXTURE CIT AZ                    | 183.18      
01/09/2026 | 01/09/2026 | 2417978769 | PAYPAL *CLOUDNEST STORAG FIXTURE CITY AZ           | 63.63       
01/10/2026 | 01/09/2026 | 9124369913 | HEARTH AND HARVEST FIXTURE CITY AZ                 | 16.09       
01/15/2026 | 01/14/2026 | 2851294420 | ROADMARK FUEL #3715 AZ                             | 37.28       
01/18/2026 | 01/16/2026 | 6634144492 | HARBORVIEW BISTRO FIXTURE CIT AZ                   | 59.73       
01/18/2026 | 01/17/2026 | 4661395500 | PRAIRIE GAS AND #358 AZ                            | 53.31       
01/19/2026 | 01/17/2026 | 8451048917 | CORNER BASKET GR FIXTURE CIT AZ                    | 29.45       
01/19/2026 | 01/17/2026 | 6927499628 | CORNER BASKET GR FIXTURE CIT AZ                    | 104.20      
01/19/2026 | 01/17/2026 | 2506581076 | HEARTH AND HARVEST FIXTURE CITY AZ                 | 52.02       
01/20/2026 | 01/16/2026 | 5082896907 | SP MARLOW SHOE CO FIXTURE CIT AZ                   | 248.64      
01/20/2026 | 01/17/2026 | 6063192731 | PAYPAL *CEDARLINE STREAMING FIXTURE CITY AZ        | 69.52       
01/20/2026 | 01/20/2026 | 7732138928 | FIELDSTONE MARKET FIXTURE CITY AZ                  | 55.26       
01/21/2026 | 01/20/2026 | 7734645507 | ROADMARK FUEL #3715 AZ                             | 88.93       
01/22/2026 | 01/20/2026 | 5072922595 | ROADMARK FUEL #3715 AZ                             | 88.06       
01/22/2026 | 01/21/2026 | 2698776547 | PRAIRIE GAS AND #358 AZ                            | 63.45       
01/23/2026 | 01/23/2026 | 3262651345 | SQ *ORCHARD TABLE CAFE FIXTURE CITY AZ             | 181.33      
01/24/2026 | 01/22/2026 | 9097981860 | SQ *ORCHARD TABLE CAFE FIXTURE CITY AZ             | 140.34      
01/24/2026 | 01/24/2026 | 4819723620 | LANTERN STREET DINER FIXTURE CIT AZ                | 85.66       
01/25/2026 | 01/25/2026 | 9048015729 | HEARTH AND HARVEST FIXTURE CITY AZ                 | 183.38      
01/25/2026 | 01/25/2026 | 7670871648 | KETTLEBELL ONLI 555-0195 AZ                        | 31.71       
01/26/2026 | 01/25/2026 | 5455500134 | SQ *COPPERLEAF GRILL #3590 AZ                      | 122.83      
01/27/2026 | 01/25/2026 | 1678688420 | KETTLEBELL ONLI 555-0195 AZ                        | 32.04       
01/27/2026 | 01/26/2026 | 2621536584 | SALTGRASS KITCHEN FIXTURE CITY AZ                  | 202.98      
01/28/2026 | 01/27/2026 | 8050416825 | ROADMARK FUEL #3715 AZ                             | 45.03       
01/30/2026 | 01/29/2026 | 6551237230 | PAYPAL *READWISE DIGITAL MAGAZINES FIXTURE CITY AZ | 28.81       
01/31/2026 | 01/30/2026 | 9181992892 | PRAIRIE GAS AND #358 AZ                            | 55.49       
01/31/2026 | 01/31/2026 | 1539855846 | SALTGRASS KITCHEN FIXTURE CITY AZ                  | 71.29       
02/02/2026 | 02/02/2026 | 1200232402 | PRAIRIE GAS AND #358 AZ                            | 33.64       
02/03/2026 | 02/02/2026 | 2559867191 | QUILLMARK OFFICE FIXTURE CITY AZ                   | 50.80       
02/03/2026 | 02/03/2026 | 2316543786 | QUILLMARK OFFICE FIXTURE CITY AZ                   | 103.93      
02/04/2026 | 02/03/2026 | 6277819423 | PAYPAL *CLOUDNEST STORAG FIXTURE CITY AZ           | 68.79       
02/06/2026 | 02/04/2026 | 7052869814 | PRAIRIE GAS AND #358 AZ                            | 28.02

=== Document 3 of 4: Cancellation confirmation, 01/08/2026, Attachment ===
Cedarline Streaming
Your subscription has been cancelled.
Cancelled on: 2026-01-08
Member: Xia Placeholt
No further payments will be taken.

=== Document 4 of 4: Pending transactions screen, 2026-01-16, Mobile app ===
Pending transactions (screenshot)
2026-01-16  SP MARLOW SHOE CO FIXTURE CIT AZ  233.14  PENDING
```

Gold: `{"code": ["DSP-FR-01", "DSP-GS-06"], "transaction_codes": ["DSP-FR-01", "DSP-GS-06"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-04-08", "notice_timely": "no", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-05-06", "resolve_by": "2026-06-06"}, {"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-0641 (settlement_break, layout table, noise mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-09-17, Settlement system export ===
Field                        | Value
-----------------------------+----------------------
Our reference                | BO65659999
Instruction status           | SENT
Executing broker             | Placeholt Execution
Settlement type              | DELIVER FREE - DFP
ISIN                         | ZZWF3YVLDTJ9
Security                     | PLACEHOLT ENERGY ORD
Quantity                     | 118,550 UNITS
Settlement amount            | n/a (free of payment)
Trade date                   | September 17, 2026
Intended settlement date     | September 18, 2026
Safekeeping account          | 88173754
Counterparty receiving agent | DAXNZZM5
Place of settlement (PSET)   | CSDUZZN1

=== Document 2 of 4: MT548-style status advice, 09/18/2026, Global Custody Example via SWIFT ===
RCVD 2026-09-18 00:34:59 INPUT QUEUE CUSTODY-IN
{1:F01SJFZZZJ3XXXX0000000000}{2:O548LNKRZZV9XXXXN}{4:
:16R:GENL
:20C::SEME//GC5259553467
:23G:INST
:16R:LINK
:20C::RELA//BO65659999
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWF3YVLDTJ9
:36B::SETT//UNIT/118550,
:98A::SETT//20260918
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, September 18, 2026, Global Custody Example via SWIFT ===
RCVD 2026-09-18 00:40:30 INPUT QUEUE CUSTODY-IN
{1:F01SJFZZZJ3XXXX0000000000}{2:O548LNKRZZV9XXXXN}{4:
:16R:GENL
:20C::SEME//GC2067779427
:23G:INST
:98C::PREP//20260918003644
:16R:LINK
:20C::RELA//BO65659999
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWF3YVLDTJ9
:36B::SETT//UNIT/118550,
:98A::SETT//20260918
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, 2026-09-18, Global Custody Example via SWIFT ===
RCVD 2026-09-18 09:50:50 INPUT QUEUE CUSTODY-IN
{1:F01SJFZZZJ3XXXX0000000000}{2:O548LNKRZZV9XXXXN}{4:
:16R:GENL
:20C::SEME//GC6884110679
:23G:INST
:16R:LINK
:20C::RELA//BO65659999
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CYCL
:70D::REAS//DEPOSITORY BATCH DELAYED BY OUTAGE, AWAITING NEXT CYCLE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWF3YVLDTJ9
PLACEHOLT ENERGY ORD
:36B::SETT//UNIT/118550,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20260918
:98A::TRAD//20260917
:16R:SETPRTY
:95P::REAG//DAXNZZM5
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//88173754
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-CPM-06"]}`

## a-code-r3train-2128 (mcc, layout three_docs, noise aggregator_prefix)

```text
=== Document 1 of 3: Merchant application summary, 2026-05-13, Underwriting queue ===
Legal name: Sandboxer & Sons LLC
Doing business as (DBA): Draftwell Management Consultants GROUP
Business address: 2163 Placeholder Avenue, Exampleport, WA
Ownership type: LLC
Years in business: 25
Principal: Avery Sandboxer
Phone: (312) 555-0195
Email: info@draftwellmanagementconsultantsgroup.example
Description of business: Public relations.
Average ticket: $459.56
Projected annual card volume: $1,773,000
Sales channels: card present 0%, card not present 100%

=== Document 2 of 3: Catalogue excerpt, 2026-05-10, Merchant upload (PDF) ===
Draftwell Management Consultants GROUP opened in 2001. We focus on public relations and keep our prices clear.

Selected lines (current catalogue):
- Consulting services. Ask us for a quote.
- Public relations (from $294.26)

Orders placed by 2 p.m. ship the same working day.

=== Document 3 of 3: Sample transaction descriptors, 2026-05-13, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                             | Amount   | Entry   
-----------+----------------------------------------+----------+---------
2026-03-22 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 423.68   | CNP-ECOM
2026-03-25 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 1,838.24 | CNP-ECOM
2026-03-31 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 1,838.24 | CNP-ECOM
2026-04-01 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 797.54   | CNP-ECOM
2026-04-03 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 626.24   | CNP-ECOM
2026-04-05 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 1,626.39 | CNP-ECOM
2026-04-11 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 558.62   | CNP-ECOM
2026-04-15 | SUBM*DRAFTWELL MANAGEM 312-555-0195 WA | 1,343.31 | CNP-ECOM
```

Gold: `{"code": ["7392"]}`

## a-code-r3val-0171 (mcc, layout three_docs, noise underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, March 8, 2026, Acquirer onboarding portal ===
Legal name: Ashgrove-Test LLC
Doing business as (DBA): Coach Lines Testville
Business address: 9389 Specimen Place, Testville, TX
Ownership type: LLC
Years in business: 34
Principal: Bram Ashgrove-Test
Phone: (512) 555-0146
Email: info@coachlinestestville.example
Description of business: Coach travel fares.
Average ticket: $135.76
Projected annual card volume: $617,000
Sales channels: card present 0%, card not present 100%

Underwriter notes:
- Owner has prior processing history with another acquirer; statements on file.

=== Document 2 of 3: Website excerpt, March 4, 2026, www.coachlinestestville.example ===
Coach Lines Testville is locally owned and has operated from Testville since 1992. Our team looks forward to serving you.

Our products and services:
- Bus tickets: $66.59 and up
- Coach travel fares, typical order $117.71

Customer reviews (from our site):
"Second order with them for bus tickets. No problems either time." - J. E., Testville
"Clear about what bus tickets would cost before we paid." - B. G.

Frequently asked questions:
Do you offer gift vouchers? Yes, in any amount.
Do you deliver? Yes, locally. Ask us about anything further out.
What payment methods do you accept? All major cards and bank transfer.
Can I get a quote first? Yes, send us the details and we will come back within one working day.

Follow us for seasonal offers.
Questions? Call us at (512) 555-0146 or email info@coachlinestestville.example.

=== Document 3 of 3: Sample transaction descriptors, March 8, 2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                            | Amount | Entry   
-----------+---------------------------------------+--------+---------
2026-02-09 | COACH LINES TESTVILLE 512-555-0146 TX | 6.78   | CNP-ECOM
2026-02-09 | COACH LINES TESTVILLE 512-555-0146 TX | 72.15  | CNP-ECOM
2026-02-17 | COACH LINES TESTVILLE 512-555-0146 TX | 39.46  | CNP-ECOM
2026-02-18 | COACH LINES TESTVILLE 512-555-0146 TX | 183.38 | CNP-ECOM
```

Gold: `{"code": ["4131"]}`

## a-code-r3val-0266 (settlement_break, layout screen, noise mixed_date_formats, out_of_order)

```text
=== Document 1 of 4: Settlement instruction summary, July 21, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE.................. INS74406801
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Sampleton Brokers
SETTLEMENT TYPE................ DVP
ISIN........................... ZZKLZ8HRKNL4
SECURITY....................... MOCKRIDGE INDUSTRIAL 1.75% 2036
QUANTITY....................... 16,545,000 FAMT
SETTLEMENT AMOUNT.............. 15,581,618.13
CURRENCY....................... USD
INTENDED SETTLEMENT DATE....... July 22, 2026
SAFEKEEPING ACCOUNT............ 68453606
COUNTERPARTY RECEIVING AGENT... DDGKZZS4
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
OUR CUSTODIAN.................. Sub-custodian Example

=== Document 2 of 4: sese.024-style status advice, July 21, 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5384181609</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-21T22:59:55Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS74406801</AcctOwnrTxId><AcctSvcrTxId>GC5384181609</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn><Rsn><Cd><Cd>DDAT</Cd></Cd><AddtlRsnInf>ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR</AddtlRsnInf></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZKLZ8HRKNL4</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16545000</FaceAmt></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">15581618.13</Amt></SttlmAmt>
   <SttlmDt>2026-07-22</SttlmDt>
   <SfkpgAcct>68453606</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>DDGKZZS4</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, July 21, 2026, Sub-custodian Example via SWIFT ===
RCVD 2026-07-21 23:14:50 INPUT QUEUE CUSTODY-IN
{1:F01VBCNZZK1XXXX0000000000}{2:O548MZUAZZF3XXXXN}{4:
:16R:GENL
:20C::SEME//GC8834721036
:23G:INST
:98C::PREP//20260721231434
:16R:LINK
:20C::RELA//INS74406801
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//SAFE
:16S:REAS
:16R:REAS
:24B::NMAT//DDAT
:70D::REAS//ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZKLZ8HRKNL4
:36B::SETT//FAMT/16545000,
:98A::SETT//20260722
:16S:SETTRAN
-}

=== Document 4 of 4: sese.024-style status advice, 2026-07-21, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC1999121572</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-21T22:16:36Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS74406801</AcctOwnrTxId><AcctSvcrTxId>GC1999121572</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>SAFE</Cd></Cd></Rsn><Rsn><Cd><Cd>DDAT</Cd></Cd><AddtlRsnInf>ISD ON YOUR INSTRUCTION DOES NOT FOLLOW THE MARKET SETTLEMENT CYCLE, CHECK YOUR CALENDAR</AddtlRsnInf></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZKLZ8HRKNL4</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16545000</FaceAmt></SttlmQty>
   <SttlmDt>2026-07-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-SSI-04", "SBR-STA-04"]}`

## a-code-r3val-0236 (settlement_break, layout kv, noise none)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-09-07, Settlement system export ===
Our reference: STL68041702
Instruction status: SENT
Executing broker: Sampleton Brokers
Settlement type: DELIVER AGAINST PAYMENT - DVP
ISIN: ZZQFYYUPFIO7
Security: MOCKRIDGE INDUSTRIAL ORD SHS
Quantity: 38600 UNITS
Settlement amount: 12,976,934.00
Currency: EUR
Trade date: 7 Sep 2026
Intended settlement date: 9 Sep 2026
Safekeeping account: SK94928941
Counterparty receiving agent: BCAMZZC0001
Place of settlement (PSET): CSDEZZD2

=== Document 2 of 5: sese.024-style status advice, 2026-09-07, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3148060584</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-07T17:39:19Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL68041702</AcctOwnrTxId><AcctSvcrTxId>GC3148060584</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQFYYUPFIO7</ISIN></FinInstrmId>
   <SttlmQty><Unit>38600</Unit></SttlmQty>
   <SttlmDt>2026-09-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 5: sese.024-style status advice, 2026-09-07, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC3865471203</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-07T21:09:33Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL68041702</AcctOwnrTxId><AcctSvcrTxId>GC3865471203</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>TRADE AMENDED BY FRONT OFFICE, INSTRUCTION NOT UPDATED</AddtlRsnInf></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZQFYYUPFIO7</ISIN></FinInstrmId>
   <SttlmQty><Unit>38600</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">12976934.00</Amt></SttlmAmt>
   <TradDt>2026-09-07</TradDt>
   <SttlmDt>2026-09-09</SttlmDt>
   <SfkpgAcct>SK94928941</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZD2</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>BCAMZZC0001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: MT548-style status advice, 2026-09-08, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-09-08 01:15:11 UTC
{1:F01SLEHZZG7XXXX0000000000}{2:O548YZSCZZP2XXXXN}{4:
:16R:GENL
:20C::SEME//GC7203970421
:23G:INST
:16R:LINK
:20C::RELA//STL68041702
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//TRADE AMENDED BY FRONT OFFICE, INSTRUCTION NOT UPDATED
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQFYYUPFIO7
:36B::SETT//UNIT/38600,
:98A::SETT//20260909
:16S:SETTRAN
-}

=== Document 5 of 5: sese.024-style status advice, 2026-09-08, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC1570461100</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-08T07:24:51Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL68041702</AcctOwnrTxId><AcctSvcrTxId>GC1570461100</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>TRADE AMENDED BY FRONT OFFICE, INSTRUCTION NOT UPDATED</AddtlRsnInf></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQFYYUPFIO7</ISIN></FinInstrmId>
   <SttlmQty><Unit>38600</Unit></SttlmQty>
   <SttlmDt>2026-09-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-OPS-05"]}`

## a-code-r3train-0785 (dispute, layout statement_first/trans_post, noise forwarded, mixed_date_formats, ocr, wrapped_table)

```text
=== Document 1 of 5: Statement extract, 04/21/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Femi Mockford
Card number: XXXX-XXXX-XXXX-6573
Closing date: 04/21/2026
Statement period: 03/21/2026 to 04/21/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
03/22/2026 | 03/24/2026 | FIELDSTONE MARKET TESTVILLE  | 195.89      
           |            | TX                           |             
03/22/2026 | 03/24/2026 | SQ *CEDAR AND PINE           | 346.25      
           |            | OUTFITTERS #7381 TX          |             
03/24/2026 | 03/24/2026 | CLOUDNEST STORAGE PLAN       | 11.47       
           |            | TESTVILLE TX                 |             
03/23/2026 | 03/25/2026 | HEARTH AND HARVEST FOODS     | 107.75      
           |            | TESTVILLE TX                 |             
03/24/2026 | 03/25/2026 | PRAIRIE GAS AND TESTVILLE TX | 92.00       
03/25/2026 | 03/26/2026 | CEDARLINE STREAMING          | 29.42       
           |            | 555-0104 TX                  |             
03/26/2026 | 03/27/2026 | QUILLMARK OFFICE SUPPLY      | 52.43       
           |            | TESTVILLE TX                 |             
03/27/2026 | 03/28/2026 | FIELDSTONE MARKET TESTVILLE  | 69.71       
           |            | TX                           |             
03/31/2026 | 03/31/2026 | ORCHARD TABLE CAFE           | 197.87      
           |            | TESTVILLE TX                 |             
03/30/2026 | 04/01/2026 | JUNIPER NOODLE BAR           | 34.10       
           |            | TESTVILLE TX                 |             
03/31/2026 | 04/01/2026 | PRAIRIE GAS AND TESTVILLE TX | 97.33       
04/01/2026 | 04/01/2026 | CORNER BASKET GROCERY        | 47.36       
           |            | TESTVILLE TX                 |             
04/01/2026 | 04/01/2026 | PAYPAL *PINECREST FITN       | 34.26       
           |            | pinecrest.example TX         |             
04/01/2026 | 04/01/2026 | SQ *HARBORVIEW BIS #1009 TX  | 93.78       
04/01/2026 | 04/02/2026 | MARLOW SHOE CO TESTVILLE TX  | 85.98       
04/01/2026 | 04/02/2026 | PAYPAL *PINECREST FITN       | 54.82       
           |            | pinecrest.example TX         |             
04/03/2026 | 04/03/2026 | MONTHLY MAINTENANCE FEE      | 4.21        
04/02/2026 | 04/04/2026 | FIELDSTONE MARKET TESTVILLE  | 53.24       
           |            | TX                           |             
04/02/2026 | 04/04/2026 | SQ *CEDAR AND PINE           | 289.08      
           |            | OUTFITTERS #7381 TX          |             
04/03/2026 | 04/04/2026 | CLOUDNEST STORAGE PLAN       | 22.04       
           |            | TESTVILLE TX                 |             
04/03/2026 | 04/05/2026 | PAYPAL *READWISE DIGITAL     | 72.78       
           |            | MAGAZINES TESTVILLE TX       |             
04/04/2026 | 04/05/2026 | CORNER BASKET GROCERY        | 20.41       
           |            | TESTVILLE TX                 |             
04/04/2026 | 04/05/2026 | CORNER BASKET GROCERY        | 130.41      
           |            | TESTVILLE TX                 |             
04/04/2026 | 04/06/2026 | PRAIRIE GAS AND TESTVILLE TX | 55.13       
04/07/2026 | 04/08/2026 | FERNHILL GARDEN CENTRE       | 427.75      
           |            | TESTVILLE TX                 |             
04/07/2026 | 04/08/2026 | SQ *LANTERN STREET DINER     | 144.02      
           |            | TESTVILLE TX                 |             
04/08/2026 | 04/08/2026 | TIDEWATER APPAREL #5842 TX   | 228.25      
04/08/2026 | 04/08/2026 | TST* COPPERLEAF GRILL #5778  | 41.92       
           |            | TX                           |             
04/07/2026 | 04/09/2026 | ROADMARK FUEL #6477 TX       | 100.71      
04/08/2026 | 04/09/2026 | ROADMARK FUEL #6477 TX       | 97.65       
04/08/2026 | 04/10/2026 | PAYPAL *PINECREST FITN       | 89.66       
           |            | pinecrest.example TX         |             
04/09/2026 | 04/11/2026 | PAYPAL *PINECREST FITN       | 46.61       
           |            | pinecrest.example TX         |             
04/10/2026 | 04/11/2026 | CLOUDNEST STORAGE PLAN       | 62.28       
           |            | TESTVILLE TX                 |             
04/11/2026 | 04/13/2026 | MARLOW SHOE CO TESTVILLE TX  | 376.83      
04/12/2026 | 04/13/2026 | SQ *LANTERN STREET DINER     | 73.28       
           |            | TESTVILLE TX                 |             
04/13/2026 | 04/13/2026 | ROADMARK FUEL #6477 TX       | 85.41       
04/13/2026 | 04/14/2026 | SQ *LANTERN STREET DINER     | 113.63      
           |            | TESTVILLE TX                 |             
04/13/2026 | 04/15/2026 | CORNER BASKET GROCERY        | 33.01       
           |            | TESTVILLE TX                 |             
04/13/2026 | 04/15/2026 | PAYPAL *READWISE DIGITAL     | 44.67       
           |            | MAGAZINES TESTVILLE TX       |             
04/15/2026 | 04/15/2026 | ORCHARD TABLE CAFE           | 163.04      
           |            | TESTVILLE TX                 |             
04/16/2026 | 04/17/2026 | PAYPAL *READWISE DIGITAL     | 67.62       
           |            | MAGAZINES TESTVILLE TX       |             
04/17/2026 | 04/17/2026 | PRAIRIE GAS AND TESTVILLE TX | 84.70       
04/17/2026 | 04/18/2026 | ROADMARK FUEL #6477 TX       | 36.36

=== Document 2 of 5: Branch visit note, 12 May 2026, Branch ===
BRANCH VISIT NOTE, 05/12/2026, banker Tomas K.
Customer Femi Mockford visited the branch and asked to dispute card transactions.
Customer says: I signed up for a free trial and it turned into a paid plan without my agreement: Cedarline Streaming for 29.42 USD.
Customer says: I never logged in after the first day.
Customer says: Nothing on the sign-up page said the trial would turn into a paid plan.
Account opened 14 Mar 2026. First deposit received 03/14/2026.
Case reference CS-2026447-564 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 3 of 5: Merchant reply, 2026-05-14, Cedarline Streaming ===
Forwarding for the case file.

---------- Forwarded message ----------
From: Femi Mockford <femi.mockford@example.org>
Date: 05/15/2026

> From: care@cedarline.example
> To: femi.mockford@example.org
> Date: 2026-05-14
> Subject: Your request
>
> Dear Femi Mockford,
>
> Thank you for contacting Cedarline Streaming customer care about your payment of USD 29.42 on March 25, 2026.
> We have reviewed your request and must decline it under our terms.
> Our records show the account was active and in use during the period charged.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-644752
>
> Kind regards,
> Cedarline Streaming Customer Care

=== Document 4 of 5: Order confirmation, 25 Mar 2026, Cardholder upload ===
[fax copy]
Cedarline Streaming
Date: 25 Mar 2026
Total: $29.42
Than.k you for your purchase

=== Document 5 of 5: Pending transactions screen, 2026-03-25, Mobile app ===
Pending transactions (screenshot)
2026-03-25  CEDARLINE STREAMING 555-0104 TX  19.42  PENDING
```

Gold: `{"code": ["DSP-GS-07"], "transaction_codes": ["DSP-GS-07"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-07", "regulation": "Card network rules", "reg_ref": ""}]}`
