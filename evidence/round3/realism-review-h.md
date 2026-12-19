# Round 3 realism review (draw 3, generator 1.2.0): pack b-code

Reviewer H: agent_a (independent, blind to the generator). Input: data/packs/review_sample_round3_draw3_b-code.md (10 items). Judged against data/prompts/round3/b-code.<subtask>.system.txt and the round-3 build specification (not published). No sealed-v2 or sealed-v3 file, no generator code and no earlier review was opened.

## Items

| Item | Subtask | Realism | Gold | Cause | Note |
|---|---|---|---|---|---|
| b-code-r3train-0419 | complaint_uk | unrealistic | correct | template | The only issue arrives as "On top of that, my payment was held for security checks" with no first issue before it, and "I found out on 23/06/2026" never says what was found. "The payment went from my account" also sits oddly with a payment that was held, and the holding letter says "quote your reference" but gives none. FCA-FPS-03 is the right code for a held online transfer. |
| b-code-r3train-1886 | complaint_us | unrealistic | correct | domain | A firm called "Demoridge Card Services" runs a student loan, a pending loan application with a cosigner and an income share agreement for one customer. The issues are stock sentences joined by "On top of that", and "I found out on 19 Jun 2026, when I looked at my loan statement" has no object. Codes SL-006, SL-008, SL-001 match the order first raised. |
| b-code-r3train-0211 | complaint_uk | unrealistic | correct | template | Document 5 repeats document 2 line for line ("Requested statements for the last three months. Reviewed the call recordings from the last month."), the two call notes are near copies, and bank-account steps ("Checked recent transactions") do not fit a gadget insurance complaint. The single issue again opens with a dangling "Also,". FCA-GAD-01 is the only gadget code and fits "cover doesn't include accidental damage". |
| b-code-r3train-0339 | lob | acceptable | correct | domain | SOV rows, column totals (TIV 56,907,000) and every loss-run term subtotal (paid 569,879.46) reconcile. Small seams: "Frozen pipes during cold snap" on 3 May 2025, a flood and earthquake aggregate ($55M) twice the per-occurrence loss limit ($27.5M), and two claim-number formats ("PR-176628", "PR456211") in one carrier run. "Lines requested: Property" with WC and auto at the incumbent gives LOB-CP. |
| b-code-r3train-0658 | peril | acceptable | correct | domain | All 28 SOV rows, ten state subtotals and the $156,620,000 total reconcile, and the one-claim loss run sums. The seam is that "Lines requested: Commercial Property / WC/EL" comes with no WC loss run and no payroll, which a WC underwriter would ask for at once. "Canopy collapse under ice and snow" is weight of snow or ice (PRL-WTH-06) by proximate cause. |
| b-code-r3train-2302 | peril | unrealistic | correct | domain | Arithmetic is exact (paid 1,582,161.82, reserve 105,897.70), but 12 claims with $1.69M incurred in three terms sit against an expiring premium of "$87,900.00" with the same incumbent, and the broker gives no loss narrative. A "Properties Holdings LLC" also carries $21.7M of contents and says "Several locations are leased; the insured is responsible for the building under the lease". The eight codes (smoke from a neighbouring fire as FIR-06) are right and sorted. |
| b-code-r3train-2290 | peril | acceptable | correct | other | SOV ($56,239,000), both loss-run valuations (paid 612,754.94; reserve 4,331.00 after the reopen) reconcile, and the revaluation adds no claim. Seams: the forwarder "Milo Quillfeather" shares the insured's name, the same claims print as "CLOSED" in one valuation and "C" in the next, and hardware stores carry little stock ("$68,000", "$110,000"). "Frozen pipes during cold snap" as WTH-08 and "Floor drain backup" as WTR-04 are right. |
| b-code-r3train-0286 | complaint_uk | acceptable | correct | template | The letter states the issue ("I can't set up standing orders online"), but the consequence "I had to cancel a planned trip" does not follow, the case note says "Asked the payments team for the transfer trace" when there was no transfer, and the follow-up cites "my complaint of 11/06/2026" although the complaint letter is dated 30/05/2026. FCA-PCA-02 fits an online banking feature that does not work. |
| b-code-r3train-1506 | complaint_us | unrealistic | correct | template | "I found out on May 18, 2026, when I looked at my statement. On top of that, they closed my card" has no first issue, "Please refund the money to my account" has no charge behind it, and the last email says "I have changed what I am asking for" without saying what the new request is. The holding reply is signed by "Nia Notreal" to customer "Rhea Notreal". CFPB-CC-007 is right for a store card closed without warning. |
| b-code-r3train-0155 | peril | acceptable | correct | domain | SOV ($32,340,000) and both valuations reconcile (reserve 16,015.12, then 22,965.12 after the lightning claim reopens). Seams: "Property and Network Security and Privacy" is requested with no cyber application, injection-molding plants show contents as low as "$185,000", and one claim's status prints "R" then "REOPEN". BIT-03, WTH-04, WTH-05, WTR-07 are right and sorted. |

## Counts

| Pack | Realistic | Acceptable | Unrealistic | Correct | Debatable | Wrong |
|---|---|---|---|---|---|---|
| b-code | 0 | 5 | 5 | 10 | 0 | 0 |

Unrealistic: b-code-r3train-0419, b-code-r3train-1886, b-code-r3train-0211, b-code-r3train-2302, b-code-r3train-1506.

Wrong gold: none.

## Patterns

- Complaint openers reuse one frame: "I found out on <date>, when I looked at my <statement, online banking, policy documents>", which never says what was found. Then "On top of that" or "Also" introduces the first, and often the only, issue (0419, 1886, 0211, 1506).
- Stock remedy and consequence sentences do not fit the issue: "Please refund the money to my account" for a closed card or a loan application, and "I had to cancel a planned trip" for standing orders.
- Generic firm notes are reused across products and repeated inside one packet: "Requested statements for the last three months" and "Checked recent transactions with the customer" on a gadget insurance complaint, and "Asked the payments team for the transfer trace" where there was no transfer.
- Follow-ups cite the wrong contact as the complaint date ("my complaint of 11/06/2026", "my complaint of 11 Jul 2026"). The changed_request noise writes "I have changed what I am asking for" with no new request.
- The name pools collide: agent "Nia Notreal" writes to customer "Rhea Notreal", forwarder "Milo Quillfeather" sends the "Quillfeather Hardware" submission, "Quillfeather" names two insureds, and "Demoridge Card Services" handles student loans.
- Submission arithmetic is clean. All five schedules of values, the state subtotals and every loss-run term summary reconcile by hand, and revaluations change only reserves and status.
- Submission seams are in domain values instead: an expiring premium far below three years of losses (2302), contents too low for stock-heavy occupancies (hardware stores, injection molding), and lines requested with no supporting data (WC with no payroll or WC loss run, cyber with no application).
- The same stock claim descriptions recur across insureds and carriers ("Hail damage to roof and HVAC units", "Hailstorm - skylights broken", "Canopy collapse under ice and snow", "Suspected arson at rear loading dock", "Delivery truck backed into building", "Frozen pipes during cold snap"). Some dates miss the season ("Frozen pipes" on 3 May 2025).
- One carrier's run mixes claim-number formats ("PR-176628" and "PR456211") and status codes ("C", "Closed", "CLOSED", "R", "REOPEN"), even between two valuations of the same run.
- Gold is correct in all 10 items: code choice, primary-first or first-raised order for complaints, and code sort for peril and line of business.
