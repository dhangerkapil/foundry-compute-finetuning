# Review sample, round 3 (generator 1.7.4)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 11. Verdicts are in data/REVIEW.md.

## b-extract-r3train-1702 (complaint, layout email, noise correction, quoted_thread, tone)

```text
=== Document 1 of 4: Email, 10/02/2026, Complaints mailbox ===
From: Kemi Specimen <kemi.specimen@example.com>
To: complaints@exampleford.example.com
Date: 10/02/2026
Subject: Complaint about my account

This is about my Classic current account with Exampleford Bank plc. My account number ends 0603. Nobody has replied to the last two messages I sent through your app.

Your agents keep phoning me late in the evening about a balance of £1,566.35 that was settled. You can reach me on my mobile most afternoons. I expect an apology and compensation for the trouble.

Thanks,
Kemi Specimen
07700 900792

=== Document 2 of 4: Email, 19 Feb 2026, Complaints mailbox ===
From: Kemi Specimen <kemi.specimen@example.com>
To: complaints@exampleford.example.com
Date: 19 Feb 2026
Subject: Complaint - still waiting

I am writing again about my complaint of 10 Feb 2026. Correction to my earlier message: the amount was £1,514.57, not £1,566.35. If this is not sorted out I will take it further.

Best,
Kemi Specimen
07700 900792

On 10/02/2026, Kemi Specimen wrote:
> From: Kemi Specimen <kemi.specimen@example.com>
> To: complaints@exampleford.example.com
> Date: 10/02/2026
> Subject: Complaint about my account
>
> This is about my Classic current account with Exampleford Bank plc. My account number ends 0603. Nobody has replied to the last two messages I sent through your app.
>
> Your agents keep phoning me late in the evening about a balance of £1,566.35 that was settled. You can reach me on my mobile most afternoons. I expect an apology and compensation for the trouble.
>
> Thanks,
> Kemi Specimen
> 07700 900792

=== Document 3 of 4: Email, 25/02/2026, Complaints mailbox ===
From: Kemi Specimen <kemi.specimen@example.com>
To: complaints@exampleford.example.com
Date: 25 Feb 2026
Subject: Follow-up

I am following up because this is still not sorted out. Please reply by email rather than calling. I cannot believe a company of your size treats people like this.

Kind regards,
Kemi Specimen

On 19/02/2026, Kemi Specimen wrote:
> From: Kemi Specimen <kemi.specimen@example.com>
> To: complaints@exampleford.example.com
> Date: 19 Feb 2026
> Subject: Complaint - still waiting
>
> I am writing again about my complaint of 10 Feb 2026. Correction to my earlier message: the amount was £1,514.57, not £1,566.35. If this is not sorted out I will take it further.
>
> Best,
> Kemi Specimen
> 07700 900792
>
> On 10/02/2026, Kemi Specimen wrote:
> > From: Kemi Specimen <kemi.specimen@example.com>
> > To: complaints@exampleford.example.com
> > Date: 10/02/2026
> > Subject: Complaint about my account
> >
> > This is about my Classic current account with Exampleford Bank plc. My account number ends 0603. Nobody has replied to the last two messages I sent through your app.
> >
> > Your agents keep phoning me late in the evening about a balance of £1,566.35 that was settled. You can reach me on my mobile most afternoons. I expect an apology and compensation for the trouble.
> >
> > Thanks,
> > Kemi Specimen
> > 07700 900792

=== Document 4 of 4: Activity extract (internal), 27/02/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 17/12/2025 to 10/02/2026    Currency: GBP
Printed: 27/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
17/12/2025  Card purchase Brookside Pet Supplies SAMPLEHAM           -15.14    3,240.08
22/12/2025  DD Bluewater Energy                                      -51.37    3,188.71
22/12/2025  Salary - Westbrook Logistics payroll                   1,752.89    4,941.60
26/12/2025  Card purchase Lakeview Grocers SAMPLEHAM                -129.56    4,812.04
29/12/2025  Card purchase Ridgeway Fuel SAMPLEHAM                    -71.05    4,740.99
03/01/2026  Card purchase Harbour Fresh Market SAMPLEHAM             -49.10    4,691.89
03/01/2026  Card purchase Brookside Pet Supplies SAMPLEHAM           -33.67    4,658.22
09/01/2026  Card purchase Maple Street Cafe SAMPLEHAM                -12.17    4,646.05
13/01/2026  SO Rent - Oakridge Lettings                           -1,481.06    3,164.99
14/01/2026  Card purchase Summit DIY SAMPLEHAM                       -48.88    3,116.11
18/01/2026  Card purchase Elm Road Bakery SAMPLEHAM                   -4.23    3,111.88
19/01/2026  Card purchase Elm Road Bakery SAMPLEHAM                   -9.22    3,102.66
19/01/2026  Card purchase Brookside Pet Supplies SAMPLEHAM           -21.66    3,081.00
19/01/2026  Salary - Westbrook Logistics payroll                   1,752.89    4,833.89
21/01/2026  DD Bluewater Energy                                      -51.37    4,782.52
29/01/2026  Card purchase Lakeview Grocers SAMPLEHAM                 -41.74    4,740.78
30/01/2026  Card purchase Harbour Fresh Market SAMPLEHAM             -39.56    4,701.22
01/02/2026  Card purchase Corner Pharmacy SAMPLEHAM                  -13.30    4,687.92
05/02/2026  Card purchase Harbour Fresh Market SAMPLEHAM             -70.29    4,617.63
05/02/2026  Card purchase Ridgeway Fuel SAMPLEHAM                    -35.46    4,582.17
05/02/2026  Card purchase Maple Street Cafe SAMPLEHAM                -16.14    4,566.03
06/02/2026  Card purchase Corner Pharmacy SAMPLEHAM                  -37.37    4,528.66
07/02/2026  Card purchase Summit DIY SAMPLEHAM                       -56.38    4,472.28
10/02/2026  Card purchase Summit DIY SAMPLEHAM                       -52.18    4,420.10

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Kemi Specimen", "source_document": 1}, "account_last4": {"value": "0603", "source_document": 1}, "product": {"value": "Classic current account", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "apology_compensation", "source_document": 1}, "issues": [{"issue": "poor_service", "evidence_quote": "Nobody has replied to the last two messages I sent through your app.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "collection_contact", "evidence_quote": "Your agents keep phoning me late in the evening about a balance of £1,566.35 that was settled.", "amount": "1514.57", "amount_source_document": 2, "source_document": 1}], "contacts": [{"date": "2026-02-10", "channel": "email", "party": "customer", "source_document": 1}, {"date": "2026-02-19", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-02-25", "channel": "email", "party": "customer", "source_document": 3}], "consistency": [{"field": "issues[1].amount", "documents": [1, 2], "authoritative_document": 2, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-0676 (kyc_loan, layout cover_first, noise none)

```text
=== Document 1 of 8: Cover note, November 11, 2026, Loan origination system ===
Date: November 11, 2026
To: Underwriting queue
From: Jory Sandboxer, loan officer

Attached is the application package for Kemi Specimen and Ines Fictor.
Note signing is booked for December 24, 2026.
The employer sent the verification letter directly.

=== Document 2 of 8: Application, 2026-11-05, Loan origination system ===
Application reference: LA-2026-455320
Application date: November 4, 2026
Product: Unsecured personal loan
Amount requested: $31,300.00
Purpose: (left blank)
Anticipated note date: December 24, 2026
Primary applicant 1
  Name: Kemi Specimen
  Date of birth: October 26, 1989
  Home address: 6970 Placeholder Avenue
  City / State / ZIP: Testville, TX 00048
  Phone: (512) 555-0101
  Employer: Exampleton Bakery
  Position: Production Baker
  Stated annual income (gross): $45,900.00
Co-applicant 2
  Name: Ines Fictor
  Date of birth: July 16, 1975
  Home address: 6970 Placeholder Avenue
  City / State / ZIP: Testville, TX 00048
  Phone: (512) 555-0197
  Employer: Trialby Tooling Group
  Position: Quality Inspector
  Stated annual income (gross): $49,100.00

Housing: Rent, monthly payment $1,288.70

Liabilities (monthly payments)
Creditor              | Type          | Balance  | Monthly payment
----------------------+---------------+----------+----------------
Mockford Credit Union | Personal loan | 9,645.97 | 333.83         
Synthby Finance       | Personal loan | 4,447.56 | 121.29         
Fixtureson Finance    | Personal loan | 5,973.06 | 172.37         

Assets
  Checking and savings: $13,514.86
  Retirement accounts: $97,914.59

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 3 of 8: Earnings statement, November 8, 2026, Loan origination system ===
[scanned copy]
Exampleton Bakery Holdings Inc.
299 Commerce Way, Testville, TX
Employee: Kemi Specimen    Employee ID: E64918
Pay period: October 4, 2026 - October 17, 2026
Pay date: October 23, 2026    Pay frequency: Bi-weekly

Earning.s | Hours | Rate.    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 80.00 | 22.0673 | 1,765.38 | 38,838.36
Overtime | 3.75  | 33.11   | 124.16   | 124.l6   

Deductions         | Current
-------------------+--------
Federal income tax | 19.1.86 
Social Security    | 117.15 
Medicare           | 27.40  
401(k)             | 113.37 

Gross pay (current): $1,889.54
Net pay: $1,439.76    Paid by direct deposit
YTD gross: $38,962.52    YTD net: $29.687.91

=== Document 4 of 8: Earnings statement, November 6, 2026, Mobile app upload ===
Exampleton Bakery Holdings Inc.
299 Commerce Way, Testville, TX
Employee: Kemi Specimen    Employee ID: E64918
Pay period: September 20, 2026 - October 3, 2026
Pay date: October 9, 2026    Pay frequency: Bi-weekly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 80.00 | 22.0673 | 1,765.38 | 37,072.98

Deductions         | Current
-------------------+--------
Federal income tax | 179.26 
Social Security    | 109.45 
Medicare           | 25.60  
401(k)             | 105.92 

Gross pay (current): 1,765.38 USD
Net pay: 1,345.15 USD    Paid by direct deposit
YTD gross: 37,072.98 USD    YTD net: 28,248.15 USD

=== Document 5 of 8: Payslip, 11/06/2026, Customer upload portal ===
[scan quality: low]
Trialby Tooling Group
282 Commerce Way, Testville, TX
Employee: Ines Fictor    Employee ID: E48976
Pay period: October 1, 2026 - October 15, 2026
Pay date: October 15, 2026    Pay frequency: Semimonthly

Earnings | Hours | Rate    | Curre`nt  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 23.6048 | 2,045.83 | 38,870.77

Deductions         | Current
-------------------+--------
Federal income tax | 221.09 
Social Security    | 126.84 
Medicare           | 29.66  
401(k)             | 102.29 

Gross pay (current): $2,045.83
Net pay: $1,565.95    Paid by direct deposit
YTD gross: $38,870.77    YTD net: $29,753.05

=== Document 6 of 8: Pay stub, 2026-11-08, Customer upload portal ===
Trialby Tooling Group
282 Commerce Way, Testville, TX
Employee: Ines Fictor    Employee ID: E48976
Pay period: September 16, 2026 - September 30, 2026
Pay date: September 30, 2026    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 23.6048 | 2,045.83 | 36,824.94

Deductions         | Current
-------------------+--------
Federal income tax | 221.09 
Social Security    | 126.84 
Medicare           | 29.66  
401(k)             | 102.29 

Gross pay (current): $2,045.83
Net pay: $1,565.95    Paid by direct deposit
YTD gross: $36,824.94    YTD net: $28,187.10

=== Document 7 of 8: Bank statement, 2026-11-09, Branch scan ===
Example Community Bank (specimen)
Account holder(s): Kemi Specimen and Ines Fictor
Checking account ****1306
Statement period: August 3, 2026 to October 2, 2026
Opening balance: $3,113.24

Date               | Description                                              | Debit    | Credit   | Balance 
-------------------+----------------------------------------------------------+----------+----------+---------
August 3, 2026     | RENT PMT SAMPLEFIELD REALTY                              | 1,288.70 |          | 1,824.54
August 3, 2026     | VIDEOHUB PREMIUM                                         | 22.99    |          | 1,801.55
August 6, 2026     | FIXTURESON FINANCE PAYMENT                               | 172.37   |          | 1,629.18
August 6, 2026     | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 27.36    |          | 1,601.82
August 7, 2026     | ATM WITHDRAWAL                                           | 40.00    |          | 1,561.82
August 10, 2026    | MOCKFORD CREDIT UNION PAYMENT                            | 333.83   |          | 1,227.99
August 10, 2026    | PEOPLES ENERGY CO AUTOPAY                                | 234.34   |          | 993.65  
August 11, 2026    | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 44.60    |          | 949.05  
August 14, 2026    | DIRECT DEP EXAMPLETON BAKERY HOLDIN                      |          | 1,345.15 | 2,294.20
August 14, 2026    | PAYROLL DEP TRIALBY TOOLING GROUP                        |          | 1,565.95 | 3,860.15
August 17, 2026    | BEACON CELLULAR AUTOPAY                                  | 79.48    |          | 3,780.67
August 19, 2026    | CLOUDDRIVE STORAGE                                       | 2.99     |          | 3,777.68
August 19, 2026    | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 39.86    |          | 3,737.82
August 20, 2026    | SYNTHBY FINANCE PAYMENT                                  | 121.29   |          | 3,616.53
August 20, 2026    | TUNEBOX MUSIC                                            | 10.99    |          | 3,605.54
August 28, 2026    | DIRECT DEP EXAMPLETON BAKERY HOLDIN                      |          | 1,345.15 | 4,950.69
August 29, 2026    | DEBIT CARD PURCHASE SMOKEHOUSE BBQ TESTVILLE TX          | 39.61    |          | 4,911.08
August 30, 2026    | DEBIT CARD PURCHASE GREENLEAF GROCERS #3260 TESTVILLE TX | 199.47   |          | 4,711.61
August 31, 2026    | PAYROLL DEP TRIALBY TOOLING GROUP                        |          | 1,565.95 | 6,277.56
September 1, 2026  | RENT PMT SAMPLEFIELD REALTY                              | 1,288.70 |          | 4,988.86
September 1, 2026  | VIDEOHUB PREMIUM                                         | 22.99    |          | 4,965.87
September 5, 2026  | DEBIT CARD PURCHASE HANDY HARDWARE TESTVILLE TX          | 129.52   |          | 4,836.35
September 5, 2026  | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 30.10    |          | 4,806.25
September 6, 2026  | DEBIT CARD PURCHASE GREENLEAF GROCERS #3260 TESTVILLE TX | 58.74    |          | 4,747.51
September 8, 2026  | FIXTURESON FINANCE PAYMENT                               | 172.37   |          | 4,575.14
September 8, 2026  | MOCKFORD CREDIT UNION PAYMENT                            | 333.83   |          | 4,241.31
September 8, 2026  | DEBIT CARD PURCHASE GREENLEAF GROCERS #3260 TESTVILLE TX | 58.32    |          | 4,182.99
September 9, 2026  | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 32.30    |          | 4,150.69
September 10, 2026 | PEOPLES ENERGY CO AUTOPAY                                | 99.76    |          | 4,050.93
September 11, 2026 | DIRECT DEP EXAMPLETON BAKERY HOLDIN                      |          | 1,345.15 | 5,396.08
September 11, 2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 29.34    |          | 5,366.74
September 15, 2026 | PAYROLL DEP TRIALBY TOOLING GROUP                        |          | 1,565.95 | 6,932.69
September 15, 2026 | BEACON CELLULAR AUTOPAY                                  | 79.48    |          | 6,853.21
September 17, 2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM #3092 TESTVILLE TX | 37.18    |          | 6,816.03
September 21, 2026 | CLOUDDRIVE STORAGE                                       | 2.99     |          | 6,813.04
September 21, 2026 | SYNTHBY FINANCE PAYMENT                                  | 121.29   |          | 6,691.75
September 21, 2026 | TUNEBOX MUSIC                                            | 10.99    |          | 6,680.76
September 25, 2026 | DIRECT DEP EXAMPLETON BAKERY HOLDIN                      |          | 1,345.15 | 8,025.91
September 25, 2026 | DEBIT CARD PURCHASE GREENLEAF GROCERS #3260 TESTVILLE TX | 169.94   |          | 7,855.97
September 25, 2026 | DEBIT CARD PURCHASE PARKSIDE APOTHECARY TESTVILLE TX     | 47.67    |          | 7,808.30
September 28, 2026 | DEBIT CARD PURCHASE SMOKEHOUSE BBQ TESTVILLE TX          | 15.22    |          | 7,793.08
September 30, 2026 | PAYROLL DEP TRIALBY TOOLING GROUP                        |          | 1,565.95 | 9,359.03
October 1, 2026    | RENT PMT SAMPLEFIELD REALTY                              | 1,288.70 |          | 8,070.33
October 1, 2026    | VIDEOHUB PREMIUM                                         | 22.99    |          | 8,047.34

Closing balance: $8,047.34

=== Document 8 of 8: Verification of employment letter, November 5, 2026, Email from employer ===
Trialby Tooling Group
282 Commerce Way, Testville, TX
Human Resources | hr@trialby.example.com

November 5, 2026

To whom it may concern,

This letter confirms that Ines Fictor has been employed by Trialby Tooling Group since February 7, 2024 as a full-time Quality Inspector. Annual base compensation is $49,100.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Esme Pseudon
HR Generalist
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "31300.00", "source_document": 2}, "loan_purpose": {"value": "UNKNOWN", "source_document": null}, "note_date": {"value": "2026-12-24", "source_document": 1}, "applicants": [{"full_name": {"value": "Kemi Specimen", "source_document": 2}, "date_of_birth": {"value": "1989-10-26", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "6970 Placeholder Avenue", "source_document": 2}, "city": {"value": "Testville", "source_document": 2}, "postcode_or_zip": {"value": "00048", "source_document": 2}, "employer": {"value": "Exampleton Bakery", "source_document": 2}}, {"full_name": {"value": "Ines Fictor", "source_document": 2}, "date_of_birth": {"value": "1975-07-16", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "6970 Placeholder Avenue", "source_document": 2}, "city": {"value": "Testville", "source_document": 2}, "postcode_or_zip": {"value": "00048", "source_document": 2}, "employer": {"value": "Trialby Tooling Group", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Exampleton Bakery", "amount": "45900.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Trialby Tooling Group", "amount": "49100.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Exampleton Bakery Holdings Inc.", "amount": "1889.54", "frequency": "biweekly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Exampleton Bakery Holdings Inc.", "amount": "1765.38", "frequency": "biweekly", "basis": "gross", "source_document": 4}, {"applicant": 2, "payer": "Trialby Tooling Group", "amount": "2045.83", "frequency": "semi_monthly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Trialby Tooling Group", "amount": "2045.83", "frequency": "semi_monthly", "basis": "gross", "source_document": 6}, {"applicant": 2, "payer": "Trialby Tooling Group", "amount": "49100.00", "frequency": "annual", "basis": "gross", "source_document": 8}], "documents": [{"source_document": 1, "type": "cover_note", "date": "2026-11-11"}, {"source_document": 2, "type": "application_summary", "date": "2026-11-04"}, {"source_document": 3, "type": "pay_stub", "date": "2026-10-23"}, {"source_document": 4, "type": "pay_stub", "date": "2026-10-09"}, {"source_document": 5, "type": "pay_stub", "date": "2026-10-15"}, {"source_document": 6, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 7, "type": "bank_statement", "date": "2026-10-02"}, {"source_document": 8, "type": "employer_letter", "date": "2026-11-05"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-0953 (kyc_loan, layout upload_order, noise duplicate_attachment, mixed_date_formats)

```text
=== Document 1 of 8: Employer letter, 09/23/2026, Email from employer ===
Sandboxer Print Works Inc.
760 Corporate Drive, Testville, TX
Human Resources | hr@sandboxer.example.com

2026-09-23

To whom it may concern,

This letter confirms that Dana Draftwell has been employed by Sandboxer Print Works Inc. since 2022-06-05 as a full-time Press Operator. Current base salary (annual): $48,800.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Gus Fictor
HR Generalist

=== Document 2 of 8: Loan application summary, 09/22/2026, Loan origination system ===
Application reference: LA-2026-437696
Application date: September 21, 2026
Product: Unsecured personal loan
Amount requested: 8,000.00 USD
Purpose: Wedding costs
Primary applicant 1
  Name: Uma Samplefield
  Date of birth: May 18, 1965
  Home address: 9067 Fixture Way
  City / State / ZIP: Testville, TX 00008
  Phone: (512) 555-0149
  Employer: Pseudon Tooling
  Position: Toolmaker
  Stated annual income (gross): $70,100.00
Co-applicant 2
  Name: Dana Draftwell
  Date of birth: December 21, 1980
  Home address: 9067 Fixture Way
  City / State / ZIP: Testville, TX 00008
  Phone: (214) 555-0137
  Employer: Sandboxer Print Works
  Position: Press Operator
  Stated annual income (gross): $48,800.00

Housing: Own with mortgage, monthly payment $1,969.68

Liabilities (monthly payments)
Creditor                       | Type        | Balance    | Monthly payment
-------------------------------+-------------+------------+----------------
Stubbington Mortgage Servicing | Mortgage    | 296,843.31 | 1,969.68       
Nullberg Bank                  | Credit card | 7,957.75   | 242.36         
Ashgrove-Test Card Services    | Credit card | 1,380.69   | 47.46          
Synthby Card Services          | Credit card | 11,025.34  | 323.67         

Assets
  Checking and savings: $15,843.60
  Retirement accounts: $1,676.53

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 3 of 8: Payslip, 09/26/2026, Loan origination system ===
Pseudon Tooling Group
148 Industrial Parkway, Testville, TX
Employee: Uma Samplefield    Employee ID: E21895
Pay period: 2026-08-29 - 2026-09-04
Pay date: 2026-09-04    Pay frequency: Weekly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 40.00 | 33.7020 | 1,348.08 | 48,530.88

Deductions         | Current
-------------------+--------
Federal income tax | 120.69 
Social Security    | 83.58  
Medicare           | 19.55  
401(k)             | 80.88  

Gross pay (current): $1,348.08
Net pay: $1,043.38    Paid by direct deposit
YTD gross: $48,530.88    YTD net: $37,561.68

=== Document 4 of 8: Pay stub, 2026-09-22, Secure message attachment ===
Pseudon Tooling Group
148 Industrial Parkway, Testville, TX
Employee: Uma Samplefield    Employee ID: E21895
Pay period: 08/22/2026 - 08/28/2026
Pay date: 08/28/2026    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 40.00 | 33.7020 | 1,348.08 | 47,182.80

Deductions         | Current
-------------------+--------
Federal income tax | 120.69 
Social Security    | 83.58  
Medicare           | 19.55  
401(k)             | 80.88  

Gross pay (current): $1,348.08
Net pay: $1,043.38    Paid by direct deposit
YTD gross: $47,182.80    YTD net: $36,518.30

=== Document 5 of 8: Earnings statement, 2026-09-22, Customer upload portal ===
Sandboxer Print Works Inc.
760 Corporate Drive, Testville, TX
Employee: Dana Draftwell    Employee ID: E65238
Pay period: 2026-09-06 - 2026-09-12
Pay date: 2026-09-18    Pay frequency: Weekly (52)

Earnings | Hours | Rate    | Current | YTD      
---------+-------+---------+---------+----------
Regular  | 40.00 | 23.4615 | 938.46  | 35,661.48
Overtime | 2.75  | 35.19   | 96.77   | 281.52   

Deductions         | Current
-------------------+--------
Federal income tax | 113.48 
Social Security    | 64.18  
Medicare           | 15.01  
401(k)             | 51.76  

Gross pay (current): $1,035.23
Net pay: $790.80    Paid by direct deposit
YTD gross: $35,943.00    YTD net: $27,456.48

=== Document 6 of 8: Payslip, 09/21/2026, Secure message attachment ===
Sandboxer Print Works Inc.
760 Corporate Drive, Testville, TX
Employee: Dana Draftwell    Employee ID: E65238
Pay period: August 30, 2026 - September 5, 2026
Pay date: September 11, 2026    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current | YTD      
---------+-------+---------+---------+----------
Regular  | 40.00 | 23.4615 | 938.46  | 34,723.02
Overtime | 5.25  | 35.19   | 184.75  | 184.75   

Deductions         | Current
-------------------+--------
Federal income tax | 123.12 
Social Security    | 69.64  
Medicare           | 16.29  
401(k)             | 56.16  

Gross pay (current): $1,123.21
Net pay: $858.00    Paid by direct deposit
YTD gross: $34,907.77    YTD net: $26,665.68

=== Document 7 of 8: Payslip, 2026-09-22, Mobile app upload ===
Sandboxer Print Works Inc.
760 Corporate Drive, Testville, TX
Employee: Dana Draftwell    Employee ID: E65238
Pay period: August 30, 2026 - September 5, 2026
Pay date: September 11, 2026    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current | YTD      
---------+-------+---------+---------+----------
Regular  | 40.00 | 23.4615 | 938.46  | 34,723.02
Overtime | 5.25  | 35.19   | 184.75  | 184.75   

Deductions         | Current
-------------------+--------
Federal income tax | 123.12 
Social Security    | 69.64  
Medicare           | 16.29  
401(k)             | 56.16  

Gross pay (current): $1,123.21
Net pay: $858.00    Paid by direct deposit
YTD gross: $34,907.77    YTD net: $26,665.68

=== Document 8 of 8: Bank statement, September 27, 2026, Mobile app upload ===
Example Community Bank (specimen)
Account holder(s): Uma Samplefield and Dana Draftwell
Checking account ****1969
Statement period: 07/14/2026 to 09/13/2026
Opening balance: $1,984.42

Date       | Description                              | Debit    | Credit   | Balance 
-----------+------------------------------------------+----------+----------+---------
07/14/2026 | POS HOMETOWN FOODS #4986 TESTVILLE TX    | 90.98    |          | 1,893.44
07/14/2026 | POS THE SANDWICH SHOP TESTVILLE TX       | 6.43     |          | 1,887.01
07/16/2026 | COUNTY ELECTRIC COOP AUTOPAY             | 108.53   |          | 1,778.48
07/17/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 2,821.86
07/17/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 3,538.74
07/17/2026 | NULLBERG BANK PAYMENT                    | 242.36   |          | 3,296.38
07/19/2026 | POS DAILY GRIND CAFE TESTVILLE TX        | 32.12    |          | 3,264.26
07/19/2026 | POS LUCKY NOODLE TESTVILLE TX            | 6.18     |          | 3,258.08
07/20/2026 | POS CORNER DRUG TESTVILLE TX             | 49.40    |          | 3,208.68
07/22/2026 | ASHGROVE-TEST CARD SERVICE PAYMENT       | 47.46    |          | 3,161.22
07/23/2026 | VIDEOHUB PREMIUM                         | 22.99    |          | 3,138.23
07/23/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 110.87   |          | 3,027.36
07/24/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 4,070.74
07/24/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 4,787.62
07/24/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 52.32    |          | 4,735.30
07/26/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 76.74    |          | 4,658.56
07/27/2026 | SKYLINE WIRELESS AUTOPAY                 | 101.93   |          | 4,556.63
07/27/2026 | POS THE SANDWICH SHOP TESTVILLE TX       | 18.66    |          | 4,537.97
07/28/2026 | TUNEBOX MUSIC                            | 10.99    |          | 4,526.98
07/28/2026 | POS CORNER DRUG TESTVILLE TX             | 40.83    |          | 4,486.15
07/28/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 61.42    |          | 4,424.73
07/28/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 155.81   |          | 4,268.92
07/28/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 55.93    |          | 4,212.99
07/29/2026 | POS HOMETOWN FOODS #4986 TESTVILLE TX    | 30.84    |          | 4,182.15
07/29/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 58.77    |          | 4,123.38
07/30/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 181.35   |          | 3,942.03
07/31/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 4,985.41
07/31/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 5,702.29
07/31/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 49.57    |          | 5,652.72
08/02/2026 | POS DAILY GRIND CAFE TESTVILLE TX        | 19.41    |          | 5,633.31
08/02/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 57.83    |          | 5,575.48
08/03/2026 | STUBBINGTON MORTGAGE SERVI PAYMENT       | 1,969.68 |          | 3,605.80
08/06/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 219.98   |          | 3,385.82
08/07/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 4,429.20
08/07/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 5,146.08
08/08/2026 | POS ROADRUNNER FUEL TESTVILLE TX         | 44.74    |          | 5,101.34
08/11/2026 | SYNTHBY CARD SERVICES PAYMENT            | 323.67   |          | 4,777.67
08/11/2026 | POS DAILY GRIND CAFE TESTVILLE TX        | 36.28    |          | 4,741.39
08/13/2026 | POS CORNER DRUG TESTVILLE TX             | 52.41    |          | 4,688.98
08/13/2026 | TRANSFER TO SAVINGS                      | 380.00   |          | 4,308.98
08/14/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 5,352.36
08/14/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 6,069.24
08/15/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 103.58   |          | 5,965.66
08/15/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 51.90    |          | 5,913.76
08/16/2026 | POS HOMETOWN FOODS #4986 TESTVILLE TX    | 84.78    |          | 5,828.98
08/17/2026 | COUNTY ELECTRIC COOP AUTOPAY             | 194.17   |          | 5,634.81
08/17/2026 | NULLBERG BANK PAYMENT                    | 242.36   |          | 5,392.45
08/17/2026 | ATM WITHDRAWAL                           | 120.00   |          | 5,272.45
08/18/2026 | POS CORNER DRUG TESTVILLE TX             | 24.02    |          | 5,248.43
08/21/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 6,291.81
08/21/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 7,008.69
08/22/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 70.67    |          | 6,938.02
08/22/2026 | TRANSFER TO SAVINGS                      | 260.00   |          | 6,678.02
08/23/2026 | POS DAILY GRIND CAFE TESTVILLE TX        | 33.44    |          | 6,644.58
08/23/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 52.65    |          | 6,591.93
08/24/2026 | ASHGROVE-TEST CARD SERVICE PAYMENT       | 47.46    |          | 6,544.47
08/24/2026 | VIDEOHUB PREMIUM                         | 22.99    |          | 6,521.48
08/24/2026 | POS HOMETOWN FOODS #4986 TESTVILLE TX    | 95.15    |          | 6,426.33
08/25/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 64.20    |          | 6,362.13
08/26/2026 | SKYLINE WIRELESS AUTOPAY                 | 101.93   |          | 6,260.20
08/26/2026 | POS DAILY GRIND CAFE TESTVILLE TX        | 14.22    |          | 6,245.98
08/27/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 60.05    |          | 6,185.93
08/28/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 7,229.31
08/28/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 7,946.19
08/28/2026 | TUNEBOX MUSIC                            | 10.99    |          | 7,935.20
08/30/2026 | POS LUCKY NOODLE TESTVILLE TX            | 32.45    |          | 7,902.75
08/31/2026 | POS CORNER DRUG TESTVILLE TX             | 53.70    |          | 7,849.05
09/01/2026 | POS HOMETOWN FOODS #4986 TESTVILLE TX    | 67.02    |          | 7,782.03
09/01/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 161.35   |          | 7,620.68
09/01/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 46.95    |          | 7,573.73
09/01/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 46.09    |          | 7,527.64
09/02/2026 | ATM WITHDRAWAL                           | 60.00    |          | 7,467.64
09/02/2026 | POS ROADRUNNER FUEL TESTVILLE TX         | 58.28    |          | 7,409.36
09/03/2026 | STUBBINGTON MORTGAGE SERVI PAYMENT       | 1,969.68 |          | 5,439.68
09/03/2026 | POS MAPLE LEAF MARKET #0305 TESTVILLE TX | 92.84    |          | 5,346.84
09/03/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 58.58    |          | 5,288.26
09/04/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 6,331.64
09/04/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 716.88   | 7,048.52
09/04/2026 | ATM WITHDRAWAL                           | 160.00   |          | 6,888.52
09/05/2026 | POS PIONEER PETROLEUM #1784 TESTVILLE TX | 29.97    |          | 6,858.55
09/05/2026 | TRANSFER TO SAVINGS                      | 460.00   |          | 6,398.55
09/06/2026 | POS ROADRUNNER FUEL TESTVILLE TX         | 34.78    |          | 6,363.77
09/11/2026 | ACH CREDIT PAYROLL PSEUDON TOOLING GROUP |          | 1,043.38 | 7,407.15
09/11/2026 | PAYROLL DEP SANDBOXER PRINT WORKS IN     |          | 858.00   | 8,265.15
09/11/2026 | SYNTHBY CARD SERVICES PAYMENT            | 323.67   |          | 7,941.48
09/11/2026 | POS DAILY GRIND CAFE TESTVILLE TX        | 33.13    |          | 7,908.35
09/12/2026 | TRANSFER TO SAVINGS                      | 480.00   |          | 7,428.35

Closing balance: $7,428.35
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "8000.00", "source_document": 2}, "loan_purpose": {"value": "other", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Uma Samplefield", "source_document": 2}, "date_of_birth": {"value": "1965-05-18", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "9067 Fixture Way", "source_document": 2}, "city": {"value": "Testville", "source_document": 2}, "postcode_or_zip": {"value": "00008", "source_document": 2}, "employer": {"value": "Pseudon Tooling", "source_document": 2}}, {"full_name": {"value": "Dana Draftwell", "source_document": 2}, "date_of_birth": {"value": "1980-12-21", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "9067 Fixture Way", "source_document": 2}, "city": {"value": "Testville", "source_document": 2}, "postcode_or_zip": {"value": "00008", "source_document": 2}, "employer": {"value": "Sandboxer Print Works", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 2, "payer": "Sandboxer Print Works Inc.", "amount": "48800.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Pseudon Tooling", "amount": "70100.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Sandboxer Print Works", "amount": "48800.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Pseudon Tooling Group", "amount": "1348.08", "frequency": "weekly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Pseudon Tooling Group", "amount": "1348.08", "frequency": "weekly", "basis": "gross", "source_document": 4}, {"applicant": 2, "payer": "Sandboxer Print Works Inc.", "amount": "1035.23", "frequency": "weekly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Sandboxer Print Works Inc.", "amount": "1123.21", "frequency": "weekly", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "employer_letter", "date": "2026-09-23"}, {"source_document": 2, "type": "application_summary", "date": "2026-09-21"}, {"source_document": 3, "type": "pay_stub", "date": "2026-09-04"}, {"source_document": 4, "type": "pay_stub", "date": "2026-08-28"}, {"source_document": 5, "type": "pay_stub", "date": "2026-09-18"}, {"source_document": 6, "type": "pay_stub", "date": "2026-09-11"}, {"source_document": 7, "type": "pay_stub", "date": "2026-09-11"}, {"source_document": 8, "type": "bank_statement", "date": "2026-09-13"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": true}}`

## b-extract-r3train-0248 (submission, layout abbrev, noise broken_alignment)

```text
=== Document 1 of 4: Broker covering email, 2026-07-14, submissions inbox ===
From: Wren Samplefield <wsamplefield@lanternhill.example.com>
To: submissions@example.com
Date: 2026-07-14
Subject: New business submission - Quillfeather Cold Storage LLC - eff 2026-09-01

Hi Dana,

Please find attached our new business submission for Quillfeather Cold Storage LLC, which operates temperature-controlled storage from 15 locations, including a central warehouse and a distribution center.

Lines requested: Property, Cyber
Proposed effective date: 2026-09-01
Requesting a blanket limit of $733,000,000.00 across all locations.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- Cyber: revenue $1,241,090,000.00; about 80,000 customer records; no cyber incidents in the last five years.

Risk details:
- Roofs replaced at Locs 1, 2 and 4 in the last 2 years.
- The insured applied a 3% construction cost trend to building values this year.
- The incumbent's loss control visit in March 2025 made 1 recommendations; all are complied with.
- Insulated metal panels are non-combustible (FM approved) at the newer buildings.
- Fire and intrusion alarms are monitored by a UL-listed central station.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
All loss runs attached are currently valued.

Thanks,
Wren Samplefield
Lanternhill Brokerage Group
(312) 555-0181

=== Document 2 of 4: Schedule of values, 2026-07-14, email attachment ===
Schedule of Values: Quillfeather Cold Storage LLC
Values in USD

Loc | Address                                       | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE      | TIV        
----+-----------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+------------+------------
1 | 8551 Mock Boulevard, Testville, TX 00031 | Modified Fire Resistive | Cold Storage | 1941 | 1 | Partial | 28,040,000 | 25,472,000 | 7,484,000 | 60,996,000
2 | 4346 Sample Lane, Demo Falls, MN 00054 | ISO 2 - Joisted Masonry | Cold Storage | 1932 | 1 |  | 34,546,000 | 23,709,000 | 4,018,000 | 62,273,000
3   | 91 Sample Lane, Notrealton, NC 00027          | Masonry                 | Cold Storage        | 2019 | 1    | Partial | 8,281,000   | 9,591,000   | 0          | 17,872,000 
4   | 5901 Specimen Place, Testville, TX 00030      | Masonry                 | Warehouse           | 1930 | 1    | Partial | 9,572,000   | 8,590,000   | 0          | 18,162,000 
5   | 9790 Specimen Place, Exampleport, WA 00086    | Modified Fire Resistive | Cold Storage        | 1976 |      | 100%    | 8,366,000   | 5,954,000   | 0          | 14,320,000 
6 | 3629 Dummy Terrace, Notrealton, NC 00052 | Non-Combustible | Distribution Center | 1983 | 1 | 100% | 13,424,000 | 18,131,000 | 446,000 | 32,001,000
7   | 2620 Sample Lane, Exampleport, WA 00058       | ISO 2 - Joisted Masonry | Cold Storage        | 1976 | 2    | 100%    | 61,279,000  | 48,233,000  | 18,093,000 | 127,605,000
8   | 4850 Stub Close, Synthfield, IL 00071         | Tilt-up Concrete        | Cold Storage        | 1999 | 1    | Partial | 11,728,000  | 7,326,000   | 2,847,000  | 21,901,000 
9 | 1440 Placeholder Avenue, Notrealton, NC 00049 | Tilt-up Concrete | Cold Storage | 2021 | 1 | 100% | 21,152,000 | 13,403,000 | 4,167,000 | 38,722,000
10  | 6370 Dummy Terrace, Synthfield, IL 00071      | ISO 2 - Joisted Masonry | Cold Storage        | 1944 | 1    | 100%    | 12,660,000  | 9,050,000   | 1,705,000  | 23,415,000 
11 | 6962 Example Street, Demo Falls, MN 00030 | Masonry | Cold Storage | 2021 | 1 | Partial | 7,866,000 | 8,417,000 | 1,450,000 | 17,733,000
12  | 6632 Stub Close, Exampleport, WA 00015        | Masonry Non-Combustible | Cold Storage        | 2008 | 1    | 100%    | 24,975,000  | 22,629,000  | 0          | 47,604,000 
13  | 8633 Placeholder Avenue, Synthfield, IL 00031 | ISO 6 - Fire Resistive  | Cold Storage        | 1961 | 1    | 100%    | 11,905,000  | 13,031,000  | 1,718,000  | 26,654,000 
14 | 3250 Trial Parkway, Notrealton, NC 00005 | ISO 3 - Non-Combustible | Cold Storage | 1957 | 2 | 100% | 52,173,000 | 66,503,000 | 19,489,000 | 138,165,000
15  | 4365 Example Street, Synthfield, IL 00098     | Masonry                 | Cold Storage        | 2000 | 2    | 100%    | 43,286,000  | 28,627,000  | 13,629,000 | 85,542,000 
 | TOTAL |  |  |  |  |  | 349,253,000 | 308,666,000 | 75,046,000 | 732,965,000

=== Document 3 of 4: Commercial Property loss run, 2026-07-09, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Quillfeather Cold Storage LLC
Policy: CPP7911330   Terms: 2021-09-01 to 2026-09-01
Valued as of: 2026-07-09

SUMMARY BY TERM
Term      | Claims | Paid     | Reserve  | Incurred
----------+--------+----------+----------+---------
2021-2022 | 1      | 2,165.00 | 0.00     | 2,165.00
2022-2023 | 0      | 0.00     | 0.00     | 0.00    
2023-2024 | 0      | 0.00     | 0.00     | 0.00    
2024-2025 | 0      | 0.00     | 0.00     | 0.00    
2025-2026 | 1      | 4,024.00 | 4,691.00 | 8,715.00

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                            | Status | Paid   | Reserve | Incurred
----------+-----------+--------------+----------------------------------------+--------+--------+---------+---------
PR-410452 | 2025-2026 | 2025-09-25   | Rooftop HVAC condensate line overflow  | OPEN   | $4,024 | $4,691  | $8,715  
PR-881671 | 2021-2022 | 2021-09-19   | Lightning strike - alarm panel damaged | CLOSED | $2,165 | $0      | $2,165  

Claims: 2   Total paid: 6,189.00   Total reserve: 4,691.00

=== Document 4 of 4: Prior coverage summary, 2026-07-14, broker ===
Line                | Carrier                            | Expiring term from | Limit           | Premium      
--------------------+------------------------------------+--------------------+-----------------+--------------
Commercial Auto     | Placeholder Casualty Insurance Co. | 2025-09-01         | $1,000,000 CSL  | $31,700.00   
Commercial Property | Placeholder Casualty Insurance Co. | 2025-09-01         | $733,000,000.00 | $1,654,200.00
Cyber               | Testbridge Specialty Insurance     | 2025-09-01         | $1,000,000      | $17,100.00
```

Gold: `{"insured_name": {"value": "Quillfeather Cold Storage LLC", "source_document": 1}, "broker_name": {"value": "Lanternhill Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-09-01", "source_document": 1}, "line_of_business": {"value": "Property, Cyber", "source_document": 1}, "requested_limit": {"value": "733000000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "8551 Mock Boulevard, Testville, TX 00031", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1941", "stories": "1", "sprinklered": "partial", "building_value": "28040000.00", "contents_value": "25472000.00", "business_income_value": "7484000.00", "source_document": 2}, {"location_number": "2", "address": "4346 Sample Lane, Demo Falls, MN 00054", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1932", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "34546000.00", "contents_value": "23709000.00", "business_income_value": "4018000.00", "source_document": 2}, {"location_number": "3", "address": "91 Sample Lane, Notrealton, NC 00027", "construction": "Masonry", "occupancy": "Cold Storage", "year_built": "2019", "stories": "1", "sprinklered": "partial", "building_value": "8281000.00", "contents_value": "9591000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "4", "address": "5901 Specimen Place, Testville, TX 00030", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "1930", "stories": "1", "sprinklered": "partial", "building_value": "9572000.00", "contents_value": "8590000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "5", "address": "9790 Specimen Place, Exampleport, WA 00086", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1976", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "8366000.00", "contents_value": "5954000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "6", "address": "3629 Dummy Terrace, Notrealton, NC 00052", "construction": "Non-Combustible", "occupancy": "Distribution Center", "year_built": "1983", "stories": "1", "sprinklered": "yes", "building_value": "13424000.00", "contents_value": "18131000.00", "business_income_value": "446000.00", "source_document": 2}, {"location_number": "7", "address": "2620 Sample Lane, Exampleport, WA 00058", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1976", "stories": "2", "sprinklered": "yes", "building_value": "61279000.00", "contents_value": "48233000.00", "business_income_value": "18093000.00", "source_document": 2}, {"location_number": "8", "address": "4850 Stub Close, Synthfield, IL 00071", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "1999", "stories": "1", "sprinklered": "partial", "building_value": "11728000.00", "contents_value": "7326000.00", "business_income_value": "2847000.00", "source_document": 2}, {"location_number": "9", "address": "1440 Placeholder Avenue, Notrealton, NC 00049", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "2021", "stories": "1", "sprinklered": "yes", "building_value": "21152000.00", "contents_value": "13403000.00", "business_income_value": "4167000.00", "source_document": 2}, {"location_number": "10", "address": "6370 Dummy Terrace, Synthfield, IL 00071", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1944", "stories": "1", "sprinklered": "yes", "building_value": "12660000.00", "contents_value": "9050000.00", "business_income_value": "1705000.00", "source_document": 2}, {"location_number": "11", "address": "6962 Example Street, Demo Falls, MN 00030", "construction": "Masonry", "occupancy": "Cold Storage", "year_built": "2021", "stories": "1", "sprinklered": "partial", "building_value": "7866000.00", "contents_value": "8417000.00", "business_income_value": "1450000.00", "source_document": 2}, {"location_number": "12", "address": "6632 Stub Close, Exampleport, WA 00015", "construction": "Masonry Non-Combustible", "occupancy": "Cold Storage", "year_built": "2008", "stories": "1", "sprinklered": "yes", "building_value": "24975000.00", "contents_value": "22629000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "13", "address": "8633 Placeholder Avenue, Synthfield, IL 00031", "construction": "ISO 6 - Fire Resistive", "occupancy": "Cold Storage", "year_built": "1961", "stories": "1", "sprinklered": "yes", "building_value": "11905000.00", "contents_value": "13031000.00", "business_income_value": "1718000.00", "source_document": 2}, {"location_number": "14", "address": "3250 Trial Parkway, Notrealton, NC 00005", "construction": "ISO 3 - Non-Combustible", "occupancy": "Cold Storage", "year_built": "1957", "stories": "2", "sprinklered": "yes", "building_value": "52173000.00", "contents_value": "66503000.00", "business_income_value": "19489000.00", "source_document": 2}, {"location_number": "15", "address": "4365 Example Street, Synthfield, IL 00098", "construction": "Masonry", "occupancy": "Cold Storage", "year_built": "2000", "stories": "2", "sprinklered": "yes", "building_value": "43286000.00", "contents_value": "28627000.00", "business_income_value": "13629000.00", "source_document": 2}], "losses": [{"date_of_loss": "2021-09-19", "cause": "Lightning strike - alarm panel damaged", "paid": "2165.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-09", "source_document": 3}, {"date_of_loss": "2025-09-25", "cause": "Rooftop HVAC condensate line overflow", "paid": "4024.00", "reserved": "4691.00", "status": "open", "valuation_date": "2026-07-09", "source_document": 3}], "totals": {"location_count": "15", "total_building": "349253000.00", "total_contents": "308666000.00", "total_business_income": "75046000.00", "total_insured_value": "732965000.00", "loss_count": "2", "total_paid": "6189.00", "total_reserved": "4691.00", "total_incurred": "10880.00"}, "consistency": []}`

## b-extract-r3train-0925 (kyc_loan, layout application_first, noise mixed_date_formats, ocr)

```text
=== Document 1 of 5: Application, 06/28/2026, Loan origination system ===
Application reference: LA-2026-304884
Application date: 26 Jun 2026
Product: Unsecured personal loan
Amount requested: $17,500.00
Purpose: Coding bootcamp tuition
Primary applicant 1
  Name: Ines Mockridge
  Date of birth: 25 Jan 1986
  Home address: 1255 Test Court
  City / State / ZIP: Placeholder Springs, CO 00033
  Phone: (719) 555-0155
  Employer: Ashgrove-Test Cabinetry
  Position: Project Estimator
  Stated annual income (gross): $66,000.00

Housing: Rent, monthly payment $1,378.60

Liabilities (monthly payments)
Creditor           | Type       | Balance | Monthly payment
-------------------+------------+---------+----------------
Notreal Store Card | Store card | 486.23  | 25.00          

Assets
  Checking and savings: $16,337.35
  Retirement accounts: $29,916.48

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 2 of 5: Passport scan, 2026-06-29, Customer upload portal ===
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-FATV34
Name: INES LEE MOCKRIDGE
DOB: 25 JAN 1986
Issued: 16 FEB 2018    Expires: 16 FEB 2028
[image of holdcr]  [signature]

=== Document 3 of 5: Pay stub, June 27, 2026, Customer upload portal ===
Ashgrove-Test Cabinetry Group
69 Corporate Drive, Placeholder Springs, CO
Employee: Ines Mockridge    Employee ID: E37498
Pay period: 2026-05-01 - 2026-05-31
Pay date: 2026-05-29    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 31.7314 | 5,500.00 | 27,500.00

Deductions         | Current
-------------------+--------
Federal income tax | 750.76 
Social Security    | 341.00 
Medicare           | 79.75  
State income tax   | 227.48 
401(k)             | 330.00 

Gross pay (current): $5,500.00
Net pay: $3,771.01    Paid by direct deposit
YTD gross: $27,500.00    YTD net: $18,855.05

=== Document 4 of 5: Earnings statement, 06/27/2026, Mobile app upload ===
Ashgrove-Test Cabinetry Group
69 Corporate Drive, Placeholder Springs, CO
Employee: Ines Mockridge    Employee ID: E37498
Pay period: 04/01/2026 - 04/30/2026
Pay date: 04/30/2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 31.7314 | 5,500.00 | 22,000.00

Deductions         | Current
-------------------+--------
Federal income tax | 750.76 
Social Security    | 341.00 
Medicare           | 79.75  
State income tax   | 227.48 
401(k)             | 330.00 

Gross pay (current): $5,500.00
Net pay: $3,771.01    Paid by direct deposit
YTD gross: $22,000.00    YTD net: $15,084.04

=== Document 5 of 5: Account statement, 2026-07-02, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Ines Mockridge
Checking account ****2323
Statement period: 04/11/2026 to 06/10/2026
Opening balance: $2,287.67

Date       | Description                                                    | Debit    | Credit   | Balance 
-----------+----------------------------------------------------------------+----------+----------+---------
04/13/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 44.80    |          | 2,242.87
04/13/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 172.25   |          | 2,070.62
04/15/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 103.67   |          | 1,966.95
04/17/2026 | DEBIT CARD PURCHASE BUILDRIGHT HOME CENTER PLACEHOLDER S CO    | 85.09    |          | 1,881.86
04/17/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 68.35    |          | 1,813.51
04/18/2026 | ATM WITHDRAWAL                                                 | 20.00    |          | 1,793.51
04/20/2026 | TRISTATE ELECTRIC AUTOPAY                                      | 217.08   |          | 1,576.43
04/20/2026 | DEBIT CARD PURCHASE ROADRUNNER FUEL PLACEHOLDER S CO           | 32.98    |          | 1,543.45
04/24/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 68.97    |          | 1,474.48
04/24/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 7.54     |          | 1,466.94
04/25/2026 | ATM WITHDRAWAL                                                 | 100.00   |          | 1,366.94
04/25/2026 | DEBIT CARD PURCHASE BUILDRIGHT HOME CENTER PLACEHOLDER S CO    | 95.68    |          | 1,271.26
04/25/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 94.10    |          | 1,177.16
04/26/2026 | DEBIT CARD PURCHASE BUILDRIGHT HOME CENTER PLACEHOLDER S CO    | 78.39    |          | 1,098.77
04/27/2026 | BEACON CELLULAR AUTOPAY                                        | 100.22   |          | 998.55  
04/27/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 32.66    |          | 965.89  
04/28/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 128.22   |          | 837.67  
04/29/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 53.44    |          | 784.23  
04/29/2026 | TRANSFER TO SAVINGS                                            | 340.00   |          | 444.23  
04/30/2026 | DIRECT DEP ASHGROVE-TEST CABINETRY                             |          | 3,771.01 | 4,215.24
05/01/2026 | RENT PMT MOCKFORD APARTMENTS                                   | 1,378.60 |          | 2,836.64
05/01/2026 | VIDEOHUB PREMIUM                                               | 22.99    |          | 2,813.65
05/07/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 29.71    |          | 2,783.94
05/07/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 212.69   |          | 2,571.25
05/11/2026 | NOTREAL STORE CARD PAYMENT                                     | 25.00    |          | 2,546.25
05/11/2026 | ATM WITHDRAWAL                                                 | 20.00    |          | 2,526.25
05/11/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 37.55    |          | 2,488.70
05/12/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 30.14    |          | 2,458.56
05/13/2026 | ATM WITHDRAWAL                                                 | 120.00   |          | 2,338.56
05/13/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 147.37   |          | 2,191.19
05/15/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 21.55    |          | 2,169.64
05/19/2026 | ATM WITHDRAWAL                                                 | 100.00   |          | 2,069.64
05/20/2026 | TRISTATE ELECTRIC AUTOPAY                                      | 175.41   |          | 1,894.23
05/23/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 73.65    |          | 1,820.58
05/26/2026 | BEACON CELLULAR AUTOPAY                                        | 100.22   |          | 1,720.36
05/26/2026 | DEBIT CARD PURCHASE PARKSIDE APOTHECARY PLACEHOLDER S CO       | 44.84    |          | 1,675.52
05/26/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 29.72    |          | 1,645.80
05/28/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 120.48   |          | 1,525.32
05/29/2026 | DIRECT DEP ASHGROVE-TEST CABINETRY                             |          | 3,771.01 | 5,296.33
05/30/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 7.36     |          | 5,288.97
06/01/2026 | RENT PMT MOCKFORD APARTMENTS                                   | 1,378.60 |          | 3,910.37
06/01/2026 | VIDEOHUB PREMIUM                                               | 22.99    |          | 3,887.38
06/04/2026 | DEBIT CARD PURCHASE PARKSIDE APOTHECARY PLACEHOLDER S CO       | 31.87    |          | 3,855.51
06/04/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 60.74    |          | 3,794.77
06/04/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 36.90    |          | 3,757.87
06/05/2026 | DEBIT CARD PURCHASE ROADRUNNER FUEL PLACEHOLDER S CO           | 27.87    |          | 3,730.00
06/06/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 13.57    |          | 3,716.43
06/06/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 13.37    |          | 3,703.06
06/07/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 128.83   |          | 3,574.23
06/07/2026 | DEBIT CARD PURCHASE TACO CORNER PLACEHOLDER S CO               | 13.60    |          | 3,560.63
06/08/2026 | DEBIT CARD PURCHASE SUNRISE SUPERMARKET #4419 PLACEHOLDER S CO | 137.53   |          | 3,423.10
06/09/2026 | NOTREAL STORE CARD PAYMENT                                     | 25.00    |          | 3,398.10
06/10/2026 | DEBIT CARD PURCHASE PIONEER PETROLEUM PLACEHOLDER S CO         | 71.05    |          | 3,327.05

Closing balance: $3,327.05
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "17500.00", "source_document": 1}, "loan_purpose": {"value": "education", "source_document": 1}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "INES LEE MOCKRIDGE", "source_document": 2}, "date_of_birth": {"value": "1986-01-25", "source_document": 1}, "id_document_type": {"value": "passport", "source_document": 2}, "id_document_number": {"value": "TEST-ID-FATV34", "source_document": 2}, "address_line1": {"value": "1255 Test Court", "source_document": 1}, "city": {"value": "Placeholder Springs", "source_document": 1}, "postcode_or_zip": {"value": "00033", "source_document": 1}, "employer": {"value": "Ashgrove-Test Cabinetry", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Ashgrove-Test Cabinetry", "amount": "66000.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Ashgrove-Test Cabinetry Group", "amount": "5500.00", "frequency": "monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Ashgrove-Test Cabinetry Group", "amount": "5500.00", "frequency": "monthly", "basis": "gross", "source_document": 4}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-06-26"}, {"source_document": 2, "type": "identity_document", "date": "2018-02-16"}, {"source_document": 3, "type": "pay_stub", "date": "2026-05-29"}, {"source_document": 4, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 5, "type": "bank_statement", "date": "2026-06-10"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3train-1276 (complaint, layout web_form, noise changed_request, correction, name_variant, tone)

```text
=== Document 1 of 4: Web form, May 21, 2026, Complaints web form ===
Online complaint form
Submitted: 05/21/2026 16:14
Name: Quin Exampleton
Email: quin28@example.net
Product: Premier Savings account
Describe your complaint: This is about my Premier Savings account with Exampleford Bank. My account number ends 3116. I first noticed the problem on May 12, 2026 when I tried to pay a bill. When I called on May 20, 2026, I was told there was nothing they could do. You closed my account without any warning and I cannot get to my money. A different person then told me someone would call me back the same day. I was promised a call back three times and nobody ever called. You reported my account as in default to the credit bureaus although it is up to date. As a result I had to spend my lunch breaks for a week on hold. I have better things to do than argue about this. I would like my account restored.

=== Document 2 of 4: Email, 05/30/2026, Complaints mailbox ===
From: Quin Exampleton <quin28@example.net>
To: complaints@exampleford.example.com
Date: May 30, 2026
Subject: Re: my complaint

I am writing again about my complaint of 05/21/2026. Sorry, I gave the wrong number before: my account number actually ends in 3161, not 3116. My salary is paid into this account. I am really stressed about this and it has kept me up at night.

Having thought about it, I have changed what I am asking for: rather than asking you to reopen my account, I now want my credit file corrected.

Kind regards,
Quin Exampleton
(509) 555-0134

=== Document 3 of 4: Call note, June 3, 2026, Call center system ===
CALL NOTE | outbound | agent: Wren Draftwell | caller: QUIN EXAMPLETON | 06/03/2026 16:22
- Outbound call to customer about the open complaint.
- Identity verified.
- Complaint logged under reference CMP-2026-486071.
- Advised that the customer relations team is reviewing the complaint.
- Talked the customer through the complaints process.

=== Document 4 of 4: Activity extract (internal), 06/04/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 03/20/2026 to 05/21/2026    Currency: USD
Printed: 06/04/2026 by complaints investigation

Date        Description                                              Amount     Balance
03/22/2026  Transfer from checking account                            196.48    3,221.42
04/03/2026  Transfer to checking account                              -41.68    3,179.74
04/04/2026  Transfer to checking account                             -279.06    2,900.68
04/06/2026  Transfer from checking account                             70.89    2,971.57
04/13/2026  Transfer to checking account                             -237.67    2,733.90
04/15/2026  Transfer from checking account                            564.07    3,297.97
04/15/2026  Transfer to checking account                             -305.34    2,992.63
04/16/2026  Interest paid                                              3.82    2,996.45
04/17/2026  Transfer to checking account                             -150.00    2,846.45
04/18/2026  Transfer from checking account                             85.42    2,931.87
04/18/2026  Transfer from checking account                             95.12    3,026.99
04/23/2026  Transfer to checking account                             -311.77    2,715.22
05/06/2026  Transfer to checking account                             -399.91    2,315.31
05/08/2026  Transfer from checking account                            241.17    2,556.48
05/16/2026  Interest paid                                              2.03    2,558.51

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Quin Exampleton", "source_document": 1}, "account_last4": {"value": "3161", "source_document": 2}, "product": {"value": "Premier Savings account", "source_document": 1}, "firm_reference": {"value": "CMP-2026-486071", "source_document": 3}, "desired_outcome": {"value": "correct_credit_report", "source_document": 2}, "issues": [{"issue": "account_closure", "evidence_quote": "You closed my account without any warning and I cannot get to my money.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "poor_service", "evidence_quote": "I was promised a call back three times and nobody ever called.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "credit_reporting_error", "evidence_quote": "You reported my account as in default to the credit bureaus although it is up to date.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-05-21", "channel": "web_form", "party": "customer", "source_document": 1}, {"date": "2026-05-30", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-06-03", "channel": "phone", "party": "firm", "source_document": 3}], "consistency": [{"field": "desired_outcome", "documents": [1, 2], "authoritative_document": 2, "rule": "latest_customer_statement_wins"}, {"field": "account_last4", "documents": [1, 2], "authoritative_document": 2, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-1069 (submission, layout classic, noise ocr, subtotal_rows, thousands)

```text
=== Document 1 of 4: Broker covering email, 14 Oct 2026, submissions inbox ===
From: Pia Demoworth <pdemoworth@ironbridgespecialty.example.com>
To: submissions@example.com
Date: 14 Oct 2026
Subject: New business submission - Nullberg Foods Holdings LLC - eff 1 Dec 2026

Hi Jory,

Please find attached our new business submission for Nullberg Foods Holdings LLC, which operates wholesale bakery and food distribution from 14 locations, including a bakery outlet store and a cold store.

Lines requested: Building and Contents
Proposed effective date: 1 Dec 2026
Requesting a loss limit of $215,300,000.00 per occurrence, all perils, with flood sublimited to $98,000,000.00 per occurrence and in the annual aggregate.
The commercial auto stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Locs 3, 7, 9, 12 and 14 are leased; the lease makes the insured responsible for insuring the building.
- Fire and intrusion alarms are monitored by a UL-listed central station.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
All loss runs attached are currently valued.

Thanks,
Pia Demoworth
Ironbridge Specialty Brokers
(808) 555-0167

=== Document 2 of 4: Schedule of values, 14 Oct 2026, email attachment ===
STATEMENT OF VALUES - Nullberg Foods Holdings LLC
Values in USD 000s (thousands)

Loc # | Street Address                                         | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building | Contents | Business Income | Total TIV
------+--------------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+----------+----------+-----------------+----------
1     | 1277 Fixture Way, Placeholder Springs, CO 00058        | Masonry                 | Food Processing     | 1986       | 1       | Partial     | 19,305   | 21,633   | 5,082           | 46,020   
2     | 4408 Stub Close, Placeholder Springs, CO 00016         | Masonry                 | Food Processing     | 1973       | 1       | None        | 7,632    | 9,734    | 2,816           | 20,182   
3     | 7040 Trial Parkway, Placeholder Springs, CO 00019      | Fire Resistive          | Food Processing     | 1944       | 1       | Full        | 17,885   | 15,281   | 6,395           | 39,561   
4     | 2914 Test Court, Placeholder Springs, CO 00047         | Modified Fire Resistive | Food Processing     | 1932       |         | Full        | 21,154   | 21,530   | 6,905           | 49,589   
5     | 6937 Stub Close, Placeholder Springs, CO 00058         | Fire Resistive          | Food Processing     | 2013       | 1       | Full        | 7,995    | 4,426    | 1,043           | 13,464   
6     | 7203 Mock Boulevard, Placeholder Springs, CO 00083     | Metal Building          | Food Processing     |            | 1       | Full        | 6,024    | 4,671    | 1,527           | 12,222   
7     | 7969 Test Court, Placeholder Springs, CO 00007         | Metal Building          | Food Processing     | 1971       | 2       | Full        | 27,028   | 35,608   | 5,319           | 67,955   
8     | 4016 Placeholder Avenue, Placeholder Springs, CO 00076 | Fire Resistive          | Distribution Center | 1971       | 1       | Partial     | 9,241    | 5,076    | 3,607           | 17,924   
9     | 881 Test Court, Placeholder Springs, CO 00094          | Joisted Masonry         | Distribution Center | 2005       | 2       | Partial     | 58,019   | 25,744   | 8,798           | 92,561   
10    | 720 Trial Parkway, Placeholder Springs, CO 00091       | Joisted Masonry         | Retail Store        | 1994       | 1       | None        | 1,196    | 645      | 91              | 1,932    
11    | 3798 Dummy Terrace, Placeholder Springs, CO 00083      | ISO 2 - Joisted Masonry | Food Processing     | 1974       | 1       | Full        | 11,443   | 8,716    | 1,845           | 22,004   
12    | 8857 Demo Drive, Placeholder Springs, CO 00006         | Masonry                 | Food Processing     | 2015       | 1       | Full        | 21,836   | 28,346   | 8,035           | 58,217   
13    | 7966 Trial Parkway, Placeholder Springs, CO 00098      | Metal Building          | Distribution Center | 1972       | 1       | Partial     | 10,619   | 15,582   | 4,216           | 30,417   
14    | 9174 Sample Lane, Placeholder Springs, CO 00074        | Metal Building          | Cold Storage        | 1994       | 1       | Full        | 6,234    | 8,837    | 0               | 15,071   
      | Subtotal CO (14 locations)                             |                         |                     |            |         |             | 225,611  | 205,829  | 55,679          | 487,119  
      | TOTAL                                                  |                         |                     |            |         |             | 225,611  | 205,829  | 55,679          | 487,119

=== Document 3 of 4: Commercial Property loss run, 29 Sep 2026, Example Mutual Insurance Co. ===
Example Mutua.l Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Nullberg Foods Holdings LLC
Policy: CPP8397420   Terms: 1 Dec 2021 to 1 Dec 2026
Valued as of: 29 Sep 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   `| Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 1      | 13,084.00  | 0.00      | 13,084.00 
2022-2023 | 2      | 126,554.00 | 0.00      | 126,554.00
2023-2024 | 4      | 479,602.45 | 25,063.00 | 504,665.45
2024-2025 | 1      | 159,474.04 | 0.00      | 159,474.04
2025-2026 | 1      | 26,679.24  | 0.00      | 26,679.24 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                              | Status   | Paid       | Reserve   | Incurred  
---------+-----------+--------------+-------------------------------------'-----+----------+------------+-----------+-----------
PR354653 | 2022-2023 | 5 Dec 2022   | Roof damage from snow load               | Closed   | 115,544.00 | 0.00      | 115,544.00
PR356259 | 2023-2024 | 27 May 2024  | Hailstorm - skylights broken             | Reopened | 25,626.00  | 25,063.00 | 50,689.00 
PR376110 | 2023-2024 | 8 Mar 2024   | Arson - fire set at rear door overnight  | Closed   | 289,510.00 | 0.00      | 289,510.00
PR402201 | 2025-2026 | 11 Jul 2026  | Grid outage after storm, lost production | Closed   | 26,679.24  | 0.00      | 26,679.24 
PR429269 | 2021-2022 | 29 Apr 2022  | Off-premises power outage, income loss   | Closed   | 13,084.00  | 0.00      | 13,084.00 
PR513383 | 2024-2025 | 23 Dec 2024  | Sewer line backup into restrooms         | Closed   | 159,474.04  | 0.00      | 159,474.04
PR529350 | 2023-2024 | 6 Jun 2024   | Toilet supply line failed overnight      | Closed   | 12,424.13  | 0.00      | 12,424.13 
PR745356 | 2022-2023 | 7 Feb 2023   | Sprinkler branch line froze and split    | Closed   | 11,010.00  | 0.00      | 11,010.00 
PR954336 | 2023-2024 | 13 Nov 2024  | Broken fitting on domestic water line    | Closed   | 152,042.32 | 0.00      | 152,042.32

Claims: 9   Total paid: 805,393.73   Total reserve: 25,063.00

=== Document 4 of 4: Prior coverage summary, 14 Oct 2026, broker ===
Line                | Carrier                        | Expiring term from | Limit           | Premium    
--------------------+--------------------------------+--------------------+-----------------+------------
Commercial Auto     | Testbridge Specialty Insurance | 1 Dec 2025         | $1,000,000 CSL  | $108,200.00
Commercial Property | Example Mutual Insurance Co.   | 1 Dec 2025         | $487,100,000.00 | $824,400.00
```

Gold: `{"insured_name": {"value": "Nullberg Foods Holdings LLC", "source_document": 1}, "broker_name": {"value": "Ironbridge Specialty Brokers", "source_document": 1}, "effective_date": {"value": "2026-12-01", "source_document": 1}, "line_of_business": {"value": "Building and Contents", "source_document": 1}, "requested_limit": {"value": "215300000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "1277 Fixture Way, Placeholder Springs, CO 00058", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "1986", "stories": "1", "sprinklered": "partial", "building_value": "19305000.00", "contents_value": "21633000.00", "business_income_value": "5082000.00", "source_document": 2}, {"location_number": "2", "address": "4408 Stub Close, Placeholder Springs, CO 00016", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "1973", "stories": "1", "sprinklered": "no", "building_value": "7632000.00", "contents_value": "9734000.00", "business_income_value": "2816000.00", "source_document": 2}, {"location_number": "3", "address": "7040 Trial Parkway, Placeholder Springs, CO 00019", "construction": "Fire Resistive", "occupancy": "Food Processing", "year_built": "1944", "stories": "1", "sprinklered": "yes", "building_value": "17885000.00", "contents_value": "15281000.00", "business_income_value": "6395000.00", "source_document": 2}, {"location_number": "4", "address": "2914 Test Court, Placeholder Springs, CO 00047", "construction": "Modified Fire Resistive", "occupancy": "Food Processing", "year_built": "1932", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "21154000.00", "contents_value": "21530000.00", "business_income_value": "6905000.00", "source_document": 2}, {"location_number": "5", "address": "6937 Stub Close, Placeholder Springs, CO 00058", "construction": "Fire Resistive", "occupancy": "Food Processing", "year_built": "2013", "stories": "1", "sprinklered": "yes", "building_value": "7995000.00", "contents_value": "4426000.00", "business_income_value": "1043000.00", "source_document": 2}, {"location_number": "6", "address": "7203 Mock Boulevard, Placeholder Springs, CO 00083", "construction": "Metal Building", "occupancy": "Food Processing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "6024000.00", "contents_value": "4671000.00", "business_income_value": "1527000.00", "source_document": 2}, {"location_number": "7", "address": "7969 Test Court, Placeholder Springs, CO 00007", "construction": "Metal Building", "occupancy": "Food Processing", "year_built": "1971", "stories": "2", "sprinklered": "yes", "building_value": "27028000.00", "contents_value": "35608000.00", "business_income_value": "5319000.00", "source_document": 2}, {"location_number": "8", "address": "4016 Placeholder Avenue, Placeholder Springs, CO 00076", "construction": "Fire Resistive", "occupancy": "Distribution Center", "year_built": "1971", "stories": "1", "sprinklered": "partial", "building_value": "9241000.00", "contents_value": "5076000.00", "business_income_value": "3607000.00", "source_document": 2}, {"location_number": "9", "address": "881 Test Court, Placeholder Springs, CO 00094", "construction": "Joisted Masonry", "occupancy": "Distribution Center", "year_built": "2005", "stories": "2", "sprinklered": "partial", "building_value": "58019000.00", "contents_value": "25744000.00", "business_income_value": "8798000.00", "source_document": 2}, {"location_number": "10", "address": "720 Trial Parkway, Placeholder Springs, CO 00091", "construction": "Joisted Masonry", "occupancy": "Retail Store", "year_built": "1994", "stories": "1", "sprinklered": "no", "building_value": "1196000.00", "contents_value": "645000.00", "business_income_value": "91000.00", "source_document": 2}, {"location_number": "11", "address": "3798 Dummy Terrace, Placeholder Springs, CO 00083", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Food Processing", "year_built": "1974", "stories": "1", "sprinklered": "yes", "building_value": "11443000.00", "contents_value": "8716000.00", "business_income_value": "1845000.00", "source_document": 2}, {"location_number": "12", "address": "8857 Demo Drive, Placeholder Springs, CO 00006", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "2015", "stories": "1", "sprinklered": "yes", "building_value": "21836000.00", "contents_value": "28346000.00", "business_income_value": "8035000.00", "source_document": 2}, {"location_number": "13", "address": "7966 Trial Parkway, Placeholder Springs, CO 00098", "construction": "Metal Building", "occupancy": "Distribution Center", "year_built": "1972", "stories": "1", "sprinklered": "partial", "building_value": "10619000.00", "contents_value": "15582000.00", "business_income_value": "4216000.00", "source_document": 2}, {"location_number": "14", "address": "9174 Sample Lane, Placeholder Springs, CO 00074", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "1994", "stories": "1", "sprinklered": "yes", "building_value": "6234000.00", "contents_value": "8837000.00", "business_income_value": "0.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-04-29", "cause": "Off-premises power outage, income loss", "paid": "13084.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2022-12-05", "cause": "Roof damage from snow load", "paid": "115544.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2023-02-07", "cause": "Sprinkler branch line froze and split", "paid": "11010.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2024-03-08", "cause": "Arson - fire set at rear door overnight", "paid": "289510.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2024-05-27", "cause": "Hailstorm - skylights broken", "paid": "25626.00", "reserved": "25063.00", "status": "reopened", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2024-06-06", "cause": "Toilet supply line failed overnight", "paid": "12424.13", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2024-11-13", "cause": "Broken fitting on domestic water line", "paid": "152042.32", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2024-12-23", "cause": "Sewer line backup into restrooms", "paid": "159474.04", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}, {"date_of_loss": "2026-07-11", "cause": "Grid outage after storm, lost production", "paid": "26679.24", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-29", "source_document": 3}], "totals": {"location_count": "14", "total_building": "225611000.00", "total_contents": "205829000.00", "total_business_income": "55679000.00", "total_insured_value": "487119000.00", "loss_count": "9", "total_paid": "805393.73", "total_reserved": "25063.00", "total_incurred": "830456.73"}, "consistency": []}`

## b-extract-r3train-1281 (complaint, layout email, noise tone)

```text
=== Document 1 of 4: Email, 10/27/2026, Complaints mailbox ===
From: Cleo Samplefield <cleo.samplefield@example.com>
To: complaints@exampleford.example.com
Date: October 27, 2026
Subject: Formal complaint

This is about my Everyday Checking account with Exampleford Bank. (account ending 3081) I first noticed the problem on September 27, 2026 when an application for credit was turned down.

My credit report now shows a late payment from you that never happened. As a result I had to spend a whole afternoon on the phone with you. I never authorized the $645.10 transaction to Quayside Electronics that appeared on 09/24/2026.

A collector phoned my workplace after I asked in writing not to be contacted there. The replacement card I was promised three weeks ago has still not been sent. You keep adding monthly account fees that I was told would be waived.

The answer I got was that there was nothing they could do. I have better things to do than argue about this. I want the wrong entry removed from my credit report.

Thanks,
Cleo Samplefield

=== Document 2 of 4: Letter (scanned), November 7, 2026, Post room ===
Cleo Samplefield
4073 Fixture Way
Exampleport, WA 00074

11/01/2026

Complaints Department
Exampleford Bank

Dear Sir or Madam,

I am writing again about my complaint of October 27, 2026. My contact details are the same as on your file. I would appreciate a proper answer this time rather than a standard letter.

Thank you,
Cleo Samplefield

=== Document 3 of 4: Email (outbound), November 2, 2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: cleo.samplefield@example.com
Date: 11/02/2026
Subject: Your complaint

Dear Ms. Samplefield,

Thank you for contacting us on October 27, 2026 about your complaint. We have logged your complaint under reference CMP-2026-668680.

A member of our customer relations team, Rhea Proxley, is now handling your complaint. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. You can call us on (808) 555-0188 between 8am and 8pm, Monday to Saturday.

If anything changes in the meantime, please tell us.

Yours sincerely,
Rhea Proxley
Customer Relations
Exampleford Bank

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Activity extract (internal), 11/02/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 08/31/2026 to 10/27/2026    Currency: USD
Printed: 11/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
09/01/2026  Card purchase Lakeview Grocery Exampleport WA            -80.60    1,927.36
09/03/2026  Salary - Westbrook Logistics payroll                   2,584.71    4,512.07
09/04/2026  Card purchase Harbor Fresh Market Exampleport WA        -158.49    4,353.58
09/10/2026  Card purchase Corner Pharmacy Exampleport WA             -43.94    4,309.64
09/11/2026  ACH Rent - Oakridge Apartments                        -2,028.03    2,281.61
09/12/2026  Card purchase Brookside Pet Food Exampleport WA          -17.33    2,264.28
09/14/2026  ACH Bluewater Utilities                                 -142.31    2,121.97
09/17/2026  Card purchase Ridgeway Fuel Exampleport WA               -52.73    2,069.24
09/19/2026  Card purchase Lakeview Grocery Exampleport WA            -45.17    2,024.07
09/22/2026  Card purchase Harbor Fresh Market Exampleport WA        -139.66    1,884.41
09/22/2026  Card purchase Ridgeway Fuel Exampleport WA               -44.03    1,840.38
09/24/2026  Card purchase Quayside Electronics                      -645.10    1,195.28
09/26/2026  Card purchase Summit Hardware Exampleport WA            -134.03    1,061.25
09/29/2026  Card purchase Maple Street Diner Exampleport WA          -51.17    1,010.08
09/30/2026  Card purchase Lakeview Grocery Exampleport WA           -121.99      888.09
10/01/2026  Card purchase Ridgeway Fuel Exampleport WA               -68.07      820.02
10/01/2026  Salary - Westbrook Logistics payroll                   2,584.71    3,404.73
10/10/2026  Card purchase Summit Hardware Exampleport WA             -20.28    3,384.45
10/12/2026  Card purchase Elm Avenue Bakery Exampleport WA           -13.35    3,371.10
10/12/2026  ACH Rent - Oakridge Apartments                        -2,028.03    1,343.07
10/14/2026  Card purchase Summit Hardware Exampleport WA            -118.27    1,224.80
10/14/2026  ACH Bluewater Utilities                                 -142.31    1,082.49
10/19/2026  Card purchase Brookside Pet Food Exampleport WA          -32.54    1,049.95
10/20/2026  Card purchase Lakeview Grocery Exampleport WA            -55.48      994.47

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Cleo Samplefield", "source_document": 1}, "account_last4": {"value": "3081", "source_document": 1}, "product": {"value": "Everyday Checking account", "source_document": 1}, "firm_reference": {"value": "CMP-2026-668680", "source_document": 3}, "desired_outcome": {"value": "correct_credit_report", "source_document": 1}, "issues": [{"issue": "credit_reporting_error", "evidence_quote": "My credit report now shows a late payment from you that never happened.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "unauthorized_transaction", "evidence_quote": "I never authorized the $645.10 transaction to Quayside Electronics that appeared on 09/24/2026.", "amount": "645.10", "amount_source_document": 1, "source_document": 1}, {"issue": "collection_contact", "evidence_quote": "A collector phoned my workplace after I asked in writing not to be contacted there.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "servicing_delay", "evidence_quote": "The replacement card I was promised three weeks ago has still not been sent.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "fees_charged", "evidence_quote": "You keep adding monthly account fees that I was told would be waived.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-10-27", "channel": "email", "party": "customer", "source_document": 1}, {"date": "2026-11-01", "channel": "letter", "party": "customer", "source_document": 2}, {"date": "2026-11-02", "channel": "email", "party": "firm", "source_document": 3}], "consistency": []}`

## b-extract-r3train-1962 (submission, layout abbrev, noise correction)

```text
=== Document 1 of 5: Broker covering email, 17 Aug 2026, submissions inbox ===
From: Bea Pseudon <bpseudon@bluefield.example.com>
To: submissions@example.com
Date: 17 Aug 2026
Subject: New business submission - Mockford Cold Storage Corp.

Hi Kit,

Please find attached our new business submission for Mockford Cold Storage Corp., which operates temperature-controlled storage from 10 locations, including a distribution center and a central warehouse.

Lines requested: Building and Contents / Commercial General Liability / Commercial Umbrella
Effective date: to be confirmed with the insured.
Requesting a loss limit of $159,800,000.00 per occurrence, all perils combined; flood subject to a sublimit of $22,000,000.00 per occurrence and annual aggregate.
The workers compensation stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- General liability: annual gross sales $210,300,000.00; 10 premises.
- Umbrella: over the general liability and employers liability; follow form.

Risk details:
- Floors are inspected and logged every two hours during opening hours.
- The incumbent's loss control visit in January 2025 made 1 recommendations; all are complied with.
- Central station fire and burglar alarms at all locations.
- Roofs replaced at Loc 4 in the last 5 years.

Attachments: Schedule of values; Commercial Property loss run; General Liability loss run.
We would like terms three weeks before the effective date if possible.

Thanks,
Bea Pseudon
Bluefield Brokerage Group
(415) 555-0177

=== Document 2 of 5: Schedule of values, 17 Aug 2026, email attachment ===
STATEMENT OF VALUES - Mockford Cold Storage Corp.
Values in USD

Loc | Address                                                | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE      | TIV        
----+--------------------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+------------+------------
1   | 4229 Mock Boulevard, Placeholder Springs, CO 00089     | ISO 3 - Non-Combustible | Cold Storage        | 1982 | 1    | 100%    | 13,686,000  | 12,835,000  | 4,662,000  | 31,183,000 
2   | 6523 Placeholder Avenue, Placeholder Springs, CO 00092 | Masonry Non-Combustible | Distribution Center | 2006 | 1    | None    | 11,206,000  | 7,075,000   | 700,000    | 18,981,000 
3   | 145 Mock Boulevard, Placeholder Springs, CO 00033      | Modified Fire Resistive | Cold Storage        | 1978 | 1    | 100%    | 33,877,000  | 33,012,000  | 12,771,000 | 79,660,000 
4   | 2077 Placeholder Avenue, Placeholder Springs, CO 00053 | Modified Fire Resistive | Cold Storage        |      | 1    | 100%    | 14,543,000  | 12,493,000  | 3,981,000  | 31,017,000 
5   | 2949 Example Street, Placeholder Springs, CO 00094     | Fire Resistive          | Cold Storage        | 2002 | 1    | Partial | 21,281,000  | 22,326,000  | 5,389,000  | 48,996,000 
6   | 55 Dummy Terrace, Placeholder Springs, CO 00099        | Metal Building          | Warehouse           |      | 1    | 100%    | 2,923,000   | 2,843,000   | 150,000    | 5,916,000  
7   | 7500 Specimen Place, Placeholder Springs, CO 00068     | Fire Resistive          | Cold Storage        | 1993 | 1    | 100%    | 11,279,000  | 10,048,000  | 2,895,000  | 24,222,000 
8   | 2259 Sample Lane, Placeholder Springs, CO 00072        | Joisted Masonry         | Cold Storage        | 1946 | 1    | Full    | 28,359,000  | 41,788,000  | 5,220,000  | 75,367,000 
9   | 8395 Stub Close, Placeholder Springs, CO 00051         | Modified Fire Resistive | Cold Storage        | 1932 | 1    | Unk     | 21,371,000  | 18,631,000  | 7,859,000  | 47,861,000 
10  | 5535 Trial Parkway, Placeholder Springs, CO 00074      | ISO 3 - Non-Combustible | Cold Storage        | 2008 | 1    | Full    | 16,024,000  | 9,753,000   | 0          | 25,777,000 
    | TOTAL                                                  |                         |                     |      |      |         | 174,549,000 | 170,804,000 | 43,627,000 | 388,980,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Property loss run, 21 Jul 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Mockford Cold Storage Corp.
Policy: CPP8922684   Terms: 1 Oct 2022 to 1 Oct 2026
Valued as of: 21 Jul 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2022-2023 | 4      | 220,896.30 | 0.00     | 220,896.30
2023-2024 | 4      | 262,786.40 | 0.00     | 262,786.40
2024-2025 | 1      | 10,727.00  | 0.00     | 10,727.00 
2025-2026 | 3      | 36,878.77  | 9,080.43 | 45,959.20 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                           | Status | Paid       | Reserve  | Incurred  
---------+-----------+--------------+---------------------------------------+--------+------------+----------+-----------
PR103181 | 2023-2024 | 3 Apr 2024   | Utility outage - closed two days      | CLOSED | 1,418.92   | 0.00     | 1,418.92  
PR166604 | 2022-2023 | 9 Feb 2023   | Roof leak - water damage to inventory | CLOSED | 8,487.00   | 0.00     | 8,487.00  
PR217044 | 2024-2025 | 18 Mar 2025  | Floor drain backup                    | CLOSED | 10,727.00  | 0.00     | 10,727.00 
PR243441 | 2022-2023 | 24 Jan 2023  | Wind damage to roof                   | CLOSED | 90,557.00  | 0.00     | 90,557.00 
PR594940 | 2023-2024 | 18 Apr 2024  | Cooking fire in break room            | CLOSED | 26,546.00  | 0.00     | 26,546.00 
PR742798 | 2023-2024 | 1 Feb 2024   | Gutters and canopy torn down by ice   | CLOSED | 169,092.26 | 0.00     | 169,092.26
PR754668 | 2022-2023 | 22 May 2023  | Lightning damaged fire alarm panel    | CLOSED | 6,911.30   | 0.00     | 6,911.30  
PR757402 | 2025-2026 | 17 Feb 2026  | Pipe burst in restroom                | OPEN   | 3,789.80   | 4,252.84 | 8,042.64  
PR824259 | 2023-2024 | 7 May 2024   | Forklift struck interior wall         | CLOSED | 65,729.22  | 0.00     | 65,729.22 
PR901006 | 2022-2023 | 29 Apr 2023  | Freezer compressor failed, spoilage   | CLOSED | 114,941.00 | 0.00     | 114,941.00
PR949599 | 2025-2026 | 4 Jun 2026   | Semi trailer struck dock door frame   | CLOSED | 27,761.26  | 0.00     | 27,761.26 
PR953193 | 2025-2026 | 24 Apr 2026  | Rooftop HVAC condensate line overflow | OPEN   | 5,327.71   | 4,827.59 | 10,155.30 

Claims: 12   Total paid: 531,288.47   Total reserve: 9,080.43

=== Document 4 of 5: General Liability loss run, 21 Jul 2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Mockford Cold Storage Corp.
Policy: GLP6877038   Terms: 1 Oct 2022 to 1 Oct 2026
Valued as of: 21 Jul 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2022-2023 | 0      | 0.00      | 0.00    | 0.00     
2023-2024 | 0      | 0.00      | 0.00    | 0.00     
2024-2025 | 1      | 67,443.35 | 0.00    | 67,443.35
2025-2026 | 0      | 0.00      | 0.00    | 0.00     

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                             | Status | Paid      | Reserve | Incurred 
---------+-----------+--------------+-----------------------------------------+--------+-----------+---------+----------
GL448791 | 2024-2025 | 19 Oct 2024  | Delivery driver slipped on loading dock | Closed | 67,443.35 | 0.00    | 67,443.35

Claims: 1   Total paid: 67,443.35   Total reserve: 0.00

=== Document 5 of 5: Broker follow-up email, 20 Aug 2026, submissions inbox ===
From: Bea Pseudon <bpseudon@bluefield.example.com>
To: submissions@example.com
Date: 20 Aug 2026
Subject: RE: New business submission - Mockford Cold Storage Corp.

Hi Kit,

Sorry, one figure in the SOV was wrong: the business income value for location 6 (55 Dummy Terrace, Placeholder Springs, CO 00099) should read $96,000.00, not $150,000.00. We picked up last year's figure by mistake.

All other values are as sent.

Bea Pseudon
Bluefield Brokerage Group
```

Gold: `{"insured_name": {"value": "Mockford Cold Storage Corp.", "source_document": 1}, "broker_name": {"value": "Bluefield Brokerage Group", "source_document": 1}, "effective_date": {"value": "UNKNOWN", "source_document": null}, "line_of_business": {"value": "Building and Contents / Commercial General Liability / Commercial Umbrella", "source_document": 1}, "requested_limit": {"value": "159800000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "4229 Mock Boulevard, Placeholder Springs, CO 00089", "construction": "ISO 3 - Non-Combustible", "occupancy": "Cold Storage", "year_built": "1982", "stories": "1", "sprinklered": "yes", "building_value": "13686000.00", "contents_value": "12835000.00", "business_income_value": "4662000.00", "source_document": 2}, {"location_number": "2", "address": "6523 Placeholder Avenue, Placeholder Springs, CO 00092", "construction": "Masonry Non-Combustible", "occupancy": "Distribution Center", "year_built": "2006", "stories": "1", "sprinklered": "no", "building_value": "11206000.00", "contents_value": "7075000.00", "business_income_value": "700000.00", "source_document": 2}, {"location_number": "3", "address": "145 Mock Boulevard, Placeholder Springs, CO 00033", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1978", "stories": "1", "sprinklered": "yes", "building_value": "33877000.00", "contents_value": "33012000.00", "business_income_value": "12771000.00", "source_document": 2}, {"location_number": "4", "address": "2077 Placeholder Avenue, Placeholder Springs, CO 00053", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "14543000.00", "contents_value": "12493000.00", "business_income_value": "3981000.00", "source_document": 2}, {"location_number": "5", "address": "2949 Example Street, Placeholder Springs, CO 00094", "construction": "Fire Resistive", "occupancy": "Cold Storage", "year_built": "2002", "stories": "1", "sprinklered": "partial", "building_value": "21281000.00", "contents_value": "22326000.00", "business_income_value": "5389000.00", "source_document": 2}, {"location_number": "6", "address": "55 Dummy Terrace, Placeholder Springs, CO 00099", "construction": "Metal Building", "occupancy": "Warehouse", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "2923000.00", "contents_value": "2843000.00", "business_income_value": "96000.00", "source_document": 2}, {"location_number": "7", "address": "7500 Specimen Place, Placeholder Springs, CO 00068", "construction": "Fire Resistive", "occupancy": "Cold Storage", "year_built": "1993", "stories": "1", "sprinklered": "yes", "building_value": "11279000.00", "contents_value": "10048000.00", "business_income_value": "2895000.00", "source_document": 2}, {"location_number": "8", "address": "2259 Sample Lane, Placeholder Springs, CO 00072", "construction": "Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1946", "stories": "1", "sprinklered": "yes", "building_value": "28359000.00", "contents_value": "41788000.00", "business_income_value": "5220000.00", "source_document": 2}, {"location_number": "9", "address": "8395 Stub Close, Placeholder Springs, CO 00051", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1932", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "21371000.00", "contents_value": "18631000.00", "business_income_value": "7859000.00", "source_document": 2}, {"location_number": "10", "address": "5535 Trial Parkway, Placeholder Springs, CO 00074", "construction": "ISO 3 - Non-Combustible", "occupancy": "Cold Storage", "year_built": "2008", "stories": "1", "sprinklered": "yes", "building_value": "16024000.00", "contents_value": "9753000.00", "business_income_value": "0.00", "source_document": 2}], "losses": [{"date_of_loss": "2023-01-24", "cause": "Wind damage to roof", "paid": "90557.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2023-02-09", "cause": "Roof leak - water damage to inventory", "paid": "8487.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2023-04-29", "cause": "Freezer compressor failed, spoilage", "paid": "114941.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2023-05-22", "cause": "Lightning damaged fire alarm panel", "paid": "6911.30", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2024-02-01", "cause": "Gutters and canopy torn down by ice", "paid": "169092.26", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2024-04-03", "cause": "Utility outage - closed two days", "paid": "1418.92", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2024-04-18", "cause": "Cooking fire in break room", "paid": "26546.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2024-05-07", "cause": "Forklift struck interior wall", "paid": "65729.22", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2024-10-19", "cause": "Delivery driver slipped on loading dock", "paid": "67443.35", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 4}, {"date_of_loss": "2025-03-18", "cause": "Floor drain backup", "paid": "10727.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2026-02-17", "cause": "Pipe burst in restroom", "paid": "3789.80", "reserved": "4252.84", "status": "open", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2026-04-24", "cause": "Rooftop HVAC condensate line overflow", "paid": "5327.71", "reserved": "4827.59", "status": "open", "valuation_date": "2026-07-21", "source_document": 3}, {"date_of_loss": "2026-06-04", "cause": "Semi trailer struck dock door frame", "paid": "27761.26", "reserved": "0.00", "status": "closed", "valuation_date": "2026-07-21", "source_document": 3}], "totals": {"location_count": "10", "total_building": "174549000.00", "total_contents": "170804000.00", "total_business_income": "43573000.00", "total_insured_value": "388926000.00", "loss_count": "13", "total_paid": "598731.82", "total_reserved": "9080.43", "total_incurred": "607812.25"}, "consistency": [{"field": "locations[5].business_income_value", "documents": [2, 5], "authoritative_document": 5, "rule": "latest_correction_wins"}]}`

## b-extract-r3train-0594 (fnol, layout web_form, noise mixed_date_formats, quoted_thread)

```text
=== Document 1 of 3: Web claim form, September 2, 2026, Customer portal ===
FIRST NOTICE OF LOSS - ONLINE FORM
Submitted September 2, 2026 18:01
Policy number: HO-7369814
Policyholder name: Dana Nullberg
Date of loss: 2026-08-30
Time of loss: 3:25 pm
Where did it happen: 8863 Test Court, Stubbsville, GA 00001
What happened (short description): the back door kicked in and laptops taken
Was anyone injured: No injuries
Estimated damage: Don't know
Best phone number: (404) 555-0122
Preferred contact time: Any time
Property or vehicle details: Rented house; renters policy covers contents only.
Additional details: We have had the locks changed as a precaution.

=== Document 2 of 3: Claim acknowledgement, 2026-09-03, Claims system ===
Dear Dana Nullberg,

Thank you for reporting your loss. We have opened claim C265097839 under policy HO-7369814. Your claim is assigned to Rhea Demoworth, who will contact you within one business day. You can reach your adjuster directly on (404) 555-0131.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Claims Service Team

=== Document 3 of 3: Email from insured, September 4, 2026, Claims mailbox ===
From: dana20@example.net
To: claims@example.com
Date: September 4, 2026
Subject: More information

Hi there,

Just a quick update on my claim.

The repair estimate I got from a contractor is about $11,000.

We have had the locks changed and kept the receipt.

Do I need to get a second quote?

Regards,
Dana Nullberg

> On 09/03/2026, Claims Service Team wrote:
> Thank you for reporting your loss. We have opened claim C265097839.
> Your adjuster is Rhea Demoworth.
```

Gold: `{"policy_number": {"value": "HO-7369814", "source_document": 1}, "claim_number": {"value": "C265097839", "source_document": 2}, "insured_name": {"value": "Dana Nullberg", "source_document": 1}, "date_of_loss": {"value": "2026-08-30", "source_document": 1}, "time_of_loss": {"value": "15:25", "source_document": 1}, "loss_location": {"value": "8863 Test Court, Stubbsville, GA 00001", "source_document": 1}, "loss_description": {"value": "the back door kicked in and laptops taken", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "11000.00", "source_document": 3}, "contact_phone": {"value": "(404) 555-0122", "source_document": 1}, "consistency": []}`
