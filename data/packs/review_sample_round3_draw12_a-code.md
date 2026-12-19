# Review sample, round 3 (generator 1.7.5)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 12. Verdicts are in data/REVIEW.md.

## a-code-r3train-0578 (settlement_break, layout kv, noise duplicate_advice)

```text
=== Document 1 of 6: Settlement instruction summary, 2026-09-29, Settlement system export ===
Our reference: BO19216473
Instruction status: SENT
Fund / client: Draftwell Capital Partners
Executing broker: Mockridge Markets
Settlement type: RVP
ISIN: ZZ95L0S7CS31
Security: QUILLFEATHER PHARMA ORD SHS
Quantity: 30321 UNITS
Settlement amount: 1,002,109.05
Currency: GBP
Trade date: 2026-09-29
Intended settlement date: 2026-10-01
Safekeeping account: SK19262893
Counterparty delivering agent: VPYTZZY3XXX
Place of settlement (PSET): CSDGZZL1
Front office trade ID: TRD-7605578
Book: CLIENT-SEG-07
Instruction entered by: EE34
Matching: Required (CSD matching)

=== Document 2 of 6: sese.024-style status advice, 2026-09-29, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3120204938</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-29T15:10:30Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO19216473</AcctOwnrTxId><AcctSvcrTxId>CST3120204938</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZ95L0S7CS31</ISIN></FinInstrmId>
   <SttlmQty><Unit>30321</Unit></SttlmQty>
   <SttlmDt>2026-10-01</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: MT548-style status advice, 2026-09-29, Sub-custodian Example via SWIFT ===
RCVD 2026-09-29 15:15:38 INPUT QUEUE CUSTODY-IN
{1:F01FLZYZZU7XXXX0000000000}{2:O548ZMBMZZT8XXXXN}{4:
:16R:GENL
:20C::SEME//CST9688391357
:23G:INST
:16R:LINK
:20C::RELA//BO19216473
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ95L0S7CS31
:36B::SETT//UNIT/30321,
:98A::SETT//20261001
:16S:SETTRAN
-}

=== Document 4 of 6: sese.024-style status advice, 2026-10-01, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2167079131</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-01T07:19:08Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO19216473</AcctOwnrTxId><AcctSvcrTxId>CST3120204938</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>CURRENCY NOT FUNDED, FX SPOT FOR CASH LEG NOT SETTLED</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ95L0S7CS31</ISIN></FinInstrmId>
   <SttlmQty><Unit>30321</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">1002109.05</Amt></SttlmAmt>
   <TradDt>2026-09-29</TradDt>
   <SttlmDt>2026-10-01</SttlmDt>
   <SfkpgAcct>SK19262893</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>VPYTZZY3XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 6: MT548-style status advice, 2026-10-01, Sub-custodian Example via SWIFT ===
RCVD 2026-10-01 08:09:48 INPUT QUEUE CUSTODY-IN
{1:F01FLZYZZU7XXXX0000000000}{2:O548ZMBMZZT8XXXXN}{4:
:16R:GENL
:20C::SEME//CST9308247401
:23G:INST
:98C::PREP//20261001080757
:16R:LINK
:20C::RELA//BO19216473
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//CURRENCY NOT FUNDED, FX SPOT FOR CASH LEG NOT SETTLED
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ95L0S7CS31
:36B::SETT//UNIT/30321,
:98A::SETT//20261001
:16S:SETTRAN
-}

=== Document 6 of 6: sese.024-style status advice, 2026-10-01, Sub-custodian Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-10-01 08:01:20 UTC
<AppHdr><BizMsgIdr>CST2167079131</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-01T07:19:08Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO19216473</AcctOwnrTxId><AcctSvcrTxId>CST3120204938</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>CURRENCY NOT FUNDED, FX SPOT FOR CASH LEG NOT SETTLED</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ95L0S7CS31</ISIN></FinInstrmId>
   <SttlmQty><Unit>30321</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">1002109.05</Amt></SttlmAmt>
   <TradDt>2026-09-29</TradDt>
   <SttlmDt>2026-10-01</SttlmDt>
   <SfkpgAcct>SK19262893</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>VPYTZZY3XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-CSH-03"]}`

## a-code-r3train-2146 (settlement_break, layout kv, noise mixed_date_formats)

```text
=== Document 1 of 6: Settlement instruction summary, 01/20/2026, Settlement system export ===
Our reference: BO32773706
Instruction status: SENT
Fund / client: Draftwell Capital Partners
Executing broker: Placeholt Execution
Settlement type: DVP
ISIN: ZZBJU1AIUKQ7
Security: SANDBOXER LOGISTICS CL A
Quantity: 47,500 UNITS
Settlement amount: 8,198,025.00
Currency: USD
Trade date: 2026-01-20
Intended settlement date: 2026-01-21
Safekeeping account: SAFE-52952318
Counterparty receiving agent: ONEDZZD5001
Place of settlement (PSET): CSDUZZN1
Front office trade ID: TRD-1651557
Book: EQ-CASH-01
Instruction entered by: FK31
Matching: Required (CSD matching)

=== Document 2 of 6: sese.024-style status advice, 2026-01-20, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC8835288501</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-20T18:03:38Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO32773706</AcctOwnrTxId><AcctSvcrTxId>GC8835288501</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZBJU1AIUKQ7</ISIN></FinInstrmId>
   <SttlmQty><Unit>47500</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">8198025.00</Amt></SttlmAmt>
   <TradDt>2026-01-20</TradDt>
   <SttlmDt>2026-01-21</SttlmDt>
   <SfkpgAcct>SAFE-52952318</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>ONEDZZD5001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: sese.024-style status advice, 2026-01-20, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC8112970018</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-20T20:06:31Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO32773706</AcctOwnrTxId><AcctSvcrTxId>GC8835288501</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DMON</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZBJU1AIUKQ7</ISIN></FinInstrmId>
   <SttlmQty><Unit>47500</Unit></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 6: sese.024-style status advice, 2026-01-21, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC9022407657</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-21T09:55:51Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO32773706</AcctOwnrTxId><AcctSvcrTxId>GC8835288501</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>BLOC</Cd></Cd><AddtlRsnInf>SECURITIES BLOCKED FOR CORPORATE ACTION ELECTION PERIOD</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZBJU1AIUKQ7</ISIN></FinInstrmId>
   <SttlmQty><Unit>47500</Unit></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 6: sese.024-style status advice, 2026-01-21, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5601018977</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-21T15:56:58Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO32773706</AcctOwnrTxId><AcctSvcrTxId>GC8835288501</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>BLOC</Cd></Cd><AddtlRsnInf>SECURITIES BLOCKED FOR CORPORATE ACTION ELECTION PERIOD</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZBJU1AIUKQ7</ISIN></FinInstrmId>
   <SttlmQty><Unit>47500</Unit></SttlmQty>
   <SttlmDt>2026-01-21</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 6: Desk chat, January 21, 2026, Settlements desk chat ===
[16:10] Vik Testwood: BO32773706 is sitting in my queue, SANDBOXER LOGISTICS CL A. any history on it?
[16:18] Wren Samplefield: is the trader aware?
[16:25] Yusuf Testwood: yes, I let FO know
[16:26] Wren Samplefield: MT548 in overnight: the shares are blocked for the election period
[16:32] Yusuf Testwood: corporate actions team is confirming the event
[16:39] Vik Testwood: understood, I'll let the client team know
```

Gold: `{"code": ["SBR-CAH-01"]}`

## a-code-r3train-1529 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 4: Email, 2026-05-21, Cardholder ===
From: Kit Synthby <kit.synthby@example.net>
To: disputes@bank.example
Date: May 21, 2026
Subject: Disputed charges

Hello,

There is a charge from Brightwire Audio on Mar 1, 2026 that I did not make. My card is still in my wallet; it looks like my card details were used on a website. I only noticed when I went through my statement.

I already phoned you about this on May 18, 2026 but nothing has happened.

I have also changed my online banking password just in case. I need this money back before my next bill is due.

Thanks,
Kit Synthby

=== Document 2 of 4: Web dispute form, 06/03/2026, Cardholder ===
Submitted: 2026-06-03
Name: Kit Synthby
Contact phone: (630) 555-0132
What happened: I am chasing this up as I have had no update.
Anything else: Please keep me updated, I would prefer email to letters.

=== Document 3 of 4: Chat transcript, June 16, 2026, Contact center ===
Chat session started June 16, 2026 08:00
Customer signed in to online banking before the chat.
(08:01) Dana: Hello, you're through to Card Services. What can I do for you?
(08:02) Kit Synthby: hi, it's about my existing dispute
(08:03) Dana: You're already verified through the app.
(08:03) Dana: Please tell me which transactions you want to dispute and what happened.
(08:04) Kit Synthby: I have not heard anything yet, so I am chasing this.
(08:06) Dana: I have raised a dispute for you. You will get an update by email.
(08:07) Kit Synthby: Thank you, bye.
Chat ended by customer.

=== Document 4 of 4: Statement extract, 2026-03-26, Card system ===
Statement extract - Visa Debit
Cardholder: Kit Synthby
Card number: XXXX-XXXX-XXXX-5525
Statement date: 2026-03-26
Statement period: 2026-02-24 to 2026-03-26
All amounts in USD.

Trans date | Post date  | Description                             | Amount (USD)
-----------+------------+-----------------------------------------+-------------
2026-02-25 | 2026-02-26 | HARBORVIEW BISTRO SYNTHFIELD IL         | 156.23      
2026-02-25 | 2026-02-27 | SALTGRASS KITCHEN #5313 IL              | 166.34      
2026-02-26 | 2026-02-27 | HEARTH AND HARVEST FOODS #6594 IL       | 20.77       
2026-02-26 | 2026-02-28 | MARLOW SHOE CO SYNTHFIELD IL            | 262.25      
2026-02-28 | 2026-02-28 | BRIGHTLOOM HOME GOODS SYNTHFIELD IL     | 438.43      
2026-02-28 | 2026-02-28 | COPPERLEAF GRILL SYNTHFIELD IL          | 86.81       
2026-02-28 | 2026-03-02 | BRIGHTLOOM HOME GOODS SYNTHFIELD IL     | 325.57      
2026-03-01 | 2026-03-02 | BRIGHTWIRE AUDIO WWW.BRIGHTWIRE.EXAMPLE | 123.44      
2026-03-02 | 2026-03-02 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 78.47       
2026-03-02 | 2026-03-04 | ROADMARK FUEL SYNTHFIELD IL             | 29.30       
2026-03-04 | 2026-03-04 | HARBORSIDE HOME INSURANCE 555-0184 IL   | 38.25       
2026-03-03 | 2026-03-05 | FIELDSTONE MARKET #1286 IL              | 164.79      
2026-03-05 | 2026-03-07 | CORNER BASKET GROCERY #3042 IL          | 217.25      
2026-03-05 | 2026-03-07 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 36.08       
2026-03-06 | 2026-03-07 | CORNER BASKET GROCERY #3042 IL          | 151.21      
2026-03-06 | 2026-03-08 | TIDEWATER APPAREL SYNTHFIELD IL         | 259.34      
2026-03-07 | 2026-03-08 | READWISE DIGITAL WWW.READWISE.EXAMPLE   | 10.99       
2026-03-07 | 2026-03-09 | FIELDSTONE MARKET #1286 IL              | 89.79       
2026-03-09 | 2026-03-09 | FIELDSTONE MARKET #1286 IL              | 14.46       
2026-03-09 | 2026-03-09 | ROADMARK FUEL SYNTHFIELD IL             | 56.54       
2026-03-08 | 2026-03-10 | HEARTH AND HARVEST FOODS #6594 IL       | 61.22       
2026-03-09 | 2026-03-10 | FIELDSTONE MARKET #1286 IL              | 110.63      
2026-03-09 | 2026-03-11 | FIELDSTONE MARKET #1286 IL              | 69.89       
2026-03-11 | 2026-03-13 | HEARTH AND HARVEST FOODS #6594 IL       | 81.74       
2026-03-12 | 2026-03-13 | FIELDSTONE MARKET #1286 IL              | 30.52       
2026-03-15 | 2026-03-15 | HEARTH AND HARVEST FOODS #6594 IL       | 13.56       
2026-03-16 | 2026-03-16 | FIELDSTONE MARKET #1286 IL              | 81.91       
2026-03-15 | 2026-03-17 | CORNER BASKET GROCERY #3042 IL          | 21.09       
2026-03-16 | 2026-03-18 | CORNER BASKET GROCERY #3042 IL          | 79.62       
2026-03-17 | 2026-03-18 | HEARTH AND HARVEST FOODS #6594 IL       | 219.37      
2026-03-20 | 2026-03-20 | LANTERN STREET DINER SYNTHFIELD IL      | 71.86       
2026-03-20 | 2026-03-21 | ROADMARK FUEL SYNTHFIELD IL             | 76.64       
2026-03-21 | 2026-03-22 | PRAIRIE GAS AND GO SYNTHFIELD IL        | 74.79       
2026-03-22 | 2026-03-23 | CORNER BASKET GROCERY #3042 IL          | 68.17       
2026-03-22 | 2026-03-24 | LANTERN STREET DINER SYNTHFIELD IL      | 224.20      
2026-03-23 | 2026-03-24 | BRIGHTCELL MOBILE brightcell.example IL | 65.00       
2026-03-23 | 2026-03-24 | CORNER BASKET GROCERY #3042 IL          | 51.68       
2026-03-23 | 2026-03-24 | FIELDSTONE MARKET #1286 IL              | 101.84      
2026-03-23 | 2026-03-25 | SALTGRASS KITCHEN #5313 IL              | 187.01
```

Gold: `{"code": ["DSP-FR-01"], "transaction_codes": ["DSP-FR-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(i)", "statement_deadline": "2026-05-25", "notice_timely": "yes", "new_account": "UNKNOWN", "pos_debit": "no", "provisional_credit_by": "2026-06-02", "resolve_by": "2026-07-02"}]}`

## a-code-r3train-1915 (settlement_break, layout table, noise cancel_resend, duplicate_advice, forwarded)

```text
=== Document 1 of 9: Settlement instruction summary, 10/21/2026, Settlement system export ===
Field                         | Value
------------------------------+------------------------------
Our reference                 | BO73102196
Instruction status            | CANCELLED
Fund / client                 | Testwood Wealth
Executing broker              | Sampleton Brokers
Settlement type               | RECEIVE AGAINST PAYMENT - RVP
ISIN                          | ZZJVAQZNNEK0
Security                      | PROXLEY FOODS 1.75% 2032
Quantity                      | 16,715,000 FAMT
Settlement amount             | 15,609,601.13
Currency                      | USD
Trade date                    | October 21, 2026
Intended settlement date      | October 22, 2026
Safekeeping account           | 54464360
Counterparty delivering agent | IZNAZZE0
Place of settlement (PSET)    | CSDUZZN1

=== Document 2 of 9: Custodian email, 10/21/2026, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref BO73102196

FYI, see below.

---------- Forwarded message ----------
From: settlements@global.example
Date: 10/21/2026

> <AppHdr><BizMsgIdr>CST6407103520</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-21T17:35:00Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>BO73102196</AcctOwnrTxId><AcctSvcrTxId>CST6407103520</AcctSvcrTxId></TxId>
>   <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
>   <TxDtls>
>    <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
>    <FinInstrmId><ISIN>ZZJVAQZNNEK0</ISIN></FinInstrmId>
>    <SttlmQty><FaceAmt>16715000</FaceAmt></SttlmQty>
>    <SttlmAmt><Amt Ccy="USD">15609601.13</Amt></SttlmAmt>
>    <TradDt>2026-10-21</TradDt>
>    <SttlmDt>2026-10-22</SttlmDt>
>    <SfkpgAcct>54464360</SfkpgAcct>
>    <SttlmPties>
>     <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
>     <CtrPty Role="DEAG"><AnyBIC>IZNAZZE0</AnyBIC></CtrPty>
>    </SttlmPties>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 3 of 9: sese.024-style status advice, 10/21/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST8956327296</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-21T18:42:00Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO73102196</AcctOwnrTxId><AcctSvcrTxId>CST6407103520</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJVAQZNNEK0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16715000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 9: Settlement instruction summary, 10/21/2026, Settlement system export ===
Field                         | Value
------------------------------+------------------------------
Our reference                 | BO45947392
Instruction status            | SENT
Replaces                      | BO73102196 (cancelled)
Fund / client                 | Testwood Wealth
Executing broker              | Sampleton Brokers
Settlement type               | RECEIVE AGAINST PAYMENT - RVP
ISIN                          | ZZJVAQZNNEK0
Security                      | PROXLEY FOODS 1.75% 2032
Quantity                      | 16,715,000 FAMT
Settlement amount             | 15,609,601.13
Currency                      | USD
Trade date                    | October 21, 2026
Intended settlement date      | October 22, 2026
Safekeeping account           | 54464360
Counterparty delivering agent | IZNAZZE0
Place of settlement (PSET)    | CSDUZZN2XXX

=== Document 5 of 9: MT548-style status advice, 10/21/2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-10-21 22:43:29 UTC
{1:F01SKZXZZQ6XXXX0000000000}{2:O548LRBMZZH9XXXXN}{4:
:16R:GENL
:20C::SEME//CST8173950217
:23G:INST
:16R:LINK
:20C::RELA//BO45947392
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJVAQZNNEK0
:36B::SETT//FAMT/16715000,
:98A::SETT//20261022
:16S:SETTRAN
-}

=== Document 6 of 9: sese.024-style status advice, 10/22/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST7929754585</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-22T00:41:25Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO45947392</AcctOwnrTxId><AcctSvcrTxId>CST7929754585</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJVAQZNNEK0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16715000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 7 of 9: sese.024-style status advice, 10/22/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST4329072890</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-22T00:51:57Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO45947392</AcctOwnrTxId><AcctSvcrTxId>CST7929754585</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJVAQZNNEK0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16715000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 8 of 9: sese.024-style status advice, 10/22/2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST8616395555</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-22T03:59:52Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO45947392</AcctOwnrTxId><AcctSvcrTxId>CST7929754585</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJVAQZNNEK0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16715000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 9 of 9: sese.024-style status advice, 10/22/2026, Global Custody Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-10-22 05:16:07 UTC
<AppHdr><BizMsgIdr>CST8616395555</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-22T03:59:52Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO45947392</AcctOwnrTxId><AcctSvcrTxId>CST7929754585</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJVAQZNNEK0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>16715000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-22</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-TDM-04"]}`

## a-code-r3train-0647 (mcc, layout app_and_samples, noise none)

```text
=== Document 1 of 2: Merchant application summary, May 21, 2026, Partner referral file ===
Legal name: Specimen & Sons LLC
Doing business as (DBA): Luggage Shop by Proxley
Business address: 2050 Dummy Terrace, Synthfield, IL
Ownership type: LLC
Years in business: 31
Principal: Jun Specimen
Phone: (217) 555-0101
Email: info@luggageshopbyproxley.example
Description of business: Leather goods.
Average ticket: $92.03
Projected annual card volume: $244,000
Sales channels: card present 0%, card not present 100%

=== Document 2 of 2: Sample transaction descriptors, May 21, 2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                             | Amount | Entry   
-----------+----------------------------------------+--------+---------
2026-03-30 | LUGGAGE SHOP BY PROXLE 217-555-0101 IL | 121.72 | CNP-ECOM
2026-04-02 | LUGGAGE SHOP BY PROXLE 217-555-0101 IL | 120.09 | CNP-ECOM
2026-04-10 | LUGGAGE SHOP BY PROXLE 217-555-0101 IL | 113.27 | CNP-ECOM
2026-04-11 | LUGGAGE SHOP BY PROXLE 217-555-0101 IL | 47.54  | CNP-ECOM
```

Gold: `{"code": ["5948"]}`

## a-code-r3train-2009 (settlement_break, layout screen, noise forwarded, mixed_date_formats, out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 21 Sep 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE................... BO23249651
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
EXECUTING BROKER................ Sampleton Brokers
SETTLEMENT TYPE................. Receive vs payment (RVP)
ISIN............................ ZZQSLLSXMQM5
SECURITY........................ STUBBINGTON MEDIA COM
QUANTITY........................ 11000 UNITS
SETTLEMENT AMOUNT............... 1,626,570.00
CURRENCY........................ EUR
TRADE DATE...................... 21 Sep 2026
INTENDED SETTLEMENT DATE........ 23 Sep 2026
SAFEKEEPING ACCOUNT............. SK49390375
COUNTERPARTY DELIVERING AGENT... FEIHZZD4XXX
PLACE OF SETTLEMENT (PSET)...... CSDEZZF1
FRONT OFFICE TRADE ID........... OMS-5730470
BOOK............................ MULTI-ASSET-03
INSTRUCTION ENTERED BY.......... EF97
MATCHING........................ Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 2026-09-21, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-09-21 22:30:32
{1:F01GAJHZZI0XXXX0000000000}{2:O548ADSAZZW5XXXXN}{4:
:16R:GENL
:20C::SEME//GC8423212200
:23G:INST
:16R:LINK
:20C::RELA//BO23249651
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DEPT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZQSLLSXMQM5
:36B::SETT//UNIT/11000,
:98A::SETT//20260923
:16S:SETTRAN
-}

=== Document 3 of 5: Custodian email, 21.09.2026, Sub-custodian Example client service ===
From: client.service@sub-custodian.example
Subject: Status advice for your ref BO23249651

FYI, see below.

---------- Forwarded message ----------
From: settlements@sub-custodian.example
Date: 21.09.2026

> <AppHdr><BizMsgIdr>GC1000276783</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-21T20:26:49Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>BO23249651</AcctOwnrTxId><AcctSvcrTxId>GC1000276783</AcctSvcrTxId></TxId>
>   <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZQSLLSXMQM5</ISIN></FinInstrmId>
>    <SttlmQty><Unit>11000</Unit></SttlmQty>
>    <SttlmDt>2026-09-23</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 4 of 5: sese.024-style status advice, 22 Sep 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC6981656213</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-22T01:23:39Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO23249651</AcctOwnrTxId><AcctSvcrTxId>GC1000276783</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DEPT</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZQSLLSXMQM5</ISIN></FinInstrmId>
   <SttlmQty><Unit>11000</Unit></SttlmQty>
   <SttlmDt>2026-09-23</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: Desk chat, 2026-09-22, Settlements desk chat ===
[01:53] Jun Nullberg: anyone looking at BO23249651? Sampleton Brokers chasing
[01:58] Jun Nullberg: status just updated, place of settlement differs
[02:02] Jory Nullberg: sent an SSI request to Sampleton Brokers's ops team
[02:03] Noor Mockford: understood, I'll let the client team know
```

Gold: `{"code": ["SBR-SSI-03"]}`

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

## a-code-r3train-2359 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 3: Email, November 24, 2026, Cardholder ===
From: Otto Ashgrove-Test <otto18@example.com>
To: disputes@bank.example
Date: 11/24/2026
Subject: Please help - wrong charges

Hello,

I paid Meridian Car Rental on October 8, 2026 for a booking that never happened. There was no car for me at the desk when I arrived.

I booked it by phone. The booking reference was BK-908196. Meridian Car Rental refused to give me a refund.

This has caused me a lot of stress and I would like it resolved. I tried to sort this out myself first but I am getting nowhere. Thank you for looking into this for me.

Thanks,
Otto Ashgrove-Test

=== Document 2 of 3: Statement extract, 10/27/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Otto Ashgrove-Test
Card number: XXXX-XXXX-XXXX-5678
Statement date: 10/27/2026
Statement period: 09/27/2026 to 10/27/2026
All amounts in USD.

Trans date | Post date  | Description                                      | Amount (USD)
-----------+------------+--------------------------------------------------+-------------
09/28/2026 | 09/28/2026 | ROADMARK FUEL STUBBSVILLE GA                     | 51.36       
09/29/2026 | 09/29/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 96.93       
09/30/2026 | 09/30/2026 | CORNER BASKET STUBBSVILLE GA                     | 195.77      
09/30/2026 | 09/30/2026 | ROADMARK FUEL STUBBSVILLE GA                     | 72.06       
09/30/2026 | 10/01/2026 | SQ *ORCHARD TABLE C #7111 GA                     | 151.08      
09/30/2026 | 10/02/2026 | SQ *SALTGRASS KITCHEN STUBBSVILLE GA             | 129.08      
10/04/2026 | 10/04/2026 | CORNER BASKET STUBBSVILLE GA                     | 70.09       
10/04/2026 | 10/05/2026 | CORNER BASKET STUBBSVILLE GA                     | 175.91      
10/05/2026 | 10/05/2026 | FIELDSTONE MARKET STUBBSVILLE GA                 | 140.43      
10/04/2026 | 10/06/2026 | SQ *BRIGHTLOOM HOME GOODS STUBBSVILLE GA         | 425.96      
10/05/2026 | 10/06/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 62.13       
10/05/2026 | 10/06/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 21.07       
10/06/2026 | 10/07/2026 | CORNER BASKET STUBBSVILLE GA                     | 140.49      
10/08/2026 | 10/08/2026 | PRAIRIE GAS AND GO STUBBSVILLE GA                | 91.73       
10/08/2026 | 10/09/2026 | MERIDIAN CAR RENTAL WWW.MERIDIAN.EXAMPLE         | 650.47      
10/08/2026 | 10/10/2026 | HEARTH AND HARVEST FOODS #7099 GA                | 164.97      
10/10/2026 | 10/10/2026 | SQ *SALTGRASS KITCHEN STUBBSVILLE GA             | 96.38       
10/09/2026 | 10/11/2026 | HEARTH AND HARVEST FOODS #7099 GA                | 168.75      
10/09/2026 | 10/11/2026 | SQ *QUILLMARK OFFICE SUPPLY STUBBSVILLE GA       | 42.39       
10/13/2026 | 10/13/2026 | FIELDSTONE MARKET STUBBSVILLE GA                 | 15.62       
10/12/2026 | 10/14/2026 | TST* LANTERN STREET DINER STUBBSVILLE GA         | 178.47      
10/14/2026 | 10/15/2026 | SQ *HARBORVIEW BIS #4282 GA                      | 42.81       
10/15/2026 | 10/15/2026 | JUNIPER NOODLE BAR STUBBSVILLE GA                | 168.32      
10/15/2026 | 10/15/2026 | PAYMENT - THANK YOU                              | 958.07 CR   
10/15/2026 | 10/16/2026 | SQ *QUILLMARK OFFICE SUPPLY STUBBSVILLE GA       | 31.08       
10/19/2026 | 10/19/2026 | ROADMARK FUEL STUBBSVILLE GA                     | 52.76       
10/20/2026 | 10/20/2026 | SQ *HARBORVIEW BIS #4282 GA                      | 213.60      
10/21/2026 | 10/21/2026 | SQ *MARLOW SHOE CO #8369 GA                      | 129.17      
10/21/2026 | 10/22/2026 | HARBORSIDE HOME INSURANCE WWW.HARBORSIDE.EXAMPLE | 52.10       
10/22/2026 | 10/22/2026 | FIELDSTONE MARKET STUBBSVILLE GA                 | 169.58      
10/22/2026 | 10/23/2026 | FIELDSTONE MARKET STUBBSVILLE GA                 | 203.41      
10/23/2026 | 10/23/2026 | FIELDSTONE MARKET STUBBSVILLE GA                 | 219.59      
10/23/2026 | 10/23/2026 | HEARTH AND HARVEST FOODS #7099 GA                | 86.24       
10/23/2026 | 10/23/2026 | SQ *QUILLMARK OFFICE SUPPLY STUBBSVILLE GA       | 306.59      
10/23/2026 | 10/24/2026 | TST* COPPERLEAF GRILL STUBBSVILLE GA             | 186.88      
10/24/2026 | 10/24/2026 | ROADMARK FUEL STUBBSVILLE GA                     | 98.92       
10/23/2026 | 10/25/2026 | HEARTH AND HARVEST FOODS #7099 GA                | 138.61      
10/27/2026 | 10/27/2026 | PURCHASE INTEREST CHARGE                         | 47.91

=== Document 3 of 3: Pending transactions screen, October 8, 2026, Mobile app ===
Pending transactions (screenshot)
2026-10-08  MERIDIAN CAR RENTAL WWW.MERIDIAN.EXAMPLE  650.47  PENDING
```

Gold: `{"code": ["DSP-GS-02"], "transaction_codes": ["DSP-GS-02"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-12-26", "notice_timely": "yes", "acknowledge_by": "2026-12-24", "resolve_by": "2027-02-22"}]}`

## a-code-r3train-1308 (mcc, layout three_docs, noise agent_suggested_code, processing_history)

```text
=== Document 1 of 3: Merchant application summary, 2026-03-01, Acquirer onboarding portal ===
Legal name: Specimen & Sons LLC
Doing business as (DBA): Mockford & Notreal Secretarial Services
Business address: 3001 Sample Lane, Placeholder Springs, CO
Ownership type: LLC
Years in business: 17
Principal: Farah Specimen
Phone: (970) 555-0192
Email: info@mockfordnotrealsecretarialservices.example
Description of business: Transcription and typing.
Average ticket: $848.04
Projected annual card volume: $723,000
Sales channels: card present 70%, card not present 30%
MCC suggested by sales agent (not verified): 7342

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks | Refunds
---------+-------------+------------+-------------+--------
Sep 2025 | 80          | $68,463.54 | 0           | 1      
Oct 2025 | 73          | $67,085.95 | 0           | 1      
Nov 2025 | 96          | $91,692.71 | 0           | 1      
Dec 2025 | 70          | $66,700.73 | 0           | 1      
Jan 2026 | 67          | $57,522.21 | 0           | 1      
Feb 2026 | 45          | $34,567.45 | 0           | 0

=== Document 2 of 3: Website excerpt, 2026-02-11, www.mockfordnotrealsecretarialservices.example ===
Mockford & Notreal Secretarial Services: transcription and typing, from a team that has worked in Placeholder Springs since 2009.

Our services:
- Transcription and typing, typical price $790
- Secretarial support, by appointment

Questions? Call us at (970) 555-0192 or email info@mockfordnotrealsecretarialservices.example.

=== Document 3 of 3: Sample transaction descriptors, 2026-03-01, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                                 | Amount   | Entry
-----------+--------------------------------------------+----------+------
2026-01-16 | MOCKFORD & NOTREAL SECRET PLACEHOLDER S CO | 706.26   | MOTO 
2026-01-16 | MOCKFORD & NOTREAL SECRET PLACEHOLDER S CO | 753.97   | CTLS 
2026-01-17 | MOCKFORD & NOTREAL SECRET PLACEHOLDER S CO | 624.38   | MAG  
2026-01-25 | MOCKFORD & NOTREAL SECRET PLACEHOLDER S CO | 1,362.28 | CHIP
```

Gold: `{"code": ["7339"]}`

## a-code-r3train-0967 (mcc, layout three_docs, noise agent_suggested_code, ocr, processing_history)

```text
=== Document 1 of 3: Merchant application summary, 07/18/2026, Partner referral file ===
Legal name: Trialby & Sons LLC
Doing  business as (DBA): Ashgrove-Test's Gadget Fix
Business address: 4916 Sample Lane, Sampleton, OH
Ownership type: LLC
Years in business: 36
Principal: Jory Trialby
Phone: (614) 555-0154
Email: info@ashgrovetestsgadgetfix.example
Description of business: Electronics repairs.
Average ticket: $293.99
Projected annual card volume: $298,000
Sales channels: card present 30%, card not present 70%
MCC suggested by sales .agent (not verified): 7623

Prior processing history (from statements on file):
Month    | Sales count | Volume     | Chargebacks |` Refunds
---------+-------------+------------+-------------+--------
Jan 2026 | 118         | $31,706.52 | 0           | 2      
Feb 2026 | 80          | $23,857.15 | 0           | 2      
Mar 2026 | 111         | $32',439.24 | 0           | 0      
Apr 2026 | 74          | $20,408.34 | 0           | 1      
May 2026 | 75          | .$24,700.37 | 0           | 0      
Jun 2026 | 91          | $26,039..34 | 0           | 1

=== Document 2 of 3: Website excerpt, 07/17/2026, www.ashgrovetestsgadgetfix.example ===
Ashgrove-Test's Gadget Fix has served customers in Sampleton and the surrounding area since 1990.

What we offer:
- TV and audio repairs. Ask us for a quote.

Terms:
Cancellations: tell us at least 48 hours before the booked date for a full refund.
Quotes are valid for 30 days.
We keep card details on file only with written consent.

Questions? Call us at (614) 555-0154 or email info@ashgrovetestsgadgetfix.example.
Opening hours: Mon-Fri 9:00-18:00, Sat 10:00-16:00.

=== Document 3 of 3: Sample transaction descriptors, 07/18/2026, Gateway export ===
Recent authorizations (gateway export):
Date       | Descriptor                          | Amount | Entry   
-----------+-------------------------------------+--------+---------
2026-05-29 | ASHGROVE-TEST'S GADGET SAMPLETON OH | 270.44 | CTLS    
2026-05-31 | ASHGROVE-TEST'S GADGET SAMPLETON OH | 351.34 | CNP-ECOM
2026-06-08 | ASHGROVE-TEST'S GADGET SAMPLETON OH | 228.94 | CNP-ECOM
2026-06-08 | ASHGROVE-TEST'S GADGET SAMPLETON OH | 191.37 | CNP-ECOM
2026-06-10 | ASHGROVE-TEST'S GADGET SAMPLETON OH | 175.26 | CHIP
```

Gold: `{"code": ["7622"]}`
