# b-code: observed examples

Available record-level wins: 56; regressions: 18; unchanged: 246. No examples are invented.

## Win: b-code-test-0001 (test)

Input:
```text
From: squillfeather@example.com
To: help@example.net
Date: 2026-01-12
Subject: Complaint

I need to raise a problem with the advance loan.

The problem: nobody explained the APR to me. On top of that, the loan documents were confusing. My reference is REF-2026-228412. Please fix this and confirm it in writing.

Frustrated customer,
Sami Quillfeather
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;CFPB-PL-001&quot;} | {&quot;code&quot;: &quot;CFPB-PL-020&quot;} | {&quot;code&quot;: &quot;CFPB-PL-020&quot;} |

## Win: b-code-test-0004 (test)

Input:
```text
CALL NOTE | CL-2026-212470 | handler: FNOL team | caller: insured (policyholder)
Policyholder phoned to report a loss on April 22, 2026: a case that came back smashed. Claim is for the insured's luggage, about $2,300.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;UNKNOWN&quot;} | {&quot;code&quot;: &quot;PRL-TRV-02&quot;} | {&quot;code&quot;: &quot;PRL-TRV-02&quot;} |

## Win: b-code-test-0005 (test)

Input:
```text
CALL NOTE | CLM-2026-414906 | handler: adjuster J. Testwell | caller: broker
Broker called for the insured: a freeze-up in the attic tank on 2026-01-07, affecting the ground floor. Estimate $182,000. Claim set up. Caller first suspected the carport collapsing with the snow load; the cause above was confirmed later.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;PRL-WTR-08&quot;} | {&quot;code&quot;: &quot;PRL-WTH-08&quot;} | {&quot;code&quot;: &quot;PRL-WTH-08&quot;} |

## Win: b-code-test-0016 (test)

Input:
```text
CALL NOTE | CLM-2026-611986 | handler: adjuster J. Testwell | caller: broker
Broker called for the insured: an engagement ring that can't be found anywhere on 2026-02-12, affecting the camera equipment. Estimate $6,300. Claim set up.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;PRL-CRM-02&quot;} | {&quot;code&quot;: &quot;PRL-CRM-07&quot;} | {&quot;code&quot;: &quot;PRL-CRM-07&quot;} |

## Win: b-code-test-0029 (test)

Input:
```text
CALL NOTE | agent: R. Mockford | caller: Dee Synthby | 10/14/2026
- This is their third attempt to get someone to deal with their store credit card.
- The firm's records will show that they added a protection plan to their card bill.
- On top of that, cust never agreed to this identity service.
- The amount involved is $1,607.70.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;CFPB-CC-005&quot;} | {&quot;code&quot;: &quot;CFPB-CC-013&quot;} | {&quot;code&quot;: &quot;CFPB-CC-013&quot;} |

## Regression or unchanged: b-code-test-0014 (test)

Input:
```text
Submitted: 2026-07-28
Name: Wren Fictor
Phone: (919) 555-0110
Channel: web form
What happened: Filing this because nobody on your help line could help with a money transfer.

The cash I loaded at the store isn't in my balance, and nobody has explained why.

I spoke to two different agents and got two different answers. I want this corrected and a written explanation.
Desired resolution: See above
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;CFPB-MT-014&quot;} | {&quot;code&quot;: &quot;CFPB-MT-005&quot;} | {&quot;code&quot;: &quot;CFPB-MT-014&quot;} |

## Regression or unchanged: b-code-test-0064 (test)

Input:
```text
Not a request for employees' medical bills and lost wages after a workplace injury. Submission: an accounting firm, 47 employees, revenue $3,010,000. Requested cover: combined premises and liability cover for an office. Effective May 18, 2026.
```

| Base | Tuned | Gold |
|---|---|---|
| {&quot;code&quot;:&quot;LOB-BOP&quot;} | {&quot;code&quot;: &quot;LOB-GL&quot;} | {&quot;code&quot;: &quot;LOB-BOP&quot;} |
