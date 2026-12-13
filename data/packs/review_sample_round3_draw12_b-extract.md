# Review sample, round 3 (generator 1.7.5)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 12. Verdicts are in data/REVIEW.md.

## b-extract-r3val-0109 (submission, layout abbrev, noise subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 2026-03-24, submissions inbox ===
From: Milo Testwood <mtestwood@lanternhill.example.com>
To: submissions@example.com
Date: 2026-03-24
Subject: New business submission - Templeby Restaurants Group, Inc. - eff 2026-06-01

Hi Gus,

Please find attached our new business submission for Templeby Restaurants Group, Inc., which operates a group of casual dining restaurants from 8 locations, including the head office.

Lines requested: Commercial Property (special form) and Workers' Comp
Proposed effective date: 2026-06-01
Requesting a blanket limit of $30,300,000.00 across all locations.
The commercial auto and general liability stay with the incumbent and are not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- Workers compensation: estimated annual payroll $12,614,000.00 (office and clerical $1,759,000.00, kitchen and wait staff $10,855,000.00); experience mod 0.93.

Risk details:
- Forklift and machine operators are trained and recertified every three years.
- The insured will host a loss control survey before binding.

Attachments: Schedule of values; Commercial Property loss run; Workers Compensation loss run; Prior coverage summary.
Happy to set up a call with the CFO if helpful.

Thanks,
Milo Testwood
Lanternhill Insurance Services, Inc.
(512) 555-0166

=== Document 2 of 5: Schedule of values, 2026-03-24, email attachment ===
STATEMENT OF VALUES - Templeby Restaurants Group, Inc.
Values in USD

Loc | Address                                   | Const                   | Occ        | Yr   | Stry | Spr     | Bldg       | BPP       | BI/EE     | TIV       
----+-------------------------------------------+-------------------------+------------+------+------+---------+------------+-----------+-----------+-----------
1   | 4109 Example Street, Demo Falls, MN 00097 | Masonry                 | Restaurant | 1996 | 1    | Yes     | 1,522,000  | 600,000   | 236,000   | 2,358,000 
2   | 2974 Stub Close, Demo Falls, MN 00093     | Frame                   | Restaurant | 1990 | 1    | Partial | 2,041,000  | 426,000   | 600,000   | 3,067,000 
3   | 4466 Test Court, Demo Falls, MN 00064     | Frame                   | Restaurant | 1932 | 1    | Yes     | 2,504,000  | 795,000   | 953,000   | 4,252,000 
4   | 3091 Synthetic Road, Demo Falls, MN 00071 | Fire Resistive          | Restaurant | 1968 | 1    | Partial | 2,340,000  | 1,033,000 | 456,000   | 3,829,000 
5   | 5980 Demo Drive, Demo Falls, MN 00012     | Masonry                 | Restaurant | 1971 | 1    | No      | 2,622,000  | 879,000   | 698,000   | 4,199,000 
6   | 4053 Test Court, Demo Falls, MN 00048     | Modified Fire Resistive | Office     | 1990 | 1    | No      | 1,640,000  | 193,000   | 126,000   | 1,959,000 
7   | 2303 Demo Drive, Demo Falls, MN 00039     | Modified Fire Resistive | Restaurant | 2014 | 1    | Partial | 2,971,000  | 789,000   | 822,000   | 4,582,000 
8   | 826 Demo Drive, Demo Falls, MN 00032      | Tilt-up Concrete        | Restaurant | 1967 | 2    | Yes     | 3,916,000  | 1,605,000 | 565,000   | 6,086,000 
    | Subtotal MN (8 locations)                 |                         |            |      |      |         | 19,556,000 | 6,320,000 | 4,456,000 | 30,332,000
    | TOTAL                                     |                         |            |      |      |         | 19,556,000 | 6,320,000 | 4,456,000 | 30,332,000

=== Document 3 of 5: Commercial Property loss run, 2026-03-13, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Templeby Restaurants Group, Inc.
Policy: CPP8808558   Terms: 2022-06-01 to 2026-06-01
Valued as of: 2026-03-13

No claims reported for the policy terms shown.

=== Document 4 of 5: Workers Compensation loss run, 2026-03-13, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - WORKERS COMPENSATION
Named insured: Templeby Restaurants Group, Inc.
Policy: WC2151896   Terms: 2022-06-01 to 2026-06-01
Valued as of: 2026-03-13
Claims shown: lost-time (indemnity) claims only; medical-only claims are not listed.

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2022-2023 | 2      | 5,121.94   | 435.15    | 5,557.09  
2023-2024 | 4      | 211,423.47 | 0.00      | 211,423.47
2024-2025 | 6      | 187,273.56 | 19,658.00 | 206,931.56
2025-2026 | 5      | 129,145.47 | 27,178.83 | 156,324.30

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                           | Status   | Paid       | Reserve   | Incurred  
----------+-----------+--------------+---------------------------------------+----------+------------+-----------+-----------
WC-121458 | 2024-2025 | 2024-08-05   | Employee hand laceration              | Closed   | 9,776.00   | 0.00      | 9,776.00  
WC-138334 | 2022-2023 | 2022-07-31   | Burn from fryer oil                   | Reopened | 1,643.57   | 435.15    | 2,078.72  
WC-164746 | 2024-2025 | 2025-01-11   | Burn from fryer oil                   | Closed   | 9,853.00   | 0.00      | 9,853.00  
WC-187270 | 2024-2025 | 2024-09-05   | Back strain lifting carton            | Reopened | 25,557.00  | 19,658.00 | 45,215.00 
WC-246695 | 2022-2023 | 2023-05-25   | Employee cut by box cutter            | Closed   | 3,478.37   | 0.00      | 3,478.37  
WC-275490 | 2024-2025 | 2024-12-09   | Employee slipped on wet kitchen floor | Closed   | 69,396.00  | 0.00      | 69,396.00 
WC-288215 | 2023-2024 | 2024-02-11   | Employee fell from ladder             | Closed   | 6,187.00   | 0.00      | 6,187.00  
WC-330255 | 2025-2026 | 2026-03-01   | Employee hand laceration              | Open     | 0.00       | 3,341.83  | 3,341.83  
WC-360051 | 2025-2026 | 2025-11-08   | Employee hand laceration              | Open     | 0.00       | 14,745.00 | 14,745.00 
WC-380511 | 2025-2026 | 2026-02-27   | Repetitive strain injury              | Closed   | 122,481.47 | 0.00      | 122,481.47
WC-431279 | 2023-2024 | 2024-04-29   | Employee slipped on wet kitchen floor | Closed   | 92,371.48  | 0.00      | 92,371.48 
WC-553538 | 2025-2026 | 2026-01-29   | Employee fell from ladder             | Open     | 6,664.00   | 7,418.00  | 14,082.00 
WC-573087 | 2024-2025 | 2025-03-30   | Gradual back injury from lifting      | Closed   | 30,952.93  | 0.00      | 30,952.93 
WC-701679 | 2024-2025 | 2024-11-16   | Back strain lifting carton            | Closed   | 41,738.63  | 0.00      | 41,738.63 
WC-767167 | 2023-2024 | 2023-11-12   | Burn from fryer oil                   | Closed   | 3,380.07   | 0.00      | 3,380.07  
WC-853931 | 2023-2024 | 2024-02-27   | Employee slipped on wet kitchen floor | Closed   | 109,484.92 | 0.00      | 109,484.92
WC-859535 | 2025-2026 | 2025-12-14   | Employee cut by box cutter            | Open     | 0.00       | 1,674.00  | 1,674.00  

Claims: 17   Total paid: 532,964.44   Total reserve: 47,271.98

=== Document 5 of 5: Prior coverage summary, 2026-03-24, broker ===
Line                 | Carrier                            | Expiring term from | Limit                   | Premium    
---------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Auto      | Testbridge Specialty Insurance     | 2025-06-01         | $1,000,000 CSL          | $7,800.00  
Commercial Property  | Placeholder Casualty Insurance Co. | 2025-06-01         | $30,300,000.00          | $52,800.00 
General Liability    | Placeholder Casualty Insurance Co. | 2025-06-01         | $1,000,000 / $2,000,000 | $134,800.00
Workers Compensation | Example Mutual Insurance Co.       | 2025-06-01         | Statutory / $1,000,000  | $481,900.00
```

Gold: `{"insured_name": {"value": "Templeby Restaurants Group, Inc.", "source_document": 1}, "broker_name": {"value": "Lanternhill Insurance Services, Inc.", "source_document": 1}, "effective_date": {"value": "2026-06-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property (special form) and Workers' Comp", "source_document": 1}, "requested_limit": {"value": "30300000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "4109 Example Street, Demo Falls, MN 00097", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "1996", "stories": "1", "sprinklered": "yes", "building_value": "1522000.00", "contents_value": "600000.00", "business_income_value": "236000.00", "source_document": 2}, {"location_number": "2", "address": "2974 Stub Close, Demo Falls, MN 00093", "construction": "Frame", "occupancy": "Restaurant", "year_built": "1990", "stories": "1", "sprinklered": "partial", "building_value": "2041000.00", "contents_value": "426000.00", "business_income_value": "600000.00", "source_document": 2}, {"location_number": "3", "address": "4466 Test Court, Demo Falls, MN 00064", "construction": "Frame", "occupancy": "Restaurant", "year_built": "1932", "stories": "1", "sprinklered": "yes", "building_value": "2504000.00", "contents_value": "795000.00", "business_income_value": "953000.00", "source_document": 2}, {"location_number": "4", "address": "3091 Synthetic Road, Demo Falls, MN 00071", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1968", "stories": "1", "sprinklered": "partial", "building_value": "2340000.00", "contents_value": "1033000.00", "business_income_value": "456000.00", "source_document": 2}, {"location_number": "5", "address": "5980 Demo Drive, Demo Falls, MN 00012", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "1971", "stories": "1", "sprinklered": "no", "building_value": "2622000.00", "contents_value": "879000.00", "business_income_value": "698000.00", "source_document": 2}, {"location_number": "6", "address": "4053 Test Court, Demo Falls, MN 00048", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "1990", "stories": "1", "sprinklered": "no", "building_value": "1640000.00", "contents_value": "193000.00", "business_income_value": "126000.00", "source_document": 2}, {"location_number": "7", "address": "2303 Demo Drive, Demo Falls, MN 00039", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "2014", "stories": "1", "sprinklered": "partial", "building_value": "2971000.00", "contents_value": "789000.00", "business_income_value": "822000.00", "source_document": 2}, {"location_number": "8", "address": "826 Demo Drive, Demo Falls, MN 00032", "construction": "Tilt-up Concrete", "occupancy": "Restaurant", "year_built": "1967", "stories": "2", "sprinklered": "yes", "building_value": "3916000.00", "contents_value": "1605000.00", "business_income_value": "565000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-07-31", "cause": "Burn from fryer oil", "paid": "1643.57", "reserved": "435.15", "status": "reopened", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2023-05-25", "cause": "Employee cut by box cutter", "paid": "3478.37", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2023-11-12", "cause": "Burn from fryer oil", "paid": "3380.07", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-02-11", "cause": "Employee fell from ladder", "paid": "6187.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-02-27", "cause": "Employee slipped on wet kitchen floor", "paid": "109484.92", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-04-29", "cause": "Employee slipped on wet kitchen floor", "paid": "92371.48", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-08-05", "cause": "Employee hand laceration", "paid": "9776.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-09-05", "cause": "Back strain lifting carton", "paid": "25557.00", "reserved": "19658.00", "status": "reopened", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-11-16", "cause": "Back strain lifting carton", "paid": "41738.63", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2024-12-09", "cause": "Employee slipped on wet kitchen floor", "paid": "69396.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2025-01-11", "cause": "Burn from fryer oil", "paid": "9853.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2025-03-30", "cause": "Gradual back injury from lifting", "paid": "30952.93", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2025-11-08", "cause": "Employee hand laceration", "paid": "0.00", "reserved": "14745.00", "status": "open", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2025-12-14", "cause": "Employee cut by box cutter", "paid": "0.00", "reserved": "1674.00", "status": "open", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2026-01-29", "cause": "Employee fell from ladder", "paid": "6664.00", "reserved": "7418.00", "status": "open", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2026-02-27", "cause": "Repetitive strain injury", "paid": "122481.47", "reserved": "0.00", "status": "closed", "valuation_date": "2026-03-13", "source_document": 4}, {"date_of_loss": "2026-03-01", "cause": "Employee hand laceration", "paid": "0.00", "reserved": "3341.83", "status": "open", "valuation_date": "2026-03-13", "source_document": 4}], "totals": {"location_count": "8", "total_building": "19556000.00", "total_contents": "6320000.00", "total_business_income": "4456000.00", "total_insured_value": "30332000.00", "loss_count": "17", "total_paid": "532964.44", "total_reserved": "47271.98", "total_incurred": "580236.42"}, "consistency": []}`

## b-extract-r3train-2044 (kyc_loan, layout application_first, noise ocr)

```text
=== Document 1 of 7: Application, December 1, 2026, Loan origination system ===
Application reference: LA-2026-338105
Application date: 2026-11-29
Product: Unsecured personal loan
Amount requested: 30,500.00 USD
Purpose: Roof replacement
Primary applicant 1
  Name: Nia Notreal
  Date of birth: 1977-02-23
  Home address: 4405 Mock Boulevard
  City / State / ZIP: Synthfield, IL 00088
  Phone: (630) 555-0189
  Employer: Trialby Veterinary Clinic
  Position: Veterinary Technician
  Stated annual income (gross): $59,800.00
Co-applicant 2
  Name: Gale Sandboxer
  Date of birth: 1994-04-13
  Home address: 4405 Mock Boulevard
  City / State / ZIP: Synthfield, IL 00088
  Phone: (217) 555-0196
  Employer: Nullberg Freight
  Position: Warehouse Lead
  Stated annual income (gross): $45,700.00

Housing: Own (no mortgage)

Liabilities (monthly payments)
Creditor             | Type           | Balance   | Monthly payment
---------------------+----------------+-----------+----------------
Dummer Card Services | Credit card    | 2,552.07  | 73.28          
Quillfeather Bank    | Line of credit | 14,927.47 | 392.74         

Assets
  Checking and savings: $29,692.05
  Retirement accounts: $134,777.26

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 7: Driver's license scan, December 5, 2026, Branch scan ===
STATE OF IL  DRIVER LICENSE
DL NO: TEST-ID-614YLA
Name: NIA NOTREAL
DOB: 02/23/1977
ADDRESS: 4405 MOCK BOULEVARD, SYNTHFIELD IL 00088
CLASS: D  SEX: M  HGT: 5-07
Expires: 01/24/2029
[image of holder]  [signature]

=== Document 3 of 7: Driver's license scan, 2026-12-04, Mobile app upload ===
[fax copy]
STATE OF IL  DRIVER LICENSE
DL NO: TEST-ID-7R1RLK
Name: GALE SANDBOXER
DOB: 04/13/1994
ADDRESS: 4405 MOC`K  BOULEVARD, SYNTHFIELD IL 00088
CLASS: D  SEX: X  HGT: 5-09
Issued: 05/07/2026    Expires: 05/07/2030
[image of holder]  [signature]

=== Document 4 of 7: Payslip, 2026-12-05, Secure message attachment ===
[scan quality: low]
Trialby Veterinary Clinic Group
497 Commerce Way, Synthfield, IL
Employee: Nia Notreal    Employee ID: E50460
Pay period: 2026-10-01 - 2026-10-31
Pay date: 2026-10-30    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 21.8273 | 3,783.33 | 37,833.30

Deductions         | Cur'rent
-------------------+--------
Federal income tax | 504.23 
Social Security    | 234.57 
Medicare           | 54.86  
State income tax   | 164.28 
401(k)             | 227.00 

Gross pay (current): 3,783.33 USD
Net pay: 2,598.39 USD    Paid by direct deposit
YTD gross: 37,882.41 USD    YTD net: 26,017.47 USD

=== Document 5 of 7: Pay stub, 2026-11-30, Mobile app upload ===
Trialby Veterinary Clinic Group
497 Commerce Way, Synthfield, IL
Employee: Nia Notreal    Employee ID: E50460
Pay period: 2026-09-01 - 2026-09-30
Pay date: 2026-09-30    Pay frequency: MONTHLY

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 21.8273 | 3,783.33 | 34,049.97
Overtime | 1.50   | 32.74   | 49.11    | 49.11    

Deductions         | Current
-------------------+--------
Federal income tax | 510.78 
Social Security    | 237.61 
Medicare           | 55.57  
State income tax   | 166.57 
401(k)             | 229.95 

Gross pay (current): $3,832.44
Net pay: $2,631.96    Paid by direct deposit
YTD gross: $34,099.08    YTD net: $23,419.08

=== Document 6 of 7: Pay stub, December 1, 2026, Loan origination system ===
Nullberg Freight LLC
771 Main Street, Synthfield, IL
Employee: Gale Sandboxer    Employee ID: E91949
Pay period: 2026-11-07 - 2026-11-13
Pay date: 2026-11-13    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current | YTD      
---------+-------+---------+---------+----------
Regular  |. 40.00 | 21.9713 | 878.85  | 40,427.10

Deductions         | Current
-------------------+--------
Federal income tax | 102.66 
Social Security    | 54.49  
Medicare
          | 12.74  
State income tax   | 39.48  
401(k)             | 26.37  

Gross pay (current): $878.85
Net pay: $643.11    Paid by direct deposit
YTD gross: $40,427.10    YTD net: $29,583.06

=== Document 7 of 7: Bank statement, 2026-12-05, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Nia Notreal and Gale Sandboxer
Checking account ****3872
Statement period: 2026-09-23 to 2026-11-22
Opening balance: $1,264.54

Date       | Description                                  | Debit  | Credit   | Balance 
-----------+----------------------------------------------+--------+----------+---------
2026-09-24 | VIDEOHUB PREMIUM                             | 22.99  |          | 1,241.55
2026-09-25 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 1,884.66
2026-09-25 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 107.74 |          | 1,776.92
2026-09-28 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 70.39  |          | 1,706.53
2026-09-29 | POS LUCKY NOODLE SYNTHFIELD IL               | 10.72  |          | 1,695.81
2026-09-30 | DIRECT DEP TRIALBY VETERINARY CLINI          |        | 2,631.96 | 4,327.77
2026-09-30 | POS CORNER DRUG SYNTHFIELD IL                | 15.95  |          | 4,311.82
2026-10-01 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 181.82 |          | 4,130.00
2026-10-01 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 188.02 |          | 3,941.98
2026-10-02 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 4,585.09
2026-10-02 | ATM WITHDRAWAL                               | 140.00 |          | 4,445.09
2026-10-03 | POS BEAN THERE COFFEE SYNTHFIELD IL          | 43.99  |          | 4,401.10
2026-10-03 | POS QUIKFILL #2960 SYNTHFIELD IL             | 55.12  |          | 4,345.98
2026-10-08 | QUILLFEATHER BANK PAYMENT                    | 392.74 |          | 3,953.24
2026-10-08 | TRANSFER TO SAVINGS                          | 100.00 |          | 3,853.24
2026-10-09 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 4,496.35
2026-10-11 | POS CROSSROADS GAS SYNTHFIELD IL             | 61.08  |          | 4,435.27
2026-10-11 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 202.75 |          | 4,232.52
2026-10-14 | COUNTY ELECTRIC COOP AUTOPAY                 | 186.61 |          | 4,045.91
2026-10-14 | NOVA MOBILE AUTOPAY                          | 74.58  |          | 3,971.33
2026-10-14 | POS MAPLE LEAF MARKET #4933 SYNTHFIELD IL    | 152.99 |          | 3,818.34
2026-10-16 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 4,461.45
2026-10-16 | DUMMER CARD SERVICES PAYMENT                 | 73.28  |          | 4,388.17
2026-10-17 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 60.54  |          | 4,327.63
2026-10-19 | TUNEBOX MUSIC                                | 10.99  |          | 4,316.64
2026-10-21 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 34.39  |          | 4,282.25
2026-10-21 | POS QUIKFILL #2960 SYNTHFIELD IL             | 40.69  |          | 4,241.56
2026-10-23 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 4,884.67
2026-10-26 | VIDEOHUB PREMIUM                             | 22.99  |          | 4,861.68
2026-10-26 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 196.41 |          | 4,665.27
2026-10-30 | DIRECT DEP TRIALBY VETERINARY CLINI          |        | 2,598.39 | 7,263.66
2026-10-30 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 7,906.77
2026-10-30 | TRANSFER TO SAVINGS                          | 420.00 |          | 7,486.77
2026-10-31 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 188.00 |          | 7,298.77
2026-11-01 | POS QUIKFILL #2960 SYNTHFIELD IL             | 44.63  |          | 7,254.14
2026-11-02 | POS CROSSROADS GAS SYNTHFIELD IL             | 48.22  |          | 7,205.92
2026-11-02 | TRANSFER TO SAVINGS                          | 440.00 |          | 6,765.92
2026-11-03 | POS BUILDRIGHT HOME CENTER SYNTHFIELD IL     | 132.86 |          | 6,633.06
2026-11-04 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 212.05 |          | 6,421.01
2026-11-06 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 7,064.12
2026-11-07 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 106.33 |          | 6,957.79
2026-11-08 | POS CORNER DRUG SYNTHFIELD IL                | 19.68  |          | 6,938.11
2026-11-09 | QUILLFEATHER BANK PAYMENT                    | 392.74 |          | 6,545.37
2026-11-09 | ATM WITHDRAWAL                               | 100.00 |          | 6,445.37
2026-11-09 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 104.86 |          | 6,340.51
2026-11-10 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 195.84 |          | 6,144.67
2026-11-10 | POS QUIKFILL #2960 SYNTHFIELD IL             | 72.33  |          | 6,072.34
2026-11-12 | POS CROSSROADS GAS SYNTHFIELD IL             | 48.00  |          | 6,024.34
2026-11-12 | POS LUCKY NOODLE SYNTHFIELD IL               | 14.59  |          | 6,009.75
2026-11-12 | POS QUIKFILL #2960 SYNTHFIELD IL             | 70.86  |          | 5,938.89
2026-11-13 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 6,582.00
2026-11-16 | COUNTY ELECTRIC COOP AUTOPAY                 | 109.20 |          | 6,472.80
2026-11-16 | DUMMER CARD SERVICES PAYMENT                 | 73.28  |          | 6,399.52
2026-11-16 | NOVA MOBILE AUTOPAY                          | 74.58  |          | 6,324.94
2026-11-18 | TUNEBOX MUSIC                                | 10.99  |          | 6,313.95
2026-11-18 | POS HARVEST FRESH MARKET #2298 SYNTHFIELD IL | 166.52 |          | 6,147.43
2026-11-20 | PAYROLL DEP NULLBERG FREIGHT LLC             |        | 643.11   | 6,790.54

Closing balance: $6,790.54
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "30500.00", "source_document": 1}, "loan_purpose": {"value": "home_improvement", "source_document": 1}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "NIA NOTREAL", "source_document": 2}, "date_of_birth": {"value": "1977-02-23", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 2}, "id_document_number": {"value": "TEST-ID-614YLA", "source_document": 2}, "address_line1": {"value": "4405 Mock Boulevard", "source_document": 1}, "city": {"value": "Synthfield", "source_document": 1}, "postcode_or_zip": {"value": "00088", "source_document": 1}, "employer": {"value": "Trialby Veterinary Clinic", "source_document": 1}}, {"full_name": {"value": "GALE SANDBOXER", "source_document": 3}, "date_of_birth": {"value": "1994-04-13", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 3}, "id_document_number": {"value": "TEST-ID-7R1RLK", "source_document": 3}, "address_line1": {"value": "4405 Mock Boulevard", "source_document": 1}, "city": {"value": "Synthfield", "source_document": 1}, "postcode_or_zip": {"value": "00088", "source_document": 1}, "employer": {"value": "Nullberg Freight", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Trialby Veterinary Clinic", "amount": "59800.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Nullberg Freight", "amount": "45700.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Trialby Veterinary Clinic Group", "amount": "3783.33", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Trialby Veterinary Clinic Group", "amount": "3832.44", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Nullberg Freight LLC", "amount": "878.85", "frequency": "weekly", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-11-29"}, {"source_document": 2, "type": "identity_document", "date": "UNKNOWN"}, {"source_document": 3, "type": "identity_document", "date": "2026-05-07"}, {"source_document": 4, "type": "pay_stub", "date": "2026-10-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 6, "type": "pay_stub", "date": "2026-11-13"}, {"source_document": 7, "type": "bank_statement", "date": "2026-11-22"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": true, "2": false}}`

## b-extract-r3val-0198 (fnol, layout fax, noise correction, mixed_date_formats, ocr, quoted_thread)

```text
=== Document 1 of 4: Faxed loss notice, July 10, 2026, Fax inbound ===
FAX FROM (215) 555-0144  July 10,
2026  PAGE 1 OF 1
PROPERTY LOSS NOTICE
POLICY NUMBER: HO-6997919
NAME OF INSURED: Milo Ashgrove-Test
DATE OF LOSS: 2026-07-07
TIME. OF LOSS: 
LOCATION OF LOSS: 887 Placeholder Avenue, Mockburg, PA 00059
DESCRIPTION OF LOSS: windows smashed by vandals
INJURIES: 
POLICE / FIRE DEPT. REPORT NO.: PD-231584
ESTIMATED AMOUNT: 
INSURED PHONE (BEST): (215) 555-0136
REPORTED BY: Agent on behalf of insured
REMARKS: A nei`ghbor called the insured about it while the insured was out. The i`nsured is making a list of what is missing. Dwelling: single.-family home, built 2016, owner-occupied. Mortgage company listed on the policy: Placeholt Home Lending.

=== Document 2 of 4: Claim acknowledgement, 2026-07-10, Claims system ===
Dear Milo Ashgrove-Test,

Thank you for reporting your loss. We have opened claim C267565528 under policy HO-6997919. Your claim is assigned to Milo Fictor, who will contact you within one business day. You can reach your adjuster directly on (215) 555-0103.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. It is a crime to knowingly provide false, incomplete or misleading information to an insurance company for the purpose of defrauding it.

Claims Service Team

=== Document 3 of 4: Police incident summary, 07/13/2026, Uploaded by insured ===
INCIDENT REPORT SUMMARY (copy for insurance purposes)
Agency: Mockburg Police Department
Report number: PD-231584
Report type: Vandalism
Date reported: July 7, 2026
Reporting party: Milo Ashgrove-Test
Officer: Mara Notreal, badge 2786
Status: Inactive pending leads
Synopsis: Officer responded and documented the scene. Photos taken. Report provided to R/P for insurance purposes.

=== Document 4 of 4: Email from insured, July 15, 2026, Claims mailbox ===
From: mashgrovetest@example.com
To: claims@example.com
Date: July 15, 2026
Subject: Re: Claim C267565528

Hi Milo,

Thanks for your letter and for assigning Milo.

Please change the loss location to 878 Placeholder Avenue, Mockburg, PA 00059; the one on file is wrong.

We have had the locks changed and kept the receipt.

Can you tell me roughly how long this usually takes?

Regards,
Milo Ashgrove-Test

> On July 10, 2026, Claims Service Team wrote:
> Thank you for reporting your loss. We have opened claim C267565528.
> Your adjuster is Milo Fictor.
```

Gold: `{"policy_number": {"value": "HO-6997919", "source_document": 1}, "claim_number": {"value": "C267565528", "source_document": 2}, "insured_name": {"value": "Milo Ashgrove-Test", "source_document": 1}, "date_of_loss": {"value": "2026-07-07", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "878 Placeholder Avenue, Mockburg, PA 00059", "source_document": 4}, "loss_description": {"value": "windows smashed by vandals", "source_document": 1}, "police_report_number": {"value": "PD-231584", "source_document": 1}, "injuries": {"value": "UNKNOWN", "source_document": null}, "estimated_amount": {"value": "UNKNOWN", "source_document": null}, "contact_phone": {"value": "(215) 555-0136", "source_document": 1}, "consistency": [{"field": "loss_location", "documents": [1, 4], "authoritative_document": 4, "rule": "insured_correction_wins"}]}`

## b-extract-r3train-1999 (fnol, layout call_note, noise mixed_date_formats)

```text
=== Document 1 of 4: Claim intake call note, 2026-05-14, Contact centre ===
CALL NOTE | agent: Wren Nullberg | caller: Jory Fixtureson | 2026-05-14
- Policy number HO-9543813.
- Insured Jory Fixtureson reporting the loss.
- Loss occurred on 2026-05-11.
- Caller is not sure what time it happened.
- Location of loss: 1509 Example Street, Mockburg, PA 00035.
- Loss description: no sign of a break-in but the TV is gone.
- Tenant in a apartment. Building is the landlord's; this policy covers personal property.
- Caller says: They had been away for a few days and found it on their return. They are making a list of what is missing. They have had the locks changed as a precaution.
- Police report filed, report number RPT-680160.
- No one was injured.
- Caller estimates damage at about $400.
- Best callback number (215) 555-0162.
- Call received at 18:56.
- Advised to make temporary repairs to prevent further damage.
- Caller says the home is still habitable.
- Advised to take photos before any clean-up and to keep receipts.
- Explained that a field adjuster may inspect the property.
- Sent the photo upload link by text message.
- Reminded caller that the claim is subject to policy terms and conditions.

=== Document 2 of 4: Claim acknowledgement, 05/14/2026, Claims system ===
Dear Jory Fixtureson,

Thank you for reporting your loss. We have opened claim 26-HO-6573939 under policy HO-9543813. Your claim is assigned to Luca Notreal, who will contact you within one business day. You can reach your adjuster directly on (215) 555-0102.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. It is a crime to knowingly provide false, incomplete or misleading information to an insurance company for the purpose of defrauding it.

Claims Service Team

=== Document 3 of 4: Email from insured, 2026-05-15, Claims mailbox ===
From: jfixtureson@example.com
To: claims@example.com
Date: 2026-05-15
Subject: Re: Claim 26-HO-6573939

Hi there,

Thank you for taking my call the other day.

I have found some of the receipts and the serial numbers for the electronics.

I am around most afternoons if the adjuster wants to call.

Thanks,
Jory Fixtureson
Cell: (215) 555-0162

=== Document 4 of 4: Police incident summary, 05/16/2026, Uploaded by insured ===
INCIDENT REPORT SUMMARY (copy for insurance purposes)
Agency: Mockburg Police Department
Report number: RPT-681060
Report type: Theft
Date reported: May 11, 2026
Reporting party: Jory Fixtureson
Officer: Ivo Fictor, badge 2393
Status: Inactive pending leads
Synopsis: Officer responded and documented the scene. Photos taken. Report provided to R/P for insurance purposes.
```

Gold: `{"policy_number": {"value": "HO-9543813", "source_document": 1}, "claim_number": {"value": "26-HO-6573939", "source_document": 2}, "insured_name": {"value": "Jory Fixtureson", "source_document": 1}, "date_of_loss": {"value": "2026-05-11", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "1509 Example Street, Mockburg, PA 00035", "source_document": 1}, "loss_description": {"value": "no sign of a break-in but the TV is gone", "source_document": 1}, "police_report_number": {"value": "RPT-681060", "source_document": 4}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "400.00", "source_document": 1}, "contact_phone": {"value": "(215) 555-0162", "source_document": 1}, "consistency": [{"field": "police_report_number", "documents": [1, 4], "authoritative_document": 4, "rule": "source_of_record_wins"}]}`

## b-extract-r3train-2322 (submission, layout abbrev, noise none)

```text
=== Document 1 of 4: Broker covering email, 2 Sep 2026, submissions inbox ===
From: Xia Mockridge <xmockridge@ridgeway.example.com>
To: submissions@example.com
Date: 2 Sep 2026
Subject: New business submission - Synthby Cold Storage Corp.

Hi Zora,

Please find attached our new business submission for Synthby Cold Storage Corp., which operates temperature-controlled storage from 27 locations, including a distribution center.

Lines requested: Property, Workers Compensation
Effective date: to be confirmed with the insured.
Requesting a blanket limit of $1,161,900,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- Workers compensation: estimated annual payroll $63,595,000.00 (office and clerical $7,089,000.00, warehouse $56,506,000.00); experience mod 0.95.
Loss runs for the workers compensation are requested from the incumbent and will follow.

Risk details:
- Locs 4, 7, 10, 13, 16, 20, 21 and 24 are leased; the lease makes the insured responsible for insuring the building.
- Fire and intrusion alarms are monitored by a UL-listed central station.
- The ammonia refrigeration systems are under a PSM program with annual third-party audits.
- No locations in FEMA special flood hazard areas per the insured.
- A safety committee meets monthly and a return-to-work program is in place.

Attachments: Schedule of values; Commercial Property loss run; Prior coverage summary.
We would like terms three weeks before the effective date if possible.

Thanks,
Xia Mockridge
Ridgeway Insurance Services, Inc.
(512) 555-0158

=== Document 2 of 4: Schedule of values, 2 Sep 2026, email attachment ===
Synthby Cold Storage Corp. - SOV for new business submission
Values in USD

Loc | Address                                       | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP         | BI/EE       | TIV          
----+-----------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-------------+-------------+--------------
001 | 7697 Placeholder Avenue, Synthfield, IL 00016 | Masonry Non-Combustible | Cold Storage        | 2004 | 1    | 100%    | 21,358,000  | 17,604,000  | 6,760,000   | 45,722,000   
002 | 6664 Placeholder Avenue, Synthfield, IL 00040 | Tilt-up Concrete        | Cold Storage        | 2013 | 1    | None    | 6,353,000   | 4,960,000   | 2,460,000   | 13,773,000   
003 | 8259 Demo Drive, Synthfield, IL 00011         | Modified Fire Resistive | Cold Storage        | 1975 | 1    | Partial | 5,016,000   | 3,435,000   | 1,933,000   | 10,384,000   
004 | 7329 Demo Drive, Synthfield, IL 00027         | Metal Building          | Cold Storage        | 1980 | 2    | 100%    | 35,078,000  | 48,621,000  | 9,818,000   | 93,517,000   
005 | 88 Specimen Place, Synthfield, IL 00011       | ISO 3 - Non-Combustible | Cold Storage        | 1952 | 2    | 100%    | 17,832,000  | 16,154,000  | 3,682,000   | 37,668,000   
006 | 8310 Stub Close, Synthfield, IL 00043         | Non-Combustible         | Cold Storage        |      | 1    | 100%    | 5,410,000   | 7,496,000   | 678,000     | 13,584,000   
007 | 1121 Test Court, Synthfield, IL 00044         | Metal Building          | Cold Storage        | 2006 | 1    | 100%    | 23,193,000  | 18,515,000  | 6,943,000   | 48,651,000   
008 | 3267 Dummy Terrace, Synthfield, IL 00032      | Non-Combustible         | Cold Storage        |      | 1    | 100%    | 11,165,000  | 13,225,000  | 2,618,000   | 27,008,000   
009 | 8278 Placeholder Avenue, Synthfield, IL 00064 | Modified Fire Resistive | Cold Storage        | 2022 | 2    | 100%    | 18,742,000  | 16,080,000  | 3,250,000   | 38,072,000   
010 | 3038 Example Street, Synthfield, IL 00036     | Metal Building          | Distribution Center | 2015 | 1    | 100%    | 10,566,000  | 5,701,000   | 817,000     | 17,084,000   
011 | 7693 Demo Drive, Synthfield, IL 00098         | Modified Fire Resistive | Cold Storage        | 1962 | 2    | 100%    | 25,344,000  | 37,572,000  | 3,557,000   | 66,473,000   
012 | 5462 Fixture Way, Synthfield, IL 00055        | Joisted Masonry         | Cold Storage        | 1950 | 1    | 100%    | 26,575,000  | 25,373,000  | 9,476,000   | 61,424,000   
013 | 2610 Example Street, Synthfield, IL 00044     | Fire Resistive          | Cold Storage        | 1947 | 1    | 100%    | 22,412,000  | 23,140,000  | 5,899,000   | 51,451,000   
014 | 1423 Demo Drive, Synthfield, IL 00019         | Joisted Masonry         | Cold Storage        | 1993 | 1    | None    | 8,827,000   | 11,817,000  | 3,220,000   | 23,864,000   
015 | 7552 Dummy Terrace, Synthfield, IL 00091      | Masonry                 | Cold Storage        | 1972 | 2    | 100%    | 48,266,000  | 55,484,000  | 18,161,000  | 121,911,000  
016 | 6885 Placeholder Avenue, Synthfield, IL 00001 | Modified Fire Resistive | Cold Storage        | 1961 | 1    | Partial | 19,210,000  | 13,023,000  | 7,045,000   | 39,278,000   
017 | 3741 Dummy Terrace, Synthfield, IL 00005      | Tilt-up Concrete        | Cold Storage        | 1997 | 1    | Partial | 15,352,000  | 19,161,000  | 5,873,000   | 40,386,000   
018 | 1780 Dummy Terrace, Synthfield, IL 00091      | Metal Building          | Cold Storage        | 1974 | 2    | None    | 10,645,000  | 8,510,000   | 2,733,000   | 21,888,000   
019 | 8390 Example Street, Synthfield, IL 00050     | Metal Building          | Cold Storage        | 1977 | 2    | 100%    | 29,365,000  | 39,291,000  | 5,264,000   | 73,920,000   
020 | 6564 Demo Drive, Synthfield, IL 00085         | ISO 6 - Fire Resistive  | Cold Storage        | 1996 | 1    | 100%    | 5,995,000   | 5,390,000   | 2,179,000   | 13,564,000   
021 | 2005 Trial Parkway, Synthfield, IL 00055      | Masonry Non-Combustible | Cold Storage        |      | 1    | 100%    | 28,802,000  | 24,406,000  | 5,760,000   | 58,968,000   
022 | 3738 Synthetic Road, Synthfield, IL 00013     | Joisted Masonry         | Cold Storage        | 1968 | 2    | Partial | 29,943,000  | 18,925,000  | 7,314,000   | 56,182,000   
023 | 9423 Trial Parkway, Synthfield, IL 00019      | Tilt-up Concrete        | Cold Storage        | 2005 | 1    | 100%    | 25,722,000  | 19,333,000  | 7,949,000   | 53,004,000   
024 | 2327 Trial Parkway, Synthfield, IL 00015      | Fire Resistive          | Cold Storage        | 1934 | 1    | Partial | 10,606,000  | 15,675,000  | 1,373,000   | 27,654,000   
025 | 802 Fixture Way, Synthfield, IL 00037         | Metal Building          | Cold Storage        | 2009 | 1    | Yes     | 13,899,000  | 13,682,000  | 0           | 27,581,000   
026 | 7460 Specimen Place, Synthfield, IL 00020     | Metal Building          | Cold Storage        | 1984 | 1    | Yes     | 18,772,000  | 15,647,000  | 5,227,000   | 39,646,000   
027 | 4126 Synthetic Road, Synthfield, IL 00078     | Masonry Non-Combustible | Cold Storage        | 2000 | 1    | Partial | 14,344,000  | 19,128,000  | 5,733,000   | 39,205,000   
    | TOTAL                                         |                         |                     |      |      |         | 508,792,000 | 517,348,000 | 135,722,000 | 1,161,862,000

Values per insured; not appraised.

=== Document 3 of 4: Commercial Property loss run, 13 Aug 2026, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Synthby Cold Storage Corp.
Policy: CPP3312279   Terms: 1 Oct 2022 to 1 Oct 2026
Valued as of: 13 Aug 2026

No claims reported for the policy terms shown.

=== Document 4 of 4: Prior coverage summary, 2 Sep 2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                  | Premium      
---------------------+------------------------------------+--------------------+------------------------+--------------
Commercial Property  | Sample Indemnity Company           | 1 Oct 2025         | $1,161,900,000.00      | $2,257,100.00
Workers Compensation | Placeholder Casualty Insurance Co. | 1 Oct 2025         | Statutory / $1,000,000 | $866,500.00
```

Gold: `{"insured_name": {"value": "Synthby Cold Storage Corp.", "source_document": 1}, "broker_name": {"value": "Ridgeway Insurance Services, Inc.", "source_document": 1}, "effective_date": {"value": "UNKNOWN", "source_document": null}, "line_of_business": {"value": "Property, Workers Compensation", "source_document": 1}, "requested_limit": {"value": "1161900000.00", "source_document": 1}, "locations": [{"location_number": "001", "address": "7697 Placeholder Avenue, Synthfield, IL 00016", "construction": "Masonry Non-Combustible", "occupancy": "Cold Storage", "year_built": "2004", "stories": "1", "sprinklered": "yes", "building_value": "21358000.00", "contents_value": "17604000.00", "business_income_value": "6760000.00", "source_document": 2}, {"location_number": "002", "address": "6664 Placeholder Avenue, Synthfield, IL 00040", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "2013", "stories": "1", "sprinklered": "no", "building_value": "6353000.00", "contents_value": "4960000.00", "business_income_value": "2460000.00", "source_document": 2}, {"location_number": "003", "address": "8259 Demo Drive, Synthfield, IL 00011", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1975", "stories": "1", "sprinklered": "partial", "building_value": "5016000.00", "contents_value": "3435000.00", "business_income_value": "1933000.00", "source_document": 2}, {"location_number": "004", "address": "7329 Demo Drive, Synthfield, IL 00027", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "1980", "stories": "2", "sprinklered": "yes", "building_value": "35078000.00", "contents_value": "48621000.00", "business_income_value": "9818000.00", "source_document": 2}, {"location_number": "005", "address": "88 Specimen Place, Synthfield, IL 00011", "construction": "ISO 3 - Non-Combustible", "occupancy": "Cold Storage", "year_built": "1952", "stories": "2", "sprinklered": "yes", "building_value": "17832000.00", "contents_value": "16154000.00", "business_income_value": "3682000.00", "source_document": 2}, {"location_number": "006", "address": "8310 Stub Close, Synthfield, IL 00043", "construction": "Non-Combustible", "occupancy": "Cold Storage", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "5410000.00", "contents_value": "7496000.00", "business_income_value": "678000.00", "source_document": 2}, {"location_number": "007", "address": "1121 Test Court, Synthfield, IL 00044", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "2006", "stories": "1", "sprinklered": "yes", "building_value": "23193000.00", "contents_value": "18515000.00", "business_income_value": "6943000.00", "source_document": 2}, {"location_number": "008", "address": "3267 Dummy Terrace, Synthfield, IL 00032", "construction": "Non-Combustible", "occupancy": "Cold Storage", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "11165000.00", "contents_value": "13225000.00", "business_income_value": "2618000.00", "source_document": 2}, {"location_number": "009", "address": "8278 Placeholder Avenue, Synthfield, IL 00064", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "2022", "stories": "2", "sprinklered": "yes", "building_value": "18742000.00", "contents_value": "16080000.00", "business_income_value": "3250000.00", "source_document": 2}, {"location_number": "010", "address": "3038 Example Street, Synthfield, IL 00036", "construction": "Metal Building", "occupancy": "Distribution Center", "year_built": "2015", "stories": "1", "sprinklered": "yes", "building_value": "10566000.00", "contents_value": "5701000.00", "business_income_value": "817000.00", "source_document": 2}, {"location_number": "011", "address": "7693 Demo Drive, Synthfield, IL 00098", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1962", "stories": "2", "sprinklered": "yes", "building_value": "25344000.00", "contents_value": "37572000.00", "business_income_value": "3557000.00", "source_document": 2}, {"location_number": "012", "address": "5462 Fixture Way, Synthfield, IL 00055", "construction": "Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1950", "stories": "1", "sprinklered": "yes", "building_value": "26575000.00", "contents_value": "25373000.00", "business_income_value": "9476000.00", "source_document": 2}, {"location_number": "013", "address": "2610 Example Street, Synthfield, IL 00044", "construction": "Fire Resistive", "occupancy": "Cold Storage", "year_built": "1947", "stories": "1", "sprinklered": "yes", "building_value": "22412000.00", "contents_value": "23140000.00", "business_income_value": "5899000.00", "source_document": 2}, {"location_number": "014", "address": "1423 Demo Drive, Synthfield, IL 00019", "construction": "Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1993", "stories": "1", "sprinklered": "no", "building_value": "8827000.00", "contents_value": "11817000.00", "business_income_value": "3220000.00", "source_document": 2}, {"location_number": "015", "address": "7552 Dummy Terrace, Synthfield, IL 00091", "construction": "Masonry", "occupancy": "Cold Storage", "year_built": "1972", "stories": "2", "sprinklered": "yes", "building_value": "48266000.00", "contents_value": "55484000.00", "business_income_value": "18161000.00", "source_document": 2}, {"location_number": "016", "address": "6885 Placeholder Avenue, Synthfield, IL 00001", "construction": "Modified Fire Resistive", "occupancy": "Cold Storage", "year_built": "1961", "stories": "1", "sprinklered": "partial", "building_value": "19210000.00", "contents_value": "13023000.00", "business_income_value": "7045000.00", "source_document": 2}, {"location_number": "017", "address": "3741 Dummy Terrace, Synthfield, IL 00005", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "1997", "stories": "1", "sprinklered": "partial", "building_value": "15352000.00", "contents_value": "19161000.00", "business_income_value": "5873000.00", "source_document": 2}, {"location_number": "018", "address": "1780 Dummy Terrace, Synthfield, IL 00091", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "1974", "stories": "2", "sprinklered": "no", "building_value": "10645000.00", "contents_value": "8510000.00", "business_income_value": "2733000.00", "source_document": 2}, {"location_number": "019", "address": "8390 Example Street, Synthfield, IL 00050", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "1977", "stories": "2", "sprinklered": "yes", "building_value": "29365000.00", "contents_value": "39291000.00", "business_income_value": "5264000.00", "source_document": 2}, {"location_number": "020", "address": "6564 Demo Drive, Synthfield, IL 00085", "construction": "ISO 6 - Fire Resistive", "occupancy": "Cold Storage", "year_built": "1996", "stories": "1", "sprinklered": "yes", "building_value": "5995000.00", "contents_value": "5390000.00", "business_income_value": "2179000.00", "source_document": 2}, {"location_number": "021", "address": "2005 Trial Parkway, Synthfield, IL 00055", "construction": "Masonry Non-Combustible", "occupancy": "Cold Storage", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "yes", "building_value": "28802000.00", "contents_value": "24406000.00", "business_income_value": "5760000.00", "source_document": 2}, {"location_number": "022", "address": "3738 Synthetic Road, Synthfield, IL 00013", "construction": "Joisted Masonry", "occupancy": "Cold Storage", "year_built": "1968", "stories": "2", "sprinklered": "partial", "building_value": "29943000.00", "contents_value": "18925000.00", "business_income_value": "7314000.00", "source_document": 2}, {"location_number": "023", "address": "9423 Trial Parkway, Synthfield, IL 00019", "construction": "Tilt-up Concrete", "occupancy": "Cold Storage", "year_built": "2005", "stories": "1", "sprinklered": "yes", "building_value": "25722000.00", "contents_value": "19333000.00", "business_income_value": "7949000.00", "source_document": 2}, {"location_number": "024", "address": "2327 Trial Parkway, Synthfield, IL 00015", "construction": "Fire Resistive", "occupancy": "Cold Storage", "year_built": "1934", "stories": "1", "sprinklered": "partial", "building_value": "10606000.00", "contents_value": "15675000.00", "business_income_value": "1373000.00", "source_document": 2}, {"location_number": "025", "address": "802 Fixture Way, Synthfield, IL 00037", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "2009", "stories": "1", "sprinklered": "yes", "building_value": "13899000.00", "contents_value": "13682000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "026", "address": "7460 Specimen Place, Synthfield, IL 00020", "construction": "Metal Building", "occupancy": "Cold Storage", "year_built": "1984", "stories": "1", "sprinklered": "yes", "building_value": "18772000.00", "contents_value": "15647000.00", "business_income_value": "5227000.00", "source_document": 2}, {"location_number": "027", "address": "4126 Synthetic Road, Synthfield, IL 00078", "construction": "Masonry Non-Combustible", "occupancy": "Cold Storage", "year_built": "2000", "stories": "1", "sprinklered": "partial", "building_value": "14344000.00", "contents_value": "19128000.00", "business_income_value": "5733000.00", "source_document": 2}], "losses": [], "totals": {"location_count": "27", "total_building": "508792000.00", "total_contents": "517348000.00", "total_business_income": "135722000.00", "total_insured_value": "1161862000.00", "loss_count": "0", "total_paid": "0.00", "total_reserved": "0.00", "total_incurred": "0.00"}, "consistency": []}`

## b-extract-r3train-1375 (submission, layout classic, noise stale_total, subtotal_rows, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, August 10, 2026, submissions inbox ===
From: Bea Templeby <btempleby@bluefield.example.com>
To: submissions@example.com
Date: August 10, 2026
Subject: New business submission - Ashgrove-Test Fabrication Holdings LLC - eff October 1, 2026

Hi Gale,

Please find attached our new business submission for Ashgrove-Test Fabrication Holdings LLC, which operates metal fabrication and powder coating from 19 locations, including the head office.

Lines requested: Property and Auto Liability and Physical Damage
Proposed effective date: October 1, 2026
Requesting a loss limit of $60,400,000.00 per occurrence, all perils combined; flood subject to a sublimit of $8,000,000.00 per occurrence and annual aggregate.
The workers compensation stays with the incumbent and is not part of this submission.

Exposures:
- Commercial auto: 36 power units (21 light trucks and vans, 15 flatbed trucks); radius under 200 miles.
- Property: building, contents and business income values per the attached schedule.

Risk details:
- The incumbent's loss control visit in May 2025 made 2 recommendations; all are complied with.
- Telematics are installed in every power unit.
- Fire and intrusion alarms are monitored by a UL-listed central station.

Attachments: Schedule of values; Commercial Auto loss run; Commercial Property loss run; Prior coverage summary.
Let me know if you need anything else.

Thanks,
Bea Templeby
Bluefield Brokerage Group
(808) 555-0152

=== Document 2 of 5: Schedule of values, August 10, 2026, email attachment ===
Ashgrove-Test Fabrication Holdings LLC - SOV for new business submission
Values in USD

Loc # | Street Address                              | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building     | Contents    | Business Income | Total TIV   
------+---------------------------------------------+-------------------------+---------------------+------------+---------+-------------+--------------+-------------+-----------------+-------------
1     | 1979 Trial Parkway, Fixture City, AZ 00065  | Joisted Masonry         | Machine Shop        | 1994       | 1       | 100%        | $3,467,000   | $3,001,000  | $642,000        | $7,110,000  
2     | 896 Synthetic Road, Fixture City, AZ 00069  | Tilt-up Concrete        | Machine Shop        | 2007       | 1       | 100%        | 4,676,000    | 3,682,000   | $835,000        | 9,193,000   
3     | 6575 Specimen Place, Fixture City, AZ 00027 | Joisted Masonry         | Office              | 1930       | 2       | 100%        | 1,923,000    | 396,000     | $80,000         | $2,399,000  
4     | 4909 Fixture Way, Fixture City, AZ 00066    | Joisted Masonry         | Machine Shop        | 2016       | 1       | 100%        | $2,971,000   | 1,785,000   | 383,000         | $5,139,000  
5     | 7499 Test Court, Fixture City, AZ 00049     | ISO 2 - Joisted Masonry | Light Manufacturing | 1992       | 2       | Partial     | 17,731,000   | 23,251,000  | 6,550,000       | $47,532,000 
6     | 3854 Test Court, Fixture City, AZ 00025     | Masonry                 | Light Manufacturing | 1987       | 1       | None        | $3,813,000   | 2,806,000   | $532,000        | $7,151,000  
7     | 5633 Specimen Place, Fixture City, AZ 00083 | Non-Combustible         | Light Manufacturing | 1967       | 1       | 100%        | $11,574,000  | $9,494,000  | $2,804,000      | $23,872,000 
8     | 6118 Synthetic Road, Fixture City, AZ 00046 | Metal Building          | Light Manufacturing | 2018       | 2       | None        | $13,153,000  | 19,520,000  | $3,880,000      | $36,553,000 
9     | 2329 Stub Close, Fixture City, AZ 00083     | ISO 6 - Fire Resistive  | Machine Shop        | 1929       | 2       | None        | $8,725,000   | 12,101,000  | 1,920,000       | 22,746,000  
10    | 5488 Test Court, Fixture City, AZ 00098     | Non-Combustible         | Machine Shop        | 1987       | 1       | 100%        | 3,308,000    | $4,227,000  | $1,079,000      | 8,614,000   
11    | 615 Mock Boulevard, Fixture City, AZ 00016  | Non-Combustible         | Light Manufacturing |            | 1       | Partial     | $16,770,000  | 11,778,000  | 3,111,000       | 31,659,000  
12    | 521 Mock Boulevard, Fixture City, AZ 00011  | Tilt-up Concrete        | Machine Shop        | 1978       | 2       | 100%        | $8,374,000   | 10,566,000  | 1,762,000       | 20,702,000  
13    | 9321 Example Street, Fixture City, AZ 00038 | Fire Resistive          | Machine Shop        | 1945       | 2       | 100%        | $3,216,000   | $2,503,000  | 1,229,000       | 6,948,000   
14    | 8856 Dummy Terrace, Fixture City, AZ 00080  | ISO 2 - Joisted Masonry | Machine Shop        | 1978       | 1       | Partial     | $3,251,000   | 4,247,000   | $967,000        | $8,465,000  
15    | 4368 Test Court, Fixture City, AZ 00085     | Fire Resistive          | Light Manufacturing |            | 1       | None        | $14,621,000  | 8,422,000   | 2,374,000       | $25,417,000 
16    | 2540 Dummy Terrace, Fixture City, AZ 00026  | Joisted Masonry         | Light Manufacturing | 1971       | 1       | Partial     | $8,548,000   | $7,080,000  | 2,384,000       | 18,012,000  
17    | 4244 Test Court, Fixture City, AZ 00001     | ISO 6 - Fire Resistive  | Machine Shop        | 1996       | 1       | None        | $5,009,000   | 5,369,000   | 1,510,000       | 11,888,000  
18    | 317 Sample Lane, Fixture City, AZ 00095     | Metal Building          | Light Manufacturing | 1990       | 1       | Partial     | 12,958,000   | 16,640,000  | $2,774,000      | $32,372,000 
19    | 2319 Synthetic Road, Fixture City, AZ 00051 | Metal Building          | Machine Shop        | 2005       | 2       | 100%        | $4,000,000   | 5,726,000   | $647,000        | $10,373,000 
      | Subtotal AZ (19 locations)                  |                         |                     |            |         |             | $148,088,000 | 152,594,000 | 35,463,000      | $336,145,000
      | TOTAL                                       |                         |                     |            |         |             | $134,274,000 | 132,267,000 | $32,015,000     | $298,556,000

Business income is 12 months BI/EE.

=== Document 3 of 5: Commercial Auto loss run, June 25, 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - COMMERCIAL AUTO
Named insured: Ashgrove-Test Fabrication Holdings LLC
Policy: BAP6080148   Terms: October 1, 2022 to October 1, 2026
Valued as of: June 25, 2026

No claims reported for the policy terms shown.

=== Document 4 of 5: Commercial Property loss run, June 2, 2026, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Ashgrove-Test Fabrication Holdings LLC
Policy: CP5555701   Terms: October 1, 2022 to October 1, 2026
Valued as of: June 2, 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2022-2023 | 1      | 62,187.22  | 0.00      | 62,187.22 
2023-2024 | 1      | 250,862.00 | 0.00      | 250,862.00
2024-2025 | 2      | 46,811.00  | 26,575.00 | 73,386.00 
2025-2026 | 1      | 29,255.28  | 0.00      | 29,255.28 

CLAIM DETAIL
Claim No | Term      | Date of Loss     | Description                          | Status   | Paid       | Reserve   | Incurred  
---------+-----------+------------------+--------------------------------------+----------+------------+-----------+-----------
PR212994 | 2022-2023 | December 8, 2022 | Fire sprinkler pipe leak             | Closed   | 62,187.22  | 0.00      | 62,187.22 
PR449289 | 2024-2025 | May 15, 2025     | Transformer failure at main service  | Reopened | 23,206.00  | 19,221.00 | 42,427.00 
PR595901 | 2024-2025 | October 19, 2024 | Delivery truck backed into building  | Reopened | 23,605.00  | 7,354.00  | 30,959.00 
PR817319 | 2023-2024 | July 26, 2024    | Hail punctured single-ply roof       | Closed   | 250,862.00 | 0.00      | 250,862.00
PR844556 | 2025-2026 | January 2, 2026  | Copper line split in mechanical room | Closed   | 29,255.28  | 0.00      | 29,255.28 

Claims: 5   Total paid: 389,115.50   Total reserve: 26,575.00

=== Document 5 of 5: Prior coverage summary, August 10, 2026, broker ===
Line                 | Carrier                            | Expiring term from | Limit                  | Premium      
---------------------+------------------------------------+--------------------+------------------------+--------------
Commercial Auto      | Demo Fire and Marine Insurance Co. | October 1, 2025    | $1,000,000 CSL         | $70,400.00   
Commercial Property  | Sample Indemnity Company           | October 1, 2025    | $336,100,000.00        | $777,200.00  
Workers Compensation | Placeholder Casualty Insurance Co. | October 1, 2025    | Statutory / $1,000,000 | $1,002,900.00
```

Gold: `{"insured_name": {"value": "Ashgrove-Test Fabrication Holdings LLC", "source_document": 1}, "broker_name": {"value": "Bluefield Brokerage Group", "source_document": 1}, "effective_date": {"value": "2026-10-01", "source_document": 1}, "line_of_business": {"value": "Property and Auto Liability and Physical Damage", "source_document": 1}, "requested_limit": {"value": "60400000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "1979 Trial Parkway, Fixture City, AZ 00065", "construction": "Joisted Masonry", "occupancy": "Machine Shop", "year_built": "1994", "stories": "1", "sprinklered": "yes", "building_value": "3467000.00", "contents_value": "3001000.00", "business_income_value": "642000.00", "source_document": 2}, {"location_number": "2", "address": "896 Synthetic Road, Fixture City, AZ 00069", "construction": "Tilt-up Concrete", "occupancy": "Machine Shop", "year_built": "2007", "stories": "1", "sprinklered": "yes", "building_value": "4676000.00", "contents_value": "3682000.00", "business_income_value": "835000.00", "source_document": 2}, {"location_number": "3", "address": "6575 Specimen Place, Fixture City, AZ 00027", "construction": "Joisted Masonry", "occupancy": "Office", "year_built": "1930", "stories": "2", "sprinklered": "yes", "building_value": "1923000.00", "contents_value": "396000.00", "business_income_value": "80000.00", "source_document": 2}, {"location_number": "4", "address": "4909 Fixture Way, Fixture City, AZ 00066", "construction": "Joisted Masonry", "occupancy": "Machine Shop", "year_built": "2016", "stories": "1", "sprinklered": "yes", "building_value": "2971000.00", "contents_value": "1785000.00", "business_income_value": "383000.00", "source_document": 2}, {"location_number": "5", "address": "7499 Test Court, Fixture City, AZ 00049", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1992", "stories": "2", "sprinklered": "partial", "building_value": "17731000.00", "contents_value": "23251000.00", "business_income_value": "6550000.00", "source_document": 2}, {"location_number": "6", "address": "3854 Test Court, Fixture City, AZ 00025", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "1987", "stories": "1", "sprinklered": "no", "building_value": "3813000.00", "contents_value": "2806000.00", "business_income_value": "532000.00", "source_document": 2}, {"location_number": "7", "address": "5633 Specimen Place, Fixture City, AZ 00083", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1967", "stories": "1", "sprinklered": "yes", "building_value": "11574000.00", "contents_value": "9494000.00", "business_income_value": "2804000.00", "source_document": 2}, {"location_number": "8", "address": "6118 Synthetic Road, Fixture City, AZ 00046", "construction": "Metal Building", "occupancy": "Light Manufacturing", "year_built": "2018", "stories": "2", "sprinklered": "no", "building_value": "13153000.00", "contents_value": "19520000.00", "business_income_value": "3880000.00", "source_document": 2}, {"location_number": "9", "address": "2329 Stub Close, Fixture City, AZ 00083", "construction": "ISO 6 - Fire Resistive", "occupancy": "Machine Shop", "year_built": "1929", "stories": "2", "sprinklered": "no", "building_value": "8725000.00", "contents_value": "12101000.00", "business_income_value": "1920000.00", "source_document": 2}, {"location_number": "10", "address": "5488 Test Court, Fixture City, AZ 00098", "construction": "Non-Combustible", "occupancy": "Machine Shop", "year_built": "1987", "stories": "1", "sprinklered": "yes", "building_value": "3308000.00", "contents_value": "4227000.00", "business_income_value": "1079000.00", "source_document": 2}, {"location_number": "11", "address": "615 Mock Boulevard, Fixture City, AZ 00016", "construction": "Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "partial", "building_value": "16770000.00", "contents_value": "11778000.00", "business_income_value": "3111000.00", "source_document": 2}, {"location_number": "12", "address": "521 Mock Boulevard, Fixture City, AZ 00011", "construction": "Tilt-up Concrete", "occupancy": "Machine Shop", "year_built": "1978", "stories": "2", "sprinklered": "yes", "building_value": "8374000.00", "contents_value": "10566000.00", "business_income_value": "1762000.00", "source_document": 2}, {"location_number": "13", "address": "9321 Example Street, Fixture City, AZ 00038", "construction": "Fire Resistive", "occupancy": "Machine Shop", "year_built": "1945", "stories": "2", "sprinklered": "yes", "building_value": "3216000.00", "contents_value": "2503000.00", "business_income_value": "1229000.00", "source_document": 2}, {"location_number": "14", "address": "8856 Dummy Terrace, Fixture City, AZ 00080", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Machine Shop", "year_built": "1978", "stories": "1", "sprinklered": "partial", "building_value": "3251000.00", "contents_value": "4247000.00", "business_income_value": "967000.00", "source_document": 2}, {"location_number": "15", "address": "4368 Test Court, Fixture City, AZ 00085", "construction": "Fire Resistive", "occupancy": "Light Manufacturing", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "no", "building_value": "14621000.00", "contents_value": "8422000.00", "business_income_value": "2374000.00", "source_document": 2}, {"location_number": "16", "address": "2540 Dummy Terrace, Fixture City, AZ 00026", "construction": "Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1971", "stories": "1", "sprinklered": "partial", "building_value": "8548000.00", "contents_value": "7080000.00", "business_income_value": "2384000.00", "source_document": 2}, {"location_number": "17", "address": "4244 Test Court, Fixture City, AZ 00001", "construction": "ISO 6 - Fire Resistive", "occupancy": "Machine Shop", "year_built": "1996", "stories": "1", "sprinklered": "no", "building_value": "5009000.00", "contents_value": "5369000.00", "business_income_value": "1510000.00", "source_document": 2}, {"location_number": "18", "address": "317 Sample Lane, Fixture City, AZ 00095", "construction": "Metal Building", "occupancy": "Light Manufacturing", "year_built": "1990", "stories": "1", "sprinklered": "partial", "building_value": "12958000.00", "contents_value": "16640000.00", "business_income_value": "2774000.00", "source_document": 2}, {"location_number": "19", "address": "2319 Synthetic Road, Fixture City, AZ 00051", "construction": "Metal Building", "occupancy": "Machine Shop", "year_built": "2005", "stories": "2", "sprinklered": "yes", "building_value": "4000000.00", "contents_value": "5726000.00", "business_income_value": "647000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-12-08", "cause": "Fire sprinkler pipe leak", "paid": "62187.22", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-02", "source_document": 4}, {"date_of_loss": "2024-07-26", "cause": "Hail punctured single-ply roof", "paid": "250862.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-02", "source_document": 4}, {"date_of_loss": "2024-10-19", "cause": "Delivery truck backed into building", "paid": "23605.00", "reserved": "7354.00", "status": "reopened", "valuation_date": "2026-06-02", "source_document": 4}, {"date_of_loss": "2025-05-15", "cause": "Transformer failure at main service", "paid": "23206.00", "reserved": "19221.00", "status": "reopened", "valuation_date": "2026-06-02", "source_document": 4}, {"date_of_loss": "2026-01-02", "cause": "Copper line split in mechanical room", "paid": "29255.28", "reserved": "0.00", "status": "closed", "valuation_date": "2026-06-02", "source_document": 4}], "totals": {"location_count": "19", "total_building": "148088000.00", "total_contents": "152594000.00", "total_business_income": "35463000.00", "total_insured_value": "336145000.00", "loss_count": "5", "total_paid": "389115.50", "total_reserved": "26575.00", "total_incurred": "415690.50"}, "consistency": []}`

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

## b-extract-r3train-0127 (complaint, layout web_form, noise changed_request, correction)

```text
=== Document 1 of 4: Web form, January 14, 2026, Complaints web form ===
Online complaint form
Submitted: 01/14/2026 12:17
Name: Elio Quillfeather
Email: elio.quillfeather@example.net
Product: student credit card
Describe your complaint: I am writing about my student credit card. (card ending 0262) I saw that something was wrong on 12/31/2025, when my card was declined and I could not log in. My account was closed on December 29, 2025 and nobody has told me why. On the phone they said someone would call me back the same day. I ended up having to make call after call to get through to anyone. I use this card for most of my day-to-day spending. Please reopen my account straight away.

=== Document 2 of 4: Email, 01/22/2026, Complaints mailbox ===
From: Elio Quillfeather <elio.quillfeather@example.net>
To: complaints@sampleton.example.com
Date: January 22, 2026
Subject: Follow-up

This is a follow-up, as the problem is still there. Sorry, I gave the wrong number before: my card number actually ends in 0226, not 0262. I kept a log of my calls to you.

If you need to call me, the best time is after six in the evening. Having thought about it, I have changed what I am asking for: rather than asking you to reopen my account, I now want an apology and compensation for my time.

Regards,
Elio Quillfeather
(217) 555-0111

=== Document 3 of 4: Email, January 28, 2026, Complaints mailbox ===
From: Elio Quillfeather <elio.quillfeather@example.net>
To: complaints@sampleton.example.com
Date: January 28, 2026
Subject: Re: my complaint

I have had no proper answer since January 22, 2026, so I am writing again.

Best,
Elio Quillfeather
(217) 555-0111

=== Document 4 of 4: Activity extract (internal), 01/28/2026, Card account system ===
CARD ACCOUNT ACTIVITY - EXTRACT FOR COMPLAINT REVIEW (INTERNAL)
Period: 11/28/2025 to 01/14/2026    Currency: USD
Printed: 01/28/2026 by complaints investigation

Date        Description                                              Amount     Balance
12/04/2025  Card purchase Summit Hardware Synthfield IL               37.13    1,401.33
12/08/2025  Card purchase Brookside Pet Food Synthfield IL            39.25    1,440.58
12/17/2025  Card purchase Ridgeway Fuel Synthfield IL                 30.64    1,471.22
12/18/2025  Payment received - thank you                            -162.06    1,309.16
12/19/2025  Card purchase Lakeview Grocery Synthfield IL             122.25    1,431.41
12/20/2025  Card purchase Corner Pharmacy Synthfield IL               19.05    1,450.46
12/22/2025  Card purchase Summit Hardware Synthfield IL               10.32    1,460.78
12/30/2025  Card purchase Harbor Fresh Market Synthfield IL          151.82    1,612.60
01/02/2026  Card purchase Maple Street Diner Synthfield IL            33.21    1,645.81
01/03/2026  Card purchase Ridgeway Fuel Synthfield IL                 31.04    1,676.85
01/05/2026  Card purchase Elm Avenue Bakery Synthfield IL             18.24    1,695.09
01/06/2026  Card purchase Summit Hardware Synthfield IL               55.92    1,751.01
01/06/2026  Card purchase Lakeview Grocery Synthfield IL             111.48    1,862.49
01/10/2026  Card purchase Summit Hardware Synthfield IL               83.48    1,945.97
01/14/2026  Card purchase Maple Street Diner Synthfield IL            12.59    1,958.56

Posted items only; pending and declined items are not shown. Balance is the amount owed after each item.
```

Gold: `{"complainant_name": {"value": "Elio Quillfeather", "source_document": 1}, "account_last4": {"value": "0226", "source_document": 2}, "product": {"value": "student credit card", "source_document": 1}, "firm_reference": {"value": "UNKNOWN", "source_document": null}, "desired_outcome": {"value": "apology_compensation", "source_document": 2}, "issues": [{"issue": "account_closure", "evidence_quote": "My account was closed on December 29, 2025 and nobody has told me why.", "amount": "UNKNOWN", "amount_source_document": null, "source_document": 1}], "contacts": [{"date": "2026-01-14", "channel": "web_form", "party": "customer", "source_document": 1}, {"date": "2026-01-22", "channel": "email", "party": "customer", "source_document": 2}, {"date": "2026-01-28", "channel": "email", "party": "customer", "source_document": 3}], "consistency": [{"field": "desired_outcome", "documents": [1, 2], "authoritative_document": 2, "rule": "latest_customer_statement_wins"}, {"field": "account_last4", "documents": [1, 2], "authoritative_document": 2, "rule": "customer_correction_wins"}]}`

## b-extract-r3val-0059 (fnol, layout broker_email, noise mixed_date_formats, stale_reference)

```text
=== Document 1 of 3: Broker email, February 14, 2026, Broker ===
From: milo.draftwell@agency.example.com
To: newclaims@example.com
Date: February 14, 2026
Subject: New loss notice - Zora Sandboxer - HO-1716921

Hello claims team,

Our client has asked us to notify you of the loss below.

Insured: Zora Sandboxer
Policy: HO-1716921
Date of loss: February 12, 2026
Time of loss: 2:15 PM
Loss location: 9278 Placeholder Avenue, Notrealton, NC 00080
Loss description: termite damage making the beam collapse
Injuries: Nobody was hurt
Insured's best contact number: (919) 555-0100

Notes: The insured was in the next room and heard the noise. The insured would like someone to look at it before any repairs start.
Dwelling: single-family home, built 1956, owner-occupied.
Mortgage company listed on the policy: Sandboxer Home Lending.

Kind regards,
Milo Draftwell
Account executive, Draftwell Insurance Agency
Direct: (919) 555-0179

=== Document 2 of 3: Photo index, 02/18/2026, Claims document system ===
Photo index, policy HO-1716921
Uploaded by: insured via portal
Times are when each photo was taken.
# | File         | Taken                   | Caption           
--+--------------+-------------------------+-------------------
1 | IMG_7574.jpg | February 12, 2026 18:47 | Back yard         
2 | IMG_2947.jpg | February 13, 2026 17:43 | Roof              
3 | IMG_1670.jpg | February 14, 2026 15:24 | Damaged items     
4 | IMG_3322.jpg | February 15, 2026 16:48 | Back yard         
5 | IMG_1986.jpg | February 16, 2026 17:18 | Wider view        
6 | IMG_1688.jpg | February 17, 2026 14:02 | Wider view        
7 | IMG_4068.jpg | February 18, 2026 14:24 | Close-up of damage

=== Document 3 of 3: Contractor estimate, 02/21/2026, Uploaded by insured ===
Notreal General Contractors
Phone (919) 555-0166
Estimate for: Zora Sandboxer

Item                       | Qty | Unit price | Amount (USD)
---------------------------+-----+------------+-------------
Structural engineer report | 1   | 625.37     | 625.37      
Subfloor replace (SF)      | 98  | 4.06       | 397.88      
Drywall replace (SF)       | 139 | 4.40       | 611.60      
Paint (SF)                 | 206 | 1.30       | 267.80      
Subtotal                   |     |            | 1,902.65    
Sales tax                  |     |            | 118.92      

TOTAL ESTIMATE: $2,021.57
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-1716921", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Zora Sandboxer", "source_document": 1}, "date_of_loss": {"value": "2026-02-12", "source_document": 1}, "time_of_loss": {"value": "14:15", "source_document": 1}, "loss_location": {"value": "9278 Placeholder Avenue, Notrealton, NC 00080", "source_document": 1}, "loss_description": {"value": "termite damage making the beam collapse", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "2021.57", "source_document": 3}, "contact_phone": {"value": "(919) 555-0100", "source_document": 1}, "consistency": []}`

## b-extract-r3train-1907 (kyc_loan, layout application_first, noise duplicate_attachment, name_variant, ocr)

```text
=== Document 1 of 6: Application summary, 2026-12-07, Loan origination system ===
Application reference: LA-2026-268649
Application date: 7 Dec 2026
Product: Unsecured personal loan
Amount requested: $2,200.00
Purpose: Funeral expenses
Primary applicant 1
  Name: N. Fictor
  Date of birth: 10 Apr 1984
  Home address: 5172 Placeholder Avenue
  City / State / ZIP: Exampleport, WA 00059
  Phone: (253) 555-0163
  Employer: Testwood Dental Studio
  Position: Dental Assistant
  Stated annual income (gross): $60,600.00

Housing: Own with mortgage, monthly payment $1,104.53

Liabilities (monthly payments)
Creditor                          | Type         | Balance    | Monthly payment
----------------------------------+--------------+------------+----------------
Nullberg Mortgage Servicing       | Mortgage     | 167,399.22 | 1,104.53       
Exampleton Student Loan Servicing | Student loan | 52,484.23  | 533.41         

Assets
  Checking and savings: $681.28
  Retirement accounts: $292.19

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 6: Permanent resident card scan, 12/09/2026, Customer upload portal ===
PERMANENT RESIDENT CARD
USCIS #: TEST-ID-TD2N0N
Name: Noor J. Fictor
DOB: 04/10/1984
Issued: 07/16/2026    Expires: 07/16/2036
[image of holde.r]  [signature]

=== Document 3 of 6: Earnings statement, 2026-12-12, Secure message attachment ===
Testwood Dental Studio Co.
888 Commerce Way, Exampleport, WA
Employee: Noor Fictor    Employee ID: E18521
Pay period: 1 Nov 2026 - 30 Nov 2026
Pay date: 30 Nov 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 4,125.00 | 45,375.00

Deductions         | Current
-------------------+--------
Federal income tax | 473.47 
Social Security    | 255.75 
Medicare           | 59.81  
401(k)             | 123.75 

Gross pay (current): $4,125.00
Net pay: $3,212.22    Paid by direct deposit
YTD gross: $45,375.00    YTD net: $35,334.42

=== Document 4 of 6: Pay stub, 2026-12-07, Secure message attachment ===
Testwood Dental Studio Co.
888 Commerce Way, Exampleport, WA
Employee: Noor Fictor    Employee ID: E18521
Pay period: 1 Oct 2026 - 31 Oct 2026
Pay date: 30 Oct 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 4,125.00 | 41,250.00

Deductions         | Current
-------------------+--------
Federal income tax | 473.47 
Social Security    | 255.75 
Medicare           | 59.81  
401(k)             | 123.75 

Gross pay (current): $4,125.00
Net pay: $3,212.22    Paid by direct deposit
YTD gross: $41,250.00    YTD net: $32,122.20

=== Document 5 of 6: Bank statement extract, 2026-12-10, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Noor Fictor
Checking account ****9127
Statement period: 29 Aug 2026 to 28 Oct 2026
Opening balance: $762.65

Date        | Description                                               | Debit    | Credit   | Balance 
------------+-----------------------------------------------------------+----------+----------+---------
31 Aug 2026 | PAYROLL DEP TESTWOOD DENTAL STUDIO C                      |          | 3,212.22 | 3,974.87
31 Aug 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 37.56    |          | 3,937.31
31 Aug 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 178.47   |          | 3,758.84
3 Sep 2026  | NULLBERG MORTGAGE SERVICIN PAYMENT                        | 1,104.53 |          | 2,654.31
14 Sep 2026 | COUNTY ELECTRIC COOP AUTOPAY                              | 146.60   |          | 2,507.71
14 Sep 2026 | DEBIT CARD PURCHASE CROSSROADS GAS EXAMPLEPORT WA         | 68.53    |          | 2,439.18
17 Sep 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 43.44    |          | 2,395.74
19 Sep 2026 | DEBIT CARD PURCHASE MAIN ST PHARMACY #2456 EXAMPLEPORT WA | 17.04    |          | 2,378.70
21 Sep 2026 | EXAMPLETON STUDENT LOAN SE PAYMENT                        | 533.41   |          | 1,845.29
21 Sep 2026 | DEBIT CARD PURCHASE HANDY HARDWARE EXAMPLEPORT WA         | 32.72    |          | 1,812.57
23 Sep 2026 | NEWSPAPER DIGITAL                                         | 7.99     |          | 1,804.58
24 Sep 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 118.41   |          | 1,686.17
25 Sep 2026 | DEBIT CARD PURCHASE TACO CORNER EXAMPLEPORT WA            | 16.50    |          | 1,669.67
28 Sep 2026 | SKYLINE WIRELESS AUTOPAY                                  | 93.96    |          | 1,575.71
30 Sep 2026 | PAYROLL DEP TESTWOOD DENTAL STUDIO C                      |          | 3,212.22 | 4,787.93
30 Sep 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 82.48    |          | 4,705.45
3 Oct 2026  | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 205.09   |          | 4,500.36
3 Oct 2026  | DEBIT CARD PURCHASE TACO CORNER EXAMPLEPORT WA            | 37.61    |          | 4,462.75
4 Oct 2026  | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 123.90   |          | 4,338.85
5 Oct 2026  | NULLBERG MORTGAGE SERVICIN PAYMENT                        | 1,104.53 |          | 3,234.32
8 Oct 2026  | DEBIT CARD PURCHASE BURGER BARN EXAMPLEPORT WA            | 26.15    |          | 3,208.17
10 Oct 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 56.75    |          | 3,151.42
10 Oct 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 77.55    |          | 3,073.87
13 Oct 2026 | COUNTY ELECTRIC COOP AUTOPAY                              | 108.31   |          | 2,965.56
13 Oct 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 97.66    |          | 2,867.90
13 Oct 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 214.42   |          | 2,653.48
13 Oct 2026 | TRANSFER TO SAVINGS                                       | 300.00   |          | 2,353.48
16 Oct 2026 | TRANSFER TO SAVINGS                                       | 400.00   |          | 1,953.48
20 Oct 2026 | EXAMPLETON STUDENT LOAN SE PAYMENT                        | 533.41   |          | 1,420.07
20 Oct 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 39.38    |          | 1,380.69
23 Oct 2026 | NEWSPAPER DIGITAL                                         | 7.99     |          | 1,372.70
24 Oct 2026 | DEBIT CARD PURCHASE BURGER BARN EXAMPLEPORT WA            | 43.44    |          | 1,329.26
26 Oct 2026 | SKYLINE WIRELESS AUTOPAY                                  | 93.96    |          | 1,235.30

Closing balance: $1,235.30

=== Document 6 of 6: Bank statement extract, 2026-12-13, Branch scan ===
Example Community Bank (specimen)
Account holder(s): Noor Fictor
Checking account ****9127
Statement period: 29 Aug 2026 to 28 Oct 2026
Opening balance: $762.65

Date        | Description                                               | Debit    | Credit   | Balance 
------------+-----------------------------------------------------------+----------+----------+---------
31 Aug 2026 | PAYROLL DEP TESTWOOD DENTAL STUDIO C                      |          | 3,212.22 | 3,974.87
31 Aug 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 37.56    |          | 3,937.31
31 Aug 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 178.47   |          | 3,758.84
3 Sep 2026  | NULLBERG MORTGAGE SERVICIN PAYMENT                        | 1,104.53 |          | 2,654.31
14 Sep 2026 | COUNTY ELECTRIC COOP AUTOPAY                              | 146.60   |          | 2,507.71
14 Sep 2026 | DEBIT CARD PURCHASE CROSSROADS GAS EXAMPLEPORT WA         | 68.53    |          | 2,439.18
17 Sep 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 43.44    |          | 2,395.74
19 Sep 2026 | DEBIT CARD PURCHASE MAIN ST PHARMACY #2456 EXAMPLEPORT WA | 17.04    |          | 2,378.70
21 Sep 2026 | EXAMPLETON STUDENT LOAN SE PAYMENT                        | 533.41   |          | 1,845.29
21 Sep 2026 | DEBIT CARD PURCHASE HANDY HARDWARE EXAMPLEPORT WA         | 32.72    |          | 1,812.57
23 Sep 2026 | NEWSPAPER DIGITAL                                         | 7.99     |          | 1,804.58
24 Sep 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 118.41   |          | 1,686.17
25 Sep 2026 | DEBIT CARD PURCHASE TACO CORNER EXAMPLEPORT WA            | 16.50    |          | 1,669.67
28 Sep 2026 | SKYLINE WIRELESS AUTOPAY                                  | 93.96    |          | 1,575.71
30 Sep 2026 | PAYROLL DEP TESTWOOD DENTAL STUDIO C                      |          | 3,212.22 | 4,787.93
30 Sep 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 82.48    |          | 4,705.45
3 Oct 2026  | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 205.09   |          | 4,500.36
3 Oct 2026  | DEBIT CARD PURCHASE TACO CORNER EXAMPLEPORT WA            | 37.61    |          | 4,462.75
4 Oct 2026  | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 123.90   |          | 4,338.85
5 Oct 2026  | NULLBERG MORTGAGE SERVICIN PAYMENT                        | 1,104.53 |          | 3,234.32
8 Oct 2026  | DEBIT CARD PURCHASE BURGER BARN EXAMPLEPORT WA            | 26.15    |          | 3,208.17
10 Oct 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 56.75    |          | 3,151.42
10 Oct 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 77.55    |          | 3,073.87
13 Oct 2026 | COUNTY ELECTRIC COOP AUTOPAY                              | 108.31   |          | 2,965.56
13 Oct 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 97.66    |          | 2,867.90
13 Oct 2026 | DEBIT CARD PURCHASE FRESHWAY MARKET #4078 EXAMPLEPORT WA  | 214.42   |          | 2,653.48
13 Oct 2026 | TRANSFER TO SAVINGS                                       | 300.00   |          | 2,353.48
16 Oct 2026 | TRANSFER TO SAVINGS                                       | 400.00   |          | 1,953.48
20 Oct 2026 | EXAMPLETON STUDENT LOAN SE PAYMENT                        | 533.41   |          | 1,420.07
20 Oct 2026 | DEBIT CARD PURCHASE EXPRESS FUEL MART EXAMPLEPORT WA      | 39.38    |          | 1,380.69
23 Oct 2026 | NEWSPAPER DIGITAL                                         | 7.99     |          | 1,372.70
24 Oct 2026 | DEBIT CARD PURCHASE BURGER BARN EXAMPLEPORT WA            | 43.44    |          | 1,329.26
26 Oct 2026 | SKYLINE WIRELESS AUTOPAY                                  | 93.96    |          | 1,235.30

Closing balance: $1,235.30
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "2200.00", "source_document": 1}, "loan_purpose": {"value": "other", "source_document": 1}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Noor J. Fictor", "source_document": 2}, "date_of_birth": {"value": "1984-04-10", "source_document": 1}, "id_document_type": {"value": "residence_permit", "source_document": 2}, "id_document_number": {"value": "TEST-ID-TD2N0N", "source_document": 2}, "address_line1": {"value": "5172 Placeholder Avenue", "source_document": 1}, "city": {"value": "Exampleport", "source_document": 1}, "postcode_or_zip": {"value": "00059", "source_document": 1}, "employer": {"value": "Testwood Dental Studio", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Testwood Dental Studio", "amount": "60600.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Testwood Dental Studio Co.", "amount": "4125.00", "frequency": "monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Testwood Dental Studio Co.", "amount": "4125.00", "frequency": "monthly", "basis": "gross", "source_document": 4}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-12-07"}, {"source_document": 2, "type": "identity_document", "date": "2026-07-16"}, {"source_document": 3, "type": "pay_stub", "date": "2026-11-30"}, {"source_document": 4, "type": "pay_stub", "date": "2026-10-30"}, {"source_document": 5, "type": "bank_statement", "date": "2026-10-28"}, {"source_document": 6, "type": "bank_statement", "date": "2026-10-28"}], "consistency": [{"field": "applicants[0].full_name", "documents": [1, 2], "authoritative_document": 2, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": true}}`
