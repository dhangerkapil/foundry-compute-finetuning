# Round 3 realism review (draw 3, generator 1.2.0): pack a-extract

Reviewer G: agent_a (independent, blind to the generator). Input: data/packs/review_sample_round3_draw3_a-extract.md (10 items). Judged against data/prompts/round3/a-extract.<subtask>.system.txt, the round-3 schemas and the round-3 build specification (not published). No sealed-v2 or sealed-v3 file, no generator code and no earlier review was opened.

## Items

| Item | Subtask | Realism | Gold | Cause | Note |
|---|---|---|---|---|---|
| a-extract-r3train-1311 | dispute | acceptable | debatable | template | The merchant answers a duplicate-charge claim with a generic "unable to offer a refund for this purchase" and never addresses the second charge, and the export carries a "FOREIGN TRANSACTION FEE 3.91" with no foreign transaction. Gold sets transaction_type UNKNOWN although document 3 says "the payment was completed in store", which the prompt lists as point_of_sale. |
| a-extract-r3train-0172 | settlement | realistic | correct | | Clean PACK, unmatched (DEPT), matched, pending (BLOC), settled lifecycle with consistent ISIN, quantity and amount across all six documents. Timeline uses CreDt and gateway receipt times as the prompt requires, and the settled and remaining figures come from document 6. |
| a-extract-r3train-0812 | dispute | unrealistic | correct | contradiction | Voltmere's reply says "We can see the payment was taken twice and have cancelled the second one" but then "agreed to refund 564.29 USD", exactly half of the 1,128.59 duplicate, which no merchant admitting a duplicate would do. Smaller seams: the bank acknowledgement letter carries no case reference, and the customer types "USD 1128.59 on 2026-07-30" in chat. |
| a-extract-r3train-1193 | dispute | unrealistic | debatable | template | Four lines repeat "arrived damaged: ... I refused it and sent it back" for three merchants, a "laptop" costs $223.78 while "headphones" cost $1,665.57, the branch note reads "Customer says: I am writing again", and the two Northfield replies about the same payment quote different order references (ORD-159659, ORD-349097). Gold cites the superseded document 4 for transactions[3].merchant_response although document 5 says "This email replaces our message of 9 Aug 2026" and is used for the refund. |
| a-extract-r3train-2258 | settlement | acceptable | correct | template | The cancel and re-send story holds together (DQUA unmatch, CANI cancel, quantity 4,200 corrected to 4,400 at the same 527,120.00, which is a clean 119.80 a share, and a desk chat ISD doubt that echoes the DDAT unmatch). Seams: the same firm's references switch scheme from "BO37649737" to "SI59402561", and the USD T+1 trade is already unmatched at "2026-04-13T05:45:57Z", before a US session could have traded it. |
| a-extract-r3val-0088 | dispute | unrealistic | correct | template | Four separate duplicate charges in one month across three merchants and three different processors (SQ, PAYPAL, direct) are reported in one breath, mixing "on 07/06/2026" and "on July 9, 2026" in a single sentence, and then the note says "Both charges are for exactly the same amount" as if there were one pair. Gold picks the later-posted repeat of each pair, keeps statement order and handles UNKNOWN correctly. |
| a-extract-r3train-1815 | settlement | realistic | correct | | A short but believable EUR T+2 RVP: amount 27,465,047.39 is exactly 83,809 shares at 327.71, and the PACK and MACH advices arrive out of order. Gold sorts by the gateway receipt times (17:02:44, then 20:20:05), not the PREP times, and leaves the settled and remaining fields UNKNOWN because no advice states them. |
| a-extract-r3train-1288 | settlement | realistic | correct | | Consistent USD T+1 DVP (2,955,136.08 is exactly 29,874 at 98.92) with REAG, PSET and SAFE matching the summary. Gold orders the sese.024 acknowledgement (CreDt 20:58:24) before the MT548 match (receipt 22:04:47) and keeps the settlement figures UNKNOWN. |
| a-extract-r3train-1064 | settlement | acceptable | correct | template | The cancel and re-send is a sensible fix (ISD "11 Jun 2026", T+3, corrected to "10 Jun 2026", T+2 for EUR), and gold drops the CANI advice about the cancelled reference. Seams: the firm's own reference changes scheme from "SI56241576" to "INS32681037" in the same system export, the cancellation is received at "2026-06-08 06:59:46 UTC", before a European session opens on trade date, and client service forwards raw sese.024 XML by email. |
| a-extract-r3train-1312 | dispute | acceptable | wrong | template | The Ridgeway paragraph splices two stories ("a booking that never happened" then "They kept the car for a week"), the repair shop's proof is an "Order confirmation ... Thank you for your purchase", and a noodle bar has "Customer Care" that declines "under our terms" with the same till sentence seen in item 1311. Gold sets the Juniper charge's transaction_type UNKNOWN although the cardholder dealt with a cashier and document 3 says "the payment was completed in store", so it should be point_of_sale; on this debit card that leaves pos_debit UNKNOWN and shortens the computed resolve-by clock. |

## Counts

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| a-extract | 3 | 4 | 3 | 7 | 2 | 1 |

This draw held 5 dispute and 5 settlement items and no descriptor item.

Unrealistic: a-extract-r3train-0812, a-extract-r3train-1193, a-extract-r3val-0088.

Wrong gold: a-extract-r3train-1312.

## Patterns

- Merchant replies reuse one boilerplate that does not answer the claim. "Our till records show the payment was completed in store and a receipt was issued at the time" answers a duplicate charge (1311) and a paid-in-cash claim (1312) alike. A noodle bar and a garden centre both have "Customer Care" and "Subject: Your request".
- Partial refunds are exactly half the charge: 564.29 of 1,128.59 (0812) and 832.78 of 1,665.57 (1193, document 4). In 0812 this follows the merchant's own admission that the payment "was taken twice", which is a contradiction.
- Gold ignores the merchant's "completed in store" when it sets transaction_type. It is UNKNOWN in 1311 (debatable) and 1312 (wrong). On a debit card this leaves pos_debit UNKNOWN, and the rules stage then uses the 45-day clock instead of the 90-day point-of-sale clock.
- Multi-transaction claims repeat one sentence template per transaction, and singular follow-up lines do not fit the list. Examples: "arrived damaged ... I refused it and sent it back" four times (1193), four duplicate pairs from three processors in one month (r3val-0088), "Both charges are for exactly the same amount" after four pairs, and "The courier's box was crushed on one side" for four parcels.
- Item details do not fit the goods or the channel. A "laptop" costs $223.78 and "headphones" $1,665.57 (1193). A branch visit note says "I am writing again" (1193). Customers type ISO dates and "USD 1128.59" in chat (0812).
- Bank acknowledgement letters often carry no case reference (0812, 1193), which a real disputes team would always quote.
- Two merchant replies about the same payment quote different order references (ORD-159659 and ORD-349097 in 1193).
- In settlement, a re-sent instruction switches the firm's reference scheme (BO to SI in 2258, SI to INS in 1064). Advices on trade date arrive before a session could have traded (05:45Z in 2258, 06:59Z in 1064).
- Settlement packets are otherwise strong. Amounts are exact multiples of a clean price, status codes and reason codes fit the story, and all five settlement golds are correct on fields, timeline order (receipt time, not PREP time), duplicates, cancelled-reference exclusion and consistency entries.
