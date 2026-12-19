# Review sample, round 3 (generator 1.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 1. Verdicts are in data/REVIEW.md.

## a-code-r3train-0231 (dispute, layout contacts_first/trans_post, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 3: Web dispute form, 04/03/2026, Cardholder ===
Submitted: 3 Apr 2026
Name: Kit Stubbington
Contact phone: (702) 555-0120
What happened: The item from Cedar & Pine Outfitters for 351.70 USD is not what was described: it is a different model and size from the listing. I paid in person with my card (chip and PIN). The listing clearly said a different model. This is on my debit card.
Anything else: Please let me know what else you need from me.

=== Document 2 of 3: Statement extract, 2026-04-11, Card system ===
Statement extract - Debit Mastercard
Cardholder: Kit Stubbington
Card number: XXXX-XXXX-XXXX-2716
Statement date: 2026-04-11
Statement period: 2026-03-12 to 2026-04-11
All amounts in USD.

Trans date | Post date  | Description                                    | Amount (USD)
-----------+------------+------------------------------------------------+-------------
2026-03-15 | 2026-03-16 | SQ *CLOUDNEST STORAGE PLAN STUBBSVILLE GA      | 59.39       
2026-03-16 | 2026-03-18 | PAYPAL *BRIGHTLOOM HOME GOODS STUBBSVILLE GA   | 31.47       
2026-03-20 | 2026-03-20 | CEDAR AND PINE OUTFITTERS STUBBSVILLE GA       | 351.70      
2026-03-22 | 2026-03-23 | READWISE DIGITAL MAGAZINES STUBBSVILLE GA      | 82.31       
2026-03-22 | 2026-03-23 | ROADMARK FUEL #8029 GA                         | 26.63       
2026-03-26 | 2026-03-26 | TST* KETTLEBELL ONLINE COACHING STUBBSVILLE GA | 26.72       
2026-03-26 | 2026-03-28 | LANTERN STREET DIN STUBBSVILLE GA              | 31.39       
2026-03-30 | 2026-04-01 | SP BRIGHTLOOM HOME G #2548 GA                  | 411.28      
2026-03-31 | 2026-04-02 | JUNIPER NOODLE BAR STUBBSVILLE GA              | 60.59       
2026-04-04 | 2026-04-05 | PINECREST FITN #9825 GA                        | 83.36       
2026-04-05 | 2026-04-05 | HEARTH AND HAR STUBBSVILLE GA                  | 168.32      
2026-04-06 | 2026-04-07 | TST* READWISE DIGITA STUBBSVILLE GA            | 38.34       
2026-04-08 | 2026-04-10 | ORCHARD TABLE CAFE STUBBSVILLE GA              | 196.51      
2026-04-08 | 2026-04-10 | PAYPAL *TIDEWATER APPA STUBBSVILLE GA          | 279.55

=== Document 3 of 3: Merchant reply, April 1, 2026, Cedar & Pine Outfitters ===
Fwd for review.

---------- Forwarded message ----------
From: Kit Stubbington <kit.stubbington@example.com>
Date: 2026-04-02

> From: care@cedar.example
> To: kit.stubbington@example.com
> Date: April 1, 2026
> Subject: Your request
>
> Dear Kit Stubbington,
>
> Thank you for contacting Cedar & Pine Outfitters customer care about your order.
> We have agreed to refund $351.70 to your card. Please allow 5 to 10 business days for it to appear.
> We value your custom and have passed your comments to the team concerned.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-794639
>
> Kind regards,
> Cedar & Pine Outfitters Customer Care
```

Gold: `{"code": ["DSP-GS-03"], "transaction_codes": ["DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-2206 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Chat transcript, 2026-08-01, Contact centre ===
Chat session started 01/08/2026 08:13
[08:01] Agent (Marcus): Hi, thanks for contacting us. How can I help today?
[08:02] Jory: Hi, I need to dispute something on my card.
[08:02] Agent (Marcus): I can help with that. Can you confirm your full name and the first line of your address?
[08:03] Jory: Jory Specimen, 111 Specimen Place.
[08:03] Agent (Marcus): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[08:03] Jory: I see a purchase at Prairie Gas & Go for £31.55 that I did not make. My card never left my possession; I think it was copied at a card reader.
[08:04] Jory: I paid at the counter, card present.
[08:05] Jory: The card has been in my wallet the whole time.
[08:08] Agent (Marcus): Okay, I am adding that to the case.
[08:09] Jory: I was nowhere near that store that day; I was at work.
[08:10] Agent (Marcus): Understood. Anything else on this?
[08:11] Jory: This is on my credit card.
[08:12] Agent (Marcus): Understood. Anything else on this?
[08:13] Jory: I would appreciate it if someone could look into this quickly.
[08:16] Agent (Marcus): Sorry to hear that. Go on.
[08:17] Jory: I keep my receipts, so I can send anything you need.
[08:18] Agent (Marcus): Sorry to hear that. Go on.
[08:19] Agent (Marcus): I can see the account. Account opened 2026-07-13. First deposit received 2026-07-15.
[08:21] Agent (Marcus): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 5: Web dispute form, 2026-08-13, Cardholder ===
Submitted: 2026-08-13
Name: Jory Specimen
Contact phone: 07700 900785
What happened: I am writing again about the charges I reported. Following up as promised.
Anything else: This has caused me a lot of stress and I would like it resolved.

=== Document 3 of 5: Statement extract, 29/07/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Jory Specimen
Card number: XXXX-XXXX-XXXX-1395
Statement date: 29/07/2026
Statement period: 30/06/2026 to 29/07/2026
All amounts in GBP.

Posted     | Trans      | Reference  | Description                                    | Amount (GBP)
-----------+------------+------------+------------------------------------------------+-------------
01/07/2026 | 01/07/2026 | 2798852303 | HEARTH AND HARVEST FOODS TESTBURY GB           | 56.88       
09/07/2026 | 09/07/2026 | 2094190794 | PAYPAL *READWISE DIGITAL MAGAZINES TESTBURY GB | 77.47       
10/07/2026 | 09/07/2026 | 5279295633 | TIDEWATER APPAREL #563 GB                      | 73.76       
10/07/2026 | 10/07/2026 | 4302188823 | SQ *ROADMARK FUEL #5793 GB                     | 94.14       
12/07/2026 | 11/07/2026 | 7860563124 | FIELDSTONE MARKET TESTBURY GB                  | 208.57      
14/07/2026 | 14/07/2026 | 4632103109 | PAYMENT - THANK YOU                            | 974.31 CR   
15/07/2026 | 14/07/2026 | 4064177437 | TST* PRAIRIE GAS AND GO TESTBURY GB            | 29.80       
15/07/2026 | 15/07/2026 | 5746484860 | SQ *KETTLEBELL ONLINE COACHING TESTBURY GB     | 15.68       
17/07/2026 | 16/07/2026 | 2576613135 | CORNER BASKET GR TESTBURY GB                   | 217.70      
17/07/2026 | 16/07/2026 | 7518842623 | SP FIELDSTONE MARKET #2087 GB                  | 214.45      
18/07/2026 | 16/07/2026 | 7627471739 | BRIGHTLOOM HOM TESTBURY GB                     | 80.52       
18/07/2026 | 18/07/2026 | 6679112422 | SQ *TIDEWATER APPAREL TESTBURY GB              | 441.78      
23/07/2026 | 21/07/2026 | 1602113056 | PRAIRIE GAS AND GO TESTBURY GB                 | 28.94       
23/07/2026 | 22/07/2026 | 7152004561 | SP PRAIRIE GAS AND GO TESTBURY GB              | 31.55       
25/07/2026 | 23/07/2026 | 2713925860 | PAYPAL *ROADMARK FUEL TESTBURY GB              | 88.88       
25/07/2026 | 25/07/2026 | 4488249603 | SP SALTGRASS KITCH TESTBURY GB                 | 30.94       
26/07/2026 | 24/07/2026 | 5392894505 | COPPERLEAF GRILL TESTBURY GB                   | 178.82      
26/07/2026 | 26/07/2026 | 2479541165 | TST* TIDEWATER APPA TESTBURY GB                | 70.23       
27/07/2026 | 25/07/2026 | 4199393606 | PAYPAL *CEDARLINE STREAMING TESTBURY GB        | 75.78

=== Document 4 of 5: Merchant reply, 2026-07-24, Prairie Gas & Go ===
From: care@prairie.example
To: jory.specimen@example.com
Date: 2026-07-24
Subject: Your request

Dear Jory Specimen,

Thank you for contacting Prairie Gas & Go customer care about your order.
We have agreed to refund £6.31 to your card. Please allow 5 to 10 business days for it to appear.
We value your custom and have passed your comments to the team concerned.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-448212

Kind regards,
Prairie Gas & Go Customer Care

=== Document 5 of 5: Merchant reply, 2026-07-30, Prairie Gas & Go ===
From: care@prairie.example
To: jory.specimen@example.com
Date: 2026-07-30
Subject: Your request

Dear Jory Specimen,

Thank you for contacting Prairie Gas & Go customer care about your order.
This email replaces our message of 24 Jul 2026.
We have agreed to refund 31.55 GBP to your card. Please allow 5 to 10 business days for it to appear.
We value your custom and have passed your comments to the team concerned.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-112591

Kind regards,
Prairie Gas & Go Customer Care
```

Gold: `{"code": ["DSP-FR-03"], "transaction_codes": ["DSP-FR-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-03", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-2062 (settlement_break, layout table, noise mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, January 28, 2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | STL52728112
Instruction status           | LIVE
Executing broker             | Sampleton Brokers
Settlement type              | DELIVER AGAINST PAYMENT - DVP
ISIN                         | ZZYHR0CNZ8V4
Security                     | PROXLEY FOODS COM
Quantity                     | 148476 UNITS
Settlement amount            | 22,005,627.96
Currency                     | USD
Trade date                   | January 28, 2026
Intended settlement date     | January 29, 2026
Safekeeping account          | SK73433304
Counterparty receiving agent | RGELZZX0
Place of settlement (PSET)   | CSDUZZN1
Our custodian                | Custodian Bank Example

=== Document 2 of 5: MT548-style status advice, January 28, 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-01-28 17:26:23 (local)
{1:F01MMIWZZM9XXXX0000000000}{2:O548JJGZZZN5XXXXN}{4:
:16R:GENL
:20C::SEME//CST4823200001
:23G:INST
:16R:LINK
:20C::RELA//STL52728112
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZYHR0CNZ8V4
PROXLEY FOODS COM
:36B::SETT//UNIT/148476,
:19A::SETT//USD22005627,96
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260129
:98A::TRAD//20260128
:16R:SETPRTY
:95P::REAG//RGELZZX0
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK73433304
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 5: MT548-style status advice, January 28, 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-01-28 22:13:58 (local)
{1:F01MMIWZZM9XXXX0000000000}{2:O548JJGZZZN5XXXXN}{4:
:16R:GENL
:20C::SEME//S1001858932
:23G:INST
:98C::PREP//20260128221252
:16R:LINK
:20C::RELA//STL52728112
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DEPT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZYHR0CNZ8V4
PROXLEY FOODS COM
:36B::SETT//UNIT/148476,
:19A::SETT//USD22005627,96
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260129
:98A::TRAD//20260128
:16R:SETPRTY
:95P::REAG//RGELZZX0
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK73433304
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 5: sese.024-style status advice, 2026-01-29, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC7504023992</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-29T00:46:51Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL52728112</AcctOwnrTxId><AcctSvcrTxId>GC7504023992</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDAT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZYHR0CNZ8V4</ISIN></FinInstrmId>
   <SttlmQty><Unit>148476</Unit></SttlmQty>
   <SttlmDt>2026-01-29</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: MT548-style status advice, 01/29/2026, Custodian Bank Example via SWIFT ===
RCVD 2026-01-29 07:18:07 INPUT QUEUE CUSTODY-IN
{1:F01MMIWZZM9XXXX0000000000}{2:O548JJGZZZN5XXXXN}{4:
:16R:GENL
:20C::SEME//CST4022492425
:23G:INST
:16R:LINK
:20C::RELA//STL52728112
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DMON
:16S:REAS
:16R:REAS
:24B::NMAT//NARR
:70D::REAS//TRADE AMENDED BY FRONT OFFICE, INSTRUCTION NOT UPDATED
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZYHR0CNZ8V4
:36B::SETT//UNIT/148476,
:98A::SETT//20260129
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-TDM-02", "SBR-OPS-05"]}`

## a-code-r3train-1777 (mcc, layout three_docs, noise agent_suggested_code, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 06/06/2026, Underwriting queue ===
Legal name: Draftwell Holdings LLC
Doing business as (DBA): Phone Shop by Stubbington GROUP
Business address: 3996 Dummy Terrace, Fixture City, AZ
Ownership type: S corporation
Years in business: 34
Principal: Zora Draftwell
Phone: (415) 555-0130
Email: info@phoneshopbystubbingtongroup.example
Description of business: Mobile phones and handsets.
Average ticket: $481.72
Projected annual card volume: $1,744,000
Sales channels: card present 60%, card not present 40%
MCC suggested by sales agent (not verified): 4821

Underwriter notes:
- Average delivery time quoted to customers is under two weeks.

=== Document 2 of 3: Website excerpt, 06/04/2026, www.phoneshopbystubbingtongroup.example ===
Welcome to Phone Shop by Stubbington GROUP. We are family-run and have been part of Fixture City since 1992.

Our products and services:
- Telephone equipment (from $303.51)
- Mobile phones and handsets (from $29.73)
- Mobile Store range: ask in store or online
- Telecom Supplies: see our price list
- Phone Shop range: ask in store or online

We accept all major cards and contactless payments.
Opening hours: Mon-Fri 9:00-18:00, Sat 10:00-16:00.

=== Document 3 of 3: Sample transaction descriptors, 06/06/2026, Gateway export ===
Sample transactions from the prior processor statement:
Date       | Descriptor                                | Amount | Entry       
-----------+-------------------------------------------+--------+-------------
2026-04-27 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 137.39 | CHIP        
2026-04-29 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 934.37 | MOTO        
2026-05-01 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 31.49  | TOKEN-WALLET
2026-05-03 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 416.23 | CHIP        
2026-05-03 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 22.79  | CNP-ECOM    
2026-05-04 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 27.70  | CNP-ECOM    
2026-05-28 | PHONE SHOP BY STUBBINGTON FIXTURE CITY AZ | 31.94  | TOKEN-WALLET
```

Gold: `{"code": ["4812"]}`

## a-code-r3train-1972 (dispute, layout contacts_first/post_trans_ref, noise forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 6: Chat transcript, 10/21/2026, Contact centre ===
Chat session started October 21, 2026 13:04
[13:01] Agent (Tomas): Hi, thanks for contacting us. How can I help today?
[13:02] Cyrus: Hi, I need to dispute something on my card.
[13:02] Agent (Tomas): I can help with that. Can you confirm your full name and the first line of your address?
[13:03] Cyrus: Cyrus Ashgrove-Test, 7977 Test Court.
[13:03] Agent (Tomas): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[13:03] Cyrus: What I bought from Tidewater Apparel for $359.60 on August 25, 2026 arrived broken and does not work. I refused it and sent it back.
[13:05] Cyrus: it was an online order on their website.
[13:08] Cyrus: The box was crushed and the item will not switch on.
[13:10] Agent (Tomas): Okay, I am adding that to the case.
[13:11] Cyrus: I took photos before I sent it back.
[13:12] Cyrus: I already phoned you about this on 18 Oct 2026 but nothing has happened.
[13:15] Agent (Tomas): Sorry to hear that. Go on.
[13:16] Cyrus: I tried to sort this out myself first but I am getting nowhere.
[13:17] Agent (Tomas): Understood. Anything else on this?
[13:18] Cyrus: I have been a customer for years and this is the first time I have had to do this.
[13:21] Agent (Tomas): Okay, I am adding that to the case.
[13:23] Agent (Tomas): Your case reference is CS-2026007-659.
[13:25] Agent (Tomas): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 6: Secure app message, 11/02/2026, Cardholder ===
Secure message from Cyrus Ashgrove-Test via mobile app, 2 Nov 2026
Topic: Dispute a transaction

What I bought from Circuitry Outlet arrived broken and does not work. I refused it and sent it back. I paid at the till by tapping my card. The box was crushed and the item will not switch on. I took photos before I sent it back. I am following up on my earlier contact. I contacted Circuitry Outlet about the Circuitry Outlet charge and they never replied. This is on my credit card. I would appreciate it if someone could look into this quickly.

=== Document 3 of 6: Statement extract, 2026-09-10, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Cyrus Ashgrove-Test
Card number: XXXX-XXXX-XXXX-3743
Closing date: 2026-09-10
Statement period: 2026-08-10 to 2026-09-10
All amounts in USD.

Posted     | Trans      | Reference  | Description                               | Amount (USD)
-----------+------------+------------+-------------------------------------------+-------------
2026-08-15 | 2026-08-13 | 2644421273 | SQ *ORCHARD TABLE CAFE MOCKBURG PA        | 137.91      
2026-08-15 | 2026-08-13 | 5153081080 | TST* SALTGRASS KITCHEN #891 PA            | 150.53      
2026-08-15 | 2026-08-14 | 1131926736 | SQ *PRAIRIE GAS AND GO #8661 PA           | 89.38       
2026-08-15 | 2026-08-15 | 2088168772 | COPPERLEAF GRILL MOCKBURG PA              | 220.90      
2026-08-17 | 2026-08-16 | 6435381546 | CEDARLINE STREAMIN #9080 PA               | 64.65       
2026-08-17 | 2026-08-16 | 8025274057 | PAYPAL *TIDEWATER APPARE MOCKBURG PA      | 167.27      
2026-08-17 | 2026-08-17 | 1134280181 | FIELDSTONE MARK MOCKBURG PA               | 98.73       
2026-08-18 | 2026-08-18 | 5737888186 | PAYMENT - THANK YOU                       | 230.97 CR   
2026-08-19 | 2026-08-17 | 7493255954 | SQ *READWISE DIGITAL MOCKBURG PA          | 14.06       
2026-08-20 | 2026-08-19 | 4754473721 | CIRCUITRY OUTLET MOCKBURG PA              | 1,440.60    
2026-08-20 | 2026-08-20 | 8835990056 | SP CEDARLINE STREAMING #6049 PA           | 67.44       
2026-08-22 | 2026-08-21 | 3586904566 | SQ *LANTERN STREET DINER #4654 PA         | 50.01       
2026-08-25 | 2026-08-23 | 7927328307 | CORNER BASKET GROCERY MOCKBURG PA         | 105.67      
2026-08-25 | 2026-08-24 | 1217194495 | HEARTH AND HARVEST FOODS #8287 PA         | 136.59      
2026-08-26 | 2026-08-24 | 7251184340 | JUNIPER NOODLE BAR MOCKBURG PA            | 216.30      
2026-08-26 | 2026-08-24 | 7619556602 | PAYPAL *HEARTH AND HARV MOCKBURG PA       | 46.27       
2026-08-27 | 2026-08-25 | 6983846671 | SQ *QUILLMARK OFFICE #3771 PA             | 310.87      
2026-08-28 | 2026-08-25 | 4021491087 | TIDEWATER APPAREL 555-0136 PA             | 359.60      
2026-08-28 | 2026-08-26 | 5029068370 | TST* HEARTH AND HARVEST FOODS MOCKBURG PA | 134.76      
2026-08-29 | 2026-08-27 | 7992095617 | CEDARLINE STREAMING MOCKBURG PA           | 45.82       
2026-08-30 | 2026-08-28 | 7213165769 | SQ *COPPERLEAF GRILL MOCKBURG PA          | 154.42      
2026-08-30 | 2026-08-28 | 3341255927 | TST* PINECREST FITNESS CLUB MOCKBURG PA   | 54.35       
2026-09-02 | 2026-08-31 | 1356326866 | FIELDSTONE MARK MOCKBURG PA               | 208.66      
2026-09-03 | 2026-09-02 | 8625636930 | PAYPAL *COPPERLEAF GRILL MOCKBURG PA      | 80.63       
2026-09-06 | 2026-09-04 | 4196441056 | PAYPAL *PINECREST FITNESS CLUB #3404 PA   | 13.40       
2026-09-07 | 2026-09-05 | 2002843437 | PRAIRIE GAS AND GO MOCKBURG PA            | 89.79       
2026-09-07 | 2026-09-06 | 7950324841 | READWISE DIGITAL #5665 PA                 | 70.05

=== Document 4 of 6: Merchant reply, 10/26/2026, Tidewater Apparel ===
Fwd for review.

---------- Forwarded message ----------
From: Cyrus Ashgrove-Test <cyrus.ashgrovetest@example.net>
Date: October 27, 2026

> From: care@tidewater.example
> To: cyrus.ashgrovetest@example.net
> Date: 10/26/2026
> Subject: Your request
>
> Dear Cyrus Ashgrove-Test,
>
> Thank you for contacting Tidewater Apparel customer care about your order.
> We have reviewed your request and must decline it under our terms.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-311952
>
> Kind regards,
> Tidewater Apparel Customer Care

=== Document 5 of 6: Merchant reply, 1 Nov 2026, Tidewater Apparel ===
From: care@tidewater.example
To: cyrus.ashgrovetest@example.net
Date: 1 Nov 2026
Subject: Your request

Dear Cyrus Ashgrove-Test,

Thank you for contacting Tidewater Apparel customer care about your order.
This email replaces our message of 10/26/2026.
We have agreed to refund 359.60 USD to your card. Please allow 5 to 10 business days for it to appear.
We have reviewed the order history, the payment record and our notes from your previous contact.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-319256

Kind regards,
Tidewater Apparel Customer Care

=== Document 6 of 6: Bank acknowledgement letter, October 23, 2026, First Example Bank ===
Dear Cyrus Ashgrove-Test,

We have received your dispute and are looking into it.
Your case reference is CS-2026007-659.
We may contact the merchant and ask you for more information while we investigate.
Please keep any receipts, emails or other evidence about the transactions.
We will write to you again when we have finished our review.

Card Disputes Team, First Example Bank
```

Gold: `{"code": ["DSP-GS-05"], "transaction_codes": ["DSP-GS-05", "DSP-GS-05"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-05", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-09", "notice_timely": "yes", "acknowledge_by": "2026-11-17", "resolve_by": "2027-01-16"}, {"code": "DSP-GS-05", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-11-09", "notice_timely": "yes", "acknowledge_by": "2026-11-17", "resolve_by": "2027-01-16"}]}`

## a-code-r3train-0589 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 4: Letter, 09/01/2026, Cardholder ===
Gale Quillfeather
1356 Test Court
Mockburg PA 00033

September 1, 2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I paid Cedar & Pine Outfitters for $240.30 for an order that never arrived. Tracking has shown no update for weeks. The order number was ORD-941852 and delivery was promised within a week. The tracking page still says label created. I paid Circuitry Outlet for USD 104.91 on 13 Jun 2026 for an order that never arrived. Tracking has shown no update for weeks. The tracking page still says label created. The order number was ORD-609343 and delivery was promised within a week. I already phoned you about this on August 23, 2026 but nothing has happened. I asked Circuitry Outlet for my money back and they refused.

I tried to sort this out myself first but I am getting nowhere. My budget is tight this month, so this matters to me. If you need me to fill in a form, please send it to me.

Yours faithfully,
Gale Quillfeather

=== Document 2 of 4: Email, 09/08/2026, Cardholder ===
From: Gale Quillfeather <gquillfeather@example.org>
To: disputes@bank.example
Date: 8 Sep 2026
Subject: Dispute

Hello,

I paid Voltmere Tech for an order that never arrived. Tracking has shown no update for weeks. The tracking page still says label created. The order number was ORD-512807 and delivery was promised within a week. I emailed them twice asking where it was. I paid Northfield Electronics on 2026-06-03 for an order that never arrived. Tracking has shown no update for weeks. it was a card-not-present online payment. The tracking page still says label created. I emailed them twice asking where it was. The order number was ORD-194709 and delivery was promised within a week. This is my second time writing about this. I contacted Voltmere Tech about the Voltmere Tech charge and they never replied. This is on my debit card.

If you need me to fill in a form, please send it to me. I check my account every week and I am careful with my card.

Thanks,
Gale Quillfeather

=== Document 3 of 4: Statement extract, 06/26/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Gale Quillfeather
Card number: XXXX-XXXX-XXXX-3325
Closing date: 06/26/2026
Statement period: 05/28/2026 to 06/26/2026
All amounts in USD.

Trans date | Post date  | Description                                    | Amount (USD)
-----------+------------+------------------------------------------------+-------------
05/29/2026 | 06/01/2026 | VOLTMERE TECH voltmere.example PA              | 672.15      
05/31/2026 | 06/02/2026 | SALTGRASS KITCH #6377 PA                       | 106.52      
05/31/2026 | 06/02/2026 | TST* HEARTH AND HARVEST FOODS MOCKBURG PA      | 24.44       
06/01/2026 | 06/03/2026 | CLOUDNEST STORA MOCKBURG PA                    | 12.01       
06/02/2026 | 06/03/2026 | SALTGRASS KITC MOCKBURG PA                     | 212.65      
06/03/2026 | 06/04/2026 | CEDAR AND PINE OUTFITTERS 555-0158 PA          | 240.30      
06/03/2026 | 06/05/2026 | PAYPAL *NORTHFIELD ELECTR MOCKBURG PA          | 1,277.67    
06/04/2026 | 06/06/2026 | SQ *PRAIRIE GAS AND G #4442 PA                 | 54.82       
06/07/2026 | 06/07/2026 | PRAIRIE GAS AND GO #9893 PA                    | 60.71       
06/07/2026 | 06/09/2026 | KETTLEBELL ONLINE COACHING MOCKBURG PA         | 49.66       
06/08/2026 | 06/09/2026 | PAYPAL *SALTGRASS KITCHEN MOCKBURG PA          | 186.49      
06/08/2026 | 06/09/2026 | SP ROADMARK FUEL #5459 PA                      | 51.49       
06/09/2026 | 06/09/2026 | HEARTH AND HARVEST FOODS MOCKBURG PA           | 199.62      
06/08/2026 | 06/10/2026 | PAYPAL *CLOUDNEST STORAG #5657 PA              | 83.24       
06/10/2026 | 06/10/2026 | SQ *CEDARLINE STRE MOCKBURG PA                 | 78.68       
06/10/2026 | 06/10/2026 | TST* HEARTH AND HARVEST FOODS MOCKBURG PA      | 76.31       
06/10/2026 | 06/11/2026 | ROADMARK FUEL MOCKBURG PA                      | 36.17       
06/11/2026 | 06/12/2026 | TST* CLOUDNEST STORAGE PLAN MOCKBURG PA        | 53.29       
06/12/2026 | 06/13/2026 | CLOUDNEST STORAGE PLAN #2760 PA                | 59.45       
06/15/2026 | 06/15/2026 | SQ *HEARTH AND HARVEST FOODS MOCKBURG PA       | 50.89       
06/13/2026 | 06/16/2026 | SP CIRCUITRY OUTLET MOCKBURG PA                | 104.91      
06/14/2026 | 06/16/2026 | SP QUILLMARK OFFIC MOCKBURG PA                 | 268.67      
06/17/2026 | 06/17/2026 | SQ *MARLOW SHOE CO MOCKBURG PA                 | 210.34      
06/17/2026 | 06/17/2026 | TST* ORCHARD TABLE CAFE MOCKBURG PA            | 18.17       
06/18/2026 | 06/19/2026 | PAYPAL *CORNER BASKET MOCKBURG PA              | 107.03      
06/20/2026 | 06/20/2026 | ROADMARK FUEL MOCKBURG PA                      | 54.40       
06/20/2026 | 06/21/2026 | PAYPAL *BRIGHTLOOM HOM MOCKBURG PA             | 156.39      
06/22/2026 | 06/22/2026 | SQ *SALTGRASS KITCHEN MOCKBURG PA              | 113.11      
06/22/2026 | 06/23/2026 | SP ROADMARK FUEL MOCKBURG PA                   | 55.83       
06/23/2026 | 06/23/2026 | PAYPAL *KETTLEBELL ONLINE COACHING MOCKBURG PA | 48.23       
06/24/2026 | 06/24/2026 | COPPERLEAF GRILL MOCKBURG PA                   | 64.13       
06/24/2026 | 06/24/2026 | SP COPPERLEAF GRILL MOCKBURG PA                | 32.86       
06/24/2026 | 06/24/2026 | TIDEWATER APPAREL MOCKBURG PA                  | 25.56       
06/23/2026 | 06/25/2026 | TST* MARLOW SHOE CO MOCKBURG PA                | 428.67

=== Document 4 of 4: Receipt, 29 May 2026, Attachment ===
Voltmere Tech
Date: 29 May 2026
Total: USD 672.15
Entry mode: Online
Thank you for your purchase
```

Gold: `{"code": ["DSP-GS-01"], "transaction_codes": ["DSP-GS-01", "DSP-GS-01", "DSP-GS-01", "DSP-GS-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-01", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-1333 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Email, 2026-08-16, Cardholder ===
From: Wren Fakenham-Lowe <wfakenhamlowe@example.org>
To: disputes@bank.example
Date: 16 Aug 2026
Subject: Disputed charges

Hello,

I cancelled my Readwise Digital Magazines subscription, but they charged me again for 63.58 USD. I ordered it online. I cancelled through their website and got a confirmation email. The cancellation took effect before this charge. I asked Readwise Digital Magazines for my money back and they refused.

I tried to sort this out myself first but I am getting nowhere. Please let me know what else you need from me. I am travelling for work next week but can be reached by email. I have checked with everyone in my household and nobody else uses this card. I keep my receipts, so I can send anything you need.

Thanks,
Wren Fakenham-Lowe

=== Document 2 of 3: Transaction history export, 2026-06-30, Card system ===
Online transaction history (export) - Visa Platinum Credit Card
Cardholder: Wren Fakenham-Lowe
Card number: XXXX-XXXX-XXXX-1816
Showing transactions 2026-05-20 to 2026-06-19. Printed 2026-06-30.
All amounts in USD.

Posted     | Description                  | Amount (USD)
-----------+------------------------------+-------------
2026-05-22 | PAYPAL *LANTERN STREET       | 99.16       
           | SYNTHFIELD IL                |             
2026-05-23 | CEDARLINE STREAMING          | 46.29       
           | SYNTHFIELD IL                |             
2026-05-23 | TST* PRAIRIE GAS AND G       | 25.44       
           | SYNTHFIELD IL                |             
2026-05-24 | SP FIELDSTONE MARKET         | 58.76       
           | SYNTHFIELD IL                |             
2026-05-25 | CEDARLINE STREA SYNTHFIELD   | 25.63       
           | IL                           |             
2026-05-25 | ORCHARD TABLE CA #4024 IL    | 103.84      
2026-05-25 | TIDEWATER APPAREL            | 55.08       
           | SYNTHFIELD IL                |             
2026-05-26 | CORNER BASKET GROC #9256 IL  | 99.58       
2026-05-26 | READWISE DIGITAL MAGAZINES   | 63.58       
           | SYNTHFIELD IL                |             
2026-05-27 | TST* FIELDSTONE MARKET       | 174.80      
           | SYNTHFIELD IL                |             
2026-05-28 | CEDARLINE STREAM #4798 IL    | 52.61       
2026-05-29 | SQ *CEDARLINE STREAMING      | 39.08       
           | SYNTHFIELD IL                |             
2026-05-29 | SP COPPERLEAF GRILL #2717 IL | 212.26      
2026-05-29 | SP ROADMARK FUEL #3523 IL    | 56.54       
2026-05-30 | QUILLMARK OFFICE SUPPLY      | 78.54       
           | SYNTHFIELD IL                |             
2026-05-31 | FIELDSTONE MARKET            | 201.31      
           | SYNTHFIELD IL                |             
2026-05-31 | COPPERLEAF GRILL SYNTHFIELD  | 44.22       
           | IL                           |             
2026-05-31 | PAYPAL *JUNIPER NOODLE BAR   | 177.38      
           | #322 IL                      |             
2026-06-01 | SP CORNER BASKET GROCERY     | 25.71       
           | #3672 IL                     |             
2026-06-02 | CORNER BASKET GRO #7590 IL   | 167.27      
2026-06-02 | SP HARBORVIEW BISTRO         | 187.92      
           | SYNTHFIELD IL                |             
2026-06-03 | TST* CORNER BASKET GROCERY   | 171.35      
           | SYNTHFIELD IL                |             
2026-06-03 | HEARTH AND HARVEST FOODS     | 132.83      
           | SYNTHFIELD IL                |             
2026-06-04 | SP READWISE DIGITAL          | 18.69       
           | SYNTHFIELD IL                |             
2026-06-05 | TST* PINECREST FITNESS CLUB  | 24.24       
           | SYNTHFIELD IL                |             
2026-06-05 | SQ *COPPERLEAF GRILL #5402   | 140.07      
           | IL                           |             
2026-06-06 | SP CORNER BASKET G #4258 IL  | 108.98      
2026-06-07 | PAYMENT - THANK YOU          | 1,119.44 CR 
2026-06-08 | FIELDSTONE MARKET            | 127.71      
           | SYNTHFIELD IL                |             
2026-06-09 | PAYPAL *CEDAR AND PINE       | 73.69       
           | OUTFITTERS SYNTHFIELD IL     |             
2026-06-09 | TST* CLOUDNEST STORAGE PLAN  | 39.66       
           | SYNTHFIELD IL                |             
2026-06-11 | PAYPAL *PRAIRIE GAS AND GO   | 87.87       
           | SYNTHFIELD IL                |             
2026-06-12 | PAYPAL *CLOUDNEST STORAGE    | 49.30       
           | PLAN SYNTHFIELD IL           |             
2026-06-15 | TST* QUILLMARK OFFICE        | 407.36      
           | SUPPLY SYNTHFIELD IL         |             
2026-06-16 | QUILLMARK OFFICE SUPPLY      | 68.83       
           | SYNTHFIELD IL                |             
2026-06-17 | PAYPAL *TIDEWATER APPAREL    | 417.08      
           | SYNTHFIELD IL                |             
2026-06-18 | TST* READWISE DIGITAL        | 24.99       
           | SYNTHFIELD IL                |

=== Document 3 of 3: Merchant reply, 08/19/2026, Readwise Digital Magazines ===
From: care@readwise.example
To: wfakenhamlowe@example.org
Date: 08/19/2026
Subject: Your request

Dear Wren Fakenham-Lowe,

Thank you for contacting Readwise Digital Magazines customer care about your order.
We have agreed to refund $31.79 to your card. Please allow 5 to 10 business days for it to appear.
Our records show the order was processed in line with the terms you accepted at checkout.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-169981

Kind regards,
Readwise Digital Magazines Customer Care
```

Gold: `{"code": ["DSP-GS-06"], "transaction_codes": ["DSP-GS-06"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-06", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "acknowledge_by": "2026-09-15", "resolve_by": "2026-11-14"}]}`

## a-code-r3train-0220 (mcc, layout three_docs, noise processing_history, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 2026-01-18, Partner referral file ===
Legal name: Draftwell Holdings LLC
Doing business as (DBA): Nullberg & Fictor Getaway Planners
Business address: 2248 Sample Lane, Fixture City, AZ
Ownership type: LLC
Years in business: 17
Principal: Rhea Draftwell
Phone: (617) 555-0127
Email: info@nullbergfictorgetawayplanners.example
Description of business: Vacation package bookings, plus organized tours abroad.
Average ticket: $420.28
Projected annual card volume: $1,778,000
Sales channels: card present 100%, card not present 0%

Prior processing history (from statements on file):
Month    | Sales count | Volume      | Chargebacks | Refunds
---------+-------------+-------------+-------------+--------
Jul 2025 | 236         | $102,580.19 | 1           | 1      
Aug 2025 | 411         | $178,706.46 | 0           | 1      
Sep 2025 | 371         | $144,031.96 | 0           | 1      
Oct 2025 | 453         | $210,019.65 | 2           | 9      
Nov 2025 | 387         | $162,825.93 | 1           | 1      
Dec 2025 | 454         | $191,572.77 | 0           | 0      

Underwriter notes:
- Site inspection completed; premises consistent with the description.
- Business banking account verified against a voided check.

=== Document 2 of 3: Website excerpt, 2025-12-29, www.nullbergfictorgetawayplanners.example ===
Founded in 2009, Nullberg & Fictor Getaway Planners is an independent business based in Fixture City, AZ.

Our products and services:
- Popular: organized tours abroad
- Vacation package bookings (from $168.15)
- Seasonal holiday tours offers
- Getaway Planners: see our price list

Customer reviews (from our site):
"Second time we have used them. No complaints." - M. T.
"Friendly team and fair prices." - A. R., Fixture City
"Quick, clear and they explained the options." - J. P., Fixture City
"Would use again." - D. K.

Free parking at the rear of the building.
Appointments recommended; walk-ins welcome when we can fit you in.

=== Document 3 of 3: Sample transaction descriptors, 2026-01-18, Gateway export ===
Test and sample authorizations:
Date       | Descriptor                                | Amount   | Entry
-----------+-------------------------------------------+----------+------
2025-11-21 | NULLBERG & FICTOR GETAWAY FIXTURE CITY AZ | 180.57   | CTLS 
2025-11-28 | NULLBERG & FICTOR GETAWAY FIXTURE CITY AZ | 1,592.93 | CHIP 
2025-11-28 | NULLBERG & FICTOR GETAWAY FIXTURE CITY AZ | 1,279.14 | CTLS 
2025-12-01 | NULLBERG & FICTOR GETAWAY FIXTURE CITY AZ | 1,492.52 | CTLS 
2025-12-09 | NULLBERG & FICTOR GETAWAY FIXTURE CITY AZ | 4,084.94 | CHIP 
2025-12-10 | NULLBERG & FICTOR GETAWAY FIXTURE CITY AZ | 2,196.31 | CHIP
```

Gold: `{"code": ["4723"]}`

## a-code-r3train-1759 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 3: Email, 2026-04-09, Cardholder ===
From: Pia Dummer <pia37@example.net>
To: disputes@bank.example
Date: 9 Apr 2026
Subject: Please help - wrong charges

Hello,

I was charged twice by Juniper Noodle Bar for USD 89.90 on 01/12/2026. I only made one purchase, so the second charge is the wrong one. I think the terminal processed the payment twice. Both charges are for exactly the same amount. What I bought from Brightloom Home Goods for USD 334.55 arrived broken and does not work. I refused it and sent it back. it was an online order on their website. I took photos before I sent it back. The box was crushed and the item will not switch on. I contacted Juniper Noodle Bar about the Juniper Noodle Bar charge and they never replied. I contacted Brightloom Home Goods about the Brightloom Home Goods charge and they never replied.

This has caused me a lot of stress and I would like it resolved. I have been a customer for years and this is the first time I have had to do this. Honestly I am frustrated, because I only noticed this when I was going through my statement.

Thanks,
Pia Dummer

=== Document 2 of 3: Statement extract, 2026-02-07, Card system ===
Statement extract - Debit Mastercard
Cardholder: Pia Dummer
Card number: XXXX-XXXX-XXXX-6032
Statement date: 2026-02-07
Statement period: 2026-01-08 to 2026-02-07
All amounts in USD.

Trans date | Post date  | Description                                      | Amount (USD)
-----------+------------+--------------------------------------------------+-------------
2026-01-11 | 2026-01-11 | SP TIDEWATER APPAREL #2365 MN                    | 360.66      
2026-01-11 | 2026-01-12 | KETTLEBELL ONLINE COACHING DEMO FALLS MN         | 58.80       
2026-01-12 | 2026-01-12 | SP JUNIPER NOODLE juniper.example MN             | 89.90       
2026-01-12 | 2026-01-13 | SP JUNIPER NOODLE juniper.example MN             | 89.90       
2026-01-13 | 2026-01-14 | SQ *BRIGHTLOOM HOME G DEMO FALLS MN              | 334.55      
2026-01-15 | 2026-01-15 | SQ *FIELDSTONE MARKET #1248 MN                   | 186.93      
2026-01-15 | 2026-01-15 | SQ *PRAIRIE GAS AND GO DEMO FALLS MN             | 87.68       
2026-01-15 | 2026-01-15 | SQ *SALTGRASS KITCHEN #8839 MN                   | 217.55      
2026-01-22 | 2026-01-22 | PAYPAL *KETTLEBELL ONLINE COACHING DEMO FALLS MN | 80.16       
2026-01-22 | 2026-01-22 | SQ *KETTLEBELL ONLIN DEMO FALLS MN               | 34.27       
2026-01-23 | 2026-01-25 | SQ *PRAIRIE GAS AND GO #4685 MN                  | 91.81       
2026-01-23 | 2026-01-25 | TST* KETTLEBELL ONLINE DEMO FALLS MN             | 59.94       
2026-01-24 | 2026-01-25 | TST* COPPERLEAF GRILL DEMO FALLS MN              | 206.61      
2026-01-26 | 2026-01-27 | SQ *COPPERLEAF GRILL #7643 MN                    | 31.34       
2026-01-27 | 2026-01-27 | PRAIRIE GAS AND GO DEMO FALLS MN                 | 22.98       
2026-01-29 | 2026-01-30 | PAYPAL *FERNHILL GARDEN CENTRE #4976 MN          | 116.40      
2026-01-29 | 2026-01-30 | SQ *LANTERN STREET D #2784 MN                    | 208.47      
2026-01-31 | 2026-02-02 | TST* CLOUDNEST STORAGE PLAN DEMO FALLS MN        | 57.74       
2026-02-01 | 2026-02-02 | TST* CEDAR AND PINE OUTFITTERS DEMO FALLS MN     | 416.93      
2026-02-03 | 2026-02-03 | TIDEWATER APPAREL DEMO FALLS MN                  | 169.18

=== Document 3 of 3: Pending transactions screen, January 12, 2026, Mobile app ===
Pending transactions (screenshot)
2026-01-12  SP JUNIPER NOODLE juniper.example MN  89.90  PENDING
```

Gold: `{"code": ["DSP-GS-05", "DSP-AP-01"], "transaction_codes": ["DSP-AP-01", "DSP-GS-05"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "2026-04-08", "notice_timely": "no", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-04-23", "resolve_by": "2026-05-24"}, {"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-2283 (mcc, layout app_and_site, noise underwriter_notes)

```text
=== Document 1 of 2: Merchant application summary, 04/17/2026, Underwriting queue ===
Legal name: Placeholt Holdings LLC
Doing business as (DBA): Fictor & Specimen Auto Parts
Business address: 8122 Demo Drive, Placeholder Springs, CO
Ownership type: LLC
Years in business: 5
Principal: Jory Placeholt
Phone: (415) 555-0164
Email: info@fictorspecimenautoparts.example
Description of business: Vehicle accessories and home and auto supplies.
Estimated split of annual card sales: 58% vehicle accessories, 42% home and auto supplies.
Average ticket: $8.35
Projected annual card volume: $33,000
Sales channels: card present 0%, card not present 100%

Underwriter notes:
- Principal credit check passed; no adverse filings found.
- No prior processing history.
- Site inspection completed; premises consistent with the description.

=== Document 2 of 2: Website excerpt, 04/07/2026, www.fictorspecimenautoparts.example ===
Welcome to Fictor & Specimen Auto Parts. We are family-run and have been part of Placeholder Springs since 2021.

Our products and services:
- Car accessories: $46.21 and up
- Vehicle accessories. Ask us for a quote.
- Car parts. Ask us for a quote.
- Auto Parts range: ask in store or online

Terms:
Orders over $500 may need a signature on delivery.
We keep card details on file only with written consent.
Prices include sales tax where it applies.

Gift cards available in store and online.
```

Gold: `{"code": ["5533"]}`

## a-extract-r3train-0247 (settlement, layout screen, noise none)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-04-27, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE................... SI35261211
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
FUND / CLIENT................... Testwood Wealth
EXECUTING BROKER................ Mockridge Markets
SETTLEMENT TYPE................. RECEIVE AGAINST PAYMENT - RVP
ISIN............................ ZZUW5JL6IWP0
SECURITY........................ NOTREAL CAPITAL COM
QUANTITY........................ 140,119 UNITS
SETTLEMENT AMOUNT............... 7,176,895.18
CURRENCY........................ USD
TRADE DATE...................... April 27, 2026
INTENDED SETTLEMENT DATE........ April 28, 2026
SAFEKEEPING ACCOUNT............. SAFE-64015753
COUNTERPARTY DELIVERING AGENT... HBUSZZV7XXX
PLACE OF SETTLEMENT (PSET)...... CSDUZZN1
OUR CUSTODIAN................... Custodian Bank Example

=== Document 2 of 5: MT548-style status advice, 2026-04-27, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-04-27 17:27:34
{1:F01SYDMZZJ1XXXX0000000000}{2:O548RFFLZZQ8XXXXN}{4:
:16R:GENL
:20C::SEME//GC5007011583
:23G:INST
:16R:LINK
:20C::RELA//SI35261211
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZUW5JL6IWP0
:36B::SETT//UNIT/140119,
:98A::SETT//20260428
:16S:SETTRAN
-}

=== Document 3 of 5: Desk chat, 2026-04-27, Settlements desk chat ===
[17:44] Yusuf Dummer: custodian pinged us about SI35261211
[17:50] Quin Pseudon: chased the custodian, they'll send an update
[17:58] Yusuf Dummer: cc'ing the client team

=== Document 4 of 5: MT548-style status advice, 2026-04-27, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-04-27 20:46:15
{1:F01SYDMZZJ1XXXX0000000000}{2:O548RFFLZZQ8XXXXN}{4:
:16R:GENL
:20C::SEME//S9015381723
:23G:INST
:16R:LINK
:20C::RELA//SI35261211
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZUW5JL6IWP0
:36B::SETT//UNIT/140119,
:98A::SETT//20260428
:16S:SETTRAN
-}

=== Document 5 of 5: sese.024-style status advice, 2026-04-28, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S8991758866</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-28T18:42:47Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI35261211</AcctOwnrTxId><AcctSvcrTxId>S8991758866</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Flng><Rsn><Cd><Cd>LATE</Cd></Cd></Rsn><Rsn><Cd><Cd>CMON</Cd></Cd></Rsn></Flng></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZUW5JL6IWP0</ISIN></FinInstrmId>
   <SttlmQty><Unit>140119</Unit></SttlmQty>
   <SttlmDt>2026-04-28</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "SI35261211", "source_document": 1}, "safekeeping_account": {"value": "SAFE-64015753", "source_document": 1}, "isin": {"value": "ZZUW5JL6IWP0", "source_document": 1}, "settlement_type": {"value": "RVP", "source_document": 1}, "quantity": {"value": "140119", "source_document": 1}, "settlement_amount": {"value": "7176895.18", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "trade_date": {"value": "2026-04-27", "source_document": 1}, "intended_settlement_date": {"value": "2026-04-28", "source_document": 1}, "counterparty_bic": {"value": "HBUSZZV7XXX", "source_document": 1}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-04-27T17:27:34", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-04-27T20:46:15", "source_document": 4}, {"status": "failed", "reason_codes": ["LATE", "CMON"], "timestamp": "2026-04-28T18:42:47", "source_document": 5}], "latest_status": {"value": "failed", "source_document": 5}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0333 (descriptor, layout table, noise missing_location)

```text
Date       | Description         | Amount
-----------+---------------------+-------
2026-04-28 | FICTOR MONEY ORDERS | 24.76 
```

Gold: `{"merchant_name": "Fictor Money Orders", "aggregator": "none", "city": "UNKNOWN", "state": "UNKNOWN", "country": "UNKNOWN", "phone": "UNKNOWN", "url": "UNKNOWN", "store_number": "UNKNOWN", "channel": "UNKNOWN", "descriptor_type": "direct"}`

## a-extract-r3train-0719 (settlement, layout kv, noise duplicate_advice, mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 30 Apr 2026, Settlement system export ===
Our reference: STL10768784
Instruction status: LIVE - AWAITING SETTLEMENT
Executing broker: Sampleton Brokers
Settlement type: DFP
ISIN: ZZPHNN7FV657
Security: FICTOR MINING ORD SHS
Quantity: 36,000 UNITS
Settlement amount: n/a (free of payment)
Trade date: 30 Apr 2026
Intended settlement date: 5 May 2026
Safekeeping account: 89309779
Counterparty receiving agent: NKXAZZK1
Place of settlement (PSET): CSDEZZD2

=== Document 2 of 5: MT548-style status advice, 30 Apr 2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-04-30 23:59:19
{1:F01VQGIZZS2XXXX0000000000}{2:O548LEMTZZS7XXXXN}{4:
:16R:GENL
:20C::SEME//S3020264225
:23G:INST
:98C::PREP//20260430235806
:16R:LINK
:20C::RELA//STL10768784
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPHNN7FV657
:36B::SETT//UNIT/36000,
:98A::SETT//20260505
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 1 May 2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST5390409251</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-01T04:42:56Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL10768784</AcctOwnrTxId><AcctSvcrTxId>CST5390409251</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZPHNN7FV657</ISIN></FinInstrmId>
   <SttlmQty><Unit>36000</Unit></SttlmQty>
   <SttlmDt>2026-05-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: sese.024-style status advice, 1 May 2026, Custodian Bank Example ISO 20022 feed (re-delivered) ===
<AppHdr><BizMsgIdr>CST5390409251</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-01T04:42:56Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL10768784</AcctOwnrTxId><AcctSvcrTxId>CST5390409251</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZPHNN7FV657</ISIN></FinInstrmId>
   <SttlmQty><Unit>36000</Unit></SttlmQty>
   <SttlmDt>2026-05-05</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: MT548-style status advice, 05.05.2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-05-05 08:00:50
{1:F01VQGIZZS2XXXX0000000000}{2:O548LEMTZZS7XXXXN}{4:
:16R:GENL
:20C::SEME//CST3306607483
:23G:INST
:98C::PREP//20260505080026
:16R:LINK
:20C::RELA//STL10768784
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//PART
:16S:REAS
:16R:REAS
:24B::PEND//LACK
:16S:REAS
:16R:REAS
:24B::PEND//NARR
:70D::REAS//AWAITING FUNDS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPHNN7FV657
:36B::SETT//UNIT/36000,
:36B::PSTA//UNIT/9700,
:36B::RSTA//UNIT/26300,
:98A::SETT//20260505
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL10768784", "source_document": 1}, "safekeeping_account": {"value": "89309779", "source_document": 1}, "isin": {"value": "ZZPHNN7FV657", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "36000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-04-30", "source_document": 1}, "intended_settlement_date": {"value": "2026-05-05", "source_document": 1}, "counterparty_bic": {"value": "NKXAZZK1", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZD2", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["CMIS"], "timestamp": "2026-04-30T23:59:19", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-05-01T04:42:56", "source_document": 3}, {"status": "partially_settled", "reason_codes": ["PART", "LACK", "NARR"], "timestamp": "2026-05-05T08:00:50", "source_document": 5}], "latest_status": {"value": "partially_settled", "source_document": 5}, "settled_quantity": {"value": "9700", "source_document": 5}, "remaining_quantity": {"value": "26300", "source_document": 5}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0419 (dispute, layout statement_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Statement extract, 05/25/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Xia Specimen
Card number: XXXX-XXXX-XXXX-1848
Closing date: 05/25/2026
Statement period: 04/26/2026 to 05/25/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
04/27/2026 | 04/27/2026 | PAYPAL *HEARTH AND HARVE     | 109.89      
           |            | TESTVILLE TX                 |             
04/28/2026 | 04/28/2026 | TST* CEDARLINE STREAMING     | 17.78       
           |            | TESTVILLE TX                 |             
04/27/2026 | 04/29/2026 | SP READWISE DIGITAL M #4892  | 41.44       
           |            | TX                           |             
04/28/2026 | 04/29/2026 | SP ROADMARK FUEL #8979 TX    | 74.74       
04/29/2026 | 04/29/2026 | HEARTH AND HARV #4477 TX     | 206.88      
04/28/2026 | 04/30/2026 | SP FERNHILL GARDEN CENTRE    | 201.60      
           |            | #9130 TX                     |             
05/01/2026 | 05/02/2026 | TST* COPPERLEAF GRILL        | 56.33       
           |            | TESTVILLE TX                 |             
05/02/2026 | 05/02/2026 | PRAIRIE GAS AND GO           | 71.48       
           |            | TESTVILLE TX                 |             
05/02/2026 | 05/02/2026 | TST* SALTGRASS KITCHEN       | 216.72      
           |            | TESTVILLE TX                 |             
05/01/2026 | 05/03/2026 | PAYPAL *CLOUDNEST STORAGE    | 89.39       
           |            | PLAN TESTVILLE TX            |             
05/01/2026 | 05/03/2026 | TST* SALTGRASS KITCHEN       | 34.61       
           |            | TESTVILLE TX                 |             
05/03/2026 | 05/03/2026 | CORNER BASKET GROCERY #4816  | 182.92      
           |            | TX                           |             
05/03/2026 | 05/03/2026 | SQ *ROADMARK FUEL TESTVILLE  | 66.50       
           |            | TX                           |             
05/01/2026 | 05/04/2026 | LUMEN COACH LI TESTVILLE TX  | 1,795.34    
05/02/2026 | 05/04/2026 | HEARTH AND HAR #6349 TX      | 118.97      
05/03/2026 | 05/05/2026 | LUMEN COACH LINES 555-0194   | 931.69      
           |            | TX                           |             
05/05/2026 | 05/06/2026 | HEARTH AND HARVEST FOODS     | 176.96      
           |            | TESTVILLE TX                 |             
05/06/2026 | 05/07/2026 | PAYPAL *CORNER BASKET GR     | 133.05      
           |            | #3817 TX                     |             
05/06/2026 | 05/07/2026 | SP PRAIRIE GAS AND G #2955   | 21.31       
           |            | TX                           |             
05/07/2026 | 05/09/2026 | PINECREST FITNESS CLUB       | 45.00       
           |            | TESTVILLE TX                 |             
05/07/2026 | 05/09/2026 | SQ *CORNER BASKET TESTVILLE  | 24.51       
           |            | TX                           |             
05/09/2026 | 05/09/2026 | SQ *ROADMARK FUEL TESTVILLE  | 42.25       
           |            | TX                           |             
05/09/2026 | 05/10/2026 | SQ *COPPERLEAF GRILL         | 149.46      
           |            | TESTVILLE TX                 |             
05/10/2026 | 05/10/2026 | SALTGRASS KITCHEN TESTVILLE  | 113.43      
           |            | TX                           |             
05/10/2026 | 05/10/2026 | SQ *FIELDSTONE MARKET        | 97.07       
           |            | TESTVILLE TX                 |             
05/09/2026 | 05/11/2026 | ROADMARK FUEL TESTVILLE TX   | 83.72       
05/11/2026 | 05/12/2026 | SQ *CORNER BASKET GROCERY    | 124.63      
           |            | TESTVILLE TX                 |             
05/14/2026 | 05/16/2026 | CEDARLINE STREAMING          | 63.06       
           |            | TESTVILLE TX                 |             
05/15/2026 | 05/16/2026 | PAYPAL *QUILLMARK OFFICE     | 293.45      
           |            | #2113 TX                     |             
05/16/2026 | 05/16/2026 | PAYMENT - THANK YOU          | 195.65 CR   
05/17/2026 | 05/17/2026 | TST* CEDAR AND PINE          | 346.68      
           |            | OUTFITTERS TESTVILLE TX      |             
05/16/2026 | 05/18/2026 | SQ *READWISE DIGITAL         | 65.93       
           |            | MAGAZINES TESTVILLE TX       |             
05/17/2026 | 05/18/2026 | PAYPAL *SALTGRASS KITCHEN    | 93.20       
           |            | #3487 TX                     |             
05/17/2026 | 05/19/2026 | ORCHARD TABLE CAF #3815 TX   | 75.13       
05/17/2026 | 05/20/2026 | SQ *SUMMIT PHOTOGRAP         | 1,259.72    
           |            | TESTVILLE TX                 |             
05/18/2026 | 05/20/2026 | CLOUDNEST STORAGE PLAN       | 23.14       
           |            | TESTVILLE TX                 |             
05/19/2026 | 05/20/2026 | TIDEWATER APPAREL #5835 TX   | 365.63      
05/19/2026 | 05/20/2026 | TST* FERNHILL GARDEN         | 368.06      
           |            | TESTVILLE TX                 |             
05/19/2026 | 05/21/2026 | SP TIDEWATER APPAR           | 348.93      
           |            | TESTVILLE TX                 |             
05/20/2026 | 05/21/2026 | CEDARLINE STREAMIN #2167 TX  | 41.44       
05/20/2026 | 05/22/2026 | PAYPAL *KETTLEBELL ONL       | 72.61       
           |            | #6907 TX                     |             
05/20/2026 | 05/22/2026 | PRAIRIE GAS AND GO #1646 TX  | 105.99      
05/21/2026 | 05/22/2026 | PRAIRIE GAS AND TESTVILLE TX | 88.57       
05/21/2026 | 05/22/2026 | TST* FERNHILL GARDE          | 34.43       
           |            | TESTVILLE TX                 |             
05/22/2026 | 05/22/2026 | PAYPAL *FERNHILL GARDEN      | 289.12      
           |            | CENTRE TESTVILLE TX          |             
05/23/2026 | 05/23/2026 | COPPERLEAF GRILL #9049 TX    | 166.33      
05/23/2026 | 05/24/2026 | FIELDSTONE MARK #5868 TX     | 203.71      
05/23/2026 | 05/24/2026 | TST* SALTGRASS KITCH         | 34.87       
           |            | TESTVILLE TX                 |

=== Document 2 of 4: Branch visit note, 06/16/2026, Branch ===
BRANCH VISIT NOTE, 06/16/2026, banker Marcus T.
Customer Xia Specimen visited the branch and asked to dispute card transactions.
Customer says: There is a charge from Lumen Coach Lines for $931.69 that I do not recognise at all.
Customer says: I still have my card with me, so someone must have used the card number online.
Customer says: I paid over the phone.
Customer says: I have not shared my card details with anyone and I have not lost my card.
Customer says: I have never shopped with Lumen Coach Lines and I have no account with them.
Customer says: I only noticed it when I checked my banking app this morning.
Case reference CS-2026555-247 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 3 of 4: Email, 06/24/2026, Cardholder ===
From: Xia Specimen <xia97@example.org>
To: disputes@bank.example
Date: 24 Jun 2026
Subject: Card charge problem

Hello,

Lumen Coach Lines confirmed they refunded my purchase for 1,795.34 USD, but the refund has not appeared on my account. I paid over the phone. They gave me a refund reference and said it would take five days. It has now been more than three weeks. Following up as promised. This is on my credit card.

Please let me know what else you need from me. I am travelling for work next week but can be reached by email.

Thanks,
Xia Specimen

=== Document 4 of 4: Letter, 06/26/2026, Cardholder ===
Xia Specimen
5347 Test Court
Testville TX 00069

2026-06-26

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I paid Summit Photography Studio for $1,259.72 on 05/17/2026 for a service that never happened. Nobody turned up and the booking was not honoured. I paid at the counter, card present. They stopped answering the phone after that. The booking reference was BK-771972. I waited all day and nobody came. I am following up on my earlier contact. I contacted Summit Photography Studio about the Summit Photography Studio charge and they never replied. This is on my credit card.

I tried to sort this out myself first but I am getting nowhere. I have been a customer for years and this is the first time I have had to do this. Honestly I am frustrated, because I only noticed this when I was going through my statement. I would appreciate it if someone could look into this quickly.

Yours faithfully,
Xia Specimen
```

Gold: `{"cardholder_name": {"value": "Xia Specimen", "source_document": 1}, "card_last4": {"value": "1848", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-05-25", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 2}, "notice_date": {"value": "2026-06-16", "source_document": 2}, "case_reference": {"value": "CS-2026555-247", "source_document": 2}, "transactions": [{"transaction_date": {"value": "2026-05-01", "source_document": 1}, "posting_date": {"value": "2026-05-04", "source_document": 1}, "amount": {"value": "1795.34", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "LUMEN COACH LI TESTVILLE TX", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 3}, "claimed_issue": {"value": "refund_not_credited", "source_document": 3}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-03", "source_document": 1}, "posting_date": {"value": "2026-05-05", "source_document": 1}, "amount": {"value": "931.69", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "LUMEN COACH LINES 555-0194 TX", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-17", "source_document": 1}, "posting_date": {"value": "2026-05-20", "source_document": 1}, "amount": {"value": "1259.72", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SQ *SUMMIT PHOTOGRAP TESTVILLE TX", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 4}, "claimed_issue": {"value": "not_received", "source_document": 4}, "merchant_response": {"value": "no_response", "source_document": 4}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-RC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(4)", "statement_deadline": "2026-07-24", "notice_timely": "yes", "acknowledge_by": "2026-07-16", "resolve_by": "2026-09-14"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-07-24", "notice_timely": "yes", "acknowledge_by": "2026-07-16", "resolve_by": "2026-09-14"}, {"code": "DSP-GS-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-07-24", "notice_timely": "yes", "acknowledge_by": "2026-07-16", "resolve_by": "2026-09-14"}]}`

## a-extract-r3train-1041 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, superseded_document)

```text
=== Document 1 of 4: Secure app message, 10/15/2026, Cardholder ===
Secure message from Kit Samplefield via mobile app, October 15, 2026
Topic: Dispute a transaction

I cancelled my Cedarline Streaming subscription, but they charged me again for $85.76 on September 24, 2026. I ordered it online. I cancelled through their website and got a confirmation email. I cancelled my Cedarline Streaming subscription, but they charged me again. it was an online order on their website. I cancelled through their website and got a confirmation email. The cancellation took effect before this charge. I have not used the account since I cancelled. I contacted Cedarline Streaming about the Cedarline Streaming charge and they never replied. This is on my debit card. Please let me know what else you need from me.

=== Document 2 of 4: Statement extract, 10/21/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Kit Samplefield
Card number: XXXX-XXXX-XXXX-0558
Statement date: 10/21/2026
Statement period: 09/20/2026 to 10/21/2026
All amounts in USD.

Trans date | Post date  | Description                                    | Amount (USD)
-----------+------------+------------------------------------------------+-------------
09/21/2026 | 09/22/2026 | SP COPPERLEAF GRILL #8367 AZ                   | 236.17      
09/23/2026 | 09/25/2026 | TST* READWISE DIGITAL MAGAZINES FIXTURE CIT AZ | 87.41       
09/24/2026 | 09/25/2026 | CEDARLINE STREAMI FIXTURE CITY AZ              | 85.76       
09/25/2026 | 09/25/2026 | CEDARLINE STREAMING 555-0163 AZ                | 21.27       
09/26/2026 | 09/26/2026 | SQ *LANTERN STREET DI #7195 AZ                 | 230.07      
09/26/2026 | 09/27/2026 | SP PRAIRIE GAS AND GO FIXTURE CITY AZ          | 76.49       
09/28/2026 | 09/28/2026 | TST* CORNER BASKET GROCERY #2368 AZ            | 129.32      
09/28/2026 | 09/30/2026 | SP PINECREST FITNESS CLUB FIXTURE CITY AZ      | 63.01       
09/30/2026 | 10/02/2026 | PAYPAL *PRAIRIE GAS AND GO FIXTURE CITY AZ     | 98.83       
10/03/2026 | 10/05/2026 | SP COPPERLEAF GRILL FIXTURE CITY AZ            | 100.11      
10/03/2026 | 10/05/2026 | TST* JUNIPER NOODLE BAR #7163 AZ               | 55.47       
10/04/2026 | 10/06/2026 | PAYPAL *CORNER BASKET GROCERY #8024 AZ         | 25.79       
10/07/2026 | 10/07/2026 | FIELDSTONE MARK FIXTURE CIT AZ                 | 171.00      
10/07/2026 | 10/07/2026 | SP FERNHILL GARDEN CENTRE #1407 AZ             | 63.09       
10/08/2026 | 10/09/2026 | CLOUDNEST STORAG #1641 AZ                      | 80.59       
10/08/2026 | 10/09/2026 | FERNHILL GARDEN CENTRE #653 AZ                 | 262.00      
10/12/2026 | 10/12/2026 | FERNHILL GARDEN CENTRE FIXTURE CITY AZ         | 209.55      
10/12/2026 | 10/12/2026 | PAYPAL *CEDAR AND PINE OUTFITTERS #7522 AZ     | 297.19      
10/12/2026 | 10/13/2026 | TST* SALTGRASS KITCHEN FIXTURE CITY AZ         | 34.88       
10/14/2026 | 10/15/2026 | PRAIRIE GAS AND GO #6994 AZ                    | 92.45       
10/15/2026 | 10/15/2026 | SP CORNER BASKET #7220 AZ                      | 173.20      
10/16/2026 | 10/16/2026 | TST* ROADMARK FUEL FIXTURE CIT AZ              | 86.74       
10/16/2026 | 10/18/2026 | TST* LANTERN STREET DINER FIXTURE CITY AZ      | 88.78

=== Document 3 of 4: Merchant reply, 10/09/2026, Cedarline Streaming ===
From: care@cedarline.example
To: kit11@example.org
Date: 10/09/2026
Subject: Your request

Dear Kit Samplefield,

Thank you for contacting Cedarline Streaming customer care about your order.
We have agreed to refund USD 10.63 to your card. Please allow 5 to 10 business days for it to appear.
We value your custom and have passed your comments to the team concerned.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-181898

Kind regards,
Cedarline Streaming Customer Care

=== Document 4 of 4: Merchant reply, 2026-10-13, Cedarline Streaming ===
From: care@cedarline.example
To: kit11@example.org
Date: 2026-10-13
Subject: Your request

Dear Kit Samplefield,

Thank you for contacting Cedarline Streaming customer care about your order.
This email replaces our message of 2026-10-09.
We have agreed to refund $21.27 to your card. Please allow 5 to 10 business days for it to appear.
We have reviewed the order history, the payment record and our notes from your previous contact.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-801796

Kind regards,
Cedarline Streaming Customer Care
```

Gold: `{"cardholder_name": {"value": "Kit Samplefield", "source_document": 2}, "card_last4": {"value": "0558", "source_document": 2}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-10-21", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "mobile_app", "source_document": 1}, "notice_date": {"value": "2026-10-15", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-09-24", "source_document": 2}, "posting_date": {"value": "2026-09-25", "source_document": 2}, "amount": {"value": "85.76", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "CEDARLINE STREAMI FIXTURE CITY AZ", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "cancelled_recurring", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-09-25", "source_document": 2}, "posting_date": {"value": "2026-09-25", "source_document": 2}, "amount": {"value": "21.27", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "CEDARLINE STREAMING 555-0163 AZ", "source_document": 2}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "cancelled_recurring", "source_document": 1}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "21.27", "source_document": 4}}], "consistency": [{"field": "transactions[1].merchant_response", "documents": [1, 4], "authoritative_document": 4, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}, {"field": "transactions[1].refund_amount", "documents": [3, 4], "authoritative_document": 4, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-06", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-0904 (settlement, layout kv, noise duplicate_advice, mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, 26/01/2026, Settlement system export ===
Our reference: BO68422498
Instruction status: LIVE
Fund / client: Examplegate Asset Management
Executing broker: Sampleton Brokers
Settlement type: DVP
ISIN: ZZPTJPDVUB96
Security: QUILLFEATHER PHARMA ORD
Quantity: 16,273 UNITS
Settlement amount: 4,430,812.44
Currency: GBP
Trade date: 26/01/2026
Intended settlement date: 28/01/2026
Safekeeping account: 95785710
Counterparty receiving agent: NEUVZZS4
Place of settlement (PSET): ICSDZZB1XXX

=== Document 2 of 4: MT548-style status advice, 26/01/2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-01-26 21:06:42 (local)
{1:F01GPMYZZC4XXXX0000000000}{2:O548PLFUZZD9XXXXN}{4:
:16R:GENL
:20C::SEME//CST8642086385
:23G:INST
:16R:LINK
:20C::RELA//BO68422498
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPTJPDVUB96
:36B::SETT//UNIT/16273,
:98A::SETT//20260128
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, 2026-01-26, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-01-26 21:33:33
{1:F01GPMYZZC4XXXX0000000000}{2:O548PLFUZZD9XXXXN}{4:
:16R:GENL
:20C::SEME//CST9231169902
:23G:INST
:16R:LINK
:20C::RELA//BO68422498
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPTJPDVUB96
:36B::SETT//UNIT/16273,
:98A::SETT//20260128
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, 2026-01-26, Sub-custodian Example via SWIFT (re-delivered) ===
Gateway receipt time: 2026-01-26 21:33:33
{1:F01GPMYZZC4XXXX0000000000}{2:O548PLFUZZD9XXXXN}{4:
:16R:GENL
:20C::SEME//CST9231169902
:23G:INST
:16R:LINK
:20C::RELA//BO68422498
:16S:LINK
:16R:STAT
:25D::CPRC//CAND
:16R:REAS
:24B::CAND//CANS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPTJPDVUB96
:36B::SETT//UNIT/16273,
:98A::SETT//20260128
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "BO68422498", "source_document": 1}, "safekeeping_account": {"value": "95785710", "source_document": 1}, "isin": {"value": "ZZPTJPDVUB96", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "16273", "source_document": 1}, "settlement_amount": {"value": "4430812.44", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "2026-01-26", "source_document": 1}, "intended_settlement_date": {"value": "2026-01-28", "source_document": 1}, "counterparty_bic": {"value": "NEUVZZS4", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-01-26T21:06:42", "source_document": 2}, {"status": "cancelled", "reason_codes": ["CANS"], "timestamp": "2026-01-26T21:33:33", "source_document": 3}], "latest_status": {"value": "cancelled", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3val-0101 (dispute, layout contacts_first/posted_only, noise mixed_date_formats)

```text
=== Document 1 of 4: Branch visit note, March 28, 2026, Branch ===
BRANCH VISIT NOTE, 2026-03-28, banker Sam O.
Customer Elio Placeholt visited the branch and asked to dispute card transactions.
Customer says: My teenage son used my card without my permission at Voltmere Tech for USD 1109.59. I did not authorise it.
Customer says: I ordered it online.
Customer says: He has admitted it and I have taken the card back.
Customer says: I want the charge reversed; I never agreed to it.
Customer says: This is on my debit card.
Account opened 2026-02-17. First deposit received February 19, 2026.
Case reference CS-2026767-747 given to the customer.
ID checked. Customer given dispute leaflet.

=== Document 2 of 4: Chat transcript, 03/30/2026, Contact centre ===
Chat session started 03/30/2026 09:18
[09:01] Agent (Dana): Hi, thanks for contacting us. How can I help today?
[09:02] Elio: Hi, I need to dispute something on my card.
[09:02] Agent (Dana): I can help with that. Can you confirm your full name and the first line of your address?
[09:03] Elio: Elio Placeholt, 8728 Stub Close.
[09:03] Agent (Dana): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[09:03] Elio: I tried to withdraw cash at an ATM for $100.00. The machine debited my account but no cash came out.
[09:05] Agent (Dana): Understood. Anything else on this?
[09:06] Elio: The screen said the transaction could not be completed.
[09:07] Agent (Dana): Understood. Anything else on this?
[09:08] Elio: I went into the branch next door straight after.
[09:11] Agent (Dana): Understood. Anything else on this?
[09:12] Elio: There was nobody else at the machine.
[09:13] Elio: This is my second time writing about this.
[09:14] Elio: I asked First Example Bank for my money back and they refused.
[09:15] Agent (Dana): Understood. Anything else on this?
[09:16] Elio: This is on my debit card.
[09:18] Elio: I am travelling for work next week but can be reached by email.
[09:21] Agent (Dana): Okay, I am adding that to the case.
[09:22] Elio: If you need me to fill in a form, please send it to me.
[09:25] Agent (Dana): Understood. Anything else on this?
[09:28] Agent (Dana): I have raised a dispute for you. You will get an update by email.

=== Document 3 of 4: Web dispute form, 10 Apr 2026, Cardholder ===
Submitted: 10 Apr 2026
Name: Elio Placeholt
Contact phone: (415) 555-0131
What happened: I am writing again about the charges I reported. I am following up on my earlier contact.
Anything else: I tried to sort this out myself first but I am getting nowhere.

=== Document 4 of 4: Statement extract, 03/29/2026, Card system ===
Statement extract - Visa Debit
Cardholder: Elio Placeholt
Card number: XXXX-XXXX-XXXX-0882
Closing date: 03/29/2026
Statement period: 02/28/2026 to 03/29/2026
All amounts in USD.

Posted     | Description                                    | Amount (USD)
-----------+------------------------------------------------+-------------
03/01/2026 | TST* PINECREST FITNESS CLUB #4625 AZ           | 53.48       
03/02/2026 | VOLTMERE TECH 555-0139 AZ                      | 1,109.59    
03/04/2026 | PAYPAL *HARBORVIEW BISTRO FIXTURE CITY AZ      | 69.70       
03/04/2026 | SP HEARTH AND HARV FIXTURE CITY AZ             | 166.34      
03/05/2026 | READWISE DIGITAL MAGAZINES FIXTURE CIT AZ      | 9.03        
03/05/2026 | TST* FIELDSTONE MARKET FIXTURE CITY AZ         | 181.68      
03/06/2026 | PRAIRIE GAS AN FIXTURE CITY AZ                 | 54.91       
03/10/2026 | FIELDSTONE MARKET FIXTURE CITY AZ              | 134.25      
03/10/2026 | CLOUDNEST STORAGE FIXTURE CITY AZ              | 85.83       
03/11/2026 | CEDARLINE STREAM FIXTURE CITY AZ               | 82.88       
03/15/2026 | FOREIGN TRANSACTION FEE                        | 4.74        
03/16/2026 | PAYPAL *PRAIRIE GAS AND GO FIXTURE CITY AZ     | 48.63       
03/16/2026 | SP CLOUDNEST STORAGE PLAN FIXTURE CIT AZ       | 17.09       
03/16/2026 | ATM WITHDRAWAL FIRST EXAMPLE BANK FIXTURE CITY | 100.00      
03/18/2026 | SQ *CEDARLINE STREAMING FIXTURE CIT AZ         | 63.87       
03/20/2026 | TST* PRAIRIE GAS AND GO FIXTURE CIT AZ         | 66.14       
03/27/2026 | SP TIDEWATER APPAR FIXTURE CITY AZ             | 187.41      
03/27/2026 | CEDARLINE STREAMING FIXTURE CITY AZ            | 13.60       
03/27/2026 | SQ *HARBORVIEW BISTRO FIXTURE CITY AZ          | 184.79      
03/27/2026 | TST* FERNHILL GARDEN CENTRE FIXTURE CITY AZ    | 255.40
```

Gold: `{"cardholder_name": {"value": "Elio Placeholt", "source_document": 4}, "card_last4": {"value": "0882", "source_document": 4}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-03-29", "source_document": 4}, "account_opening_date": {"value": "2026-02-17", "source_document": 1}, "first_deposit_date": {"value": "2026-02-19", "source_document": 1}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-03-28", "source_document": 1}, "case_reference": {"value": "CS-2026767-747", "source_document": 1}, "transactions": [{"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-03-02", "source_document": 4}, "amount": {"value": "1109.59", "source_document": 4}, "currency": {"value": "USD", "source_document": 4}, "merchant_as_on_statement": {"value": "VOLTMERE TECH 555-0139 AZ", "source_document": 4}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "other", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-03-16", "source_document": 4}, "amount": {"value": "100.00", "source_document": 4}, "currency": {"value": "USD", "source_document": 4}, "merchant_as_on_statement": {"value": "ATM WITHDRAWAL FIRST EXAMPLE BANK FIXTURE CITY", "source_document": 4}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "atm_cash_not_dispensed", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 2}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-05", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-05-28", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-04-10", "resolve_by": "2026-05-12"}, {"code": "DSP-AC-02", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(v)", "statement_deadline": "2026-05-28", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-04-10", "resolve_by": "2026-05-12"}]}`

## a-extract-r3train-0691 (dispute, layout statement_first/trans_post, noise mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Statement extract, 06/03/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Lena Templeby
Card number: XXXX-XXXX-XXXX-6893
Closing date: 06/03/2026
Statement period: 05/04/2026 to 06/03/2026
All amounts in USD.

Trans date | Post date  | Description                                       | Amount (USD)
-----------+------------+---------------------------------------------------+-------------
05/05/2026 | 05/05/2026 | PAYPAL *PINECREST FITNESS CLUB FIXTURE CIT AZ     | 49.32       
05/05/2026 | 05/05/2026 | PAYPAL *ROADMARK FUEL FIXTURE CIT AZ              | 76.30       
05/05/2026 | 05/06/2026 | BRIGHTLOOM HOME GOODS #9099 AZ                    | 240.65      
05/06/2026 | 05/06/2026 | HARBORVIEW BISTRO #5384 AZ                        | 187.19      
05/07/2026 | 05/07/2026 | TST* CORNER BASKET GROCERY FIXTURE CITY AZ        | 77.82       
05/07/2026 | 05/07/2026 | SQ *MERIDIAN CAR RENTAL FIXTURE CIT AZ            | 1,021.17    
05/06/2026 | 05/08/2026 | PAYPAL *SALTGRASS KITCHEN #6666 AZ                | 23.76       
05/07/2026 | 05/08/2026 | TST* CEDAR AND PINE OUTFITTERS FIXTURE CITY AZ    | 45.74       
05/08/2026 | 05/08/2026 | FERNHILL GARDEN CENTRE #8947 AZ                   | 243.83      
05/08/2026 | 05/08/2026 | SP COPPERLEAF GRILL FIXTURE CIT AZ                | 230.64      
05/08/2026 | 05/08/2026 | TST* COPPERLEAF GRILL FIXTURE CITY AZ             | 149.76      
05/11/2026 | 05/11/2026 | TST* ROADMARK FUEL #626 AZ                        | 58.83       
05/10/2026 | 05/12/2026 | TST* COPPERLEAF GRILL FIXTURE CIT AZ              | 113.24      
05/12/2026 | 05/12/2026 | SQ *CEDAR AND PINE OUTFITTERS #405 AZ             | 222.73      
05/12/2026 | 05/13/2026 | HARBORVIEW BIST FIXTURE CITY AZ                   | 74.69       
05/12/2026 | 05/13/2026 | PAYPAL *HEARTH AND HARVEST FOODS FIXTURE CITY AZ  | 29.11       
05/13/2026 | 05/13/2026 | SP FIELDSTONE MAR FIXTURE CITY AZ                 | 211.10      
05/15/2026 | 05/15/2026 | COPPERLEAF GRILL FIXTURE CIT AZ                   | 134.78      
05/15/2026 | 05/16/2026 | HEARTH AND HARV #2528 AZ                          | 104.38      
05/15/2026 | 05/17/2026 | COPPERLEAF GRILL FIXTURE CIT AZ                   | 113.06      
05/16/2026 | 05/17/2026 | TST* HEARTH AND HARVEST FOODS FIXTURE CITY AZ     | 137.35      
05/17/2026 | 05/19/2026 | MARLOW SHOE CO #1604 AZ                           | 195.37      
05/18/2026 | 05/19/2026 | TST* CLOUDNEST STORAGE PLAN cloudnest.example AZ  | 49.65       
05/18/2026 | 05/20/2026 | SQ *FERNHILL GARDEN CENTRE #3579 AZ               | 25.56       
05/20/2026 | 05/21/2026 | TST* MARLOW SHOE CO #5609 AZ                      | 285.94      
05/21/2026 | 05/21/2026 | QUILLMARK OFFICE SUPPLY FIXTURE CITY AZ           | 401.86      
05/21/2026 | 05/22/2026 | PAYPAL *CEDARLINE STREAMING FIXTURE CIT AZ        | 18.82       
05/22/2026 | 05/23/2026 | HEARTH AND HARVES FIXTURE CITY AZ                 | 188.38      
05/22/2026 | 05/23/2026 | PAYPAL *PINECREST FITNESS CLUB FIXTURE CITY AZ    | 89.60       
05/23/2026 | 05/23/2026 | PAYMENT - THANK YOU                               | 514.49 CR   
05/22/2026 | 05/24/2026 | MARLOW SHOE CO FIXTURE CITY AZ                    | 26.49       
05/23/2026 | 05/25/2026 | HEARTH AND HARVEST FOODS #5037 AZ                 | 172.55      
05/25/2026 | 05/25/2026 | SP ROADMARK FUEL FIXTURE CIT AZ                   | 51.53       
05/23/2026 | 05/26/2026 | BRIGHTWIRE AUDIO FIXTURE CIT AZ                   | 1,215.84    
05/25/2026 | 05/26/2026 | COPPERLEAF GRILL FIXTURE CITY AZ                  | 213.77      
05/25/2026 | 05/26/2026 | TIDEWATER APPAR FIXTURE CIT AZ                    | 201.71      
05/25/2026 | 05/26/2026 | TST* PRAIRIE GAS AND GO FIXTURE CITY AZ           | 49.61       
05/25/2026 | 05/27/2026 | SP HEARTH AND HARVEST FOODS #6655 AZ              | 146.18      
05/27/2026 | 05/27/2026 | CORNER BASKET GRO FIXTURE CITY AZ                 | 194.90      
05/28/2026 | 05/28/2026 | PAYPAL *READWISE DIGITAL MAGAZINES FIXTURE CIT AZ | 60.40       
05/27/2026 | 05/29/2026 | JUNIPER NOODLE BAR FIXTURE CITY AZ                | 52.52       
05/29/2026 | 05/30/2026 | PAYPAL *FIELDSTONE MAR FIXTURE CITY AZ            | 218.50      
05/29/2026 | 05/31/2026 | TST* COPPERLEAF GRILL FIXTURE CITY AZ             | 77.13       
05/30/2026 | 05/31/2026 | SQ *READWISE DIGITAL MAGAZINES FIXTURE CITY AZ    | 60.47       
05/31/2026 | 05/31/2026 | SP COPPERLEAF GRILL #7808 AZ                      | 103.82      
05/31/2026 | 06/01/2026 | PAYPAL *ROADMARK FUEL #8501 AZ                    | 56.87

=== Document 2 of 5: Web dispute form, 2026-08-17, Cardholder ===
Submitted: 08/17/2026
Name: Lena Templeby
Contact phone: (808) 555-0105
What happened: There is a charge from Meridian Car Rental that I do not recognise at all. I still have my card with me, so someone must have used the card number online. I only noticed it when I checked my banking app this morning. I signed up for a free trial with Cloudnest Storage Plan and it turned into a paid plan for $49.65. I never agreed to pay for it. I paid over the phone. I never logged in after the first day. I paid Brightwire Audio for $1,215.84 on 2026-05-23 for an order that never arrived. Tracking has shown no update for weeks. The tracking page still says label created. The order number was ORD-787241 and delivery was promised within a week. I emailed them twice asking where it was. I cancelled my Readwise Digital Magazines subscription, but they charged me again on May 28, 2026. it was a card-not-present online payment. I cancelled through their website and got a confirmation email. The cancellation took effect before this charge. I already phoned you about this on 08/12/2026 but nothing has happened. I asked Meridian Car Rental for my money back and they refused. I asked Readwise Digital Magazines for my money back and they refused. This is on my credit card.
Anything else: I keep my receipts, so I can send anything you need.

=== Document 3 of 5: Merchant reply, 08/18/2026, Meridian Car Rental ===
From: care@meridian.example
To: lena.templeby@example.com
Date: 08/18/2026
Subject: Your request

Dear Lena Templeby,

Thank you for contacting Meridian Car Rental customer care about your order.
We have agreed to refund $510.58 to your card. Please allow 5 to 10 business days for it to appear.
Our records show the order was processed in line with the terms you accepted at checkout.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-242450

Kind regards,
Meridian Car Rental Customer Care

=== Document 4 of 5: Merchant reply, 22 Aug 2026, Meridian Car Rental ===
From: care@meridian.example
To: lena.templeby@example.com
Date: 22 Aug 2026
Subject: Your request

Dear Lena Templeby,

Thank you for contacting Meridian Car Rental customer care about your order.
This email replaces our message of August 18, 2026.
We have agreed to refund USD 1021.17 to your card. Please allow 5 to 10 business days for it to appear.
We value your custom and have passed your comments to the team concerned.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-574837

Kind regards,
Meridian Car Rental Customer Care

=== Document 5 of 5: Cancellation confirmation, 05/28/2026, Cardholder upload ===
Readwise Digital Magazines
Your subscription has been cancelled.
Cancelled on: 05/15/2026
Member: Lena Templeby
No further payments will be taken.
```

Gold: `{"cardholder_name": {"value": "Lena Templeby", "source_document": 1}, "card_last4": {"value": "6893", "source_document": 1}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-06-03", "source_document": 1}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-08-12", "source_document": 2}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-05-07", "source_document": 1}, "posting_date": {"value": "2026-05-07", "source_document": 1}, "amount": {"value": "1021.17", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "SQ *MERIDIAN CAR RENTAL FIXTURE CIT AZ", "source_document": 1}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "accepted", "source_document": 4}, "refund_amount": {"value": "1021.17", "source_document": 4}}, {"transaction_date": {"value": "2026-05-18", "source_document": 1}, "posting_date": {"value": "2026-05-19", "source_document": 1}, "amount": {"value": "49.65", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "TST* CLOUDNEST STORAGE PLAN cloudnest.example AZ", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "other", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-23", "source_document": 1}, "posting_date": {"value": "2026-05-26", "source_document": 1}, "amount": {"value": "1215.84", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "BRIGHTWIRE AUDIO FIXTURE CIT AZ", "source_document": 1}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_received", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-28", "source_document": 1}, "posting_date": {"value": "2026-05-28", "source_document": 1}, "amount": {"value": "60.40", "source_document": 1}, "currency": {"value": "USD", "source_document": 1}, "merchant_as_on_statement": {"value": "PAYPAL *READWISE DIGITAL MAGAZINES FIXTURE CIT AZ", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "cancelled_recurring", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 2}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].merchant_response", "documents": [2, 4], "authoritative_document": 4, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}, {"field": "transactions[0].refund_amount", "documents": [3, 4], "authoritative_document": 4, "rule": "A later merchant reply replaces an earlier one, and a merchant document wins over the cardholder."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-08-02", "notice_timely": "no", "acknowledge_by": "2026-09-11", "resolve_by": "2026-11-10"}, {"code": "DSP-GS-07", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-08-02", "notice_timely": "no", "acknowledge_by": "2026-09-11", "resolve_by": "2026-11-10"}, {"code": "DSP-GS-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-08-02", "notice_timely": "no", "acknowledge_by": "2026-09-11", "resolve_by": "2026-11-10"}, {"code": "DSP-GS-06", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-08-02", "notice_timely": "no", "acknowledge_by": "2026-09-11", "resolve_by": "2026-11-10"}]}`

## a-extract-r3train-0241 (settlement, layout kv, noise cancel_resend, mixed_date_formats, out_of_order)

```text
=== Document 1 of 9: Settlement instruction summary, February 17, 2026, Settlement system export ===
Our reference: INS98758985
Instruction status: CANCELLED
Fund / client: Mockford Pension Fund
Executing broker: Sampleton Brokers
Settlement type: Receive free of payment (RFP)
ISIN: ZZQ7ICYCFVP4
Security: TEMPLEBY UTILITIES COM
Quantity: 40,400 UNITS
Settlement amount: n/a (free of payment)
Trade date: February 17, 2026
Intended settlement date: February 18, 2026
Counterparty delivering agent: ZJIQZZV6001
Place of settlement (PSET): CSDUZZN2XXX
Our custodian: Global Custody Example

=== Document 2 of 9: sese.024-style status advice, 02/18/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST8946815215</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-18T09:26:30Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO36661167</AcctOwnrTxId><AcctSvcrTxId>CST8946815215</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>PART</Cd></Cd></Rsn></Pdg></SttlmSts>
  <PrtlSttlm>
   <SttldQty><Unit>18500</Unit></SttldQty>
   <RmngQty><Unit>22400</Unit></RmngQty>
  </PrtlSttlm>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>FREE</Pmt>
   <FinInstrmId><ISIN>ZZQ7ICYCFVP4</ISIN></FinInstrmId>
   <SttlmQty><Unit>40900</Unit></SttlmQty>
   <TradDt>2026-02-17</TradDt>
   <SttlmDt>2026-02-18</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>ZJIQZZV6001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 9: MT548-style status advice, 2026-02-18, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-02-18 01:37:49 (local)
{1:F01TWBQZZT6XXXX0000000000}{2:O548OUAHZZW6XXXXN}{4:
:16R:GENL
:20C::SEME//S1832880699
:23G:INST
:16R:LINK
:20C::RELA//BO36661167
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQ7ICYCFVP4
:36B::SETT//UNIT/40900,
:98A::SETT//20260218
:16S:SETTRAN
-}

=== Document 4 of 9: Settlement instruction summary, 02/17/2026, Settlement system export ===
Our reference: BO36661167
Instruction status: SENT
Replaces: INS98758985 (cancelled)
Fund / client: Mockford Pension Fund
Executing broker: Sampleton Brokers
Settlement type: RFP
ISIN: ZZQ7ICYCFVP4
Security: TEMPLEBY UTILITIES COM
Quantity: 40900 UNITS
Settlement amount: n/a (free of payment)
Trade date: February 17, 2026
Intended settlement date: February 18, 2026
Counterparty delivering agent: ZJIQZZV6001
Place of settlement (PSET): CSDUZZN2XXX
Our custodian: Global Custody Example

=== Document 5 of 9: sese.024-style status advice, 2026-02-17, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST1913140824</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-17T11:03:09Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS98758985</AcctOwnrTxId><AcctSvcrTxId>CST1913140824</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANS</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQ7ICYCFVP4</ISIN></FinInstrmId>
   <SttlmQty><Unit>40400</Unit></SttlmQty>
   <SttlmDt>2026-02-18</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 9: sese.024-style status advice, February 18, 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3665355173</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-18T08:53:46Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO36661167</AcctOwnrTxId><AcctSvcrTxId>CST3665355173</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>CYCL</Cd></Cd></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQ7ICYCFVP4</ISIN></FinInstrmId>
   <SttlmQty><Unit>40900</Unit></SttlmQty>
   <SttlmDt>2026-02-18</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 9: MT548-style status advice, 2026-02-17, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-02-17 23:44:09
{1:F01TWBQZZT6XXXX0000000000}{2:O548OUAHZZW6XXXXN}{4:
:16R:GENL
:20C::SEME//CST5779735748
:23G:INST
:98C::PREP//20260217234014
:16R:LINK
:20C::RELA//BO36661167
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQ7ICYCFVP4
:36B::SETT//UNIT/40900,
:98A::SETT//20260218
:16S:SETTRAN
-}

=== Document 8 of 9: sese.024-style status advice, February 18, 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC6482320990</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-18T15:41:15Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO36661167</AcctOwnrTxId><AcctSvcrTxId>GC6482320990</AcctSvcrTxId></TxId>
  <SttlmSts><Sttld/></SttlmSts>
  <PrtlSttlm>
   <SttldQty><Unit>40900</Unit></SttldQty>
   <RmngQty><Unit>0</Unit></RmngQty>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQ7ICYCFVP4</ISIN></FinInstrmId>
   <SttlmQty><Unit>40900</Unit></SttlmQty>
   <SttlmDt>2026-02-18</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 9 of 9: MT548-style status advice, 2026-02-17, Global Custody Example via SWIFT ===
RCVD 2026-02-17 10:05:09 INPUT QUEUE CUSTODY-IN
{1:F01TWBQZZT6XXXX0000000000}{2:O548OUAHZZW6XXXXN}{4:
:16R:GENL
:20C::SEME//CST5486667107
:23G:INST
:16R:LINK
:20C::RELA//INS98758985
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DQUA
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQ7ICYCFVP4
TEMPLEBY UTILITIES COM
:36B::SETT//UNIT/40400,
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//FREE
:98A::SETT//20260218
:98A::TRAD//20260217
:16R:SETPRTY
:95P::DEAG//ZJIQZZV6001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN2XXX
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "BO36661167", "source_document": 4}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZQ7ICYCFVP4", "source_document": 4}, "settlement_type": {"value": "RFP", "source_document": 4}, "quantity": {"value": "40900", "source_document": 4}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-02-17", "source_document": 4}, "intended_settlement_date": {"value": "2026-02-18", "source_document": 4}, "counterparty_bic": {"value": "ZJIQZZV6001", "source_document": 4}, "place_of_settlement": {"value": "CSDUZZN2XXX", "source_document": 4}, "status_timeline": [{"status": "unmatched", "reason_codes": ["DQUA"], "timestamp": "2026-02-17T23:44:09", "source_document": 7}, {"status": "matched", "reason_codes": [], "timestamp": "2026-02-18T01:37:49", "source_document": 3}, {"status": "pending", "reason_codes": ["CYCL"], "timestamp": "2026-02-18T08:53:46", "source_document": 6}, {"status": "partially_settled", "reason_codes": ["PART"], "timestamp": "2026-02-18T09:26:30", "source_document": 2}, {"status": "settled", "reason_codes": [], "timestamp": "2026-02-18T15:41:15", "source_document": 8}], "latest_status": {"value": "settled", "source_document": 8}, "settled_quantity": {"value": "40900", "source_document": 8}, "remaining_quantity": {"value": "0", "source_document": 8}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "instruction_reference", "documents": [1, 4, 5, 9], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "quantity", "documents": [1, 4, 5, 9], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`

## a-extract-r3train-1366 (dispute, layout contacts_first/trans_post, noise correction, forwarded, mixed_date_formats)

```text
=== Document 1 of 5: Branch visit note, September 25, 2026, Branch ===
BRANCH VISIT NOTE, September 25, 2026, banker Grace L.
Customer Rhea Fixtureson visited the branch and asked to dispute card transactions.
Customer says: There is a charge from Meridian Car Rental for $570.46 that I do not recognise at all.
Customer says: I still have my card with me, so someone must have used the card number online.
Customer says: I ordered it online.
Customer says: I only noticed it when I checked my banking app this morning.
ID checked. Customer given dispute leaflet.

=== Document 2 of 5: Chat transcript, October 1, 2026, Contact centre ===
Chat session started October 1, 2026 14:13
[14:01] Agent (Tomas): Hi, thanks for contacting us. How can I help today?
[14:02] Rhea: Hi, I need to dispute something on my card.
[14:02] Agent (Tomas): I can help with that. Can you confirm your full name and the first line of your address?
[14:03] Rhea: Rhea Fixtureson, 8487 Sample Lane.
[14:03] Agent (Tomas): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[14:03] Rhea: I am writing again about the charges I reported.
[14:04] Agent (Tomas): Sorry to hear that. Go on.
[14:05] Rhea: This is my second time writing about this.
[14:06] Agent (Tomas): Okay, I am adding that to the case.
[14:07] Rhea: Correction to my earlier message: the Meridian Car Rental charge is $571.46, not $570.46.
[14:09] Rhea: This is on my debit card.
[14:11] Agent (Tomas): Okay, I am adding that to the case.
[14:12] Rhea: I am travelling for work next week but can be reached by email.
[14:14] Rhea: If you need me to fill in a form, please send it to me.
[14:15] Agent (Tomas): Sorry to hear that. Go on.
[14:18] Agent (Tomas): I have raised a dispute for you. You will get an update by email.

=== Document 3 of 5: Statement extract, 08/25/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Rhea Fixtureson
Card number: XXXX-XXXX-XXXX-4526
Closing date: 08/25/2026
Statement period: 07/27/2026 to 08/25/2026
All amounts in USD.

Trans date | Post date  | Description                                 | Amount (USD)
-----------+------------+---------------------------------------------+-------------
07/30/2026 | 07/31/2026 | TST* FERNHILL GARDEN STUBBSVILLE GA         | 140.21      
07/31/2026 | 07/31/2026 | TST* FERNHILL GARDEN CENTRE #3597 GA        | 121.61      
07/31/2026 | 08/01/2026 | CORNER BASKET STUBBSVILLE GA                | 206.41      
08/02/2026 | 08/02/2026 | SQ *CLOUDNEST STORAG STUBBSVILLE GA         | 72.46       
08/03/2026 | 08/03/2026 | SQ *CORNER BASKET GRO #2199 GA              | 139.98      
08/03/2026 | 08/06/2026 | MERIDIAN CAR RENTAL meridian.example GA     | 571.46      
08/07/2026 | 08/08/2026 | PINECREST FITN STUBBSVILLE GA               | 82.49       
08/09/2026 | 08/10/2026 | PAYPAL *LANTERN STREET DINER STUBBSVILLE GA | 45.08       
08/11/2026 | 08/11/2026 | SQ *HARBORVIEW BISTRO STUBBSVILLE GA        | 188.96      
08/12/2026 | 08/12/2026 | SP PINECREST FITNESS CLUB #7031 GA          | 83.80       
08/16/2026 | 08/18/2026 | CLOUDNEST STORAGE PLAN STUBBSVILLE GA       | 49.84       
08/19/2026 | 08/20/2026 | SP LANTERN STREET DINER STUBBSVILLE GA      | 49.54       
08/20/2026 | 08/20/2026 | TIDEWATER APPAREL STUBBSVILLE GA            | 25.77       
08/21/2026 | 08/21/2026 | SP BRIGHTLOOM HOME GOODS STUBBSVILLE GA     | 344.65      
08/22/2026 | 08/22/2026 | PAYPAL *READWISE DIGITA STUBBSVILLE GA      | 78.67       
08/23/2026 | 08/23/2026 | CEDARLINE STREAMING STUBBSVILLE GA          | 58.08       
08/23/2026 | 08/23/2026 | CEDARLINE STREAMING STUBBSVILLE GA          | 21.61       
08/23/2026 | 08/23/2026 | TST* PRAIRIE GAS AN STUBBSVILLE GA          | 71.58       
08/22/2026 | 08/24/2026 | PINECREST FITNESS STUBBSVILLE GA            | 29.57

=== Document 4 of 5: Merchant reply, 2026-10-02, Meridian Car Rental ===
FYI, see below.

---------- Forwarded message ----------
From: Rhea Fixtureson <rfixtureson@example.net>
Date: October 3, 2026

> From: care@meridian.example
> To: rfixtureson@example.net
> Date: 2026-10-02
> Subject: Your request
>
> Dear Rhea Fixtureson,
>
> Thank you for contacting Meridian Car Rental customer care about your order.
> After review, we are unable to offer a refund for this purchase.
> We value your custom and have passed your comments to the team concerned.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-892832
>
> Kind regards,
> Meridian Car Rental Customer Care

=== Document 5 of 5: Card status screen, 2026-08-03, Cardholder upload ===
Card XXXX-XXXX-XXXX-4526 status: BLOCKED
Block reason: suspected fraud
Blocked on: 2026-09-25
Replacement card ordered.
```

Gold: `{"cardholder_name": {"value": "Rhea Fixtureson", "source_document": 3}, "card_last4": {"value": "4526", "source_document": 3}, "card_rail": {"value": "debit", "source_document": 2}, "statement_date": {"value": "2026-08-25", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "branch", "source_document": 1}, "notice_date": {"value": "2026-09-25", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-08-03", "source_document": 3}, "posting_date": {"value": "2026-08-06", "source_document": 3}, "amount": {"value": "571.46", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "MERIDIAN CAR RENTAL meridian.example GA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 4}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-10-24", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-10-09", "resolve_by": "2026-11-09"}]}`

## b-code-r3train-0925 (complaint_us, layout web_form, noise name_variant)

```text
=== Document 1 of 4: Web form, May 28, 2026, Complaints web form ===
Online complaint form
Submitted: 05/28/2026 13:23
Name: Cleo Notreal
Email: cleo.notreal@example.org
Product: checking account
Describe your complaint: This is about my checking account with you. My account number ends 2213. I would like a written reply to this message. My address and phone number have not changed. I have not been able to plan my budget for this month because of this. I use this account for my wages and all my household bills. They ignored the evidence I sent. $76.35 is the amount involved. The main reason I am complaining is this: they ignored the evidence I sent. Please reply by email, as I work shifts and often cannot take calls. I have set out everything below as clearly as I can. I am not good with computers, so I have asked for help to send this. I have been a customer for a long time and I would like to stay one if this is sorted out. I have checked my online banking every day since and nothing has changed. I need you to sort out my account so this stops happening.

=== Document 2 of 4: Call note, 2026-06-04, Contact centre system ===
CALL NOTE | outbound | agent: Kemi Fictor | caller: Dr Notreal | June 4, 2026 12:35
- Outbound call to customer about the open complaint.
- Identity verified.
- Complaint logged under reference CMP-2026-982194.
- Customer asked for written confirmation of the complaint.
- Explained the complaints process and what happens next.
- Customer asked how long the review will take; explained we will write with an update.
- Checked recent transactions with the customer.
- Advised customer we will write within the usual timescale.

=== Document 3 of 4: Email, June 12, 2026, Complaints mailbox ===
From: Cleo Notreal <cnotreal@example.net>
To: complaints@demoridge.example.com
Date: June 12, 2026
Subject: Problem with my account

I have also written down the times and dates of each call I made. I have been a customer for a long time and I would like to stay one if this is sorted out. I can provide more details if you need them.

I have not had any letter from you explaining what happened. Please reply by email, as I work shifts and often cannot take calls. I had to borrow money from family to cover my bills this month.

They keep sending form letters. I raised this when I first saw it. I have kept copies of my statements and screenshots from the app.

I have not been able to plan my budget for this month because of this. I first noticed this on May 11, 2026 when I looked at my statement. If you need to call me, the best time is after six in the evening. I have always kept my account in good order.

I am writing this on my lunch break, so please excuse any mistakes.

Best,
Cleo Notreal
(617) 555-0144

=== Document 4 of 4: Holding reply letter (copy), 15 Jun 2026, Correspondence system ===
Demoridge Card Services
Customer Relations

06/14/2026

Dear Dr Notreal,

Thank you for contacting us on May 28, 2026 about your concerns. We have passed your complaint to our customer relations team.

If anything changes in the meantime, please tell us. We are looking into the points you raised and will write to you again once our review is complete.

If you have any more information, please reply quoting your reference. You can call us on (617) 555-0102 between 8am and 8pm, Monday to Saturday. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

Yours sincerely,
Kemi Fictor
Customer Relations
Demoridge Card Services
```

Gold: `{"code": ["CFPB-CSA-007", "CFPB-MTG-006"]}`

## b-code-r3train-1622 (complaint_us, layout letter, noise quoted_thread)

```text
=== Document 1 of 4: Letter (scanned), 2026-11-05, Post room ===
Yusuf Samplefield
3198 Fixture Way
Fixture City, AZ 00004

2 Nov 2026

Complaints Department
Sampleton National Bank

Dear Sir or Madam,

This is about my home loan with you. The card ends in 1701. Everything I have said here can be checked against your own records. I use this account for my wages and all my household bills.

My partner and I share the household bills, so this has caused real problems for us. Also, the monitoring fee keeps getting taken. I raised this when I first saw it. My address and phone number have not changed.

I first noticed this on October 31, 2026 when I looked at my statement.

Regards,
Yusuf Samplefield

=== Document 2 of 4: Email, November 11, 2026, Complaints mailbox ===
From: Yusuf Samplefield <ysamplefield@example.net>
To: complaints@sampleton.example.com
Date: 2026-11-11
Subject: Formal complaint

Everything I have said here can be checked against your own records. I have also written down the times and dates of each call I made. I spoke to someone on 2026-10-15 who said they would look into it.

My partner and I share the household bills, so this has caused real problems for us. My daughter is helping me write this because I find these things hard to explain. I tried to sort this out myself before making a complaint.

I have set out everything below as clearly as I can.

Regards,
Yusuf Samplefield
(702) 555-0172

=== Document 3 of 4: Case note (internal), 2026-11-16, Case management system ===
Case note added 2026-11-16 by Uma Pseudon (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-671772.
Allocated to the investigations queue.
Next update to the customer due in five working days.
Asked the payments team for the transfer trace.

=== Document 4 of 4: Email, 2026-11-22, Complaints mailbox ===
From: Yusuf Samplefield <yusuf.samplefield@example.org>
To: complaints@sampleton.example.com
Date: 11/22/2026
Subject: Complaint

I am writing again about my complaint from November 2, 2026. I have also written down the times and dates of each call I made. I have always kept my account in good order.

I have attached nothing because your website would not let me upload files. I have read the terms and conditions on your website. My brother is helping me write this because I find these things hard to explain.

Best,
Yusuf Samplefield

On 2026-11-11, Yusuf Samplefield wrote:
> From: Yusuf Samplefield <ysamplefield@example.net>
> To: complaints@sampleton.example.com
> Date: 2026-11-11
> Subject: Formal complaint
>
> Everything I have said here can be checked against your own records. I have also written down the times and dates of each call I made. I spoke to someone on 2026-10-15 who said they would look into it.
>
> My partner and I share the household bills, so this has caused real problems for us. My daughter is helping me write this because I find these things hard to explain. I tried to sort this out myself before making a complaint.
>
> I have set out everything below as clearly as I can.
>
> Regards,
> Yusuf Samplefield
> (702) 555-0172
```

Gold: `{"code": ["CFPB-PL-023"]}`

## b-code-r3train-0820 (complaint_uk, layout letter, noise correction, name_variant, ocr)

```text
=== Document 1 of 5: Letter (scanned), 2026-03-08, Post room ===
[fax copy]
Bram Templeby
15 Placeholder Avenue
Exampleford ZZ99 3LS

3 Mar 2026

Complaints Department
Exampleford Bank plc

Dear Sir or Madam,

I hold a online bank transfer with Exampleford Bank plc. (account ending 9484)

`I am happy to send co.pies of anything you need to see. I have read the terms and conditions on your website. I tried the chat in your app first but it just sent me round in circles.

My rent payment was late due to the outage. I have not been able to plan my budget for this month because of this.

My address and phone number have not changed. Please process my request properly.

Sincerely,
Bram Templeby

=== Document 2 of 5: Letter (scanned), 13 Mar 2026, Post room ===
[scan quality: low]
Bram Templeby
44 Test Court
Mockchester ZZ99 6SD

10/03/2026

Complaints Department
Exampleford Bank plc

To whom it may concern,

I spoke to someone on 2 Mar 2026 who said they would look into it. I am happy to s.end copies of anything you need to see.
`
I use this account for my wages and all my household bills. The problem is that nobody told me how long the checks would take. Sorry, | gave the wrong number before: my card actually ends in 9448, not 9484.

If you need to call me, the best time is after six in the evening. I have also written down the times
and dates of each call I made.

My partner is helping me write this because I find these things hard to explain. I am writing this on my lunch break, so please excuse any mistakes.

Regards,
Bram Templeby

=== Document 3 of 5: Email (outbound), 2026-03-12, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: bram.templeby@example.com
Date: 12/03/2026
Subject: Your complaint

Dear Ms Templeby,

Thank you for contacting us on 03/03/2026 about your concerns. We have logged your complaint under reference CR/6819665. If you need us to write to you in a different way, for example in large print, please let us know.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. If anything changes in the meantime, please tell us. We are sorry to hear about the problems you have described.

A member of our customer relations team, Xia Nullberg, is now handling your complaint. We have enclosed a leaflet that explains how we handle complaints.

Yours sincerely,
Xia Nullberg
Customer Relations
Exampleford Bank plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 5: Call note, 17/03/2026, Contact centre system ===
CALL NOTE | inbound | agent: Xia Nullberg | caller: B. Templeby | 16/03/2026 09:48
- Customer called in.
- Identity verified.
- Confirmed contact preferences: email.
- Advised customer we will write within the usual timescale.

=== Document 5 of 5: Case note (internal), 17/03/2026, Case management system ===
Case note added 2026-03-17 by Xia Nullberg (complaints handler).
Internal note, not customer facing.
Requested statements for the last three months.
Vulnerability check completed; no support needs recorded.
Asked the payments team for the transfer trace.
Reviewed the call recordings from the last month.
```

Gold: `{"code": ["FCA-FPS-02", "FCA-FPS-03"]}`

## b-code-r3train-1377 (complaint_uk, layout email, noise name_variant, quoted_thread, tone)

```text
=== Document 1 of 5: Email, 2026-02-17, Complaints mailbox ===
From: Arlo Nullberg <arlo.nullberg@example.net>
To: complaints@exampleford.example.com
Date: 17/02/2026
Subject: Still not resolved

I hold a e-money account with Exampleford Bank plc. (account ending 7383) I looked at the help pages on your website but they did not cover my situation. I have not been able to plan my budget for this month because of this.

I would like a written reply to this message. I have been a customer for a long time and I would like to stay one if this is sorted out. I work long shifts and I do not have time to keep calling your helpline. The problem is that my balance won't load in the app. £821.25 is the amount involved.

I only realised when I went through my statement line by line. Please reply by email, as I work shifts and often cannot take calls. I have kept copies of my statements and screenshots from the app.

I am happy to send copies of anything you need to see. I have also written down the times and dates of each call I made.

I can provide more details if you need them. I want an apology and some compensation for my time.

I would appreciate a proper answer this time rather than a standard letter.

Regards,
Arlo Nullberg
07700 900655

=== Document 2 of 5: Call note, 2026-02-25, Contact centre system ===
CALL NOTE | inbound | agent: Kemi Ashgrove-Test | caller: Dr Nullberg | 25 Feb 2026 15:53
- Customer called in.
- Identity verified.
- Customer was upset during the call; offered a call back at a better time.
- Advised customer we will write within the usual timescale.

=== Document 3 of 5: Holding reply letter (copy), 27/02/2026, Correspondence system ===
Exampleford Bank plc
Customer Relations

26 Feb 2026

Dear Dr Nullberg,

Thank you for contacting us on 2026-02-17 about your complaint. We have logged your complaint under reference CR/7872134. A member of our customer relations team, Kemi Ashgrove-Test, is now handling your complaint.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. We are sorry to hear about the problems you have described. If anything changes in the meantime, please tell us.

If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Kemi Ashgrove-Test
Customer Relations
Exampleford Bank plc

=== Document 4 of 5: Email, 2026-03-03, Complaints mailbox ===
From: Arlo Nullberg <arlo30@example.net>
To: complaints@exampleford.example.com
Date: 3 Mar 2026
Subject: Formal complaint

I am still waiting for this to be resolved. I have read the terms and conditions on your website.

I spoke to someone on 1 Feb 2026 who said they would look into it. I have not had any letter from you explaining what happened.

I am happy to send copies of anything you need to see. I had to borrow money from family to cover my bills this month. Please reply by email, as I work shifts and often cannot take calls.

I use this account for my wages and all my household bills. I have kept copies of my statements and screenshots from the app.

I would like a written reply to this message. I first noticed this on 2026-02-15 when I looked at my statement.

Regards,
Arlo Nullberg

=== Document 5 of 5: Email, 11 Mar 2026, Complaints mailbox ===
From: Arlo Nullberg <arlo.nullberg@example.org>
To: complaints@exampleford.example.com
Date: 11 Mar 2026
Subject: Problem with my account

I am still waiting for this to be resolved. I tried to sort this out myself before making a complaint. I would like a written reply to this message.

I have been a customer for a long time and I would like to stay one if this is sorted out. I looked at the help pages on your website but they did not cover my situation.

I have been a loyal customer for 12 years and I am honestly disgusted by how this has been handled. Please reply by email, as I work shifts and often cannot take calls. Everything I have said here can be checked against your own records.

I have not had any letter from you explaining what happened. I am happy to send copies of anything you need to see.

I am not good with computers, so I have asked for help to send this. This is the third time I have had to chase this and frankly I am running out of patience.

Thanks,
Arlo Nullberg
07700 900254

On 03/03/2026, Arlo Nullberg wrote:
> From: Arlo Nullberg <arlo30@example.net>
> To: complaints@exampleford.example.com
> Date: 3 Mar 2026
> Subject: Formal complaint
>
> I am still waiting for this to be resolved. I have read the terms and conditions on your website.
>
> I spoke to someone on 1 Feb 2026 who said they would look into it. I have not had any letter from you explaining what happened.
>
> I am happy to send copies of anything you need to see. I had to borrow money from family to cover my bills this month. Please reply by email, as I work shifts and often cannot take calls.
>
> I use this account for my wages and all my household bills. I have kept copies of my statements and screenshots from the app.
>
> I would like a written reply to this message. I first noticed this on 2026-02-15 when I looked at my statement.
>
> Regards,
> Arlo Nullberg
```

Gold: `{"code": ["FCA-EM-01"]}`

## b-code-r3train-1154 (peril, layout classic, noise broken_alignment, subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 12/23/2025, submissions inbox ===
From: Kemi Testwood <kemi28@example.org>
To: submissions@example.com
Date: 12/23/2025
Subject: New business submission - Draftwell Foods LLC - eff 03/01/2026

Hi Noor,

Please find attached our new business submission for Draftwell Foods LLC, which operates wholesale bakery and food distribution from 13 locations.

Lines requested: Commercial Property / Cyber / Inland Marine (contractors equipment)
Proposed effective date: 03/01/2026
Requesting a loss limit of $15,400,000.00 per occurrence and $30,800,000.00 in the annual aggregate for flood and earthquake.

Risk details:
- Values were trended this year; the insured will sign a statement of values.
- Central station fire and burglar alarms at all locations.

Attachments: Schedule of values; Commercial Property loss run; Inland Marine loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Kemi Testwood
Keystone Row Specialty Brokers
(702) 555-0116

=== Document 2 of 5: Schedule of values, 12/23/2025, email attachment ===
Schedule of Values: Draftwell Foods LLC
Values in USD

Loc # | Street Address                                         | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building    | Contents   | Business Income | Total TIV 
------+--------------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+-------------+------------+-----------------+-----------
3 | 1710 Mock Boulevard, Fixture City, AZ 00076 | ISO 2 - Joisted Masonry | Cold Storage | 1939 | 2 | Partial | 2,206,000 | $198,000 | 509,000 | 2,913,000
6 | 2024 Fixture Way, Fixture City, AZ 00072 | Modified Fire Resistive | Cold Storage | 2007 | 1 | Full | 717,000 | 469,000 | $129,000 | $1,315,000
7 | 7684 Fixture Way, Fixture City, AZ 00065 | Non-Combustible | Distribution Center | 2015 | 3 | Yes | 654,000 | 585,000 | $85,000 | 1,324,000
11    | 7347 Sample Lane, Fixture City, AZ 00040               | Fire Resistive          | Retail Store        | 2014       | 1       | 100%        | 1,260,000   | 272,000    | $68,000         | $1,600,000
      | Subtotal AZ (4 locations)                              |                         |                     |            |         |             | 4,837,000   | $1,524,000 | $791,000        | $7,152,000
2     | 3574 Example Street, Placeholder Springs, CO 00070     | Metal Building          | Vacant              | 1960       | 3       | Full        | 194,000     | 0          | $0              | $194,000  
4     | 3661 Mock Boulevard, Placeholder Springs, CO 00061     | ISO 6 - Fire Resistive  | Distribution Center | 1979       | 2       | N           | $1,116,000  | 875,000    | $373,000        | 2,364,000 
9     | 1675 Placeholder Avenue, Placeholder Springs, CO 00078 | Joisted Masonry         | Cold Storage        | 1972       |         | P           | 2,162,000   | $854,000   | $839,000        | $3,855,000
      | Subtotal CO (3 locations)                              |                         |                     |            |         |             | $3,472,000  | $1,729,000 | 1,212,000       | $6,413,000
8     | 2942 Trial Parkway, Stubbsville, GA 00044              | Joisted Masonry         | Vacant              | 2003       |         | P           | $527,000    | 0          | 0               | $527,000  
 | Subtotal GA (1 locations) |  |  |  |  |  | $527,000 | $0 | $0 | 527,000
1     | 3455 Specimen Place, Demo Falls, MN 00016              | Frame                   | Retail Store        | 1961       | 6       | Partial     | 2,058,000   | $1,476,000 | 805,000         | 4,339,000 
10    | 3208 Test Court, Demo Falls, MN 00029                  | Masonry Non-Combustible | Retail Store        | 1950       | 1       | Yes         | 1,155,000   | 743,000    | 444,000         | 2,342,000 
      | Subtotal MN (2 locations)                              |                         |                     |            |         |             | 3,213,000   | 2,219,000  | 1,249,000       | $6,681,000
5 | 491 Test Court, Sampleton, OH 00086 | Tilt-up Concrete | Warehouse | 2000 | 3 | Unk | $224,000 | $70,000 | $77,000 | $371,000
 | Subtotal OH (1 locations) |  |  |  |  |  | 224,000 | $70,000 | 77,000 | $371,000
12    | 1419 Placeholder Avenue, Mockburg, PA 00044            | Frame                   | Retail Store        | 1963       | 1       | N           | $1,824,000  | 943,000    | 61,000          | $2,828,000
      | Subtotal PA (1 locations)                              |                         |                     |            |         |             | $1,824,000  | $943,000   | 61,000          | 2,828,000 
13    | 1939 Example Street, Testville, TX 00088               | Masonry Non-Combustible | Distribution Center | 1943       | 6       | Partial     | $1,399,000  | 1,133,000  | 100,000         | 2,632,000 
      | Subtotal TX (1 locations)                              |                         |                     |            |         |             | 1,399,000   | 1,133,000  | $100,000        | $2,632,000
 | TOTAL |  |  |  |  |  | $15,496,000 | 7,618,000 | $3,490,000 | 26,604,000

=== Document 3 of 5: Commercial Property loss run, 11/09/2025, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Draftwell Foods LLC
Policy: BAP8898247   Terms: 03/01/2021 to 03/01/2026
Valued as of: 11/09/2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve    | Incurred  
----------+--------+-----------+------------+-----------
2021-2022 | 2      | 83,203.00 | 14,004.00  | 97,207.00 
2022-2023 | 0      | 0.00      | 0.00       | 0.00      
2023-2024 | 1      | 51,396.00 | 0.00       | 51,396.00 
2024-2025 | 2      | 30,192.82 | 160,692.75 | 190,885.57
2025-2026 | 1      | 67,585.00 | 78,838.00  | 146,423.00

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                | Status | Paid       | Reserve     | Incurred  
----------+-----------+--------------+--------------------------------------------+--------+------------+-------------+-----------
PR-742302 | 2021-2022 | 12/17/2021   | Spoilage after refrigeration unit failure  | R      | 16,321     | $14,004     | $30,325   
PR-746770 | 2023-2024 | 08/18/2023   | Vandalism - graffiti and broken windows    | C      | 51,396     | 0           | $51,396   
PR-923756 | 2024-2025 | 10/22/2024   | Hailstorm - skylights broken               | Open   | $25,221.82 | $160,692.75 | 185,914.57
PR-988475 | 2024-2025 | 02/20/2025   | Windstorm - siding and signage damage      | C      | 4,971      | 0           | 4,971     
PR220146  | 2025-2026 | 05/25/2025   | Smoke damage from fire at neighboring unit | OPEN   | 67,585     | 78,838      | 146,423   
PR344774  | 2021-2022 | 10/05/2021   | Water damage - burst supply pipe           | CLOSED | $66,882    | $0          | 66,882    

Claims: 6   Total paid: 232,376.82   Total reserve: 253,534.75

=== Document 4 of 5: Inland Marine loss run, 11/09/2025, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - INLAND MARINE
Named insured: Draftwell Foods LLC
Policy: WCP3427867   Terms: 03/01/2021 to 03/01/2026
Valued as of: 11/09/2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 0      | 0.00      | 0.00    | 0.00     
2022-2023 | 0      | 0.00      | 0.00    | 0.00     
2023-2024 | 0      | 0.00      | 0.00    | 0.00     
2024-2025 | 1      | 21,466.00 | 0.00    | 21,466.00
2025-2026 | 0      | 0.00      | 0.00    | 0.00     

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                  | Status | Paid    | Reserve | Incurred
----------+-----------+--------------+------------------------------+--------+---------+---------+---------
IM-435085 | 2024-2025 | 11/28/2024   | Equipment damaged in transit | C      | $21,466 | 0       | $21,466 

Claims: 1   Total paid: 21,466.00   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 12/23/2025, broker ===
Line                | Carrier                      | Expiring term from | Limit          | Premium   
--------------------+------------------------------+--------------------+----------------+-----------
Commercial Property | Mockingbird Assurance Co.    | 03/01/2025         | $26,600,000.00 | $71,900.00
Cyber               | Example Mutual Insurance Co. | 03/01/2025         | $1,000,000     | $83,600.00
Inland Marine       | Example Mutual Insurance Co. | 03/01/2025         | $500,000       | $82,600.00
```

Gold: `{"code": ["PRL-CRM-06", "PRL-EQB-05", "PRL-FIR-06", "PRL-MAR-06", "PRL-WTH-01", "PRL-WTH-04", "PRL-WTR-01"]}`

## b-code-r3val-0002 (complaint_uk, layout email, noise changed_request, quoted_thread)

```text
=== Document 1 of 3: Email, 07/03/2026, Complaints mailbox ===
From: Mara Notreal <mara.notreal@example.org>
To: complaints@demoshire.example.com
Date: 07/03/2026
Subject: Problem with my account

I hold a international transfer with Demoshire Building Society. The card ends in 2098. I have not had any letter from you explaining what happened.

If you need to call me, the best time is after six in the evening. Everything I have said here can be checked against your own records.

I have kept copies of my statements and screenshots from the app. I have been a customer for a long time and I would like to stay one if this is sorted out. I only found out when a direct debit for my rent nearly failed. It's been weeks and my account switch still isn't done. £90.59 is the amount involved.

The problem is that they closed my account and kept my balance. I am certain about this because I checked my records carefully. The main reason I am complaining is this: it's been weeks and my account switch still isn't done. I have checked my online banking every day since and nothing has changed.

I have also written down the times and dates of each call I made. I have set out everything below as clearly as I can. I can provide more details if you need them.

I spoke to someone on 2026-02-19 who said they would look into it. I have not been able to plan my budget for this month because of this.

I expect an apology and compensation for the trouble.

Best,
Mara Notreal

=== Document 2 of 3: Email, 2026-03-09, Complaints mailbox ===
From: Mara Notreal <mara67@example.net>
To: complaints@demoshire.example.com
Date: 2026-03-09
Subject: Formal complaint

I spoke to someone on 23/02/2026 who said they would look into it. I have set out everything below as clearly as I can. I would like a written reply to this message. I first noticed this on 2026-02-16 when I looked at my statement.

I tried to sort this out myself before making a complaint. My balance is now £3,503.29, which is not what it should be.

Also, I keep getting passed between departments. I have never had a problem like this before. I have read the terms and conditions on your website.

I have not been able to plan my budget for this month because of this. My address and phone number have not changed. I have been a customer for a long time and I would like to stay one if this is sorted out.

I have checked my online banking every day since and nothing has changed. I am happy to send copies of anything you need to see.

Having thought about it, I have changed what I am asking for. Please refund the money to my account.

Best,
Mara Notreal
07700 900595

On 2026-03-07, Mara Notreal wrote:
> From: Mara Notreal <mara.notreal@example.org>
> To: complaints@demoshire.example.com
> Date: 07/03/2026
> Subject: Problem with my account
>
> I hold a international transfer with Demoshire Building Society. The card ends in 2098. I have not had any letter from you explaining what happened.
>
> If you need to call me, the best time is after six in the evening. Everything I have said here can be checked against your own records.
>
> I have kept copies of my statements and screenshots from the app. I have been a customer for a long time and I would like to stay one if this is sorted out. I only found out when a direct debit for my rent nearly failed. It's been weeks and my account switch still isn't done. £90.59 is the amount involved.
>
> The problem is that they closed my account and kept my balance. I am certain about this because I checked my records carefully. The main reason I am complaining is this: it's been weeks and my account switch still isn't done. I have checked my online banking every day since and nothing has changed.
>
> I have also written down the times and dates of each call I made. I have set out everything below as clearly as I can. I can provide more details if you need them.
>
> I spoke to someone on 2026-02-19 who said they would look into it. I have not been able to plan my budget for this month because of this.
>
> I expect an apology and compensation for the trouble.
>
> Best,
> Mara Notreal

=== Document 3 of 3: Email (outbound), 2026-03-18, Customer relations ===
From: Customer Relations <customer.relations@demoshire.example.com>
To: mara89@example.com
Date: 2026-03-18
Subject: Your complaint

Dear Mrs Notreal,

Thank you for contacting us on 2026-03-07 about your account. We have logged your complaint under reference CR/3685790. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

If you need us to write to you in a different way, for example in large print, please let us know. A member of our customer relations team, Bram Draftwell, is now handling your complaint. Please keep this letter, as you may need the reference if you contact us again.

We have enclosed a leaflet that explains how we handle complaints.

Yours sincerely,
Bram Draftwell
Customer Relations
Demoshire Building Society

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.
```

Gold: `{"code": ["FCA-PCA-05", "FCA-EM-03", "FCA-PCA-06"]}`

## b-code-r3train-1014 (lob, layout abbrev, noise valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 11/04/2026, submissions inbox ===
From: Rhea Templeby <rhea65@example.net>
To: submissions@example.com
Date: 11/04/2026
Subject: New business submission - Trialby Foods Holdings LLC - eff 12/01/2026

Hi Pia,

Please find attached our new business submission for Trialby Foods Holdings LLC, which operates wholesale bakery and food distribution from 6 locations.

Lines requested: Commercial General Liability and Business Auto
Proposed effective date: 12/01/2026
Requesting limits of $1,000,000.00 per occurrence / $2,000,000.00 general aggregate.

Risk details:
- Several locations are leased; the insured is responsible for the building under the lease.
- Electrical, plumbing and HVAC updated at most locations since 2010.

Attachments: Schedule of values; Commercial Auto loss run; General Liability loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Rhea Templeby
Northgate Insurance Services, Inc.
(312) 555-0137

=== Document 2 of 5: Schedule of values, 11/04/2026, email attachment ===
STATEMENT OF VALUES - Trialby Foods Holdings LLC
Values in USD

Loc | Address                                        | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg      | BPP       | BI/EE     | TIV       
----+------------------------------------------------+-------------------------+---------------------+------+------+---------+-----------+-----------+-----------+-----------
1   | 5023 Example Street, Synthfield, IL 00010      | ISO 2 - Joisted Masonry | Food Processing     | 1940 | 2    | Partial | 717,000   | 401,000   | 221,000   | 1,339,000 
2   | 6955 Fixture Way, Sampleton, OH 00041          | ISO 2 - Joisted Masonry | Warehouse           | 2008 | 1    | No      | 463,000   | 71,000    | 140,000   | 674,000   
3   | 6265 Demo Drive, Fixture City, AZ 00035        | Non-Combustible         | Cold Storage        | 1967 | 1    | N       | 2,107,000 | 498,000   | 66,000    | 2,671,000 
4   | 9730 Specimen Place, Notrealton, NC 00082      | Masonry Non-Combustible | Office              | 2010 | 2    | N       | 1,496,000 | 983,000   | 445,000   | 2,924,000 
5   | 9105 Test Court, Placeholder Springs, CO 00032 | Masonry                 | Cold Storage        | 1942 | 1    | Partial | 683,000   | 394,000   | 171,000   | 1,248,000 
6   | 9166 Stub Close, Synthfield, IL 00077          | Frame                   | Distribution Center |      | 1    | None    | 1,684,000 | 680,000   | 514,000   | 2,878,000 
    | TOTAL                                          |                         |                     |      |      |         | 7,150,000 | 3,027,000 | 1,557,000 | 11,734,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Auto loss run, 10/29/2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL AUTO
Named insured: Trialby Foods Holdings LLC
Policy: PKG8112067   Terms: 12/01/2023 to 12/01/2026
Valued as of: 10/29/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2023-2024 | 0      | 0.00       | 0.00    | 0.00      
2024-2025 | 2      | 109,142.05 | 0.00    | 109,142.05
2025-2026 | 0      | 0.00       | 0.00    | 0.00      

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description            | Status | Paid       | Reserve | Incurred 
----------+-----------+--------------+------------------------+--------+------------+---------+----------
AU-127524 | 2024-2025 | 04/20/2025   | Parked vehicle struck  | CLOSED | $27,764.31 | 0.00    | 27,764.31
AU-949499 | 2024-2025 | 05/21/2025   | Intersection collision | C      | 81,377.74  | $0.00   | 81,377.74

Claims: 2   Total paid: 109,142.05   Total reserve: 0.00

=== Document 4 of 5: General Liability loss run, 09/03/2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Trialby Foods Holdings LLC
Policy: CPP3975481   Terms: 12/01/2023 to 12/01/2026
Valued as of: 09/03/2026

No claims reported for the policy terms shown.

=== Document 5 of 5: Prior coverage summary, 11/04/2026, broker ===
Line              | Carrier                        | Expiring term from | Limit                   | Premium   
------------------+--------------------------------+--------------------+-------------------------+-----------
Commercial Auto   | Testbridge Specialty Insurance | 12/01/2025         | $1,000,000 CSL          | $27,400.00
General Liability | Example Mutual Insurance Co.   | 12/01/2025         | $1,000,000 / $2,000,000 | $31,400.00
```

Gold: `{"code": ["LOB-CA", "LOB-GL"]}`

## b-code-r3train-1332 (complaint_us, layout letter, noise changed_request, name_variant, ocr)

```text
=== Document 1 of 3: Letter (scanned), November 4, 2026, Post room ===
Noor Fixtureson
8847 Synthetic Road
Dcmo Falls, MN 00083.

2026-11-02

Complaints Department
Sampleton National Bank

To whom it may concern,

My account number ends 8838. I use this account for my wages and all my househ'old bills.

I tried to sort this out myself before making a complaint. I had to borrow money from family to cover my bills this mont'h. My dispute on the card was denied. $882.95 is the amount involved.

I
raised this when I first saw it. The problem is that they charged an overdraft fee on prepaid.

I raised this when I first saw it. The main reason I am complaining is this: the problem is that they charged an overdraft fee on prepaid. My address and phone number have not change.d.

I arn happy to send copies of anything you need to see. I' would like compensation for the stress this has caused.

Yours faithfully,
Noor Fixtureson

=== Document 2 of 3: Email, 2026-11-04, Complaints mailbox ===
From: Noor Fixtureson <nfixtureson@example.com>
To: complaints@sampleton.example.com
Date: November 4, 2026
Subject: Still not resolved

My neighbour is helping me write this because I find these things hard to explain. I have checked my online banking every day since and nothing has changed. I noticed this when I checked my online banking at the weekend.

I am not good with computers, so I have asked for help to send this. I have read the terms and conditions on your website.

I have set out everything below as clearly as I can. Having thought about it, I have changed what I am asking for. I want a full refund.

Regards,
Noor Fixtureson

=== Document 3 of 3: Call note, November 13, 2026, Contact centre system ===
CALL NOTE | outbound | agent: Arlo Notreal | caller: NOOR FIXTURESON | 11/13/2026 14:36
- Outbound call to customer about the open complaint.
- Identity verified.
- Customer was upset during the call; offered a call back at a better time.
- Call duration 19 minutes.
- Advised customer we will write within the usual timescale.
```

Gold: `{"code": ["CFPB-PP-002", "CFPB-PP-006"]}`

## b-code-r3train-0052 (lob, layout classic, noise correction, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, June 1, 2026, submissions inbox ===
From: Ines Nullberg <ines25@example.net>
To: submissions@example.com
Date: June 1, 2026
Subject: New business submission - Mockridge Properties LLC - eff July 1, 2026

Hi Cyrus,

Please find attached our new business submission for Mockridge Properties LLC, which operates a portfolio of light industrial and retail buildings from 6 locations.

Lines requested: Commercial Property
Proposed effective date: July 1, 2026
Requesting a loss limit of $21,900,000.00 per occurrence and $43,800,000.00 in the annual aggregate for flood and earthquake.
The commercial auto stays with the incumbent and is not part of this submission.

Risk details:
- Coastal exposure limited to one location; wind deductible 2% acceptable.
- Recent acquisitions are included in the schedule; one location is vacant pending sale.
- Loss control survey from last year is available on request.
- Several locations are leased; the insured is responsible for the building under the lease.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier).
Happy to set up a call with the CFO if helpful.

Thanks,
Ines Nullberg
Harborline Brokerage Group
(808) 555-0196

=== Document 2 of 5: Schedule of values, June 1, 2026, email attachment ===
STATEMENT OF VALUES - Mockridge Properties LLC
Values in USD

Loc # | Street Address                                 | Construction            | Occupancy      | Year Built | Stories | Sprinklered | Building   | Contents   | Business Income | Total TIV 
------+------------------------------------------------+-------------------------+----------------+------------+---------+-------------+------------+------------+-----------------+-----------
001   | 9594 Trial Parkway, Fixture City, AZ 00035     | Frame                   | Medical Office | 1998       | 6       | Full        | 4,097,000  | $3,206,000 | 224,000         | 7,527,000 
002   | 9788 Mock Boulevard, Sampleton, OH 00044       | Masonry                 | Self Storage   | 1963       | 2       | Unk         | 2,499,000  | $2,185,000 | $982,000        | $5,666,000
003   | 8019 Synthetic Road, Stubbsville, GA 00080     | Masonry Non-Combustible | Office         | 1942       | 1       | N           | 5,550,000  | 1,303,000  | $377,000        | $7,230,000
004   | 5419 Trial Parkway, Demo Falls, MN 00063       | Masonry                 | Showroom       |            | 1       | 100%        | 3,172,000  | 1,856,000  | 588,000         | 5,616,000 
005   | 3158 Placeholder Avenue, Mockburg, PA 00061    | Tilt-up Concrete        | Office         | 1966       | 2       | Yes         | 2,343,000  | $1,027,000 | 532,000         | 3,902,000 
006   | 8295 Placeholder Avenue, Stubbsville, GA 00050 | Modified Fire Resistive | Showroom       | 1956       | 6       | Y           | $4,692,000 | 4,117,000  | 0               | $8,809,000
      | TOTAL                                          |                         |                |            |         |             | 22,353,000 | 13,694,000 | $2,703,000      | 38,750,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Property loss run, May 13, 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockridge Properties LLC
Policy: PKG2368392   Terms: July 1, 2025 to July 1, 2026
Valued as of: May 13, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2025-2026 | 10     | 406,680.95 | 35,024.69 | 441,705.64

CLAIM DETAIL
Claim No  | Term      | Date of Loss       | Description                                   | Status | Paid      | Reserve   | Incurred  
----------+-----------+--------------------+-----------------------------------------------+--------+-----------+-----------+-----------
PR-161713 | 2025-2026 | March 9, 2026      | Employee theft of cash receipts               | O      | $2,037.02 | 5,278.21  | 7,315.23  
PR-361979 | 2025-2026 | October 29, 2025   | Smoke damage from fire at neighboring unit    | Closed | $42,714   | $0        | 42,714    
PR-369036 | 2025-2026 | April 16, 2026     | Lightning strike - alarm panel damaged        | C      | 40,040    | $0        | $40,040   
PR-644913 | 2025-2026 | January 4, 2026    | Fire sprinkler pipe leak                      | C      | $137,504  | 0         | 137,504   
PR-657371 | 2025-2026 | February 17, 2026  | Mechanical breakdown of production line motor | C      | 56,892    | $0        | 56,892    
PR172619  | 2025-2026 | September 12, 2025 | Hail damage to roof and HVAC units            | REOPEN | $9,394.10 | 1,918.99  | $11,313.09
PR244227  | 2025-2026 | January 7, 2026    | Floor drain backup                            | OPEN   | $0.00     | 16,711.83 | $16,711.83
PR265137  | 2025-2026 | October 21, 2025   | Hail damage to roof and HVAC units            | C      | 104,516   | 0         | 104,516   
PR558396  | 2025-2026 | December 8, 2025   | Theft of inventory, no sign of forced entry   | O      | 7,516     | $6,942    | 14,458    
PR845928  | 2025-2026 | August 22, 2025    | Electrical breakdown - switchgear failure     | O      | 6,067.83  | 4,173.66  | 10,241.49 

Claims: 10   Total paid: 406,680.95   Total reserve: 35,024.69

=== Document 4 of 5: Commercial Property loss run, April 22, 2026, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockridge Properties LLC
Policy: CPP5372162   Terms: July 1, 2021 to July 1, 2025
Valued as of: April 22, 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 1      | 50,306.31 | 0.00    | 50,306.31
2022-2023 | 0      | 0.00      | 0.00    | 0.00     
2023-2024 | 0      | 0.00      | 0.00    | 0.00     
2024-2025 | 1      | 19,294.00 | 0.00    | 19,294.00

CLAIM DETAIL
Claim No  | Term      | Date of Loss      | Description                     | Status | Paid      | Reserve | Incurred  
----------+-----------+-------------------+---------------------------------+--------+-----------+---------+-----------
PR-859631 | 2021-2022 | February 1, 2022  | Floor drain backup              | CLOSED | 50,306.31 | 0.00    | $50,306.31
PR105833  | 2024-2025 | December 26, 2024 | Employee theft of cash receipts | Closed | $19,294   | $0      | $19,294   

Claims: 2   Total paid: 69,600.31   Total reserve: 0.00

=== Document 5 of 5: Broker follow-up email, June 4, 2026, submissions inbox ===
From: Ines Nullberg <ines25@example.net>
To: submissions@example.com
Date: June 4, 2026
Subject: RE: New business submission - Mockridge Properties LLC

Hi Cyrus,

One correction to the SOV we sent: the contents value for location 004 (5419 Trial Parkway, Demo Falls, MN 00063) should read $1,422,000.00, not $1,856,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Ines Nullberg
Harborline Brokerage Group
```

Gold: `{"code": ["LOB-CP"]}`

## b-code-r3train-0353 (lob, layout abbrev-fwd, noise forwarded, ocr)

```text
=== Document 1 of 4: Broker covering email, 2026-08-01, submissions inbox ===
Please see the customer's email below.

---------- Forwarded message ----------
From: Dana Samplefield <dana.samplefield@example.org>
Date: 2026-08-02

> From: Pia Ashgrove-Test <pia92@example.org>
> To: submissions@example.com
> Date: 2026-08-01
> Subject: New business submission - Exampleton Hardware Co. - eff 2026-09-01
>
> Hi Wren,
>
> Please find attached our new business submission for Exampleton Hardware Co., which operates a chain of hardware and building supply stores from 6 locations.
>
> Lines requested: Commercial Property
> Proposed effective date: 2026-09-01
> Requesting a loss limit of $5,500,000.00 per occurrence and $11,000,000.00 in the annual aggregate for flood and earthquake.
> The umbrella stays with the incumbent and is not part of this submission.
>
> Risk details:
> - Hot work permit program and annual infrared electrical scans in place.
> - Values were trended this year; the insured will sign a statement of values.
> - Coastal exposure limited to one location; wind deductible 2% acceptable.
> - Roofs replaced at the two oldest buildings in the last five years.
>
> Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
> Happy to set up a call with the CFO if helpful.
>
> Thanks,
> Pia Ashgrove-Test
> Lanternhill Specialty Brokers
> (702) 555-0112

=== Document 2 of 4: Schedule of values, 2026-08-01, email attachment ===
Exampleton Hardware Co. - SOV for renewal
Values in USD

Loc | Address                                   | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP       | BI/EE     | TIV       
----+-------------------------------------------+-------------------------+---------------------+------+------+---------+------------+-----------+-----------+-----------
1   | 278 Dummy Terrace, Exampleport, WA 00084  | Joisted Masonry         | Distribution Center | 1968 | 2    | Full    | 2,782,000  | 762,000   | 663,000   | 4,207,000 
2   | 6521 Example Street, Synthfield, IL 00052 | Metal Building          | Distribution Center | 1928 | 3    | Partial | 2,903,000  | 152,000   | 360,000   | 3,415,000 
3   | 2554 Synthetic Road, Synthfield, IL 00030 | Modified Fire Resistive | Retail Store        | 1967 | 2    | None    | 2,030,000  | 1,750,000 | 675,000   | 4,455,000 
4   | 3805 Test Court, Mockburg, PA 00005       | Masonry                 | Distribution Center | 1956 | 1    | Full    | 916,000    | 441,000   | 134,000   | 1,491,000 
5   | 2236 Synthetic Road, Notrealton, NC 00085 | Tilt-up Concrete        | Distribution Center | 1930 | 4    | None    | 791,000    | 87,000    | 192,000   | 1,070,000 
6   | 8422 Demo Drive, Exampleport, WA 00099    | Non-Combustible         | Retail Store        | 1948 | 1    | No      | 667,000    | 542,000   | 0         | 1,209,000 
    | TOTAL                                     |                         |                     |      |      |         | 10,089,000 | 3,734,000 | 2,024,000 | 15,847,000

Business income is 12 months BI/EE.

=== Document 3 of 4: Commercial Property loss run, 2026-07-05, Sample Indemnity Company ===
[fax copy]
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Exampleton Hardware Co.
Policy: WCP5345443   Terms: 2021-09-01 to 2026-09-01
Valued as of: 2026-07-05

SUMMARY BY TERM
Term      | Claims | Paid       | Reservc   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 4     
| 356,260.43 | 0.00      | 356,260.43
2022-2023 | 2      | 315,689.60 | 0.00      | 315,689.60
2023-2024 | 3      | 232,630.22 | 0.00      | 232,630.22
2024-2025 | 1      | 192,829.00 | 0.00      | 192,829.00
2025-2026 | 1      | 0.00       | 33,922.00 | 33,922.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid        | Reserve | Incurred   
----------+-------`----+--------------+----------------------------------------+--------+-------------+---------+------------
PR-203521 | 2021-2022 | 2022-05-11   | Cooking fire in break room             | Closed | 5,317       | 0       | 5,317      
PR-471056 | 2022-2023 | 2023-03-25   | Hail damage to roof and HVAC units     | CLOSED | $95,707     | $0      | $95,707    
PR-613809 | 2024-2025 | 2025-01-23   | Kitchen grease fire  `                  | CLOSED | 192,829     | $0      | $192,829   
PR-864957 | 2022-2023 | 2022-09-03   |
Hail damage to roof and HVAC units     | Closed | $219,982.60 | 0.00    | $219,982.60
PR-895554 | 2023-2024 | 2023-11-27   | Water damage - burst supply pipe       | C      | 56,224.88   | 0.00    | 56,224.88  
PR243676  | 2023-2024 | 2023-09-20   | Burst pipe in ceiling, stock wet       | C      | 164,321     | $0      | 164,321    
PR365989  | 2021-2022 | 2021-09-05   | Roof leak - water damage to inventory  | C      | 22,453.17   | 0.00   
| 22,453.17  
PR450764  | 2025-2026 | 2026-04-11   | Hail damage to roof and HVAC units     | OPEN   | $0          | 33,922  | 33,922     
PR622507  | 2021-2022 | 2022-08-03   | Ice machine supply line leak           | C      | $144,707.26 | 0.00    | 144,707.26 
PR678550  | 2023-2024 | 2024-04-19   | Off-premises power outage, income loss | CLOSED | $12,084.34  | 0.00    | 12,084.34  
PR776162  | 2021-2022 | 2022-06-16   | Lightning strike - alarm panel damaged | CLOSED | $183,783
   | $0      | 183,783    

Claims: 11   Total paid: 1,097,409.25   Total reserve: 33,922.00

=== Document 4 of 4: Prior coverage summary, 2026-08-01, broker ===
Line                | Carrier                  | Expiring term from | Limit          | Premium   
--------------------+--------------------------+--------------------+----------------+-----------
Commercial Property | Sample Indemnity Company | 2025-09-01         | $15,800,000.00 | $50,600.00
Umbrella            | Sample Indemnity Company | 2025-09-01         | $5,000,000     | $33,100.00
```

Gold: `{"code": ["LOB-CP"]}`

## b-extract-r3train-1838 (kyc_loan, layout cover_first, noise ocr)

```text
=== Document 1 of 8: Loan officer note, 06/28/2026, Email from broker ===
To: Underwriting queue
From: Vik Fakenham-Lowe, loan officer

Attached is the application package for Rhea Stubbington and Zora Samplefield.
Requested amount is $55,000.00.
Pay stubs and the bank statement were uploaded by the customer.

=== Document 2 of 8: Application, 2026-06-26, Loan origination system ===
Application reference: LA-2026-566391
Application date: June 24, 2026
Product: Unsecured personal loan
Amount requested: 55,000.00 USD
Purpose: Debt consolidation
Primary applicant 1
  Name: Rhea Stubbington
  Date of birth: January 19, 1964
  Home address: 5794 Example Street
  City / State / ZIP: Fixture City, AZ 00088
  Phone: (201) 555-0112
  Employer: Fakenham-Lowe Dental Studio Holdings Inc.
  Position: Teacher
  Stated annual income (gross): $58,300.00
Co-applicant 2
  Name: Zora Samplefield
  Date of birth: November 19, 1993
  Home address: 1904 Mock Boulevard
  City / State / ZIP: Demo Falls, MN 00025
  Phone: (919) 555-0149
  Employer: Templeby Cabinetry Inc.
  Position: Registered Nurse
  Stated annual income (gross): $99,200.00

Housing: Living with family, monthly payment $1,333.83

Liabilities (monthly payments)
Creditor                | Type           | Balance   | Monthly payment
------------------------+----------------+-----------+----------------
Placeholt Finance       | Credit card    | 31,896.14 | 1,237.60       
Fixtureson Credit Union | Auto loan      | 3,922.68  | 104.09         
Stubbington Finance     | Line of credit | 9,552.31  | 350.79         
Sandboxer Finance       | Student loan   | 18,506.57 | 747.11         
Trialby Finance         | Student loan   | 40,383.41 | 1,931.01       
Quillfeather Bank       | Credit card    | 35,184.60 | 1,716.69       

Assets
  Checking and savings: $3,637.72
  Retirement accounts: $84,762.94

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 3 of 8: Passport scan, June 27, 2026, Mobile app upload ===
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-AFZXSR
Name: RHEA STUBBINGTON
DOB: 19 JAN 1964
Issued: 3 MAY 1996   
Expires: 3 MAY 2006
[image of holder]  [signature]

=== Document 4 of 8: Passport scan, June 26, 2026, Mobile app upload ===
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-VURDS7
Name: ZORA SAMPLEFIELD
DO8: 19 NOV 1993
Issued: 18 NOV 2022    Expires: 18 NOV 2032
[ima.ge of holder]  [signature]

=== Document 5 of 8: Payslip, June 30, 2026, Email from broker ===
Fakenham-Lowe Dental Studio Holdings Inc.
145 Commerce Way, Fixture City, AZ
Employee: Rhea Stubbington    Employee ID: E56091
Pay period: May 1, 2026 - May 31, 2026
Pay date: May 31, 2026    Pay frequency: Monthly

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 28.03 | 4,858.33 | 24,291.65

Deductions         | Current
-------------------+--------
Federal income tax | 534.42 
Social Security    | 301.22 
Medicare           | 70.45  
State income tax   | 108.33 
401(k)             | 242.92 

Gross pay (current): 4,858.33 USD
Net pay: 3,600.99 USD
YTD gross: 24,291.65 USD    YTD net: 18,004.95 USD

=== Document 6 of 8: Earnings statement, June 24, 2026, Mobile app upload ===
Fakenham-Lowe Dental Studio Holdings Inc.
580 Commerce Way, Fixture City, AZ
Employee: Rhea Stubbington    Employee ID: E12428
Pay period: April 1, 2026 - April 30, 2026
Pay date: April 30, 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 28.03 | 4,858.33 | 19,433.32

Deductions         | Current
---`----------------+--------
Federal income tax | 534.42 
Social Security    | 301.22 
Medicare
          | 70.45  
State income tax   | 206.70 
401(k)             | 242.92 

Gross pay (current): $4,858.33
Net pay: $3,502.62
Y'TD gross: $19,433.32    YTD net: $14,010.48

=== Document 7 of 8: Pay stub, June 29, 2026, Secure message attachment ===
Templeby Cabinetry Inc.
965 Commerce Way, Demo Falls, MN
Employee: Zora Samplefield    Employee ID: E34467
Pay period: May 1, 2026 - May 31, 2026
Pay date: May 31, 2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 47.69 | 8,266.67 | 41,333.35
Overtime | 1.45   | 71.53 | 103.90   | 103.90   

Deductions         | Current
-------------------+--------
Federal income tax | 920.76 
Social Security    | 518.98 
Medicare           | 121.37 
State income tax   | 194.97 
401(k)             | 418.53 

Gross pay (current): $8,370.57
Net pay: $6,195.96
YTD gross: $41,437.25    YTD net: $30,672.17

=== Document 8 of 8: Account statement, 06/28/2026, Mobile app upload ===
Example Community Bank (specimen)
Account holder(s): Rhea Stubbington and Zora Samplefield
Checking account ****2795
Statement period: May 2, 2026 to June 1, 2026
Opening balance: $2,770.83

Date         | Description                        | Debit    | Credit   | Balance   
-------------+------------------------------------+----------+----------+-----------
May 3, 2026  | FUEL STOP 228                      | 1,151.43 |          | 1,619.40  
May 3, 2026  | TRANSFER TO SAVINGS                | 79.84    |          | 1,539.56  
May 3, 2026  | UTILITY CO AUTOPAY                 | 1,016.36 |          | 523.20    
May 4, 2026  | GROCERY OUTLET #698                | 483.80   |          | 39.40     
May 5, 2026  | GROCERY OUTLET #795                | 1,338.31 |          | -1,298.91 
May 6, 2026  | GROCERY OUTLET #181                | 866.18   |          | -2,165.09 
May 6, 2026  | STREAMING SVC                      | 808.20   |          | -2,973.29 
May 9, 2026  | CELL PHONE AUTOPAY                 | 567.31   |          | -3,540.60 
May 9, 2026  | TRANSFER TO SAVINGS                | 257.55   |          | -3,798.15 
May 9, 2026  | UTILITY CO AUTOPAY                 | 1,309.24 |          | -5,107.39 
May 10, 2026 | FUEL STOP 319                      | 848.85   |          | -5,956.24 
May 10, 2026 | TRANSFER TO SAVINGS                | 699.01   |          | -6,655.25 
May 11, 2026 | FUEL STOP 585                      | 1,079.59 |          | -7,734.84 
May 11, 2026 | PHARMACY #463                      | 464.82   |          | -8,199.66 
May 13, 2026 | ATM WITHDRAWAL                     | 1,206.25 |          | -9,405.91 
May 15, 2026 | GROCERY OUTLET #722                | 996.57   |          | -10,402.48
May 15, 2026 | PAYROLL DEP TEMPLEBY CABINETRY INC |          | 6,117.33 | -4,285.15 
May 17, 2026 | ATM WITHDRAWAL                     | 1,060.85 |          | -5,346.00 
May 17, 2026 | UTILITY CO AUTOPAY                 | 1,264.14 |          | -6,610.14 
May 18, 2026 | GROCERY OUTLET #107                | 476.76   |          | -7,086.90 
May 19, 2026 | CAR INSURANCE                      | 933.65   |          | -8,020.55 
May 19, 2026 | FUEL STOP 210                      | 1,264.88 |          | -9,285.43 
May 19, 2026 | STREAMING SVC                      | 1,218.46 |          | -10,503.89
May 20, 2026 | PHARMACY #796                      | 534.00   |          | -11,037.89
May 20, 2026 | UTILITY CO AUTOPAY                 | 436.18   |          | -11,474.07
May 21, 2026 | FUEL STOP 969                      | 113.15   |          | -11,587.22
May 21, 2026 | GROCERY OUTLET #360                | 1,374.44 |          | -12,961.66
May 23, 2026 | FUEL STOP 234                      | 1,229.72 |          | -14,191.38
May 24, 2026 | ATM WITHDRAWAL                     | 406.10   |          | -14,597.48
May 24, 2026 | FUEL STOP 214                      | 109.21   |          | -14,706.69
May 24, 2026 | PAYROLL DEP FAKENHAM-LOWE DENTAL S |          | 3,595.17 | -11,111.52
May 24, 2026 | PHARMACY #466                      | 1,022.72 |          | -12,134.24
May 25, 2026 | GROCERY OUTLET #805                | 274.83   |          | -12,409.07
May 25, 2026 | PHARMACY #377                      | 752.42   |          | -13,161.49
May 25, 2026 | RENT PMT ONLINE                    | 646.77   |          | -13,808.26
May 27, 2026 | PHARMACY #790                      | 907.39   |          | -14,715.65
May 29, 2026 | UTILITY CO AUTOPAY                 | 544.89   |          | -15,260.54
May 30, 2026 | CELL PHONE AUTOPAY                 | 870.91   |          | -16,131.45

Closing balance: $-16,131.45
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "55000.00", "source_document": 1}, "loan_purpose": {"value": "debt_consolidation", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "RHEA STUBBINGTON", "source_document": 3}, "date_of_birth": {"value": "1964-01-19", "source_document": 2}, "id_document_type": {"value": "passport", "source_document": 3}, "id_document_number": {"value": "TEST-ID-AFZXSR", "source_document": 3}, "address_line1": {"value": "5794 Example Street", "source_document": 2}, "city": {"value": "Fixture City", "source_document": 2}, "postcode_or_zip": {"value": "00088", "source_document": 2}, "employer": {"value": "Fakenham-Lowe Dental Studio Holdings Inc.", "source_document": 2}}, {"full_name": {"value": "ZORA SAMPLEFIELD", "source_document": 4}, "date_of_birth": {"value": "1993-11-19", "source_document": 2}, "id_document_type": {"value": "passport", "source_document": 4}, "id_document_number": {"value": "TEST-ID-VURDS7", "source_document": 4}, "address_line1": {"value": "1904 Mock Boulevard", "source_document": 2}, "city": {"value": "Demo Falls", "source_document": 2}, "postcode_or_zip": {"value": "00025", "source_document": 2}, "employer": {"value": "Templeby Cabinetry Inc.", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Fakenham-Lowe Dental Studio Holdings Inc.", "amount": "58300.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Templeby Cabinetry Inc.", "amount": "99200.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Fakenham-Lowe Dental Studio Holdings Inc.", "amount": "4858.33", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 1, "payer": "Fakenham-Lowe Dental Studio Holdings Inc.", "amount": "4858.33", "frequency": "monthly", "basis": "gross", "source_document": 6}, {"applicant": 2, "payer": "Templeby Cabinetry Inc.", "amount": "8370.57", "frequency": "monthly", "basis": "gross", "source_document": 7}], "documents": [{"source_document": 1, "type": "cover_note", "date": "UNKNOWN"}, {"source_document": 2, "type": "application_summary", "date": "2026-06-24"}, {"source_document": 3, "type": "identity_document", "date": "1996-05-03"}, {"source_document": 4, "type": "identity_document", "date": "2022-11-18"}, {"source_document": 5, "type": "pay_stub", "date": "2026-05-31"}, {"source_document": 6, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 7, "type": "pay_stub", "date": "2026-05-31"}, {"source_document": 8, "type": "bank_statement", "date": "2026-06-01"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-1521 (kyc_loan, layout upload_order, noise mixed_date_formats, name_variant, ocr)

```text
=== Document 1 of 8: Application summary, November 14, 2026, Loan origination system ===
Application reference: LA-2026-278814
Application date: November 13, 2026
Product: Unsecured personal loan
Amount requested: 14,100.00 USD
Purpose: Debt consolidation
Expected note date: December 27, 2026
Primary applicant 1
  Name: J. Samplefield
  Date of birth: June 21, 1992
  Home address: 8715 Sample Lane
  City / State / ZIP: Fixture City, AZ 00095
  Phone: (617) 555-0142
  Employer: Pseudon Logistics
  Position: Account Executive
  Stated annual income (gross): $157,200.00
Co-applicant 2
  Name: A. Exampleton
  Date of birth: March 14, 1990
  Home address: 8715 Sample Lane
  City / State / ZIP: Fixture City, AZ 00095
  Phone: (512) 555-0156
  Employer: Synthby Data Services Holdings Inc.
  Position: Electrician
  Stated annual income (gross): $65,700.00

Housing: Own with mortgage, monthly payment $2,539.37

Liabilities (monthly payments)
Creditor                | Type           | Balance   | Monthly payment
------------------------+----------------+-----------+----------------
Sandboxer Finance       | Personal loan  | 21,040.09 | 759.03         
Draftwell Card Services | Mortgage       | 41,520.78 | 1,749.63       
Templeby Card Services  | Mortgage       | 23,031.83 | 693.86         
Sandboxer Card Services | Credit card    | 44,126.80 | 1,788.09       
Testwood Bank           | Line of credit | 47,141.71 | 1,236.20       
Mockford Credit Union   | Student loan   | 40,748.45 | 839.50         

Assets
  Checking and savings: $23,364.49
  Retirement accounts: $21,071.83

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 2 of 8: Earnings statement, November 14, 2026, Branch scan ===
Pseudon Logistics Partners LLC
745 Commerce Way, Fixture City, AZ
Employee: Jory Samplefield    Employee ID: E28317
Pay period: September 1, 2026 - September 30, 2026
Pay date: September 30, 2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate  | Current   | YTD       
---------+--------+-------+-----------+-----------
Regular  | 173.33 | 75.58 | 13,100.00 | 117,900.00

Deductions         | Current 
-------------------+---------
Federal income tax | 1,441.00
Social Security    | 812.20  
Medicare           | 189.95  
State income tax   | 528.72  
401(k)             | 393.00  

Gross pay (current): $13,100.00
Net pay: $9,735.13
YTD gross: $117,900.00    YTD net: $87,616.17

=== Document 3 of 8: Verification of employment letter, 2026-11-15, Email from employer ===
Pseudon Logistics Partners LLC
Human Resources | hr@pseudon.example.com

2026-11-08

To whom it may concern,

This letter confirms that Jory Samplefield has been employed by Pseudon Logistics Partners LLC since 2017-07-05 as a full-time Account Executive. Annual base compensation is $157,200.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Sami Specimen
HR Generalist

=== Document 4 of 8: Earnings statement, 11/14/2026, Customer upload portal ===
Pseudon Logistics Partners LLC
880 Commerce Way, Fixture City, AZ
Employee: Jory Samplefield    Employee ID: E25299
Pay period: 1 Oct 2026 - 31 Oct 2026
Pay date: 31 Oct 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate  | Current   | YTD       
---------+--------+-------+-----------+-----------
Regular  | 173.33 | 75.58 | 13,100.00 | 131,000.00

Deductions         | Current 
-------------------+---------
Federal income tax | 1,441.00
Social Security    | 812.20  
Medicare           | 189.95  
State income tax   | 298.36  

Gross pay (current): $13,100.00
Net pay: $10,358.49
YTD gross: $131,000.00    YTD net: $103,584.90

=== Document 5 of 8: Pay stub, 2026-11-18, Mobile app upload ===
Synthby Data Services Holdings Inc.
762 Commerce Way, Fixture City, AZ
Employee: Arlo Exampleton    Employee ID: E24527
Pay period: September 1, 2026 - September 30, 2026
Pay date: September 30, 2026    Pay frequency: Monthly

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 31.59 | 5,475.00 | 49,275.00

Deductions         | Current
-------------------+--------
Federal income tax | 602.25 
Social Security    | 339.45 
Medicare           | 79.39  
State income tax   | 121.14 

Gross pay (current): 5,475.00 USD
Net pay: 4,332.77 USD
YTD gross: 49,275.00 USD    YTD net: 38,994.93 USD

=== Document 6 of 8: Driver's license scan, 2026-11-13, Mobile app upload ===
STATE OF AZ  DRIVER LICENSE
DL NO: TEST-ID-DDWDK4
Name: JORY SAMPLEFIELD
DOB: 06/21/1992
ADDRESS: 8715 SAMPLE LANE, F.IXTURE CITY AZ 00095
CLASS: D  SEX: M  HGT: 5-10
Issued: 09/17/2019    Expires:` 09/17/2027
[image of holder]  [signatur.e]

=== Document 7 of 8: Driver's license scan, 11/16/2026, Mobile app upload ===
STATE OF AZ  DRIVER LICENSE
DL NO: TEST-ID-M8A663
Name: ARLO EXAMPLETON
DOB: 1990-03-14
ADDRESS: 8715 SAMPLE LANE, FIXTURE CITY AZ 00095
CLASS: D  SEX: F  HGT: 5-06'
Issued`: 2008-09-27    Expires: 2016-09-27
[image of holder]  [signature]

=== Document 8 of 8: Bank statement, 11/15/2026, Secure message attachment ===
Example Community Bank (specimen)
Account holder(s): Jory Samplefield and Arlo Exampleton
Checking account ****3961
Statement period: September 12, 2026 to October 12, 2026
Opening balance: $2,615.93

Date               | Description                        | Debit    | Credit   | Balance  
-------------------+------------------------------------+----------+----------+----------
September 13, 2026 | FUEL STOP 914                      | 18.59    |          | 2,597.34 
September 14, 2026 | PHARMACY #516                      | 171.71   |          | 2,425.63 
September 14, 2026 | STREAMING SVC                      | 593.13   |          | 1,832.50 
September 17, 2026 | GROCERY OUTLET #644                | 116.92   |          | 1,715.58 
September 17, 2026 | GROCERY OUTLET #960                | 443.08   |          | 1,272.50 
September 17, 2026 | PHARMACY #774                      | 1,155.80 |          | 116.70   
September 18, 2026 | CELL PHONE AUTOPAY                 | 819.42   |          | -702.72  
September 18, 2026 | RENT PMT ONLINE                    | 1,194.65 |          | -1,897.37
September 19, 2026 | ATM WITHDRAWAL                     | 463.74   |          | -2,361.11
September 20, 2026 | TRANSFER TO SAVINGS                | 635.82   |          | -2,996.93
September 20, 2026 | UTILITY CO AUTOPAY                 | 525.65   |          | -3,522.58
September 22, 2026 | PHARMACY #159                      | 1,037.99 |          | -4,560.57
September 22, 2026 | RENT PMT ONLINE                    | 1,155.04 |          | -5,715.61
September 22, 2026 | UTILITY CO AUTOPAY                 | 391.20   |          | -6,106.81
September 23, 2026 | PAYROLL DEP SYNTHBY DATA SERVICES  |          | 4,051.50 | -2,055.31
September 25, 2026 | UTILITY CO AUTOPAY                 | 695.25   |          | -2,750.56
September 28, 2026 | PHARMACY #780                      | 978.52   |          | -3,729.08
September 29, 2026 | FUEL STOP 730                      | 965.68   |          | -4,694.76
October 1, 2026    | ATM WITHDRAWAL                     | 248.17   |          | -4,942.93
October 2, 2026    | TRANSFER TO SAVINGS                | 770.07   |          | -5,713.00
October 4, 2026    | PAYROLL DEP PSEUDON LOGISTICS PART |          | 9,694.00 | 3,981.00 
October 6, 2026    | CAR INSURANCE                      | 824.76   |          | 3,156.24 
October 7, 2026    | ATM WITHDRAWAL                     | 893.37   |          | 2,262.87 
October 7, 2026    | PHARMACY #269                      | 1,010.29 |          | 1,252.58 
October 8, 2026    | TRANSFER TO SAVINGS                | 662.05   |          | 590.53   
October 10, 2026   | CELL PHONE AUTOPAY                 | 148.35   |          | 442.18   
October 11, 2026   | CAR INSURANCE                      | 859.08   |          | -416.90  
October 11, 2026   | GROCERY OUTLET #184                | 951.28   |          | -1,368.18

Closing balance: $-1,368.18
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "14100.00", "source_document": 1}, "loan_purpose": {"value": "debt_consolidation", "source_document": 1}, "note_date": {"value": "2026-12-27", "source_document": 1}, "applicants": [{"full_name": {"value": "JORY SAMPLEFIELD", "source_document": 6}, "date_of_birth": {"value": "1992-06-21", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 6}, "id_document_number": {"value": "TEST-ID-DDWDK4", "source_document": 6}, "address_line1": {"value": "8715 Sample Lane", "source_document": 1}, "city": {"value": "Fixture City", "source_document": 1}, "postcode_or_zip": {"value": "00095", "source_document": 1}, "employer": {"value": "Pseudon Logistics", "source_document": 1}}, {"full_name": {"value": "ARLO EXAMPLETON", "source_document": 7}, "date_of_birth": {"value": "1990-03-14", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 7}, "id_document_number": {"value": "TEST-ID-M8A663", "source_document": 7}, "address_line1": {"value": "8715 Sample Lane", "source_document": 1}, "city": {"value": "Fixture City", "source_document": 1}, "postcode_or_zip": {"value": "00095", "source_document": 1}, "employer": {"value": "Synthby Data Services Holdings Inc.", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Pseudon Logistics", "amount": "157200.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Synthby Data Services Holdings Inc.", "amount": "65700.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Pseudon Logistics Partners LLC", "amount": "13100.00", "frequency": "monthly", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Pseudon Logistics Partners LLC", "amount": "157200.00", "frequency": "annual", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Pseudon Logistics Partners LLC", "amount": "13100.00", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 2, "payer": "Synthby Data Services Holdings Inc.", "amount": "5475.00", "frequency": "monthly", "basis": "gross", "source_document": 5}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-11-13"}, {"source_document": 2, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 3, "type": "employer_letter", "date": "2026-11-08"}, {"source_document": 4, "type": "pay_stub", "date": "2026-10-31"}, {"source_document": 5, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 6, "type": "identity_document", "date": "2019-09-17"}, {"source_document": 7, "type": "identity_document", "date": "2008-09-27"}, {"source_document": 8, "type": "bank_statement", "date": "2026-10-12"}], "consistency": [{"field": "applicants[0].full_name", "documents": [1, 6], "authoritative_document": 6, "rule": "identity_document_wins"}, {"field": "applicants[1].full_name", "documents": [1, 7], "authoritative_document": 7, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-0121 (submission, layout abbrev, noise stale_total, subtotal_rows)

```text
=== Document 1 of 4: Broker covering email, 6 Jul 2026, submissions inbox ===
From: Gale Mockford <gale.mockford@example.com>
To: submissions@example.com
Date: 6 Jul 2026
Subject: New business submission - Draftwell Printing Holdings LLC - eff 1 Sep 2026

Hi Zora,

Please find attached our new business submission for Draftwell Printing Holdings LLC, which operates commercial printing and packaging from 20 locations.

Lines requested: Property, Workers' Comp, GL
Proposed effective date: 1 Sep 2026
Requesting a loss limit of $17,100,000.00 per occurrence and $34,200,000.00 in the annual aggregate for flood and earthquake.
The commercial auto and umbrella stay with the incumbent and are not part of this submission.

Risk details:
- Several locations are leased; the insured is responsible for the building under the lease.
- Loss control survey from last year is available on request.
- Insured carries its own maintenance staff and a written loss control program.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Gale Mockford
Ridgeway Insurance Services, Inc.
(808) 555-0156

=== Document 2 of 4: Schedule of values, 6 Jul 2026, email attachment ===
Draftwell Printing Holdings LLC - SOV for renewal
Values in USD

Loc | Address                                           | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP       | BI/EE     | TIV       
----+---------------------------------------------------+-------------------------+---------------------+------+------+---------+------------+-----------+-----------+-----------
10  | 9625 Mock Boulevard, Fixture City, AZ 00068       | Non-Combustible         | Light Manufacturing | 1964 | 3    | P       | 866,000    | 144,000   | 328,000   | 1,338,000 
11  | 7009 Sample Lane, Fixture City, AZ 00039          | Modified Fire Resistive | Office              |      | 2    | Yes     | 1,115,000  | 889,000   | 385,000   | 2,389,000 
    | Subtotal AZ (2 locations)                         |                         |                     |      |      |         | 1,981,000  | 1,033,000 | 713,000   | 3,727,000 
12  | 4655 Trial Parkway, Placeholder Springs, CO 00058 | Frame                   | Light Manufacturing | 1981 | 4    | None    | 485,000    | 43,000    | 0         | 528,000   
14  | 6549 Stub Close, Placeholder Springs, CO 00062    | Tilt-up Concrete        | Office              | 1974 | 1    | Full    | 2,007,000  | 1,187,000 | 96,000    | 3,290,000 
15  | 6838 Sample Lane, Placeholder Springs, CO 00038   | ISO 6 - Fire Resistive  | Warehouse           | 1978 | 2    | Y       | 803,000    | 302,000   | 0         | 1,105,000 
    | Subtotal CO (3 locations)                         |                         |                     |      |      |         | 3,295,000  | 1,532,000 | 96,000    | 4,923,000 
16  | 6026 Trial Parkway, Demo Falls, MN 00047          | Modified Fire Resistive | Light Manufacturing | 1949 | 4    | Partial | 544,000    | 406,000   | 0         | 950,000   
    | Subtotal MN (1 locations)                         |                         |                     |      |      |         | 544,000    | 406,000   | 0         | 950,000   
1   | 5679 Fixture Way, Notrealton, NC 00069            | ISO 6 - Fire Resistive  | Office              | 1966 | 2    | P       | 2,381,000  | 1,270,000 | 916,000   | 4,567,000 
4   | 1458 Mock Boulevard, Notrealton, NC 00087         | ISO 6 - Fire Resistive  | Vacant              | 1945 |      | N       | 1,242,000  | 0         | 0         | 1,242,000 
6   | 8608 Mock Boulevard, Notrealton, NC 00020         | ISO 6 - Fire Resistive  | Warehouse           | 1930 | 4    | None    | 355,000    | 311,000   | 63,000    | 729,000   
7   | 6968 Demo Drive, Notrealton, NC 00018             | Non-Combustible         | Warehouse           | 2012 | 6    | Partial | 1,968,000  | 274,000   | 349,000   | 2,591,000 
8   | 2614 Fixture Way, Notrealton, NC 00085            | ISO 2 - Joisted Masonry | Warehouse           | 1931 | 3    | P       | 189,000    | 31,000    | 35,000    | 255,000   
9   | 1263 Demo Drive, Notrealton, NC 00060             | Non-Combustible         | Office              | 1971 | 3    |         | 606,000    | 160,000   | 164,000   | 930,000   
20  | 277 Mock Boulevard, Notrealton, NC 00012          | Masonry Non-Combustible | Light Manufacturing | 2007 | 6    | N       | 358,000    | 219,000   | 139,000   | 716,000   
    | Subtotal NC (7 locations)                         |                         |                     |      |      |         | 7,099,000  | 2,265,000 | 1,666,000 | 11,030,000
19  | 2166 Synthetic Road, Sampleton, OH 00010          | ISO 2 - Joisted Masonry | Warehouse           | 1974 | 3    | Full    | 662,000    | 66,000    | 93,000    | 821,000   
    | Subtotal OH (1 locations)                         |                         |                     |      |      |         | 662,000    | 66,000    | 93,000    | 821,000   
2   | 9311 Placeholder Avenue, Mockburg, PA 00039       | Metal Building          | Office              | 1977 | 2    | None    | 3,378,000  | 1,205,000 | 252,000   | 4,835,000 
3   | 9284 Fixture Way, Mockburg, PA 00024              | Fire Resistive          | Warehouse           | 2010 | 4    | Unk     | 2,668,000  | 665,000   | 305,000   | 3,638,000 
5   | 4263 Sample Lane, Mockburg, PA 00074              | Masonry                 | Warehouse           | 2016 | 3    | Yes     | 995,000    | 327,000   | 341,000   | 1,663,000 
    | Subtotal PA (3 locations)                         |                         |                     |      |      |         | 7,041,000  | 2,197,000 | 898,000   | 10,136,000
13  | 1802 Demo Drive, Testville, TX 00047              | Masonry                 | Light Manufacturing | 2019 | 4    | Yes     | 754,000    | 166,000   | 35,000    | 955,000   
    | Subtotal TX (1 locations)                         |                         |                     |      |      |         | 754,000    | 166,000   | 35,000    | 955,000   
17  | 5729 Dummy Terrace, Exampleport, WA 00076         | ISO 3 - Non-Combustible | Warehouse           | 1970 | 3    | None    | 920,000    | 313,000   | 230,000   | 1,463,000 
18  | 1647 Placeholder Avenue, Exampleport, WA 00009    | ISO 6 - Fire Resistive  | Vacant              | 1957 | 2    | None    | 2,974,000  | 0         | 0         | 2,974,000 
    | Subtotal WA (2 locations)                         |                         |                     |      |      |         | 3,894,000  | 313,000   | 230,000   | 4,437,000 
    | TOTAL                                             |                         |                     |      |      |         | 22,436,000 | 7,279,000 | 3,449,000 | 33,164,000

=== Document 3 of 4: Commercial Property loss run, 17 Jun 2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Draftwell Printing Holdings LLC
Policy: BAP3240056   Terms: 1 Sep 2022 to 1 Sep 2026
Valued as of: 17 Jun 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2022-2023 | 2      | 45,854.00  | 9,873.00  | 55,727.00 
2023-2024 | 3      | 235,144.00 | 0.00      | 235,144.00
2024-2025 | 2      | 33,231.24  | 1,503.99  | 34,735.23 
2025-2026 | 2      | 85,071.43  | 11,560.66 | 96,632.09 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid       | Reserve   | Incurred 
----------+-----------+--------------+----------------------------------------+--------+------------+-----------+----------
PR-319817 | 2023-2024 | 2 Feb 2024   | Delivery truck backed into building    | Closed | $24,728    | $0        | 24,728   
PR-335837 | 2025-2026 | 5 Sep 2025   | Freeze-up of plumbing in vacant unit   | Closed | 85,071.43  | $0.00     | 85,071.43
PR-781386 | 2023-2024 | 11 Oct 2023  | Wind damage to roof                    | CLOSED | 138,100    | 0         | $138,100 
PR-971878 | 2022-2023 | 8 Mar 2023   | Lightning strike - alarm panel damaged | R      | $40,202    | 9,873     | 50,075   
PR253619  | 2022-2023 | 28 Oct 2022  | Dishwasher hose leak, floor damage     | C      | $5,652     | 0         | $5,652   
PR359780  | 2024-2025 | 17 Nov 2024  | Sewer backup in basement               | Closed | $31,585.92 | 0.00      | 31,585.92
PR579924  | 2025-2026 | 4 Apr 2026   | Compressor breakdown                   | O      | $0.00      | 11,560.66 | 11,560.66
PR716919  | 2024-2025 | 16 May 2025  | Hail damage to roof and HVAC units     | Open   | $1,645.32  | 1,503.99  | 3,149.31 
PR875821  | 2023-2024 | 24 Sep 2023  | Canopy collapse under ice and snow     | C      | $72,316    | 0         | $72,316  

Claims: 9   Total paid: 399,300.67   Total reserve: 22,937.65

=== Document 4 of 4: Prior coverage summary, 6 Jul 2026, broker ===
Line                 | Carrier                        | Expiring term from | Limit                   | Premium   
---------------------+--------------------------------+--------------------+-------------------------+-----------
Commercial Auto      | Mockingbird Assurance Co.      | 1 Sep 2025         | $1,000,000 CSL          | $40,000.00
Commercial Property  | Example Mutual Insurance Co.   | 1 Sep 2025         | $37,000,000.00          | $16,800.00
General Liability    | Testbridge Specialty Insurance | 1 Sep 2025         | $1,000,000 / $2,000,000 | $16,700.00
Umbrella             | Mockingbird Assurance Co.      | 1 Sep 2025         | $5,000,000              | $69,200.00
Workers Compensation | Example Mutual Insurance Co.   | 1 Sep 2025         | Statutory / $1,000,000  | $24,700.00
```

Gold: `{"insured_name": {"value": "Draftwell Printing Holdings LLC", "source_document": 1}, "broker_name": {"value": "Ridgeway Insurance Services, Inc.", "source_document": 1}, "effective_date": {"value": "2026-09-01", "source_document": 1}, "line_of_business": {"value": "Property, Workers' Comp, GL", "source_document": 1}, "requested_limit": {"value": "17100000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "5679 Fixture Way, Notrealton, NC 00069", "construction": "ISO 6 - Fire Resistive", "occupancy": "Office", "year_built": "1966", "stories": "2", "sprinklered": "partial", "building_value": "2381000.00", "contents_value": "1270000.00", "business_income_value": "916000.00", "source_document": 2}, {"location_number": "2", "address": "9311 Placeholder Avenue, Mockburg, PA 00039", "construction": "Metal Building", "occupancy": "Office", "year_built": "1977", "stories": "2", "sprinklered": "no", "building_value": "3378000.00", "contents_value": "1205000.00", "business_income_value": "252000.00", "source_document": 2}, {"location_number": "3", "address": "9284 Fixture Way, Mockburg, PA 00024", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "2010", "stories": "4", "sprinklered": "UNKNOWN", "building_value": "2668000.00", "contents_value": "665000.00", "business_income_value": "305000.00", "source_document": 2}, {"location_number": "4", "address": "1458 Mock Boulevard, Notrealton, NC 00087", "construction": "ISO 6 - Fire Resistive", "occupancy": "Vacant", "year_built": "1945", "stories": "UNKNOWN", "sprinklered": "no", "building_value": "1242000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "5", "address": "4263 Sample Lane, Mockburg, PA 00074", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "2016", "stories": "3", "sprinklered": "yes", "building_value": "995000.00", "contents_value": "327000.00", "business_income_value": "341000.00", "source_document": 2}, {"location_number": "6", "address": "8608 Mock Boulevard, Notrealton, NC 00020", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1930", "stories": "4", "sprinklered": "no", "building_value": "355000.00", "contents_value": "311000.00", "business_income_value": "63000.00", "source_document": 2}, {"location_number": "7", "address": "6968 Demo Drive, Notrealton, NC 00018", "construction": "Non-Combustible", "occupancy": "Warehouse", "year_built": "2012", "stories": "6", "sprinklered": "partial", "building_value": "1968000.00", "contents_value": "274000.00", "business_income_value": "349000.00", "source_document": 2}, {"location_number": "8", "address": "2614 Fixture Way, Notrealton, NC 00085", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1931", "stories": "3", "sprinklered": "partial", "building_value": "189000.00", "contents_value": "31000.00", "business_income_value": "35000.00", "source_document": 2}, {"location_number": "9", "address": "1263 Demo Drive, Notrealton, NC 00060", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1971", "stories": "3", "sprinklered": "UNKNOWN", "building_value": "606000.00", "contents_value": "160000.00", "business_income_value": "164000.00", "source_document": 2}, {"location_number": "10", "address": "9625 Mock Boulevard, Fixture City, AZ 00068", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1964", "stories": "3", "sprinklered": "partial", "building_value": "866000.00", "contents_value": "144000.00", "business_income_value": "328000.00", "source_document": 2}, {"location_number": "11", "address": "7009 Sample Lane, Fixture City, AZ 00039", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "UNKNOWN", "stories": "2", "sprinklered": "yes", "building_value": "1115000.00", "contents_value": "889000.00", "business_income_value": "385000.00", "source_document": 2}, {"location_number": "12", "address": "4655 Trial Parkway, Placeholder Springs, CO 00058", "construction": "Frame", "occupancy": "Light Manufacturing", "year_built": "1981", "stories": "4", "sprinklered": "no", "building_value": "485000.00", "contents_value": "43000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "13", "address": "1802 Demo Drive, Testville, TX 00047", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "2019", "stories": "4", "sprinklered": "yes", "building_value": "754000.00", "contents_value": "166000.00", "business_income_value": "35000.00", "source_document": 2}, {"location_number": "14", "address": "6549 Stub Close, Placeholder Springs, CO 00062", "construction": "Tilt-up Concrete", "occupancy": "Office", "year_built": "1974", "stories": "1", "sprinklered": "yes", "building_value": "2007000.00", "contents_value": "1187000.00", "business_income_value": "96000.00", "source_document": 2}, {"location_number": "15", "address": "6838 Sample Lane, Placeholder Springs, CO 00038", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1978", "stories": "2", "sprinklered": "yes", "building_value": "803000.00", "contents_value": "302000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "16", "address": "6026 Trial Parkway, Demo Falls, MN 00047", "construction": "Modified Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "1949", "stories": "4", "sprinklered": "partial", "building_value": "544000.00", "contents_value": "406000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "17", "address": "5729 Dummy Terrace, Exampleport, WA 00076", "construction": "ISO 3 - Non-Combustible", "occupancy": "Warehouse", "year_built": "1970", "stories": "3", "sprinklered": "no", "building_value": "920000.00", "contents_value": "313000.00", "business_income_value": "230000.00", "source_document": 2}, {"location_number": "18", "address": "1647 Placeholder Avenue, Exampleport, WA 00009", "construction": "ISO 6 - Fire Resistive", "occupancy": "Vacant", "year_built": "1957", "stories": "2", "sprinklered": "no", "building_value": "2974000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "19", "address": "2166 Synthetic Road, Sampleton, OH 00010", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1974", "stories": "3", "sprinklered": "yes", "building_value": "662000.00", "contents_value": "66000.00", "business_income_value": "93000.00", "source_document": 2}, {"location_number": "20", "address": "277 Mock Boulevard, Notrealton, NC 00012", "construction": "Masonry Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "2007", "stories": "6", "sprinklered": "no", "building_value": "358000.00", "contents_value": "219000.00", "business_income_value": "139000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-10-28", "cause": "Dishwasher hose leak, floor damage", "paid": "5652.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2023-03-08", "cause": "Lightning strike - alarm panel damaged", "paid": "40202.00", "reserved": "9873.00", "status": "reopened", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2023-09-24", "cause": "Canopy collapse under ice and snow", "paid": "72316.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2023-10-11", "cause": "Wind damage to roof", "paid": "138100.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2024-02-02", "cause": "Delivery truck backed into building", "paid": "24728.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2024-11-17", "cause": "Sewer backup in basement", "paid": "31585.92", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2025-05-16", "cause": "Hail damage to roof and HVAC units", "paid": "1645.32", "reserved": "1503.99", "status": "open", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2025-09-05", "cause": "Freeze-up of plumbing in vacant unit", "paid": "85071.43", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-17", "source_document": 3}, {"date_of_loss": "2026-04-04", "cause": "Compressor breakdown", "paid": "0.00", "reserved": "11560.66", "status": "open", "valuation_date": "2026-06-17", "source_document": 3}], "totals": {"location_count": "20", "total_building": "25270000.00", "total_contents": "7978000.00", "total_business_income": "3731000.00", "total_insured_value": "36979000.00", "loss_count": "9", "total_paid": "399300.67", "total_reserved": "22937.65", "total_incurred": "422238.32"}, "consistency": []}`

## b-extract-r3train-1855 (fnol, layout voicemail, noise mixed_date_formats)

```text
=== Document 1 of 3: Voicemail transcript, 02/17/2026, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received 02/17/2026 17:36, length 3m 16s

Hi, this is Arlo Exampleton, my policy number is HO-8493604. I need to report a claim. It happened on 02/15/2026 at about 22:25, at 8002 Dummy Terrace, Exampleport, WA 00097. Basically, groundwater pushing through the slab. I heard it happen and went to look straight away. I have turned off the water and electricity to that part of the house as a precaution. Nobody was hurt. Please call me back on (206) 555-0131. Thanks, bye.

Summary tags: new claim; Loss description: groundwater pushing through the slab

=== Document 2 of 3: Claim acknowledgement, February 18, 2026, Claims system ===
Dear Arlo Exampleton,

Thank you for reporting your loss. We have opened claim C262402470 under policy HO-8493604. Your claim is assigned to Yusuf Nullberg, who will contact you within one business day. You can reach your adjuster directly on (206) 555-0192.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Claims Service Team

=== Document 3 of 3: Contractor estimate, 02/26/2026, Uploaded by insured ===
Stubbington Restoration and Roofing
Phone (206) 555-0172
Estimate for: Arlo Exampleton
Claim: C262402470

Item                             | Qty | Unit price | Amount (USD)
---------------------------------+-----+------------+-------------
Fence panel replacement          | 4   | 1,478.31   | 5,913.24    
Smoke and odor treatment         | 1   | 2,715.57   | 2,715.57    
Window glass replacement         | 12  | 1,273.42   | 15,281.04   
Insulation replacement           | 1   | 9,232.93   | 9,232.93    
Debris removal and haul-away     | 3   | 1,597.97   | 4,793.91    
Electrical inspection            | 4   | 2,604.98   | 10,419.92   
Contents cleaning                | 1   | 15,428.36  | 15,428.36   
Paint walls and ceiling          | 1   | 15,212.40  | 15,212.40   
Gutter and downspout replacement | 12  | 1,006.69   | 12,080.28   
Emergency water extraction       | 1   | 3,425.38   | 3,425.38    
Subtotal                         |     |            | 94,503.03   
Sales tax                        |     |            | 6,615.21    

TOTAL ESTIMATE: $101,118.24
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-8493604", "source_document": 1}, "claim_number": {"value": "C262402470", "source_document": 2}, "insured_name": {"value": "Arlo Exampleton", "source_document": 1}, "date_of_loss": {"value": "2026-02-15", "source_document": 1}, "time_of_loss": {"value": "22:25", "source_document": 1}, "loss_location": {"value": "8002 Dummy Terrace, Exampleport, WA 00097", "source_document": 1}, "loss_description": {"value": "groundwater pushing through the slab", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "101118.24", "source_document": 3}, "contact_phone": {"value": "(206) 555-0131", "source_document": 1}, "consistency": []}`

## b-extract-r3train-0178 (complaint, layout chat, noise name_variant, quoted_thread, tone)

```text
=== Document 1 of 4: Chat transcript, 21/06/2026, Exampleford Bank plc web chat ===
Chat started 21 Jun 2026 08:27
Mara (Exampleford Bank plc): Hello, you are chatting with Mara. How can I help?
Customer (Ines Placeholt): This is about my basic bank account with you.
Customer (Ines Placeholt): (account ending 2426)
Customer (Ines Placeholt): I sent a payment of 2,967.23 GBP on 20 May 2026 and it has still not been credited to my account.
Mara (Exampleford Bank plc): I understand. Please go on.
Customer (Ines Placeholt): Everything I have said here can be checked against your own records.
Customer (Ines Placeholt): Please process my request properly.
Customer (Ines Placeholt): I am really stressed about this and it has kept me up at night.
Mara (Exampleford Bank plc): Thank you, I have passed this to our complaints team.

=== Document 2 of 4: Email (outbound), 29 Jun 2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: ines39@example.org
Date: 2026-06-29
Subject: Your complaint

Dear Dr Placeholt,

Thank you for contacting us on 2026-06-21 about your account. We have logged your complaint under reference CR/6807479. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

Please keep this letter, as you may need the reference if you contact us again. You can call us on 0808 157 0982 between 8am and 8pm, Monday to Saturday. If you need us to write to you in a different way, for example in large print, please let us know.

If anything changes in the meantime, please tell us. We have enclosed a leaflet that explains how we handle complaints.

Yours sincerely,
Gus Stubbington
Customer Relations
Exampleford Bank plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 4: Email, 2026-07-07, Complaints mailbox ===
From: Ines Placeholt <ines40@example.net>
To: complaints@exampleford.example.com
Date: 2026-07-07
Subject: Re: my complaint

I have been a customer for a long time and I would like to stay one if this is sorted out. I tried to sort this out myself before making a complaint.

I am happy to send copies of anything you need to see. I have not been able to plan my budget for this month because of this.

I have kept copies of my statements and screenshots from the app. I spoke to someone on 16/06/2026 who said they would look into it. I use this account for my wages and all my household bills.

I first noticed this on 2026-06-03 when I looked at my statement. I would appreciate a proper answer this time rather than a standard letter.

If you need to call me, the best time is after six in the evening. I have not had any letter from you explaining what happened. I have read the terms and conditions on your website.

My sister is helping me write this because I find these things hard to explain. I would like a written reply to this message.

I have set out everything below as clearly as I can. Everything I have said here can be checked against your own records. I have checked my online banking every day since and nothing has changed.

This is the third time I have had to chase this and frankly I am running out of patience.

Kind regards,
Ines Placeholt
07700 900207

On 29 Jun 2026, Customer Relations wrote:
> From: Customer Relations <customer.relations@exampleford.example.com>
> To: ines39@example.org
> Date: 2026-06-29
> Subject: Your complaint
>
> Dear Dr Placeholt,
>
> Thank you for contacting us on 2026-06-21 about your account. We have logged your complaint under reference CR/6807479. We may need to contact you for more information, and we may ask to see copies of letters or statements you hold.
>
> We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.
>
> Please keep this letter, as you may need the reference if you contact us again. You can call us on 0808 157 0982 between 8am and 8pm, Monday to Saturday. If you need us to write to you in a different way, for example in large print, please let us know.
>
> If anything changes in the meantime, please tell us. We have enclosed a leaflet that explains how we handle complaints.
>
> Yours sincerely,
> Gus Stubbington
> Customer Relations
> Exampleford Bank plc
>
> This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Call note, 08/07/2026, Contact centre system ===
CALL NOTE | outbound | agent: Gus Stubbington | caller: Dr Placeholt | 08/07/2026 11:18
- Outbound call to customer about the open complaint.
- Identity verified.
- Checked recent transactions with the customer.
- Explained the complaints process and what happens next.
- Customer asked how long the review will take; explained we will write with an update.
- Advised customer we will write within the usual timescale.
```

Gold: `{"complainant_name": {"value": "Ines Placeholt", "source_document": 1}, "account_last4": {"value": "2426", "source_document": 1}, "product": {"value": "basic bank account", "source_document": 1}, "firm_reference": {"value": "CR/6807479", "source_document": 2}, "desired_outcome": {"value": "fix_servicing", "source_document": 1}, "issues": [{"issue": "servicing_delay", "evidence_quote": "I sent a payment of 2,967.23 GBP on 20 May 2026 and it has still not been credited to my account.", "amount": "2967.23", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-06-21", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-06-29", "channel": "email", "party": "firm", "source_document": 2}, {"date": "2026-07-07", "channel": "email", "party": "customer", "source_document": 3}, {"date": "2026-07-08", "channel": "phone", "party": "firm", "source_document": 4}], "consistency": []}`

## b-extract-r3train-1340 (submission, layout classic, noise correction)

```text
=== Document 1 of 5: Broker covering email, December 27, 2025, submissions inbox ===
From: Yusuf Testwood <yusuf95@example.org>
To: submissions@example.com
Date: December 27, 2025
Subject: New business submission - Testwood Restaurants Co. - eff March 1, 2026

Hi Rhea,

Please find attached our new business submission for Testwood Restaurants Co., which operates a group of casual dining restaurants from 20 locations.

Lines requested: Property, Umbrella
Proposed effective date: March 1, 2026
Requesting a blanket limit of $52,800,000.00 across all locations.
The workers compensation and commercial auto stay with the incumbent and are not part of this submission.

Risk details:
- Recent acquisitions are included in the schedule; one location is vacant pending sale.
- Values were trended this year; the insured will sign a statement of values.
- Electrical, plumbing and HVAC updated at most locations since 2010.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Yusuf Testwood
Copperleaf Brokerage Group
(512) 555-0100

=== Document 2 of 5: Schedule of values, December 27, 2025, email attachment ===
Testwood Restaurants Co. - SOV for renewal
Values in USD

Loc # | Street Address                                  | Construction            | Occupancy       | Year Built | Stories | Sprinklered | Building   | Contents   | Business Income | Total TIV 
------+-------------------------------------------------+-------------------------+-----------------+------------+---------+-------------+------------+------------+-----------------+-----------
1     | 4853 Specimen Place, Fixture City, AZ 00040     | Metal Building          | Restaurant      | 2007       | 1       | N           | $3,081,000 | 1,691,000  | $234,000        | 5,006,000 
2     | 5402 Fixture Way, Placeholder Springs, CO 00058 | Masonry                 | Warehouse       | 1934       |         | N           | 2,367,000  | 179,000    | $689,000        | $3,235,000
3     | 4066 Stub Close, Sampleton, OH 00052            | Non-Combustible         | Warehouse       | 1966       | 1       | No          | 853,000    | 610,000    | 77,000          | 1,540,000 
4     | 1505 Sample Lane, Placeholder Springs, CO 00039 | Non-Combustible         | Office          | 1980       | 2       | Full        | 2,519,000  | 1,820,000  | 420,000         | 4,759,000 
5     | 3640 Placeholder Avenue, Notrealton, NC 00083   | Joisted Masonry         | Warehouse       | 2007       | 2       | None        | 1,269,000  | $1,109,000 | 50,000          | $2,428,000
6     | 8697 Specimen Place, Sampleton, OH 00009        | Metal Building          | Office          | 2013       | 1       | None        | $491,000   | $324,000   | $93,000         | 908,000   
7     | 8862 Demo Drive, Stubbsville, GA 00026          | Joisted Masonry         | Office          | 1960       | 2       | No          | 1,041,000  | $376,000   | $115,000        | $1,532,000
8     | 1211 Synthetic Road, Stubbsville, GA 00010      | Modified Fire Resistive | Vacant          | 1957       | 3       | N           | 667,000    | 0          | 0               | $667,000  
9     | 2423 Dummy Terrace, Demo Falls, MN 00032        | Metal Building          | Food Processing | 1996       | 3       | 100%        | 197,000    | 126,000    | $54,000         | $377,000  
10    | 380 Sample Lane, Stubbsville, GA 00047          | Joisted Masonry         | Food Processing |            | 3       | Yes         | 2,236,000  | 231,000    | 0               | $2,467,000
11    | 4568 Placeholder Avenue, Mockburg, PA 00027     | ISO 2 - Joisted Masonry | Food Processing | 1930       | 2       | P           | 3,962,000  | $894,000   | $131,000        | 4,987,000 
12    | 8983 Test Court, Fixture City, AZ 00041         | Joisted Masonry         | Restaurant      | 2002       | 6       | None        | $1,870,000 | 569,000    | 123,000         | 2,562,000 
13    | 8360 Specimen Place, Fixture City, AZ 00089     | Metal Building          | Restaurant      | 1972       | 2       | 100%        | 2,989,000  | $2,435,000 | 353,000         | $5,777,000
14    | 5634 Fixture Way, Sampleton, OH 00051           | Metal Building          | Restaurant      | 1986       | 2       | Full        | 1,413,000  | 922,000    | $141,000        | $2,476,000
15    | 1549 Stub Close, Fixture City, AZ 00012         | Modified Fire Resistive | Office          | 1932       | 1       | Partial     | $1,703,000 | 157,000    | 105,000         | 1,965,000 
16    | 1483 Stub Close, Demo Falls, MN 00091           | Non-Combustible         | Food Processing | 1964       | 6       | P           | $2,066,000 | $1,421,000 | 0               | $3,487,000
17    | 9693 Trial Parkway, Exampleport, WA 00034       | Fire Resistive          | Restaurant      | 1931       | 1       | Y           | $521,000   | $89,000    | $95,000         | $705,000  
18    | 3342 Test Court, Placeholder Springs, CO 00084  | Fire Resistive          | Office          |            | 2       | Full        | 1,641,000  | 730,000    | 0               | $2,371,000
19    | 3299 Example Street, Synthfield, IL 00025       | ISO 3 - Non-Combustible | Office          |            | 2       | Yes         | $1,643,000 | $1,431,000 | $425,000        | $3,499,000
20    | 5969 Fixture Way, Exampleport, WA 00053         | Joisted Masonry         | Food Processing | 1967       | 2       | Partial     | $1,042,000 | $618,000   | 397,000         | $2,057,000
      | TOTAL                                           |                         |                 |            |         |             | 33,571,000 | 15,732,000 | 3,502,000       | 52,805,000

=== Document 3 of 5: Commercial Property loss run, December 3, 2025, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Testwood Restaurants Co.
Policy: BAP7396986   Terms: March 1, 2021 to March 1, 2026
Valued as of: December 3, 2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 0      | 0.00       | 0.00      | 0.00      
2022-2023 | 2      | 51,305.25  | 0.00      | 51,305.25 
2023-2024 | 7      | 477,403.71 | 0.00      | 477,403.71
2024-2025 | 4      | 97,781.00  | 29,310.00 | 127,091.00
2025-2026 | 2      | 92,453.16  | 0.00      | 92,453.16 

CLAIM DETAIL
Claim No  | Term      | Date of Loss      | Description                                   | Status   | Paid       | Reserve | Incurred   
----------+-----------+-------------------+-----------------------------------------------+----------+------------+---------+------------
PR-134342 | 2023-2024 | March 30, 2023    | Mechanical breakdown of production line motor | CLOSED   | $37,310    | 0       | 37,310     
PR-173231 | 2025-2026 | July 10, 2025     | Mechanical breakdown of production line motor | C        | 9,025      | 0       | $9,025     
PR-208310 | 2024-2025 | July 11, 2024     | Mechanical breakdown of production line motor | CLOSED   | 35,315     | 0       | $35,315    
PR-255246 | 2022-2023 | June 15, 2022     | Theft of inventory, no sign of forced entry   | Closed   | $5,598.34  | $0.00   | $5,598.34  
PR-524939 | 2023-2024 | March 29, 2023    | Theft of inventory, no sign of forced entry   | Closed   | $44,039    | $0      | 44,039     
PR-700783 | 2023-2024 | November 21, 2023 | Break-in through rear door, stock stolen      | CLOSED   | 1,228      | 0       | $1,228     
PR-761072 | 2022-2023 | August 26, 2022   | Burst pipe in ceiling, stock wet              | Closed   | 45,706.91  | $0.00   | 45,706.91  
PR-769948 | 2023-2024 | June 19, 2023     | Hail damage to roof and HVAC units            | C        | 76,350.27  | 0.00    | $76,350.27 
PR-971574 | 2023-2024 | December 9, 2023  | Lightning strike - alarm panel damaged        | C        | $132,770   | $0      | 132,770    
PR337898  | 2025-2026 | March 19, 2025    | Water damage - burst supply pipe              | CLOSED   | 83,428.16  | 0.00    | $83,428.16 
PR356923  | 2023-2024 | February 7, 2024  | Roof damage from snow load                    | Closed   | 2,279      | $0      | 2,279      
PR485970  | 2024-2025 | June 9, 2024      | Spoilage after refrigeration unit failure     | Reopened | 15,308     | 10,768  | 26,076     
PR506077  | 2024-2025 | May 6, 2024       | Hail damage to roof and HVAC units            | REOPEN   | $45,538    | 18,542  | $64,080    
PR690213  | 2024-2025 | June 18, 2024     | Suspected arson at rear loading dock          | Closed   | 1,620      | 0       | $1,620     
PR964175  | 2023-2024 | October 16, 2023  | Frozen pipes during cold snap                 | Closed   | 183,427.44 | $0.00   | $183,427.44

Claims: 15   Total paid: 718,943.12   Total reserve: 29,310.00

=== Document 4 of 5: Prior coverage summary, December 27, 2025, broker ===
Line                 | Carrier                            | Expiring term from | Limit                  | Premium   
---------------------+------------------------------------+--------------------+------------------------+-----------
Commercial Auto      | Demo Fire and Marine Insurance Co. | March 1, 2025      | $1,000,000 CSL         | $32,900.00
Commercial Property  | Sample Indemnity Company           | March 1, 2025      | $52,800,000.00         | $13,000.00
Umbrella             | Example Mutual Insurance Co.       | March 1, 2025      | $5,000,000             | $43,300.00
Workers Compensation | Sample Indemnity Company           | March 1, 2025      | Statutory / $1,000,000 | $19,700.00

=== Document 5 of 5: Broker follow-up email, December 30, 2025, submissions inbox ===
From: Yusuf Testwood <yusuf95@example.org>
To: submissions@example.com
Date: December 30, 2025
Subject: RE: New business submission - Testwood Restaurants Co.

Hi Rhea,

One correction to the SOV we sent: the contents value for location 14 (5634 Fixture Way, Sampleton, OH 00051) should read $1,305,000.00, not $922,000.00. The insured confirmed this after the appraisal.

Everything else stands.

Yusuf Testwood
Copperleaf Brokerage Group
```

Gold: `{"insured_name": {"value": "Testwood Restaurants Co.", "source_document": 1}, "broker_name": {"value": "Copperleaf Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-03-01", "source_document": 1}, "line_of_business": {"value": "Property, Umbrella", "source_document": 1}, "requested_limit": {"value": "52800000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "4853 Specimen Place, Fixture City, AZ 00040", "construction": "Metal Building", "occupancy": "Restaurant", "year_built": "2007", "stories": "1", "sprinklered": "no", "building_value": "3081000.00", "contents_value": "1691000.00", "business_income_value": "234000.00", "source_document": 2}, {"location_number": "2", "address": "5402 Fixture Way, Placeholder Springs, CO 00058", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "1934", "stories": "UNKNOWN", "sprinklered": "no", "building_value": "2367000.00", "contents_value": "179000.00", "business_income_value": "689000.00", "source_document": 2}, {"location_number": "3", "address": "4066 Stub Close, Sampleton, OH 00052", "construction": "Non-Combustible", "occupancy": "Warehouse", "year_built": "1966", "stories": "1", "sprinklered": "no", "building_value": "853000.00", "contents_value": "610000.00", "business_income_value": "77000.00", "source_document": 2}, {"location_number": "4", "address": "1505 Sample Lane, Placeholder Springs, CO 00039", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1980", "stories": "2", "sprinklered": "yes", "building_value": "2519000.00", "contents_value": "1820000.00", "business_income_value": "420000.00", "source_document": 2}, {"location_number": "5", "address": "3640 Placeholder Avenue, Notrealton, NC 00083", "construction": "Joisted Masonry", "occupancy": "Warehouse", "year_built": "2007", "stories": "2", "sprinklered": "no", "building_value": "1269000.00", "contents_value": "1109000.00", "business_income_value": "50000.00", "source_document": 2}, {"location_number": "6", "address": "8697 Specimen Place, Sampleton, OH 00009", "construction": "Metal Building", "occupancy": "Office", "year_built": "2013", "stories": "1", "sprinklered": "no", "building_value": "491000.00", "contents_value": "324000.00", "business_income_value": "93000.00", "source_document": 2}, {"location_number": "7", "address": "8862 Demo Drive, Stubbsville, GA 00026", "construction": "Joisted Masonry", "occupancy": "Office", "year_built": "1960", "stories": "2", "sprinklered": "no", "building_value": "1041000.00", "contents_value": "376000.00", "business_income_value": "115000.00", "source_document": 2}, {"location_number": "8", "address": "1211 Synthetic Road, Stubbsville, GA 00010", "construction": "Modified Fire Resistive", "occupancy": "Vacant", "year_built": "1957", "stories": "3", "sprinklered": "no", "building_value": "667000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "9", "address": "2423 Dummy Terrace, Demo Falls, MN 00032", "construction": "Metal Building", "occupancy": "Food Processing", "year_built": "1996", "stories": "3", "sprinklered": "yes", "building_value": "197000.00", "contents_value": "126000.00", "business_income_value": "54000.00", "source_document": 2}, {"location_number": "10", "address": "380 Sample Lane, Stubbsville, GA 00047", "construction": "Joisted Masonry", "occupancy": "Food Processing", "year_built": "UNKNOWN", "stories": "3", "sprinklered": "yes", "building_value": "2236000.00", "contents_value": "231000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "11", "address": "4568 Placeholder Avenue, Mockburg, PA 00027", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Food Processing", "year_built": "1930", "stories": "2", "sprinklered": "partial", "building_value": "3962000.00", "contents_value": "894000.00", "business_income_value": "131000.00", "source_document": 2}, {"location_number": "12", "address": "8983 Test Court, Fixture City, AZ 00041", "construction": "Joisted Masonry", "occupancy": "Restaurant", "year_built": "2002", "stories": "6", "sprinklered": "no", "building_value": "1870000.00", "contents_value": "569000.00", "business_income_value": "123000.00", "source_document": 2}, {"location_number": "13", "address": "8360 Specimen Place, Fixture City, AZ 00089", "construction": "Metal Building", "occupancy": "Restaurant", "year_built": "1972", "stories": "2", "sprinklered": "yes", "building_value": "2989000.00", "contents_value": "2435000.00", "business_income_value": "353000.00", "source_document": 2}, {"location_number": "14", "address": "5634 Fixture Way, Sampleton, OH 00051", "construction": "Metal Building", "occupancy": "Restaurant", "year_built": "1986", "stories": "2", "sprinklered": "yes", "building_value": "1413000.00", "contents_value": "1305000.00", "business_income_value": "141000.00", "source_document": 2}, {"location_number": "15", "address": "1549 Stub Close, Fixture City, AZ 00012", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "1932", "stories": "1", "sprinklered": "partial", "building_value": "1703000.00", "contents_value": "157000.00", "business_income_value": "105000.00", "source_document": 2}, {"location_number": "16", "address": "1483 Stub Close, Demo Falls, MN 00091", "construction": "Non-Combustible", "occupancy": "Food Processing", "year_built": "1964", "stories": "6", "sprinklered": "partial", "building_value": "2066000.00", "contents_value": "1421000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "17", "address": "9693 Trial Parkway, Exampleport, WA 00034", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1931", "stories": "1", "sprinklered": "yes", "building_value": "521000.00", "contents_value": "89000.00", "business_income_value": "95000.00", "source_document": 2}, {"location_number": "18", "address": "3342 Test Court, Placeholder Springs, CO 00084", "construction": "Fire Resistive", "occupancy": "Office", "year_built": "UNKNOWN", "stories": "2", "sprinklered": "yes", "building_value": "1641000.00", "contents_value": "730000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "19", "address": "3299 Example Street, Synthfield, IL 00025", "construction": "ISO 3 - Non-Combustible", "occupancy": "Office", "year_built": "UNKNOWN", "stories": "2", "sprinklered": "yes", "building_value": "1643000.00", "contents_value": "1431000.00", "business_income_value": "425000.00", "source_document": 2}, {"location_number": "20", "address": "5969 Fixture Way, Exampleport, WA 00053", "construction": "Joisted Masonry", "occupancy": "Food Processing", "year_built": "1967", "stories": "2", "sprinklered": "partial", "building_value": "1042000.00", "contents_value": "618000.00", "business_income_value": "397000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-06-15", "cause": "Theft of inventory, no sign of forced entry", "paid": "5598.34", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2022-08-26", "cause": "Burst pipe in ceiling, stock wet", "paid": "45706.91", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2023-03-29", "cause": "Theft of inventory, no sign of forced entry", "paid": "44039.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2023-03-30", "cause": "Mechanical breakdown of production line motor", "paid": "37310.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2023-06-19", "cause": "Hail damage to roof and HVAC units", "paid": "76350.27", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2023-10-16", "cause": "Frozen pipes during cold snap", "paid": "183427.44", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2023-11-21", "cause": "Break-in through rear door, stock stolen", "paid": "1228.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2023-12-09", "cause": "Lightning strike - alarm panel damaged", "paid": "132770.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2024-02-07", "cause": "Roof damage from snow load", "paid": "2279.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2024-05-06", "cause": "Hail damage to roof and HVAC units", "paid": "45538.00", "reserved": "18542.00", "status": "reopened", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2024-06-09", "cause": "Spoilage after refrigeration unit failure", "paid": "15308.00", "reserved": "10768.00", "status": "reopened", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2024-06-18", "cause": "Suspected arson at rear loading dock", "paid": "1620.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2024-07-11", "cause": "Mechanical breakdown of production line motor", "paid": "35315.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2025-03-19", "cause": "Water damage - burst supply pipe", "paid": "83428.16", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}, {"date_of_loss": "2025-07-10", "cause": "Mechanical breakdown of production line motor", "paid": "9025.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-12-03", "source_document": 3}], "totals": {"location_count": "20", "total_building": "33571000.00", "total_contents": "16115000.00", "total_business_income": "3502000.00", "total_insured_value": "53188000.00", "loss_count": "15", "total_paid": "718943.12", "total_reserved": "29310.00", "total_incurred": "748253.12"}, "consistency": [{"field": "locations[13].contents_value", "documents": [2, 5], "authoritative_document": 5, "rule": "latest_correction_wins"}]}`

## b-extract-r3train-1416 (submission, layout classic, noise none)

```text
=== Document 1 of 4: Broker covering email, 10/23/2026, submissions inbox ===
From: Ivo Pseudon <ivo61@example.net>
To: submissions@example.com
Date: 10/23/2026
Subject: New business submission - Pseudon Foods Group, Inc. - eff 12/01/2026

Hi Esme,

Please find attached our new business submission for Pseudon Foods Group, Inc., which operates wholesale bakery and food distribution from 16 locations.

Lines requested: Property
Proposed effective date: 12/01/2026
Requesting a blanket limit of $45,500,000.00 across all locations.
The commercial auto and workers compensation stay with the incumbent and are not part of this submission.

Risk details:
- Roofs replaced at the two oldest buildings in the last five years.
- Loss control survey from last year is available on request.
- Coastal exposure limited to one location; wind deductible 2% acceptable.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Ivo Pseudon
Bluefield Insurance Brokers LLC
(808) 555-0180

=== Document 2 of 4: Schedule of values, 10/23/2026, email attachment ===
Schedule of Values: Pseudon Foods Group, Inc.
Values in USD

Loc # | Street Address                                  | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building   | Contents   | Business Income | Total TIV  
------+-------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+------------+------------+-----------------+------------
001   | 1357 Stub Close, Placeholder Springs, CO 00092  | Fire Resistive          | Distribution Center | 2019       | 1       | Y           | 2,889,000  | $1,994,000 | 793,000         | $5,676,000 
002   | 8632 Mock Boulevard, Fixture City, AZ 00047     | Fire Resistive          | Distribution Center | 1952       | 6       | P           | 1,123,000  | $888,000   | $338,000        | $2,349,000 
003   | 3434 Mock Boulevard, Fixture City, AZ 00085     | Non-Combustible         | Distribution Center |            | 2       | P           | $3,064,000 | 506,000    | 966,000         | 4,536,000  
004   | 4118 Dummy Terrace, Mockburg, PA 00013          | Metal Building          | Vacant              | 1959       | 2       | Full        | $1,258,000 | 0          | $0              | $1,258,000 
005   | 3892 Specimen Place, Notrealton, NC 00031       | Frame                   | Distribution Center | 1934       | 6       | None        | $1,456,000 | $1,104,000 | $66,000         | $2,626,000 
006   | 6925 Specimen Place, Exampleport, WA 00072      | ISO 2 - Joisted Masonry | Warehouse           | 2016       | 1       | None        | $2,164,000 | $1,016,000 | 779,000         | 3,959,000  
007   | 9097 Placeholder Avenue, Fixture City, AZ 00040 | Modified Fire Resistive | Retail Store        | 1951       | 1       | Full        | 1,394,000  | $1,195,000 | $422,000        | $3,011,000 
008   | 8881 Mock Boulevard, Stubbsville, GA 00071      | Metal Building          | Retail Store        | 2014       | 1       | Yes         | 955,000    | $396,000   | 356,000         | $1,707,000 
009   | 4948 Demo Drive, Fixture City, AZ 00062         | Modified Fire Resistive | Food Processing     | 1950       | 1       | Unk         | $924,000   | 692,000    | $159,000        | $1,775,000 
010   | 1369 Example Street, Demo Falls, MN 00021       | ISO 2 - Joisted Masonry | Retail Store        | 1968       | 1       | N           | $1,064,000 | 658,000    | $0              | $1,722,000 
011   | 4746 Sample Lane, Mockburg, PA 00089            | Tilt-up Concrete        | Cold Storage        | 1949       | 2       | None        | $237,000   | $26,000    | 67,000          | $330,000   
012   | 923 Sample Lane, Notrealton, NC 00061           | Masonry Non-Combustible | Cold Storage        | 2013       | 1       | Partial     | 1,184,000  | $876,000   | $232,000        | $2,292,000 
013   | 930 Demo Drive, Synthfield, IL 00022            | Masonry Non-Combustible | Food Processing     | 1955       | 6       | Partial     | 2,267,000  | 1,978,000  | $683,000        | 4,928,000  
014   | 7549 Sample Lane, Testville, TX 00004           | Masonry Non-Combustible | Warehouse           | 1975       | 4       | No          | 332,000    | $83,000    | $104,000        | 519,000    
015   | 3037 Dummy Terrace, Demo Falls, MN 00024        | Joisted Masonry         | Food Processing     | 1956       | 4       | 100%        | 1,512,000  | 421,000    | $129,000        | $2,062,000 
016   | 1103 Fixture Way, Fixture City, AZ 00087        | Masonry                 | Food Processing     | 1966       | 4       | Yes         | $3,405,000 | 2,219,000  | 1,168,000       | $6,792,000 
      | TOTAL                                           |                         |                     |            |         |             | 25,228,000 | 14,052,000 | 6,262,000       | $45,542,000

Values per insured; not appraised.

=== Document 3 of 4: Commercial Property loss run, 09/22/2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Pseudon Foods Group, Inc.
Policy: BAP2890112   Terms: 12/01/2022 to 12/01/2026
Valued as of: 09/22/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2022-2023 | 2      | 76,985.00  | 0.00      | 76,985.00 
2023-2024 | 1      | 181,529.07 | 0.00      | 181,529.07
2024-2025 | 4      | 192,513.78 | 0.00      | 192,513.78
2025-2026 | 1      | 6,614.00   | 14,268.00 | 20,882.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                 | Status | Paid       | Reserve | Incurred   
----------+-----------+--------------+---------------------------------------------+--------+------------+---------+------------
PR-536587 | 2024-2025 | 11/02/2025   | Theft of inventory, no sign of forced entry | C      | 36,705     | $0      | $36,705    
PR-820894 | 2024-2025 | 11/13/2025   | Spoilage after refrigeration unit failure   | Closed | $7,543.78  | 0.00    | $7,543.78  
PR-846378 | 2022-2023 | 03/16/2023   | Employee theft of cash receipts             | Closed | 22,259     | $0      | $22,259    
PR268932  | 2023-2024 | 07/05/2024   | Lightning strike - alarm panel damaged      | C      | 181,529.07 | 0.00    | $181,529.07
PR303445  | 2024-2025 | 07/28/2025   | Suspected arson at rear loading dock        | Closed | $125,520   | $0      | 125,520    
PR361046  | 2025-2026 | 07/26/2026   | Off-premises power outage, income loss      | OPEN   | $6,614     | 14,268  | 20,882     
PR492220  | 2022-2023 | 03/12/2023   | Fire sprinkler pipe leak                    | CLOSED | $54,726    | $0      | 54,726     
PR582121  | 2024-2025 | 12/16/2024   | Off-premises power outage, income loss      | CLOSED | 22,745     | 0       | 22,745     

Claims: 8   Total paid: 457,641.85   Total reserve: 14,268.00

=== Document 4 of 4: Prior coverage summary, 10/23/2026, broker ===
Line                 | Carrier                        | Expiring term from | Limit                  | Premium   
---------------------+--------------------------------+--------------------+------------------------+-----------
Commercial Auto      | Mockingbird Assurance Co.      | 12/01/2025         | $1,000,000 CSL         | $61,200.00
Commercial Property  | Testbridge Specialty Insurance | 12/01/2025         | $45,500,000.00         | $34,200.00
Workers Compensation | Testbridge Specialty Insurance | 12/01/2025         | Statutory / $1,000,000 | $52,100.00
```

Gold: `{"insured_name": {"value": "Pseudon Foods Group, Inc.", "source_document": 1}, "broker_name": {"value": "Bluefield Insurance Brokers LLC", "source_document": 1}, "effective_date": {"value": "2026-12-01", "source_document": 1}, "line_of_business": {"value": "Property", "source_document": 1}, "requested_limit": {"value": "45500000.00", "source_document": 1}, "locations": [{"location_number": "001", "address": "1357 Stub Close, Placeholder Springs, CO 00092", "construction": "Fire Resistive", "occupancy": "Distribution Center", "year_built": "2019", "stories": "1", "sprinklered": "yes", "building_value": "2889000.00", "contents_value": "1994000.00", "business_income_value": "793000.00", "source_document": 2}, {"location_number": "002", "address": "8632 Mock Boulevard, Fixture City, AZ 00047", "construction": "Fire Resistive", "occupancy": "Distribution Center", "year_built": "1952", "stories": "6", "sprinklered": "partial", "building_value": "1123000.00", "contents_value": "888000.00", "business_income_value": "338000.00", "source_document": 2}, {"location_number": "003", "address": "3434 Mock Boulevard, Fixture City, AZ 00085", "construction": "Non-Combustible", "occupancy": "Distribution Center", "year_built": "UNKNOWN", "stories": "2", "sprinklered": "partial", "building_value": "3064000.00", "contents_value": "506000.00", "business_income_value": "966000.00", "source_document": 2}, {"location_number": "004", "address": "4118 Dummy Terrace, Mockburg, PA 00013", "construction": "Metal Building", "occupancy": "Vacant", "year_built": "1959", "stories": "2", "sprinklered": "yes", "building_value": "1258000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "005", "address": "3892 Specimen Place, Notrealton, NC 00031", "construction": "Frame", "occupancy": "Distribution Center", "year_built": "1934", "stories": "6", "sprinklered": "no", "building_value": "1456000.00", "contents_value": "1104000.00", "business_income_value": "66000.00", "source_document": 2}, {"location_number": "006", "address": "6925 Specimen Place, Exampleport, WA 00072", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "2016", "stories": "1", "sprinklered": "no", "building_value": "2164000.00", "contents_value": "1016000.00", "business_income_value": "779000.00", "source_document": 2}, {"location_number": "007", "address": "9097 Placeholder Avenue, Fixture City, AZ 00040", "construction": "Modified Fire Resistive", "occupancy": "Retail Store", "year_built": "1951", "stories": "1", "sprinklered": "yes", "building_value": "1394000.00", "contents_value": "1195000.00", "business_income_value": "422000.00", "source_document": 2}, {"location_number": "008", "address": "8881 Mock Boulevard, Stubbsville, GA 00071", "construction": "Metal Building", "occupancy": "Retail Store", "year_built": "2014", "stories": "1", "sprinklered": "yes", "building_value": "955000.00", "contents_value": "396000.00", "business_income_value": "356000.00", "source_document": 2}, {"location_number": "009", "address": "4948 Demo Drive, Fixture City, AZ 00062", "construction": "Modified Fire Resistive", "occupancy": "Food Processing", "year_built": "1950", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "924000.00", "contents_value": "692000.00", "business_income_value": "159000.00", "source_document": 2}, {"location_number": "010", "address": "1369 Example Street, Demo Falls, MN 00021", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Retail Store", "year_built": "1968", "stories": "1", "sprinklered": "no", "building_value": "1064000.00", "contents_value": "658000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "011", "address": "4746 Sample Lane, Mockburg, PA 00089", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "1949", "stories": "2", "sprinklered": "no", "building_value": "237000.00", "contents_value": "26000.00", "business_income_value": "67000.00", "source_document": 2}, {"location_number": "012", "address": "923 Sample Lane, Notrealton, NC 00061", "construction": "Masonry Non-Combustible", "occupancy": "Cold Storage", "year_built": "2013", "stories": "1", "sprinklered": "partial", "building_value": "1184000.00", "contents_value": "876000.00", "business_income_value": "232000.00", "source_document": 2}, {"location_number": "013", "address": "930 Demo Drive, Synthfield, IL 00022", "construction": "Masonry Non-Combustible", "occupancy": "Food Processing", "year_built": "1955", "stories": "6", "sprinklered": "partial", "building_value": "2267000.00", "contents_value": "1978000.00", "business_income_value": "683000.00", "source_document": 2}, {"location_number": "014", "address": "7549 Sample Lane, Testville, TX 00004", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "1975", "stories": "4", "sprinklered": "no", "building_value": "332000.00", "contents_value": "83000.00", "business_income_value": "104000.00", "source_document": 2}, {"location_number": "015", "address": "3037 Dummy Terrace, Demo Falls, MN 00024", "construction": "Joisted Masonry", "occupancy": "Food Processing", "year_built": "1956", "stories": "4", "sprinklered": "yes", "building_value": "1512000.00", "contents_value": "421000.00", "business_income_value": "129000.00", "source_document": 2}, {"location_number": "016", "address": "1103 Fixture Way, Fixture City, AZ 00087", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "1966", "stories": "4", "sprinklered": "yes", "building_value": "3405000.00", "contents_value": "2219000.00", "business_income_value": "1168000.00", "source_document": 2}], "losses": [{"date_of_loss": "2023-03-12", "cause": "Fire sprinkler pipe leak", "paid": "54726.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2023-03-16", "cause": "Employee theft of cash receipts", "paid": "22259.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2024-07-05", "cause": "Lightning strike - alarm panel damaged", "paid": "181529.07", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2024-12-16", "cause": "Off-premises power outage, income loss", "paid": "22745.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2025-07-28", "cause": "Suspected arson at rear loading dock", "paid": "125520.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2025-11-02", "cause": "Theft of inventory, no sign of forced entry", "paid": "36705.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2025-11-13", "cause": "Spoilage after refrigeration unit failure", "paid": "7543.78", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-22", "source_document": 3}, {"date_of_loss": "2026-07-26", "cause": "Off-premises power outage, income loss", "paid": "6614.00", "reserved": "14268.00", "status": "open", "valuation_date": "2026-09-22", "source_document": 3}], "totals": {"location_count": "16", "total_building": "25228000.00", "total_contents": "14052000.00", "total_business_income": "6262000.00", "total_insured_value": "45542000.00", "loss_count": "8", "total_paid": "457641.85", "total_reserved": "14268.00", "total_incurred": "471909.85"}, "consistency": []}`

## b-extract-r3train-1105 (submission, layout abbrev, noise ocr, subtotal_rows)

```text
=== Document 1 of 3: Broker covering email, 2026-01-27, submissions inbox ===
From: Sami Mockridge <sami.mockridge@example.com>
To: submissions@example.com
Date: 2026-01-27
Subject: New business submission - Trialby Cold Storage Group, Inc. - eff 2026-03-01

Hi Wren,

Please find attached our new business submission for Trialby Cold Storage Group, Inc., which operates temperature-controlled storage from 18 locations.

Lines requested: Commercial Property
Proposed effective date: 2026-03-01
Requesting a loss limit of $39,800,000.00 per occurrence and $79,600,000.00 in the annual aggregate for flood and earthquake.
The general liability stays with the incumbent and is not part of this submission.

Risk details:
- No locations in FEMA special flood hazard areas per the insured.
- Values were trended this year; the insured will sign a statement of values.
- Insured carries its own maintenance staff and a written loss control program.
- Loss control survey from last year is available on request.
- Electrical, plumbing and HVAC updated at most locations since 2010.

Attachments: Schedule of values; Commercial Property loss run.
Happy to set up a call with the CFO if helpful.

Thanks,
Sami Mockridge
Stillwater Brokerage Group
(415) 555-0106

=== Document 2 of 3: Schedule of values, 2026-01-27, email attachment ===
STATEMENT OF VALUES - Trialby Cold Storage Group, Inc.
Values in USD

Loc | Address                                                | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE      | TIV       
----+--------------------------------------------------------+-------------------------+---------------------+------+------+---------+------------+------------+------------+-----------
9   | 5201 Specimen Place, Fixture City, AZ 00095            | Frame                   | Office              | 2003 | 1    | None    | 2,513,000  | 2,082,000  | 258,000    | 4,853,000 
12  | 5528 Trial Parkway, Fixture City, AZ 00093             | Modified Fire Resistive | Cold Storage        | 1951 | 1    | Partial | 1,978,000  | 1,272,000  | 723,000    | 3,973,000 
17  | 2189 Dummy Terrace, Fixture City, AZ 00031             | Non-Combustible         | Office              | 1989 | 1    | Y       | 820,000    | 700,000    | 255,000    | 1,775,000 
    | Subtotal AZ (3 locations)                              |                         |                     |      |      |         | 5,311,000  | 4,054,000  | 1,236,000  | 10,601,000
11  | 7576 Placeholder Avenue, Placeholder Springs, CO 00080 | Tilt-up Concrete        | Distribution Center | 1974 | 2    | Full    | 3,552,000  | 1,885,000  | 1,332,000  | 6,769,000 
    | Subtotal CO (1 locations)                              |                         |                     |      |      |         | 3,552,000  | 1,885,000  | 1,332,000  | 6,769,000 
5   | 8644 Test Court, Stubbsville, GA 00001                 | Fire Resistive          | Office              | 2018 | 2    | Y       | 4,980,000  | 500,000    | 1,611,000  | 7,091,000 
8   | 5087 Specimen Place, Stubbsville, GA 00064             | Modified Fire Resistive | Cold Storage        | 1981 | 1    | None    | 4,210,000  | 2,722,000  | 938,000    | 7,870,000 
    | Subtotal GA (2 locations)                              |                         |                     |      |      |         | 9,190,000  | 3,222,000  | 2,549,000  | 14,961,000
3   | 4032 Placeholder Avenue, Synthfield, IL 00036          | Non-Combustible         | Office              | 1936 | 1    | Y       | 3,458,000  | 1,291,000  | 625,000    | 5,374,000 
15  | 8267 Specimen Place, Synthfield, IL 00075              | Joisted Masonry         | Office              | 1934 | 1    |         | 5,170,000  | 1,898,000  | 857,000    | 7,925,000 
    | Subtotal IL (2 locations)                              |                         |                     |      |      |         | 8,628,000  | 3,189,000  | 1,482,000  | 13,299,000
1   | 7602 Example Street, Demo Falls, MN 00092              | Masonry                 | Office              | 1994 | 6    | P       | 5,271,000  | 2,477,000  | 1,060,000  | 8,808,000 
4   | 8009 Stub Close, Demo Falls, MN 00033                  | ISO 6 - Fire Resistive  | Warehouse           | 1993 | 1    | Yes     | 1,599,000  | 1,363,000  | 514,000    | 3,476,000 
    | Subtotal MN (2 locations)                              |                         |                     |      |      |         | 6,870,000  | 3,840,000  | 1,574,000  | 12,284,000
14  | 2261 Trial Parkway, Notrealton, NC 00067               | ISO 2 - Joisted Masonry | Warehouse           | 2011 | 6    | Yes     | 4,847,000  | 1,301,000  | 673,000    | 6,821,000 
    | Subtotal NC (1 locations)                              |                         |                     |      |      |         | 4,847,000  | 1,301,000  | 673,000    | 6,821,000 
13  | 8055 Trial Parkway, Sampleton, OH 00059                | ISO 2 - Joisted Masonry | Distribution Center | 1965 | 1    | P       | 3,034,000  | 610,000    | 236,000    | 3,880,000 
16  | 5615 Dummy Terrace, Sampleton, OH 00031                | Tilt-up Concrete        | Office              | 1937 | 2    | Y       | 4,147,000  | 1,382,000  | 0          | 5,529,000 
    | Subtotal OH (2 locations)                              |                         |                     |      |      |         | 7,181,000  | 1,992,000  | 236,000    | 9,409,000 
6   | 5403 Test Court, Mockburg, PA 00005                    | Frame                   | Cold Storage        | 1994 | 1    | None    | 627,000    | 534,000    | 39,000     | 1,200,000 
7   | 3402 Dummy Terrace, Mockburg, PA 00096                 | Modified Fire Resistive | Distribution Center | 1995 | 4    |         | 1,167,000  | 405,000    | 289,000    | 1,861,000 
18  | 4846 Test Court, Mockburg, PA 00003                    | ISO 6 - Fire Resistive  | Warehouse           | 1940 | 6    | Y       | 2,126,000  | 1,613,000  | 741,000    | 4,480,000 
    | Subtotal PA (3 locations)                              |                         |                     |      |      |         | 3,920,000  | 2,552,000  | 1,069,000  | 7,541,000 
10  | 7042 Placeholder Avenue, Testville, TX 00039           | Fire Resistive          | Distribution Center | 1998 | 6    | Partial | 8,078,000  | 515,000    | 1,575,000  | 10,168,000
    | Subtotal TX (1 locations)                              |                         |                     |      |      |         | 8,078,000  | 515,000    | 1,575,000  | 10,168,000
2   | 801 Demo Drive, Exampleport, WA 00024                  | Fire Resistive          | Warehouse           | 1941 | 3    | 100%    | 4,053,000  | 2,126,000  | 888,000    | 7,067,000 
    | Subtotal WA (1 locations)                              |                         |                     |      |      |         | 4,053,000  | 2,126,000  | 888,000    | 7,067,000 
    | TOTAL                                                  |                         |                     |      |      |         | 61,630,000 | 24,676,000 | 12,614,000 | 98,920,000

Business income is 12 months BI/EE.

=== Document 3 of 3: Commercial Property loss run, 2025-12-15, Placeholder Casualty Insurance Co. ===
[scan quality: low]
Placeholder Casualty Insurance Co.
LO'SS RUN REPO`RT - COMMERCIAL PROPERTY
Named insured: Trialby Cold Storage Group, Inc.
Policy: PKG2693969
  Terms: 2022-03-01 to 2026-03-01
Valued as of: 2025-12-15

No claims re'ported for the policy terms shown.
```

Gold: `{"insured_name": {"value": "Trialby Cold Storage Group, Inc.", "source_document": 1}, "broker_name": {"value": "Stillwater Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-03-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property", "source_document": 1}, "requested_limit": {"value": "39800000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "7602 Example Street, Demo Falls, MN 00092", "construction": "Masonry", "occupancy": "Office", "year_built": "1994", "stories": "6", "sprinklered": "partial", "building_value": "5271000.00", "contents_value": "2477000.00", "business_income_value": "1060000.00", "source_document": 2}, {"location_number": "2", "address": "801 Demo Drive, Exampleport, WA 00024", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1941", "stories": "3", "sprinklered": "yes", "building_value": "4053000.00", "contents_value": "2126000.00", "business_income_value": "888000.00", "source_document": 2}, {"location_number": "3", "address": "4032 Placeholder Avenue, Synthfield, IL 00036", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1936", "stories": "1", "sprinklered": "yes", "building_value": "3458000.00", "contents_value": "1291000.00", "business_income_value": "625000.00", "source_document": 2}, {"location_number": "4", "address": "8009 Stub Close, Demo Falls, MN 00033", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1993", "stories": "1", "sprinklered": "yes", "building_value": "1599000.00", "contents_value": "1363000.00", "business_income_value": "514000.00", "source_document": 2}, {"location_number": "5", "address": "8644 Test Court, Stubbsville, GA 00001", "construction": "Fire Resistive", "occupancy": "Office", "year_built": "2018", "stories": "2", "sprinklered": "yes", "building_value": "4980000.00", "contents_value": "500000.00", "business_income_value": "1611000.00", "source_document": 2}, {"location_number": "6", "address": "5403 Test Court, Mockburg, PA 00005", "construction": "Frame", "occupancy": "Cold Storage", "year_built": "1994", "stories": "1", "sprinklered": "no", "building_value": "627000.00", "contents_value": "534000.00", "business_income_value": "39000.00", "source_document": 2}, {"location_number": "7", "address": "3402 Dummy Terrace, Mockburg, PA 00096", "construction": "Modified Fire Resistive", "occupancy": "Distribution Center", "year_built": "1995", "stories": "4", "sprinklered": "UNKNOWN", "building_value": "1167000.00", "contents_value": "405000.00", "business_income_value": "289000.00", "source_document": 2}, {"location_number": "8", "address": "5087 Specimen Place, Stubbsville, GA 00064", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1981", "stories": "1", "sprinklered": "no", "building_value": "4210000.00", "contents_value": "2722000.00", "business_income_value": "938000.00", "source_document": 2}, {"location_number": "9", "address": "5201 Specimen Place, Fixture City, AZ 00095", "construction": "Frame", "occupancy": "Office", "year_built": "2003", "stories": "1", "sprinklered": "no", "building_value": "2513000.00", "contents_value": "2082000.00", "business_income_value": "258000.00", "source_document": 2}, {"location_number": "10", "address": "7042 Placeholder Avenue, Testville, TX 00039", "construction": "Fire Resistive", "occupancy": "Distribution Center", "year_built": "1998", "stories": "6", "sprinklered": "partial", "building_value": "8078000.00", "contents_value": "515000.00", "business_income_value": "1575000.00", "source_document": 2}, {"location_number": "11", "address": "7576 Placeholder Avenue, Placeholder Springs, CO 00080", "construction": "Tilt-up Concrete", "occupancy": "Distribution Center", "year_built": "1974", "stories": "2", "sprinklered": "yes", "building_value": "3552000.00", "contents_value": "1885000.00", "business_income_value": "1332000.00", "source_document": 2}, {"location_number": "12", "address": "5528 Trial Parkway, Fixture City, AZ 00093", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1951", "stories": "1", "sprinklered": "partial", "building_value": "1978000.00", "contents_value": "1272000.00", "business_income_value": "723000.00", "source_document": 2}, {"location_number": "13", "address": "8055 Trial Parkway, Sampleton, OH 00059", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Distribution Center", "year_built": "1965", "stories": "1", "sprinklered": "partial", "building_value": "3034000.00", "contents_value": "610000.00", "business_income_value": "236000.00", "source_document": 2}, {"location_number": "14", "address": "2261 Trial Parkway, Notrealton, NC 00067", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "2011", "stories": "6", "sprinklered": "yes", "building_value": "4847000.00", "contents_value": "1301000.00", "business_income_value": "673000.00", "source_document": 2}, {"location_number": "15", "address": "8267 Specimen Place, Synthfield, IL 00075", "construction": "Joisted Masonry", "occupancy": "Office", "year_built": "1934", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "5170000.00", "contents_value": "1898000.00", "business_income_value": "857000.00", "source_document": 2}, {"location_number": "16", "address": "5615 Dummy Terrace, Sampleton, OH 00031", "construction": "Tilt-up Concrete", "occupancy": "Office", "year_built": "1937", "stories": "2", "sprinklered": "yes", "building_value": "4147000.00", "contents_value": "1382000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "17", "address": "2189 Dummy Terrace, Fixture City, AZ 00031", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1989", "stories": "1", "sprinklered": "yes", "building_value": "820000.00", "contents_value": "700000.00", "business_income_value": "255000.00", "source_document": 2}, {"location_number": "18", "address": "4846 Test Court, Mockburg, PA 00003", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1940", "stories": "6", "sprinklered": "yes", "building_value": "2126000.00", "contents_value": "1613000.00", "business_income_value": "741000.00", "source_document": 2}], "losses": [], "totals": {"location_count": "18", "total_building": "61630000.00", "total_contents": "24676000.00", "total_business_income": "12614000.00", "total_insured_value": "98920000.00", "loss_count": "0", "total_paid": "0.00", "total_reserved": "0.00", "total_incurred": "0.00"}, "consistency": []}`

## b-extract-r3train-0359 (complaint, layout web_form, noise name_variant, tone)

```text
=== Document 1 of 5: Web form, 2026-02-24, Complaints web form ===
Online complaint form
Submitted: 24/02/2026 08:40
Name: Lena Trialby
Email: ltrialby@example.net
Product: Platinum credit card
Describe your complaint: I am writing about my Platinum credit card. The card ends in 8015. I am happy to send copies of anything you need to see. I have also written down the times and dates of each call I made. I have read the terms and conditions on your website. I first noticed this on 18/02/2026 when I looked at my statement. Everything I have said here can be checked against your own records. I use this account for my wages and all my household bills. I tried to sort this out myself before making a complaint. I have set out everything below as clearly as I can. My address and phone number have not changed. I am really stressed about this and it has kept me up at night. I have attached nothing because your website would not let me upload files. A returned payment fee of £16.93 was added when the payment never bounced. There is a payment of £1,379.78 to Lantern Bay Cafe on my account that I did not make. I have not been able to plan my budget for this month because of this. I spoke to someone on 21/02/2026 who said they would look into it. I have kept copies of my statements and screenshots from the app. I have not had any letter from you explaining what happened. My partner is helping me write this because I find these things hard to explain. Please reply by email, as I work shifts and often cannot take calls. I have checked my online banking every day since and nothing has changed. I have been a customer for a long time and I would like to stay one if this is sorted out. I would like a written reply to this message. I have always kept my account in good order. Please refund the money to my account.

=== Document 2 of 5: Case note (internal), 27 Feb 2026, Case management system ===
Case note added 2026-02-27 by Hana Mockford (complaints handler).
Internal note, not customer facing.
Complaint reference CR/6937769.
Requested statements for the last three months.
Reviewed the call recordings from the last month.
Next update to the customer due in five working days.
Allocated to the investigations queue.

=== Document 3 of 5: Call note, 02/03/2026, Contact centre system ===
CALL NOTE | inbound | agent: Hana Mockford | caller: L. Trialby | 2026-03-01 08:50
- Customer called in.
- Identity verified.
- Advised that the customer relations team is reviewing the complaint.
- Advised customer we will write within the usual timescale.

=== Document 4 of 5: Call note, 2026-03-06, Contact centre system ===
CALL NOTE | inbound | agent: Hana Mockford | caller: LENA TRIALBY | 06/03/2026 10:53
- Customer called in.
- Identity verified.
- Checked recent transactions with the customer.
- Advised that the customer relations team is reviewing the complaint.

=== Document 5 of 5: Call note, 15/03/2026, Contact centre system ===
CALL NOTE | outbound | agent: Hana Mockford | caller: L. Trialby | 15/03/2026 19:04
- Outbound call to customer about the open complaint.
- Identity verified.
- Explained the complaints process and what happens next.
- Customer asked for written confirmation of the complaint.
- Checked recent transactions with the customer.
```

Gold: `{"complainant_name": {"value": "Lena Trialby", "source_document": 1}, "account_last4": {"value": "8015", "source_document": 1}, "product": {"value": "Platinum credit card", "source_document": 1}, "firm_reference": {"value": "CR/6937769", "source_document": 2}, "desired_outcome": {"value": "refund", "source_document": 1}, "issues": [{"issue": "fees_charged", "evidence_quote": "A returned payment fee of £16.93 was added when the payment never bounced.", "amount": "16.93", "amount_source_document": 1, "source_document": 1}, {"issue": "unauthorized_transaction", "evidence_quote": "There is a payment of £1,379.78 to Lantern Bay Cafe on my account that I did not make.", "amount": "1379.78", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-02-24", "channel": "web_form", "party": "customer", "source_document": 1}, {"date": "2026-03-01", "channel": "phone", "party": "customer", "source_document": 3}, {"date": "2026-03-06", "channel": "phone", "party": "customer", "source_document": 4}, {"date": "2026-03-15", "channel": "phone", "party": "firm", "source_document": 5}], "consistency": []}`

## b-extract-r3train-1339 (kyc_loan, layout application_first, noise duplicate_attachment, mixed_date_formats, ocr)

```text
=== Document 1 of 7: Application summary, 2026-12-13, Loan origination system ===
Application reference: LA-2026-873077
Application date: December 13, 2026
Product: Unsecured personal loan
Amount requested: $57,300.00
Purpose: Graduate school tuition and fees
Primary applicant 1
  Name: Uma Templeby
  Date of birth: August 17, 1979
  Home address: 1699 Sample Lane
  City / State / ZIP: Mockburg, PA 00048
  Phone: (617) 555-0162
  Employer: (not provided)
  Stated annual income (gross): $42,200.00

Housing: Own with mortgage, monthly payment $2,989.22

Liabilities (monthly payments)
Creditor               | Type         | Balance   | Monthly payment
-----------------------+--------------+-----------+----------------
Pseudon Finance        | Store card   | 47,620.33 | 993.20         
Mockridge Credit Union | Mortgage     | 12,863.04 | 313.70         
Specimen Finance       | Student loan | 3,007.40  | 114.16         

Assets
  Checking and savings: $1,277.53
  Retirement accounts: $85,943.50

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 7: Driver's license scan, 12/15/2026, Customer upload portal ===
[fax copy]
STATE OF PA  DRIVER LICENSE
DL NO: TEST-ID-S1G7ZC
Name: Uma Templeby
DOB: 17 Aug 1979
ADDRESS: 1699 SAMPLE LANE, MOCKBURG PA 00048
C'LASS: D  SEX: X  HGT: 5-06
Issued: 21 Nov 2012    Expires: 21 Nov 2020
[image of holder]  [signature]

=== Document 3 of 7: Pay stub, 2026-12-13, Mobile app upload ===
Notreal Auto Body Group
409 Commerce Way, Mockburg, PA
Employee: Uma Templeby    Employee ID: E12496
Pay period: 2026-11-23 - 2026-12-11
Pay date: 2026-12-11    Pay frequency: Bi-weekly

Earnings | Hours | Rate  | Current  | YTD      
---------+-------+-------+----------+----------
Regular  | 80.00 | 20.29 | 1,623.08 | 40,577.00

Deductions         | Current
-------------------+--------
Federal income tax | 178.54 
Social Security    | 100.63 
Medicare           | 23.53  
State income tax   | 43.60  
401(k)             | 48.69  

Gross pay (current): $1,623.08
Net pay: $1,228.09
YTD gross: $40,577.00    YTD net: $30,702.25

=== Document 4 of 7: Payslip, December 18, 2026, Loan origination system ===
Notreal Auto Body Group
856 Commerce Way, Mockburg, PA
Employee: Uma Templeby    Employee ID: E51539
Pay period: 2026-11-09 - 2026-11-27
Pay date: 2026-11-27    Pay frequency: Bi-weekly

Earnings | Hours | Rate  | Current  | YTD      
---------+-------+-------+----------+----------
Regular  | 80.00 | 20.29 | 1,623.08 | 38,953.92

Deductions         | Current
-------------------+--------
Federal income tax | 178.54 
Social Security    | 100.63 
Medicare           | 23.53  
State income tax   | 68.11  
401(k)             | 48.69  

Gross pay (current): $1,623.08
Net pay: $1,203.58
YTD gross: $38,953.92    YTD net: $28,885.92

=== Document 5 of 7: Account statement, December 13, 2026, Email from broker ===
Example Community Bank (specimen)
Account holder(s): Uma Templeby
Checking account ****4966
Statement period: 09/15/2026 to 11/14/2026
Opening balance: $4,734.30

Date       | Description                        | Debit    | Credit   | Balance   
-----------+------------------------------------+----------+----------+-----------
09/16/2026 | ATM WITHDRAWAL                     | 704.99   |          | 4,029.31  
09/16/2026 | RENT PMT ONLINE                    | 598.36   |          | 3,430.95  
09/16/2026 | STREAMING SVC                      | 1,330.10 |          | 2,100.85  
09/17/2026 | STREAMING SVC                      | 238.44   |          | 1,862.41  
09/18/2026 | CAR INSURANCE                      | 725.11   |          | 1,137.30  
09/18/2026 | RENT PMT ONLINE                    | 1,330.34 |          | -193.04   
09/21/2026 | FUEL STOP 850                      | 1,330.80 |          | -1,523.84 
09/21/2026 | PHARMACY #223                      | 233.58   |          | -1,757.42 
09/22/2026 | CELL PHONE AUTOPAY                 | 23.74    |          | -1,781.16 
09/22/2026 | UTILITY CO AUTOPAY                 | 804.90   |          | -2,586.06 
09/24/2026 | GROCERY OUTLET #328                | 709.60   |          | -3,295.66 
09/24/2026 | GROCERY OUTLET #973                | 517.51   |          | -3,813.17 
09/24/2026 | PAYROLL DEP NOTREAL AUTO BODY GROU |          | 1,201.08 | -2,612.09 
09/24/2026 | STREAMING SVC                      | 95.38    |          | -2,707.47 
09/25/2026 | TRANSFER TO SAVINGS                | 280.82   |          | -2,988.29 
09/26/2026 | CELL PHONE AUTOPAY                 | 1,004.89 |          | -3,993.18 
09/28/2026 | CELL PHONE AUTOPAY                 | 384.98   |          | -4,378.16 
09/29/2026 | STREAMING SVC                      | 915.46   |          | -5,293.62 
09/29/2026 | TRANSFER TO SAVINGS                | 69.91    |          | -5,363.53 
09/30/2026 | TRANSFER TO SAVINGS                | 319.27   |          | -5,682.80 
10/03/2026 | PHARMACY #457                      | 1,268.23 |          | -6,951.03 
10/03/2026 | TRANSFER TO SAVINGS                | 1,087.61 |          | -8,038.64 
10/06/2026 | GROCERY OUTLET #401                | 119.39   |          | -8,158.03 
10/09/2026 | CELL PHONE AUTOPAY                 | 1,257.93 |          | -9,415.96 
10/09/2026 | RENT PMT ONLINE                    | 317.09   |          | -9,733.05 
10/09/2026 | TRANSFER TO SAVINGS                | 383.91   |          | -10,116.96
10/09/2026 | UTILITY CO AUTOPAY                 | 1,093.50 |          | -11,210.46
10/10/2026 | RENT PMT ONLINE                    | 256.74   |          | -11,467.20
10/15/2026 | CELL PHONE AUTOPAY                 | 368.45   |          | -11,835.65
10/15/2026 | UTILITY CO AUTOPAY                 | 1,154.31 |          | -12,989.96
10/16/2026 | FUEL STOP 562                      | 599.01   |          | -13,588.97
10/16/2026 | PHARMACY #584                      | 969.21   |          | -14,558.18
10/18/2026 | CELL PHONE AUTOPAY                 | 607.44   |          | -15,165.62
10/19/2026 | FUEL STOP 528                      | 1,225.80 |          | -16,391.42
10/19/2026 | GROCERY OUTLET #719                | 97.53    |          | -16,488.95
10/19/2026 | PHARMACY #817                      | 159.91   |          | -16,648.86
10/20/2026 | FUEL STOP 229                      | 418.67   |          | -17,067.53
10/21/2026 | TRANSFER TO SAVINGS                | 549.58   |          | -17,617.11
10/23/2026 | PAYROLL DEP NOTREAL AUTO BODY GROU |          | 1,201.08 | -16,416.03
10/24/2026 | CAR INSURANCE                      | 1,103.56 |          | -17,519.59
10/26/2026 | UTILITY CO AUTOPAY                 | 267.53   |          | -17,787.12
10/28/2026 | TRANSFER TO SAVINGS                | 603.88   |          | -18,391.00
11/01/2026 | CELL PHONE AUTOPAY                 | 271.63   |          | -18,662.63
11/04/2026 | GROCERY OUTLET #668                | 795.89   |          | -19,458.52
11/05/2026 | STREAMING SVC                      | 1,205.74 |          | -20,664.26
11/09/2026 | ATM WITHDRAWAL                     | 206.13   |          | -20,870.39
11/09/2026 | FUEL STOP 540                      | 1,279.88 |          | -22,150.27
11/09/2026 | UTILITY CO AUTOPAY                 | 775.58   |          | -22,925.85
11/10/2026 | ATM WITHDRAWAL                     | 515.28   |          | -23,441.13
11/10/2026 | TRANSFER TO SAVINGS                | 929.92   |          | -24,371.05
11/11/2026 | ATM WITHDRAWAL                     | 1,386.68 |          | -25,757.73
11/12/2026 | RENT PMT ONLINE                    | 25.62    |          | -25,783.35
11/13/2026 | FUEL STOP 114                      | 992.31   |          | -26,775.66
11/14/2026 | GROCERY OUTLET #999                | 695.37   |          | -27,471.03

Closing balance: $-27,471.03

=== Document 6 of 7: Cover note, 2026-12-15, Email from broker ===
To: Underwriting queue
From: Gus Demoworth, loan officer

Attached is the application package for Uma Templeby.
Closing and note signing are scheduled for January 10, 2027.
Please review the identity scans; quality is poor on one page.

=== Document 7 of 7: Payslip, 2026-12-18, Branch scan ===
Notreal Auto Body Group
856 Commerce Way, Mockburg, PA
Employee: Uma Templeby    Employee ID: E51539
Pay period: 2026-11-09 - 2026-11-27
Pay date: 2026-11-27    Pay frequency: Bi-weekly

Earnings | Hours | Rate  | Current  | YTD      
---------+-------+-------+----------+----------
Regular  | 80.00 | 20.29 | 1,623.08 | 38,953.92

Deductions         | Current
-------------------+--------
Federal income tax | 178.54 
Social Security    | 100.63 
Medicare           | 23.53  
State income tax   | 68.11  
401(k)             | 48.69  

Gross pay (current): $1,623.08
Net pay: $1,203.58
YTD gross: $38,953.92    YTD net: $28,885.92
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "57300.00", "source_document": 1}, "loan_purpose": {"value": "education", "source_document": 1}, "note_date": {"value": "2027-01-10", "source_document": 6}, "applicants": [{"full_name": {"value": "Uma Templeby", "source_document": 2}, "date_of_birth": {"value": "1979-08-17", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 2}, "id_document_number": {"value": "TEST-ID-S1G7ZC", "source_document": 2}, "address_line1": {"value": "1699 Sample Lane", "source_document": 1}, "city": {"value": "Mockburg", "source_document": 1}, "postcode_or_zip": {"value": "00048", "source_document": 1}, "employer": {"value": "UNKNOWN", "source_document": null}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "UNKNOWN", "amount": "42200.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Notreal Auto Body Group", "amount": "1623.08", "frequency": "biweekly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Notreal Auto Body Group", "amount": "1623.08", "frequency": "biweekly", "basis": "gross", "source_document": 4}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-12-13"}, {"source_document": 2, "type": "identity_document", "date": "2012-11-21"}, {"source_document": 3, "type": "pay_stub", "date": "2026-12-11"}, {"source_document": 4, "type": "pay_stub", "date": "2026-11-27"}, {"source_document": 5, "type": "bank_statement", "date": "2026-11-14"}, {"source_document": 6, "type": "cover_note", "date": "UNKNOWN"}, {"source_document": 7, "type": "pay_stub", "date": "2026-11-27"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false}}`
