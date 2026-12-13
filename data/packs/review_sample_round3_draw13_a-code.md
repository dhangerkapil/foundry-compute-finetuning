# Review sample, round 3 (generator 1.7.6)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 13. Verdicts are in data/REVIEW.md.

## a-code-r3train-1443 (mcc, layout three_docs, noise misleading_name, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, 06/09/2026, Underwriting queue ===
Legal name: Exampleton LLC
Doing business as (DBA): Telegraph Co Sampleton
Business address: 8805 Example Street, Sampleton, OH
Ownership type: LLC
Years in business: 1
Principal: Tova Exampleton
Phone: (216) 555-0179
Email: info@telegraphcosampleton.example
Description of business: Mobile and phone bills.
Average ticket: $79.88
Projected annual card volume: $832,000
Sales channels: card present 0%, card not present 100%

Underwriter notes:
- Chargeback ratio on prior statements below 0.5%.

=== Document 2 of 3: Website excerpt, 06/02/2026, www.telegraphcosampleton.example ===
Telegraph Co Sampleton has served customers in Sampleton and the surrounding area since 2025.

Services and prices:
- Mobile and phone bills
- Prepaid call credit: $20 and up

Book online at any time; our phone line is open Mon-Fri 9:00-17:00.
Follow us for seasonal offers.

=== Document 3 of 3: Sample transaction descriptors, 06/09/2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                             | Amount | Entry   
-----------+----------------------------------------+--------+---------
2026-05-26 | TELEGRAPH CO SAMPLETON 216-555-0179 OH | 44.31  | MOTO    
2026-05-26 | TELEGRAPH CO SAMPLETON 216-555-0179 OH | 74.28  | MOTO    
2026-05-28 | TELEGRAPH CO SAMPLETON 216-555-0179 OH | 67.80  | CNP-ECOM
2026-05-28 | TELEGRAPH CO SAMPLETON 216-555-0179 OH | 63.19  | CNP-ECOM
2026-06-08 | TELEGRAPH CO SAMPLETON 216-555-0179 OH | 88.95  | CNP-ECOM
```

Gold: `{"code": ["4814"]}`

## a-code-r3train-0999 (mcc, layout three_docs, noise aggregator_prefix, underwriter_notes)

```text
=== Document 1 of 3: Merchant application summary, April 19, 2026, ISO sales agent upload ===
Legal name: Draftwell Holdings LLC
Doing business as (DBA): Fixtureson Two Wheel Motors
Business address: 1332 Stub Close, Placeholder Springs, CO
Ownership type: LLC
Years in business: 31
Principal: Gale Draftwell
Phone: (970) 555-0149
Email: info@fixturesontwowheelmotors.example
Description of business: Riding gear and parts.
Average ticket: $1,577.83
Projected annual card volume: $278,000
Sales channels: card present 100%, card not present 0%

Underwriter notes:
- Requested next-day funding.

=== Document 2 of 3: Catalogue excerpt, March 26, 2026, Merchant upload (PDF) ===
About us: Fixtureson Two Wheel Motors started in Placeholder Springs, CO in 1995 and is still locally owned.

Selected lines (current catalogue):
- Motorbikes: card deposits from $1,030, balance at closing.
- Riding gear and parts: card deposits from $1,200, balance at closing.

Every sale is made under a written purchase agreement; titles and registration are handled for you.

=== Document 3 of 3: Sample transaction descriptors, April 19, 2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                              | Amount   | Entry       
-----------+-----------------------------------------+----------+-------------
2026-03-11 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 2,176.31 | CTLS        
2026-03-11 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 679.35   | CHIP        
2026-03-11 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 2,288.93 | TOKEN-WALLET
2026-03-13 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 944.24   | CTLS        
2026-03-14 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 1,160.24 | MAG         
2026-03-15 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 1,418.05 | CHIP        
2026-04-02 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 778.16   | CHIP        
2026-04-07 | SUBM*FIXTURESON TWO WH PLACEHOLDER S CO | 2,665.01 | CHIP
```

Gold: `{"code": ["5571"]}`

## a-code-r3val-0088 (mcc, layout three_docs, noise none)

```text
=== Document 1 of 3: Merchant application summary, April 29, 2026, Underwriting queue ===
Legal name: Trialby Holdings LLC
Doing business as (DBA): Notrealton Carpentry
Business address: 3134 Demo Drive, Notrealton, NC
Ownership type: LLC
Years in business: 29
Principal: Lena Trialby
Phone: (336) 555-0150
Email: info@notrealtoncarpentry.example
Description of business: Custom carpentry work.
Average ticket: $1,040.34
Projected annual card volume: $203,000
Sales channels: card present 90%, card not present 10%

=== Document 2 of 3: Website excerpt, March 30, 2026, www.notrealtoncarpentry.example ===
Welcome to Notrealton Carpentry. We are family-run and have been based in Notrealton since 1997.

Services and prices:
- Doors, frames and fittings (from $305)
- Custom carpentry work

Appointments recommended; walk-ins welcome when we can fit you in.

=== Document 3 of 3: Sample transaction descriptors, April 29, 2026, Prior processor statement ===
Sample transactions from the prior processor statement:
Date       | Descriptor                         | Amount   | Entry       
-----------+------------------------------------+----------+-------------
2026-04-02 | NOTREALTON CARPENTRY NOTREALTON NC | 1,553.15 | CTLS        
2026-04-03 | NOTREALTON CARPENTRY NOTREALTON NC | 1,534.98 | CTLS        
2026-04-08 | NOTREALTON CARPENTRY NOTREALTON NC | 1,642.12 | CHIP        
2026-04-11 | NOTREALTON CARPENTRY NOTREALTON NC | 1,862.47 | CHIP        
2026-04-17 | NOTREALTON CARPENTRY NOTREALTON NC | 882.42   | TOKEN-WALLET
2026-04-19 | NOTREALTON CARPENTRY NOTREALTON NC | 777.08   | MAG
```

Gold: `{"code": ["1750"]}`

## a-code-r3train-0320 (settlement_break, layout screen, noise out_of_order)

```text
=== Document 1 of 3: Settlement instruction summary, 2 Sep 2026, Settlement system export ===
SETTLEMENT INSTRUCTION DETAIL  -  MOCKFORD PENSION FUND
============================================================
OUR REFERENCE.................. SI84077309
INSTRUCTION STATUS............. LIVE
EXECUTING BROKER............... Mockridge Markets
SETTLEMENT TYPE................ DVP
ISIN........................... ZZJUC0KAU4J4
SECURITY....................... DEMOWORTH RETAIL COM
QUANTITY....................... 19800 UNITS
SETTLEMENT AMOUNT.............. 1,822,986.00
CURRENCY....................... GBP
TRADE DATE..................... 28 Aug 2026
INTENDED SETTLEMENT DATE....... 2 Sep 2026
SAFEKEEPING ACCOUNT............ 53066994
COUNTERPARTY RECEIVING AGENT... OBNGZZK6001
PLACE OF SETTLEMENT (PSET)..... CSDGZZL1

=== Document 2 of 3: MT548-style status advice, 2 Sep 2026, Global Custody Example via SWIFT ===
Gateway receipt time: 2026-09-02 14:31:23
{1:F01WLZTZZO4XXXX0000000000}{2:O548WDTBZZS4XXXXN}{4:
:16R:GENL
:20C::SEME//CST1111918942
:23G:INST
:98C::PREP//20260902142814
:16R:LINK
:20C::RELA//SI84077309
:16S:LINK
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//NARR
:70D::REAS//ACCOUNT FOR THIS COUNTERPARTY NOT SET UP AT AGENT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZJUC0KAU4J4
:36B::SETT//UNIT/19800,
:98A::SETT//20260902
:16S:SETTRAN
-}

=== Document 3 of 3: sese.024-style status advice, 2 Sep 2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST9564913617</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-09-02T09:12:45Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI84077309</AcctOwnrTxId><AcctSvcrTxId>CST9564913617</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>ACCOUNT FOR THIS COUNTERPARTY NOT SET UP AT AGENT</AddtlRsnInf></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZJUC0KAU4J4</ISIN></FinInstrmId>
   <SttlmQty><Unit>19800</Unit></SttlmQty>
   <SttlmDt>2026-09-02</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-STA-02"]}`

## a-code-r3train-1160 (settlement_break, layout kv, noise none)

```text
=== Document 1 of 4: Settlement instruction summary, 16 Jul 2026, Settlement system export ===
Our reference: INS10584697
Instruction status: LIVE
Fund / client: Testwood Wealth
Executing broker: Sampleton Brokers
Settlement type: DVP
ISIN: ZZMV0B55V5Z0
Security: DEMOWORTH RETAIL CL A
Quantity: 47,826 UNITS
Settlement amount: 3,686,906.34
Currency: EUR
Trade date: 2026-07-16
Intended settlement date: 2026-07-20
Safekeeping account: SK20804667
Counterparty receiving agent: QMUZZZQ9XXX
Place of settlement (PSET): CSDEZZF1
Front office trade ID: TRD-7596364
Book: EQ-CASH-01
Instruction entered by: DE64
Matching: Required (CSD matching)

=== Document 2 of 4: sese.024-style status advice, 16 Jul 2026, Sub-custodian Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST2888549623</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-07-16T20:22:41Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>INS10584697</AcctOwnrTxId><AcctSvcrTxId>CST2888549623</AcctSvcrTxId></TxId>
  <MtchgSts><Umtchd><Rsn><Cd><Cd>DCUR</Cd></Cd></Rsn><Rsn><Cd><Cd>DDAT</Cd></Cd><AddtlRsnInf>COUNTERPARTY INSTRUCTED A DIFFERENT SETTLEMENT DATE</AddtlRsnInf></Rsn></Umtchd></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZMV0B55V5Z0</ISIN></FinInstrmId>
   <SttlmQty><Unit>47826</Unit></SttlmQty>
   <SttlmDt>2026-07-20</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 4: MT548-style status advice, 17 Jul 2026, Sub-custodian Example via SWIFT ===
RCVD 2026-07-17 00:33:06 INPUT QUEUE CUSTODY-IN
{1:F01AFRDZZN8XXXX0000000000}{2:O548LUCHZZX0XXXXN}{4:
:16R:GENL
:20C::SEME//CST6564135925
:23G:INST
:16R:LINK
:20C::RELA//INS10584697
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DCUR
:16S:REAS
:16R:REAS
:24B::NMAT//DDAT
:70D::REAS//COUNTERPARTY INSTRUCTED A DIFFERENT SETTLEMENT DATE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMV0B55V5Z0
:36B::SETT//UNIT/47826,
:98A::SETT//20260720
:16S:SETTRAN
-}

=== Document 4 of 4: MT548-style status advice, 17 Jul 2026, Sub-custodian Example via SWIFT ===
RCVD 2026-07-17 02:51:10 INPUT QUEUE CUSTODY-IN
{1:F01AFRDZZN8XXXX0000000000}{2:O548LUCHZZX0XXXXN}{4:
:16R:GENL
:20C::SEME//CST5722947937
:23G:INST
:16R:LINK
:20C::RELA//INS10584697
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DCUR
:16S:REAS
:16R:REAS
:24B::NMAT//DDAT
:70D::REAS//COUNTERPARTY INSTRUCTED A DIFFERENT SETTLEMENT DATE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZMV0B55V5Z0
:36B::SETT//UNIT/47826,
:98A::SETT//20260720
:16S:SETTRAN
-}
```

Gold: `{"code": ["SBR-TDM-03", "SBR-TDM-06"]}`

## a-code-r3val-0095 (settlement_break, layout kv, noise forwarded)

```text
=== Document 1 of 3: Settlement instruction summary, 2026-08-21, Settlement system export ===
Our reference: BO83335859
Instruction status: LIVE - AWAITING SETTLEMENT
Executing broker: Sampleton Brokers
Settlement type: RVP
ISIN: ZZA6CQLXHWS8
Security: EXAMPLETON HOLDINGS ORD SHS
Quantity: 82000 UNITS
Settlement amount: 17,153,580.00
Currency: USD
Trade date: August 21, 2026
Intended settlement date: August 24, 2026
Safekeeping account: 49005987
Counterparty delivering agent: YWMUZZR9001
Place of settlement (PSET): CSDUZZN2XXX
Our custodian: Custodian Bank Example

=== Document 2 of 3: MT548-style status advice, 2026-08-21, Custodian Bank Example via SWIFT ===
Gateway receipt time: 2026-08-21 21:28:45
{1:F01KAMZZZD1XXXX0000000000}{2:O548XSKOZZQ5XXXXN}{4:
:16R:GENL
:20C::SEME//GC9121396864
:23G:INST
:98C::PREP//20260821212744
:16R:LINK
:20C::RELA//BO83335859
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//CMIS
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZA6CQLXHWS8
:36B::SETT//UNIT/82000,
:98A::SETT//20260824
:16S:SETTRAN
-}

=== Document 3 of 3: Custodian email, 2026-08-21, Custodian Bank Example client service ===
From: client.service@custodian.example
Subject: Status advice for your ref BO83335859

Forwarding for the case file.

---------- Forwarded message ----------
From: settlements@custodian.example
Date: 2026-08-21

> <AppHdr><BizMsgIdr>GC4607727668</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-08-21T22:26:44Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>BO83335859</AcctOwnrTxId><AcctSvcrTxId>GC4607727668</AcctSvcrTxId></TxId>
>   <MtchgSts><Umtchd><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZA6CQLXHWS8</ISIN></FinInstrmId>
>    <SttlmQty><Unit>82000</Unit></SttlmQty>
>    <SttlmDt>2026-08-24</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>
```

Gold: `{"code": ["SBR-CPM-01"]}`

## a-code-r3train-1910 (settlement_break, layout table, noise correction, mixed_date_formats)

```text
=== Document 1 of 5: Settlement instruction summary, 13 Jan 2026, Settlement system export ===
Field                         | Value
------------------------------+------------------------------
Our reference                 | STL69059423
Instruction status            | SENT
Executing broker              | Example Securities
Settlement type               | RECEIVE AGAINST PAYMENT - RVP
ISIN                          | ZZV6OA4ZRCT6
Security                      | FICTOR MINING ORD
Quantity                      | 93,000 UNITS
Settlement amount             | 16,473,090.00
Currency                      | EUR
Trade date                    | 13 Jan 2026
Intended settlement date      | 15 Jan 2026
Safekeeping account           | SAFE-90964121
Counterparty delivering agent | BSMCZZC0
Place of settlement (PSET)    | CSDEZZD2

=== Document 2 of 5: MT548-style status advice, 13 Jan 2026, Global Custody Example via SWIFT ===
RCVD 2026-01-13 14:04:00 INPUT QUEUE CUSTODY-IN
{1:F01DWVXZZO8XXXX0000000000}{2:O548KDAYZZG7XXXXN}{4:
:16R:GENL
:20C::SEME//S1096702518
:23G:INST
:98C::PREP//20260113140235
:16R:LINK
:20C::RELA//STL69059423
:16S:LINK
:16R:STAT
:25D::MTCH//NMAT
:16R:REAS
:24B::NMAT//DEPT
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZV6OA4ZRCT6
:36B::SETT//UNIT/93000,
:98A::SETT//20260115
:16S:SETTRAN
-}

=== Document 3 of 5: sese.024-style status advice, 2026-01-13, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S8889897837</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-13T14:10:43Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL69059423</AcctOwnrTxId><AcctSvcrTxId>S8889897837</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <SctiesMvmntTp>RECE</SctiesMvmntTp><Pmt>APMT</Pmt>
   <FinInstrmId><ISIN>ZZV6OA4ZRCT6</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <SttlmAmt><Amt Ccy="EUR">16473090.00</Amt></SttlmAmt>
   <TradDt>2026-01-13</TradDt>
   <SttlmDt>2026-01-15</SttlmDt>
   <SfkpgAcct>SAFE-90964121</SfkpgAcct>
   <SttlmPties>
    <Dpstry><AnyBIC>CSDEZZD2</AnyBIC></Dpstry>
    <CtrPty Role="DEAG"><AnyBIC>BSMCZZC0</AnyBIC></CtrPty>
   </SttlmPties>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 4 of 5: sese.024-style status advice, 15.01.2026, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>S4429458285</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-01-15T08:59:47Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL69059423</AcctOwnrTxId><AcctSvcrTxId>S8889897837</AcctSvcrTxId></TxId>
  <SttlmSts><Pdg><Rsn><Cd><Cd>MONY</Cd></Cd></Rsn></Pdg></SttlmSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZV6OA4ZRCT6</ISIN></FinInstrmId>
   <SttlmQty><Unit>93000</Unit></SttlmQty>
   <SttlmDt>2026-01-15</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 5 of 5: Desk chat, 15.01.2026, Settlements desk chat ===
[09:34] Rhea Demoworth: Example Securities emailed about STL69059423, do we know where it is?
[09:39] Hugo Sandboxer: do we need to escalate?
[09:48] Hugo Sandboxer: not yet, give it until the afternoon cycle
[09:57] Bram Demoworth: FO has 16 Jan 2026 as ISD on their sheet, which is right?
[10:00] Rhea Demoworth: hmm, will check with FO
[10:03] Rhea Demoworth: latest from the custodian: our cash account is underfunded
[10:04] Hugo Sandboxer: treasury is sorting out the cash
[10:13] Bram Demoworth: the earlier issue (Example Securities instructed at the other CSD) is fixed now
[10:19] Rhea Demoworth: understood, I'll let the client team know
```

Gold: `{"code": ["SBR-CSH-01"]}`

## a-code-r3train-0148 (settlement_break, layout kv, noise forwarded)

```text
=== Document 1 of 5: Settlement instruction summary, 2026-04-21, Settlement system export ===
Our reference: STL16985460
Instruction status: SENT
Executing broker: Mockridge Markets
Settlement type: Receive vs payment (RVP)
ISIN: ZZPGVSECINJ1
Security: EXAMPLETON HOLDINGS 3.5% 2030
Quantity: 8542000 FAMT
Settlement amount: 9,043,736.16
Currency: EUR
Trade date: 2026-04-21
Intended settlement date: 2026-04-23
Safekeeping account: SAFE-93376935
Counterparty delivering agent: LLQCZZB9
Place of settlement (PSET): ICSDZZB1XXX
Front office trade ID: OMS-8053187
Book: MULTI-ASSET-03
Instruction entered by: DM70
Matching: Required (CSD matching)

=== Document 2 of 5: MT548-style status advice, 2026-04-21, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-04-21 20:45:52 UTC
{1:F01WUBJZZA1XXXX0000000000}{2:O548FHHRZZF8XXXXN}{4:
:16R:GENL
:20C::SEME//GC2683203631
:23G:INST
:16R:LINK
:20C::RELA//STL16985460
:16S:LINK
:16R:STAT
:25D::IPRC//PACK
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPGVSECINJ1
:36B::SETT//FAMT/8542000,
:98A::SETT//20260423
:16S:SETTRAN
-}

=== Document 3 of 5: Custodian email, 2026-04-21, Global Custody Example client service ===
From: client.service@global.example
Subject: Status advice for your ref STL16985460

FYI, see below.

---------- Forwarded message ----------
From: settlements@global.example
Date: 2026-04-21

> <AppHdr><BizMsgIdr>GC3010479787</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-21T21:49:16Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>STL16985460</AcctOwnrTxId><AcctSvcrTxId>GC3010479787</AcctSvcrTxId></TxId>
>   <MtchgSts><Umtchd><Rsn><Cd><Cd>CMIS</Cd></Cd></Rsn></Umtchd></MtchgSts>
>   <TxDtls>
>    <FinInstrmId><ISIN>ZZPGVSECINJ1</ISIN></FinInstrmId>
>    <SttlmQty><FaceAmt>8542000</FaceAmt></SttlmQty>
>    <SttlmDt>2026-04-23</SttlmDt>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>

=== Document 4 of 5: MT548-style status advice, 2026-04-23, Global Custody Example via SWIFT ===
Received via SWIFT gateway 2026-04-23 08:42:15 UTC
{1:F01WUBJZZA1XXXX0000000000}{2:O548FHHRZZF8XXXXN}{4:
:16R:GENL
:20C::SEME//GC6450661033
:23G:INST
:98C::PREP//20260423083847
:16R:LINK
:20C::RELA//STL16985460
:16S:LINK
:16R:STAT
:25D::MTCH//MACH
:16S:STAT
:16R:STAT
:25D::SETT//PEND
:16R:REAS
:24B::PEND//CYCL
:16S:REAS
:16R:REAS
:24B::PEND//BLOC
:16S:REAS
:16R:REAS
:24B::PEND//LATE
:16S:REAS
:16S:STAT
:16S:GENL
:16R:SETTRAN
:35B:ISIN ZZPGVSECINJ1
:36B::SETT//FAMT/8542000,
:98A::SETT//20260423
:16S:SETTRAN
-}

=== Document 5 of 5: sese.024-style status advice, 2026-04-23, Global Custody Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>GC5979866400</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-04-23T15:06:43Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>STL16985460</AcctOwnrTxId><AcctSvcrTxId>GC3010479787</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <SttlmSts><Pdg><Rsn><Cd><Cd>PART</Cd></Cd></Rsn></Pdg></SttlmSts>
  <PrtlSttlm>
   <SttldQty><FaceAmt>6303000</FaceAmt></SttldQty>
   <RmngQty><FaceAmt>2239000</FaceAmt></RmngQty>
   <SttldAmt Ccy="EUR">6673222.78</SttldAmt>
   <RmngAmt Ccy="EUR">2370513.38</RmngAmt>
  </PrtlSttlm>
  <TxDtls>
   <FinInstrmId><ISIN>ZZPGVSECINJ1</ISIN></FinInstrmId>
   <SttlmQty><FaceAmt>8542000</FaceAmt></SttlmQty>
   <SttlmDt>2026-04-23</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>
```

Gold: `{"code": ["SBR-SEC-05"]}`

## a-code-r3train-1742 (settlement_break, layout table, noise forwarded, mixed_date_formats)

```text
=== Document 1 of 3: Settlement instruction summary, 17/02/2026, Settlement system export ===
Field                        | Value
-----------------------------+------------------------------
Our reference                | SI44768269
Instruction status           | LIVE - AWAITING SETTLEMENT
Executing broker             | Sampleton Brokers
Settlement type              | DELIVER AGAINST PAYMENT - DVP
ISIN                         | ZZC0P8EY25V3
Security                     | EXAMPLETON HOLDINGS COM
Quantity                     | 64000 UNITS
Settlement amount            | 4,295,680.00
Currency                     | GBP
Trade date                   | 17 Feb 2026
Intended settlement date     | 19 Feb 2026
Safekeeping account          | SAFE-39486217
Counterparty receiving agent | QDYJZZM1XXX
Place of settlement (PSET)   | CSDGZZL1
Front office trade ID        | OMS-6487344
Book                         | EQ-CASH-01
Instruction entered by       | HJ79
Matching                     | Required (CSD matching)

=== Document 2 of 3: sese.024-style status advice, 17/02/2026, Custodian Bank Example ISO 20022 feed ===
<AppHdr><BizMsgIdr>CST3446278303</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-17T17:47:53Z</CreDt></AppHdr>
<Document xmlns="urn:example:sese.024">
 <SctiesSttlmTxStsAdvc>
  <TxId><AcctOwnrTxId>SI44768269</AcctOwnrTxId><AcctSvcrTxId>CST3446278303</AcctSvcrTxId></TxId>
  <MtchgSts><Mtchd/></MtchgSts>
  <TxDtls>
   <FinInstrmId><ISIN>ZZC0P8EY25V3</ISIN></FinInstrmId>
   <SttlmQty><Unit>64000</Unit></SttlmQty>
   <SttlmDt>2026-02-19</SttlmDt>
  </TxDtls>
 </SctiesSttlmTxStsAdvc>
</Document>

=== Document 3 of 3: Custodian email, 19 Feb 2026, Custodian Bank Example client service ===
From: client.service@custodian.example
Subject: Status advice for your ref SI44768269

Forwarding for the case file.

---------- Forwarded message ----------
From: settlements@custodian.example
Date: 19 Feb 2026

> <AppHdr><BizMsgIdr>CST3912586758</BizMsgIdr><MsgDefIdr>sese.024</MsgDefIdr><CreDt>2026-02-19T09:31:06Z</CreDt></AppHdr>
> <Document xmlns="urn:example:sese.024">
>  <SctiesSttlmTxStsAdvc>
>   <TxId><AcctOwnrTxId>SI44768269</AcctOwnrTxId><AcctSvcrTxId>CST3446278303</AcctSvcrTxId></TxId>
>   <MtchgSts><Mtchd/></MtchgSts>
>   <SttlmSts><Pdg><Rsn><Cd><Cd>NARR</Cd></Cd><AddtlRsnInf>SETTLEMENT HALTED, SECURITY SUSPENDED FROM TRADING</AddtlRsnInf></Rsn><Rsn><Cd><Cd>LATE</Cd></Cd></Rsn></Pdg></SttlmSts>
>   <TxDtls>
>    <SctiesMvmntTp>DELI</SctiesMvmntTp><Pmt>APMT</Pmt>
>    <FinInstrmId><ISIN>ZZC0P8EY25V3</ISIN></FinInstrmId>
>    <SttlmQty><Unit>64000</Unit></SttlmQty>
>    <SttlmAmt><Amt Ccy="GBP">4295680.00</Amt></SttlmAmt>
>    <TradDt>2026-02-17</TradDt>
>    <SttlmDt>2026-02-19</SttlmDt>
>    <SfkpgAcct>SAFE-39486217</SfkpgAcct>
>    <SttlmPties>
>     <Dpstry><AnyBIC>CSDGZZL1</AnyBIC></Dpstry>
>     <CtrPty Role="REAG"><AnyBIC>QDYJZZM1XXX</AnyBIC></CtrPty>
>    </SttlmPties>
>   </TxDtls>
>  </SctiesSttlmTxStsAdvc>
> </Document>
```

Gold: `{"code": ["SBR-CAH-02", "SBR-OPS-01"]}`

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
Customer says: I am following up because the charges are still on my account.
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
