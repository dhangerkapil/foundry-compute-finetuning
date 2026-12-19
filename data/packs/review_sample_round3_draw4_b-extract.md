# Review sample, round 3 (generator 1.3.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 4. Verdicts are in data/REVIEW.md.

## b-extract-r3train-1394 (fnol, layout broker_email, noise correction, mixed_date_formats)

```text
=== Document 1 of 4: Broker email, January 15, 2026, Broker ===
From: hugo.samplefield@agency.example.com
To: newclaims@example.com
Date: January 15, 2026
Subject: New loss notice - Hugo Fictor - PA-8235525

Hello claims team,

Our client has asked us to notify you of the loss below.

Insured: Hugo Fictor
Policy: PA-8235525
Date of loss: January 12, 2026
Time of loss: 3:40PM
Loss location: Fixture Way and Sample Lane, Synthfield, IL
Loss description: reversing into a bollard
Injuries: Driver reports minor neck pain
Police report: RPT-550624
Insured's estimate: $3,500
Insured's best contact number: (312) 555-0198

Notes: The insured is not sure whether the frame is damaged.
Vehicle: 2018 pickup, VIN ending 467218, garaged at the policy address.

Kind regards,
Hugo Samplefield
Account executive, Samplefield Insurance Agency
Direct: (312) 555-0182

=== Document 2 of 4: Email from insured, 2026-01-16, Claims mailbox ===
From: hugo.fictor@example.net
To: claims@example.com
Date: 2026-01-16
Subject: Follow up on my claim

Hello,

Thanks for your help on the phone.

Correction: the location you have is wrong. The loss happened at Fixture Way and Demo Drive, Synthfield, IL.

I am using my partner's car for now.

I have uploaded the photos through the app.

Thanks,
Hugo Fictor
Cell: (312) 555-0198

=== Document 3 of 4: Police incident summary, 2026-01-19, Uploaded by insured ===
INCIDENT REPORT SUMMARY (copy for insurance purposes)
Agency: Synthfield Police Department
Report number: RPT-556024
Report type: Single-vehicle crash
Date reported: 2026-01-14
Reporting party: Hugo Fictor
Officer: Vik Fakenham-Lowe, badge 7655
Status: Inactive pending leads
Synopsis: Officer responded and documented the scene. Photos taken. Report provided to R/P for insurance purposes.

=== Document 4 of 4: Repair estimate, 01/24/2026, Uploaded by insured ===
Dummer Collision Center
Phone (312) 555-0170
Estimate for: Hugo Fictor
Vehicle: 2018 pickup

Item                       | Qty | Unit price | Amount (USD)
---------------------------+-----+------------+-------------
Frame setup and measure    | 1   | 293.69     | 293.69      
Frame straighten (hour)    | 8   | 78.56      | 628.48      
Wheel alignment            | 1   | 137.09     | 137.09      
Front bumper cover replace | 1   | 556.28     | 556.28      
Hood replace               | 1   | 519.11     | 519.11      
Refinish labor (hour)      | 4   | 58.71      | 234.84      
Subtotal                   |     |            | 2,369.49    
Sales tax                  |     |            | 165.86      

TOTAL ESTIMATE: $2,535.35
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "PA-8235525", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Hugo Fictor", "source_document": 1}, "date_of_loss": {"value": "2026-01-12", "source_document": 1}, "time_of_loss": {"value": "15:40", "source_document": 1}, "loss_location": {"value": "Fixture Way and Demo Drive, Synthfield, IL", "source_document": 2}, "loss_description": {"value": "reversing into a bollard", "source_document": 1}, "police_report_number": {"value": "RPT-556024", "source_document": 3}, "injuries": {"value": "yes", "source_document": 1}, "estimated_amount": {"value": "2535.35", "source_document": 4}, "contact_phone": {"value": "(312) 555-0198", "source_document": 1}, "consistency": [{"field": "loss_location", "documents": [1, 2], "authoritative_document": 2, "rule": "insured_correction_wins"}, {"field": "police_report_number", "documents": [1, 3], "authoritative_document": 3, "rule": "source_of_record_wins"}, {"field": "estimated_amount", "documents": [1, 4], "authoritative_document": 4, "rule": "latest_estimate_wins"}]}`

## b-extract-r3train-1574 (kyc_loan, layout application_first, noise mixed_date_formats, ocr)

```text
=== Document 1 of 8: Application, June 20, 2026, Loan origination system ===
Application reference: LA-2026-373553
Application date: June 19, 2026
Product: Unsecured personal loan
Amount requested: 22,100.00 USD
Purpose: Tuition for a nursing program
Anticipated note date: July 19, 2026
Primary applicant 1
  Name: Quin Mockford
  Date of birth: November 20, 1984
  Home address: 3079 Sample Lane
  City / State / ZIP: Placeholder Springs, CO 00063
  Phone: (312) 555-0188
  Employer: Samplefield Dental Studio
  Position: Office Administrator
  Stated annual income (gross): $42,600.00
Co-applicant 2
  Name: Hugo Trialby
  Date of birth: August 23, 1987
  Home address: 3079 Sample Lane
  City / State / ZIP: Placeholder Springs, CO 00063
  Phone: (702) 555-0183
  Employer: Fakenham-Lowe Coffee Roasters
  Position: Roaster
  Stated annual income (gross): $43,800.00

Housing: Own with mortgage, monthly payment $1,933.64

Liabilities (monthly payments)
Creditor                       | Type           | Balance    | Monthly payment
-------------------------------+----------------+------------+----------------
Notreal Mortgage Company       | Mortgage       | 421,021.35 | 1,933.64       
Placeholt Store Card           | Store card     | 1,409.23   | 53.35          
Mockridge Bank                 | Credit card    | 2,416.28   | 69.23          
Notreal Student Loan Servicing | Student loan   | 38,603.20  | 336.06         
Fixtureson Store Card          | Store card     | 1,793.91   | 61.73          
Synthby Bank                   | Line of credit | 2,846.73   | 81.67          
Testwood Store Card            | Store card     | 433.77     | 25.00          

Assets
  Checking and savings: $30,470.79
  Retirement accounts: $75,513.91

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 2 of 8: Driver's license scan, June 24, 2026, Mobile app upload ===
[scanned copy]
STATE OF CO  DRIVER LICENSE
DL NO: TEST-ID-QJUVR6
Name: QUIN LEE MOCKFORD
DOB: 11/20/1984
ADDRESS: 3079 SAMPLE LANE, PLACE`H0LDER SPRINGS CO 00063
CLASS: D  SEX: M  HGT: 5-06
Issued: 06/20/2009    Expires: 06/20/2017
[image of holder]  [signature]

=== Document 3 of 8: Earnings statement, 06/22/2026, Customer upload portal ===
Samplefield Dental Studio Holdings Inc.
466 Main Street, Placeholder Springs, CO
Employee: Quin Mockford    Employee ID: E63476
Pay period: 1 May 2026 - 31 May 2026
Pay date: 29 May 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 20.48 | 3,550.00 | 17,750.00

Deductions         | Current
-------------------+--------
Federal income tax | 461.79 
Social Security    | 220.10 
Medicare           | 51.48  
State income tax   | 102.82 
401(k)             | 213.00 

Gross pay (current): $3,550.00
Net pay: $2,500.81    Paid by direct deposit
YTD gross: $18,127.24    YTD net: $12,769.86

=== Document 4 of 8: Earnings statement, 06/24/2026, Branch scan ===
Samplefield Dental Studio Holdings Inc.
466 Main Street, Placeholder Springs, CO
Employee: Quin Mockford    Employee ID: E63476
Pay period: April 1, 2026 - April 30, 2026
Pay date: April 30, 2026    Pay frequency: Monthly

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 20.48 | 3,550.00 | 14,200.00
Overtime | 12.28  | 30.72 | 377.24   | 377.24   

Deductions         | Current
-------------------+--------
Federal income tax | 510.86 
Social Security    | 243.49 
Medicare           | 56.94  
State income tax   | 113.74 
401(k)             | 235.63 

Gross pay (current): $3,927.24
Net pay: $2,766.58    Paid by direct deposit
YTD gross: $14,577.24    YTD net: $10,269.03

=== Document 5 of 8: Pay stub, 06/21/2026, Mobile app upload ===
Fakenham-Lowe Coffee Roasters Partners LLC
628 Industrial Parkway, Placeholder Springs, CO
Employee: Hugo Trialby    Employee ID: E63198
Pay period: 2026-05-01 - 2026-05-31
Pay date: 2026-05-29    Pay frequency: Monthly

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 21.06 | 3,650.00 | 18,250.00
Overtime | 3.06   | 31.59 | 96.58    | 96.58    

Deductions         | Current
-------------------+--------
Federal income tax | 441.48 
Social Security    | 232.29 
Medicare           | 54.33  
State income tax   | 157.08 
401(k)             | 187.33 

Gross pay (current): 3,746.58 USD
Net pay: 2,674.07 USD    Paid by direct deposit
YTD gross: 18,346.58 USD    YTD net: 13,094.66 USD

=== Document 6 of 8: Payslip, 2026-06-19, Mobile app upload ===
Fakenham-Lowe Coffee Roasters Partners LLC
628 Industrial Parkway, Placeholder Springs, CO
Employee: Hugo Trialby    Employee ID: E63198
Pay period: 1 Apr 2026 - 30 Apr 2026
Pay date: 30 Apr 2026    Pay frequency: Monthly

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 | 21.06 | 3,650.00 | 14,600.00

Deductions         | Current
-------------------+--------
Federal income tax | 430.10 
Social Security    | 226.30 
Medicare           | 52.93  
State income tax   | 153.03 
401(k)             | 182.50 

Gross pay (current): $3,650.00
Net pay: $2,605.14    Paid by direct deposit
YTD gross: $14,600.00    YTD net: $10,420.59

=== Document 7 of 8: Account statement, 06/19/2026, Email from broker ===
Example Community Bank (specimen)
Account holder(s): Quin Mockford and Hugo Trialby
Checking account ****9195
Statement period: 05/09/2026 to 06/08/2026
Opening balance: $4,165.23

Date       | Description                                 | Debit    | Credit   | Balance 
-----------+---------------------------------------------+----------+----------+---------
05/11/2026 | GROCERY OUTLET #619                         | 45.51    |          | 4,119.72
05/14/2026 | UTILITY CO AUTOPAY                          | 90.71    |          | 4,029.01
05/15/2026 | TESTWOOD STORE CARD PAYMENT                 | 25.00    |          | 4,004.01
05/16/2026 | GROCERY OUTLET #562                         | 164.12   |          | 3,839.89
05/17/2026 | NOTREAL STUDENT LOAN SERVI PAYMENT          | 336.06   |          | 3,503.83
05/17/2026 | TRANSFER TO SAVINGS                         | 500.00   |          | 3,003.83
05/18/2026 | MOCKRIDGE BANK PAYMENT                      | 69.23    |          | 2,934.60
05/18/2026 | TUNEBOX MUSIC                               | 10.99    |          | 2,923.61
05/23/2026 | CELL PHONE AUTOPAY                          | 71.61    |          | 2,852.00
05/23/2026 | FIXTURESON STORE CARD PAYMENT               | 61.73    |          | 2,790.27
05/23/2026 | SYNTHBY BANK PAYMENT                        | 81.67    |          | 2,708.60
05/23/2026 | HARDWARE STORE #803                         | 36.33    |          | 2,672.27
05/24/2026 | PLACEHOLT STORE CARD PAYMENT                | 53.35    |          | 2,618.92
05/24/2026 | ATM WITHDRAWAL                              | 80.00    |          | 2,538.92
05/24/2026 | FUEL STOP #107                              | 68.87    |          | 2,470.05
05/24/2026 | GROCERY OUTLET #440                         | 61.80    |          | 2,408.25
05/25/2026 | ATM WITHDRAWAL                              | 180.00   |          | 2,228.25
05/29/2026 | ACH CREDIT PAYROLL SAMPLEFIELD DENTAL STUDI |          | 2,500.81 | 4,729.06
05/29/2026 | PAYROLL DEP FAKENHAM-LOWE COFFEE ROA        |          | 2,674.07 | 7,403.13
05/31/2026 | PHARMACY #847                               | 29.15    |          | 7,373.98
06/03/2026 | NOTREAL MORTGAGE COMPANY PAYMENT            | 1,933.64 |          | 5,440.34
06/03/2026 | STREAMFLIX                                  | 15.49    |          | 5,424.85
06/03/2026 | CAFE 961                                    | 30.86    |          | 5,393.99
06/04/2026 | GROCERY OUTLET #512                         | 176.40   |          | 5,217.59

Closing balance: $5,217.59

=== Document 8 of 8: Broker cover note, 06/19/2026, Email from broker ===
Date: 2026-06-19
To: Underwriting queue
From: Wren Specimen, loan officer

Attached is the application package for Quin Mockford and Hugo Trialby.
Requested amount is $22,100.00.
Closing and note signing are scheduled for 2026-07-19.
Pay stubs and the bank statement were uploaded by the customer.
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "22100.00", "source_document": 1}, "loan_purpose": {"value": "education", "source_document": 1}, "note_date": {"value": "2026-07-19", "source_document": 1}, "applicants": [{"full_name": {"value": "QUIN LEE MOCKFORD", "source_document": 2}, "date_of_birth": {"value": "1984-11-20", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 2}, "id_document_number": {"value": "TEST-ID-QJUVR6", "source_document": 2}, "address_line1": {"value": "3079 Sample Lane", "source_document": 1}, "city": {"value": "Placeholder Springs", "source_document": 1}, "postcode_or_zip": {"value": "00063", "source_document": 1}, "employer": {"value": "Samplefield Dental Studio", "source_document": 1}}, {"full_name": {"value": "Hugo Trialby", "source_document": 1}, "date_of_birth": {"value": "1987-08-23", "source_document": 1}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "3079 Sample Lane", "source_document": 1}, "city": {"value": "Placeholder Springs", "source_document": 1}, "postcode_or_zip": {"value": "00063", "source_document": 1}, "employer": {"value": "Fakenham-Lowe Coffee Roasters", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Samplefield Dental Studio", "amount": "42600.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Fakenham-Lowe Coffee Roasters", "amount": "43800.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Samplefield Dental Studio Holdings Inc.", "amount": "3550.00", "frequency": "monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Samplefield Dental Studio Holdings Inc.", "amount": "3927.24", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 2, "payer": "Fakenham-Lowe Coffee Roasters Partners LLC", "amount": "3746.58", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Fakenham-Lowe Coffee Roasters Partners LLC", "amount": "3650.00", "frequency": "monthly", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-06-19"}, {"source_document": 2, "type": "identity_document", "date": "2009-06-20"}, {"source_document": 3, "type": "pay_stub", "date": "2026-05-29"}, {"source_document": 4, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-05-29"}, {"source_document": 6, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 7, "type": "bank_statement", "date": "2026-06-08"}, {"source_document": 8, "type": "cover_note", "date": "2026-06-19"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-1998 (kyc_loan, layout application_first, noise duplicate_attachment, ocr)

```text
=== Document 1 of 7: Loan application summary, 2026-08-07, Loan origination system ===
Application reference: LA-2026-884028
Application date: 2026-08-07
Product: Unsecured personal loan
Amount requested: 7,100.00 USD
Purpose: (left blank)
Expected note date: 2026-09-10
Primary applicant 1
  Name: Mara Stubbington
  Date of birth: 1986-05-04
  Home address: 4586 Mock Boulevard
  City / State / ZIP: Exampleport, WA 00019
  Phone: (617) 555-0101
  Employer: Fakenham-Lowe Print Works Co.
  Position: Prepress Technician
  Stated annual income (gross): $45,700.00

Housing: Own with mortgage, monthly payment $1,015.50

Liabilities (monthly payments)
Creditor                   | Type           | Balance    | Monthly payment
---------------------------+----------------+------------+----------------
Notreal Mortgage Servicing | Mortgage       | 129,686.75 | 1,015.50       
Mockridge Bank             | Line of credit | 16,000.81  | 353.85         

Assets
  Checking and savings: $32,881.91
  Retirement accounts: $113,244.80

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 2 of 7: Driver's license scan, 08/09/2026, Mobile app upload ===
STATE OF WA  DRIVER LICENSE
DL NO: TEST-ID-0TN7SS
Name: Mara Stubbington
DOB: 1986-05-04
ADDRESS: 4586 MOCK BOULEVARD, EXAMPLEPORT WA 00019
CLASS: D  SEX: F  HGT: 5-00
Issued: 2006-09-25    Expires: 2014-09-25
[image of holder]  [signature]

=== Document 3 of 7: Earnings statement, 08/10/2026, Customer upload portal ===
Fakenham-Lowe Print Works Co.
574 Corporate Drive, Exampleport, WA
Employee: Mara Stubbington    Employee ID: E66398
Pay period: 2026-07-11 - 2026-07-24
Pay date: 2026-07-24    Pay frequency: Bi-weekly

Earnings | Hours | Rate  | Current  | YTD      
---------+-------+-------+----------+----------
Regular  | 80.00 | 21.97 | 1,757.69 | 26,365.35

Deductions         | Current
-------------------+--------
Federal income tax | 171.56 
Social Security    | 108.98 
Medicare           | 25.49  
State income tax   | 51.67  
401(k)             | 105.46 

Gross pay (current): $1,757.69
Net pay: $1,294.53    Paid by direct deposit
YTD gross: $26,675.34    YTD net: $19,646.40

=== Document 4 of 7: Earnings statement, 08/12/2026, Secure message attachment ===
Fakenham-Lowe Print Works Co.
574 Corporate Drive, Exampleport, WA
Employee: Mara Stubbington    Employee ID: E66398
Pay period: 2026-07-11 - 2026-07-24
Pay date: 2026-07-24    Pay frequency: Bi-weekly

Earnings | Hours | Rate  | Current  | YTD      
---------+-------+-------+----------+----------
Regular  | 80.00 | 21.97 | 1,757.69 | 26,365.35

Deductions         | Current
-------------------+--------
Federal income tax | 171.56 
Social Security    | 108.98 
Medicare           | 25.49  
State income tax   | 51.67  
401(k)             | 105.46 

Gross pay (current): $1,757.69
Net pay: $1,294.53    Paid by direct deposit
YTD gross: $26,675.34    YTD net: $19,646.40

=== Document 5 of 7: Pay stub, 2026-08-11, Email from broker ===
Fakenham-Lowe Print Works Co.
574 Corporate Drive, Exampleport, WA
Employee: Mara Stubbington    Employee ID: E66398
Pay period: 2026-06-27 - 2026-07-10
Pay date: 2026-07-10    Pay frequency: Biweekly

Earnings | Hours | Rate  | Current  | YTD      
---------+-------+-------+----------+----------
Regular  | 80.00 | 21.97 | 1,757.69 | 24,607.66
Overtime | 9.41  | 32.95 | 309.99   | 309.99   

Deductions         | Current
-------------------+--------
Federal income tax | 201.81 
Social Security    | 128.20 
Medicare           | 29.98  
State income tax   | 60.78  
401(k)             | 124.06 

Gross pay (current): $2,067.68
Net pay: $1,522.85    Paid by direct deposit
YTD gross: $24,917.65    YTD net: $18,351.85

=== Document 6 of 7: Account statement, 2026-08-13, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Mara Stubbington
Checking account ****9015
Statement period: 2026-05-28 to 2026-07-27
Opening balance: $2,451.08

Date       | Description                         | Debit    | Credit   | Balance 
-----------+-------------------------------------+----------+----------+---------
2026-05-29 | DIRECT DEP FAKENHAM-LOWE PRINT WORK |          | 1,294.53 | 3,745.61
2026-05-31 | GROCERY OUTLET #235                 | 180.24   |          | 3,565.37
2026-06-03 | NOTREAL MORTGAGE SERVICING PAYMENT  | 1,015.50 |          | 2,549.87
2026-06-03 | GROCERY OUTLET #430                 | 92.55    |          | 2,457.32
2026-06-06 | FUEL STOP #623                      | 65.18    |          | 2,392.14
2026-06-06 | TRANSFER TO SAVINGS                 | 360.00   |          | 2,032.14
2026-06-11 | CLOUDDRIVE STORAGE                  | 2.99     |          | 2,029.15
2026-06-12 | DIRECT DEP FAKENHAM-LOWE PRINT WORK |          | 1,294.53 | 3,323.68
2026-06-16 | CAFE 152                            | 16.46    |          | 3,307.22
2026-06-17 | CELL PHONE AUTOPAY                  | 136.95   |          | 3,170.27
2026-06-18 | GROCERY OUTLET #212                 | 35.42    |          | 3,134.85
2026-06-20 | UTILITY CO AUTOPAY                  | 114.82   |          | 3,020.03
2026-06-21 | MOCKRIDGE BANK PAYMENT              | 353.85   |          | 2,666.18
2026-06-25 | FUEL STOP #359                      | 53.94    |          | 2,612.24
2026-06-26 | DIRECT DEP FAKENHAM-LOWE PRINT WORK |          | 1,294.53 | 3,906.77
2026-07-01 | GROCERY OUTLET #124                 | 205.55   |          | 3,701.22
2026-07-03 | NOTREAL MORTGAGE SERVICING PAYMENT  | 1,015.50 |          | 2,685.72
2026-07-03 | HARDWARE STORE #311                 | 81.17    |          | 2,604.55
2026-07-04 | GROCERY OUTLET #675                 | 134.67   |          | 2,469.88
2026-07-07 | FUEL STOP #241                      | 47.80    |          | 2,422.08
2026-07-08 | PHARMACY #536                       | 9.67     |          | 2,412.41
2026-07-10 | DIRECT DEP FAKENHAM-LOWE PRINT WORK |          | 1,522.85 | 3,935.26
2026-07-10 | GROCERY OUTLET #280                 | 75.58    |          | 3,859.68
2026-07-11 | CLOUDDRIVE STORAGE                  | 2.99     |          | 3,856.69
2026-07-15 | GROCERY OUTLET #617                 | 201.36   |          | 3,655.33
2026-07-17 | CELL PHONE AUTOPAY                  | 136.95   |          | 3,518.38
2026-07-20 | UTILITY CO AUTOPAY                  | 107.40   |          | 3,410.98
2026-07-21 | MOCKRIDGE BANK PAYMENT              | 353.85   |          | 3,057.13
2026-07-21 | PHARMACY #112                       | 28.53    |          | 3,028.60
2026-07-24 | DIRECT DEP FAKENHAM-LOWE PRINT WORK |          | 1,294.53 | 4,323.13

Closing balance: $4,323.13

=== Document 7 of 7: Loan officer note, 08/09/2026, Email from broker ===
Date: 2026-08-09
To: Underwriting queue
From: Tova Demoworth, loan officer

Attached is the application package for Mara Stubbington.
Requested amount is $7,100.00.
Closing and note signing are scheduled for 2026-09-10.
Please review the identity scans; quality is poor on one page.
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "7100.00", "source_document": 1}, "loan_purpose": {"value": "UNKNOWN", "source_document": null}, "note_date": {"value": "2026-09-10", "source_document": 1}, "applicants": [{"full_name": {"value": "Mara Stubbington", "source_document": 2}, "date_of_birth": {"value": "1986-05-04", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 2}, "id_document_number": {"value": "TEST-ID-0TN7SS", "source_document": 2}, "address_line1": {"value": "4586 Mock Boulevard", "source_document": 1}, "city": {"value": "Exampleport", "source_document": 1}, "postcode_or_zip": {"value": "00019", "source_document": 1}, "employer": {"value": "Fakenham-Lowe Print Works Co.", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Fakenham-Lowe Print Works Co.", "amount": "45700.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Fakenham-Lowe Print Works Co.", "amount": "1757.69", "frequency": "biweekly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Fakenham-Lowe Print Works Co.", "amount": "2067.68", "frequency": "biweekly", "basis": "gross", "source_document": 5}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-08-07"}, {"source_document": 2, "type": "identity_document", "date": "2006-09-25"}, {"source_document": 3, "type": "pay_stub", "date": "2026-07-24"}, {"source_document": 4, "type": "pay_stub", "date": "2026-07-24"}, {"source_document": 5, "type": "pay_stub", "date": "2026-07-10"}, {"source_document": 6, "type": "bank_statement", "date": "2026-07-27"}, {"source_document": 7, "type": "cover_note", "date": "2026-08-09"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3train-2248 (fnol, layout voicemail, noise correction, forwarded, mixed_date_formats, stale_reference)

```text
=== Document 1 of 4: Voicemail transcript, 2026-04-13, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received 2026-04-13 08:36, length 1m 16s

Hi, this is Rhea Fakenham-Lowe, my policy number is HO-6459949. I need to report a claim. It happened on 04/11/2026 at about 3:50 pm, at 8320 Trial Parkway, Fixture City, AZ 00017. Basically, a smoke smell in all the clothes. I was at home when it happened. I do not know yet how much of the contents is damaged. No injuries. I think it's going to be about $3,400. Please call me back on (602) 555-0110. Thanks, bye.

Summary tags: new claim; Loss description: a smoke smell in all the clothes

=== Document 2 of 4: Photo index, 2026-04-13, Claims document system ===
Photo index, policy HO-6459949
Uploaded by: field adjuster
Times are when each photo was taken.
# | File         | Taken            | Caption           
--+--------------+------------------+-------------------
1 | IMG_4040.jpg | 2026-04-12 19:52 | Kitchen           
2 | IMG_3526.jpg | 2026-04-13 07:02 | Damaged items     
3 | IMG_2820.jpg | 2026-04-13 18:35 | Close-up of damage
4 | IMG_5441.jpg | 2026-04-13 19:10 | Ceiling soot

=== Document 3 of 4: Email from insured, 2026-04-17, Claims mailbox ===
From: luca@agency.example.com
To: claims@example.com
Date: 2026-04-17
Subject: Fwd: Policy HO-6459949 - update on my claim

Fwd for review.

---------- Forwarded message ----------
From: Luca Notreal <luca@agency.example.com>
Date: 2026-04-17

> From: rhea.fakenhamlowe@example.org
> To: claims@example.com
> Date: 2026-04-17
> Subject: Policy HO-6459949 - update on my claim
>
> Hello,
>
> Following up on the loss I reported.
>
> I need to correct the date of loss. It was actually 2026-04-12, not 2026-04-11.
>
> My old policy number HO-3210040 lapsed when I switched to this policy, in case it shows up on your system.
>
> We have kept the receipts for the hotel and meals since the fire.
>
> I have uploaded the photos through the app.
>
> Thanks,
> Rhea Fakenham-Lowe

=== Document 4 of 4: Contractor estimate, 2026-04-19, Uploaded by insured ===
Fixtureson Fire and Smoke Restoration
Phone (602) 555-0157
Estimate for: Rhea Fakenham-Lowe

Item                           | Qty | Unit price | Amount (USD)
-------------------------------+-----+------------+-------------
Emergency board-up             | 1   | 397.96     | 397.96      
Drywall replace (SF)           | 397 | 4.28       | 1,699.16    
Paint, seal and two coats (SF) | 435 | 1.64       | 713.40      
Subtotal                       |     |            | 2,810.52    

TOTAL ESTIMATE: $2,810.52
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-6459949", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Rhea Fakenham-Lowe", "source_document": 1}, "date_of_loss": {"value": "2026-04-12", "source_document": 3}, "time_of_loss": {"value": "15:50", "source_document": 1}, "loss_location": {"value": "8320 Trial Parkway, Fixture City, AZ 00017", "source_document": 1}, "loss_description": {"value": "a smoke smell in all the clothes", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "2810.52", "source_document": 4}, "contact_phone": {"value": "(602) 555-0110", "source_document": 1}, "consistency": [{"field": "date_of_loss", "documents": [1, 3], "authoritative_document": 3, "rule": "insured_correction_wins"}, {"field": "estimated_amount", "documents": [1, 4], "authoritative_document": 4, "rule": "latest_estimate_wins"}]}`

## b-extract-r3train-1501 (complaint, layout chat, noise changed_request, correction, ocr, quoted_thread)

```text
=== Document 1 of 5: Chat transcript, 04/28/2026, Sampleton National Bank web chat ===
Chat started April 28, 2026 18:12
Yusuf (Sampleton National Bank): Hello, you are chatting with Yusuf. How can I help?
Customer (Kemi Dummer): This is about my Cashback credit card with Sampleton National Bank.
Customer (Kemi Dummer): (card ending 1508)
Customer (Kemi Dummer): I saw that something was wrong on 04/17/2026, when I looked at my statement.
Customer (Kemi Dummer): I phoned you on April 18, 2026 and was told I would need to put my complaint in writing.
Customer (Kemi Dummer): You reported my account as in default to the credit bureaus although it is up to date.
Customer (Kemi Dummer): Because of this I had to ask a relative to help me with the paperwork.
Customer (Kemi Dummer): Please correct my credit file.
Yusuf (Sampleton National Bank): Thank you, I have passed this to our complaints team.

=== Document 2 of 5: Email, May 3, 2026, Complaints mailbox ===
From: Kemi Dummer <kemi7@example.org>
To: complaints@sampleton.example.com
Date: May 3, 2026
Subject: Re: my complaint

I am following up because this is still not sorted out. Sorry, I gave the wrong number before: my card number actually ends in 1580, not 1508.

Kind regards,
Kemi Dummer

=== Document 3 of 5: Email, May 5, 2026, Complaints mailbox ===
From: Kemi Dummer <kemi7@example.org>
To: complaints@sampleton.example.com
Date: 05/05/2026
Subject: Re: Your complaint

I am following up because this is still not sorted out. I am changing my request: I now want an apology and compensation for my time, not my credit file corrected.

Kind regards,
Kemi Dummer
(415) 555-0103

On May 3, 2026, Kemi Dummer wrote:
> From: Kemi Dummer <kemi7@example.org>
> To: complaints@sampleton.example.com
> Date: May 3, 2026
> Subject: Re: my complaint
>
> I am following up because this is still not sorted out. Sorry, I gave the wrong number before: my card number actually ends in 1580, not 1508.
>
> Kind regards,
> Kemi Dummer

=== Document 4 of 5: Email (outbound), 05/12/2026, Customer relations ===
From: Customer Relations <customer.relations@sampleton.example.com>
To: kemi7@example.org
Date: 05/12/2026
Subject: Your complaint

Dear Kemi Dummer,

Thank you for contacting us on April 28, 2026 about your concerns. We have logged your complaint under reference CMP-2026-361361. We aim to resolve complaints as quickly as we can and will keep you updated on our progress.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference.

We are sorry to hear about the problems you have described. A member of our customer relations team, Xia Nullberg, is now handling your complaint.

If you need us to write to you in a different way, for example in large print, please let us know. Please keep this email, as you may need the reference if you contact us again.

Yours sincerely,
Xia Nullberg
Customer Relations
Sampleton National Bank

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 5 of 5: Letter (scanned), 05/21/2026, Post room ===
Kemi Dummer
8479 Synthetic Road
Demo Falls, MN 000`28

05/18/2026

Complaints Department
Sampleton National Bank

Dear Sir or Madam,

I am wr.iting again about my complaint of 04/28/2026. My sister is helping me write this. Please reply in writing. I use this card for most of my day-to-day spending.

Thank you,
Kemi Dummer
```

Gold: `{"complainant_name": {"value": "Kemi Dummer", "source_document": 1}, "account_last4": {"value": "1580", "source_document": 2}, "product": {"value": "Cashback credit card", "source_document": 1}, "firm_reference": {"value": "CMP-2026-361361", "source_document": 4}, "desired_outcome": {"value": "apology_compensation", "source_document": 3}, "issues": [{"issue": "credit_reporting_error", "evidence_quote": "You reported my account as in default to the credit bureaus although it is up to date.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-04-28", "channel": "chat", "party": "customer", "source_document": 1}, {"date": "2026-05-03", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-05-05", "channel": "email", "party": "customer", "source_document": 3}, {"date": "2026-05-12", "channel": "email", "party": "firm", "source_document": 4}, {"date": "2026-05-18", "channel": "letter", "party": "customer", "source_document": 5}], "consistency": [{"field": "desired_outcome", "documents": [1, 3], "authoritative_document": 3, "rule": "latest_customer_statement_wins"}, {"field": "account_last4", "documents": [1, 2], "authoritative_document": 2, "rule": "customer_correction_wins"}]}`

## b-extract-r3train-2259 (fnol, layout broker_email, noise prior_loss_mention)

```text
=== Document 1 of 3: Broker email, September 26, 2026, Broker ===
From: gale.notreal@agency.example.com
To: newclaims@example.com
Date: September 26, 2026
Subject: New loss notice - Tova Trialby - HO-9452477

Hello claims team,

Please set up a new claim for our client below.

Insured: Tova Trialby
Policy: HO-9452477
Date of loss: September 22, 2026
Time of loss: 06:10
Loss location: 9205 Specimen Place, Testville, TX 00039
Loss description: a space heater too close to the curtains
Injuries: Nobody was hurt
Insured's estimate: $14,000
Insured's best contact number: (512) 555-0186

Notes: The insured was at home when it happened. The insured is staying with family until the smell clears.
Rented apartment; renters policy covers contents only.

Prior history: one earlier claim, C238832956, for a stolen bike, closed.

Kind regards,
Gale Notreal
Account executive, Notreal Insurance Agency
Direct: (512) 555-0136

=== Document 2 of 3: Claim acknowledgement, September 26, 2026, Claims system ===
Dear Tova Trialby,

Thank you for reporting your loss. We have opened claim CLM-2026-535893 under policy HO-9452477. Your claim is assigned to Cyrus Specimen, who will contact you within one business day. You can reach your adjuster directly on (512) 555-0109.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Claims Service Team

=== Document 3 of 3: Photo index, September 26, 2026, Claims document system ===
Photo index for claim CLM-2026-535893
Uploaded by: insured via mobile app
Times are when each photo was taken.
# | File         | Taken                    | Caption           
--+--------------+--------------------------+-------------------
1 | IMG_7563.jpg | September 24, 2026 15:02 | Wider view        
2 | IMG_3577.jpg | September 24, 2026 17:46 | Ceiling soot      
3 | IMG_2992.jpg | September 25, 2026 09:38 | Close-up of damage
4 | IMG_8453.jpg | September 25, 2026 11:46 | Ceiling soot
```

Gold: `{"policy_number": {"value": "HO-9452477", "source_document": 1}, "claim_number": {"value": "CLM-2026-535893", "source_document": 2}, "insured_name": {"value": "Tova Trialby", "source_document": 1}, "date_of_loss": {"value": "2026-09-22", "source_document": 1}, "time_of_loss": {"value": "06:10", "source_document": 1}, "loss_location": {"value": "9205 Specimen Place, Testville, TX 00039", "source_document": 1}, "loss_description": {"value": "a space heater too close to the curtains", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "14000.00", "source_document": 1}, "contact_phone": {"value": "(512) 555-0186", "source_document": 1}, "consistency": []}`

## b-extract-r3train-1472 (submission, layout abbrev, noise none)

```text
=== Document 1 of 5: Broker covering email, 03/31/2026, submissions inbox ===
From: Dee Notreal <dnotreal@example.com>
To: submissions@example.com
Date: 03/31/2026
Subject: New business submission - Trialby Equipment Rental Corp. - eff 06/01/2026

Hi Cyrus,

Please find attached our new business submission for Trialby Equipment Rental Corp., which operates construction equipment rental yards from 24 locations.

Lines requested: Property, Commercial Auto, GL, Commercial Umbrella
Proposed effective date: 06/01/2026
Requesting a loss limit of $22,400,000.00 per occurrence and $44,800,000.00 in the annual aggregate for flood and earthquake.
The workers compensation stays with the incumbent and is not part of this submission.

Exposures:
- Commercial auto: 47 power units (26 light trucks and vans, 21 box trucks); radius under 50 miles.
- Property: building, contents and business income values per the attached schedule.
- General liability: annual gross sales $87,650,000.00; 24 premises.
- Umbrella: over the general liability, auto liability and employers liability; follow form.
Loss runs for the general liability are requested from the incumbent and will follow.

Risk details:
- Recent acquisitions are included in the schedule.
- Roofs replaced at the two oldest buildings in the last five years.
- Several locations are leased; the leases make the insured responsible for insuring the building.

Attachments: Schedule of values; Commercial Auto loss run; Commercial Property loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Dee Notreal
Lanternhill Brokerage Group
(415) 555-0124

=== Document 2 of 5: Schedule of values, 03/31/2026, email attachment ===
Schedule of Values: Trialby Equipment Rental Corp.
Values in USD

Loc | Address                                        | Const                   | Occ          | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE     | TIV       
----+------------------------------------------------+-------------------------+--------------+------+------+---------+------------+------------+-----------+-----------
1   | 6387 Placeholder Avenue, Mockburg, PA 00081    | Masonry                 | Office       | 2013 | 3    | Full    | 2,035,000  | 234,000    | 517,000   | 2,786,000 
2   | 5041 Stub Close, Demo Falls, MN 00090          | Joisted Masonry         | Office       | 1964 | 1    | Yes     | 211,000    | 45,000     | 43,000    | 299,000   
3   | 6944 Placeholder Avenue, Exampleport, WA 00038 | ISO 2 - Joisted Masonry | Warehouse    | 1995 | 1    | Partial | 2,418,000  | 2,670,000  | 447,000   | 5,535,000 
4   | 438 Stub Close, Synthfield, IL 00067           | Masonry Non-Combustible | Showroom     | 1986 | 1    |         | 1,662,000  | 1,242,000  | 281,000   | 3,185,000 
5   | 2140 Placeholder Avenue, Demo Falls, MN 00005  | ISO 2 - Joisted Masonry | Garage       | 1981 | 1    | 100%    | 2,169,000  | 696,000    | 232,000   | 3,097,000 
6   | 9549 Fixture Way, Demo Falls, MN 00022         | ISO 2 - Joisted Masonry | Garage       | 2020 | 2    | Full    | 507,000    | 223,000    | 0         | 730,000   
7   | 2811 Dummy Terrace, Exampleport, WA 00059      | Frame                   | Vacant       | 2012 | 1    | Yes     | 1,839,000  | 0          | 0         | 1,839,000 
8   | 484 Stub Close, Sampleton, OH 00044            | Masonry Non-Combustible | Office       | 2020 | 5    | No      | 757,000    | 118,000    | 293,000   | 1,168,000 
9   | 539 Synthetic Road, Fixture City, AZ 00064     | Masonry Non-Combustible | Garage       | 2010 | 1    | P       | 705,000    | 424,000    | 105,000   | 1,234,000 
10  | 1979 Stub Close, Stubbsville, GA 00024         | Masonry Non-Combustible | Garage       | 1975 | 1    | P       | 2,990,000  | 793,000    | 1,114,000 | 4,897,000 
11  | 6497 Specimen Place, Synthfield, IL 00098      | Frame                   | Garage       | 1960 |      | P       | 3,173,000  | 1,121,000  | 1,191,000 | 5,485,000 
12  | 8748 Synthetic Road, Exampleport, WA 00043     | ISO 6 - Fire Resistive  | Warehouse    | 1967 | 1    | Yes     | 1,590,000  | 1,263,000  | 68,000    | 2,921,000 
13  | 2853 Sample Lane, Stubbsville, GA 00028        | ISO 6 - Fire Resistive  | Office       | 2014 | 5    | P       | 1,433,000  | 324,000    | 168,000   | 1,925,000 
14  | 1426 Sample Lane, Notrealton, NC 00039         | Joisted Masonry         | Garage       | 1963 | 1    | None    | 584,000    | 414,000    | 201,000   | 1,199,000 
15  | 7662 Mock Boulevard, Mockburg, PA 00025        | Frame                   | Machine Shop | 1995 | 1    | None    | 996,000    | 820,000    | 152,000   | 1,968,000 
16  | 9841 Specimen Place, Testville, TX 00071       | Joisted Masonry         | Office       |      | 3    | Full    | 412,000    | 72,000     | 103,000   | 587,000   
17  | 397 Dummy Terrace, Mockburg, PA 00080          | Non-Combustible         | Machine Shop | 1999 | 1    | 100%    | 1,224,000  | 743,000    | 481,000   | 2,448,000 
18  | 5489 Specimen Place, Fixture City, AZ 00056    | Modified Fire Resistive | Warehouse    | 2006 | 1    | Partial | 655,000    | 377,000    | 127,000   | 1,159,000 
19  | 623 Stub Close, Exampleport, WA 00057          | Metal Building          | Garage       | 1991 | 1    | Yes     | 2,953,000  | 1,310,000  | 1,167,000 | 5,430,000 
20  | 974 Example Street, Mockburg, PA 00088         | Masonry                 | Office       | 1960 | 1    | Full    | 1,545,000  | 222,000    | 467,000   | 2,234,000 
21  | 505 Example Street, Mockburg, PA 00051         | Metal Building          | Warehouse    | 1967 | 2    | P       | 2,549,000  | 2,081,000  | 915,000   | 5,545,000 
22  | 5295 Test Court, Mockburg, PA 00072            | Metal Building          | Showroom     | 1982 | 1    | None    | 294,000    | 171,000    | 34,000    | 499,000   
23  | 558 Synthetic Road, Synthfield, IL 00068       | ISO 6 - Fire Resistive  | Warehouse    | 2015 | 2    | Full    | 2,972,000  | 1,525,000  | 555,000   | 5,052,000 
24  | 2133 Sample Lane, Demo Falls, MN 00004         | Modified Fire Resistive | Office       | 2002 | 6    | 100%    | 376,000    | 53,000     | 145,000   | 574,000   
    | TOTAL                                          |                         |              |      |      |         | 36,049,000 | 16,941,000 | 8,806,000 | 61,796,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Auto loss run, 03/11/2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL AUTO
Named insured: Trialby Equipment Rental Corp.
Policy: BAP9844040   Terms: 06/01/2021 to 06/01/2026
Valued as of: 03/11/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 6      | 81,575.55  | 0.00      | 81,575.55 
2022-2023 | 2      | 19,647.23  | 1,849.76  | 21,496.99 
2023-2024 | 3      | 115,715.00 | 0.00      | 115,715.00
2024-2025 | 2      | 42,163.08  | 0.00      | 42,163.08 
2025-2026 | 3      | 35,988.09  | 55,391.61 | 91,379.70 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                                     | Status   | Paid       | Reserve    | Incurred  
---------+-----------+--------------+-------------------------------------------------+----------+------------+------------+-----------
AU217560 | 2023-2024 | 01/14/2024   | Vehicle stolen from yard                        | Closed   | $43,902.00 | $0.00      | $43,902.00
AU229387 | 2024-2025 | 07/28/2024   | Insured vehicle rear-ended at light             | Closed   | $41,348.08 | $0.00      | $41,348.08
AU243763 | 2021-2022 | 06/12/2021   | Vehicle stolen from yard                        | Closed   | $4,348.95  | $0.00      | $4,348.95 
AU363759 | 2025-2026 | 06/13/2025   | Insured vehicle struck while parked at job site | Open     | $0.00      | $7,371.80  | $7,371.80 
AU390690 | 2021-2022 | 01/09/2022   | Windshield breakage                             | Closed   | $614.83    | $0.00      | $614.83   
AU420380 | 2023-2024 | 02/26/2024   | Box truck rear-ended stopped vehicle            | Closed   | $20,873.00 | $0.00      | $20,873.00
AU462350 | 2021-2022 | 11/22/2021   | Windshield breakage                             | Closed   | $1,685.00  | $0.00      | $1,685.00 
AU506365 | 2024-2025 | 07/20/2024   | Windshield cracked by road debris               | Closed   | $815.00    | $0.00      | $815.00   
AU618911 | 2025-2026 | 12/18/2025   | Insured vehicle rear-ended at light             | Closed   | $30,707.42 | $0.00      | $30,707.42
AU665535 | 2022-2023 | 08/27/2022   | Parked vehicle struck                           | Closed   | $7,148.00  | $0.00      | $7,148.00 
AU668358 | 2021-2022 | 06/16/2021   | Side-impact collision turning left              | Closed   | $50,661.77 | $0.00      | $50,661.77
AU688973 | 2021-2022 | 05/18/2022   | Rear-end collision                              | Closed   | $23,762.00 | $0.00      | $23,762.00
AU718448 | 2023-2024 | 05/01/2024   | Insured van rear-ended in traffic               | Closed   | $50,940.00 | $0.00      | $50,940.00
AU736075 | 2022-2023 | 04/25/2023   | Service van stolen overnight                    | Reopened | $12,499.23 | $1,849.76  | $14,348.99
AU853411 | 2025-2026 | 11/15/2025   | Insured van rear-ended in traffic               | Open     | $5,280.67  | $48,019.81 | $53,300.48
AU996697 | 2021-2022 | 02/02/2022   | Windshield cracked by road debris               | Closed   | $503.00    | $0.00      | $503.00   

Claims: 16   Total paid: 295,088.95   Total reserve: 57,241.37

=== Document 4 of 5: Commercial Property loss run, 03/11/2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Trialby Equipment Rental Corp.
Policy: CPP6523839   Terms: 06/01/2021 to 06/01/2026
Valued as of: 03/11/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 0      | 0.00      | 0.00    | 0.00     
2022-2023 | 2      | 54,777.59 | 0.00    | 54,777.59
2023-2024 | 0      | 0.00      | 0.00    | 0.00     
2024-2025 | 1      | 29,730.56 | 0.00    | 29,730.56
2025-2026 | 1      | 82,777.41 | 0.00    | 82,777.41

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status | Paid      | Reserve | Incurred 
----------+-----------+--------------+---------------------------------------+--------+-----------+---------+----------
PR-166192 | 2022-2023 | 09/15/2022   | Burglary - forced entry, tools stolen | CLOSED | 8,531.59  | 0.00    | 8,531.59 
PR-404391 | 2024-2025 | 01/05/2025   | Vehicle struck storefront             | CLOSED | 29,730.56 | 0.00    | 29,730.56
PR-905458 | 2022-2023 | 12/09/2022   | Frozen pipes during cold snap         | CLOSED | 46,246.00 | 0.00    | 46,246.00
PR-940689 | 2025-2026 | 02/11/2026   | Freeze-up of plumbing in vacant unit  | CLOSED | 82,777.41 | 0.00    | 82,777.41

Claims: 4   Total paid: 167,285.56   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 03/31/2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium    
---------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Auto      | Testbridge Specialty Insurance     | 06/01/2025         | $1,000,000 CSL          | $167,200.00
Commercial Property  | Demo Fire and Marine Insurance Co. | 06/01/2025         | $61,800,000.00          | $53,000.00 
General Liability    | Placeholder Casualty Insurance Co. | 06/01/2025         | $1,000,000 / $2,000,000 | $161,600.00
Umbrella             | Example Mutual Insurance Co.       | 06/01/2025         | $5,000,000              | $20,300.00 
Workers Compensation | Sample Indemnity Company           | 06/01/2025         | Statutory / $1,000,000  | $164,000.00
```

Gold: `{"insured_name": {"value": "Trialby Equipment Rental Corp.", "source_document": 1}, "broker_name": {"value": "Lanternhill Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-06-01", "source_document": 1}, "line_of_business": {"value": "Property, Commercial Auto, GL, Commercial Umbrella", "source_document": 1}, "requested_limit": {"value": "22400000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "6387 Placeholder Avenue, Mockburg, PA 00081", "construction": "Masonry", "occupancy": "Office", "year_built": "2013", "stories": "3", "sprinklered": "yes", "building_value": "2035000.00", "contents_value": "234000.00", "business_income_value": "517000.00", "source_document": 2}, {"location_number": "2", "address": "5041 Stub Close, Demo Falls, MN 00090", "construction": "Joisted Masonry", "occupancy": "Office", "year_built": "1964", "stories": "1", "sprinklered": "yes", "building_value": "211000.00", "contents_value": "45000.00", "business_income_value": "43000.00", "source_document": 2}, {"location_number": "3", "address": "6944 Placeholder Avenue, Exampleport, WA 00038", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1995", "stories": "1", "sprinklered": "partial", "building_value": "2418000.00", "contents_value": "2670000.00", "business_income_value": "447000.00", "source_document": 2}, {"location_number": "4", "address": "438 Stub Close, Synthfield, IL 00067", "construction": "Masonry Non-Combustible", "occupancy": "Showroom", "year_built": "1986", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "1662000.00", "contents_value": "1242000.00", "business_income_value": "281000.00", "source_document": 2}, {"location_number": "5", "address": "2140 Placeholder Avenue, Demo Falls, MN 00005", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Garage", "year_built": "1981", "stories": "1", "sprinklered": "yes", "building_value": "2169000.00", "contents_value": "696000.00", "business_income_value": "232000.00", "source_document": 2}, {"location_number": "6", "address": "9549 Fixture Way, Demo Falls, MN 00022", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Garage", "year_built": "2020", "stories": "2", "sprinklered": "yes", "building_value": "507000.00", "contents_value": "223000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "7", "address": "2811 Dummy Terrace, Exampleport, WA 00059", "construction": "Frame", "occupancy": "Vacant", "year_built": "2012", "stories": "1", "sprinklered": "yes", "building_value": "1839000.00", "contents_value": "0.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "8", "address": "484 Stub Close, Sampleton, OH 00044", "construction": "Masonry Non-Combustible", "occupancy": "Office", "year_built": "2020", "stories": "5", "sprinklered": "no", "building_value": "757000.00", "contents_value": "118000.00", "business_income_value": "293000.00", "source_document": 2}, {"location_number": "9", "address": "539 Synthetic Road, Fixture City, AZ 00064", "construction": "Masonry Non-Combustible", "occupancy": "Garage", "year_built": "2010", "stories": "1", "sprinklered": "partial", "building_value": "705000.00", "contents_value": "424000.00", "business_income_value": "105000.00", "source_document": 2}, {"location_number": "10", "address": "1979 Stub Close, Stubbsville, GA 00024", "construction": "Masonry Non-Combustible", "occupancy": "Garage", "year_built": "1975", "stories": "1", "sprinklered": "partial", "building_value": "2990000.00", "contents_value": "793000.00", "business_income_value": "1114000.00", "source_document": 2}, {"location_number": "11", "address": "6497 Specimen Place, Synthfield, IL 00098", "construction": "Frame", "occupancy": "Garage", "year_built": "1960", "stories": "UNKNOWN", "sprinklered": "partial", "building_value": "3173000.00", "contents_value": "1121000.00", "business_income_value": "1191000.00", "source_document": 2}, {"location_number": "12", "address": "8748 Synthetic Road, Exampleport, WA 00043", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1967", "stories": "1", "sprinklered": "yes", "building_value": "1590000.00", "contents_value": "1263000.00", "business_income_value": "68000.00", "source_document": 2}, {"location_number": "13", "address": "2853 Sample Lane, Stubbsville, GA 00028", "construction": "ISO 6 - Fire Resistive", "occupancy": "Office", "year_built": "2014", "stories": "5", "sprinklered": "partial", "building_value": "1433000.00", "contents_value": "324000.00", "business_income_value": "168000.00", "source_document": 2}, {"location_number": "14", "address": "1426 Sample Lane, Notrealton, NC 00039", "construction": "Joisted Masonry", "occupancy": "Garage", "year_built": "1963", "stories": "1", "sprinklered": "no", "building_value": "584000.00", "contents_value": "414000.00", "business_income_value": "201000.00", "source_document": 2}, {"location_number": "15", "address": "7662 Mock Boulevard, Mockburg, PA 00025", "construction": "Frame", "occupancy": "Machine Shop", "year_built": "1995", "stories": "1", "sprinklered": "no", "building_value": "996000.00", "contents_value": "820000.00", "business_income_value": "152000.00", "source_document": 2}, {"location_number": "16", "address": "9841 Specimen Place, Testville, TX 00071", "construction": "Joisted Masonry", "occupancy": "Office", "year_built": "UNKNOWN", "stories": "3", "sprinklered": "yes", "building_value": "412000.00", "contents_value": "72000.00", "business_income_value": "103000.00", "source_document": 2}, {"location_number": "17", "address": "397 Dummy Terrace, Mockburg, PA 00080", "construction": "Non-Combustible", "occupancy": "Machine Shop", "year_built": "1999", "stories": "1", "sprinklered": "yes", "building_value": "1224000.00", "contents_value": "743000.00", "business_income_value": "481000.00", "source_document": 2}, {"location_number": "18", "address": "5489 Specimen Place, Fixture City, AZ 00056", "construction": "Modified Fire Resistive", "occupancy": "Warehouse", "year_built": "2006", "stories": "1", "sprinklered": "partial", "building_value": "655000.00", "contents_value": "377000.00", "business_income_value": "127000.00", "source_document": 2}, {"location_number": "19", "address": "623 Stub Close, Exampleport, WA 00057", "construction": "Metal Building", "occupancy": "Garage", "year_built": "1991", "stories": "1", "sprinklered": "yes", "building_value": "2953000.00", "contents_value": "1310000.00", "business_income_value": "1167000.00", "source_document": 2}, {"location_number": "20", "address": "974 Example Street, Mockburg, PA 00088", "construction": "Masonry", "occupancy": "Office", "year_built": "1960", "stories": "1", "sprinklered": "yes", "building_value": "1545000.00", "contents_value": "222000.00", "business_income_value": "467000.00", "source_document": 2}, {"location_number": "21", "address": "505 Example Street, Mockburg, PA 00051", "construction": "Metal Building", "occupancy": "Warehouse", "year_built": "1967", "stories": "2", "sprinklered": "partial", "building_value": "2549000.00", "contents_value": "2081000.00", "business_income_value": "915000.00", "source_document": 2}, {"location_number": "22", "address": "5295 Test Court, Mockburg, PA 00072", "construction": "Metal Building", "occupancy": "Showroom", "year_built": "1982", "stories": "1", "sprinklered": "no", "building_value": "294000.00", "contents_value": "171000.00", "business_income_value": "34000.00", "source_document": 2}, {"location_number": "23", "address": "558 Synthetic Road, Synthfield, IL 00068", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "2015", "stories": "2", "sprinklered": "yes", "building_value": "2972000.00", "contents_value": "1525000.00", "business_income_value": "555000.00", "source_document": 2}, {"location_number": "24", "address": "2133 Sample Lane, Demo Falls, MN 00004", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "2002", "stories": "6", "sprinklered": "yes", "building_value": "376000.00", "contents_value": "53000.00", "business_income_value": "145000.00", "source_document": 2}], "losses": [{"date_of_loss": "2021-06-12", "cause": "Vehicle stolen from yard", "paid": "4348.95", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2021-06-16", "cause": "Side-impact collision turning left", "paid": "50661.77", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2021-11-22", "cause": "Windshield breakage", "paid": "1685.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2022-01-09", "cause": "Windshield breakage", "paid": "614.83", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2022-02-02", "cause": "Windshield cracked by road debris", "paid": "503.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2022-05-18", "cause": "Rear-end collision", "paid": "23762.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2022-08-27", "cause": "Parked vehicle struck", "paid": "7148.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2022-09-15", "cause": "Burglary - forced entry, tools stolen", "paid": "8531.59", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 4}, {"date_of_loss": "2022-12-09", "cause": "Frozen pipes during cold snap", "paid": "46246.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 4}, {"date_of_loss": "2023-04-25", "cause": "Service van stolen overnight", "paid": "12499.23", "reserved": "1849.76", "status": "reopened", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2024-01-14", "cause": "Vehicle stolen from yard", "paid": "43902.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2024-02-26", "cause": "Box truck rear-ended stopped vehicle", "paid": "20873.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2024-05-01", "cause": "Insured van rear-ended in traffic", "paid": "50940.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2024-07-20", "cause": "Windshield cracked by road debris", "paid": "815.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2024-07-28", "cause": "Insured vehicle rear-ended at light", "paid": "41348.08", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2025-01-05", "cause": "Vehicle struck storefront", "paid": "29730.56", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 4}, {"date_of_loss": "2025-06-13", "cause": "Insured vehicle struck while parked at job site", "paid": "0.00", "reserved": "7371.80", "status": "open", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2025-11-15", "cause": "Insured van rear-ended in traffic", "paid": "5280.67", "reserved": "48019.81", "status": "open", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2025-12-18", "cause": "Insured vehicle rear-ended at light", "paid": "30707.42", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 3}, {"date_of_loss": "2026-02-11", "cause": "Freeze-up of plumbing in vacant unit", "paid": "82777.41", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-11", "source_document": 4}], "totals": {"location_count": "24", "total_building": "36049000.00", "total_contents": "16941000.00", "total_business_income": "8806000.00", "total_insured_value": "61796000.00", "loss_count": "20", "total_paid": "462374.51", "total_reserved": "57241.37", "total_incurred": "519615.88"}, "consistency": []}`

## b-extract-r3train-0616 (submission, layout abbrev, noise duplicate_attachment, ocr)

```text
=== Document 1 of 5: Broker covering email, 2 Jun 2026, submissions inbox ===
From: Farah Mockridge <fmockridge@example.com>
To: submissions@example.com
Date: 2 Jun 2026
Subject: New business submission - Demoworth Foods Inc. - eff 1 Jul 2026

Hi Ivo,

Please find attached our new business submission for Demoworth Foods Inc., which operates wholesale bakery and food distribution from 25 locations.

Lines requested: Commercial Property
Proposed effective date: 1 Jul 2026
Requesting a loss limit of $17,000,000.00 per occurrence and $34,000,000.00 in the annual aggregate for flood and earthquake.
The general liability and workers compensation stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- Values were trended this year; the insured will sign a statement of values.
- Recent acquisitions are included in the schedule.
- Insured carries its own maintenance staff and a written loss control program.
- Roofs replaced at the two oldest buildings in the last five years.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
Loss runs are currently valued; let me know if you need anything else.

Thanks,
Farah Mockridge
Ridgeway Specialty Brokers
(312) 555-0101

=== Document 2 of 5: Schedule of values, 2 Jun 2026, email attachment ===
STATEMENT OF VALUES - Demoworth Foods Inc.
Values in USD

Loc | Address                                            | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg       | BPP        | BI/EE     | TIV       
----+----------------------------------------------------+-------------------------+---------------------+------+------+---------+------------+------------+-----------+-----------
001 | 7370 Example Street, Demo Falls, MN 00054          | Tilt-up Concrete        | Distribution Center | 2001 | 1    | None    | 2,864,000  | 3,071,000  | 632,000   | 6,567,000 
002 | 8246 Example Street, Exampleport, WA 00031         | ISO 3 - Non-Combustible | Distribution Center | 1987 | 2    | N       | 1,726,000  | 1,639,000  | 68,000    | 3,433,000 
003 | 4991 Demo Drive, Mockburg, PA 00025                | ISO 6 - Fire Resistive  | Distribution Center | 1965 | 1    | 100%    | 1,386,000  | 1,153,000  | 489,000   | 3,028,000 
004 | 1018 Dummy Terrace, Fixture City, AZ 00021         | Masonry Non-Combustible | Distribution Center | 1987 | 1    | No      | 1,066,000  | 685,000    | 56,000    | 1,807,000 
005 | 140 Dummy Terrace, Fixture City, AZ 00096          | Frame                   | Distribution Center | 1994 | 1    | Yes     | 2,171,000  | 2,021,000  | 378,000   | 4,570,000 
006 | 3457 Synthetic Road, Placeholder Springs, CO 00027 | ISO 3 - Non-Combustible | Distribution Center | 1983 | 1    | P       | 3,056,000  | 3,939,000  | 546,000   | 7,541,000 
007 | 4077 Placeholder Avenue, Notrealton, NC 00061      | Masonry Non-Combustible | Food Processing     | 2006 | 1    | Yes     | 401,000    | 526,000    | 14,000    | 941,000   
008 | 1962 Synthetic Road, Fixture City, AZ 00060        | Masonry Non-Combustible | Food Processing     | 1947 | 2    | N       | 1,215,000  | 663,000    | 52,000    | 1,930,000 
009 | 6691 Fixture Way, Sampleton, OH 00069              | Tilt-up Concrete        | Food Processing     | 1974 | 1    | Y       | 494,000    | 423,000    | 92,000    | 1,009,000 
010 | 6688 Placeholder Avenue, Demo Falls, MN 00030      | Tilt-up Concrete        | Cold Storage        | 2006 | 1    | Full    | 3,871,000  | 3,295,000  | 1,195,000 | 8,361,000 
011 | 7210 Demo Drive, Fixture City, AZ 00019            | Masonry                 | Food Processing     | 2002 | 1    | 100%    | 3,092,000  | 2,523,000  | 208,000   | 5,823,000 
012 | 8624 Test Court, Sampleton, OH 00022               | Non-Combustible         | Distribution Center | 1969 | 2    | N       | 1,253,000  | 707,000    | 368,000   | 2,328,000 
013 | 8391 Stub Close, Mockburg, PA 00054                | Joisted Masonry         | Distribution Center | 1981 | 1    | P       | 1,038,000  | 940,000    | 106,000   | 2,084,000 
014 | 8845 Trial Parkway, Sampleton, OH 00014            | ISO 6 - Fire Resistive  | Distribution Center | 1966 | 2    | Y       | 1,861,000  | 1,505,000  | 403,000   | 3,769,000 
015 | 4054 Mock Boulevard, Exampleport, WA 00048         | Masonry Non-Combustible | Warehouse           | 2020 | 1    | Full    | 456,000    | 634,000    | 166,000   | 1,256,000 
016 | 8298 Mock Boulevard, Exampleport, WA 00032         | Masonry                 | Food Processing     | 1935 | 1    | Yes     | 1,792,000  | 2,282,000  | 166,000   | 4,240,000 
017 | 4033 Test Court, Placeholder Springs, CO 00035     | Modified Fire Resistive | Food Processing     | 1969 | 1    | No      | 2,890,000  | 3,679,000  | 969,000   | 7,538,000 
018 | 6218 Fixture Way, Exampleport, WA 00043            | Masonry Non-Combustible | Food Processing     | 2004 | 1    | Yes     | 409,000    | 351,000    | 116,000   | 876,000   
019 | 5383 Synthetic Road, Sampleton, OH 00015           | Tilt-up Concrete        | Cold Storage        | 1993 | 1    | Partial | 1,506,000  | 1,802,000  | 382,000   | 3,690,000 
020 | 6909 Trial Parkway, Notrealton, NC 00095           | Masonry Non-Combustible | Food Processing     | 1959 | 1    | Y       | 1,160,000  | 940,000    | 357,000   | 2,457,000 
021 | 6965 Trial Parkway, Testville, TX 00043            | ISO 6 - Fire Resistive  | Food Processing     | 1962 | 1    | Partial | 3,032,000  | 2,312,000  | 677,000   | 6,021,000 
022 | 6970 Dummy Terrace, Stubbsville, GA 00049          | Fire Resistive          | Cold Storage        | 1988 | 1    | Partial | 916,000    | 926,000    | 316,000   | 2,158,000 
023 | 1679 Specimen Place, Sampleton, OH 00055           | Masonry Non-Combustible | Warehouse           | 1989 | 1    | Y       | 1,572,000  | 1,682,000  | 332,000   | 3,586,000 
024 | 4764 Example Street, Stubbsville, GA 00059         | Masonry                 | Food Processing     | 1989 | 1    | Y       | 407,000    | 371,000    | 56,000    | 834,000   
025 | 4246 Synthetic Road, Fixture City, AZ 00099        | Joisted Masonry         | Warehouse           | 2000 | 2    | Partial | 312,000    | 385,000    | 58,000    | 755,000   
    | TOTAL                                              |                         |                     |      |      |         | 39,946,000 | 38,454,000 | 8,202,000 | 86,602,000

=== Document 3 of 5: Commercial Property loss run, 14 Apr 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Demoworth Foods Inc.
Policy: CP7403402   Terms: 1 Jul 202l to 1 Jul 2026
Valued as of: 14 Apr 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 0      | 0.00       | 0.00     | 0.00      
2022-2023 | 4      |' 171,766.30 | 5,440.00 | 17.7,206.30
2023-2024 | 0      | 0.00       | 0.00     | 0.00      
2024-2025 | 3      | 68,273.82  | 0.00     | 68,273.82 
2'025-2026 | 1      | 79,368.00  | 0.00     | 79,368.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                               | Status | Paid       | Reserve  | Incurred  
---------+-----------+--------------+-------------------------------------------+--------+------------+----------+-----------
PR178269 | 2022-2023 | 27 Feb 2023  | Electrical fire in office area            | CLOSED | 55,502.00  | 0.00     | 55,502.00 
PR232700 | 2024-2025 | 1 Aug 2024   | Dishwasher hose leak, floor damage        | CLOSED | 4,765.00   | 0.00     | 4,765.00  
PR444089 | 2022-2023 | 26 Mar 2023  | Water heater tank failure                 | CLOSED | 6,921.30   | 0.00     | 6,921.30  
PR571775 | 2025-2026 | 20 Mar 2026  | Canopy collapse under ice and snow        | CLOSED | 79,368.00  | 0.00     | 79,368.00 
PR640084 | 2024-2025 | 25 Aug 2024  | Break-in through rear door, stock stolen  | CLOSED | 4,640.00   | 0.00     | 4,640.00  
PR662196 | 2024-2025 | 24 Sep 2024  | Spoilage after refrigeration unit failure | CLOSED | 58,868.82  | 0.00     | 58,868.82 
PR737212 | 2022-2023 | 16 Aug 2022  | Fire - electrical panel                   | CLOSED | 100,801.00 | 0.00     | 100,801.00
PR789435 | 2022-2023 | 27 Jan 2023  | Sprinkler riser fitting failure           | REOPEN | 8,542.00   | 5,440.00 | 13,982.00 

Claims: 8   Total paid: 319,408.12   Total reserve: 5,440.00

=== Document 4 of 5: Prior coverage summary, 2 Jun 2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium    
---------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Property  | Demo Fire and Marine Insurance Co. | 1 Jul 2025         | $86,600,000.00          | $147,100.00
General Liability    | Example Mutual Insurance Co.       | 1 Jul 2025         | $1,000,000 / $2,000,000 | $213,500.00
Workers Compensation | Sample Indemnity Company           | 1 Jul 2025         | Statutory / $1,000,000  | $240,600.00

=== Document 5 of 5: Commercial Property loss run, 14 Apr 2026, email attachment (duplicate) ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Demoworth Foods Inc.
Policy: CP7403402   Terms: 1 Jul 202l to 1 Jul 2026
Valued as of: 14 Apr 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve  | Incurred  
----------+--------+------------+----------+-----------
2021-2022 | 0      | 0.00       | 0.00     | 0.00      
2022-2023 | 4      |' 171,766.30 | 5,440.00 | 17.7,206.30
2023-2024 | 0      | 0.00       | 0.00     | 0.00      
2024-2025 | 3      | 68,273.82  | 0.00     | 68,273.82 
2'025-2026 | 1      | 79,368.00  | 0.00     | 79,368.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                               | Status | Paid       | Reserve  | Incurred  
---------+-----------+--------------+-------------------------------------------+--------+------------+----------+-----------
PR178269 | 2022-2023 | 27 Feb 2023  | Electrical fire in office area            | CLOSED | 55,502.00  | 0.00     | 55,502.00 
PR232700 | 2024-2025 | 1 Aug 2024   | Dishwasher hose leak, floor damage        | CLOSED | 4,765.00   | 0.00     | 4,765.00  
PR444089 | 2022-2023 | 26 Mar 2023  | Water heater tank failure                 | CLOSED | 6,921.30   | 0.00     | 6,921.30  
PR571775 | 2025-2026 | 20 Mar 2026  | Canopy collapse under ice and snow        | CLOSED | 79,368.00  | 0.00     | 79,368.00 
PR640084 | 2024-2025 | 25 Aug 2024  | Break-in through rear door, stock stolen  | CLOSED | 4,640.00   | 0.00     | 4,640.00  
PR662196 | 2024-2025 | 24 Sep 2024  | Spoilage after refrigeration unit failure | CLOSED | 58,868.82  | 0.00     | 58,868.82 
PR737212 | 2022-2023 | 16 Aug 2022  | Fire - electrical panel                   | CLOSED | 100,801.00 | 0.00     | 100,801.00
PR789435 | 2022-2023 | 27 Jan 2023  | Sprinkler riser fitting failure           | REOPEN | 8,542.00   | 5,440.00 | 13,982.00 

Claims: 8   Total paid: 319,408.12   Total reserve: 5,440.00
```

Gold: `{"insured_name": {"value": "Demoworth Foods Inc.", "source_document": 1}, "broker_name": {"value": "Ridgeway Specialty Brokers", "source_document": 1}, "effective_date": {"value": "2026-07-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property", "source_document": 1}, "requested_limit": {"value": "17000000.00", "source_document": 1}, "locations": [{"location_number": "001", "address": "7370 Example Street, Demo Falls, MN 00054", "construction": "Tilt-up Concrete", "occupancy": "Distribution Center", "year_built": "2001", "stories": "1", "sprinklered": "no", "building_value": "2864000.00", "contents_value": "3071000.00", "business_income_value": "632000.00", "source_document": 2}, {"location_number": "002", "address": "8246 Example Street, Exampleport, WA 00031", "construction": "ISO 3 - Non-Combustible", "occupancy": "Distribution Center", "year_built": "1987", "stories": "2", "sprinklered": "no", "building_value": "1726000.00", "contents_value": "1639000.00", "business_income_value": "68000.00", "source_document": 2}, {"location_number": "003", "address": "4991 Demo Drive, Mockburg, PA 00025", "construction": "ISO 6 - Fire Resistive", "occupancy": "Distribution Center", "year_built": "1965", "stories": "1", "sprinklered": "yes", "building_value": "1386000.00", "contents_value": "1153000.00", "business_income_value": "489000.00", "source_document": 2}, {"location_number": "004", "address": "1018 Dummy Terrace, Fixture City, AZ 00021", "construction": "Masonry Non-Combustible", "occupancy": "Distribution Center", "year_built": "1987", "stories": "1", "sprinklered": "no", "building_value": "1066000.00", "contents_value": "685000.00", "business_income_value": "56000.00", "source_document": 2}, {"location_number": "005", "address": "140 Dummy Terrace, Fixture City, AZ 00096", "construction": "Frame", "occupancy": "Distribution Center", "year_built": "1994", "stories": "1", "sprinklered": "yes", "building_value": "2171000.00", "contents_value": "2021000.00", "business_income_value": "378000.00", "source_document": 2}, {"location_number": "006", "address": "3457 Synthetic Road, Placeholder Springs, CO 00027", "construction": "ISO 3 - Non-Combustible", "occupancy": "Distribution Center", "year_built": "1983", "stories": "1", "sprinklered": "partial", "building_value": "3056000.00", "contents_value": "3939000.00", "business_income_value": "546000.00", "source_document": 2}, {"location_number": "007", "address": "4077 Placeholder Avenue, Notrealton, NC 00061", "construction": "Masonry Non-Combustible", "occupancy": "Food Processing", "year_built": "2006", "stories": "1", "sprinklered": "yes", "building_value": "401000.00", "contents_value": "526000.00", "business_income_value": "14000.00", "source_document": 2}, {"location_number": "008", "address": "1962 Synthetic Road, Fixture City, AZ 00060", "construction": "Masonry Non-Combustible", "occupancy": "Food Processing", "year_built": "1947", "stories": "2", "sprinklered": "no", "building_value": "1215000.00", "contents_value": "663000.00", "business_income_value": "52000.00", "source_document": 2}, {"location_number": "009", "address": "6691 Fixture Way, Sampleton, OH 00069", "construction": "Tilt-up Concrete", "occupancy": "Food Processing", "year_built": "1974", "stories": "1", "sprinklered": "yes", "building_value": "494000.00", "contents_value": "423000.00", "business_income_value": "92000.00", "source_document": 2}, {"location_number": "010", "address": "6688 Placeholder Avenue, Demo Falls, MN 00030", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "2006", "stories": "1", "sprinklered": "yes", "building_value": "3871000.00", "contents_value": "3295000.00", "business_income_value": "1195000.00", "source_document": 2}, {"location_number": "011", "address": "7210 Demo Drive, Fixture City, AZ 00019", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "2002", "stories": "1", "sprinklered": "yes", "building_value": "3092000.00", "contents_value": "2523000.00", "business_income_value": "208000.00", "source_document": 2}, {"location_number": "012", "address": "8624 Test Court, Sampleton, OH 00022", "construction": "Non-Combustible", "occupancy": "Distribution Center", "year_built": "1969", "stories": "2", "sprinklered": "no", "building_value": "1253000.00", "contents_value": "707000.00", "business_income_value": "368000.00", "source_document": 2}, {"location_number": "013", "address": "8391 Stub Close, Mockburg, PA 00054", "construction": "Joisted Masonry", "occupancy": "Distribution Center", "year_built": "1981", "stories": "1", "sprinklered": "partial", "building_value": "1038000.00", "contents_value": "940000.00", "business_income_value": "106000.00", "source_document": 2}, {"location_number": "014", "address": "8845 Trial Parkway, Sampleton, OH 00014", "construction": "ISO 6 - Fire Resistive", "occupancy": "Distribution Center", "year_built": "1966", "stories": "2", "sprinklered": "yes", "building_value": "1861000.00", "contents_value": "1505000.00", "business_income_value": "403000.00", "source_document": 2}, {"location_number": "015", "address": "4054 Mock Boulevard, Exampleport, WA 00048", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "2020", "stories": "1", "sprinklered": "yes", "building_value": "456000.00", "contents_value": "634000.00", "business_income_value": "166000.00", "source_document": 2}, {"location_number": "016", "address": "8298 Mock Boulevard, Exampleport, WA 00032", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "1935", "stories": "1", "sprinklered": "yes", "building_value": "1792000.00", "contents_value": "2282000.00", "business_income_value": "166000.00", "source_document": 2}, {"location_number": "017", "address": "4033 Test Court, Placeholder Springs, CO 00035", "construction": "Modified Fire Resistive", "occupancy": "Food Processing", "year_built": "1969", "stories": "1", "sprinklered": "no", "building_value": "2890000.00", "contents_value": "3679000.00", "business_income_value": "969000.00", "source_document": 2}, {"location_number": "018", "address": "6218 Fixture Way, Exampleport, WA 00043", "construction": "Masonry Non-Combustible", "occupancy": "Food Processing", "year_built": "2004", "stories": "1", "sprinklered": "yes", "building_value": "409000.00", "contents_value": "351000.00", "business_income_value": "116000.00", "source_document": 2}, {"location_number": "019", "address": "5383 Synthetic Road, Sampleton, OH 00015", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "1993", "stories": "1", "sprinklered": "partial", "building_value": "1506000.00", "contents_value": "1802000.00", "business_income_value": "382000.00", "source_document": 2}, {"location_number": "020", "address": "6909 Trial Parkway, Notrealton, NC 00095", "construction": "Masonry Non-Combustible", "occupancy": "Food Processing", "year_built": "1959", "stories": "1", "sprinklered": "yes", "building_value": "1160000.00", "contents_value": "940000.00", "business_income_value": "357000.00", "source_document": 2}, {"location_number": "021", "address": "6965 Trial Parkway, Testville, TX 00043", "construction": "ISO 6 - Fire Resistive", "occupancy": "Food Processing", "year_built": "1962", "stories": "1", "sprinklered": "partial", "building_value": "3032000.00", "contents_value": "2312000.00", "business_income_value": "677000.00", "source_document": 2}, {"location_number": "022", "address": "6970 Dummy Terrace, Stubbsville, GA 00049", "construction": "Fire Resistive", "occupancy": "Cold Storage", "year_built": "1988", "stories": "1", "sprinklered": "partial", "building_value": "916000.00", "contents_value": "926000.00", "business_income_value": "316000.00", "source_document": 2}, {"location_number": "023", "address": "1679 Specimen Place, Sampleton, OH 00055", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "1989", "stories": "1", "sprinklered": "yes", "building_value": "1572000.00", "contents_value": "1682000.00", "business_income_value": "332000.00", "source_document": 2}, {"location_number": "024", "address": "4764 Example Street, Stubbsville, GA 00059", "construction": "Masonry", "occupancy": "Food Processing", "year_built": "1989", "stories": "1", "sprinklered": "yes", "building_value": "407000.00", "contents_value": "371000.00", "business_income_value": "56000.00", "source_document": 2}, {"location_number": "025", "address": "4246 Synthetic Road, Fixture City, AZ 00099", "construction": "Joisted Masonry", "occupancy": "Warehouse", "year_built": "2000", "stories": "2", "sprinklered": "partial", "building_value": "312000.00", "contents_value": "385000.00", "business_income_value": "58000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-08-16", "cause": "Fire - electrical panel", "paid": "100801.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2023-01-27", "cause": "Sprinkler riser fitting failure", "paid": "8542.00", "reserved": "5440.00", "status": "reopened", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2023-02-27", "cause": "Electrical fire in office area", "paid": "55502.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2023-03-26", "cause": "Water heater tank failure", "paid": "6921.30", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2024-08-01", "cause": "Dishwasher hose leak, floor damage", "paid": "4765.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2024-08-25", "cause": "Break-in through rear door, stock stolen", "paid": "4640.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2024-09-24", "cause": "Spoilage after refrigeration unit failure", "paid": "58868.82", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}, {"date_of_loss": "2026-03-20", "cause": "Canopy collapse under ice and snow", "paid": "79368.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-14", "source_document": 3}], "totals": {"location_count": "25", "total_building": "39946000.00", "total_contents": "38454000.00", "total_business_income": "8202000.00", "total_insured_value": "86602000.00", "loss_count": "8", "total_paid": "319408.12", "total_reserved": "5440.00", "total_incurred": "324848.12"}, "consistency": []}`

## b-extract-r3train-0698 (complaint, layout email, noise tone)

```text
=== Document 1 of 2: Email, 07/20/2026, Complaints mailbox ===
From: Vik Ashgrove-Test <vashgrovetest@example.com>
To: complaints@demoridge.example.com
Date: July 20, 2026
Subject: Complaint about my account

I am writing about my student credit card. The card number ends in 3139. I first noticed the problem on 07/10/2026 when I checked my statement.

I phoned you on July 16, 2026 and was told I should wait for my next statement. There is a payment of $617.11 to Quayside Electronics on my account that I did not make. Because of this I had to pay a late fee to another company.

I work long shifts and I do not have time to keep calling your helpline. I expect the money to be paid back to me.

Thanks,
Vik Ashgrove-Test

=== Document 2 of 2: Case note (internal), 07/22/2026, Case management system ===
Case note added 07/22/2026 by Quin Templeby (complaints handler).
Internal note, not customer facing.
Complaint reference CMP-2026-665670.
Next update to the customer due in five business days.
Allocated to the investigations queue.
```

Gold: `{"complainant_name": {"value": "Vik Ashgrove-Test", "source_document": 1}, "account_last4": {"value": "3139", "source_document": 1}, "product": {"value": "student credit card", "source_document": 1}, "firm_reference": {"value": "CMP-2026-665670", "source_document": 2}, "desired_outcome": {"value": "refund", "source_document": 1}, "issues": [{"issue": "unauthorized_transaction", "evidence_quote": "There is a payment of $617.11 to Quayside Electronics on my account that I did not make.", "amount": "617.11", "amount_source_document": 1, "source_document": 1}], "contacts": [{"date": "2026-07-20", "channel": "email", "party": "customer", "source_document": 1}], "consistency": []}`

## b-extract-r3val-0230 (submission, layout classic, noise correction, ocr, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 2026-04-29, submissions inbox ===
From: Jory Demoworth <jory.demoworth@example.org>
To: submissions@example.com
Date: 2026-04-29
Subject: New business submission - Trialby Restaurants Group, Inc. - eff 2026-07-01

Hi Pia,

Please find attached our new business submission for Trialby Restaurants Group, Inc., which operates a group of casual dining restaurants from 6 locations.

Lines requested: General Liability / WC/EL / Commercial Auto
Proposed effective date: 2026-07-01
Requesting limits of $2,000,000.00 per occurrence / $4,000,000.00 general aggregate.
The umbrella stays with the incumbent and is not part of this submission.
The property is insured separately; the schedule of values is attached for the premises.

Exposures:
- Commercial auto: 14 power units (7 light trucks and vans, 7 box trucks); radius under 200 miles.
- General liability: annual gross sales $17,920,000.00; 6 premises.
- Workers compensation: estimated annual payroll $3,043,000.00 (office and clerical $529,000.00, kitchen and wait staff $2,514,000.00); experience mod 0.91.
Loss runs for the workers compensation are requested from the incumbent and will follow.

Risk details:
- Vehicles are parked overnight in a fenced yard.
- Floors are inspected and logged every two hours during opening hours.
- Telematics are installed in every power unit.
- Forklift and machine operators are trained and recertified every three years.
- Certificates of insurance are collected from all subcontractors and vendors.

Attachments: Schedule of values; Commercial Auto loss run; General Liability loss run.
The account is marketed to three carriers; quotes needed two weeks before inception.

Thanks,
Jory Demoworth
Ridgeway Insurance Brokers LLC
(201) 555-0135

=== Document 2 of 5: Schedule of values, 2026-04-29, email attachment ===
Schedule of Values: Trialby Restaurants Group, Inc.
Values in USD

Loc # | Street Address                             | Construction            | Occupancy  | Year Built | Stories | Sprinklered | Building   | Contents   | Business Income | Total TIV 
------+--------------------------------------------+-------------------------+------------+------------+---------+-------------+------------+------------+-----------------+-----------
1     | 7248 Specimen Place, Testville, TX 00010   | ISO 2 - Joisted Masonry | Restaurant | 2015       | 1       | Yes         | 1,295,000  | $430,000   | 427,000         | 2,152,000 
2     | 9112 Specimen Place, Demo Falls, MN 00092  | ISO 3 - Non-Combustible | Restaurant | 1967       | 2       | Y           | 859,000    | 193,000    | 266,000         | 1,318,000 
3     | 8121 Synthetic Road, Stubbsville, GA 00070 | ISO 3 - Non-Combustible | Warehouse  | 1986       | 1       | 100%        | $2,185,000 | 1,934,000  | $183,000        | 4,302,000 
4     | 6334 Example Street, Sampleton, OH 00013   | Modified Fire Resistive | Restaurant | 1990       | 1       | Y           | 1,680,000  | $792,000   | 240,000         | $2,712,000
5     | 7634 Stub Close, Notrealton, NC 00031      | Fire Resistive          | Restaurant | 1942       | 1       | Full        | $1,715,000 | 656,000    | 113,000         | 2,484,000 
6     | 2437 Mock Boulevard, Mockburg, PA 00012    | ISO 6 - Fire Resistive  | Restaurant | 1939       | 2       | Partial     | 705,000    | 189,000    | $48,000         | $942,000  
      | TOTAL                                      |                         |            |            |         |             | 8,439,000  | $4,194,000 | $1,277,000      | 13,910,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Auto loss run, 2026-04-06, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL AUTO
Named insured: Trialby Restaurants Group, Inc.
Policy: BAP4026701   Terms: 2021-07-01 to 2026-07-01
Valued as of: 2026-04-06

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incu.rred  
----------+--------+------------+---------+---------`--
2021-2022 | 2      | 86,.584.97  | 0.00    | 86,584.97 
2022-2023 | 4      | 162,775.67 | 0.00    |` 162,775.67
2023-2024 | 2      | 81,913.03  | 0.00    | 81,913.O3 
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 0      | 0.00       | 0.00    | 0.00      

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                           | Status | Paid      | Reserve | Incurred. 
---------+-----------+--------------+--------------------------------------+--------+-----------+---------+----------
AU385364 | 2023-2024 | 2023-07-10   | Rear-end collision                    | CLOSED | 57,776.03 | 0.00    | 57,776.03
AU499342 | 2023-2024 | 2023-12-20   | Insured van rear-ended in traffic    | CLOSED | 24,137.00 | 0.00    | 24,137.00
AU519565 | 2022-2023 | 2023-05-09   | Intersection collision               | CLOSED | 13,656.00 | 0.00    | 13,656.00
AU564525 | 2021-2022 | 2021-07-01   | Insured vehicle rear-ended at light  | CLOSED | 26,380.97 | 0.00    | 26,380.97
AU602622 | 2021-2022 | 2022-02-18   | Side-impact collision turning left   | CLOSED | 60,204.00 | 0.00    | 60,204.00
AU922094 | 2022-2023 | 2023-03-12   |` Insured truck struck at intersection | CLOSED | 69,781.00 | 0.00    | 69,781.00
AU956562 | 2022-2023 | 2023-04-05   | Insured van rear-ended in traffic    | CLOSED | 62,061.67 | 0.00    | 62,061.67
AU990771 | 2022-2023 | 2023-04-04   | Box truck rear-ended stopped vehicle | CLOSED | 17,277.00 | 0.00    | 17,277.00

Claims: 8   Total paid: 331,273.67   Total reserve: 0.00

=== Document 4 of 5: General Liability loss run, 2026-02-17, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Trialby Restaurants Group, Inc.
Policy: CGL6659940   Terms: 2021-07-01 to 2026-07-01
Valued as of: 2026-02-17

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 0      | 0.00       | 0.00    | 0.00      
2022-2023 | 0      | 0.00       | 0.00    | 0.00      
2023-2024 | 1      | 128,881.00 | 0.00    | 128,881.00
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 0      | 0.00       | 0.00    | 0.00      

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                             | Status | Paid     | Reserve | Incurred
---------+-----------+--------------+-----------------------------------------+--------+----------+---------+---------
GL888229 | 2023-2024 | 2023-07-03   | Delivery driver slipped on loading dock | Closed | $128,881 | $0      | $128,881

Claims: 1   Total paid: 128,881.00   Total reserve: 0.00

=== Document 5 of 5: Broker follow-up email, 2026-05-02, submissions inbox ===
From: Jory Demoworth <jory.demoworth@example.org>
To: submissions@example.com
Date: 2026-05-02
Subject: RE: New business submission - Trialby Restaurants Group, Inc.

Hi Pia,

One correction to the SOV we sent: the contents value for location 3 (8121 Synthetic Road, Stubbsville, GA 00070) should read $2,943,000.00, not $1,934,000.00. The insured spotted a typing error in their spreadsheet.

Let me know if you need a revised SOV.

Jory Demoworth
Ridgeway Insurance Brokers LLC
```

Gold: `{"insured_name": {"value": "Trialby Restaurants Group, Inc.", "source_document": 1}, "broker_name": {"value": "Ridgeway Insurance Brokers LLC", "source_document": 1}, "effective_date": {"value": "2026-07-01", "source_document": 1}, "line_of_business": {"value": "General Liability / WC/EL / Commercial Auto", "source_document": 1}, "requested_limit": {"value": "2000000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "7248 Specimen Place, Testville, TX 00010", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Restaurant", "year_built": "2015", "stories": "1", "sprinklered": "yes", "building_value": "1295000.00", "contents_value": "430000.00", "business_income_value": "427000.00", "source_document": 2}, {"location_number": "2", "address": "9112 Specimen Place, Demo Falls, MN 00092", "construction": "ISO 3 - Non-Combustible", "occupancy": "Restaurant", "year_built": "1967", "stories": "2", "sprinklered": "yes", "building_value": "859000.00", "contents_value": "193000.00", "business_income_value": "266000.00", "source_document": 2}, {"location_number": "3", "address": "8121 Synthetic Road, Stubbsville, GA 00070", "construction": "ISO 3 - Non-Combustible", "occupancy": "Warehouse", "year_built": "1986", "stories": "1", "sprinklered": "yes", "building_value": "2185000.00", "contents_value": "2943000.00", "business_income_value": "183000.00", "source_document": 2}, {"location_number": "4", "address": "6334 Example Street, Sampleton, OH 00013", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "1990", "stories": "1", "sprinklered": "yes", "building_value": "1680000.00", "contents_value": "792000.00", "business_income_value": "240000.00", "source_document": 2}, {"location_number": "5", "address": "7634 Stub Close, Notrealton, NC 00031", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1942", "stories": "1", "sprinklered": "yes", "building_value": "1715000.00", "contents_value": "656000.00", "business_income_value": "113000.00", "source_document": 2}, {"location_number": "6", "address": "2437 Mock Boulevard, Mockburg, PA 00012", "construction": "ISO 6 - Fire Resistive", "occupancy": "Restaurant", "year_built": "1939", "stories": "2", "sprinklered": "partial", "building_value": "705000.00", "contents_value": "189000.00", "business_income_value": "48000.00", "source_document": 2}], "losses": [{"date_of_loss": "2021-07-01", "cause": "Insured vehicle rear-ended at light", "paid": "26380.97", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2022-02-18", "cause": "Side-impact collision turning left", "paid": "60204.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2023-03-12", "cause": "Insured truck struck at intersection", "paid": "69781.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2023-04-04", "cause": "Box truck rear-ended stopped vehicle", "paid": "17277.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2023-04-05", "cause": "Insured van rear-ended in traffic", "paid": "62061.67", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2023-05-09", "cause": "Intersection collision", "paid": "13656.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2023-07-03", "cause": "Delivery driver slipped on loading dock", "paid": "128881.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-02-17", "source_document": 4}, {"date_of_loss": "2023-07-10", "cause": "Rear-end collision", "paid": "57776.03", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}, {"date_of_loss": "2023-12-20", "cause": "Insured van rear-ended in traffic", "paid": "24137.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-04-06", "source_document": 3}], "totals": {"location_count": "6", "total_building": "8439000.00", "total_contents": "5203000.00", "total_business_income": "1277000.00", "total_insured_value": "14919000.00", "loss_count": "9", "total_paid": "460154.67", "total_reserved": "0.00", "total_incurred": "460154.67"}, "consistency": [{"field": "locations[2].contents_value", "documents": [2, 5], "authoritative_document": 5, "rule": "latest_correction_wins"}]}`
