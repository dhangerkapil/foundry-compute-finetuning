# Review sample, round 3 (generator 1.5.0)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 6. Verdicts are in data/REVIEW.md.

## b-extract-r3train-0436 (fnol, layout fax, noise correction, mixed_date_formats, ocr)

```text
=== Document 1 of 3: Faxed loss notice, 09/11/2026, Fax inbound ===
[scanned copy]
FAX FROM (312) 555-0134  O9/l1/2026  PAGE 1` OF 3
PROPERTY LOSS `NOTICE
POLICY NUMBER: HO-9465885
NAME OF INSURED: Zora Quillfeather
DATE OF LOSS: 09/07/2026
TIME OF LOSS: 2:40 AM
LOCATION OF LOSS: 581 Mock Boulevard, Synthfield, IL 00045
DESCRIPTION OF LOSS: black residue everywhere but no flames here
INJURIES: Nobody was hurt
POL|CE / FIRE DEPT. REPORT NO.: 
EST`IMATED AMOUNT: 
INSURED PHONE (BEST): (312) 555-0166
REPORTED BY: Agent on behalf of insured
REMARKS: The insured was at home when it happened. The insur.ed has opened the windows to ai'r the rooms out. Rented house; renters policy covers contents only.

=== Document 2 of 3: Email from insured, 09/13/2026, Claims mailbox ===
From: zora28@example.org
To: claims@example.com
Date: 09/13/2026
Subject: Policy HO-9465885 - update on my claim

Hello,

Following up on the loss I reported.

Please note the phone number you have for me is wrong. The right number is (312) 555-0147.

I have made a list of the clothes and soft furnishings that smell of smoke.

Please let me know if you need anything else.

Thanks,
Zora Quillfeather

=== Document 3 of 3: Photo index, September 16, 2026, Claims document system ===
Photo index, policy HO-9465885
Uploaded by: insured via mobile app
Times are when each photo was taken.
# | File         | Taken            | Caption      
--+--------------+------------------+--------------
1 | IMG_2336.jpg | 09/07/2026 03:53 | Affected room
2 | IMG_8634.jpg | 09/07/2026 19:20 | Clothes      
3 | IMG_1004.jpg | 09/08/2026 12:01 | Closet       
4 | IMG_1941.jpg | 09/10/2026 18:23 | Closet       
5 | IMG_9245.jpg | 09/14/2026 19:41 | Affected room
6 | IMG_1672.jpg | 09/16/2026 09:34 | Closet       
7 | IMG_3911.jpg | 09/16/2026 14:26 | Clothes
```

Gold: `{"policy_number": {"value": "HO-9465885", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Zora Quillfeather", "source_document": 1}, "date_of_loss": {"value": "2026-09-07", "source_document": 1}, "time_of_loss": {"value": "02:40", "source_document": 1}, "loss_location": {"value": "581 Mock Boulevard, Synthfield, IL 00045", "source_document": 1}, "loss_description": {"value": "black residue everywhere but no flames here", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "UNKNOWN", "source_document": null}, "contact_phone": {"value": "(312) 555-0147", "source_document": 2}, "consistency": [{"field": "contact_phone", "documents": [1, 2], "authoritative_document": 2, "rule": "insured_correction_wins"}]}`

## b-extract-r3train-0806 (submission, layout classic, noise duplicate_attachment, ocr, thousands)

```text
=== Document 1 of 5: Broker covering email, 02/24/2026, submissions inbox ===
From: Otto Samplefield <osamplefield@example.net>
To: submissions@example.com
Date: 02/24/2026
Subject: New business submission - Fixtureson Logistics Inc. - eff 04/01/2026

Hi Hugo,

Please find attached our new business submission for Fixtureson Logistics Inc., which operates regional warehousing and third-party logistics from 16 locations, including the head office.

Lines requested: Inland Marine (contractors equipment) and Workers' Comp
Proposed effective date: 04/01/2026
Requested limit: $500,000.00 any one occurrence.
The property is insured separately; the schedule of values is attached for the premises.

Exposures:
- Inland marine: scheduled equipment $800,000.00, largest single item $67,000.00.
- Workers compensation: estimated annual payroll $5,316,000.00 (office and clerical $1,688,000.00, warehouse $2,857,000.00, drivers $771,000.00); experience mod 0.95.

Risk details:
- A safety committee meets monthly and a return-to-work program is in place.
- Forklift and machine operators are trained and recertified every three years.
- Equipment is inspected before it leaves the yard.
- Equipment is GPS tracked and stored in a fenced, lit yard.

Attachments: Schedule of values; Inland Marine loss run; Workers Compensation loss run.
We would like terms three weeks before the effective date if possible.

Thanks,
Otto Samplefield
Stillwater Insurance Brokers LLC
(617) 555-0193

=== Document 2 of 5: Schedule of values, 02/24/2026, email attachment ===
STATEMENT OF VALUES - Fixtureson Logistics Inc.
Values in USD 000s (thousands)

Loc # | Street Address                                 | Construction            | Occupancy           | Year Built | Stories | Sprinklered | Building | Contents | Business Income | Total TIV
------+------------------------------------------------+-------------------------+---------------------+------------+---------+-------------+----------+----------+-----------------+----------
1     | 6860 Test Court, Stubbsville, GA 00097         | Tilt-up Concrete        | Warehouse           | 1969       | 1       | 100%        | 13,953   | 5,622    | 4,100           | 23,675   
2     | 8503 Dummy Terrace, Stubbsville, GA 00015      | Non-Combustible         | Warehouse           | 2021       | 1       | P           | 7,717    | 11,037   | 809             | 19,563   
3     | 2316 Specimen Place, Stubbsville, GA 00093     | Masonry                 | Distribution Center | 1949       | 1       | P           | 28,415   | 9,119    | 6,178           | 43,712   
4     | 5560 Synthetic Road, Stubbsville, GA 00034     | Fire Resistive          | Warehouse           | 2002       | 1       | Full        | 20,293   | 18,697   | 2,670           | 41,660   
5     | 8121 Fixture Way, Stubbsville, GA 00047        | Metal Building          | Distribution Center |            | 2       | Yes         | 37,958   | 33,118   | 14,201          | 85,277   
6     | 8897 Placeholder Avenue, Stubbsville, GA 00027 | Fire Resistive          | Warehouse           | 1973       | 1       | 100%        | 9,742    | 9,072    | 2,317           | 21,131   
7     | 6686 Sample Lane, Stubbsville, GA 00096        | Tilt-up Concrete        | Distribution Center | 1993       | 2       | P           | 46,477   | 37,466   | 18,023          | 101,966  
8     | 512 Sample Lane, Stubbsville, GA 00037         | Joisted Masonry         | Distribution Center | 2003       | 1       | P           | 26,888   | 24,664   | 5,193           | 56,745   
9     | 2636 Dummy Terrace, Stubbsville, GA 00049      | Masonry Non-Combustible | Warehouse           | 1958       | 1       | N           | 7,806    | 11,571   | 1,373           | 20,750   
10    | 2478 Demo Drive, Stubbsville, GA 00077         | ISO 2 - Joisted Masonry | Warehouse           | 1991       | 2       | Full        | 18,512   | 11,352   | 4,783           | 34,647   
11    | 4774 Synthetic Road, Stubbsville, GA 00054     | Masonry Non-Combustible | Distribution Center | 1944       | 1       | 100%        | 37,424   | 35,032   | 4,914           | 77,370   
12    | 9749 Sample Lane, Stubbsville, GA 00053        | Joisted Masonry         | Warehouse           | 1959       | 1       | Partial     | 11,005   | 10,675   | 3,442           | 25,122   
13    | 386 Fixture Way, Stubbsville, GA 00004         | ISO 6 - Fire Resistive  | Warehouse           | 1968       | 1       | Partial     | 18,304   | 13,535   | 5,443           | 37,282   
14    | 6178 Stub Close, Stubbsville, GA 00054         | Non-Combustible         | Office              | 2000       | 2       | None        | 2,214    | 489      | 116             | 2,819    
15    | 8019 Fixture Way, Stubbsville, GA 00063        | Modified Fire Resistive | Distribution Center | 1934       | 1       | Full        | 36,981   | 23,574   | 12,069          | 72,624   
16    | 5769 Mock Boulevard, Stubbsville, GA 00086     | ISO 2 - Joisted Masonry | Warehouse           | 1936       | 1       | Full        | 11,686   | 3,663    | 3,619           | 18,968   
      | TOTAL                                          |                         |                     |            |         |             | 335,375  | 258,686  | 89,250          | 683,311  

Business income is 12 months BI/EE.

=== Document 3 of 5: Inland Marine loss run, 01/29/2026, Demo Fire and Marine Insurance Co. ===
Demo Fire` and Marine Insurance Co.
LOSS RUN REPO`RT - INLAND MARINE
Named insured: Fixtureson Logistics Inc.
Policy: IMF5643038   Terms: 04/01/2021 to 04/01/2026
Valued as of: 01/29/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2021-2022 | 0      | 0.00      | 0.00     | 0.00     
2022-2023 | 2      | 3,647.95  | 0.00     | 3,647.95 
2023-2024 | 4      | 31,341.22 | 6,810.00 | 38,151'.22
2024-2025 | 2      | 1,769.78  | 0.00     | 1,769.78 
2025-2026 | 1      | 6,664.00  | 0.00     | 6,664.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss |' Description                                        | Status | Paid      | Reserve  | Incurred 
----------+-----------+--------------+----------------------------------------------------+--------+---------`--+----------+----------
IM-135463 | 2025-2026 | 07/15/2025   | Equipment damaged in transit                       | CLOSED | 6,664.00  | 0.00     | 6,664.00 
IM-157705 | 2023-2024 | 01/28/2024   | Generator stolen from pickup bed                   | CLOSED | 343.07    | 0.00     | 343.07   
IM-308055 | 2024-2025 | 09/26/2024   | Scissor lift tipped on site                         | CLOSED | 969.78    | 0.00     | 969.78   
IM-388540 | 2023-2024 | 11/26/2023   | Scissor lift tipped on site                        | CLOSED | 18,690.00 | 0.00     | 18,690.00
IM-610454 | 2024-2025 | 08/03/2024   | Excavator damaged by operator error                | CLOSED | 800.00    | 0.00     | 800.00   
IM-751235 | 2023-2024 | 02/21/2024   | Contractors equipment accidentally damaged on site | REOPEN | 7,728.00  | 6,810.00 | 14,538.00
IM-797947 | 2023-2024 | 12/24/2023   | Load shifted on flatbed, equipment damaged         | CLOSED | 4,580.15  | 0.00     | 4,580.15 
IM-862135 | 2022-2023' | 05/13/2022   | Load shifted on flatbed, equipment damaged         | CLOSED | 1,559.95  | 0.00     | 1,559.95 
IM-920791 | 2022-2023 | 09/13/2022   | Equipment fell from trailer in transit             | CLOSED | 2,088.00  | 0.00     | 2,088.00 

Claims: 9   Total paid: 43,422.95   Total r`eserve: 6,810.00

=== Document 4 of 5: Workers Compensation loss run, 01/29/2026, Example Mutual Insurance Co. ===
Example Mutual Insurance Co.
LOSS RUN REPORT - WORKERS COMPENSATION
Named insured: Fixtureson Logistics Inc.
Policy: WC1040620   Terms: 04/01/2021 to 04/01/2026
Valued as of: 01/29/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve    | Incurred  
----------+--------+------------+------------+-----------
2021-2022 | 4      | 10,299.33  | 0.00       | 10,299.33 
2022-2023 | 2      | 10,930.66  | 0.00       | 10,930.66 
2023-2024 | 4      | 43,684.79  | 0.00       | 43,684.79 
2024-2025 | 4      | 232,765.02 | 0.00       | 232,765.02
2025-2026 | 4      | 1,103.28   | 126,448.98 | 127,552.26

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                 | Status | Paid       | Reserve    | Incurred  
----------+-----------+--------------+---------------------------------------------+--------+------------+------------+-----------
WC-129511 | 2023-2024 | 12/26/2023   | Employee fell from ladder                   | Closed | 1,709.86   | 0.00       | 1,709.86  
WC-143654 | 2021-2022 | 11/17/2021   | Employee hand laceration                    | Closed | 3,997.85   | 0.00       | 3,997.85  
WC-143970 | 2025-2026 | 01/16/2026   | Carpal tunnel - packing line                | Open   | 12.00      | 1,005.00   | 1,017.00  
WC-195808 | 2021-2022 | 09/04/2021   | Back strain lifting carton                  | Closed | 3,930.48   | 0.00       | 3,930.48  
WC-228909 | 2022-2023 | 06/12/2022   | Employee fell from ladder                   | Closed | 9,038.00   | 0.00       | 9,038.00  
WC-283755 | 2024-2025 | 06/13/2024   | Forklift injury to employee                 | Closed | 91,468.23  | 0.00       | 91,468.23 
WC-296596 | 2024-2025 | 09/24/2024   | Shoulder strain from repeated overhead work | Closed | 4,171.34   | 0.00       | 4,171.34  
WC-352062 | 2025-2026 | 01/01/2026   | Employee struck by falling stock            | Open   | 0.00       | 124,732.29 | 124,732.29
WC-374514 | 2024-2025 | 08/25/2024   | Repetitive strain injury                    | Closed | 135,486.00 | 0.00       | 135,486.00
WC-419535 | 2022-2023 | 03/30/2023   | Employee twisted ankle on dock plate        | Closed | 1,892.66   | 0.00       | 1,892.66  
WC-563916 | 2023-2024 | 10/16/2023   | Employee cut by box cutter                  | Closed | 1,690.00   | 0.00       | 1,690.00  
WC-579119 | 2021-2022 | 09/06/2021   | Gradual back injury from lifting            | Closed | 1,200.00   | 0.00       | 1,200.00  
WC-600666 | 2025-2026 | 12/18/2025   | Employee struck by falling stock            | Closed | 1,091.28   | 0.00       | 1,091.28  
WC-659854 | 2021-2022 | 11/16/2021   | Repetitive strain injury                    | Closed | 1,171.00   | 0.00       | 1,171.00  
WC-723499 | 2023-2024 | 02/12/2024   | Back strain lifting carton                  | Closed | 3,229.00   | 0.00       | 3,229.00  
WC-762257 | 2025-2026 | 12/12/2025   | Employee hand laceration                    | Open   | 0.00       | 711.69     | 711.69    
WC-810072 | 2023-2024 | 11/06/2023   | Employee twisted ankle on dock plate        | Closed | 37,055.93  | 0.00       | 37,055.93 
WC-823590 | 2024-2025 | 01/01/2025   | Forklift injury to employee                 | Closed | 1,639.45   | 0.00       | 1,639.45  

Claims: 18   Total paid: 298,783.08   Total reserve: 126,448.98

=== Document 5 of 5: Inland Marine loss run, 01/29/2026, email attachment (duplicate) ===
Demo Fire` and Marine Insurance Co.
LOSS RUN REPO`RT - INLAND MARINE
Named insured: Fixtureson Logistics Inc.
Policy: IMF5643038   Terms: 04/01/2021 to 04/01/2026
Valued as of: 01/29/2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2021-2022 | 0      | 0.00      | 0.00     | 0.00     
2022-2023 | 2      | 3,647.95  | 0.00     | 3,647.95 
2023-2024 | 4      | 31,341.22 | 6,810.00 | 38,151'.22
2024-2025 | 2      | 1,769.78  | 0.00     | 1,769.78 
2025-2026 | 1      | 6,664.00  | 0.00     | 6,664.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss |' Description                                        | Status | Paid      | Reserve  | Incurred 
----------+-----------+--------------+----------------------------------------------------+--------+---------`--+----------+----------
IM-135463 | 2025-2026 | 07/15/2025   | Equipment damaged in transit                       | CLOSED | 6,664.00  | 0.00     | 6,664.00 
IM-157705 | 2023-2024 | 01/28/2024   | Generator stolen from pickup bed                   | CLOSED | 343.07    | 0.00     | 343.07   
IM-308055 | 2024-2025 | 09/26/2024   | Scissor lift tipped on site                         | CLOSED | 969.78    | 0.00     | 969.78   
IM-388540 | 2023-2024 | 11/26/2023   | Scissor lift tipped on site                        | CLOSED | 18,690.00 | 0.00     | 18,690.00
IM-610454 | 2024-2025 | 08/03/2024   | Excavator damaged by operator error                | CLOSED | 800.00    | 0.00     | 800.00   
IM-751235 | 2023-2024 | 02/21/2024   | Contractors equipment accidentally damaged on site | REOPEN | 7,728.00  | 6,810.00 | 14,538.00
IM-797947 | 2023-2024 | 12/24/2023   | Load shifted on flatbed, equipment damaged         | CLOSED | 4,580.15  | 0.00     | 4,580.15 
IM-862135 | 2022-2023' | 05/13/2022   | Load shifted on flatbed, equipment damaged         | CLOSED | 1,559.95  | 0.00     | 1,559.95 
IM-920791 | 2022-2023 | 09/13/2022   | Equipment fell from trailer in transit             | CLOSED | 2,088.00  | 0.00     | 2,088.00 

Claims: 9   Total paid: 43,422.95   Total r`eserve: 6,810.00
```

Gold: `{"insured_name": {"value": "Fixtureson Logistics Inc.", "source_document": 1}, "broker_name": {"value": "Stillwater Insurance Brokers LLC", "source_document": 1}, "effective_date": {"value": "2026-04-01", "source_document": 1}, "line_of_business": {"value": "Inland Marine (contractors equipment) and Workers' Comp", "source_document": 1}, "requested_limit": {"value": "500000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "6860 Test Court, Stubbsville, GA 00097", "construction": "Tilt-up Concrete", "occupancy": "Warehouse", "year_built": "1969", "stories": "1", "sprinklered": "yes", "building_value": "13953000.00", "contents_value": "5622000.00", "business_income_value": "4100000.00", "source_document": 2}, {"location_number": "2", "address": "8503 Dummy Terrace, Stubbsville, GA 00015", "construction": "Non-Combustible", "occupancy": "Warehouse", "year_built": "2021", "stories": "1", "sprinklered": "partial", "building_value": "7717000.00", "contents_value": "11037000.00", "business_income_value": "809000.00", "source_document": 2}, {"location_number": "3", "address": "2316 Specimen Place, Stubbsville, GA 00093", "construction": "Masonry", "occupancy": "Distribution Center", "year_built": "1949", "stories": "1", "sprinklered": "partial", "building_value": "28415000.00", "contents_value": "9119000.00", "business_income_value": "6178000.00", "source_document": 2}, {"location_number": "4", "address": "5560 Synthetic Road, Stubbsville, GA 00034", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "2002", "stories": "1", "sprinklered": "yes", "building_value": "20293000.00", "contents_value": "18697000.00", "business_income_value": "2670000.00", "source_document": 2}, {"location_number": "5", "address": "8121 Fixture Way, Stubbsville, GA 00047", "construction": "Metal Building", "occupancy": "Distribution Center", "year_built": "UNKNOWN", "stories": "2", "sprinklered": "yes", "building_value": "37958000.00", "contents_value": "33118000.00", "business_income_value": "14201000.00", "source_document": 2}, {"location_number": "6", "address": "8897 Placeholder Avenue, Stubbsville, GA 00027", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1973", "stories": "1", "sprinklered": "yes", "building_value": "9742000.00", "contents_value": "9072000.00", "business_income_value": "2317000.00", "source_document": 2}, {"location_number": "7", "address": "6686 Sample Lane, Stubbsville, GA 00096", "construction": "Tilt-up Concrete", "occupancy": "Distribution Center", "year_built": "1993", "stories": "2", "sprinklered": "partial", "building_value": "46477000.00", "contents_value": "37466000.00", "business_income_value": "18023000.00", "source_document": 2}, {"location_number": "8", "address": "512 Sample Lane, Stubbsville, GA 00037", "construction": "Joisted Masonry", "occupancy": "Distribution Center", "year_built": "2003", "stories": "1", "sprinklered": "partial", "building_value": "26888000.00", "contents_value": "24664000.00", "business_income_value": "5193000.00", "source_document": 2}, {"location_number": "9", "address": "2636 Dummy Terrace, Stubbsville, GA 00049", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "1958", "stories": "1", "sprinklered": "no", "building_value": "7806000.00", "contents_value": "11571000.00", "business_income_value": "1373000.00", "source_document": 2}, {"location_number": "10", "address": "2478 Demo Drive, Stubbsville, GA 00077", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1991", "stories": "2", "sprinklered": "yes", "building_value": "18512000.00", "contents_value": "11352000.00", "business_income_value": "4783000.00", "source_document": 2}, {"location_number": "11", "address": "4774 Synthetic Road, Stubbsville, GA 00054", "construction": "Masonry Non-Combustible", "occupancy": "Distribution Center", "year_built": "1944", "stories": "1", "sprinklered": "yes", "building_value": "37424000.00", "contents_value": "35032000.00", "business_income_value": "4914000.00", "source_document": 2}, {"location_number": "12", "address": "9749 Sample Lane, Stubbsville, GA 00053", "construction": "Joisted Masonry", "occupancy": "Warehouse", "year_built": "1959", "stories": "1", "sprinklered": "partial", "building_value": "11005000.00", "contents_value": "10675000.00", "business_income_value": "3442000.00", "source_document": 2}, {"location_number": "13", "address": "386 Fixture Way, Stubbsville, GA 00004", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1968", "stories": "1", "sprinklered": "partial", "building_value": "18304000.00", "contents_value": "13535000.00", "business_income_value": "5443000.00", "source_document": 2}, {"location_number": "14", "address": "6178 Stub Close, Stubbsville, GA 00054", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "2000", "stories": "2", "sprinklered": "no", "building_value": "2214000.00", "contents_value": "489000.00", "business_income_value": "116000.00", "source_document": 2}, {"location_number": "15", "address": "8019 Fixture Way, Stubbsville, GA 00063", "construction": "Modified Fire Resistive", "occupancy": "Distribution Center", "year_built": "1934", "stories": "1", "sprinklered": "yes", "building_value": "36981000.00", "contents_value": "23574000.00", "business_income_value": "12069000.00", "source_document": 2}, {"location_number": "16", "address": "5769 Mock Boulevard, Stubbsville, GA 00086", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1936", "stories": "1", "sprinklered": "yes", "building_value": "11686000.00", "contents_value": "3663000.00", "business_income_value": "3619000.00", "source_document": 2}], "losses": [{"date_of_loss": "2021-09-04", "cause": "Back strain lifting carton", "paid": "3930.48", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2021-09-06", "cause": "Gradual back injury from lifting", "paid": "1200.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2021-11-16", "cause": "Repetitive strain injury", "paid": "1171.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2021-11-17", "cause": "Employee hand laceration", "paid": "3997.85", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2022-05-13", "cause": "Load shifted on flatbed, equipment damaged", "paid": "1559.95", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2022-06-12", "cause": "Employee fell from ladder", "paid": "9038.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2022-09-13", "cause": "Equipment fell from trailer in transit", "paid": "2088.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2023-03-30", "cause": "Employee twisted ankle on dock plate", "paid": "1892.66", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2023-10-16", "cause": "Employee cut by box cutter", "paid": "1690.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2023-11-06", "cause": "Employee twisted ankle on dock plate", "paid": "37055.93", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2023-11-26", "cause": "Scissor lift tipped on site", "paid": "18690.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2023-12-24", "cause": "Load shifted on flatbed, equipment damaged", "paid": "4580.15", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2023-12-26", "cause": "Employee fell from ladder", "paid": "1709.86", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-01-28", "cause": "Generator stolen from pickup bed", "paid": "343.07", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2024-02-12", "cause": "Back strain lifting carton", "paid": "3229.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-02-21", "cause": "Contractors equipment accidentally damaged on site", "paid": "7728.00", "reserved": "6810.00", "status": "reopened", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2024-06-13", "cause": "Forklift injury to employee", "paid": "91468.23", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-08-03", "cause": "Excavator damaged by operator error", "paid": "800.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2024-08-25", "cause": "Repetitive strain injury", "paid": "135486.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-09-24", "cause": "Shoulder strain from repeated overhead work", "paid": "4171.34", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2024-09-26", "cause": "Scissor lift tipped on site", "paid": "969.78", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2025-01-01", "cause": "Forklift injury to employee", "paid": "1639.45", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-07-15", "cause": "Equipment damaged in transit", "paid": "6664.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 3}, {"date_of_loss": "2025-12-12", "cause": "Employee hand laceration", "paid": "0.00", "reserved": "711.69", "status": "open", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2025-12-18", "cause": "Employee struck by falling stock", "paid": "1091.28", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2026-01-01", "cause": "Employee struck by falling stock", "paid": "0.00", "reserved": "124732.29", "status": "open", "valuation_date": "2026-01-29", "source_document": 4}, {"date_of_loss": "2026-01-16", "cause": "Carpal tunnel - packing line", "paid": "12.00", "reserved": "1005.00", "status": "open", "valuation_date": "2026-01-29", "source_document": 4}], "totals": {"location_count": "16", "total_building": "335375000.00", "total_contents": "258686000.00", "total_business_income": "89250000.00", "total_insured_value": "683311000.00", "loss_count": "27", "total_paid": "342206.03", "total_reserved": "133258.98", "total_incurred": "475465.01"}, "consistency": []}`

## b-extract-r3train-1861 (fnol, layout web_form, noise forwarded, mixed_date_formats, prior_loss_mention)

```text
=== Document 1 of 2: Web claim form, 2026-03-13, Customer portal ===
FIRST NOTICE OF LOSS - ONLINE FORM
Submitted 2026-03-13 19:26
Policy number: HO-1826389
Policyholder name: Luca Notreal
Date of loss: March 12, 2026
Time of loss: 10:10 PM
Where did it happen: 2247 Trial Parkway, Stubbsville, GA 00066
What happened (short description): a flash flood from the downpour
Was anyone injured: Nobody was hurt
Estimated damage: $23,000
Best phone number: (404) 555-0107
Preferred contact time: Any time
Property or vehicle details: Rented apartment; renters policy covers contents only.
Additional details: We were at home when it happened. We have moved valuables out of the affected room. We have turned off the electricity at the main panel as a precaution. We had a previous claim, C237674933, for a stolen bike; it is closed.

=== Document 2 of 2: Email from insured, 2026-03-17, Claims mailbox ===
From: nia@agency.example.com
To: claims@example.com
Date: 2026-03-17
Subject: Fwd: Follow up on my claim

FYI, see below.

---------- Forwarded message ----------
From: Nia Templeby <nia@agency.example.com>
Date: 2026-03-17

> From: luca27@example.net
> To: nia@agency.example.com
> Date: 2026-03-17
> Subject: Follow up on my claim
>
> Hello,
>
> Following up on the loss I reported.
>
> We have done some temporary repairs to stop it getting worse and kept the receipts.
>
> Do I need to get a second quote?
>
> Thanks,
> Luca Notreal
```

Gold: `{"policy_number": {"value": "HO-1826389", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Luca Notreal", "source_document": 1}, "date_of_loss": {"value": "2026-03-12", "source_document": 1}, "time_of_loss": {"value": "22:10", "source_document": 1}, "loss_location": {"value": "2247 Trial Parkway, Stubbsville, GA 00066", "source_document": 1}, "loss_description": {"value": "a flash flood from the downpour", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "23000.00", "source_document": 1}, "contact_phone": {"value": "(404) 555-0107", "source_document": 1}, "consistency": []}`

## b-extract-r3train-0784 (submission, layout abbrev, noise broken_alignment, revaluation, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 10/25/2025, submissions inbox ===
From: Elio Testwood <etestwood@example.com>
To: submissions@example.com
Date: 10/25/2025
Subject: New business submission - Dummer Properties Co. - eff 01/01/2026

Hi Femi,

Please find attached our new business submission for Dummer Properties Co., which operates a portfolio of light industrial, retail and office buildings from 10 locations.

Lines requested: Building and Contents
Proposed effective date: 01/01/2026
Requesting a blanket limit of $143,300,000.00 across all locations.

Exposures:
- Property: building, contents and business income values per the attached schedule.

Risk details:
- The last engineering report is attached to our portal upload, not this email.
- Central station fire and burglar alarms at all locations.
- Roofs replaced at Locs 5 and 10 in the last 5 years.

Attachments: Schedule of values; Commercial Property loss runs (current and prior carrier).
We are chasing a fresh commercial property loss run; the attached one is the latest the carrier has sent.

Thanks,
Elio Testwood
Keystone Row Risk Partners
(919) 555-0198

=== Document 2 of 5: Schedule of values, 10/25/2025, email attachment ===
Schedule of Values: Dummer Properties Co.
Values in USD

Loc | Address                                         | Const                   | Occ                       | Yr   | Stry | Spr     | Bldg        | BPP       | BI/EE      | TIV        
----+-------------------------------------------------+-------------------------+---------------------------+------+------+---------+-------------+-----------+------------+------------
1   | 4255 Synthetic Road, Fixture City, AZ 00027     | Masonry Non-Combustible | Mixed Use - Retail/Office | 1976 | 2    | Partial | 3,665,000   | 18,000    | 1,342,000  | 5,025,000  
2   | 4612 Demo Drive, Fixture City, AZ 00080         | Fire Resistive          | Retail Store              | 1987 | 1    | P       | 6,640,000   | 188,000   | 1,064,000  | 7,892,000  
3 | 3963 Stub Close, Mockburg, PA 00080 | Masonry | Warehouse | 1952 | 1 | Y | 16,243,000 | 333,000 | 3,081,000 | 19,657,000
4 | 8395 Sample Lane, Fixture City, AZ 00013 | Modified Fire Resistive | Office | 1958 | 1 | Full | 1,844,000 | 23,000 | 379,000 | 2,246,000
5 | 8045 Demo Drive, Mockburg, PA 00089 | Modified Fire Resistive | Office | 1935 | 6 | Full | 42,812,000 | 1,803,000 | 10,669,000 | 55,284,000
6 | 5872 Placeholder Avenue, Fixture City, AZ 00050 | Fire Resistive | Warehouse | 1957 | 1 | P | 15,635,000 | 666,000 | 3,073,000 | 19,374,000
7   | 928 Stub Close, Fixture City, AZ 00073          | Non-Combustible         | Office                    | 2020 | 1    | Yes     | 5,291,000   | 51,000    | 578,000    | 5,920,000  
8 | 7163 Test Court, Notrealton, NC 00047 | ISO 3 - Non-Combustible | Office | 1975 | 3 | Yes | 9,106,000 | 67,000 | 1,336,000 | 10,509,000
9   | 8572 Sample Lane, Mockburg, PA 00097            | Modified Fire Resistive | Mixed Use - Retail/Office | 2019 | 4    | Full    | 11,401,000  | 370,000   | 4,360,000  | 16,131,000 
10 | 8259 Specimen Place, Notrealton, NC 00077 | Masonry | Retail Store | 1942 | 1 | 100% | 1,134,000 | 30,000 | 147,000 | 1,311,000
    | TOTAL                                           |                         |                           |      |      |         | 113,771,000 | 3,549,000 | 26,029,000 | 143,349,000

=== Document 3 of 5: Commercial Property loss run, 09/13/2025, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Dummer Properties Co.
Policy: CP3171742   Terms: 01/01/2022 to 01/01/2026
Valued as of: 09/13/2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2022-2023 | 3      | 177,865.50 | 0.00      | 177,865.50
2023-2024 | 3      | 95,155.00  | 0.00      | 95,155.00 
2024-2025 | 3      | 133,115.33 | 21,567.95 | 154,683.28
2025-2026 | 1      | 0.00       | 12,419.10 | 12,419.10 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                  | Status | Paid       | Reserve   | Incurred  
----------+-----------+--------------+----------------------------------------------+--------+------------+-----------+-----------
PR-117345 | 2024-2025 | 03/30/2024   | PVC water main cracked under slab            | Closed | 58,330.66  | 0.00      | 58,330.66 
PR-220805 | 2023-2024 | 01/31/2023   | Gutters and canopy torn down by ice          | Closed | 69,726.00  | 0.00      | 69,726.00 
PR-249191 | 2022-2023 | 05/06/2022   | Water line to roof unit burst                | Closed | 62,186.00  | 0.00      | 62,186.00 
PR-344336 | 2023-2024 | 10/17/2023   | Utility outage - closed two days             | Closed | 9,572.00   | 0.00      | 9,572.00  
PR-404121 | 2025-2026 | 07/08/2025   | Burglars cut through roof, copper wire taken | Open   | 0.00       | 12,419.10 | 12,419.10 
PR-413705 | 2023-2024 | 01/13/2023   | Gust blew in storefront glass                | Closed | 15,857.00  | 0.00      | 15,857.00 
PR-526383 | 2024-2025 | 11/10/2024   | Floor drain backup                           | Open   | 0.00       | 21,567.95 | 21,567.95 
PR-776477 | 2022-2023 | 02/14/2022   | Sprinkler head leakage, no fire              | Closed | 15,293.31  | 0.00      | 15,293.31 
PR-808989 | 2022-2023 | 05/11/2022   | Golf-ball hail - roof and gutters            | Closed | 100,386.19 | 0.00      | 100,386.19
PR-834775 | 2024-2025 | 01/16/2024   | Fire - electrical panel                      | Closed | 74,784.67  | 0.00      | 74,784.67 

Claims: 10   Total paid: 406,135.83   Total reserve: 33,987.05

=== Document 4 of 5: Commercial Property loss run, 07/16/2025, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Dummer Properties Co.
Policy: CPP5736939   Terms: 01/01/2021 to 01/01/2022
Valued as of: 07/16/2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2021-2022 | 5      | 88,058.73 | 0.00    | 88,058.73

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                           | Status | Paid       | Reserve | Incurred  
---------+-----------+--------------+---------------------------------------+--------+------------+---------+-----------
PR144543 | 2021-2022 | 12/18/2021   | Frozen pipes during cold snap         | CLOSED | $14,149.00 | $0.00   | $14,149.00
PR469174 | 2021-2022 | 05/19/2021   | Wind damage to roof                   | CLOSED | $12,806.15 | $0.00   | $12,806.15
PR725976 | 2021-2022 | 12/16/2021   | Sprinkler branch line froze and split | CLOSED | $8,708.00  | $0.00   | $8,708.00 
PR827183 | 2021-2022 | 03/17/2021   | PVC water main cracked under slab     | CLOSED | $30,541.58 | $0.00   | $30,541.58
PR937517 | 2021-2022 | 11/13/2021   | Rain entered at failed roof flashing  | CLOSED | $21,854.00 | $0.00   | $21,854.00

Claims: 5   Total paid: 88,058.73   Total reserve: 0.00

=== Document 5 of 5: Commercial Property loss run (updated valuation), 11/03/2025, Sample Indemnity Company ===
Sample Indemnity Company
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Dummer Properties Co.
Policy: CP3171742   Terms: 01/01/2022 to 01/01/2026
Valued as of: 11/03/2025

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2022-2023 | 3      | 177,865.50 | 0.00    | 177,865.50
2023-2024 | 3      | 95,155.00  | 0.00    | 95,155.00 
2024-2025 | 3      | 154,683.28 | 0.00    | 154,683.28
2025-2026 | 1      | 12,419.10  | 0.00    | 12,419.10 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                  | Status | Paid       | Reserve | Incurred  
----------+-----------+--------------+----------------------------------------------+--------+------------+---------+-----------
PR-117345 | 2024-2025 | 03/30/2024   | PVC water main cracked under slab            | Closed | 58,330.66  | 0.00    | 58,330.66 
PR-220805 | 2023-2024 | 01/31/2023   | Gutters and canopy torn down by ice          | Closed | 69,726.00  | 0.00    | 69,726.00 
PR-249191 | 2022-2023 | 05/06/2022   | Water line to roof unit burst                | Closed | 62,186.00  | 0.00    | 62,186.00 
PR-344336 | 2023-2024 | 10/17/2023   | Utility outage - closed two days             | Closed | 9,572.00   | 0.00    | 9,572.00  
PR-404121 | 2025-2026 | 07/08/2025   | Burglars cut through roof, copper wire taken | Closed | 12,419.10  | 0.00    | 12,419.10 
PR-413705 | 2023-2024 | 01/13/2023   | Gust blew in storefront glass                | Closed | 15,857.00  | 0.00    | 15,857.00 
PR-526383 | 2024-2025 | 11/10/2024   | Floor drain backup                           | Closed | 21,567.95  | 0.00    | 21,567.95 
PR-776477 | 2022-2023 | 02/14/2022   | Sprinkler head leakage, no fire              | Closed | 15,293.31  | 0.00    | 15,293.31 
PR-808989 | 2022-2023 | 05/11/2022   | Golf-ball hail - roof and gutters            | Closed | 100,386.19 | 0.00    | 100,386.19
PR-834775 | 2024-2025 | 01/16/2024   | Fire - electrical panel                      | Closed | 74,784.67  | 0.00    | 74,784.67 

Claims: 10   Total paid: 440,122.88   Total reserve: 0.00
```

Gold: `{"insured_name": {"value": "Dummer Properties Co.", "source_document": 1}, "broker_name": {"value": "Keystone Row Risk Partners", "source_document": 1}, "effective_date": {"value": "2026-01-01", "source_document": 1}, "line_of_business": {"value": "Building and Contents", "source_document": 1}, "requested_limit": {"value": "143300000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "4255 Synthetic Road, Fixture City, AZ 00027", "construction": "Masonry Non-Combustible", "occupancy": "Mixed Use - Retail/Office", "year_built": "1976", "stories": "2", "sprinklered": "partial", "building_value": "3665000.00", "contents_value": "18000.00", "business_income_value": "1342000.00", "source_document": 2}, {"location_number": "2", "address": "4612 Demo Drive, Fixture City, AZ 00080", "construction": "Fire Resistive", "occupancy": "Retail Store", "year_built": "1987", "stories": "1", "sprinklered": "partial", "building_value": "6640000.00", "contents_value": "188000.00", "business_income_value": "1064000.00", "source_document": 2}, {"location_number": "3", "address": "3963 Stub Close, Mockburg, PA 00080", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "1952", "stories": "1", "sprinklered": "yes", "building_value": "16243000.00", "contents_value": "333000.00", "business_income_value": "3081000.00", "source_document": 2}, {"location_number": "4", "address": "8395 Sample Lane, Fixture City, AZ 00013", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "1958", "stories": "1", "sprinklered": "yes", "building_value": "1844000.00", "contents_value": "23000.00", "business_income_value": "379000.00", "source_document": 2}, {"location_number": "5", "address": "8045 Demo Drive, Mockburg, PA 00089", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "1935", "stories": "6", "sprinklered": "yes", "building_value": "42812000.00", "contents_value": "1803000.00", "business_income_value": "10669000.00", "source_document": 2}, {"location_number": "6", "address": "5872 Placeholder Avenue, Fixture City, AZ 00050", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1957", "stories": "1", "sprinklered": "partial", "building_value": "15635000.00", "contents_value": "666000.00", "business_income_value": "3073000.00", "source_document": 2}, {"location_number": "7", "address": "928 Stub Close, Fixture City, AZ 00073", "construction": "Non-Combustible", "occupancy": "Office", "year_built": "2020", "stories": "1", "sprinklered": "yes", "building_value": "5291000.00", "contents_value": "51000.00", "business_income_value": "578000.00", "source_document": 2}, {"location_number": "8", "address": "7163 Test Court, Notrealton, NC 00047", "construction": "ISO 3 - Non-Combustible", "occupancy": "Office", "year_built": "1975", "stories": "3", "sprinklered": "yes", "building_value": "9106000.00", "contents_value": "67000.00", "business_income_value": "1336000.00", "source_document": 2}, {"location_number": "9", "address": "8572 Sample Lane, Mockburg, PA 00097", "construction": "Modified Fire Resistive", "occupancy": "Mixed Use - Retail/Office", "year_built": "2019", "stories": "4", "sprinklered": "yes", "building_value": "11401000.00", "contents_value": "370000.00", "business_income_value": "4360000.00", "source_document": 2}, {"location_number": "10", "address": "8259 Specimen Place, Notrealton, NC 00077", "construction": "Masonry", "occupancy": "Retail Store", "year_built": "1942", "stories": "1", "sprinklered": "yes", "building_value": "1134000.00", "contents_value": "30000.00", "business_income_value": "147000.00", "source_document": 2}], "losses": [{"date_of_loss": "2021-03-17", "cause": "PVC water main cracked under slab", "paid": "30541.58", "reserved": "0.00", "status": "closed", "valuation_date": "2025-07-16", "source_document": 4}, {"date_of_loss": "2021-05-19", "cause": "Wind damage to roof", "paid": "12806.15", "reserved": "0.00", "status": "closed", "valuation_date": "2025-07-16", "source_document": 4}, {"date_of_loss": "2021-11-13", "cause": "Rain entered at failed roof flashing", "paid": "21854.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-07-16", "source_document": 4}, {"date_of_loss": "2021-12-16", "cause": "Sprinkler branch line froze and split", "paid": "8708.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-07-16", "source_document": 4}, {"date_of_loss": "2021-12-18", "cause": "Frozen pipes during cold snap", "paid": "14149.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-07-16", "source_document": 4}, {"date_of_loss": "2022-02-14", "cause": "Sprinkler head leakage, no fire", "paid": "15293.31", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2022-05-06", "cause": "Water line to roof unit burst", "paid": "62186.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2022-05-11", "cause": "Golf-ball hail - roof and gutters", "paid": "100386.19", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2023-01-13", "cause": "Gust blew in storefront glass", "paid": "15857.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2023-01-31", "cause": "Gutters and canopy torn down by ice", "paid": "69726.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2023-10-17", "cause": "Utility outage - closed two days", "paid": "9572.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2024-01-16", "cause": "Fire - electrical panel", "paid": "74784.67", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2024-03-30", "cause": "PVC water main cracked under slab", "paid": "58330.66", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2024-11-10", "cause": "Floor drain backup", "paid": "21567.95", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}, {"date_of_loss": "2025-07-08", "cause": "Burglars cut through roof, copper wire taken", "paid": "12419.10", "reserved": "0.00", "status": "closed", "valuation_date": "2025-11-03", "source_document": 5}], "totals": {"location_count": "10", "total_building": "113771000.00", "total_contents": "3549000.00", "total_business_income": "26029000.00", "total_insured_value": "143349000.00", "loss_count": "15", "total_paid": "528181.61", "total_reserved": "0.00", "total_incurred": "528181.61"}, "consistency": [{"field": "losses[13].paid", "documents": [3, 5], "authoritative_document": 5, "rule": "latest_valuation_wins"}, {"field": "losses[13].reserved", "documents": [3, 5], "authoritative_document": 5, "rule": "latest_valuation_wins"}, {"field": "losses[13].status", "documents": [3, 5], "authoritative_document": 5, "rule": "latest_valuation_wins"}, {"field": "losses[14].paid", "documents": [3, 5], "authoritative_document": 5, "rule": "latest_valuation_wins"}, {"field": "losses[14].reserved", "documents": [3, 5], "authoritative_document": 5, "rule": "latest_valuation_wins"}, {"field": "losses[14].status", "documents": [3, 5], "authoritative_document": 5, "rule": "latest_valuation_wins"}]}`

## b-extract-r3train-0931 (fnol, layout voicemail, noise mixed_date_formats)

```text
=== Document 1 of 4: Voicemail transcript, 03/05/2026, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received 03/05/2026 18:06, length 3m 12s

Hi, this is Tova Fixtureson, my policy number is HO-8380318. I need to report a claim. It happened on 2026-03-01 at about 11:25AM, at 8412 Placeholder Avenue, Synthfield, IL 00011. Basically, a tree coming down on the roof on a calm day. I heard it happen and went to look straight away. I would like someone to look at it before any repairs start. I have kept everyone out of the damaged area. No one was injured. I think it's going to be about $9,800. Please call me back on (312) 555-0108. Thanks, bye.

Summary tags: new claim; Loss description: a tree coming down on the roof on a calm day

=== Document 2 of 4: Claim acknowledgement, March 6, 2026, Claims system ===
Dear Tova Fixtureson,

Thank you for reporting your loss. We have opened claim CLM-2026-213733 under policy HO-8380318. Your claim is assigned to Hugo Synthby, who will contact you within one business day. You can reach your adjuster directly on (312) 555-0180.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Claims Service Team

=== Document 3 of 4: Email from insured, 2026-03-08, Claims mailbox ===
From: tova34@example.net
To: claims@example.com
Date: 2026-03-08
Subject: Re: Claim CLM-2026-213733

Hello,

I wanted to add a few details to my claim.

I am working from home this week, so I can be there for an inspection any day.

When can I expect the adjuster to call?

Thanks,
Tova Fixtureson
Cell: (312) 555-0108

=== Document 4 of 4: Contractor estimate, March 8, 2026, Uploaded by insured ===
Pseudon Tree Service and Roofing
Phone (312) 555-0145
Estimate for: Tova Fixtureson

Item                               | Qty | Unit price | Amount (USD)
-----------------------------------+-----+------------+-------------
Tree removal from structure, crane | 1   | 2,962.54   | 2,962.54    
Roof decking replace (SF)          | 282 | 5.15       | 1,452.30    
Shingle replace (SQ)               | 6   | 458.72     | 2,752.32    
Subtotal                           |     |            | 7,167.16    
Sales tax                          |     |            | 447.95      

TOTAL ESTIMATE: $7,615.11
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-8380318", "source_document": 1}, "claim_number": {"value": "CLM-2026-213733", "source_document": 2}, "insured_name": {"value": "Tova Fixtureson", "source_document": 1}, "date_of_loss": {"value": "2026-03-01", "source_document": 1}, "time_of_loss": {"value": "11:25", "source_document": 1}, "loss_location": {"value": "8412 Placeholder Avenue, Synthfield, IL 00011", "source_document": 1}, "loss_description": {"value": "a tree coming down on the roof on a calm day", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "7615.11", "source_document": 4}, "contact_phone": {"value": "(312) 555-0108", "source_document": 1}, "consistency": [{"field": "estimated_amount", "documents": [1, 4], "authoritative_document": 4, "rule": "latest_estimate_wins"}]}`

## b-extract-r3train-2377 (kyc_loan, layout cover_first, noise duplicate_attachment, ocr)

```text
=== Document 1 of 8: Cover note, January 20, 2027, Email from broker ===
Date: 2027-01-20
To: Consumer underwriting
From: Luca Specimen, loan broker

Sending over Dana Placeholt's application with supporting documents.
Please send any conditions to me and I will collect them.

=== Document 2 of 8: Application, January 16, 2027, Loan origination system ===
Application reference: LA-2027-103646
Application date: 2027-01-16
Product: Unsecured personal loan
Amount requested: 10,600.00 USD
Purpose: Dental surgery costs
Primary applicant 1
  Name: Dana Placeholt
  Date of birth: 1997-02-16
  Home address: 8552 Placeholder Avenue
  City / State / ZIP: Fixture City, AZ 00005
  Phone: (602) 555-0103
  Employer: Dummer Cabinetry LLC
  Position: Installer
  Stated annual income (gross): $48,300.00

Housing: Own with mortgage, monthly payment $1,023.28

Liabilities (monthly payments)
Creditor             | Type        | Balance    | Monthly payment
---------------------+-------------+------------+----------------
Draftwell Home Loans | Mortgage    | 171,567.40 | 1,023.28       
Nullberg Bank        | Credit card | 5,228.85   | 142.60         
Testwood Bank        | Credit card | 8,011.32   | 254.02         

Assets
  Checking and savings: $8,321.17
  Retirement accounts: $16,621.36

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 3 of 8: Passport scan, January 16, 2027, Branch scan ===
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-2DST1H
Name: DANA PLACEHOLT
DOB: 16 FEB 1997
Issued: 6 OCT 2017    Expires: 6 OCT 2027
[image of holder]  [signature]

=== Document 4 of 8: Earnings statement, January 20, 2027, Mobile app upload ===
Dummer Cabinetry LLC
650 Corporate Drive, Fixture City, AZ
Employee: Dana Placeholt    Employee ID: E66991
Pay period: 2026-12-16 - 2026-12-31
Pay date: 2026-12-31    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 23.2203 | 2,012.50 | 48,300.00

Deductions         | Current
-------------------+--------
Federal income tax | 261.11 
Social Security    | 124.78 
Medicare           | 29.18  
State income tax   | 29.28  
401(k)             | 60.38  

Gross pay (current): $2,012.50
Net pay: $1,507.77    Paid by direct deposit
YTD gross: $48,300.00    YTD net: $36,186.48

=== Document 5 of 8: Earnings statement, January 16, 2027, Branch scan ===
Dummer Cabinetry LLC
650 Corporate Drive, Fixture City, AZ
Employee: Dana Placeholt    Employee ID: E66991
Pay period: 2026-12-01 - 2026-12-15
Pay date: 2026-12-15    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 23.2203 | 2,012..50 | 46,287.50

Deductions         | Current
-------------------+--------
Federal income tax | 261.11 
Social Security    | 124.78

Medicare           | 29.18  
State income tax   | 29.28  
401(k)             | 60.38  

Gross pay (current): $2,012.50
Net pay: $1,507.77    Paid by direct deposit
YTD gross: $46,287.50    YTD net: $34,678.71

=== Document 6 of 8: Bank statement, 01/17/2027, Branch scan ===
Example Community Bank (specimen)
Account holder(s): Dana Placeholt
Checking account ****9473
Statement period: 2026-12-02 to 2027-01-01
Opening balance: $3,554.29

Date       | Description                             | Debit    | Credit   | Balance 
-----------+-----------------------------------------+----------+----------+---------
2026-12-03 | DRAFTWELL HOME LOANS PAYMENT            | 1,023.28 |          | 2,531.01
2026-12-03 | FUEL STOP #822                          | 61.98    |          | 2,469.03
2026-12-07 | NULLBERG BANK PAYMENT                   | 142.60   |          | 2,326.43
2026-12-07 | GROCERY OUTLET #926                     | 151.73   |          | 2,174.70
2026-12-08 | PHARMACY #836                           | 25.20    |          | 2,149.50
2026-12-09 | PHARMACY #540                           | 56.11    |          | 2,093.39
2026-12-10 | STREAMFLIX                              | 15.49    |          | 2,077.90
2026-12-11 | UTILITY CO AUTOPAY                      | 131.76   |          | 1,946.14
2026-12-14 | GROCERY OUTLET #627                     | 42.82    |          | 1,903.32
2026-12-15 | ACH CREDIT PAYROLL DUMMER CABINETRY LLC |          | 1,507.77 | 3,411.09
2026-12-17 | CELL PHONE AUTOPAY                      | 49.75    |          | 3,361.34
2026-12-18 | VIDEOHUB PREMIUM                        | 22.99    |          | 3,338.35
2026-12-22 | TESTWOOD BANK PAYMENT                   | 254.02   |          | 3,084.33
2026-12-23 | FUEL STOP #232                          | 53.61    |          | 3,030.72
2026-12-23 | GROCERY OUTLET #720                     | 99.12    |          | 2,931.60
2026-12-26 | PHARMACY #472                           | 15.24    |          | 2,916.36
2026-12-30 | GROCERY OUTLET #587                     | 196.38   |          | 2,719.98
2026-12-31 | ACH CREDIT PAYROLL DUMMER CABINETRY LLC |          | 1,507.77 | 4,227.75
2026-12-31 | FUEL STOP #321                          | 48.80    |          | 4,178.95
2026-12-31 | GROCERY OUTLET #779                     | 44.91    |          | 4,134.04

Closing balance: $4,134.04

=== Document 7 of 8: Bank statement, January 17, 2027, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Dana Placeholt
Checking account ****9473
Statement period: 2026-12-02 to 2027-01-01
Opening balance: $3,554.29

Date       | Description                             | Debit    | Credit   | Balance 
-----------+-----------------------------------------+----------+----------+---------
2026-12-03 | DRAFTWELL HOME LOANS PAYMENT            | 1,023.28 |          | 2,531.01
2026-12-03 | FUEL STOP #822                          | 61.98    |          | 2,469.03
2026-12-07 | NULLBERG BANK PAYMENT                   | 142.60   |          | 2,326.43
2026-12-07 | GROCERY OUTLET #926                     | 151.73   |          | 2,174.70
2026-12-08 | PHARMACY #836                           | 25.20    |          | 2,149.50
2026-12-09 | PHARMACY #540                           | 56.11    |          | 2,093.39
2026-12-10 | STREAMFLIX                              | 15.49    |          | 2,077.90
2026-12-11 | UTILITY CO AUTOPAY                      | 131.76   |          | 1,946.14
2026-12-14 | GROCERY OUTLET #627                     | 42.82    |          | 1,903.32
2026-12-15 | ACH CREDIT PAYROLL DUMMER CABINETRY LLC |          | 1,507.77 | 3,411.09
2026-12-17 | CELL PHONE AUTOPAY                      | 49.75    |          | 3,361.34
2026-12-18 | VIDEOHUB PREMIUM                        | 22.99    |          | 3,338.35
2026-12-22 | TESTWOOD BANK PAYMENT                   | 254.02   |          | 3,084.33
2026-12-23 | FUEL STOP #232                          | 53.61    |          | 3,030.72
2026-12-23 | GROCERY OUTLET #720                     | 99.12    |          | 2,931.60
2026-12-26 | PHARMACY #472                           | 15.24    |          | 2,916.36
2026-12-30 | GROCERY OUTLET #587                     | 196.38   |          | 2,719.98
2026-12-31 | ACH CREDIT PAYROLL DUMMER CABINETRY LLC |          | 1,507.77 | 4,227.75
2026-12-31 | FUEL STOP #321                          | 48.80    |          | 4,178.95
2026-12-31 | GROCERY OUTLET #779                     | 44.91    |          | 4,134.04

Closing balance: $4,134.04

=== Document 8 of 8: Verification of employment letter, 01/16/2027, Email from employer ===
Dummer Cabinetry LLC
650 Corporate Drive, Fixture City, AZ
Human Resources | hr@dummer.example.com

2026-12-29

To whom it may concern,

This letter confirms that Dana Placeholt has been employed by Dummer Cabinetry LLC since 2020-04-16 as a full-time Installer. Annual base compensation is $48,300.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Jory Notreal
HR Generalist
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "10600.00", "source_document": 2}, "loan_purpose": {"value": "medical", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "DANA PLACEHOLT", "source_document": 3}, "date_of_birth": {"value": "1997-02-16", "source_document": 2}, "id_document_type": {"value": "passport", "source_document": 3}, "id_document_number": {"value": "TEST-ID-2DST1H", "source_document": 3}, "address_line1": {"value": "8552 Placeholder Avenue", "source_document": 2}, "city": {"value": "Fixture City", "source_document": 2}, "postcode_or_zip": {"value": "00005", "source_document": 2}, "employer": {"value": "Dummer Cabinetry LLC", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Dummer Cabinetry LLC", "amount": "48300.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Dummer Cabinetry LLC", "amount": "2012.50", "frequency": "semi_monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Dummer Cabinetry LLC", "amount": "2012.50", "frequency": "semi_monthly", "basis": "gross", "source_document": 5}, {"applicant": 1, "payer": "Dummer Cabinetry LLC", "amount": "48300.00", "frequency": "annual", "basis": "gross", "source_document": 8}], "documents": [{"source_document": 1, "type": "cover_note", "date": "2027-01-20"}, {"source_document": 2, "type": "application_summary", "date": "2027-01-16"}, {"source_document": 3, "type": "identity_document", "date": "2017-10-06"}, {"source_document": 4, "type": "pay_stub", "date": "2026-12-31"}, {"source_document": 5, "type": "pay_stub", "date": "2026-12-15"}, {"source_document": 6, "type": "bank_statement", "date": "2027-01-01"}, {"source_document": 7, "type": "bank_statement", "date": "2027-01-01"}, {"source_document": 8, "type": "employer_letter", "date": "2026-12-29"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false}}`

## b-extract-r3train-0231 (kyc_loan, layout upload_order, noise ocr, stale_document)

```text
=== Document 1 of 8: Application summary, 2026-07-18, Loan origination system ===
Application reference: LA-2026-906370
Application date: 07/15/2026
Product: Unsecured personal loan
Amount requested: $17,200.00
Purpose: Wedding costs
Primary applicant 1
  Name: Mara Pseudon
  Date of birth: 12/01/1978
  Home address: 3129 Mock Boulevard
  City / State / ZIP: Fixture City, AZ 00024
  Phone: (520) 555-0192
  Employer: Templeby Logistics
  Position: Operations Manager
  Stated annual income (gross): $104,700.00
Co-applicant 2
  Name: Cleo Ashgrove-Test
  Date of birth: 11/24/1985
  Home address: 3129 Mock Boulevard
  City / State / ZIP: Fixture City, AZ 00024
  Phone: (602) 555-0160
  Employer: Synthby Auto Body Inc.
  Position: Service Advisor
  Stated annual income (gross): $58,200.00

Housing: Rent, monthly payment $2,628.96

Liabilities (monthly payments)
Creditor                         | Type         | Balance   | Monthly payment
---------------------------------+--------------+-----------+----------------
Mockridge Student Loan Servicing | Student loan | 23,920.28 | 239.32         

Assets
  Checking and savings: $2,905.97
  Retirement accounts: $61,965.03

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 8: Driver's license scan, 07/16/2026, Branch scan ===
[fax copy]
STATE OF AZ  DRIVER LICENSE
DL NO: TEST-ID-N9VEXA
Name: Cleo Ashgrove-Test
DOB: 11/24/1985
ADDRESS: 3129 MOCK BOULEVARD, FIXTURE CITY AZ 00024
CLASS: D  SEX: F  HGT: 5-09
Issued: 05/15/2018    Expircs: 05/15/2030
`[image of holder]  [signature]

=== Document 3 of 8: Payslip, 07/20/2026, Email from broker ===
Synthby Auto Body Inc.
813 Main Street, Fixture City, AZ
Employee: Cleo Ashgrove-Test    Employee ID: E90504
Pay period: 05/01/2026 - 05/31/2026
Pay date: 05/29/2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 27.9813 | 4,850.00 | 24,250.00

Deductions         | Current
-------------------+--------
Federal income tax | 414.40 
Social Security    | 300.70 
Medicare           | 70.33  
State income tax   | 70.57  
401(k)             | 145.50 

Gross pay (current): $4,850.00
Net pay: $3,848.50    Paid by direct deposit
YTD gross: $24,407.39    YTD net: $19,367.40

=== Document 4 of 8: Bank statement extract, 2026-07-17, Secure message attachment ===
Example Community Bank (specimen)
Account holder(s): Mara Pseudon and Cleo Ashgrove-Test
Checking account ****5188
Statement period: 05/09/2026 to 06/08/2026
Opening balance: $1,786.16

Date       | Description                                | Debit    | Credit   | Balance 
-----------+--------------------------------------------+----------+----------+---------
05/11/2026 | UTILITY CO AUTOPAY                         | 224.11   |          | 1,562.05
05/12/2026 | MOCKRIDGE STUDENT LOAN SER PAYMENT         | 239.32   |          | 1,322.73
05/12/2026 | FUEL STOP #759                             | 69.85    |          | 1,252.88
05/13/2026 | CAFE 963                                   | 6.99     |          | 1,245.89
05/13/2026 | HARDWARE STORE #835                        | 106.62   |          | 1,139.27
05/14/2026 | GROCERY OUTLET #238                        | 156.84   |          | 982.43  
05/16/2026 | FUEL STOP #404                             | 31.74    |          | 950.69  
05/16/2026 | HARDWARE STORE #821                        | 26.13    |          | 924.56  
05/16/2026 | TRANSFER TO SAVINGS                        | 200.00   |          | 724.56  
05/17/2026 | FUEL STOP #484                             | 45.46    |          | 679.10  
05/18/2026 | CAFE 394                                   | 35.09    |          | 644.01  
05/18/2026 | CAFE 908                                   | 39.46    |          | 604.55  
05/19/2026 | CAFE 254                                   | 35.40    |          | 569.15  
05/19/2026 | HARDWARE STORE #144                        | 27.36    |          | 541.79  
05/20/2026 | ATM WITHDRAWAL                             | 140.00   |          | 401.79  
05/21/2026 | FUEL STOP #192                             | 39.61    |          | 362.18  
05/22/2026 | ACH CREDIT PAYROLL TEMPLEBY LOGISTICS INC. |          | 3,019.33 | 3,381.51
05/26/2026 | CELL PHONE AUTOPAY                         | 105.26   |          | 3,276.25
05/26/2026 | FUEL STOP #558                             | 68.84    |          | 3,207.41
05/26/2026 | GROCERY OUTLET #188                        | 69.75    |          | 3,137.66
05/26/2026 | PHARMACY #948                              | 26.98    |          | 3,110.68
05/26/2026 | TRANSFER TO SAVINGS                        | 240.00   |          | 2,870.68
05/28/2026 | GROCERY OUTLET #354                        | 141.15   |          | 2,729.53
05/28/2026 | PHARMACY #322                              | 16.79    |          | 2,712.74
05/29/2026 | ACH CREDIT PAYROLL SYNTHBY AUTO BODY INC.  |          | 3,848.50 | 6,561.24
06/01/2026 | RENT PMT TESTWOOD REALTY                   | 2,628.96 |          | 3,932.28
06/02/2026 | GROCERY OUTLET #253                        | 103.97   |          | 3,828.31
06/03/2026 | CAFE 977                                   | 26.73    |          | 3,801.58
06/05/2026 | ACH CREDIT PAYROLL TEMPLEBY LOGISTICS INC. |          | 3,019.33 | 6,820.91
06/05/2026 | GROCERY OUTLET #361                        | 170.15   |          | 6,650.76
06/06/2026 | GROCERY OUTLET #444                        | 63.57    |          | 6,587.19
06/07/2026 | FUEL STOP #103                             | 68.87    |          | 6,518.32
06/07/2026 | FUEL STOP #826                             | 30.89    |          | 6,487.43
06/07/2026 | GROCERY OUTLET #899                        | 47.99    |          | 6,439.44
06/08/2026 | CLOUDDRIVE STORAGE                         | 2.99     |          | 6,436.45
06/08/2026 | GROCERY OUTLET #683                        | 135.13   |          | 6,301.32

Closing balance: $6,301.32

=== Document 5 of 8: Payslip, 07/21/2026, Mobile app upload ===
Synthby Auto Body Inc.
813 Main Street, Fixture City, AZ
Employee: Cleo Ashgrove-Test    Employee ID: E90504
Pay period: 04/01/2026 - 04/30/2026
Pay date: 04/30/2026    Pay frequency: Monthly

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 27.9813 | 4,850.00 | 19,400.00
Overtime | 3.75   | 41.97   | 157.39   | 157.39   

Deductions         | Current
-------------------+--------
Federal income tax | 427.84 
Social Security    | 310.46 
Medicare           | 72.61  
State income tax   | 72.86  
401(k)             | 150.22 

Gross pay (current): $5,007.39
Net pay: $3,973.40    Paid by direct deposit
YTD gross: $19,557.39    YTD net: $15,518.90

=== Document 6 of 8: Driver's license scan, 07/15/2026, Mobile app upload ===
STATE OF AZ  DRIVER LICENSE
DL NO.: TEST-ID-E80YER
Name: Mara J. Pseudon
DOB: 12/01/1978
ADDRESS: 3129 M0CK BOULEVARD, FIXTURE CITY AZ 00024
CLASS: D  SEX: F  HGT: 5-05
Expires: 02/01/2034
[image of holder]  [signature]

=== Document 7 of 8: Earnings statement, 2026-07-21, Loan origination system ===
Templeby Logistics Inc.
730 Commerce Way, Fixture City, AZ
Employee: Mara Pseudon    Employee ID: E27795
Pay period: 12/28/2025 - 01/10/2026
Pay date: 01/16/2026    Pay frequency: Bi-weekly

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 80.00 | 50.3365 | 4,026.92 | 8,053.84
Overtime | 4.75  | 75.51   | 358.67   | 358.67  

Deductions         | Current
-------------------+--------
Federal income tax | 480.06 
Social Security    | 271.91 
Medicare           | 63.59  
State income tax   | 62.49  
401(k)             | 219.28 

Gross pay (current): 4,385.59 USD
Net pay: 3,288.26 USD    Paid by direct deposit
YTD gross: 8,412.51 USD    YTD net: 6,307.59 USD

=== Document 8 of 8: Payslip, 2026-07-16, Customer upload portal ===
Templeby Logistics Inc.
730 Commerce Way, Fixture City, AZ
Employee: Mara Pseudon    Emp1oyee ID: E27795
Pay period: 05/31/2O26 - 06/13/2026
Pay date: 06/18/2026    Pay frequency: Every two weeks

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 80.00 | 50.3365 | 4,026.92 | 52,349.96
Overtime | 1.25  | 75.51   | 94.39    | 453.06   

Deductions          | Current
-------------------+-------.-
Federal income tax | 451.13 
Social Security    | 255.52 
Medicare           | 59.76  
State income tax   | 58.73  
401(k)             | 206.07 

Gross pay (current): $4,121.31
Net pay: $3,090.10    Paid by direct deposit
YTD gross: $52,803.02    YTD net: $39,590.99
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "17200.00", "source_document": 1}, "loan_purpose": {"value": "other", "source_document": 1}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Mara J. Pseudon", "source_document": 6}, "date_of_birth": {"value": "1978-12-01", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 6}, "id_document_number": {"value": "TEST-ID-E80YER", "source_document": 6}, "address_line1": {"value": "3129 Mock Boulevard", "source_document": 1}, "city": {"value": "Fixture City", "source_document": 1}, "postcode_or_zip": {"value": "00024", "source_document": 1}, "employer": {"value": "Templeby Logistics", "source_document": 1}}, {"full_name": {"value": "Cleo Ashgrove-Test", "source_document": 2}, "date_of_birth": {"value": "1985-11-24", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 2}, "id_document_number": {"value": "TEST-ID-N9VEXA", "source_document": 2}, "address_line1": {"value": "3129 Mock Boulevard", "source_document": 1}, "city": {"value": "Fixture City", "source_document": 1}, "postcode_or_zip": {"value": "00024", "source_document": 1}, "employer": {"value": "Synthby Auto Body Inc.", "source_document": 1}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Templeby Logistics", "amount": "104700.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Synthby Auto Body Inc.", "amount": "58200.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Synthby Auto Body Inc.", "amount": "4850.00", "frequency": "monthly", "basis": "gross", "source_document": 3}, {"applicant": 2, "payer": "Synthby Auto Body Inc.", "amount": "5007.39", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 1, "payer": "Templeby Logistics Inc.", "amount": "4385.59", "frequency": "biweekly", "basis": "gross", "source_document": 7}, {"applicant": 1, "payer": "Templeby Logistics Inc.", "amount": "4121.31", "frequency": "biweekly", "basis": "gross", "source_document": 8}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-07-15"}, {"source_document": 2, "type": "identity_document", "date": "2018-05-15"}, {"source_document": 3, "type": "pay_stub", "date": "2026-05-29"}, {"source_document": 4, "type": "bank_statement", "date": "2026-06-08"}, {"source_document": 5, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 6, "type": "identity_document", "date": "UNKNOWN"}, {"source_document": 7, "type": "pay_stub", "date": "2026-01-16"}, {"source_document": 8, "type": "pay_stub", "date": "2026-06-18"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-2296 (fnol, layout call_note, noise correction, prior_loss_mention)

```text
=== Document 1 of 3: Claim intake call note, 08/20/2026, Contact centre ===
CALL NOTE | agent: Ivo Notreal | caller: Elio Quillfeather | 08/20/2026
- Policy number HO-2217257.
- Insured Elio Quillfeather reporting the loss.
- Loss occurred on 08/18/2026.
- Caller is not sure what time it happened.
- Location of loss: 358 Synthetic Road, Notrealton, NC 00043.
- Loss description: tropical storm wind smashing the windows.
- Rented house; renters policy covers contents only.
- Caller says: They had been away for a few days and found it on their return. They have kept everyone out of the damaged area.
- Nobody was hurt.
- Best callback number (919) 555-0124.
- Mentions a previous claim, C251919406, for water damage to contents; that claim is closed.
- Call received at 10:51.
- Caller asked whether temporary accommodation is covered; explained it depends on the policy.
- Caller asked about the deductible; read the amount from the declarations page.
- Advised to take photos before any clean-up and to keep receipts.
- Explained that a field adjuster may inspect the property.
- Explained the claim process and next steps.
- Claim number CLM-2026-828434 given to the caller.

=== Document 2 of 3: Claim acknowledgement, 08/20/2026, Claims system ===
Dear Elio Quillfeather,

Thank you for reporting your loss. We have opened claim CLM-2026-828434 under policy HO-2217257. Your claim is assigned to Mara Pseudon, who will contact you within one business day. You can reach your adjuster directly on (919) 555-0181.

Please upload photos of the damage and any receipts through the app or the customer portal. Keep damaged items until we have seen them.

What happens next:
- Your adjuster reviews the policy and the information you gave us.
- We may arrange an inspection or ask for estimates, invoices or a police report.
- If you need emergency repairs, keep the receipts and take photos first.

This letter is not an admission of coverage. Any person who knowingly presents a false or fraudulent claim may be guilty of a crime and subject to fines and penalties.

Claims Service Team

=== Document 3 of 3: Email from insured, 08/21/2026, Claims mailbox ===
From: equillfeather@example.org
To: claims@example.com
Date: 08/21/2026
Subject: Re: Claim CLM-2026-828434

Hello,

Following up on the loss I reported.

Please note the phone number you have for me is wrong. The right number is (919) 555-0138.

We have covered the damaged area to stop rain getting in and kept the receipts.

When can I expect the adjuster to call?

Thanks,
Elio Quillfeather
```

Gold: `{"policy_number": {"value": "HO-2217257", "source_document": 1}, "claim_number": {"value": "CLM-2026-828434", "source_document": 1}, "insured_name": {"value": "Elio Quillfeather", "source_document": 1}, "date_of_loss": {"value": "2026-08-18", "source_document": 1}, "time_of_loss": {"value": "UNKNOWN", "source_document": null}, "loss_location": {"value": "358 Synthetic Road, Notrealton, NC 00043", "source_document": 1}, "loss_description": {"value": "tropical storm wind smashing the windows", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "UNKNOWN", "source_document": null}, "contact_phone": {"value": "(919) 555-0138", "source_document": 3}, "consistency": [{"field": "contact_phone", "documents": [1, 3], "authoritative_document": 3, "rule": "insured_correction_wins"}]}`

## b-extract-r3train-1355 (submission, layout classic, noise correction)

```text
=== Document 1 of 4: Broker covering email, 2026-10-23, submissions inbox ===
From: Cleo Fictor <cfictor@example.net>
To: submissions@example.com
Date: 2026-10-23
Subject: New business submission - Demoworth Restaurants LLC - eff 2026-12-01

Hi Zora,

Please find attached our new business submission for Demoworth Restaurants LLC, which operates a group of casual dining restaurants from 18 locations, including a central warehouse, a commissary kitchen and the head office.

Lines requested: Commercial Property (special form), Cyber Liability
Proposed effective date: 2026-12-01
Requesting a loss limit of $41,600,000.00 per occurrence and $76,500,000.00 in the annual aggregate for flood.
The workers compensation stays with the incumbent and is not part of this submission.

Exposures:
- Property: building, contents and business income values per the attached schedule.
- Cyber: revenue $49,610,000.00; about 25,000 customer records; no cyber incidents in the last five years.

Risk details:
- Locs 5, 7, 12 and 16 are leased; the lease makes the insured responsible for insuring the building.
- Multi-factor authentication is on email and remote access.
- Flood zone determinations show every location in zone X.
- The oldest building (Loc 17) had its roof, wiring and plumbing updated in 2024.
- Building values were trended 8% over last year's schedule.

Attachments: Schedule of values; Commercial Property loss run.
All loss runs attached are currently valued.

Thanks,
Cleo Fictor
Keystone Row Insurance Services, Inc.
(415) 555-0143

=== Document 2 of 4: Schedule of values, 2026-10-23, email attachment ===
Demoworth Restaurants LLC - SOV for new business submission
Values in USD

Loc # | Street Address                            | Construction            | Occupancy       | Year Built | Stories | Sprinklered | Building    | Contents    | Business Income | Total TIV  
------+-------------------------------------------+-------------------------+-----------------+------------+---------+-------------+-------------+-------------+-----------------+------------
001   | 8647 Specimen Place, Demo Falls, MN 00073 | Masonry                 | Warehouse       | 2002       | 1       | Y           | $2,825,000  | $2,747,000  | $198,000        | $5,770,000 
002   | 5051 Mock Boulevard, Demo Falls, MN 00017 | Masonry Non-Combustible | Restaurant      | 2001       | 1       | N           | 1,502,000   | 522,000     | 264,000         | 2,288,000  
003   | 3304 Specimen Place, Demo Falls, MN 00073 | Fire Resistive          | Restaurant      | 1974       | 2       | Full        | $5,558,000  | 2,105,000   | 2,028,000       | $9,691,000 
004   | 9409 Dummy Terrace, Demo Falls, MN 00036  | Modified Fire Resistive | Restaurant      | 1982       | 1       | Yes         | $1,986,000  | $524,000    | 436,000         | $2,946,000 
005   | 3991 Mock Boulevard, Demo Falls, MN 00033 | Fire Resistive          | Restaurant      | 1999       | 1       | Y           | $3,362,000  | $856,000    | 1,114,000       | $5,332,000 
006   | 3155 Stub Close, Demo Falls, MN 00071     | Tilt-up Concrete        | Restaurant      | 1991       | 1       | Yes         | $2,023,000  | 802,000     | 483,000         | 3,308,000  
007   | 2684 Specimen Place, Demo Falls, MN 00035 | Metal Building          | Restaurant      | 2016       | 1       | Yes         | 2,148,000   | $850,000    | 601,000         | $3,599,000 
008   | 5669 Trial Parkway, Demo Falls, MN 00087  | Modified Fire Resistive | Restaurant      | 2020       | 1       | 100%        | 1,684,000   | $712,000    | 294,000         | 2,690,000  
009   | 9546 Test Court, Demo Falls, MN 00055     | Masonry                 | Restaurant      | 2012       | 1       | N           | 1,426,000   | 691,000     | 155,000         | $2,272,000 
010   | 3019 Example Street, Demo Falls, MN 00038 | Masonry Non-Combustible | Restaurant      | 1993       | 1       | Partial     | $1,113,000  | $335,000    | 407,000         | $1,855,000 
011   | 4372 Mock Boulevard, Demo Falls, MN 00006 | ISO 3 - Non-Combustible | Restaurant      | 1995       | 1       | 100%        | $2,697,000  | 1,294,000   | 899,000         | $4,890,000 
012   | 6184 Test Court, Demo Falls, MN 00009     | Tilt-up Concrete        | Food Processing | 2007       | 2       | N           | 11,148,000  | $15,050,000 | 792,000         | $26,990,000
013   | 7079 Dummy Terrace, Demo Falls, MN 00071  | ISO 6 - Fire Resistive  | Restaurant      | 1984       | 1       | Partial     | $2,867,000  | $690,000    | 299,000         | 3,856,000  
014   | 2368 Example Street, Demo Falls, MN 00070 | Masonry Non-Combustible | Restaurant      | 2006       | 1       | None        | $1,965,000  | 705,000     | 644,000         | 3,314,000  
015   | 6764 Test Court, Demo Falls, MN 00089     | ISO 3 - Non-Combustible | Restaurant      | 1985       | 1       | P           | $3,211,000  | $1,310,000  | 1,046,000       | $5,567,000 
016   | 5568 Synthetic Road, Demo Falls, MN 00071 | Modified Fire Resistive | Restaurant      | 1950       | 2       | Y           | 5,425,000   | 1,094,000   | $773,000        | 7,292,000  
017   | 7873 Synthetic Road, Demo Falls, MN 00027 | Frame                   | Office          | 1935       | 2       | No          | $1,469,000  | 254,000     | 98,000          | 1,821,000  
018   | 7419 Sample Lane, Demo Falls, MN 00064    | Masonry                 | Restaurant      | 1954       | 2       | Yes         | $3,326,000  | 853,000     | $1,102,000      | 5,281,000  
      | TOTAL                                     |                         |                 |            |         |             | $55,735,000 | 31,394,000  | 11,633,000      | $98,762,000

Values per insured; not appraised.

=== Document 3 of 4: Commercial Property loss run, 2026-09-20, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - COMMERCIAL PROPERTY
Named insured: Demoworth Restaurants LLC
Policy: CPP5314658   Terms: 2021-12-01 to 2026-12-01
Valued as of: 2026-09-20

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2021-2022 | 5      | 243,676.53 | 0.00    | 243,676.53
2022-2023 | 1      | 1,253.00   | 0.00    | 1,253.00  
2023-2024 | 2      | 132,763.32 | 0.00    | 132,763.32
2024-2025 | 0      | 0.00       | 0.00    | 0.00      
2025-2026 | 1      | 15,543.00  | 0.00    | 15,543.00 

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                                       | Status | Paid        | Reserve | Incurred   
----------+-----------+--------------+---------------------------------------------------+--------+-------------+---------+------------
PR-221525 | 2021-2022 | 2022-02-07   | Supply line burst above office ceiling            | CLOSED | $71,428.00  | $0.00   | $71,428.00 
PR-367895 | 2021-2022 | 2022-05-05   | Floor drain backup                                | CLOSED | $18,906.24  | $0.00   | $18,906.24 
PR-449416 | 2023-2024 | 2024-03-01   | Wind damage to roof                               | CLOSED | $128,200.32 | $0.00   | $128,200.32
PR-456383 | 2023-2024 | 2024-06-12   | Lightning strike took out phone and camera system | CLOSED | $4,563.00   | $0.00   | $4,563.00  
PR-594428 | 2025-2026 | 2026-04-21   | Floor drain backup                                | CLOSED | $15,543.00  | $0.00   | $15,543.00 
PR-619534 | 2021-2022 | 2022-11-25   | Water heater tank failure                         | CLOSED | $33,336.00  | $0.00   | $33,336.00 
PR-818466 | 2021-2022 | 2022-06-10   | Compressor breakdown                              | CLOSED | $44,724.90  | $0.00   | $44,724.90 
PR-830151 | 2021-2022 | 2022-03-25   | Water intrusion through roof membrane             | CLOSED | $75,281.39  | $0.00   | $75,281.39 
PR-844733 | 2022-2023 | 2023-11-19   | Smoke from adjoining tenant fire                  | CLOSED | $1,253.00   | $0.00   | $1,253.00  

Claims: 9   Total paid: 393,235.85   Total reserve: 0.00

=== Document 4 of 4: Broker follow-up email, 2026-10-26, submissions inbox ===
From: Cleo Fictor <cfictor@example.net>
To: submissions@example.com
Date: 2026-10-26
Subject: RE: New business submission - Demoworth Restaurants LLC

Hi Zora,

Quick fix to the schedule of values: the building value for location 004 (9409 Dummy Terrace, Demo Falls, MN 00036) should read $2,899,000.00, not $1,986,000.00. The insured spotted a typing error in their spreadsheet.

No other changes.

Cleo Fictor
Keystone Row Insurance Services, Inc.
```

Gold: `{"insured_name": {"value": "Demoworth Restaurants LLC", "source_document": 1}, "broker_name": {"value": "Keystone Row Insurance Services, Inc.", "source_document": 1}, "effective_date": {"value": "2026-12-01", "source_document": 1}, "line_of_business": {"value": "Commercial Property (special form), Cyber Liability", "source_document": 1}, "requested_limit": {"value": "41600000.00", "source_document": 1}, "locations": [{"location_number": "001", "address": "8647 Specimen Place, Demo Falls, MN 00073", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "2002", "stories": "1", "sprinklered": "yes", "building_value": "2825000.00", "contents_value": "2747000.00", "business_income_value": "198000.00", "source_document": 2}, {"location_number": "002", "address": "5051 Mock Boulevard, Demo Falls, MN 00017", "construction": "Masonry Non-Combustible", "occupancy": "Restaurant", "year_built": "2001", "stories": "1", "sprinklered": "no", "building_value": "1502000.00", "contents_value": "522000.00", "business_income_value": "264000.00", "source_document": 2}, {"location_number": "003", "address": "3304 Specimen Place, Demo Falls, MN 00073", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1974", "stories": "2", "sprinklered": "yes", "building_value": "5558000.00", "contents_value": "2105000.00", "business_income_value": "2028000.00", "source_document": 2}, {"location_number": "004", "address": "9409 Dummy Terrace, Demo Falls, MN 00036", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "1982", "stories": "1", "sprinklered": "yes", "building_value": "2899000.00", "contents_value": "524000.00", "business_income_value": "436000.00", "source_document": 2}, {"location_number": "005", "address": "3991 Mock Boulevard, Demo Falls, MN 00033", "construction": "Fire Resistive", "occupancy": "Restaurant", "year_built": "1999", "stories": "1", "sprinklered": "yes", "building_value": "3362000.00", "contents_value": "856000.00", "business_income_value": "1114000.00", "source_document": 2}, {"location_number": "006", "address": "3155 Stub Close, Demo Falls, MN 00071", "construction": "Tilt-up Concrete", "occupancy": "Restaurant", "year_built": "1991", "stories": "1", "sprinklered": "yes", "building_value": "2023000.00", "contents_value": "802000.00", "business_income_value": "483000.00", "source_document": 2}, {"location_number": "007", "address": "2684 Specimen Place, Demo Falls, MN 00035", "construction": "Metal Building", "occupancy": "Restaurant", "year_built": "2016", "stories": "1", "sprinklered": "yes", "building_value": "2148000.00", "contents_value": "850000.00", "business_income_value": "601000.00", "source_document": 2}, {"location_number": "008", "address": "5669 Trial Parkway, Demo Falls, MN 00087", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "2020", "stories": "1", "sprinklered": "yes", "building_value": "1684000.00", "contents_value": "712000.00", "business_income_value": "294000.00", "source_document": 2}, {"location_number": "009", "address": "9546 Test Court, Demo Falls, MN 00055", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "2012", "stories": "1", "sprinklered": "no", "building_value": "1426000.00", "contents_value": "691000.00", "business_income_value": "155000.00", "source_document": 2}, {"location_number": "010", "address": "3019 Example Street, Demo Falls, MN 00038", "construction": "Masonry Non-Combustible", "occupancy": "Restaurant", "year_built": "1993", "stories": "1", "sprinklered": "partial", "building_value": "1113000.00", "contents_value": "335000.00", "business_income_value": "407000.00", "source_document": 2}, {"location_number": "011", "address": "4372 Mock Boulevard, Demo Falls, MN 00006", "construction": "ISO 3 - Non-Combustible", "occupancy": "Restaurant", "year_built": "1995", "stories": "1", "sprinklered": "yes", "building_value": "2697000.00", "contents_value": "1294000.00", "business_income_value": "899000.00", "source_document": 2}, {"location_number": "012", "address": "6184 Test Court, Demo Falls, MN 00009", "construction": "Tilt-up Concrete", "occupancy": "Food Processing", "year_built": "2007", "stories": "2", "sprinklered": "no", "building_value": "11148000.00", "contents_value": "15050000.00", "business_income_value": "792000.00", "source_document": 2}, {"location_number": "013", "address": "7079 Dummy Terrace, Demo Falls, MN 00071", "construction": "ISO 6 - Fire Resistive", "occupancy": "Restaurant", "year_built": "1984", "stories": "1", "sprinklered": "partial", "building_value": "2867000.00", "contents_value": "690000.00", "business_income_value": "299000.00", "source_document": 2}, {"location_number": "014", "address": "2368 Example Street, Demo Falls, MN 00070", "construction": "Masonry Non-Combustible", "occupancy": "Restaurant", "year_built": "2006", "stories": "1", "sprinklered": "no", "building_value": "1965000.00", "contents_value": "705000.00", "business_income_value": "644000.00", "source_document": 2}, {"location_number": "015", "address": "6764 Test Court, Demo Falls, MN 00089", "construction": "ISO 3 - Non-Combustible", "occupancy": "Restaurant", "year_built": "1985", "stories": "1", "sprinklered": "partial", "building_value": "3211000.00", "contents_value": "1310000.00", "business_income_value": "1046000.00", "source_document": 2}, {"location_number": "016", "address": "5568 Synthetic Road, Demo Falls, MN 00071", "construction": "Modified Fire Resistive", "occupancy": "Restaurant", "year_built": "1950", "stories": "2", "sprinklered": "yes", "building_value": "5425000.00", "contents_value": "1094000.00", "business_income_value": "773000.00", "source_document": 2}, {"location_number": "017", "address": "7873 Synthetic Road, Demo Falls, MN 00027", "construction": "Frame", "occupancy": "Office", "year_built": "1935", "stories": "2", "sprinklered": "no", "building_value": "1469000.00", "contents_value": "254000.00", "business_income_value": "98000.00", "source_document": 2}, {"location_number": "018", "address": "7419 Sample Lane, Demo Falls, MN 00064", "construction": "Masonry", "occupancy": "Restaurant", "year_built": "1954", "stories": "2", "sprinklered": "yes", "building_value": "3326000.00", "contents_value": "853000.00", "business_income_value": "1102000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-02-07", "cause": "Supply line burst above office ceiling", "paid": "71428.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2022-03-25", "cause": "Water intrusion through roof membrane", "paid": "75281.39", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2022-05-05", "cause": "Floor drain backup", "paid": "18906.24", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2022-06-10", "cause": "Compressor breakdown", "paid": "44724.90", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2022-11-25", "cause": "Water heater tank failure", "paid": "33336.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2023-11-19", "cause": "Smoke from adjoining tenant fire", "paid": "1253.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2024-03-01", "cause": "Wind damage to roof", "paid": "128200.32", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2024-06-12", "cause": "Lightning strike took out phone and camera system", "paid": "4563.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}, {"date_of_loss": "2026-04-21", "cause": "Floor drain backup", "paid": "15543.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-09-20", "source_document": 3}], "totals": {"location_count": "18", "total_building": "56648000.00", "total_contents": "31394000.00", "total_business_income": "11633000.00", "total_insured_value": "99675000.00", "loss_count": "9", "total_paid": "393235.85", "total_reserved": "0.00", "total_incurred": "393235.85"}, "consistency": [{"field": "locations[3].building_value", "documents": [2, 4], "authoritative_document": 4, "rule": "latest_correction_wins"}]}`

## b-extract-r3train-0907 (kyc_loan, layout upload_order, noise duplicate_attachment, mixed_date_formats)

```text
=== Document 1 of 6: Pay stub, 02/28/2027, Secure message attachment ===
Demoworth Tooling Co.
674 Industrial Parkway, Exampleport, WA
Employee: Jun Quillfeather    Employee ID: E78889
Pay period: January 10, 2027 - January 23, 2027
Pay date: January 29, 2027    Pay frequency: BIWEEKLY

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 80.00 | 30.2404 | 2,419.23 | 4,838.46

Deductions         | Current
-------------------+--------
Federal income tax | 250.90 
Social Security    | 149.99 
Medicare           | 35.08  
401(k)             | 72.58  

Gross pay (current): 2,419.23 USD
Net pay: 1,910.68 USD    Paid by direct deposit
YTD gross: 4,838.46 USD    YTD net: 3,821.36 USD

=== Document 2 of 6: Application, 02/25/2027, Loan origination system ===
Application reference: LA-2027-777507
Application date: February 22, 2027
Product: Unsecured personal loan
Amount requested: $13,400.00
Purpose: Graduate school tuition and fees
Primary applicant 1
  Name: Jun Quillfeather
  Date of birth: November 18, 1985
  Home address: 181 Trial Parkway
  City / State / ZIP: Exampleport, WA 00047
  Phone: (206) 555-0189
  Employer: Demoworth Tooling
  Position: Quality Inspector
  Stated annual income (gross): $62,900.00

Housing: Rent, monthly payment $1,288.54

Liabilities (monthly payments)
Creditor                | Type          | Balance   | Monthly payment
------------------------+---------------+-----------+----------------
Fixtureson Credit Union | Personal loan | 14,323.61 | 568.75         

Assets
  Checking and savings: $20,090.79
  Retirement accounts: $35,796.18

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 3 of 6: Payslip, February 28, 2027, Loan origination system ===
Demoworth Tooling Co.
674 Industrial Parkway, Exampleport, WA
Employee: Jun Quillfeather    Employee ID: E78889
Pay period: 2026-12-27 - 2027-01-09
Pay date: 2027-01-15    Pay frequency: Every two weeks

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 80.00 | 30.2404 | 2,419.23 | 2,419.23

Deductions         | Current
-------------------+--------
Federal income tax | 250.90 
Social Security    | 149.99 
Medicare           | 35.08  
401(k)             | 72.58  

Gross pay (current): 2,419.23 USD
Net pay: 1,910.68 USD    Paid by direct deposit
YTD gross: 2,419.23 USD    YTD net: 1,910.68 USD

=== Document 4 of 6: Employer letter, February 27, 2027, Email from employer ===
Demoworth Tooling Co.
674 Industrial Parkway, Exampleport, WA
Human Resources | hr@demoworth.example.com

2027-02-08

To whom it may concern,

This letter confirms that Jun Quillfeather has been employed by Demoworth Tooling Co. since 2022-10-24 as a full-time Quality Inspector. Annual base compensation is $62,900.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Milo Testwood
HR Generalist

=== Document 5 of 6: Payslip, March 2, 2027, Loan origination system ===
Demoworth Tooling Co.
674 Industrial Parkway, Exampleport, WA
Employee: Jun Quillfeather    Employee ID: E78889
Pay period: 2026-12-27 - 2027-01-09
Pay date: 2027-01-15    Pay frequency: Every two weeks

Earnings | Hours | Rate    | Current  | YTD     
---------+-------+---------+----------+---------
Regular  | 80.00 | 30.2404 | 2,419.23 | 2,419.23

Deductions         | Current
-------------------+--------
Federal income tax | 250.90 
Social Security    | 149.99 
Medicare           | 35.08  
401(k)             | 72.58  

Gross pay (current): 2,419.23 USD
Net pay: 1,910.68 USD    Paid by direct deposit
YTD gross: 2,419.23 USD    YTD net: 1,910.68 USD

=== Document 6 of 6: Bank statement, 2027-02-27, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Jun Quillfeather
Checking account ****1717
Statement period: 19 Nov 2026 to 18 Jan 2027
Opening balance: $1,051.23

Date        | Description                              | Debit    | Credit   | Balance 
------------+------------------------------------------+----------+----------+---------
20 Nov 2026 | ACH CREDIT PAYROLL DEMOWORTH TOOLING CO. |          | 1,910.68 | 2,961.91
20 Nov 2026 | GROCERY OUTLET #584                      | 197.08   |          | 2,764.83
21 Nov 2026 | GROCERY OUTLET #129                      | 93.10    |          | 2,671.73
23 Nov 2026 | ATM WITHDRAWAL                           | 60.00    |          | 2,611.73
23 Nov 2026 | HARDWARE STORE #979                      | 54.90    |          | 2,556.83
24 Nov 2026 | HARDWARE STORE #192                      | 123.15   |          | 2,433.68
25 Nov 2026 | CAFE 163                                 | 43.64    |          | 2,390.04
25 Nov 2026 | FUEL STOP #223                           | 74.66    |          | 2,315.38
25 Nov 2026 | GROCERY OUTLET #254                      | 32.47    |          | 2,282.91
27 Nov 2026 | CAFE 510                                 | 7.60     |          | 2,275.31
27 Nov 2026 | GROCERY OUTLET #688                      | 89.92    |          | 2,185.39
28 Nov 2026 | CAFE 717                                 | 32.29    |          | 2,153.10
30 Nov 2026 | CAFE 556                                 | 21.82    |          | 2,131.28
30 Nov 2026 | GROCERY OUTLET #391                      | 34.13    |          | 2,097.15
1 Dec 2026  | RENT PMT MOCKRIDGE APARTMENTS            | 1,288.54 |          | 808.61  
1 Dec 2026  | GROCERY OUTLET #679                      | 132.27   |          | 676.34  
2 Dec 2026  | CLOUDDRIVE STORAGE                       | 2.99     |          | 673.35  
2 Dec 2026  | ATM WITHDRAWAL                           | 40.00    |          | 633.35  
2 Dec 2026  | GROCERY OUTLET #606                      | 212.87   |          | 420.48  
3 Dec 2026  | GROCERY OUTLET #975                      | 42.83    |          | 377.65  
4 Dec 2026  | ACH CREDIT PAYROLL DEMOWORTH TOOLING CO. |          | 1,910.68 | 2,288.33
4 Dec 2026  | CAFE 710                                 | 38.50    |          | 2,249.83
5 Dec 2026  | TRANSFER TO SAVINGS                      | 240.00   |          | 2,009.83
6 Dec 2026  | GROCERY OUTLET #346                      | 59.43    |          | 1,950.40
8 Dec 2026  | FIXTURESON CREDIT UNION PAYMENT          | 568.75   |          | 1,381.65
9 Dec 2026  | NEWSPAPER DIGITAL                        | 7.99     |          | 1,373.66
11 Dec 2026 | UTILITY CO AUTOPAY                       | 151.68   |          | 1,221.98
13 Dec 2026 | FUEL STOP #738                           | 47.52    |          | 1,174.46
13 Dec 2026 | HARDWARE STORE #103                      | 107.82   |          | 1,066.64
14 Dec 2026 | GROCERY OUTLET #755                      | 196.66   |          | 869.98  
18 Dec 2026 | ACH CREDIT PAYROLL DEMOWORTH TOOLING CO. |          | 1,910.68 | 2,780.66
18 Dec 2026 | CELL PHONE AUTOPAY                       | 122.05   |          | 2,658.61
18 Dec 2026 | FUEL STOP #910                           | 30.54    |          | 2,628.07
18 Dec 2026 | GROCERY OUTLET #594                      | 37.47    |          | 2,590.60
19 Dec 2026 | CAFE 922                                 | 30.24    |          | 2,560.36
21 Dec 2026 | FUEL STOP #549                           | 52.20    |          | 2,508.16
22 Dec 2026 | FUEL STOP #262                           | 51.11    |          | 2,457.05
29 Dec 2026 | GROCERY OUTLET #351                      | 179.90   |          | 2,277.15
30 Dec 2026 | CAFE 506                                 | 36.02    |          | 2,241.13
31 Dec 2026 | ACH CREDIT PAYROLL DEMOWORTH TOOLING CO. |          | 1,910.68 | 4,151.81
31 Dec 2026 | ATM WITHDRAWAL                           | 80.00    |          | 4,071.81
31 Dec 2026 | ATM WITHDRAWAL                           | 60.00    |          | 4,011.81
31 Dec 2026 | FUEL STOP #132                           | 44.83    |          | 3,966.98
2 Jan 2027  | GROCERY OUTLET #500                      | 85.14    |          | 3,881.84
3 Jan 2027  | CAFE 467                                 | 32.89    |          | 3,848.95
3 Jan 2027  | GROCERY OUTLET #483                      | 185.74   |          | 3,663.21
4 Jan 2027  | CLOUDDRIVE STORAGE                       | 2.99     |          | 3,660.22
4 Jan 2027  | RENT PMT MOCKRIDGE APARTMENTS            | 1,288.54 |          | 2,371.68
7 Jan 2027  | PHARMACY #329                            | 18.48    |          | 2,353.20
8 Jan 2027  | FIXTURESON CREDIT UNION PAYMENT          | 568.75   |          | 1,784.45
8 Jan 2027  | CAFE 856                                 | 20.82    |          | 1,763.63
9 Jan 2027  | FUEL STOP #983                           | 53.69    |          | 1,709.94
11 Jan 2027 | NEWSPAPER DIGITAL                        | 7.99     |          | 1,701.95
11 Jan 2027 | UTILITY CO AUTOPAY                       | 124.55   |          | 1,577.40
14 Jan 2027 | FUEL STOP #726                           | 65.65    |          | 1,511.75
15 Jan 2027 | ACH CREDIT PAYROLL DEMOWORTH TOOLING CO. |          | 1,910.68 | 3,422.43
17 Jan 2027 | TRANSFER TO SAVINGS                      | 480.00   |          | 2,942.43
18 Jan 2027 | GROCERY OUTLET #732                      | 155.53   |          | 2,786.90

Closing balance: $2,786.90
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "13400.00", "source_document": 2}, "loan_purpose": {"value": "education", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Jun Quillfeather", "source_document": 2}, "date_of_birth": {"value": "1985-11-18", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "181 Trial Parkway", "source_document": 2}, "city": {"value": "Exampleport", "source_document": 2}, "postcode_or_zip": {"value": "00047", "source_document": 2}, "employer": {"value": "Demoworth Tooling", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Demoworth Tooling Co.", "amount": "2419.23", "frequency": "biweekly", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Demoworth Tooling", "amount": "62900.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Demoworth Tooling Co.", "amount": "2419.23", "frequency": "biweekly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Demoworth Tooling Co.", "amount": "62900.00", "frequency": "annual", "basis": "gross", "source_document": 4}], "documents": [{"source_document": 1, "type": "pay_stub", "date": "2027-01-29"}, {"source_document": 2, "type": "application_summary", "date": "2027-02-22"}, {"source_document": 3, "type": "pay_stub", "date": "2027-01-15"}, {"source_document": 4, "type": "employer_letter", "date": "2027-02-08"}, {"source_document": 5, "type": "pay_stub", "date": "2027-01-15"}, {"source_document": 6, "type": "bank_statement", "date": "2027-01-18"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false}}`
