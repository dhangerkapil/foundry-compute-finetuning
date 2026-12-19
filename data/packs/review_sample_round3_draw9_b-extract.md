# Review sample, round 3 (generator 1.7.1)

10 items per pack from the round-3 train and validation splits, seed 20261210, draw 9. Verdicts are in data/REVIEW.md.

## b-extract-r3train-2278 (fnol, layout voicemail, noise duplicate_attachment, mixed_date_formats)

```text
=== Document 1 of 4: Voicemail transcript, August 11, 2026, Claims line ===
Voicemail transcript (automatic speech-to-text, may contain errors)
Received August 11, 2026 14:41, length 1m 11s

Hi, this is Cyrus Sandboxer, my policy number is HO-7276921. I need to report a claim. It happened on 2026-08-10 at about 3:25AM, at 4752 Dummy Terrace, Fixture City, AZ 00061. Basically, storm winds ripping the awning off. I heard it happen and went to look straight away. I have kept everyone out of the damaged area. Nobody was hurt. Please call me back on (602) 555-0181. Thanks, bye.

Summary tags: new claim; Loss description: storm winds ripping the awning off

=== Document 2 of 4: Photo index, 08/11/2026, Claims document system ===
Photo index, policy HO-7276921
Uploaded by: insured via portal
Times are when each photo was taken.
# | File         | Taken                 | Caption           
--+--------------+-----------------------+-------------------
1 | IMG_5928.jpg | August 10, 2026 09:37 | Roof              
2 | IMG_2921.jpg | August 10, 2026 10:51 | Close-up of damage
3 | IMG_6669.jpg | August 10, 2026 10:52 | Damaged items     
4 | IMG_6077.jpg | August 11, 2026 07:00 | Wider view        
5 | IMG_2849.jpg | August 11, 2026 09:39 | Exterior front    
6 | IMG_9681.jpg | August 11, 2026 09:59 | Wider view        
7 | IMG_6442.jpg | August 11, 2026 15:31 | Back yard

=== Document 3 of 4: Photo index (duplicate upload), 08/11/2026, Claims document system ===
Photo index, policy HO-7276921
Uploaded by: insured via portal
Times are when each photo was taken.
# | File         | Taken                 | Caption           
--+--------------+-----------------------+-------------------
1 | IMG_5928.jpg | August 10, 2026 09:37 | Roof              
2 | IMG_2921.jpg | August 10, 2026 10:51 | Close-up of damage
3 | IMG_6669.jpg | August 10, 2026 10:52 | Damaged items     
4 | IMG_6077.jpg | August 11, 2026 07:00 | Wider view        
5 | IMG_2849.jpg | August 11, 2026 09:39 | Exterior front    
6 | IMG_9681.jpg | August 11, 2026 09:59 | Wider view        
7 | IMG_6442.jpg | August 11, 2026 15:31 | Back yard

=== Document 4 of 4: Contractor estimate, 08/21/2026, Uploaded by insured ===
Fakenham-Lowe Roofing and Exteriors
Phone (602) 555-0104
Estimate for: Cyrus Sandboxer

Item                  | Qty | Unit price | Amount (USD)
----------------------+-----+------------+-------------
Shingle repair (SQ)   | 18  | 613.59     | 11,044.62   
Fence panel replace   | 2   | 235.06     | 470.12      
Debris removal (hour) | 12  | 84.50      | 1,014.00    
Subtotal              |     |            | 12,528.74   

TOTAL ESTIMATE: $12,528.74
Valid for 30 days. Hidden damage may change the total.
```

Gold: `{"policy_number": {"value": "HO-7276921", "source_document": 1}, "claim_number": {"value": "UNKNOWN", "source_document": null}, "insured_name": {"value": "Cyrus Sandboxer", "source_document": 1}, "date_of_loss": {"value": "2026-08-10", "source_document": 1}, "time_of_loss": {"value": "03:25", "source_document": 1}, "loss_location": {"value": "4752 Dummy Terrace, Fixture City, AZ 00061", "source_document": 1}, "loss_description": {"value": "storm winds ripping the awning off", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "12528.74", "source_document": 4}, "contact_phone": {"value": "(602) 555-0181", "source_document": 1}, "consistency": []}`

## b-extract-r3train-1182 (submission, layout abbrev, noise subtotal_rows)

```text
=== Document 1 of 5: Broker covering email, 12 Oct 2026, submissions inbox ===
From: Hana Quillfeather <hquillfeather@northgaterisk.example.com>
To: submissions@example.com
Date: 12 Oct 2026
Subject: New business submission - Fakenham-Lowe Properties Inc. - eff 1 Dec 2026

Hi Elio,

Please find attached our new business submission for Fakenham-Lowe Properties Inc., which operates a portfolio of light industrial, retail and office buildings from 26 locations.

Lines requested: GL
Proposed effective date: 1 Dec 2026
Requesting limits of $2,000,000.00 per occurrence / $4,000,000.00 general aggregate.
The commercial auto stays with the incumbent and is not part of this submission.
The property is insured separately; the schedule of values is attached for the premises.

Exposures:
- General liability: annual rental income $50,410,000.00; 26 premises.

Risk details:
- Certificates of insurance are collected from all subcontractors and vendors.
- Floors are inspected and logged every two hours during opening hours.
- Contracts include hold-harmless wording in the insured's favor.

Attachments: Schedule of values; General Liability loss runs (current and prior carrier); Prior coverage summary.
The insured is open to a site visit by your loss control team.

Thanks,
Hana Quillfeather
Northgate Risk Partners
(312) 555-0170

=== Document 2 of 5: Schedule of values, 12 Oct 2026, email attachment ===
STATEMENT OF VALUES - Fakenham-Lowe Properties Inc.
Values in USD

Loc | Address                                     | Const                   | Occ                 | Yr   | Stry | Spr     | Bldg        | BPP       | BI/EE      | TIV        
----+---------------------------------------------+-------------------------+---------------------+------+------+---------+-------------+-----------+------------+------------
5   | 5002 Sample Lane, Fixture City, AZ 00055    | ISO 2 - Joisted Masonry | Warehouse           |      | 1    | None    | 4,165,000   | 18,000    | 1,175,000  | 5,358,000  
7   | 8778 Mock Boulevard, Fixture City, AZ 00002 | Fire Resistive          | Warehouse           | 1955 | 1    | 100%    | 18,626,000  | 394,000   | 7,324,000  | 26,344,000 
13  | 6955 Synthetic Road, Fixture City, AZ 00050 | Fire Resistive          | Retail Store        | 1952 | 2    | Partial | 13,183,000  | 259,000   | 3,654,000  | 17,096,000 
14  | 7883 Example Street, Fixture City, AZ 00047 | ISO 6 - Fire Resistive  | Office              | 1973 | 1    | Partial | 3,440,000   | 32,000    | 681,000    | 4,153,000  
17  | 695 Test Court, Fixture City, AZ 00098      | Tilt-up Concrete        | Office              | 1975 |      | 100%    | 6,245,000   | 263,000   | 2,214,000  | 8,722,000  
    | Subtotal AZ (5 locations)                   |                         |                     |      |      |         | 45,659,000  | 966,000   | 15,048,000 | 61,673,000 
3   | 405 Trial Parkway, Stubbsville, GA 00055    | ISO 6 - Fire Resistive  | Office              | 2003 | 6    | 100%    | 38,870,000  | 482,000   | 15,290,000 | 54,642,000 
15  | 1405 Example Street, Stubbsville, GA 00042  | ISO 2 - Joisted Masonry | Warehouse           | 1990 | 1    | 100%    | 6,154,000   | 70,000    | 1,670,000  | 7,894,000  
19  | 8242 Demo Drive, Stubbsville, GA 00072      | Masonry Non-Combustible | Retail Store        | 1967 | 2    | 100%    | 5,345,000   | 110,000   | 1,644,000  | 7,099,000  
20  | 2926 Mock Boulevard, Stubbsville, GA 00043  | Frame                   | Retail Store        | 1988 | 2    | 100%    | 5,507,000   | 45,000    | 2,161,000  | 7,713,000  
21  | 7418 Mock Boulevard, Stubbsville, GA 00072  | ISO 3 - Non-Combustible | Retail Store        | 1985 | 1    | 100%    | 5,656,000   | 26,000    | 1,744,000  | 7,426,000  
23  | 9772 Synthetic Road, Stubbsville, GA 00064  | Metal Building          | Retail Store        | 1986 | 2    | None    | 2,591,000   | 68,000    | 583,000    | 3,242,000  
25  | 9497 Demo Drive, Stubbsville, GA 00014      | Frame                   | Office              | 1949 | 1    | 100%    | 1,763,000   | 5,000     | 269,000    | 2,037,000  
    | Subtotal GA (7 locations)                   |                         |                     |      |      |         | 65,886,000  | 806,000   | 23,361,000 | 90,053,000 
1   | 3682 Test Court, Demo Falls, MN 00040       | ISO 6 - Fire Resistive  | Warehouse           | 1964 | 1    | None    | 8,321,000   | 271,000   | 2,839,000  | 11,431,000 
4   | 9216 Sample Lane, Demo Falls, MN 00035      | Masonry                 | Light Manufacturing | 2003 | 2    | 100%    | 5,436,000   | 65,000    | 2,096,000  | 7,597,000  
6   | 5671 Example Street, Demo Falls, MN 00008   | Tilt-up Concrete        | Retail Store        | 1972 | 1    | 100%    | 6,176,000   | 263,000   | 659,000    | 7,098,000  
8   | 1368 Specimen Place, Demo Falls, MN 00093   | Joisted Masonry         | Light Manufacturing | 1977 | 1    | Partial | 11,895,000  | 264,000   | 2,998,000  | 15,157,000 
16  | 2143 Test Court, Demo Falls, MN 00090       | Frame                   | Retail Store        | 1976 | 2    | 100%    | 11,851,000  | 562,000   | 4,162,000  | 16,575,000 
    | Subtotal MN (5 locations)                   |                         |                     |      |      |         | 43,679,000  | 1,425,000 | 12,754,000 | 57,858,000 
9   | 6629 Stub Close, Sampleton, OH 00097        | Tilt-up Concrete        | Warehouse           | 1993 | 1    | None    | 13,657,000  | 451,000   | 4,564,000  | 18,672,000 
12  | 5402 Specimen Place, Sampleton, OH 00071    | Fire Resistive          | Office              | 1963 | 6    | 100%    | 27,050,000  | 677,000   | 7,095,000  | 34,822,000 
22  | 3392 Example Street, Sampleton, OH 00070    | Modified Fire Resistive | Office              | 1980 | 1    | Partial | 3,586,000   | 16,000    | 1,379,000  | 4,981,000  
24  | 3280 Synthetic Road, Sampleton, OH 00008    | ISO 3 - Non-Combustible | Light Manufacturing | 1962 | 1    | 100%    | 3,742,000   | 121,000   | 0          | 3,863,000  
    | Subtotal OH (4 locations)                   |                         |                     |      |      |         | 48,035,000  | 1,265,000 | 13,038,000 | 62,338,000 
2   | 8952 Dummy Terrace, Testville, TX 00082     | Masonry Non-Combustible | Warehouse           | 1957 | 1    | 100%    | 10,082,000  | 354,000   | 3,512,000  | 13,948,000 
10  | 4130 Trial Parkway, Testville, TX 00057     | ISO 2 - Joisted Masonry | Office              | 1931 | 4    | 100%    | 15,305,000  | 675,000   | 2,496,000  | 18,476,000 
11  | 4900 Dummy Terrace, Testville, TX 00050     | Masonry                 | Warehouse           | 1984 | 1    | 100%    | 15,642,000  | 779,000   | 3,409,000  | 19,830,000 
18  | 6194 Demo Drive, Testville, TX 00039        | Joisted Masonry         | Retail Store        | 1967 |      | 100%    | 11,718,000  | 211,000   | 4,653,000  | 16,582,000 
26  | 5895 Test Court, Testville, TX 00052        | Metal Building          | Retail Store        | 2012 | 1    | Full    | 2,001,000   | 59,000    | 0          | 2,060,000  
    | Subtotal TX (5 locations)                   |                         |                     |      |      |         | 54,748,000  | 2,078,000 | 14,070,000 | 70,896,000 
    | TOTAL                                       |                         |                     |      |      |         | 258,007,000 | 6,540,000 | 78,271,000 | 342,818,000

Replacement cost values as provided by the insured.

=== Document 3 of 5: General Liability loss run, 3 Oct 2026, Mockingbird Assurance Co. ===
Mockingbird Assurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Fakenham-Lowe Properties Inc.
Policy: CGL9595209   Terms: 1 Dec 2023 to 1 Dec 2026
Valued as of: 3 Oct 2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve | Incurred  
----------+--------+------------+---------+-----------
2023-2024 | 4      | 109,938.84 | 0.00    | 109,938.84
2024-2025 | 3      | 105,774.95 | 0.00    | 105,774.95
2025-2026 | 2      | 92,674.00  | 0.00    | 92,674.00 

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                         | Status | Paid      | Reserve | Incurred 
---------+-----------+--------------+-------------------------------------+--------+-----------+---------+----------
GL101157 | 2023-2024 | 16 May 2024  | Fall on stairs - handrail loose     | CLOSED | 4,894.70  | 0.00    | 4,894.70 
GL191278 | 2025-2026 | 8 Jan 2026   | Trip and fall in parking lot        | CLOSED | 56,078.00 | 0.00    | 56,078.00
GL260402 | 2025-2026 | 30 May 2026  | Customer fell on wet floor          | CLOSED | 36,596.00 | 0.00    | 36,596.00
GL359623 | 2023-2024 | 18 Dec 2023  | Customer slipped on ice at entrance | CLOSED | 72,151.70 | 0.00    | 72,151.70
GL419037 | 2023-2024 | 3 Aug 2024   | Visitor tripped on floor mat        | CLOSED | 30,018.44 | 0.00    | 30,018.44
GL477768 | 2023-2024 | 22 Nov 2024  | Visitor tripped on floor mat        | CLOSED | 2,874.00  | 0.00    | 2,874.00 
GL528731 | 2024-2025 | 21 May 2025  | Fall on stairs - handrail loose     | CLOSED | 45,700.95 | 0.00    | 45,700.95
GL537364 | 2024-2025 | 15 May 2025  | Trip and fall in parking lot        | CLOSED | 39,129.00 | 0.00    | 39,129.00
GL744342 | 2024-2025 | 14 Aug 2025  | Customer fell on wet floor          | CLOSED | 20,945.00 | 0.00    | 20,945.00

Claims: 9   Total paid: 308,387.79   Total reserve: 0.00

=== Document 4 of 5: General Liability loss run, 3 Oct 2026, Demo Fire and Marine Insurance Co. ===
Demo Fire and Marine Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Fakenham-Lowe Properties Inc.
Policy: CGL8694557   Terms: 1 Dec 2022 to 1 Dec 2023
Valued as of: 3 Oct 2026

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve | Incurred 
----------+--------+-----------+---------+----------
2022-2023 | 1      | 22,978.00 | 0.00    | 22,978.00

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                | Status | Paid   | Reserve | Incurred
----------+-----------+--------------+----------------------------+--------+--------+---------+---------
GL-939875 | 2022-2023 | 22 May 2023  | Customer fell on wet floor | CLOSED | 22,978 | 0       | 22,978  

Claims: 1   Total paid: 22,978.00   Total reserve: 0.00

=== Document 5 of 5: Prior coverage summary, 12 Oct 2026, broker ===
Line              | Carrier                        | Expiring term from | Limit                   | Premium    
------------------+--------------------------------+--------------------+-------------------------+------------
Commercial Auto   | Testbridge Specialty Insurance | 1 Dec 2025         | $1,000,000 CSL          | $17,400.00 
General Liability | Mockingbird Assurance Co.      | 1 Dec 2025         | $1,000,000 / $2,000,000 | $156,000.00
```

Gold: `{"insured_name": {"value": "Fakenham-Lowe Properties Inc.", "source_document": 1}, "broker_name": {"value": "Northgate Risk Partners", "source_document": 1}, "effective_date": {"value": "2026-12-01", "source_document": 1}, "line_of_business": {"value": "GL", "source_document": 1}, "requested_limit": {"value": "2000000.00", "source_document": 1}, "locations": [{"location_number": "5", "address": "5002 Sample Lane, Fixture City, AZ 00055", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "UNKNOWN", "stories": "1", "sprinklered": "no", "building_value": "4165000.00", "contents_value": "18000.00", "business_income_value": "1175000.00", "source_document": 2}, {"location_number": "7", "address": "8778 Mock Boulevard, Fixture City, AZ 00002", "construction": "Fire Resistive", "occupancy": "Warehouse", "year_built": "1955", "stories": "1", "sprinklered": "yes", "building_value": "18626000.00", "contents_value": "394000.00", "business_income_value": "7324000.00", "source_document": 2}, {"location_number": "13", "address": "6955 Synthetic Road, Fixture City, AZ 00050", "construction": "Fire Resistive", "occupancy": "Retail Store", "year_built": "1952", "stories": "2", "sprinklered": "partial", "building_value": "13183000.00", "contents_value": "259000.00", "business_income_value": "3654000.00", "source_document": 2}, {"location_number": "14", "address": "7883 Example Street, Fixture City, AZ 00047", "construction": "ISO 6 - Fire Resistive", "occupancy": "Office", "year_built": "1973", "stories": "1", "sprinklered": "partial", "building_value": "3440000.00", "contents_value": "32000.00", "business_income_value": "681000.00", "source_document": 2}, {"location_number": "17", "address": "695 Test Court, Fixture City, AZ 00098", "construction": "Tilt-up Concrete", "occupancy": "Office", "year_built": "1975", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "6245000.00", "contents_value": "263000.00", "business_income_value": "2214000.00", "source_document": 2}, {"location_number": "3", "address": "405 Trial Parkway, Stubbsville, GA 00055", "construction": "ISO 6 - Fire Resistive", "occupancy": "Office", "year_built": "2003", "stories": "6", "sprinklered": "yes", "building_value": "38870000.00", "contents_value": "482000.00", "business_income_value": "15290000.00", "source_document": 2}, {"location_number": "15", "address": "1405 Example Street, Stubbsville, GA 00042", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Warehouse", "year_built": "1990", "stories": "1", "sprinklered": "yes", "building_value": "6154000.00", "contents_value": "70000.00", "business_income_value": "1670000.00", "source_document": 2}, {"location_number": "19", "address": "8242 Demo Drive, Stubbsville, GA 00072", "construction": "Masonry Non-Combustible", "occupancy": "Retail Store", "year_built": "1967", "stories": "2", "sprinklered": "yes", "building_value": "5345000.00", "contents_value": "110000.00", "business_income_value": "1644000.00", "source_document": 2}, {"location_number": "20", "address": "2926 Mock Boulevard, Stubbsville, GA 00043", "construction": "Frame", "occupancy": "Retail Store", "year_built": "1988", "stories": "2", "sprinklered": "yes", "building_value": "5507000.00", "contents_value": "45000.00", "business_income_value": "2161000.00", "source_document": 2}, {"location_number": "21", "address": "7418 Mock Boulevard, Stubbsville, GA 00072", "construction": "ISO 3 - Non-Combustible", "occupancy": "Retail Store", "year_built": "1985", "stories": "1", "sprinklered": "yes", "building_value": "5656000.00", "contents_value": "26000.00", "business_income_value": "1744000.00", "source_document": 2}, {"location_number": "23", "address": "9772 Synthetic Road, Stubbsville, GA 00064", "construction": "Metal Building", "occupancy": "Retail Store", "year_built": "1986", "stories": "2", "sprinklered": "no", "building_value": "2591000.00", "contents_value": "68000.00", "business_income_value": "583000.00", "source_document": 2}, {"location_number": "25", "address": "9497 Demo Drive, Stubbsville, GA 00014", "construction": "Frame", "occupancy": "Office", "year_built": "1949", "stories": "1", "sprinklered": "yes", "building_value": "1763000.00", "contents_value": "5000.00", "business_income_value": "269000.00", "source_document": 2}, {"location_number": "1", "address": "3682 Test Court, Demo Falls, MN 00040", "construction": "ISO 6 - Fire Resistive", "occupancy": "Warehouse", "year_built": "1964", "stories": "1", "sprinklered": "no", "building_value": "8321000.00", "contents_value": "271000.00", "business_income_value": "2839000.00", "source_document": 2}, {"location_number": "4", "address": "9216 Sample Lane, Demo Falls, MN 00035", "construction": "Masonry", "occupancy": "Light Manufacturing", "year_built": "2003", "stories": "2", "sprinklered": "yes", "building_value": "5436000.00", "contents_value": "65000.00", "business_income_value": "2096000.00", "source_document": 2}, {"location_number": "6", "address": "5671 Example Street, Demo Falls, MN 00008", "construction": "Tilt-up Concrete", "occupancy": "Retail Store", "year_built": "1972", "stories": "1", "sprinklered": "yes", "building_value": "6176000.00", "contents_value": "263000.00", "business_income_value": "659000.00", "source_document": 2}, {"location_number": "8", "address": "1368 Specimen Place, Demo Falls, MN 00093", "construction": "Joisted Masonry", "occupancy": "Light Manufacturing", "year_built": "1977", "stories": "1", "sprinklered": "partial", "building_value": "11895000.00", "contents_value": "264000.00", "business_income_value": "2998000.00", "source_document": 2}, {"location_number": "16", "address": "2143 Test Court, Demo Falls, MN 00090", "construction": "Frame", "occupancy": "Retail Store", "year_built": "1976", "stories": "2", "sprinklered": "yes", "building_value": "11851000.00", "contents_value": "562000.00", "business_income_value": "4162000.00", "source_document": 2}, {"location_number": "9", "address": "6629 Stub Close, Sampleton, OH 00097", "construction": "Tilt-up Concrete", "occupancy": "Warehouse", "year_built": "1993", "stories": "1", "sprinklered": "no", "building_value": "13657000.00", "contents_value": "451000.00", "business_income_value": "4564000.00", "source_document": 2}, {"location_number": "12", "address": "5402 Specimen Place, Sampleton, OH 00071", "construction": "Fire Resistive", "occupancy": "Office", "year_built": "1963", "stories": "6", "sprinklered": "yes", "building_value": "27050000.00", "contents_value": "677000.00", "business_income_value": "7095000.00", "source_document": 2}, {"location_number": "22", "address": "3392 Example Street, Sampleton, OH 00070", "construction": "Modified Fire Resistive", "occupancy": "Office", "year_built": "1980", "stories": "1", "sprinklered": "partial", "building_value": "3586000.00", "contents_value": "16000.00", "business_income_value": "1379000.00", "source_document": 2}, {"location_number": "24", "address": "3280 Synthetic Road, Sampleton, OH 00008", "construction": "ISO 3 - Non-Combustible", "occupancy": "Light Manufacturing", "year_built": "1962", "stories": "1", "sprinklered": "yes", "building_value": "3742000.00", "contents_value": "121000.00", "business_income_value": "0.00", "source_document": 2}, {"location_number": "2", "address": "8952 Dummy Terrace, Testville, TX 00082", "construction": "Masonry Non-Combustible", "occupancy": "Warehouse", "year_built": "1957", "stories": "1", "sprinklered": "yes", "building_value": "10082000.00", "contents_value": "354000.00", "business_income_value": "3512000.00", "source_document": 2}, {"location_number": "10", "address": "4130 Trial Parkway, Testville, TX 00057", "construction": "ISO 2 - Joisted Masonry", "occupancy": "Office", "year_built": "1931", "stories": "4", "sprinklered": "yes", "building_value": "15305000.00", "contents_value": "675000.00", "business_income_value": "2496000.00", "source_document": 2}, {"location_number": "11", "address": "4900 Dummy Terrace, Testville, TX 00050", "construction": "Masonry", "occupancy": "Warehouse", "year_built": "1984", "stories": "1", "sprinklered": "yes", "building_value": "15642000.00", "contents_value": "779000.00", "business_income_value": "3409000.00", "source_document": 2}, {"location_number": "18", "address": "6194 Demo Drive, Testville, TX 00039", "construction": "Joisted Masonry", "occupancy": "Retail Store", "year_built": "1967", "stories": "UNKNOWN", "sprinklered": "yes", "building_value": "11718000.00", "contents_value": "211000.00", "business_income_value": "4653000.00", "source_document": 2}, {"location_number": "26", "address": "5895 Test Court, Testville, TX 00052", "construction": "Metal Building", "occupancy": "Retail Store", "year_built": "2012", "stories": "1", "sprinklered": "yes", "building_value": "2001000.00", "contents_value": "59000.00", "business_income_value": "0.00", "source_document": 2}], "losses": [{"date_of_loss": "2023-05-22", "cause": "Customer fell on wet floor", "paid": "22978.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 4}, {"date_of_loss": "2023-12-18", "cause": "Customer slipped on ice at entrance", "paid": "72151.70", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2024-05-16", "cause": "Fall on stairs - handrail loose", "paid": "4894.70", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2024-08-03", "cause": "Visitor tripped on floor mat", "paid": "30018.44", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2024-11-22", "cause": "Visitor tripped on floor mat", "paid": "2874.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2025-05-15", "cause": "Trip and fall in parking lot", "paid": "39129.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2025-05-21", "cause": "Fall on stairs - handrail loose", "paid": "45700.95", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2025-08-14", "cause": "Customer fell on wet floor", "paid": "20945.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2026-01-08", "cause": "Trip and fall in parking lot", "paid": "56078.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}, {"date_of_loss": "2026-05-30", "cause": "Customer fell on wet floor", "paid": "36596.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-10-03", "source_document": 3}], "totals": {"location_count": "26", "total_building": "258007000.00", "total_contents": "6540000.00", "total_business_income": "78271000.00", "total_insured_value": "342818000.00", "loss_count": "10", "total_paid": "331365.79", "total_reserved": "0.00", "total_incurred": "331365.79"}, "consistency": []}`

## b-extract-r3train-2251 (kyc_loan, layout application_first, noise ocr)

```text
=== Document 1 of 8: Application, October 10, 2026, Loan origination system ===
Application reference: LA-2026-911942
Application date: 2026-10-09
Product: Small business term loan
Borrower (legal name): Stubbington Tooling LLC
Entity type: limited liability company
Amount requested: $581,000.00
Purpose: Equipment purchase for the workshop
Guarantor 1
  Name: Noor Quillfeather
  Date of birth: 1985-04-26
  Home address: 9851 Dummy Terrace
  City / State / ZIP: Mockburg, PA 00022
  Phone: (717) 555-0154
  Employer: Stubbington Tooling LLC
  Position: Owner and managing member
  Stated annual income (gross): $84,400.00
Guarantor 2
  Name: Hugo Fixtureson
  Date of birth: 1991-01-07
  Home address: 2397 Test Court
  City / State / ZIP: Synthfield, IL 00005
  Phone: (630) 555-0113
  Employer: Stubbington Tooling LLC
  Position: Owner and managing member
  Stated annual income (gross): $99,900.00

Housing: Rent, monthly payment $3,773.72

Liabilities (monthly payments)
Creditor           | Type       | Balance  | Monthly payment
-------------------+------------+----------+----------------
Trialby Store Card | Store card | 1,085.06 | 37.61          

Assets
  Checking and savings: $36,656.35
  Retirement accounts: $79,241.56

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 2 of 8: Permanent resident card scan, 10/10/2026, Customer upload portal ===
PERMANENT RESIDENT CARD
USCIS #: TEST-ID-AD3NG1
Name: Noor Quillfeather
DOB': 04/26/1985
Expires: 01/22/2O34
[image of holder]  [signatur'e]

=== Document 3 of 8: Driver's license scan, 10/12/2026, Mobile app upload ===
STATE OF IL  DRIVER LICENSE
DL NO: TEST-ID-K4N65H
N.ame: Hugo Fixtureson
DOB: 01/07/1991
ADDRESS: 2397 TEST COURT., SYNTHFIELD IL 00005
CLASS: D  SEX: F  HGT: 5-02
Expires: 02/22/202.7
[i`mage of holder]  [signature]

=== Document 4 of 8: Pay stub, October 10, 2026, Customer upload portal ===
Stubbington Tooling LLC
828 Corporate Drive, Mockburg, PA
Employee: Noor Quillfeather    Employee ID: E79027
Pay period: 2026-09-01 - 2026-09-30
Pay date: 2026-09-30    Pay frequency: MONTHLY

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 40.5777 | 7,033.33 | 63,299.97

Deductions              | Current
------------------------+--------
Federal income tax      | 907.60 
Social Security         | 436.07 
Medicare                | 101.98 
State income tax        | 215.92 
Local earned income tax | 109.02 
401(k)                  | 211.00 

Gross pay (current): $7,033.33
Net pay: $5,051.74    Paid by direct deposit
YTD gross: $63,573.89    YTD net: $45,662.40

=== Document 5 of 8: Earnings statement, 2026-10-10, Branch scan ===
Stubbington Tooling LLC
828 Corporate Drive, Mockburg, PA
Employee: Noor Quillfeather    Employee ID: E79027
Pay period: 2026-08-01 - 2026-08-31
Pay date: 2026-08-31    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 40.5777 | 7,033.33 | 56,266.64
Overtime | 4.50   | 60.87   | 273.92   | 273.92   

Deductions              | Current
------------------------+--------
Federal income tax      | 942.95 
Social Security         | 453.05 
Medicare                | 105.96 
State income tax        | 224.33 
Local earned income tax | 113.26 
401(k)                  | 219.22 

Gross pay (current): $7,307.25
Net pay: $5,248.48    Paid by direct deposit
YTD gross: $56,540.56    YTD net: $40,610.66

=== Document 6 of 8: Payslip, 10/10/2026, Branch scan ===
Stubbington Tooling LLC
828 Corporate Drive, Mockburg, PA
Employee: Hugo Fixtureson    Employee ID: E84371
Pay period: 2026-09-01 - 2026-09-30
Pay date: 2026-09-30    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate | Current  | YTD      
---------+--------+------+----------+----------
Regular  | 173.33 |      | 8,325.00 | 74,925.00

Deductions              | Current
------------------------+--------
Federal income tax      | 798.02 
Social Security         | 516.15 
Medicare                | 120.71 
State income tax        | 255.58 
Local earned income tax | 83.25  
401(k)                  | 249.75 

Gross pay (current): $8,325.00
Net pay: $6,301.54    Paid by direct deposit
YTD gross: $74,925.00    YTD net: $56,713.86

=== Document 7 of 8: Bank statement, 10/12/2026, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Noor Quillfeather and Hugo Fixtureson
Checking account ****6644
Statement period: 2026-07-03 to 2026-09-02
Opening balance: $1,913.48

Date       | Description                                            | Debit    | Credit   | Balance  
-----------+--------------------------------------------------------+----------+----------+----------
2026-07-06 | DEBIT CARD PURCHASE CROSSROADS GAS MOCKBURG PA         | 66.71    |          | 1,846.77 
2026-07-09 | PEOPLES ENERGY CO AUTOPAY                              | 225.65   |          | 1,621.12 
2026-07-12 | DEBIT CARD PURCHASE BURGER BARN MOCKBURG PA            | 22.57    |          | 1,598.55 
2026-07-15 | NOVA MOBILE AUTOPAY                                    | 126.94   |          | 1,471.61 
2026-07-15 | DEBIT CARD PURCHASE FAMILY RX #3247 MOCKBURG PA        | 55.33    |          | 1,416.28 
2026-07-18 | DEBIT CARD PURCHASE DAILY GRIND CAFE MOCKBURG PA       | 20.39    |          | 1,395.89 
2026-07-20 | TRIALBY STORE CARD PAYMENT                             | 37.61    |          | 1,358.28 
2026-07-23 | DEBIT CARD PURCHASE FRESHWAY MARKET #3613 MOCKBURG PA  | 47.97    |          | 1,310.31 
2026-07-24 | STREAMFLIX                                             | 15.49    |          | 1,294.82 
2026-07-29 | DEBIT CARD PURCHASE CROSSROADS GAS MOCKBURG PA         | 73.33    |          | 1,221.49 
2026-07-30 | DEBIT CARD PURCHASE CROSSROADS GAS MOCKBURG PA         | 56.05    |          | 1,165.44 
2026-07-31 | DIRECT DEP STUBBINGTON TOOLING LLC                     |          | 5,051.74 | 6,217.18 
2026-07-31 | DIRECT DEP STUBBINGTON TOOLING LLC                     |          | 6,301.54 | 12,518.72
2026-08-03 | RENT PMT DRAFTWELL PROPERTY MAN                        | 3,773.72 |          | 8,745.00 
2026-08-06 | DEBIT CARD PURCHASE BURGER BARN MOCKBURG PA            | 31.54    |          | 8,713.46 
2026-08-09 | ATM WITHDRAWAL                                         | 180.00   |          | 8,533.46 
2026-08-10 | PEOPLES ENERGY CO AUTOPAY                              | 222.35   |          | 8,311.11 
2026-08-14 | ATM WITHDRAWAL                                         | 140.00   |          | 8,171.11 
2026-08-14 | DEBIT CARD PURCHASE DAILY GRIND CAFE MOCKBURG PA       | 43.77    |          | 8,127.34 
2026-08-16 | DEBIT CARD PURCHASE VALLEY LUMBER & SUPPLY MOCKBURG PA | 57.35    |          | 8,069.99 
2026-08-17 | NOVA MOBILE AUTOPAY                                    | 126.94   |          | 7,943.05 
2026-08-18 | TRIALBY STORE CARD PAYMENT                             | 37.61    |          | 7,905.44 
2026-08-18 | DEBIT CARD PURCHASE FRESHWAY MARKET #3613 MOCKBURG PA  | 135.07   |          | 7,770.37 
2026-08-22 | DEBIT CARD PURCHASE BURGER BARN MOCKBURG PA            | 29.95    |          | 7,740.42 
2026-08-24 | STREAMFLIX                                             | 15.49    |          | 7,724.93 
2026-08-24 | DEBIT CARD PURCHASE CROSSROADS GAS MOCKBURG PA         | 73.24    |          | 7,651.69 
2026-08-25 | DEBIT CARD PURCHASE FRESHWAY MARKET #3613 MOCKBURG PA  | 201.93   |          | 7,449.76 
2026-08-27 | TRANSFER TO SAVINGS                                    | 420.00   |          | 7,029.76 
2026-08-30 | DEBIT CARD PURCHASE FRESHWAY MARKET #3613 MOCKBURG PA  | 49.85    |          | 6,979.91 
2026-08-31 | DIRECT DEP STUBBINGTON TOOLING LLC                     |          | 5,248.48 | 12,228.39
2026-08-31 | DIRECT DEP STUBBINGTON TOOLING LLC                     |          | 6,301.54 | 18,529.93
2026-09-01 | RENT PMT DRAFTWELL PROPERTY MAN                        | 3,773.72 |          | 14,756.21
2026-09-01 | DEBIT CARD PURCHASE FRESHWAY MARKET #3613 MOCKBURG PA  | 214.12   |          | 14,542.09
2026-09-01 | DEBIT CARD PURCHASE VALLEY LUMBER & SUPPLY MOCKBURG PA | 137.55   |          | 14,404.54

Closing balance: $14,404.54

=== Document 8 of 8: Ownership certification, 2026-10-14, Secure message attachment ===
CERTIFICATION REGARDING BENEFICIAL OWNERS OF LEGAL ENTITY CUSTOMERS (summary)
Legal name of entity: Stubbington Tooling LLC
Section I: individuals owning 25 percent or more, and Section II: one individual with significant control, as listed by the certifying person.

Name              | Title           | Ownership % | Control person
------------------+-----------------+-------------+---------------
Noor Quillfeather | Managing member | 20%         | Yes           

Certified by: Noor Quillfeather
Date of certification: 2026-10-06
```

Gold: `{"business_name": {"value": "Stubbington Tooling LLC", "source_document": 1}, "loan_amount_requested": {"value": "581000.00", "source_document": 1}, "loan_purpose": {"value": "business", "source_document": 1}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Noor Quillfeather", "source_document": 2}, "date_of_birth": {"value": "1985-04-26", "source_document": 1}, "id_document_type": {"value": "residence_permit", "source_document": 2}, "id_document_number": {"value": "TEST-ID-AD3NG1", "source_document": 2}, "address_line1": {"value": "9851 Dummy Terrace", "source_document": 1}, "city": {"value": "Mockburg", "source_document": 1}, "postcode_or_zip": {"value": "00022", "source_document": 1}, "employer": {"value": "Stubbington Tooling LLC", "source_document": 1}}, {"full_name": {"value": "Hugo Fixtureson", "source_document": 3}, "date_of_birth": {"value": "1991-01-07", "source_document": 1}, "id_document_type": {"value": "drivers_license", "source_document": 3}, "id_document_number": {"value": "TEST-ID-K4N65H", "source_document": 3}, "address_line1": {"value": "2397 Test Court", "source_document": 1}, "city": {"value": "Synthfield", "source_document": 1}, "postcode_or_zip": {"value": "00005", "source_document": 1}, "employer": {"value": "Stubbington Tooling LLC", "source_document": 1}}], "beneficial_owners": [{"name": "Noor Quillfeather", "ownership_percent": "20", "control_person": "yes", "source_document": 8}], "income": [{"applicant": 1, "payer": "Stubbington Tooling LLC", "amount": "84400.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Stubbington Tooling LLC", "amount": "99900.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Stubbington Tooling LLC", "amount": "7033.33", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Stubbington Tooling LLC", "amount": "7307.25", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Stubbington Tooling LLC", "amount": "8325.00", "frequency": "monthly", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-10-09"}, {"source_document": 2, "type": "identity_document", "date": "UNKNOWN"}, {"source_document": 3, "type": "identity_document", "date": "UNKNOWN"}, {"source_document": 4, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-08-31"}, {"source_document": 6, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 7, "type": "bank_statement", "date": "2026-09-02"}, {"source_document": 8, "type": "beneficial_ownership_table", "date": "2026-10-06"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-0740 (kyc_loan, layout cover_first, noise mixed_date_formats, ocr, stale_document)

```text
=== Document 1 of 8: Cover note, December 8, 2026, Email from broker ===
Date: 2026-12-08
To: Underwriting queue
From: Luca Samplefield, loan broker

Please find the full package for Noor Sandboxer and Milo Stubbington attached.
Loan amount requested: $18,500.00.
Both applicants signed the application and will attend closing.
Call me if the file needs more before it goes to credit.

=== Document 2 of 8: Application, 12/03/2026, Loan origination system ===
Application reference: LA-2026-961938
Application date: 2 Dec 2026
Product: Unsecured personal loan
Amount requested: 18,500.00 USD
Purpose: Relocation for a new job
Primary applicant 1
  Name: Noor Sandboxer
  Date of birth: 6 Feb 1970
  Home address: 6021 Example Street
  City / State / ZIP: Mockburg, PA 00028
  Phone: (412) 555-0103
  Employer: Templeby Coffee Roasters LLC
  Position: Operations Manager
  Stated annual income (gross): $82,300.00
Co-applicant 2
  Name: Milo Stubbington
  Date of birth: 8 Oct 1992
  Home address: 6021 Example Street
  City / State / ZIP: Mockburg, PA 00028
  Phone: (412) 555-0146
  Employer: Testwood Coffee Roasters
  Position: Roaster
  Stated annual income (gross): $58,400.00

Housing: Rent, monthly payment $2,889.54

Liabilities (monthly payments)
Creditor             | Type      | Balance   | Monthly payment
---------------------+-----------+-----------+----------------
Notreal Auto Finance | Auto loan | 18,567.92 | 436.47         

Assets
  Checking and savings: $31,343.38
  Retirement accounts: $22,935.08

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 3 of 8: Passport scan, December 7, 2026, Branch scan ===
PASSPORT  Type P  Issuing country: USA (specimen)
'Passport No.: TEST-ID-VXGFQV
Name: NOOR SANDBOXER
DOB: 6 FEB 1970
Issu.ed: 21 MAR 2023    Expires: 21 MAR 2033
[image of holder]  [signaturc]

=== Document 4 of 8: Pay stub, 2026-12-07, Mobile app upload ===
Templeby Coffee Roasters LLC
624 Commerce Way, Mockburg, PA
Employee: Noor Sandboxer    Employee ID: E49258
Pay period: November 8, 2026 - November 14, 2026
Pay date: November 20, 2026    Pay frequency: Weekly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 40.00 | 39.5673 | 1,582.69 | 74,386.43

Deductions              | Current
------------------------+--------
Federal income tax      | 157.35 
Social Security         | 98.13  
Medicare                | 22.95  
State income tax        | 48.59  
Local earned income tax | 15.83  
401(k)                  | 47.48  

Gross pay (current): $1,582.69
Net pay: $1,192.36    Paid by direct deposit
YTD gross: $74,386.43    YTD net: $56,040.92

=== Document 5 of 8: Earnings statement, 12/08/2026, Branch scan ===
Templeby Coffee Roasters LLC
624 Commerce Way, Mockburg, PA
Employee: Noor Sandboxer    Employee ID: E49258
Pay period: 2026-07-19 - 2026-07-25
Pay date: 2026-07-31    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 40.00 | 39.5673 | 1,582.69 | 49,063.39

Deductions              | Current
------------------------+--------
Federal income tax      | 157.35 
Social Security         | 98.13  
Medicare                | 22.95  
State income tax        | 48.59  
Local earned income tax | 15.83  
401(k)                  | 47.48  

Gross pay (current): 1,582.69 USD
Net pay: 1,192.36 USD    Paid by direct deposit
YTD gross: 49,063.39 USD    YTD net: 36,963.16 USD

=== Document 6 of 8: Payslip, 12/07/2026, Branch scan ===
Testwood Coffee Roasters Partners LLC
569 Commerce Way, Mockburg, PA
Employee: Milo Stubbington    Employee |D: E59836
Pay period: October 1, 2026 - October 31, 2026
Pay date: October 30, 2026    Pay frequcncy: Monthly (last business day)

Earnings | Hours  | Rate  | Current  | YTD      
---------+--------+-------+----------+----------
Regular  | 173.33 |       | 4,200.00 | 42,000.00
Overtime | 3.00   | 36.34 | 109.02   | 109.02   

Deductions              | Current
------------------------+--------
Federal income tax      | 449.34 
Social Security         | 267.16 
Medicare                | 62.48  
State income tax        | 132.29 
Loca.l earned income tax | 66.79  
401(k)                  | 215.45 

Gross pay (current): 4,309.02 USD
Net pay: 3,115.51 USD    Paid by direct deposit
YTD gross: 42,109.02 U5D    YTD net: 30,445.72 USD

=== Document 7 of 8: Bank statement, 2026-12-06, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Noor Sandboxer and Milo Stubbington
Checking account ****8106
Statement period: September 24, 2026 to October 23, 2026
Opening balance: $970.76

Date               | Description                                 | Debit    | Credit   | Balance 
-------------------+---------------------------------------------+----------+----------+---------
September 24, 2026 | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 185.55   |          | 785.21  
September 24, 2026 | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 60.89    |          | 724.32  
September 25, 2026 | ACH CREDIT PAYROLL TEMPLEBY COFFEE ROASTERS |          | 1,192.36 | 1,916.68
September 25, 2026 | ATM WITHDRAWAL                              | 20.00    |          | 1,896.68
September 26, 2026 | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 180.19   |          | 1,716.49
September 26, 2026 | POS VALLEY LUMBER & SUPPLY MOCKBURG PA      | 129.99   |          | 1,586.50
September 30, 2026 | ACH CREDIT PAYROLL TESTWOOD COFFEE ROASTERS |          | 3,036.69 | 4,623.19
September 30, 2026 | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 29.67    |          | 4,593.52
October 1, 2026    | RENT PMT FICTOR APARTMENTS                  | 2,889.54 |          | 1,703.98
October 2, 2026    | ACH CREDIT PAYROLL TEMPLEBY COFFEE ROASTERS |          | 1,192.36 | 2,896.34
October 3, 2026    | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 41.09    |          | 2,855.25
October 3, 2026    | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 38.36    |          | 2,816.89
October 5, 2026    | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 27.52    |          | 2,789.37
October 5, 2026    | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 124.71   |          | 2,664.66
October 5, 2026    | POS SUMMIT GAS #0632 MOCKBURG PA            | 41.53    |          | 2,623.13
October 8, 2026    | NOTREAL AUTO FINANCE PAYMENT                | 436.47   |          | 2,186.66
October 8, 2026    | POS BURGER BARN MOCKBURG PA                 | 7.71     |          | 2,178.95
October 9, 2026    | ACH CREDIT PAYROLL TEMPLEBY COFFEE ROASTERS |          | 1,192.36 | 3,371.31
October 9, 2026    | ATM WITHDRAWAL                              | 40.00    |          | 3,331.31
October 11, 2026   | POS VALLEY LUMBER & SUPPLY MOCKBURG PA      | 60.19    |          | 3,271.12
October 13, 2026   | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 116.79   |          | 3,154.33
October 13, 2026   | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 208.71   |          | 2,945.62
October 14, 2026   | POS SUMMIT GAS #0632 MOCKBURG PA            | 66.13    |          | 2,879.49
October 15, 2026   | POS BURGER BARN MOCKBURG PA                 | 20.91    |          | 2,858.58
October 16, 2026   | ACH CREDIT PAYROLL TEMPLEBY COFFEE ROASTERS |          | 1,192.36 | 4,050.94
October 16, 2026   | SKYLINE WIRELESS AUTOPAY                    | 133.19   |          | 3,917.75
October 19, 2026   | CLOUDDRIVE STORAGE                          | 2.99     |          | 3,914.76
October 19, 2026   | TRISTATE ELECTRIC AUTOPAY                   | 197.01   |          | 3,717.75
October 19, 2026   | ATM WITHDRAWAL                              | 120.00   |          | 3,597.75
October 21, 2026   | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 111.89   |          | 3,485.86
October 22, 2026   | POS DAILY GRIND CAFE MOCKBURG PA            | 24.39    |          | 3,461.47
October 22, 2026   | POS GOLDEN WOK MOCKBURG PA                  | 20.68    |          | 3,440.79
October 22, 2026   | POS PRAIRIE FOODS #0861 MOCKBURG PA         | 32.79    |          | 3,408.00
October 22, 2026   | POS SUNNY SIDE CAFE PA                      | 43.47    |          | 3,364.53
October 23, 2026   | ACH CREDIT PAYROLL TEMPLEBY COFFEE ROASTERS |          | 1,192.36 | 4,556.89
October 23, 2026   | ATM WITHDRAWAL                              | 120.00   |          | 4,436.89
October 23, 2026   | POS BURGER BARN MOCKBURG PA                 | 8.49     |          | 4,428.40
October 23, 2026   | POS SUMMIT GAS #0632 MOCKBURG PA            | 58.84    |          | 4,369.56

Closing balance: $4,369.56

=== Document 8 of 8: Employer letter, 2026-12-05, Email from employer ===
Templeby Coffee Roasters LLC
624 Commerce Way, Mockburg, PA
Human Resources | hr@templeby.example.com

2026-12-05

To whom it may concern,

This letter confirms that Noor Sandboxer has been employed by Templeby Coffee Roasters LLC since 2020-03-20 as a full-time Operations Manager. Their current annual base salary is $82,300.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Kit Pseudon
HR Generalist
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "18500.00", "source_document": 1}, "loan_purpose": {"value": "other", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "NOOR SANDBOXER", "source_document": 3}, "date_of_birth": {"value": "1970-02-06", "source_document": 2}, "id_document_type": {"value": "passport", "source_document": 3}, "id_document_number": {"value": "TEST-ID-VXGFQV", "source_document": 3}, "address_line1": {"value": "6021 Example Street", "source_document": 2}, "city": {"value": "Mockburg", "source_document": 2}, "postcode_or_zip": {"value": "00028", "source_document": 2}, "employer": {"value": "Templeby Coffee Roasters LLC", "source_document": 2}}, {"full_name": {"value": "Milo Stubbington", "source_document": 2}, "date_of_birth": {"value": "1992-10-08", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "6021 Example Street", "source_document": 2}, "city": {"value": "Mockburg", "source_document": 2}, "postcode_or_zip": {"value": "00028", "source_document": 2}, "employer": {"value": "Testwood Coffee Roasters", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Templeby Coffee Roasters LLC", "amount": "82300.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Testwood Coffee Roasters", "amount": "58400.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Templeby Coffee Roasters LLC", "amount": "1582.69", "frequency": "weekly", "basis": "gross", "source_document": 4}, {"applicant": 1, "payer": "Templeby Coffee Roasters LLC", "amount": "1582.69", "frequency": "weekly", "basis": "gross", "source_document": 5}, {"applicant": 2, "payer": "Testwood Coffee Roasters Partners LLC", "amount": "4309.02", "frequency": "monthly", "basis": "gross", "source_document": 6}, {"applicant": 1, "payer": "Templeby Coffee Roasters LLC", "amount": "82300.00", "frequency": "annual", "basis": "gross", "source_document": 8}], "documents": [{"source_document": 1, "type": "cover_note", "date": "2026-12-08"}, {"source_document": 2, "type": "application_summary", "date": "2026-12-02"}, {"source_document": 3, "type": "identity_document", "date": "2023-03-21"}, {"source_document": 4, "type": "pay_stub", "date": "2026-11-20"}, {"source_document": 5, "type": "pay_stub", "date": "2026-07-31"}, {"source_document": 6, "type": "pay_stub", "date": "2026-10-30"}, {"source_document": 7, "type": "bank_statement", "date": "2026-10-23"}, {"source_document": 8, "type": "employer_letter", "date": "2026-12-05"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": true}}`

## b-extract-r3train-1246 (submission, layout classic, noise subtotal_rows, valuation_date_mismatch)

```text
=== Document 1 of 5: Broker covering email, 01/29/2026, submissions inbox ===
From: Farah Demoworth <fdemoworth@ridgeway.example.com>
To: submissions@example.com
Date: 01/29/2026
Subject: New business submission - Testwood Hardware Co. - eff 03/01/2026

Hi Ines,

Please find attached our new business submission for Testwood Hardware Co., which operates a chain of hardware and building supply stores from 9 locations, including a central warehouse.

Lines requested: Inland Marine (transit floater); Cyber; GL; Excess Liability
Proposed effective date: 03/01/2026
Requested limit: $250,000.00 any one occurrence.
The commercial auto stays with the incumbent and is not part of this submission.
The property is insured separately; the schedule of values is attached for the premises.

Exposures:
- Cyber: revenue $184,370,000.00; about 150,000 customer records; no cyber incidents in the last five years.
- General liability: annual gross sales $184,370,000.00; 9 premises.
- Inland marine: transit floater for goods in the insured's care, $150,000.00 any one vehicle or trailer; about 600 loads a year.
- Umbrella: over the general liability and auto liability; follow form.

Risk details:
- All staff take phishing training every year.
- Floors are inspected and logged every two hours during opening hours.

Attachments: Schedule of values; General Liability loss run; Inland Marine loss run; Prior coverage summary.
The inland marine loss run is valued as of 10/11/2025; we have asked the carrier for an update.

Thanks,
Farah Demoworth
Ridgeway Insurance Brokers LLC
(808) 555-0181

=== Document 2 of 5: Schedule of values, 01/29/2026, email attachment ===
STATEMENT OF VALUES - Testwood Hardware Co.
Values in USD

Loc # | Street Address                             | Construction            | Occupancy    | Year Built | Stories | Sprinklered | Building    | Contents    | Business Income | Total TIV  
------+--------------------------------------------+-------------------------+--------------+------------+---------+-------------+-------------+-------------+-----------------+------------
1     | 5866 Dummy Terrace, Notrealton, NC 00096   | Non-Combustible         | Retail Store | 1972       | 2       | Partial     | 12,021,000  | $9,930,000  | 1,973,000       | $23,924,000
6     | 6955 Mock Boulevard, Notrealton, NC 00071  | Tilt-up Concrete        | Retail Store | 1994       | 1       |             | $2,586,000  | 2,340,000   | 608,000         | $5,534,000 
8     | 4428 Dummy Terrace, Notrealton, NC 00003   | ISO 3 - Non-Combustible | Retail Store | 1979       | 1       | 100%        | $4,165,000  | 4,717,000   | $964,000        | $9,846,000 
      | Subtotal NC (3 locations)                  |                         |              |            |         |             | $18,772,000 | 16,987,000  | $3,545,000      | $39,304,000
5     | 3678 Mock Boulevard, Sampleton, OH 00064   | Joisted Masonry         | Warehouse    | 1948       | 1       | 100%        | 3,919,000   | $2,938,000  | $211,000        | 7,068,000  
      | Subtotal OH (1 locations)                  |                         |              |            |         |             | $3,919,000  | $2,938,000  | $211,000        | 7,068,000  
3     | 424 Demo Drive, Testville, TX 00064        | Modified Fire Resistive | Retail Store | 1987       | 1       | None        | 6,393,000   | $5,399,000  | $1,024,000      | 12,816,000 
      | Subtotal TX (1 locations)                  |                         |              |            |         |             | 6,393,000   | $5,399,000  | 1,024,000       | 12,816,000 
2     | 4590 Fixture Way, Exampleport, WA 00034    | Joisted Masonry         | Retail Store | 1979       | 2       | 100%        | 11,145,000  | 6,547,000   | $1,507,000      | 19,199,000 
4     | 1500 Test Court, Exampleport, WA 00041     | Metal Building          | Retail Store | 1968       | 1       | Partial     | 1,109,000   | 1,157,000   | $230,000        | 2,496,000  
7     | 5096 Mock Boulevard, Exampleport, WA 00047 | Fire Resistive          | Retail Store | 2005       | 1       | None        | $3,859,000  | 2,063,000   | 1,466,000       | 7,388,000  
9     | 9091 Stub Close, Exampleport, WA 00018     | Metal Building          | Retail Store | 1990       | 1       | None        | 1,756,000   | 1,942,000   | 633,000         | 4,331,000  
      | Subtotal WA (4 locations)                  |                         |              |            |         |             | 17,869,000  | $11,709,000 | 3,836,000       | $33,414,000
      | TOTAL                                      |                         |              |            |         |             | $46,953,000 | $37,033,000 | 8,616,000       | $92,602,000

Business income is 12 months BI/EE.

=== Document 3 of 5: General Liability loss run, 01/08/2026, Placeholder Casualty Insurance Co. ===
Placeholder Casualty Insurance Co.
LOSS RUN REPORT - GENERAL LIABILITY
Named insured: Testwood Hardware Co.
Policy: CGL8445529   Terms: 03/01/2021 to 03/01/2026
Valued as of: 01/08/2026

SUMMARY BY TERM
Term      | Claims | Paid       | Reserve   | Incurred  
----------+--------+------------+-----------+-----------
2021-2022 | 0      | 0.00       | 0.00      | 0.00      
2022-2023 | 1      | 48,810.00  | 0.00      | 48,810.00 
2023-2024 | 0      | 0.00       | 0.00      | 0.00      
2024-2025 | 1      | 129,950.58 | 20,777.92 | 150,728.50
2025-2026 | 1      | 3,358.94   | 0.00      | 3,358.94  

CLAIM DETAIL
Claim No  | Term      | Date of Loss | Description                         | Status | Paid        | Reserve    | Incurred   
----------+-----------+--------------+-------------------------------------+--------+-------------+------------+------------
GL-285970 | 2022-2023 | 01/08/2023   | Customer slipped on ice at entrance | CLOSED | $48,810.00  | $0.00      | $48,810.00 
GL-857622 | 2025-2026 | 12/29/2025   | Patron tripped over floor display   | CLOSED | $3,358.94   | $0.00      | $3,358.94  
GL-962441 | 2024-2025 | 03/13/2024   | Fall on stairs - handrail loose     | REOPEN | $129,950.58 | $20,777.92 | $150,728.50

Claims: 3   Total paid: 182,119.52   Total reserve: 20,777.92

=== Document 4 of 5: Inland Marine loss run, 10/11/2025, Testbridge Specialty Insurance ===
Testbridge Specialty Insurance
LOSS RUN REPORT - INLAND MARINE
Named insured: Testwood Hardware Co.
Policy: IM7207735   Terms: 03/01/2021 to 03/01/2026
Valued as of: 10/11/2025

SUMMARY BY TERM
Term      | Claims | Paid      | Reserve  | Incurred 
----------+--------+-----------+----------+----------
2021-2022 | 0      | 0.00      | 0.00     | 0.00     
2022-2023 | 1      | 1,406.00  | 0.00     | 1,406.00 
2023-2024 | 1      | 3,299.00  | 2,360.00 | 5,659.00 
2024-2025 | 3      | 17,048.78 | 6,907.48 | 23,956.26
2025-2026 | 0      | 0.00      | 0.00     | 0.00     

CLAIM DETAIL
Claim No | Term      | Date of Loss | Description                                | Status   | Paid       | Reserve   | Incurred  
---------+-----------+--------------+--------------------------------------------+----------+------------+-----------+-----------
IM360951 | 2024-2025 | 02/28/2025   | Tools stolen from work truck               | Open     | $2,119.78  | $1,649.48 | $3,769.26 
IM414041 | 2023-2024 | 10/05/2023   | Rain got into open trailer at delivery     | Reopened | $3,299.00  | $2,360.00 | $5,659.00 
IM479171 | 2022-2023 | 11/11/2022   | Laser level stolen from service truck      | Closed   | $1,406.00  | $0.00     | $1,406.00 
IM488948 | 2024-2025 | 10/06/2024   | Goods wet from trailer roof leak           | Open     | $991.00    | $5,258.00 | $6,249.00 
IM858987 | 2024-2025 | 12/16/2024   | Pallets short on delivery, theft suspected | Closed   | $13,938.00 | $0.00     | $13,938.00

Claims: 5   Total paid: 21,753.78   Total reserve: 9,267.48

=== Document 5 of 5: Prior coverage summary, 01/29/2026, broker ===
Line              | Carrier                            | Expiring term from | Limit                   | Premium    
------------------+------------------------------------+--------------------+-------------------------+------------
Commercial Auto   | Sample Indemnity Company           | 03/01/2025         | $1,000,000 CSL          | $21,900.00 
Cyber             | Testbridge Specialty Insurance     | 03/01/2025         | $1,000,000              | $7,000.00  
General Liability | Placeholder Casualty Insurance Co. | 03/01/2025         | $1,000,000 / $2,000,000 | $671,700.00
Inland Marine     | Testbridge Specialty Insurance     | 03/01/2025         | $150,000.00             | $4,900.00  
Umbrella          | Mockingbird Assurance Co.          | 03/01/2025         | $5,000,000              | $30,100.00
```

Gold: `{"insured_name": {"value": "Testwood Hardware Co.", "source_document": 1}, "broker_name": {"value": "Ridgeway Insurance Brokers LLC", "source_document": 1}, "effective_date": {"value": "2026-03-01", "source_document": 1}, "line_of_business": {"value": "Inland Marine (transit floater); Cyber; GL; Excess Liability", "source_document": 1}, "requested_limit": {"value": "250000.00", "source_document": 1}, "locations": [{"location_number": "1", "address": "5866 Dummy Terrace, Notrealton, NC 00096", "construction": "Non-Combustible", "occupancy": "Retail Store", "year_built": "1972", "stories": "2", "sprinklered": "partial", "building_value": "12021000.00", "contents_value": "9930000.00", "business_income_value": "1973000.00", "source_document": 2}, {"location_number": "6", "address": "6955 Mock Boulevard, Notrealton, NC 00071", "construction": "Tilt-up Concrete", "occupancy": "Retail Store", "year_built": "1994", "stories": "1", "sprinklered": "UNKNOWN", "building_value": "2586000.00", "contents_value": "2340000.00", "business_income_value": "608000.00", "source_document": 2}, {"location_number": "8", "address": "4428 Dummy Terrace, Notrealton, NC 00003", "construction": "ISO 3 - Non-Combustible", "occupancy": "Retail Store", "year_built": "1979", "stories": "1", "sprinklered": "yes", "building_value": "4165000.00", "contents_value": "4717000.00", "business_income_value": "964000.00", "source_document": 2}, {"location_number": "5", "address": "3678 Mock Boulevard, Sampleton, OH 00064", "construction": "Joisted Masonry", "occupancy": "Warehouse", "year_built": "1948", "stories": "1", "sprinklered": "yes", "building_value": "3919000.00", "contents_value": "2938000.00", "business_income_value": "211000.00", "source_document": 2}, {"location_number": "3", "address": "424 Demo Drive, Testville, TX 00064", "construction": "Modified Fire Resistive", "occupancy": "Retail Store", "year_built": "1987", "stories": "1", "sprinklered": "no", "building_value": "6393000.00", "contents_value": "5399000.00", "business_income_value": "1024000.00", "source_document": 2}, {"location_number": "2", "address": "4590 Fixture Way, Exampleport, WA 00034", "construction": "Joisted Masonry", "occupancy": "Retail Store", "year_built": "1979", "stories": "2", "sprinklered": "yes", "building_value": "11145000.00", "contents_value": "6547000.00", "business_income_value": "1507000.00", "source_document": 2}, {"location_number": "4", "address": "1500 Test Court, Exampleport, WA 00041", "construction": "Metal Building", "occupancy": "Retail Store", "year_built": "1968", "stories": "1", "sprinklered": "partial", "building_value": "1109000.00", "contents_value": "1157000.00", "business_income_value": "230000.00", "source_document": 2}, {"location_number": "7", "address": "5096 Mock Boulevard, Exampleport, WA 00047", "construction": "Fire Resistive", "occupancy": "Retail Store", "year_built": "2005", "stories": "1", "sprinklered": "no", "building_value": "3859000.00", "contents_value": "2063000.00", "business_income_value": "1466000.00", "source_document": 2}, {"location_number": "9", "address": "9091 Stub Close, Exampleport, WA 00018", "construction": "Metal Building", "occupancy": "Retail Store", "year_built": "1990", "stories": "1", "sprinklered": "no", "building_value": "1756000.00", "contents_value": "1942000.00", "business_income_value": "633000.00", "source_document": 2}], "losses": [{"date_of_loss": "2022-11-11", "cause": "Laser level stolen from service truck", "paid": "1406.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-10-11", "source_document": 4}, {"date_of_loss": "2023-01-08", "cause": "Customer slipped on ice at entrance", "paid": "48810.00", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-08", "source_document": 3}, {"date_of_loss": "2023-10-05", "cause": "Rain got into open trailer at delivery", "paid": "3299.00", "reserved": "2360.00", "status": "reopened", "valuation_date": "2025-10-11", "source_document": 4}, {"date_of_loss": "2024-03-13", "cause": "Fall on stairs - handrail loose", "paid": "129950.58", "reserved": "20777.92", "status": "reopened", "valuation_date": "2026-01-08", "source_document": 3}, {"date_of_loss": "2024-10-06", "cause": "Goods wet from trailer roof leak", "paid": "991.00", "reserved": "5258.00", "status": "open", "valuation_date": "2025-10-11", "source_document": 4}, {"date_of_loss": "2024-12-16", "cause": "Pallets short on delivery, theft suspected", "paid": "13938.00", "reserved": "0.00", "status": "closed", "valuation_date": "2025-10-11", "source_document": 4}, {"date_of_loss": "2025-02-28", "cause": "Tools stolen from work truck", "paid": "2119.78", "reserved": "1649.48", "status": "open", "valuation_date": "2025-10-11", "source_document": 4}, {"date_of_loss": "2025-12-29", "cause": "Patron tripped over floor display", "paid": "3358.94", "reserved": "0.00", "status": "closed", "valuation_date": "2026-01-08", "source_document": 3}], "totals": {"location_count": "9", "total_building": "46953000.00", "total_contents": "37033000.00", "total_business_income": "8616000.00", "total_insured_value": "92602000.00", "loss_count": "8", "total_paid": "203873.30", "total_reserved": "30045.40", "total_incurred": "233918.70"}, "consistency": []}`

## b-extract-r3train-0172 (kyc_loan, layout upload_order, noise mixed_date_formats, ocr)

```text
=== Document 1 of 6: Pay stub, June 11, 2026, Branch scan ===
Draftwell Logistics Group
105 Main Street, Stubbsville, GA
Employee: Elio Mockford    Employee ID: E42979
Pay period: 1 May 2026 - 31 May 2026
Pay date: 29 May 2026    Pay frequency: MONTHLY

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 48.6067 | 8,425.00 | 42,125.00

Deductions         | Current
-------------------+--------
Federal income tax | 674.67 
Social Security    | 522.35 
Medicare           | 122.16 
State income tax   | 372.24 
401(k)             | 252.75 

Gross pay (current): $8,425.00
Net pay: $6,480.83    Paid by direct deposit
YTD gross: $42,125.00    YTD net: $32,404.15

=== Document 2 of 6: Bank statement, June 11, 2026, Loan origination system ===
Example Community Bank (specimen)
Account holder(s): Elio Mockford and Noor Synthby
Checking account ****5914
Statement period: 5 Apr 2026 to 4 May 2026
Opening balance: $2,625.58

Date        | Description                                 | Debit    | Credit   | Balance  
------------+---------------------------------------------+----------+----------+----------
7 Apr 2026  | POS PRAIRIE FOODS #2527 STUBBSVILLE GA      | 208.85   |          | 2,416.73 
8 Apr 2026  | POS GOLDEN WOK STUBBSVILLE GA               | 21.15    |          | 2,395.58 
9 Apr 2026  | NOTREAL CREDIT UNION PAYMENT                | 127.46   |          | 2,268.12 
10 Apr 2026 | STUBBINGTON STORE CARD PAYMENT              | 25.00    |          | 2,243.12 
13 Apr 2026 | SAMPLEFIELD BANK PAYMENT                    | 136.06   |          | 2,107.06 
14 Apr 2026 | PLACEHOLT STORE CARD PAYMENT                | 25.00    |          | 2,082.06 
15 Apr 2026 | ACH CREDIT PAYROLL SPECIMEN PRINT WORKS CO. |          | 1,660.06 | 3,742.12 
16 Apr 2026 | NOTREAL CREDIT UNION PAYMENT                | 194.84   |          | 3,547.28 
17 Apr 2026 | CONSOLIDATED POWER AUTOPAY                  | 206.95   |          | 3,340.33 
20 Apr 2026 | CLEARWAVE MOBILE AUTOPAY                    | 117.12   |          | 3,223.21 
20 Apr 2026 | POS PRAIRIE FOODS #2527 STUBBSVILLE GA      | 88.78    |          | 3,134.43 
22 Apr 2026 | POS GOLDEN WOK STUBBSVILLE GA               | 27.60    |          | 3,106.83 
23 Apr 2026 | POS PRAIRIE FOODS #2527 STUBBSVILLE GA      | 141.41   |          | 2,965.42 
24 Apr 2026 | ATM WITHDRAWAL                              | 40.00    |          | 2,925.42 
25 Apr 2026 | POS LUCKY NOODLE STUBBSVILLE GA             | 9.37     |          | 2,916.05 
25 Apr 2026 | POS PRAIRIE FOODS #2527 STUBBSVILLE GA      | 162.22   |          | 2,753.83 
27 Apr 2026 | CLOUDDRIVE STORAGE                          | 2.99     |          | 2,750.84 
28 Apr 2026 | POS QUIKFILL STUBBSVILLE GA                 | 59.00    |          | 2,691.84 
30 Apr 2026 | ACH CREDIT PAYROLL SPECIMEN PRINT WORKS CO. |          | 1,660.06 | 4,351.90 
30 Apr 2026 | PAYROLL DEP DRAFTWELL LOGISTICS GROU        |          | 6,480.83 | 10,832.73
1 May 2026  | RENT PMT FAKENHAM-LOWE REALTY               | 3,283.94 |          | 7,548.79 
1 May 2026  | POS QUIKFILL STUBBSVILLE GA                 | 44.03    |          | 7,504.76 
3 May 2026  | POS MAIN ST PHARMACY STUBBSVILLE GA         | 40.81    |          | 7,463.95 
4 May 2026  | POS PRAIRIE FOODS #2527 STUBBSVILLE GA      | 35.36    |          | 7,428.59 

Closing balance: $7,428.59

=== Document 3 of 6: Application summary, June 11, 2026, Loan origination system ===
Application reference: LA-2026-391495
Application date: 06/10/2026
Product: Unsecured personal loan
Amount requested: $15,500.00
Purpose: Relocation for a new job
Primary applicant 1
  Name: Elio Mockford
  Date of birth: 08/14/1963
  Home address: 1292 Synthetic Road
  City / State / ZIP: Stubbsville, GA 00045
  Phone: (770) 555-0109
  Employer: Draftwell Logistics Group
  Position: Operations Manager
  Stated annual income (gross): $101,100.00
Co-applicant 2
  Name: Noor Synthby
  Date of birth: 11/27/1960
  Home address: 3993 Fixture Way
  City / State / ZIP: Placeholder Springs, CO 00048
  Phone: (970) 555-0155
  Employer: Specimen Print Works
  Position: Press Operator
  Stated annual income (gross): $53,300.00

Housing: Rent, monthly payment $3,283.94

Liabilities (monthly payments)
Creditor               | Type           | Balance  | Monthly payment
-----------------------+----------------+----------+----------------
Stubbington Store Card | Store card     | 328.53   | 25.00          
Samplefield Bank       | Line of credit | 5,904.00 | 136.06         
Placeholt Store Card   | Store card     | 772.63   | 25.00          
Notreal Credit Union   | Personal loan  | 5,166.41 | 194.84         
Notreal Credit Union   | Personal loan  | 4,910.85 | 127.46         

Assets
  Checking and savings: $30,662.68
  Retirement accounts: $128,851.47

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 4 of 6: Earnings statement, June 16, 2026, Secure message attachment ===
[scanned copy]
Draftwell Logistics Group
105 Main Street, Stubbsville, GA
Employee: Elio Mockford    Employee ID: E42979
Pay period: 04/01/2026 - 04/30/2026
Pay date: 04/30/2026    Pay frequency: Monthly

Earnings | Hours  | Rate    |  Current  | YTD      
---------+--------+-----'----+----------+----------
Regular  | 173.33 | 48.6067 | 8,425.00 | 33,700.00

Deductions         | Current
-------------------+--------
Federal income tax | 674.67 
Social Security    | 522.35 
Medicare           | 122.16 
State income tax   | 372.24 
401(k)             | 252.75 

Gross pay (current): 8,425.00 USD
Net pay: 6,480.83 USD    Paid by direct deposit
YTD .gross: 33,700.00 USD    YTD net: 25,923.32 USD

=== Document 5 of 6: Driver's license scan, 06/15/2026, Branch scan ===
STATE OF GA  DRIVER LICENSE
DL NO: TEST-ID-NNR9SN
Name: Elio Ann Mockford
DOB: 08/14/1963
ADDRESS: 1292 SYNTHETIC ROAD, STUBBS`VILLE GA 00045
CLASS: C  SEX: X  HGT: 5-08
Issued: 09/16/2020    Expires: 09/1.6/2028
[image of holder]  [signat`ure]

=== Document 6 of 6: Payslip, June 10, 2026, Secure message attachment ===
Specimen Print Works Co.
925 Main Street, Placeholder Springs, CO
Employee: Noor Synthby    Employee ID: E83654
Pay period: 16 May 2026 - 31 May 2026
Pay date: 29 May 2026    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 25.6240 | 2,220.83 | 22,208.30
Overtime | 8.25  | 38.43   | 317.05   | 317.05   

Deductions         | Current
-------------------+--------
Federal income tax | 213.71 
Social Security    | 157.35 
Medicare           | 36.80  
State income tax   | 106.08 
401(k)             | 126.89 

Gross pay (current): $2,537.88
Net pay: $1,897.05    Paid by direct deposit
YTD gross: $22,525.35    YTD net: $16,837.59
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "15500.00", "source_document": 3}, "loan_purpose": {"value": "other", "source_document": 3}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Elio Ann Mockford", "source_document": 5}, "date_of_birth": {"value": "1963-08-14", "source_document": 3}, "id_document_type": {"value": "drivers_license", "source_document": 5}, "id_document_number": {"value": "TEST-ID-NNR9SN", "source_document": 5}, "address_line1": {"value": "1292 Synthetic Road", "source_document": 3}, "city": {"value": "Stubbsville", "source_document": 3}, "postcode_or_zip": {"value": "00045", "source_document": 3}, "employer": {"value": "Draftwell Logistics Group", "source_document": 3}}, {"full_name": {"value": "Noor Synthby", "source_document": 3}, "date_of_birth": {"value": "1960-11-27", "source_document": 3}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "3993 Fixture Way", "source_document": 3}, "city": {"value": "Placeholder Springs", "source_document": 3}, "postcode_or_zip": {"value": "00048", "source_document": 3}, "employer": {"value": "Specimen Print Works", "source_document": 3}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Draftwell Logistics Group", "amount": "8425.00", "frequency": "monthly", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Draftwell Logistics Group", "amount": "101100.00", "frequency": "annual", "basis": "gross", "source_document": 3}, {"applicant": 2, "payer": "Specimen Print Works", "amount": "53300.00", "frequency": "annual", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Draftwell Logistics Group", "amount": "8425.00", "frequency": "monthly", "basis": "gross", "source_document": 4}, {"applicant": 2, "payer": "Specimen Print Works Co.", "amount": "2537.88", "frequency": "semi_monthly", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "pay_stub", "date": "2026-05-29"}, {"source_document": 2, "type": "bank_statement", "date": "2026-05-04"}, {"source_document": 3, "type": "application_summary", "date": "2026-06-10"}, {"source_document": 4, "type": "pay_stub", "date": "2026-04-30"}, {"source_document": 5, "type": "identity_document", "date": "2020-09-16"}, {"source_document": 6, "type": "pay_stub", "date": "2026-05-29"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": true}}`

## b-extract-r3train-1658 (fnol, layout fax, noise mixed_date_formats, ocr)

```text
=== Document 1 of 4: Faxed loss notice, 02/21/2026, Fax inbound ===
FAX FROM (303) 555-0168  02/21/2026  PAGE' 1 OF 3
PROPERTY LOSS NOTICE
POLICY NUMBER: HO-7533777
NAME OF INSURED: Arlo Ashgrove-Test
DATE OF LOSS: 2026-02-17
TIME OF LOSS: 5:30pm
LOCATION OF LOSS: 8865 Specimen Place, Placeholder Springs, CO 00054
DESCRIPTION OF LOSS: too much snow on the flat roof and it sagged
INJURIES: Nobody was hurt
POLICE / FIRE DEPT. REPORT NO.: 
ESTIMATED AMOUNT: 
INSURED PHONE (BE'ST): (303) 555-0191
REPORTED BY: Agent on b'ehalf of insured
REMARKS: The insured was in the next room and heard the noise. The insured would like someone t'o look at it before any repairs start. The insured does not know yet how much of the contents is damaged. Dwelling: single-family home, built 1987, owner-occupied. Mortgage company listed on the policy: Testwood Home Lending.

=== Document 2 of 4: Claim acknowledgement, 02/22/2026, Claims system ===
Dear Arlo Ashgrove-Test,

Re: your claim

Claim number   | C265482165
Policy         | HO-7533777
Reported on    | February 21, 2026
Your adjuster  | Dee Mockridge
Direct line    | (303) 555-0101

We have received your report and your adjuster will be in touch within one to two business days. Please quote your claim number whenever you contact us.

While you wait, please keep receipts for emergency repairs, hotel and meal receipts if you cannot stay at home and a list of damaged items with their age and where you bought them, and take photos before anything is repaired or thrown away. If you need to move out while repairs are done, call your adjuster first.

Nothing in this letter waives any of the terms or conditions of your policy. Any person who knowingly and with intent to defraud files a claim containing false information may be committing a crime.

Customer Claims Center

=== Document 3 of 4: Contractor estimate, 02/23/2026, Uploaded by insured ===
Fictor Roofing and Restoration
Phone (303) 555-0127
Estimate for: Arlo Ashgrove-Test

Item                                    | Qty | Unit price | Amount (USD)
----------------------------------------+-----+------------+-------------
Roof repair, shingles and flashing (SQ) | 6   | 653.98     | 3,923.88    
Ceiling drywall replace (SF)            | 207 | 3.87       | 801.09      
Paint ceiling (SF)                      | 217 | 1.29       | 279.93      
Subtotal                                |     |            | 5,004.90    

TOTAL ESTIMATE: $5,004.90
Valid for 30 days. Hidden damage may change the total.

=== Document 4 of 4: Photo index, February 24, 2026, Claims document system ===
Photo index for claim C265482165
Uploaded by: insured via mobile app
Times are when each photo was taken.
#  | File         | Taken            | Caption           
---+--------------+------------------+-------------------
1  | IMG_4930.jpg | 02/17/2026 21:08 | Close-up of damage
2  | IMG_8519.jpg | 02/17/2026 21:51 | Close-up of damage
3  | IMG_7250.jpg | 02/18/2026 12:08 | Close-up of damage
4  | IMG_8104.jpg | 02/18/2026 15:05 | Back yard         
5  | IMG_7218.jpg | 02/18/2026 16:40 | Roof              
6  | IMG_7384.jpg | 02/18/2026 20:42 | Close-up of damage
7  | IMG_6176.jpg | 02/19/2026 16:20 | Exterior front    
8  | IMG_3835.jpg | 02/20/2026 12:11 | Back yard         
9  | IMG_2451.jpg | 02/20/2026 15:12 | Damaged items     
10 | IMG_6047.jpg | 02/22/2026 09:04 | Wider view        
11 | IMG_8144.jpg | 02/22/2026 09:59 | Back yard         
12 | IMG_8240.jpg | 02/22/2026 11:12 | Exterior front    
13 | IMG_3560.jpg | 02/23/2026 10:33 | Damaged items     
14 | IMG_5741.jpg | 02/23/2026 16:05 | Exterior front    
15 | IMG_3714.jpg | 02/23/2026 19:06 | Close-up of damage
16 | IMG_1620.jpg | 02/23/2026 19:17 | Close-up of damage
17 | IMG_1558.jpg | 02/24/2026 08:33 | Back yard         
18 | IMG_1476.jpg | 02/24/2026 10:14 | Wider view        
19 | IMG_8205.jpg | 02/24/2026 11:18 | Roof              
20 | IMG_6216.jpg | 02/24/2026 16:42 | Exterior front    
21 | IMG_4128.jpg | 02/24/2026 18:46 | Wider view        
22 | IMG_2494.jpg | 02/24/2026 19:29 | Damaged items     
23 | IMG_3740.jpg | 02/24/2026 19:49 | Wider view
```

Gold: `{"policy_number": {"value": "HO-7533777", "source_document": 1}, "claim_number": {"value": "C265482165", "source_document": 2}, "insured_name": {"value": "Arlo Ashgrove-Test", "source_document": 1}, "date_of_loss": {"value": "2026-02-17", "source_document": 1}, "time_of_loss": {"value": "17:30", "source_document": 1}, "loss_location": {"value": "8865 Specimen Place, Placeholder Springs, CO 00054", "source_document": 1}, "loss_description": {"value": "too much snow on the flat roof and it sagged", "source_document": 1}, "police_report_number": {"value": "UNKNOWN", "source_document": null}, "injuries": {"value": "no", "source_document": 1}, "estimated_amount": {"value": "5004.90", "source_document": 3}, "contact_phone": {"value": "(303) 555-0191", "source_document": 1}, "consistency": []}`

## b-extract-r3train-1705 (kyc_loan, layout upload_order, noise duplicate_attachment, mixed_date_formats, ocr)

```text
=== Document 1 of 8: Payslip, 06/15/2026, Secure message attachment ===
Samplefield Bakery Co.
268 Industrial Parkway, Notrealton, NC
Employee: Femi Draftwell    Employee ID: E22682
Pay period: May 3, 2O26 - May 9, 2026
Pay date: May 15, 2026    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current | YTD      
---------+-------+---------+---------+----------
Regular  | 40.00 | 21.0577 | 842.31  | 16,846.20

Deductions         | Current
-------------------+--------
Federal income tax | 86.01  
Social Security    | 52.22  
Medicare           | 12.21  
State income tax   | 21.81  
401(k)             | 50.54  

Gross pay (current): $842.31
Net pay: $619.52    Paid by direct deposit
YTD gross: $16,846.20    YTD net: $12,390.40

=== Document 2 of 8: Loan application summary, 06/11/2026, Loan origination system ===
Application reference: LA-2026-954812
Application date: 06/09/2026
Product: Unsecured personal loan
Amount requested: $17,400.00
Purpose: Funeral expenses
Primary applicant 1
  Name: Femi Draftwell
  Date of birth: 10/04/1958
  Home address: 7650 Synthetic Road
  City / State / ZIP: Notrealton, NC 00038
  Phone: (704) 555-0105
  Employer: Samplefield Bakery
  Position: Production Baker
  Stated annual income (gross): $43,800.00
Co-applicant 2
  Name: Vik Testwood
  Date of birth: 09/18/1977
  Home address: 7650 Synthetic Road
  City / State / ZIP: Notrealton, NC 00038
  Phone: (919) 555-0109
  Employer: Stubbington Landscaping Holdings Inc.
  Position: Crew Lead
  Stated annual income (gross): $52,600.00

Housing: Rent, monthly payment $1,345.47

Liabilities (monthly payments)
Creditor                        | Type         | Balance   | Monthly payment
--------------------------------+--------------+-----------+----------------
Mockford Student Loan Servicing | Student loan | 48,658.76 | 407.14         
Placeholt Store Card            | Store card   | 628.75    | 25.00          

Assets
  Checking and savings: $1,621.55
  Retirement accounts: $85,181.50

Declarations: applicant(s) certify the information above is true and complete.
Wet signature on file.

=== Document 3 of 8: Earnings statement, 2026-06-09, Branch scan ===
Stubbington Landscaping Holdings Inc.
590 Corporate Drive, Notrealton, NC
Employee: Vik Testwood    Employee ID: E15262
Pay period: 2026-05-01 - 2026-05-15
Pay date: 2026-05-15    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 25.2875 | 2,191.67 | 19,725.03
Overtime | 5.75  | 37.94   | 218.16   | 218.16   

Ded`uctions         | Current
-------------------+--------
Federal income  tax | 329.44 
Social Security    | 149.41 
Medicare           | 34.94  
State income tax   | 69.19  
401(k)             | 144.59 

Gross pay (current): 2,409.83 USD
Net pay: 1,682.26 USD    Paid by direct deposit
YTD gross: 19,943.19 USD    YTD net: 13,937.38 USD

=== Document 4 of 8: Earnings statement, June 10, 2026, Secure message attachment ===
Stubbington Landscaping Holdings Inc.
590 Corporate Drive, Notrealton, NC
Employee: Vik Testwood    Employee ID: E15262
Pay period: 2026-05-01 - 2026-05-15
Pay date: 2026-05-15    Pay frequency: Semi-monthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 25.2875 | 2,191.67 | 19,725.03
Overtime | 5.75  | 37.94   | 218.16   | 218.16   

Ded`uctions         | Current
-------------------+--------
Federal income  tax | 329.44 
Social Security    | 149.41 
Medicare           | 34.94  
State income tax   | 69.19  
401(k)             | 144.59 

Gross pay (current): 2,409.83 USD
Net pay: 1,682.26 USD    Paid by direct deposit
YTD gross: 19,943.19 USD    YTD net: 13,937.38 USD

=== Document 5 of 8: Payslip, 2026-06-09, Secure message attachment ===
Samplefield Bakery Co.
268 Industrial Parkway, Notrealton, NC
Employee: Femi Draftwell    Employee ID: E22682
Pay period: 05/10/20.26 - 05/16/2026
Pay date:  05/22/2026    Pay frequency: Weekly (52)

Earnings | Hours | Rate    | Current |  YTD      
---------+-------+---------+---------+----------
Regular  | 40.00 | 21.0577 | 842.31  | 17,688.51

Deductions         | Current
-------------------+--------
Federal income tax | 86.01  
Social Security    | 52.22  
Medicare           | 12.21  
State income tax    | 21.81  
401(k)              | 50.54  

Gross pay (current): 842.31 USD
Net pay: 619.52 USD    Paid by direct deposit
YTD gross: 17,688.51 USD    YTD net: 13,009.92 USD

=== Document 6 of 8: Letter, 2026-06-11, Email from employer ===
Samplefield Bakery Co.
268 Industrial Parkway, Notrealton, NC
Human Resources | hr@samplefield.example.com

11 Jun 2026

To whom it may concern,

This letter confirms that Femi Draftwell has been employed by Samplefield Bakery Co. since 24 Nov 2024 as a full-time Production Baker. Current base salary (annual): $43,800.00. Bonus and overtime are not guaranteed and are not included in this figure.

Please contact the HR office with any further questions.

Sincerely,
Gale Ashgrove-Test
HR Generalist

=== Document 7 of 8: Bank statement extract, June 12, 2026, Mobile app upload ===
Example Community Bank (specimen)
Account holder(s): Femi Draftwell and Vik Testwood
Checking account ****8417
Statement period: March 17, 2026 to May 16, 2026
Opening balance: $550.28

Date           | Description                               | Debit    | Credit   | Balance 
---------------+-------------------------------------------+----------+----------+---------
March 18, 2026 | PLACEHOLT STORE CARD PAYMENT              | 25.00    |          | 525.28  
March 18, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 195.93   |          | 329.35  
March 19, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 65.89    |          | 263.46  
March 20, 2026 | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 882.98  
March 22, 2026 | ATM WITHDRAWAL                            | 160.00   |          | 722.98  
March 22, 2026 | POS GOLDEN WOK NOTREALTON NC              | 41.41    |          | 681.57  
March 22, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 103.13   |          | 578.44  
March 23, 2026 | POS ROADRUNNER FUEL #3037 NOTREALTON NC   | 63.60    |          | 514.84  
March 24, 2026 | NOVA MOBILE AUTOPAY                       | 79.21    |          | 435.63  
March 25, 2026 | POS BURGER BARN NOTREALTON NC             | 31.34    |          | 404.29  
March 25, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 123.40   |          | 280.89  
March 27, 2026 | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 900.41  
March 28, 2026 | POS DAILY GRIND CAFE NOTREALTON NC        | 29.21    |          | 871.20  
March 28, 2026 | POS PIONEER PETROLEUM #0290 NC            | 71.98    |          | 799.22  
March 29, 2026 | POS ROADRUNNER FUEL #3037 NOTREALTON NC   | 56.44    |          | 742.78  
March 30, 2026 | POS DAILY GRIND CAFE NOTREALTON NC        | 33.81    |          | 708.97  
March 31, 2026 | PAYROLL DEP STUBBINGTON LANDSCAPING       |          | 1,531.89 | 2,240.86
March 31, 2026 | POS TOOLBOX HARDWARE NOTREALTON NC        | 152.72   |          | 2,088.14
April 1, 2026  | CLOUDDRIVE STORAGE                        | 2.99     |          | 2,085.15
April 1, 2026  | RENT PMT QUILLFEATHER REALTY              | 1,345.47 |          | 739.68  
April 1, 2026  | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 219.86   |          | 519.82  
April 3, 2026  | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 1,139.34
April 4, 2026  | POS WELLCARE PHARMACY #2612 NOTREALTON NC | 34.02    |          | 1,105.32
April 6, 2026  | ATM WITHDRAWAL                            | 200.00   |          | 905.32  
April 7, 2026  | ATM WITHDRAWAL                            | 80.00    |          | 825.32  
April 8, 2026  | POS BURGER BARN NOTREALTON NC             | 37.20    |          | 788.12  
April 10, 2026 | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 1,407.64
April 12, 2026 | POS GOLDEN WOK NOTREALTON NC              | 43.87    |          | 1,363.77
April 13, 2026 | COUNTY ELECTRIC COOP AUTOPAY              | 180.89   |          | 1,182.88
April 13, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 176.31   |          | 1,006.57
April 13, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 154.25   |          | 852.32  
April 15, 2026 | PAYROLL DEP STUBBINGTON LANDSCAPING       |          | 1,531.89 | 2,384.21
April 15, 2026 | MOCKFORD STUDENT LOAN SERV PAYMENT        | 407.14   |          | 1,977.07
April 15, 2026 | ATM WITHDRAWAL                            | 140.00   |          | 1,837.07
April 17, 2026 | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 2,456.59
April 19, 2026 | POS PIONEER PETROLEUM #0290 NC            | 70.80    |          | 2,385.79
April 20, 2026 | PLACEHOLT STORE CARD PAYMENT              | 25.00    |          | 2,360.79
April 20, 2026 | POS BURGER BARN NOTREALTON NC             | 35.58    |          | 2,325.21
April 24, 2026 | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 2,944.73
April 24, 2026 | NOVA MOBILE AUTOPAY                       | 79.21    |          | 2,865.52
April 25, 2026 | POS TOOLBOX HARDWARE NOTREALTON NC        | 77.16    |          | 2,788.36
April 27, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 128.41   |          | 2,659.95
April 30, 2026 | PAYROLL DEP STUBBINGTON LANDSCAPING       |          | 1,531.89 | 4,191.84
April 30, 2026 | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 92.51    |          | 4,099.33
May 1, 2026    | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 4,718.85
May 1, 2026    | CLOUDDRIVE STORAGE                        | 2.99     |          | 4,715.86
May 1, 2026    | RENT PMT QUILLFEATHER REALTY              | 1,345.47 |          | 3,370.39
May 1, 2026    | POS BURGER BARN NOTREALTON NC             | 37.19    |          | 3,333.20
May 1, 2026    | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 133.95   |          | 3,199.25
May 2, 2026    | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 147.64   |          | 3,051.61
May 3, 2026    | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 125.50   |          | 2,926.11
May 4, 2026    | ATM WITHDRAWAL                            | 120.00   |          | 2,806.11
May 4, 2026    | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 162.74   |          | 2,643.37
May 5, 2026    | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 98.09    |          | 2,545.28
May 7, 2026    | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 84.11    |          | 2,461.17
May 8, 2026    | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 3,080.69
May 9, 2026    | POS PIONEER PETROLEUM #0290 NC            | 64.95    |          | 3,015.74
May 9, 2026    | POS ROADRUNNER FUEL #3037 NOTREALTON NC   | 56.23    |          | 2,959.51
May 12, 2026   | COUNTY ELECTRIC COOP AUTOPAY              | 221.89   |          | 2,737.62
May 15, 2026   | ACH CREDIT PAYROLL SAMPLEFIELD BAKERY CO. |          | 619.52   | 3,357.14
May 15, 2026   | PAYROLL DEP STUBBINGTON LANDSCAPING       |          | 1,682.26 | 5,039.40
May 15, 2026   | MOCKFORD STUDENT LOAN SERV PAYMENT        | 407.14   |          | 4,632.26
May 15, 2026   | POS TOOLBOX HARDWARE NOTREALTON NC        | 90.62    |          | 4,541.64
May 16, 2026   | ATM WITHDRAWAL                            | 60.00    |          | 4,481.64
May 16, 2026   | POS MAPLE LEAF MARKET #3849 NOTREALTON NC | 146.37   |          | 4,335.27

Closing balance: $4,335.27

=== Document 8 of 8: Passport scan, 2026-06-12, Mobile app upload ===
[scanned copy]
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-YLDD2S
Name: Femi M. Draftwell
DOB: 4 OCT 1958
Expires: 5 APR 2033
[image of `holder]  [signature]
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "17400.00", "source_document": 2}, "loan_purpose": {"value": "other", "source_document": 2}, "note_date": {"value": "UNKNOWN", "source_document": null}, "applicants": [{"full_name": {"value": "Femi M. Draftwell", "source_document": 8}, "date_of_birth": {"value": "1958-10-04", "source_document": 2}, "id_document_type": {"value": "passport", "source_document": 8}, "id_document_number": {"value": "TEST-ID-YLDD2S", "source_document": 8}, "address_line1": {"value": "7650 Synthetic Road", "source_document": 2}, "city": {"value": "Notrealton", "source_document": 2}, "postcode_or_zip": {"value": "00038", "source_document": 2}, "employer": {"value": "Samplefield Bakery", "source_document": 2}}, {"full_name": {"value": "Vik Testwood", "source_document": 2}, "date_of_birth": {"value": "1977-09-18", "source_document": 2}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "7650 Synthetic Road", "source_document": 2}, "city": {"value": "Notrealton", "source_document": 2}, "postcode_or_zip": {"value": "00038", "source_document": 2}, "employer": {"value": "Stubbington Landscaping Holdings Inc.", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Samplefield Bakery Co.", "amount": "842.31", "frequency": "weekly", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Samplefield Bakery", "amount": "43800.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Stubbington Landscaping Holdings Inc.", "amount": "52600.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Stubbington Landscaping Holdings Inc.", "amount": "2409.83", "frequency": "semi_monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Samplefield Bakery Co.", "amount": "842.31", "frequency": "weekly", "basis": "gross", "source_document": 5}, {"applicant": 1, "payer": "Samplefield Bakery Co.", "amount": "43800.00", "frequency": "annual", "basis": "gross", "source_document": 6}], "documents": [{"source_document": 1, "type": "pay_stub", "date": "2026-05-15"}, {"source_document": 2, "type": "application_summary", "date": "2026-06-09"}, {"source_document": 3, "type": "pay_stub", "date": "2026-05-15"}, {"source_document": 4, "type": "pay_stub", "date": "2026-05-15"}, {"source_document": 5, "type": "pay_stub", "date": "2026-05-22"}, {"source_document": 6, "type": "employer_letter", "date": "2026-06-11"}, {"source_document": 7, "type": "bank_statement", "date": "2026-05-16"}, {"source_document": 8, "type": "identity_document", "date": "UNKNOWN"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": null, "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-0527 (kyc_loan, layout cover_first, noise mixed_date_formats, name_variant, ocr, stale_document)

```text
=== Document 1 of 8: Cover note, 2026-10-24, Email from broker ===
To: Credit desk
From: Cleo Notreal, loan broker

Sending over K. Dummer and A. Stubbington's application with supporting documents.
Please send any conditions to me and I will collect them.

=== Document 2 of 8: Loan application summary, October 17, 2026, Loan origination system ===
Application reference: LA-2026-717791
Application date: October 17, 2026
Product: Unsecured personal loan
Amount requested: 38,400.00 USD
Purpose: Consolidate two credit card balances
Anticipated note date: November 23, 2026
Primary applicant 1
  Name: K. Dummer
  Date of birth: May 28, 1960
  Home address: 9643 Example Street
  City / State / ZIP: Exampleport, WA 00008
  Phone: (253) 555-0102
  Employer: Templeby Dental Studio
  Position: Dental Hygienist
  Stated annual income (gross): $88,800.00
Co-applicant 2
  Name: A. Stubbington
  Date of birth: January 9, 2002
  Home address: 9643 Example Street
  City / State / ZIP: Exampleport, WA 00008
  Phone: (206) 555-0154
  Employer: Mockford Print Works
  Position: Account Executive
  Stated annual income (gross): $82,800.00

Housing: Rent, monthly payment $2,424.24

Liabilities (monthly payments)
Creditor               | Type           | Balance   | Monthly payment
-----------------------+----------------+-----------+----------------
Quillfeather Bank      | Line of credit | 10,958.24 | 227.93         
Demoworth Credit Union | Personal loan  | 14,996.32 | 426.05         
Testwood Bank          | Credit card    | 5,054.05  | 160.91         

Assets
  Checking and savings: $13,978.67
  Retirement accounts: $119,995.05

Declarations: applicant(s) certify the information above is true and complete.
Signed electronically.

=== Document 3 of 8: Driver's license scan, 10/19/2026, Branch scan ===
STATE OF WA  DRIVER LICENSE
DL NO: TEST-ID-ADUTYK
Name: KEMI DUMMER
DOB: 05/28/1960
ADDRESS: 9643 EXAMPLE STREET, EXAMPLEPORT  WA 00008
SEX: X  HGT: 5-03
Issued: 02/16/2022    Expires:` 02/16/2028
[image of holder]  [signature]

=== Document 4 of 8: Passport scan, 2026-10-23, Customer upload portal ===
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-190YMV
Name: ARLO ANN STUBBINGTON
DOB: 9 JAN 2002
Expires: 2 MAY 2032
[image of holder]  [signature]

=== Document 5 of 8: Payslip, 2026-10-22, Loan origination system ===
Templeby Dental Studio LLC
480 Commerce Way, Exampleport, WA
Employee: Kemi Dummer    Employee ID: E21449
Pay period: 09/01/2026 - 09/30/2026
Pay date: 09/30/2026    Pay frequency: Monthly (last business day)

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+----------
Regular  | 173.33 | 42.6931 | 7,400.00 | 66,600.00
Overtime | 9.00   | 64.03   | 576.27   | 576.27   

Deductions         | Current 
-------------------+---------
Federal income tax | 1,041.10
Social Security    | 494.53  
Medicare           | 115.66  
401(k)             | 398.81  

Gross pay (current): $7,976.27
Net pay: $5,926.17    Paid by direct deposit
YTD gross: $67,176.27    YTD net: $49,910.33

=== Document 6 of 8: Payslip, 2026-10-23, Secure message attachment ===
Templeby Dental Studio LLC
480 Commerce Way, Exampleport, WA
Employee: Kemi Dummer    Employee ID: E21449
Pay period: March 1, 2026 - March 31, 2026
Pay date: March 31, 2026    Pay frequency: Monthly

Earnings | Hours  | Rate    | Current  | YTD      
---------+--------+---------+----------+-`---------
Regular  | 173.33 | 42.6931 | 7,400.00 | 22,200.00

Deductions         | Current
-------------------+--------
F'ederal income tax | 965.88 
Social Security    | 458.80 
Medicare           | 107.30 
401(k)             | 370.00 

Gross pay (current): $7,400.00
Net pay: $5,498.02    Paid by direct deposit
YTD gross: $22,200.00    YTD net: $16,494.06

=== Document 7 of 8: Payslip, 10/20/2026, Customer upload portal ===
Mockford Print Works Holdings Inc.
186 Main Street, Exampleport, WA
Employee: Arlo Stubbington    Employee ID: E27362
Pay period: 09/16/2026 - 09/30/2026
Pay date: 09/30/2026    Pay frequency: Twice monthly (15th and last day)

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 39.8062 | 3,450.00 | 62,100.00

Deductions         | Current
-------------------+--------
Federal income tax | 288.20 
Social Security    | 213.90 
Medicare           | 50.03  
401(k)             | 103.50 

Gross pay (current): $3,450.00
Net pay: $2,794.37    Paid by direct deposit
YTD gross: $62,100.00    YTD net: $50,298.66

=== Document 8 of 8: Bank statement extract, October 20, 2026, Customer upload portal ===
Example Community Bank (specimen)
Account holder(s): Kemi Dummer and Arlo Stubbington
Checking account ****7806
Statement period: 12 Aug 2026 to 11 Sep 2026
Opening balance: $1,789.98

Date        | Description                                 | Debit    | Credit   | Balance  
------------+---------------------------------------------+----------+----------+----------
12 Aug 2026 | POS SUNRISE SUPERMARKET EXAMPLEPORT WA      | 118.68   |          | 1,671.30 
14 Aug 2026 | ACH CREDIT PAYROLL MOCKFORD PRINT WORKS HOL |          | 2,794.37 | 4,465.67 
17 Aug 2026 | NOVA MOBILE AUTOPAY                         | 96.71    |          | 4,368.96 
17 Aug 2026 | POS SUNRISE SUPERMARKET EXAMPLEPORT WA      | 118.36   |          | 4,250.60 
19 Aug 2026 | TRISTATE ELECTRIC AUTOPAY                   | 164.20   |          | 4,086.40 
20 Aug 2026 | POS SUNRISE SUPERMARKET EXAMPLEPORT WA      | 181.55   |          | 3,904.85 
20 Aug 2026 | TRANSFER TO SAVINGS                         | 220.00   |          | 3,684.85 
22 Aug 2026 | POS STAR STOP FUEL #3374 EXAMPLEPORT WA     | 42.95    |          | 3,641.90 
24 Aug 2026 | DEMOWORTH CREDIT UNION PAYMENT              | 426.05   |          | 3,215.85 
24 Aug 2026 | QUILLFEATHER BANK PAYMENT                   | 227.93   |          | 2,987.92 
24 Aug 2026 | TESTWOOD BANK PAYMENT                       | 160.91   |          | 2,827.01 
26 Aug 2026 | CLOUDDRIVE STORAGE                          | 2.99     |          | 2,824.02 
29 Aug 2026 | POS TACO CORNER EXAMPLEPORT WA              | 25.93    |          | 2,798.09 
30 Aug 2026 | POS PARKSIDE APOTHECARY EXAMPLEPORT WA      | 49.46    |          | 2,748.63 
31 Aug 2026 | ACH CREDIT PAYROLL MOCKFORD PRINT WORKS HOL |          | 2,794.37 | 5,543.00 
31 Aug 2026 | PAYROLL DEP TEMPLEBY DENTAL STUDIO L        |          | 5,498.02 | 11,041.02
1 Sep 2026  | RENT PMT NULLBERG APARTMENTS                | 2,424.24 |          | 8,616.78 
1 Sep 2026  | TRANSFER TO SAVINGS                         | 420.00   |          | 8,196.78 
3 Sep 2026  | POS SUNRISE SUPERMARKET EXAMPLEPORT WA      | 95.75    |          | 8,101.03 
4 Sep 2026  | POS HANDY HARDWARE EXAMPLEPORT WA           | 124.21   |          | 7,976.82 
4 Sep 2026  | POS STAR STOP FUEL #3374 EXAMPLEPORT WA     | 41.41    |          | 7,935.41 
6 Sep 2026  | POS SUNRISE SUPERMARKET EXAMPLEPORT WA      | 177.55   |          | 7,757.86 
8 Sep 2026  | POS STAR STOP FUEL #3374 EXAMPLEPORT WA     | 60.35    |          | 7,697.51 
9 Sep 2026  | POS SUNRISE SUPERMARKET EXAMPLEPORT WA      | 132.74   |          | 7,564.77 
11 Sep 2026 | POS BEAN THERE COFFEE EXAMPLEPORT WA        | 18.13    |          | 7,546.64 

Closing balance: $7,546.64
```

Gold: `{"business_name": {"value": "UNKNOWN", "source_document": null}, "loan_amount_requested": {"value": "38400.00", "source_document": 2}, "loan_purpose": {"value": "debt_consolidation", "source_document": 2}, "note_date": {"value": "2026-11-23", "source_document": 2}, "applicants": [{"full_name": {"value": "KEMI DUMMER", "source_document": 3}, "date_of_birth": {"value": "1960-05-28", "source_document": 2}, "id_document_type": {"value": "drivers_license", "source_document": 3}, "id_document_number": {"value": "TEST-ID-ADUTYK", "source_document": 3}, "address_line1": {"value": "9643 Example Street", "source_document": 2}, "city": {"value": "Exampleport", "source_document": 2}, "postcode_or_zip": {"value": "00008", "source_document": 2}, "employer": {"value": "Templeby Dental Studio", "source_document": 2}}, {"full_name": {"value": "ARLO ANN STUBBINGTON", "source_document": 4}, "date_of_birth": {"value": "2002-01-09", "source_document": 2}, "id_document_type": {"value": "passport", "source_document": 4}, "id_document_number": {"value": "TEST-ID-190YMV", "source_document": 4}, "address_line1": {"value": "9643 Example Street", "source_document": 2}, "city": {"value": "Exampleport", "source_document": 2}, "postcode_or_zip": {"value": "00008", "source_document": 2}, "employer": {"value": "Mockford Print Works", "source_document": 2}}], "beneficial_owners": [], "income": [{"applicant": 1, "payer": "Templeby Dental Studio", "amount": "88800.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 2, "payer": "Mockford Print Works", "amount": "82800.00", "frequency": "annual", "basis": "gross", "source_document": 2}, {"applicant": 1, "payer": "Templeby Dental Studio LLC", "amount": "7976.27", "frequency": "monthly", "basis": "gross", "source_document": 5}, {"applicant": 1, "payer": "Templeby Dental Studio LLC", "amount": "7400.00", "frequency": "monthly", "basis": "gross", "source_document": 6}, {"applicant": 2, "payer": "Mockford Print Works Holdings Inc.", "amount": "3450.00", "frequency": "semi_monthly", "basis": "gross", "source_document": 7}], "documents": [{"source_document": 1, "type": "cover_note", "date": "UNKNOWN"}, {"source_document": 2, "type": "application_summary", "date": "2026-10-17"}, {"source_document": 3, "type": "identity_document", "date": "2022-02-16"}, {"source_document": 4, "type": "identity_document", "date": "UNKNOWN"}, {"source_document": 5, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 6, "type": "pay_stub", "date": "2026-03-31"}, {"source_document": 7, "type": "pay_stub", "date": "2026-09-30"}, {"source_document": 8, "type": "bank_statement", "date": "2026-09-11"}], "consistency": [{"field": "applicants[0].full_name", "documents": [2, 3], "authoritative_document": 3, "rule": "identity_document_wins"}, {"field": "applicants[1].full_name", "documents": [2, 4], "authoritative_document": 4, "rule": "identity_document_wins"}]}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": [], "credit_documents_older_than_four_months": [6], "income_mismatch_by_applicant": {"1": false, "2": false}}`

## b-extract-r3train-1297 (kyc_loan, layout application_first, noise mixed_date_formats, ocr)

```text
=== Document 1 of 7: Application, 12/12/2026, Loan origination system ===
Application reference: LA-2026-637153
Application date: 2026-12-11
Product: Small business term loan
Borrower (legal name): Demoworth Coffee Roasters Inc.
Entity type: corporation
Amount requested: 240,000.00 USD
Purpose: Equipment purchase for the workshop
Note date (scheduled): 2027-01-07
Guarantor 1
  Name: Hugo Mockridge
  Date of birth: 1981-06-09
  Home address: 2715 Fixture Way
  City / State / ZIP: Sampleton, OH 00074
  Phone: (216) 555-0117
  Employer: Demoworth Coffee Roasters Inc.
  Position: Owner and president
  Stated annual income (gross): $88,600.00
Guarantor 2
  Name: Farah Pseudon
  Date of birth: 1979-09-17
  Home address: 5214 Example Street
  City / State / ZIP: Sampleton, OH 00026
  Phone: (513) 555-0193
  Employer: Demoworth Coffee Roasters Inc.
  Position: Owner and president
  Stated annual income (gross): $47,500.00

Housing: Rent, monthly payment $2,905.80

Liabilities (monthly payments)
Creditor                             | Type          | Balance   | Monthly payment
-------------------------------------+---------------+-----------+----------------
Specimen Store Card                  | Store card    | 1,954.36  | 78.70          
Fakenham-Lowe Student Loan Servicing | Student loan  | 12,637.62 | 141.34         
Fixtureson Finance                   | Personal loan | 1,582.96  | 60.00          
Sandboxer Store Card                 | Store card    | 2,698.69  | 118.55         
Fakenham-Lowe Credit Union           | Auto loan     | 27,731.73 | 604.97         
Testwood Credit Union                | Personal loan | 6,258.32  | 221.36         

Assets
  Checking and savings: $20,763.60
  Retirement accounts: $142,739.37

Declarations: applicant(s) certify the information above is true and complete.
E-signed via portal.

=== Document 2 of 7: Passport scan, 2026-12-17, Branch scan ===
PASSPORT  Type P  Issuing country: USA (specimen)
Passport No.: TEST-ID-28EAS5
Name: HUGO MOCKRIDGE
DOB: 9 JUN 1981
Issued: 10 AUG 2025    Expircs: 1O AUG 2035
[image of holder]  [signature]

=== Document 3 of 7: Payslip, December 13, 2026, Customer upload portal ===
Demoworth Coffee Roasters Inc.
382 Commerce Way, Sampleton, OH
Employee: Hugo Mockridge    Employee ID: E58739
Pay period: 1 Nov 2026 - 15 Nov 2026
Pay date: 13 Nov 2026    Pay frequency: Semimonthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 42.5946 | 3,691.67 | 77,525.07

Deductions         | Current
-------------------+--------
Federal income tax | 475.39 
Social Security    | 228.88 
Medicare           | 53.53  
State income tax   | 91.31  
City income tax    | 92.29  
401(k)             | 110.75 

Gross pay (current): 3,691.67 USD
Net pay: 2,639.52 USD    Paid by direct deposit
YTD gross: 78,212.00 USD    YTD net: 55,921.06 USD

=== Document 4 of 7: Earnings statement, 2026-12-12, Email from broker ===
Demoworth Coffee Roasters Inc.
382 Commerce Way, Sampleton, OH
Employee: Hugo Mockridge    Employee ID: E58739
Pay period: 10/16/2026 - 10/31/2026
Pay date: 10/30/2026    Pay frequency: Semimonthly

Earnings | Hours | Rate    | Current  | YTD      
---------+-------+---------+----------+----------
Regular  | 86.67 | 42.5946 | 3,691.67 | 73,833.40
Overtime | 10.75 | 63.90   | 686.93   | 686.93   

Deductions         | Current
-------------------+--------
Federal income tax | 563.85 
Social Security    | 271.47 
Medicare           | 63.49  
State income tax   | 108.30 
City income tax    | 109.47 
401(k)             | 131.36 

Gross pay (current): 4,378.60 USD
Net pay: 3,130.66 USD    Paid by direct deposit
YTD gross: 74,520.33 USD    YTD net: 53,281.54 USD

=== Document 5 of 7: Payslip, 12/16/2026, Secure message attachment ===
Demoworth Coffee Roasters Inc.
382 Commerce Way, Sampleton, OH
Employee: Farah Pseudon    Employee ID: E80763
Pay period: 8 Nov 2026 - 14 Nov 2026
Pay date: 20 Nov 2026    Pay frequency: WEEKLY

Earnings | Hours | Rate    | Current | YTD      
---------+-------+---------+---------+----------
Regular  | 40.00 | 22.8365 | 913.46  | 42,932.62
Overtime | 5.75  | 34.26   | 197.00  | 197.00   

Deductions         | Current
-------------------+--------
Federal income tax | 100.51 
Social Security    | 68.85  
Medicare           | 16.10  
State income tax   | 28.76  
City income tax    | 22.21  
401(k)             | 33.31  

Gross pay (current): $1,110.46
Net pay: $840.72    Paid by direct deposit
YTD gross: $43,129.62    YTD net: $32,652.94

=== Document 6 of 7: Account statement, 2026-12-12, Secure message attachment ===
Example Community Bank (specimen)
Account holder(s): Hugo Mockridge and Farah Pseudon
Checking account ****7592
Statement period: October 5, 2026 to December 4, 2026
Opening balance: $1,926.59

Date              | Description                                 | Debit    | Credit   | Balance  
------------------+---------------------------------------------+----------+----------+----------
October 5, 2026   | FIXTURESON FINANCE PAYMENT                  | 60.00    |          | 1,866.59 
October 5, 2026   | BLUE PLATE DINER SAMPLETON OH               | 36.36    |          | 1,830.23 
October 9, 2026   | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 2,521.80 
October 9, 2026   | SANDBOXER STORE CARD PAYMENT                | 118.55   |          | 2,403.25 
October 9, 2026   | BLUE PLATE DINER SAMPLETON OH               | 26.48    |          | 2,376.77 
October 13, 2026  | FAKENHAM-LOWE CREDIT UNION PAYMENT          | 604.97   |          | 1,771.80 
October 13, 2026  | SPECIMEN STORE CARD PAYMENT                 | 78.70    |          | 1,693.10 
October 15, 2026  | ACH CREDIT PAYROLL DEMOWORTH COFFEE ROASTER |          | 2,639.52 | 4,332.62 
October 15, 2026  | VIDEOHUB PREMIUM                            | 22.99    |          | 4,309.63 
October 16, 2026  | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 5,001.20 
October 17, 2026  | VALLEY FOODS #3936 SAMPLETON OH             | 216.22   |          | 4,784.98 
October 18, 2026  | CROSSROADS GAS SAMPLETON OH                 | 59.52    |          | 4,725.46 
October 19, 2026  | CLEARWAVE MOBILE AUTOPAY                    | 56.41    |          | 4,669.05 
October 19, 2026  | CONSOLIDATED POWER AUTOPAY                  | 89.39    |          | 4,579.66 
October 19, 2026  | FAKENHAM-LOWE STUDENT LOAN PAYMENT          | 141.34   |          | 4,438.32 
October 19, 2026  | TESTWOOD CREDIT UNION PAYMENT               | 221.36   |          | 4,216.96 
October 19, 2026  | TUNEBOX MUSIC                               | 10.99    |          | 4,205.97 
October 20, 2026  | QUIKFILL SAMPLETON OH                       | 72.55    |          | 4,133.42 
October 22, 2026  | QUIKFILL SAMPLETON OH                       | 60.87    |          | 4,072.55 
October 23, 2026  | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 4,764.12 
October 27, 2026  | QUIKFILL SAMPLETON OH                       | 69.15    |          | 4,694.97 
October 29, 2026  | BUILDRIGHT HOME CENTER SAMPLETON OH         | 119.66   |          | 4,575.31 
October 30, 2026  | ACH CREDIT PAYROLL DEMOWORTH COFFEE ROASTER |          | 3,130.66 | 7,705.97 
October 30, 2026  | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 8,397.54 
October 31, 2026  | BUILDRIGHT HOME CENTER SAMPLETON OH         | 147.52   |          | 8,250.02 
October 31, 2026  | QUIKFILL SAMPLETON OH                       | 66.23    |          | 8,183.79 
November 2, 2026  | RENT PMT SANDBOXER APARTMENTS               | 2,905.80 |          | 5,277.99 
November 4, 2026  | QUIKFILL SAMPLETON OH                       | 33.78    |          | 5,244.21 
November 5, 2026  | FIXTURESON FINANCE PAYMENT                  | 60.00    |          | 5,184.21 
November 6, 2026  | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 5,875.78 
November 8, 2026  | CORNER DRUG #1738 SAMPLETON OH              | 27.49    |          | 5,848.29 
November 8, 2026  | PRAIRIE FOODS #3192 SAMPLETON OH            | 100.15   |          | 5,748.14 
November 9, 2026  | SANDBOXER STORE CARD PAYMENT                | 118.55   |          | 5,629.59 
November 12, 2026 | FAKENHAM-LOWE CREDIT UNION PAYMENT          | 604.97   |          | 5,024.62 
November 13, 2026 | ACH CREDIT PAYROLL DEMOWORTH COFFEE ROASTER |          | 2,639.52 | 7,664.14 
November 13, 2026 | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 8,355.71 
November 13, 2026 | SPECIMEN STORE CARD PAYMENT                 | 78.70    |          | 8,277.01 
November 13, 2026 | PRAIRIE FOODS #3192 SAMPLETON OH            | 130.89   |          | 8,146.12 
November 16, 2026 | VIDEOHUB PREMIUM                            | 22.99    |          | 8,123.13 
November 17, 2026 | CONSOLIDATED POWER AUTOPAY                  | 211.27   |          | 7,911.86 
November 17, 2026 | TESTWOOD CREDIT UNION PAYMENT               | 221.36   |          | 7,690.50 
November 17, 2026 | ATM WITHDRAWAL                              | 140.00   |          | 7,550.50 
November 18, 2026 | CLEARWAVE MOBILE AUTOPAY                    | 56.41    |          | 7,494.09 
November 19, 2026 | FAKENHAM-LOWE STUDENT LOAN PAYMENT          | 141.34   |          | 7,352.75 
November 19, 2026 | TUNEBOX MUSIC                               | 10.99    |          | 7,341.76 
November 20, 2026 | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 840.72   | 8,182.48 
November 21, 2026 | CORNER DRUG #1738 SAMPLETON OH              | 40.30    |          | 8,142.18 
November 23, 2026 | TRANSFER TO SAVINGS                         | 120.00   |          | 8,022.18 
November 27, 2026 | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 8,713.75 
November 30, 2026 | ACH CREDIT PAYROLL DEMOWORTH COFFEE ROASTER |          | 2,639.52 | 11,353.27
December 1, 2026  | RENT PMT SANDBOXER APARTMENTS               | 2,905.80 |          | 8,447.47 
December 4, 2026  | PAYROLL DEP DEMOWORTH COFFEE ROASTER        |          | 691.57   | 9,139.04 
December 4, 2026  | BLUE PLATE DINER SAMPLETON OH               | 37.38    |          | 9,101.66 

Closing balance: $9,101.66

=== Document 7 of 7: Beneficial ownership certification, 12/12/2026, Customer upload portal ===
CERTIFICATION REGARDING BENEFICIAL OWNERS OF LEGAL ENTITY CUSTOMERS (summary)
Legal name of entity: Demoworth Coffee Roasters Inc.
Section I: individuals owning 25 percent or more, and Section II: one individual with significant control, as listed by the certifying person.

Name           | Title     | Ownership % | Control person
---------------+-----------+-------------+---------------
Hugo Mockridge | President | 30%         | YES           
Farah Pseudon  | Treasurer | 60.00%      | No            

Certified by: Hugo Mockridge
Date of certification: 4 Dec 2026
```

Gold: `{"business_name": {"value": "Demoworth Coffee Roasters Inc.", "source_document": 1}, "loan_amount_requested": {"value": "240000.00", "source_document": 1}, "loan_purpose": {"value": "business", "source_document": 1}, "note_date": {"value": "2027-01-07", "source_document": 1}, "applicants": [{"full_name": {"value": "HUGO MOCKRIDGE", "source_document": 2}, "date_of_birth": {"value": "1981-06-09", "source_document": 1}, "id_document_type": {"value": "passport", "source_document": 2}, "id_document_number": {"value": "TEST-ID-28EAS5", "source_document": 2}, "address_line1": {"value": "2715 Fixture Way", "source_document": 1}, "city": {"value": "Sampleton", "source_document": 1}, "postcode_or_zip": {"value": "00074", "source_document": 1}, "employer": {"value": "Demoworth Coffee Roasters Inc.", "source_document": 1}}, {"full_name": {"value": "Farah Pseudon", "source_document": 1}, "date_of_birth": {"value": "1979-09-17", "source_document": 1}, "id_document_type": {"value": "UNKNOWN", "source_document": null}, "id_document_number": {"value": "UNKNOWN", "source_document": null}, "address_line1": {"value": "5214 Example Street", "source_document": 1}, "city": {"value": "Sampleton", "source_document": 1}, "postcode_or_zip": {"value": "00026", "source_document": 1}, "employer": {"value": "Demoworth Coffee Roasters Inc.", "source_document": 1}}], "beneficial_owners": [{"name": "Hugo Mockridge", "ownership_percent": "30", "control_person": "yes", "source_document": 7}, {"name": "Farah Pseudon", "ownership_percent": "60.00", "control_person": "no", "source_document": 7}], "income": [{"applicant": 1, "payer": "Demoworth Coffee Roasters Inc.", "amount": "88600.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 2, "payer": "Demoworth Coffee Roasters Inc.", "amount": "47500.00", "frequency": "annual", "basis": "gross", "source_document": 1}, {"applicant": 1, "payer": "Demoworth Coffee Roasters Inc.", "amount": "3691.67", "frequency": "semi_monthly", "basis": "gross", "source_document": 3}, {"applicant": 1, "payer": "Demoworth Coffee Roasters Inc.", "amount": "4378.60", "frequency": "semi_monthly", "basis": "gross", "source_document": 4}, {"applicant": 2, "payer": "Demoworth Coffee Roasters Inc.", "amount": "1110.46", "frequency": "weekly", "basis": "gross", "source_document": 5}], "documents": [{"source_document": 1, "type": "application_summary", "date": "2026-12-11"}, {"source_document": 2, "type": "identity_document", "date": "2025-08-10"}, {"source_document": 3, "type": "pay_stub", "date": "2026-11-13"}, {"source_document": 4, "type": "pay_stub", "date": "2026-10-30"}, {"source_document": 5, "type": "pay_stub", "date": "2026-11-20"}, {"source_document": 6, "type": "bank_statement", "date": "2026-12-04"}, {"source_document": 7, "type": "beneficial_ownership_table", "date": "2026-12-04"}], "consistency": []}`

Rules outputs (code, not trained): `{"owners_at_or_above_25_percent": ["Hugo Mockridge", "Farah Pseudon"], "credit_documents_older_than_four_months": [], "income_mismatch_by_applicant": {"1": false, "2": true}}`
