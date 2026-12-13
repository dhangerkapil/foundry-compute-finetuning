# Review sample, round 3 (generator 1.1.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 2. Verdicts are in data/REVIEW.md.

## a-code-r3train-0534 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 3: Call note, 15 Mar 2026, Contact centre ===
CALL NOTE | agent: Grace L. | caller: Elio Quillfeather | 15 Mar 2026
- Caller verified via security questions as Elio Quillfeather.
- Caller states: I was charged the wrong amount at Greenleaf Lawn Care on 01/11/2026. The bill I agreed was $868.87, and the posted amount is higher.
- I only noticed the difference when it posted.
- I asked Greenleaf Lawn Care for my money back and they refused.
- Case reference CS-2026808-399 given to the customer.
- Advised caller of the dispute process and that we may contact the merchant.
- Call duration 22 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 3: Chat transcript, March 28, 2026, Contact centre ===
Chat session started 03/28/2026 10:00
[10:01] Agent (Marcus): Hi, thanks for contacting us. How can I help today?
[10:02] Elio: Hi, I need to dispute something on my card.
[10:02] Agent (Marcus): I can help with that. Can you confirm your full name and the first line of your address?
[10:03] Elio: Elio Quillfeather, 676 Trial Parkway.
[10:03] Agent (Marcus): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[10:04] Elio: I am writing again about the charges I reported.
[10:06] Elio: Following up as promised.
[10:08] Elio: I have also changed my online banking password just in case.
[10:09] Agent (Marcus): Got it. I can see that charge on your account.
[10:10] Elio: I keep my receipts, so I can send anything you need.
[10:14] Agent (Marcus): I have raised a dispute for you. You will get an update by email.

=== Document 3 of 3: Statement extract, 02/05/2026, Card system ===
Statement extract - Rewards Mastercard Credit Card
Cardholder: Elio Quillfeather
Card number: XXXX-XXXX-XXXX-8942
Closing date: 02/05/2026
Statement period: 01/06/2026 to 02/05/2026
All amounts in USD.

Trans date | Post date  | Description                  | Amount (USD)
-----------+------------+------------------------------+-------------
01/09/2026 | 01/09/2026 | CORNER BASKET GRO TESTVILLE  | 198.80      
           |            | TX                           |             
01/09/2026 | 01/09/2026 | CORNER BASKET GRO TESTVILLE  | 116.96      
           |            | TX                           |             
01/11/2026 | 01/13/2026 | SQ *GREENLEAF LAWN CARE      | 881.37      
           |            | TESTVILLE TX                 |             
01/15/2026 | 01/15/2026 | PAYPAL *PINECREST FITNESS    | 69.47       
           |            | CLUB TESTVILLE TX            |             
01/16/2026 | 01/16/2026 | PAYMENT - THANK YOU          | 804.87 CR   
01/18/2026 | 01/20/2026 | FIELDSTONE MARKET TESTVILLE  | 91.57       
           |            | TX                           |             
01/19/2026 | 01/21/2026 | ROADMARK FUEL TESTVILLE TX   | 96.21       
01/22/2026 | 01/22/2026 | FOREIGN TRANSACTION FEE      | 1.46        
01/22/2026 | 01/22/2026 | READWISE DIGITAL MAGAZINES   | 41.51       
           |            | readwise.example TX          |             
01/23/2026 | 01/25/2026 | ROADMARK FUEL TESTVILLE TX   | 56.70       
01/25/2026 | 01/26/2026 | MARLOW SHOE CO #2723 TX      | 70.48       
01/25/2026 | 01/27/2026 | PRAIRIE GAS AND GO #1623 TX  | 34.89       
01/26/2026 | 01/27/2026 | CEDARLINE STREAMING          | 33.54       
           |            | TESTVILLE TX                 |             
01/30/2026 | 01/31/2026 | HEARTH AND HARVEST FOODS     | 208.15      
           |            | #4954 TX                     |             
01/30/2026 | 01/31/2026 | ORCHARD TABLE CAFE           | 60.89       
           |            | TESTVILLE TX                 |             
01/31/2026 | 02/02/2026 | ROADMARK FUEL TESTVILLE TX   | 108.45      
02/02/2026 | 02/02/2026 | CEDARLINE STREAMING          | 48.45       
           |            | TESTVILLE TX                 |             
02/02/2026 | 02/02/2026 | HEARTH AND HARVEST FOODS     | 149.44      
           |            | #4954 TX                     |             
02/02/2026 | 02/02/2026 | QUILLMARK OFFIC TESTVILLE TX | 380.38
```

Gold: `{"code": ["DSP-AC-01"], "transaction_codes": ["DSP-AC-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(2)", "statement_deadline": "2026-04-06", "notice_timely": "yes", "acknowledge_by": "2026-04-14", "resolve_by": "2026-06-13"}]}`

## a-code-r3train-1244 (settlement_break, layout screen, noise correction, duplicate_advice, mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-08-19, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  DRAFTWELL CAPITAL PARTNERS
============================================================
OUR REFERENCE................... STL14920238
INSTRUCTION STATUS.............. SENT
FUND / CLIENT................... Draftwell Capital Partners
EXECUTING BROKER................ Placeholt Execution
SETTLEMENT TYPE................. Receive vs payment (RVP)
ISIN............................ ZZ2YH8VSBMX2
SECURITY........................ TEMPLEBY UTILITIES ORD
QUANTITY........................ 9,000 UNITS
SETTLEMENT AMOUNT............... 2,197,980.00
CURRENCY........................ GBP
TRADE DATE...................... 19/08/2026
INTENDED SETTLEMENT DATE........ 21/08/2026
SAFEKEEPING ACCOUNT............. SK59536694
COUNTERPARTY DELIVERING AGENT... EYMFZZH4001
PLACE OF SETTLEMENT (PSET)...... CSDGZZL1
OUR CUSTODIAN................... Sub-custodian Example

=== Document 2 of 5: MT548-style status advice, 19 Aug 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-08-19 16:00:19
{1:F01RHKTZZA7XXXX0000000000}{2:O548IDZHZZH7XXXXN}{4:
:16R:GENL
:20C::SEME//S2495214602
:23G:INST
:16R:LINK
:20C::RELA//STL14920238
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ2YH8VSBMX2
:36B::SETT//UNIT/9000,
:98A::SETT//20260821
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 19/08/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2455201666</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-19T21:02:28Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL14920238</AcctOwnrTxId><AcctSvcrTxId>CST2455201666</AcctSvcrTxId></TxId>
  <PrcgSts><Rjctd><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>INSTRUCTION REJECTED, MANDATORY FIELD MISSING</AddtlRsnInf></Rsn></Rjctd></PrcgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ2YH8VSBMX2</ISIN></FinInstrmId>
   <SttlmQty><Unit>9000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">2197980.00</Amt></SttlmAmt>
   <TradDt>2026-08-19</TradDt>
   <SttlmDt>2026-08-21</SttlmDt>
   <SfkpgAcct>SK59536694</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>EYMFZZH4001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: Desk chat, 2026-08-19, Settlements desk chat ===
[21:44] Elio Nullberg: anyone looking at STL14920238? Placeholt Execution chasing
[21:46] Cyrus Placeholt: isn't it 9,700 shares? that's what I have on my blotter
[21:52] Elio Nullberg: hmm, will check with FO
[21:57] Cyrus Placeholt: latest from the custodian: it was rejected for a missing field
[22:00] Xia Ashgrove-Test: repair team is on it
[22:04] Xia Ashgrove-Test: noted, will update the break log

=== Document 5 of 5: sese.024-style status advice, 19/08/2026, Sub-custodian Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-08-19 21:51:50 UTC
<AppHdr><BizMsgIdr>CST2455201666</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-19T21:02:28Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL14920238</AcctOwnrTxId><AcctSvcrTxId>CST2455201666</AcctSvcrTxId></TxId>
  <PrcgSts><Rjctd><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>INSTRUCTION REJECTED, MANDATORY FIELD MISSING</AddtlRsnInf></Rsn></Rjctd></PrcgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZ2YH8VSBMX2</ISIN></FinInstrmId>
   <SttlmQty><Unit>9000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="GBP">2197980.00</Amt></SttlmAmt>
   <TradDt>2026-08-19</TradDt>
   <SttlmDt>2026-08-21</SttlmDt>
   <SfkpgAcct>SK59536694</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>EYMFZZH4001</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-OPS-04"]}`

## a-code-r3train-1071 (settlement_break, layout screen, noise none)

```text
=== Document 1 of 5: Settlement instruction summary, 03/26/2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  TESTWOOD WEALTH
============================================================
OUR REFERENCE................... BO43230773
INSTRUCTION STATUS.............. LIVE - AWAITING SETTLEMENT
FUND / CLIENT................... Testwood Wealth
EXECUTING BROKER................ Example Securities
SETTLEMENT TYPE................. RVP
ISIN............................ ZZS04PJ9WNX9
SECURITY........................ SYNTHBY TELECOM CL A
QUANTITY........................ 136864 UNITS
SETTLEMENT AMOUNT............... 5,549,835.20
CURRENCY........................ USD
TRADE DATE...................... 03/26/2026
INTENDED SETTLEMENT DATE........ 03/27/2026
COUNTERPARTY DELIVERING AGENT... NAJWZZL8XXX
PLACE OF SETTLEMENT (PSET)...... CSDUZZN2XXX
OUR CUSTODIAN................... Sub-custodian Example

=== Document 2 of 5: sese.024-style status advice, 03/26/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2862976508</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-26T18:56:21Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO43230773</AcctOwnrTxId><AcctSvcrTxId>CST2862976508</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZS04PJ9WNX9</ISIN></FinInstrmId>
   <SttlmQty><Unit>136864</Unit></SttlmQty>
   <SttlmDt>2026-03-27</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 5: MT548-style status advice, 03/26/2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-03-26 22:28:22 UTC
{1:F01MXGKZZW8XXXX0000000000}{2:O548OCMRZZF4XXXXN}{4:
:16R:GENL
:20C::SEME//CST8450970470
:23G:INST
:16R:LINK
:20C::RELA//BO43230773
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DMON
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZS04PJ9WNX9
SYNTHBY TELECOM CL A
:36B::SETT//UNIT/136864,
:19A::SETT//USD5549835,20
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260327
:98A::TRAD//20260326
:16R:SETPRTY
:95P::DEAG//NAJWZZL8XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDUZZN2XXX
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 4 of 5: sese.024-style status advice, 03/27/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST1035009906</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-27T00:35:52Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO43230773</AcctOwnrTxId><AcctSvcrTxId>CST1035009906</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZS04PJ9WNX9</ISIN></FinInstrmId>
   <SttlmQty><Unit>136864</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">5549835.20</Amt></SttlmAmt>
   <TradDt>2026-03-26</TradDt>
   <SttlmDt>2026-03-27</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN2XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>NAJWZZL8XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: MT548-style status advice, 03/27/2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-03-27 06:58:28 UTC
{1:F01MXGKZZW8XXXX0000000000}{2:O548OCMRZZF4XXXXN}{4:
:16R:GENL
:20C::SEME//CST7770882456
:23G:INST
:16R:LINK
:20C::RELA//BO43230773
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//SECURITY NOT ON AGENT STATIC, INSTRUCTION CANNOT BE PROCESSED
:16S:REAS
:16R:REAS
:24B::PEND//CYCL
:70D::REAS//DEPOSITORY BATCH DELAYED BY OUTAGE, AWAITING NEXT CYCLE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZS04PJ9WNX9
:36B::SETT//UNIT/136864,
:98A::SETT//20260327
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-STA-01", "SBR-CPM-06"]}`

## a-code-r3train-0683 (settlement_break, layout table, noise cancel_resend, forwarded)

```text
=== Document 1 of 7: Settlement instruction summary, 2026-10-26, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | BO20084082
Instruction status           | CANCELLED
Executing broker             | Placeholt Execution
Settlement type              | Deliver free of payment (DFP)
ISIN                         | ZZWIR4RH4IZ6
Security                     | PROXLEY FOODS CL A
Quantity                     | 224,976 UNITS
Settlement amount            | n/a (free of payment)
Trade date                   | 26 Oct 2026
Intended settlement date     | 28 Oct 2026
Safekeeping account          | SK56483650
Counterparty receiving agent | FXFKZZD2001
Place of settlement (PSET)   | CSDGZZL1
Our custodian                | Sub-custodian Example

=== Document 2 of 7: MT548-style status advice, 2026-10-26, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-10-26 02:17:07 UTC
{1:F01OZBTZZR7XXXX0000000000}{2:O548IWXZZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//GC7171147811
:23G:INST
:16R:LINK
:20C::RELA//BO20084082
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWIR4RH4IZ6
PROXLEY FOODS CL A
:36B::SETT//UNIT/224976,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20261028
:98A::TRAD//20261026
:16R:SETPRTY
:95P::REAG//FXFKZZD2001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDGZZL1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK56483650
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 7: sese.024-style status advice, 2026-10-26, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S7214103509</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-26T03:00:07Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO20084082</AcctOwnrTxId><AcctSvcrTxId>S7214103509</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANS</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZWIR4RH4IZ6</ISIN></FinInstrmId>
   <SttlmQty><Unit>224976</Unit></SttlmQty>
   <SttlmDt>2026-10-28</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 7: Settlement instruction summary, 2026-10-26, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | SI83509260
Instruction status           | LIVE
Replaces                     | BO20084082 (cancelled)
Fund / client                | Draftwell Capital Partners
Executing broker             | Placeholt Execution
Settlement type              | Deliver free of payment (DFP)
ISIN                         | ZZWIR4RH4IZ6
Security                     | PROXLEY FOODS CL A
Quantity                     | 224976 UNITS
Settlement amount            | n/a (free of payment)
Trade date                   | 26 Oct 2026
Intended settlement date     | 28 Oct 2026
Safekeeping account          | SK56483650
Counterparty receiving agent | LBEIZZU4
Place of settlement (PSET)   | CSDGZZL1

=== Document 5 of 7: MT548-style status advice, 2026-10-26, Sub-custodian Example via SWIFT ===
RCVD 2026-10-26 20:03:07 INPUT QUEUE CUSTODY-IN
{1:F01OZBTZZR7XXXX0000000000}{2:O548IWXZZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//CST7069421568
:23G:INST
:98C::PREP//20261026200056
:16R:LINK
:20C::RELA//SI83509260
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWIR4RH4IZ6
:36B::SETT//UNIT/224976,
:98A::SETT//20261028
:16S:SETTRAN
-}

=== Document 6 of 7: Custodian email, 2026-10-27, Sub-custodian Example client service ===
From: client.service@sub-custodian.example
Subject: Status advice for your ref SI83509260

Fwd for review.

---------- Forwarded message ----------
From: settlements@sub-custodian.example
Date: 2026-10-27

> <AppHdr><BizMsgIdr>S6712647011</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-27T00:42:39Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>SI83509260</AcctOwnrTxId><AcctSvcrTxId>S6712647011</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZWIR4RH4IZ6</ISIN></FinInstrmId>
>    <SttlmQty><Unit>224976</Unit></SttlmQty>
>    <SttlmDt>2026-10-28</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 7 of 7: MT548-style status advice, 2026-10-28, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-10-28 08:18:21
{1:F01OZBTZZR7XXXX0000000000}{2:O548IWXZZZN2XXXXN}{4:
:16R:GENL
:20C::SEME//S8776193408
:23G:INST
:98C::PREP//20261028081709
:16R:LINK
:20C::RELA//SI83509260
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//AWAITING INCOMING DELIVERY ON LINKED PURCHASE, CHAIN FAIL
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWIR4RH4IZ6
PROXLEY FOODS CL A
:36B::SETT//UNIT/224976,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20261028
:98A::TRAD//20261026
:16R:SETPRTY
:95P::REAG//LBEIZZU4
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//CSDGZZL1
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK56483650
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-SEC-02"]}`

## a-code-r3val-0040 (dispute, layout statement_first/trans_post, noise forwarded, mixed_date_formats, superseded_document)

```text
=== Document 1 of 5: Transaction history export, 03/03/2026, Card system ===
Online transaction history (export) - Visa Debit
Cardholder: Ines Demoworth
Card number: XXXX-XXXX-XXXX-6013
Showing transactions 01/27/2026 to 02/26/2026. Printed 03/03/2026.
All amounts in USD.

Trans date | Post date  | Description                                  | Amount (USD)
-----------+------------+----------------------------------------------+-------------
01/30/2026 | 01/31/2026 | ROADMARK FUEL EXAMPLEPORT WA                 | 76.77       
02/06/2026 | 02/07/2026 | ROADMARK FUEL EXAMPLEPORT WA                 | 72.91       
02/07/2026 | 02/08/2026 | ROADMARK FUEL EXAMPLEPORT WA                 | 88.42       
02/06/2026 | 02/09/2026 | SQ *SUMMIT PHOTOGRAPHY STUDIO EXAMPLEPORT WA | 342.60      
02/08/2026 | 02/09/2026 | QUILLMARK OFFICE S #7187 WA                  | 143.76      
02/08/2026 | 02/09/2026 | FERNHILL GARDE EXAMPLEPORT WA                | 398.86      
02/10/2026 | 02/10/2026 | READWISE DIGITAL MAGAZINES 555-0146 WA       | 21.01       
02/11/2026 | 02/11/2026 | CORNER BASKET GROCERY #7019 WA               | 53.26       
02/11/2026 | 02/11/2026 | HARBORVIEW BISTR EXAMPLEPORT WA              | 219.85      
02/11/2026 | 02/12/2026 | CEDARLINE STREAMING cedarline.example WA     | 33.54       
02/14/2026 | 02/14/2026 | PRAIRIE GAS AND GO EXAMPLEPORT WA            | 34.41       
02/13/2026 | 02/15/2026 | FIELDSTONE MARKET EXAMPLEPORT WA             | 189.94      
02/14/2026 | 02/15/2026 | TST* LANTERN STREET DI EXAMPLEPORT WA        | 154.64      
02/15/2026 | 02/17/2026 | QUILLMARK OFFICE S #7187 WA                  | 349.87

=== Document 2 of 5: Letter, 2026-03-04, Cardholder ===
Ines Demoworth
8121 Placeholder Avenue
Exampleport WA 00036

4 Mar 2026

Card Disputes Department
First Example Bank
PO Box 0100

Dear Sir or Madam,

I was charged the wrong amount at Summit Photography Studio for 342.60 USD on 2026-02-06. The bill I agreed was $332.60, and the posted amount is higher. I paid in person with chip and PIN. I only noticed the difference when it posted. I kept the receipt, which shows the correct total. Summit Photography Studio refused to give me a refund. This is on my debit card.

I have been a customer for years and this is the first time I have had to do this. I would appreciate it if someone could look into this quickly. I have also changed my online banking password just in case.

Yours faithfully,
Ines Demoworth

=== Document 3 of 5: Web dispute form, 03/06/2026, Cardholder ===
Submitted: March 6, 2026
Name: Ines Demoworth
Contact phone: (415) 555-0130
What happened: I was charged the wrong amount at Fernhill Garden Centre for 398.86 USD. The bill I agreed was $388.86, and the posted amount is higher. I only noticed the difference when it posted. I kept the receipt, which shows the correct total. I have found more charges I need to dispute.
Anything else: Honestly I am frustrated, because I only noticed this when I was going through my statement.

=== Document 4 of 5: Merchant reply, 02/28/2026, Fernhill Garden Centre ===
From: care@fernhill.example
To: ines11@example.net
Date: 02/28/2026
Subject: Your request

Dear Ines Demoworth,

Thank you for contacting Fernhill Garden Centre customer care about your payment of $398.86 on February 8, 2026.
We have agreed to refund $199.43 to your card. Please allow 5 to 10 business days for it to appear.
We have reviewed the order history, the payment record and our notes from your previous contact.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-494721

Kind regards,
Fernhill Garden Centre Customer Care

=== Document 5 of 5: Merchant reply, March 4, 2026, Fernhill Garden Centre ===
Fwd for review.

---------- Forwarded message ----------
From: Ines Demoworth <ines11@example.net>
Date: 2026-03-05

> From: care@fernhill.example
> To: ines11@example.net
> Date: March 4, 2026
> Subject: Your request
>
> Dear Ines Demoworth,
>
> Thank you for contacting Fernhill Garden Centre customer care about your payment of USD 398.86 on 02/08/2026.
> This email replaces our message of February 28, 2026.
> We have agreed to refund 398.86 USD to your card. Please allow 5 to 10 business days for it to appear.
> Our records show the order was processed in line with the terms you accepted at checkout.
> Please do not reply to this address; use the contact form on our website quoting your order reference.
>
> Order reference: ORD-285365
>
> Kind regards,
> Fernhill Garden Centre Customer Care
```

Gold: `{"code": ["DSP-AC-01"], "transaction_codes": ["DSP-AC-01", "DSP-AC-01"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "yes", "provisional_credit_by": "2026-03-18", "resolve_by": "2026-06-02"}, {"code": "DSP-AC-01", "regulation": "Reg E", "reg_ref": "12 CFR 1005.11(a)(1)(ii)", "statement_deadline": "UNKNOWN", "notice_timely": "UNKNOWN", "new_account": "UNKNOWN", "pos_debit": "UNKNOWN", "provisional_credit_by": "2026-03-18", "resolve_by": "2026-04-18"}]}`

## a-code-r3train-2081 (dispute, layout contacts_first/trans_post, noise mixed_date_formats, ocr)

```text
=== Document 1 of 3: Web dispute form, 2026-11-22, Cardholder ===
Submitted: 2026-11-22
Name: Bram Draftwell
Contact phone: 07700 900323
What happened: What arrived from Quillmark Office Supply does not match the listing; the filing cabinet is a different size and colour. I ordered it online. I have photos of what arrived next to the listing. Quillmark Office Supply refused to give me a refund.
Anything else: I tried to sort this out myself first but I am getting nowhere.

=== Document 2 of 3: Statement extract, 10/09/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Bram Draftwell
Card number: XXXX-XXXX-XXXX-6650
Closing date: 10/09/2026
Statement period: 11/08/2026 to 10/09/2026
All amounts in GBP.

Trans date | Post date  | Description                                    | Amount (GBP)
-----------+------------+------------------------------------------------+-------------
13/08/2026 | 13/08/2026 | LANTERN STREET #4628 GB                        | 111.39      
14/08/2026 | 15/08/2026 | READWISE DIGITAL 555-0105 GB                   | 30.92       
14/08/2026 | 16/08/2026 | CORNER BASKET GROCERY #3706 GB                 | 201.07      
15/08/2026 | 17/08/2026 | TST* HARBORVIEW BISTRO #3845 GB                | 92.32       
17/08/2026 | 17/08/2026 | MARLOW SHOE CO EXAMPLEFORD GB                  | 379.51      
17/08/2026 | 17/08/2026 | PAYPAL *KETTLEBELL ONLI EXAMPLEFORD GB         | 71.80       
18/08/2026 | 18/08/2026 | ROADMARK FUEL #674 GB                          | 44.57       
19/08/2026 | 20/08/2026 | PAYPAL *CEDARLINE STREAMI cedarline.example GB | 40.32       
20/08/2026 | 20/08/2026 | ROADMARK FUEL #674 GB                          | 61.12       
21/08/2026 | 21/08/2026 | TST* SALTGRASS KITCHEN #7927 GB                | 103.31      
20/08/2026 | 22/08/2026 | TST* SALTGRASS KITCHEN #7927 GB                | 212.93      
21/08/2026 | 23/08/2026 | PRAIRIE GAS AND GO EXAMPLEFORD GB              | 105.83      
23/08/2026 | 23/08/2026 | FERNHILL GARDEN CENTRE EXAMPLEFORD GB          | 175.03      
22/08/2026 | 24/08/2026 | READWISE DIGITAL 555-0105 GB                   | 19.10       
24/08/2026 | 24/08/2026 | TIDEWATER APPAREL EXAMPLEFORD GB               | 123.62      
23/08/2026 | 25/08/2026 | FIELDSTONE MARKET EXAMPLEFORD GB               | 61.26       
25/08/2026 | 26/08/2026 | ROADMARK FUEL #674 GB                          | 93.82       
25/08/2026 | 27/08/2026 | MARLOW SHOE CO EXAMPLEFORD GB                  | 411.74      
29/08/2026 | 29/08/2026 | CEDAR AND PINE OUTFITTERS EXAMPLEFORD GB       | 145.08      
28/08/2026 | 30/08/2026 | TST* HARBORVIEW BISTRO #3845 GB                | 178.25      
29/08/2026 | 31/08/2026 | MARLOW SHOE CO EXAMPLEFORD GB                  | 130.43      
01/09/2026 | 01/09/2026 | MARLOW SHOE CO EXAMPLEFORD GB                  | 385.07      
01/09/2026 | 02/09/2026 | PAYPAL *QUILLMARK OFFICE S 555-0160 GB         | 313.44      
01/09/2026 | 03/09/2026 | BRIGHTLOOM HOME GOODS EXAMPLEFORD GB           | 332.91      
02/09/2026 | 03/09/2026 | BRIGHTLOOM HOME GOODS EXAMPLEFORD GB           | 338.34      
02/09/2026 | 03/09/2026 | PRAIRIE GAS AND GO EXAMPLEFORD GB              | 93.91       
03/09/2026 | 03/09/2026 | PRAIRIE GAS AND GO EXAMPLEFORD GB              | 69.72       
03/09/2026 | 04/09/2026 | MARLOW SHOE CO EXAMPLEFORD GB                  | 409.05      
04/09/2026 | 04/09/2026 | LANTERN STREET #4628 GB                        | 195.31      
04/09/2026 | 05/09/2026 | TIDEWATER APPAREL EXAMPLEFORD GB               | 228.45      
05/09/2026 | 06/09/2026 | PINECREST FITN pinecrest.example GB            | 36.81       
06/09/2026 | 06/09/2026 | PAYPAL *KETTLEBELL ONLI EXAMPLEFORD GB         | 67.10       
07/09/2026 | 07/09/2026 | BRIGHTLOOM HOME GOODS EXAMPLEFORD GB           | 26.16

=== Document 3 of 3: Order confirmation, 01/09/2026, Cardholder upload ===
Quillmark Office Supply
Date: 01/09/2026
Total: £313.44
Thank you for your purchase
```

Gold: `{"code": ["DSP-GS-03"], "transaction_codes": ["DSP-GS-03"]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-code-r3train-0606 (mcc, layout three_docs, noise aggregator_prefix)

```text
=== Document 1 of 3: Merchant application summary, 2026-05-05, Underwriting queue ===
Legal name: Ashgrove-Test LLC
Doing business as (DBA): Fakenham-Lowe & Specimen Paper Merchants INC
Business address: 3197 Dummy Terrace, Placeholder Springs, CO
Ownership type: Corporation
Years in business: 19
Principal: Cleo Ashgrove-Test
Phone: (808) 555-0176
Email: info@fakenhamlowespecimenpapermerchantsinc.example
Description of business: Office supplies and paper.
Average ticket: $317.60
Projected annual card volume: $1,045,000
Sales channels: card present 85%, card not present 15%

=== Document 2 of 3: Catalogue excerpt, 2026-04-12, Merchant upload (PDF) ===
Welcome to Fakenham-Lowe & Specimen Paper Merchants INC. We are family-run and have been based in Placeholder Springs since 2007.

Selected lines (current catalogue):
- Printing and writing paper (from $158.11)
- Office supplies and paper: $119.63 and up

Customer reviews (from our site):
"Would use again." - D. K.
"Friendly team and fair prices." - A. R., Placeholder Springs

We accept all major cards and contactless payments.

=== Document 3 of 3: Sample transaction descriptors, 2026-05-05, Acquirer test log ===
Test and sample authorizations:
Date       | Descriptor                              | Amount   | Entry       
-----------+-----------------------------------------+----------+-------------
2026-03-21 | SP *FAKENHAM-LOWE & SP PLACEHOLDER S CO | 47.75    | TOKEN-WALLET
2026-03-22 | SP *FAKENHAM-LOWE & SP PLACEHOLDER S CO | 1,270.40 | CTLS        
2026-03-23 | SP *FAKENHAM-LOWE & SP PLACEHOLDER S CO | 873.97   | CHIP        
2026-03-24 | SP *FAKENHAM-LOWE & SP PLACEHOLDER S CO | 58.02    | CTLS        
2026-03-31 | SP *FAKENHAM-LOWE & SP PLACEHOLDER S CO | 222.59   | CTLS        
2026-04-06 | SP *FAKENHAM-LOWE & SP PLACEHOLDER S CO | 40.18    | CTLS
```

Gold: `{"code": ["5111"]}`

## a-code-r3train-0666 (settlement_break, layout table, noise none)

```text
=== Document 1 of 3: Settlement instruction summary, 09/08/2026, Settlement system export ===
Field                         | Value
------------------------------+-----------------------------
Our reference                 | INS48576952
Instruction status            | SENT
Fund / client                 | Examplegate Asset Management
Executing broker              | Mockridge Markets
Settlement type               | Receive vs payment (RVP)
ISIN                          | ZZHJXCU4O0J7
Security                      | QUILLFEATHER PHARMA ORD
Quantity                      | 8,000 UNITS
Settlement amount             | 2,436,080.00
Currency                      | USD
Trade date                    | 09/08/2026
Intended settlement date      | 09/09/2026
Safekeeping account           | SK82665758
Counterparty delivering agent | SOOBZZB0
Place of settlement (PSET)    | CSDUZZN1

=== Document 2 of 3: sese.024-style status advice, 09/08/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S9286678009</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-08T14:32:56Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS48576952</AcctOwnrTxId><AcctSvcrTxId>S9286678009</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DQUA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZHJXCU4O0J7</ISIN></FinInstrmId>
   <SttlmQty><Unit>8000</Unit></SttlmQty>
   <SttlmDt>2026-09-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 3: sese.024-style status advice, 09/08/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2935159025</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-08T15:07:24Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS48576952</AcctOwnrTxId><AcctSvcrTxId>CST2935159025</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DSEC</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZHJXCU4O0J7</ISIN></FinInstrmId>
   <SttlmQty><Unit>8000</Unit></SttlmQty>
   <SttlmDt>2026-09-09</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-TDM-07"]}`

## a-code-r3train-1332 (mcc, layout three_docs, noise none)

```text
=== Document 1 of 3: Merchant application summary, 2026-02-13, Partner referral file ===
Legal name: Draftwell Inc.
Doing business as (DBA): Templeby's Plate Makers
Business address: 1443 Fixture Way, Fixture City, AZ
Ownership type: S corporation
Years in business: 23
Principal: Lena Draftwell
Phone: (512) 555-0160
Email: info@templebysplatemakers.example
Description of business: Typesetting and layout.
Average ticket: $179.06
Projected annual card volume: $161,000
Sales channels: card present 0%, card not present 100%

=== Document 2 of 3: Catalogue excerpt, 2026-02-12, Merchant upload (PDF) ===
Welcome to Templeby's Plate Makers. We are family-run and have been based in Fixture City since 2003.

Selected lines (current catalogue):
- Typesetting and layout, typical order $145.99
- Printing plates and proofs, typical order $171.39

Customer reviews (from our site):
"Second time we have used them. No complaints." - M. T.
"Friendly team and fair prices." - A. R., Fixture City
"Would use again." - D. K.

Terms:
We keep card details on file only with written consent.
Orders over $500 may need a signature on delivery.
Returns or cancellations: contact us within 30 days with proof of purchase.
Quotes are valid for 30 days.

Order online at any time; our phone line is open Mon-Fri 9:00-17:00.

=== Document 3 of 3: Sample transaction descriptors, 2026-02-13, Prior processor statement ===
Test and sample authorizations:
Date       | Descriptor                             | Amount | Entry   
-----------+----------------------------------------+--------+---------
2025-12-24 | TEMPLEBY'S PLATE MAKER 512-555-0160 AZ | 237.17 | CNP-ECOM
2025-12-24 | TEMPLEBY'S PLATE MAKER 512-555-0160 AZ | 716.24 | CNP-ECOM
2025-12-26 | TEMPLEBY'S PLATE MAKER 512-555-0160 AZ | 30.80  | CNP-ECOM
2026-01-02 | TEMPLEBY'S PLATE MAKER 512-555-0160 AZ | 42.00  | MOTO
```

Gold: `{"code": ["2791"]}`

## a-code-r3train-2041 (settlement_break, layout table, noise cancel_resend, mixed_date_formats, out_of_order)

```text
=== Document 1 of 6: Settlement instruction summary, April 2, 2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | BO88436518
Instruction status           | CANCELLED
Executing broker             | Placeholt Execution
Settlement type              | DELIVER FREE - DFP
ISIN                         | ZZHC1NTIZC21
Security                     | QUILLFEATHER PHARMA 5.0% 2035
Quantity                     | 1,166,000 FAMT
Settlement amount            | n/a (free of payment)
Trade date                   | April 2, 2026
Intended settlement date     | April 6, 2026
Safekeeping account          | SAFE-29485858
Counterparty receiving agent | WKGRZZZ7001
Place of settlement (PSET)   | CSDUZZN1
Our custodian                | Global Custody Example

=== Document 2 of 6: sese.024-style status advice, 2026-04-02, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S8333816485</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-02T19:40:45Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS42683896</AcctOwnrTxId><AcctSvcrTxId>S8333816485</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZHC1NTIZC21</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>1166000</FaceAmt></SttlmQty>
   <SttlmDt>2026-04-06</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: Settlement instruction summary, April 2, 2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | INS42683896
Instruction status           | LIVE
Replaces                     | BO88436518 (cancelled)
Fund / client                | Examplegate Asset Management
Executing broker             | Placeholt Execution
Settlement type              | DFP
ISIN                         | ZZHC1NTIZC21
Security                     | QUILLFEATHER PHARMA 5.0% 2035
Quantity                     | 1,166,000 FAMT
Settlement amount            | n/a (free of payment)
Trade date                   | April 2, 2026
Intended settlement date     | April 6, 2026
Safekeeping account          | SAFE-29485858
Counterparty receiving agent | KTEHZZI2
Place of settlement (PSET)   | CSDUZZN1

=== Document 4 of 6: sese.024-style status advice, April 2, 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S5254715062</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-02T16:43:45Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO88436518</AcctOwnrTxId><AcctSvcrTxId>S5254715062</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANI</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZHC1NTIZC21</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>1166000</FaceAmt></SttlmQty>
   <SttlmDt>2026-04-06</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 6: MT548-style status advice, April 6, 2026, Global Custody Example via SWIFT ===
RCVD 2026-04-06 08:14:10 INPUT QUEUE CUSTODY-IN
{1:F01BAXQZZX8XXXX0000000000}{2:O548LUEWZZR7XXXXN}{4:
:16R:GENL
:20C::SEME//GC9629565847
:23G:INST
:16R:LINK
:20C::RELA//INS42683896
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//NO SSI HELD FOR COUNTERPARTY IN THIS MARKET, PLEASE ADVISE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZHC1NTIZC21
:36B::SETT//FAMT/1166000,
:98A::SETT//20260406
:16S:SETTRAN
-}

=== Document 6 of 6: MT548-style status advice, April 2, 2026, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-04-02 22:05:59 UTC
{1:F01BAXQZZX8XXXX0000000000}{2:O548LUEWZZR7XXXXN}{4:
:16R:GENL
:20C::SEME//CST3275924422
:23G:INST
:98C::PREP//20260402220522
:16R:LINK
:20C::RELA//INS42683896
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZHC1NTIZC21
:36B::SETT//FAMT/1166000,
:98A::SETT//20260406
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-SSI-01"]}`

## a-extract-r3train-0009 (settlement, layout screen, noise duplicate_advice, out_of_order)

```text
=== Document 1 of 4: Settlement instruction summary, 2026-05-12, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  DRAFTWELL CAPITAL PARTNERS
============================================================
OUR REFERENCE.................. STL28026431
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ DVP
ISIN........................... ZZFHJQEO67Z5
SECURITY....................... TEMPLEBY UTILITIES COM
QUANTITY....................... 25,138 UNITS
SETTLEMENT AMOUNT.............. 5,586,166.36
CURRENCY....................... EUR
TRADE DATE..................... 2026-05-12
INTENDED SETTLEMENT DATE....... 2026-05-14
SAFEKEEPING ACCOUNT............ SK40373671
COUNTERPARTY RECEIVING AGENT... NFEMZZC5
PLACE OF SETTLEMENT (PSET)..... CSDEZZF1
OUR CUSTODIAN.................. Custodian Bank Example

=== Document 2 of 4: sese.024-style status advice, 2026-05-12, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3421471498</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-12T21:10:27Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL28026431</AcctOwnrTxId><AcctSvcrTxId>CST3421471498</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANS</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZFHJQEO67Z5</ISIN></FinInstrmId>
   <SttlmQty><Unit>25138</Unit></SttlmQty>
   <SttlmDt>2026-05-14</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: sese.024-style status advice, 2026-05-12, Custodian Bank Example ISO 20022 feed (re-delivered) ===
Feed re-delivery received 2026-05-12 21:28:17 UTC
<AppHdr><BizMsgIdr>CST3421471498</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-05-12T21:10:27Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL28026431</AcctOwnrTxId><AcctSvcrTxId>CST3421471498</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANS</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZFHJQEO67Z5</ISIN></FinInstrmId>
   <SttlmQty><Unit>25138</Unit></SttlmQty>
   <SttlmDt>2026-05-14</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 4: MT548-style status advice, 2026-05-12, Custodian Bank Example via SWIFT ===
RCVD 2026-05-12 19:49:56 INPUT QUEUE CUSTODY-IN
{1:F01FFSHZZG9XXXX0000000000}{2:O548YEMXZZX1XXXXN}{4:
:16R:GENL
:20C::SEME//S9687598051
:23G:INST
:16R:LINK
:20C::RELA//STL28026431
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZFHJQEO67Z5
:36B::SETT//UNIT/25138,
:98A::SETT//20260514
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL28026431", "source_document": 1}, "safekeeping_account": {"value": "SK40373671", "source_document": 1}, "isin": {"value": "ZZFHJQEO67Z5", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "25138", "source_document": 1}, "settlement_amount": {"value": "5586166.36", "source_document": 1}, "currency": {"value": "EUR", "source_document": 1}, "trade_date": {"value": "2026-05-12", "source_document": 1}, "intended_settlement_date": {"value": "2026-05-14", "source_document": 1}, "counterparty_bic": {"value": "NFEMZZC5", "source_document": 1}, "place_of_settlement": {"value": "CSDEZZF1", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["CMIS"], "timestamp": "2026-05-12T19:49:56", "source_document": 4}, {"status": "cancelled", "reason_codes": ["CANS"], "timestamp": "2026-05-12T21:10:27", "source_document": 2}], "latest_status": {"value": "cancelled", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-1401 (settlement, layout kv, noise duplicate_advice, mixed_date_formats)

```text
=== Document 1 of 4: Settlement instruction summary, 20/03/2026, Settlement system export ===
Our reference: STL50895972
Instruction status: LIVE
Fund / client: Mockford Pension Fund
Executing broker: Sampleton Brokers
Settlement type: DELIVER FREE - DFP
ISIN: ZZMTP1RLG1N7
Security: EXAMPLETON HOLDINGS ORD SHS
Quantity: 33000 UNITS
Settlement amount: n/a (free of payment)
Trade date: 20 Mar 2026
Intended settlement date: 24 Mar 2026
Counterparty receiving agent: EHKKZZU0XXX
Place of settlement (PSET): ICSDZZB1XXX
Our custodian: Custodian Bank Example

=== Document 2 of 4: MT548-style status advice, 20/03/2026, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-03-20 19:16:09
{1:F01FWMJZZF5XXXX0000000000}{2:O548YUZPZZD6XXXXN}{4:
:16R:GENL
:20C::SEME//S3766278657
:23G:INST
:98C::PREP//20260320191505
:16R:LINK
:20C::RELA//STL50895972
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMTP1RLG1N7
:36B::SETT//UNIT/33000,
:98A::SETT//20260324
:16S:SETTRAN
-}

=== Document 3 of 4: MT548-style status advice, 20/03/2026, Custodian Bank Example via SWIFT (re-delivered) ===
Gateway receipt time: 2026-03-20 19:40:27
{1:F01FWMJZZF5XXXX0000000000}{2:O548YUZPZZD6XXXXN}{4:
:16R:GENL
:20C::SEME//S3766278657
:23G:INST
:98C::PREP//20260320191505
:16R:LINK
:20C::RELA//STL50895972
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMTP1RLG1N7
:36B::SETT//UNIT/33000,
:98A::SETT//20260324
:16S:SETTRAN
-}{5:{PDE:}}

=== Document 4 of 4: MT548-style status advice, 2026-03-23, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-03-23 01:45:23
{1:F01FWMJZZF5XXXX0000000000}{2:O548YUZPZZD6XXXXN}{4:
:16R:GENL
:20C::SEME//CST8114003874
:23G:INST
:16R:LINK
:20C::RELA//STL50895972
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMTP1RLG1N7
EXAMPLETON HOLDINGS ORD SHS
:36B::SETT//UNIT/33000,
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//FREE
:98A::SETT//20260324
:98A::TRAD//20260320
:16R:SETPRTY
:95P::REAG//EHKKZZU0XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16S:SETTRAN
-}
```

Gold: `{"instruction_reference": {"value": "STL50895972", "source_document": 1}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZMTP1RLG1N7", "source_document": 1}, "settlement_type": {"value": "DFP", "source_document": 1}, "quantity": {"value": "33000", "source_document": 1}, "settlement_amount": {"value": "UNKNOWN", "source_document": null}, "currency": {"value": "UNKNOWN", "source_document": null}, "trade_date": {"value": "2026-03-20", "source_document": 1}, "intended_settlement_date": {"value": "2026-03-24", "source_document": 1}, "counterparty_bic": {"value": "EHKKZZU0XXX", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["CMIS"], "timestamp": "2026-03-20T19:16:09", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-03-23T01:45:23", "source_document": 4}], "latest_status": {"value": "matched", "source_document": 4}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-2292 (dispute, layout contacts_first/trans_post, noise mixed_date_formats)

```text
=== Document 1 of 3: Call note, 17 Jul 2026, Contact centre ===
CALL NOTE | agent: Priya S. | caller: Xia Placeholt | 17 Jul 2026
- Caller verified via security questions as Xia Placeholt.
- Account opened 11/25/2020.
- Caller states: the pair of boots from Marlow Shoe Co on 2026-06-23 is not what the listing described: it is a different model.
- The winter coat from Tidewater Apparel is not what the listing described: it is a different model.
- The smart speaker from Voltmere Tech for 452.65 USD is not what the listing described: it is a different model.
- The patio set from Fernhill Garden Centre for $60.46 is not what the listing described: it is a different model.
- I have photos of what arrived next to the listing.
- I offered to send it back at my own cost.
- I asked Voltmere Tech for my money back and they refused.
- Caller asked how long this takes; explained we will write with an update.
- Call duration 7 min. Wrap code: DISPUTE-INTAKE.

=== Document 2 of 3: Statement extract, 07/18/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Xia Placeholt
Card number: XXXX-XXXX-XXXX-8459
Closing date: 07/18/2026
Statement period: 06/17/2026 to 07/18/2026
All amounts in USD.

Trans date | Post date  | Description                                | Amount (USD)
-----------+------------+--------------------------------------------+-------------
06/20/2026 | 06/21/2026 | CEDAR AND PINE O FIXTURE CITY AZ           | 411.74      
06/20/2026 | 06/22/2026 | READWISE DIGIT readwise.example AZ         | 52.37       
06/22/2026 | 06/22/2026 | PAYMENT - THANK YOU                        | 1,130.66 CR 
06/22/2026 | 06/23/2026 | CEDAR AND PINE O FIXTURE CITY AZ           | 117.84      
06/22/2026 | 06/23/2026 | ROADMARK FUEL #7030 AZ                     | 39.93       
06/23/2026 | 06/25/2026 | MARLOW SHOE CO 555-0146 AZ                 | 317.67      
06/27/2026 | 06/28/2026 | ORCHARD TABLE C #903 AZ                    | 61.97       
06/25/2026 | 06/29/2026 | SP TIDEWATER APPAREL FIXTURE CITY AZ       | 50.17       
06/28/2026 | 06/29/2026 | ORCHARD TABLE C #903 AZ                    | 142.14      
06/28/2026 | 06/29/2026 | SQ *BRIGHTLOOM HOME GOODS FIXTURE CITY AZ  | 29.79       
06/28/2026 | 06/29/2026 | SQ *HARBORVIEW BISTRO FIXTURE CIT AZ       | 150.14      
06/28/2026 | 06/30/2026 | COPPERLEAF GRILL FIXTURE CIT AZ            | 199.45      
06/28/2026 | 06/30/2026 | KETTLEBELL ONL kettlebell.example AZ       | 58.30       
07/01/2026 | 07/01/2026 | COPPERLEAF GRILL FIXTURE CIT AZ            | 128.04      
07/03/2026 | 07/04/2026 | FIELDSTONE MARKET FIXTURE CITY AZ          | 77.49       
07/04/2026 | 07/04/2026 | PRAIRIE GAS AND #4480 AZ                   | 36.00       
07/05/2026 | 07/05/2026 | PRAIRIE GAS AND #4480 AZ                   | 104.95      
07/05/2026 | 07/05/2026 | PRAIRIE GAS AND #4480 AZ                   | 46.17       
07/06/2026 | 07/06/2026 | PRAIRIE GAS AND #4480 AZ                   | 62.64       
07/06/2026 | 07/06/2026 | SQ *HARBORVIEW BISTRO FIXTURE CIT AZ       | 54.82       
07/07/2026 | 07/08/2026 | KETTLEBELL ONL kettlebell.example AZ       | 10.32       
07/07/2026 | 07/08/2026 | PRAIRIE GAS AND #4480 AZ                   | 58.05       
07/07/2026 | 07/08/2026 | READWISE DIGIT readwise.example AZ         | 41.40       
07/07/2026 | 07/08/2026 | SQ *QUILLMARK OFFICE SUPPLY FIXTURE CIT AZ | 118.77      
07/09/2026 | 07/09/2026 | SP VOLTMERE TECH FIXTURE CIT AZ            | 452.65      
07/09/2026 | 07/11/2026 | SQ *HARBORVIEW BISTRO FIXTURE CIT AZ       | 232.29      
07/11/2026 | 07/12/2026 | CLOUDNEST STORAGE 555-0165 AZ              | 58.96       
07/11/2026 | 07/12/2026 | SQ *BRIGHTLOOM HOME GOODS FIXTURE CITY AZ  | 286.23      
07/11/2026 | 07/13/2026 | SP FERNHILL GARDEN CENTRE FIXTURE CITY AZ  | 60.46

=== Document 3 of 3: Pending transactions screen, 2026-07-11, Mobile app ===
Pending transactions (screenshot)
2026-07-11  SP FERNHILL GARDEN CENTRE FIXTURE CITY AZ  60.46  PENDING
```

Gold: `{"cardholder_name": {"value": "Xia Placeholt", "source_document": 2}, "card_last4": {"value": "8459", "source_document": 2}, "card_rail": {"value": "credit", "source_document": 2}, "statement_date": {"value": "2026-07-18", "source_document": 2}, "account_opening_date": {"value": "2020-11-25", "source_document": 1}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 1}, "notice_date": {"value": "2026-07-17", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-06-23", "source_document": 2}, "posting_date": {"value": "2026-06-25", "source_document": 2}, "amount": {"value": "317.67", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "MARLOW SHOE CO 555-0146 AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-06-25", "source_document": 2}, "posting_date": {"value": "2026-06-29", "source_document": 2}, "amount": {"value": "50.17", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SP TIDEWATER APPAREL FIXTURE CITY AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-09", "source_document": 2}, "posting_date": {"value": "2026-07-09", "source_document": 2}, "amount": {"value": "452.65", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SP VOLTMERE TECH FIXTURE CIT AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 1}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-07-11", "source_document": 2}, "posting_date": {"value": "2026-07-13", "source_document": 2}, "amount": {"value": "60.46", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SP FERNHILL GARDEN CENTRE FIXTURE CITY AZ", "source_document": 2}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "not_as_described", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-09-16", "notice_timely": "yes", "acknowledge_by": "2026-08-16", "resolve_by": "2026-10-15"}, {"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-09-16", "notice_timely": "yes", "acknowledge_by": "2026-08-16", "resolve_by": "2026-10-15"}, {"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-09-16", "notice_timely": "yes", "acknowledge_by": "2026-08-16", "resolve_by": "2026-10-15"}, {"code": "DSP-GS-03", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-09-16", "notice_timely": "yes", "acknowledge_by": "2026-08-16", "resolve_by": "2026-10-15"}]}`

## a-extract-r3train-0873 (dispute, layout contacts_first/posted_only, noise mixed_date_formats, ocr)

```text
=== Document 1 of 5: Chat transcript, 2026-10-17, Contact centre ===
Chat session started 10/17/2026 12:00
[12:01] Agent (Sam): Hi, thanks for contacting us. How can I help today?
[12:02] Jory: Hi, I need to dispute something on my card.
[12:02] Agent (Sam): I can help with that. Can you confirm your full name and the first line of your address?
[12:03] Jory: Jory Notreal, 9686 Synthetic Road.
[12:03] Agent (Sam): Thank you, you are verified. Please tell me which transactions you want to dispute and what happened.
[12:04] Jory: There is a charge from Skyreach Air that I did not make.
[12:05] Jory: My card is still in my wallet; it looks like my card details were used on a website.
[12:06] Jory: I only noticed when I went through my statement.
[12:08] Agent (Sam): Got it. I can see that charge on your account.
[12:09] Jory: I have not shared my card details with anyone and I have not lost my card.
[12:10] Jory: This is on my credit card.
[12:11] Jory: I have been a customer for years and this is the first time I have had to do this.
[12:13] Agent (Sam): Thanks, I have noted that on the case.
[12:14] Jory: I check my account every week and I am careful with my card.
[12:17] Agent (Sam): Your case reference is CS-2026925-342.
[12:19] Agent (Sam): I have raised a dispute for you. You will get an update by email.

=== Document 2 of 5: Branch visit note, 10/28/2026, Branch ===
BRANCH VISIT NOTE, 10/28/2026, banker Elena V.
Customer Jory Notreal visited the branch and asked to dispute card transactions.
Customer says: There is a charge from Brightloom Home Goods for $388.67 that I did not make.
Customer says: I still have my card, so someone must have used the card number online.
Customer says: I have not shared my card details with anyone and I have not lost my card.
Customer says: I have found more charges I need to dispute.
ID checked. Customer given dispute leaflet.

=== Document 3 of 5: Statement extract, 2026-08-21, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Jory Notreal
Account reference: 70256996
Closing date: 2026-08-21
Statement period: 2026-07-21 to 2026-08-21
All amounts in USD.

Posted     | Description                                              | Amount (USD)
-----------+----------------------------------------------------------+-------------
2026-07-22 | PRAIRIE GAS AND GO STUBBSVILLE GA                        | 61.03       
2026-07-23 | CEDAR AND PINE #2949 GA                                  | 235.95      
2026-07-24 | CEDARLINE STRE STUBBSVILLE GA                            | 65.42       
2026-07-27 | PAYPAL *CLOUDNEST STORAGE PLAN STUBBSVILLE GA            | 9.67        
2026-07-27 | PRAIRIE GAS AND GO STUBBSVILLE GA                        | 96.09       
2026-07-28 | FOREIGN TRANSACTION FEE                                  | 5.18        
2026-07-29 | PAYPAL *PINECREST FITNESS CLUB STUBBSVILLE GA            | 31.07       
2026-07-31 | HARBORVIEW BISTRO STUBBSVILLE GA                         | 147.36      
2026-08-01 | CORNER BASKET GROCERY STUBBSVILLE GA                     | 25.28       
2026-08-01 | TIDEWATER APPAREL STUBBSVILLE GA                         | 386.50      
2026-08-02 | CORNER BASKET GROCERY STUBBSVILLE GA                     | 96.40       
2026-08-02 | PAYMENT - THANK YOU                                      | 1,214.01 CR 
2026-08-03 | CEDARLINE STRE STUBBSVILLE GA                            | 37.58       
2026-08-04 | CORNER BASKET GROCERY STUBBSVILLE GA                     | 48.15       
2026-08-04 | JUNIPER NOODLE BAR STUBBSVILLE GA                        | 37.56       
2026-08-07 | FIELDSTONE MARKET STUBBSVILLE GA                         | 71.23       
2026-08-07 | TIDEWATER APPAREL STUBBSVILLE GA                         | 23.22       
2026-08-09 | PAYPAL *KETTLEBELL ONLINE COACHING kettlebell.example GA | 29.70       
2026-08-09 | SQ *ORCHARD TABLE CAFE STUBBSVILLE GA                    | 21.01       
2026-08-11 | SALTGRASS KITCH #2661 GA                                 | 188.60      
2026-08-12 | PRAIRIE GAS AND GO STUBBSVILLE GA                        | 30.38       
2026-08-12 | TIDEWATER APPAREL STUBBSVILLE GA                         | 93.42       
2026-08-14 | SALTGRASS KITCH #2661 GA                                 | 102.69      
2026-08-14 | SP BRIGHTLOOM HOME GOODS STUBBSVILLE GA                  | 388.67      
2026-08-15 | SQ *LANTERN STREET DINER STUBBSVILLE GA                  | 154.56      
2026-08-16 | JUNIPER NOODLE BAR STUBBSVILLE GA                        | 163.29      
2026-08-17 | SKYREACH AIR 555-0187 GA                                 | 247.18

=== Document 4 of 5: Bank letter, 10/20/2026, First Example Bank ===
Dear Jory Notreal,

We have received your dispute and are investigating it.
Your case reference is CS-2026925-342.
Please quote it whenever you contact us.
We may ask you to confirm details of the transactions in writing.

Card Disputes Team, First Example Bank

=== Document 5 of 5: Card status screen, 10/18/2026, Cardholder upload ===
[fax copy]
Card XXXX-XXXX-XXXX-7139 status: BLOCKED
Block reason: suspected fraud
Blocked on: 2026-10-17
Replacement card ordered.
```

Gold: `{"cardholder_name": {"value": "Jory Notreal", "source_document": 3}, "card_last4": {"value": "7139", "source_document": 5}, "card_rail": {"value": "credit", "source_document": 1}, "statement_date": {"value": "2026-08-21", "source_document": 3}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "chat", "source_document": 1}, "notice_date": {"value": "2026-10-17", "source_document": 1}, "case_reference": {"value": "CS-2026925-342", "source_document": 4}, "transactions": [{"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-08-14", "source_document": 3}, "amount": {"value": "388.67", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SP BRIGHTLOOM HOME GOODS STUBBSVILLE GA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "UNKNOWN", "source_document": null}, "posting_date": {"value": "2026-08-17", "source_document": 3}, "amount": {"value": "247.18", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "merchant_as_on_statement": {"value": "SKYREACH AIR 555-0187 GA", "source_document": 3}, "transaction_type": {"value": "not_point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_recognized", "source_document": 1}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-10-20", "notice_timely": "yes", "acknowledge_by": "2026-11-16", "resolve_by": "2027-01-15"}, {"code": "DSP-FR-01", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(1)", "statement_deadline": "2026-10-20", "notice_timely": "yes", "acknowledge_by": "2026-11-16", "resolve_by": "2027-01-15"}]}`

## a-extract-r3train-0986 (settlement, layout table, noise correction, mixed_date_formats, out_of_order)

```text
=== Document 1 of 5: Settlement instruction summary, 22 Oct 2026, Settlement system export ===
Field                        | Value
-----------------------------+-----------------------------
Our reference                | SI21679802
Instruction status           | LIVE - AWAITING SETTLEMENT
Executing broker             | Placeholt Execution
Settlement type              | Deliver vs payment (DVP)
ISIN                         | ZZPA1BO7D3G0
Security                     | TEMPLEBY UTILITIES 3.5% 2037
Quantity                     | 13834000 FAMT
Settlement amount            | 11,911,987.69
Currency                     | GBP
Trade date                   | 2026-10-22
Intended settlement date     | 2026-10-26
Safekeeping account          | SAFE-18067415
Counterparty receiving agent | LIXRZZD6001
Place of settlement (PSET)   | ICSDZZB1XXX
Our custodian                | Sub-custodian Example

=== Document 2 of 5: sese.024-style status advice, 2026-10-22, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5671344504</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-22T21:25:37Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI21679802</AcctOwnrTxId><AcctSvcrTxId>GC5671344504</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DDEA</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZPA1BO7D3G0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>13834000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 5: MT548-style status advice, 2026-10-22, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-10-22 17:56:51
{1:F01LEHHZZM1XXXX0000000000}{2:O548AVROZZM2XXXXN}{4:
:16R:GENL
:20C::SEME//GC4323007292
:23G:INST
:16R:LINK
:20C::RELA//SI21679802
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DEPT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPA1BO7D3G0
:36B::SETT//FAMT/13834000,
:98A::SETT//20261026
:16S:SETTRAN
-}

=== Document 4 of 5: sese.024-style status advice, 23/10/2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST6055449024</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-10-23T03:34:24Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI21679802</AcctOwnrTxId><AcctSvcrTxId>CST6055449024</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DCUR</Cd></Cd></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZPA1BO7D3G0</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>13834000</FaceAmt></SttlmQty>
   <SttlmDt>2026-10-26</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: Desk chat, 2026-10-23, Settlements desk chat ===
[04:20] Uma Mockridge: anyone looking at SI21679802? Placeholt Execution chasing
[04:28] Hugo Quillfeather: consideration should be 11,915,975.79 GBP per the trader
[04:31] Uma Mockridge: hmm, will check with FO
[04:40] Hugo Quillfeather: custodian shows it unmatched at the CSD: Placeholt Execution instructed in another currency
[04:47] Farah Templeby: asked Placeholt Execution to compare against our instruction
[04:55] Farah Templeby: cc'ing the client team
```

Gold: `{"instruction_reference": {"value": "SI21679802", "source_document": 1}, "safekeeping_account": {"value": "SAFE-18067415", "source_document": 1}, "isin": {"value": "ZZPA1BO7D3G0", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "13834000", "source_document": 1}, "settlement_amount": {"value": "11911987.69", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "2026-10-22", "source_document": 1}, "intended_settlement_date": {"value": "2026-10-26", "source_document": 1}, "counterparty_bic": {"value": "LIXRZZD6001", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "unmatched", "reason_codes": ["DEPT"], "timestamp": "2026-10-22T17:56:51", "source_document": 3}, {"status": "unmatched", "reason_codes": ["DDEA"], "timestamp": "2026-10-22T21:25:37", "source_document": 2}, {"status": "unmatched", "reason_codes": ["DCUR"], "timestamp": "2026-10-23T03:34:24", "source_document": 4}], "latest_status": {"value": "unmatched", "source_document": 4}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "settlement_amount", "documents": [1, 5], "authoritative_document": 1, "rule": "The instruction summary wins over desk chat."}]}`

## a-extract-r3val-0132 (dispute, layout contacts_first/post_trans_ref, noise mixed_date_formats, wrapped_table)

```text
=== Document 1 of 4: Email, 14 Jul 2026, Cardholder ===
From: Cyrus Mockford <cmockford@example.com>
To: disputes@bank.example
Date: 07/14/2026
Subject: Card charge problem

Hello,

I paid Evergreen Event Tickets on June 22, 2026 for a service that never happened. Nobody turned up and the booking was not honoured. I paid at the counter with my card. The booking reference was BK-179346.

Honestly I am frustrated, because I only noticed this when I was going through my statement. This has caused me a lot of stress and I would like it resolved. I have also changed my online banking password just in case.

Thanks,
Cyrus Mockford

=== Document 2 of 4: Statement extract, 07/02/2026, Card system ===
Statement extract - Visa Platinum Credit Card
Cardholder: Cyrus Mockford
Card number: XXXX-XXXX-XXXX-9163
Closing date: 07/02/2026
Statement period: 06/02/2026 to 07/02/2026
All amounts in USD.

Posted     | Trans      | Reference  | Description                  | Amount (USD)
-----------+------------+------------+------------------------------+-------------
06/05/2026 | 06/03/2026 | 4940075203 | CLOUDNEST STORAGE PLAN       | 65.06       
           |            |            | SYNTHFIELD IL                |             
06/05/2026 | 06/03/2026 | 6962016010 | PRAIRIE GAS AND GO           | 104.40      
           |            |            | SYNTHFIELD IL                |             
06/06/2026 | 06/06/2026 | 6054504633 | PRAIRIE GAS AND GO           | 65.90       
           |            |            | SYNTHFIELD IL                |             
06/07/2026 | 06/07/2026 | 3954004440 | PAYMENT - THANK YOU          | 1,177.65 CR 
06/08/2026 | 06/08/2026 | 7088099733 | CORNER BASKET GR SYNTHFIELD  | 161.53      
           |            |            | IL                           |             
06/10/2026 | 06/09/2026 | 5713820784 | HEARTH AND HARV SYNTHFIELD   | 33.97       
           |            |            | IL                           |             
06/10/2026 | 06/09/2026 | 7325118452 | LANTERN STREET DINER         | 81.19       
           |            |            | SYNTHFIELD IL                |             
06/11/2026 | 06/10/2026 | 8497779265 | ROADMARK FUEL #5670 IL       | 38.34       
06/11/2026 | 06/11/2026 | 9762993520 | CLOUDNEST STORAGE PLAN       | 71.08       
           |            |            | SYNTHFIELD IL                |             
06/11/2026 | 06/11/2026 | 4659805693 | FIELDSTONE MARKET            | 149.19      
           |            |            | SYNTHFIELD IL                |             
06/11/2026 | 06/11/2026 | 2621716304 | PRAIRIE GAS AND GO           | 108.64      
           |            |            | SYNTHFIELD IL                |             
06/13/2026 | 06/13/2026 | 6930645522 | MARLOW SHOE CO SYNTHFIELD IL | 201.85      
06/14/2026 | 06/13/2026 | 3051125959 | SQ *JUNIPER NOODLE BAR       | 158.52      
           |            |            | #3027 IL                     |             
06/14/2026 | 06/14/2026 | 3515386780 | CEDAR AND PINE SYNTHFIELD IL | 91.57       
06/16/2026 | 06/16/2026 | 2703701031 | PRAIRIE GAS AND GO           | 52.94       
           |            |            | SYNTHFIELD IL                |             
06/17/2026 | 06/15/2026 | 5596719954 | QUILLMARK OFFICE SYNTHFIELD  | 25.34       
           |            |            | IL                           |             
06/17/2026 | 06/17/2026 | 2545291480 | CEDAR AND PINE SYNTHFIELD IL | 148.30      
06/17/2026 | 06/17/2026 | 3336478213 | ROADMARK FUEL #5670 IL       | 52.37       
06/18/2026 | 06/17/2026 | 2476160999 | PRAIRIE GAS AND GO           | 100.70      
           |            |            | SYNTHFIELD IL                |             
06/20/2026 | 06/20/2026 | 4795090766 | TST* SALTGRASS KITCHE        | 135.26      
           |            |            | SYNTHFIELD IL                |             
06/21/2026 | 06/20/2026 | 8848141666 | PRAIRIE GAS AND GO           | 90.48       
           |            |            | SYNTHFIELD IL                |             
06/22/2026 | 06/22/2026 | 2511297004 | FERNHILL GARDEN C            | 327.35      
           |            |            | SYNTHFIELD IL                |             
06/22/2026 | 06/22/2026 | 9635780816 | LANTERN STREET DINER         | 75.31       
           |            |            | SYNTHFIELD IL                |             
06/22/2026 | 06/22/2026 | 6687805208 | SQ *EVERGREEN EVENT TICKETS  | 200.07      
           |            |            | SYNTHFIELD IL                |             
06/23/2026 | 06/22/2026 | 4338137342 | HARBORVIEW BISTRO            | 191.24      
           |            |            | SYNTHFIELD IL                |             
06/24/2026 | 06/23/2026 | 4097751152 | PRAIRIE GAS AND GO           | 55.20       
           |            |            | SYNTHFIELD IL                |             
06/25/2026 | 06/23/2026 | 2499057849 | TST* SALTGRASS KITCHE        | 54.85       
           |            |            | SYNTHFIELD IL                |             
06/28/2026 | 06/27/2026 | 2795667775 | FIELDSTONE MARKET            | 148.06      
           |            |            | SYNTHFIELD IL                |             
06/28/2026 | 06/27/2026 | 3473725124 | PRAIRIE GAS AND GO           | 80.04       
           |            |            | SYNTHFIELD IL                |             
06/28/2026 | 06/28/2026 | 3322943263 | TST* SALTGRASS KITCHE        | 48.60       
           |            |            | SYNTHFIELD IL                |             
06/30/2026 | 06/29/2026 | 9796428474 | LANTERN STREET DINER         | 193.32      
           |            |            | SYNTHFIELD IL                |             
07/01/2026 | 06/29/2026 | 9194925790 | TST* COPPERLEAF GRILL #245   | 139.87      
           |            |            | IL                           |

=== Document 3 of 4: Merchant reply, 07/12/2026, Evergreen Event Tickets ===
From: care@evergreen.example
To: cmockford@example.com
Date: 07/12/2026
Subject: Your request

Dear Cyrus Mockford,

Thank you for contacting Evergreen Event Tickets customer care about your payment of $200.07 on 22 Jun 2026.
After review, we are unable to offer a refund for this purchase.
Our records show the order was processed in line with the terms you accepted at checkout.
If you have any further questions, reply to this email and keep the order reference in the subject line.

Order reference: ORD-951225

Kind regards,
Evergreen Event Tickets Customer Care

=== Document 4 of 4: Pending transactions screen, June 22, 2026, Mobile app ===
Pending transactions (screenshot)
2026-06-22  SQ *EVERGREEN EVENT TICKETS SYNTHFIELD IL  195.07  PENDING
```

Gold: `{"cardholder_name": {"value": "Cyrus Mockford", "source_document": 2}, "card_last4": {"value": "9163", "source_document": 2}, "card_rail": {"value": "credit", "source_document": 2}, "statement_date": {"value": "2026-07-02", "source_document": 2}, "account_opening_date": {"value": "UNKNOWN", "source_document": null}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "email", "source_document": 1}, "notice_date": {"value": "2026-07-14", "source_document": 1}, "case_reference": {"value": "UNKNOWN", "source_document": null}, "transactions": [{"transaction_date": {"value": "2026-06-22", "source_document": 2}, "posting_date": {"value": "2026-06-22", "source_document": 2}, "amount": {"value": "200.07", "source_document": 2}, "currency": {"value": "USD", "source_document": 2}, "merchant_as_on_statement": {"value": "SQ *EVERGREEN EVENT TICKETS SYNTHFIELD IL", "source_document": 2}, "transaction_type": {"value": "point_of_sale", "source_document": 1}, "claimed_issue": {"value": "not_received", "source_document": 1}, "merchant_response": {"value": "declined", "source_document": 3}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": [{"field": "transactions[0].amount", "documents": [2, 4], "authoritative_document": 2, "rule": "The posted statement extract wins for transaction dates, posting dates, amounts and descriptions."}]}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-GS-02", "regulation": "Reg Z", "reg_ref": "12 CFR 1026.13(a)(3)", "statement_deadline": "2026-08-31", "notice_timely": "yes", "acknowledge_by": "2026-08-13", "resolve_by": "2026-10-12"}]}`

## a-extract-r3train-1010 (settlement, layout screen, noise cancel_resend, mixed_date_formats, out_of_order)

```text
=== Document 1 of 6: Settlement instruction summary, January 29, 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  SAMPLEFIELD INVESTMENTS
============================================================
OUR REFERENCE.................. STL88609393
INSTRUCTION STATUS............. CANCELLED
FUND / CLIENT.................. Samplefield Investments
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ DVP
ISIN........................... ZZWIY0V3R5D3
SECURITY....................... FICTOR MINING ORD SHS
QUANTITY....................... 4100 UNITS
SETTLEMENT AMOUNT.............. 392,904.00
CURRENCY....................... USD
TRADE DATE..................... 2026-01-29
INTENDED SETTLEMENT DATE....... 2026-01-30
SAFEKEEPING ACCOUNT............ 28954673
COUNTERPARTY RECEIVING AGENT... JHJFZZT2
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1
OUR CUSTODIAN.................. Custodian Bank Example

=== Document 2 of 6: sese.024-style status advice, 2026-01-30, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST7795105312</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-30T02:41:04Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL69387213</AcctOwnrTxId><AcctSvcrTxId>CST7795105312</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZWIY0V3R5D3</ISIN></FinInstrmId>
   <SttlmQty><Unit>3600</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">392904.00</Amt></SttlmAmt>
   <TradDt>2026-01-29</TradDt>
   <SttlmDt>2026-01-30</SttlmDt>
   <SfkpgAcct>28954673</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>JHJFZZT2</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 6: Settlement instruction summary, 2026-01-29, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  SAMPLEFIELD INVESTMENTS
============================================================
OUR REFERENCE.................. STL69387213
INSTRUCTION STATUS............. LIVE
REPLACES....................... STL88609393 (cancelled)
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ DVP
ISIN........................... ZZWIY0V3R5D3
SECURITY....................... FICTOR MINING ORD SHS
QUANTITY....................... 3,600 UNITS
SETTLEMENT AMOUNT.............. 392,904.00
CURRENCY....................... USD
TRADE DATE..................... 2026-01-29
INTENDED SETTLEMENT DATE....... 2026-01-30
SAFEKEEPING ACCOUNT............ 28954673
COUNTERPARTY RECEIVING AGENT... JHJFZZT2
PLACE OF SETTLEMENT (PSET)..... CSDUZZN1

=== Document 4 of 6: MT548-style status advice, January 29, 2026, Custodian Bank Example via SWIFT ===
Received via SWIFT gateway 2026-01-29 21:09:01 UTC
{1:F01QKFRZZG3XXXX0000000000}{2:O548GBLPZZJ2XXXXN}{4:
:16R:GENL
:20C::SEME//S3843342351
:23G:INST
:98C::PREP//20260129210801
:16R:LINK
:20C::RELA//STL69387213
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZWIY0V3R5D3
:36B::SETT//UNIT/3600,
:98A::SETT//20260130
:16S:SETTRAN
-}

=== Document 5 of 6: sese.024-style status advice, 2026-01-29, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S4361837859</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-29T05:19:01Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL88609393</AcctOwnrTxId><AcctSvcrTxId>S4361837859</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANS</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZWIY0V3R5D3</ISIN></FinInstrmId>
   <SttlmQty><Unit>4100</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="USD">392904.00</Amt></SttlmAmt>
   <TradDt>2026-01-29</TradDt>
   <SttlmDt>2026-01-30</SttlmDt>
   <SfkpgAcct>28954673</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDUZZN1</AnyBIC></Dpstry>
    <CtrPty Role="REAG"><AnyBIC>JHJFZZT2</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 6: Desk chat, 01/30/2026, Settlements desk chat ===
[03:22] Arlo Draftwell: custodian pinged us about STL69387213
[03:26] Lena Ashgrove-Test: custodian shows it matched, should go on ISD
[03:29] Arlo Draftwell: nothing to do until ISD
[03:35] Lena Ashgrove-Test: ok thanks
```

Gold: `{"instruction_reference": {"value": "STL69387213", "source_document": 3}, "safekeeping_account": {"value": "28954673", "source_document": 3}, "isin": {"value": "ZZWIY0V3R5D3", "source_document": 3}, "settlement_type": {"value": "DVP", "source_document": 3}, "quantity": {"value": "3600", "source_document": 3}, "settlement_amount": {"value": "392904.00", "source_document": 3}, "currency": {"value": "USD", "source_document": 3}, "trade_date": {"value": "2026-01-29", "source_document": 3}, "intended_settlement_date": {"value": "2026-01-30", "source_document": 3}, "counterparty_bic": {"value": "JHJFZZT2", "source_document": 3}, "place_of_settlement": {"value": "CSDUZZN1", "source_document": 3}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-01-29T21:09:01", "source_document": 4}, {"status": "matched", "reason_codes": [], "timestamp": "2026-01-30T02:41:04", "source_document": 2}], "latest_status": {"value": "matched", "source_document": 2}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "instruction_reference", "documents": [1, 3, 5], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "quantity", "documents": [1, 3, 5], "authoritative_document": 3, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`

## a-extract-r3val-0246 (dispute, layout statement_first/post_trans_ref, noise mixed_date_formats)

```text
=== Document 1 of 3: Statement extract, 04/06/2026, Card system ===
Statement extract - Debit Mastercard
Cardholder: Farah Sandboxer
Card number: XXXX-XXXX-XXXX-6449
Statement date: 04/06/2026
Statement period: 05/05/2026 to 04/06/2026
All amounts in GBP.

Posted     | Trans      | Reference  | Description                  | Amount (GBP)
-----------+------------+------------+------------------------------+-------------
08/05/2026 | 06/05/2026 | 3695052892 | HEARTH AND HARVEST FOODS     | 198.10      
           |            |            | FIXTURBY GB                  |             
08/05/2026 | 06/05/2026 | 2897476868 | TST* SALTGRASS KITCHEN       | 68.30       
           |            |            | FIXTURBY GB                  |             
08/05/2026 | 07/05/2026 | 6972421923 | CEDAR AND PINE #5696 GB      | 329.70      
08/05/2026 | 07/05/2026 | 1376085751 | EVERGREEN EVENT #8032 GB     | 737.17      
08/05/2026 | 08/05/2026 | 3345398216 | SQ *TIDEWATER APPAREL        | 341.52      
           |            |            | FIXTURBY GB                  |             
10/05/2026 | 09/05/2026 | 2151623189 | FIELDSTONE MARKET FIXTURBY   | 201.00      
           |            |            | GB                           |             
10/05/2026 | 10/05/2026 | 7605922513 | JUNIPER NOODLE BAR FIXTURBY  | 135.24      
           |            |            | GB                           |             
13/05/2026 | 12/05/2026 | 1429915216 | BAYSIDE SUITES FIXTURBY GB   | 1,785.75    
14/05/2026 | 12/05/2026 | 5919337738 | TST* LANTERN STREET DI       | 196.51      
           |            |            | FIXTURBY GB                  |             
14/05/2026 | 13/05/2026 | 7243864415 | ORCHARD TABLE CAFE FIXTURBY  | 129.71      
           |            |            | GB                           |             
15/05/2026 | 13/05/2026 | 6120750406 | BRIGHTWIRE AUDIO FIXTURBY GB | 621.43      
15/05/2026 | 13/05/2026 | 9717231032 | NORTHFIELD ELECT 555-0115 GB | 1,746.28    
16/05/2026 | 16/05/2026 | 3666531164 | KETTLEBELL ONLINE COACHING   | 16.10       
           |            |            | FIXTURBY GB                  |             
19/05/2026 | 18/05/2026 | 4716944924 | CEDAR AND PINE #5696 GB      | 188.44      
19/05/2026 | 18/05/2026 | 8086595649 | CORNER BASKET GROCERY #6450  | 87.52       
           |            |            | GB                           |             
19/05/2026 | 18/05/2026 | 9567700738 | MARLOW SHOE CO FIXTURBY GB   | 311.74      
20/05/2026 | 18/05/2026 | 5191366881 | ROADMARK FUEL FIXTURBY GB    | 60.04       
22/05/2026 | 21/05/2026 | 1441706654 | CORNER BASKET GROCERY #6450  | 86.04       
           |            |            | GB                           |             
22/05/2026 | 22/05/2026 | 5878033481 | CLOUDNEST STORAGE 555-0182   | 30.75       
           |            |            | GB                           |             
27/05/2026 | 26/05/2026 | 7293309573 | ROADMARK FUEL FIXTURBY GB    | 89.82       
28/05/2026 | 27/05/2026 | 5138958189 | MARLOW SHOE CO FIXTURBY GB   | 171.22      
29/05/2026 | 28/05/2026 | 2281394197 | CORNER BASKET GROCERY #6450  | 175.09      
           |            |            | GB                           |             
02/06/2026 | 01/06/2026 | 9271725042 | HEARTH AND HARVEST FOODS     | 182.83      
           |            |            | FIXTURBY GB                  |

=== Document 2 of 3: Call note, 20 Jun 2026, Contact centre ===
CALL NOTE | agent: Grace L. | caller: Farah Sandboxer | 20/06/2026
- Caller verified via security questions as Farah Sandboxer.
- Account opened 2019-12-05.
- Caller states: I paid in cash at Evergreen Event Tickets on 2026-05-07, but they also charged my card.
- The cashier said the card payment had failed, so I paid cash.
- I have the cash receipt with the shop's stamp.
- I paid Bayside Suites Hotel for £1,785.75 for a service that never happened. Nobody turned up and the booking was not honoured.
- It was an online order on their website.
- The booking reference was BK-464372.
- I see in-store purchases at Brightwire Audio for 621.43 GBP that I did not make.
- I still have the card; it must have been cloned.
- The card has been in my wallet the whole time.
- The pair of headphones from Northfield Electronics for £1,746.28 on 13/05/2026 arrived damaged: the screen was cracked. I refused it and sent it back.
- I placed the order by phone.
- The courier's box was crushed on one side.
- I took photos before I sent it back.
- I already phoned you about this on 2026-06-13 but nothing has happened.
- I contacted Bayside Suites Hotel about this and they never replied.
- I asked Northfield Electronics for my money back and they refused.
- This is on my debit card.
- Case reference CS-2026768-184 given to the customer.
- Explained provisional credit process. Caller understood.
- Call duration 21 min. Wrap code: DISPUTE-INTAKE.

=== Document 3 of 3: Merchant reply, 18 Jun 2026, Evergreen Event Tickets ===
From: care@evergreen.example
To: farah.sandboxer@example.com
Date: 18 Jun 2026
Subject: Your request

Dear Farah Sandboxer,

Thank you for contacting Evergreen Event Tickets customer care about your payment of 737.17 GBP on 07/05/2026.
We have reviewed your request and must decline it under our terms.
Our records show the order was processed in line with the terms you accepted at checkout.
Please do not reply to this address; use the contact form on our website quoting your order reference.

Order reference: ORD-543960

Kind regards,
Evergreen Event Tickets Customer Care
```

Gold: `{"cardholder_name": {"value": "Farah Sandboxer", "source_document": 1}, "card_last4": {"value": "6449", "source_document": 1}, "card_rail": {"value": "debit", "source_document": 1}, "statement_date": {"value": "2026-06-04", "source_document": 1}, "account_opening_date": {"value": "2019-12-05", "source_document": 2}, "first_deposit_date": {"value": "UNKNOWN", "source_document": null}, "notice_channel": {"value": "phone", "source_document": 2}, "notice_date": {"value": "2026-06-13", "source_document": 2}, "case_reference": {"value": "CS-2026768-184", "source_document": 2}, "transactions": [{"transaction_date": {"value": "2026-05-07", "source_document": 1}, "posting_date": {"value": "2026-05-08", "source_document": 1}, "amount": {"value": "737.17", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "merchant_as_on_statement": {"value": "EVERGREEN EVENT #8032 GB", "source_document": 1}, "transaction_type": {"value": "UNKNOWN", "source_document": null}, "claimed_issue": {"value": "paid_by_other_means", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 3}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-12", "source_document": 1}, "posting_date": {"value": "2026-05-13", "source_document": 1}, "amount": {"value": "1785.75", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "merchant_as_on_statement": {"value": "BAYSIDE SUITES FIXTURBY GB", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_received", "source_document": 2}, "merchant_response": {"value": "no_response", "source_document": 2}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-13", "source_document": 1}, "posting_date": {"value": "2026-05-15", "source_document": 1}, "amount": {"value": "621.43", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "merchant_as_on_statement": {"value": "BRIGHTWIRE AUDIO FIXTURBY GB", "source_document": 1}, "transaction_type": {"value": "point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_recognized", "source_document": 2}, "merchant_response": {"value": "UNKNOWN", "source_document": null}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}, {"transaction_date": {"value": "2026-05-13", "source_document": 1}, "posting_date": {"value": "2026-05-15", "source_document": 1}, "amount": {"value": "1746.28", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "merchant_as_on_statement": {"value": "NORTHFIELD ELECT 555-0115 GB", "source_document": 1}, "transaction_type": {"value": "not_point_of_sale", "source_document": 2}, "claimed_issue": {"value": "not_as_described", "source_document": 2}, "merchant_response": {"value": "declined", "source_document": 2}, "refund_amount": {"value": "UNKNOWN", "source_document": null}}], "consistency": []}`

Rules outputs (code, not trained): `{"transactions": [{"code": "DSP-AP-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-02", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-FR-03", "regulation": "Card network rules", "reg_ref": ""}, {"code": "DSP-GS-05", "regulation": "Card network rules", "reg_ref": ""}]}`

## a-extract-r3train-0390 (settlement, layout screen, noise duplicate_advice, forwarded)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-03-16, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  EXAMPLEGATE ASSET MANAGEMENT
============================================================
OUR REFERENCE.................. SI59336530
INSTRUCTION STATUS............. SENT
FUND / CLIENT.................. Examplegate Asset Management
EXECUTING BROKER............... Sampleton Brokers
SETTLEMENT TYPE................ DELIVER AGAINST PAYMENT - DVP
ISIN........................... ZZ2I4L0VLH72
SECURITY....................... SANDBOXER LOGISTICS CL A
QUANTITY....................... 96070 UNITS
SETTLEMENT AMOUNT.............. 12,757,135.30
CURRENCY....................... GBP
TRADE DATE..................... 16/03/2026
INTENDED SETTLEMENT DATE....... 18/03/2026
SAFEKEEPING ACCOUNT............ SK93848280
COUNTERPARTY RECEIVING AGENT... SEZCZZQ6001
PLACE OF SETTLEMENT (PSET)..... ICSDZZB1XXX
OUR CUSTODIAN.................. Sub-custodian Example

=== Document 2 of 5: MT548-style status advice, 2026-03-16, Sub-custodian Example via SWIFT ===
RCVD 2026-03-16 21:37:35 INPUT QUEUE CUSTODY-IN
{1:F01KAXEZZK3XXXX0000000000}{2:O548NGRBZZA5XXXXN}{4:
:16R:GENL
:20C::SEME//S7318172004
:23G:INST
:98C::PREP//20260316213538
:16R:LINK
:20C::RELA//SI59336530
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ2I4L0VLH72
SANDBOXER LOGISTICS CL A
:36B::SETT//UNIT/96070,
:19A::SETT//GBP12757135,30
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260318
:98A::TRAD//20260316
:16R:SETPRTY
:95P::REAG//SEZCZZQ6001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK93848280
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 5: Custodian email, 2026-03-17, Sub-custodian Example client service ===
From: client.service@sub-custodian.example
Subject: Status advice for your ref SI59336530

Please see the customer's email below.

---------- Forwarded message ----------
From: settlements@sub-custodian.example
Date: 2026-03-17

> <AppHdr><BizMsgIdr>GC2708618458</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-17T00:04:25Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>SI59336530</AcctOwnrTxId><AcctSvcrTxId>GC2708618458</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZ2I4L0VLH72</ISIN></FinInstrmId>
>    <SttlmQty><Unit>96070</Unit></SttlmQty>
>    <SttlmDt>2026-03-18</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 4 of 5: MT548-style status advice, 2026-03-16, Sub-custodian Example via SWIFT (re-delivered) ===
RCVD 2026-03-16 22:36:07 INPUT QUEUE CUSTODY-IN
{1:F01KAXEZZK3XXXX0000000000}{2:O548NGRBZZA5XXXXN}{4:
:16R:GENL
:20C::SEME//S7318172004
:23G:INST
:98C::PREP//20260316213538
:16R:LINK
:20C::RELA//SI59336530
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZ2I4L0VLH72
SANDBOXER LOGISTICS CL A
:36B::SETT//UNIT/96070,
:19A::SETT//GBP12757135,30
:22F::SETR//TRAD
:22H::REDE//DELI
:22H::PAYM//APMT
:98A::SETT//20260318
:98A::TRAD//20260316
:16R:SETPRTY
:95P::REAG//SEZCZZQ6001
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16R:SETPRTY
:97A::SAFE//SK93848280
:16S:SETPRTY
:16S:SETTRAN
-}{5:{PDE:}}

=== Document 5 of 5: Desk chat, 2026-03-17, Settlements desk chat ===
[01:01] Jory Fakenham-Lowe: SI59336530 still on the exceptions list, SANDBOXER LOGISTICS CL A
[01:03] Hugo Notreal: custodian shows it matched, should go on ISD
[01:09] Jory Fakenham-Lowe: will check again after the night cycle
[01:12] Hugo Notreal: cc'ing the client team
```

Gold: `{"instruction_reference": {"value": "SI59336530", "source_document": 1}, "safekeeping_account": {"value": "SK93848280", "source_document": 1}, "isin": {"value": "ZZ2I4L0VLH72", "source_document": 1}, "settlement_type": {"value": "DVP", "source_document": 1}, "quantity": {"value": "96070", "source_document": 1}, "settlement_amount": {"value": "12757135.30", "source_document": 1}, "currency": {"value": "GBP", "source_document": 1}, "trade_date": {"value": "2026-03-16", "source_document": 1}, "intended_settlement_date": {"value": "2026-03-18", "source_document": 1}, "counterparty_bic": {"value": "SEZCZZQ6001", "source_document": 1}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 1}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-03-16T21:37:35", "source_document": 2}, {"status": "matched", "reason_codes": [], "timestamp": "2026-03-17T00:04:25", "source_document": 3}], "latest_status": {"value": "matched", "source_document": 3}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": []}`

## a-extract-r3train-0231 (settlement, layout kv, noise cancel_resend, mixed_date_formats)

```text
=== Document 1 of 7: Settlement instruction summary, 2026-03-25, Settlement system export ===
Our reference: STL67034873
Instruction status: CANCELLED
Executing broker: Mockridge Markets
Settlement type: Receive vs payment (RVP)
ISIN: ZZMOCEN4SNR5
Security: SYNTHBY TELECOM ORD
Quantity: 86,458 UNITS
Settlement amount: 3,511,923.96
Currency: EUR
Trade date: 25.03.2026
Intended settlement date: 27.03.2026
Counterparty delivering agent: DVSCZZU1XXX
Place of settlement (PSET): ICSDZZB1XXX

=== Document 2 of 7: MT548-style status advice, 25.03.2026, Sub-custodian Example via SWIFT ===
Received via SWIFT gateway 2026-03-25 21:49:39 UTC
{1:F01WCCHZZA9XXXX0000000000}{2:O548XOSEZZP5XXXXN}{4:
:16R:GENL
:20C::SEME//CST3468215200
:23G:INST
:16R:LINK
:20C::RELA//STL67034873
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMOCEN4SNR5
SYNTHBY TELECOM ORD
:36B::SETT//UNIT/86458,
:19A::SETT//EUR3511923,96
:22F::SETR//TRAD
:22H::REDE//RECE
:22H::PAYM//APMT
:98A::SETT//20260327
:98A::TRAD//20260325
:16R:SETPRTY
:95P::DEAG//DVSCZZU1XXX
:16S:SETPRTY
:16R:SETPRTY
:95P::PSET//ICSDZZB1XXX
:16S:SETPRTY
:16S:SETTRAN
-}

=== Document 3 of 7: sese.024-style status advice, 25 Mar 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S8447500157</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-25T22:35:39Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL67034873</AcctOwnrTxId><AcctSvcrTxId>S8447500157</AcctSvcrTxId></TxId>
  <CxlSts><Canc><Rsn><Cd><Cd>CANS</Cd></Cd></Rsn></Canc></CxlSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZMOCEN4SNR5</ISIN></FinInstrmId>
   <SttlmQty><Unit>86458</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">3511923.96</Amt></SttlmAmt>
   <TradDt>2026-03-25</TradDt>
   <SttlmDt>2026-03-27</SttlmDt>
   <SttlmPties>
    <Dpstry><AnyBIC>ICSDZZB1XXX</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>DVSCZZU1XXX</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 7: Settlement instruction summary, 2026-03-25, Settlement system export ===
Our reference: BO64527078
Instruction status: SENT
Replaces: STL67034873 (cancelled)
Fund / client: Draftwell Capital Partners
Executing broker: Mockridge Markets
Settlement type: RVP
ISIN: ZZMOCEN4SNR5
Security: SYNTHBY TELECOM ORD
Quantity: 86,458 UNITS
Settlement amount: 3,511,923.96
Currency: EUR
Trade date: 25.03.2026
Intended settlement date: 27.03.2026
Counterparty delivering agent: MYVVZZF3XXX
Place of settlement (PSET): ICSDZZB1XXX
Our custodian: Sub-custodian Example

=== Document 5 of 7: sese.024-style status advice, 26.03.2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S6918314996</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-26T00:14:39Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO64527078</AcctOwnrTxId><AcctSvcrTxId>S6918314996</AcctSvcrTxId></TxId>
  <PrcgSts><AckdAccptd/></PrcgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZMOCEN4SNR5</ISIN></FinInstrmId>
   <SttlmQty><Unit>86458</Unit></SttlmQty>
   <SttlmDt>2026-03-27</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 6 of 7: MT548-style status advice, 26 Mar 2026, Sub-custodian Example via SWIFT ===
Gateway receipt time: 2026-03-26 02:20:58
{1:F01WCCHZZA9XXXX0000000000}{2:O548XOSEZZP5XXXXN}{4:
:16R:GENL
:20C::SEME//CST3884236932
:23G:INST
:16R:LINK
:20C::RELA//BO64527078
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMOCEN4SNR5
:36B::SETT//UNIT/86458,
:98A::SETT//20260327
:16S:SETTRAN
-}

=== Document 7 of 7: sese.024-style status advice, 2026-03-27, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2687915488</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-03-27T19:24:32Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>BO64527078</AcctOwnrTxId><AcctSvcrTxId>CST2687915488</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Flng><Rsn><Cd><Cd>CYCL</Cd></Cd></Rsn></Flng></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZMOCEN4SNR5</ISIN></FinInstrmId>
   <SttlmQty><Unit>86458</Unit></SttlmQty>
   <SttlmDt>2026-03-27</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"instruction_reference": {"value": "BO64527078", "source_document": 4}, "safekeeping_account": {"value": "UNKNOWN", "source_document": null}, "isin": {"value": "ZZMOCEN4SNR5", "source_document": 4}, "settlement_type": {"value": "RVP", "source_document": 4}, "quantity": {"value": "86458", "source_document": 4}, "settlement_amount": {"value": "3511923.96", "source_document": 4}, "currency": {"value": "EUR", "source_document": 4}, "trade_date": {"value": "2026-03-25", "source_document": 4}, "intended_settlement_date": {"value": "2026-03-27", "source_document": 4}, "counterparty_bic": {"value": "MYVVZZF3XXX", "source_document": 4}, "place_of_settlement": {"value": "ICSDZZB1XXX", "source_document": 4}, "status_timeline": [{"status": "acknowledged", "reason_codes": [], "timestamp": "2026-03-26T00:14:39", "source_document": 5}, {"status": "matched", "reason_codes": [], "timestamp": "2026-03-26T02:20:58", "source_document": 6}, {"status": "failed", "reason_codes": ["CYCL"], "timestamp": "2026-03-27T19:24:32", "source_document": 7}], "latest_status": {"value": "failed", "source_document": 7}, "settled_quantity": {"value": "UNKNOWN", "source_document": null}, "remaining_quantity": {"value": "UNKNOWN", "source_document": null}, "settled_amount": {"value": "UNKNOWN", "source_document": null}, "remaining_amount": {"value": "UNKNOWN", "source_document": null}, "consistency": [{"field": "instruction_reference", "documents": [1, 2, 3, 4], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}, {"field": "counterparty_bic", "documents": [1, 2, 3, 4], "authoritative_document": 4, "rule": "A cancelled instruction is replaced by its re-sent instruction."}]}`
