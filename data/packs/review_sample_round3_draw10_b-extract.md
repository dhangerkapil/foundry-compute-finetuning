# Review sample, round 3 (generator 1.7.3)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 10. Verdicts are in data/REVIEW.md.

## b-extract-r3train-0270 (fnol, layout broker_email, noise none)

```text
=== Document 1 of 3: Broker email, 2026-07-24, Broker ===
From: tova.trialby@agency.example.com
To: newclaims@example.com
Date: 2026-07-24
Subject: New loss notice - Bea Sandboxer - HO-7585274

Hello claims team,

Our client has asked us to notify you of the loss below.

Insured: Bea Sandboxer
Policy: HO-7585274
Date of loss: 2026-07-22
Time of loss: unknown
Loss location: 9259 Test Court, Fixture City, AZ 00023
Loss description: damp coming through the foundation walls
Insured's best contact number: (602) 555-0148

Notes: The insured found it on waking up and going downstairs. The insured does not know yet how much of the contents is damaged.
Dwelling: single-family home, built 1975, owner-occupied.
Mortgage company listed on the policy: Ashgrove-Test Home Lending.

Kind regards,
Tova Trialby
Account executive, Trialby Insurance Agency
Direct: (602) 555-0110

=== Document 2 of 3: Claim acknowledgement, 2026-07-24, Claims system ===
Claim number: 26-HO-2907914
Policy number: HO-7585274
Date reported: 2026-07-24
Adjuster: Gale Draftwell, (602) 555-0122

Dear Bea,

We are sorry to hear about your loss. Your claim is set up and Gale will call you within one business day to talk through what happened and arrange the next steps.

To help us move quickly, please keep:
- receipts for emergency repairs
- hotel and meal receipts if you cannot stay at home
- a list of damaged items with their age and where you bought them

You may have to pay a deductible before we make any payment; your adjuster will confirm it once the claim is reviewed. Please do not throw away damaged items until we say so.

This letter does not confirm coverage. Any person who knowingly and with intent to defraud files a claim containing false information may be committing a crime.

Sincerely,
Gale Draftwell
Claims Department

=== Document 3 of 3: Photo index, 2026-07-24, Claims document system ===
Photo index for claim 26-HO-2907914
Uploaded by: insured via mobile app
Times are when each photo was taken.
# | File         | Taken            | Caption           
--+--------------+------------------+-------------------
1 | IMG_9843.jpg | 2026-07-23 13:39 | Damaged items     
2 | IMG_9651.jpg | 2026-07-23 19:37 | Close-up of damage
3 | IMG_7721.jpg | 2026-07-24 08:44 | Floor             
4 | IMG_3550.jpg | 2026-07-24 09:32 | Wall base         
5 | IMG_7339.jpg | 2026-07-24 11:33 | Wall base         
6 | IMG_4233.jpg | 2026-07-24 12:01 | Affected room     
7 | IMG_6904.jpg | 2026-07-24 13:11 | Close-up of damage
8 | IMG_7154.jpg | 2026-07-24 13:31 | Affected room
```

Gold: `{"policy_number": {"value": "HO-7585274", "source_document": 1}, "claim_number": {"value": "26-HO-2907914", "source_document": 2}, "insured_name": {"value": "Bea Sandboxer", "source_document": 1}, "date_of_loss": {"value": "2026-07-22", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "9259 Test Court, Fixture City, AZ 00023", "source_document": 1}, "loss_description": {"value": "damp coming through the foundation walls", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "UNKNOWN", "source_document": null}, "estimated_amount": {"value": "UNKNOWN", "source_document": null}, "contact_phone": {"value": "(602) 555-0148", "source_document": 1}, "consistency": []}`

## b-extract-r3train-0821 (fnol, layout call_note, noise stale_reference)

```text
=== Document 1 of 4: Claim intake call note, July 4, 2026, Contact centre ===
CALL NOTE | agent: Femi Ashgrove-Test | caller: Xia Specimen | July 4, 2026
- Policy number HO-9983874.
- Insured Xia Specimen reporting the loss.
- Loss occurred on June 30, 2026.
- Caller is not sure what time it happened.
- Location of loss: 4669 Trial Parkway, Notrealton, NC 00061.
- Loss description: the back door kicked in and laptops taken.
- Dwelling: single-family home, built 1971, owner-occupied.
- Caller says: They noticed the damage when they came home from work. They have had the locks changed as a precaution. They are making a list of what is missing.
- Police report filed, report number SO-871253.
- No one was injured.
- Best callback number (919) 555-0128.
- Call received at 12:51.
- Explained that a field adjuster may inspect the property.
- Advised to make temporary repairs to prevent further damage.
- Caller asked whether temporary accommodation is covered; explained it depends on the policy.
- Caller prefers contact by phone rather than email.

=== Document 2 of 4: Claim acknowledgement, July 4, 2026, Claims system ===
Dear Xia Specimen,

Thank you for reporting your loss. We have opened claim C263278937 under policy HO-9983874. Your claim is assigned to Farah Pseudon, who will contact you within one business day. You can reach your adjuster directly on (919) 555-0191.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Claims Service Team

=== Document 3 of 4: Photo index, July 6, 2026, Claims document system ===
Photo index for claim C263278937
Uploaded by: insured via portal
Times are when each photo was taken.
# | File         | Taken              | Caption    
--+--------------+--------------------+------------
1 | IMG_3567.jpg | July 1, 2026 09:03 | Empty shelf
2 | IMG_9750.jpg | July 1, 2026 09:07 | Empty shelf
3 | IMG_9662.jpg | July 1, 2026 14:32 | Empty shelf
4 | IMG_7923.jpg | July 3, 2026 12:24 | Door frame 
5 | IMG_8523.jpg | July 3, 2026 14:53 | Door frame 
6 | IMG_5637.jpg | July 4, 2026 12:52 | Entry point
7 | IMG_3772.jpg | July 5, 2026 11:46 | Wider view

=== Document 4 of 4: Police incident summary, July 7, 2026, Uploaded by insured ===
INCIDENT REPORT SUMMARY (copy for insurance purposes)
Agency: Notrealton Police Department
Report number: SO-871523
Report type: Residential burglary
Date reported: June 30, 2026
Reporting party: Xia Specimen
Officer: Quin Proxley, badge 7912
Status: Open
Synopsis: Officer responded and documented the scene. Photos taken. Report provided to R/P for insurance purposes.
```

Gold: `{"policy_number": {"value": "HO-9983874", "source_document": 1}, "claim_number": {"value": "C263278937", "source_document": 2}, "insured_name": {"value": "Xia Specimen", "source_document": 1}, "date_of_loss": {"value": "2026-06-30", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "4669 Trial Parkway, Notrealton, NC 00061", "source_document": 1}, "loss_description": {"value": "the back door kicked in and laptops taken", "source_document": 1}, "police_report_number": {"value": "SO-871523", "source_document": 4}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "UNKNOWN", "source_document": null}, "contact_phone": {"value": "(919) 555-0128", "source_document": 1}, "consistency": [{"field": "police_report_number", "documents": [1, 4], "authoritative_document": 4, "rule": "source_of_record_wins"}]}`

## b-extract-r3train-0689 (fnol, layout voicemail, noise correction, forwarded)

```text
=== Document 1 of 3: Voicemail transcript, March 23, 2026, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received March 23, 2026 09:51, length 3m 10s

Hi, this is Avery Samplefield, my policy number is HO-3611374. I need to report a claim. It happened on March 19, 2026 at about 8:05pm, at 3892 Test Court, Testville, TX 00053. Basically, a smoke smell in all the clothes. I saw it happen and reported it within the hour. I have opened the windows to air the rooms out. No injuries. Please call me back on (512) 555-0190. Thanks, bye.

Summary tags: new claim; Loss description: a smoke smell in all the clothes

=== Document 2 of 3: Email from insured, March 27, 2026, Claims mailbox ===
From: quin@agency.example.com
To: claims@example.com
Date: March 27, 2026
Subject: Fwd: More information

Forwarding for the case file.

---------- Forwarded message ----------
From: Quin Quillfeather <quin@agency.example.com>
Date: March 27, 2026

> From: avery.samplefield@example.com
> To: quin@agency.example.com
> Date: March 27, 2026
> Subject: More information
>
> Hi,
>
> There are a couple of things I need to correct or add.
>
> I think the number you have for me has a typo. Please use (512) 555-0171.
>
> I spoke to a contractor and the estimate is now about $1,500.
>
> The smell is worst in the bedrooms; we have opened the windows as much as we can.
>
> Please let me know if you need anything else.
>
> Many thanks,
> Avery Samplefield

=== Document 3 of 3: Contractor estimate, April 1, 2026, Uploaded by insured ===
Mockford Fire and Smoke Restoration
Phone (512) 555-0154
Estimate for: Avery Samplefield

Item                                           | Qty | Unit price | Amount (USD)
-----------------------------------------------+-----+------------+-------------
Contents cleaning (box)                        | 10  | 47.04      | 470.40      
Garment and soft goods cleaning (lb)           | 218 | 2.77       | 603.86      
Smoke odor treatment, hydroxyl generator (day) | 3   | 150.43     | 451.29      
Subtotal                                       |     |            | 1,525.55    
Sales tax                                      |     |            | 95.35       

TOTAL ESTIMATE: $1,620.90
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-3611374", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Avery Samplefield", "source_document": 1}, "date_of_loss": {"value": "2026-03-19", "source_document": 1}, "time_of_loss": {"value": "20:05", "source_document": 1}, "loss_location": {"value": "3892 Test Court, Testville, TX 00053", "source_document": 1}, "loss_description": {"value": "a smoke smell in all the clothes", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "1620.90", "source_document": 3}, "contact_phone": {"value": "(512) 555-0171", "source_document": 2}, "consistency": [{"field": "estimated_amount", "documents": [2, 3], "authoritative_document": 3, "rule": "latest_estimate_wins"}, {"field": "contact_phone", "documents": [1, 2], "authoritative_document": 2, "rule": "insured_correction_wins"}]}`

## b-extract-r3train-2355 (kyc_loan, layout upload_order, noise name_variant, ocr)

```text
=== Document 1 of 8: Cover note, 2026-11-16, Email from broker ===
Date: November 16, 2026
To: Underwriting queue
From: Vik Quillfeather, loan broker

Package for Q. Notreal and Kemi Mockford is complete and ready for underwriting.
Please send any conditions to me and I will collect them.

=== Document 2 of 8: Loan application summary, 11/11/2026, Loan origination system ===
Application reference: LA-2026-176487
Application date: November 8, 2026
Product: Unsecured personal loan
Amount requested: $14,100.00
Purpose: Wedding costs
Primary applicant 1
  Name: Q. Notreal
  Date of birth: February 15, 1989
  Home address: 2980 Placeholder Avenue
  City / State / ZIP: Demo Falls, MN 00054
  Phone: (218) 555-0110
  Employer: Fakenham-Lowe Dental Studio
  Position: Dental Assistant
  Stated annual income: see attached documents
Co-applicant 2
  Name: Kemi Mockford
  Date of birth: (not provided)
  Home address: 5460 Dummy Terrace
  City / State / ZIP: Synthfield, IL 00092
  Phone: (312) 555-0124
  Employer: Ashgrove-Test Dental Studio LLC
  Position: Office Administrator
  Stated annual income (gross): $50,500.00

Housing: Own with mortgage, monthly payment $1,123.97

Liabilities (monthly payments)
Creditor                        | Type         | Balance    | Monthly payment
--------------------------------+--------------+------------+----------------
Pseudon Mortgage Company        | Mortgage     | 203,420.74 | 1,123.97       
Nullberg Student Loan Servicing | Student loan | 16,475.02  | 163.07         

Assets
  Checking and savings: $30,268.14
  Retirement accounts: $25,092.02

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 3 of 8: Account statement, 2026-11-08, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Quin Notreal
Checking account ****9158
Statement period: September 17, 2026 to October 16, 2026
Opening balance: $960.35

Date               | Description                                    | Debit    | Credit   | Balance 
-------------------+------------------------------------------------+----------+----------+---------
September 17, 2026 | CHECKCARD PARKSIDE APOTHECARY DEMO FALLS MN    | 41.81    |          | 918.54  
September 20, 2026 | CHECKCARD PRAIRIE FOODS #3807 DEMO FALLS MN    | 110.03   |          | 808.51  
September 21, 2026 | CLOUDDRIVE STORAGE                             | 2.99     |          | 805.52  
September 23, 2026 | NEWSPAPER DIGITAL                              | 7.99     |          | 797.53  
September 25, 2026 | CHECKCARD BURGER BARN DEMO FALLS MN            | 32.47    |          | 765.06  
September 26, 2026 | CHECKCARD BURGER BARN DEMO FALLS MN            | 11.79    |          | 753.27  
September 30, 2026 | PAYROLL DEP FAKENHAM-LOWE DENTAL STU           |          | 2,918.95 | 3,672.22
October 5, 2026    | NULLBERG STUDENT LOAN SERV PAYMENT             | 163.07   |          | 3,509.15
October 5, 2026    | PSEUDON MORTGAGE COMPANY PAYMENT               | 1,123.97 |          | 2,385.18
October 5, 2026    | VIDEOHUB PREMIUM                               | 22.99    |          | 2,362.19
October 7, 2026    | CHECKCARD BURGER BARN DEMO FALLS MN            | 34.18    |          | 2,328.01
October 10, 2026   | CHECKCARD PRAIRIE FOODS #3807 DEMO FALLS MN    | 43.08    |          | 2,284.93
October 13, 2026   | CHECKCARD STAR STOP FUEL DEMO FALLS MN         | 34.62    |          | 2,250.31
October 14, 2026   | CHECKCARD BUILDRIGHT HOME CENTER DEMO FALLS MN | 51.44    |          | 2,198.87
October 15, 2026   | CHECKCARD PRAIRIE FOODS #3807 DEMO FALLS MN    | 122.72   |          | 2,076.15
October 15, 2026   | CHECKCARD PRAIRIE FOODS #3807 DEMO FALLS MN    | 100.50   |          | 1,975.65
October 16, 2026   | CLEARWAVE MOBILE AUTOPAY                       | 120.83   |          | 1,854.82
October 16, 2026   | METRO WATER & SEWER AUTOPAY                    | 143.71   |          | 1,711.11

Closing balance: $1,711.11

=== Document 4 of 8: Pay stub, 2026-11-10, Loan origination system ===
Fakenham-Lowe Dental Studio Holdings Inc.
375 Industrial Parkway, Demo Falls, MN
Employee: Quin Notreal    Employee ID: E26767
Pay period: September 1, 2026 - September 30, 2026
Pay date: September 30, 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 4,150.00 | 37,350.00

Deductions         | Current
-------------------+--------
Federal income tax | 477.40 
Social Security    | 257.30 
Medicare           | 60.18  
State income tax   | 228.67 
401(k)             | 207.50 

Gross pay (current): $4,150.00
Net pay: $2,918.95    Paid by direct deposit
YTD gross: $37,350.00    YTD net: $26,270.55

=== Document 5 of 8: Payslip, 11/11/2026, Email from broker ===
Fakenham-Lowe Dental Studio Holdings Inc.
375 Industrial Parkway, Demo Falls, MN
Employee: Quin Notreal    Employee ID: E26767
Pay period: October 1, 2026 - October 31, 2026
Pay date: October 30, 2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 4,150.00 | 41,500.00

Deductions         | Current
-------------------+--------
Federal income tax | 477.40 
Social Security    | 257.30 
Medicare           | 60.18  
State income tax   | 228.67 
401(k)             | 207.50 

Gross pay (current): $4,150.00
Net pay: $2,918.95    Paid by direct deposit
YTD gross: $41,500.00    YTD net: $29,189.50

=== Document 6 of 8: Driver's license scan, November 11, 2026, Customer upload portal ===
STATE OF IL  DRIVER LICENSE
DL NO: TEST-ID-T1XDLY
Name: KEMI MOCKFORD
DOB: 02/22/1964
AD`DRESS: 5460 DUMMY TERRACE, SYNTHFIELD IL 00092
CLASS:  D  SEX: M  HGT: 5-09
Issued: 09/09/2023    Expires: 09/09/2027
[irnage of holde'r]  [signature]

=== Document 7 of 8: State ID scan, 2026-11-12, Customer upload portal ===
[fax copy]
STATE OF MN  IDENTIFICATION CARD
|D NO: TEST-ID-VYM41U
Name: Quin Notreal
DOB: 02/15/1989
ADDRESS: 2980 PLACEHOLDER AVENUE, DEM0 FA.LLS MN 00054
CLASS: ID  SEX: X  HG'T:` 5-01
Issued: 12/06/2025    Expires: 12/06/2029`
[image of holder]  [signature]

=== Document 8 of 8: Payslip, 2026-11-14, Secure message attachment ===
Ashgrove-Test Dental Studio LLC
236 Industrial Parkway, Synthfield, IL
Employee: Kemi Mockford    Employee ID: E69399
Pay period: October 1, 2026 - October 15, 2026
Pay date: October 15, 2026    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 24.2780 | 2,104.17 | 39,979.23
Overtime | 1.00  | 36.42   | 36.42    | 36.42    

Deductions         | Current
-------------------+--------
Federal income tax | 227.38 
Social Security    | 132.72 
Medicare           | 31.04  
State income tax   | 93.72  
401(k)             | 128.44 

Gross pay (current): 2,140.59 USD
Net pay: 1,527.29 USD    Paid by direct deposit
YTD gross: 40,015.65 USD    YTD net: 28,552.49 USD
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "14100.00", "source_document": 2}, "loan_purpose": {"value": "other", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Quin Notreal", "source_document": 7}, "date_of_birth": {"value": "1989-02-15", "source_document": 2}, "id_document_type": {"value": "state_id", "source_document": 7}, "id_document_number": {"value": "TEST-ID-VYM41U", "source_document": 7}, "address_line1": {"value": "2980 Placeholder Avenue", "source_document": 2}, "city": {"value": "Demo Falls", "source_document": 2}, "postcode_or_zip": {"value": "00054", "source_document": 2}, "employer": {"value": "Fakenham-Lowe Dental Studio", "source_document": 2}}, {"full_name": {"value": "KEMI MOCKFORD", "source_document": 6}, "date_of_birth": {"value": "UNKNOWN", "source_document": null}, "id_document_type": {"value": "drivers_license", "source_document": 6}, "id_document_number": {"value": "TEST-ID-T1XDLY", "source_document": 6}, "address_line1": {"value": "5460 Dummy Terrace", "source_document": 2}, "city": {"value": "Synthfield", "source_document": 2}, "postcode_or_zip": {"value": "00092", "source_document": 2}, "employer": {"value": "Ashgrove-Test Dental Studio LLC", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 2, "payer": "Ashgrove-Test Dental Studio LLC", "amount": "50500.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Fakenham-Lowe Dental Studio Holdings Inc.", "amount": "4150.00", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Fakenham-Lowe Dental Studio Holdings Inc.", "amount": "4150.00", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Ashgrove-Test Dental Studio LLC", "amount": "2140.59", "frequency": "semi_monthly", "basis": "gross", "source_document": 8}], "documents": [{"source_document": 1, "type": "cover_note", "date": "2026-11-16"}, {"source_document": 2, "type": "application_summary", "date": "2026-11-08"}, {"source_document": 3, "type": "bank_statement", "date": "2026-10-16"}, {"source_document": 4, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-10-30"}, {"source_document": 6, "type": "identity_document", "date": "2023-09-09"}, {"source_document": 7, "type": "identity_document", "date": "2025-12-06"}, {"source_document": 8, "type": "pay_stub", "date": "2026-10-15"}], "consistency": [{"field": "applicants[0].full_name", "documents": [2, 7], "authoritative_document": 7, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"2": false}}`

## b-extract-r3val-0175 (submission, layout abbrev, noise broken_alignment, ocr, subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 19 Feb 2026, submissions inbox ===
From: Arlo Exampleton <aexampleton@lanternhill.example.com>
To: submissions@example.com
Date: 19 Feb 2026
Subject: New business submission - Dummer Plastics Co. - eff 1 Apr 2026

Hi Hugo,

Please find attached our new business submission for Dummer Plastics Co., which operates injection-molded plastic components from 11 locations, including the head office.

Lines requested: Commercial Property (special form) / Workers' Comp / Auto Liability and Physical Damage
Proposed effective date: 1 Apr 2026
Requesting a blanket limit of $199,000,000.00 across all locations.
The general liability stays with the incumbent and is not part of this submission.

Exposures:
- Commercial auto: 27 power units (17 light trucks and vans, 10 box trucks); radius under 200 miles.
- Property: building, contents and business income values per the attached schedule.
- Workers compensation: estimated annual payroll $17,892,000.00 (office and clerical $2,523,000.00, plant and production $15,369,000.00); experience mod 1.11.
Loss runs for the workers compensation are requested from the incumbent and will follow.

Risk details:
- Motor vehicle records are pulled every year for all drivers.
- Forklift and machine operators are trained and recertified every three years.

Attachments: Schedule of values; Commercial Auto loss run; Commercial Property loss run; Prior coverage summary.
The insured is open to a site visit by your loss control team.

Thanks,
Arlo Exampleton
Lanternhill Brokerage Group
(201) 555-0122

=== Document 2 of 5: Schedule of values, 19 Feb 2026, email attachment ===
STATEMENT OF VALUES - Dummer Plastics Co.
Values in USD

Loc | Address                                    | Const                   | Occ                 | Yr   | Stry | Spr | Bldg       | BPP        | BI/EE      | TIV        
----+--------------------------------------------+-------------------------+---------------------+------+------+-----+------------+------------+------------+------------
1 | 1983 Synthetic Road, Stubbsville, GA 00025 | ISO 2 - Joisted Masonry | Light Manufacturing | 2022 | 1 | Y | 3,878,000 | 3,897,000 | 0 | 7,775,000
2 | 5474 Trial Parkway, Stubbsville, GA 00081 | Tilt-up Concrete | Light Manufacturing | 1994 | 1 | Y | 11,113,000 | 15,345,000 | 1,381,000 | 27,839,000
3 | 1709 Synthetic Road, Stubbsville, GA 00070 | Non-Combustible | Office | 1953 |  | Y | 3,666,000 | 839,000 | 0 | 4,505,000
4 | 6305 Mock Boulevard, Stubbsville, GA 00019 | Metal Building | Light Manufacturing | 2003 | 1 | N | 8,345,000 | 4,857,000 | 1,948,000 | 15,150,000
5 | 9234 Mock Boulevard, Stubbsville, GA 00043 | Non-Combustible | Light Manufacturing | 2021 | 1 | Y | 7,674,000 | 10,798,000 | 1,172,000 | 19,644,000
6   | 9033 Test Court, Stubbsville, GA 00081     | Non-Combustible         | Light Manufacturing | 2006 | 1    | Y   | 3,346,000  | 4,740,000  | 1,051,000  | 9,137,000  
7 | 6023 Example Street, Stubbsville, GA 00088 | ISO 6 - Fire Resistive | Light Manufacturing | 2021 | 1 | Y | 10,807,000 | 15,761,000 | 4,131,000 | 30,699,000
8 | 5579 Sample Lane, Stubbsville, GA 00070 | ISO 3 - Non-Combustible | Light Manufacturing |  | 1 | Y | 6,451,000 | 4,858,000 | 2,199,000 | 13,508,000
9   | 5863 Dummy Terrace, Stubbsville, GA 00090  | Joisted Masonry         | Light Manufacturing |      | 1    | N   | 7,762,000  | 10,001,000 | 2,688,000  | 20,451,000 
10  | 2388 Synthetic Road, Stubbsville, GA 00065 | Non-Combustible         | Light Manufacturing | 1960 | 1    | N   | 7,100,000  | 4,331,000  | 2,199,000  | 13,630,000 
11  | 9424 Synthetic Road, Stubbsville, GA 00093 | ISO 3 - Non-Combustible | Light Manufacturing | 1995 | 2    | Y   | 14,410,000 | 18,881,000 | 3,361,000  | 36,652,000 
 | Subtotal GA (11 locations) |  |  |  |  |  | 84,552,000 | 94,308,000 | 20,130,000 | 198,990,000
 | TOTAL |  |  |  |  |  | 84,552,000 | 94,308,000 | 20,130,000 | 198,990,000

Values per insured; not appraised.

=== Document 3 of 5: Commercial Auto loss run, 29 Jan 2026, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - COMMERCIAL AUTO
Named insured: Dummer Plastics Co.
Policy: CA3127505   Terms: 1 Apr 2023 to 1 Apr 2026
Valued as of: 29 Jan 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2023-2024 | 1      | 4,624.00  | 0.00     | 4,624.00 
2024-2025 | 1      | 13,240.00 | 0.00     | 13,240.00
2025-2026 | 1      | 1,571.73  | 1,280.57 | 2,852.30 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                             | Status | Paid       | Reserve   | Incurred  
----------+-----------+--------------+---------------------------------------------------------+--------+------------+-----------+-----------
AU-711732 | 2024-2025 | 28 May 2024  | Insured van ran red light, struck car                   | Closed | $13,240.00 | $0.00     | $13,240.00
AU-941970 | 2025-2026 | 15 Nov 2025  | Truck hit in customer lot                               | Open   | $1,571.73  | $1,280.57 | $2,852.30 
AU-998161 | 2023-2024 | 31 Jan 2024  | Insured vehicle hit in parking lot, other party unknown | Closed | $4,624.00  | $0.00     | $4,624.00 

Claims: 3   Total paid: 19,435.73   Total reserve: 1,280.57

=== Document 4 of 5: Commercial Property loss run, 29 Jan 2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Dummer Plastics Co.
Policy: CP7181313   Terms: 1 Apr 2023 to 1 Apr 2026
Valued as of: 29 Jan 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reservc   | Incurred  
---.-------+--------+------------+-`----------+-----------
2023-2024 | 2      | 149,886.00  | 0.00      | 149,886.00
2024-2025 | 5      | 189.,193.21 | 4S,472.00 | 234,665.21
2025-2026 | 1      | 4,332.00   | 0.00      | 4,332.00  

CLAIM DETA|L
Claim No | Term      | Datc of Loss | Description                                | Status | Paid        | Reserve    | Incurred   
---------+-----------+--------------+--------------------------------------------+--------+-------------+------------+------------
PR237034 | 2025-2026 | 4 Aug 2025   | Cooking fire in break room                 | CLOSED | $4,332.00   | $0.00      | $4,332.00  
PR327579 | 2024-2025 | 18 Mar 2025  | Smoke damage from fire at neighboring unit | OPEN   | $13,873.00  | $45,472.00 | $59,345.00 
PR568144 | 2024-2025 | 9 Feb 2025   | Break-in through rear door, stock stolen   | CLOSED | $17,254.00  | $0.00  
   | $17,254.00 
PR576016 | 2024-2025 | 1 Feb 2025   | Rooftop HVAC condensate line overflow      | CLOSED | $26,151.21  | $0.00      | $26,151.21 
PR598633 | 2023-2024 | 15 Sep 2023  | Wind lifted roof membrane                  | CLOSED | $44,536.00  | $0.00      | $44,536.00 
PR784690 | 2024-2025 | 2 Jan 2025   | Windstorm - siding and signage damage      | CLOSED | $8,493.00   | $0.00      | $8,493.00  
PR976818 | 2024-2025 | 13 Apr 2024  | Sprinkler head leakage, no fire            | CLOSED | $123,422.00 | $0.00  
   | $123,422.00
PR999911 | 2023-2024 | 15 Jun 2023  | PVC water main cracked under slab          | CLOSED | $105,350.00 | $0.00      | $105,350.00

Claims: 8   Total paid: 343,411.21   Total reserve: 45,472.00

=== Document 5 of 5: Prior coverage summary, 19 Feb 2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium      
---------------------+------------------------------------+--------------------+-------------------------+--------------
Commercial Auto      | Testbridge Specialty Insurance     | 1 Apr 2025         | $1,000,000 CSL          | $99,400.00   
Commercial Property  | Placeholder Casualty Insurance Co. | 1 Apr 2025         | $199,000,000.00         | $462,100.00  
General Liability    | Mockingbird Assurance Co.          | 1 Apr 2025         | $1,000,000 / $2,000,000 | $1,215,400.00
Workers Compensation | Testbridge Specialty Insurance     | 1 Apr 2025         | Statutory / $1,000,000  | $679,000.00
```

Gold: `{"insured_name": {"value": "Dummer Plastics Co.", "source_document": 1}, "broker_name": {"value": "Lanternhill Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-04-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property (special form) / Workers' Comp / Auto Liability and Physical Damage", "source_document": 1}, "requested_limit": {"value": "199000000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "1983 Synthetic Road, Stubbsville, GA 00025", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "2022", "stories": "1", "sprinklered": "yes", "building_value": "3878000.00", "contents_value": "3897000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "2", "address": "5474 Trial Parkway, Stubbsville, GA 00081", "construction": "Tilt-up Concrete", "occupancy": "Light Manufacturing", "year_built": "1994", "stories": "1", "sprinklered": "yes", "building_value": "11113000.00", "contents_value": "15345000.00", "business_income_value": "1381000.00", "source_document": 2}, {"location_number": "3", "address": "1709 Synthetic Road, Stubbsville, GA 00070", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "1953", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "3666000.00", "contents_value": "839000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "4", "address": "6305 Mock Boulevard, Stubbsville, GA 00019", "construction": "Metal Building", "occupancy": "Light Manufacturing", "year_built": "2003", "stories": "1", "sprinklered": "no", "building_value": "8345000.00", "contents_value": "4857000.00", "business_income_value": "1948000.00", "source_document": 2}, {"location_number": "5", "address": "9234 Mock Boulevard, Stubbsville, GA 00043", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "2021", "stories": "1", "sprinklered": "yes", "building_value": "7674000.00", "contents_value": "10798000.00", "business_income_value": "1172000.00", "source_document": 2}, {"location_number": "6", "address": "9033 Test Court, Stubbsville, GA 00081", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "2006", "stories": "1", "sprinklered": "yes", "building_value": "3346000.00", "contents_value": "4740000.00", "business_income_value": "1051000.00", "source_document": 2}, {"location_number": "7", "address": "6023 Example Street, Stubbsville, GA 00088", "construction": "ISO 6 - Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "2021", "stories": "1", "sprinklered": "yes", "building_value": "10807000.00", "contents_value": "15761000.00", "business_income_value": "4131000.00", "source_document": 2}, {"location_number": "8", "address": "5579 Sample Lane, Stubbsville, GA 00070", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "6451000.00", "contents_value": "4858000.00", "business_income_value": "2199000.00", "source_document": 2}, {"location_number": "9", "address": "5863 Dummy Terrace, Stubbsville, GA 00090", "construction": "Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "no", "building_value": "7762000.00", "contents_value": "10001000.00", "business_income_value": "2688000.00", "source_document": 2}, {"location_number": "10", "address": "2388 Synthetic Road, Stubbsville, GA 00065", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1960", "stories": "1", "sprinklered": "no", "building_value": "7100000.00", "contents_value": "4331000.00", "business_income_value": "2199000.00", "source_document": 2}, {"location_number": "11", "address": "9424 Synthetic Road, Stubbsville, GA 00093", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1995", "stories": "2", "sprinklered": "yes", "building_value": "14410000.00", "contents_value": "18881000.00", "business_income_value": "3361000.00", "source_document": 2}], "losses": [{"date_of_loss": "2023-06-15", "cause": "PVC water main cracked under slab", "paid": "105350.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2023-09-15", "cause": "Wind lifted roof membrane", "paid": "44536.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-01-31", "cause": "Insured vehicle hit in parking lot, other party unknown", "paid": "4624.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2024-04-13", "cause": "Sprinkler head leakage, no fire", "paid": "123422.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-05-28", "cause": "Insured van ran red light, struck car", "paid": "13240.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2025-01-02", "cause": "Windstorm - siding and signage damage", "paid": "8493.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-02-01", "cause": "Rooftop HVAC condensate line overflow", "paid": "26151.21", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-02-09", "cause": "Break-in through rear door, stock stolen", "paid": "17254.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-03-18", "cause": "Smoke damage from fire at neighboring unit", "paid": "13873.00", "reserved": "45472.00", "status": "open", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-08-04", "cause": "Cooking fire in break room", "paid": "4332.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-11-15", "cause": "Truck hit in customer lot", "paid": "1571.73", "reserved": "1280.57", "status": "open", "valuation_date": "2026-01-29", "source_document": 3}], "totals": {"location_count": "11", "total_building": "84552000.00", "total_contents": "94308000.00", "total_business_income": "20130000.00", "total_insured_value": "198990000.00", "loss_count": "11", "total_paid": "362846.94", "total_reserved": "46752.57", "total_incurred": "409599.51"}, "consistency": []}`

## b-extract-r3train-0749 (fnol, layout fax, noise mixed_date_formats, ocr, prior_loss_mention, stale_reference)

```text
=== Document 1 of 3: Faxed loss notice, 2026-04-14, Fax inbound ===
FAX FROM (512) 555-0188  2026-`04-14  PAGE 1 OF 2
PROPERTY LOSS NOTICE
POLICY NUMBER: HO-8606652
NAME OF INSURED: Lena Draftwell
DATE OF LOSS: 2026-04-10
TIME OF LOSS: 
LOCATION OF LOSS: 4099 Fixture Way, Testville, TX 00078
DESCRIPTION OF LOS5: the joint on the hot water pipe giving way
INJURIES: 
POLICE / FIRE DEPT. REPOR`T NO.: 
ESTIMATED AMOUNT: $22,000
INSURED PHONE (BEST): (512) 555-0137
REPORTED BY: Insured
REMARKS: A neighbor called the insured about it while the insured was out. The insured does not know yet how much of` the co`ntents is damaged. Thc insured has turned off the watcr and electricity to that part of the house as a precaution. Insured rents the condo unit; the landlord insures the building. Contents and loss of use only. Prior loss: a stolen bike, claim CLM-2025-321809, closed.

=== Document 2 of 3: Claim acknowledgement, 04/15/2026, Claims system ===
Claim number: 26-DW-9251407
Policy number: HO-8606652
Date reported: April 14, 2026
Adjuster: Noor Fictor, (512) 555-0159

Dear Lena,

We are sorry to hear about your loss. Your claim is set up and Noor will call you within one business day to talk through what happened and arrange the next steps.

To help us move quickly, please keep:
- receipts for emergency repairs
- hotel and meal receipts if you cannot stay at home
- a list of damaged items with their age and where you bought them

You may have to pay a deductible before we make any payment; your adjuster will confirm it once the claim is reviewed. Please do not throw away damaged items until we say so.

This letter does not confirm coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Sincerely,
Noor Fictor
Claims Department

=== Document 3 of 3: Photo index, April 15, 2026, Claims document system ===
Photo index, policy HO-8606652
Uploaded by: insured via mobile app
Times are when each photo was taken.
# | File         | Taken            | Caption  
--+--------------+------------------+----------
1 | IMG_7508.jpg | 2026-04-13 08:53 | Floor    
2 | IMG_9087.jpg | 2026-04-14 13:35 | Wall base
3 | IMG_9891.jpg | 2026-04-14 16:08 | Floor    
4 | IMG_1502.jpg | 2026-04-15 16:25 | Floor
```

Gold: `{"policy_number": {"value": "HO-8606652", "source_document": 1}, "claim_number": {"value": "26-DW-9251407", "source_document": 2}, "insured_name": {"value": "Lena Draftwell", "source_document": 1}, "date_of_loss": {"value": "2026-04-10", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "4099 Fixture Way, Testville, TX 00078", "source_document": 1}, "loss_description": {"value": "the joint on the hot water pipe giving way", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "UNKNOWN", "source_document": null}, "estimated_amount": {"value": "22000.00", "source_document": 1}, "contact_phone": {"value": "(512) 555-0137", "source_document": 1}, "consistency": []}`

## b-extract-r3train-2127 (fnol, layout voicemail, noise correction, prior_loss_mention)

```text
=== Document 1 of 2: Voicemail transcript, October 22, 2026, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received October 22, 2026 17:56, length 3m 24s

Hi, this is Tova Exampleton, my policy number is HO-2251567. I need to report a claim. It happened on October 20, 2026 at about 7:50pm, at 7493 Placeholder Avenue, Placeholder Springs, CO 00038. Basically, river flooding with two feet of water inside. I was at home when it happened. I have moved valuables out of the affected room. I have turned off the electricity at the main panel as a precaution. No injuries. I think it's going to be about $79,000. We had a claim before, C241837811, but that's closed. Please call me back on (303) 555-0183. Thanks, bye.

Summary tags: new claim; Loss description: river flooding with two feet of water inside

=== Document 2 of 2: Email from insured, October 24, 2026, Claims mailbox ===
From: texampleton@example.org
To: claims@example.com
Date: October 24, 2026
Subject: More information

Good morning,

Just a quick update on my claim.

One thing to fix: the loss was at 7439 Placeholder Avenue, Placeholder Springs, CO 00038, not the address you have.

A contractor has looked at it and thinks it will be about $67,000 to fix.

We have moved the furniture out of the wet rooms and into the garage.

Do I need to get a second quote?

Regards,
Tova Exampleton
Cell: (303) 555-0183
```

Gold: `{"policy_number": {"value": "HO-2251567", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Tova Exampleton", "source_document": 1}, "date_of_loss": {"value": "2026-10-20", "source_document": 1}, "time_of_loss": {"value": "19:50", "source_document": 1}, "loss_location": {"value": "7439 Placeholder Avenue, Placeholder Springs, CO 00038", "source_document": 2}, "loss_description": {"value": "river flooding with two feet of water inside", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "67000.00", "source_document": 2}, "contact_phone": {"value": "(303) 555-0183", "source_document": 1}, "consistency": [{"field": "loss_location", "documents": [1, 2], "authoritative_document": 2, "rule": "insured_correction_wins"}, {"field": "estimated_amount", "documents": [1, 2], "authoritative_document": 2, "rule": "latest_estimate_wins"}]}`

## b-extract-r3val-0271 (fnol, layout web_form, noise mixed_date_formats, prior_loss_mention)

```text
=== Document 1 of 3: Web claim form, April 24, 2026, Customer portal ===
FIRST NOTICE OF LOSS - ONLINE FORM
Submitted April 24, 2026 18:51
Policy number: HO-6870476
Policyholder name: Dee Ashgrove-Test
Date of loss: 2026-04-21
Time of loss: Not sure
Where did it happen: 2713 Fixture Way, Stubbsville, GA 00043
What happened (short description): paint knocked over the sofa
Was anyone injured: Nobody was hurt
Estimated damage: $400
Best phone number: (404) 555-0139
Preferred contact time: Any time
Property or vehicle details: Tenant in a condo unit. Building is the landlord's; this policy covers personal property.
Additional details: A neighbor called us about it while we were out. We do not know yet how much of the contents is damaged. We had a previous claim, CLM-2025-832123, for a stolen bike; it is closed.

=== Document 2 of 3: Claim acknowledgement, 04/24/2026, Claims system ===
Claim number: C269894456
Policy number: HO-6870476
Date reported: April 24, 2026
Adjuster: Femi Sandboxer, (404) 555-0130

Dear Dee,

We are sorry to hear about your loss. Your claim is set up and Femi will call you within one business day to talk through what happened and arrange the next steps.

To help us move quickly, please keep:
- receipts for emergency repairs
- hotel and meal receipts if you cannot stay at home
- a list of damaged items with their age and where you bought them

You may have to pay a deductible before we make any payment; your adjuster will confirm it once the claim is reviewed. Please do not throw away damaged items until we say so.

This letter does not confirm coverage. It is a crime to knowingly provide false, incomplete or misleading information to an insurance company for the purpose of defrauding it.

Sincerely,
Femi Sandboxer
Claims Department

=== Document 3 of 3: Email from insured, 2026-04-30, Claims mailbox ===
From: dee.ashgrovetest@example.net
To: claims@example.com
Date: 2026-04-30
Subject: Re: Claim C269894456

Hi there,

I am writing about the claim I opened with you this week.

A contractor has looked at it and thinks it will be about $500 to fix.

I can be there to let the adjuster in any weekday after 4.

I am around most afternoons if the adjuster wants to call.

Regards,
Dee Ashgrove-Test
Cell: (404) 555-0139
```

Gold: `{"policy_number": {"value": "HO-6870476", "source_document": 1}, "claim_number": {"value": "C269894456", "source_document": 2}, "insured_name": {"value": "Dee Ashgrove-Test", "source_document": 1}, "date_of_loss": {"value": "2026-04-21", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "2713 Fixture Way, Stubbsville, GA 00043", "source_document": 1}, "loss_description": {"value": "paint knocked over the sofa", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "500.00", "source_document": 3}, "contact_phone": {"value": "(404) 555-0139", "source_document": 1}, "consistency": [{"field": "estimated_amount", "documents": [1, 3], "authoritative_document": 3, "rule": "latest_estimate_wins"}]}`

## b-extract-r3train-0157 (complaint, layout web_form, noise name_variant)

```text
=== Document 1 of 5: Web form, 23/01/2026, Complaints web form ===
Online complaint form
Submitted: 23/01/2026 21:19
Name: Vik Dummer
Email: vdummer@example.org
Product: Premier current account
Describe your complaint: This is about my Premier current account with Exampleford Bank plc. (account ending 3432) I first noticed the problem on 21 Dec 2025 when I checked and nothing had happened. I asked for copies of my old statements a month ago and they have still not come. I ended up having to use a day of my leave to sort it out. Please sort this out now and confirm when it is done.

=== Document 2 of 5: Email (outbound), 28 Jan 2026, Customer relations ===
From: Customer Relations <customer.relations@exampleford.example.com>
To: vdummer@example.org
Date: 28 Jan 2026
Subject: Your complaint

Dear Mr Dummer,

Thank you for contacting us on 23 Jan 2026 about your concerns. We have logged your complaint under reference CR/3592293. If anything changes in the meantime, please tell us.

We are looking into the points you raised and will write to you again once our review is complete. If you have any more information, please reply quoting your reference. If you need us to write to you in a different way, for example in large print, please let us know.

Yours sincerely,
Quin Nullberg
Customer Relations
Exampleford Bank plc

This email and any attachments are confidential and intended only for the named recipient. If you have received it in error, please tell the sender and delete it.

=== Document 3 of 5: Call note, 2 Feb 2026, Contact centre system ===
CALL NOTE | inbound | agent: Quin Nullberg | caller: V. Dummer | 02/02/2026 13:21
- Customer called in.
- Identity verified.
- Customer asked us to confirm the complaint by email.
- Call duration 8 minutes.
- Customer frustrated at having to call again; call back offered.
- Advised customer we will write within the usual timescale.

=== Document 4 of 5: Call note, 09/02/2026, Contact centre system ===
CALL NOTE | inbound | agent: Quin Nullberg | caller: V. Dummer | 9 Feb 2026 14:35
- Customer called again about the open complaint.
- Identity verified.
- Talked the customer through the complaints process.

=== Document 5 of 5: Activity extract (internal), 09/02/2026, Core banking system ===
ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 25/10/2025 to 21/12/2025    Currency: GBP
Printed: 09/02/2026 by complaints investigation

Date        Description                                              Amount     Balance
28/10/2025  Salary - Westbrook Logistics payroll                   2,280.71    5,417.19
29/10/2025  Card purchase Maple Street Cafe SAMPLEHAM                 -5.12    5,412.07
29/10/2025  DD Northline Mobile                                      -18.27    5,393.80
29/10/2025  SO Rent - Oakridge Lettings                             -703.57    4,690.23
30/10/2025  Card purchase Summit DIY SAMPLEHAM                       -42.59    4,647.64
31/10/2025  Card purchase Elm Road Bakery SAMPLEHAM                   -5.70    4,641.94
02/11/2025  Card purchase Elm Road Bakery SAMPLEHAM                  -13.94    4,628.00
03/11/2025  Card purchase Summit DIY SAMPLEHAM                       -66.35    4,561.65
04/11/2025  Card purchase Harbour Fresh Market SAMPLEHAM             -71.57    4,490.08
12/11/2025  Card purchase Summit DIY SAMPLEHAM                       -85.02    4,405.06
15/11/2025  Card purchase Lakeview Grocers SAMPLEHAM                 -80.01    4,325.05
18/11/2025  Card purchase Maple Street Cafe SAMPLEHAM                -16.54    4,308.51
19/11/2025  Card purchase Elm Road Bakery SAMPLEHAM                   -7.56    4,300.95
20/11/2025  Card purchase Maple Street Cafe SAMPLEHAM                -19.69    4,281.26
25/11/2025  Salary - Westbrook Logistics payroll                   2,280.71    6,561.97
28/11/2025  DD Northline Mobile                                      -18.27    6,543.70
28/11/2025  SO Rent - Oakridge Lettings                             -703.57    5,840.13
01/12/2025  Card purchase Lakeview Grocers SAMPLEHAM                -100.11    5,740.02
08/12/2025  Card purchase Summit DIY SAMPLEHAM                       -19.17    5,720.85
10/12/2025  Card purchase Brookside Pet Supplies SAMPLEHAM           -10.46    5,710.39
10/12/2025  Card purchase Summit DIY SAMPLEHAM                       -81.10    5,629.29
11/12/2025  Card purchase Harbour Fresh Market SAMPLEHAM             -50.14    5,579.15
15/12/2025  Card purchase Elm Road Bakery SAMPLEHAM                  -11.92    5,567.23
17/12/2025  Card purchase Summit DIY SAMPLEHAM                       -70.30    5,496.93

Posted items only; pending and declined items are not shown. Balance is the end-of-day balance.
```

Gold: `{"complainant_name": {"value": "Vik Dummer", "source_document": 1}, "account_last4": {"value": "3432", "source_document": 1}, "product": {"value": "Premier current account", "source_document": 1}, "firm_reference": {"value": "CR/3592293", "source_document": 2}, "desired_outcome": {"value": "fix_servicing", "source_document": 1}, "issues": [{"issue": "servicing_delay", "evidence_quote": "I asked for copies of my old statements a month ago and they have still not come.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-01-23", "channel": "web_form", "party": "customer", "source_document": 1}, {"date": "2026-01-28", "channel": "email", "party": "firm", "source_document": 2}, {"date": "2026-02-02", "channel": "phone", "party": "customer", "source_document": 3}, {"date": "2026-02-09", "channel": "phone", "party": "customer", "source_document": 4}], "consistency": []}`

## b-extract-r3train-0576 (kyc_loan, layout application_first, noise none)

```text
=== Document 1 of 6: Application summary, November 11, 2026, Loan origination system ===
Application reference: LA-2026-711201
Application date: 11/09/2026
Product: Small business term loan
Borrower (legal name): Sandboxer Data Services LLC
Entity type: limited liability company
Amount requested: 646,000.00 USD
Purpose: New car purchase
Guarantor 1
  Name: Vik Fixtureson
  Date of birth: 03/04/1969
  Home address: 7466 Synthetic Road
  City / State / ZIP: Placeholder Springs, CO 00010
  Phone: (719) 555-0144
  Employer: Sandboxer Data Services LLC
  Position: Owner and managing member
  Stated annual income (gross): $67,500.00

Housing: Own with mortgage, monthly payment $1,034.17

Liabilities (monthly payments)
Creditor                 | Type           | Balance    | Monthly payment
-------------------------+----------------+------------+----------------
Trialby Mortgage Company | Mortgage       | 160,047.86 | 1,034.17       
Samplefield Bank         | Line of credit | 2,506.71   | 67.50          

Assets
  Checking and savings: $34,861.59
  Retirement accounts: $134,300.94

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 2 of 6: Payslip, 2026-11-11, Customer upload portal ===
Sandboxer Data Services LLC
880 Commerce Way, Placeholder Springs, CO
Employee: Vik Fixtureson    Employee ID: E65395
Pay period: 10/16/2026 - 10/31/2026
Pay date: 10/30/2026    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate | Current  | YTD      
---------+-------+------+----------+----------
Salary   |       |      | 2,812.50 | 56,250.00

Deductions         | Current
-------------------+--------
Federal income tax | 287.02 
Social Security    | 174.38 
Medicare           | 40.78  
State income tax   | 116.32 
401(k)             | 168.75 

Gross pay (current): 2,812.50 USD
Net pay: 2,025.25 USD    Paid by direct deposit
YTD gross: 56,250.00 USD    YTD net: 40,505.00 USD

=== Document 3 of 6: Payslip, November 10, 2026, Mobile app upload ===
Sandboxer Data Services LLC
880 Commerce Way, Placeholder Springs, CO
Employee: Vik Fixtureson    Employee ID: E65395
Pay period: 10/01/2026 - 10/15/2026
Pay date: 10/15/2026    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate | Current  | YTD      
---------+-------+------+----------+----------
Salary   |       |      | 2,812.50 | 53,437.50

Deductions         | Current
-------------------+--------
Federal income tax | 287.02 
Social Security    | 174.38 
Medicare           | 40.78  
State income tax   | 116.32 
401(k)             | 168.75 

Gross pay (current): 2,812.50 USD
Net pay: 2,025.25 USD    Paid by direct deposit
YTD gross: 53,437.50 USD    YTD net: 38,479.75 USD

=== Document 4 of 6: Bank statement, November 12, 2026, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Vik Fixtureson
Checking account ****9557
Statement period: 10/05/2026 to 11/04/2026
Opening balance: $3,661.99

Date       | Description                                            | Debit    | Credit   | Balance 
-----------+--------------------------------------------------------+----------+----------+---------
10/05/2026 | TRIALBY MORTGAGE COMPANY PAYMENT                       | 1,034.17 |          | 2,627.82
10/07/2026 | DEBIT CARD PURCHASE WELLCARE PHARMACY PLACEHOLDER S CO | 15.83    |          | 2,611.99
10/07/2026 | TRANSFER TO SAVINGS                                    | 420.00   |          | 2,191.99
10/13/2026 | NOVA MOBILE AUTOPAY                                    | 45.70    |          | 2,146.29
10/14/2026 | STREAMFLIX                                             | 15.49    |          | 2,130.80
10/15/2026 | DIRECT DEP SANDBOXER DATA SERVICES                     |          | 2,025.25 | 4,156.05
10/19/2026 | CONSOLIDATED POWER AUTOPAY                             | 183.81   |          | 3,972.24
10/19/2026 | SAMPLEFIELD BANK PAYMENT                               | 67.50    |          | 3,904.74
10/26/2026 | CLOUDDRIVE STORAGE                                     | 2.99     |          | 3,901.75
10/29/2026 | DEBIT CARD PURCHASE FRESHWAY MARKET PLACEHOLDER S CO   | 187.97   |          | 3,713.78
10/29/2026 | DEBIT CARD PURCHASE QUIKFILL #2602 PLACEHOLDER S CO    | 47.71    |          | 3,666.07
10/30/2026 | DIRECT DEP SANDBOXER DATA SERVICES                     |          | 2,025.25 | 5,691.32
11/01/2026 | DEBIT CARD PURCHASE FRESHWAY MARKET PLACEHOLDER S CO   | 145.62   |          | 5,545.70
11/02/2026 | NEWSPAPER DIGITAL                                      | 7.99     |          | 5,537.71
11/03/2026 | TRIALBY MORTGAGE COMPANY PAYMENT                       | 1,034.17 |          | 4,503.54
11/03/2026 | DEBIT CARD PURCHASE QUIKFILL #2602 PLACEHOLDER S CO    | 30.24    |          | 4,473.30

Closing balance: $4,473.30

=== Document 5 of 6: Ownership certification, 2026-11-10, Branch scan ===
CERTIFICATION REGARDING BENEFICIAL OWNERS OF LEGAL ENTITY CUSTOMERS (summary)
Legal name of entity: Sandboxer Data Services LLC
Section I: individuals owning 25 percent or more, and Section II: one individual with significant control, as listed by the certifying person.

Name           | Title           | Ownership % | Control person
---------------+-----------------+-------------+---------------
Vik Fixtureson | Managing member | 24.9%       | Yes           
Milo Templeby  | Manager         | 60%         |               
Sami Synthby   | Manager         | 10.00%      | NO            
Gale Testwood  | Member          | 5.1%        |               

Certified by: Vik Fixtureson
Date of certification: 10/31/2026

=== Document 6 of 6: Cover note, 2026-11-13, Loan origination system ===
To: Small business underwriting
From: Hana Specimen, loan officer

Package for Sandboxer Data Services LLC is complete and ready for underwriting.
Closing and note signing are scheduled for 12/14/2026.
The guarantor's pay stubs come from the business payroll.
```

Gold: `{"business_name": {"value": "Sandboxer Data Services LLC", "source_document": 1}, "loan_amount_requested": {"value": "646000.00", "source_document": 1}, "loan_purpose": {"value": "vehicle_purchase", "source_document": 1}, "note_date": {"value": "2026-12-14", "source_document": 6}, "applicants": [{"full_name": {"value": "Vik Fixtureson", "source_document": 1}, "date_of_birth": {"value": "1969-03-04", "source_document": 1}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "7466 Synthetic Road", "source_document": 1}, "city": {"value": "Placeholder Springs", "source_document": 1}, "postcode_or_zip": {"value": "00010", "source_document": 1}, "employer": {"value": "Sandboxer Data Services LLC", "source_document": 1}}], "beneficial_owners": [{"name": "Vik Fixtureson", "ownership_percent": "24.9", "control_person": "yes", "source_document": 5}, {"name": "Milo Templeby", "ownership_percent": "60", "control_person": "UNKNOWN", "source_document": 5}, {"name": "Sami Synthby", "ownership_percent": "10.00", "control_person": "no", "source_document": 5}, {"name": "Gale Testwood", "ownership_percent": "5.1", "control_person": "UNKNOWN", "source_document": 5}], "income": [{"applicant": 1, "payer": "Sandboxer Data Services LLC", "amount": "67500.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Sandboxer Data Services LLC", "amount": "2812.50", "frequency": "semi_monthly", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Sandboxer Data Services LLC", "amount": "2812.50", "frequency": "semi_monthly", "basis": "gross", "source_document": 3}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-11-09"}, {"source_document": 2, "type": "pay_stub", "date": "2026-10-30"}, {"source_document": 3, "type": "pay_stub", "date": "2026-10-15"}, {"source_document": 4, "type": "bank_statement", "date": "2026-11-04"}, {"source_document": 5, "type": "beneficial_ownership_table", "date": "2026-10-31"}, {"source_document": 6, "type": "cover_note", "date": "UNKNOWN"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": ["Milo Templeby"], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false}}`
