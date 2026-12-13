# Round 3 realism review (draw 2, generator 1.1.0): pack b-code

Reviewer: agent_a (independent, blind to the generator). Input: data/packs/review_sample_round3_draw2_b-code.md (10 items). Judged against data/prompts/round3/b-code.<subtask>.system.txt and the round-3 build specification (not published). No sealed-v2 or sealed-v3 file and no generator code was opened.

Status: complete, 10 of 10 items reviewed.

## Counts

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| b-code | 0 | 9 | 1 | 10 | 0 | 0 |

Unrealistic: b-code-r3val-0145. Wrong gold: none. All arithmetic was checked by hand: every SOV row, subtotal and loss-run summary reconciles, except the TOTAL row in 0428, which is tagged stale_total.

## Items

| Item | Subtask | Realism | Gold | Cause | Note (one or two sentences, concrete) |
|---|---|---|---|---|---|
| b-code-r3train-0685 | complaint_uk | acceptable | correct | template | Gold is right: the flood claim is named as the main reason (BC-01), then the address not updated (BC-03), then the broker form and undisclosed extension (BC-02). Seams: two "When I raised this, your staff said" lines in one letter give opposite answers, and "I had to delay paying my rent" does not follow from an address error on a buildings policy. |
| b-code-r3train-1965 | peril | acceptable | correct | other | SOV and loss run reconcile exactly (TIV 31,821,000; paid 66,629.87), and the four claims give CRM-06, FIR-04, OTH-01, WTH-05 in code order. Small seams: USD 29,900 property premium on USD 31.8M of restaurant TIV is about 0.09 per 100, light for cooking risks with unsprinklered sites, and a 5-storey fire-resistive office carries a building value of 279,000. |
| b-code-r3val-0145 | complaint_uk | unrealistic | correct | contradiction | Gold order is right (wallet takeover named as main reason, then block, then double charge). But the scanned letter says "I always pay the card on time" about a Visa debit card, the form opens "On top of that" with no first problem stated, staff answer a card block with "wait for my next statement", and docs 2 and 3 open with the same sentence word for word. |
| b-code-r3train-1635 | peril | acceptable | correct | template | SOV (30 sites, state subtotals, TIV 78,849,000) and loss run (13 claims, paid 303,386.18) reconcile exactly, and the 11 gold codes match the 13 descriptions (snow-load canopy collapse as WTH-06 follows the proximate-cause rule). Seam: the covering email for a casual dining chain says "Operations run two shifts, five days a week", a manufacturing line that does not fit restaurants. |
| b-code-r3train-0860 | lob | acceptable | correct | other | Gold GL plus UMB is right; the incumbent auto is excluded. Both loss runs reconcile, but a metal fabricator with 8 parking-lot trip-and-falls (most six-figure) and 8 product injuries in about 2.6 years is an odd pattern, and the umbrella is requested with no umbrella limit stated. |
| b-code-r3train-0688 | peril | acceptable | correct | other | SOV (TIV 41,517,000) and loss run (12 claims, paid 409,672.16) reconcile, and the 10 gold codes cover all 12 claims in code order (smoke from a neighbouring unit's fire as FIR-06, sprinkler head leak as WTR-07). Seams: an injection moulder schedules six offices, four of them 4-storey, a 6-storey fire-resistive office is valued at 122,000, and one hail loss is dated 30 December. |
| b-code-r3train-0428 | peril | acceptable | correct | other | Loss runs reconcile (current 9 claims, paid 442,251.96; prior 2 claims) and gold gives the six perils in code order. The SOV TOTAL row is stale (rows and subtotals add to TIV 44,062,000 against a stated 41,024,000), which is labelled noise and does happen; the email says one location is vacant pending sale but no SOV row is vacant. |
| b-code-r3train-1022 | lob | acceptable | correct | other | Gold LOB-CP is right; the WC stays with the incumbent. SOV (24 sites, TIV 71,702,000) and loss run (4 claims, paid 387,471) reconcile. Seam: the request sets the flood and earthquake annual aggregate at 72M, twice the 36M occurrence loss limit and equal to full TIV, where a broker would normally ask for a much smaller flood and quake sublimit. |
| b-code-r3train-2350 | complaint_uk | acceptable | correct | template | Gold is right: rude counter staff is named as the main reason (MR-02 is the only remittance service code), then the FX margin hidden in the rate (MR-01). Seams: "a money remittance service I made with", the ask "sort out my account so this stops happening" for a one-off transfer, "I had to cancel a planned trip", and ISO dates (2026-03-20) in a UK customer's letter. |
| b-code-r3train-0529 | lob | acceptable | correct | template | Gold LOB-CP is right: "Property" maps to commercial property, and the auto and WC stay with the incumbent. SOV in thousands reconciles (TIV 85,234); seams are the stock line "one location is vacant pending sale" with no vacant row in the SOV, and the same "aggregate equals twice the loss limit" flood and quake request as 1022. |

## Patterns

- Gold is clean. All 10 gold answers follow the prompt rules: the UK primary-first rule (0685, 0145, 2350), code-sorted peril lists with one code per peril (1965, 1635, 0688, 0428), and exclusion of incumbent and other-carrier lines (0860, 1022, 0529).
- Complaint letters are built from a small bank of stock sentences that recur word for word across items: "When I raised this, your staff said ..." (0685 twice, 0145 twice), "Because of this I had to ..." (0685, 0145, 2350), "it would be sorted within five working days" (0685, 0145), "spend most of a day on the phone" (0685, 0145), "I am following up because this is still not sorted out" (0145 twice, 2350), "If you need to call me, the best time is after six in the evening" and "Everything I have said can be checked against your own records" (0145, 2350). Inside one packet this reads as a stitched list; across a training set it is a tell the model can learn.
- Stock sentences sometimes contradict the product or the story: "I always pay the card on time" on a debit card (0145), "sort out my account so this stops happening" for a single remittance (2350), "delay paying my rent" after an address error on a buildings policy (0685), and an "On top of that" with no first problem stated (0145).
- UK customer letters use ISO dates such as 2026-02-28 and 2026-03-20 (0145, 2350), which UK customers rarely write.
- Broker risk-detail bullets are reused without regard to the account: "two shifts, five days a week" for a restaurant chain (1635), and "one location is vacant pending sale" with no vacant SOV row (0428, 0529). "Hot work permit program ..." (1965, 1635, 0688, 1022) and "Electrical, plumbing and HVAC updated at most locations since 2010" (1965, 1635, 0860) recur across different brokerages.
- The broker correction email is identical across four items apart from the figures ("One correction to the SOV we sent ... The insured confirmed this after the appraisal. Everything else stands.") in 1635, 0860, 0688, 1022.
- Loss descriptions come from a narrow phrase bank: "Lightning strike - alarm panel damaged" (1965, 1635, 0688, 1022), "Hail damage to roof and HVAC units" (0688, 0428, 1022), "Hailstorm - skylights broken" (1635, 0688, 0428), "Suspected arson at rear loading dock" (1965, 0688), "Smoke damage from fire at neighboring unit" (0688, 1022). The GL runs in 0860 repeat two strings for 16 of 19 claims. This keeps the peril mapping a near lookup.
- The flood and earthquake request follows one formula, an annual aggregate exactly twice the occurrence loss limit (1022, 0529), which is not how these sublimits are normally requested.
- Some SOV values do not fit the building: multi-storey fire-resistive offices valued at 279,000 (1965, 5 storeys) and 122,000 (0688, 6 storeys).
- Pass bar context: this pack contributes 1 unrealistic and 0 wrong gold toward the 40-item bar (at most 4 and 0).
