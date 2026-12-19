# b-extract: observed examples

Available record-level wins: 141; regressions: 3; unchanged: 176. No examples are invented.

## Win: b-extract-test-0002 (test)

Input:
```text
From: Gus Mockford <gmockford@example.org>
To: complaints@example.com
Date: 05/23/2026
Subject: Formal complaint

This is a formal complaint about my store credit card ending in 0729. In short, the 247.23 USD charge from Sample Mart does not match my receipt.

Also, a late fee was added even though my payment arrived on time. This comes to 247.23 USD in total. My statement total was 4,158.74 USD. I am disputing this billing error in writing within 60 days of the statement. I want the charge reversed. If that is not possible, I expect compensation for the trouble.

Regards,
Gus Mockford
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;customer_name&quot;:&quot;Gus Mockford&quot;,&quot;account_last4&quot;:&quot;0729&quot;,&quot;product&quot;:&quot;store credit card&quot;,&quot;date_of_complaint&quot;:&quot;2026-05-23&quot;,&quot;amount_disputed&quot;:&quot;247.23&quot;,&quot;desired_outcome&quot;:&quot;reverse_charge&quot;,&quot;issues&quot;:[{&quot;issue&quot;:&quot;billing_error&quot;,&quot;evidence&quot;:&quot;247.23 USD charge from Sample Mart does not match my receipt.&quot;},{&quot;issue&quot;:&quot;fees_charged&quot;,&quot;evidence&quot;:&quot;late fee was added even though my payment arrived on time.&quot;}]} | {&quot;customer_name&quot;: &quot;Gus Mockford&quot;, &quot;account_last4&quot;: &quot;0729&quot;, &quot;product&quot;: &quot;store credit card&quot;, &quot;date_of_complaint&quot;: &quot;2026-05-23&quot;, &quot;amount_disputed&quot;: &quot;247.23&quot;, &quot;desired_outcome&quot;: &quot;reverse_charge&quot;, &quot;issues&quot;: [{&quot;issue&quot;: &quot;billing_error&quot;, &quot;evidence&quot;: &quot;the 247.23 USD charge from Sample Mart does not match my receipt&quot;}, {&quot;issue&quot;: &quot;fees_charged&quot;, &quot;evidence&quot;: &quot;a late fee was added even though my payment arrived on time&quot;}]} | {&quot;customer_name&quot;: &quot;Gus Mockford&quot;, &quot;account_last4&quot;: &quot;0729&quot;, &quot;product&quot;: &quot;store credit card&quot;, &quot;date_of_complaint&quot;: &quot;2026-05-23&quot;, &quot;amount_disputed&quot;: &quot;247.23&quot;, &quot;desired_outcome&quot;: &quot;reverse_charge&quot;, &quot;issues&quot;: [{&quot;issue&quot;: &quot;billing_error&quot;, &quot;evidence&quot;: &quot;the 247.23 USD charge from Sample Mart does not match my receipt&quot;}, {&quot;issue&quot;: &quot;fees_charged&quot;, &quot;evidence&quot;: &quot;a late fee was added even though my payment arrived on time&quot;}]} |

## Win: b-extract-test-0003 (test)

Input:
```text
From: zora67@example.net
To: submissions@example.com
Date: 06/15/2026
Subject: Submission - Specimen Contracting Co. - Inland marine

Hi team,

Please find attached our submission for Specimen Contracting Co., Inland marine.
Line of business: Inland marine
Requested limit: $1,000,000.00 any one occurrence.

SCHEDULE OF LOCATIONS
Loc | Address                                   | Kept at | Equipment value
----+-------------------------------------------+---------+----------------
1   | 5158 Demo Drive, Notrealton, NC 00074     | Office  | $950,000.00    
2   | 1252 Synthetic Road, Synthfield, IL 00016 | Office  | $580,000.00    
    | TOTAL                                     |         | $1,530,000.00  

LOSS RUN (3 years, valued 06/10/2026)
Policy year | Claims | Paid       | Reserved  | Incurred  
------------+--------+------------+-----------+-----------
2023-2024   | 0      | $0.00      | $0.00     | $0.00     
2024-2025   | 2      | $80,394.86 | $0.00     | $80,394.86
2025-2026   | 4      | $16,627.87 | $4,361.46 | $20,989.33

Thanks,
Zora Trialby
Nullberg & Co Insurance Brokers
(312) 555-0157
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;insured_name&quot;:&quot;Specimen Contracting Co.&quot;,&quot;broker_name&quot;:&quot;Nullberg &amp; Co Insurance Brokers&quot;,&quot;effective_date&quot;:&quot;UNKNOWN&quot;,&quot;line_of_business&quot;:&quot;Inland marine&quot;,&quot;total_insured_value&quot;:&quot;1530000.00&quot;,&quot;number_of_locations&quot;:&quot;2&quot;,&quot;loss_years_reported&quot;:&quot;3&quot;,&quot;total_paid_losses&quot;:&quot;97022.73&quot;,&quot;largest_single_loss&quot;:&quot;80394.86&quot;,&quot;requested_limit&quot;:&quot;1000000.00&quot;} | {&quot;insured_name&quot;: &quot;Specimen Contracting Co.&quot;, &quot;broker_name&quot;: &quot;Nullberg &amp; Co Insurance Brokers&quot;, &quot;effective_date&quot;: &quot;UNKNOWN&quot;, &quot;line_of_business&quot;: &quot;Inland marine&quot;, &quot;total_insured_value&quot;: &quot;1530000.00&quot;, &quot;number_of_locations&quot;: &quot;2&quot;, &quot;loss_years_reported&quot;: &quot;3&quot;, &quot;total_paid_losses&quot;: &quot;97022.73&quot;, &quot;largest_single_loss&quot;: &quot;UNKNOWN&quot;, &quot;requested_limit&quot;: &quot;1000000.00&quot;} | {&quot;insured_name&quot;: &quot;Specimen Contracting Co.&quot;, &quot;broker_name&quot;: &quot;Nullberg &amp; Co Insurance Brokers&quot;, &quot;effective_date&quot;: &quot;UNKNOWN&quot;, &quot;line_of_business&quot;: &quot;Inland marine&quot;, &quot;total_insured_value&quot;: &quot;1530000.00&quot;, &quot;number_of_locations&quot;: &quot;2&quot;, &quot;loss_years_reported&quot;: &quot;3&quot;, &quot;total_paid_losses&quot;: &quot;97022.73&quot;, &quot;largest_single_loss&quot;: &quot;UNKNOWN&quot;, &quot;requested_limit&quot;: &quot;1000000.00&quot;} |

## Win: b-extract-test-0004 (test)

Input:
```text
from: yquillfeather@example.com
to: submissions@example.com
date: 2026-09-18
subject: submission - Trialby Plastics Inc. - Commercial property

[page 1]
Hi team,

Please fnd attached our submission for Trialby Plastics Inc., Commercial property.
Line of business: Commercial property
Proposed effective date: 2026-11-07
Requesting a blankket limit of $11,090,000.00 across all locations.
Largest single losss: 2022-2023 small fie, 14,513.46 USD paid.

Thanks,
Yusuf Quilfeather
Placeholder Springs Insurance Services
(206) 555-0105

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                    | Occupancy | Construction    | TIV          
----+--------------------------------------------+-----------+-----------------+--------------
1   | 1950 Stub Close, Notrealton, NC 00028      | Warehouse | Joisted masonry | $3,140,000.00
2   | 8459 Dummy Terrace, Demo Falls, MN 00087   | Warehouse | Frame           | $930,000.00  
3   | 6641 Mock Boulevard, Exampleport, WA 00066 | Warehouse | Joisted masonry | $3,950,000.00
4   | 3185 Example Street, Mockburg, PA 00082    | Warehouse | Non-combustible | $3,070,000.00

[page 3]
LOSS RUN (4 years, valued 2026-08-20)
Policy year | Claims | Paid       | Reserved 
------------+--------+------------+----------
2022-2023   | 3      | $29,292.82 | $0.00    
2023-2024   | 0      | $0.00      | $0.00    
2024-2025   | 3      | $19,083.19 | $4,695.61
2025-2026   | 0      | $0.00      | $0.00
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;insured_name&quot;:&quot;Trialby Plastics Inc.&quot;,&quot;broker_name&quot;:&quot;Placeholder Springs Insurance Services&quot;,&quot;effective_date&quot;:&quot;2026-11-07&quot;,&quot;line_of_business&quot;:&quot;Commercial property&quot;,&quot;total_insured_value&quot;:&quot;11090000.00&quot;,&quot;number_of_locations&quot;:&quot;4&quot;,&quot;loss_years_reported&quot;:&quot;4&quot;,&quot;total_paid_losses&quot;:&quot;48376.01&quot;,&quot;largest_single_loss&quot;:&quot;29292.82&quot;,&quot;requested_limit&quot;:&quot;11090000.00&quot;} | {&quot;insured_name&quot;: &quot;Trialby Plastics Inc.&quot;, &quot;broker_name&quot;: &quot;Placeholder Springs Insurance Services&quot;, &quot;effective_date&quot;: &quot;2026-11-07&quot;, &quot;line_of_business&quot;: &quot;Commercial property&quot;, &quot;total_insured_value&quot;: &quot;11090000.00&quot;, &quot;number_of_locations&quot;: &quot;4&quot;, &quot;loss_years_reported&quot;: &quot;4&quot;, &quot;total_paid_losses&quot;: &quot;48376.01&quot;, &quot;largest_single_loss&quot;: &quot;14513.46&quot;, &quot;requested_limit&quot;: &quot;11090000.00&quot;} | {&quot;insured_name&quot;: &quot;Trialby Plastics Inc.&quot;, &quot;broker_name&quot;: &quot;Placeholder Springs Insurance Services&quot;, &quot;effective_date&quot;: &quot;2026-11-07&quot;, &quot;line_of_business&quot;: &quot;Commercial property&quot;, &quot;total_insured_value&quot;: &quot;11090000.00&quot;, &quot;number_of_locations&quot;: &quot;4&quot;, &quot;loss_years_reported&quot;: &quot;4&quot;, &quot;total_paid_losses&quot;: &quot;48376.01&quot;, &quot;largest_single_loss&quot;: &quot;14513.46&quot;, &quot;requested_limit&quot;: &quot;11090000.00&quot;} |

## Win: b-extract-test-0005 (test)

Input:
```text
From: farah56@example.org
To: submissions@example.com
Date: 05/19/2026
Subject: Submission - Stubbington Fabrication LLC - Inland marine

[page 1]
Hi team,

Please find attached our submission for Stubbington Fabrication LLC, Inland marine.
Line of business: Inland marine
Proposed effective date: 07/08/2026
Requested limit: $1,000,000.00 any one occurrence.

Thanks,
Farah Placeholt
Mockburg Insurance Services
9684 Placeholder Avenue, Exampleport, WA 00015
(206) 555-0177

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                           | Kept at   | Equipment value
----+---------------------------------------------------+-----------+----------------
1   | 3523 Sample Lane, Mockburg, PA 00005              | Warehouse | $640,000.00    
2   | 8490 Trial Parkway, Synthfield, IL 00087          | Office    | $920,000.00    
3   | 6564 Test Court, Mockburg, PA 00024               | Office    | $830,000.00    
4   | 7474 Trial Parkway, Placeholder Springs, CO 00066 | Office    | $990,000.00    
    | TOTAL                                             |           | $3,380,000.00  

[page 3]
LOSS RUN (3 years, valued 05/11/2026)
Policy year | Claims | Paid       | Reserved  | Incurred  
------------+--------+------------+-----------+-----------
2023-2024   | 1      | $11,954.56 | $0.00     | $11,954.56
2024-2025   | 1      | $61,417.26 | $0.00     | $61,417.26
2025-2026   | 1      | $3,058.99  | $4,768.09 | $7,827.08
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;insured_name&quot;:&quot;Stubbington Fabrication LLC&quot;,&quot;broker_name&quot;:&quot;Mockburg Insurance Services&quot;,&quot;effective_date&quot;:&quot;2026-07-08&quot;,&quot;line_of_business&quot;:&quot;Inland marine&quot;,&quot;total_insured_value&quot;:&quot;3380000.00&quot;,&quot;number_of_locations&quot;:&quot;4&quot;,&quot;loss_years_reported&quot;:&quot;3&quot;,&quot;total_paid_losses&quot;:&quot;76430.81&quot;,&quot;largest_single_loss&quot;:&quot;61417.26&quot;,&quot;requested_limit&quot;:&quot;1000000.00&quot;} | {&quot;insured_name&quot;: &quot;Stubbington Fabrication LLC&quot;, &quot;broker_name&quot;: &quot;Mockburg Insurance Services&quot;, &quot;effective_date&quot;: &quot;2026-07-08&quot;, &quot;line_of_business&quot;: &quot;Inland marine&quot;, &quot;total_insured_value&quot;: &quot;3380000.00&quot;, &quot;number_of_locations&quot;: &quot;4&quot;, &quot;loss_years_reported&quot;: &quot;3&quot;, &quot;total_paid_losses&quot;: &quot;76430.81&quot;, &quot;largest_single_loss&quot;: &quot;UNKNOWN&quot;, &quot;requested_limit&quot;: &quot;1000000.00&quot;} | {&quot;insured_name&quot;: &quot;Stubbington Fabrication LLC&quot;, &quot;broker_name&quot;: &quot;Mockburg Insurance Services&quot;, &quot;effective_date&quot;: &quot;2026-07-08&quot;, &quot;line_of_business&quot;: &quot;Inland marine&quot;, &quot;total_insured_value&quot;: &quot;3380000.00&quot;, &quot;number_of_locations&quot;: &quot;4&quot;, &quot;loss_years_reported&quot;: &quot;3&quot;, &quot;total_paid_losses&quot;: &quot;76430.81&quot;, &quot;largest_single_loss&quot;: &quot;UNKNOWN&quot;, &quot;requested_limit&quot;: &quot;1000000.00&quot;} |

## Win: b-extract-test-0007 (test)

Input:
```text
Gale Proxley
187 Specimen Place
Testbury ZZ99 6LZ

11 Oct 2026

Customer Relations
Demo Bank plc

Dear Sir or Madam,

This is a formal complaint about my Classic current account, card XXXX-XXXX-XXXX-7251. To be clear, my account was closed on 3 Sep 2026 and my balance has not been returned.

The amount in dispute is 248.47 GBP. Please reopen my account.

Yours faithfully,
Gale Proxley
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;customer_name&quot;:&quot;Gale Proxley&quot;,&quot;account_last4&quot;:&quot;7251&quot;,&quot;product&quot;:&quot;Classic current account&quot;,&quot;date_of_complaint&quot;:&quot;2026-10-11&quot;,&quot;amount_disputed&quot;:&quot;248.47&quot;,&quot;desired_outcome&quot;:&quot;reopen_account&quot;,&quot;issues&quot;:[{&quot;issue&quot;:&quot;account_closure&quot;,&quot;evidence&quot;:&quot;To be clear, my account was closed on 3 Sep 2026 and my balance has not been returned.&quot;}]} | {&quot;customer_name&quot;: &quot;Gale Proxley&quot;, &quot;account_last4&quot;: &quot;7251&quot;, &quot;product&quot;: &quot;Classic current account&quot;, &quot;date_of_complaint&quot;: &quot;2026-10-11&quot;, &quot;amount_disputed&quot;: &quot;248.47&quot;, &quot;desired_outcome&quot;: &quot;reopen_account&quot;, &quot;issues&quot;: [{&quot;issue&quot;: &quot;account_closure&quot;, &quot;evidence&quot;: &quot;my account was closed on 3 Sep 2026 and my balance has not been returned&quot;}]} | {&quot;customer_name&quot;: &quot;Gale Proxley&quot;, &quot;account_last4&quot;: &quot;7251&quot;, &quot;product&quot;: &quot;Classic current account&quot;, &quot;date_of_complaint&quot;: &quot;2026-10-11&quot;, &quot;amount_disputed&quot;: &quot;248.47&quot;, &quot;desired_outcome&quot;: &quot;reopen_account&quot;, &quot;issues&quot;: [{&quot;issue&quot;: &quot;account_closure&quot;, &quot;evidence&quot;: &quot;my account was closed on 3 Sep 2026 and my balance has not been returned&quot;}]} |

## Regression or unchanged: b-extract-test-0206 (test)

Input:
```text
LOAN APPLICATION AND KYC PACKET
Application ref: TEST-AP-324128
[page 1] APPLICANT DETAILS
Full name: Hana Dummer
Date of birth: 03/09/1993
ID document: PASSPORT
ID number: TEST-ID-VXD1M6
Address: 6614 Synthetic Road
Town/City: Demo Falls
State: MN
ZIP: 00013

[page 2] EMPLOYMENT AND INCOME
Employer: Mockridge Logistics
Annual gross income: 119,000.00 USD

[page 3] LOAN REQUEST
Loan amount requested: 19,000.00 USD
Purpose of loan: Medical bills
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;applicant_name&quot;:&quot;Hana Dummer&quot;,&quot;date_of_birth&quot;:&quot;1993-03-09&quot;,&quot;id_document_type&quot;:&quot;passport&quot;,&quot;id_document_number&quot;:&quot;TEST-ID-VXD1M6&quot;,&quot;address_line1&quot;:&quot;6614 Synthetic Road&quot;,&quot;city&quot;:&quot;Demo Falls&quot;,&quot;postcode_or_zip&quot;:&quot;00013&quot;,&quot;employer&quot;:&quot;Mockridge Logistics&quot;,&quot;annual_income&quot;:&quot;119000.00&quot;,&quot;loan_amount_requested&quot;:&quot;19000.00&quot;,&quot;loan_purpose&quot;:&quot;medical&quot;} | {&quot;applicant_name&quot;: &quot;Hana Dummer&quot;, &quot;date_of_birth&quot;: &quot;1993-09-03&quot;, &quot;id_document_type&quot;: &quot;passport&quot;, &quot;id_document_number&quot;: &quot;TEST-ID-VXD1M6&quot;, &quot;address_line1&quot;: &quot;6614 Synthetic Road&quot;, &quot;city&quot;: &quot;Demo Falls&quot;, &quot;postcode_or_zip&quot;: &quot;00013&quot;, &quot;employer&quot;: &quot;Mockridge Logistics&quot;, &quot;annual_income&quot;: &quot;119000.00&quot;, &quot;loan_amount_requested&quot;: &quot;19000.00&quot;, &quot;loan_purpose&quot;: &quot;medical&quot;} | {&quot;applicant_name&quot;: &quot;Hana Dummer&quot;, &quot;date_of_birth&quot;: &quot;1993-03-09&quot;, &quot;id_document_type&quot;: &quot;passport&quot;, &quot;id_document_number&quot;: &quot;TEST-ID-VXD1M6&quot;, &quot;address_line1&quot;: &quot;6614 Synthetic Road&quot;, &quot;city&quot;: &quot;Demo Falls&quot;, &quot;postcode_or_zip&quot;: &quot;00013&quot;, &quot;employer&quot;: &quot;Mockridge Logistics&quot;, &quot;annual_income&quot;: &quot;119000.00&quot;, &quot;loan_amount_requested&quot;: &quot;19000.00&quot;, &quot;loan_purpose&quot;: &quot;medical&quot;} |

## Regression or unchanged: b-extract-test-0264 (test)

Input:
```text
From: uma63@example.com
To: submissions@example.com
Date: 2026-04-16
Subject: Submission - Ashgrove-Test Plastics Co. - General liability

[page 1]
Hi team,

Please find attached our submission for Ashgrove-Test Plastics Co., General liability.
Line of business: General liability
Proposed effective date: 2026-06-05
We need quotes by 2026-05-24.
Requesting liability limits of $1,000,000.00 per occurrence / $2,000,000.00 aggregate.
Largest single loss: 2023-2024 product liability claim, $118,246.76 paid.

Thanks,
Uma Mockridge
Specimen & Co Insurance Brokers
(404) 555-0161

[page 2]
SCHEDULE OF LOCATIONS
Loc | Address                                                | Occupancy     | Employees
----+--------------------------------------------------------+---------------+----------
1   | 1238 Placeholder Avenue, Placeholder Springs, CO 00076 | Warehouse     | 10       
2   | 1512 Synthetic Road, Fixture City, AZ 00066            | Warehouse     | 13       
3   | 4727 Specimen Place, Synthfield, IL 00049              | Manufacturing | 14       
4   | 6622 Dummy Terrace, Fixture City, AZ 00087             | Manufacturing | 15       

[page 3]
LOSS RUN (4 years, valued 2026-03-28)
Policy year | Claims | Paid        | Reserved   | Incurred   
------------+--------+-------------+------------+------------
2022-2023   | 2      | $12,455.24  | $0.00      | $12,455.24 
2023-2024   | 1      | $118,246.76 | $0.00      | $118,246.76
2024-2025   | 0      | $0.00       | $0.00      | $0.00      
2025-2026   | 4      | $22,303.17  | $11,649.11 | $33,952.28
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;insured_name&quot;:&quot;Ashgrove-Test Plastics Co.&quot;,&quot;broker_name&quot;:&quot;Specimen &amp; Co Insurance Brokers&quot;,&quot;effective_date&quot;:&quot;2026-06-05&quot;,&quot;line_of_business&quot;:&quot;General liability&quot;,&quot;total_insured_value&quot;:&quot;UNKNOWN&quot;,&quot;number_of_locations&quot;:&quot;4&quot;,&quot;loss_years_reported&quot;:&quot;4&quot;,&quot;total_paid_losses&quot;:&quot;153005.17&quot;,&quot;largest_single_loss&quot;:&quot;118246.76&quot;,&quot;requested_limit&quot;:&quot;1000000.00&quot;} | {&quot;insured_name&quot;: &quot;Ashgrove-Test Plastics Co.&quot;, &quot;broker_name&quot;: &quot;Specimen &amp; Co Insurance Brokers&quot;, &quot;effective_date&quot;: &quot;2026-06-05&quot;, &quot;line_of_business&quot;: &quot;General liability&quot;, &quot;total_insured_value&quot;: &quot;UNKNOWN&quot;, &quot;number_of_locations&quot;: &quot;4&quot;, &quot;loss_years_reported&quot;: &quot;4&quot;, &quot;total_paid_losses&quot;: &quot;152905.17&quot;, &quot;largest_single_loss&quot;: &quot;118246.76&quot;, &quot;requested_limit&quot;: &quot;1000000.00&quot;} | {&quot;insured_name&quot;: &quot;Ashgrove-Test Plastics Co.&quot;, &quot;broker_name&quot;: &quot;Specimen &amp; Co Insurance Brokers&quot;, &quot;effective_date&quot;: &quot;2026-06-05&quot;, &quot;line_of_business&quot;: &quot;General liability&quot;, &quot;total_insured_value&quot;: &quot;UNKNOWN&quot;, &quot;number_of_locations&quot;: &quot;4&quot;, &quot;loss_years_reported&quot;: &quot;4&quot;, &quot;total_paid_losses&quot;: &quot;153005.17&quot;, &quot;largest_single_loss&quot;: &quot;118246.76&quot;, &quot;requested_limit&quot;: &quot;1000000.00&quot;} |
