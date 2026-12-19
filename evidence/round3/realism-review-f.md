# Round 3 realism review (draw 3, generator 1.2.0): pack a-code

Reviewer F: agent_a (independent, blind to the generator). Input: data/packs/review_sample_round3_draw3_a-code.md (10 items). Judged against data/prompts/round3/a-code.<subtask>.system.txt and the round-3 build specification (not published). No sealed-v2 or sealed-v3 file, no generator code and no earlier review was opened.

## Items

| Item | Subtask | Realism | Gold | Cause | Note |
|---|---|---|---|---|---|
| a-code-r3train-1613 | dispute | acceptable | correct | template | The letter says "There was no car for me at the desk" and then "I waited all day and nobody came", a contractor no-show line that does not fit a staffed rental desk; the prepaid "Order confirmation" shows "Entry mode: Contactless" and the web form chases "the charges" for one charge. DSP-GS-02 for the single 854.94 Meridian line is right. |
| a-code-r3train-1481 | settlement_break | acceptable | correct | template | The latest advice for the live STL20999466 is the MT548 received 2026-07-07 10:21 with "NMAT//DQUA", so SBR-TDM-01 is right and the cancelled BO67745467 advices are correctly ignored. Seams: one settlement system export prints "DELIVER FREE - DFP" in one summary and "Deliver free of payment (DFP)" in the other, and one custodian mixes message ID prefixes (GC7541837138, S7559333566) and two different SWIFT receipt banners. |
| a-code-r3train-1469 | settlement_break | unrealistic | correct | contradiction | The chat says "the earlier issue (we sent the instruction after the deadline) is fixed now", but STL65726764 was accepted on 5 Jan 23:20Z and matched on 6 Jan for a 7 Jan date, no advice ever gave a late reason, and a late instruction cannot be "fixed" without a re-send. The latest advice also stacks a trading suspension and a local holiday on the same day, with the holiday under "PEND//FUTU" (awaiting settlement date); gold SBR-CAH-02 then SBR-CPM-05 still follows the rules. |
| a-code-r3train-2119 | dispute | unrealistic | correct | contradiction | On the 6 Jul call the cardholder says Voltmere Tech confirmed a refund and "It has now been more than three weeks", but the Voltmere purchase was on 06/22, only 14 days earlier, and the 19 Jul chat is filler ("I am writing again about the charges I reported" in a live chat, no transaction named). Gold GS-01 (814.10, primary), FR-03 (in-store, card in wallet, skimming), RC-01 in statement order is right. |
| a-code-r3train-2231 | settlement_break | realistic | correct | - | A T+1 US RVP accepted and matched on 20 Aug, then the 21 Aug 05:10Z sese.024 is pending with NARR "CASH CAP REACHED AT SETTLEMENT AGENT, PAYMENT HELD". Quantity, amount, dates and BICs agree across all four documents; SBR-CSH-02 is right. |
| a-code-r3train-0649 | settlement_break | realistic | correct | - | PACK at 14:06, then NMAT with NARR "CPTY INSTRUCTED FREE OF PAYMENT, OURS IS AGAINST PAYMENT" at 19:55 and again at 22:26 (latest), so SBR-TDM-08 is right. Only nit: the re-advice from the same custodian carries a different reference prefix (CST3702367954 after GC9997263678). |
| a-code-r3train-1576 | dispute | acceptable | correct | template | The facts hold together (online "SP CEDAR AND PINE OUTFITTERS 555-0118" line, card in wallet, card blocked on 2026-04-02, the day of the phone call), so DSP-FR-01 is right. But the two letters five days apart repeat the same stock lines verbatim ("I am writing again about the charges I reported. Following up as promised.", "Honestly I am frustrated, because I only noticed this...") about a single charge, and nothing was ever promised. |
| a-code-r3train-0180 | mcc | acceptable | correct | domain | A car parts and vehicle accessories retailer with walk-ins is 5533, and the agent's unverified 5532 (tire stores) is correctly ignored. Seams an underwriter would notice: a "MKTPL*" marketplace prefix on MAG and CHIP card-present authorizations, test authorizations dated before the 2026-01-25 application, and a US parts store saying "Prices include sales tax" and "Appointments recommended" under the British trading name "Car Spares". |
| a-code-r3train-0609 | dispute | unrealistic | correct | domain | One customer says four unrelated services in five weeks all failed to happen (coach, movers, photographer, lawn care), in one banker sentence that switches formats ("1,720.04 USD", "USD 1237.88", "$1,325.18"; "August 8, 2026", "10 Aug 2026") and gives one "booking reference BK-278476" for all four. A disputes team would read this as a first-party fraud pattern, not a routine case; gold of four DSP-GS-02 in statement order is right. |
| a-code-r3train-1461 | dispute | acceptable | correct | template | Three confirmed refunds not posted map to three DSP-RC-01 lines on the 05/04 statement (307.60, 436.07, 381.64), but both contacts repeat "They gave me a refund reference and said it would take five days. It has now been more than three weeks." and "I am travelling for work next week", with one reference for two merchants and a "FOREIGN TRANSACTION FEE 1.63" that matches no foreign charge. The untrained rules output also marks Brightloom, first raised on 11 Jul after the 2026-07-03 deadline, as notice_timely "yes". |

## Counts

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-code | 2 | 5 | 3 | 10 | 0 | 0 |

Unrealistic: a-code-r3train-1469, a-code-r3train-2119, a-code-r3train-0609.

Wrong gold: none.

## Patterns

- Stock cardholder filler recurs across items and inside packets: "I am writing again about the charges I reported", "Following up as promised", "My budget is tight this month, so this matters to me" (1613, 2119, 1576), "It has now been more than three weeks" (2119, and twice in 1461), "I have been a customer for years" (1613, 1461). Follow-up contacts often add no facts and say "charges" when one charge is disputed.
- Time phrases are not checked against the packet dates. In 2119 "more than three weeks" for a refund on a purchase made 14 days earlier is impossible.
- Stacking several same-category disputes from unrelated merchants in one case (four no-shows in 0609, three unposted refunds in 1461) reads as generated, not as one customer's real month.
- Settlement desk chats can mark as "fixed" an issue that never appeared in any advice and does not fit the timeline (1469).
- Documents from one source vary their own formatting and reference prefixes (two summary layouts from one export in 1481, mixed GC, S and CST prefixes from one custodian in 1481 and 0649).
- Domain seams in the MCC packet: a marketplace prefix on card-present swipe and chip entries, and UK phrasing for a US merchant ("Car Spares", tax-inclusive prices). The UK phrasing also shows in dispute 2119 ("petrol stations" from a Minnesota cardholder).
- Gold was correct in all 10 items. I checked statement order, the primary code by largest posted amount, latest-advice selection by timestamp, exclusion of the cancelled reference and fixed chat issues, and the MCC primary line by hand.
- Rules outputs are not training data, but in 1461 they apply the 23 Jun notice to a transaction first raised on 11 Jul, so notice_timely, provisional credit and resolve-by for that line look wrong. Worth a check in the rules stage.
