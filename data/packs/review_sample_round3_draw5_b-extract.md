# Review sample, round 3 (generator 1.4.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 5. Verdicts are in data/REVIEW.md.

## b-extract-r3train-1071 (kyc_loan, layout cover_first, noise name_variant, ocr, stale_document)

```text
=== Document 1 of 6: Cover note, December 30, 2026, Loan origination system ===
To: Underwriting queue
From: Farah Stubbington, loan officer

Attached is the application package for J. Ashgrove-Test.
Customer asked for a quick turnaround.

=== Document 2 of 6: Application summary, 12/23/2026, Loan origination system ===
Application reference: LA-2026-832252
Application date: 2026-12-22
Product: Unsecured personal loan
Amount requested: $45,100.00
Purpose: Fertility treatment costs
Primary applicant 1
  Name: J. Ashgrove-Test
  Date of birth: 1989-11-02
  Home address: 5648 Example Street
  City / State / ZIP: Sampleton, OH 00061
  Phone: (512) 555-0188
  Employer: Mockridge Print Works Co.
  Position: Press Operator
  Stated annual income (gross): $49,800.00

Housing: Rent, monthly payment $749.18

Liabilities (monthly payments)
Creditor    | Type        | Balance  | Monthly payment
------------+-------------+----------+----------------
Dummer Bank | Credit card | 8,202.94 | 248.91         

Assets
  Checking and savings: $17,286.89
  Retirement accounts: $90,704.07

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 3 of 6: State ID scan, 12/25/2026, Branch scan ===
STATE OF OH  IDENTIFICATION CARD
ID NO: TEST-ID-7W576K
Name: JORY ASHGROVE-TEST
DOB: 11/02/1989
ADDRESS: 5648 EXAMPLE STREET, SAMPLETON OH 00061
CLASS: ID  SEX: X  HGT:  5-09
Issued: 08/12/2024    Expires: 08/12/2032
[image of holder]  [signature']

=== Document 4 of 6: Pay stub, 2026-12-28, Customer upload portal ===
Mockridge Print Works Co.
734 Commerce Way, Sampleton, OH
Employee: Jory Ashgrove-Test    Employee ID: E45542
Pay period: 2026-11-01 - 2026-11-30
Pay date: 2026-11-30    Pay frequency: MONTHLY

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 |       | 4,150.00 | 45,650.00
Overtime | 4.25   | 35.91 | 152.62   | 152.62   

Deductions         | Current
-------------------+--------
Federal income tax | 462.86 
Social Security    | 266.76 
Medicare           | 62.39  
State income tax   | 157.69 
401(k)             | 215.13 

Gross pay (current): $4,302.62
Net pay: $3,137.79    Paid by direct deposit
YTD gross: $45,802.62    YTD net: $33,402.69

=== Document 5 of 6: Earnings statement, 12/27/2026, Secure message attachment ===
Mockridge Print Works Co.
734 Commerce Way, Sampleton, OH
Employee: Jory Ashgrove-Test    Employee ID: E45542
Pay period: 2026-04-01 - 2026-04-30
Pay date: 2026-04-30    Pay frequency: MONTHLY

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 4,150.00 | 16,`600.00

Deductions         | Current
-------------------+--------
Federal income tax | 446.44 
Social Security    | 257.30 
Medicare           | 60.18  
State income tax   | 1S2.09 
401(k)             | 207.50 

Gross pay (current): $4,150.00
Net pay: $3,026.49    Paid by direct depos'it
YTD gross: $16,600.00    YTD net: $12,105.96

=== Document 6 of 6: Bank statement extract, December 27, 2026, Email from broker ===
Example Community Bank (specimen)
Account holder(s): Jory Ashgrove-Test
Checking account ****9907
Statement period: 2026-09-17 to 2026-11-16
Opening balance: $2,773.35

Date       | Description                                 | Debit  | Credit   | Balance 
-----------+---------------------------------------------+--------+----------+---------
2026-09-18 | NEWSPAPER DIGITAL                           | 7.99   |          | 2,765.36
2026-09-18 | ATM WITHDRAWAL                              | 160.00 |          | 2,605.36
2026-09-18 | CAFE 977                                    | 27.67  |          | 2,577.69
2026-09-18 | GROCERY OUTLET #722                         | 210.65 |          | 2,367.04
2026-09-19 | FUEL STOP #187                              | 62.96  |          | 2,304.08
2026-09-19 | GROCERY OUTLET #892                         | 102.79 |          | 2,201.29
2026-09-22 | DUMMER BANK PAYMENT                         | 248.91 |          | 1,952.38
2026-09-22 | TRANSFER TO SAVINGS                         | 260.00 |          | 1,692.38
2026-09-26 | TRANSFER TO SAVINGS                         | 360.00 |          | 1,332.38
2026-09-27 | CAFE 852                                    | 43.92  |          | 1,288.46
2026-09-29 | CAFE 665                                    | 33.46  |          | 1,255.00
2026-09-30 | ACH CREDIT PAYROLL MOCKRIDGE PRINT WORKS CO |        | 3,026.49 | 4,281.49
2026-10-01 | RENT PMT NOTREAL REALTY                     | 749.18 |          | 3,532.31
2026-10-02 | CLOUDDRIVE STORAGE                          | 2.99   |          | 3,529.32
2026-10-12 | CELL PHONE AUTOPAY                          | 58.42  |          | 3,470.90
2026-10-15 | UTILITY CO AUTOPAY                          | 233.32 |          | 3,237.58
2026-10-15 | FUEL STOP #470                              | 33.48  |          | 3,204.10
2026-10-18 | NEWSPAPER DIGITAL                           | 7.99   |          | 3,196.11
2026-10-18 | FUEL STOP #951                              | 33.01  |          | 3,163.10
2026-10-20 | ATM WITHDRAWAL                              | 80.00  |          | 3,083.10
2026-10-21 | CAFE 817                                    | 6.87   |          | 3,076.23
2026-10-22 | DUMMER BANK PAYMENT                         | 248.91 |          | 2,827.32
2026-10-23 | CAFE 279                                    | 24.43  |          | 2,802.89
2026-10-24 | TRANSFER TO SAVINGS                         | 280.00 |          | 2,522.89
2026-10-28 | FUEL STOP #259                              | 32.06  |          | 2,490.83
2026-10-30 | ACH CREDIT PAYROLL MOCKRIDGE PRINT WORKS CO |        | 3,026.49 | 5,517.32
2026-10-31 | GROCERY OUTLET #815                         | 214.66 |          | 5,302.66
2026-11-01 | RENT PMT NOTREAL REALTY                     | 749.18 |          | 4,553.48
2026-11-02 | CLOUDDRIVE STORAGE                          | 2.99   |          | 4,550.49
2026-11-03 | FUEL STOP #937                              | 56.26  |          | 4,494.23
2026-11-05 | CAFE 124                                    | 17.62  |          | 4,476.61
2026-11-09 | FUEL STOP #351                              | 70.57  |          | 4,406.04
2026-11-09 | HARDWARE STORE #630                         | 82.65  |          | 4,323.39
2026-11-11 | CAFE 214                                    | 35.84  |          | 4,287.55
2026-11-12 | CELL PHONE AUTOPAY                          | 58.42  |          | 4,229.13
2026-11-13 | ATM WITHDRAWAL                              | 60.00  |          | 4,169.13
2026-11-13 | PHARMACY #923                               | 48.06  |          | 4,121.07
2026-11-15 | UTILITY CO AUTOPAY                          | 191.41 |          | 3,929.66

Closing balance: $3,929.66
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "45100.00", "source_document": 2}, "loan_purpose": {"value": "medical", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "JORY ASHGROVE-TEST", "source_document": 3}, "date_of_birth": {"value": "1989-11-02", "source_document": 2}, "id_document_type": {"value": "state_id", "source_document": 3}, "id_document_number": {"value": "TEST-ID-7W576K", "source_document": 3}, "address_line1": {"value": "5648 Example Street", "source_document": 2}, "city": {"value": "Sampleton", "source_document": 2}, "postcode_or_zip": {"value": "00061", "source_document": 2}, "employer": {"value": "Mockridge Print Works Co.", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Mockridge Print Works Co.", "amount": "49800.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Mockridge Print Works Co.", "amount": "4302.62", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Mockridge Print Works Co.", "amount": "4150.00", "frequency": "monthly", "basis": "gross", "source_document": 5}], "documents": [{"source_document": 1, "type": "cover_note", "date": "UNKNOWN"}, {"source_document": 2, "type": "application_summary", "date": "2026-12-22"}, {"source_document": 3, "type": "identity_document", "date": "2024-08-12"}, {"source_document": 4, "type": "pay_stub", "date": "2026-11-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 6, "type": "bank_statement", "date": "2026-11-16"}], "consistency": [{"field": "applicants[0].full_name", "documents": [2, 3], "authoritative_document": 3, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3train-1834 (complaint, layout email, noise name_variant)

```text
=== Document 1 of 3: Email, 27 May 2026, Complaints mailbox ===
From: Nia Templeby <nia57@example.net>
To: complaints@demoshire.example.com
Date: 27/05/2026
Subject: Problem with my Cashback credit card

I am writing about my Cashback credit card. The card number ends in 0582.

I saw that something was wrong on 11 May 2026, when my card was declined and I could not log in. I phoned you on 14/05/2026 and was told it was being looked into. I was told my account would stay open while the review was done, but it was closed anyway.

There is a payment of £2,314.64 to Oakmere Travel on my account that I did not make. Because of this I had to borrow money from a friend.

I have had this card for several years. I want my account reopened.

Best,
Nia Templeby

=== Document 2 of 3: Call note, 31/05/2026, Contact centre system ===
CALL NOTE | outbound | agent: Lena Proxley | caller: N. Templeby | 30 May 2026 09:23
- Outbound call to customer about the open complaint.
- Identity verified.
- Confirmed contact preferences: email.
- Customer asked for written confirmation of the complaint.

=== Document 3 of 3: Activity extract (internal), 30/05/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 21/03/2026 to 05/05/2026    Currency: GBP
Printed: 30/05/2026 by complaints investigation

Date        Description                                              Amount     Balance
21/03/2026  Card purchase Lakeview Grocers EXAMPLEFORD               -79.68      755.92
26/03/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -23.33      779.25
26/03/2026  Card purchase Brookside Pet Supplies EXAMPLEFORD         -14.30      793.55
26/03/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -23.19      816.74
28/03/2026  Card purchase Brookside Pet Supplies EXAMPLEFORD         -17.94      834.68
05/04/2026  Card purchase Corner Pharmacy EXAMPLEFORD                -36.30      870.98
07/04/2026  Card purchase Elm Road Bakery EXAMPLEFORD                -12.74      883.72
08/04/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -18.19      901.91
09/04/2026  Card purchase Corner Pharmacy EXAMPLEFORD                 -4.26      906.17
10/04/2026  Card purchase Ridgeway Fuel EXAMPLEFORD                  -77.78      983.95
10/04/2026  Payment received - thank you                             343.06      640.89
18/04/2026  Card purchase Brookside Pet Supplies EXAMPLEFORD         -13.44      654.33
24/04/2026  Card purchase Harbour Fresh Market EXAMPLEFORD           -89.66      743.99
02/05/2026  Card purchase Maple Street Cafe EXAMPLEFORD              -23.67      767.66
05/05/2026  Payment received - thank you                             255.56      512.10

Posted items only; pending items are not shown. Balance is the amount owed after each item.
```

Gold: `{"complainant_name": {"value": "Nia Templeby", "source_document": 1}, "account_last4": {"value": "0582", "source_document": 1}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "I was told my account would stay open while the review was done, but it was closed anyway.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "unauthorized_transaction", "evidence_quote": "There is a payment of £2,314.64 to Oakmere Travel on my account that I did not make.", "amount": "2314.64", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-05-27", "channel": "email", "party": "customer", "source_document": 1}, {"date": "2026-05-30", "channel": "phone", "party": "firm", "source_document": 2}], "consistency": []}`

## b-extract-r3train-0765 (fnol, layout call_note, noise correction, stale_reference)

```text
=== Document 1 of 4: Claim intake call note, October 16, 2026, Contact centre ===
CALL NOTE | agent: Hugo Synthby | caller: Gus Nullberg | October 16, 2026
- Policy number HO-8520358.
- Insured Gus Nullberg reporting the loss.
- Loss occurred on October 14, 2026.
- Time of loss approx. 17:20.
- Location of loss: 7564 Mock Boulevard, Sampleton, OH 00021.
- Loss description: floor joists giving way from hidden rot.
- Dwelling: single-family home, built 1964, owner-occupied.
- Caller says: They heard it happen and went to look straight away. They have kept everyone out of the damaged area.
- Best callback number (614) 555-0127.
- Call received at 10:56.
- Caller asked whether temporary accommodation is covered; explained it depends on the policy.
- Explained that a field adjuster may inspect the property.
- Caller prefers contact by phone rather than email.
- Explained the claim process and next steps.
- Claim number C269915262 given to the caller.

=== Document 2 of 4: Photo index, October 17, 2026, Claims document system ===
Photo index for claim C269915262
Uploaded by: insured via portal
Times are when each photo was taken.
# | File         | Taken                  | Caption           
--+--------------+------------------------+-------------------
1 | IMG_5445.jpg | October 15, 2026 19:00 | Exterior front    
2 | IMG_6727.jpg | October 16, 2026 19:31 | Close-up of damage
3 | IMG_7820.jpg | October 17, 2026 15:37 | Exterior front    
4 | IMG_7167.jpg | October 17, 2026 16:59 | Back yard

=== Document 3 of 4: Email from insured, October 19, 2026, Claims mailbox ===
From: gnullberg@example.org
To: claims@example.com
Date: October 19, 2026
Subject: Re: Claim C269915262

Hello,

Thanks for your help on the phone.

Correction: the location you have is wrong. The loss happened at 7546 Mock Boulevard, Sampleton, OH 00021.

My old policy number HO-7974236 lapsed when I switched to this policy, in case it shows up on your system.

I am working from home this week, so I can be there for an inspection any day.

When can I expect the adjuster to call?

Thanks,
Gus Nullberg
Cell: (614) 555-0127

=== Document 4 of 4: Contractor estimate, October 20, 2026, Uploaded by insured ===
Ashgrove-Test General Contractors
Phone (614) 555-0113
Estimate for: Gus Nullberg
Claim: C269915262

Item                       | Qty | Unit price | Amount (USD)
---------------------------+-----+------------+-------------
Shoring, temporary         | 1   | 506.88     | 506.88      
Structural engineer report | 1   | 809.32     | 809.32      
Joist sistering (LF)       | 41  | 39.55      | 1,621.55    
Subfloor replace (SF)      | 132 | 6.72       | 887.04      
Paint (SF)                 | 242 | 1.10       | 266.20      
Subtotal                   |     |            | 4,090.99    
Sales tax                  |     |            | 286.37      

TOTAL ESTIMATE: $4,377.36
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-8520358", "source_document": 1}, "claim_number": {"value": "C269915262", "source_document": 1}, "insured_name": {"value": "Gus Nullberg", "source_document": 1}, "date_of_loss": {"value": "2026-10-14", "source_document": 1}, "time_of_loss": {"value": "17:20", "source_document": 1}, "loss_location": {"value": "7546 Mock Boulevard, Sampleton, OH 00021", "source_document": 3}, "loss_description": {"value": "floor joists giving way from hidden rot", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "UNKNOWN", "source_document": null}, "estimated_amount": {"value": "4377.36", "source_document": 4}, "contact_phone": {"value": "(614) 555-0127", "source_document": 1}, "consistency": [{"field": "loss_location", "documents": [1, 3], "authoritative_document": 3, "rule": "insured_correction_wins"}]}`

## b-extract-r3train-2382 (kyc_loan, layout cover_first, noise mixed_date_formats, ocr, stale_document)

```text
=== Document 1 of 7: Broker cover note, 2026-09-10, Email from broker ===
Date: 10 Sep 2026
To: Underwriting queue
From: Nia Draftwell, mortgage broker

Attached is the application package for Milo Fixtureson.
Customer asked for a quick turnaround.

=== Document 2 of 7: Application summary, 2026-09-07, Loan origination system ===
Application reference: LA-2026-827463
Application date: September 5, 2026
Product: Unsecured personal loan
Amount requested: $56,500.00
Purpose: Home improvements: new windows and siding
Note date (scheduled): October 15, 2026
Primary applicant 1
  Name: Milo Fixtureson
  Date of birth: May 6, 1968
  Home address: 2286 Trial Parkway
  City / State / ZIP: Mockburg, PA 00012
  Phone: (702) 555-0146
  Employer: Exampleton Tooling Inc.
  Position: Toolmaker
  Stated annual income (gross): $85,800.00

Housing: Own with mortgage, monthly payment $1,230.85

Liabilities (monthly payments)
Creditor            | Type      | Balance    | Monthly payment
--------------------+-----------+------------+----------------
Trialby Home Loans  | Mortgage  | 264,243.10 | 1,230.85       
Fictor Credit Union | Auto loan | 28,437.22  | 587.90         

Assets
  Checking and savings: $38,451.32
  Retirement accounts: $118,531.25

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 3 of 7: Driver's license scan, 09/05/2026, Branch scan ===
STATE OF PA  DRIVER LICENSE
DL NO: TEST-ID-A7TJ6W
Name: Milo Fixtureson
DOB: 05/06/1968
ADDRESS: 2286 TRIAL PARKWAY, MOCKBURG 'PA 00012
CLASS: D  SEX: F  HGT: 5-08
Issued: 04/30/2025     Expires: 04/30/2033
[image of holder]  [signature.]

=== Document 4 of 7: Payslip, September 8, 2026, Loan origination system ===
Exampleton Tooling Inc.
976 Main Street, Mockburg, PA
Employee: Milo Fixtureson    Employee ID: E90640
Pay period: 16 Aug 2026 - 31 Aug 2026
Pay date: 31 Aug 2026    Pay frequency: Semimonthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 33.2199 | 2,879.17 | 46,066.72

Deductions         | Current
-------------------+--------
Federal income tax | 254.66 
Social Security    | 178.51 
Medicare           | 41.75  
State income tax   | 120.76 

Gross pay (current): $2,879.17
Net pay: $2,283.49    Paid by direct deposit
YTD gross: $46,066.72    YTD net: $36,535.84

=== Document 5 of 7: Payslip, 2026-09-08, Customer upload portal ===
Exampleton Tooling Inc.
976 Main Street, Mockburg, PA
Employee: Milo Fixtureson    Employee ID: E90640
Pay period: 1 Apr 2026 - 15 Apr 2026
Pay date: 15 Apr 2026    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 33.2199 | 2,879.17 | 20,154.19

Deductions         | Current
-------------------+--------
Federal income tax | 254.66 
Social Security    | 178.51 
Medicare           | 41.75  
State income tax   | 120.76 

Gross pay (current): $2,879.17
Net pay: $2,283.49    Paid by direct deposit
YTD gross: $20,154.19    YTD net: $15,984.43

=== Document 6 of 7: Account statement, 09/05/2026, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Milo Fixtureson
Checking account ****9146
Statement period: 24 Jul 2026 to 23 Aug 2026
Opening balance: $2,764.15

Date        | Description                                | Debit    | Credit   | Balance 
------------+--------------------------------------------+----------+----------+---------
31 Jul 2026 | ACH CREDIT PAYROLL EXAMPLETON TOOLING INC. |          | 2,283.49 | 5,047.64
1 Aug 2026  | CAFE 853                                   | 28.52    |          | 5,019.12
3 Aug 2026  | TRIALBY HOME LOANS PAYMENT                 | 1,230.85 |          | 3,788.27
6 Aug 2026  | ATM WITHDRAWAL                             | 40.00    |          | 3,748.27
7 Aug 2026  | FICTOR CREDIT UNION PAYMENT                | 587.90   |          | 3,160.37
7 Aug 2026  | PHARMACY #172                              | 56.07    |          | 3,104.30
7 Aug 2026  | TRANSFER TO SAVINGS                        | 500.00   |          | 2,604.30
9 Aug 2026  | CLOUDDRIVE STORAGE                         | 2.99     |          | 2,601.31
11 Aug 2026 | CELL PHONE AUTOPAY                         | 63.90    |          | 2,537.41
11 Aug 2026 | GROCERY OUTLET #416                        | 185.60   |          | 2,351.81
12 Aug 2026 | UTILITY CO AUTOPAY                         | 212.24   |          | 2,139.57
12 Aug 2026 | GROCERY OUTLET #593                        | 205.39   |          | 1,934.18
14 Aug 2026 | ACH CREDIT PAYROLL EXAMPLETON TOOLING INC. |          | 2,283.49 | 4,217.67
14 Aug 2026 | CAFE 249                                   | 17.96    |          | 4,199.71
14 Aug 2026 | CAFE 388                                   | 9.16     |          | 4,190.55
17 Aug 2026 | FUEL STOP #602                             | 53.22    |          | 4,137.33
17 Aug 2026 | FUEL STOP #708                             | 52.20    |          | 4,085.13
17 Aug 2026 | GROCERY OUTLET #360                        | 84.37    |          | 4,000.76
20 Aug 2026 | GROCERY OUTLET #300                        | 95.71    |          | 3,905.05
22 Aug 2026 | CAFE 946                                   | 15.86    |          | 3,889.19

Closing balance: $3,889.19

=== Document 7 of 7: Letter, 2026-09-09, Email from employer ===
Exampleton Tooling Inc.
976 Main Street, Mockburg, PA
Human Resources | hr@exampleton.example.com

1 Sep 2026

To whom it may concern,

This letter confirms that Milo Fixtureson has been employed by Exampleton Tooling Inc. since 16 Oct 2024 as a full-time Toolmaker. Annual base compensation is $69,100.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Gale Mockridge
HR Generalist
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "56500.00", "source_document": 2}, "loan_purpose": {"value": "home_improvement", "source_document": 2}, "note_date": {"value": "2026-10-15", "source_document": 2}, "applicants": [{"full_name": {"value": "Milo Fixtureson", "source_document": 3}, "date_of_birth": {"value": "1968-05-06", "source_document": 2}, "id_document_type": {"value": "drivers_license", "source_document": 3}, "id_document_number": {"value": "TEST-ID-A7TJ6W", "source_document": 3}, "address_line1": {"value": "2286 Trial Parkway", "source_document": 2}, "city": {"value": "Mockburg", "source_document": 2}, "postcode_or_zip": {"value": "00012", "source_document": 2}, "employer": {"value": "Exampleton Tooling Inc.", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Exampleton Tooling Inc.", "amount": "85800.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Exampleton Tooling Inc.", "amount": "2879.17", "frequency": "semi_monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Exampleton Tooling Inc.", "amount": "2879.17", "frequency": "semi_monthly", "basis": "gross", "source_document": 5}, {"applicant": 1, "payer": "Exampleton Tooling Inc.", "amount": "69100.00", "frequency": "annual", "basis": "gross", "source_document": 7}], "documents": [{"source_document": 1, "type": "cover_note", "date": "2026-09-10"}, {"source_document": 2, "type": "application_summary", "date": "2026-09-05"}, {"source_document": 3, "type": "identity_document", "date": "2025-04-30"}, {"source_document": 4, "type": "pay_stub", "date": "2026-08-31"}, {"source_document": 5, "type": "pay_stub", "date": "2026-04-15"}, {"source_document": 6, "type": "bank_statement", "date": "2026-08-23"}, {"source_document": 7, "type": "employer_letter", "date": "2026-09-01"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [5], "income_mismatch_by_applicant": {"1": true}}`

## b-extract-r3train-0153 (complaint, layout letter, noise quoted_thread)

```text
=== Document 1 of 4: Letter (scanned), 07/02/2026, Post room ===
Avery Quillfeather
54 Dummy Terrace
Mockchester ZZ99 2TD

4 Feb 2026

Complaints Department
Exampleford Bank plc

To whom it may concern,

I am writing about my packaged bank account. (account ending 3777) I first noticed the problem on 2 Jan 2026 when the first call from your collections team came. I phoned you on 26 Jan 2026 and was told I should wait for my next statement.

Your collections team has called me several times a day about a debt of 2,476.00 GBP that I do not owe. I was told it would be sorted within five working days. I was told my account would stay open while the review was done, but it was closed anyway.

I was told it was being looked into. I never authorised the 2,160.36 GBP transaction to Copperleaf Outdoor that appeared on 28/12/2025. My sister is helping me write this.

Everything I have said can be checked against your own records. I have been a customer for many years. I want the calls to stop.

Regards,
Avery Quillfeather

=== Document 2 of 4: Email, 13 Feb 2026, Complaints mailbox ===
From: Avery Quillfeather <avery.quillfeather@example.org>
To: complaints@exampleford.example.com
Date: 13 Feb 2026
Subject: Re: Your complaint

I am writing again about my complaint of 4 Feb 2026. I have kept copies of everything, including screenshots.

Kind regards,
Avery Quillfeather

=== Document 3 of 4: Email, 19/02/2026, Complaints mailbox ===
From: Avery Quillfeather <avery.quillfeather@example.org>
To: complaints@exampleford.example.com
Date: 19 Feb 2026
Subject: Still not resolved

I have had no proper answer since 13/02/2026, so I am writing again.

Kind regards,
Avery Quillfeather

On 13 Feb 2026, Avery Quillfeather wrote:
> From: Avery Quillfeather <avery.quillfeather@example.org>
> To: complaints@exampleford.example.com
> Date: 13 Feb 2026
> Subject: Re: Your complaint
>
> I am writing again about my complaint of 4 Feb 2026. I have kept copies of everything, including screenshots.
>
> Kind regards,
> Avery Quillfeather

=== Document 4 of 4: Activity extract (internal), 20/02/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 07/11/2025 to 26/12/2025    Currency: GBP
Printed: 20/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
07/11/2025  Card purchase Corner Pharmacy MOCKCHESTER                -29.77    3,692.90
09/11/2025  Card purchase Lakeview Grocers MOCKCHESTER               -88.57    3,604.33
10/11/2025  Card purchase Summit DIY MOCKCHESTER                     -84.49    3,519.84
10/11/2025  Salary - Westbrook Logistics payroll                   1,563.59    5,083.43
16/11/2025  Card purchase Maple Street Cafe MOCKCHESTER               -6.19    5,077.24
19/11/2025  DD Northline Mobile                                      -29.71    5,047.53
21/11/2025  Card purchase Maple Street Cafe MOCKCHESTER               -9.09    5,038.44
24/11/2025  Card purchase Brookside Pet Supplies MOCKCHESTER         -14.95    5,023.49
26/11/2025  Card purchase Lakeview Grocers MOCKCHESTER               -58.68    4,964.81
27/11/2025  Card purchase Summit DIY MOCKCHESTER                     -30.89    4,933.92
29/11/2025  Card purchase Summit DIY MOCKCHESTER                     -19.39    4,914.53
29/11/2025  Card purchase Elm Road Bakery MOCKCHESTER                -12.42    4,902.11
01/12/2025  Card purchase Ridgeway Fuel MOCKCHESTER                  -49.46    4,852.65
03/12/2025  DD Council Tax                                          -129.36    4,723.29
08/12/2025  Card purchase Maple Street Cafe MOCKCHESTER              -20.05    4,703.24
08/12/2025  Salary - Westbrook Logistics payroll                   1,564.89    6,268.13
21/12/2025  Card purchase Corner Pharmacy MOCKCHESTER                 -4.60    6,263.53
25/12/2025  Card purchase Summit DIY MOCKCHESTER                     -86.20    6,177.33

Posted items only; pending items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Avery Quillfeather", "source_document": 1}, "account_last4": {"value": "3777", "source_document": 1}, "product": {"value": "packaged bank account", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "stop_contact", "source_document": 1}, "issues": [{"issue": "collection_contact", "evidence_quote": "Your collections team has called me several times a day about a debt of 2,476.00 GBP that I do not owe.", "amount": "2476.00", "amount_source_document": 1, "source_document": 1}, {"issue": "account_closure", "evidence_quote": "I was told my account would stay open while the review was done, but it was closed anyway.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "unauthorized_transaction", "evidence_quote": "I never authorised the 2,160.36 GBP transaction to Copperleaf Outdoor that appeared on 28/12/2025.", "amount": "2160.36", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-02-04", "channel": "letter", "party": "customer", "source_document": 1}, {"date": "2026-02-13", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-02-19", "channel": "email", "party": "customer", "source_document": 3}], "consistency": []}`

## b-extract-r3train-1943 (complaint, layout chat, noise correction, tone)

```text
=== Document 1 of 4: Chat transcript, 2 Nov 2026, Demoshire Building Society web chat ===
Chat started 2 Nov 2026 16:05
Avery (Demoshire Building Society): Hello, you are chatting with Avery. How can I help?
Customer (Kemi Fixtureson): This is about my personal loan with Demoshire Building Society.
Customer (Kemi Fixtureson): My loan account number ends 1299.
Avery (Demoshire Building Society): I understand. Please go on.
Customer (Kemi Fixtureson): I first noticed the problem on 20/10/2026 when an application for credit was turned down.
Customer (Kemi Fixtureson): I phoned you on 27 Oct 2026 and was told it would be sorted within five working days.
Customer (Kemi Fixtureson): You reported my account as in default to the credit reference agencies although it is up to date.
Customer (Kemi Fixtureson): Because of this I had to ask a relative to help me with the paperwork.
Avery (Demoshire Building Society): I understand. Please go on.
Customer (Kemi Fixtureson): The interest of £27.96 on my last statement is wrong because I paid the full balance by the due date.
Customer (Kemi Fixtureson): The answer I got was that there was nothing they could do.
Customer (Kemi Fixtureson): This is the third time I have had to chase this and frankly I am running out of patience.
Customer (Kemi Fixtureson): Please correct my credit file.
Avery (Demoshire Building Society): I understand. Please go on.
Avery (Demoshire Building Society): Thank you, I have passed this to our complaints team.

=== Document 2 of 4: Case note (internal), 08/11/2026, Case management system ===
Case note added 08/11/2026 by Rhea Draftwell (complaints handler).
Internal note, not customer facing.
Complaint reference CR/2860086.
Next update to the customer due in five working days.
Reviewed the call recordings from the last month.

=== Document 3 of 4: Email, 17 Nov 2026, Complaints mailbox ===
From: Kemi Fixtureson <kfixtureson@example.net>
To: complaints@demoshire.example.com
Date: 17 Nov 2026
Subject: Still not resolved

I have had no proper answer since 02/11/2026, so I am writing again. A collector phoned my workplace after I asked in writing not to be contacted there.

On the phone they said I should wait for my next statement. Correction to my earlier message: the amount was £33.45, not £27.96. I cannot believe a company of your size treats people like this.

Kind regards,
Kemi Fixtureson

=== Document 4 of 4: Activity extract (internal), 19/11/2026, Loan servicing system ===
LOAN PAYMENT HISTORY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 16/11/2025 to 12/10/2026    Currency: GBP
Printed: 19/11/2026 by complaints investigation

Date        Description                                              Amount     Balance
21/11/2025  Scheduled repayment received - direct debit              221.40    4,089.81
21/12/2025  Scheduled repayment received - direct debit              221.40    3,912.69
21/01/2026  Scheduled repayment received - direct debit              221.40    3,735.57
21/02/2026  Scheduled repayment received - direct debit              221.40    3,558.45
21/03/2026  Scheduled repayment received - direct debit              221.40    3,381.33
21/04/2026  Scheduled repayment received - direct debit              221.40    3,204.21
21/05/2026  Scheduled repayment received - direct debit              221.40    3,027.09
21/06/2026  Scheduled repayment received - direct debit              221.40    2,849.97
21/07/2026  Scheduled repayment received - direct debit              221.40    2,672.85
21/08/2026  Scheduled repayment received - direct debit              221.40    2,495.73
21/09/2026  Scheduled repayment received - direct debit              221.40    2,318.61

Posted items only; pending items are not shown. Balance is the amount owed after each item.
```

Gold: `{"complainant_name": {"value": "Kemi Fixtureson", "source_document": 1}, "account_last4": {"value": "1299", "source_document": 1}, "product": {"value": "personal loan", "source_document": 1}, "firm_reference": {"value": "CR/2860086", "source_document": 2}, "desired_outcome": {"value": "correct_credit_report", "source_document": 1}, "issues": [{"issue": "credit_reporting_error", "evidence_quote": "You reported my account as in default to the credit reference agencies although it is up to date.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "billing_error", "evidence_quote": "The interest of £27.96 on my last statement is wrong because I paid the full balance by the due date.", "amount": "33.45", "amount_source_document": 3, "source_document": 1}, {"issue": "collection_contact", "evidence_quote": "A collector phoned my workplace after I asked in writing not to be contacted there.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 3}], "contacts": [{"date": "2026-11-02", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-11-17", "channel": "email", "party": "customer", "source_document": 3}], "consistency": [{"field": "issues[1].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-1676 (complaint, layout web_form, noise none)

```text
=== Document 1 of 3: Web form, 18 Jan 2026, Complaints web form ===
Online complaint form
Submitted: 18 Jan 2026 19:17
Name: Cleo Draftwell
Email: cleo.draftwell@example.com
Product: basic bank account
Describe your complaint: I am writing about my basic bank account. (account ending 7156) I saw that something was wrong on 22/12/2025, when the money had still not arrived. I phoned you on 5 Jan 2026 and was told it was a system error that would be fixed. The replacement card I was promised three weeks ago has still not been sent. The adviser I spoke to was rude and ended the call while I was still talking. Your report to the credit reference agencies still shows an account I closed last year as open. As a result I had to ask a relative to help me with the paperwork. Please process my request properly.

=== Document 2 of 3: Case note (internal), 26/01/2026, Case management system ===
Case note added 26 Jan 2026 by Jun Nullberg (complaints handler).
Internal note, not customer facing.
Complaint reference CR/5025847.
Checked the account history; awaiting team leader review.
Vulnerability check completed; no support needs recorded.
Allocated to the investigations queue.

=== Document 3 of 3: Activity extract (internal), 27/01/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 24/10/2025 to 17/12/2025    Currency: GBP
Printed: 27/01/2026 by complaints investigation

Date        Description                                              Amount     Balance
25/10/2025  Card purchase Elm Road Bakery EXAMPLEFORD                 -9.40    3,421.25
25/10/2025  Card purchase Ridgeway Fuel EXAMPLEFORD                  -73.64    3,347.61
26/10/2025  Card purchase Maple Street Cafe EXAMPLEFORD              -20.08    3,327.53
27/10/2025  Salary - Westbrook Logistics payroll                   2,601.98    5,929.51
28/10/2025  Card purchase Lakeview Grocers EXAMPLEFORD               -92.90    5,836.61
28/10/2025  Card purchase Summit DIY EXAMPLEFORD                     -61.29    5,775.32
29/10/2025  Card purchase Lakeview Grocers EXAMPLEFORD               -88.94    5,686.38
02/11/2025  Card purchase Ridgeway Fuel EXAMPLEFORD                  -42.64    5,643.74
06/11/2025  Card purchase Summit DIY EXAMPLEFORD                     -54.24    5,589.50
07/11/2025  Card purchase Corner Pharmacy EXAMPLEFORD                -39.98    5,549.52
07/11/2025  Card purchase Summit DIY EXAMPLEFORD                     -20.21    5,529.31
08/11/2025  Card purchase Brookside Pet Supplies EXAMPLEFORD         -30.98    5,498.33
10/11/2025  Card purchase Lakeview Grocers EXAMPLEFORD               -55.55    5,442.78
12/11/2025  Card purchase Lakeview Grocers EXAMPLEFORD              -121.63    5,321.15
19/11/2025  Card purchase Harbour Fresh Market EXAMPLEFORD           -96.17    5,224.98
19/11/2025  DD Council Tax                                          -187.25    5,037.73
20/11/2025  Card purchase Corner Pharmacy EXAMPLEFORD                -34.65    5,003.08
24/11/2025  Salary - Westbrook Logistics payroll                   3,177.55    8,180.63
25/11/2025  Card purchase Corner Pharmacy EXAMPLEFORD                -30.11    8,150.52
30/11/2025  Card purchase Elm Road Bakery EXAMPLEFORD                -10.73    8,139.79
01/12/2025  Card purchase Harbour Fresh Market EXAMPLEFORD           -74.83    8,064.96
01/12/2025  DD Bluewater Energy                                     -107.46    7,957.50
06/12/2025  Card purchase Brookside Pet Supplies EXAMPLEFORD         -18.96    7,938.54

Posted items only; pending items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Cleo Draftwell", "source_document": 1}, "account_last4": {"value": "7156", "source_document": 1}, "product": {"value": "basic bank account", "source_document": 1}, "firm_reference": {"value": "CR/5025847", "source_document": 2}, "desired_outcome": {"value": "fix_servicing", "source_document": 1}, "issues": [{"issue": "servicing_delay", "evidence_quote": "The replacement card I was promised three weeks ago has still not been sent.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "poor_service", "evidence_quote": "The adviser I spoke to was rude and ended the call while I was still talking.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "credit_reporting_error", "evidence_quote": "Your report to the credit reference agencies still shows an account I closed last year as open.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-01-18", "channel": "web_form", "party": "customer", "source_document": 1}], "consistency": []}`

## b-extract-r3train-2090 (kyc_loan, layout upload_order, noise mixed_date_formats, ocr)

```text
=== Document 1 of 7: Cover note, 04/07/2027, Loan origination system ===
To: Underwriting queue
From: Ivo Nullberg, loan officer

Attached is the application package for Dee Testwood and Bram Proxley.
Requested amount is $13,100.00.
Customer asked for a quick turnaround.

=== Document 2 of 7: Application summary, March 31, 2027, Loan origination system ===
Application reference: LA-2026-241099
Application date: 31 Mar 2027
Product: Unsecured personal loan
Amount requested: $13,100.00
Purpose: Basement waterproofing and finishing
Expected note date: 4 May 2027
Primary applicant 1
  Name: Dee Testwood
  Date of birth: 23 May 1994
  Home address: 2082 Trial Parkway
  City / State / ZIP: Mockburg, PA 00080
  Phone: (617) 555-0159
  Employer: Dummer Freight
  Position: Dispatcher
  Stated annual income (gross): $49,100.00
Co-applicant 2
  Name: Bram Proxley
  Date of birth: (not provided)
  Home address: 2082 Trial Parkway
  City / State / ZIP: Mockburg, PA 00080
  Phone: (808) 555-0166
  Employer: Pseudon Coffee Roasters
  Position: Account Executive
  Stated annual income: see attached documents

Housing: Rent, monthly payment $2,363.30

Liabilities (monthly payments)
Creditor               | Type           | Balance   | Monthly payment
-----------------------+----------------+-----------+----------------
Sandboxer Credit Union | Personal loan  | 5,433.56  | 188.84         
Fakenham-Lowe Finance  | Personal loan  | 10,785.83 | 410.26         
Templeby Bank          | Line of credit | 17,587.40 | 431.15         
Mockford Store Card    | Store card     | 1,914.56  | 67.36          

Assets
  Checking and savings: $34,699.87
  Retirement accounts: $35,196.98

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 3 of 7: Payslip, 04/06/2027, Branch scan ===
Pseudon Coffee Roasters Holdings Inc.
175 Main Street, Mockburg, PA
Employee: Bram Proxley    Employee ID: E96856
Pay period: March 1, 2027 - March 15, 2027
Pay date: March 15, 2027    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 34.0372 | 2,950.00 | 14,750.00

Deductions         | Current
-------------------+--------
Federal income tax | 308.19 
Social Security    | 182.90 
Medicare           | 42.78  
State income tax   | 67.86  
401(k)             | 88.50  

Gross pay (current): $2,950.00
Net pay: $2,259.77    Paid by direct deposit
YTD gross: $14,750.00    YTD net: $11,298.85

=== Document 4 of 7: Bank statement, 04/02/2027, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Dee Testwood and Bram Proxley
Checking account ****4914
Statement period: 12/21/2026 to 02/19/2027
Opening balance: $1,008.38

Date       | Description                                 | Debit    | Credit   | Balance 
-----------+---------------------------------------------+----------+----------+---------
12/24/2026 | FUEL STOP #369                              | 52.76    |          | 955.62  
12/25/2026 | SANDBOXER CREDIT UNION PAYMENT              | 188.84   |          | 766.78  
12/28/2026 | STREAMFLIX                                  | 15.49    |          | 751.29  
12/28/2026 | FUEL STOP #811                              | 71.82    |          | 679.47  
12/29/2026 | CAFE 523                                    | 42.69    |          | 636.78  
12/29/2026 | GROCERY OUTLET #231                         | 105.61   |          | 531.17  
12/30/2026 | GROCERY OUTLET #529                         | 99.44    |          | 431.73  
12/31/2026 | ACH CREDIT PAYROLL PSEUDON COFFEE ROASTERS  |          | 2,259.77 | 2,691.50
12/31/2026 | DIRECT DEP DUMMER FREIGHT INC.              |          | 3,034.46 | 5,725.96
12/31/2026 | HARDWARE STORE #989                         | 142.80   |          | 5,583.16
01/01/2027 | RENT PMT SANDBOXER REALTY                   | 2,363.30 |          | 3,219.86
01/02/2027 | GROCERY OUTLET #970                         | 104.37   |          | 3,115.49
01/04/2027 | FUEL STOP #539                              | 31.25    |          | 3,084.24
01/04/2027 | GROCERY OUTLET #343                         | 84.55    |          | 2,999.69
01/05/2027 | TEMPLEBY BANK PAYMENT                       | 431.15   |          | 2,568.54
01/05/2027 | GROCERY OUTLET #943                         | 149.69   |          | 2,418.85
01/07/2027 | MOCKFORD STORE CARD PAYMENT                 | 67.36    |          | 2,351.49
01/07/2027 | FUEL STOP #908                              | 61.41    |          | 2,290.08
01/08/2027 | CAFE 743                                    | 26.95    |          | 2,263.13
01/08/2027 | HARDWARE STORE #295                         | 88.50    |          | 2,174.63
01/13/2027 | ATM WITHDRAWAL                              | 60.00    |          | 2,114.63
01/15/2027 | ACH CREDIT PAYROLL PSEUDON COFFEE ROASTERS  |          | 2,259.77 | 4,374.40
01/15/2027 | ATM WITHDRAWAL                              | 100.00   |          | 4,274.40
01/16/2027 | ATM WITHDRAWAL                              | 140.00   |          | 4,134.40
01/17/2027 | CELL PHONE AUTOPAY                          | 62.67    |          | 4,071.73
01/17/2027 | UTILITY CO AUTOPAY                          | 118.13   |          | 3,953.60
01/21/2027 | FAKENHAM-LOWE FINANCE PAYMENT               | 410.26   |          | 3,543.34
01/21/2027 | CAFE 190                                    | 15.84    |          | 3,527.50
01/24/2027 | GROCERY OUTLET #842                         | 52.13    |          | 3,475.37
01/25/2027 | SANDBOXER CREDIT UNION PAYMENT              | 188.84   |          | 3,286.53
01/25/2027 | ATM WITHDRAWAL                              | 40.00    |          | 3,246.53
01/28/2027 | STREAMFLIX                                  | 15.49    |          | 3,231.04
01/29/2027 | ACH CREDIT PAYROLL PSEUDON COFFEE ROASTERS  |          | 2,259.77 | 5,490.81
01/29/2027 | DIRECT DEP DUMMER FREIGHT INC.              |          | 3,034.46 | 8,525.27
02/01/2027 | RENT PMT SANDBOXER REALTY                   | 2,363.30 |          | 6,161.97
02/03/2027 | CAFE 739                                    | 31.98    |          | 6,129.99
02/04/2027 | CAFE 900                                    | 20.23    |          | 6,109.76
02/05/2027 | TEMPLEBY BANK PAYMENT                       | 431.15   |          | 5,678.61
02/05/2027 | CAFE 878                                    | 35.70    |          | 5,642.91
02/06/2027 | TRANSFER TO SAVINGS                         | 320.00   |          | 5,322.91
02/07/2027 | MOCKFORD STORE CARD PAYMENT                 | 67.36    |          | 5,255.55
02/12/2027 | ACH CREDIT PAYROLL PSEUDON COFFEE ROASTERS  |          | 2,259.77 | 7,515.32
02/12/2027 | TRANSFER TO SAVINGS                         | 280.00   |          | 7,235.32
02/15/2027 | CAFE 346                                    | 8.99     |          | 7,226.33
02/17/2027 | CELL PHONE AUTOPAY                          | 62.67    |          | 7,163.66
02/17/2027 | UTILITY CO AUTOPAY                          | 196.56   |          | 6,967.10
02/18/2027 | GROCERY OUTLET #421                         | 163.35   |          | 6,803.75

Closing balance: $6,803.75

=== Document 5 of 7: Driver's license scan, 2027-04-02, Mobile app upload ===
[scanned copy]
STATE OF PA  DRIVER LICENSE
DL NO: TEST-ID-A15B93
Name: Dee Testwood
DOB: 05/23/1994
ADDRESS: 2082 TRIAL PARKWAY, MOCKBURG PA 00080
CLASS: D  SEX: X  HGT: 5-09
Issued: 08/15/2022    Expires: 08/15/2030
[image of holder]  [signature]

=== Document 6 of 7: Payslip, 04/01/2027, Branch scan ===
Dummer Freight Inc.
372 Commerce Way, Mockburg, PA
Employee: Dee Testwood    Employee ID: E47090
Pay period: February 1, 2027 - February 28, 2027
Pay date: February 26, 2027    Pay frequency: MONTHLY

Earnings | Hours  | Rate | Current  | YTD     
---------+--------+------+----------+---------
Regular  | 173.33 |      | 4,091.67 | 8,183.34

Deductions         | Current
-------------------+--------
Federal income tax | 327.79 
Social Security    | 253.68 
Medicare           | 59.33  
State income tax   | 170.91 
401(k)             | 245.50 

Gross pay (current): $4,091.67
Net pay: $3,034.46    Paid by direct deposit
YTD gross: $8,183.34    YTD net: $6,068.92

=== Document 7 of 7: Earnings statement, 2027-04-06, Email from broker ===
[fax copy]
Dummer Freight Inc.
372 Commerce Way, Mockburg, PA
Employee:  Dee Testwood    Employee ID: E47090
Pay period: January 1, 2027 - January 31, 2027
Pay date: January 29, 2027    Pay frequency: MONTHLY

Earnings | Hours  | Rate | Current  | YTD     
---------+--------+------+----------+---------
Regular  | 173.33 |      | 4,091.67 | 4,091.67

Deductions         | Current
-------------------+--------
Federal income tax | 327.79 
Social Security     | 253.6`8 
Medic'are           | 59.33  
State income tax   | 170.91 
401(k)             | 245.50 

Gross pa'y (current): $4,091.67
Net pay: $3,034.46    Paid by direct deposit
YTD gross: $4,091.67    YTD net: $3,034.46
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "13100.00", "source_document": 1}, "loan_purpose": {"value": "home_improvement", "source_document": 2}, "note_date": {"value": "2027-05-04", "source_document": 2}, "applicants": [{"full_name": {"value": "Dee Testwood", "source_document": 5}, "date_of_birth": {"value": "1994-05-23", "source_document": 2}, "id_document_type": {"value": "drivers_license", "source_document": 5}, "id_document_number": {"value": "TEST-ID-A15B93", "source_document": 5}, "address_line1": {"value": "2082 Trial Parkway", "source_document": 2}, "city": {"value": "Mockburg", "source_document": 2}, "postcode_or_zip": {"value": "00080", "source_document": 2}, "employer": {"value": "Dummer Freight", "source_document": 2}}, {"full_name": {"value": "Bram Proxley", "source_document": 2}, "date_of_birth": {"value": "UNKNOWN", "source_document": null}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "2082 Trial Parkway", "source_document": 2}, "city": {"value": "Mockburg", "source_document": 2}, "postcode_or_zip": {"value": "00080", "source_document": 2}, "employer": {"value": "Pseudon Coffee Roasters", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Dummer Freight", "amount": "49100.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Pseudon Coffee Roasters Holdings Inc.", "amount": "2950.00", "frequency": "semi_monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Dummer Freight Inc.", "amount": "4091.67", "frequency": "monthly", "basis": "gross", "source_document": 6}, {"applicant": 1, "payer": "Dummer Freight Inc.", "amount": "4091.67", "frequency": "monthly", "basis": "gross", "source_document": 7}], "documents": [{"source_document": 1, "type": "cover_note", "date": "UNKNOWN"}, {"source_document": 2, "type": "application_summary", "date": "2027-03-31"}, {"source_document": 3, "type": "pay_stub", "date": "2027-03-15"}, {"source_document": 4, "type": "bank_statement", "date": "2027-02-19"}, {"source_document": 5, "type": "identity_document", "date": "2022-08-15"}, {"source_document": 6, "type": "pay_stub", "date": "2027-02-26"}, {"source_document": 7, "type": "pay_stub", "date": "2027-01-29"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3val-0253 (complaint, layout web_form, noise correction, name_variant, ocr, tone)

```text
=== Document 1 of 5: Web form, 15 Jul 2026, Complaints web form ===
Online complaint form
Submitted: 15/07/2026 09:07
Name: Femi Synthby
Email: fsynthby@example.org
Product: basic bank account
Describe your complaint: I am writing about my basic bank account. (account ending 2042) I phoned you on 2 Jul 2026 and was told I should wait for my next statement. Nobody has replied to the last two messages I sent through your app. I was charged £171.50 for a subscription to Riverside Streaming that I cancelled before the renewal date. Because of this I had to cancel a planned trip. I cannot believe a company of your size treats people like this. I would like compensation for the stress this has caused.

=== Document 2 of 5: Call note, 20 Jul 2026, Contact centre system ===
CALL NOTE | inbound | agent: Kemi Pseudon | caller: FEMI SYNTHBY | 19/07/2026 12:07
- Customer called in.
- Identity verified.
- Customer asked how long the review will take; explained we will write with an update.
- Advised that the customer relations team is reviewing the complaint.
- Customer was upset during the call; offered a call back at a better time.
- Advised customer we will write within the usual timescale.

=== Document 3 of 5: Letter (scanned), 28 Jul 2026, Post room ===
Femi Synthby
47 Dummy Terrace
Exampleford ZZ99 7SN

27/07/2026

Complaints Department
Exampleford Bank plc

To whom it may concern,

I have had no proper ans.wer since 15/07/2026, so I am wr`iting again. Correction to my earlier message: the amount was £177.91, not £171.50.

If this is not sorted out I will take it further.

Kind regards,
Femi Synthby

=== Document 4 of 5: Call note, 01/08/2026, Contact centre system ===
CALL NOTE | inbound | agent: Kemi Pseudon | caller: F. Synthby | 31/07/2026 09:34
- Customer called again about the open complaint.
- Identity verified.
- Complaint logged under reference CR/9597760.
- Customer asked for written confirmation of the complaint.
- Checked recent transactions with the customer.
- Call duration 29 minutes.

=== Document 5 of 5: Email, 03/08/2026, Complaints mailbox ===
From: Femi Synthby <fsynthby@example.org>
To: complaints@exampleford.example.com
Date: 3 Aug 2026
Subject: Re: my complaint

I am following up because this is still not sorted out. Please reply in writing.

My salary is paid into this account. This is the third time I have had to chase this and frankly I am running out of patience.

Regards,
Femi Synthby
```

Gold: `{"complainant_name": {"value": "Femi Synthby", "source_document": 1}, "account_last4": {"value": "2042", "source_document": 1}, "product": {"value": "basic bank account", "source_document": 1}, "firm_reference": {"value": "CR/9597760", "source_document": 4}, "desired_outcome": {"value": "apology_compensation", "source_document": 1}, "issues": [{"issue": "poor_service", "evidence_quote": "Nobody has replied to the last two messages I sent through your app.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}, {"issue": "billing_error", "evidence_quote": "I was charged £171.50 for a subscription to Riverside Streaming that I cancelled before the renewal date.", "amount": "177.91", "amount_source_document": 3, "source_document": 1}], "contacts": [{"date": "2026-07-15", "channel": "web_form", "party": "customer", "source_document": 1}, {"date": "2026-07-19", "channel": "phone", "party": "customer", "source_document": 2}, {"date": "2026-07-27", "channel": "letter", "party": "customer", "source_document": 3}, {"date": "2026-07-31", "channel": "phone", "party": "customer", "source_document": 4}, {"date": "2026-08-03", "channel": "email", "party": "customer", "source_document": 5}], "consistency": [{"field": "issues[1].amount", "documents": [1, 3], "authoritative_document": 3, "rule": "customer_correction_wins"}]}`

## b-extract-r3val-0243 (complaint, layout letter, noise ocr)

```text
=== Document 1 of 4: Letter (scanned), 07/09/2026, Post room ===
[scanned copy]
Cyrus Demoworth
152 Example Street
Sampleham ZZ99 2TG

06/09/2026

Complaints Department
Demoshire Building Society

To whom it may concern,

This
is about my Everyday Saver account with Demoshire Building Society. My account number cnds 4026. I saw that something was wrong on 6 Aug 2026, when my card was declined and I could not log in. I phoned you on
22/08/2026 and was told I should wait for my next statement.

You closed my account without any warning and I cannot get to my money. When I raised this, your staff said someone would call me back the same day. I ended up having to spend most of a day on the phone. I would like my account restored.

Regards,
Cyrus Demoworth

=== Document 2 of 4: Email, 9 Sep 2026, Complaints mailbox ===
From: Cyrus Demoworth <cyrus60@example.com>
To: complaints@demoshire.example.com
Date: 9 Sep 2026
Subject: Re: Your complaint

I have had no proper answer since 6 Sep 2026, so I am writing again. I use this account for my wages and my household bills. I can send copies of anything you need.

Thanks,
Cyrus Demoworth

=== Document 3 of 4: Email (outbound), 18/09/2026, Customer relations ===
From: Customer Relations <customer.relations@demoshire.example.com>
To: cyrus60@example.com
Date: 18/09/2026
Subject: Your complaint

Dear Cyrus Demoworth,

Thank you for contacting us on 6 Sep 2026 about your concerns. We have logged your complaint under reference CR/9793666.

Please keep this email, as you may need the reference if you contact us again. We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

If anything changes in the meantime, please tell us. If you need us to write to you in a different way, for example in large print, please let us know.

A member of our customer relations team, Bram Fixtureson, is now handling your complaint. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

We have attached a leaflet that explains how we handle complaints.

Yours sincerely,
Bram Fixtureson
Customer Relations
Demoshire Building Society

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 4 of 4: Activity extract (internal), 19/09/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 01/06/2026 to 02/08/2026    Currency: GBP
Printed: 19/09/2026 by complaints investigation

Date        Description                                              Amount     Balance
01/06/2026  Card purchase Elm Road Bakery SAMPLEHAM                   -3.43    2,878.97
03/06/2026  Card purchase Corner Pharmacy SAMPLEHAM                  -14.91    2,864.06
04/06/2026  Salary - Westbrook Logistics payroll                   2,160.34    5,024.40
05/06/2026  DD Northline Mobile                                      -15.51    5,008.89
08/06/2026  Card purchase Lakeview Grocers SAMPLEHAM                 -33.02    4,975.87
13/06/2026  Card purchase Corner Pharmacy SAMPLEHAM                  -33.35    4,942.52
13/06/2026  Card purchase Ridgeway Fuel SAMPLEHAM                    -70.23    4,872.29
13/06/2026  Card purchase Lakeview Grocers SAMPLEHAM                 -50.67    4,821.62
16/06/2026  Card purchase Lakeview Grocers SAMPLEHAM                 -68.90    4,752.72
18/06/2026  Card purchase Corner Pharmacy SAMPLEHAM                   -8.93    4,743.79
24/06/2026  Card purchase Elm Road Bakery SAMPLEHAM                   -7.13    4,736.66
26/06/2026  Card purchase Summit DIY SAMPLEHAM                       -46.06    4,690.60
27/06/2026  Card purchase Summit DIY SAMPLEHAM                       -35.25    4,655.35
28/06/2026  Card purchase Corner Pharmacy SAMPLEHAM                  -34.59    4,620.76
02/07/2026  Salary - Westbrook Logistics payroll                   1,933.33    6,554.09
04/07/2026  Card purchase Lakeview Grocers SAMPLEHAM                 -31.54    6,522.55
09/07/2026  Card purchase Harbour Fresh Market SAMPLEHAM             -94.53    6,428.02
10/07/2026  Card purchase Elm Road Bakery SAMPLEHAM                  -13.85    6,414.17
13/07/2026  DD Council Tax                                          -145.35    6,268.82
23/07/2026  Card purchase Elm Road Bakery SAMPLEHAM                   -8.74    6,260.08
29/07/2026  Card purchase Ridgeway Fuel SAMPLEHAM                    -57.83    6,202.25
29/07/2026  Card purchase Lakeview Grocers SAMPLEHAM                 -39.45    6,162.80
30/07/2026  Card purchase Corner Pharmacy SAMPLEHAM                  -37.41    6,125.39
30/07/2026  Card purchase Elm Road Bakery SAMPLEHAM                   -9.05    6,116.34

Posted items only; pending items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Cyrus Demoworth", "source_document": 1}, "account_last4": {"value": "4026", "source_document": 1}, "product": {"value": "Everyday Saver account", "source_document": 1}, "firm_reference": {"value": "CR/9793666", "source_document": 3}, "desired_outcome": {"value": "reopen_account", "source_document": 1}, "issues": [{"issue": "account_closure", "evidence_quote": "You closed my account without any warning and I cannot get to my money.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-09-06", "channel": "letter", "party": "customer", "source_document": 1}, {"date": "2026-09-09", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-09-18", "channel": "email", "party": "firm", "source_document": 3}], "consistency": []}`
